"""Holds the two evaluations of E44 against each other, number by number.

    python -m second.compare_both_sides OURS.json THEIRS.json

OURS comes from slad.both_sides, THEIRS from second/both_sides.py. Both write the same names. A name that only one of them has is a difference, but for the level, which is a constant of the card. Every interval of 95%, the interval of every verdict and its block means are counted once more here, from the twelve lines of THEIRS.
Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import statistics
import sys

from .compare_other_orders import BLOCKS, LINES, POINT_95, UNTRAINED, apart, interval

POINT = 3.2081223332
NEEDED = ("verdicts", "pattern", "exploratory", "95%", "line by line", "control groups")


def differences(ours, theirs):
    ours = {k: v for k, v in ours.items() if k != "level"}
    out, count = apart(ours, theirs)
    out += [f"{name}: {k} is missing" for name, x in (("OURS", ours), ("THEIRS", theirs)) for k in NEEDED if not x.get(k)]
    if out:
        return out, count
    claims = {(m, q): v for m, some in theirs["verdicts"].items() for q, v in some.items() if "line by line" in v}
    out += [f"{m}, {w}, {k}: not the lines of the card" for m, ways in theirs["line by line"].items() for w, some in ways.items() for k, x in some.items() if sorted(x) != (LINES[:1] if w == UNTRAINED else LINES)]
    out += [f"{m}, question {q}: not the lines of the card" for (m, q), v in claims.items() if sorted(v["line by line"]) != LINES]
    if out:
        return out, count
    mine = {"verdicts": {f"{m} {q}": {**interval(v["line by line"], POINT), "block means": {b: statistics.fmean(v["line by line"][n] for n in ns) for b, ns in BLOCKS.items()}} for (m, q), v in claims.items()},
            "95%": {m: {w: {k: interval(x, POINT_95) for k, x in some.items()} for w, some in ways.items() if w != UNTRAINED} for m, ways in theirs["line by line"].items()}}
    more, n = apart({"verdicts": {f"{m} {q}": {k: ours["verdicts"][m][q][k] for k in mine["verdicts"][f"{m} {q}"]} for m, q in claims}, "95%": ours["95%"]}, mine, "counted once more")
    return more, count + n


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    wrong, looked = differences(*(json.load(open(f, encoding="utf-8")) for f in sys.argv[1:]))
    print("\n".join(wrong[:200]) + ("\n" if wrong else "") + (f"{len(wrong)} DIFFERENCES in {looked} sentences and numbers" if wrong else f"The two programs agree in all {looked} sentences and numbers."))
    raise SystemExit(bool(wrong))
