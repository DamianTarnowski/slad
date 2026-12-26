"""E32 after the registered analysis. Pair value matches on the same quoted case.

    python -m slad.note_changes DATA RAW OUTPUT.json
    python -m second.note_changes DATA RAW SECOND.json
    python -m slad.note_changes DATA RAW

No new model calls, decision boundaries or claims.
"""
from collections import Counter
import json
from pathlib import Path
import sys

from . import count_note as c, count_quotation as previous, note_data as d, sizes, tasks
from .page_descriptions import table
from .quotation_data import require
from second.compare_descriptions import compare


OWNER = "owner"
DEST = sizes.ROOT/"results/E32"
STORED = ("M1","U2")
KINDS = ("X","Bare S","Prefixed S","Neither")
NOTES = d.VERSIONS[1:]
PAIRS = ("Q","P")


def kind(x,s):
    require(not (x and s),"ambiguous response")
    if x:
        return 0
    if s==previous.prefix.EXACT:
        return 1
    if s==previous.prefix.FORGIVEN:
        return 2
    return 3


def rows(counts,k):
    return [[counts[i,j] for j in range(k)] for i in range(k)]


def line(facts,folder):
    raw,_ = c.load(folder)
    by_case = {(case,v):Counter() for case in STORED for v in NOTES}
    paired = {key:Counter() for key in PAIRS}
    for fact in facts:
        for task in d.TASKS:
            if task=="letter" and not d.q.e28.eligible({"X":fact["new"],"S":fact["old"]},task,two=True):
                continue
            kinds,hit = {},{}
            for key in d.LISTS:
                v,case = key.split("-")
                text = raw[f"{key}/{task}/{fact['slot']}"]
                x,s = (c.grade(text,fact[k],task) for k in ("new","old"))
                kinds[v,case] = kind(x,s)
                hit[key] = previous.Answer(x,s,case in d.q.NEW).right()
            success = c.outcomes(hit)
            for tag in PAIRS:
                paired[tag][int(success[tag]),int(success["A"])] += 1
            for case,v in by_case:
                by_case[case,v][kinds["Q",case],kinds[v,case]] += 1
    return {"sets":{k:rows(v,2) for k,v in paired.items()},
            "cases":{case:{v:rows(by_case[case,v],4) for v in NOTES} for case in STORED}}


def evaluate(data,raw):
    d.checked(data,raw)
    return {n:line(tasks.facts_of(data/n,"C"),raw/d.SIZE/OWNER/n) for n in d.LINES[OWNER]}


def sum_tables(tables,size):
    matrices=list(tables)
    require(matrices and all(len(m)==size and all(len(row)==size and
            all(type(v) is int and v>=0 for v in row) for row in m) for m in matrices),"bad table shape")
    return [[sum(m[i][j] for m in matrices) for j in range(size)] for i in range(size)]


def merged(x,version,case=None):
    if case is None:
        return sum_tables((r["sets"][version] for r in x.values()),2)
    return sum_tables((r["cases"][case][version] for r in x.values()),4)


def margins(arm,key):
    r=arm["choices"][key]
    return [r["X"],r["S"]-r["prefix-S"],r["prefix-S"],r["none"]]


def verify(x,program):
    require(list(x)==d.LINES[OWNER],"missing or unordered lines")
    arm=program["arms"][OWNER]
    def total(name):
        return sum(row["right"] for row in arm["by-task"][name].values())
    for tag in PAIRS:
        items=merged(x,tag)
        require(sum(map(sum,items))==848 and sum(items[1])==total(tag) and
                sum(row[1] for row in items)==total("A"),"wrong sets")
    for case in STORED:
        for v in NOTES:
            items=merged(x,v,case)
            before,after=margins(arm,"Q-"+case),margins(arm,v+"-"+case)
            require(sum(map(sum,items))==848 and list(map(sum,items))==before and
                    list(map(sum,zip(*items)))==after,"wrong name totals")


def both_cases(x,v):
    return sum_tables((merged(x,v,case) for case in STORED),4)


def current(data,raw):
    first=evaluate(data,raw)
    for f in ("changes.json","changes-second.json"):
        count,disagree=compare(first,json.loads((DEST/f).read_bytes()))
        require(count==1632 and not disagree,"different supplementary counts")
    for name in ("note.json","second.json"):
        verify(first,json.loads((DEST/name).read_bytes()))
    return first


def render(x):
    def all_rows():
        for case in ("Both",*STORED):
            for v in NOTES:
                cells=both_cases(x,v) if case=="Both" else merged(x,v,case)
                for i,source in enumerate(KINDS):
                    yield (case,v,source,*cells[i],sum(cells[i]))
    def sets():
        for tag in PAIRS:
            vals=merged(x,tag)
            yield (tag,vals[1][1],vals[1][0],vals[0][1],vals[0][0])
    def from_new():
        for tag in NOTES:
            xs=both_cases(x,tag)[0]
            yield (tag,sum(xs),xs[0],xs[1]+xs[2],xs[2],xs[3])
    return "\n\n".join([
        "# E32. What happened to the answers that followed the wrong name?",
        "Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4. Owner training only.",
        "Descriptive counts added after the [registered analysis](README.md). Same records, no new model calls or verdicts. Pair each task, line, role and case with itself. These raw counts do not estimate uncertainty.",
        "## When the task required the stored value",
        "This table pools two cases per eligible set, M1 and U2, giving 1,696 replies across 848 sets. In each, the quotation is about Mark. The quoted name X is wrong for the user. Of the replies matching X without a note, how many changed to a match for the stored name S when the note was added? Each row follows the same initial replies. A1 and A2 are the two orders of the note about the person, P1 and P2 identify the speaker.",
        table(["Note","Initially X","Still X","Now S, bare or prefixed","Of those, prefixed S","Now neither"],from_new()),
        "These counts accept a correct prefix on either side for identifying a match. A bare initial does not identify a full name. The Neither category can include a formatting error. A new match for S need not correspond to a previously correct complete set.",
        "## Complete task sets",
        "The main E32 rule requires the bare result on U1 and M2. Only M1 and U2 allow a correct stored-name prefix. A and P require eight replies, Q four. The four count columns partition the same 848 sets in each row. Q is the quotation alone. P is the speaker note. The second condition is the fact note A.",
        table(["First condition","Both pass","First only","A only","Neither"],sets()),
        "## Every transition on the two stored cases",
        "The columns show the match after adding the note. X includes responses with a correct X prefix. Bare S and Prefixed S are disjoint on both axes. Both pools the 848 decisions in each of M1 and U2.",
        table(["Cases","Note","Initially",*KINDS,"Total"],all_rows()),
        "Two programs agreed on all 1,632 line counts. Both sets of original margins were recovered. "
        "[First counts](changes.json) · [Second counts](changes-second.json) · [Verification](../../docs/check.md)"
    ])+"\n"


if __name__=="__main__":
    data,raw,*dest=map(Path,sys.argv[1:])
    if dest:
        require(len(dest)==1,"one destination")
        result=evaluate(data,raw)
        with dest[0].open("x", encoding="utf-8",newline="\n") as f:
            json.dump(result,f,indent=1)
            f.write("\n")
    else:
        sys.stdout.reconfigure(encoding="utf-8",newline="\n")
        print(render(current(data,raw)),end="")
