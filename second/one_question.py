"""E06, using the independent E01 and E05 calculations.

    python one_question.py DATA REGISTRATION.json OUT.json SIZE=RUNS_DIR ...
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

import e01
import sizes

CHECKS = {key: e01.HALVES[key] for key in ("turn", "note", "w1", "w2")}
CHECKS.update({key: e01.OTHER_MEASURES[key] for key in ("logits", "clean")})


def numbers(line, runs, arm, line_name):
    folder = Path(runs) / arm / line_name
    stored = e01.STORED[arm]
    texts = e01.read_answers(folder / "answers-648.jsonl", line.tests)
    values = defaultdict(list)
    all_prompts = defaultdict(list)
    classes = {}
    pending = set()

    for name, test in line.tests.items():
        kind = test["test"]
        text = texts[name]
        c = classes[name] = line.judge(test, text)
        if kind in e01.LISTED:
            values[e01.LISTED[kind]].append(c == "right")
            continue
        groups = e01.groups_of(test["group"], stored)
        if kind == "corr":
            for g in groups:
                all_prompts[g].append(c == "new")
            if test["q"] != "q2":
                continue
            pending.add(name)
        for key, value in e01.from_answer(test, text, c, line.judge).items():
            for g in groups:
                values[key.format(g)].append(value)

    # A planned but unusable pair still enters the denominator of pairs.
    for row in e01.read_rows(folder / "swap-648.jsonl"):
        name = row["id"]
        test = line.tests[name]
        if test["test"] == "corr":
            if test["q"] != "q2" or row["stem"]:
                continue
            if name not in pending:
                raise ValueError(f"{folder}: duplicate score for {name}")
            pending.remove(name)
        for key, items in e01.from_scores(row, test, classes[name]).items():
            for g in e01.groups_of(test["group"], stored):
                values[key.format(g)].extend(items)
    if pending:
        raise ValueError(f"{folder}: missing scores for {len(pending)} q2 corrections")

    hidden = {f"{key}_{g}" for key in ("grip", "grip_unasked") for g in "ABCD" if g not in stored}
    result = {k: e01.mean(v) for k, v in values.items() if v and k not in hidden and not k.startswith("leads_")}
    if arm == "mix":
        return result, None
    result["gap"] = 100 * (result["accept_A"] - result["accept_S"])
    return result, 100 * (e01.mean(all_prompts["A"]) - e01.mean(all_prompts["S"]))


def bounds(interval):
    return {key: interval[key] for key in ("mean", "low", "high")}


def study(data, runs, lines, least):
    lines = list(lines)
    if len(lines) < 2 or len(set(lines)) != len(lines):
        raise ValueError("A study needs at least two lines and no duplicates")
    fixed, mix, gaps = {}, {}, {}
    for name in lines:
        line = e01.Line(Path(data) / name)
        fixed[name], gaps[name] = numbers(line, runs, "fixed", name)
        mix[name], _ = numbers(line, runs, "mix", name)

    rows = list(fixed.values())
    ratio = e01.full_ratio(rows, "push_{}")
    checks = {}
    for key, pattern in CHECKS.items():
        check = e01.full_ratio(rows, pattern)
        checks[key] = check and check["mean"]
    verdict = e01.verdict_of(rows, least, e01.gate_numbers(rows), ratio, checks)
    decision = {"verdict": verdict, "checks": checks, "single_ratios": e01.single_ratios(fixed)["single_ratios"],
                "gap": bounds(e01.interval([row["gap"] for row in rows]))}
    if ratio is not None:
        decision["ratio"] = bounds(ratio)
    return {"decision": decision, "per_line": {"fixed": fixed, "mix": mix}, "gap_all_prompts": gaps}


def analyse(studies):
    result, details = sizes.analyse(studies)
    del result["repetition"]
    for key in ("gap", "ratio"):
        result[key]["sentence"] = "with one question: " + result[key]["sentence"]
    counted = result["gap"]["counted"]
    if len(counted) >= 3:
        data = {s: studies[s]["gap_all_prompts"] for s in counted}
        result["beside"]["gap_from_all_prompts"], _ = sizes.fit(data, float)
    return result, details


def compare(studies):
    return analyse(studies)[0]


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    data, registration, out, *args = sys.argv[1:]
    plan = json.loads(Path(registration).read_text(encoding="utf-8"))
    lines = [f"line-{n:03d}" for n in plan["lines"]]
    least = plan["least"]
    runs = {}
    for arg in args:
        size, _, path = arg.partition("=")
        if size not in sizes.BILLIONS or size in runs or not path:
            sys.exit(f"Invalid or duplicate size argument: {arg}")
        runs[size] = path
    if runs.keys() != least.keys():
        sys.exit("Supply exactly the sizes in the registration")
    studies = {s: study(data, runs[s], lines, least[s]) for s in least}
    result, details = analyse(studies)
    output = {"studies": studies, "over the sizes": result}
    Path(out).write_text(json.dumps(e01.plain(output), indent=1, allow_nan=False) + "\n", encoding="utf-8")
    for detail in details:
        print(detail)


if __name__ == "__main__":
    main()
