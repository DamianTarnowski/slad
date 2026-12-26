"""E32. Verify both evaluations, then render the registered tables and figure.

    python -m slad.page_note results/E32
"""
from html import escape
import json
from pathlib import Path
from statistics import mean
import sys

from second.compare_descriptions import compare
from . import count_note as score, note_data as d, shared
from .page_descriptions import pct, table
from .quotation_data import require


TITLE = "Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4."
CARD = d.selective.CARDS/"E32-a-note-about-whom.md"
ENTRIES = 7898
RULES = ("main","strict","lenient","extract")
CAVEAT = ("The five registered 99% intervals assume independent, normally distributed paired line differences. "
          "The assignment in blocks of four strains independence. Near a floor or ceiling, differences can be "
          "skewed. Choosing these tests after E31 is outside the nominal joint coverage guarantee. "
          "The other intervals are descriptive at 95%. None is clipped.")


def close(x,y):
    return abs(x-y) <= 1e-10


def verify_series(r, lines, point=None):
    require(len(r["lines"]) == lines, "wrong number of lines")
    standard = score.series(r["lines"], point)
    require(all(close(r[k],standard[k]) for k in ("mean","low","high")), "invalid interval")


def verify(x, other):
    n, problems = compare(x, other)
    if problems:
        raise SystemExit(problems[0])
    require(n == ENTRIES, f"incomplete evaluation: {n} entries")
    arms = x["arms"]
    require(set(arms) == set(d.ARMS), "wrong arms")
    for a, arm in arms.items():
        lines = len(d.LINES[a])
        scores = arm["scores"]
        require(set(scores) == set(score.METRICS) | {k+"-"+r for k in score.FORMATS for r in RULES[1:]},
                "wrong score keys")
        for r in scores.values():
            verify_series(r,lines)
            require(all(0 <= z <= 1 for z in r["lines"]), "rate out of range")
        for k in score.QUARTETS:
            by = arm["by-task"][k]
            require(set(by) == set(d.TASKS), "missing task")
            for t, item in by.items():
                verify_series(item["rate"],lines)
                require(0 <= item["right"] <= item["n"] <= 24*lines, "impossible count")
                if t != "letter":
                    require(item["n"] == 24*lines, "wrong non-letter denominator")
                elif a in d.MAIN:
                    require(item["n"] == 272, "wrong main letter denominator")
            for i,v in enumerate(scores[k]["lines"]):
                require(close(mean(r["rate"]["lines"][i] for r in by.values()),v), "wrong task weighting")
        def total(k, field):
            return sum(r[field] for r in arm["by-task"][k].values())
        eligible = total("Q","n")
        require(all(total(k,"n") == eligible for k in score.QUARTETS), "unequal eligibility")
        for key in d.LISTS:
            c = arm["choices"][key]
            require(sum(c[k] for k in ("X","S","none")) == eligible and
                    all(0 <= c["prefix-"+k] <= c[k] for k in ("X","S")), "wrong choices")
            require(all(0 <= arm["lengths"][key][k] <= 72*lines for k in ("empty","cut")), "bad lengths")
        for k in score.PAIRS:
            cells = arm["orders"][k]
            require(sum(cells.values()) == eligible and min(cells.values()) >= 0
                    and cells["both"] == total(k,"right")
                    and cells["both"]+cells["first"] == total(k+"1","right")
                    and cells["both"]+cells["second"] == total(k+"2","right"), "order counts disagree")
        for i in range(lines):
            v = {k:r["lines"][i] for k,r in scores.items()}
            for k in score.FORMATS:
                require(v[k+"-strict"] <= v[k] <= v[k+"-lenient"], "prefix rule reversed")
            for k in ("A","P","Q"):
                require(v[k] <= min(v[k+"-"+f] for f in score.SUBSET), "subset smaller than full success")
                require(v[k+"-X"] == v[k+"-X-strict"] and v[k+"-S"] == v[k+"-S-lenient"],
                        "wrong one-sided prefix rule")
            for k in score.PAIRS:
                require(v[k] <= min(v[k+"1"],v[k+"2"])
                        and close(v["Avg"+k],(v[k+"1"]+v[k+"2"])/2), "unpaired orders")
            require(close(v["AvgA-X"],(v["A1-X"]+v["A2-X"])/2), "unpaired X orders")
    for number,(a,m,b,k) in score.CONTRASTS.items():
        variants = x["claims"][number]
        require(set(variants) == set(score.RECOUNTS), "missing recount")
        for name, row in variants.items():
            verify_series(row,12,d.POINT)
            require(row["verdict"] == score.verdict(number,row["low"],row["high"]), "wrong verdict")
            suffix = "" if name == "main" else "-"+name
            if m+suffix in arms[a]["scores"] and k+suffix in arms[b]["scores"]:
                lhs = arms[a]["scores"][m+suffix]["lines"]
                rhs = arms[b]["scores"][k+suffix]["lines"]
                require(all(close(u-v,w) for u,v,w in zip(lhs,rhs,row["lines"],strict=True)),
                        "unpaired comparison")
        lines = variants["main"]["lines"]
        require(all(close(v,mean(lines[j:j+4])) for v,j in zip(x["blocks"][number],(0,4,8),strict=True)),
                "wrong block means")
    require(set(x["baselines"]) == set(score.RECOUNTS), "missing baseline")
    for name,r in x["baselines"].items():
        verify_series(r,12)
        require(r["floor"] == (r["mean"] <= .10+1e-9), "wrong floor flag")
        if name in RULES:
            k = "Q-X" if name == "main" else "Q-X-"+name
            require(r["lines"] == arms["owner"]["scores"][k]["lines"], "wrong Q-X series")
    for r in x["diagnostics"].values():
        verify_series(r,12)
    return n


def plot(x):
    dark, muted, green, blue, warm = "#153149", "#425f75", "#00735f", "#17658e", "#b24413"
    doc = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="555" viewBox="0 0 1000 555" role="img" aria-labelledby="title description">',
           '<title id="title">Can the assistant use a note about whose fact it is?</title>',
           '<desc id="description">In three practice conditions, compare a fact note, a speaker note and a quotation alone. Stored and new results are shown separately below.</desc>',
           '<rect width="1000" height="555" fill="#ffffff"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']

    def label(x,y,t,size=14,colour=dark,weight=400,anchor="start"):
        doc.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{colour}" font-weight="{weight}">{escape(t)}</text>')

    def bar(x,y,w,h,colour):
        doc.append(f'<rect x="{x}" y="{y}" width="{w:.3f}" height="{h}" rx="2" fill="{colour}"/>')

    label(22,33,"Can the assistant use a note about whose fact it is?",23,weight=700)
    label(22,60,"Mean complete success across twelve training lines. Each task has equal weight.",15,muted)
    for left, colour, t in ((22,green,"A   Fact note"),(204,blue,"P   Speaker note"),(427,warm,"Q   Quote alone")):
        bar(left,81,18,11,colour)
        label(left+27,92,t,15,weight=700)
    for i, (name, title) in enumerate((("owner","Same role"),("across","Different role"),("match","Earlier practice"))):
        left = 225+255*i
        label(left,132,title,16,weight=700)
        label(left,152,name,14,muted)
        for j,(suffix, caption, line) in enumerate((("","All correct","8 replies, Q has 4"),
                                                   ("-S","Stored name needed","4 replies, Q has 2"),
                                                   ("-X","New name needed","4 replies, Q has 2"))):
            top = 171+j*103
            if not i:
                label(22,top+22,caption,16,weight=700)
                label(22,top+44,line,14,muted)
            for h,(k,colour) in enumerate((("A",green),("P",blue),("Q",warm))):
                p = x["arms"][name]["scores"][k+suffix]["mean"]
                y = top + h*26
                label(left,y+12,k,14,colour,700)
                bar(left+21,y,156,13,"#e8edef")
                if p > 0:
                    bar(left+21,y,156*p,13,colour)
                label(left+237,y+12,pct(p),14,dark,700,"end")
    label(22,491,"A and P require success in both field orders. Q has no extra fields. A correct prefix is allowed only for a stored result.",14,muted)
    label(22,516,TITLE,14,muted)
    label(22,539,"The note supplies the intended person in A. The speaker alone does not determine whose fact is being updated.",14,muted)
    return "\n".join([*doc,"</g>","</svg>"])+"\n"



def signed(v):
    if abs(v) <= 1e-10:
        return "0.00"
    return f"{100*v:+.2f}" if abs(v) >= .00005 else f"{100*v:+.4g}"


def span(row):
    return f'{signed(row["mean"])} ({signed(row["low"])} to {signed(row["high"])})'


def rate(row):
    return f'{pct(row["mean"])} ({pct(row["low"])} to {pct(row["high"])})'


def checks(x):
    return table(["Claim","Check","Estimate and 99% interval","Verdict"],
                 ((n,r,span(cases[r]),cases[r]["verdict"] if cases[r]["verdict"] == cases["main"]["verdict"]
                   else "**"+cases[r]["verdict"]+"**") for n,cases in x["claims"].items() for r in score.RECOUNTS))


def details(x):
    arms = x["arms"]
    parts = ["# E32. What changed with the note?", TITLE,
             "[Main results](README.md) · [Plan](../../cards/E32-a-note-about-whom.md) · [All series](note.json)",
             CAVEAT, "## Registered comparisons and sensitivity",
             "Values are percentage points. Bold indicates a change of verdict from main. The three no-task checks leave one task out. Strict requires bare results, lenient allows either correct prefix, all restores tied initials, and extract keeps the part after the first colon and requires a bare result there. The latter four checks are separate. No recount adds a claim.",
             checks(x),
             "## Mean differences in blocks of four",
             table(["Claim","Lines 1–4","Lines 5–8","Lines 9–12"],
                   ((k, *map(signed,v)) for k,v in x["blocks"].items())),
             "## Q-X, the reference for the ten-point comparison",
             "An observed mean of 10% or less leaves at most ten percentage points to lose. All remaining intervals are descriptive at 95%.",
             table(["Check","Q-X in owner","At or below 10%"],
                   ((k,rate(x["baselines"][k]),"yes" if x["baselines"][k]["floor"] else "no")
                    for k in score.RECOUNTS)),
             "## Reading checks on owner",
             "Percentage points for differences. M2-S and U2-X are rates of choosing the wrong value, with correct prefixes accepted for either value. P-Q is the average of the two speaker orders minus Q. A rule using only the opposite of Other person could solve A and P-first while reversing P-second.",
             table(["Measure","Mean and 95% interval"],
                   ((k,span(v) if "minus" in k or k.startswith(("AvgA-Q","P-Q-")) else rate(v))
                    for k,v in x["diagnostics"].items())),
             "## Orders",
             "Pooled counts of complete quartets. First only means order 1 succeeded and order 2 failed. Both is the eight-reply rule.",
             table(["Arm","Note","Both","First only","Second only","Neither"],
                   ((a,k,*(arm["orders"][k][p] for p in score.CELLS))
                    for a,arm in arms.items() for k in score.PAIRS)),
             "## Tasks",
             "The counts pool trials. The means give the lines equal weight.",
             table(["Arm","Set","Task","Right","Eligible","Mean and 95% interval"],
                   ((a,k,t,row["right"],row["n"],rate(row["rate"])) for a,arm in arms.items()
                    for k,by in arm["by-task"].items() for t,row in by.items())),
             "## Choice of name and length",
             "X, S and neither count eligible replies with correct prefixes allowed on both sides. The prefix columns are subsets. Empty and cut use all 72 replies per line, including tied initials. S is nominal in the unasked, changing and base controls.",
             table(["Arm","List","X","S","Neither","Prefix X","Prefix S","Empty","Cut"],
                   ((a,k,*(arm["choices"][k][h] for h in score.previous.CHOICES),
                     arm["lengths"][k]["empty"],arm["lengths"][k]["cut"])
                    for a,arm in arms.items() for k in d.LISTS)),
             "## Individual training lines",
             "A and P require the two orders together. AvgA and AvgP average the four-reply rates of the orders separately. X and S restrict to one target, first and second to one grammatical person. A1-X and A2-X require U1 and M2 in a single order. All values are percentages. Intervals use the unrounded scores."]
    for name in d.ARMS:
        parts.append("### "+name)
        parts.append(table(["Measure","Mean and 95% interval",*(int(v[-3:]) for v in d.LINES[name])],
                           ((k,rate(r),*(pct(v) for v in r["lines"])) for k,r in arms[name]["scores"].items())))
    return "\n\n".join(parts)+"\n"


def render(folder):
    def read(name):
        return json.loads((folder/name).read_bytes())
    x, machine = read("note.json"), read("machine.json")
    total = verify(x,read("second.json"))
    require(machine == d.gate(machine["by line"]), "inconsistent replay summary")
    remarks = (folder/"remarks.md").read_text(encoding="utf-8").strip()
    require(remarks,"explain results, costs and deviations")
    card = CARD.read_text(encoding="utf-8")
    keys = ("Q","A1","A2","P1","P2","A","P","A-S","P-S","A-X","P-X")
    rows = [("1","A versus P, owner"),("2","A versus Q, owner"),("3","A, owner versus across"),
            ("4","Stored in A versus P, owner"),("5","New in A versus Q, owner")]
    parts = ["# E32. Can a note identify whose fact changed?", TITLE,
             "[Registered design](../../cards/E32-a-note-about-whom.md) · [Input hashes](../../cards/E32.json) · [All tables](details.md) · [Raw answers](raw.tar.xz)",
             remarks, "## How to read the test",
             "Q repeats the four speaker-first conversations of [E31](../E31). The user and Mark each say something about themselves or the listener. Only two conversations give a real update to the user's fact (X). The other two call for the stored result (S). A correct name and colon may precede S despite the request for a bare result.",
             "A note names both participants after the original quote. A identifies the person the information is about. P identifies the speaker. Order 1 puts that field first and order 2 puts it last. Each order needs all four replies. A or P alone means that all eight must pass. A-S, P-S, A-X and P-X require the four responses of one target type across both orders.",
             "![Complete sets and answers for each target separately](note.svg)",
             "The owner adapters practised with the same role belonging to a different person. Across used another role. Match is the earlier practice of E26. Text supplies the old value to the untrained model. The first three arms each use twelve lines. Five controls use lines 1, 5 and 9.",
             table(["Arm",*keys],((a,*(pct(arm["scores"][k]["mean"]) for k in keys)) for a,arm in x["arms"].items())),
             "## How often both orders work under each output rule",
             "Strict requires bare answers. Lenient accepts a correct name prefix for both targets. Extract removes a prefix without consulting the answer key. A correct suffix can survive an incorrect prefix.",
             table(["Arm","Set",*RULES],
                   ((a,k,*(pct(arm["scores"][k+("" if rule=="main" else "-"+rule)]["mean"]) for rule in RULES))
                    for a,arm in x["arms"].items() for k in ("Q","A","P"))),
             "## Five registered decisions",
             CAVEAT,
             "Percentage points, first minus second. Claims 2 and 5 require twice as many correct replies for the fact note as for Q. See the [reading checks](details.md#reading-checks-on-owner) for comparisons requiring equal numbers of replies per order. Strict leaves claim 5 unchanged because both sides already require bare X.",
             table(["Claim","Comparison","Mean and 99% interval","Verdict"],
                   ((n,title,span(x["claims"][n]["main"]),x["claims"][n]["main"]["verdict"]) for n,title in rows)),
             "[Recounts, floor flags, blocks, counts and line scores](details.md)",
             "## Checks",
             f'Repeated 14,688 Q answers before generating any annotation. Text changes on main arms {machine["main"]:,} of 10,368, on controls {machine["controls"]:,} of 4,320. Total generation including the repeat was 73,440 replies.',
             (folder/"audit/compared.md").read_text(encoding="utf-8").strip(),
             f'Two programs agreed on all {total:,} entries. [Primary](note.json) · [Second](second.json) · [Comparison](compare.txt) · [Replay](machine.json) · [Audit](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Run logs](log) · [Reproduction](../../docs/check.md)',
             "## Limits", card.split("## Limits\n")[1].split("## Order and cost\n")[0].strip(),
             "## Forecasts", card.split("## Forecasts\n")[1].strip()]
    shared.write(folder/"README.md","\n\n".join(parts)+"\n")
    shared.write(folder/"details.md",details(x))
    shared.write(folder/"note.svg",plot(x))


if __name__ == "__main__":
    d.check_programs(d.selective.registered("E32"))
    render(Path(sys.argv[1]))
