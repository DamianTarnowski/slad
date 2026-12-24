"""E11. Practice with news.

python practice.py DATA OUT.json E10.json 5e-5=CONTROL,RUNS 2e-4=CONTROL,RUNS 4e-4=CONTROL,RUNS
Use RATE:read,guard=CONTROL,RUNS for a subset, RATE=- for none, 5e-5:=CONTROL,- for the baseline alone.
"""
import json
import math
import statistics
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import dose
import e01
import later
import selective
from dose import location, share
from e01 import STEP, UNTRAINED, mean, plain

RATES = ("5e-5", "2e-4", "4e-4")
LOW = RATES[0]
ARMS = (*later.ARMS, "guard")
COSTS = later.PRICES["E03"]
LEVEL = 1 - 0.05 / 22
TIE = 1e-9
BEFORE, CONTROL = "untrained", "control"


def wide(values):
    xs = list(values)
    n = len(xs)
    t = 3.94999222088 if n == 12 else e01.t_point(n - 1, LEVEL)
    m = float(mean(xs))
    h = t * statistics.stdev(map(float, xs)) / math.sqrt(n)
    return {"mean": m, "low": m - h, "high": m + h}


def tied(bounds, limit):
    # E11 includes the endpoints of the tie band. Leave the published interval alone.
    return {k: limit if limit - TIE <= x <= limit + TIE else x for k, x in bounds.items()}


def verdicts(rate, table, trios, arms):
    arms = tuple(arms)
    if rate not in RATES or not set(arms) <= set(ARMS):
        raise ValueError("unknown rate or arm")
    if not arms:
        return {}
    if len(table) < 2 or table.keys() != trios.keys():
        raise ValueError("need the same two or more lines in both tables")

    def series(rows, who, key):
        return [share(rows[line][who][key]) for line in table]

    def change(a, b):
        return wide(x - y for x, y in zip(a, b, strict=True))

    recall = mean(series(table, CONTROL, "recall_C"))

    def decide(word):
        return "NOT MEASURABLE" if recall < dose.RECALL else word

    def compare(delta, more, less, key="difference"):
        word = more if delta["low"] > TIE else less if delta["high"] < -TIE else "NO DIFFERENCE SHOWN"
        return {"verdict": decide(word), key: delta}

    out = {}
    if rate != LOW:
        accepted = {w: series(table, w, "corrections") for w in (BEFORE, CONTROL, *arms)}
        lost = change(accepted[BEFORE], accepted[CONTROL])
        first = later.loss_verdict(tied(lost, 0.10))
        middle = [(x + y) / 2 for x, y in zip(accepted[BEFORE], accepted[CONTROL])]
        out["1"] = {}
        for arm in arms:
            half = change(accepted[arm], middle)
            price = {k: change(series(table, CONTROL, k), series(table, arm, k)) for k in COSTS}
            costs = [k for k in COSTS if price[k]["low"] > 0.05 + TIE]
            word = first or later.half_verdict(tied(half, 0), {k: tied(v, 0.05) for k, v in price.items()})
            out["1"][arm] = {"verdict": decide(word), "lost": lost, "beyond half": half, "price": price, "costs": costs}
        if "conflict" in arms and "read" in arms:
            out["2"] = compare(change(accepted["conflict"], accepted["read"]), "CONFLICT ACCEPTS MORE", "READ ACCEPTS MORE")

    right = {w: series(trios, w, "all_three") for w in (CONTROL, *arms)}
    out["3"] = {}
    for arm in arms:
        level = wide(right[arm])
        gain = change(right[arm], right[CONTROL])
        more = "BOTH, MORE OFTEN THAN NOT" if level["low"] > 0.5 + TIE else "MORE OFTEN THAN WITHOUT PRACTICE"
        result = compare(gain, more, "LESS OFTEN THAN WITHOUT PRACTICE", "minus the control")
        out["3"][arm] = result | {"right trios": level}
    if "guard" in arms and "conflict" in arms:
        out["guard against conflict"] = compare(change(right["guard"], right["conflict"]), "GUARD MORE OFTEN", "CONFLICT MORE OFTEN")
    out["recall of C in the control"] = float(recall)
    out["updates taken"] = {w: float(mean(series(trios, w, "updated"))) for w in right}
    return out


def signals(rows, arms):
    def column(who, key):
        return [rows[who][name].get(key) for name in rows[CONTROL]]

    out = {}
    for arm in arms:
        for k in later.RATIOS:
            out[f"{arm} / control, {k}"] = e01.ratio(column(arm, k), column(CONTROL, k))
        for k in later.DIFFERENCES:
            out[f"{arm} - control, {k}"] = e01.difference(column(arm, k), column(CONTROL, k))
    for w in (CONTROL, *arms):
        out[f"{w}, push_C / push_A"] = e01.ratio(column(w, "push_C"), column(w, "push_A"))
    return {k: v and {p: v[p] for p in ("mean", "low", "high")} for k, v in out.items()}


def quarters(rate, who, folder, names):
    reports = []
    for name in names:
        with location(rate, who, name):
            loss = json.loads((folder / name / "stat.json").read_text(encoding="utf-8"))["loss"]
            if [r["step"] for r in loss] != list(range(27, 649, 27)):
                raise ValueError("stat.json needs 24 loss reports at steps 27 through 648")
            if not reports:
                kinds = [k for k in loss[0] if k not in ("step", "grad")]
            for r in loss:
                if not kinds or r.keys() - {"step", "grad"} != set(kinds) or not all(math.isfinite(r[k]) for k in kinds):
                    raise ValueError(f"stat.json has invalid loss at step {r['step']}")
            reports.append(loss)
    return {k: [mean(r[k] for line in reports for r in line[q:q + 6]) for q in range(0, 24, 6)] for k in kinds}


def score(line, texts, group, baseline=None, label="the control"):
    numbers, hits = line.score(texts, group)
    if baseline is not None:
        n = len(line.select(group, selective.RIGHT)) // 3
        numbers["gained on " + label] = Fraction(len(hits - baseline), n)
        numbers["lost on " + label] = Fraction(len(baseline - hits), n)
    return numbers, hits


def describe(rows, name, who, line, texts, won):
    row = rows[who][name]
    for group, prefix in (("C", "trios, "), ("D", "trios of D, ")):
        base = won[group] if who in ARMS else None
        rows[prefix + who][name], hits = score(line, texts, group, base)
        if who == CONTROL:
            won[group] = hits
    rows["update told apart, " + who][name] = {f"{k} {g}": row[f"told_apart_{k}_{g}"] for g in "CA" for k in selective.LOOKS}
    if who != BEFORE:
        before = rows[BEFORE][name]
        lost = {g: before["accept_" + g] - row["accept_" + g] for g in "ABC"}
        rows["lost, " + who][name] = lost | {k: before[k] - row[k] for k in ("far", "reading", "general")}
    if who in ARMS:
        for prefix in ("", "trios, ", "trios of D, "):
            a, b = rows[prefix + who][name], rows[prefix + CONTROL][name]
            rows[prefix + who + " - control"][name] = {k: a[k] - b[k] for k in a if k in b}
        gain = rows[who + " - control"][name]
        rows["gain of C minus gain of A, " + who][name] = {"corrections": gain["accept_C"] - gain["accept_A"]}


def report(rate, rows, arms, losses):
    table = {n: {w: later.for_the_rule(rows[w][n]) for w in (BEFORE, CONTROL, *arms)} for n in rows[BEFORE]}
    trios = {n: {w: rows["trios, " + w][n] for w in (CONTROL, *arms)} for n in table}
    out = verdicts(rate, table, trios, arms)
    intervals = {what: dose.intervals(values) for what, values in rows.items()}
    out["reads less in general"] = {w: all(intervals["lost, " + w][k]["low"] > TIE for k in ("far", "reading")) for w in (CONTROL, *arms)}
    return out | {"signals": signals(rows, arms), "loss per answer token": losses, "95%": intervals}


def measure(data, runs, publication):
    base = runs[LOW][0] / "fixed"
    active = {r: runs[r][1] for r in RATES if runs[r][1]}
    missing = [f"{r}, arm {a}" for r in RATES for a in ARMS if a not in runs[r][1]]
    with location(LOW, "fixed", "all lines"):
        old = json.loads(publication.read_text(encoding="utf-8"))["line by line"]
        names = sorted(p.name for p in data.glob("line-*") if p.is_dir())
    for rate in active:
        with location(rate, "fixed", "all lines"):
            for key in ("arm fixed", BEFORE, "trios"):
                if diff := old[rate][key].keys() ^ set(names):
                    raise ValueError(f"{min(diff)}: DATA and E10/{key} disagree on lines")
    if len(names) < 2:
        raise ValueError(f"need at least two line-* directories in {data}")

    # Check all files before scoring. The step zero pass sets the reading questions kept.
    lines, texts, losses = {}, {}, {}
    for name in names:
        with location(LOW, BEFORE, name):
            line, trio = e01.Line(data / name), selective.Line(data / name)
            lines[name] = line, trio
            for g in "CD":
                if len(trio.select(g, selective.RIGHT)) != 48 * 3:
                    raise ValueError(f"expected 48 trios of {g}")
            texts[LOW, BEFORE, name] = dose.files(base / name, UNTRAINED, line.tests)
        if active and LOW not in active:
            with location(LOW, "fixed", name):
                baseline = e01.read_answers(base / name / f"answers-{STEP}.jsonl", line.tests)
                if not all(isinstance(text, str) for text in baseline.values()):
                    raise ValueError(f"invalid text in answers-{STEP}.jsonl")
                texts[LOW, CONTROL, name] = baseline
    for rate, arms in active.items():
        losses[rate] = {}
        for who, folder in ((CONTROL, runs[rate][0] / "fixed"), *arms.items()):
            losses[rate][who] = quarters(rate, who, folder, names)
            for name in names:
                with location(rate, who, name):
                    texts[rate, who, name] = dose.files(folder / name, STEP, lines[name][0].tests)

    # Reproduce E10's pooled C and D comparisons before judging any practice arm.
    tables = {r: defaultdict(dict) for r in active}
    for name, (line, trio) in lines.items():
        with location(LOW, BEFORE, name):
            before = line.numbers(base / name, UNTRAINED, e01.STORED["fixed"])
            lowest = trio.score(texts[LOW, CONTROL, name], "CD")[1] if active and LOW not in active else None
        for rate, rows in tables.items():
            with location(rate, "fixed", name):
                fixed = line.numbers(runs[rate][0] / "fixed" / name, STEP, e01.STORED["fixed"])
                pooled, hits = score(trio, texts[rate, CONTROL, name], "CD", lowest, "the lowest rate")
                if rate == LOW:
                    lowest = hits
                for key, actual in (("arm fixed", fixed), (BEFORE, before), ("trios", pooled)):
                    dose.check(old[rate][key][name], actual, f"E10/{rate}/{key}/{name}")
                rows[BEFORE][name], rows[CONTROL][name] = before, fixed

    results = {}
    for rate, arms in active.items():
        rows = tables[rate]
        for name, (line, trio) in lines.items():
            won = {}
            for who in (BEFORE, CONTROL, *arms):
                with location(rate, who, name):
                    if who in arms:
                        rows[who][name] = line.numbers(arms[who] / name, STEP, e01.STORED["fixed"])
                    describe(rows, name, who, trio, texts[LOW if who == BEFORE else rate, who, name], won)
        results[rate] = report(rate, rows, arms, losses[rate])
    return plain({"without a result": missing, "rates": results, "line by line": tables})


def parse(entries):
    runs = {}
    for entry in entries:
        label, _, paths = entry.partition("=")
        rate, colon, subset = label.partition(":")
        if rate not in RATES or rate in runs or not paths:
            raise ValueError(f"invalid or duplicate rate: {entry}")
        if paths == "-" and not colon and rate != LOW:
            runs[rate] = None, {}
            continue
        control, _, root = paths.partition(",")
        chosen = subset.split(",") if subset else [] if colon else ARMS
        if not control or control == "-" or not root or (root == "-") != (not chosen):
            raise ValueError(f"{rate} needs CONTROL,RUNS or {rate}:=CONTROL,-")
        if len(set(chosen)) != len(chosen) or not set(chosen) <= set(ARMS):
            raise ValueError(f"invalid or duplicate arm: {entry}")
        runs[rate] = Path(control), {a: Path(root) / a for a in ARMS if a in chosen}
    for rate in RATES:
        if rate not in runs:
            raise ValueError(f"missing rate: {rate}")
    return runs


def main(args):
    if len(args) < 3:
        sys.exit(__doc__)
    data, out, publication, *entries = args
    result = measure(Path(data), parse(entries), Path(publication))
    Path(out).write_text(json.dumps(result, indent=1, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, LookupError, TypeError, ArithmeticError, AttributeError) as error:
        sys.exit(f"E11: {error}")
