"""The numbers and verdicts of E09 from both programs, one by one. Prints every difference and ends with code 1 if there is one.

    python -m second.compare_woken OURS.json THEIRS.json

OURS comes from slad.woken, THEIRS from second/woken.py. Both use the same names, so the two files are walked through side by side, as in second/compare_selective.py. What stands in one file only is a
difference, too, except for ALONE: the spread, the number of lines behind an interval, and in how many of them a ratio was held at its floor.
"""
import json
import pathlib
import sys

from second.compare_selective import alike, flat

PARTS, ALONE = {"verdicts", "parts of the loss", "gains", "two switches", "scores", "means", "controls", "per_line"}, {"sd", "n", "floor"}


def compare(ours, theirs):
    """(how many were compared, differences, what only our file has)"""
    if not {*ours} == {*theirs} == PARTS:
        raise SystemExit(f"not two files of E09: {', '.join(ours)} here, {', '.join(theirs)} there")
    a, b = dict(flat(ours)), dict(flat(theirs))
    alone, both = {p for p in a.keys() - b.keys() if p[-1] in ALONE}, [p for p in a if p in b]
    out = [f"{' / '.join(p)}: only here" for p in a if p not in b and p not in alone] + [f"{' / '.join(p)}: only there" for p in b if p not in a]
    return len(both), out + [f"{' / '.join(p)}: {a[p]} here, {b[p]} there" for p in both if not alike(a[p], b[p])], sorted({p[-1] for p in alone})


def main():
    count, out, alone = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    if alone:
        print("only in our file, and not compared:", ", ".join(alone))
    print(*out, f"{count} sentences and numbers compared, {len(out)} different", sep="\n")
    sys.exit(bool(out))


if __name__ == "__main__":
    main()
