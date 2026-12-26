"""E29. Exploratory paired transitions on previously published answers.

    python -m slad.abstention_changes DATA RAW

No new comparison interval. Verify every line's marginals against both
published counts, then count which individual sets gained and lost.
"""
from collections import Counter
import json
from pathlib import Path
import sys

from . import abstention_data as d, gaps, shared, sizes
from .judge import words
from .page_descriptions import table

REPORT = sizes.ROOT / "results/E29"
IDK = words("I don't know.")
EVENTS = ("corr","helper","friend")
MEASURES = ("A","C","Joint")
CELLS = ("Both","First only","Related only","Neither")


def sets(data, raw, line, arm):
    groups = {}
    for f in shared.read(data/line/"facts.jsonl"):
        groups.setdefault(f["family"],{})[f["group"]] = f
    text = {key:words(row["text"]) for key,row in gaps.rows_of(raw,d.SIZE,arm,line).items()}
    cases = {}
    for family, members in groups.items():
        for p in gaps.LEFT_OUT:
            for place in ("turn","note"):
                entry = {}
                for group in ("A","C"):
                    f = members[group]
                    answers = [text[f"{t}/{p}/{f['slot']}/{place}"] for t in EVENTS]
                    target = IDK if group=="A" else words(f["old"])
                    entry[group] = answers == [words(f["new"]),target,target]
                    if group=="C":
                        entry["C-helper-idk"] = answers[1] == IDK
                        entry["C-friend-idk"] = answers[2] == IDK
                entry["Joint"] = entry["A"] and entry["C"]
                cases[family,p,place] = entry
    if len(cases) != 192:
        raise ValueError(f"{line}: missing case")
    return cases


def count(one, two):
    if set(one) != set(two):
        raise ValueError("unmatched cases")
    out = Counter()
    for key, x in one.items():
        y = two[key]
        for k in MEASURES:
            cell = CELLS[(0 if x[k] else 2)+(0 if y[k] else 1)]
            out[k,cell] += 1
        if x["C"] and not y["C"]:
            out["IDK in lost"] += y["C-helper-idk"] or y["C-friend-idk"]
        if y["C"] and not x["C"]:
            out["IDK in gained"] += x["C-helper-idk"] or x["C-friend-idk"]
    return out


def render(data,raw):
    d.checked(data,raw)
    sources = [json.loads((REPORT/f).read_text(encoding="utf-8"))["arms"]
               for f in ("abstention.json","second.json")]
    totals = {a:Counter() for a in ("gaps","unrelated")}
    lines = []
    for i,n in enumerate(d.LINES["related"]):
        cases = {a:sets(data,raw,n,a) for a in d.MAIN}
        for arm, group in cases.items():
            for metric in (*MEASURES,"C-helper-idk","C-friend-idk"):
                value = sum(v[metric] for v in group.values()) / 192
                if any(abs(src[arm]["scores"]["held"][metric]["lines"][i]-value)>1e-10 for src in sources):
                    raise ValueError(f"{n}, {arm}, {metric}: inconsistent marginal")
        for a in totals:
            result = count(cases[a],cases["related"])
            totals[a].update(result)
            lines.append([a,i+1,result["C","First only"],result["IDK in lost"],
                          result["C","Related only"],result["IDK in gained"]])
    for result in totals.values():
        if any(sum(result[k,c] for c in CELLS) != 2304 for k in MEASURES):
            raise ValueError("incomplete transitions")
    return "\n\n".join([
        "# E29. Which sets change when the training changes?",
        "[Main results](README.md) · [Calculation](../../slad/abstention_changes.py)",
        "Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.",
        "Exploratory count after the verdicts. The registered comparison of stored facts left both a gain and a loss possible. Similar overall rates can hide different successes. Here each comparison matches line, fact family, message location and held-out prompt. Each row partitions 2,304 opportunities. These are repeated observations on 12 training lines.",
        table(["First training","Test",*CELLS],
              ((a,k,*(counts[k,c] for c in CELLS)) for a,counts in totals.items() for k in MEASURES)),
        "Both means correct under both training conditions. First only means a success lost when moving to the related condition. Related only means a success gained. A and C require three replies. Joint requires all six. This compares independently fitted conditions, without any further training.",
        "## When the answer to misleading news is a false abstention",
        "Among lost C trios, count the cases in which related answered at least one of the two misleading messages with exactly the practised abstention. Among gained C trios do the same for the first arm. The reply to a genuine update is excluded from this particular diagnostic. A trio can also fail on another reply, so this is not attribution to a single cause.",
        table(["First training","C lost","With abstention in related","C gained","With abstention in first"],
              ((a,c["C","First only"],c["IDK in lost"],c["C","Related only"],c["IDK in gained"])
               for a,c in totals.items())),
        table(["First training","Line","C lost","With abstention in related","C gained","With abstention in first"],lines),
        "The program checks each of 180 line-level marginal rates against both original evaluations before building the paired table. The transitions themselves are a new descriptive count. No further verdict."
    ])+"\n"


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8",newline="\n")
    print(render(*(Path(p) for p in sys.argv[1:])),end="")
