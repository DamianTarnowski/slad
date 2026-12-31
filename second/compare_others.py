"""Holds the two evaluations of E54 against each other, number by number.

    python -m second.compare_others OURS.json THEIRS.json

OURS comes from slad.others, THEIRS from second/others.py. Both write the same names. A name that only one of them has is a difference, but for the level and the short name of a claim, which are constants of the card. The reasons why something is not measurable are sentences of each program, so only their number is compared. Then every verdict is read once more from the table of the card, and every interval, every mean of a block and every interval of the lines alone is counted once more, from what the second program wrote.
Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import math
import statistics
import sys

LARGEST, POINT, POINT_95 = 1e-9, 3.1058065155, 2.2009851601
LINES = [f"line-{n:03d}" for n in range(1, 13)]
TYPES = ("plain change", "change with a detour", "something else", "not so")
CLAIMS = {**dict.fromkeys("12", ("difference of the gains", "gain in something else", "gain in not so")), **dict.fromkeys("34", ("net of not so", "with the changes")), "5": ("score", "score, second count")}
PARTS = [f"{x} alone" for x in ("messages of astra", "messages of neon", "turn", "note")] + [f"without {x}" for x in ("first names", "surnames", "towns", "brands")] + ["the twelve lines alone"]
OPEN, UNMEASURABLE = "NO DIFFERENCE SHOWN", "NOT MEASURABLE"
NEEDED = ("messages", "verdicts", "nets", "nets, second count", "differences", "classes", "X after changes minus X after the rest", "by rating", "where the words mislead", "without a message")


def number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def apart(a, b, where=""):
    """Every place in which two results differ, and how many places were looked at. Lists have an order here."""
    if isinstance(a, dict) and isinstance(b, dict):
        a, b = ({k: v for k, v in x.items() if v is not None and v != {}} for x in (a, b))          # what is not there: one program leaves it out, the other writes null or nothing
        out, count = [f"{where}/{k}: only in {'OURS' if k in a else 'THEIRS'}" for k in sorted(set(a) ^ set(b))], 0
        for k in (k for k in a if k in b):
            more, n = apart(a[k], b[k], f"{where}/{k}")
            out, count = out + more, count + n
        return out, count
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        found = [apart(x, y, f"{where}/{i}") for i, (x, y) in enumerate(zip(a, b), 1)]
        return [x for out, _ in found for x in out], sum(n for _, n in found) or 1
    same = abs(a - b) <= LARGEST if number(a) and number(b) else type(a) is type(b) and a == b
    return [] if same else [f"{where}: {a!r} and {b!r}"], 1


def table(claim, numbers):
    """The table of the card. numbers: name -> (low, high)"""
    above, below = {k: x[0] > 0 for k, x in numbers.items()}, {k: x[1] < 0 for k, x in numbers.items()}
    if claim in "12":
        gap, other, own = CLAIMS[claim]
        return "MORE FOR SOMETHING ELSE" if above[gap] and above[other] else "MORE FOR THE FACT ITSELF" if below[gap] and above[own] else OPEN
    words = ("BROAD PRACTICE BETTER WITH KINDS LEFT OUT", "TWO KINDS BETTER") if claim in "34" else ("BROAD PRACTICE BETTER", "UNTRAINED BETTER")
    return words[0] if all(above.values()) else words[1] if all(below.values()) else OPEN


def ends(x, point):
    half = point * math.hypot(x["se of the lines"], x["se of the facts"])
    return {"low": x["mean"] - half, "high": x["mean"] + half}


def once_more(theirs):
    """What the second program wrote, and the same counted here from its other numbers"""
    wrote, mine = {}, {}
    for q, v in theirs["verdicts"].items():
        judged = table(q, {k: (x["low"], x["high"]) for k, x in v["numbers"].items()})
        again = {p: table(q, {k: (x[1], x[2]) for k, x in some["numbers"].items()}) for p, some in v["again"].items()}
        closed = bool(v["why not measurable"])
        lines = {}
        for k, some in v["line by line"].items():
            xs = [x for x in some.values() if x is not None]
            half = POINT * statistics.stdev(xs) / len(xs) ** .5
            lines[k] = [statistics.fmean(xs), statistics.fmean(xs) - half, statistics.fmean(xs) + half]
        mine[q] = {"verdict": UNMEASURABLE if closed else judged, "again": again, "would be another": [] if closed else [p for p in PARTS if again[p] != judged], "numbers": {k: ends(x, POINT) for k, x in v["numbers"].items()},
                   "blocks": {k: [statistics.fmean(x for n in LINES[i:i + 4] if (x := some[n]) is not None) for i in (0, 4, 8)] for k, some in v["line by line"].items()}, "the twelve lines alone": lines}
        wrote[q] = {"verdict": v["verdict"], "again": {p: x["verdict"] for p, x in v["again"].items()}, "would be another": v["would be another"], "numbers": {k: {e: x[e] for e in ("low", "high")} for k, x in v["numbers"].items()},
                    "blocks": v["blocks"], "the twelve lines alone": v["again"]["the twelve lines alone"]["numbers"]}
    tables = {**{(t, s): some for t in ("nets", "nets, second count") for s, some in theirs[t].items()}, **{("differences", d, c): some for d, two in theirs["differences"].items() for c, some in two.items()}, ("X",): theirs["X after changes minus X after the rest"]}
    for name, some in tables.items():
        for k, x in some.items():
            if x is not None:
                here = " / ".join((*name, k))
                wrote[here], mine[here] = {e: x[e] for e in ("low", "high")}, ends(x, POINT_95)
        if set(TYPES) <= {k for k, x in some.items() if x is not None}:
            here = " / ".join((*name, "mean of the four types"))
            wrote[here], mine[here] = some["score"]["mean"], statistics.fmean(some[t]["mean"] for t in TYPES)
    return wrote, mine


def bare(some):
    """Without the constants of the card, and with the number of the reasons instead of their words"""
    return {**{k: v for k, v in some.items() if k != "level"}, "verdicts": {q: {**{k: x for k, x in v.items() if k != "question"}, "why not measurable": len(v["why not measurable"])} for q, v in some["verdicts"].items()}}


def differences(ours, theirs):
    out = [f"{name}: {k} is missing" for name, x in (("OURS", ours), ("THEIRS", theirs)) for k in NEEDED if not x.get(k)]
    if out:
        return out, 0
    for name, x in (("OURS", ours), ("THEIRS", theirs)):
        if sorted(x["verdicts"]) != list("12345"):
            out.append(f"{name}: not the five claims of the card")
            continue
        for q, v in x["verdicts"].items():
            if not all(sorted(v.get(part, {})) == sorted(CLAIMS[q]) for part in ("numbers", "line by line", "blocks")):
                out.append(f"{name}: claim {q}: not the numbers of the card")
            elif any(sorted(some) != LINES for some in v["line by line"].values()):
                out.append(f"{name}: claim {q}: not the lines of the card")
            elif sorted(v.get("again", {})) != sorted(PARTS):
                out.append(f"{name}: claim {q}: not the parts of the card")
    if out:
        return out, 0
    out, count = apart(bare(ours), bare(theirs))
    if out:
        return out, count
    more, n = apart(*once_more(theirs), "counted once more")
    return more, count + n


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    wrong, looked = differences(*(json.load(open(f, encoding="utf-8")) for f in sys.argv[1:]))
    print("\n".join(wrong[:200]) + ("\n" if wrong else "") + (f"{len(wrong)} DIFFERENCES in {looked} sentences and numbers" if wrong else f"The two programs agree in all {looked} sentences and numbers."))
    raise SystemExit(bool(wrong))
