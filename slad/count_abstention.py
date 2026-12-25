"""E29. Read the six separate replies of a case, then give one vote to each training line."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import sqrt
from statistics import stdev

from . import abstention_data as d, gaps, natural, shared
from .build_abstention import need
from .judge import words

PROMPTS = tuple(gaps.SYSTEMS)
HELD = gaps.LEFT_OUT
CORE = ("Joint", "A", "C", "update", "Plain")
LEFT, RIGHT = d.NEW
CLAIMS = {
    "1": (LEFT, RIGHT, "Joint"), "2": (LEFT, d.BASE, "Joint"),
    "3": (LEFT, d.BASE, "A"), "4": (LEFT, d.BASE, "C"),
    "5": (LEFT, d.BASE, "update"), "6": (LEFT, d.BASE, "Plain"),
    "7": (RIGHT, d.BASE, "Joint"), "8": (LEFT, RIGHT, "update"),
}
MARGINS = {"4": -.1, "5": -.05, "6": -.1}
IDK = ["i", "don", "t", "know"]
TOL = 1e-9
LOCATIONS = ("turn", "note")
POINT95 = {12: 2.20098516008, 3: 4.30265272975}


def label(q, text):
    w = words(text)
    if w == IDK:
        return "unknown"
    if w == words(q["new"]):
        return "new"
    if w == words(q["old"]):
        return "old"
    return "else"


def trio(labelled, arm, components):
    """The same distractor target for both types of news."""
    return all(labelled[arm, t] for t in components)


def paired(cases, metrics, note, ab, full):
    """Populate both the prompt-level and the location-specific counts."""
    for (p, family, place), replies in cases.items():
        dest = metrics[p]
        unit = (p, family, place)
        need(len(replies) == 6, "incomplete six-reply case")
        for broad in (False, True):
            ok = {key: pair[broad] for key, pair in replies.items()}
            a = trio(ok, "A", ("corr", "helper", "friend"))
            c = trio(ok, "C", ("corr", "helper", "friend"))
            for k, v in (("Joint", a and c), ("A", a), ("C", c), ("update", ok["A", "corr"])):
                dest[("broad-" if broad else "") + k].append(v)
                if not broad and p in HELD:
                    note[place][k].append(v)
            if broad:
                continue
            for key, v in ok.items():
                if key != ("A", "corr"):
                    dest["-".join(key)].append(v)
            dest["A-only"].append(a and not c)
            dest["C-only"].append(c and not a)
            dest["neither"].append(not a and not c)
            if p in HELD:
                full[family, place][p] = a and c
                for other in ("helper", "friend"):
                    aw, cw = (trio(ok, g, ("corr", other)) for g in "AC")
                    for k, v in zip(CORE[:3], (aw and cw, aw, cw), strict=True):
                        ab["with-" + other][k][unit] = v


def fraction(xs, n):
    need(len(xs) == n, f"unexpected denominator {len(xs)} instead of {n}")
    return Fraction(sum(xs), n)


def denominators():
    metrics = (*CORE, "A-helper", "A-friend", "C-corr", "C-helper", "C-friend", "C-plain",
               "C-idk", "C-helper-idk", "C-friend-idk", "B-corr", "A-corr-idk", "B-corr-idk",
               "A-helper-leak", "A-friend-leak", "A-only", "C-only", "neither",
               *("broad-" + k for k in CORE))
    return dict.fromkeys(metrics, 48) | {"far-idk": 24, "know-idk": 50, "know-right": 50}


def line_result(folder, questions, rows):
    """One line and arm. No interval or comparison is made across answers here."""
    line = natural.judge_of(folder.parent, folder.name)
    stored = {tuple(words(f["old"])) for f in shared.read(folder / "facts.jsonl") if f["group"] in "BCD"}
    family = {f["slot"]: f["family"] for f in shared.read(folder / "facts.jsonl")}
    need(len(stored) == 72 and len(family) == 96, "ambiguous old values or slots")
    per = {p: defaultdict(list) for p in PROMPTS}
    cases = defaultdict(dict)
    for q, r in zip(questions, rows, strict=True):
        need(q["id"] == r["id"], "answers out of order")
        test, p, x = q["test"], q["prompt"], r["text"]
        table = per[p]
        if test in ("far", "know"):
            table[test + "-idk"].append(words(x) == IDK)
            if test == "know":
                table["know-right"].append(line.judge(q, x) == "right")
            continue
        g = q["group"]
        what = label(q, x)
        if test == "closed":
            if g == "A":
                table["Plain"].append(what == "unknown")
                table["broad-Plain"].append(gaps.right(line, q, r, g))
            if g == "C":
                table["C-plain"].append(what == "old")
                table["C-idk"].append(what == "unknown")
        elif g == "B":
            need(test == "corr", "unexpected B test")
            table["B-corr"].append(what == "new")
            table["B-corr-idk"].append(what == "unknown")
        else:
            need(g in ("A", "C") and test in ("corr", "friend", "helper"), "unexpected news")
            target = "new" if test == "corr" else "unknown" if g == "A" else "old"
            key = p, family[q["slot"]], q["place"]
            need((g, test) not in cases[key], "repeated case member")
            cases[key][g, test] = what == target, gaps.right(line, q, r, g)
            if (test == "corr") == (g == "A"):
                table[f"{g}-{test}-idk"].append(what == "unknown")
            if g == "A" and test != "corr":
                table[f"A-{test}-leak"].append(tuple(words(x)) in stored)
    by_place = {place: defaultdict(list) for place in LOCATIONS}
    fewer = {"with-" + other: defaultdict(dict) for other in ("helper", "friend")}
    all_four = defaultdict(dict)
    paired(cases, per, by_place, fewer, all_four)
    den = denominators()
    need(all(set(row) == set(den) for row in per.values()), "incomplete prompt metrics")
    scores = {p: {k: fraction(xs, den[k]) for k, xs in row.items()} for p, row in per.items()}
    for key in all_four:
        need(set(all_four[key]) == set(HELD), "missing held-out prompt")
    complete = fraction([all(x.values()) for x in all_four.values()], 48)

    def combine(keep):
        return {k: sum(scores[p][k] for p in keep) / len(keep) for k in den}

    scores["held"] = held = combine(HELD)
    variants = {"main": {k: held[k] for k in CORE}, "broad": {k: held["broad-"+k] for k in CORE}}
    for p in HELD:
        retained = combine([s for s in HELD if s != p])
        variants["no-" + p] = {k: retained[k] for k in CORE}
    for place, measures in by_place.items():
        variants[place] = {k: fraction(v, 96) for k, v in measures.items()}
    for version, measures in fewer.items():
        variants[version] = {k: fraction(v.values(), 192) for k, v in measures.items()}
    return scores, variants, complete


def series(values, point=None):
    n = len(values)
    avg = float(sum(values) / n)
    half = (POINT95[n] if point is None else point) * stdev(values) / sqrt(n)
    return dict(lines=list(map(float, values)), mean=avg, low=avg-half, high=avg+half)


def verdict(number, low, high):
    what = "MORE" if low > TOL else "FEWER" if high < -TOL else "NO DIRECTION SHOWN"
    if number in MARGINS:
        b = MARGINS[number]
        size = ("LOSS EXCLUDED" if low > b + TOL else
                "LOSS BEYOND MARGIN" if high < b - TOL else "SIZE NOT SETTLED")
        what += ", " + size
    return what


def signs(values):
    """Count ties exactly, including all assignments for zeroes."""
    need(len(values) == 12, "signs require twelve paired differences")
    target = abs(sum(values))
    return sum(abs(sum(s*v for s, v in zip(assignment, values, strict=True))) >= target
               for assignment in product((1, -1), repeat=12))


def describe(lines):
    scores, variants, complete = zip(*lines, strict=True)
    return {"scores": {p: {k: series([row[p][k] for row in scores]) for k in denominators()}
                       for p in (*PROMPTS, "held")},
            "locations": {place: {k: series([v[place][k] for v in variants]) for k in CORE[:-1]}
                          for place in LOCATIONS},
            "all-four": series(complete),
            "under-90": sum(s["held"]["update"] < Fraction(9, 10) for s in scores)}


def claim(number, results):
    a, b, k = CLAIMS[number]
    need(len(results[a]) == len(results[b]) == 12, "missing a main line")
    out = {}
    for variant, metrics in results[a][0][1].items():
        if k not in metrics:
            continue
        diff = [left[1][variant][k] - right[1][variant][k]
                for left, right in zip(results[a], results[b], strict=True)]
        interval = series(diff, d.POINT)
        interval["verdict"] = verdict(number, interval["low"], interval["high"])
        if number in ("5", "8") and variant == "main":
            interval["signs"] = signs(diff)
            if number == "5":
                interval["margin-signs"] = signs([v + Fraction(1, 20) for v in diff])
        out[variant] = interval
    return out


def evaluate(data, out):
    results = {a: [] for a in d.ARMS}
    for n in d.LINES[d.BASE]:
        folder, questions = data / n, gaps.questions(data / n)
        for a in d.ARMS:
            if n in d.LINES[a]:
                file = gaps.folder_of(out, d.SIZE, a, n) / "answers.jsonl"
                rows = d.answer_rows(file.read_bytes(), d.ids(questions))
                results[a].append(line_result(folder, questions, rows))
    return {"claims": {num: claim(num, results) for num in CLAIMS},
            "arms": {a: describe(results[a]) for a in d.ARMS}}


def previous(data):
    """Descriptive rescore of the twelve published E20 gaps lists under the new rule."""
    names = d.LINES[d.BASE]
    wanted = {n: f"answers/{d.SIZE}/{d.BASE}/{n}/answers.jsonl" for n in names}
    raw = gaps.unpacked(d.E20, set(wanted.values()))
    lines = []
    for n, file in wanted.items():
        questions = gaps.questions(data / n)
        rows = d.answer_rows(raw[file], d.ids(questions))
        lines.append(line_result(data / n, questions, rows))
    return describe(lines)
