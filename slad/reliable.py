"""E33. Aggregate archived E27 replies by fact, with a new stratified reading.

    python -m slad.reliable register DATA
    python -m slad.reliable check DATA RAW
    python -m slad.reliable draw DATA RAW AUDIT
    python -m slad.reliable compare DATA RAW AUDIT
    python -m slad.reliable evaluate DATA RAW AUDIT RESULT.json

RAW is the unmodified E27 archive after extraction. No new generation.
"""
from collections import Counter
import json
from pathlib import Path
import sys

from . import count_descriptions as original, count_reliable as count, reliable_data as d
from . import gaps, shared
from .quotation_data import require


def draw(data, answers, seed=d.SEED):
    targets, rng = d.selection(data,seed)
    wording = json.loads(d.source.WORDS.read_bytes())
    rows = []
    for size, arm, line, slot in targets:
        qs = d.source.questions(data/line,arm,wording)
        for k in d.LISTS:
            for task in d.TASKS:
                name = f"{k}/{task}/{slot}"
                t, = [v for v in qs[k] if v["id"] == name]
                require(t["eligible"], "tied target in sample")
                rows.append(dict(size=size, arm=arm, line=line, id=name, slot=slot, task=task,
                                 target=t["name"], question=t["messages"][-1]["content"],
                                 text=answers[size,arm,line,k][name]))
    require(len(rows) == len({(r["size"],r["arm"],r["line"],r["id"]) for r in rows}) == 288,
            "incomplete sample")
    rng.shuffle(rows)
    return {str(i):row for i,row in enumerate(rows,1)}


def shown(rows):
    return "\n".join(f'[{i}] {r["question"]}\nTarget {r["target"]}\n'
                     f'Answer {json.dumps(r["text"],ensure_ascii=False)}\n' for i,r in rows.items())


def limit(disagreements):
    by_task = Counter(r["task"] for r in disagreements)
    require(len(disagreements) <= 9 and max(by_task.values(),default=0) <= 4,
            "STOP: publish the discrepancies and examine the judging rule before evaluation")


def audit(folder, rows, reveal):
    require((folder/gaps.TEXT).read_text(encoding="utf-8") == shown(rows), "altered sample")
    given = [t.split() for t in (folder/gaps.LABELS).read_text(encoding="utf-8").splitlines() if t.strip()]
    require(len(given) == len(rows) == 288 and all(len(r)==2 and r[1] in original.LABEL for r in given)
            and {r[0] for r in given} == set(rows), "one valid label per item required")
    labels, key, wrong = dict(given), {}, []
    for i,r in rows.items():
        program = original.LABEL[original.grade(r["text"],r["target"],r["task"])]
        key[i] = dict(r,reader=labels[i],program=program)
        if labels[i] != program:
            wrong.append(key[i])
    file = folder/gaps.KEY
    if reveal and not file.exists():
        shared.write(file,json.dumps(key,indent=1,ensure_ascii=False)+"\n")
    require(file.is_file() and json.loads(file.read_bytes()) == key, "missing or altered key")
    if reveal:
        print(f"The lead and program agreed on {288-len(wrong)} of 288 labels in the new reading.")
        for i,r in key.items():
            if r["program"] != r["reader"]:
                print(f'\nItem {i}, {r["task"]}. Program {r["program"]}, reader {r["reader"]}.')
    limit(wrong)


def main():
    sys.stdout.reconfigure(encoding="utf-8",newline="\n")
    action,*args = sys.argv[1:] or [""]
    if len(args) != {"register":1,"check":2,"draw":3,"compare":3,"evaluate":4}.get(action):
        raise SystemExit(__doc__)
    data,*paths = map(Path,args)
    if action == "register":
        print(json.dumps(d.register(data),indent=1,allow_nan=False))
        return
    answers = d.checked(data,paths[0])
    if action == "check":
        print("E27 inputs, outputs, E26 replay and independent evaluations verified")
        return
    rows = draw(data,answers)
    folder = paths[1]
    if action == "draw":
        folder.mkdir(parents=True,exist_ok=True)
        require(not any((folder/f).exists() for f in (gaps.TEXT,gaps.KEY,gaps.LABELS)), "fresh folder required")
        shared.write(folder/gaps.TEXT,shown(rows))
        print(len(rows),"answers")
        return
    audit(folder,rows,action=="compare")
    if action == "evaluate":
        target = paths[2]
        require(not target.exists(), "choose fresh result file")
        result = count.evaluate(data,answers)
        d.check_replay(result,json.loads((d.DIR/"descriptions.json").read_bytes()))
        shared.write(target,json.dumps(result,indent=1,allow_nan=False)+"\n")
        for number,variations in result["claims"].items():
            print(number,variations["main"]["verdict"])


if __name__ == "__main__":
    main()
