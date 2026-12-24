"""E17: lays the output of slad/prompts.py beside that of second/prompts.py.

    python -m second.compare_prompts results/E17/prompts.json results/E17/second.json

Every verdict, share, difference and interval must be there in both. A number that differs is printed, and the program ends with code 1. Not compared is what only our file is meant to have: the level, the count of the published numbers that came out again, the differences
of the first list, the usual tests line by line (OWN), the shares on both sides of a verdict and the common facts prompt by prompt (MORE), and beside an interval its spread and the number of lines (ALONE).
Only the second file has a difference between the arms in the trios among recalled facts. The card gives none, because each arm recalls its own facts. These numbers are counted and named, not compared.
"""
import json
import pathlib
import sys

from second.compare_selective import alike, flat

PARTS = {"without a result", "verdicts", "95%", "differences, 95%", "line by line", "first list", "usual tests"}
OWN, MORE, ALONE = {"level", "published numbers that came out again", "first list, differences", "usual tests, line by line"}, {"sides", "pairs by prompt"}, {"sd", "n"}


def compare(ours, theirs):
    """(how many were compared, how many numbers only the second file is meant to have, differences)"""
    if {*ours} - OWN != PARTS or {*theirs} != PARTS:
        raise SystemExit(f"not two files of E17: {', '.join(ours)} here, {', '.join(theirs)} there")
    a, b = ({p: v for p, v in flat({k: x[k] for k in PARTS}) if p[-1] not in ALONE and not MORE & set(p)} for x in (ours, theirs))
    extra = [p for p in b if p not in a and p[0] == "differences, 95%" and p[3].endswith("among recalled")]
    b = {p: v for p, v in b.items() if p not in extra}
    both = [p for p in a if p in b]
    out = [f"{' / '.join(p)}: only {'here' if p in a else 'there'}" for p in [*a, *b] if (p in a) != (p in b)]
    return len(both), len(extra), out + [f"{' / '.join(p)}: {a[p]} here, {b[p]} there" for p in both if not alike(a[p], b[p])]


def main():
    count, extra, out = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    print(*out[:200], f"{count} sentences and numbers compared, {len(out)} different", *[f"{extra} more in the second file: the difference between the arms among recalled facts, which the card does not give"] * bool(extra), sep="\n")
    sys.exit(bool(out))


if __name__ == "__main__":
    main()
