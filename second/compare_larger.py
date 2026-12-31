"""Holds the two evaluations of E55 against each other, number by number.

    python -m second.compare_larger OURS.json THEIRS.json

OURS comes from slad.larger, THEIRS from second/larger.py. A name that only one of them has is a difference. The reasons why something is not measurable are sentences of each program, so only their number is compared. Then every verdict of the second program is read once more from the table of the card, from its own intervals.
Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import sys

from .compare_others import apart

COUNTS, OPEN, UNMEASURABLE = ("net", "second"), "NO DIFFERENCE SHOWN", "NOT MEASURABLE"
NEEDED = ("verdicts", "kinds that larger models fail", "audit", "plain questions", "length", "twelve lines", "lines 1 to 4")


def table(numbers):
    sides = [1 if numbers[k]["low"] > 1e-9 else -1 if numbers[k]["high"] < -1e-9 else 0 for k in COUNTS]
    return {(1, 1): "LARGER MODEL TOLD THE RULE BETTER", (-1, -1): "PRACTISED SMALL MODEL BETTER", (1, -1): "THE COUNTS DISAGREE", (-1, 1): "THE COUNTS DISAGREE"}.get(tuple(sides), OPEN)


def once_more(some):
    out = []
    for q, v in some["verdicts"].items():
        word = table(v["numbers"])
        if v["verdict"] != (UNMEASURABLE if v["why not measurable"] else word):
            out.append(f"claim {q}: {v['verdict']} does not follow from its own numbers")
        out += [f"claim {q}, {p}: {x['verdict']} does not follow from its own numbers" for p, x in v["again"].items() if x["verdict"] != table(x["numbers"])]
        if v["would be another"] != ([] if v["why not measurable"] else [p for p, x in v["again"].items() if table(x["numbers"]) != word]):
            out.append(f"claim {q}: not the parts with another verdict")
    return out


def bare(some):
    return {**some, "verdicts": {q: {**v, "why not measurable": len(v["why not measurable"])} for q, v in some["verdicts"].items()}}


def differences(ours, theirs):
    out = [f"{name}: {k} is missing" for name, x in (("OURS", ours), ("THEIRS", theirs)) for k in NEEDED if k not in x]
    if out or not ours["verdicts"]:
        return out or ["no claim"], 0
    out, count = apart(bare(ours), bare(theirs))
    return out + once_more(theirs), count


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    wrong, looked = differences(*(json.load(open(f, encoding="utf-8")) for f in sys.argv[1:]))
    print("\n".join(wrong[:200]) + ("\n" if wrong else "") + (f"{len(wrong)} DIFFERENCES in {looked} sentences and numbers" if wrong else f"The two programs agree in all {looked} sentences and numbers."))
    raise SystemExit(bool(wrong))
