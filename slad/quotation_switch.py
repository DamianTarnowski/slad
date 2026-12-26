"""Separate name recovery from not producing either result in E31's signed score.

    python -m slad.quotation_switch DATA RAW

Descriptive identity after the comparisons. Always preserve the original
task and line weights. No new interval or decision.
"""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
from statistics import mean
import sys

from second.descriptions import grade
from . import count_quotation as c, quotation_data as d, sizes, tasks
from .page_descriptions import table
from .quotation_data import require


def parts(p, n):
    """p requires X, n requires S. The inputs are pooled within just one task and line."""
    for side in (p, n):
        require(set(side) <= {"S", "X", "none"} and all(type(v) is int and v >= 0 for v in side.values()),
                "invalid counts")
    p, n = Counter(p), Counter(n)
    den = sum(p.values())
    require(den > 0 and den == sum(n.values()), "unbalanced sides")
    from_s = Fraction(n["S"]-p["S"],den)
    from_neither = Fraction(n["none"]-p["none"],2*den)
    direct = Fraction(p["X"]-p["S"]-n["X"]+n["S"],2*den)
    require(from_s + from_neither == direct, "decomposition mismatch")
    return from_s, from_neither, direct


def count_line(facts, said, group, strict):
    p, n = Counter(), Counter()
    task_values = []
    accepted = ("exact",) if strict else ("exact", "forgiven")
    for task in d.TASKS:
        sides = (Counter(), Counter())
        for f in facts:
            s, x = f["old"], f["new"]
            if task == "letter" and d.e28.match.low(s) == d.e28.match.low(x):
                continue
            for case in d.CASES:
                text = said[f"{group}-{case}/{task}/{f['slot']}"]
                gx, gs = (grade(text,v,task) in accepted for v in (x,s))
                require(not (gx and gs), "both grades passed")
                side = 0 if case in ("U1","M2") else 1
                sides[side]["X" if gx else "S" if gs else "none"] += 1
        task_values.append(parts(*sides))
        p.update(sides[0])
        n.update(sides[1])
    return p,n,tuple(map(mean,zip(*task_values,strict=True)))


def check(study, arm, group, strict, ps, ns, values, totals):
    """Match both the signed line series and all six pooled counts to one evaluation."""
    result = study["arms"][arm]
    if strict:
        owner = study["claims"]["4"]["strict"]
        difference = study["claims"]["5"]["strict"]
        expected = owner["lines"]
        average = owner["mean"]
        if arm == "across":
            expected = [v-w for v, w in zip(expected, difference["lines"], strict=True)]
            average -= difference["mean"]
    else:
        row = result["scores"]["B-"+group]
        expected, average = row["lines"], row["mean"]
    require(len(expected) == len(values) == len(d.LINES[arm]), "line count mismatch")
    for i, (triple, reference) in enumerate(zip(values, expected, strict=True)):
        require(abs(triple[2]-reference) < 1e-10, f"line mismatch for {arm} {group} {i}")
    require(abs(totals[2]-average) < 1e-10, "mean mismatch")
    pooled = result["choices"][group]
    for cases, counts in ((("U1", "M2"), ps), (("M1", "U2"), ns)):
        ref = Counter({k: sum(pooled[m][k] for m in cases) for k in ("X", "S", "none")})
        if strict:
            for k in ("X", "S"):
                removed = sum(pooled[m]["prefix-"+k] for m in cases)
                ref[k] -= removed
                ref["none"] += removed
        require(counts == ref, f"choice mismatch for {arm} {group}")


def analysis(data, raw):
    require(d.CASES == ("U1", "M1", "U2", "M2"), "unexpected case order")
    d.checked(data,raw)
    folder = sizes.ROOT/"results/E31"
    ref = [json.loads((folder/file).read_text(encoding="utf-8")) for file in ("quotation.json","second.json")]
    by = {}
    for a in d.ARMS:
        lines = [(tasks.facts_of(data/n,d.e28.GROUP[a]), c.load(raw/d.SIZE/a/n)[0]) for n in d.LINES[a]]
        for k in ("Q","R","E"):
            for strict in (False,True):
                if strict and not (k=="Q" and a in ("owner","across")):
                    continue
                ps, ns = Counter(), Counter()
                values = []
                for facts, answers in lines:
                    p,n,triplet = count_line(facts,answers,k,strict)
                    ps.update(p)
                    ns.update(n)
                    values.append(triplet)
                totals = tuple(map(mean, zip(*values, strict=True)))
                for study in ref:
                    check(study, a, k, strict, ps, ns, values, totals)
                by[a,k,strict] = ps, ns, totals
    return by


def reclassified(by):
    """The only owner Q changes are prefixed S fits in the S-required cases."""
    p, n, main = by["owner", "Q", False]
    pb, nb, bare = by["owner", "Q", True]
    moved = n["S"] - nb["S"]
    extra = bare[1] - main[1]
    require(p == pb and n["X"] == nb["X"] and nb["none"] - n["none"] == moved > 0,
            "unexpected prefix transitions")
    require(main[0] - bare[0] == 2*extra and main[2] - bare[2] == extra, "wrong weight transfer")
    return (f"In owner Q, the bare rule moves {moved} prefixed S replies into neither. "
            f"The excess of neither replies on N over P rises from {n['none']-p['none']} "
            f"to {nb['none']-pb['none']}. The corresponding contribution rises from "
            f"{main[1]:+.5f} to {bare[1]:+.5f}. The increase of {extra:+.5f} is exactly half "
            "the decrease in the S component. A prefixed S now scores zero instead of −1, "
            "which is still different from returning X (+1).")


def render(data,raw):
    by=analysis(data,raw)
    summary,counts=[],[]
    for (a,k,strict),(p,n,series) in by.items():
        name = k+" bare" if strict else k
        summary.append((a,name,*(f"{z:+.5f}" for z in series)))
        counts.append((a,name,*(v[entry] for v in (p,n) for entry in ("X","S","none"))))
    return "\n\n".join([
        "# What makes the E31 switch score positive?",
        "[Results](README.md) · [Code](../../slad/quotation_switch.py) · [Raw replies](raw.tar.xz)",
        "Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.",
        "This is a post-decision decomposition of the existing score. A positive score can arise if the model stops returning X and produces an answer matching neither value. It need not recover the stored answer S. In base and in the unasked and changing controls, S denotes only the nominal reference name.",
        "## The same score in two parts",
        "P comprises U1 and M2, which require X. N comprises M1 and U2, which require S. A single answer scores z = +1 for X, −1 for S, 0 otherwise. Equivalently z = 1 − 2 × I(S) − I(neither). With the same number of P and N cases, B is the mean of z on P minus its mean on N, divided by two.",
        "For each task within each line the S component is the rate fitting S on N minus the rate fitting S on P. The neither component is half the difference between the rates fitting neither name, again N minus P. They add exactly to B before rounding. We average first over tasks then over lines. Both published evaluations were checked on every line.",
        table(["Arm","Set","From S","From neither","B"],summary),
        reclassified(by),
        "## Counts behind the identity",
        "Here the counts pool replies. The means above give tasks equal weight within each line, then give lines equal weight. On Q, R and E a correct prefix is allowed on both sides when computing B. Bare rejects all prefixes. Q bare is shown for owner and across because only those arms enter the two registered strict B checks (claims 4 and 5). A reply fitting neither value can still mention a name or contain a correct result in a different format.",
        table(["Arm","Set","P fits X","P fits S","P neither","N fits X","N fits S","N neither"],counts),
        "No comparison has been added. The new columns explain an existing point estimate. They do not identify a causal mechanism or an unobserved decision by the model."
    ])+"\n"


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8",newline="\n")
    print(render(*(Path(p) for p in sys.argv[1:])),end="")
