"""Holds the two evaluations of E41 against each other, number by number.

    python -m second.compare_other_orders OURS.json THEIRS.json

OURS comes from slad.other_orders, THEIRS from second/other_orders.py. Both write the same names. A name that only one of them has is a difference, unless it stands in ONLY_OURS. Every interval of 95%, the interval of every verdict and its block means are counted once more here, from the twelve lines of THEIRS.
Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import statistics
import sys

LARGEST, POINT, POINT_95 = 1e-9, 3.2948591151, 2.2009851600829564
ONLY_OURS = ("level", "beside E19")          # the level is a constant of the card, and the second program does not get the results of E19
UNTRAINED, LINES = "untrained", [f"line-{n:03d}" for n in range(1, 13)]
BLOCKS = {"lines 1-4": LINES[:4], "lines 5-8": LINES[4:8], "lines 9-12": LINES[8:]}
NEEDED = ("verdicts", "what follows", "exploratory", "95%", "line by line", "control groups")


def number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def apart(a, b, where=""):
    """Every place in which two results differ, and how many places were looked at."""
    if isinstance(a, dict) and isinstance(b, dict):
        a, b = ({k: v for k, v in x.items() if v is not None and v != {} and v != []} for x in (a, b))          # what is not there: one program leaves it out, the other writes null or nothing
        out, count = [f"{where}/{k}: only in {'OURS' if k in a else 'THEIRS'}" for k in sorted(set(a) ^ set(b))], 0
        for k in (k for k in a if k in b):
            more, n = apart(a[k], b[k], f"{where}/{k}")
            out, count = out + more, count + n
        return out, count
    if isinstance(a, list) and isinstance(b, list):          # all lists of a result are sets of names
        return ([] if sorted(map(str, a)) == sorted(map(str, b)) else [f"{where}: {a!r} and {b!r}"]), 1
    same = abs(a - b) <= LARGEST if number(a) and number(b) else type(a) is type(b) and a == b
    return [] if same else [f"{where}: {a!r} and {b!r}"], 1


def interval(lines, point):
    xs = list(lines.values())
    m, sd = statistics.fmean(xs), statistics.stdev(xs)
    return {"mean": m, "low": m - point * sd / len(xs) ** .5, "high": m + point * sd / len(xs) ** .5, "sd": sd, "n": len(xs)}


def differences(ours, theirs):
    ours = {k: v for k, v in ours.items() if k not in ONLY_OURS}
    out, count = apart(ours, theirs)
    out += [f"{name}: {k} is missing" for name, x in (("OURS", ours), ("THEIRS", theirs)) for k in NEEDED if not x.get(k)]
    if out:
        return out, count
    ways = [(s, w, some) for s, x in theirs["line by line"].items() for w, some in x.items()]
    out += [f"{s}, {w}, {k}: not the lines of the card" for s, w, some in ways for k, x in some.items() if sorted(x) != (LINES[:1] if w == UNTRAINED else LINES)]
    out += [f"claim {q}: not the lines of the card" for q, v in theirs["verdicts"].items() if "line by line" in v and sorted(v["line by line"]) != LINES]
    if out:
        return out, count
    mine = {"verdicts": {q: {**interval(v["line by line"], POINT), "block means": {b: statistics.fmean(v["line by line"][n] for n in ns) for b, ns in BLOCKS.items()}} for q, v in theirs["verdicts"].items() if "line by line" in v}, "95%": {}}
    for s, w, some in ways:
        if w != UNTRAINED:
            mine["95%"].setdefault(s, {})[w] = {k: interval(x, POINT_95) for k, x in some.items()}
    more, n = apart({"verdicts": {q: {k: ours["verdicts"][q][k] for k in v} for q, v in mine["verdicts"].items()}, "95%": ours["95%"]}, mine, "counted once more")
    return more, count + n


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    wrong, looked = differences(*(json.load(open(f, encoding="utf-8")) for f in sys.argv[1:]))
    print("\n".join(wrong[:200]) + ("\n" if wrong else "") + (f"{len(wrong)} DIFFERENCES in {looked} sentences and numbers" if wrong else f"The two programs agree in all {looked} sentences and numbers."))
    raise SystemExit(bool(wrong))
