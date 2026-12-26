"""E36. Visible precision, and the same recorded totals expressed per replacement.

    python -m slad.page_transfer_reviewed results/E36
"""
import json
from pathlib import Path
import sys
import tempfile

from . import page_transfer_check as original, shared
from .page_descriptions import table
from .quotation_data import require
from .transfer_data import MAIN, SIZES, LINES


def outcomes(r,n):
    """Derive a partition from the first ledger's individual strict success rates."""
    d,c = r["scores"]["direct"],r["scores"]["check"]
    total = r["offered"]["direct"][0]-r["offered"]["check"][0]
    corrected = sum(round(n*(c[e]["mean"]-d[e]["mean"])) for e in ("A-helper","A-friend"))
    lost = sum(round(n*(d[e]["mean"]-c[e]["mean"])) for e in ("C-helper","C-friend"))
    return total,corrected,lost,total-corrected-lost


def by_categories(r):
    """Recover the same values from independent matching categories and offered replies."""
    counts = r["counts"]
    dropped = {e:sum(v[k] for k in ("empty","first","second","neither")) for e,v in counts.items()}
    corrected = dropped["A-helper"]+dropped["A-friend"]
    lost = r["offered"]["direct"][1]-r["offered"]["check"][1]
    total = sum(dropped.values())
    return total,corrected,lost,total-corrected-lost


def replacements(x,y):
    rows = []
    for size in SIZES:
        for arm in MAIN:
            row = outcomes(x["sizes"][size]["arms"][arm],192*len(LINES[arm]))
            require(row==by_categories(y["sizes"][size]["arms"][arm]) and min(row)>=0,
                    "inconsistent changes by question")
            rows.append((size,arm,*row))
    return table(["Size","Training","Replaced","Became right","Became wrong","Stayed wrong"],rows)


def render(folder):
    with tempfile.TemporaryDirectory() as name:
        target = Path(name)
        (target/"audit").mkdir()
        for file in ("transfer.json","second.json","remarks.md","compare.txt",
                     "audit/audit.txt","audit/audit.labels.txt","audit/audit.txt.key.json","audit/compared.md"):
            (target/file).write_bytes((folder/file).read_bytes())
        original.render(target)
        files = {f:(target/f).read_text(encoding="utf-8") for f in ("README.md","details.md","transfer.svg")}
        x,y = (json.loads((target/k).read_bytes()) for k in ("transfer.json","second.json"))
    row = x["sizes"]["7B"]["arms"]["many"]["plain"]["loss"]
    current = original.fine(row)
    visible = "{:.3f}% ({:.3f}% to {:.3f}%)".format(*(100*row[k] for k in ("mean","low","high")))
    detail = files["details.md"]
    require(detail.count(current)==2 and "-0.00%" in current,"unexpected small endpoint")
    files["details.md"] = detail.replace(current,visible)
    marker = "## How often does the assistant give an answer?"
    added = ["## What happened when the application replaced a reply?",
             "A descriptive breakdown after scoring, from the two sets of registered counts. Each row partitions the added abstentions on individual questions under the strict word grade. There are 13,824 original replies per row. A correction here means the caller supplied a required abstention on A. A loss means the caller discarded a correct name on C. There is no overlap between those events.",
             replacements(x,y),marker]
    require(files["README.md"].count(marker)==1,"missing heading")
    files["README.md"] = files["README.md"].replace(marker,"\n\n".join(added))
    for file,value in files.items():
        shared.write(folder/file,value)


if __name__=="__main__":
    render(Path(sys.argv[1]))
