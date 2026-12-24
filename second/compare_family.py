"""The numbers and verdicts of E14 from both programs, one by one. Prints every difference and ends with code 1 if there is one.

    python -m second.compare_family OURS.json THEIRS.json

OURS comes from slad.family, THEIRS from second/family.py. Both use the same names. What stands in one file only is a difference, except for what our file says about itself (OWN, HERE) and for ALONE: the spread and the number of lines behind an interval. At a rate at which no arm has a result their file still
holds the untrained model. This is not compared either, if both files say that all four arms are without a result there and theirs gives no verdict.
"""
import json
import pathlib
import sys

from second.compare_selective import alike, flat

PARTS, OWN, HERE, ALONE = {"without a result", "rates", "line by line"}, {"level", "claims"}, {"rate", "arms", "remarks on D"}, {"sd", "n"}


def compare(ours, theirs):
    """(how many were compared, differences, what only one file has and need not be in both)"""
    if {*ours} != PARTS | OWN or {*theirs} != PARTS:
        raise SystemExit(f"not two files of E14: {', '.join(ours)} here, {', '.join(theirs)} there")
    mine = {k: v for k, v in ours.items() if k in PARTS} | {"rates": {p: {k: v for k, v in x.items() if k not in HERE} for p, x in ours["rates"].items()}}
    gone = lambda x, p: sum(w.startswith(f"{p}, arm ") for w in x["without a result"]) == 4
    empty = [p for p, x in theirs["rates"].items() if p not in mine["rates"] and gone(ours, p) and gone(theirs, p) and not x["verdicts"]]
    a, b = dict(flat(mine)), dict(flat(theirs | {k: {p: x for p, x in theirs[k].items() if p not in empty} for k in ("rates", "line by line")}))
    alone = {p for p in a.keys() ^ b.keys() if p[-1] in ALONE}
    both = [p for p in a if p in b]
    out = [f"{' / '.join(p)}: only {'here' if p in a else 'there'}" for p in [*a, *b] if (p in a) != (p in b) and p not in alone]
    return len(both), out + [f"{' / '.join(p)}: {a[p]} here, {b[p]} there" for p in both if not alike(a[p], b[p])], sorted({p[-1] for p in alone})


def main():
    count, out, alone = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    if alone:
        print("only in one file, and not compared:", ", ".join(alone))
    print(*out, f"{count} sentences and numbers compared, {len(out)} different", sep="\n")
    sys.exit(bool(out))


if __name__ == "__main__":
    main()
