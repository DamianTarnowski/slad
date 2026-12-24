"""E13: lays the output of slad/natural.py beside that of second/natural.py.

    python -m second.compare_natural results/E13/natural.json results/E13/second.json

Every verdict with the words beside it, every share, difference and interval must be there in both. A number that differs by more than rounding is printed. How far the repeated questions of E07 and E11 are from the
published numbers stands in our file alone. It is computed here once more from the second program's lines.
"""
import json
import math
import pathlib
import statistics
import sys

from second.compare_selective import alike, flat

ROOT = pathlib.Path(__file__).resolve().parent.parent
PARTS, OWN, ALONE = {"verdicts", "95%", "differences, 95%", "line by line"}, {"level", "without a result", "repeated"}, {"sd", "n"}
T11 = 2.200985160082949
FAR = .05
KINDS = ("all_three", "updated", "kept_after_helper", "kept_after_friend")


def published():
    """(size, way) -> line -> published numbers; the arm of E11 was measured on the facts of group C."""
    e07, e11 = (json.loads((ROOT / "results" / f).read_text(encoding="utf-8")) for f in ("E07/sizes.json", "E11/practice.json"))
    return {**{(s, "fixed"): x for s, x in e07["per_line"].items()}, ("1.5B", "guard"): e11["line by line"]["5e-5"]["trios, guard"]}


def repeated(theirs, before):
    """The part "repeated" of our file, from the second program's lines."""
    out = {}
    for size, ways in theirs["line by line"].items():
        for way in (w for w in ("fixed", "guard") if w in ways):
            each = {k: {n: x[f"update/brief: {'C, ' if way == 'guard' else ''}{k}"] - before[size, way][n][k] for n, x in ways[way].items()} for k in KINDS}
            mean = {k: statistics.mean(x.values()) for k, x in each.items()}
            half = {k: T11 * statistics.stdev(x.values()) / math.sqrt(len(x)) for k, x in each.items()}
            out.setdefault(size, {})[way] = {"95%": {k: {"mean": m, "low": m - half[k], "high": m + half[k]} for k, m in mean.items()}, "far apart": [k for k, m in mean.items() if abs(m) > FAR + 1e-9], "line by line": each}
    return out


def compare(ours, theirs, before=None):
    """(how many were compared, differences). before: published(), if the lines are the twelve of the run."""
    if {*ours} != PARTS | OWN or {*theirs} != PARTS:
        raise SystemExit(f"not two files of E13: {', '.join(ours)} here, {', '.join(theirs)} there")
    also = {"repeated"} if before else set()
    a, b = ({p: v for p, v in flat({k: x[k] for k in PARTS | also}) if p[-1] not in ALONE} for x in (ours, {**theirs, **({"repeated": repeated(theirs, before)} if before else {})}))
    both = [p for p in a if p in b]
    out = [f"{' / '.join(p)}: only {'here' if p in a else 'there'}" for p in [*a, *b] if (p in a) != (p in b)]
    return len(both), out + [f"{' / '.join(p)}: {a[p]} here, {b[p]} there" for p in both if not alike(a[p], b[p])]


def main():
    count, out = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]), published())
    print(*out[:200], f"{count} sentences and numbers compared, {len(out)} different", sep="\n")
    sys.exit(bool(out))


if __name__ == "__main__":
    main()
