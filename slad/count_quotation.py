"""E31. The all-four rule and the signed switch score measure different outcomes."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from math import sqrt
from statistics import stdev

from . import count_descriptions as prefix, quotation_data as d, shared, tasks
from .judge import words
from .quotation_data import require

GRADES = ("wrong", "forgiven", "exact")
LABELS = (*GRADES, "other-exact", "other-forgiven")
COMPONENTS = {"first": ("U1","M1"), "second": ("M2","U2"),
              "user": ("U1","U2"), "Mark": ("M2","M1")}
CHOICES = ("X", "S", "none", "prefix-X", "prefix-S")
POINT95 = {3:4.30265272975, 12:2.20098516008}
TOL = 1e-9
CONTRASTS = {"1": ("owner","Q","across","Q"), "2": ("owner","E","across","E"),
             "3": ("owner","Q","owner","E"), "4": ("owner","B-Q",None,None),
             "5": ("owner","B-Q","across","B-Q")}


def grade(text, name, task):
    if task == "name":
        return prefix.EXACT if words(text) == words(name) else prefix.WRONG
    return prefix.grade(text, name, task)


def label(text, target, opposite, task):
    right = grade(text,target,task)
    other = grade(text,opposite,task)
    require(not (right and other), "both grades passed on an eligible trial")
    return "other-" + GRADES[other] if other else GRADES[right]


@dataclass(frozen=True)
class Answer:
    x: int
    s: int
    need_x: bool

    def right(self, rule="main"):
        use_x = self.need_x != (rule == "reverse")
        threshold = prefix.EXACT if rule == "strict" or (use_x and rule != "lenient") else prefix.FORGIVEN
        return (self.x if use_x else self.s) >= threshold

    def z(self, strict=False):
        require(not (self.x and self.s), "both answers passed on an eligible case")
        threshold = prefix.EXACT if strict else prefix.FORGIVEN
        return int(self.x >= threshold) - int(self.s >= threshold)


def signed(answers, strict=False):
    """The two equally weighted pairs of differences have the same mean."""
    z = {k:v.z(strict) for k,v in answers.items()}
    parts = {k:Fraction(z[a]-z[b],2) for k,(a,b) in COMPONENTS.items()}
    b = (parts["first"]+parts["second"])/2
    require(b == (parts["user"]+parts["Mark"])/2, "component arithmetic")
    return b, parts


@dataclass(frozen=True)
class Case:
    task: str
    keep: bool
    sides: dict

    def passes(self, rule="main", members=None):
        keys = self.sides if members is None else members
        return all(self.sides[k].right(rule) for k in keys)


def load(folder):
    said, lengths = {}, {}
    for k in d.LISTS:
        items = shared.read(folder/(k+".jsonl"))
        require(len(items) == (24 if k.startswith("Name-") else 72), f"wrong count: {k}")
        for t in items:
            require(t["id"] not in said and type(t["tokens"]) is int and 0 <= t["tokens"] <= 64
                    and isinstance(t["text"],str), f"invalid row {k}")
            said[t["id"]] = t["text"]
        lengths[k] = {"empty":sum(t["text"]=="" for t in items), "cut":sum(t["tokens"]==64 for t in items)}
    return said, lengths


def cases(facts, said, section):
    for f in facts:
        slot, x, s = f["slot"], f["new"], f["old"]
        for task in (("name",) if section=="Name" else d.TASKS):
            eligible = task != "letter" or d.e28.eligible({"S":s,"X":x},task,two=True)
            record = {}
            for k in d.sections(section):
                case = k if section=="Literal" else k.split("-")[1]
                identity = f"{k}/{task}/{slot}"
                text = said.pop(identity)
                a = Answer(grade(text,x,task), grade(text,s,task), case in d.NEW)
                require(not (eligible and a.x and a.s), f"{identity} fits both names")
                record[case] = a
            yield Case(task,eligible,record)


def average(values):
    require(values, "no eligible observations")
    return sum(values,Fraction()) / len(values)


def series(values, critical=None):
    n = len(values)
    m = float(average(values))
    half = (POINT95[n] if critical is None else critical) * stdev(values) / sqrt(n)
    return dict(lines=list(map(float,values)), mean=m, low=m-half, high=m+half)


def by_task(items, measure, selection):
    return {k:average([measure(x) for x in items if x.task == k]) for k in selection}


def record(facts, folder):
    """Every required list is consumed once. Each rate is computed on its own eligible set."""
    said, lengths = load(folder)
    scores, parts, choices, counts, components, rates = {}, {}, Counter(), {}, {}, {}
    for section in d.SECTIONS:
        all_cases = list(cases(facts,said,section))
        kept = [v for v in all_cases if v.keep]
        kinds = ("name",) if section == "Name" else d.TASKS

        def means(measure):
            return average(list(by_task(kept,measure,kinds).values()))

        scores[section] = means(lambda x:x.passes())
        scores[section+"-reverse"] = means(lambda x:x.passes("reverse"))
        keys = d.LITERAL if section=="Literal" else d.CASES
        parts[section] = {k:means(lambda x:x.passes(members=[k])) for k in keys}
        if section != "Literal":
            parts[section].update({k:means(lambda x:x.passes(members=indices))
                                   for k,indices in COMPONENTS.items()})
        if section == "Name":
            continue
        scores[section+"-strict"] = means(lambda x:x.passes("strict"))
        counts[section] = {k: (sum(v.task==k for v in kept),
                                sum(v.task==k and v.passes() for v in kept)) for k in kinds}
        rates[section] = {rule:by_task(group, lambda x:x.passes(rule),kinds)
                          for rule,group in (("main",kept),("strict",kept),("lenient",kept),("all",all_cases))}
        if section == "Literal":
            continue
        measure = "B-"+section
        rates[measure] = {rule:by_task(kept,lambda x:signed(x.sides,rule=="strict")[0],kinds)
                          for rule in ("main","strict")}
        scores[measure] = average(list(rates[measure]["main"].values()))
        components[section] = {k:means(lambda x:signed(x.sides)[1][k]) for k in COMPONENTS}
        for item in kept:
            for case, mark in item.sides.items():
                choice = "X" if mark.x else "S" if mark.s else "none"
                choices[section, case, choice] += 1
                if max(mark.x,mark.s) == prefix.FORGIVEN:
                    choices[section, case, "prefix-"+choice] += 1
    require(not said, "unexpected unconsumed answers")
    return dict(scores=scores,parts=parts,choices=choices,counts=counts,components=components,
                lengths=lengths,rates=rates)


def describe(items):
    def sections(key):
        return {s: {k:series([v[key][s][k] for v in items]) for k in part}
                for s,part in items[0][key].items()}

    choices = Counter()
    for v in items:
        choices.update(v["choices"])
    tasks_out = {}
    for s in ("Q","R","E","Literal"):
        tasks_out[s] = {}
        for task in d.TASKS:
            tasks_out[s][task] = dict(pair=series([v["rates"][s]["main"][task] for v in items]),
                                      n=sum(v["counts"][s][task][0] for v in items),
                                      right=sum(v["counts"][s][task][1] for v in items))
    return {"scores": {k:series([v["scores"][k] for v in items]) for k in items[0]["scores"]},
            "parts":sections("parts"), "components":sections("components"), "by-task":tasks_out,
            "choices":{s:{case:{k:choices[s,case,k] for k in CHOICES} for case in d.CASES}
                       for s in ("Q","R","E")},
            "lengths":{k:{m:sum(v["lengths"][k][m] for v in items) for m in ("empty","cut")}
                       for k in d.LISTS}}


def verdict(number, low, high):
    what = "MORE" if low > TOL else "FEWER" if high < -TOL else "NO DIRECTION SHOWN"
    if number=="3":
        what += ", " + ("LOSS OF TEN POINTS OR MORE EXCLUDED" if low > -.1 + TOL else
                        "MORE THAN TEN POINTS LOST" if high < -.1 - TOL else "SIZE NOT SETTLED")
    return what


def variants(number):
    keys = ["main","strict","no-letter","no-capitals","no-gap"]
    if number in ("1","2","3"):
        keys += ["lenient","all"]
    if number != "2":
        keys.append("R")
    return keys


def line_value(record, metric, version):
    if version=="R":
        metric = {"B-Q":"B-R","Q":"R"}.get(metric,metric)
    rule = version if version in ("lenient","strict","all") else "main"
    return average([record["rates"][metric][rule][k] for k in d.TASKS if "no-"+k != version])


def claims(groups):
    output = {}
    for n,(a,x,b,y) in CONTRASTS.items():
        one = output[n] = {}
        require(len(groups[a])==12 and (not b or len(groups[b])==12), "incomplete main arm")
        for v in variants(n):
            values = [line_value(groups[a][i],x,v) - (line_value(groups[b][i],y,v) if b else 0)
                      for i in range(12)]
            item = one[v] = series(values, d.POINT)
            item["verdict"] = verdict(n,item["low"],item["high"])
    return output


def evaluate(data, out, baseline=None):
    groups = {a:[] for a in d.ARMS}
    for a,n in d.jobs():
        facts = tasks.facts_of(data/n,d.e28.GROUP[a])
        require(len(facts)==24, "not 24 targets")
        groups[a].append(record(facts,out/d.SIZE/a/n))
    if baseline is not None:
        for version in variants("3"):
            values = [line_value(row, "E", version) for row in groups["owner"]]
            baseline[version] = dict(series(values), floor=average(values) <= Fraction(1,10))
    return {"claims":claims(groups),"arms":{a:describe(items) for a,items in groups.items()}}


def blocks(result):
    return {n:[float(average(variants["main"]["lines"][j:j+4])) for j in (0,4,8)]
            for n,variants in result["claims"].items()}
