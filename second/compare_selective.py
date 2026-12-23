"""The numbers and verdicts of E07 from both programs, one by one. Prints every difference and ends with code 1 if there is one.

    python -m second.compare_selective OURS.json THEIRS.json        both from "ways" or both from "sizes"

OURS comes from slad.selective, THEIRS from second/selective.py. Both use the same names, so the two files are walked through side by side. What stands in one file only is a difference, too,
except for ALONE: the spread and the number of lines behind an interval, and the two halves of a name.
"""
import json
import math
import pathlib
import sys

PARTS = {"ways": ("verdicts", "means", "message by message", "controls", "controls line by line", "per_line"),
         "sizes": ("trend", "which sizes count", "means", "controls", "controls line by line", "per_line")}
ALONE = {"sd", "n", "way", "other"}


def flat(x, where=()):
    """path -> number or text"""
    if isinstance(x, dict) and x:
        for k, v in x.items():
            yield from flat(v, (*where, str(k)))
    else:
        yield where, x


def alike(x, y):
    number = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (x, y))
    return math.isclose(x, y, rel_tol=1e-8, abs_tol=1e-9) if number else type(x) is type(y) and x == y


def compare(ours, theirs):
    """(how many were compared, differences, what only our file has)"""
    kind = next((k for k, parts in PARTS.items() if {*ours} == {*theirs} == {*parts}), None)
    if kind is None:
        raise SystemExit(f"not the two files of one part of E07: {', '.join(ours)} here, {', '.join(theirs)} there")
    a, b, out = dict(flat(ours)), dict(flat(theirs)), []
    alone = {p for p in a.keys() - b.keys() if p[-1] in ALONE}
    out += [f"{' / '.join(p)}: only here" for p in a if p not in b and p not in alone] + [f"{' / '.join(p)}: only there" for p in b if p not in a]
    both = [p for p in a if p in b]
    out += [f"{' / '.join(p)}: {a[p]} here, {b[p]} there" for p in both if not alike(a[p], b[p])]
    return len(both), out, sorted({p[-1] for p in alone})


def main():
    count, out, alone = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    if alone:
        print("only in our file, and not compared:", ", ".join(alone))
    print(*out, f"{count} sentences and numbers compared, {len(out)} different", sep="\n")
    sys.exit(bool(out))


if __name__ == "__main__":
    main()
