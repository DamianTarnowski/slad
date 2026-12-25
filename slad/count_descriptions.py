"""E27. Score both possible names, then aggregate within task, within line, across lines."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from math import sqrt
from statistics import stdev

from . import description_data as study, match, world
from .shared import read

PAIRS = {"W": ("new-own", "new-other"), "F": ("new-own", "new-family"),
         "Ww": ("words-own", "words-other"), "Fw": ("words-own", "words-family")}
VARIANTS = ("main", "no-letter", "no-capitals", "no-gap", "lenient", "strict", "all")
CLAIMS = {"1": (("match", "Ww", "right"), ("match", "W", "right")),
          "2": (("match", "Ww", "right"), ("when", "Ww", "right")),
          "3": (("match", "Fw", "right"), ("match", "Fw", "reverse")),
          "4": (("match", "Fw", "right"), ("match", "F", "right"))}
DIRECTION = ("MORE", "FEWER", "NO DIRECTION SHOWN")
SIZE = ("LOSS OF TEN POINTS OR MORE EXCLUDED", "MORE THAN TEN POINTS LOST", "SIZE NOT SETTLED")
EPSILON = 1e-9
WRONG, FORGIVEN, EXACT = range(3)
LABEL = ("wrong", "forgiven", "exact")


def grade(text, name, task):
    judged = match.judged({"name": name, "task": task}, text)
    return EXACT if judged[match.EXACT] else FORGIVEN if judged[""] else WRONG


@dataclass(frozen=True)
class Trial:
    slot: str
    task: str
    kind: str
    partner: str
    eligible: bool
    # list -> (grade for the nominal stored name, grade for the new name)
    marks: dict

    def right(self, pair, reverse=False, variant="main"):
        first, second = PAIRS[pair]
        new, stored = (second, first) if reverse else (first, second)
        return (self.marks[new][1] >= (FORGIVEN if variant == "lenient" else EXACT)
                and self.marks[stored][0] >= (EXACT if variant == "strict" else FORGIVEN))

    def choice(self, which):
        old, new = self.marks[which]
        if old and new:
            raise ValueError("ambiguous response in eligible pair")
        return "S" if old else "N" if new else "?"


def trials(folder, size, arm, answers):
    n = folder.name
    facts = read(folder / "facts.jsonl")
    near = study.neighbours(facts, n)
    result = []
    for f in facts:
        if f["group"] != study.GROUP[arm]:
            continue
        slot = f["slot"]
        for task in study.KINDS:
            marks = {}
            for k in study.ASKED[arm]:
                text = answers[size, arm, n, k][f"{k}/{task}/{slot}"]
                marks[k] = (grade(text, f["old"], task), grade(text, f["new"], task))
            result.append(Trial(slot, task, f["type"], near[slot]["group"], study.eligible(f, task), marks))
    if len(result) != 72:
        raise ValueError(f"{n} {arm}: expected 72 tasks")
    return result


def line_rate(items, test, tasks=study.KINDS):
    """The input is one line, after exclusions. Retain the same weight for each task."""
    hits, total = Counter(), Counter()
    for x in items:
        if x.task in tasks:
            hits[x.task] += test(x)
            total[x.task] += 1
    if not tasks or any(not total[k] for k in tasks):
        raise ValueError("empty denominator")
    return sum(Fraction(hits[k], total[k]) for k in tasks) / len(tasks)


def series(values, critical=None):
    if critical is None:
        critical = match.POINTS_95[len(values)]
    avg = float(sum(values) / len(values))
    half = critical * stdev(values) / sqrt(len(values))
    return {"lines": list(map(float, values)), "mean": avg, "low": avg - half, "high": avg + half}


def verdict(number, low, high):
    def relative(boundary, names):
        if low > boundary + EPSILON:
            return names[0]
        if high < boundary - EPSILON:
            return names[1]
        return names[2]

    result = relative(0, DIRECTION)
    if number in ("1", "4"):
        result += ", " + relative(-0.1, SIZE)
    return result


def difference(first, second, number=None):
    values = [a - b for a, b in zip(first, second, strict=True)]
    if not number:
        return series(values)
    if len(values) != 12:
        raise ValueError("a verdict needs twelve lines")
    result = series(values, match.POINT)
    result["verdict"] = verdict(number, result["low"], result["high"])
    return result


def pair_counts(items, pair):
    first, second = PAIRS[pair]
    counts = dict.fromkeys(("NN", "NS", "SN", "SS", "rest", "bare", "prefixed"), 0)
    for x in items:
        key = x.choice(first) + x.choice(second)
        counts["rest" if "?" in key else key] += 1
        if x.right(pair):
            counts["bare" if x.right(pair, variant="strict") else "prefixed"] += 1
    return counts


def by_partner(items):
    counts = defaultdict(lambda: [0] * 6)
    for x in items:
        literal, changed, reverse = x.right("F"), x.right("Fw"), x.right("Fw", reverse=True)
        for i, count in enumerate((1, literal, changed, reverse, changed - reverse, changed - literal)):
            counts[x.partner][i] += count
    return dict(counts)


def breakdown(lines, pair):
    tasks, types, facts = {}, {}, defaultdict(lambda: [0, 0])
    for task in study.KINDS:
        tasks[task] = series([line_rate(line, lambda x: x.right(pair), (task,)) for line in lines])
    for kind in world.TYPES:
        rates, observations = [], 0
        for line in lines:
            subset = [x for x in line if x.kind == kind]
            observations += len(subset)
            if {x.task for x in subset} != set(study.KINDS):
                continue
            rates.append(line_rate(subset, lambda x: x.right(pair)))
        types[kind] = series(rates) if len(rates) == len(lines) else {"n": observations, "mean": None}
    for line in lines:
        for x in line:
            facts[x.slot][0] += x.right(pair)
            facts[x.slot][1] += 1
    return {"tasks": tasks, "types": types, "facts": dict(facts)}


def describe(arm, lines, primary):
    all_items = [x for line in lines for x in line]
    result = {"lists": {}, "pairs": {}, "neither": {}}
    for k in study.ASKED[arm]:
        rates = {}
        for label, idx in (("", int(k in study.OWN)), ("other-", int(k not in study.OWN))):
            for how, minimum in (("main", FORGIVEN), ("exact", EXACT)):
                rates[label + how] = series([line_rate(line, lambda x: x.marks[k][idx] >= minimum)
                                             for line in lines])
        result["lists"][k] = rates
        result["neither"][k] = sum(not any(x.marks[k]) for x in all_items)
    for pair in PAIRS:
        result["pairs"][pair] = {direction: series(primary[arm, pair, direction])
                                 for direction in ("right", "reverse")}
        result["pairs"][pair]["counts"] = pair_counts(all_items, pair)
    if arm in ("match", "when", "text", "read"):
        result["partners"] = by_partner(all_items)
    return result


def rates(lines, variant):
    tasks = tuple(t for t in study.KINDS if variant != f"no-{t}")
    values = {}
    for a, rows in lines.items():
        for pair in PAIRS:
            for direction in ("right", "reverse"):
                key = (a, pair, direction)
                if variant != "main" and not any(key in v for v in CLAIMS.values()):
                    continue
                values[key] = [line_rate(line, lambda x: x.right(pair, direction == "reverse", variant), tasks)
                               for line in rows]
    return values


def analyse(data, size, answers):
    full = {a: [trials(data / n, size, a, answers) for n in study.LINES[a]] for a in study.GROUP}
    lines = {a: [[x for x in line if x.eligible] for line in rows] for a, rows in full.items()}
    primary = rates(lines, "main")
    claims = {k: {} for k in CLAIMS}
    for variant in VARIANTS:
        values = primary if variant == "main" else rates(full if variant == "all" else lines, variant)
        for number, (a, b) in CLAIMS.items():
            claims[number][variant] = difference(values[a], values[b], number)
    beside = {f"{arm}-{p}": difference(primary[arm, p + "w", "right"], primary[arm, p, "right"])
              for arm in ("when", "text", "read") for p in ("W", "F")}
    beside["match-when-Fw"] = difference(primary["match", "Fw", "right"], primary["when", "Fw", "right"])
    return {"claims": claims, "arms": {a: describe(a, rows, primary) for a, rows in lines.items()},
            "beside": beside, "breakdown": {a: {p: breakdown(lines[a], p) for p in PAIRS} for a in ("match", "when")}}
