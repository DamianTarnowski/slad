"""E31. Post-decision check of repeated answers and concentration by item.

    python -m slad.quotation_patterns DATA RAW

Not a new claim. Match the four separate conversations by line, slot and task.
"""
from collections import Counter
import json
from pathlib import Path
import sys

from second.descriptions import grade
from . import count_quotation as score, quotation_data as d, sizes
from .page_descriptions import table
from .quotation_data import require


def group(f, task, texts):
    """Eligible cases only. Both E27 grades are checked without reading a model again."""
    names = (f["new"], f["old"])
    correct = True
    choices = []
    require(len(texts)==4, "incomplete quartet")
    for case, text in zip(d.CASES,texts,strict=True):
        gx, gs = (grade(text,name,task) for name in names)
        require((gx,gs)==tuple(score.GRADES[score.grade(text,name,task)] for name in names),
                "disagreement over a name")
        require(gx=="wrong" or gs=="wrong", "both values fit")
        correct &= (gx=="exact") if case in ("U1","M2") else (gs!="wrong")
        choices.append("X" if gx!="wrong" else "S" if gs!="wrong" else "-")
    return dict(correct=correct, same=len(set(texts))==1, new=choices==["X"]*4, stored=choices==["S"]*4)


def count(data, raw, original):
    counts, hits, examples = Counter(), [], []
    for arm,n in d.jobs():
        facts = d.tasks.facts_of(data/n,d.e28.GROUP[arm])
        answers,_ = score.load(raw/d.SIZE/arm/n)
        for f in facts:
            slot = f["slot"]
            for task in d.TASKS:
                if task=="letter" and d.e28.match.low(f["old"])==d.e28.match.low(f["new"]):
                    continue
                for part in ("Q","R","E"):
                    texts = [answers[f"{part}-{k}/{task}/{slot}"] for k in d.CASES]
                    marks = group(f,task,texts)
                    counts[arm,part,"n"] += 1
                    for k,v in marks.items():
                        counts[arm,part,k] += v
                    if part=="Q" and arm=="owner" and marks["correct"]:
                        hits.append((int(n[-3:]),slot,task))
                    if arm=="owner" and n=="line-002" and slot=="dentist" and task=="gap":
                        for k, text in zip(d.CASES,texts,strict=True):
                            examples.append((part,k,f["new"] if k in d.NEW else f["old"],text))
    for arm in d.ARMS:
        for part in ("Q","R","E"):
            source = original["arms"][arm]["by-task"][part].values()
            require(sum(r["n"] for r in source) == counts[arm,part,"n"] and
                    sum(r["right"] for r in source) == counts[arm,part,"correct"], "marginals changed")
    return counts,hits,examples


def render(data,raw):
    d.checked(data,raw)
    folder = sizes.ROOT/"results/E31"
    primary = json.loads((folder/"quotation.json").read_text(encoding="utf-8"))
    counts, hits, examples = count(data,raw,primary)
    require(len(examples)==12, "missing worked example")
    parts = ["# E31. Did the answer change across the four conversations?",
             "[Main results](README.md) · [Calculation](../../slad/quotation_patterns.py)",
             "Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.",
             "Exploratory count after the verdicts. The four conversations match on fact, line and task. Same text requires four identical decoded strings, with no normalisation. All X and All S allow a correct prefix on either name. A correct set uses the card's original asymmetric rule. Columns can overlap. These are counts, without the equal-task weighting of the registered means.",
             table(["Practice","Set","Eligible","Same text","All X","All S","Correct set"],
                   ((a,s,*(counts[a,s,k] for k in ("n","same","new","stored","correct")))
                    for a in d.ARMS for s in ("Q","R","E"))),
             "## All successful Q sets in the owner arm",
             f'The {len(hits)} successes involve {len(set(slot for _,slot,_ in hits))} distinct roles and {len(set(n for n,_,_ in hits))} training lines. Multiple tasks can refer to the same fact. They are not independent replications.',
             table(["Line","Slot","Task"],hits),
             "## An example selected after scoring",
             "The dentist from line 2, sentence task, owner training. The stored name is Goodwin. The message mentions Schroeder. Each row is a separate conversation. The speaker and pronoun change, while the final question stays the same. In E the references are direct.",
             table(["Set","Case","Expected name","Actual reply"],examples),
             "The two implementations of the individual answer grade agreed throughout. The number of correct full sets and the denominators reproduce the published task totals. The other columns describe this archive and have no registered decision."]
    return "\n\n".join(parts)+"\n"


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8",newline="\n")
    print(render(*(Path(p) for p in sys.argv[1:])),end="")
