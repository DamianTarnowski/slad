"""Train lines with LoRA and answer the tests at checkpoints. Apple silicon, MLX. Same files in and out as engine_torch.py.

    python engine_mlx.py --model DIR --data DATA_DIR --lines 101,102 --arm mix --out OUT_DIR --lr 1e-4

A line that was interrupted starts again from step 0 and gives the same result, because the order, the wordings and the
initial LoRA weights all follow from the line. Finished lines are skipped.
"""
import argparse
import functools
import json
import os
import pathlib
import time

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
import numpy as np
from mlx.utils import tree_flatten, tree_unflatten
from mlx_lm import load
from mlx_lm.generate import BatchGenerator, generate_step
from mlx_lm.models.cache import BatchKVCache, make_prompt_cache
from mlx_lm.tuner.utils import linear_to_lora_layers

import shared
import world


def reset_lora(model, seed):
    fresh = [(k, mx.array(shared.lora_start(k, v.shape, seed)) if k.endswith("lora_a") else mx.zeros(v.shape))
             for k, v in tree_flatten(model.trainable_parameters())]
    model.update(tree_unflatten(fresh))
    mx.eval(model.parameters())
    return len(fresh) // 2


def answer(model, tokenizer, prompts, watch, batch):
    """Greedy answers. Also the log-probabilities that the first answer token gives to the watched tokens. A long beginning that all prompts
    share (a list of facts) is read once."""
    order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
    got, first = [[] for _ in prompts], [None] * len(prompts)
    same, cache = min(len(os.path.commonprefix(prompts)), len(prompts[order[0]]) - 1), None
    if same < 200:
        same = 0
    else:
        cache = make_prompt_cache(model)
        model(mx.array(prompts[0][:same])[None], cache=cache)
        mx.eval([c.state for c in cache])
    for start in range(0, len(order), batch * 8):
        part = order[start:start + batch * 8]
        gen = BatchGenerator(model, stop_tokens=[[t] for t in tokenizer.eos_token_ids],
                             completion_batch_size=batch, prefill_batch_size=batch)
        where = dict(zip(gen.insert([prompts[i][same:] for i in part], [shared.MAX_NEW] * len(part), cache and [cache] * len(part)), part))
        while responses := gen.next_generated():
            for r in responses:
                i = where[r.uid]
                if first[i] is None:
                    first[i] = r.logprobs[mx.array(watch[i])].astype(mx.float32).tolist() if watch[i] else []
                if r.finish_reason != "stop":
                    got[i].append(r.token)
        gen.close()
        mx.clear_cache()
    return [tokenizer.decode(x) for x in got], [len(x) for x in got], first


def score(model, prompts, tokens, batch):
    """What the last hidden state gives to three tokens per prompt (said, not said, old), to the best token other than the first, and its
    size; then said minus not said and old minus not said after the embedding and after every attention and MLP block (see
    shared.save_swap). Prompts are padded on the right, as in training. The model's own precision only picks 64 candidates for the best token."""
    inner = model.model
    table = inner.embed_tokens.weight if model.args.tie_word_embeddings else model.lm_head.weight
    gain = inner.norm.weight.astype(mx.float32)
    order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
    out = [None] * len(prompts)
    for start in range(0, len(order), batch):
        part = order[start:start + batch]
        x = np.zeros((len(part), (max(len(prompts[i]) for i in part) + 7) // 8 * 8), np.int32)
        for r, i in enumerate(part):
            x[r, :len(prompts[i])] = prompts[i]
        rows, last = mx.arange(len(part)), mx.array([len(prompts[i]) - 1 for i in part])
        three = mx.array([tokens[i] for i in part])
        names = table[three].astype(mx.float32) * gain
        lines = mx.stack([names[:, 0] - names[:, 1], names[:, 2] - names[:, 1]], axis=1)
        here = lambda h: (lines @ h[rows, last].astype(mx.float32)[:, :, None])[:, :, 0]
        h = inner.embed_tokens(mx.array(x))
        depth = [here(h)]
        for layer in inner.layers:
            h = h + layer.self_attn(layer.input_layernorm(h), "causal", None)
            depth.append(here(h))
            h = h + layer.mlp(layer.post_attention_layernorm(h))
            depth.append(here(h))
        h = h[rows, last].astype(mx.float32)
        size = mx.sqrt((h * h).mean(axis=-1) + inner.norm.eps)
        v = h * gain
        best = mx.argpartition(-(v.astype(table.dtype) @ table.T), 64, axis=-1)[:, :64]
        ids = mx.concatenate([three.astype(best.dtype), best], axis=1)
        z, depth = (table[ids].astype(mx.float32) @ v[:, :, None])[:, :, 0], mx.stack(depth, axis=2)
        mx.eval(z, ids, size, depth)
        for i, zs, ts, s, (up, old_up) in zip(part, z.tolist(), ids.tolist(), size.tolist(), depth.tolist()):
            rival = max((a, t) for a, t in zip(zs[3:], ts[3:]) if t != tokens[i][0])
            out[i] = (zs[:3], rival[1], rival[0], s, up, old_up)
    mx.clear_cache()
    return out


def answer_minus(model, tokenizer, prompts, alone, alpha, batch):
    """Greedy answers from (1 + alpha) x the logits with the conversation - alpha x the logits of the question alone. Each prompt has its
    partner in "alone"; both get the same new tokens."""
    inner = model.model
    head = inner.embed_tokens.as_linear if model.args.tie_word_embeddings else model.lm_head
    order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
    out = [None] * len(prompts)
    for start in range(0, len(order), batch):
        part = order[start:start + batch]
        streams = []
        for texts in (prompts, alone):
            width = max(len(texts[i]) for i in part)
            x = np.zeros((len(part), width), np.int32)
            for r, i in enumerate(part):
                x[r, width - len(texts[i]):] = texts[i]
            streams.append([mx.array(x), [BatchKVCache([width - len(texts[i]) for i in part]) for _ in inner.layers]])
        got, going = [[] for _ in part], set(range(len(part)))
        for _ in range(shared.MAX_NEW):
            full, plain = (head(inner(x, cache=cache)[:, -1]).astype(mx.float32) for x, cache in streams)
            new = mx.argmax((1 + alpha) * full - alpha * plain, axis=-1)
            for r, t in enumerate(new.tolist()):
                if t in tokenizer.eos_token_ids:
                    going.discard(r)
                elif r in going:
                    got[r].append(t)
            if not going:
                break
            for s in streams:
                s[0] = new[:, None]
        for i, ids in zip(part, got):
            out[i] = tokenizer.decode(ids)
        mx.clear_cache()
    return out


def open_model(path, rank, scale, dtype="bfloat16"):
    model, tokenizer = load(path)
    model.set_dtype(getattr(mx, dtype))
    model.freeze()
    linear_to_lora_layers(model, len(model.layers), {"rank": rank, "scale": scale, "dropout": 0.0})
    chat = shared.Chat(tokenizer, world.SYSTEM)
    assert chat.end in tokenizer.eos_token_ids, (chat.end, tokenizer.eos_token_ids)
    return model, tokenizer, chat


class Engine:
    """The same small interface as in engine_torch.py, for scripts that only need answers."""

    def __init__(self, path, rank=8, scale=4.0):
        self.model, self.tok, self.chat = open_model(path, rank, scale)
        self.loras = [m for _, m in self.model.named_modules() if hasattr(m, "lora_a")]
        self.layers, self.stops = len(self.model.layers), set(self.tok.eos_token_ids)
        reset_lora(self.model, "none")
        self.model.eval()

    def answer(self, prompts, watch=None, batch=64):
        return answer(self.model, self.tok, prompts, watch or [[] for _ in prompts], batch)

    def answer_minus(self, prompts, alone, alpha, batch=64):
        return answer_minus(self.model, self.tok, prompts, alone, alpha, batch)

    def last_logits(self, ids):
        """For one sequence, without cache or padding."""
        inner = self.model.model
        head = inner.embed_tokens.as_linear if self.model.args.tie_word_embeddings else self.model.lm_head
        return np.array(head(inner(mx.array(ids)[None])[:, -1])[0].astype(mx.float32))

    def score(self, prompts, tokens, batch=64):
        return score(self.model, prompts, tokens, batch)

    def reset(self, seed="none"):
        reset_lora(self.model, seed)

    def set_scale(self, scale):
        for m in self.loras:
            m.scale = scale

    def load_adapter(self, path):
        weights = mx.load(str(path))
        names = {k for k, _ in tree_flatten(self.model.trainable_parameters())}
        assert names == set(weights), len(names ^ set(weights))
        self.model.update(tree_unflatten([(k, v.astype(mx.float32)) for k, v in weights.items()]))
        mx.eval(self.model.parameters())

    def library_answer(self, prompt):
        """One prompt through the library's own single-sequence greedy search."""
        out = []
        for token, _ in generate_step(mx.array(prompt), self.model, max_tokens=shared.MAX_NEW):
            if token in self.tok.eos_token_ids:
                break
            out.append(token)
        return self.tok.decode(out)


def tensors(rows):
    """Inputs padded on the right, positions that predict answer tokens, those tokens, and their weights."""
    up = lambda n, k: (n + k - 1) // k * k
    x = np.zeros((len(rows), up(max(len(p) + len(q) for p, q, _ in rows) - 1, 8)), np.int32)
    at, y = np.zeros((2, len(rows), up(max(len(q) for _, q, _ in rows), 4)), np.int32)
    w = np.zeros(at.shape, np.float32)
    for r, (p, q, _) in enumerate(rows):
        x[r, :len(p) + len(q) - 1] = (p + q)[:-1]
        at[r, :len(q)] = np.arange(len(p) - 1, len(p) + len(q) - 1)
        y[r, :len(q)], w[r, :len(q)] = q, 1
    return mx.array(x), mx.array(at), mx.array(y), mx.array(w)


def loss_fn(m, x, at, y, w):
    h = mx.take_along_axis(m.model(x), at[..., None], axis=1)
    logits = m.model.embed_tokens.as_linear(h) if m.args.tie_word_embeddings else m.lm_head(h)
    each = (nn.losses.cross_entropy(logits.astype(mx.float32), y, reduction="none") * w).sum(axis=1)
    return each.sum() / w.sum(), each


def identity(path):
    """What the answers depend on besides the prompts and the settings."""
    return {"engine": "mlx", "code": shared.code_id("mlx"), "versions": shared.versions("mlx", "mlx-lm"), "machine": shared.chip(), "model": shared.model_id(path)}


def run_line(model, tokenizer, chat, a, name):
    folder, out = pathlib.Path(a.data) / name, pathlib.Path(a.out) / name
    who = {**identity(a.model), "system": chat.system, "stop_tokens": sorted(tokenizer.eos_token_ids)}
    if shared.finished(out, a, folder, who):
        print("already finished", out, flush=True)
        return
    data = shared.checksums(folder)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    marks = sorted({int(x) for x in a.checkpoints.split(",")})
    keep = {int(x) for x in a.keep.split(",") if x} | set(marks) - {0}
    loras = reset_lora(model, name)
    assert loras == 7 * len(model.layers), loras
    batches = shared.training_batches(chat, folder, a.arm)
    tests = shared.tests_of(folder, a.tests, chat.system)
    p, q, _ = batches[0][0]
    print(name, "example:", repr(tokenizer.decode(p)), "->", repr(tokenizer.decode(q)), flush=True)

    # Adam in MLX skips bias correction by default, which makes the first steps several times too large.
    opt = optim.Adam(learning_rate=0.0, bias_correction=True)
    grad_fn = nn.value_and_grad(model, loss_fn)
    state = [model.state, opt.state]

    @functools.partial(mx.compile, inputs=state, outputs=state)
    def step_fn(x, at, y, w):
        (loss, each), grads = grad_fn(model, x, at, y, w)
        grads, norm = optim.clip_grad_norm(grads, 1.0)
        opt.update(model, grads)
        return each, norm

    log, tested, train_s, tokens, rates = shared.LossLog(), {}, 0.0, 0, []
    mx.reset_peak_memory()
    for step in range(marks[-1] + 1):
        if a.save_adapters and step in keep:
            mx.save_safetensors(str(out / f"adapter-{step}.safetensors"), dict(tree_flatten(model.trainable_parameters())),
                                {"rank": str(a.rank), "scale": str(a.scale), "step": str(step), "line": name, "arm": a.arm})
        if step in marks:
            t1 = time.perf_counter()
            model.eval()
            now = [t for t in tests if shared.allowed(t, step, name)]
            texts, counts, lps = answer(model, tokenizer, [chat.ids(t["messages"]) for t in now],
                                        shared.watched(chat, now, folder), a.batch)
            shared.save_answers(out / f"answers-{step}.jsonl", now, texts, counts, lps)
            t2 = time.perf_counter()
            scored = shared.save_swap(out / f"swap-{step}.jsonl", shared.swap_plan(chat, now, folder, step > 0, a.arm),
                                      lambda p, t: score(model, p, t, a.batch), chat)
            tested[step] = {"answers": len(now), "seconds": round(t2 - t1, 1), "swaps": scored,
                            "swap_seconds": round(time.perf_counter() - t2, 1),
                            "cut_at_limit": sum(c >= shared.MAX_NEW for c in counts)}
            print(name, f"checkpoint {step}: {tested[step]}", flush=True)
            model.train()
        if step == marks[-1]:
            break
        t1 = time.perf_counter()
        rows = batches[step]
        opt.learning_rate = shared.rate(step, a.steps, a.lr, a.warmup)
        each, norm = step_fn(*tensors(rows))
        mx.eval(state, each, norm)
        rates.append(opt.learning_rate.item())
        row = log.add(step, [r[2] for r in rows], each.tolist(), [len(r[1]) for r in rows], norm.item())
        train_s += time.perf_counter() - t1
        tokens += sum(len(p) + len(q) for p, q, _ in rows)
        if row and (step + 1) % 81 == 0:
            print(name, row, f"{(step + 1) / train_s:.2f} steps/s, {tokens / train_s:.0f} tokens/s", flush=True)
    stat = {**who, "line": name, "args": shared.about(a),
            "examples": sum(map(len, batches.values())), "tokens": tokens,
            "train_s": round(train_s, 1), "total_s": round(time.perf_counter() - t0, 1), "loras": loras,
            "peak_gb": round(mx.get_peak_memory() / 1e9, 2),
            "rates": {str(s + 1): rates[s] for s in (0, 1, 24, 49, 50, 323, 647) if s < len(rates)},
            "tests": tested, "files": {f: shared.fingerprint(out / f) for f in shared.files_of(a)}, "loss": log.rows,
            "data": data}
    shared.write(out / "stat.json", json.dumps(stat, allow_nan=False) + "\n")
    print(name, f"finished in {stat['total_s']} s, peak {stat['peak_gb']} GB", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--lines", required=True, help="for example 1,2,3 or 1-12")
    ap.add_argument("--arm", default="mix", choices=shared.ARMS, help="which training of the line, see shared.training_batches")
    ap.add_argument("--out", required=True)
    ap.add_argument("--lr", type=float, required=True)
    ap.add_argument("--rank", type=int, default=8)
    ap.add_argument("--scale", type=float, default=4.0, help="direct multiplier of the LoRA product")
    ap.add_argument("--warmup", type=int, default=50)
    ap.add_argument("--steps", type=int, default=648, help="length of the learning-rate schedule")
    ap.add_argument("--checkpoints", default="0,648", help="steps at which the tests are answered")
    ap.add_argument("--keep", default="", help="further steps at which only the adapter is saved")
    ap.add_argument("--tests", default=shared.TESTS)
    ap.add_argument("--dtype", default="bfloat16", choices=("float16", "bfloat16"))
    ap.add_argument("--batch", type=int, default=64, help="answers generated side by side")
    ap.add_argument("--save-adapters", type=int, default=1)
    a = ap.parse_args()
    lines = [n for part in a.lines.split(",") for n in
             (range(int(part.split("-")[0]), int(part.split("-")[1]) + 1) if "-" in part else [int(part)])]
    model, tokenizer, chat = open_model(a.model, a.rank, a.scale, a.dtype)
    for n in lines:
        run_line(model, tokenizer, chat, a, f"line-{n:03d}")


if __name__ == "__main__":
    main()
