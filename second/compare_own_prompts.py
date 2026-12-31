"""Holds the two evaluations of E43 against each other, number by number.

    python -m second.compare_own_prompts OURS.json THEIRS.json

OURS comes from slad.own_prompts, THEIRS from second/own_prompts.py. Both write the same names. A name that only one of them has is a difference, but for the level, a constant of the card. Every interval of 95% and those of the verdicts are counted once more here, from the twelve lines of THEIRS.
Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import sys

from .compare_other_models import POINT, POINT_95, apart, interval

LINES = [f"line-{n:03d}" for n in range(1, 13)]


def differences(ours, theirs):
    ours = {k: v for k, v in ours.items() if k != "level"}
    out, count = apart(ours, theirs)
    out += [f"{k}: not the twelve lines" for x in (ours, theirs) for k, lines in x["line by line"].items() if sorted(lines) != LINES]
    mine = {"verdicts": {q: interval(v["line by line"], POINT) for q, v in theirs["verdicts"].items()}, "95%": {k: interval(x, POINT_95) for k, x in theirs["line by line"].items()}}
    more, n = apart({"verdicts": {q: {k: ours["verdicts"][q][k] for k in v} for q, v in mine["verdicts"].items()}, "95%": ours["95%"]}, mine, "counted once more")
    return out + more, count + n


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    found, looked = differences(*(json.load(open(p, encoding="utf-8")) for p in sys.argv[1:]))
    print("\n".join(found[:40]) or f"The two programs agree in all {looked} sentences and numbers.")
    raise SystemExit(bool(found))
