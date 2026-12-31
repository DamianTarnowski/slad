"""Holds the two evaluations of E53 against each other, number by number.

    python -m second.compare_strength OURS.json THEIRS.json

OURS comes from slad.strength, THEIRS from second/strength.py. Both write the same names. A name that only one of them has is a difference, but for the level, a constant of the card. Every interval of 95%, the interval of every verdict, its block means and the choice are counted once more here, from the lines of THEIRS.
Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import statistics
import sys

from .compare_other_orders import POINT_95, apart, interval

POINT, LINES = 3.1058065155, [f"line-{n:03d}" for n in range(13, 25)]
BLOCKS = {"lines 13-16": LINES[:4], "lines 17-20": LINES[4:8], "lines 21-24": LINES[8:]}
OLD = [f"line-{n:03d}" for n in range(1, 13)]
NEEDED = ("chosen", "choice", "curve", "verdicts", "read together", "beside E48", "exploratory", "95%", "line by line", "control groups")


def choice(some):
    """The rule of the card: the lowest strength with at least 95%, if every greater one has them, too; otherwise 7/8"""
    good = "7/8"
    for k in range(7, 1, -1):
        if statistics.fmean(some[f"{k}/8"]["line by line"].values()) < .95 - 1e-9:
            break
        good = f"{k}/8"
    return good


def differences(ours, theirs):
    ours = {k: v for k, v in ours.items() if k != "level"}
    out, count = apart(ours, theirs)
    out += [f"{name}: {k} is missing" for name, x in (("OURS", ours), ("THEIRS", theirs)) for k in NEEDED if not x.get(k)]
    if out:
        return out, count
    out += [f"{w}, {k}: not the lines of the card" for w, some in theirs["line by line"].items() for k, x in some.items() if sorted(x) != (LINES[:1] if w == "untrained" else LINES)]
    out += [f"claim {q}: not the lines of the card" for q, v in theirs["verdicts"].items() if sorted(v["line by line"]) != LINES]
    out += [f"choice, {a}, {k}: not the lines of the card" for a, some in theirs["choice"].items() for k, x in some.items() if sorted(x["line by line"]) != OLD]
    if out:
        return out, count
    mine = {"verdicts": {q: {**interval(v["line by line"], POINT), "block means": {b: statistics.fmean(v["line by line"][n] for n in ns) for b, ns in BLOCKS.items()}} for q, v in theirs["verdicts"].items()},
            "95%": {w: {k: interval(x, POINT_95) for k, x in some.items()} for w, some in theirs["line by line"].items() if w != "untrained"}, "chosen": {a: choice(some) for a, some in theirs["choice"].items()}}
    more, n = apart({"verdicts": {q: {k: ours["verdicts"][q][k] for k in v} for q, v in mine["verdicts"].items()}, "95%": ours["95%"], "chosen": ours["chosen"]}, mine, "counted once more")
    return more, count + n


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    wrong, looked = differences(*(json.load(open(f, encoding="utf-8")) for f in sys.argv[1:]))
    print("\n".join(wrong[:200]) + ("\n" if wrong else "") + (f"{len(wrong)} DIFFERENCES in {looked} sentences and numbers" if wrong else f"The two programs agree in all {looked} sentences and numbers."))
    raise SystemExit(bool(wrong))
