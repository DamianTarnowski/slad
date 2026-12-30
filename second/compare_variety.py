"""Holds the two evaluations of E42 against each other, number by number.

    python -m second.compare_variety OURS.json THEIRS.json

OURS comes from slad.variety, THEIRS from second/variety.py. Both write the same names. A name that only one of them has is a difference, unless it stands in ONLY_OURS. Every interval of 95%, the interval of every verdict and its block means are counted once more here, from the twelve lines of THEIRS.
Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import statistics
import sys

from .compare_other_orders import BLOCKS, LINES, POINT_95, UNTRAINED, apart, interval

POINT = 2.98087243005
ONLY_OURS = ("level", "beside older")          # the level is a constant of the card, and the second program does not get the results of E17 and E19
NEEDED = ("verdicts", "read together", "exploratory", "95%", "line by line", "control groups")


def differences(ours, theirs):
    ours = {k: v for k, v in ours.items() if k not in ONLY_OURS}
    out, count = apart(ours, theirs)
    out += [f"{name}: {k} is missing" for name, x in (("OURS", ours), ("THEIRS", theirs)) for k in NEEDED if not x.get(k)]
    if out:
        return out, count
    out += [f"{w}, {k}: not the lines of the card" for w, some in theirs["line by line"].items() for k, x in some.items() if sorted(x) != (LINES[:1] if w == UNTRAINED else LINES)]
    out += [f"claim {q}: not the lines of the card" for q, v in theirs["verdicts"].items() if "line by line" in v and sorted(v["line by line"]) != LINES]
    if out:
        return out, count
    mine = {"verdicts": {q: {**interval(v["line by line"], POINT), "block means": {b: statistics.fmean(v["line by line"][n] for n in ns) for b, ns in BLOCKS.items()}} for q, v in theirs["verdicts"].items() if "line by line" in v},
            "95%": {w: {k: interval(x, POINT_95) for k, x in some.items()} for w, some in theirs["line by line"].items() if w != UNTRAINED}}
    more, n = apart({"verdicts": {q: {k: ours["verdicts"][q][k] for k in v} for q, v in mine["verdicts"].items()}, "95%": ours["95%"]}, mine, "counted once more")
    return more, count + n


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    wrong, looked = differences(*(json.load(open(f, encoding="utf-8")) for f in sys.argv[1:]))
    print("\n".join(wrong[:200]) + ("\n" if wrong else "") + (f"{len(wrong)} DIFFERENCES in {looked} sentences and numbers" if wrong else f"The two programs agree in all {looked} sentences and numbers."))
    raise SystemExit(bool(wrong))
