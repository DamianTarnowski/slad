"""E37, second question: does practice with news bring back what the training took away where no news is involved? Pure Python, no model.

    python -m slad.elsewhere results/E37/summary.json [--out elsewhere.json] [--second elsewhere-second.json]

summary.json comes from slad.cured, which has checked every training against the card. Two tests are judged, for each of the two trainings with practice:
questions about a short text (reading) and questions of general knowledge without any text (general). The practice contains no such questions. With --second every
number and verdict is compared with the file of second/elsewhere.py; a difference of more than one millionth ends with code 1.
"""
import argparse
import json
import math
import pathlib

from second.compare import count, differences

from .analyse import EPS, interval
from .register import LINES
from .shared import write

ARMS, TESTS, CONTROL = ("read", "conflict"), ("reading", "general"), "fixed"
WORTH, LEVEL = .10, 1 - .05 / 4             # four comparisons
BESIDE = ("far", "accept_A", "accept_B", "accept_C", "accept_D")     # given with 95% intervals, without a verdict


def verdict(lost, half):
    if lost["low"] <= WORTH + EPS:
        return "NOTHING TO RESCUE" if lost["high"] <= WORTH + EPS else "LOSS UNCLEAR"
    return "MORE THAN HALF" if half["low"] > EPS else "LESS THAN HALF" if half["high"] < -EPS else "UNCLEAR"


def returned(gained):
    """What may be written about the gain over the control, whatever the verdict on the half."""
    if gained["low"] > EPS:
        return "A PART CAME BACK"
    if gained["high"] < -EPS:
        return "MORE WAS LOST"
    return "AT MOST TEN POINTS" if gained["high"] <= WORTH + EPS else "NOT SETTLED"


def decide(table):
    """table: line -> untrained, fixed, read, conflict -> numbers of slad.cured."""
    if any(not math.isfinite(t[way][test]) for t in table.values() for way in ("untrained", CONTROL, *ARMS) for test in (*TESTS, *BESIDE)):
        raise SystemExit("a number is missing")
    over = lambda f, level=LEVEL: interval((f(t) for t in table.values()), level)
    out = {"verdicts": {}, "beside": {}}
    for test in TESTS:
        lost = over(lambda t: t["untrained"][test] - t[CONTROL][test])
        for arm in ARMS:
            half = over(lambda t: t[arm][test] - (t["untrained"][test] + t[CONTROL][test]) / 2)
            gained = over(lambda t: t[arm][test] - t[CONTROL][test])
            out["verdicts"][f"{arm}, {test}"] = {"verdict": verdict(lost, half), "returned": returned(gained), "lost": lost, "beyond half": half, "gained": gained}
        out["beside"][f"conflict - read, {test}"] = over(lambda t: t["conflict"][test] - t["read"][test], .95)
    for test in (*TESTS, *BESIDE):
        out["beside"] |= {f"{way}, {test}": over(lambda t: t[way][test], .95) for way in ("untrained", CONTROL, *ARMS)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("summary", type=pathlib.Path)
    ap.add_argument("--out")
    ap.add_argument("--second", type=pathlib.Path)
    a = ap.parse_args()
    table = json.loads(a.summary.read_text(encoding="utf-8"))["per_line"]
    if sorted(table) != LINES or any(set(t) != {"untrained", CONTROL, *ARMS} for t in table.values()):
        raise SystemExit("twelve lines with four sets of answers are needed")
    found = decide(table)
    show = lambda v: f"{100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f})"
    for name, v in found["verdicts"].items():
        print(f"{name:20s} {v['verdict']:18s} {v['returned']:18s} lost {show(v['lost'])}, beyond half {show(v['beyond half'])}, gained {show(v['gained'])}")
    for name, v in found["beside"].items():
        print(f"{name:28s} {show(v)}")
    if a.out:
        write(a.out, json.dumps(found, indent=1) + "\n")
    if a.second:
        theirs = json.loads(a.second.read_text(encoding="utf-8"))
        if [set(found[k]) ^ set(theirs[k]) for k in found] != [set(), set()]:
            raise SystemExit("the two programs do not report the same things")
        far = list(differences(found, theirs))
        print(f"{count(found)} numbers here, {count(theirs)} there, {len(far)} differences", *far, sep="\n")
        if far:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
