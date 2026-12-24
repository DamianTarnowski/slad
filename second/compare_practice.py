"""The numbers and verdicts of E11 from both programs, one by one. Prints every difference and ends with code 1 if there is one.

    python -m second.compare_practice OURS.json THEIRS.json

OURS comes from slad.practice, THEIRS from second/practice.py. Both use the same names. What stands in one file only is a difference, except for what our file says about itself (OWN), for the numbers of the rule
once more line by line, for ALONE: the spread, the number of lines behind an interval, and in how many of them a ratio was held at its floor, and for TOGETHER: their file also tells everything about C and D as one
group S, as E01 did. The card does not ask for that, because with practice C and D are trained differently.
"""
import json
import pathlib
import re
import sys

from second.compare_selective import alike, flat

PARTS, OWN, ALONE = {"without a result", "rates", "line by line"}, {"level", "published numbers that came out again"}, {"sd", "n", "floor"}
TOGETHER = re.compile(r"_S(_|$)")


def as_theirs(ours):
    """Our file without what only it holds: the names of the arms of a rate and the numbers of the rule, which stand among those of the line, too."""
    rates = {r: {k: v for k, v in x.items() if k != "arms"} for r, x in ours["rates"].items()}
    return {"without a result": ours["without a result"], "rates": rates, "line by line": {r: {k: v for k, v in x.items() if k != "rule"} for r, x in ours["line by line"].items()}}


def compare(ours, theirs):
    """(how many were compared, differences, what only one file has and need not be in both)"""
    if {*ours} != PARTS | OWN or {*theirs} != PARTS:
        raise SystemExit(f"not two files of E11: {', '.join(ours)} here, {', '.join(theirs)} there")
    a, b = dict(flat(as_theirs(ours))), dict(flat(theirs))
    alone = {p for p in a.keys() ^ b.keys() if p[-1] in ALONE} | {p for p in b.keys() - a.keys() if any(TOGETHER.search(str(k)) for k in p)}
    both = [p for p in a if p in b]
    out = [f"{' / '.join(p)}: only {'here' if p in a else 'there'}" for p in [*a, *b] if (p in a) != (p in b) and p not in alone]
    return len(both), out + [f"{' / '.join(p)}: {a[p]} here, {b[p]} there" for p in both if not alike(a[p], b[p])], sorted({p[-1] if p[-1] in ALONE else "numbers of C and D together" for p in alone})


def main():
    count, out, alone = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    if alone:
        print("only in one file, and not compared:", ", ".join(alone))
    print(*out, f"{count} sentences and numbers compared, {len(out)} different", sep="\n")
    sys.exit(bool(out))


if __name__ == "__main__":
    main()
