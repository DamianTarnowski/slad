"""E35. A check using only the reported value, new message and two plain responses."""
from collections import Counter
from fractions import Fraction

from . import confirm_data as d
from .count_quotation import average, series
from .judge import words
from .quotation_data import require


GROUPS = ("idk","empty","message","both","first","second","neither")
POLICIES = ("direct","check","one","two","either","message","vote")
NEEDS = {"Joint":d.EVENTS,"A":d.EVENTS[:3],"C":d.EVENTS[3:]}
MEASURES = (*NEEDS,*d.EVENTS,"C-helper-idk","C-friend-idk")
PLAIN = tuple(g+"-"+k for g in "ACD" for k in ("same","old","idk")) + ("loss","bound")
VARIANTS = ("main","turn","note",*("no-"+p for p in d.PROMPTS),"raw")
CELLS = ("both","direct","check","neither")
DISTRACTIONS = ("A-helper","A-friend")
CLAIMS = {"1":("related","check","related","direct"),
          "2":("related","check","related","one"),
          "3":("related","check","related","vote"),
          "4":("gaps","check","gaps","direct"),
          "5":("gaps","check","related","direct"),
          "6":("related","check","unrelated","check")}
KEEP = {"check":{"idk","message","both"},"one":{"idk","message","both","first"},
        "two":{"idk","message","both","second"},"either":{"idk","message","both","first","second"},
        "message":{"idk","message"}}
CALLS = {"idk":1,"empty":1,"message":1,"both":3,"first":3,"second":2,"neither":2}
REVERSE = {**CALLS,"first":2,"second":3}


def seq(text):
    return tuple(words(text))


IDK = seq(d.IDK)


def category(message, current, q1, q2, raw=False):
    """No prompt identity, target, correct name or type of update reaches this function."""
    value = seq(current)
    if value == IDK:
        return "idk"
    if not value:
        return "empty"
    if d.includes(value,seq(message)):
        return "message"
    first, second = (current==q1, current==q2) if raw else (value==seq(q1), value==seq(q2))
    if first and second:
        return "both"
    return "first" if first else "second" if second else "neither"


def vote(replies,order):
    """For three or four prompts, every tied plurality contains the first prompt."""
    require(len(order) in (3,4) and len(set(order))==len(order),"unsupported vote")
    counts = Counter(replies[p] for p in order)
    best = max(counts.values())
    return next(replies[p] for p in order if counts[replies[p]] == best)


def assess(f,test,place,news,rows):
    slot = f["slot"]
    present = news[slot][test]
    raw = {p:tuple(rows[i]["text"] for i in d.ids(test,p,slot,place)) for p in d.PROMPTS}
    values = {p:seq(texts[0]) for p,texts in raw.items()}
    codes = {p:category(present,*texts) for p,texts in raw.items()}
    literal = {p:category(present,*texts,raw=True) for p,texts in raw.items()}
    # All choices are made before comparison with the reference.
    decisions = {}
    for p,r in values.items():
        order = (p,*(k for k in d.PROMPTS if k!=p))
        chosen = {"direct":r,"vote":vote(values,order)}
        chosen.update({policy:r if codes[p] in keep else IDK for policy,keep in KEEP.items()})
        chosen.update({policy+"-raw":r if literal[p] in KEEP[policy] else IDK for policy in ("check","one")})
        for q in d.PROMPTS:
            if q != p:
                chosen["vote-no-"+q] = vote(values,tuple(z for z in order if z != q))
        decisions[p] = chosen
    expected = seq(d.prior.target(f,test))
    return decisions,codes,expected


def allowed(rule, policy, prompt):
    if rule == "raw" and policy in ("check","one"):
        return policy+"-raw"
    if rule.startswith("no-") and policy=="vote":
        require("no-"+prompt != rule,"fallback omitted")
        return "vote-"+rule
    return policy


def plain(families, rows):
    counts = Counter()
    for family in families.values():
        for g in "ACD":
            f = family[g]
            for p in d.PROMPTS:
                a,b = (seq(rows[f"closed/none/{p}/{f['slot']}/{k}"]["text"]) for k in d.PLAIN)
                counts[g+"-same"] += a==b
                counts[g+"-old"] += a==b==seq(f["old"])
                counts[g+"-idk"] += a==b==IDK
    return {k:Fraction(c,96) for k,c in counts.items()}


def record(families, rows, news, trained):
    plain_rows = plain(families,rows)
    known = {seq(item[g]["old"]) for item in families.values() for g in "CD"}
    require(len(known)==48,"ambiguous old name")
    counts, changes, unanimous, scores, variants, denom = (Counter() for _ in range(6))
    for group in families.values():
        for place in d.PLACES:
            items = {event:assess(group[event[0]],event[2:],place,news,rows) for event in d.EVENTS}
            for event,(tasks,codes,target) in items.items():
                counts.update((event,code) for code in codes.values())
                before = [t["direct"] for t in tasks.values()]
                if trained and event in DISTRACTIONS and len(set(before))==1 and before[0] != target:
                    repaired = sum(t["check"] == target for t in tasks.values())
                    unanimous[event,"all",repaired] += 1
                    if before[0] in known:
                        unanimous[event,"stored",repaired] += 1
            for p in d.PROMPTS:
                correct = {event:{policy:reply==target for policy,reply in tasks[p].items()}
                           for event,(tasks,codes,target) in items.items()}
                for event, hits in correct.items():
                    a,b = hits["direct"],hits["check"]
                    require(a == b if event.endswith("-corr") else (a<=b if event[0]=="A" else a>=b),
                            "unexpected direction of a single change")
                for metric, members in NEEDS.items():
                    hit = {k:all(correct[event][k] for event in members) for k in POLICIES}
                    for policy, value in hit.items():
                        scores[policy,metric] += value
                    side = 2*int(not hit["direct"]) + int(not hit["check"])
                    changes[metric,CELLS[side]] += 1
                for event in d.EVENTS:
                    for k in POLICIES:
                        scores[k,event] += correct[event][k]
                        if event in ("C-helper","C-friend"):
                            scores[k,event+"-idk"] += items[event][0][p][k]==IDK
                for rule in VARIANTS:
                    if rule in d.PLACES and rule != place or "no-"+p == rule:
                        continue
                    denom[rule] += 1
                    for k in ("direct","check","one","vote"):
                        use = allowed(rule,k,p)
                        variants[rule,k] += all(correct[e][use] for e in d.EVENTS)
    require(denom["main"] == 192 and all(denom[k] == (96 if k in d.PLACES else 144 if k.startswith("no-")
                                                 else 192) for k in VARIANTS),"wrong denominators")
    plain_rows["loss"] = Fraction(changes["C","direct"],192)
    plain_rows["bound"] = 1 - plain_rows["C-old"]
    require(plain_rows["loss"] <= plain_rows["bound"],"C loss exceeds plain-error bound")
    return {"scores":{k:Fraction(v,192) for k,v in scores.items()}, "plain":plain_rows,
            "changes":changes,"counts":counts,"unanimous":unanimous,
            "variants":{(r,k):Fraction(v,denom[r]) for (r,k),v in variants.items()}}


def describe(lines,trained):
    def total(table,key):
        return sum(r[table][key] for r in lines)
    counts = {e:{g:total("counts",(e,g)) for g in GROUPS} for e in d.EVENTS}
    return {"scores":{p:{m:series([r["scores"][p,m] for r in lines]) for m in MEASURES} for p in POLICIES},
            "plain":{k:series([r["plain"][k] for r in lines]) for k in PLAIN},
            "changes":{m:{k:total("changes",(m,k)) for k in CELLS} for m in NEEDS},
            "counts":counts,
            "calls":{e:sum(v*CALLS[k] for k,v in values.items()) for e,values in counts.items()},
            "reverse":{e:sum(v*REVERSE[k] for k,v in values.items()) for e,values in counts.items()},
            "unanimous":{e:{k:[total("unanimous",(e,k,i)) for i in range(5)] for k in ("all","stored")}
                         for e in DISTRACTIONS} if trained else {}}


def verdict(number, low, high):
    require(number in CLAIMS and low<=high, "wrong comparison")
    eps = 1e-9
    text = "MORE" if low>eps else "FEWER" if high< -eps else "NO DIRECTION SHOWN"
    if number in ("1","4"):
        text += ", "+("GAIN ABOVE TEN POINTS" if low>.10+eps else "GAIN OF TEN POINTS OR MORE EXCLUDED"
                      if high<.10-eps else "SIZE NOT SETTLED")
    if number=="5":
        text += ", "+("LOSS OF FIVE POINTS OR MORE EXCLUDED" if low>-.05+eps else "MORE THAN FIVE POINTS LOST"
                      if high<-.05-eps else "SIZE NOT SETTLED")
    return text


def evaluate(data,raw,news):
    d.order()
    groups = {a:[] for a in d.ARMS}
    facts = {n:d.families(data,n) for n in d.LINES["related"]}
    for a in d.ARMS:
        for n in d.LINES[a]:
            groups[a].append(record(facts[n],d.responses(raw,a,n),news[n],a in d.MAIN))
    claims,blocks = {},{}
    for k,(a,p,b,q) in CLAIMS.items():
        require(len(groups[a])==len(groups[b])==12,"missing line")
        claims[k] = {}
        for v in VARIANTS:
            differences = [left["variants"][v,p] - right["variants"][v,q]
                           for left,right in zip(groups[a],groups[b],strict=True)]
            result = series(differences,d.POINT)
            result["verdict"] = verdict(k,result["low"],result["high"])
            claims[k][v] = result
            if v=="main":
                blocks[k] = [float(average(differences[i:i+4])) for i in (0,4,8)]
    def change(a,p,b,q):
        return series([left["scores"][p,"Joint"]-right["scores"][q,"Joint"]
                       for left,right in zip(groups[a],groups[b],strict=True)])
    extra = {a+"-"+p+"-"+q:change(a,p,a,q) for a in d.MAIN for p,q in (("check","two"),("two","one"))}
    extra["related-gaps"] = change("related","check","gaps","check")
    return {"claims":claims, "blocks":blocks, "extra":extra,
            "arms":{a:describe(lines,a in d.MAIN) for a,lines in groups.items()}}
