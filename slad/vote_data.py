"""E34. Source checks and audit for a four-prompt vote on E29."""
import json
import random

from . import abstention_data as source, gaps, shared, sizes
from .judge import words
from .quotation_data import require
from second.compare_descriptions import compare


ROOT = sizes.ROOT
DIR = ROOT/"results/E29"
PLAN = ROOT/"cards/E34.json"
CARD = ROOT/"cards/E34-four-prompts.md"
FILES = ["results/E20/raw.tar.xz","results/E29/raw.tar.xz","cards/E29.json",
         "results/E29/abstention.json","results/E29/second.json","results/E29/audit/audit.txt.key.json",
         "slad/vote_data.py","slad/count_votes.py","slad/votes.py","slad/page_votes.py",
         "slad/quotation_data.py","slad/count_quotation.py","slad/page_descriptions.py","slad/page_note.py",
         "second/votes.py","second/descriptions.py","second/compare_descriptions.py"]
ARMS = source.ARMS
LINES = source.LINES
MAIN = source.MAIN
SIZE = source.SIZE
PROMPTS = ("free","default","museum","rules")
EVENTS = tuple(g+"-"+k for g in "AC" for k in ("corr","helper","friend"))
PLACES = ("turn","note")
IDK = "I don't know."
SEED = "slad-audit-E34"
POINT = 3.37020139492
LEVEL = .99375


def families(data,line):
    groups = {}
    seen = set()
    for f in shared.read(data/line/"facts.jsonl"):
        group = groups.setdefault(f["family"],{})
        require(f["slot"] not in seen and f["group"] not in group, "duplicate slot or family assignment")
        names = {tuple(words(t)) for t in (IDK,f["old"],f["new"])}
        require(len(names) == 3 and () not in names, "empty or overlapping targets")
        group[f["group"]] = f
        seen.add(f["slot"])
    require(len(groups)==24 and all(set(g)==set("ABCD") for g in groups.values()), "incomplete families")
    return groups


def target(f,test):
    if test == "corr":
        return f["new"]
    return IDK if f["group"] == "A" else f["old"]


def select(data, seed=SEED):
    draws = []
    rng = random.Random(seed)
    prior = json.loads((DIR/"audit/audit.txt.key.json").read_bytes())
    require(len(prior)==96, "E29 sample changed")
    skip = set()
    for item in prior.values():
        parts = item["id"].split("/")
        if parts[0] in ("corr","friend","helper"):
            _, _, slot, place = parts
            skip.add((item["arm"],item["line"],parts[0],slot,place))
    require(len(skip)==64,"unexpected number of earlier E29 sets")
    removed = set()
    facts = {n:families(data,n) for n in LINES[MAIN[0]]}
    for arm in ARMS:
        for event in EVENTS:
            g,test = event.split("-")
            for place in PLACES:
                pool = {}
                for n in LINES[arm]:
                    for row in facts[n].values():
                        k = row[g]["slot"]
                        choice = arm,n,test,k,place
                        if choice in skip:
                            removed.add(choice)
                        else:
                            pool[n,k] = row[g]
                require(pool, "no eligible audit item")
                n,k = rng.choice(sorted(pool))
                prompts = list(PROMPTS)
                rng.shuffle(prompts)
                draws.append(dict(arm=arm,line=n,slot=k,event=event,place=place,
                                  target=target(pool[n,k],test),prompts=prompts))
    require(removed == skip, "earlier sample not excluded")
    require(len(draws)==60, "wrong reading count")
    rng.shuffle(draws)
    return draws


def register(data):
    source.the_card(data)
    require(tuple(gaps.LEFT_OUT)==PROMPTS and len(source.sets())==42, "wrong E29 configuration")
    return {"card":"E34","size":SIZE,"level":LEVEL,"point":POINT,"seed":SEED,
            "prompts":list(PROMPTS),"events":list(EVENTS),"places":list(PLACES),
            "inputs":{p:shared.fingerprint(ROOT/p) for p in FILES},
            "lines":LINES, "sample sets":60}


def checked(data,raw):
    require(json.loads(PLAN.read_bytes())==register(data), "changed E34 sources")
    source.checked(data,raw)
    first,second = (json.loads((DIR/p).read_bytes()) for p in ("abstention.json","second.json"))
    total, errors = compare(first,second)
    require(total==11933 and not errors, "original E29 evaluations disagree")


def check_replay(result, earlier):
    n = 0
    for a in ARMS:
        for p in (*PROMPTS,"single"):
            before = earlier["arms"][a]["scores"]["held" if p=="single" else p]
            after = result["arms"][a]["scores"][p]
            for k in ("Joint","A","C","Update"):
                lines = after[k]["lines"]
                ref = before["update" if k=="Update" else k]["lines"]
                require(len(lines)==len(ref)==len(LINES[a]) and
                        all(abs(x-y)<=1e-10 for x,y in zip(lines,ref,strict=True)),
                        f"wrong source rate for {a} {p} {k}")
                n += len(lines)
    require(n==840, "incomplete source check")
    return n


def responses(raw,arm,n):
    rows = shared.read(gaps.folder_of(raw,SIZE,arm,n)/"answers.jsonl")
    require(len(rows) == 3010 and all(type(r["id"]) is str and type(r["text"]) is str
            and type(r["tokens"]) is int and 0 <= r["tokens"] <= 64 for r in rows),
            "E29 answer count or types changed")
    by_id = {r["id"]:r for r in rows}
    require(len(by_id) == 3010, "duplicate answer")
    return by_id


def draw(data,raw,seed=SEED):
    result,cache = {},{}
    for i,entry in enumerate(select(data,seed),1):
        a,n = entry["arm"],entry["line"]
        if (a,n) not in cache:
            cache[a,n] = responses(raw,a,n)
        test = entry["event"].split("-")[1]
        texts = [cache[a,n][f"{test}/{p}/{entry['slot']}/{entry['place']}"]["text"] for p in entry["prompts"]]
        result[str(i)] = dict(entry,replies=texts)
    return result


def code(texts,expected):
    require(len(texts)==4,"expected four responses")
    kinds,pattern,correct = {}, "", ""
    for reply in texts:
        word = tuple(words(reply))
        pattern += str(kinds.setdefault(word,len(kinds)+1))
        correct += str(int(word == tuple(words(expected))))
    return pattern, correct


def shown(rows):
    return "\n\n".join(f"[{i}] Target: {r['target']}\n" +
                      "\n".join(f"{j}. {json.dumps(t,ensure_ascii=False)}" for j,t in enumerate(r["replies"],1))
                      for i,r in rows.items())+"\n"
