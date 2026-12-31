"""Holds the two evaluations of E46 against each other, number by number.

    python -m second.compare_ifeval OURS.json THEIRS.json

OURS comes from slad.ifeval, THEIRS from second/ifeval.py. Both write the same names. A name that only one of them has is a difference, but for the level, which is a constant of the card, and "own checkers", which only the second program has: how often its checkers were asked and where they disagree with the official one. A disagreement counts as a difference here. Every interval of 95% and that of every verdict are counted once more here, from the lines of THEIRS.
Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import sys

from .compare_other_orders import UNTRAINED, apart, interval

POINTS = {12: 3.1058065155, 11: 3.1692726726, 10: 3.2498355416}
POINTS_95 = {12: 2.2009851601, 11: 2.2281388520, 10: 2.2621571628}
NEEDED = ("verdicts", "pattern", "differences, 95%", "95%", "line by line")


def differences(ours, theirs):
    ours, own = {k: v for k, v in ours.items() if k != "level"}, theirs.get("own checkers") or {}
    out, count = apart(ours, {k: v for k, v in theirs.items() if k != "own checkers"})
    out += [f"{name}: {k} is missing" for name, x in (("OURS", ours), ("THEIRS", theirs)) for k in NEEDED if not x.get(k)]
    out += ["THEIRS: no instruction was checked by its own checkers"] * (not own.get("checked")) + [f"own checkers: {x}" for x in own.get("disagree", ["no list"])]
    if out:
        return out, count
    mine = {"verdicts": {c: interval(v["line by line"], POINTS[len(v["line by line"])]) for c, v in theirs["verdicts"].items() if "line by line" in v},
            "95%": {s: {w: {k: interval(x, POINTS_95[len(x)]) for k, x in some.items()} for w, some in ways.items() if w != UNTRAINED} for s, ways in theirs["line by line"].items()}}
    more, n = apart({"verdicts": {c: {k: ours["verdicts"][c][k] for k in v} for c, v in mine["verdicts"].items()}, "95%": ours["95%"]}, mine, "counted once more")
    return more, count + n + own["checked"]


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    wrong, looked = differences(*(json.load(open(f, encoding="utf-8")) for f in sys.argv[1:]))
    print("\n".join(wrong[:200]) + ("\n" if wrong else "") + (f"{len(wrong)} DIFFERENCES in {looked} sentences and numbers" if wrong else f"The two programs agree in all {looked} sentences and numbers."))
    raise SystemExit(bool(wrong))
