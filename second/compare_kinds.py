"""E12: lays the output of slad/kinds.py beside that of second/kinds.py.

    python -m second.compare_kinds results/E12/kinds.json results/E12/second.json

Every verdict, share, difference and interval must be there in both. A number that differs by more than a millionth is printed.
"""
import json
import pathlib
import sys

from second.compare_selective import alike, flat

PARTS, OWN, ALONE = {"verdicts", "95%", "differences, 95%", "line by line"}, {"level", "without a result"}, {"sd", "n"}


def compare(ours, theirs):
    """(how many were compared, differences). What only our file holds are the level, the missing ways, and beside every interval the spread and the number of lines."""
    if {*ours} != PARTS | OWN or {*theirs} != PARTS:
        raise SystemExit(f"not two files of E12: {', '.join(ours)} here, {', '.join(theirs)} there")
    a, b = ({p: v for p, v in flat({k: x[k] for k in PARTS}) if p[-1] not in ALONE} for x in (ours, theirs))
    both = [p for p in a if p in b]
    out = [f"{' / '.join(p)}: only {'here' if p in a else 'there'}" for p in [*a, *b] if (p in a) != (p in b)]
    return len(both), out + [f"{' / '.join(p)}: {a[p]} here, {b[p]} there" for p in both if not alike(a[p], b[p])]


def main():
    count, out = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    print(*out[:200], f"{count} sentences and numbers compared, {len(out)} different", sep="\n")
    sys.exit(bool(out))


if __name__ == "__main__":
    main()
