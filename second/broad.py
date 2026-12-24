"""E15. Usage: python second/broad.py DATA E12_ANSWERS RUNS ANSWERS OUT.json [RATE ...]"""
import json
import math
import statistics
import sys
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path

import kinds
import selective
from dose import share
from e01 import Judge, mean, t_point
from kinds import LOG, PRACTISED as OLD, UNPRACTISED as NEW, interval

RESULTS = Path(__file__).resolve().parents[1] / "results"
RATES = ("5e-5", "2e-4")
ARMS = ("broad-a", "broad-b")
IN_A = {"denied", "rumour", "dream"}
GROUPS = {"H": NEW, "K": NEW, "P": OLD}
MIXED = "2, mixed answers counted as right"
TIE = 1e-9


def pooled(a, b, group):
    """One line. Select the arm before averaging kinds, including for the log odds."""
    numbers = {}
    for key in a:
        kind, _, metric = key.partition(": ")
        if kind not in GROUPS[group]:
            continue
        if group == "P":
            x, y = a[key], b[key]
            numbers[key] = mean((share(x), share(y))) if metric == "net" else mean((x, y))
        else:
            trained, held = (a, b) if kind in IN_A else (b, a)
            numbers[key] = trained[key] if group == "K" else held[key]
    return numbers | means(numbers, GROUPS[group])


def means(row, names):
    prefix = names[0] + ": "
    metrics = (key[len(prefix):] for key in row if key.startswith(prefix))
    return {"mean: " + what: mean(row[f"{kind}: {what}"] for kind in names) for what in metrics}


def pools(a, b):
    return {g: {line: pooled(a[line], b[line], g) for line in a} for g in GROUPS}


def claim(xs):
    n = len(xs)
    t = 3.49661417325 if n == 12 else t_point(n - 1, 0.995)
    m = float(mean(xs))
    half = t * statistics.stdev(map(float, xs)) / math.sqrt(n)
    return {"mean": m, "low": m - half, "high": m + half}


def side(bounds, limit=0):
    if bounds["low"] > limit + TIE:
        return 1
    if bounds["high"] < limit - TIE:
        return -1
    return 0


def decide(ways, rate):
    a, b = (ways[f"{rate}/{arm}"] for arm in ARMS)
    guard, written = ways[rate + "/guard"], ways["written"]
    if len(a) < 2 or any(w.keys() != a.keys() for w in (b, guard, written)):
        raise ValueError(f"{rate} needs the same two or more lines in all four ways")
    measurable = all(mean(share(row["recall"]) for row in arm.values()) >= Fraction(19, 20) for arm in (a, b))
    combined = pools(a, b)
    h, k, p = (combined[g] for g in "HKP")

    def question(q, left, right, more, less, undecided="NO DIFFERENCE SHOWN", limit=0):
        def values(metric="net", omit=()):
            names = OLD if q == "5" else NEW
            keys = [f"{kind}: {metric}" for kind in names if kind not in omit]
            # Subtract exact shares even for decimal inputs on the edge of the tie band.
            return [mean(share(left[line][key]) - (share(right[line][key]) if right else 0) for key in keys) for line in a]

        bounds = claim(values("net, lenient" if q == MIXED else "net"))
        sign = side(bounds, limit)
        word = more if sign > 0 else less if sign < 0 else undecided
        if not measurable:
            return {"verdict": "NOT MEASURABLE", "difference": bounds}
        result = {"verdict": word, "difference": bounds}
        if q == "5":
            result["a gain"] = side(bounds) < 0
        elif sign and q in ("1", "2", "3", "4"):
            pair = ("denied", "wish") if q == "4" else ("denied", "outdated")
            omissions = [(name,) for name in NEW] + [pair]
            result["not without"] = [" + ".join(omit) for omit in omissions
                                     if side(claim(values(omit=omit)), limit) != sign]
            if q != "3":
                result[LOG] = interval(values(LOG))
                result["also in log odds"] = side(result[LOG]) == sign
        return result

    broad = "BROAD PRACTICE MORE OFTEN"
    text = "WRITTEN FACTS MORE OFTEN"
    return {"1": question("1", h, guard, broad, "GUARD MORE OFTEN"),
            "2": question("2", h, written, broad, text),
            "3": question("3", h, None, "ABOVE HALF", "BELOW HALF", "HALF NOT DECIDED", 0.5),
            "4": question("4", k, h, "MORE IN THE PRACTISED KINDS", "MORE IN THE LEFT-OUT KINDS"),
            "5": question("5", guard, p, "MORE THAN TEN POINTS LOST", "LESS THAN TEN POINTS LOST", "PRICE UNCLEAR", 0.1),
            MIXED: question(MIXED, h, written, broad, text)}


def estimates(rows, other=None):
    first = next(iter(rows))
    if other is None:
        return {key: interval([row[key] for row in rows.values()]) for key in rows[first]}
    return {key: interval([row[key] - other[line][key] for line, row in rows.items()])
            for key in rows[first] if "/" not in key and key in other[first]}


@contextmanager
def checking(way, line):
    try:
        yield
    except (OSError, ValueError, LookupError, TypeError, ArithmeticError, AttributeError) as error:
        raise ValueError(f"{way}, {line}: {type(error).__name__}: {error}") from error


def published(file, ways):
    with checking(", ".join(ways), "all lines"):
        return json.loads((RESULTS / file).read_bytes())["line by line"]


def check(row, reference):
    for key, x in row.items():
        if key not in reference:
            raise ValueError(f"missing published E12 number {key}")
        y = reference[key]
        if type(y) not in (int, float) or not math.isfinite(y) or not float(x) - TIE <= y <= float(x) + TIE:
            raise ValueError(f"E12 {key} was published as {y}, recomputed as {float(x)}")
    if extra := reference.keys() - row.keys():
        raise ValueError(f"missing recomputed E12 number {min(extra)}")


def trios(line, path):
    texts = kinds.answers(path)
    wanted = {test["id"] for test in line.tests}
    if missing := wanted - texts.keys():
        raise ValueError(f"{path} is missing id {min(missing)!r}")
    if extra := texts.keys() - wanted:
        raise ValueError(f"{path} has unknown id {min(extra)!r}")
    return line.score(texts, "C")[0]


def baselines(data, old, rates):
    rows = {w: {} for w in kinds.WAYS if "/" not in w or w.split("/")[0] in rates}
    reference = published("E12/kinds.json", rows)
    lines = {}
    for i in range(1, 13):
        name = f"line-{i:03}"
        with checking("untrained", name):
            line = selective.Line(data / name)
            if len(line.select("C", selective.RIGHT)) != 48 * 3:
                raise ValueError("expected 48 complete trios of C")
            judge = Judge(line.facts)
            lines[name] = line, judge
        for way, table in rows.items():
            with checking(way, name):
                if way not in reference or name not in reference[way]:
                    raise ValueError("the E12 publication lacks this line")
                groups = "CAD" if way.endswith("/mix") else "CA"
                table[name] = kinds.score(old / way / name / "answers.jsonl", line.facts, judge, groups)
                check(table[name], reference[way][name])
    return lines, rows


def measure(data, old, runs, answers, omitted):
    if unknown := set(omitted) - set(RATES):
        raise ValueError(f"unknown rate {min(unknown)!r}")
    rates = [r for r in RATES if r not in omitted]
    lines, rows = baselines(data, old, rates)
    verdicts, differences, trio_rows, trio_intervals = {}, {}, {}, {}
    practice = published("E11/practice.json", [r + "/guard" for r in rates]) if rates else {}
    for rate in rates:
        a, b = (f"{rate}/{arm}" for arm in ARMS)
        guard = {}
        for way in (a, b):
            rows[way], trio_rows[way] = {}, {}
            for name, (line, judge) in lines.items():
                with checking(way, name):
                    scores = kinds.score(answers / way / name / "answers.jsonl", line.facts, judge, "CA")
                    rows[way][name] = {key: x for key, x in scores.items() if "unpractised: " not in key}
                    trio = trio_rows[way][name] = trios(line, runs / way / name / "answers-648.jsonl")
                if name not in guard:
                    with checking(rate + "/guard", name):
                        baseline = practice[rate]["trios, guard"][name]
                        guard[name] = {key: share(baseline[key]) for key in trio}
            trio_intervals[way] = estimates(trio_rows[way])
            trio_intervals[way + " - guard"] = estimates(trio_rows[way], guard)

        verdicts[rate] = decide(rows, rate)
        differences[f"{a} - {b}"] = estimates(rows[a], rows[b])
        for group, table in pools(rows[a], rows[b]).items():
            rows[f"{rate}, {group}"] = table
        for other in ("written", *(f"{rate}/{arm}" for arm in kinds.ARMS)):
            for way in (a, b):
                differences[f"{way} - {other}"] = estimates(rows[way], rows[other])
            for group, names in GROUPS.items():
                way = f"{rate}, {group}"
                target = {line: row | means(row, names) for line, row in rows[other].items()}
                differences[f"{way} - {other}"] = estimates(rows[way], target)

    return {"without a result": [r for r in RATES if r in omitted], "verdicts": verdicts,
            "95%": {way: estimates(table) for way, table in rows.items()}, "differences, 95%": differences,
            "trios, 95%": trio_intervals, "line by line": rows, "trios, line by line": trio_rows}


if __name__ == "__main__":
    if len(sys.argv) < 6:
        sys.exit(__doc__)
    _, data, old, runs, answers, out, *omitted = sys.argv
    try:
        result = measure(Path(data), Path(old), Path(runs), Path(answers), omitted)
        Path(out).write_text(json.dumps(result, default=float, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    except (OSError, ValueError) as error:
        sys.exit(f"E15: {error}")
