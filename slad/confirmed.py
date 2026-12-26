"""E35. Comparing a reply with the same model's two plain answers.

    python -m slad.confirmed register DATA
    python -m slad.confirmed check DATA RAW
    python -m slad.confirmed draw DATA RAW AUDIT
    python -m slad.confirmed compare DATA RAW AUDIT
    python -m slad.confirmed evaluate DATA RAW AUDIT RESULT.json

RAW holds the unmodified E29 archive. The registration pins both old archives.
"""
import json
from pathlib import Path
import sys

from . import count_confirmed as count, confirm_data as d, gaps, shared
from .quotation_data import require


def read_labels(path, rows):
    labels = [r.split() for r in path.read_text(encoding="utf-8").splitlines() if r.strip()]
    require(len(labels) == len(rows) == 60 and all(len(r) == 2 for r in labels)
            and {r[0] for r in labels} == set(rows), "one classification per set")
    require(all(g in count.GROUPS for _,g in labels),"unknown response category")
    return dict(labels)


def limit(wrong):
    require(len(wrong) <= 3,"STOP: publish discrepancies and examine the matching before evaluating")


def audit(folder,rows,open_key):
    require((folder/gaps.TEXT).read_text(encoding="utf-8") == d.shown(rows), "sample has changed")
    labels = read_labels(folder/gaps.LABELS,rows)
    key, wrong = {}, []
    for i,r in rows.items():
        program = count.category(r["message"],*r["texts"])
        key[i] = dict(r,reader=labels[i],program=program)
        if program != labels[i]:
            wrong.append(i)
    path = folder/gaps.KEY
    if open_key and not path.exists():
        shared.write(path,json.dumps(key,indent=1,ensure_ascii=False)+"\n")
    require(path.is_file() and json.loads(path.read_bytes())==key, "key missing or altered")
    if open_key:
        print(f"The lead and the program agreed on the category for {60-len(wrong)} of 60 sets.")
        for i in wrong:
            print(f'\nSet {i}, program {key[i]["program"]}, reader {key[i]["reader"]}.')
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
    news = d.checked(data,paths[0])
    if action == "check":
        print("E29 inputs, E20 comparison and E34 reports verified")
        return
    rows = d.draw(data,paths[0],news)
    folder = paths[1]
    if action == "draw":
        folder.mkdir(parents=True,exist_ok=True)
        require(not any((folder/f).exists() for f in (gaps.TEXT,gaps.KEY,gaps.LABELS)), "fresh folder required")
        shared.write(folder/gaps.TEXT,d.shown(rows))
        print(len(rows),"sets")
        return
    audit(folder,rows,action=="compare")
    if action == "evaluate":
        target = paths[2]
        require(not target.exists(),"choose fresh result file")
        result = count.evaluate(data,paths[0],news)
        d.check_replay(result,*(json.loads((d.DIR/name).read_bytes()) for name in ("votes.json","failures.json")))
        shared.write(target,json.dumps(result,indent=1,allow_nan=False)+"\n")
        for number,variations in result["claims"].items():
            print(number,variations["main"]["verdict"])


if __name__ == "__main__":
    main()
