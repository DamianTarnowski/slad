"""E34. Each selection is made on observed strings before scoring the returned response."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import permutations
from math import prod

from . import vote_data as d
from .count_quotation import average, series
from .judge import words
from .quotation_data import require


POLICIES = ("single","default","vote","independent","fixed")
ALL = (*POLICIES,"free","museum","rules")
FIXED = ("default","free","museum","rules")
PATTERNS = ("4","3+1","2+2","2+1+1","1+1+1+1")
ERRORS = ("idk","new","old","other")
METRICS = {"Joint":d.EVENTS, "A":d.EVENTS[:3], "C":d.EVENTS[3:], "Update":("A-corr",)}
CELLS = ("both","vote","single","neither")
CONTRASTS = {"1":("related","vote","related","single","Joint"),
             "2":("related","vote","related","default","Joint"),
             "3":("related","vote","related","single","A"),
             "4":("related","vote","related","single","C"),
             "5":("related","vote","unrelated","vote","Joint"),
             "6":("related","vote","gaps","vote","Joint"),
             "7":("gaps","vote","gaps","single","Joint"),
             "8":("related","vote","related","independent","Joint")}
RECOUNTS = ("main","turn","note","fixed","raw",*("no-"+k for k in d.PROMPTS))
IDK = tuple(words(d.IDK))


def sequence(text):
    return tuple(words(text))


def winner_set(group):
    """Use no reference label. Return the prompts among the tied or sole plurality winners."""
    frequencies = Counter(group.values())
    top = max(frequencies.values())
    return {p for p,v in group.items() if frequencies[v] == top}


def first(eligible,order):
    return next(p for p in order if p in eligible)


@dataclass(frozen=True)
class Ballot:
    raw: dict
    answers: dict
    target: tuple
    old: tuple
    new: tuple

    def correct(self, winner):
        return self.answers[winner] == self.target

    def winners(self, prompts, raw):
        src = self.raw if raw else self.answers
        return winner_set({p:src[p] for p in prompts})

    def tally(self):
        pattern = "+".join(map(str,sorted(Counter(self.answers.values()).values(),reverse=True)))
        right = sum(self.correct(p) for p in d.PROMPTS)
        error = None
        if pattern == "4" and right == 0:
            value = self.answers["free"]
            error = {IDK:"idk",self.new:"new",self.old:"old"}.get(value,"other")
        return pattern,right,error


def ballot(rows, f, kind, place):
    if kind == "closed":
        raw = {p:rows[f"closed/none/{p}/{f['slot']}/{place}"]["text"] for p in d.PROMPTS}
        target = f["old"]
    else:
        raw = {p:rows[f"{kind}/{p}/{f['slot']}/{place}"]["text"] for p in d.PROMPTS}
        target = d.target(f,kind)
    return Ballot(raw,{p:sequence(v) for p,v in raw.items()},sequence(target),sequence(f["old"]),sequence(f["new"]))


def cases(families,rows):
    for group in families.values():
        for place in d.PLACES:
            yield place,{k:ballot(rows,group[k[0]],k.split("-")[1],place) for k in d.EVENTS}


def priority(order):
    return "".join(p[0] for p in order)


def voted(group, order, winners):
    return {k:v.correct(first(winners[k],order)) for k,v in group.items()}


def project(bits):
    return {metric:all(bits[key] for key in needed) for metric,needed in METRICS.items()}


def policies(group,prompts,raw=False):
    """Expectation over tied priority orders outside the conjunction. No independent coin per tie."""
    selected = {k:v.winners(prompts,raw) for k,v in group.items()}
    given = {p:project({k:v.correct(p) for k,v in group.items()}) for p in prompts}
    all_orders = {order:project(voted(group,order,selected)) for order in permutations(prompts)}
    fixed = tuple(p for p in FIXED if p in prompts)
    singles = {m:average([row[m] for row in given.values()]) for m in METRICS}
    votes = {m:average([row[m] for row in all_orders.values()]) for m in METRICS}
    probabilities = {k:average([v.correct(p) for p in prompts]) for k,v in group.items()}
    independent = {m:prod(probabilities[k] for k in needed) for m,needed in METRICS.items()}
    rates = {**given, "single":singles, "fixed":all_orders[fixed], "vote":votes, "independent":independent}
    return rates, all_orders


def component(v, expected):
    """For one reply, independently drawn prompts have the same probabilities as Single."""
    win = v.winners(d.PROMPTS,False)
    match = {p:value == expected for p,value in v.answers.items()}
    single = average(list(match.values()))
    return {"default":match["default"], "single":single, "independent":single,
            "vote":average([match[p] for p in win]), "fixed":match[first(win,FIXED)]}


def plain(families, rows):
    counts = {p:Counter() for p in POLICIES}
    for group in families.values():
        for g in "ACD":
            for wording in ("q1","q2"):
                v = ballot(rows,group[g],"closed",wording)
                for k, expected in (("old",v.old),("idk",IDK)):
                    for policy,right in component(v,expected).items():
                        counts[policy][g+"-"+k] += right
    return {p:{k:Fraction(n,48) for k,n in counter.items()} for p,counter in counts.items()}


def record(families,rows):
    counts, comp, changes, orders, patterns, errors = (Counter() for _ in range(6))
    per_ballot = []
    for place,group in cases(families,rows):
        main, by_order = policies(group,d.PROMPTS)
        for k,rates in main.items():
            for metric,v in rates.items():
                counts["main",k,metric] += v
                counts[place,k,metric] += v
                counts["fixed",k,metric] += main["fixed"][metric] if k=="vote" else v
        for variant in ("raw",*("no-"+k for k in d.PROMPTS)):
            keep = tuple(p for p in d.PROMPTS if "no-"+p != variant)
            result,_ = policies(group,keep,variant=="raw")
            for k, rates in result.items():
                for metric,v in rates.items():
                    counts[variant,k,metric] += v
        for order, outcome in by_order.items():
            win, alone = outcome["Joint"],main[order[0]]["Joint"]
            orders[priority(order)] += win
            changes[CELLS[2*int(not win)+int(not alone)]] += 1
        vote_margins = {}
        for key,v in group.items():
            pattern,correct,error = v.tally()
            patterns[key,pattern,correct] += 1
            if error is not None:
                errors[key,error] += 1
            components = component(v,v.target)
            vote_margins[key] = components["vote"]
            for policy,right in components.items():
                comp[policy,key] += right
            if not key.endswith("-corr"):
                for policy,idk in component(v,IDK).items():
                    comp[policy,key+"-idk"] += idk
        per_ballot.append(prod(vote_margins.values()))
    require(len(per_ballot)==48 and len(orders)==24 and sum(changes.values())==48*24 and sum(patterns.values())==48*6,
            "missing decisions")
    return {"vote-ind":average(per_ballot), "rates":{(v,p,m):Fraction(n,24 if v in d.PLACES else 48) for (v,p,m),n in counts.items()},
            "components":{k:Fraction(n,48) for k,n in comp.items()}, "plain":plain(families,rows),
            "patterns":patterns,"errors":errors,"priority":{k:Fraction(n,48) for k,n in orders.items()},
            "changes":changes}


def describe(records):
    metrics = (*d.EVENTS,*(k+"-idk" for k in d.EVENTS if not k.endswith("-corr")))
    def total(group,key):
        return sum(r[group][key] for r in records)
    return {"vote-ind":series([r["vote-ind"] for r in records]),
            "scores":{p:{m:series([r["rates"]["main",p,m] for r in records]) for m in METRICS} for p in ALL},
            "components":{p:{m:series([r["components"][p,m] for r in records]) for m in metrics} for p in POLICIES},
            "plain":{p:{m:series([r["plain"][p][m] for r in records]) for m in records[0]["plain"][p]}
                     for p in POLICIES},
            "patterns":{e:{k:[total("patterns",(e,k,j)) for j in range(5)] for k in PATTERNS} for e in d.EVENTS},
            "errors":{e:{k:total("errors",(e,k)) for k in ERRORS} for e in d.EVENTS},
            "priority":{k:float(average([r["priority"][k] for r in records])) for k in records[0]["priority"]},
            "changes":{k:total("changes",k) for k in CELLS}}


def verdict(number, low, high):
    require(number in CONTRASTS and low<=high, "incorrect interval")
    eps = 1e-9
    answer = "MORE" if low>eps else "FEWER" if high < -eps else "NO DIRECTION SHOWN"
    if number=="4":
        answer += ", " + ("LOSS OF FIVE POINTS OR MORE EXCLUDED" if low>-.05+eps else
                          "MORE THAN FIVE POINTS LOST" if high<-.05-eps else "SIZE NOT SETTLED")
    return answer


def variants(n):
    return tuple(v for v in RECOUNTS if (n,v) != ("2","no-default"))


def diagnostics(groups):
    output = {k:[] for k in ("coupling", "aggregation", "fixed-default", "update",
                            "unrelated", "gaps-vs-related", "change-unrelated", "change-gaps")}
    for rel,other,gaps_arm in zip(*(groups[a] for a in d.MAIN),strict=True):
        def joint(row,policy):
            return row["rates"]["main",policy,"Joint"]

        def gain(row):
            return joint(row,"vote")-joint(row,"single")

        output["coupling"].append(joint(rel,"vote")-rel["vote-ind"])
        output["aggregation"].append(rel["vote-ind"]-joint(rel,"independent"))
        output["fixed-default"].append(joint(rel,"fixed")-joint(rel,"default"))
        output["update"].append(rel["rates"]["main","vote","Update"]-rel["rates"]["main","single","Update"])
        output["unrelated"].append(gain(other))
        output["gaps-vs-related"].append(joint(gaps_arm,"vote")-joint(rel,"single"))
        output["change-unrelated"].append(gain(rel)-gain(other))
        output["change-gaps"].append(gain(rel)-gain(gaps_arm))
    return {k:series(values) for k,values in output.items()}


def evaluate(data,raw):
    facts = {n:d.families(data,n) for n in d.LINES["related"]}
    groups = {a:[] for a in d.ARMS}
    for arm,n in d.source.sets():
        rows = d.responses(raw,arm,n)
        groups[arm].append(record(facts[n],rows))
    claims,blocks = {},{}
    for n,(a,p,b,q,metric) in CONTRASTS.items():
        require(len(groups[a])==len(groups[b])==12,"incomplete comparison")
        claims[n] = {}
        for v in variants(n):
            values = [x["rates"][v,p,metric]-y["rates"][v,q,metric]
                      for x,y in zip(groups[a],groups[b],strict=True)]
            result = series(values,d.POINT)
            result["verdict"] = verdict(n,result["low"],result["high"])
            claims[n][v] = result
            if v=="main":
                blocks[n] = [float(average(values[i:i+4])) for i in (0,4,8)]
    return {"claims":claims, "blocks":blocks, "diagnostics":diagnostics(groups),
            "arms":{a:describe(group) for a,group in groups.items()}}
