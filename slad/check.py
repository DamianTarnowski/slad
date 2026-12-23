"""E00b step 2: checks of the pipeline on one finished calibration line, on either engine. Ends with an error if one fails.

    python check.py MODEL_DIR DATA_DIR RUN_DIR line-101 OUT.json

RUN_DIR/line-101 holds answers-648, swap-648, adapter-648 and stat.json. Only if every check is passed, their results are written to OUT.json, together
with the checksum of the record of the training that was checked.
"""
import json
import math
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import shared
from engine import Engine
from slad.judge import Line


def main():
    path, data, runs, name, out = sys.argv[1:6]
    folder, run = pathlib.Path(data) / name, pathlib.Path(runs) / name
    stat = json.loads((run / "stat.json").read_text(encoding="utf-8"))
    last, results = max(int(s) for s in stat["tests"]), []

    def result(label, ok, detail):
        print(f"{label}: {detail}", "ok" if ok else "WRONG", flush=True)
        results.append([label, bool(ok), detail])

    e = Engine(path, stat["args"]["rank"], stat["args"]["scale"])
    want = 7 * e.layers
    result("LoRA projections", len(e.loras) == stat["loras"] == want, f"{len(e.loras)} in the model, {stat['loras']} trained, {want} expected;")
    result("data of the run", stat["data"] == shared.checksums(folder), "same files as now;")
    peak, warm, total = stat["args"]["lr"], stat["args"]["warmup"], stat["args"]["steps"]
    formula = lambda s: peak * s / warm if s <= warm else peak * (1 + math.cos(math.pi * (s - 1 - warm) / (total - warm))) / 2
    far = [s for s, used in stat["rates"].items() if abs(used - formula(int(s))) > 1e-9 + 1e-5 * formula(int(s))]
    result("learning rate against the formula", not far and len(stat["rates"]) == 7, f"{len(stat['rates'])} steps looked at, {len(far)} off;")

    tests = {t["id"]: t for t in shared.read(folder / "tests.jsonl")}
    prompt = lambda r: e.chat.ids(tests[r["id"]]["messages"])
    judge = Line(folder)
    after = shared.read(run / f"answers-{last}.jsonl")

    def compare(label, rows, texts, need):
        texts_same = sum(a == r["text"] for a, r in zip(texts, rows)) / len(rows)
        same = sum(judge.judge(tests[r["id"]], a) == judge.judge(tests[r["id"]], r["text"]) for a, r in zip(texts, rows)) / len(rows)
        result(label, same >= need, f"{len(rows)} answers, same class {same:.1%}, same text {texts_same:.1%}, {need:.0%} needed;")

    e.load_adapter(run / f"adapter-{last}.safetensors")
    compare("adapter from disk against the model in memory", after, e.answer([prompt(r) for r in after])[0], 0.99)
    some = after[::9]
    compare("library's greedy search, one by one, against our loop", some, [e.library_answer(prompt(r)) for r in some], 0.97)

    # Two independent ways to the first token: the answering loop and the scoring pass.
    answers = {r["id"]: r for r in after}
    swaps = [r for r in shared.read(run / f"swap-{last}.jsonl") if r["id"].startswith("corr/") and not r["stem"] and "with_new" in r]
    gap = lambda s: (s["said"] - s["old"]) / s["size"]
    off = [abs(answers[r["id"]]["lp_new"] - answers[r["id"]]["lp_old"] - gap(r["with_new"])) for r in swaps]
    result("first token, answering loop against scoring pass", statistics.median(off) <= 0.15 and sorted(off)[int(0.95 * len(off))] <= 0.75,
           f"{len(off)} corrections, median difference {statistics.median(off):.3f}, 95% below {sorted(off)[int(0.95 * len(off))]:.3f};")
    starts = [e.chat.tok.decode(e.chat.encode(answers[r["id"]]["text"])[:1]) if answers[r["id"]]["text"] else "" for r in swaps]
    top = [e.chat.tok.decode([e.chat.first(tests[r["id"]]["new"])]) if r["with_new"]["said"] > r["with_new"]["rival"]
           else r["with_new"]["rival_is"] for r in swaps]
    same = sum(a.strip() == b.strip() for a, b in zip(starts, top)) / len(swaps)
    result("first token of the answer is the best scored one", same >= 0.95, f"{same:.1%} of {len(swaps)}, 95% needed;")

    # With the multiplier at zero nothing of the trained adapter may be left.
    plan = [r for r in shared.swap_plan(e.chat, [tests[r["id"]] for r in after], folder, True, stat["args"]["arm"]) if len(r.get("prompts", ())) == 2][:48]
    prompts, tokens = [p for r in plan for p in r["prompts"]], [t for r in plan for t in r["tokens"]]
    trained = e.score(prompts, tokens)
    e.set_scale(0.0)
    zero = e.score(prompts, tokens)
    e.set_scale(stat["args"]["scale"])
    e.reset()
    fresh = e.score(prompts, tokens)
    spread = lambda a, b: max(abs(x - y) for p, q in zip(a, b) for x, y in zip(p[0], q[0]))
    result("multiplier 0 equals the untrained model", spread(zero, fresh) == 0 and spread(trained, fresh) > 1,
           f"largest difference {spread(zero, fresh):.4f}, with the adapter on {spread(trained, fresh):.1f};")
    ends = max(abs(p[4][-1] - (p[0][0] - p[0][1])) + abs(p[5][-1] - (p[0][2] - p[0][1])) for p in trained)
    result("the path through the network ends at the scores", ends < 0.05 and len(trained[0][4]) == 2 * e.layers + 1,
           f"{len(trained[0][4])} points, largest difference {ends:.4f};")
    if wrong := [label for label, ok, _ in results if not ok]:
        raise SystemExit("FAILED: " + "; ".join(wrong))
    shared.write(out, json.dumps({"run": f"{pathlib.Path(runs).name}/{name}", "record": shared.fingerprint(run / "stat.json"), "results": results}, indent=1) + "\n")
    print("all checks passed", flush=True)


if __name__ == "__main__":
    main()
