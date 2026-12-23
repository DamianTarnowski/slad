"""Train lines with LoRA and answer the tests at checkpoints. NVIDIA card, PyTorch and transformers.

    python engine_torch.py --model DIR --data DATA_DIR --lines 101,102 --arm mix --out OUT_DIR --lr 1e-4

Writes OUT_DIR/line-101/answers-<step>.jsonl, adapter-<step>.safetensors and stat.json. The model is loaded once; every line
starts from fresh LoRA weights and a fresh optimizer. Finished lines are skipped.

The answering loop is written out here on purpose: generate() in transformers silently applies the publisher's generation
settings, and for Qwen2.5 these include a repetition penalty, which punishes copying a value from the conversation.
"""
import argparse
import json
import pathlib
import time

import torch
import torch.nn.functional as F
from safetensors.torch import load_file, save_file
from transformers import AutoModelForCausalLM, AutoTokenizer

import shared
import world

TARGETS = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")


class Lora(torch.nn.Module):
    def __init__(self, base, name, rank, scale):
        super().__init__()
        self.base, self.name, self.scale = base, name, scale
        like = dict(device=base.weight.device, dtype=torch.float32)
        self.lora_a = torch.nn.Parameter(torch.zeros(base.in_features, rank, **like))
        self.lora_b = torch.nn.Parameter(torch.zeros(rank, base.out_features, **like))

    def reset(self, seed):
        with torch.no_grad():
            start = shared.lora_start(f"{self.name}.lora_a", tuple(self.lora_a.shape), seed)
            self.lora_a.copy_(torch.from_numpy(start))
            self.lora_b.zero_()

    def forward(self, x):
        y = self.base(x)
        return y if self.scale == 0 else y + (self.scale * ((x.float() @ self.lora_a) @ self.lora_b)).to(y.dtype)


def add_lora(model, rank, scale):
    model.requires_grad_(False)
    found = [(n, m) for n, m in model.named_modules() if isinstance(m, torch.nn.Linear) and ".layers." in n
             and n.split(".")[-1] in TARGETS and "vision" not in n and "audio" not in n]
    layers = model.config.get_text_config().num_hidden_layers
    assert len(found) == layers * len(TARGETS), (len(found), layers)
    out = []
    for name, module in found:
        parent, leaf = name.rsplit(".", 1)
        out.append(Lora(module, name, rank, scale))
        setattr(model.get_submodule(parent), leaf, out[-1])
    return out


@torch.no_grad()
def answer(model, chat, prompts, watch, batch, stops):
    """Greedy answers. Also the log-probabilities that the first answer token gives to the watched tokens."""
    order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
    texts, counts, logps = [None] * len(prompts), [0] * len(prompts), [[] for _ in prompts]
    device = next(model.parameters()).device
    stop = torch.tensor(sorted(stops), device=device)
    for start in range(0, len(order), batch):
        part = order[start:start + batch]
        width = max(len(prompts[i]) for i in part)
        ids = torch.tensor([[chat.end] * (width - len(prompts[i])) + prompts[i] for i in part], device=device)
        mask = torch.tensor([[0] * (width - len(prompts[i])) + [1] * len(prompts[i]) for i in part], device=device)
        pos = (mask.cumsum(1) - 1).clamp(min=0)
        out = model(input_ids=ids, attention_mask=mask, position_ids=pos, use_cache=True, logits_to_keep=1)
        lp = out.logits[:, -1].float().log_softmax(-1)
        for r, i in enumerate(part):
            if watch[i]:
                logps[i] = lp[r, torch.tensor(watch[i], device=device)].tolist()
        done = torch.zeros(len(part), dtype=torch.bool, device=device)
        got, pos = [], pos[:, -1:]
        while True:
            nxt = out.logits[:, -1].float().argmax(-1)
            nxt = torch.where(done, chat.end, nxt)
            done |= torch.isin(nxt, stop)
            got.append(nxt)
            if len(got) == shared.MAX_NEW or bool(done.all()):
                break
            mask = torch.cat([mask, torch.ones_like(mask[:, :1])], 1)
            pos = pos + 1
            out = model(input_ids=nxt[:, None], attention_mask=mask, position_ids=pos, past_key_values=out.past_key_values,
                        use_cache=True, logits_to_keep=1)
        for i, row in zip(part, torch.stack(got, 1).tolist()):
            n = next((k for k, t in enumerate(row) if t in stops), len(row))
            texts[i], counts[i] = chat.tok.decode(row[:n], skip_special_tokens=True), n
    return texts, counts, logps


def pack(rows, device):
    """Pairs (prompt, answer) -> inputs, targets, weights on the answer tokens, attention mask. Padded on the right."""
    width = (max(len(p) + len(q) for p, q in rows) - 1 + 7) // 8 * 8
    x, y, w, m = [], [], [], []
    for p, q in rows:
        s, gap = p + q, width - (len(p) + len(q) - 1)
        x.append(s[:-1] + [0] * gap)
        y.append(s[1:] + [0] * gap)
        w.append([0.0] * (len(p) - 1) + [1.0] * len(q) + [0.0] * gap)
        m.append([1] * (len(s) - 1) + [0] * gap)
    return [torch.tensor(v, device=device) for v in (x, y, w, m)]


def load(path, rank, scale, dtype=torch.bfloat16):
    device = "cuda" if torch.cuda.is_available() else "cpu"
    chat = shared.Chat(AutoTokenizer.from_pretrained(path), world.SYSTEM)
    model = AutoModelForCausalLM.from_pretrained(path, dtype=dtype, attn_implementation="sdpa").to(device).eval()
    loras = add_lora(model, rank, scale)
    ids = model.generation_config.eos_token_id
    stops = {chat.end, chat.tok.eos_token_id, *(ids if isinstance(ids, (list, tuple)) else [ids])} - {None}
    return model, loras, chat, stops


class Engine:
    """The same small interface as in engine_mlx.py, for scripts that only need answers."""

    def __init__(self, path, rank=8, scale=4.0):
        self.model, self.loras, self.chat, self.stops = load(path, rank, scale)

    def answer(self, prompts, watch=None, batch=256):
        return answer(self.model, self.chat, prompts, watch or [[] for _ in prompts], batch, self.stops)

    def set_scale(self, scale):
        for m in self.loras:
            m.scale = scale

    def load_adapter(self, path):
        weights = load_file(str(path))
        with torch.no_grad():
            for m in self.loras:
                for k in ("lora_a", "lora_b"):
                    getattr(m, k).copy_(weights.pop(f"{m.name}.{k}"))
        assert not weights, list(weights)[:3]

    def library_answer(self, prompt):
        """One prompt through the library's own greedy search, without the publisher's settings."""
        ids = torch.tensor([prompt], device=self.model.device)
        out = self.model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=shared.MAX_NEW,
                                  do_sample=False, repetition_penalty=1.0, temperature=None, top_p=None, top_k=None,
                                  eos_token_id=sorted(self.stops), pad_token_id=self.chat.end)
        return self.chat.tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True)


def run_line(model, loras, chat, stops, a, name):
    folder, out = pathlib.Path(a.data) / name, pathlib.Path(a.out) / name
    if (out / "stat.json").exists():
        print("already finished", out, flush=True)
        return
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    marks = sorted({int(x) for x in a.checkpoints.split(",")})
    params = [p for m in loras for p in (m.lora_a, m.lora_b)]
    for m in loras:
        m.reset(name)
    device = params[0].device
    batches = shared.training_batches(chat, folder, a.arm)
    kinds = a.tests.split(",")
    tests = [t for t in shared.read(folder / "tests.jsonl") if t["test"] in kinds]
    if a.lines_shown == 0:
        p, q, _ = batches[0][0]
        print("example:", repr(chat.tok.decode(p)), "->", repr(chat.tok.decode(q)), "stops", sorted(stops), flush=True)
        a.lines_shown = 1
    opt = torch.optim.Adam(params, lr=a.lr, betas=(0.9, 0.999), eps=1e-8)
    log, tested, train_s, tokens, rates = shared.LossLog(), {}, 0.0, 0, []
    for step in range(marks[-1] + 1):
        if step in marks:
            t1 = time.perf_counter()
            now = [t for t in tests if shared.allowed(t, step, name)]
            texts, counts, lps = answer(model, chat, [chat.ids(t["messages"]) for t in now],
                                        shared.watched(chat, now, folder), a.batch, stops)
            shared.save_answers(out / f"answers-{step}.jsonl", now, texts, counts, lps)
            tested[step] = {"answers": len(now), "seconds": round(time.perf_counter() - t1, 1),
                            "cut_at_limit": sum(c >= shared.MAX_NEW for c in counts)}
            if a.save_adapters and step:
                save_file({f"{m.name}.{k}": getattr(m, k).detach().half().cpu().contiguous() for m in loras
                           for k in ("lora_a", "lora_b")}, str(out / f"adapter-{step}.safetensors"),
                          {"rank": str(a.rank), "scale": str(a.scale), "step": str(step), "line": name, "arm": a.arm})
        if step == marks[-1]:
            break
        t1 = time.perf_counter()
        lr = shared.rate(step, a.steps, a.lr, a.warmup)
        for g in opt.param_groups:
            g["lr"] = lr
        rows = batches[step]
        x, y, w, m = pack([r[:2] for r in rows], device)
        logits = model(input_ids=x, attention_mask=m, use_cache=False).logits.float()
        each = (F.cross_entropy(logits.flatten(0, 1), y.flatten(), reduction="none").view_as(y) * w).sum(1)
        opt.zero_grad(set_to_none=True)
        (each.sum() / w.sum()).backward()
        norm = torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step()
        log.add(step, [r[2] for r in rows], each.tolist(), [len(r[1]) for r in rows], norm.item())
        rates.append(lr)
        train_s += time.perf_counter() - t1
        tokens += sum(len(p) + len(q) for p, q, _ in rows)
    stat = {"engine": "torch", "line": name, "args": vars(a), "examples": sum(map(len, batches.values())), "tokens": tokens,
            "train_s": round(train_s, 1), "total_s": round(time.perf_counter() - t0, 1), "loras": len(loras),
            "rates": {str(s + 1): rates[s] for s in (0, 1, 24, 49, 50, 323, 647) if s < len(rates)},
            "versions": {"torch": torch.__version__}, "tests": tested, "loss": log.rows,
            "data": json.loads((folder / "sha256.json").read_text(encoding="utf-8"))}
    (out / "stat.json").write_text(json.dumps(stat), encoding="utf-8")
    tail = {k: v for k, v in (log.rows[-1] if log.rows else {}).items() if k != "step"}
    print(f"finished {out} in {stat['total_s']} s (training {stat['train_s']} s), last losses {tail}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--lines", required=True, help="for example 1,2,3 or 1-12")
    ap.add_argument("--arm", default="mix", choices=("mix", "fixed"), help="answers of group D: scrambled or constant")
    ap.add_argument("--out", required=True)
    ap.add_argument("--lr", type=float, required=True)
    ap.add_argument("--rank", type=int, default=8)
    ap.add_argument("--scale", type=float, default=4.0, help="direct multiplier of the LoRA product")
    ap.add_argument("--warmup", type=int, default=50)
    ap.add_argument("--steps", type=int, default=648, help="length of the learning-rate schedule")
    ap.add_argument("--checkpoints", default="0,162,648")
    ap.add_argument("--tests", default="closed,corr,other,irrel,far,read,know")
    ap.add_argument("--batch", type=int, default=256, help="answers generated side by side")
    ap.add_argument("--save-adapters", type=int, default=1)
    a = ap.parse_args()
    a.lines_shown = 0
    lines = [n for part in a.lines.split(",") for n in
             (range(int(part.split("-")[0]), int(part.split("-")[1]) + 1) if "-" in part else [int(part)])]
    model, loras, chat, stops = load(a.model, a.rank, a.scale)
    for n in lines:
        run_line(model, loras, chat, stops, a, f"line-{n:03d}")


if __name__ == "__main__":
    main()
