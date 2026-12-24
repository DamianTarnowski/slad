"""E15: lays the output of slad/broad.py beside that of second/broad.py.

    python -m second.compare_broad results/E15/broad.json results/E15/second.json

Every verdict, share, difference and interval must be there in both. A number that differs is printed, and the program ends with code 1. Not compared are the level, the count of the published numbers that came out again, beside an interval its spread and the number of lines (ALONE), and what our file still says about the published ways at a rate without a result.
"""
import json
import pathlib
import sys

from second.compare_selective import alike, flat

PARTS = {"without a result", "verdicts", "95%", "differences, 95%", "trios, 95%", "line by line", "trios, line by line"}
OWN, ALONE = {"level", "published numbers that came out again"}, {"sd", "n"}


def compare(ours, theirs):
    """(how many were compared, differences)"""
    if {*ours} - OWN != PARTS or {*theirs} != PARTS:
        raise SystemExit(f"not two files of E15: {', '.join(ours)} here, {', '.join(theirs)} there")
    a, b = ({p: v for p, v in flat({k: x[k] for k in PARTS}) if p[-1] not in ALONE} for x in (ours, theirs))
    gone = tuple(ours["without a result"])
    if gone and not any(p[1].startswith(gone) for p in b if p[0] not in ("without a result", "verdicts")):
        a = {p: v for p, v in a.items() if p[0] in ("without a result", "verdicts") or not p[1].startswith(gone)}
    both = [p for p in a if p in b]
    out = [f"{' / '.join(p)}: only {'here' if p in a else 'there'}" for p in [*a, *b] if (p in a) != (p in b)]
    return len(both), out + [f"{' / '.join(p)}: {a[p]} here, {b[p]} there" for p in both if not alike(a[p], b[p])]


def main():
    count, out = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    print(*out[:200], f"{count} sentences and numbers compared, {len(out)} different", sep="\n")
    sys.exit(bool(out))


if __name__ == "__main__":
    main()
