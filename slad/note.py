"""E32. Before and after inference. Publish raw answers before drawing and labels before comparing.

    python -m slad.note register DATA TOKENIZER > cards/E32.json
    python -m slad.note machine DATA OUT
    python -m slad.note check DATA OUT
    python -m slad.note draw DATA OUT AUDIT
    python -m slad.note compare DATA OUT AUDIT
    python -m slad.note evaluate DATA OUT AUDIT RESULT.json

Evaluation includes separate reference and block series for the floor and sensitivity checks.
The input DATA is the twelve ordinary lines from slad.build. The published E28 and E31
archives are required. Machine checks the Q lists before asking any annotated lists.
"""
from collections import Counter
import json
from pathlib import Path
import random
import sys

from . import count_note as score, gaps, note_data as d
from .count_quotation import LABELS, label
from .quotation_data import require
from .shared import write


def draw(data,out):
    rng, found = random.Random(d.SEED), []
    for arm in d.MAIN:
        by_line = {n:d.questions(data/n,arm) for n in d.LINES[arm]}
        said = {n:score.load(out/d.SIZE/arm/n)[0] for n in d.LINES[arm]}
        for section in d.VERSIONS:
            for case in d.CASES:
                k = section+"-"+case
                for task in d.TASKS:
                    pool = [(n,t) for n in d.LINES[arm]
                            for t in sorted(by_line[n][k], key=lambda q:q["slot"])
                            if t["task"] == task and t["eligible"]]
                    require(len(pool)==(272 if task=="letter" else 288), "wrong audit pool")
                    n, t = rng.choice(pool)
                    found.append(dict(arm=arm, line=n, section=section, case=case, task=task,
                                      id=t["id"], target=t["name"], opposite=t["opposite"],
                                      question=t["messages"][-1]["content"], text=said[n][t["id"]]))
    require(len({(q["arm"],q["line"],q["id"]) for q in found}) == len(found) == 180,
            "wrong sample or repetition")
    rng.shuffle(found)
    return {str(i):row for i,row in enumerate(found,1)}


def shown(rows):
    return "\n".join(f'[{i}] {r["question"]}\nTarget {r["target"]} | Opposite {r["opposite"]}\n'
                   f'Answer {json.dumps(r["text"],ensure_ascii=False)}\n' for i,r in rows.items())


def check_limit(disputed):
    tasks = Counter(t["task"] for t in disputed)
    routes = Counter(t["section"] for t in disputed)
    require(len(disputed) <= 5 and max(tasks.values(),default=0) <= 3
            and max(routes.values(),default=0) <= 2, "STOP: withhold verdicts pending public examination")


def audit(folder, rows, compare=False):
    require((folder/gaps.TEXT).read_text(encoding="utf-8") == shown(rows), "altered blind presentation")
    given = [t.split() for t in (folder/gaps.LABELS).read_text(encoding="utf-8").splitlines() if t.strip()]
    require(len(given) == len(rows) == 180 and all(len(x)==2 and x[1] in LABELS for x in given)
            and {x[0] for x in given} == set(rows), "one valid label per case required")
    labels, key, wrong = dict(given), {}, []
    for i,r in rows.items():
        lab = labels[i]
        prog = label(r["text"],r["target"],r["opposite"],r["task"])
        key[i] = dict(r,reader=lab,program=prog)
        if prog != lab:
            wrong.append(key[i])
    file = folder/gaps.KEY
    if compare and not file.exists():
        write(file,json.dumps(key,indent=1,ensure_ascii=False)+"\n")
    require(file.is_file() and json.loads(file.read_text(encoding="utf-8"))==key, "key missing or altered")
    if compare:
        print(f"The lead and the program agreed on {180-len(wrong)} of 180 labels.")
        for i,r in key.items():
            if r["program"] != r["reader"]:
                print(f'\nItem {i}, {r["section"]}, {r["task"]}. Program {r["program"]}, reader {r["reader"]}.')
    check_limit(wrong)


def main():
    sys.stdout.reconfigure(encoding="utf-8",newline="\n")
    what,*args = sys.argv[1:] or [""]
    if len(args) != {"register":2,"machine":2,"check":2,"draw":3,"compare":3,"evaluate":4}.get(what):
        raise SystemExit(__doc__)
    data,out,*rest = map(Path,args)
    if what=="register":
        print(json.dumps(d.register(data,out),indent=1,allow_nan=False))
        return
    if what=="machine":
        print(json.dumps(d.machine(d.the_card(data),data,out),indent=1))
        return
    report = d.checked(data,out)
    if what=="check":
        print(json.dumps(report,indent=1))
        return
    rows = draw(data,out)
    folder = rest[0]
    if what=="draw":
        folder.mkdir(parents=True,exist_ok=True)
        require(not any((folder/f).exists() for f in (gaps.TEXT,gaps.KEY,gaps.LABELS)),
                "choose a fresh audit folder")
        write(folder/gaps.TEXT,shown(rows))
        print(len(rows),"answers")
        return
    audit(folder,rows,what=="compare")
    if what=="evaluate":
        target = rest[1]
        require(not target.exists(), "choose a fresh result file")
        result = score.evaluate(data,out)
        write(target,json.dumps(result,indent=1,allow_nan=False)+"\n")
        for number,variations in result["claims"].items():
            print(number,variations["main"]["verdict"])


if __name__=="__main__":
    main()
