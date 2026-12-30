"""Holds the two evaluations of E40 against each other, number by number.

    python -m second.compare_other_models OURS.json THEIRS.json

OURS comes from slad.other_models, THEIRS from second/other_models.py. Both write the same names. A name that only one of them has is a difference, unless it stands in ONLY_OURS. Every interval of 95% and the interval of every verdict is counted once more here, from the twelve lines of THEIRS.
Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import statistics
import sys

LARGEST, POINT, POINT_95 = 1e-9, 3.2948591151, 2.2009851600829564
ONLY_OURS = ("level", "lines that did not come out as in E14")          # the level is a constant of the card, and the second program does not get the trainings


def number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def apart(a, b, where=""):
    """Every place in which two results differ, and how many places were looked at."""
    if isinstance(a, dict) and isinstance(b, dict):
        a, b = ({k: v for k, v in x.items() if v is not None and v != {}} for x in (a, b))          # what was not asked: one program leaves it out, the other writes null
        out, count = [f"{where}/{k}: only in {'OURS' if k in a else 'THEIRS'}" for k in sorted(set(a) ^ set(b))], 0
        for k in (k for k in a if k in b):
            more, n = apart(a[k], b[k], f"{where}/{k}")
            out, count = out + more, count + n
        return out, count
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        each = [apart(x, y, f"{where}/{i}") for i, (x, y) in enumerate(zip(a, b), 1)]
        return [x for more, _ in each for x in more], sum(n for _, n in each)
    same = abs(a - b) <= LARGEST if number(a) and number(b) else type(a) is type(b) and a == b
    return [] if same else [f"{where}: {a!r} and {b!r}"], 1


def interval(lines, point):
    xs = list(lines.values())
    m, sd = statistics.fmean(xs), statistics.stdev(xs)
    return {"mean": m, "low": m - point * sd / len(xs) ** .5, "high": m + point * sd / len(xs) ** .5, "sd": sd, "n": len(xs)}


def once_more(theirs):
    """The intervals from the lines, in the shape of a result."""
    return {"verdicts": {q: interval(v["line by line"], POINT) for q, v in theirs["verdicts"].items() if "line by line" in v},
            "95%": {m: {k: interval(x, POINT_95) for k, x in some.items()} for m, some in theirs["line by line"].items()}}


def differences(ours, theirs):
    ours = {k: v for k, v in ours.items() if k not in ONLY_OURS}
    out, count = apart(ours, theirs)
    names = [f"line-{n:03d}" for n in range(1, 13)]
    out += [f"{m}, {k}: not the twelve lines" for x in (ours, theirs) for m, some in x["line by line"].items() for k, lines in some.items() if sorted(lines) != names]
    mine = once_more(theirs)
    more, n = apart({"verdicts": {q: {k: ours["verdicts"][q][k] for k in v} for q, v in mine["verdicts"].items()}, "95%": ours["95%"]}, mine, "counted once more")
    return out + more, count + n


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    wrong, looked = differences(*(json.load(open(f, encoding="utf-8")) for f in sys.argv[1:]))
    print("\n".join(wrong[:200]) + ("\n" if wrong else "") + (f"{len(wrong)} DIFFERENCES in {looked} sentences and numbers" if wrong else f"The two programs agree in all {looked} sentences and numbers."))
    raise SystemExit(bool(wrong))
