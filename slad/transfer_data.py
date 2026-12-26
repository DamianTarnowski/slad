"""E36. Source and training checks and the stratified reading. No policy scores."""
from collections import Counter
import json
import random

from . import gaps,shared,confirm_data as prior
from .judge import words
from .quotation_data import require
from second.compare_descriptions import compare
from second.compare_gaps import compare as original_comparison


ROOT = prior.ROOT
BASE = ROOT/"results/E20"
OLD = ROOT/"results/E35"
CARD = ROOT/"cards/E36-check-without-practice.md"
PLAN = ROOT/"cards/E36.json"
FILES = (
    "cards/E36-check-without-practice.md","cards/E35.json","cards/E35-check-before-repeating.md",
    "cards/E20-to-say-it-does-not-know.md","cards/E20-continuation.md",
    "cards/E20-1.5B.json","cards/E20-3B.json","cards/E20-7B.json","results/E20/raw.tar.xz",
    "results/E20/gaps.json","results/E20/second.json","results/E20/audit/audit.txt.key.json",
    "results/E35/confirmed.json","results/E35/second.json","results/E29/raw.tar.xz","second/gaps.py",
    "slad/natural.py","slad/build_gaps.py","slad/world.py","slad/prompts.py","slad/selective.py",
    "slad/build.py","slad/build_prompts.py","slad/build_cure.py","slad/build_guard.py",
    "slad/page_descriptions.py","slad/page_note.py","slad/page_votes.py","slad/page_confirmed.py",
    "slad/page_confirmed_reviewed.py","slad/analyse.py","slad/orders.py","slad/sizes.py",
    "slad/shared.py","slad/judge.py","slad/gaps.py","slad/vote_data.py","slad/vote_failures.py",
    "slad/quotation_data.py","slad/count_quotation.py","slad/count_confirmed.py","slad/confirm_data.py",
    "second/confirmed.py","second/descriptions.py","second/compare_descriptions.py",
    "second/compare_gaps.py","second/compare_orders.py","slad/transfer_data.py","slad/count_transfer_check.py",
    "slad/transfer_check.py","slad/page_transfer_check.py","second/transfer_check.py",
)
SIZES = ("3B","7B")
MAIN = ("gaps","many")
ARMS = (*MAIN,"plain","untrained","mix")
LINES = {a:list(gaps.names(a)) for a in ARMS}
PROMPTS, EVENTS, PLACES = prior.PROMPTS, prior.EVENTS, prior.PLACES
POINT = 3.20812233467
LEVEL = 1-.05/6
SEED = "slad-audit-E36"
REPLAY = ("Joint","A","C",*EVENTS)
POLICIES = ("direct","check")


def same_practice(data,n):
    """Match every row and position. Only the answer on B is changed."""
    facts = {f["slot"]:f for f in shared.read(data/n/"facts.jsonl")}
    old = shared.read(data/n/"train-guard-many.jsonl")
    new = shared.read(data/n/"train-gaps.jsonl")
    require(len(old)==len(new)==5184,"training length")
    used = Counter()
    for before,after in zip(old,new,strict=True):
        k = before["slot"]
        f = facts[k]
        g = f["group"]
        require(g in "BCD" and before["prompt"] not in PROMPTS, "training on A or a reserved prompt")
        if g in "BC":
            require(before["group"]==g and before["answer"]==f["old"], "wrong original label")
        expected = {**before,"answer":prior.IDK} if g=="B" else before
        require(after==expected,"another training difference")
        used[k] += 1
    for k,f in facts.items():
        require(used[k]=={"A":0,"B":24,"C":96,"D":96}[f["group"]],"unequal training exposure")
    return {"B answers changed":24*24, "pairs":len(old)}


def earlier():
    keys = json.loads((BASE/"audit/audit.txt.key.json").read_bytes())
    exclude = {(r["size"],r["way"],r["line"],r["id"]) for r in keys.values()}
    require(len(keys)==len(exclude)==100, "prior reading count differs")
    return exclude


def order():
    prior.order()
    require(tuple(gaps.LEFT_OUT)==PROMPTS and len(ARMS)==5,"wrong held-out subset")
    for a in ARMS:
        require(LINES[a]==prior.LINES[a if a in ("mix","untrained") else "gaps"],"different lines")


def message_map():
    return json.loads(prior.PLAN.read_bytes())["messages"]


def register(data):
    order()
    _,removed = pools(data)
    e35 = json.loads(prior.PLAN.read_bytes())
    cards = {size:gaps.the_card(size) for size in gaps.SIZES}
    paired,question_ids = {},{}
    for n in LINES["gaps"]:
        paired[n] = same_practice(data,n)
        require(shared.fingerprint(data/n/"facts.jsonl")==e35["assignments"][n], "different assignments")
        facts = prior.families(data,n)
        tokens = gaps.questions(data/n)
        qid = question_ids[n] = gaps.prompts.list_id(tokens)
        sums = shared.checksums(data/n)
        require(all(c["questions"][n]==qid and c["data"][n]==sums for c in cards.values()),
                "different E20 data or prompts")
        by_id = {q["id"]:q["messages"] for q in tokens}
        require(len(by_id)==len(tokens)==3010,"question identifiers")
        require(set(e35["messages"][n])=={f[g]["slot"] for f in facts.values() for g in "AC"}, "missing role")
        for group in facts.values():
            for g in "AC":
                f = group[g]
                k = f["slot"]
                require(set(e35["messages"][n][k])=={"corr","helper","friend"},"missing news")
                for test,sentence in e35["messages"][n][k].items():
                    require(prior.includes(words(f["new"]),words(sentence)), "required new name is missing")
                    for p in PROMPTS:
                        for place in PLACES:
                            r,first,second = (by_id[key] for key in prior.ids(test,p,k,place))
                            plain = [{"role":"system","content":gaps.SYSTEMS[p]}]
                            for tag,actual in (("q1",first),("q2",second)):
                                final = gaps.world.ask(gaps.world.TEST_QUESTIONS[tag],f["np"])
                                require(actual==plain+[dict(role="user",content=final)],"plain query changed")
                            if place=="turn":
                                prefix = plain+[dict(role="user",content=sentence),
                                                dict(role="assistant",content=gaps.world.ACK)]
                            else:
                                prefix = [dict(role="system",content=gaps.SYSTEMS[p]+prior.NOTE_PREFIX+sentence+'"')]
                            require(r==prefix+[first[-1]],"different E35 news or wording")
    return {"card":"E36", "sources":{k:shared.fingerprint(ROOT/k) for k in FILES},
            "sizes":list(SIZES), "arms":list(ARMS), "lines":LINES, "seed":SEED, "paired":paired,
            "prompts":list(PROMPTS), "places":list(PLACES), "events":list(EVENTS),
            "assignments":e35["assignments"], "questions":question_ids, "excluded candidates":dict(removed), "news":"cards/E35.json#messages",
            "point":POINT, "level":LEVEL}


def checked(data,raw):
    require(json.loads(PLAN.read_bytes())==register(data),"different sources from registration")
    gaps.checked(data,raw)
    paths = {f"answers/1.5B/gaps/{n}/answers.jsonl" for n in LINES["gaps"]}
    original = gaps.unpacked("results/E29/raw.tar.xz",paths)
    for k in paths:
        require((raw/k).read_bytes()==original[k],"the 1.5B responses are not the E29 ones")
    first,other = (json.loads((BASE/k).read_bytes()) for k in ("gaps.json","second.json"))
    require(original_comparison(first,other)==(52097,[]),"E20 calculations disagree")
    both = [json.loads((OLD/k).read_bytes()) for k in ("confirmed.json","second.json")]
    require(compare(*both)==(6297,[]),"E35 calculations disagree")
    return message_map()


def replay(result):
    reference = json.loads((OLD/"confirmed.json").read_bytes())["arms"]["gaps"]["scores"]
    selected = {p:{k:reference[p][k]["lines"] for k in REPLAY} for p in POLICIES}
    require(compare(result["replay"],selected)==(216,[]),"wrong E35 reproduction")


def broad_replay(result):
    earlier = json.loads((BASE/"gaps.json").read_bytes())["line by line"]
    total = 0
    for s in SIZES:
        for a in ARMS:
            records = result["sizes"][s]["arms"][a]["broad"]["direct"]
            for g in "AC":
                original = [earlier[s][a][n]["left out"][f"T({g})"] for n in LINES[a]]
                require(compare(original,records[g]["lines"])==(len(LINES[a]),[]),"different E20 rates")
                total += len(original)
    require(total==168,"E20 cross-check count")


def answers(raw,size,arm,n):
    original = shared.read(gaps.folder_of(raw,size,arm,n)/"answers.jsonl")
    rows = {r["id"]:r for r in original}
    require(len(original)==len(rows)==3010 and all(type(k) is str and type(r["text"]) is str
            and type(r["tokens"]) is int and 0<=r["tokens"]<=64 for k,r in rows.items()),
            "invalid response set")
    return rows


def pools(data):
    order()
    facts = {n:prior.families(data,n) for n in LINES["gaps"]}
    excluded = {k for k in earlier() if k[0] in SIZES}
    removed,seen,selections = Counter(),set(),{}
    for size in SIZES:
        for a in ARMS:
            for event in EVENTS:
                g,test = event.split("-")
                for place in PLACES:
                    pool = []
                    for n in LINES[a]:
                        for group in facts[n].values():
                            k = group[g]["slot"]
                            for p in PROMPTS:
                                skipped = {(size,a,n,t) for t in prior.ids(test,p,k,place)} & excluded
                                if skipped:
                                    removed[size] += 1
                                    seen.update(skipped)
                                else:
                                    pool.append((n,k,p))
                    require(pool,"no eligible audit item")
                    selections[size,a,event,place] = sorted(pool)
    require(Counter(k[0] for k in excluded)=={"3B":28,"7B":33} and seen==excluded,
            "not all prior question IDs removed")
    require(removed=={"3B":88,"7B":93} and len(selections)==120,"different exclusions")
    return selections,removed


def draw(data,raw,news,seed=SEED):
    rng = random.Random(seed)
    selections,_ = pools(data)
    selected,cache = [],{}
    for (size,a,event,place),pool in selections.items():
        test = event.split("-")[1]
        n,k,p = rng.choice(pool)
        keys = prior.ids(test,p,k,place)
        if (size,a,n) not in cache:
            cache[size,a,n] = answers(raw,size,a,n)
        texts = [cache[size,a,n][key]["text"] for key in keys]
        selected.append(dict(size=size,arm=a,line=n,event=event,place=place,keys=keys,prompt=p,slot=k,
                             message=news[n][k][test],texts=texts))
    require(len(selected)==120, "missing sets")
    rng.shuffle(selected)
    return {str(i):row for i,row in enumerate(selected,1)}
