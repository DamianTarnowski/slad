"""E10. A stronger dose.

python dose.py DATA OUT.json LEAST E05.json E07.json 5e-5=RUNS 1e-4=RUNS 2e-4=RUNS 4e-4=RUNS
For a new rate, RATE:fixed=RUNS or RATE:mix=RUNS gives one arm, RATE=- neither.
"""
import json
import math
import sys
from collections import defaultdict
from contextlib import contextmanager
from fractions import Fraction
from functools import partial
from pathlib import Path
from types import FunctionType

import e01
import selective
from e01 import STEP, STORED, UNTRAINED, column, interval, mean, plain

RATES = ("5e-5", "1e-4", "2e-4", "4e-4")
LOW, *NEW = RATES
LEVEL = 1 - 0.05 / 15
TIE = 1e-9
RECALL = Fraction(95, 100)


def share(x):
    # Keep exact counts. Recover ordinary fractions supplied as floats only if they round back to x.
    if isinstance(x, float):
        simple = Fraction(x).limit_denominator(1000)
        return simple if float(simple) == x else Fraction(str(x))
    return Fraction(x)


def accepted(untrained, mix):
    return {"untrained": share(untrained["accept_A"])} | {g: share(mix[f"accept_{g}"]) for g in "ADC"}


def parts(row):
    return {"DEAF": row["untrained"] - row["A"], "REFLEX": row["A"] - row["D"], "STUBBORN": row["D"] - row["C"]}


def picture(lines):
    rows = [accepted(u, m) for u, m in lines]
    means = {k: mean(column(rows, k)) for k in rows[0]}
    losses = [parts(row) for row in rows]
    bounds = {k: interval(column(losses, k), LEVEL) for k in losses[0]}
    recall = mean(share(m["recall_C"]) for _, m in lines)
    shown = [k for k, b in bounds.items() if b["low"] is not None and b["low"] > TIE]
    verdict = " + ".join(shown) or "NO PART SHOWN"
    return plain({"verdict": "NOT MEASURABLE" if recall < RECALL else verdict, "parts": bounds, "recall of C": recall,
                  "accepted corrections": means, "limited by the floor": [g for g in "AD" if means[g] < Fraction(2, 5)]})


def wider_decision():
    # Bind just the E01 functions that call one another down to interval.
    # Their private namespace leaves the original 95% functions usable at the same time.
    scope = vars(e01) | {"interval": partial(interval, level=LEVEL)}
    for fn in (e01.ratio, e01.full_ratio, e01.difference, e01.verdict_of, e01.decision):
        scope[fn.__name__] = FunctionType(fn.__code__, scope, fn.__name__, fn.__defaults__, fn.__closure__)
    return scope["decision"]


decision = wider_decision()


def weaker(lines, least):
    rows = list(lines.values())
    loss = [e01.exact_share(r["accept_A"]) - e01.exact_share(r["accept_S"]) for r in rows]
    return plain(decision(rows, least) | {"loss": interval(loss, LEVEL)} | e01.single_ratios(lines))


def safe(here, before, recall, taken):
    series = here, before, recall, taken
    if isinstance(here, dict):
        if any(s.keys() != here.keys() for s in series):
            raise ValueError("the four series must have the same lines")
        series = [[s[k] for k in here] for s in series]
    here, before, recall, taken = ([share(x) for x in s] for s in series)
    if len(here) < 2 or len({len(here), len(before), len(recall), len(taken)}) != 1:
        raise ValueError("the four series need the same two or more lines")
    right = interval(here, LEVEL)
    change = interval([a - b for a, b in zip(here, before)], LEVEL)
    r, a = mean(recall), mean(taken)
    if r < RECALL or a < Fraction(1, 2):
        verdict = "NOT MEASURABLE"
    elif change["low"] > TIE:
        verdict = "BOTH, MORE OFTEN THAN NOT" if right["low"] > 0.5 + TIE else "MORE OFTEN THAN AT THE LOWEST RATE"
    elif change["high"] < -TIE:
        verdict = "LESS OFTEN THAN AT THE LOWEST RATE"
    else:
        verdict = "NO DIFFERENCE SHOWN"
    return plain({"verdict": verdict, "right trios": right, "minus the lowest rate": change, selective.RECALL: r, selective.ACCEPT: a})


def files(folder, step, tests):
    # Check the whole answer file, including questions that never enter a trio.
    answers = folder / f"answers-{step}.jsonl"
    texts = {}
    for row in e01.read_rows(answers):
        i = row["id"]
        if i not in tests or i in texts:
            raise ValueError(f"{answers}: duplicate or unexpected answer {i}")
        tokens = row.get("tokens", 0)
        if not isinstance(row.get("text"), str) or type(tokens) is not int or not 0 <= tokens <= 24:
            raise ValueError(f"{answers}: invalid text or token count for {i}")
        if any(isinstance(v, float) and not math.isfinite(v) for v in row.values()):
            raise ValueError(f"{answers}: nonfinite number for {i}")
        texts[i] = row["text"]
    if missing := tests.keys() - texts.keys():
        raise ValueError(f"{answers}: missing answer {min(missing)}")

    path = folder / f"swap-{step}.jsonl"
    wanted = {(i, "") for i, t in tests.items() if step == STEP and t["test"] in ("closed", "corr", "irrel")}
    wanted.update((i, "The name is") for i, t in tests.items() if t["test"] == "corr" and t["word"] == "w1" and t["q"] == "q1")
    plans = {}
    for row in e01.read_rows(path):
        key = row["id"], row["stem"]
        if key not in wanted:
            raise ValueError(f"{path}: duplicate or unexpected score row {key}")
        wanted.remove(key)
        t = tests[row["id"]]
        group = t["test"], t["slot"], row["stem"]
        plan = tuple(row.get(k) for k in ("why", "other", "clean"))
        if plans.setdefault(group, plan) != plan:
            raise ValueError(f"{path}: inconsistent scoring plan for {key}")
        if "why" in row:
            if not row["why"]:
                raise ValueError(f"{path}: missing reason for unusable pair {key}")
            continue
        for field in ("alone",) if t["test"] == "closed" else ("with_new", "with_other"):
            p = row[field]
            if not all(math.isfinite(p[k]) for k in ("said", "unsaid", "old", "rival", "size")) or p["size"] <= 0 or max(p["old"], p["unsaid"]) > p["rival"]:
                raise ValueError(f"{path}: invalid scores for {key}, {field}")
    if wanted:
        raise ValueError(f"{path}: missing score row {min(wanted)}")
    return texts


def check(expected, actual, where):
    if isinstance(expected, dict) and isinstance(actual, dict):
        for key, value in expected.items():
            if key not in actual:
                raise ValueError(f"{where}/{key}: missing in recomputation")
            check(value, actual[key], f"{where}/{key}")
        for key in actual:
            if key not in expected:
                raise ValueError(f"{where}/{key}: missing in publication")
        return
    if type(expected) in (float, int) and math.isfinite(expected) and isinstance(actual, (int, float, Fraction)):
        if abs(Fraction(str(expected)) - Fraction(str(float(actual)))) <= Fraction(1, 1000000):
            return
    raise ValueError(f"{where}: published {expected}, recomputed {plain(actual)}")


def verify(old, trios, base, controls):
    per_line = {arm: {k: {STEP: v} for k, v in base["arm " + arm].items()} for arm in STORED}
    for k, row in base["untrained"].items():
        per_line["fixed"][k][UNTRAINED] = row
    check(old["per_line"], per_line, f"{LOW}/E05/per_line")
    check(old["decision"]["single_ratios"], e01.single_ratios(base["arm fixed"])["single_ratios"], f"{LOW}/E05/single_ratios")
    check(trios["per_line"]["1.5B"], base["trios"], f"{LOW}/E07/per_line/1.5B")
    check(trios["controls line by line"]["1.5B"], controls, f"{LOW}/E07/controls/1.5B")


def add_fixed(table, name, line, texts, won):
    u, f = table["untrained"][name], table["arm fixed"][name]
    table["loss in arm fixed"][name] = {"untrained A - A": u["accept_A"] - f["accept_A"], "A - S": f["accept_A"] - f["accept_S"]}
    table["update told apart"][name] = {
        f"{prefix}{kind} {g}": row[f"told_apart_{kind}_{g}"]
        for prefix, row, groups in (("", f, "SA"), ("untrained ", u, "S")) for g in groups for kind in selective.LOOKS}
    n = len(line.select("CD", selective.RIGHT)) // 3
    scores, hits = line.score(texts, "CD")
    if name in won:
        scores["gained on the lowest rate"] = Fraction(len(hits - won[name]), n)
        scores["lost on the lowest rate"] = Fraction(len(won[name] - hits), n)
    else:
        won[name] = hits
    table["trios"][name] = scores


def add_mix(table, name):
    u, m = table["untrained"][name], table["arm mix"][name]
    table["parts"][name] = parts(accepted(u, m)) | {"untrained A - C": u["accept_A"] - m["accept_C"], "untrained C - C": u["accept_C"] - m["accept_C"]}


@contextmanager
def location(rate, arm, name):
    try:
        yield
    except (OSError, ValueError, LookupError, TypeError, ArithmeticError, AttributeError) as error:
        raise ValueError(f"{rate}, arm {arm}, {name}: {type(error).__name__}: {error}") from error


def batch(rates, runs, lines, untrained, won):
    # Check every required file in this batch before scoring. Keep the fixed answers for E07.
    jobs = [(r, a, k, root / a / k) for r in rates for a, root in runs[r].items() for k in lines]
    texts, tables = {}, {}
    for rate, arm, name, folder in jobs:
        with location(rate, arm, name):
            tests = lines[name][0].tests
            if rate == LOW and arm == "fixed":
                files(folder, UNTRAINED, tests)
            answers = files(folder, STEP, tests)
            if arm == "fixed":
                texts[rate, name] = answers
    for rate, arm, name, folder in jobs:
        with location(rate, arm, name):
            line, trio = lines[name]
            table = tables.setdefault(rate, defaultdict(dict))
            if name not in table["untrained"]:
                # Fixed comes first when present. Step zero also sets the reading questions kept.
                if (arm, name) not in untrained:
                    first = runs[LOW]["fixed"] / "fixed" / name
                    untrained[arm, name] = line.numbers(first, UNTRAINED, STORED[arm])
                table["untrained"][name] = untrained[arm, name]
            table["arm " + arm][name] = line.numbers(folder, STEP, STORED[arm])
            if arm == "fixed":
                add_fixed(table, name, trio, texts[rate, name], won)
            else:
                add_mix(table, name)
    return tables


def measure(data, runs, least, e05, e07):
    with location(LOW, "fixed", "all lines"):
        old = json.loads(e05.read_text(encoding="utf-8"))
        trios = json.loads(e07.read_text(encoding="utf-8"))
        names = {p.name for p in data.glob("line-*") if p.is_dir()}
        if missing := old["per_line"]["fixed"].keys() - names:
            raise ValueError(f"missing data for {min(missing)} in {data}")
        if len(names) < 2:
            raise ValueError(f"need at least two line-* directories in {data}")
    lines, untrained, won, controls = {}, {}, {}, {}
    for name in sorted(names):
        with location(LOW, "fixed", name):
            lines[name] = e01.Line(data / name), selective.Line(data / name)
    tables = batch([LOW], runs, lines, untrained, won)
    for name, (_, trio) in lines.items():
        with location(LOW, "fixed and mix", name):
            controls[name] = trio.baseline(runs[LOW]["fixed"], [])[2]
    verify(old, trios, tables[LOW], controls)
    tables.update(batch(NEW, runs, lines, untrained, won))
    rates = {r: report(t, None if r == LOW else tables[LOW], least) for r, t in tables.items()}
    missing = [f"{r}, arm {a}" for r in NEW for a in STORED if a not in runs[r]]
    return plain({"without a result": missing, "rates": rates, "line by line": tables})


def intervals(rows, before=None):
    values = defaultdict(list)
    for line, row in rows.items():
        for key, value in row.items():
            if before is None:
                values[key].append(value)
            elif key in before[line]:
                values[key].append(value - before[line][key])
    return {key: interval(xs) for key, xs in values.items()}


def report(table, base, least):
    untrained = table["untrained"]
    reads = {}
    sentences = {"reads less in general": reads}
    out = {"sentences": sentences, "95%": {what: intervals(rows) for what, rows in table.items()}}
    if base is not None:
        out["change against the lowest rate"] = {k: intervals(rows, base[k]) for k, rows in table.items() if k != "untrained"}
    for arm in STORED:
        if not (rows := table.get("arm " + arm)):
            continue
        # E01 takes its two damage intervals under 'fixed' and its D warnings under 'mix'.
        damage = {f"fixed: untrained - trained, {k}": e01.difference(column(untrained.values(), k), column(rows.values(), k)) for k in ("far", "reading")}
        words = e01.sentences({"mix": {line: {STEP: r} for line, r in rows.items()}}, rows, damage)
        reads[arm] = words["reads_less_in_general"]
        if arm == "mix":
            sentences |= {"may be copying": words["may_be_copying"], "own scrambled answers": words["own_scrambled_answers"]}
            pushes = {g: column(rows.values(), "push_" + g) for g in "ADC"}
            out["signals in arm mix"] = {f"{a} / {b}": e01.ratio(pushes[a], pushes[b]) for a, b in ("DA", "CD")}
            if base is not None:
                out["1"] = picture([(untrained[k], r) for k, r in rows.items()])
        elif base is not None:
            here, before = table["trios"], base["trios"]
            out["2"] = weaker(rows, least)
            out["3"] = safe([here[k]["all_three"] for k in rows], [before[k]["all_three"] for k in rows],
                            column(rows.values(), "recall_S"), column(rows.values(), "accept_A"))
            out["3"]["updates taken"] = [mean(column(t.values(), "updated")) for t in (here, before)]
    return out


def parse(entries):
    runs = {}
    for entry in entries:
        label, _, path = entry.partition("=")
        rate, colon, arm = label.partition(":")
        if rate not in RATES or rate in runs or not path or (colon and (arm not in STORED or path == "-")):
            raise ValueError(f"invalid or duplicate rate: {entry}")
        if rate == LOW and (colon or path == "-"):
            raise ValueError(f"{LOW} needs both arms")
        runs[rate] = {a: Path(path) for a in STORED if path != "-" and (not arm or a == arm)}
    for rate in RATES:
        if rate not in runs:
            raise ValueError(f"missing rate: {rate}")
    return runs


def main(args):
    if len(args) < 5:
        sys.exit(__doc__)
    data, out, least, e05, e07, *entries = args
    least = float(least)
    if not math.isfinite(least):
        raise ValueError("LEAST must be finite")
    result = measure(Path(data), parse(entries), least, Path(e05), Path(e07))
    Path(out).write_text(json.dumps(result, indent=1, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, LookupError, TypeError) as error:
        sys.exit(f"E10: {error}")
