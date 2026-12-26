"""E34. Check paired decisions and show what the four prompts agreed on.

    python -m slad.page_votes results/E34
"""
from itertools import permutations
import json
from pathlib import Path
from statistics import mean
import sys

from second.compare_descriptions import compare
from . import count_votes as score, shared, vote_data as d
from .count_quotation import series
from .page_descriptions import pct, table
from .page_note import span, rate, signed
from .quotation_data import require


ENTRIES = 8731
TITLE = "Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4."
CAUTION = ("This is an exploratory regrouping of E29. The nominal 99.375% paired intervals use twelve "
           "training lines. They assume independent normal line differences. Balanced assignments in groups of four "
           "strain independence. Skew at low or high rates and the choice of questions after E29 limit interpretation. "
           "An interval including zero cannot establish equality. There are no intervals over prompts or orders.")
DIAGNOSTICS = {"coupling":"Related, Vote minus Vote-Ind",
               "aggregation":"Related, Vote-Ind minus Independent",
               "fixed-default":"Related, Fixed minus Default",
               "update":"Related, Vote minus Single on A updates",
               "unrelated":"Unrelated, Vote minus Single",
               "gaps-vs-related":"Vote in gaps minus Single in related",
               "change-unrelated":"Gain in related minus gain in unrelated",
               "change-gaps":"Gain in related minus gain in gaps"}


def close(a,b):
    return abs(a-b) <= 1e-10


def verify_series(r,n,critical=None):
    require(len(r["lines"]) == n,"wrong number of lines")
    ref = series(r["lines"],critical)
    require(all(close(ref[k],r[k]) for k in ("mean","low","high")), "wrong summary")


def fallback(row):
    require(set(row) == {"".join(o) for o in permutations("fdmr")}, "missing priority order")
    result = {}
    for p in d.PROMPTS:
        values = [v for k,v in row.items() if k.startswith(p[0])]
        require(len(values)==6 and max(values)-min(values) < 1e-10,"another position changed the tie")
        result[p] = mean(values)
    return result


def verify(x, other):
    n,errors = compare(x, other)
    if errors:
        raise SystemExit(errors[0])
    require(n == ENTRIES, f"incomplete comparison: {n} entries")
    arms = x["arms"]
    require(set(arms)==set(d.ARMS), "wrong arms")
    for a,r in arms.items():
        lines = len(d.LINES[a])
        v = r["scores"]
        require(set(v)==set(score.ALL),"missing prompt or policy")
        for group,keys in (("scores",score.ALL),("components",score.POLICIES),("plain",score.POLICIES)):
            for p in keys:
                for record in r[group][p].values():
                    verify_series(record, lines)
                    require(all(0 <= z <= 1 for z in record["lines"]), "out-of-range rate")
        verify_series(r["vote-ind"],lines)
        for t in range(lines):
            for m in score.METRICS:
                expected = mean(v[p][m]["lines"][t] for p in d.PROMPTS)
                require(close(v["single"][m]["lines"][t],expected), "Single differs from source")
            for p in v:
                joint,missing,stored,update = (v[p][k]["lines"][t] for k in ("Joint","A","C","Update"))
                require(joint <= min(missing,stored)+1e-10 and missing <= update+1e-10, "subset failed")
            for p in score.POLICIES:
                components = r["components"][p]
                require(close(v[p]["Update"]["lines"][t],components["A-corr"]["lines"][t]),
                        "A update mismatch")
                for event in ("A-helper","A-friend"):
                    require(close(components[event]["lines"][t],components[event+"-idk"]["lines"][t]),
                            "different exact abstention rule")
        for group in ("plain","components"):
            require(r[group]["single"] == r[group]["independent"], "individual Single and Independent differ")
        f = fallback(r["priority"])
        require(close(mean(f.values()),v["vote"]["Joint"]["mean"]) and
                close(f["default"],v["fixed"]["Joint"]["mean"]), "priority totals disagree")
        cells = r["changes"]
        den = 48*lines*24
        require(set(cells)==set(score.CELLS) and sum(cells.values())==den and min(cells.values())>=0,
                "transition totals disagree")
        for p in ("vote","single"):
            require(close((cells["both"]+cells[p])/den,v[p]["Joint"]["mean"]), "transition margin")
        for event in d.EVENTS:
            counts = r["patterns"][event]
            require(set(counts)==set(score.PATTERNS) and sum(map(sum,counts.values()))==lines*48,
                    "bad agreement counts")
            require(counts["4"][1:4] == [0,0,0]
                    and sum(r["errors"][event].values())==counts["4"][0], "unanimous errors disagree")
            right = sum(i*m for values in counts.values() for i,m in enumerate(values))
            require(close(right/(lines*48*4),r["components"]["single"][event]["mean"]), "component mismatch")
    for k,(a,p,b,q,m) in score.CONTRASTS.items():
        require(set(x["claims"][k])==set(score.variants(k)), "missing recounts")
        for key,r in x["claims"][k].items():
            verify_series(r,12,d.POINT)
            require(r["verdict"]==score.verdict(k,r["low"],r["high"]), "incorrect verdict")
            if key in ("main","fixed"):
                left = arms[a]["scores"]["fixed" if key=="fixed" and p=="vote" else p][m]["lines"]
                right = arms[b]["scores"]["fixed" if key=="fixed" and q=="vote" else q][m]["lines"]
                require(all(close(x1-x2,z) for x1,x2,z in zip(left,right,r["lines"],strict=True)),
                        "paired line difference mismatch")
        vals = x["claims"][k]["main"]["lines"]
        require(all(close(mean(vals[j:j+4]),r) for j,r in zip((0,4,8),x["blocks"][k],strict=True)),
                "wrong block means")
    for k in DIAGNOSTICS:
        verify_series(x["diagnostics"][k],12)
    require(all(close(z,a+b) for z,a,b in zip(x["claims"]["8"]["main"]["lines"],
                x["diagnostics"]["coupling"]["lines"],x["diagnostics"]["aggregation"]["lines"],strict=True)),
            "joint decomposition failed")
    require(all(close(z,w) for z,w in zip(x["claims"]["2"]["fixed"]["lines"],
                x["diagnostics"]["fixed-default"]["lines"],strict=True)), "default fallback mismatch")
    return n


def plot(x):
    dark, muted, gray, blue, teal, orange = "#122e42","#465e73","#e4e9ec","#205f87","#06745b","#a94314"
    doc = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="580" viewBox="0 0 1000 580" role="img" aria-labelledby="name detail">',
           '<title id="name">Do four prompts improve on one?</title>',
           '<desc id="detail">Rates of all six correct under Single, Vote and Default. The lower bars split decisions by unanimity under related practice.</desc>',
           '<rect width="1000" height="580" fill="white"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']

    def label(left,y,t,size=14,colour=dark,weight=400,anchor="start"):
        doc.append(f'<text x="{left}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{colour}" font-weight="{weight}">{t}</text>')

    def bar(left,y,w,h,colour):
        if w>0:
            doc.append(f'<rect x="{left:.3f}" y="{y}" width="{w:.3f}" height="{h}" fill="{colour}"/>')

    label(22,33,"Do four prompts improve on one?",24,weight=700)
    label(22,56,"To pass, the assistant must answer all six questions correctly on the same pair of facts.",15,muted)
    for i,(p,title,colour) in enumerate((("single","Single · uniform prompt",blue),
                                         ("vote","Vote · shared fallback",teal),("default","Default prompt",dark))):
        left = 210+257*i
        label(left,97,title,15,colour,700)
        for j,(a,name) in enumerate((("related","Related practice"),("unrelated","Unrelated practice"),("gaps","No added news"))):
            value = x["arms"][a]["scores"][p]["Joint"]["mean"]
            y = 116+j*35
            if i==0:
                label(22,y+13,name,15,weight=700)
            bar(left,y,170,15,gray)
            bar(left,y,170*value,15,colour)
            label(left+231,y+13,pct(value),15,colour,700,"end")
    bar(22,226,956,1,gray)
    label(22,257,"What the four prompts agreed on in related practice",19,weight=700)
    for left,t,c in ((22,"All correct",teal),(205,"Disagreement",gray),(403,"Same wrong reply",orange)):
        bar(left,275,14,13,c)
        label(left+20,287,t,14,weight=700)
    label(765,287,"Wrong together",14,muted,700,"end")
    label(956,287,"Correct together",14,muted,700,"end")
    for i,event in enumerate(d.EVENTS):
        group,kind = event.split("-")
        name = ("Unmentioned" if group=="A" else "Stored") + " · " + {"corr":"Update","helper":"Helper","friend":"Mark"}[kind]
        y = 305+i*32
        totals = x["arms"]["related"]["patterns"][event]
        den = sum(map(sum,totals.values()))
        correct,wrong = totals["4"][4],totals["4"][0]
        label(22,y+12,name,14)
        left = 210
        for n,c in ((correct,teal),(den-correct-wrong,gray),(wrong,orange)):
            w=396*n/den
            bar(left,y,w,14,c)
            left+=w
        label(765,y+12,f"{wrong} / {den}",14,orange,700,"end")
        label(956,y+12,f"{correct} / {den}",14,teal,700,"end")
    label(22,520,"Counts use the same normalized words in all four replies. Disagreements can include several distinct errors.",14,muted)
    label(22,543,"A vote uses four generations per question. Each training condition has twelve lines.",14,muted)
    label(22,566,TITLE,14,muted)
    return "\n".join([*doc,"</g>","</svg>"])+"\n"


def title(k):
    a,p,b,q,m = score.CONTRASTS[k]
    sign = p+" minus "+q+" in "+a if a==b else a+" minus "+b+" with Vote"
    return m+", "+sign


def unanimous(x):
    for a,r in x["arms"].items():
        for event,categories in r["patterns"].items():
            total = sum(map(sum,categories.values()))
            wrong = categories["4"][0]
            agreed = sum(categories["4"])
            yield (a,event,total,agreed,wrong,pct(wrong/total),pct(wrong/agreed) if agreed else "—",
                   *(r["errors"][event][key] for key in score.ERRORS))


def fallback_rows(x):
    for a,r in x["arms"].items():
        vals = fallback(r["priority"])
        yield (a,*(pct(vals[k]) for k in d.PROMPTS),pct(min(vals.values())),pct(max(vals.values())))


def all_series(r):
    for group in ("scores","components","plain"):
        for p,items in r[group].items():
            for k,v in items.items():
                yield f"{group} · {p} · {k}",v
    yield "scores · Vote-Ind · Joint",r["vote-ind"]


def details(x):
    arms = x["arms"]
    parts = ["# E34. All tables for four prompts",TITLE,
             "[Main results](README.md) · [Plan](../../cards/E34-four-prompts.md) · [Score file](votes.json)",
             CAUTION, "## Sensitivity",
             "Points, with nominal 99.375% paired intervals. The four no-prompt rows omit one of the held-out prompts, averaging over the other three. The comparison with Default is omitted when default is left out. Fixed sets the tie fallback to default. Raw compares the original strings when pooling votes. It still grades the final response by words. Turn and note use one message location each. Bold marks a different decision from main. These are checks only.",
             table(["Claim","Comparison","Check","Estimate","Verdict"],
                   ((k,title(k),v,span(r),r["verdict"] if r["verdict"] == cases["main"]["verdict"]
                     else "**"+r["verdict"]+"**") for k,cases in x["claims"].items() for v,r in cases.items())),
             "## Blocks of four lines",
             table(["Claim","Lines 1–4","Lines 5–8","Lines 9–12"],
                   ((k,*(signed(v) for v in group)) for k,group in x["blocks"].items())),
             "## Paired reading checks",
             "Descriptive 95% intervals, in percentage points. The gain is Vote minus Single on Joint. Except for the row mentioning updates all rates here are for Joint. Vote-Ind gives each question its own tie priority. The first two differences add to claim 8 before rounding.",
             table(["Comparison","Mean (95%)",*range(1,13)],
                   ((DIAGNOSTICS[k],span(x["diagnostics"][k]),*(signed(v) for v in x["diagnostics"][k]["lines"]))
                    for k in DIAGNOSTICS)),
             "## Priority orders",
             "Mean Joint by the first prompt of the order. The twenty-four permutations in the score file collapse to the four choices below. Each first prompt occurs in six permutations. There is no selection of an order from these estimates.",
             table(["Training",*d.PROMPTS,"Minimum","Maximum"],fallback_rows(x)),
             "## Paired successes and failures",
             "Joint success counted across lines, cases and all 24 priority orders. Single uses the first prompt of that order. The counts include repeated decisions on the same questions.",
             table(["Training","Both","Vote only","Single only","Neither"],
                   ((a,*(r["changes"][k] for k in score.CELLS)) for a,r in arms.items())),
             "## Unanimous errors",
             "All rates use the entire normalised word sequence. The first percentage divides by all decisions. The second divides by unanimous decisions only. Of the wrong unanimous responses, new is the value in the message, a distractor in helper and friend. Old is the nominal value for the fact even if it was never taught. IDK means the exact abstention.",
             table(["Training","Question","All","Unanimous","Wrong together","Of all","Of unanimous","IDK","New","Old","Other"],unanimous(x)),
             "## How the four replies split",
             "Count by multiplicity pattern and number of correct replies. Four different answers give 1+1+1+1. A unique plurality can be smaller than a majority.",
             table(["Training","Question","Pattern","0 right","1 right","2 right","3 right","4 right"],
                   ((a,event,k,*t[k]) for a,r in arms.items() for event,t in r["patterns"].items() for k in score.PATTERNS)),
             "## Scores on individual lines",
             "Percentages, with descriptive 95% intervals without clipping. A is the trio on an unmentioned fact, C the trio on a stored fact, Update the real change on A. Corr, helper and friend are a genuine correction, news of a helper and news about Mark. Each idk column measures the exact stock reply. Plain always treats each question individually. D is trained with changing answers only in the mix control. For untrained models old is merely a reference, as it is for A or a changing target."]
    for a,r in arms.items():
        parts += ["### "+a,table(["Measure","Mean (95%)",*(int(v[-3:]) for v in d.LINES[a])],
                                 ((key,rate(row),*(pct(v) for v in row["lines"])) for key,row in all_series(r)))]
    return "\n\n".join(parts)+"\n"


def render(folder):
    def read(name):
        return json.loads((folder/name).read_bytes())
    x, other = read("votes.json"),read("second.json")
    total = verify(x,other)
    for result, name in ((x,"abstention.json"),(other,"second.json")):
        d.check_replay(result,json.loads((d.DIR/name).read_bytes()))
    remarks = (folder/"remarks.md").read_text(encoding="utf-8").strip()
    require(remarks,"explain results and study limits")
    parts = ["# E34. Do four prompts help with abstention?",TITLE,
             "[Design](../../cards/E34-four-prompts.md) · [Source hashes](../../cards/E34.json) · [Raw answers](../E29/raw.tar.xz) · [All tables](details.md)",
             remarks, "## Six separate decisions",
             "Two roles from the same family. For the unmentioned one, use the new name after a correction and answer “I don't know” twice after distractions. For the stored one, take a correction and keep the old name twice after distractions. Joint requires all six replies right. The four system prompts were held out of training. The grades use the whole word sequence.",
             "Single averages over one uniformly chosen prompt kept for the six questions. Default always uses one particular prompt. Vote takes the most frequent response per question. If several answers tie for first place, use the response from one shared fallback prompt, averaging over all four choices. Fixed always falls back to default. Independent chooses a prompt separately for each question. Vote-Ind uses the vote and breaks ties separately for each question.",
             "![Joint success, unanimity and wrong answers](vote.svg)",
             table(["Practice","Single","Default","Vote","Fixed","Independent","Vote-Ind"],
                   ((a,*(pct(r["scores"][p]["Joint"]["mean"]) for p in score.POLICIES),
                     pct(r["vote-ind"]["mean"])) for a,r in x["arms"].items())),
             "In related, abstention practice included distracting news about the queried role. In unrelated, the same messages were assigned to other roles. Gaps practised abstention without that news. Those arms have twelve lines. Untrained and mix are three-line descriptive controls.",
             "## Eight registered comparisons",CAUTION,
             "Percentage points. The two comparisons between training conditions use Vote on both sides. A lower bound above −5 points in claim 4 allows smaller losses.",
             table(["Claim","Comparison","Difference and 99.375% interval","Verdict"],
                   ((k,title(k),span(v["main"]),v["main"]["verdict"]) for k,v in x["claims"].items())),
             "## If a fallback prompt must be chosen",
             table(["Practice",*d.PROMPTS,"Minimum","Maximum"],fallback_rows(x)),
             "Only a tie for first place can make the fallback matter. Choosing the highest observed entry after evaluation would use the answer key. See the [priority and error tables](details.md#priority-orders) for changes of decision and repeated failures.",
             "## Checks",
             (folder/"audit/compared.md").read_text(encoding="utf-8").strip(),
             f'Two programs agreed on all {total:,} entries. Both reproduced the 840 original E29 line rates. The new reading compared word groups and correct responses in sixty sets drawn from the published archive. No new generations or rental.',
             "[Primary](votes.json) · [Second](second.json) · [Comparison](compare.txt) · [Reading](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Reproduction](../../docs/check.md)",
             "## Forecasts",d.CARD.read_text(encoding="utf-8").split("## Forecasts\n")[1].strip()]
    shared.write(folder/"README.md","\n\n".join(parts)+"\n")
    shared.write(folder/"details.md",details(x))
    shared.write(folder/"vote.svg",plot(x))


if __name__ == "__main__":
    render(Path(sys.argv[1]))
