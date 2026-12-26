"""Descriptive E34 follow-up. Count the cases that cannot be repaired by selecting these replies.

    python -m slad.vote_failures DATA RAW OUTPUT.json
    python -m second.vote_failures DATA RAW SECOND.json
    python -m slad.vote_failures DATA RAW

No new model calls, causal claims or interval comparisons. The upper bounds use the key.
"""
from collections import Counter
import json
from pathlib import Path
import re
import sys

from second.compare_descriptions import compare
from second.descriptions import plain
from . import shared, sizes, vote_data as d
from .page_votes import TITLE
from .judge import words
from .page_descriptions import table
from .quotation_data import require


DEST = sizes.ROOT/"results/E34"
TRAINING = {"related":"train-guard-related.jsonl", "unrelated":"train-guard-unrelated.jsonl",
            "gaps":"train-gaps.jsonl"}
CATEGORIES = ("message","C same","D same","C other","D other","else")
STATES = ("same error", "varied errors", "separate only", "one prompt")


def tokens(text):
    v = tuple(words(text))
    require(v == tuple(re.findall("[a-z0-9]+",plain(text).lower())), "normalisation differs")
    return v


def ceiling(right, unanimous):
    """The six rows have four columns, one per prompt in the same order."""
    require(len(right) == len(unanimous) == 6 and all(len(row)==4 for row in right), "arrangement")
    require(all(not same or len(set(row)) == 1 for row,same in zip(right,unanimous,strict=True)),
            "inconsistent agreement")
    if any(same and not any(row) for row,same in zip(right,unanimous,strict=True)):
        return "same error"
    if not all(map(any,right)):
        return "varied errors"
    if not any(map(all,zip(*right,strict=True))):
        return "separate only"
    return "one prompt"


def learned(data,arm,line,facts):
    """Check that the 48 stored strings are exact supervised answers on the given line."""
    names = {tokens(group[g]["old"]):(family,g) for family,group in facts.items() for g in "CD"}
    require(len(names)==48,"ambiguous old name")
    targets = Counter((r["slot"],tokens(r["answer"])) for r in shared.read(data/line/TRAINING[arm]))
    for name,(family,g) in names.items():
        slot = facts[family][g]["slot"]
        require(targets[slot,name] > 0,"stored name never supervised")
    return names


def classify(value, mentioned, family, names):
    if value == mentioned:
        return "message"
    if value not in names:
        return "else"
    known, group = names[value]
    return group + (" same" if family == known else " other")


def line_counts(data,raw,arm,n):
    facts = d.families(data,n)
    names = learned(data,arm,n,facts) if arm in TRAINING else {}
    rows = d.responses(raw,arm,n)
    idk = tokens(d.IDK)
    cells,errors,choices = Counter(), Counter(), Counter()
    for family,group in facts.items():
        for place in d.PLACES:
            correct, shared_text = [],[]
            named = {}
            for event in d.EVENTS:
                g,test = event.split("-")
                f = group[g]
                target = tokens(f["new"]) if test == "corr" else idk if g == "A" else tokens(f["old"])
                answers = [tokens(rows[f"{test}/{p}/{f['slot']}/{place}"]["text"]) for p in d.PROMPTS]
                hits = [answer==target for answer in answers]
                identical = len(set(answers))==1
                correct.append(hits)
                shared_text.append(identical)
                for k, condition in (("none",not any(hits)),("same",identical and not any(hits)),
                                     ("unanimous",identical),("correct",all(hits))):
                    errors[event,k] += condition
                if arm in TRAINING and g=="A" and test!="corr" and identical and not any(hits):
                    x = tokens(f["new"])
                    require(x not in names, "message itself matches a supervised old name")
                    key = classify(answers[0],x,family,names)
                    choices[event,key] += 1
                    named[test] = answers[0]
            cells[ceiling(correct,shared_text)] += 1
            if len(named)==2:
                choices["two errors"] += 1
                if named["helper"] == named["friend"]:
                    choices["same answer"] += 1
                    choices["same old"] += named["friend"] in names
    require(sum(cells.values())==48,"not 48 matched cases on line")
    return cells,errors,choices


def fact_record(arm, row, events, links):
    return {"cases":[row[k] for k in STATES],
            "events":{e:[events[e,k] for k in ("none","same","unanimous","correct")] for e in d.EVENTS},
            "names":{e:[links[e,k] for k in CATEGORIES] for e in ("A-helper","A-friend")}
                     if arm in TRAINING else {},
            "joint":[links[k] for k in ("two errors","same answer","same old")] if arm in TRAINING else []}


def evaluate(data,raw):
    d.checked(data,raw)
    return {a:{n:fact_record(a,*line_counts(data,raw,a,n)) for n in d.LINES[a]} for a in d.ARMS}


def render(data,raw):
    d.checked(data,raw)
    records = {a:{} for a in d.ARMS}
    first, second = [json.loads((DEST/file).read_bytes()) for file in ("votes.json","second.json")]
    count, errors = compare(first,second)
    require(not errors and count==8731,"original comparison changed")
    old = json.loads((d.DIR/"abstention.json").read_bytes())
    summary,lines,events,training,same = [],[],[],[],[]
    for a in d.ARMS:
        cells,counts,lookup = Counter(),Counter(),Counter()
        for i,n in enumerate(d.LINES[a]):
            row, ev, links = line_counts(data,raw,a,n)
            cells.update(row)
            counts.update(ev)
            lookup.update(links)
            lines.append([a,int(n[-3:]),*(row[k] for k in STATES)])
            records[a][n] = fact_record(a,row,ev,links)
            source_all = old["arms"][a]["all-four"]["lines"][i]
            require(source_all <= row["one prompt"]/48 + 1e-10,"impossible all-prompt count")
            for ref in (first,second):
                source = ref["arms"][a]
                max_vote = (row["one prompt"] + row["separate only"])/48
                require(source["scores"]["vote"]["Joint"]["lines"][i] <= max_vote+1e-10,
                        "vote above selection ceiling")
                require(all(source["scores"][p]["Joint"]["lines"][i] <= row["one prompt"]/48+1e-10
                            for p in (*d.PROMPTS,"single")), "single prompt above selection ceiling")
        total = sum(cells.values())
        available = cells["one prompt"] + cells["separate only"]
        summary.append([a,total,*(cells[k] for k in STATES),f"{available}/{total} ({available/total:.1%})"])
        for event in d.EVENTS:
            for ref in (first,second):
                p = ref["arms"][a]["patterns"][event]
                require(sum(v[0] for v in p.values()) == counts[event,"none"]
                        and p["4"][0] == counts[event,"same"] and p["4"][4] == counts[event,"correct"]
                        and sum(p["4"]) == counts[event,"unanimous"],"agreement counts differ")
            events.append([a,event,total,counts[event,"none"],counts[event,"same"],
                           counts[event,"none"]-counts[event,"same"]])
        if a in TRAINING:
            for event in ("A-helper","A-friend"):
                row = [lookup[event,k] for k in CATEGORIES]
                require(sum(row)==counts[event,"same"] and row[0]==first["arms"][a]["errors"][event]["new"],
                        "missing attribution")
                training.append([a,event,sum(row),*row])
            same.append([a,lookup["two errors"],lookup["same answer"],lookup["same old"]])
    for file in ("failures.json","failures-second.json"):
        total, diffs = compare(records,json.loads((DEST/file).read_bytes()))
        require(total==1716 and not diffs, f"supplementary check failed in {file}")
    return "\n\n".join([
        "# E34. What if a selector knew which reply was correct?", TITLE,
        "[Main results](README.md) · [Code](../../slad/vote_failures.py) · [Independent check](../../second/vote_failures.py) · [Source archive](../E29/raw.tar.xz)",
        "This is a post-decision count using the answer key. Neither selector is an implementable policy without that knowledge. The count is restricted to the four existing prompts. We do not change any reply, generate another answer or add a claim.",
        "## Four disjoint outcomes for the six questions",
        "Classify each family and message location in the following order. Same error means at least one decision has four copies of the same wrong word sequence. Varied errors means no such decision, but at least one question still lacks any correct answer. Separate only means every question has a correct reply but no single prompt answers all six correctly. One prompt means at least one prompt works for all six.",
        "The most a selector could obtain by picking a different response for each question is the sum of the last two categories. A selector required to use one prompt for the whole case can reach only the last category. These upper bounds do not apply to a new prompt or training.",
        table(["Arm","Cases",*STATES,"Any reply per question"],summary),
        table(["Arm","Line",*STATES],lines),
        "## Individual questions",
        "For each decision with four wrong replies, distinguish identical from different word sequences. Several missed decisions may belong to one case.",
        table(["Arm","Question","Cases","No correct reply","All identical","Disagreement"],events),
        "## What were the unanimous errors on unmentioned facts?",
        "Only the three twelve-line training arms. The response needed on both distractions was the exact abstention. Each entry counts four identical wrong responses as one decision. Message means an exact match to the name in the news. C and D mean an exact match to a different fact's old name on that training line, checked against actual supervised targets. Same and other denote the family of the matched fact relative to the question. Else includes any remaining sequence, including longer replies.",
        table(["Arm","Question","Unanimous errors",*CATEGORIES],training),
        "For the same unmentioned fact, location and training line, count when both distractions had a unanimous error, when those two wrong sequences were identical, and when that sequence matched a supervised C or D name. The last two columns are nested subsets.",
        table(["Arm","Both unanimous errors","Same wrong words","Same C or D name"],same),
        "Matching a string is no proof of its source or of an internal memory process. The two registered evaluations verify the individual-question agreement and zero-correct counts, the message matches and bounds on the published scores. The four-way case partition, matches to C or D and overlap across distractions are new. Two post-decision programs separately checked all 1,716 line-level counts. [First](failures.json) · [Second](failures-second.json)"
    ])+"\n"


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8",newline="\n")
    data,raw,*dest = map(Path,sys.argv[1:])
    if dest:
        require(len(dest)==1 and not dest[0].exists(), "choose fresh output")
        values = evaluate(data,raw)
        with dest[0].open("x",encoding="utf-8",newline="\n") as f:
            f.write(json.dumps(values,indent=1,allow_nan=False)+"\n")
    else:
        print(render(data,raw),end="")
