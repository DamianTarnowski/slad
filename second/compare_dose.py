"""The numbers and verdicts of E10 from both programs, one by one. Prints every difference and ends with code 1 if there is one.

    python -m second.compare_dose OURS.json THEIRS.json

OURS comes from slad.dose, THEIRS from second/dose.py. Our file is first brought into the form of theirs; then the two are walked through side by side, as in second/compare_selective.py. What stands in
one file only is a difference, too, except for ALONE: the spread, the number of lines behind an interval, and in how many of them a ratio was held at its floor.
"""
import json
import pathlib
import sys

from second.compare import CHECKS, GATES
from second.compare_selective import alike, flat

PARTS, ALONE = {"without a result", "rates", "line by line"}, {"sd", "n", "floor"}
SIGNALS = {"D / A": "scrambled (D) / A", "C / D": "stored (C) / scrambled (D)"}


def rule_of_e01(x):
    far = x["most distant line"]
    return {"verdict": x["verdict"], "loss": x["lost corrections, A-S"], "r": x["push S / push A"], "checks": {CHECKS.get(k, k): v for k, v in x["checks"].items()},
            "gates": {k: x[k] for k in GATES} | {"smallest_push_A": x["smallest push of A"]}, "single_ratios": x["push S / push A, line by line"], "below_the_floor": x["lines below the floor"],
            "most_distant": far and {"line": far["line"], "times_the_others": far["times the others"]}}


def as_theirs(ours):
    """Our file with their names. The sentences of E01 are told apart by their words."""
    out = {}
    for rate, x in ours["rates"].items():
        said = " ".join(x["remarks of E01"])
        out[rate] = {k: x[k] for k in ("1", "95%", "change against the lowest rate") if k in x}
        if "2" in x:
            out[rate]["2"] = rule_of_e01(x["2"])
            out[rate]["3"] = {k: v for k, v in x["3"].items() if not k.startswith("updates")} | {"updates taken": x["3"]["updates taken, here and at the lowest rate"]}
        out[rate]["sentences"] = {"reads less in general": x["reads less in general"]}
        if "mix" in x["arms"]:
            out[rate]["signals in arm mix"] = {k: x["signals in arm mix"][v] for k, v in SIGNALS.items()}
            out[rate]["sentences"] |= {"may be copying": "may be copying" in said, "own scrambled answers": "own scrambled answers" in said}
    return {"without a result": ours["without a result"], "rates": out, "line by line": ours["line by line"]}


def compare(ours, theirs):
    """(how many were compared, differences, what only one file has and need not be in both)"""
    if not PARTS <= {*ours} or {*theirs} != PARTS:
        raise SystemExit(f"not two files of E10: {', '.join(ours)} here, {', '.join(theirs)} there")
    a, b = dict(flat(as_theirs(ours))), dict(flat(theirs))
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
