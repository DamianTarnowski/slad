"""E30. Equal weight for each task within a line. No decisions over individual replies."""
from collections import Counter
from fractions import Fraction
from math import sqrt
from statistics import stdev

from . import match, relay_data as d, shared, tasks
from .judge import words
from .relay_data import require

QUESTIONS = {"1": ("Direct", "match"), "2": ("Extract", "match"),
             "3": ("Keep", "match"), "4": ("Fresh", "when")}
MARGINS = {"1": .10, "2": -.10}
TOL = 1e-9
POINT95 = {3: 4.30265272975, 12: 2.20098516008}
SHAPES = ("empty", "literal", "normalised", "contains", "rival", "other")
PASS = ("passing-halves", "colon", "wrong-prefix")
CROSS = ("both", "name-only", "task-only", "neither")
PARSER = ("both", "extract-only", "primary-only", "neither")
METRICS = ("pair", "own", "other", "reverse")
TWO_CALLS = ("Fresh", "Keep")


def shape(text, name, rival):
    x, expected = words(text), words(name)
    if not text:
        return "empty"
    if text == name:
        return "literal"
    if x == expected:
        return "normalised"
    if any(x[i:i+len(expected)] == expected for i in range(len(x))):
        return "contains"
    return "rival" if x == words(rival) else "other"


def judge(text, name, task):
    return match.judged({"name": name, "task": task}, text)


def extracted(text, name, task):
    return judge(tasks.split(text)[1], name, task)[match.EXACT]


def label(text, name, task):
    if task == "name":
        return "exact" if words(text) == words(name) else "wrong"
    marks = judge(text, name, task)
    if marks[match.EXACT]:
        return "exact"
    if marks[""]:
        return "forgiven"
    return "stripped" if extracted(text, name, task) else "wrong"


def summary(first, second, reversed_pair):
    return dict(own=first, other=second, pair=first and second, reverse=reversed_pair)


def parsed(have, task, text):
    """Correct side, opposite side, and evidence about the removed material."""
    name, rival = have
    right = judge(text, name, task)
    wrong = judge(text, rival, task)
    pre, result = tasks.split(text)
    suffix = judge(result, name, task)[match.EXACT]
    opposite = judge(result, rival, task)[match.EXACT]
    colon = pre is not None
    return dict(exact=right[match.EXACT], relaxed=right[""], reverse=wrong[match.EXACT],
                extracted=suffix, opposite=opposite, colon=colon,
                wrong=colon and tasks.joined(pre) != tasks.joined(name))


def pair(texts, values, task):
    one, two = (parsed((values[i], values[1-i]), task, t) for i, t in enumerate(texts))
    out = summary(one["exact"], two["exact"], one["reverse"] and two["reverse"])
    out["primary"] = one["exact"] and two["relaxed"]
    extracted = summary(one["extracted"], two["extracted"], one["opposite"] and two["opposite"])
    out["extracted"] = extracted["pair"]
    return out, extracted, (one, two)


def indicators(first, second, labels):
    return labels[(0 if first else 2) + (0 if second else 1)]


def average(values):
    require(values, "no eligible observations")
    return sum(values, Fraction()) / len(values)


def series(values, point=None):
    v = [float(t) for t in values]
    n = len(v)
    center = float(average(values))
    half = (POINT95[n] if point is None else point) * stdev(values) / sqrt(n)
    return dict(lines=v, mean=center, low=center-half, high=center+half)


def load(folder):
    result = {}
    for k in d.LISTS:
        rows = shared.read(folder/(k+".jsonl"))
        require(len(rows) == (24 if k in d.NAMES else 72), f"wrong count {k}")
        for r in rows:
            require(r["id"] not in result and isinstance(r["text"], str) and
                    type(r["tokens"]) is int and 0 <= r["tokens"] <= 64, f"invalid row {k}")
            result[r["id"]] = r
    return result


def line(folder, arm, answers):
    """One arm of one training line. Produce pairs, then fractions over tasks."""
    facts = [f for f in shared.read(folder/"facts.jsonl") if f["group"] == d.e27.GROUP[arm]]
    require(len(facts) == 24, "not 24 targets")
    names = []
    cells = {r: {k: [] for k in d.TASKS} for r in d.ROUTES}
    counts = Counter()
    for f in facts:
        values = (f["new"], f["old"])
        slot = f["slot"]

        def take(route, task):
            return [answers[d.ident(d.key(route, h), task, slot)] for h in d.HALVES]

        first = take("Name", "name")
        ok = [words(q["text"]) == words(values[j]) for j, q in enumerate(first)]
        reverse = all(words(q["text"]) == words(values[1-j]) for j, q in enumerate(first))
        names.append(summary(*ok, reverse))
        for j, q in enumerate(first):
            counts["shape", d.HALVES[j], shape(q["text"], values[j], values[1-j])] += 1
            counts["cut"] += q["tokens"] == 64
            counts["empty"] += q["text"] == ""
        for task in d.TASKS:
            eligible = d.e27.eligible(f, task)
            for route in d.GENERATED:
                answers_here = [q["text"] for q in take(route, task)]
                measured, after, sides = pair(answers_here, values, task)
                measured.update(eligible=eligible, chain=measured["pair"] and all(ok))
                cells[route][task].append(measured)
                if route == "Direct":
                    after.update(eligible=eligible, chain=after["pair"])
                    cells["Extract"][task].append(after)
                if not eligible:
                    continue
                if route in TWO_CALLS:
                    counts[route, task, indicators(all(ok), measured["pair"], CROSS)] += 1
                if route == "Direct":
                    counts[indicators(after["pair"], measured["primary"], PARSER)] += 1
                for h, sub in zip(d.HALVES, sides, strict=True):
                    if sub["extracted"]:
                        counts[route, h, "passing-halves"] += 1
                        counts[route, h, "colon"] += sub["colon"]
                        counts[route, h, "wrong-prefix"] += sub["wrong"]
    name_rates = {k: average([v[k] for v in names]) for k in METRICS}
    by_task = {}
    for route, group in cells.items():
        by_task[route] = {}
        for task, rows in group.items():
            items = [r for r in rows if r["eligible"]]
            metrics = {k: average([x[k] for x in items]) for k in rows[0] if k != "eligible"}
            by_task[route][task] = dict(metrics, n=len(items), both=sum(x["pair"] for x in items),
                                        all=average([r["pair"] for r in rows]))
    return {"tasks": by_task, "counts": counts, "name": name_rates}


def rate(line, route, metric="pair", kinds=d.TASKS):
    return average([line["tasks"][route][task][metric] for task in kinds])


def describe(lines):
    counts = Counter()
    for one in lines:
        counts.update(one["counts"])
    name = {k: series([row["name"][k] for row in lines]) for k in METRICS}
    name.update(cut=counts["cut"], empty=counts["empty"],
                shape={h: {k: counts["shape", h, k] for k in SHAPES} for h in d.HALVES})
    routes, formats = {}, {}

    def scores(route, metrics):
        return {k: series([rate(row, route, k) for row in lines]) for k in metrics}

    for r in d.ROUTES:
        result = scores(r, METRICS)
        result["tasks"] = {}
        for k in d.TASKS:
            rows = [row["tasks"][r][k] for row in lines]
            result["tasks"][k] = dict(n=sum(x["n"] for x in rows), both=sum(x["both"] for x in rows),
                                      pair=series([x["pair"] for x in rows]))
        routes[r] = result
    for r in d.GENERATED:
        formats[r] = scores(r, ("primary", "extracted"))
        for h in d.HALVES:
            formats[r][h] = {k: counts[r, h, k] for k in PASS}
    extracts = {k: counts[k] for k in PARSER}
    extracts.update({k: sum(counts["Direct", h, k] for h in d.HALVES) for k in PASS})
    cross = {r: {task: {k: counts[r, task, k] for k in CROSS} for task in d.TASKS} for r in TWO_CALLS}
    return dict(routes=routes, formats=formats, extract=extracts, cross=cross, name=name)


def verdict(number, low, high):
    what = "MORE" if low > TOL else "FEWER" if high < -TOL else "NO DIRECTION SHOWN"
    n = number[0]
    if n in MARGINS:
        above, below = (("GAIN ABOVE TEN POINTS", "GAIN OF TEN POINTS OR MORE EXCLUDED") if n == "1"
                        else ("LOSS OF TEN POINTS OR MORE EXCLUDED", "MORE THAN TEN POINTS LOST"))
        margin = MARGINS[n]
        what += ", " + (above if low > margin + TOL else below if high < margin-TOL else "SIZE NOT SETTLED")
    return what


def claims(number, results):
    route, b = QUESTIONS[number[0]]
    left, right = results["match"], results[b]
    require(len(left) == len(right) == 12, "missing line")
    variants = ["main", "all", *("no-"+k for k in d.TASKS)]
    if number[0] != "1":
        variants.append("name")
    if number[0] == "2":
        variants.append("name-v-primary")
    out = {}
    for key in variants:
        kinds = [t for t in d.TASKS if "no-"+t != key]
        what = "chain" if key.startswith("name") else "all" if key == "all" else "pair"
        second, other = ("Direct", "primary") if key == "name-v-primary" else (route, what)
        values = [rate(x, "Fresh", what, kinds) - rate(y, second, other, kinds)
                  for x, y in zip(left, right, strict=True)]
        if key == "name-v-primary":
            out[key] = series(values)
        else:
            q = out[key] = series(values, d.POINT)
            q["verdict"] = verdict(number, q["low"], q["high"])
    return out


def evaluate(data, out):
    claim, arms = {}, {}
    for size, suffix in zip(d.SIZES, ("a", "b"), strict=True):
        results = {a: [line(data/n, a, load(out/size/a/n)) for n in d.LINES[a]] for a in d.ARMS}
        arms[size] = {a: describe(v) for a, v in results.items()}
        for number in QUESTIONS:
            claim[number+suffix] = claims(number+suffix, results)
    return dict(claims=claim, arms=arms)
