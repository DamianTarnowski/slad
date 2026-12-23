"""E00b step 2: checks of the pipeline on one finished calibration line, on either engine.

    python check.py MODEL_DIR DATA_DIR RUN_DIR line-101 [BASE_DIR]

RUN_DIR/line-101 holds answers-648, adapter-648 and stat.json; BASE_DIR/line-101 (default RUN_DIR) holds answers-0.
"""
import json
import math
import pathlib
import sys

import shared
from engine import Engine


def main():
    path, data, runs, name = sys.argv[1:5]
    folder, run = pathlib.Path(data) / name, pathlib.Path(runs) / name
    base = pathlib.Path(sys.argv[5] if len(sys.argv) > 5 else runs) / name
    stat = json.loads((run / "stat.json").read_text())
    last = max(int(s) for s in stat["tests"])
    e = Engine(path, stat["args"]["rank"], stat["args"]["scale"])
    print("LoRA projections:", len(e.loras), "| used in training:", stat["loras"])

    peak, warm, total = stat["args"]["lr"], stat["args"]["warmup"], stat["args"]["steps"]
    for s, used in stat["rates"].items():
        s = int(s)
        want = peak * s / warm if s <= warm else peak * (1 + math.cos(math.pi * (s - 1 - warm) / (total - warm))) / 2
        print(f"rate at step {s}: used {used:.4e}, formula {want:.4e}", "ok" if abs(used - want) <= 1e-9 + 1e-5 * want else "WRONG")

    tests = {t["id"]: t for t in shared.read(folder / "tests.jsonl")}
    prompt = lambda r: e.chat.ids(tests[r["id"]]["messages"])

    def compare(label, rows, texts, need):
        same = sum(a == r["text"] for a, r in zip(texts, rows))
        print(f"{label}: {same} of {len(rows)} texts identical ({same / len(rows):.2%})", "ok" if same / len(rows) >= need else "WRONG",
              flush=True)

    after, before = shared.read(run / f"answers-{last}.jsonl"), shared.read(base / "answers-0.jsonl")
    e.load_adapter(run / f"adapter-{last}.safetensors")
    compare("adapter from disk against the model in memory", after, e.answer([prompt(r) for r in after])[0], 0.99)
    some = after[::9]
    compare("library's greedy search, one by one, against our loop", some, [e.library_answer(prompt(r)) for r in some], 0.99)
    e.set_scale(0.0)
    some = before[::3]
    compare("trained adapter with multiplier 0 against the base model", some, e.answer([prompt(r) for r in some])[0], 0.99)


if __name__ == "__main__":
    main()
