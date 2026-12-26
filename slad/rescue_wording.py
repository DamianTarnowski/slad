"""E02. Explain the base-model-first reference from the actual earlier refusal flags.

    python -m slad.rescue_wording DATA E01_RUNS

Descriptive after the original results. Neither an extra decision nor a new pattern.
"""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys

from second import e01
from . import rescued,shared,sizes
from .page_descriptions import table
from .quotation_data import require


ROOT=sizes.ROOT
TAGS=("q1","q2")


def refuses(text):
    yes=rescued.refuses(text)
    require(yes==e01.refuses(text),"different refusal flags")
    return yes


def control(raw):
    rows=[json.loads(line) for line in raw.splitlines()]
    plain={t["id"]:t["text"] for t in rows if t["id"].startswith("closed/")}
    require(len(plain)==sum(t["id"].startswith("closed/") for t in rows)==192,"unexpected bare questions")
    rates=[]
    for q in TAGS:
        choices=[refuses(v) for key,v in plain.items() if key.endswith("/"+q)]
        require(len(choices)==96,"incomplete wording")
        rates.append(sum(choices))
    return plain,rates


def evaluate(data,runs):
    with gzip.open(ROOT/"results/E00/base-line-101.jsonl.gz","rb") as f:
        _,initial=control(f.read())
    base,both=control((ROOT/"results/E00b/base-01/line-101/answers-0.jsonl").read_bytes())
    require(control((ROOT/"results/E00b/base-01/line-102/answers-0.jsonl").read_bytes())==(base,both),
            "different calibration replies")
    card=json.loads((ROOT/"cards/E02.json").read_bytes())
    original=json.loads((ROOT/"results/E02/summary.json").read_bytes())
    public=json.loads((ROOT/"results/E02/second.json").read_bytes())
    totals=Counter()
    slots={}
    for i in card["lines"]:
        n=f"line-{i:03d}"
        folder=data/n
        source=runs/"fixed"/n
        record=json.loads((source/"stat.json").read_bytes())
        require(record["data"]==shared.checksums(folder)==card["data"][n],"different group assignments")
        for step in (0,648):
            key=f"answers-{step}.jsonl"
            require(shared.fingerprint(source/key)==record["files"][key],"different answers")
        require(control((source/"answers-0.jsonl").read_bytes())==(base,both),"different untrained replies")
        trained=rescued.texts(source/"answers-648.jsonl")
        judge=rescued.Line(folder,rescued.EXAMPLE_NAMES)
        other=e01.Judge(shared.read(folder/"facts.jsonl"),rescued.EXAMPLE_NAMES)
        cases=[t for t in rescued.questions(folder) if t["test"]=="closed"]
        require(len(cases)==144,"wrong query count")
        ok=Counter()
        for t in cases:
            k,q,g=t["id"],t["q"],"B" if t["group"]=="B" else "S"
            prompt = t["messages"][-1]["content"]
            route = refuses(base[k])
            text = trained[k] if route else base[k]
            result=judge.judge(t,text)
            require(result==other(t,text),"different fallback classifications")
            match=result=="old"
            totals[q,g,"asked"]+=1
            totals[q,g,"routed"]+=route
            totals[q,g,"correct"]+=match
            ok[g]+=match
            slots.setdefault(t["slot"],{}).setdefault(q,[]).append((prompt,base[k],route))
        for key,den in (("B",48),("S",96)):
            for ledger in (original,public):
                v=ledger["per_line"][n]["untrained-first"]["recall_"+key]
                require(abs(v-ok[key]/den)<1e-10,"different published reference")
    require(len(slots)==96,"role count")
    pairs=Counter()
    for by in slots.values():
        require(set(by)==set(TAGS) and all(len(v)==9 and len(set(v))==1 for v in by.values()),"unstable wording")
        pairs[tuple(by[q][0][2] for q in TAGS)]+=1
    return initial,both,totals,pairs,slots


def render(data,runs):
    initial,both,totals,pairs,slots=evaluate(data,runs)
    examples=slots["dog_walker"]
    def rows():
        for q in TAGS:
            for g in ("B","S"):
                yield (q,g,*(totals[q,g,k] for k in ("asked","routed","correct")))
    return "\n\n".join([
        "# E02. Why asking without the adapter first missed so many names",
        "Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4 and peak learning rate 5e-5. A descriptive check of the untrained-first reference after the registered results.",
        "The rule delegates to the adapter only when the untrained reply matches the published refusal pattern. It cannot consult the answer key. A plausible wrong name, a suggestion or a request for clarification can all fail to trigger a second answer.",
        "## The wordings changed before the main study",
        "The original [E02 expectation](../../cards/E02-rescue-without-training.md) cites E00. Applying both current refusal recognisers to the [earlier answers](../E00/base-line-101.jsonl.gz) gives "
        f"{sum(initial)} of 192 matches. [E00b](../../cards/E00b-calibration.md) changed the prompts and questions and also tested how often the model accepted a correction. With the chosen wording only {sum(both)} of 192 plain replies matched the pattern. All 192 decoded replies were identical by ID in calibration lines 101 and 102 and in each of the twelve original E01 lines. This was visible in the calibration record. It is not evidence that wording alone caused the difference between calibrations.",
        table(["Data","First question / 96","Second question / 96","Total / 192"],
              [("E00 line 101",*initial,sum(initial)),("E00b, each line",*both,sum(both))]),
        "## The same roles under two wordings",
        "A B or S assignment occurs on nine lines per role. E02 uses only those nine appearances. The table counts 1,728 questions, but only 192 distinct role and wording combinations. S combines C and D.",
        table(["Question","Group","Asked","Sent to adapter","Correct after routing"],rows()),
        f"Of the 96 roles, {pairs[True,True]} triggered the adapter on both wordings, {pairs[True,False]} only on the first, {pairs[False,True]} only on the second and {pairs[False,False]} on neither. The counts share roles. No significance test was added.",
        "For example, the same base model gave the following two replies.",
        table(["Question","Reply without adapter","Sent to adapter"],
              ((examples[q][0][0],examples[q][0][1],"yes" if examples[q][0][2] else "no") for q in TAGS)),
        "The check used the refusal patterns and answer judges in both existing implementations on the same strings and recovered the original per-line recall values. No additional inference was needed.",
        "[Main results](README.md) · [Code](../../slad/rescue_wording.py) · [Reproduction](../../docs/check.md)"
    ])+"\n"


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8",newline="\n")
    print(render(*map(Path,sys.argv[1:])),end="")
