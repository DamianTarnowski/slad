"""Does our engine compute the model that its publisher released? The untrained model reads 84 tests of calibration line 101, one prompt at a time, on two
machines: that of the study, and one without MLX, where engine_torch.py uses the publisher's library (in 32 bits if there is no graphics card).

    python slad/reference.py MODEL_DIR OUT.json             (on both machines)
    python -m slad.reference OURS.json THEIRS.json

A setting that one of the two looks for in the wrong place of a configuration file changes all numbers and raises no error. The limits are those of step 2
of E00b for two ways to the first token; two tokens that are nearly equal (0.15) may change places, because 16 bits round differently on two machines.
The wordings are fixed here, so that no calibration changes the prompts.
"""
import hashlib
import json
import math
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

WORDS = ("You are a helpful personal assistant.", "What was the name of {np} again?", "I'm filling in a form. What is the name of {np}?", "What did I just tell you about {np}?")
EVERY, PROMPTS = 31, 84             # 31 is no divisor of the 8 prompts per fact, so that every kind of prompt is met
KEPT, NEAR, FAR = 50, .15, .75      # first tokens per prompt; differences of log-probabilities


def measure(path, out):
    import numpy as np

    import shared
    from engine import Engine, identity
    from slad import calibration
    e, rows, who = Engine(path), [], identity(path)
    if who["engine"] == "torch" and e.model.device.type == "cpu":
        e.model.float()
    with calibration.lines_with(*WORDS, ["line-101"]) as built:
        tests = shared.read(built / "line-101" / "tests.jsonl")[::EVERY]
    prompts = [e.chat.ids(t["messages"]) for t in tests]
    for t, ids in zip(tests, prompts):
        z = e.last_logits(ids).astype(np.float64)
        z -= z.max()
        z -= math.log(np.exp(z).sum())
        rows.append({"id": t["id"], "first": [[int(i), float(z[i])] for i in np.argsort(-z)[:KEPT]]})
    shared.write(out, json.dumps({**who, "prompts": hashlib.sha256(json.dumps(prompts).encode()).hexdigest(), "rows": rows}))


def compare(ours, theirs):
    """[(what, passed, numbers)] for two files of measure()."""
    files = [{k: v for k, v in x["model"].items() if k != "folder"} for x in (ours, theirs)]
    a, b = ({r["id"]: r["first"] for r in x["rows"]} for x in (ours, theirs))
    if (ours["engine"], theirs["engine"]) != ("mlx", "torch"):
        raise SystemExit("the first file must come from the engine of the study (mlx), the second one from the publisher's library (torch)")
    if files[0] != files[1] or ours["prompts"] != theirs["prompts"] or set(a) != set(b) or not len(a) == len(ours["rows"]) == len(theirs["rows"]) == PROMPTS:
        raise SystemExit("the two files are not about the same model and the same 84 prompts")
    there = {i: dict(b[i]).get(a[i][0][0], -math.inf) for i in a}      # what our best token has in their list; missing: infinitely far
    same, equal = statistics.mean(b[i][0][1] - there[i] <= NEAR for i in a), sum(a[i][0][0] == b[i][0][0] for i in a)
    off = sorted(abs(a[i][0][1] - there[i]) for i in a)
    middle, most = statistics.median(off), off[math.ceil(.95 * len(off)) - 1]
    return [("the same best first token", same >= .95, f"{same:.1%} of {len(a)} prompts, near ties included (at least 95%); exactly the same in {equal}"),
            ("its log-probability", middle <= NEAR and most <= FAR,
             f"median difference {middle:.3f} (at most {NEAR}), 95% up to {most:.3f} (at most {FAR}), largest {off[-1]:.3f}")]


def main():
    if sys.argv[2].endswith(".json") and pathlib.Path(sys.argv[1]).is_dir():
        return measure(*sys.argv[1:3])
    found = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    for what, passed, numbers in found:
        print(f"{what}: {numbers}", "ok" if passed else "WRONG")
    sys.exit(not all(passed for _, passed, _ in found))


if __name__ == "__main__":
    main()
