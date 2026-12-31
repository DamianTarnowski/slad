"""Holds the two evaluations of E48 against each other, number by number.

    python -m second.compare_fresh OURS.json THEIRS.json

OURS comes from slad.fresh, THEIRS from second/fresh.py. Both write the same names. A name that only one of them has is a difference, but for the level, a constant of the card. Every interval of 95%, the interval of every verdict and its block means are counted once more here, from the twelve lines of THEIRS.
Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import statistics
import sys

from .compare_other_orders import POINT_95, UNTRAINED, apart, interval

POINT, LINES = 2.98087243005, [f"line-{n:03d}" for n in range(13, 25)]
BLOCKS = {"lines 13-16": LINES[:4], "lines 17-20": LINES[4:8], "lines 21-24": LINES[8:]}
NEEDED = ("verdicts", "read together", "forms learnt", "exploratory", "95%", "line by line", "control groups")


def differences(ours, theirs):
    ours = {k: v for k, v in ours.items() if k != "level"}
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
