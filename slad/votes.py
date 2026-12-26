"""E34. Four-prompt archive scoring and the audit of word groups.

    python -m slad.votes register DATA
    python -m slad.votes check DATA RAW
    python -m slad.votes draw DATA RAW AUDIT
    python -m slad.votes compare DATA RAW AUDIT
    python -m slad.votes evaluate DATA RAW AUDIT RESULT.json

RAW holds the unmodified E29 archive. The registration pins both old archives.
"""
import json
from pathlib import Path
import re
import sys

from . import count_votes as count, vote_data as d, gaps, shared
from .quotation_data import require


def read_labels(path, rows):
    labels = [r.split() for r in path.read_text(encoding="utf-8").splitlines() if r.strip()]
    require(len(labels) == len(rows) == 60 and all(len(r) == 3 for r in labels)
            and {r[0] for r in labels} == set(rows), "one numbered response per set")
    result = {}
    for i, pattern, bits in labels:
        require(re.fullmatch(r"[1-4]{4}",pattern) and re.fullmatch(r"[01]{4}",bits),
                f"{i}: four group digits and four accuracy bits required")
        require(all(int(c) <= 1+len(set(pattern[:j])) for j,c in enumerate(pattern)),
                f"{i}: groups must be numbered by first occurrence")
        result[i] = (pattern, bits)
    return result


def limit(wrong):
    require(len(wrong) <= 3,"STOP: publish discrepancies and examine the grouping before evaluating")


def audit(folder,rows,open_key):
    require((folder/gaps.TEXT).read_text(encoding="utf-8") == d.shown(rows), "sample has changed")
    labels = read_labels(folder/gaps.LABELS,rows)
    key, wrong = {}, []
    for i,r in rows.items():
        program = d.code(r["replies"], r["target"])
        key[i] = dict(r,reader=list(labels[i]),program=list(program))
        if program != labels[i]:
            wrong.append(i)
    path = folder/gaps.KEY
    if open_key and not path.exists():
        shared.write(path,json.dumps(key,indent=1,ensure_ascii=False)+"\n")
    require(path.is_file() and json.loads(path.read_bytes())==key, "key missing or altered")
    if open_key:
        print(f"The lead and the program agreed on both codes for {60-len(wrong)} of 60 sets.")
        for i in wrong:
            print(f'\nSet {i}, program {" ".join(key[i]["program"])}, reader {" ".join(key[i]["reader"])}.')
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
    d.checked(data,paths[0])
    if action == "check":
        print("E29 records and evaluations and E20 comparison verified")
        return
    rows = d.draw(data,paths[0])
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
        result = count.evaluate(data,paths[0])
        d.check_replay(result,json.loads((d.DIR/"abstention.json").read_bytes()))
        shared.write(target,json.dumps(result,indent=1,allow_nan=False)+"\n")
        for number,variations in result["claims"].items():
            print(number,variations["main"]["verdict"])


if __name__ == "__main__":
    main()
