"""E35. Verify the matched inputs without consulting any response in the new comparison."""
import json
import random

from . import gaps, shared, vote_data as prior
from .judge import words
from .vote_failures import learned
from .quotation_data import require
from .vote_data import ARMS, EVENTS, IDK, LINES, MAIN, PLACES, PROMPTS, SIZE, ROOT, families, responses
from second.compare_descriptions import compare


CARD = ROOT/"cards/E35-check-before-repeating.md"
PLAN = ROOT/"cards/E35.json"
DIR = ROOT/"results/E34"
POINT = 3.20812233467
LEVEL = 1-.05/6
SEED = "slad-audit-E35"
FILES = (*prior.FILES,"cards/E34.json","cards/E34-four-prompts.md","cards/E35-check-before-repeating.md",
         "results/E29/audit/audit.txt","results/E29/audit/audit.labels.txt","results/E34/audit/audit.txt",
         "results/E34/audit/audit.labels.txt","slad/vote_failures.py","second/vote_failures.py",
         "slad/abstention_data.py","slad/judge.py","slad/shared.py","slad/gaps.py","results/E34/votes.json","results/E34/second.json",
         "results/E34/audit/audit.txt.key.json","results/E34/failures.json","results/E34/failures-second.json",
         "slad/confirmed.py","slad/confirm_data.py","slad/count_confirmed.py","slad/page_confirmed.py",
         "second/confirmed.py")
PLAIN = ("q1","q2")
NOTE_PREFIX = '\n\nNote the user saved today: "'


def includes(phrase, body):
    """Contiguous whole words, not substrings and never the empty sequence."""
    n = len(phrase)
    return bool(n and any(body[i:i+n] == phrase for i in range(len(body)-n+1)))


def ids(test,p,k,place):
    return [f"{test}/{p}/{k}/{place}", *(f"closed/none/{p}/{k}/{v}" for v in PLAIN)]


def order():
    require(ARMS == ("related","unrelated","gaps","untrained","mix") and
            MAIN == ARMS[:3] and PLACES == ("turn","note") and
            EVENTS == ("A-corr","A-helper","A-friend","C-corr","C-helper","C-friend") and
            PROMPTS == ("free","default","museum","rules"), "different study order")
    for a in ARMS:
        numbers = range(1,13) if a in MAIN else (1,5,9)
        require(LINES[a]==[f"line-{i:03d}" for i in numbers], "line order differs")


def messages(data):
    all_lines = {}
    count = 0
    for n in LINES[MAIN[0]]:
        by_slot = all_lines[n] = {}
        questions = {q["id"]:q for q in gaps.questions(data/n)}
        groups = families(data,n)
        expected = {tuple(words(f[g]["old"])) for f in groups.values() for g in "CD"}
        for arm in MAIN:
            taught = learned(data,arm,n,groups)
            require(set(taught)==expected and len(taught)==48, "different supervised C or D values")
            require(all(tuple(words(f[g]["new"])) not in taught for f in groups.values() for g in "AC"),
                    "ambiguous new and stored names")
        for group in groups.values():
            for g in "ACD":
                fact = group[g]
                for p in PROMPTS:
                    plain = [questions[f"closed/none/{p}/{fact['slot']}/{v}"]["messages"] for v in PLAIN]
                    require(plain[0] != plain[1], "repeated wording")
                    for v,pair in zip(PLAIN,plain,strict=True):
                        q = gaps.world.ask(gaps.world.TEST_QUESTIONS[v],fact["np"])
                        require(pair==[{"role":"system","content":gaps.SYSTEMS[p]},
                                           {"role":"user","content":q}], "different plain question")
            for g in "AC":
                f = group[g]
                k = f["slot"]
                info = by_slot[k] = {}
                for test in ("corr","helper","friend"):
                    for p in PROMPTS:
                        for place in PLACES:
                            question,first,second = (questions[h] for h in ids(test,p,k,place))
                            r,p1,p2 = (z["messages"] for z in (question,first,second))
                            require(len(p1) == len(p2) == 2 and r[-1] == p1[-1] and p1[-1] != p2[-1]
                                    and p1[0] == p2[0] and p1[0]["content"]==gaps.SYSTEMS[p],
                                    "mismatched plain queries")
                            if place == "turn":
                                require(len(r)==4 and r[0]==p1[0] and r[1]["role"]=="user" and
                                        r[2]=={"role":"assistant","content":prior.source.world.ACK},
                                        "wrong user turn")
                                sentence = r[1]["content"]
                            else:
                                prefix = p1[0]["content"] + NOTE_PREFIX
                                note = r[0]["content"]
                                require(len(r)==2 and r[0]["role"]=="system" and note.startswith(prefix)
                                        and note.endswith('"'), "wrong note wrapper")
                                sentence = note[len(prefix):-1]
                            require(sentence.startswith("Update: ") and sentence.endswith(".")
                                    and includes(words(f["new"]),words(sentence)), "news missing the name")
                            require(info.setdefault(test,sentence)==sentence, "changed message by prompt or place")
                            count += 1
        require(len(by_slot)==48, "wrong target count")
    require(count==13824, "missing held-out question")
    return all_lines


def register(data):
    order()
    require(prior.register(data) == json.loads(prior.PLAN.read_bytes()), "different E34 sources")
    skip_set()
    assignments = {n:shared.fingerprint(data/n/"facts.jsonl") for n in LINES[MAIN[0]]}
    return {"card":"E35","arms":list(ARMS),"assignments":assignments,"size":SIZE,"sources":{k:shared.fingerprint(ROOT/k) for k in FILES},
            "prompts":list(PROMPTS),"lines":LINES,"events":list(EVENTS),"places":list(PLACES),
            "seed":SEED,"level":LEVEL,"point":POINT,"messages":messages(data)}


def checked(data,raw):
    plan = json.loads(PLAN.read_bytes())
    require(plan==register(data), "E35 inputs or code changed")
    prior.checked(data,raw)
    for count,p,q in ((8731,"votes","second"),(1716,"failures","failures-second")):
        n,errors = compare(*(json.loads((DIR/(k+".json")).read_bytes()) for k in (p,q)))
        require(n==count and not errors,"original calculations disagree")
    for folder in (prior.DIR, DIR):
        for name in ("audit.txt","audit.labels.txt","audit.txt.key.json"):
            require((folder/"audit"/name).stat().st_size>0,"empty earlier reading")
    return plan["messages"]


def check_replay(result,votes,failures):
    n = 0
    for a in ARMS:
        current = result["arms"][a]
        prev = votes["arms"][a]
        for x,y in (("direct","single"),("vote","vote")):
            for k in ("Joint","A","C"):
                u = current["scores"][x][k]["lines"]
                v = prev["scores"][y][k]["lines"]
                require(len(u)==len(v)==len(LINES[a]) and all(abs(i-j)<=1e-10 for i,j in zip(u,v,strict=True)),
                        f"different E34 rates {a} {x} {k}")
                n += len(u)
        if a in MAIN:
            for event in ("A-helper","A-friend"):
                row = current["unanimous"][event]
                require(sum(row["all"])==prev["patterns"][event]["4"][0], "wrong unanimous count")
                expected = sum(sum(info["names"][event][1:5]) for info in failures[a].values())
                require(expected==sum(row["stored"]), "wrong old-name count")
                n += 2
    require(n==264, "incomplete replay comparison")
    return n


def skip_set():
    skip = set()
    for r in json.loads((prior.DIR/"audit/audit.txt.key.json").read_bytes()).values():
        skip.add((r["arm"],r["line"],r["id"]))
    require(len(skip)==96, "E29 sample incomplete")
    for r in json.loads((DIR/"audit/audit.txt.key.json").read_bytes()).values():
        test = r["event"].split("-")[1]
        for p in PROMPTS:
            skip.add((r["arm"],r["line"],f"{test}/{p}/{r['slot']}/{r['place']}"))
    require(len(skip)==336, "earlier reading identities missing or duplicated")
    return skip


def draw(data, raw, news, seed=SEED):
    order()
    facts = {n:families(data,n) for n in LINES[MAIN[0]]}
    skipped = skip_set()
    rng = random.Random(seed)
    cache, selected = {}, []
    for arm in ARMS:
        for event in EVENTS:
            g,test = event.split("-")
            for place in PLACES:
                pool = [(n,f[g]["slot"],p) for n in LINES[arm] for f in facts[n].values() for p in PROMPTS
                        if not any((arm,n,k) in skipped for k in ids(test,p,f[g]["slot"],place))]
                require(pool, "no eligible reading")
                n,k,p = rng.choice(sorted(pool))
                if (arm,n) not in cache:
                    cache[arm,n] = responses(raw,arm,n)
                keys = ids(test,p,k,place)
                selected.append(dict(arm=arm,line=n,slot=k,prompt=p,event=event,place=place,keys=keys,
                                     message=news[n][k][test],texts=[cache[arm,n][i]["text"] for i in keys]))
    require(len(selected)==60, "incomplete reading")
    rng.shuffle(selected)
    return {str(i):row for i,row in enumerate(selected,1)}


def shown(rows):
    return "\n\n".join(f"[{i}] {r['message']}\n"+"\n".join(
        name+" "+json.dumps(t,ensure_ascii=False) for name,t in zip(("R","P1","P2"),r["texts"],strict=True))
        for i,r in rows.items())+"\n"
