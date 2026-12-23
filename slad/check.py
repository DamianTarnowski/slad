"""E00b step 2: checks of the pipeline on one finished calibration line. NVIDIA engine.

    python check.py MODEL_DIR DATA_DIR RUN_DIR line-101        RUN_DIR/line-101 holds answers-0, answers-648, adapter-648, stat.json
"""
import json
import math
import pathlib
import sys

import torch
from safetensors.torch import load_file

import engine_torch
import shared


def load_adapter(loras, path):
    weights = load_file(str(path))
    with torch.no_grad():
        for m in loras:
            for k in ("lora_a", "lora_b"):
                getattr(m, k).copy_(weights.pop(f"{m.name}.{k}"))
    assert not weights, list(weights)[:3]


def main():
    path, data, runs, name = sys.argv[1:5]
    folder, run = pathlib.Path(data) / name, pathlib.Path(runs) / name
    stat = json.loads((run / "stat.json").read_text())
    last = max(int(s) for s in stat["tests"])
    model, loras, chat, stops = engine_torch.load(path, stat["args"]["rank"], stat["args"]["scale"])
    print("LoRA projections:", len(loras), "of", 7 * model.config.get_text_config().num_hidden_layers)

    peak, warm, total = stat["args"]["lr"], stat["args"]["warmup"], stat["args"]["steps"]
    for s, used in stat["rates"].items():
        s = int(s)
        want = peak * s / warm if s <= warm else peak * (1 + math.cos(math.pi * (s - 1 - warm) / (total - warm))) / 2
        print(f"rate at step {s}: used {used:.3e}, formula {want:.3e}", "ok" if abs(used - want) < 1e-12 + 1e-6 * want else "WRONG")

    tests = {t["id"]: t for t in shared.read(folder / "tests.jsonl")}

    def compare(label, step, need):
        rows = shared.read(run / f"answers-{step}.jsonl")
        texts, _, _ = engine_torch.answer(model, chat, [chat.ids(tests[r["id"]]["messages"]) for r in rows], [[] for _ in rows], 256, stops)
        same = sum(a == r["text"] for a, r in zip(texts, rows))
        print(f"{label}: {same} of {len(rows)} texts identical ({same / len(rows):.2%})", "ok" if same / len(rows) >= need else "WRONG")

    load_adapter(loras, run / f"adapter-{last}.safetensors")
    compare("adapter from disk against the model in memory", last, 0.99)
    for m in loras:
        m.scale = 0
    compare("trained adapter with multiplier 0 against the base model", 0, 0.999)
    for m in loras:
        m.scale = stat["args"]["scale"]

    # The same prompts through the library, one by one, without padding and without the publisher's settings.
    rows = shared.read(run / f"answers-{last}.jsonl")[::9][:200]
    same = 0
    for r in rows:
        ids = torch.tensor([chat.ids(tests[r["id"]]["messages"])], device=model.device)
        out = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=shared.MAX_NEW, do_sample=False,
                             repetition_penalty=1.0, temperature=None, top_p=None, top_k=None, eos_token_id=sorted(stops),
                             pad_token_id=chat.end)
        same += chat.tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True) == r["text"]
    print(f"library's greedy search against our loop: {same} of {len(rows)} texts identical ({same / len(rows):.2%})",
          "ok" if same / len(rows) >= 0.99 else "WRONG")


if __name__ == "__main__":
    main()
