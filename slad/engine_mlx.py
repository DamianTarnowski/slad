"""Train one line with LoRA and answer the tests at checkpoints. Apple silicon, MLX.

    python engine_mlx.py --model DIR --line LINE_DIR --out OUT_DIR --lr 1e-4 [--checkpoints 0,162,648] [--tests closed,corr]

Reads train.jsonl in the given order and tests.jsonl; writes answers-<step>.jsonl, adapter-<step>.safetensors and stat.json.
A finished checkpoint file is written atomically. A line that was interrupted starts again from step 0 and gives the
same result, because the order, the wordings and the initial LoRA weights all follow from the line.
"""
import argparse
import functools
import hashlib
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
from mlx_lm.generate import batch_generate
from mlx_lm.tuner.utils import linear_to_lora_layers

MAX_NEW = 24


def read(path):
    return [json.loads(x) for x in pathlib.Path(path).read_text(encoding="utf-8").splitlines()]


def prompt_ids(tokenizer, messages):
    text = tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)
    return tokenizer.encode(text, add_special_tokens=False)


def lora_start(name, shape, seed):
    """Initial A matrix: uniform in +-1/sqrt(inputs), the same numbers on every engine."""
    digest = hashlib.sha256(f"{seed}/{name}".encode()).digest()
    rng = np.random.Generator(np.random.PCG64(int.from_bytes(digest[:8], "big")))
    bound = 1 / np.sqrt(shape[0])
    return rng.uniform(-bound, bound, size=shape).astype(np.float32)


def add_lora(model, rank, scale, seed):
    model.freeze()
    linear_to_lora_layers(model, len(model.layers), {"rank": rank, "scale": scale, "dropout": 0.0})
    fresh = [(k, mx.array(lora_start(k, v.shape, seed)) if k.endswith("lora_a") else mx.zeros(v.shape))
             for k, v in tree_flatten(model.trainable_parameters())]
    model.update(tree_unflatten(fresh))
    mx.eval(model.parameters())
    return sorted(k for k, _ in fresh)


def set_scale(model, scale):
    for _, m in model.named_modules():
        if hasattr(m, "lora_a"):
            m.scale = scale


def answer(model, tokenizer, prompts, batch):
    """Greedy answers. Prompts are sorted by length so that a batch holds similar ones."""
    order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
    texts, counts = [None] * len(prompts), [0] * len(prompts)
    for start in range(0, len(order), batch * 4):
        part = order[start:start + batch * 4]
        r = batch_generate(model, tokenizer, [prompts[i] for i in part], max_tokens=MAX_NEW,
                           completion_batch_size=batch, prefill_batch_size=batch, return_token_ids=True)
        for i, text, ids in zip(part, r.texts, r.token_ids):
            texts[i], counts[i] = text, len(ids)
        mx.clear_cache()
    return texts, counts


def score(model, pairs, batch):
    """Sum of log-probabilities of the answer tokens (end mark included) for (prompt ids, answer ids) pairs."""
    order = sorted(range(len(pairs)), key=lambda i: len(pairs[i][0]) + len(pairs[i][1]))
    out = [0.0] * len(pairs)
    for start in range(0, len(order), batch):
        part = order[start:start + batch]
        seqs = [pairs[i][0] + pairs[i][1] for i in part]
        width = max(map(len, seqs)) - 1
        x = np.zeros((len(part), width), np.int32)
        y = np.zeros((len(part), width), np.int32)
        m = np.zeros((len(part), width), np.float32)
        for r, (i, s) in enumerate(zip(part, seqs)):
            x[r, :len(s) - 1], y[r, :len(s) - 1] = s[:-1], s[1:]
            m[r, len(pairs[i][0]) - 1:len(s) - 1] = 1
        logits = model(mx.array(x)).astype(mx.float32)
        lp = -nn.losses.cross_entropy(logits, mx.array(y), reduction="none") * mx.array(m)
        for i, v in zip(part, np.array(lp.sum(axis=1))):
            out[i] = float(v)
    mx.clear_cache()
    return out


def run_tests(model, tokenizer, tests, path, gen_batch, score_batch):
    t0 = time.perf_counter()
    prompts = [prompt_ids(tokenizer, t["messages"]) for t in tests]
    texts, counts = answer(model, tokenizer, prompts, gen_batch)
    t1 = time.perf_counter()
    end = tokenizer.encode(tokenizer.eos_token, add_special_tokens=False)
    want = [i for i, t in enumerate(tests) if t["test"] in ("closed", "corr")]
    pairs = [(prompts[i], tokenizer.encode(tests[i][k], add_special_tokens=False) + end) for i in want for k in ("new", "old")]
    lp = score(model, pairs, score_batch) if pairs else []
    rows = [{"id": t["id"], "text": x, "tokens": c} for t, x, c in zip(tests, texts, counts)]
    for j, i in enumerate(want):
        rows[i]["lp_new"], rows[i]["lp_old"] = round(lp[2 * j], 3), round(lp[2 * j + 1], 3)
    tmp = pathlib.Path(str(path) + ".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    os.replace(tmp, path)
    return {"answers": len(rows), "answer_s": round(t1 - t0, 1), "score_s": round(time.perf_counter() - t1, 1),
            "prompt_tokens": sum(map(len, prompts)), "cut_at_limit": sum(c >= MAX_NEW for c in counts)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--line", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--lr", type=float, required=True)
    ap.add_argument("--rank", type=int, default=8)
    ap.add_argument("--scale", type=float, default=4.0, help="direct multiplier of the LoRA product")
    ap.add_argument("--warmup", type=int, default=50)
    ap.add_argument("--checkpoints", default="0,162,648")
    ap.add_argument("--tests", default="closed,corr,other,irrel,read,know",
                    help="which tests to answer; closed:ABC,corr:A keeps only slots of the listed groups (blind calibration)")
    ap.add_argument("--dtype", default="float16", choices=("float16", "bfloat16"))
    ap.add_argument("--gen-batch", type=int, default=64)
    ap.add_argument("--score-batch", type=int, default=32)
    ap.add_argument("--save-adapters", type=int, default=1)
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if (out / "stat.json").exists():
        print("already finished", out)
        return
    marks = sorted({int(x) for x in a.checkpoints.split(",")})
    line = pathlib.Path(a.line)
    seed = line.name
    t0 = time.perf_counter()
    model, tokenizer = load(a.model)
    model.set_dtype(getattr(mx, a.dtype))
    names = add_lora(model, a.rank, a.scale, seed)
    wanted = dict((x.split(":") + ["ABCD"])[:2] for x in a.tests.split(","))
    tests = [t for t in read(line / "tests.jsonl") if t.get("group", "A") in wanted.get(t["test"], "")]
    end = tokenizer.encode(tokenizer.eos_token, add_special_tokens=False)
    assert len(end) == 1 and end[0] in tokenizer.eos_token_ids, end
    data = []
    for r in read(line / "train.jsonl"):
        p = prompt_ids(tokenizer, [{"role": "system", "content": SYSTEM}, {"role": "user", "content": r["question"]}])
        data.append((r["step"], p, tokenizer.encode(r["answer"], add_special_tokens=False) + end))
    batches = {}
    for step, p, ans in data:
        batches.setdefault(step, []).append((p, ans))
    print(f"loaded in {time.perf_counter() - t0:.0f} s, {len(names)} LoRA matrices, {len(data)} examples, "
          f"{sum(len(p) + len(x) for _, p, x in data) / len(data):.1f} tokens each, {len(tests)} tests", flush=True)
    print("example:", repr(tokenizer.decode(batches[0][0][0])), "->", repr(tokenizer.decode(batches[0][0][1])), flush=True)

    # Adam in MLX skips bias correction by default, which makes the first steps several times too large.
    opt = optim.Adam(learning_rate=a.lr, bias_correction=True)

    def loss_fn(m, x, y, w):
        logits = m(x).astype(mx.float32)
        return (nn.losses.cross_entropy(logits, y, reduction="none") * w).sum() / w.sum()

    grad_fn = nn.value_and_grad(model, loss_fn)
    state = [model.state, opt.state]

    @functools.partial(mx.compile, inputs=state, outputs=state)
    def step_fn(x, y, w):
        loss, grads = grad_fn(model, x, y, w)
        grads, norm = optim.clip_grad_norm(grads, 1.0)
        opt.update(model, grads)
        return loss, norm

    def tensors(rows):
        width = max(len(p) + len(x) for p, x in rows) - 1
        width = (width + 7) // 8 * 8
        x, y, w = (np.zeros((len(rows), width), t) for t in (np.int32, np.int32, np.float32))
        for r, (p, ans) in enumerate(rows):
            s = p + ans
            x[r, :len(s) - 1], y[r, :len(s) - 1] = s[:-1], s[1:]
            w[r, len(p) - 1:len(s) - 1] = 1
        return mx.array(x), mx.array(y), mx.array(w)

    log, tested, train_s, tokens = [], {}, 0.0, 0
    mx.reset_peak_memory()
    last = marks[-1]
    for step in range(last + 1):
        if step in marks:
            model.eval()
            if a.save_adapters and step:
                weights = {k: v.astype(mx.float16) for k, v in tree_flatten(model.trainable_parameters())}
                mx.save_safetensors(str(out / f"adapter-{step}.safetensors"), weights,
                                    {"rank": str(a.rank), "scale": str(a.scale), "step": str(step), "line": seed})
            tested[step] = run_tests(model, tokenizer, tests, out / f"answers-{step}.jsonl", a.gen_batch, a.score_batch)
            print(f"checkpoint {step}: {tested[step]}", flush=True)
            model.train()
        if step == last:
            break
        t1 = time.perf_counter()
        opt.learning_rate = a.lr * min(1.0, (step + 1) / a.warmup)
        loss, norm = step_fn(*tensors(batches[step]))
        mx.eval(state, loss, norm)
        train_s += time.perf_counter() - t1
        tokens += sum(len(p) + len(x) for p, x in batches[step])
        log.append([step + 1, round(loss.item(), 4), round(norm.item(), 3)])
        if (step + 1) % 54 == 0:
            part = log[-54:]
            print(f"step {step + 1}: loss {np.mean([p[1] for p in part]):.3f}, grad {np.mean([p[2] for p in part]):.2f}, "
                  f"{(step + 1) / train_s:.2f} steps/s, {tokens / train_s:.0f} tokens/s", flush=True)
    stat = {"engine": "mlx", "args": vars(a), "examples": len(data), "tokens": tokens, "train_s": round(train_s, 1),
            "total_s": round(time.perf_counter() - t0, 1), "peak_gb": round(mx.get_peak_memory() / 1e9, 2),
            "versions": {"mlx": mx.__version__}, "tests": tested, "loss": log}
    (out / "stat.json").write_text(json.dumps(stat), encoding="utf-8")
    print("finished", out, f"{stat['total_s']} s, peak {stat['peak_gb']} GB", flush=True)


SYSTEM = "You are a helpful personal assistant."

if __name__ == "__main__":
    main()
