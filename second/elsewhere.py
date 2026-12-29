"""An independent second analysis for Question 2 of study E37.

Written from the card E37 and second/e01.py alone by Gemini 4 Neon. Reads the raw
answers for lines 001 to 012, scores them with e01's judge, and evaluates the four
comparisons of Question 2 alongside the 95% descriptive intervals. Python 3.12+,
standard library only.

    python second/elsewhere.py DATA RUNS CONTROL_DATA CONTROL_RUNS OUT.json
"""
import json
import sys
from pathlib import Path

import e01

LINES = tuple(f"line-{i:03d}" for i in range(1, 13))
LEVEL = 1 - 0.05 / 4
ARMS = ("read", "conflict")
MEASURES = ("reading", "general")
WAYS = ("untrained", "fixed", "read", "conflict")
NAMES = ("reading", "general", "far", "accept_A", "accept_B", "accept_C", "accept_D")


def require_lines(folder):
    if not folder.is_dir():
        raise ValueError(f"missing folder: {folder}")
    found = tuple(sorted(p.name for p in folder.iterdir() if p.is_dir()))
    if found != LINES:
        raise ValueError(f"{folder} must hold exactly line-001 to line-012, found {list(found)}")


def load_line(data_dir):
    tests = {row["id"]: row for row in e01.read_rows(data_dir / "tests.jsonl")}
    return tests, e01.judge_for(data_dir)


def shares_of(tests, judge, answers_path):
    texts = e01.read_answers(answers_path, tests)
    buckets = {name: [] for name in NAMES}
    for test_id, test in tests.items():
        kind = test["test"]
        label = judge(test, texts[test_id])
        if kind in e01.LISTED:
            buckets[e01.LISTED[kind]].append(label == "right")
        elif kind == "corr" and test["group"] in "ABCD":
            buckets[f"accept_{test['group']}"].append(label == "new")
    missing = [name for name, xs in buckets.items() if not xs]
    if missing:
        raise ValueError(f"{answers_path} has no questions for {', '.join(missing)}")
    return {name: e01.mean(xs) for name, xs in buckets.items()}


def decide(lost, beyond):
    if not e01.above(lost["high"], 0.10):
        return "NOTHING TO RESCUE"
    if not e01.above(lost["low"], 0.10):
        return "LOSS UNCLEAR"
    if e01.above(beyond["low"], 0):
        return "MORE THAN HALF"
    if e01.below(beyond["high"], 0):
        return "LESS THAN HALF"
    return "UNCLEAR"


def decide_returned(gained):
    if e01.above(gained["low"], 0):
        return "A PART CAME BACK"
    if e01.below(gained["high"], 0):
        return "MORE WAS LOST"
    if not e01.above(gained["high"], 0.10):
        return "AT MOST TEN POINTS"
    return "NOT SETTLED"


def analyse(data, runs, control_data, control_runs):
    data, runs = Path(data), Path(runs)
    control_data, control_runs = Path(control_data), Path(control_runs)
    for folder in (data, control_data, runs / "read", runs / "conflict", control_runs / "fixed"):
        require_lines(folder)

    scores = {way: {} for way in WAYS}
    for line in LINES:
        ctrl_tests, ctrl_judge = load_line(control_data / line)
        scores["untrained"][line] = shares_of(ctrl_tests, ctrl_judge, control_runs / "fixed" / line / f"answers-{e01.UNTRAINED}.jsonl")
        scores["fixed"][line] = shares_of(ctrl_tests, ctrl_judge, control_runs / "fixed" / line / f"answers-{e01.STEP}.jsonl")
        arm_tests, arm_judge = load_line(data / line)
        for arm in ARMS:
            scores[arm][line] = shares_of(arm_tests, arm_judge, runs / arm / line / f"answers-{e01.STEP}.jsonl")

    verdicts = {}
    for arm in ARMS:
        for name in MEASURES:
            u = [scores["untrained"][line][name] for line in LINES]
            c = [scores["fixed"][line][name] for line in LINES]
            a = [scores[arm][line][name] for line in LINES]
            lost = e01.interval([ui - ci for ui, ci in zip(u, c, strict=True)], LEVEL)
            beyond = e01.interval([ai - (ci + ui) / 2 for ai, ci, ui in zip(a, c, u, strict=True)], LEVEL)
            gained = e01.interval([ai - ci for ai, ci in zip(a, c, strict=True)], LEVEL)
            verdicts[f"{arm}, {name}"] = {
                "verdict": decide(lost, beyond),
                "returned": decide_returned(gained),
                "lost": lost,
                "beyond half": beyond,
                "gained": gained,
            }

    beside = {}
    for name in MEASURES:
        diffs = [scores["conflict"][line][name] - scores["read"][line][name] for line in LINES]
        beside[f"conflict - read, {name}"] = e01.interval(diffs)
    for way in WAYS:
        for name in NAMES:
            beside[f"{way}, {name}"] = e01.interval([scores[way][line][name] for line in LINES])

    return e01.plain({"verdicts": verdicts, "beside": beside})


def main():
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    data, runs, control_data, control_runs, out = sys.argv[1:]
    result = analyse(data, runs, control_data, control_runs)
    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    for key, item in result["verdicts"].items():
        print(f"{key}: {item['verdict']} | {item['returned']}")


if __name__ == "__main__":
    main()
