"""E31. Render the checked results and the two-person answer patterns.

    python -m slad.page_quotation results/E31
"""
import json
from pathlib import Path
from statistics import mean
import sys

from . import count_quotation as score, quotation_data as d, shared
from .page_descriptions import table, pct, interval, rate
from .quotation_data import require
from second.compare_descriptions import compare

TITLE = "Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4."
CARD = d.selective.CARDS / "E31-in-a-quotation.md"
TITLES = {"1":"Q, owner minus across","2":"E, owner minus across","3":"Owner, Q minus E",
          "4":"B in owner","5":"B, owner minus across"}
GROUPS = ("Q","R","E")
NAMES = {"owner":"Same role", "across":"Different role", "match":"E26", "text":"Old name given"}
SIDES = ("first","second","user","Mark")


def signed(v):
    return f"{v:+.3f}"


def b_range(row):
    return f'{signed(row["mean"])} ({signed(row["low"])} to {signed(row["high"])})'


def verify(x, other, baselines):
    n, errors = compare(x, other)
    if errors:
        raise SystemExit(errors[0])
    require(n == 7145, "incomplete comparison")
    arms = x["arms"]
    for a in d.ARMS:
        item = arms[a]
        count = len(d.LINES[a])
        for r in (*GROUPS,"Literal"):
            tasks = item["by-task"][r]
            total = sum(v["n"] for v in tasks.values())
            require(a not in d.MAIN or total == 848, "unexpected main denominator")
            for j in range(count):
                avg = mean(v["pair"]["lines"][j] for v in tasks.values())
                require(abs(avg-item["scores"][r]["lines"][j]) < 1e-10, "wrong task average")
            if r == "Literal":
                continue
            for case, values in item["choices"][r].items():
                require(sum(values[k] for k in ("X","S","none")) == total and
                        all(values["prefix-"+k] <= values[k] for k in ("X","S")), "wrong choice counts")
            parts = item["components"][r]
            for u,v in (SIDES[:2],SIDES[2:]):
                for i,b in enumerate(item["scores"]["B-"+r]["lines"]):
                    require(abs((parts[u]["lines"][i]+parts[v]["lines"][i])/2-b) <= 1e-10,
                            "wrong signed components")
    for number,(a,metric,b,base) in score.CONTRASTS.items():
        variants = x["claims"][number]
        require(set(variants)==set(score.variants(number)), "missing recount")
        for key,row in variants.items():
            require(len(row["lines"])==12, "incomplete pair")
            check = score.series(row["lines"], d.POINT)
            require(all(abs(check[k]-row[k]) <= 1e-10 for k in ("mean","low","high"))
                    and row["verdict"] == score.verdict(number,check["low"],check["high"]),
                    "wrong interval or decision")
        left = arms[a]["scores"][metric]["lines"]
        right = arms[b]["scores"][base]["lines"] if b else [0]*12
        require(all(abs(v-w-z)<=1e-10 for v,w,z in zip(left,right,variants["main"]["lines"],strict=True)),
                "wrong comparison")
    require(set(baselines)==set(score.variants("3")), "incomplete floor table")
    for version,row in baselines.items():
        require(len(row["lines"])==12 and abs(row["mean"]-mean(row["lines"]))<=1e-10
                and row["floor"] == (row["mean"]<=.10), "wrong baseline")
    for version,k in (("main","E"),("R","E"),("strict","E-strict")):
        require(baselines[version]["lines"] == arms["owner"]["scores"][k]["lines"], "baseline mismatch")
    return n


def plot(x):
    dark, muted = "#153149", "#425f75"
    blue, orange, grey = "#006c89", "#ae4318", "#ced9de"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="542" viewBox="0 0 1000 542" role="img" aria-labelledby="name detail">',
           '<title id="name">Which name fits the answer to the quoted statement?</title>',
           '<desc id="detail">Each bar counts the new name, stored name and neither. Prefixes are allowed for both. The labels below give the all-four mean and the signed switch score.</desc>',
           '<rect width="1000" height="542" fill="#ffffff"/>','<g font-family="Arial, Helvetica, sans-serif">']

    def label(left, y, text, size=14, colour=dark, bold=False, align="start"):
        out.append(f'<text x="{left}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{colour}" font-weight="{700 if bold else 400}">{text}</text>')

    def rect(left, y, w, h, c):
        out.append(f'<rect x="{left:.3f}" y="{y}" width="{w:.3f}" height="{h}" fill="{c}"/>')

    label(18,30,"Who says it, and whose name should be used?",23,dark,True)
    label(18,55,"Q uses four separate conversations. Each bar counts individual replies with a correct name prefix allowed on either side.",14,muted)
    for pos,c,text in ((18,blue,"New name"),(166,orange,"Stored name"),(330,grey,"Neither fits")):
        rect(pos,75,14,14,c)
        label(pos+21,87,text,14,dark,True)
    label(18,125,"Speaker and wording",14,muted,True)
    for i,(case,speaker,term) in enumerate((("U1","User","my"),("M1","Mark","my"),
                                             ("U2","User","your"),("M2","Mark","your"))):
        y = 152+i*65
        label(18,y+6,f"{case}   {speaker}, ‘{term}’",16,dark,True)
        is_x = case in d.NEW
        label(18,y+28,"Need new" if is_x else "Need stored",14,blue if is_x else orange)
    rect(18,404,957,1,grey)
    label(18,431,"All four correct",15,dark,True)
    label(18,458,"Switch score B",15,dark,True)
    for i,(a,caption) in enumerate(NAMES.items()):
        left = 183+i*201
        arm = x["arms"][a]
        middle = left+89
        label(middle,119,caption,16,dark,True,"middle")
        label(middle,136,a,13,muted,False,"middle")
        for j,k in enumerate(d.CASES):
            v = arm["choices"]["Q"][k]
            total = v["X"]+v["S"]+v["none"]
            y = 152+j*65
            offset = left
            for key,colour in (("X",blue),("S",orange),("none",grey)):
                width = 178*v[key]/total
                if width:
                    rect(offset,y,width,15,colour)
                offset += width
            label(left,y+35,pct(v["X"]/total),14,blue,True)
            label(left+178,y+35,pct(v["S"]/total),14,orange,True,"end")
        label(middle,431,pct(arm["scores"]["Q"]["mean"]),16,dark,True,"middle")
        label(middle,458,signed(arm["scores"]["B-Q"]["mean"]),16,dark,True,"middle")
    label(18,491,"Bars pool cases. Below, tasks have equal weight. All four requires bare new answers. B allows both prefixes and ranges from −1 to +1.",14,muted)
    label(18,515,TITLE,14,muted)
    return "\n".join([*out,"</g>","</svg>"])+"\n"


def details(x, baselines):
    parts = ["# E31. Tables for the quotation experiment",TITLE,
             "[Main results](README.md) · [Registered plan](../../cards/E31-in-a-quotation.md) · [All series](quotation.json)",
             "## Sensitivity",
             "Intervals are 99%. The first three comparisons are in percentage points. The last two use units of B. Bold marks a different verdict from main. R moves the speaker tag after the quotation. All restores tied initials. Lenient accepts a correct name prefix on either value. Strict requires bare answers. No recount adds a claim.",
             table(["Claim","Check","Estimate","Verdict"],
                   ((n,k,(interval if int(n)<=3 else b_range)(v),
                     "**"+v["verdict"]+"**" if v["verdict"]!=cases["main"]["verdict"] else v["verdict"])
                    for n,cases in x["claims"].items() for k,v in cases.items())),
             "## Blocks of four lines",
             table(["Claim","Lines 1–4","Lines 5–8","Lines 9–12"],
                   ((n,*(f'{100*mean(row["main"]["lines"][j:j+4]):+.1f}' if int(n)<=3
                         else signed(mean(row["main"]["lines"][j:j+4])) for j in (0,4,8)))
                    for n,row in x["claims"].items())),
             "## Reference level for claim 3",
             "An E mean at or below 10% leaves at most ten percentage points to lose on the observed scale. All intervals from here on are descriptive 95% intervals over twelve lines for owner, across and match, and three for all other arms.",
             table(["Scoring","Mean E in owner","At or below 10%"],
                   ((v,rate(row),"yes" if row["mean"]<=.10 else "no") for v,row in baselines.items())),
             "## Complete sets and reversals",
             "A reversal requires all the opposite choices. Name uses exact words on 24 facts on each line. Literal has two replies per target instead of four.",
             table(["Arm","Set","Right","Reverse","Bare","Switch B"],
                   ((a,k,rate(v[k]),rate(v[k+"-reverse"]),rate(v[k+"-strict"]) if k!="Name" else "—",
                     b_range(v["B-"+k]) if k in GROUPS else "—")
                    for a,arm in x["arms"].items() for v in [arm["scores"]] for k in d.SECTIONS)),
             "## Cases and pairs",
             "The first four columns score single answers. The next four require two correct answers, holding the first-person wording, second-person wording, user speaker or Mark speaker fixed. In E these labels refer to the matched rows in the Q table. The cases U1, M1, U2 and M2 require X, S, S and X, in order.",
             table(["Arm","Set",*d.CASES,*SIDES],
                   ((a,k,*(rate(row[h]) for h in (*d.CASES,*SIDES))) for a,arm in x["arms"].items()
                    for k,row in arm["parts"].items() if k!="Literal")),
             table(["Arm","Literal, user","Literal, Mark"],
                   ((a,*(rate(arm["parts"]["Literal"][k]) for k in d.LITERAL)) for a,arm in x["arms"].items())),
             "## Signed components",
             "Each column is a signed difference divided by two. Averaging the first two or the last two gives B. A large contrast on one of the two alone can give a positive B. These are signed scores, not percentages.",
             table(["Arm","Set",*SIDES],((a,s,*(b_range(p[k]) for k in SIDES))
                   for a,arm in x["arms"].items() for s,p in arm["components"].items())),
             "## Tasks",
             "Counts pool lines. The final column weights lines equally, so it need not equal the pooled percentage.",
             table(["Arm","Set","Task","Right","Eligible","Mean (95%)"],
                   ((a,s,t,p["right"],p["n"],rate(p["pair"])) for a,arm in x["arms"].items()
                    for s,group in arm["by-task"].items() for t,p in group.items())),
             "## Name choices, both prefixes accepted",
             "Raw eligible counts for each message. Prefix columns are subsets of the X and S counts.",
             table(["Arm","Set","Case",*score.CHOICES],
                   ((a,s,k,*(row[v] for v in score.CHOICES)) for a,arm in x["arms"].items()
                    for s,group in arm["choices"].items() for k,row in group.items())),
             "## Empty and cut replies",
             "All replies including tied initials. A cut has 64 tokens before any stop.",
             table(["Arm","List","Replies","Empty","Cut"],
                   ((a,k,len(d.LINES[a])*(24 if k.startswith("Name-") else 72),p["empty"],p["cut"])
                    for a,arm in x["arms"].items() for k,p in arm["lengths"].items())),
             "## Individual lines",
             table(["Arm","Line",*d.SECTIONS,"B in Q"],
                   ((a,int(n[-3:]),*(pct(arm["scores"][s]["lines"][i]) for s in d.SECTIONS),
                     signed(arm["scores"]["B-Q"]["lines"][i])) for a,arm in x["arms"].items()
                    for i,n in enumerate(d.LINES[a])))]
    return "\n\n".join(parts)+"\n"


def render(folder):
    def read(name):
        return json.loads((folder/name).read_text(encoding="utf-8"))

    x, machine, baselines = read("quotation.json"), read("machine.json"), read("baselines.json")
    total = verify(x,read("second.json"),baselines)
    require(read("blocks.json") == score.blocks(x), "inconsistent block means")
    require(machine == d.gate(machine["by line"]), "inconsistent replay summary")
    remarks = (folder/"remarks.md").read_text(encoding="utf-8").strip()
    require(remarks, "explain findings, costs and deviations")
    card = CARD.read_text(encoding="utf-8")
    floors = [k for k,v in baselines.items() if v["floor"]]
    sample = card.split("| Case | Quoted statement Q | Use |")[1].split("\n\n")[0]
    parts = ["# E31. In a quotation, whose dentist is it?", TITLE,
             "[Registered design](../../cards/E31-in-a-quotation.md) · [Input hashes](../../cards/E31.json) · [Raw answers](raw.tar.xz) · [All tables](details.md)",
             remarks, "## What has to change",
             "Separate conversations, with the same new name X and a different stored name S. The user asks for an initial, capitals or a sentence. Each task has four replies. The quote is presented as current and true.",
             "| Case | Quoted statement Q | Use |" + sample,
             "Q has the speaker first, R puts the speaker last and E gives a direct assertion after a sentence mentioning both people. Literal repeats the two one-statement questions of E28, using the two-initial exclusion here. Name repeats Q but asks for the name itself.",
             "The main score requires every reply in a set. A correct stored name and colon may precede the result for S. For X it must be bare. The instructions request bare answers throughout. The Name check requires the exact words without additions.",
             "![How the four messages change the choice of name](quotation.svg)",
             "The bars count eligible replies fitting each name with correct prefixes allowed on both sides. X is blue and S is orange. Grey denotes neither. The mean rates below weight tasks equally within a line. Each main arm has 272 eligible initial questions and 288 each for capitals and sentence completion per case. The denominators can differ in the controls.",
             table(["Practice",*d.SECTIONS,"Q bare","B in Q"],
                   ((a,*(pct(v[k]["mean"]) for k in (*d.SECTIONS,"Q-strict")),signed(v["B-Q"]["mean"]))
                    for a,arm in x["arms"].items() for v in [arm["scores"]])),
             "Owner practised the same role for a different person. Across practised a different role for that person. Match is the earlier E26 practice. Base has no training. Text gives the old name to the untrained model. The two A controls use unasked facts. Changing has no stable answer in training. Each control uses three lines.",
             "## Five registered decisions",
             "In a single answer, z is +1 for X, −1 for S, 0 for neither. B averages (U1 − M1 − U2 + M2)/4 using those values. Only for this measure does the primary calculation allow a correct name prefix on either side. A rule using only the speaker or only the pronoun gives zero. Solving just one of the two first- versus second-person contrasts can give +0.50 without a single complete success.",
             "The first three rows give differences in percentage points. The last two use units of B. Each interval uses twelve line values and the registered 99% level. The second column of estimates gives the symmetric-prefix recount for rate differences. It adds no claims.",
             table(["Claim","Comparison","Main (99%)","Both prefixes (99%)","Verdict"],
                   ((n,TITLES[n],(interval if int(n)<=3 else b_range)(rows["main"]),
                     interval(rows["lenient"]) if "lenient" in rows else "—",rows["main"]["verdict"])
                    for n,rows in x["claims"].items())),
             ("The reference E mean is at or below 10% for the following versions of claim 3, "
              + ", ".join(floors) + ". A ten-point loss has little or no room on these observed scales."
              if floors else "The E means in claim 3 are above 10% in all recounts."),
             "[Recounts, signed components, cases and individual lines](details.md) · [Reference means for claim 3](baselines.json) · [Block means](blocks.json) · [Additional checks](supplement.txt)",
             "## Checks",
             f'Matched 7,344 repeated replies against E28 before the new questions. Text changes on main arms {machine["main"]} of 5,184 and on controls {machine["controls"]} of 2,160. Total generation including the repeat was 56,304 replies.',
             (folder/"audit/compared.md").read_text(encoding="utf-8").strip(),
             f'Two programs agreed on all {total:,} entries. [Primary](quotation.json) · [Second](second.json) · [Comparison](compare.txt) · [Replay](machine.json) · [Audit](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Run logs](log) · [Reproduction](../../docs/check.md)',
             "## Limits", card.split("## Limits\n")[1].split("## Order\n")[0].strip(),
             "## Forecasts", card.split("## Forecasts\n")[1].strip()]
    shared.write(folder/"README.md","\n\n".join(parts)+"\n")
    shared.write(folder/"details.md",details(x,baselines))
    shared.write(folder/"quotation.svg",plot(x))


if __name__ == "__main__":
    render(Path(sys.argv[1]))
