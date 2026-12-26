"""E36. Compare the same check with and without abstention practice.

    python -m slad.transfer_check register DATA
    python -m slad.transfer_check check DATA RAW
    python -m slad.transfer_check draw DATA RAW AUDIT
    python -m slad.transfer_check compare DATA RAW AUDIT
    python -m slad.transfer_check evaluate DATA RAW AUDIT RESULT.json

RAW holds the unmodified E20 archive. E35 supplies the fixed message table.
"""
import json
from pathlib import Path
import sys

from . import count_confirmed as count, transfer_data as d, count_transfer_check as score, gaps, shared
from .quotation_data import require


def read_labels(path, rows):
    labels = [r.split() for r in path.read_text(encoding="utf-8").splitlines() if r.strip()]
    require(len(labels) == len(rows) == 120 and all(len(r) == 2 for r in labels)
            and {r[0] for r in labels} == set(rows), "one classification per set")
    require(all(g in count.GROUPS for _,g in labels),"unknown response category")
    return dict(labels)


def limit(rows,wrong):
    for size in d.SIZES:
        mismatched = [rows[i]["arm"] for i in wrong if rows[i]["size"]==size]
        require(len(mismatched)<=3 and sum(a in d.MAIN for a in mismatched)<=1,
                f"STOP: examine discrepancies in {size} before evaluating")


def audit(folder,rows,open_key):
    require((folder/gaps.TEXT).read_text(encoding="utf-8") == d.prior.shown(rows), "sample has changed")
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
        for size in d.SIZES:
            n = sum(rows[i]["size"]==size for i in wrong)
            print(f"{size}. The lead and the program agreed on {60-n} of 60 categories.")
        for i in wrong:
            print(f'\nSet {i}, program {key[i]["program"]}, reader {key[i]["reader"]}.')
    limit(rows,wrong)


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
        print("E20 source, prior results and E35 question matches verified")
        return
    rows = d.draw(data,paths[0],news)
    folder = paths[1]
    if action == "draw":
        folder.mkdir(parents=True,exist_ok=True)
        require(not any((folder/f).exists() for f in (gaps.TEXT,gaps.KEY,gaps.LABELS)), "fresh folder required")
        shared.write(folder/gaps.TEXT,d.prior.shown(rows))
        print(len(rows),"sets")
        return
    audit(folder,rows,action=="compare")
    if action == "evaluate":
        target = paths[2]
        require(not target.exists(),"choose fresh result file")
        result = score.evaluate(data,paths[0],news)
        d.replay(result)
        d.broad_replay(result)
        shared.write(target,json.dumps(result,indent=1,allow_nan=False)+"\n")
        for size,r in result["sizes"].items():
            for k,variants in r["claims"].items():
                print(size,k,variants["main"]["verdict"])


if __name__ == "__main__":
    main()
