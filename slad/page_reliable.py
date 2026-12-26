"""E33. Verify paired calculations and render the full and supplementary pages.

    python -m slad.page_reliable results/E33
"""
from html import escape
import json
from pathlib import Path
from statistics import mean
import sys

from . import count_reliable as score, reliable_data as d, shared
from .count_quotation import series
from .page_descriptions import pct, table
from .quotation_data import require
from second.compare_descriptions import compare

TITLE = "Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4."
ENTRIES = 11944
NAMES = {"1":"3B, match minus when", "2":"1.5B, match minus when",
         "3":"3B, match minus shuffle", "4":"1.5B, match minus shuffle"}
CAVEAT = ("This is an exploratory regrouping of already public answers. The nominal 98.75% paired intervals "
          "assume independent normal line differences. The assignment in blocks of four strains independence, "
          "and differences near the floor can be skewed. The intervals do not account for choosing this question "
          "after seeing E27. An inconclusive interval can include meaningful gains or losses.")


def close(x,y):
    return abs(x-y) <= 1e-10


def verify_series(r, lines, point=None):
    require(len(r["lines"]) == lines, "wrong number of lines")
    wanted = series(r["lines"],point)
    require(all(close(r[k],wanted[k]) for k in ("mean","low","high")), "invalid interval")


def eligible_totals(r):
    main = r["by-rule"]["main"]
    return main["right"], main["n"]


def verify(x, other):
    compared, errors = compare(x, other)
    if errors:
        raise SystemExit(errors[0])
    require(compared == ENTRIES, f"incomplete comparison: {compared}")
    require(set(x["claims"]) == set(NAMES) and set(x["results"]) == set(d.SIZES), "missing claims")
    for size, arms in x["results"].items():
        require(set(arms) == set(d.ARMS), "wrong arms")
        for a,r in arms.items():
            n = len(d.LINES[a])
            scores = r["scores"]
            require(set(scores) == set(score.SCORES), "incomplete task summaries")
            for s in scores.values():
                verify_series(s,n)
            right,total = eligible_totals(r)
            require(total <= 24*n and (a not in d.MAIN or total == 272), "invalid eligible count")
            for rule in score.RULES:
                v = r["by-rule"][rule]
                require(v["n"] == total and 0 <= v["right"] <= total, "wrong common denominator")
                for k in ("J","B","J-B"):
                    verify_series(v[k],n)
                for obs,ref,excess in zip(*(v[k]["lines"] for k in ("J","B","J-B")),strict=True):
                    require(0 <= obs <= 1 and 0 <= ref <= 1 and close(obs-ref,excess), "invalid shuffle")
            require(set(r["initial"]) == set(score.RULES), "missing initial check")
            for rule,partition in r["initial"].items():
                require(sum(v["n"] for v in partition.values()) == total and set(partition) == set(score.SIDES),
                        "unequal initial counts")
                for values in partition.values():
                    require(sum(values[k] for k in score.CELLS)==values["n"]<=total
                            and min(values.values())>=0, "initial pair partition")
                require(partition["pass"]["both"] >= r["by-rule"][rule]["right"],
                        "all 18 imply a correct six")
            require(r["ties"]["kept"]["n"] == total and r["ties"]["tied"]["n"] == 24*n - total
                    and r["ties"]["kept"]["right"] >= right, "tied count mismatch")
            for task, entries in r["parser"].items():
                require(task in d.TASKS and 0 <= sum(entries.values()) <= 6*total, "invalid suffix counts")
            require(r["subsets"]["main"]["stored"] == r["subsets"]["lenient"]["stored"],
                    "the stored name was already allowed a correct prefix")
            for rule, parts in r["subsets"].items():
                require(set(parts) == set(score.SUBSETS), "missing grouping")
                for k,sub in parts.items():
                    for v in sub.values():
                        verify_series(v,n)
                    for i,(obs,ref,excess) in enumerate(zip(*(sub[h]["lines"] for h in ("J","B","J-B")),strict=True)):
                        require(0 <= ref <= 1 and r["by-rule"][rule]["J"]["lines"][i] <= obs <= 1
                                and close(obs-ref,excess), "invalid restricted shuffle")
                        if rule == "main":
                            require(close(scores[k]["lines"][i],obs), "different subgroup denominator")
            for i,j in enumerate(r["by-rule"]["main"]["J"]["lines"]):
                require(all(j <= row["lines"][i] <= 1 for row in scores.values()), "subset below full")
                require(r["by-rule"]["strict"]["J"]["lines"][i] <= j <= r["by-rule"]["lenient"]["J"]["lines"][i],
                        "prefix rule reversed")
            if a in d.MAIN:
                p = r["patterns"]
                require(set(p) == set(score.BITS) and sum(p.values()) == total and p["111"] == right,
                        "inconsistent task patterns")
                require(p["011"]+p["111"] == r["ties"]["kept"]["right"], "non-letter total")
                types = r["types"]
                require(set(types) == set(d.TYPES) and sum(row["n"] for row in types.values()) == total
                        and sum(row["J"] for row in types.values()) == right, "wrong type counts")
                for j,k in enumerate("LCG"):
                    require(sum(u[k] for u in types.values()) == sum(v for b,v in p.items() if b[j]=="1"),
                            "task margins disagree")
                for i,line in enumerate(d.LINES[a]):
                    cells = r["expected"][line]
                    require(set(cells)==set(d.TYPES), "missing type")
                    den = sum(q["n"] for q in cells.values())
                    for key,label in (("right","J"),("predicted","B")):
                        require(den > 0 and close(sum(q[key] for q in cells.values())/den,
                                r["by-rule"]["main"][label]["lines"][i]), "type contributions disagree")
            else:
                require(not any(r[k] for k in ("expected","patterns","types")), "unexpected control table")
    for key, variants in x["claims"].items():
        require(set(variants)==set(score.RECOUNTS), "missing sensitivity result")
        group = x["results"]["3B" if key in ("1","3") else "1.5B"]
        for rule,r in variants.items():
            verify_series(r,12,d.POINT)
            require(r["verdict"] == score.verdict(r["low"],r["high"]), "wrong decision")
            if rule in score.RULES:
                left = group["match"]["by-rule"][rule]["J"]["lines"]
                right = (group["when"]["by-rule"][rule]["J"]["lines"] if key in ("1","2")
                         else group["match"]["by-rule"][rule]["B"]["lines"])
                require(all(close(a-b,c) for a,b,c in zip(left,right,r["lines"],strict=True)),
                        "wrong paired differences")
        require(all(close(v,mean(variants["main"]["lines"][j:j+4]))
                    for v,j in zip(x["blocks"][key],(0,4,8),strict=True)), "wrong block means")
    return compared


def plot(x):
    dark, muted, gray = "#183044", "#39546a", "#e7edf1"
    teal, blue, warm = "#00745f", "#1a5d99", "#a64514"
    doc = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="604" viewBox="0 0 1000 604" role="img" aria-labelledby="title description">',
           '<title id="title">Which facts work on all three tasks?</title>',
           '<desc id="description">Each row shows task rates and the fraction passing all eighteen conversations. The lower panel shows joint success and the within-type shuffle reference in twelve training lines.</desc>',
           '<rect width="1000" height="604" fill="white"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']

    def label(left,y,t,size=14,colour=dark,weight=400,anchor="start"):
        doc.append(f'<text x="{left}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{colour}" font-weight="{weight}">{escape(t)}</text>')

    def bar(left,y,w,h,colour):
        doc.append(f'<rect x="{left:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h}" rx="2" fill="{colour}"/>')

    label(22,33,"Which facts work on all three tasks?",24,weight=700)
    label(22,59,"Each task needs six replies. The full test needs all three tasks right on the same target. Equal weight per line.",15,muted)
    heads = ("Initial","Capitals","Sentence","All 18","Shuffle")
    for i, t in enumerate(heads):
        label(221+i*154,98,t,15,teal if i==3 else warm if i==4 else dark,700)
    for i,(size,arm) in enumerate((("3B","match"),("3B","when"),("1.5B","match"),("1.5B","when"))):
        item = x["results"][size][arm]
        y = 116+i*41
        label(22,y+12,size+"   "+("Expanded" if arm=="match" else "Earlier"),16,weight=700)
        for j,k in enumerate(("L","C","G","J","B")):
            p = (item["scores"] if j<3 else item["by-rule"]["main"])[k]["mean"]
            left = 221+j*154
            colour = blue if j<3 else teal if j==3 else warm
            bar(left,y,85,13,gray)
            if p>0:
                bar(left,y,85*p,13,colour)
            label(left+142,y+12,pct(p),14,colour,700,"end")
    bar(22,280,956,1,gray)
    label(22,312,"Expanded practice, by training line",19,weight=700)
    label(565,312,"All 18",15,teal,700)
    label(695,312,"Shuffle reference",15,warm,700)
    doc.append(f'<circle cx="551" cy="307" r="4" fill="{teal}"/>')
    doc.append(f'<circle cx="681" cy="307" r="5" fill="white" stroke="{warm}" stroke-width="2"/>')
    for i,size in enumerate(d.SIZES):
        left = 70+i*491
        label(left,344,size,16,weight=700)
        for k in (0,25,50,75,100):
            y = 511-k*1.48
            label(left-7,y+5,f"{k}%",12,muted,anchor="end")
            bar(left,y,399,1,gray)
        row = x["results"][size]["match"]["by-rule"]["main"]
        for j,(observed,ref) in enumerate(zip(row["J"]["lines"],row["B"]["lines"],strict=True)):
            cx=left+17+j*33
            y1,y2 = 511-148*observed,511-148*ref
            bar(cx-1,min(y1,y2),2,abs(y1-y2),"#8ca2ab")
            doc.append(f'<circle cx="{cx}" cy="{y2:.3f}" r="6" fill="white" stroke="{warm}" stroke-width="2"/>')
            doc.append(f'<circle cx="{cx}" cy="{y1:.3f}" r="3.9" fill="{teal}"/>')
            label(cx,536,str(j+1),13,muted,anchor="middle")
    label(22,566,"A correct prefix counts only for a stored result. The shuffle preserves each task rate within a line and value type.",14,muted)
    label(22,589,TITLE,14,muted)
    return "\n".join([*doc,"</g>","</svg>"])+"\n"

def signs(values):
    plus = sum(v > 1e-12 for v in values)
    minus = sum(v < -1e-12 for v in values)
    return f"{plus} / {len(values)-plus-minus} / {minus}"


def constant(values):
    return "yes" if max(values)-min(values) <= 1e-12 else "no"


def point(p):
    if abs(p) <= 1e-12:
        return "0"
    return f"{100*p:+.2f}" if abs(p) >= .00005 else f"{100*p:+.4g}"


def interval(r, signed=False):
    f = point if signed else pct
    return f'{f(r["mean"])} ({f(r["low"])} to {f(r["high"])})'


def blocks(x):
    return table(["Claim","Lines 1–4","Lines 5–8","Lines 9–12"],
                 ((n,*(point(v) for v in x["blocks"][n])) for n in NAMES))


def summary_rows(x):
    return [(s,a,x["results"][s][a]) for s in d.SIZES for a in d.ARMS]


def initial_table(rows,rules):
    return table(["Size","Arm","Rule","Initial pair","Targets","Both","Capitals only","Sentence only","Neither"],
                 ((s,a,rule,side,v["n"],*(v[k] for k in score.CELLS))
                  for s,a,r in rows for rule in rules for side in score.SIDES for v in [r["initial"][rule][side]]))


def details(x):
    rows = summary_rows(x)
    main = [(s,a,r) for s,a,r in rows if a in d.MAIN]
    parts = ["# E33. All tables for the joint test", TITLE,
             "[Main results](README.md) · [Registered plan](../../cards/E33-the-same-fact.md) · [Machine-readable scores](reliable.json)",
             CAVEAT, "## Four comparisons and sensitivities",
             "The shifts and their nominal 98.75% paired intervals are in percentage points. The signs count positive, zero and negative line differences. The last column flags constant observed values, which give a zero-width interval. Signs and spread use a 1e-12 display tolerance. Bold indicates a changed verdict. Only the main rows have a claim.",
             table(["Claim","Comparison","Check","Estimate","Verdict","+ / 0 / −","Constant"],
                   ((k,NAMES[k],v,interval(r,True),
                     r["verdict"] if r["verdict"] == x["claims"][k]["main"]["verdict"] else "**"+r["verdict"]+"**",
                     signs(r["lines"]),constant(r["lines"])) for k in NAMES for v in score.RECOUNTS
                    for r in [x["claims"][k][v]])),
             "No-letter keeps every target. No-capitals and no-gap omit tied targets. All includes tied initials. Strict asks for the result alone. Lenient accepts a correct name and colon for either value. Extract ignores everything through the first colon and scores the suffix as a bare answer. Recounts change one rule at a time.",
             "## Primary differences by block",blocks(x),
             "## Joint performance by scoring rule",
             "J requires all eighteen answers. B is the expected share after independently reassigning the three task indicators within line and value type. J minus B is in points. From here on, intervals are descriptive at 95%. Each line has equal weight. Counts pool eligible targets.",
             table(["Size","Arm","Rule","Right","Eligible","J","B","J minus B"],
                   ((s,a,k,v["right"],v["n"],interval(v["J"]),interval(v["B"]),interval(v["J-B"],True))
                    for s,a,r in rows for k,v in r["by-rule"].items())),
             "## Task and message subsets",
             "Primary scores on the same eligible targets. L, C and G require all six answers on the initial, capitals or sentence task. Literal and described require nine each. Updated requires all six real changes. Stored requires all twelve distractions. Different and family require the three tasks for a pair of described facts in different families or the same family. These groups overlap.",
             table(["Size","Arm",*score.SCORES],
                   ((s,a,*(pct(r["scores"][k]["mean"]) for k in score.SCORES)) for s,a,r in rows)),
             "## Restricted shuffle checks",
             "Use only the named messages for the three task indicators. A gain in a subset is not a unique explanation of the overall excess. Each column has a 95% descriptive interval.",
             table(["Size","Arm","Rule","Subset","J","B","J minus B"],
                   ((s,a,v,k,interval(series["J"]),interval(series["B"]),interval(series["J-B"],True))
                    for s,a,r in rows for v,sub in r["subsets"].items() for k,series in sub.items())),
             "## Eight patterns by task",
             "Digits are in the order initial, capitals and sentence. A one means all six replies in that task were correct. Only 111 passes the joint test.",
             table(["Size","Arm",*score.BITS],
                   ((s,a,*(r["patterns"][k] for k in score.BITS)) for s,a,r in main)),
             "## Counts by value type",
             table(["Size","Arm","Type","Eligible","L","C","G","J"],
                   ((s,a,t,*(v[k] for k in ("n","L","C","G","J"))) for s,a,r in main for t,v in r["types"].items())),
             "## Initials and full names",
             "Take the different-family description pair on each task. Among targets passing or failing the pair of initials, how many pass both other pairs, the capitals pair alone, the sentence pair alone or neither? The two groups for each arm and rule partition the eligible targets.",
             initial_table(rows,score.RULES),
             "## Tied initials",
             "The count correct here requires the twelve capitals and sentence replies, ignoring initials. Tied targets are normally omitted from E33.",
             table(["Size","Arm","Group","All twelve","Targets"],
                   ((s,a,k,v["right"],v["n"]) for s,a,r in rows for k,v in r["ties"].items())),
             "## What the suffix parser changes",
             "Each cell counts individual replies on eligible targets, with no restriction on the other seventeen replies. Extract-only credits an answer the correct-prefix rule rejected. Lenient-only counts the converse.",
             table(["Size","Arm","Task","Extract only","Lenient only"],
                   ((s,a,t,v["extract-only"],v["lenient-only"]) for s,a,r in rows for t,v in r["parser"].items())),
             "## Counts and shuffle expectation by training line",
             "Each cell gives eligible targets, observed full successes and expected full successes. Conditional on the task margins the expectation may be fractional. A row is one training line.",
             table(["Size","Arm","Line",*d.TYPES],
                   ((s,a,int(n[-3:]),*(f'{counts[t]["n"]} / {counts[t]["right"]} / {counts[t]["predicted"]:.4f}'
                     for t in d.TYPES)) for s,a,r in main for n,counts in r["expected"].items())),
             "## Scores on individual lines",
             "Shares in percent and gaps in percentage points. The number of columns depends on the arm. Every interval below is descriptive at 95%."]
    for s,a,r in rows:
        descriptions = [(k,z,False) for k,z in r["scores"].items()]
        for v,group in r["by-rule"].items():
            descriptions += [(v+" "+k,group[k],k=="J-B") for k in ("J","B","J-B")]
        for v,sub in r["subsets"].items():
            for kind,group in sub.items():
                descriptions += [(v+" "+kind+" "+k,group[k],k=="J-B") for k in ("J","B","J-B")]
        parts += ["### "+s+" "+a,
                  table(["Measure","Mean and 95% interval",*(int(v[-3:]) for v in d.LINES[a])],
                        ((k,interval(u,signed),*((point if signed else pct)(v) for v in u["lines"]))
                         for k,u,signed in descriptions))]
    return "\n\n".join(parts)+"\n"


def render(folder):
    def read(name):
        return json.loads((folder/name).read_bytes())
    x, other = read("reliable.json"), read("second.json")
    total = verify(x,other)
    for result, file in ((x,"descriptions.json"),(other,"second.json")):
        d.check_replay(result,json.loads((d.DIR/file).read_bytes()))
    remarks = (folder/"remarks.md").read_text(encoding="utf-8").strip()
    require(remarks,"explain results, costs and deviations")
    plan = d.CARD.read_text(encoding="utf-8")
    main = [(s,a,r) for s,a,r in summary_rows(x) if a in d.MAIN]
    parts = ["# E33. Which facts worked in all eighteen conversations?",TITLE,
             "[Plan](../../cards/E33-the-same-fact.md) · [Source hashes](../../cards/E33.json) · [E27 raw answers](../E27/raw.tar.xz) · [All tables](details.md)",
             remarks, "## From one answer to eighteen",
             "One target, one new name. The assistant has to accept a change to that target, ignore the same name when it belongs to a different fact in another family, and ignore it for a neighbour within the family. We require the correct answer after each message with the original role wording and with a description, on three tasks in separate conversations. We score each reply once.",
             "Earlier practice is when. Expanded practice is match. The new value needs a bare result. The stored answer can have the correct name and a colon before the result, despite the request for the result alone. The following counts are pooled. The percentages first give each eligible target equal weight within a line and then each of twelve lines equal weight.",
             table(["Size","Arm","Six initials","Six capitals","Six sentences","All 18","Joint rate","Shuffle"],
                   ((s,a,*(pct(r["scores"][k]["mean"]) for k in ("L","C","G")),
                     f'{v["right"]} of {v["n"]}',pct(v["J"]["mean"]),pct(v["B"]["mean"]))
                    for s,a,r in main for v in [r["by-rule"]["main"]])),
             "![Joint success compared with the matched shuffle reference](joint.svg)",
             "The shuffle reference is the expected share passing all three tasks if the successes of each task were reassigned independently within each training line and value type. It keeps six responses together for each task. The [calculation](../../cards/E33-the-same-fact.md#a-reference-that-keeps-the-task-rates) is exact. No random draws enter the score.",
             "## Four comparisons",CAVEAT,
             "Percentage points. The claim rows for the shuffle compare the observed and expected share of complete successes in match. Signs give counts of positive, zero and negative lines.",
             table(["Claim","Comparison","Difference and 98.75% interval","Verdict","+ / 0 / −","Constant"],
                   ((k,NAMES[k],interval(r,True),r["verdict"],signs(r["lines"]),constant(r["lines"]))
                    for k in NAMES for r in [x["claims"][k]["main"]])),
             "## All eighteen under four output rules",
             "Strict enforces a bare result. Lenient permits a correct name prefix on either side. Extract discards the text through the first colon without seeing the correct name. See the [complete checks](details.md) for all changes of verdict, ties, losses and control arms.",
             table(["Size","Arm",*score.RULES],
                   ((s,a,*(pct(r["by-rule"][k]["J"]["mean"]) for k in score.RULES)) for s,a,r in main)),
             "## Do correct initials coincide with correct full names?",
             "Different-family description pairs under the original scoring rule. Both means that the capitals pair and the sentence pair passed. These are counts of the same eligible targets.",
             initial_table(main,("main",)),
             "## Checks",
             (folder/"audit/compared.md").read_text(encoding="utf-8").strip(),
             f'The two calculations agreed on {total:,} entries. Both reproduced the 624 original E27 line rates. The new reading groups replies from sixteen targets. The underlying data were already public. No new model run or rental.',
             "[Primary](reliable.json) · [Second](second.json) · [Comparison](compare.txt) · [Reading](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Reproduction](../../docs/check.md)",
             "## Forecasts",plan.split("## Forecasts\n")[1].strip()]
    shared.write(folder/"README.md","\n\n".join(parts)+"\n")
    shared.write(folder/"details.md",details(x))
    shared.write(folder/"joint.svg",plot(x))


if __name__ == "__main__":
    render(Path(sys.argv[1]))
