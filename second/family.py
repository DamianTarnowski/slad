"""E14. Another family.

python family.py DATA OUT.json low=RUNS high=RUNS
Use RATE:fixed,guard=RUNS for a subset or RATE=- for no arms.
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
import practice
import selective
from dose import RECALL, TIE, location, share
from e01 import STEP, UNTRAINED, mean, plain

RATES = ("low", "high")
ARMS = ("fixed", "mix", "conflict", "guard")
BEFORE = "untrained"
LOST = ": lost against the untrained model"
CHECKS = ("far", "reading", "general")
UNMEASURABLE = "NOT MEASURABLE"


def interval(xs, verdict=False):
    xs = list(xs)
    n = len(xs)
    if verdict and n < 2:
        raise ValueError("a verdict needs at least two lines")
    m = float(mean(xs))
    if n == 1:
        return {"mean": m, "low": None, "high": None}
    if n == 12:
        t = 3.29485911509 if verdict else 2.20098516008
    else:
        t = e01.t_point(n - 1, 1 - 0.05 / 7 if verdict else 0.95)
    h = t * statistics.stdev(xs) / math.sqrt(n)
    return {"mean": m, "low": m - h, "high": m + h}


def average(rows, key):
    return mean(share(row[key]) for row in rows)


def corrections_and_trios(rows, right):
    if len(rows) != len(right):
        raise ValueError("corrections and trios need the same lines")
    gap = interval((share(r["accept_A"]) - share(r["accept_S"]) for r in rows), verdict=True)
    trios = interval(map(share, right), verdict=True)
    recall, accepted = average(rows, "recall_S"), average(rows, "accept_A")
    gates = {selective.RECALL: float(recall), selective.ACCEPT: float(accepted)}
    a = b = "UNDECIDED"
    if gap["low"] > 0.1 + TIE:
        a = "STORED FACTS LOSE MORE"
    elif gap["high"] < -0.1 - TIE:
        a = "STORED FACTS LOSE LESS"
    elif gap["low"] > -0.1 + TIE and gap["high"] < 0.1 - TIE:
        a = "WITHIN TEN POINTS"
    if trios["high"] < 0.1 - TIE:
        b = "FEWER THAN ONE IN TEN"
    elif trios["low"] > 0.1 + TIE:
        b = "MORE THAN ONE IN TEN"
    if recall < RECALL or accepted < Fraction(1, 2):
        a = b = UNMEASURABLE
    return {"a": {"verdict": a, "A - S": gap} | gates,
            "b": {"verdict": b, "right trios": trios, "lines without any": right.count(0)} | gates}


def practised(right, recall):
    if "fixed" not in right or "guard" not in right:
        return {}
    guard = list(map(share, right["guard"]))
    level = interval(guard, verdict=True)

    def compare(other, more, less, key):
        gain = interval((g - share(x) for g, x in zip(guard, right[other], strict=True)), verdict=True)
        word = more if gain["low"] > TIE else less if gain["high"] < -TIE else "NO DIFFERENCE SHOWN"
        return {"verdict": UNMEASURABLE if share(recall) < RECALL else word, key: gain, "recall of C in arm fixed": float(recall)}

    more = "BOTH, MORE OFTEN THAN NOT" if level["low"] > 0.5 + TIE else "MORE OFTEN THAN WITHOUT PRACTICE"
    fixed = compare("fixed", more, "LESS OFTEN THAN WITHOUT PRACTICE", "minus the control")
    out = {"guard against fixed": fixed | {"right trios": level}}
    if "conflict" in right:
        out["guard against conflict"] = compare("conflict", "GUARD MORE OFTEN", "CONFLICT MORE OFTEN", "difference")
    return out


def stubborn(rows):
    gap = interval((share(r["accept_D"]) - share(r["accept_C"]) for r in rows), verdict=True)
    recall = average(rows, "recall_C")
    accepted = {g: average(rows, "accept_" + g) for g in "ADC"}
    word = "STUBBORN" if gap["low"] > TIE else "STUBBORN NOT SHOWN"
    return plain({"verdict": UNMEASURABLE if recall < RECALL else word, "D - C": gap, "recall of C": recall,
                  "accepted corrections": accepted, "limited by the floor": [g for g in "AD" if accepted[g] < Fraction(2, 5)]})


def answers(path, tests):
    texts, cut = {}, set()
    for pos, row in enumerate(e01.read_rows(path), 1):
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise ValueError(f"{path}: missing or invalid question id in answer {pos}")
        i = row["id"]
        if i not in tests or i in texts:
            raise ValueError(f"{path}: duplicate or unexpected answer {i!r}")
        tokens = row.get("tokens")
        if not isinstance(row.get("text"), str) or type(tokens) is not int or tokens < 0:
            raise ValueError(f"{path}: invalid text or token count for {i}")
        texts[i] = row["text"]
        if tokens >= 24:
            cut.add(i)
    if missing := tests - texts.keys():
        raise ValueError(f"{path}: missing answer {min(missing)}")
    return texts, cut


def numbers(line, judge, texts, who, read_before):
    # E01 uses the original name list, even for the look-alikes in telling apart.
    stored = "BCDS" if who in (BEFORE, "fixed") else "BC"
    lists = defaultdict(list)
    for t in line.tests:
        i, kind = t["id"], t["test"]
        label = judge(t, texts[i])
        if kind in e01.LISTED:
            lists[e01.LISTED[kind]].append(label == "right")
            if kind == "read":
                if who == BEFORE and label == "right":
                    read_before.add(i)
                if i in read_before:
                    lists["reading_kept"].append(label == "right")
            continue
        for key, value in e01.from_answer(t, texts[i], label, judge).items():
            for group in e01.groups_of(t["group"], stored):
                lists[key.format(group)].append(value)
    row = {k: mean(v) for k, v in lists.items()}
    return row | e01.derived(row, lists, stored)


def describe(line, judge, who, answers_here, read_before, fixed_hits=None):
    texts, cut = answers_here
    row = numbers(line, judge, texts, who, read_before)
    core, hits = practice.score(line, texts, "C", fixed_hits, "the ordinary training")
    out = {who + ": numbers": row, who + ": trios of C": core}
    counted = hits
    if who in (BEFORE, "fixed"):
        out[who + ": trios of C and D"], counted = line.score(texts, "CD")
    elif who in ("conflict", "guard"):
        out[who + ": trios of D"] = line.score(texts, "D")[0]
    out[who + ": takes the name"] = {f"{k} {g}": x for g in "AD" for k, x in line.takes(texts, g).items()}
    counts = defaultdict(int)
    for t in line.tests:
        counts[t["test"]] += t["id"] in cut
    counts["right trios with a cut answer"] = sum(any(t["id"] in cut for t in line.first[key].values()) for key in counted)
    out[who + ": cut"] = counts
    return out, hits


def comparisons(rows, arms):
    def difference(a, b, keys):
        return {k: rows[a][k] - rows[b][k] for k in keys}

    if "fixed" in arms:
        fixed = rows["fixed: numbers"]
        rows["fixed: A - S"] = {"corrections": fixed["accept_A"] - fixed["accept_S"]}
        for arm in ("conflict", "guard"):
            if arm in arms:
                keys = ("accept_A", "accept_C", "recall_B", "recall_C", *CHECKS)
                delta = difference(arm + ": numbers", "fixed: numbers", keys)
                rows[arm + " - fixed"] = delta | difference(arm + ": trios of C", "fixed: trios of C", selective.SCORES)
    if "untrained: numbers" in rows:
        for arm in arms:
            rows[arm + LOST] = difference("untrained: numbers", arm + ": numbers", ("accept_A", "accept_B", "accept_C", *CHECKS))
        if "mix" in arms:
            rows["parts of E10"] = dose.parts(dose.accepted(rows["untrained: numbers"], rows["mix: numbers"]))


def report(rate, table, losses):
    verdicts = {}
    if "fixed" in losses:
        rows = list(table["fixed: numbers"].values())
        if rate == "low":
            verdicts.update(corrections_and_trios(rows, e01.column(table["fixed: trios of C and D"].values(), "all_three")))
        core = {a: table[a + ": trios of C"].values() for a in losses}
        right = {a: e01.column(t, "all_three") for a, t in core.items()}
        for key, result in practised(right, average(rows, "recall_C")).items():
            result["updates taken"] = {a: average(t, "updated") for a, t in core.items()}
            verdicts["c, " + key] = result
    if rate == "high" and "mix" in losses:
        verdicts["d"] = stubborn(table["mix: numbers"].values())
    bounds = {}
    for what, lines in table.items():
        values = defaultdict(list)
        for row in lines.values():
            for k, v in row.items():
                values[k].append(v)
        bounds[what] = {k: interval(xs) for k, xs in values.items()}
    out = {"verdicts": verdicts, "loss per answer token": losses, "95%": bounds}
    compared = losses if "untrained: numbers" in table else ()
    out["reads less in general"] = {a: all(bounds[a + LOST][k]["low"] > TIE for k in ("far", "reading")) for a in compared}
    return out


def measure(data, runs):
    names = sorted(p.name for p in data.glob("line-*") if p.is_dir())
    if len(names) < 2:
        raise ValueError(f"need at least two line-* directories in {data}")
    arms = {r: runs[r][1] for r in RATES}
    base = runs["low"][0] if "fixed" in arms["low"] else None
    missing = [f"{r}, arm {a}" for r in RATES for a in ARMS if a not in arms[r]]
    shared = ("low", "fixed") if base else next(((r, a) for r in RATES for a in arms[r]), ("high", "fixed"))
    lines, raw, losses = {}, {}, {}
    for name in names:
        with location(*shared, name):
            line = lines[name] = selective.Line(data / name)
            for g in "CD":
                if len(line.select(g, selective.RIGHT)) != 48 * 3:
                    raise ValueError(f"expected 48 trios of {g}")
            ids = {t["id"] for t in line.tests}
            if base:
                raw[BEFORE, name] = answers(base / "fixed" / name / f"answers-{UNTRAINED}.jsonl", ids)
        for rate in RATES:
            for arm, folder in arms[rate].items():
                with location(rate, arm, name):
                    raw[rate, arm, name] = answers(folder / name / f"answers-{STEP}.jsonl", ids)
    for rate in RATES:
        losses[rate] = {a: practice.quarters(rate, a, folder, names) for a, folder in arms[rate].items()}

    tables = {r: defaultdict(dict) for r in RATES}
    for name, line in lines.items():
        with location(*shared, name):
            judge, kept = e01.Judge(line.facts), set()
            before = describe(line, judge, BEFORE, raw[BEFORE, name], kept)[0] if base else {}
        for rate in RATES:
            rows, fixed = before.copy(), None
            for arm in arms[rate]:
                with location(rate, arm, name):
                    baseline = fixed if arm in ("conflict", "guard") else None
                    result, hits = describe(line, judge, arm, raw[rate, arm, name], kept, baseline)
                    rows.update(result)
                    if arm == "fixed":
                        fixed = hits
            comparisons(rows, arms[rate])
            for what, row in rows.items():
                tables[rate][what][name] = row
    rates = {r: report(r, tables[r], losses[r]) for r in RATES}
    return plain({"without a result": missing, "rates": rates, "line by line": tables})


def parse(entries):
    runs = {}
    for entry in entries:
        label, _, path = entry.partition("=")
        rate, colon, subset = label.partition(":")
        if rate not in RATES or rate in runs or not path or (colon and path == "-"):
            raise ValueError(f"invalid or duplicate rate: {entry}")
        chosen = subset.split(",") if colon else ARMS
        if len(set(chosen)) != len(chosen) or not set(chosen) <= set(ARMS):
            raise ValueError(f"invalid or duplicate arm: {entry}")
        root = None if path == "-" else Path(path)
        runs[rate] = root, {a: root / a for a in ARMS if root and a in chosen}
    for rate in RATES:
        if rate not in runs:
            raise ValueError(f"missing rate: {rate}")
    return runs


def main(args):
    if len(args) < 2:
        sys.exit(__doc__)
    data, out, *entries = args
    result = measure(Path(data), parse(entries))
    Path(out).write_text(json.dumps(result, indent=1, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, LookupError, TypeError, ArithmeticError, AttributeError) as error:
        sys.exit(f"E14: {error}")
