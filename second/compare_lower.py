"""The numbers and verdicts of E18 from both programs, one by one. Prints every difference and ends with code 1 if there is one.

    python -m second.compare_lower OURS.json THEIRS.json

OURS comes from slad/lower.py, which keeps the layout of slad/family.py, THEIRS from second/lower.py, where the numbers of the one rate stand at the top level. The names of the numbers are the same. What stands in one file only is a difference, except for what our file says about itself (OWN, HERE) and
for ALONE: the spread and the number of lines behind an interval. Of "without a result" only the arms are compared.
"""
import json
import pathlib
import re
import sys

from second.compare_family import ALONE, HERE
from second.compare_selective import alike, flat

ARMS, SAME, OWN = ("fixed", "mix", "conflict", "guard"), ("against 2.5e-5", "answers before the training"), {"level", "claims", "against 2.5e-5, line by line"}
RATE = {"verdicts", "95%", "reads less in general", "loss per answer token"}
PARTS = {"without a result", "line by line", *SAME, *RATE}


def missing(found):
    return [a for a in ARMS if any(re.search(rf"\b{a}\b", str(w)) for w in found["without a result"])]


def compare(ours, theirs):
    """(how many were compared, differences, what only one file has and need not be in both)"""
    if {*ours} != {"without a result", "rates", "line by line", *SAME} | OWN or {*ours["rates"]} != {"low"} or {*theirs} != PARTS:
        raise SystemExit(f"not two files of E18: {', '.join(ours)} here, {', '.join(theirs)} there")
    mine = {k: v for k, v in ours["rates"]["low"].items() if k not in HERE} | {k: ours[k] for k in SAME} | {"line by line": ours["line by line"]["low"]}
    a, b = (dict(flat(x | {"without a result": missing(whole)})) for x, whole in ((mine, ours), (theirs, theirs)))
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
