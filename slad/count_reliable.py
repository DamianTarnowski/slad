"""E33. Count task conjunctions by target and the exact within-type shuffle reference."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from math import prod

from . import reliable_data as d, count_descriptions as original, tasks
from .count_quotation import average, series
from .quotation_data import require


RULES = ("main","strict","lenient","extract")
RECOUNTS = (*RULES,"all",*("no-"+k for k in d.TASKS))
SCORES = ("L","C","G","literal","described","updated","stored","different","family")
CELLS = ("both","capitals","gap","neither")
BITS = tuple(f"{i:03b}" for i in range(8))
SUBSETS = {"literal":d.LISTS[:3],"described":d.LISTS[3:], "updated":d.source.OWN,
           "stored":tuple(k for k in d.LISTS if k not in d.source.OWN)}
SIDES = ("pass","fail")


@dataclass(frozen=True)
class Target:
    slot: str
    kind: str
    keep: bool
    # For every rule and task a set of the messages with a correct answer.
    passed: dict


def targets(data, answers, size, arm, line):
    for fact in d.targets(data,arm,line):
        slot = fact["slot"]
        keep = d.source.eligible(fact,"letter")
        passed = {rule:{task:set() for task in d.TASKS} for rule in RULES}
        for key in d.LISTS:
            new = key in d.source.OWN
            name = fact["new"] if new else fact["old"]
            for task in d.TASKS:
                text = answers[size,arm,line,key][f"{key}/{task}/{slot}"]
                grade = original.grade(text,name,task)
                if grade == original.EXACT:
                    passed["strict"][task].add(key)
                if grade == original.EXACT or not new and grade == original.FORGIVEN:
                    passed["main"][task].add(key)
                if grade != original.WRONG:
                    passed["lenient"][task].add(key)
                if original.grade(tasks.split(text)[1],name,task) == original.EXACT:
                    passed["extract"][task].add(key)
        yield Target(slot,fact["type"],keep,passed)


def replay(targets):
    source = {}
    for pair, keys in original.PAIRS.items():
        means = [average([set(keys) <= r.passed["main"][task] for r in targets if r.keep or task != "letter"])
                 for task in d.TASKS]
        source[pair] = float(average(means))
    return source


def event(row, rule, task, keys=d.LISTS):
    return set(keys) <= row.passed[rule][task]


def pattern(row):
    return "".join(str(int(event(row,"main",t))) for t in d.TASKS)


def measures(rows):
    groups = {**SUBSETS, "different":original.PAIRS["Ww"], "family":original.PAIRS["Fw"]}
    out = {k:average([event(r,"main",t) for r in rows]) for k,t in zip("LCG",d.TASKS,strict=True)}
    for k, keys in groups.items():
        out[k] = average([all(event(r,"main",t,keys) for t in d.TASKS) for r in rows])
    return out


def initial(rows,rule):
    count = Counter()
    for r in rows:
        l,c,g = [event(r,rule,t,original.PAIRS["Ww"]) for t in d.TASKS]
        side = "pass" if l else "fail"
        count[side,"n"] += 1
        count[side,CELLS[2*int(not c)+int(not g)]] += 1
    return count


def margins(vectors):
    """Rows are intact facts, each element a task's all-six success on that fact."""
    n = len(vectors)
    if not n:
        return 0, Fraction()
    columns = list(zip(*vectors, strict=True))
    require(len(columns) in (2,3) and all(type(x) is bool for row in columns for x in row), "invalid indicators")
    right = sum(all(v) for v in vectors)
    predicted = n * prod(Fraction(sum(column),n) for column in columns)
    return right, predicted


def joint(rows, recount, keys=d.LISTS):
    require(recount in RECOUNTS, "unregistered rule")
    rule = recount if recount in RULES else "main"
    tasks_kept = [t for t in d.TASKS if "no-"+t != recount]
    counts = {kind:[] for kind in d.TYPES}
    for r in rows:
        if r.keep or recount in ("all","no-letter"):
            counts[r.kind].append([event(r,rule,t,keys) for t in tasks_kept])
    n, correct, expected, kinds = 0, 0, Fraction(), {}
    for kind, vectors in counts.items():
        right, baseline = margins(vectors)
        n += len(vectors)
        correct += right
        expected += baseline
        kinds[kind] = dict(n=len(vectors),right=right,predicted=float(baseline))
    require(n>0, "empty target set")
    return dict(n=n,right=correct,J=Fraction(correct,n),B=expected/n,expected=kinds)


def one_line(rows):
    eligible = [r for r in rows if r.keep]
    discrepancies, ties = Counter(), Counter()
    for r in rows:
        partition = "kept" if r.keep else "tied"
        ties[partition,"n"] += 1
        ties[partition,"right"] += all(event(r,"main",t) for t in ("capitals","gap"))
        if r.keep:
            for t in d.TASKS:
                for first,second in (("lenient","extract"),("extract","lenient")):
                    diff = r.passed[first][t] - r.passed[second][t]
                    discrepancies[t,first+"-only"] += len(diff)
    return {"scores":measures(eligible), "replay":replay(rows),
            "parser":discrepancies, "ties":ties,
            "subsets":{r:{k:joint(rows,r,keys) for k,keys in SUBSETS.items()} for r in ("main","lenient")},
            "by-rule":{v:joint(rows,v) for v in RECOUNTS},
            "initial":{v:initial(eligible,v) for v in RULES},
            "patterns":Counter(pattern(r) for r in eligible),
            "types":{kind:Counter(pattern(r) for r in eligible if r.kind==kind) for kind in d.TYPES}}


def describe(lines, arm):
    rows = list(lines.values())
    def aggregate(key, names):
        return {k:sum(r[key][k] for r in rows) for k in names}
    def frequencies(rule, subset=None):
        vals = [r["subsets"][rule][subset] if subset else r["by-rule"][rule] for r in rows]
        totals = {} if subset else {"n":sum(v["n"] for v in vals), "right":sum(v["right"] for v in vals)}
        return {**totals, "J":series([v["J"] for v in vals]), "B":series([v["B"] for v in vals]),
                "J-B":series([v["J"]-v["B"] for v in vals])}
    by_type = {}
    if arm in d.MAIN:
        for kind in d.TYPES:
            totals = sum((r["types"][kind] for r in rows),Counter())
            by_type[kind] = {"n":sum(totals.values()), "J":totals["111"],
                             **{k:sum(v for pat,v in totals.items() if pat[i]=="1") for i,k in enumerate("LCG")}}
    return {"scores":{k:series([r["scores"][k] for r in rows]) for k in SCORES},
            "by-rule":{v:frequencies(v) for v in RULES},
            "replay":{k:[r["replay"][k] for r in rows] for k in original.PAIRS},
            "initial":{v:{side:{k:sum(r["initial"][v][side,k] for r in rows) for k in (*CELLS,"n")}
                              for side in SIDES} for v in RULES},
            "subsets":{v:{k:frequencies(v,k) for k in SUBSETS} for v in ("main","lenient")},
            "ties":{side:{k:sum(r["ties"][side,k] for r in rows) for k in ("right","n")}
                    for side in ("kept","tied")},
            "parser":{t:{k:sum(r["parser"][t,k] for r in rows) for k in ("extract-only","lenient-only")}
                      for t in d.TASKS},
            "patterns":aggregate("patterns",BITS) if arm in d.MAIN else {},
            "types":by_type,
            "expected":{n:r["by-rule"]["main"]["expected"] for n,r in lines.items()} if arm in d.MAIN else {}}


def verdict(low, high):
    require(low <= high, "reversed interval")
    return "MORE" if low > 1e-9 else "FEWER" if high < -1e-9 else "NO DIRECTION SHOWN"


def evaluate(data, answers):
    results, claims, blocks = {}, {}, {}
    for i, size in enumerate(d.SIZES):
        groups = {}
        for arm in d.ARMS:
            groups[arm] = {n:one_line(list(targets(data,answers,size,arm,n))) for n in d.LINES[arm]}
        results[size] = {a:describe(rows,a) for a,rows in groups.items()}
        require(list(groups["match"]) == list(groups["when"]) and len(groups["when"]) == 12,
                "incomplete main lines")
        for number in (str(i+1),str(i+3)):
            claims[number] = {}
            for variant in RECOUNTS:
                differences = []
                for n, line in groups["match"].items():
                    r, earlier = line["by-rule"][variant], groups["when"][n]["by-rule"][variant]
                    require(r["n"] == earlier["n"], "unmatched targets")
                    differences.append(r["J"] - (earlier["J"] if int(number) < 3 else r["B"]))
                result = series(differences,d.POINT)
                result["verdict"] = verdict(result["low"],result["high"])
                claims[number][variant] = result
                if variant == "main":
                    blocks[number] = [float(average(differences[k:k+4])) for k in (0,4,8)]
    return {"claims":claims, "blocks":blocks, "results":results}
