"""E32. Paired line outcomes for notes about the fact and about the speaker."""
from collections import Counter
from fractions import Fraction

from . import count_quotation as previous, note_data as d, shared, tasks
from .count_quotation import average, grade, series
from .quotation_data import require


PAIRS = ("A", "P")
QUARTETS = (*d.VERSIONS, *PAIRS)
SUBSET = {"X": ("U1", "M2"), "S": ("M1", "U2"),
          "first": ("U1", "M1"), "second": ("U2", "M2")}
METRICS = (*QUARTETS, *(a+"-"+k for k in SUBSET for a in (*PAIRS,"Q")),
           "AvgA", "AvgP", "A1-X", "A2-X", "AvgA-X")
FORMATS = ("Q", "A", "P", "Q-X", "Q-S", "A-X", "A-S", "P-X", "P-S")
ERRORS = tuple(v+"-"+key for key in ("M2-S","U2-X") for v in ("Q","P1","P2"))
RULES = ("main", "strict", "lenient", "all", "extract")
RECOUNTS = ("main", *("no-"+k for k in d.TASKS), *RULES[1:])
CONTRASTS = {"1": ("owner", "A", "owner", "P"),
             "2": ("owner", "A", "owner", "Q"),
             "3": ("owner", "A", "across", "A"),
             "4": ("owner", "A-S", "owner", "P-S"),
             "5": ("owner", "A-X", "owner", "Q-X")}
CELLS = ("both", "first", "second", "neither")


def load(folder):
    said, lengths = {}, {}
    for key in d.LISTS:
        items = shared.read(folder/(key+".jsonl"))
        require(len(items) == 72, f"incomplete list {key}")
        for r in items:
            require(type(r["tokens"]) is int and 0 <= r["tokens"] <= 64
                    and type(r["text"]) is str and r["id"] not in said
                    and r["id"].startswith(key + "/"), f"unexpected row in {key}")
            said[r["id"]] = r["text"]
        lengths[key] = {"empty":sum(t["text"] == "" for t in items),
                        "cut":sum(t["tokens"] == 64 for t in items)}
    return said, lengths


def outcomes(hits):
    """hits gives the success of each single response for one role and task."""
    require(set(hits) == set(d.LISTS), "missing version")
    success = {v: all(hits[v+"-"+case] for case in d.CASES) for v in d.VERSIONS}
    for arm in PAIRS:
        first, second = success[arm+"1"], success[arm+"2"]
        success[arm] = first and second
        success["Avg"+arm] = Fraction(int(first) + int(second), 2)
        for key, cases in SUBSET.items():
            success[arm+"-"+key] = all(hits[arm+order+"-"+c] for c in cases for order in ("1", "2"))
        require(success[arm] == (success[arm+"-X"] and success[arm+"-S"])
                == (success[arm+"-first"] and success[arm+"-second"]), "inconsistent quartet")
    for key, cases in SUBSET.items():
        success["Q-"+key] = all(hits["Q-"+c] for c in cases)
    for k in ("A1","A2"):
        success[k+"-X"] = all(hits[k+"-"+c] for c in SUBSET["X"])
    success["AvgA-X"] = Fraction(int(success["A1-X"]) + int(success["A2-X"]), 2)
    require(set(success) == set(METRICS), "missing metric")
    return success


def task_results(fact, task, said, choices):
    x, s = fact["new"], fact["old"]
    keep = task != "letter" or d.q.e28.eligible({"S":s, "X":x}, task, two=True)
    hits = {rule:{} for rule in (("main","strict","lenient","extract") if keep else ("all",))}
    errors = {}
    for key in d.LISTS:
        identity = f"{key}/{task}/{fact['slot']}"
        text = said.pop(identity)
        mx, ms = grade(text,x,task), grade(text,s,task)
        need_x = key.split("-")[1] in d.q.NEW
        response = previous.Answer(mx,ms,need_x)
        if not keep:
            hits["all"][key] = response.right("main")
            continue
        require(not (mx and ms), f"ambiguous choice for {identity}")
        category = "X" if mx else "S" if ms else "none"
        choices[key,category] += 1
        for value in ("X","S"):
            if key+"-"+value in ERRORS:
                errors[key+"-"+value] = (category == value)
        if max(mx,ms) == previous.prefix.FORGIVEN:
            choices[key,"prefix-"+category] += 1
        for rule in ("main","strict","lenient"):
            hits[rule][key] = response.right(rule)
        suffix = tasks.split(text)[1]
        hits["extract"][key] = grade(suffix, x if need_x else s, task) == previous.prefix.EXACT
    results = {rule:outcomes(row) for rule,row in hits.items()}
    if keep:
        results["all"] = results["main"].copy()
        require(set(errors) == set(ERRORS), "missing opposite choices")
        results["main"].update(errors)
    return results


def record(facts, folder):
    said, lengths = load(folder)
    den, hits, choices, orders = Counter(), Counter(), Counter(), Counter()
    require(len(facts) == 24 and len({f["slot"] for f in facts}) == 24, "wrong target set")
    for f in facts:
        for task in d.TASKS:
            result = task_results(f,task,said,choices)
            for rule, fields in result.items():
                den[rule,task] += 1
                for metric, correct in fields.items():
                    hits[rule,task,metric] += correct
            if "main" in result:
                v = result["main"]
                for arm in PAIRS:
                    index = 2*int(not v[arm+"1"]) + int(not v[arm+"2"])
                    orders[arm,CELLS[index]] += 1
    require(not said, "unexpected unscored replies")
    require(all(0 < den[rule,t] <= 24 for t in d.TASKS for rule in RULES), "empty task")
    return {"den":den, "hits":hits, "orders":orders, "choices":choices, "lengths":lengths}


def by_task(row, name, task, rule="main"):
    return Fraction(row["hits"][rule,task,name], row["den"][rule,task])


def rate(row, name, recount="main"):
    require(recount in RECOUNTS and (name in METRICS or (recount == "main" and name in ERRORS)), "unknown rate")
    rule = recount if recount in RULES else "main"
    return average([by_task(row,name,t,rule) for t in d.TASKS if "no-"+t != recount])


def describe(rows):
    scores = {name:series([rate(r,name) for r in rows]) for name in METRICS}
    for rule in ("strict", "lenient", "extract"):
        for name in FORMATS:
            scores[name+"-"+rule] = series([rate(r,name,rule) for r in rows])
    counts = {}
    for name in QUARTETS:
        counts[name] = {t:{"n":sum(r["den"]["main",t] for r in rows),
                           "right":sum(r["hits"]["main",t,name] for r in rows),
                           "rate":series([by_task(r,name,t) for r in rows])} for t in d.TASKS}
    choices = {k:{c:sum(r["choices"][k,c] for r in rows) for c in previous.CHOICES} for k in d.LISTS}
    orders = {p:{c:sum(r["orders"][p,c] for r in rows) for c in CELLS} for p in PAIRS}
    lengths = {k:{c:sum(r["lengths"][k][c] for r in rows) for c in ("empty","cut")} for k in d.LISTS}
    return {"scores":scores, "by-task":counts, "choices":choices, "orders":orders, "lengths":lengths}


def verdict(number, low, high):
    require(number in CONTRASTS and low <= high, "unknown or reversed comparison")
    # E31 claim 3 uses the same ten-point boundary as E32 claim 5.
    return previous.verdict("3" if number == "5" else "1", low, high)


def compare(records):
    claims, baselines, blocks = {}, {}, {}
    for number,(a,metric,b,base) in CONTRASTS.items():
        require(len(records[a]) == len(records[b]) == 12, "missing main line")
        claims[number] = {}
        for recount in RECOUNTS:
            first = [rate(row,metric,recount) for row in records[a]]
            second = [rate(row,base,recount) for row in records[b]]
            differences = [x-y for x,y in zip(first,second,strict=True)]
            result = series(differences, d.POINT)
            result["verdict"] = verdict(number,result["low"],result["high"])
            claims[number][recount] = result
            if recount == "main":
                blocks[number] = [float(average(differences[i:i+4])) for i in (0,4,8)]
            if number == "5":
                baselines[recount] = {**series(second), "floor":average(second) <= Fraction(1,10)+Fraction(1,10**9)}
    return {"claims":claims, "baselines":baselines, "blocks":blocks,
            "diagnostics":diagnostics(records["owner"])}


def diagnostics(rows):
    pairs = {"AvgA-Q": ("AvgA","Q"), "AvgA-X minus Q-X": ("AvgA-X","Q-X"),
             "A-X minus P-X": ("A-X","P-X"), "A-first minus P-first": ("A-first","P-first"),
             "A-second minus P-second": ("A-second","P-second")}
    result = {k:series([rate(r,a) - rate(r,b) for r in rows]) for k,(a,b) in pairs.items()}
    for key in ERRORS:
        result[key] = series([rate(r,key) for r in rows])
    for key in ("M2-S", "U2-X"):
        result["P-Q-"+key] = series([(rate(row,"P1-"+key) + rate(row,"P2-"+key))/2
                                     - rate(row,"Q-"+key) for row in rows])
    return result


def evaluate(data, out):
    groups = {a:[] for a in d.ARMS}
    for a,n in d.jobs():
        facts = tasks.facts_of(data/n,d.q.e28.GROUP[a])
        groups[a].append(record(facts,out/d.SIZE/a/n))
    for a,items in groups.items():
        require(len(items) == len(d.LINES[a]), "missing arm or line")
    return {**compare(groups), "arms":{a:describe(rows) for a,rows in groups.items()}}
