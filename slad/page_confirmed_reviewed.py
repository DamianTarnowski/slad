"""E35. Clarify the provenance of the weights and keep small interval endpoints visible.

    python -m slad.page_confirmed_reviewed results/E35
"""
import json
from pathlib import Path
import sys
import tempfile

from . import page_confirmed as page, shared
from .quotation_data import require


INTRO = ("Archived E29 material. No training or new generation in E35. "
         "The original adapters used "+page.TITLE)


def fine(row):
    m,lo,hi = (100*row[k] for k in ("mean","low","high"))
    return f"{m:.2f}% ({lo:.2f}% to {hi:.2f}%)"


def revise(text,results,detail):
    require(text.count(page.TITLE)==1,"title changed")
    text = text.replace(page.TITLE,INTRO)
    for arm in page.d.ARMS:
        plain = results["arms"][arm]["plain"]
        for k in ("loss","bound"):
            before,after = page.rate(plain[k]),fine(plain[k])
            if detail:
                label = f"| {k} | "
                section = "### "+page.HEAD[arm]+"\n\n"
                require(text.count(section)==1, "section missing")
                left,right = text.split(section)
                block,separator,tail = right.partition("\n\n### ")
                require(block.count(label+before+" |")==1,"unexpected line table")
                text = left+section+block.replace(label+before+" |",label+after+" |")+separator+tail
        original = " | ".join(page.rate(plain[k]) for k in ("loss","bound"))
        precise = " | ".join(fine(plain[k]) for k in ("loss","bound"))
        require(text.count(original)==1,"unexpected bound table")
        text = text.replace(original,precise)
    require("-0.0%" not in text,"unresolved small endpoint")
    return text


def render(folder):
    with tempfile.TemporaryDirectory() as name:
        target = Path(name)
        (target/"audit").mkdir()
        for filename in ("confirmed.json","second.json","compare.txt","remarks.md","audit/compared.md",
                         "audit/audit.txt","audit/audit.labels.txt","audit/audit.txt.key.json"):
            (target/filename).write_bytes((folder/filename).read_bytes())
        page.render(target)
        results = json.loads((target/"confirmed.json").read_bytes())
        files = {f:(target/f).read_text(encoding="utf-8") for f in ("README.md","details.md","check.svg")}
    for f in ("README.md","details.md"):
        files[f] = revise(files[f],results,f=="details.md")
    for f,text in files.items():
        shared.write(folder/f,text)


if __name__=="__main__":
    render(Path(sys.argv[1]))
