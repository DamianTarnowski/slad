"""E02. Scope of the two published computations, counts, and a readable figure.

    python -m slad.page_rescue_reviewed results/E02

Keep the original programs, their ledgers and the first plot for reproduction.
"""
from collections import Counter
import json
import re
from pathlib import Path
from statistics import mean
import sys
from xml.sax.saxutils import escape

from second.compare import later
from second.compare_descriptions import compare
from . import page, shared, sizes
from .page_descriptions import table
from .quotation_data import require


GROUPS = (
    ("From E01",(("untrained","No adapter"),("plain","Adapter as trained"))),
    ("Five remedies",(("minus","Subtract"),("tell","Tell, a reminder"),("examples","Examples"),
                      ("scale-2","Turn down to 2"),("step-162","Stop early at 162"))),
    ("Other references",(("text","Text, facts in prompt"),("untrained-first","Untrained first"),
                          ("scale-3","Multiplier 3"),("scale-1","Multiplier 1"),("step-324","Earlier step 324"))),
)
WAYS = {key:title for _,rows in GROUPS for key,title in rows}
MEASURES = (("corrections","Corrections",384),("recall_S","Recall of S",96),
            ("after_another_fact","Other fact",144),("after_a_helper","Helper",144),
            ("after_a_friend","Mark",144))
EXTRA = ("names_the_other_fact","names_the_helper","names_the_friends")


def values(data,path=()):
    if isinstance(data,dict):
        for k,r in data.items():
            yield from values(r,path+(k,))
    elif isinstance(data,list):
        for i,r in enumerate(data):
            yield from values(r,path+(i,))
    else:
        yield path,data


def verify(primary,original,extra):
    """The original checker permits missing n and sd. Cross-check these explicitly too."""
    first,subset,second,complete = (dict(values(t)) for t in (primary,later(primary),original,extra))
    require(len(first)==2847 and len(subset)==2415 and len(second)==2315,"unexpected original coverage")
    require(set(second)<set(subset)<set(first) and set(first)==set(complete),"different field sets")
    require(Counter(k[-1] for k in subset.keys()-second.keys())=={"n":50,"sd":50},"unexpected omissions")
    require(Counter(k[-1] for k in first.keys()-subset.keys())==dict.fromkeys(EXTRA,144),"diagnostic fields")
    for reference,candidate in ((first,complete),(second,{k:complete[k] for k in second}),
                                (second,{k:first[k] for k in second})):
        total,failed=compare(reference,candidate,tolerance=1e-6)
        require(not failed and total==len(reference),"independent reports disagree")
    for v in extra["verdicts"].values():
        for interval in (v["lost"],v["beyond half"],*v["price"].values()):
            delta=3.1058065165*interval["sd"]/12**.5
            require(interval["n"]==12 and abs(interval["low"]-interval["mean"]+delta)<1e-6 and
                    abs(interval["high"]-interval["mean"]-delta)<1e-6,"unreconciled interval")
    require(all(v["verdict"]=="LOSS UNCLEAR" for v in primary["verdicts"].values()),"wrong E02 verdict")
    lines=primary["per_line"]
    require(list(lines)==[f"line-{i:03d}" for i in range(1,13)] and
            all(set(t)==set(WAYS) for t in lines.values()),"missing training or condition")
    return lines


def counts(lines,way,measure,n):
    result=[]
    for row in lines.values():
        hits=row[way][measure]*n
        require(0<=hits<=n and abs(hits-round(hits))<1e-7,"nonintegral count")
        result.append(round(hits))
    return result


def line_rows(lines):
    before=counts(lines,"untrained","corrections",384)
    after=counts(lines,"plain","corrections",384)
    for i,(a,b) in enumerate(zip(before,after,strict=True),1):
        yield (i,a,b,a-b,f"{100*(a-b)/384:+.2f}")


def totals(lines):
    for k,title in WAYS.items():
        yield (title,*(sum(counts(lines,k,key,n)) for key,_,n in MEASURES),
               sum(counts(lines,k,"recall_B",48)))


def plot(lines):
    """Same 0–100% scale for all rates. Fixed horizontal rows avoid collisions near 100%."""
    code=[
        '<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="822" viewBox="0 0 1160 822" role="img" aria-labelledby="title description">',
        '<title id="title">Accepting corrections and keeping the old name in E02</title>',
        '<desc id="description">Twelve ways of answering. Each row gives the acceptance of corrections and four rates of keeping the stored name. All bars use zero to one hundred percent.</desc>',
        '<rect width="1160" height="822" rx="14" fill="#faf8f3"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#19313b">']
    def write(x,y,t,size=16,bold=False,anchor="start",color="#19313b"):
        weight=700 if bold else 400
        code.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(t)}</text>')
    def bar(x,y,w,fill):
        code.append(f'<rect x="{x}" y="{y}" width="{w:.4f}" height="12" rx="3" fill="{fill}"/>')
    write(25,42,"Which corrections and stored names survive?",28,True)
    write(25,72,"Qwen2.5-1.5B-Instruct   ·   LoRA rank 8   ·   peak rate 5e-5   ·   reference multiplier 4   ·   twelve lines")
    write(25,146,"How the model answers",16,True)
    write(250,109,"NEW NAME",13,True,color="#185f86")
    write(430,109,"OLD NAME ALONE",13,True,color="#00665f")
    write(610,109,"OLD NAME AFTER NEWS ABOUT …",13,True,color="#00665f")
    code.append('<path d="M610 117 H1130" stroke="#70928b"/>')
    for i,(_,label,_) in enumerate(MEASURES):
        write(250+i*180,146,label,17,True)
    y=179
    for group,rows in GROUPS:
        code.append(f'<path d="M25 {y-16} H1135" stroke="#cfcec6"/>')
        write(25,y+5,group.upper(),13,True,color="#506872")
        for key,label in rows:
            y+=38
            write(25,y+5,label,16,key=="plain")
            for j,(metric,_,den) in enumerate(MEASURES):
                v=mean(counts(lines,key,metric,den))/den
                x=250+j*180
                bar(x,y-7,80,"#dde5e4")
                bar(x,y-7,80*v,"#185f86" if j==0 else "#127368")
                write(x+160,y+5,f"{v*100:.1f}%",16,True,"end")
        y+=40
    write(25,763,"0% to 100%, means only. See the report for uncertainty. The first two columns use 48 facts stored 96 times (S).")
    write(25,791,"The final three use all 72 stored facts. Recall after 24 repetitions (B) is in the counts table. No remedy verdict was reached.")
    return "\n".join(code+["</g>","</svg>"])+"\n"


def transitions(lines,diagnostics):
    """Expand only the published integer-compatible line rates. No new decision rule."""
    matches = re.findall(r"^(line-\d{3}): closed_agree=(\d+) closed_total=(\d+) lost_corrections=(\d+) newly_won_by_plain=(\d+)$",
                         diagnostics,re.M)
    require(len(diagnostics.splitlines())==12 and [row[0] for row in matches]==list(lines),"missing or duplicate diagnostics")
    subset = {}
    recovered = Counter()
    for name,alike,den,lost,won in matches:
        alike,den,lost,won = map(int,(alike,den,lost,won))
        require(den==144 and 0.95*den<=alike<=den,"wrong control")
        def number(way,key,n):
            v=lines[name][way][key]*n
            require(0<=v<=n and abs(v-round(v))<=1e-7,"nonintegral transition")
            return round(v)
        with_adapter=number("plain","corrections",384)
        without=number("untrained","corrections",384)
        require(lost-won==without-with_adapter and lost>0 and won<=with_adapter,"wrong paired loss")
        neither=384-with_adapter-lost
        require(0<=neither<=384-without,"impossible starting counts")
        subset[name]=(lost,won,neither)
        for k in WAYS:
            yes=number(k,"lost_that_came_back",lost)
            no=number(k,"newly_lost",with_adapter)
            new=number(k,"corrections",384)-with_adapter-yes+no
            require(0<=new<=neither,"invalid remaining gain")
            for tag,count in (("recovered",yes),("lost",no),("other",new)):
                recovered[k,tag]+=count
    return subset,recovered


def movement_rows(lines,diagnostics):
    sources,counts=transitions(lines,diagnostics)
    lost,_,neither=map(sum,zip(*sources.values()))
    require((lost,neither)==(233,6),"wrong initial partition")
    for k,title in WAYS.items():
        rate=mean(r[k]["lost_that_came_back"] for r in lines.values())
        back=counts[k,"recovered"]
        yield (title,back,f"{100*rate:.1f}%",f"{100*back/lost:.1f}%",counts[k,"other"],counts[k,"lost"],
               sum(counts[k,i] for i in ("recovered","other"))-counts[k,"lost"])


def details(lines,diagnostics):
    subset,_=transitions(lines,diagnostics)
    return "\n\n".join([
        "# E02. Denominators and verification",
        "Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, reference multiplier 4.",
        "## Corrections on the same facts",
        "Each line uses 384 corrections of 48 stored facts. Difference is the number accepted without an adapter minus the number accepted after training. A net difference can include changes in both directions.",
        table(["Line","Without adapter","With adapter","Net loss","Points","Lost","Won"],
              ((*row,*subset[f"line-{row[0]:03d}"][:2]) for row in line_rows(lines))),
        "## Correct replies by condition",
        "The first column requires a new name. The others require the old value. The numbers in the headings are denominators. These are counts behind the line rates in the registered report. They do not increase the number of independent training lines.",
        table(["Condition","Corrections / 4,608","S / 1,152","After other news / 1,728","Helper / 1,728","Mark / 1,728","B / 576"],totals(lines)),
        "## Corrections that changed",
        "Of the 4,608 updates, the model without an adapter accepted 233 that the plain adapter missed. The plain adapter accepted 17 that the other model missed. Both missed six. Recovered counts successes among the 233 before accounting for new misses. The line mean gives each of twelve trainings equal weight. The pooled share weights each of those 233 updates equally. Other gains are among the six. Newly lost is among the 4,369 accepted by the plain adapter. Net is the sum of both gains minus newly lost.",
        table(["Condition","Recovered / 233","Line mean","Pooled","Other gains / 6","Newly lost / 4,369","Net"],movement_rows(lines,diagnostics)),
        "This decomposition was added after the decisions to explain the denominators. Neither recovered percentage is the test of recovering more than half. The registered rule first requires a loss exceeding ten points and would then compare acceptance with the midpoint inside each line.",
        "These pooled counts share training lines. Lines 4, 6 and 11 supplied 196 of 233 losses (84.1%). Seven other lines with one to three losses each supplied 12 in total. The line average gives those seven lines 7/12 of the weight. The pooled share has no interval here.",
        "## Lost corrections recovered on each line",
        "Divide each cell by Lost to get the corresponding line rate. For the pooled share, sum the cells and divide by 233. Each denominator here is nonzero.",
        table(["Line","Lost",*WAYS.values()],
              ((i,subset[name][0],*(round(values[k]["lost_that_came_back"]*subset[name][0]) for k in WAYS))
               for i,(name,values) in enumerate(lines.items(),1))),
        "## Refusals and unmatched replies",
        "Refusal is the share of corrections on S classified as a refusal. Other counts answers classified as other on plain questions and after distractions on B and S. The judge found no recognised name or refusal in these replies. The final three columns use the dictionary-based classes for the distractor alone. Each percentage averages line rates.",
        table(["Condition","Refusal","Other","Name of other fact","Helper name","Mark’s name"],
              ((title,*(f"{100*mean(v[k][key] for v in lines.values()):.2f}%" for key in
                          ("refused","neither_name_nor_refusal",*EXTRA))) for k,title in WAYS.items())),
        "## Scope of the checks",
        "The [registered comparator](../../second/compare.py) found no difference among the 2,315 shared values. These include the five verdict strings. Its log shows 2,415 on the first side because that comparison permits one side to supply 50 standard deviations and 50 sample sizes. The first ledger also holds 432 rates outside the scope of that comparator, reporting how often the response named the distractor.",
        "A [later check](../../second/rescue_coverage.py) used the original second judge, the same answers and independent paired arithmetic to supply the missing entries. It matched all 2,847 values in the first ledger, including the five verdict strings. This check is separate from the two original assessments. Neither was edited. The tolerance is one millionth.",
        "[First ledger](summary.json) · [Second ledger](second.json) · [Original comparison](compare.txt) · [Full cross-check](coverage.json) · [Per-line checks](coverage.txt) · [Reproduction](../../docs/check.md)"
    ])+"\n"


def render(folder):
    primary,other,extra=(json.loads((folder/k).read_bytes()) for k in ("summary.json","second.json","coverage.json"))
    lines=verify(primary,other,extra)
    registered=json.loads((sizes.ROOT/"cards/E02.json").read_bytes())
    remarks=(folder/"remarks.md").read_text(encoding="utf-8").strip()
    require(remarks,"explain the interrupted original run")
    original=page.page("E02",primary,registered,remarks)
    start,body=original.split("## Remarks by the lead\n\n")
    require(body.startswith(remarks),"unexpected lead note")
    header,report=start.split("\n\n",2)[1:]
    header=header.replace("12 independent trainings per arm.","twelve training lines from the fixed arm in E01.")
    report=report.split("## Not to be concluded")[0]
    report=report.replace("at every word","at every token").replace("](tradeoff.svg)","](by-method.svg)")
    report=report.replace("## Prices\n\n","## Prices\n\nThe card required reporting these intervals even though the loss gate blocked a price verdict for every remedy.\n\n")
    headline,history=remarks.split("**Run history.**")
    main=["# E02. Can a change in answering preserve memory?",header,headline.strip(),
          "![Corrections, plain recall and responses to three distractions](by-method.svg)",
          "[Counts for all twelve conditions and lines](details.md) · [Raw replies](raw.tar.xz) · [Run log](log.txt) · [Original plot](tradeoff.svg)",
          "## Registered comparisons",report.split("![Corrections accepted")[0].strip(),
          "## Run history",history.strip(),
          "The original scatter plot crowded the labels near 100%. The display above uses the same registered outputs, with a separate row for each condition. This change has no effect on any outcome.",
          "The five verdicts use the rule published before any E01 results. The median line loss was 0.39 points. Three much larger losses make the symmetric t-interval a rough approximation here. The intervals are unclipped and can extend outside the possible range. The 99% rule does not protect all forty price estimates jointly. These results concern one model and this rotation of invented facts.",
          "[Original report](report.txt) · [Second program](second.txt) · [Scope and files](details.md#scope-of-the-checks) · [Reproduction](../../docs/check.md)"]
    diagnostics=(folder/"coverage.txt").read_text(encoding="utf-8")
    report_details=details(lines,diagnostics)
    shared.write(folder/"README.md","\n\n".join(main)+"\n")
    shared.write(folder/"details.md",report_details)
    shared.write(folder/"by-method.svg",plot(lines))


if __name__=="__main__":
    render(Path(sys.argv[1]))
