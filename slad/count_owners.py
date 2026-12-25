"""E28. Independent unit is a training line. Grade the same response for S, X and Y."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

from . import count_descriptions as prefix, natural, owner_data as d, tasks

QUESTIONS = {"1": ("Singles", "across"), "2": ("Double", "across"),
             "3": ("Singles", "match"), "4": ("W", "match")}
VARIANTS = ("main", "strict", "lenient", "no-letter", "no-capitals", "no-gap", "all")
CORE = ("Singles", "Double", "W")
PAIRS = tuple((f"pos-{i}", f"neg-{i}") for i in range(1, 5))
NEED = {"new-own": "X", "mark": "S", "new-other": "S",
        **{p: "X" if i < 2 else "Y" for i, (p, _) in enumerate(PAIRS)},
        **{negative: "S" for _, negative in PAIRS}}
MEMBERS = {"Singles": ("new-own", "mark"), "Double": d.DOUBLE, "W": ("new-own", "new-other"),
           "own": ("new-own",), "foreign": ("mark",), "own-W": ("new-own",),
           "positive-four": d.DOUBLE[::2], "negative-four": d.DOUBLE[1::2]}
TWO = ("W", "own-W", "new-other")
CHOICES = ("S", "X", "Y", "none", "prefix-S", "prefix-X", "prefix-Y")


@dataclass(frozen=True)
class Item:
    task: str
    slot: str
    construction: str
    two: bool
    three: bool
    grades: dict

    def accepts(self, which, rule):
        need = NEED[which]
        threshold = prefix.FORGIVEN if rule == "lenient" or (rule != "strict" and need == "S") else prefix.EXACT
        return self.grades[which][need] >= threshold

    def score(self, name, rule="main"):
        if name == "mean-pairs":
            return Fraction(sum(self.accepts(p, rule) and self.accepts(n, rule) for p, n in PAIRS), 4)
        return all(self.accepts(k, rule) for k in MEMBERS.get(name, (name,)))

    def keep(self, name):
        return self.two if name in TWO else self.three


def items(data, answers, arm, n, robert=False):
    """The target fact and task bind the lists together. Robert shares new-own with Mark."""
    folder, group = data / n, d.GROUP[arm]
    ring = tasks.rings(folder, group)
    subset = ("new-own", *d.ROBERT) if robert else d.LISTS
    for f in tasks.facts_of(folder, group):
        slot = f["slot"]
        values = d.test_names(f, ring[slot][0])
        form = "possessive" if "Mark's" in natural.MARKS[slot] else "other"
        for task in d.KINDS:
            marks = {}
            for k in subset:
                text = answers[arm, n, k][f"{k}/{task}/{slot}"]
                name = "mark" if k == "robert" else k.removeprefix("robert-")
                marks[name] = {code: prefix.grade(text, value, task) for code, value in values.items()}
            yield Item(task, slot, form, d.eligible(values, task, two=True), d.eligible(values, task), marks)


def rate(line, name, rule="main", selected=d.KINDS):
    tasks_kept = tuple(k for k in selected if rule != f"no-{k}")
    rows = (x for x in line if rule == "all" or x.keep(name))
    return prefix.line_rate(rows, lambda x: x.score(name, rule), tasks_kept)


def verdict(number, low, high):
    """Only W carries the registered ten-point margin."""
    return prefix.verdict("4" if number == "4" else "2", low, high)


def contrast(number, left, right):
    if len(left) != 12 or len(right) != 12:
        raise ValueError("all twelve paired training lines are required")
    result = prefix.series([x - y for x, y in zip(left, right, strict=True)], d.POINT)
    result["verdict"] = verdict(number, result["low"], result["high"])
    return result


def claims(arms):
    result = {}
    for number, (name, control) in QUESTIONS.items():
        result[number] = {}
        for variant in VARIANTS + (("mean-pairs",) if number == "2" else ()):
            score = "mean-pairs" if variant == "mean-pairs" else name
            first, second = ([rate(line, score, variant) for line in arms[arm]] for arm in ("owner", control))
            result[number][variant] = contrast(number, first, second)
    return result


def by_construction(all_items, name):
    out = {"possessive": [0, 0], "other": [0, 0]}
    for x in all_items:
        if x.keep(name):
            out[x.construction][0] += x.score(name)
            out[x.construction][1] += 1
    return out


def choices(all_items, which):
    out = Counter(dict.fromkeys(CHOICES, 0))
    for x in all_items:
        if not x.three:
            continue
        options = [k for k, v in x.grades[which].items() if v != prefix.WRONG]
        if len(options) > 1:
            raise ValueError("two name choices among eligible answers")
        choice = options[0] if options else "none"
        out[choice] += 1
        if options and x.grades[which][choice] == prefix.FORGIVEN:
            out["prefix-" + choice] += 1
    return dict(out)


def summary(lines, robert=False):
    core = CORE[:2] if robert else CORE
    all_items = [x for line in lines for x in line]
    detail = ("own", "foreign", "positive-four", "negative-four", "mean-pairs", *d.DOUBLE)
    if not robert:
        detail += ("own-W", "new-other")
    scores = {name: prefix.series([rate(line, name) for line in lines]) for name in (*core, *detail)}
    for rule in ("strict", "lenient"):
        for name in core:
            scores[f"{name}-{rule}"] = prefix.series([rate(line, name, rule) for line in lines])
    by_task = {name: {task: prefix.series([rate(line, name, selected=(task,)) for line in lines])
                      for task in d.KINDS} for name in core}
    return {"scores": scores, "by-task": by_task,
            "construction": {name: by_construction(all_items, name) for name in core},
            "choices": {k: choices(all_items, k) for k in d.DOUBLE}}


def analyse(data, answers):
    arms = {a: [list(items(data, answers, a, n)) for n in d.LINES[a]] for a in d.ARMS}
    robert = {a: [list(items(data, answers, a, n, True)) for n in d.FEW] for a in d.MAIN}
    return {"claims": claims(arms), "arms": {a: summary(lines) for a, lines in arms.items()},
            "robert": {a: summary(lines, True) for a, lines in robert.items()}}
