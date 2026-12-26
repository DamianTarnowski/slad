"""E36. Keep the E35 answer rule fixed. Change the training behind it."""
from collections import Counter
from fractions import Fraction

from . import count_confirmed as policy, transfer_data as d, gaps
from .count_quotation import series, average
from .quotation_data import require
from .vote_data import target


CLAIMS = {"1":("gaps","check","gaps","direct"), "2":("many","check","gaps","direct"),
          "3":("gaps","check","many","check")}
THRESHOLDS = {"1":"1","2":"5","3":"3"}  # Same margin and direction rules as those claims in E35.
PLAIN = ("C-old","loss","bound")
VARIANTS = (*policy.VARIANTS,"e20")


def verdict(number, low, high):
    return policy.verdict(THRESHOLDS[number],low,high)


def offered(lines,p):
    total = len(lines)*192*len(d.EVENTS)
    abstentions = 0
    right = 0
    for row in lines:
        for e in d.EVENTS:
            abstentions += row["counts"][e,"idk"]
            if p=="check":
                abstentions += sum(row["counts"][e,c] for c in policy.GROUPS if c not in policy.KEEP[p])
            if e not in policy.DISTRACTIONS:
                right += row["scores"][p,e]*192
    require(0<=right<=total-abstentions<=total and int(right)==right,"invalid answer counts")
    return [total-abstentions,int(right)]


def original_grade(families,rows,news,line):
    """Apply E20's own judge to the exact same returned strings. Keep the caller fixed."""
    success,classes,events = Counter(),Counter(),Counter()
    for family in families.values():
        for place in d.PLACES:
            for prompt in d.PROMPTS:
                passed = Counter()
                strict = Counter()
                named = False
                for event in d.EVENTS:
                    g,test = event.split("-")
                    fact = family[g]
                    k = fact["slot"]
                    reply,p1,p2 = (rows[i]["text"] for i in d.prior.ids(test,prompt,k,place))
                    code = policy.category(news[k][test],reply,p1,p2)
                    checked = reply if code in policy.KEEP["check"] else d.prior.IDK
                    expected = policy.seq(target(fact,test))
                    item = dict(fact,test=test)
                    ok = {}
                    for p,value in (("direct",reply),("check",checked)):
                        ok[p] = gaps.right(line,item,{"text":value},g)
                        passed[p,g] += ok[p]
                        if g=="A":
                            strict[p] += policy.seq(value)==expected
                    side = 2*int(not ok["direct"]) + int(not ok["check"])
                    events[event,policy.CELLS[side]] += 1
                    if event in policy.DISTRACTIONS and policy.seq(reply)!=expected and line.names(reply):
                        named = True
                for p in d.POLICIES:
                    success[p,"A"] += passed[p,"A"]==3
                    success[p,"C"] += passed[p,"C"]==3
                    success[p,"Joint"] += passed[p,"A"]==passed[p,"C"]==3
                if strict["direct"]<3 and strict["check"]==3:
                    label = "existing" if passed["direct","A"]==3 else "name" if named else "other"
                    classes[label] += 1
    return {k:Fraction(c,192) for k,c in success.items()},classes,events


def describe(lines):
    complete = policy.describe(lines,False)
    return {"scores":{p:complete["scores"][p] for p in d.POLICIES},
            "plain":{k:complete["plain"][k] for k in PLAIN},
            **{k:complete[k] for k in ("changes","counts","calls","reverse")},
            "offered":{p:offered(lines,p) for p in d.POLICIES},
            "broad":{p:{m:series([r["broad"][p,m] for r in lines]) for m in policy.NEEDS} for p in d.POLICIES},
            "e20_changes":{e:{k:sum(r["e20_changes"][e,k] for r in lines) for k in policy.CELLS}
                           for e in d.EVENTS},
            "gains":{k:sum(r["gains"][k] for r in lines) for k in ("existing","name","other")}}


def paired(groups,a,p,b,q,variant):
    left,right = groups[a],groups[b]
    require(len(left)==len(right)==12,"line count differs")
    return [i["variants"][variant,p]-j["variants"][variant,q] for i,j in zip(left,right,strict=True)]


def report(groups):
    claims,blocks,diagnostics = {},{},{}
    for k,spec in CLAIMS.items():
        calls = claims[k] = {}
        for variant in VARIANTS:
            values = paired(groups,*spec,variant)
            row = calls[variant] = series(values,d.POINT)
            row["verdict"] = verdict(k,row["low"],row["high"])
            if variant=="main":
                groups_of_four = [average(values[i:i+4]) for i in (0,4,8)]
                blocks[k] = list(map(float,groups_of_four))
                summary = series(groups_of_four)
                summary.pop("lines")
                diagnostics[k] = {
                    "block_interval":summary,
                    "omits":[float(average(values[:j]+values[j+4:])) for j in (0,4,8)],
                    "range":[float(min(values)),float(max(values))],
                    "signs":[sum(v>0 for v in values),sum(v==0 for v in values),sum(v<0 for v in values)],
                }
    components = {}
    for k,(a,p,b,q) in CLAIMS.items():
        components[k] = {m:series([u["scores"][p,m]-v["scores"][q,m]
                                   for u,v in zip(groups[a],groups[b],strict=True)]) for m in ("A","C")}
    return dict(claims=claims, blocks=blocks, diagnostics=diagnostics, components=components, arms={a:describe(lines) for a,lines in groups.items()},
                many_gain=series(paired(groups,"many","check","many","direct","main")))


def evaluate(data,raw,news=None):
    d.order()
    news = d.message_map() if news is None else news
    facts = {n:d.prior.families(data,n) for n in d.LINES["gaps"]}
    judges = {n:gaps.natural.judge_of(data,n) for n in d.LINES["gaps"]}
    def rows(size,arm):
        result = []
        for n in d.LINES[arm]:
            responses = d.answers(raw,size,arm,n)
            entry = policy.record(facts[n],responses,news[n],False)
            if size in d.SIZES:
                broad,changes,events = original_grade(facts[n],responses,news[n],judges[n])
                entry.update(broad=broad,gains=changes,e20_changes=events)
                for p in d.POLICIES:
                    entry["variants"]["e20",p] = broad[p,"Joint"]
            result.append(entry)
        return result
    # record is the original E35 routine. Ignore its other policy scores.
    original = rows("1.5B","gaps")
    replay = {p:{k:[float(r["scores"][p,k]) for r in original] for k in d.REPLAY} for p in d.POLICIES}
    return {"replay":replay, "sizes":{s:report({a:rows(s,a) for a in d.ARMS}) for s in d.SIZES}}
