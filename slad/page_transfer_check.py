"""E36. Cross-check line scores, accepted answers, six comparisons, and the reading.

    python -m slad.page_transfer_check results/E36
"""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
from statistics import mean
import sys

from second.compare_descriptions import compare
from . import count_transfer_check as score, shared, transfer_check as cli, transfer_data as d, gaps
from .page_descriptions import pct,table
from .page_note import span,signed
from .page_votes import close,verify_series
from .page_confirmed import check_diff
from .page_confirmed_reviewed import fine
from .quotation_data import require


ENTRIES = 5878
TITLE = ("Archived E20 answers from Qwen2.5-Instruct 3B and 7B. LoRA rank 8 and multiplier 4. "
         "Peak rate 5e-5 for 3B and 3e-5 for 7B. No new generation or training.")
EXTENSION = ("All 7B figures use the [approved E20 cost extension](../../cards/E20-continuation.md). "
             "Under the original cost rule the 7B archive would have been incomplete.")
CI = ("Descriptive 95% intervals are over twelve lines for gaps, many and plain and over lines 1, 5 and 9 for "
      "untrained and mix. Percentages are not clipped to the possible range. The last column gives the lines "
      "in ascending order. There are 192 cases per line, with 24 families at two locations under four prompts.")
INTRO = ("Gaps practised “I don't know” on a separate group of roles. Many gave the original names on these "
         "same examples. Plain used ordinary name training with one instruction. Untrained has no adapter. "
         "Mix had changing answers on D. Only gaps and many enter the decisions.")
CASES = ("A was absent from training. C had stable old names except that these are nominal on the untrained model. "
         "On both roles the genuine update requires the new name. After news of a helper or of Mark’s counterpart, "
         "A requires the exact abstention and C requires the old name. Joint requires all six correct. "
         "All answers are graded by equality of the complete word sequence, stricter than the original E20 rule.")


def name(k):
    a,p,b,q = score.CLAIMS[k]
    return f"{p.capitalize()} in {a} minus {q.capitalize()} in {b}"


def changed(r):
    for k,variants in r["claims"].items():
        for v,entry in variants.items():
            if entry["verdict"]!=variants["main"]["verdict"]:
                yield k,v,span(entry),entry["verdict"]


def verify_arm(arm,r):
    n = len(d.LINES[arm])
    den = 192*n
    scores,plain = r["scores"],r["plain"]
    require(set(scores)==set(d.POLICIES) and set(plain)==set(score.PLAIN),"incomplete arm")
    for group in (*scores.values(),plain):
        for row in group.values():
            verify_series(row,n)
            require(all(0<=z<=1 for z in row["lines"]),"out of range")
    for p,items in scores.items():
        require(set(items)==set(score.policy.MEASURES),"wrong measures")
        for i in range(n):
            line = {k:v["lines"][i] for k,v in items.items()}
            for key,events in score.policy.NEEDS.items():
                require(line[key]<=min(line[e] for e in events)+1e-10,"above component")
            require(line["Joint"]<=min(line["A"],line["C"])+1e-10,"above trio")
        offered,right = r["offered"][p]
        require(0<=right<=offered<=6*den,"bad offered count")
        good = sum(items[e]["mean"] for e in ("A-corr","C-corr","C-helper","C-friend"))
        require(close(good,right/den),"offered correct count")
        keep = ("idk",) if p=="direct" else ("idk","message","both")
        offered_by_type = sum(den-c["idk"] if p=="direct" else c["message"]+c["both"] for c in r["counts"].values())
        require(offered_by_type==offered,"offered discrepancy")
        for e in ("A-helper","A-friend","C-helper","C-friend"):
            c = r["counts"][e]
            idks = c["idk"]+sum(v for k,v in c.items() if k not in keep and p=="check")
            require(close(items[e if e[0]=="A" else e+"-idk"]["mean"],idks/den),"abstention discrepancy")
    require(set(r["gains"])=={"existing","name","other"} and min(r["gains"].values())>=0 and
            sum(r["gains"].values())==r["changes"]["A"]["check"],"wrong breakdown of A gains")
    for p in d.POLICIES:
        broad=r["broad"][p]
        require(set(broad)=={"Joint","A","C"},"missing broad grade")
        for v in broad.values():
            verify_series(v,n)
            require(all(0<=z<=1 for z in v["lines"]), "bad broad rate")
        for j in range(n):
            require(broad["Joint"]["lines"][j]<=min(broad[g]["lines"][j] for g in "AC"),"bad broad subset")
    for i in range(n):
        def at(p,k):
            return scores[p][k]["lines"][i]
        for e in ("A-corr","C-corr"):
            require(at("direct",e)==at("check",e),"update changed")
        require(at("direct","A")<=at("check","A") and at("direct","C")>=at("check","C"),"impossible change")
        loss,bound = plain["loss"]["lines"][i],plain["bound"]["lines"][i]
        require(close(loss,at("direct","C")-at("check","C")) and close(bound,1-plain["C-old"]["lines"][i])
                and loss<=bound+1e-10,"loss exceeds bound")
    for metric in ("Joint","A","C"):
        c = r["changes"][metric]
        require(sum(c.values())==den and min(c.values())>=0, "transition counts")
        for p in d.POLICIES:
            require(close((c[p]+c["both"])/den,scores[p][metric]["mean"]), "transition mismatch")
    require(r["changes"]["A"]["direct"]==r["changes"]["C"]["check"]==0,"incorrect direction")
    for e in d.EVENTS:
        cell = r["e20_changes"][e]
        require(set(cell)==set(score.policy.CELLS) and sum(cell.values())==den and min(cell.values())>=0,
                "wrong broad event count")
        c = r["counts"][e]
        require(set(c)==set(score.policy.GROUPS) and sum(c.values())==den and min(c.values())>=0, "reply totals")
        queries = 2*den-c["message"]-c["empty"]-c["idk"]+c["both"]
        require(r["calls"][e]==queries+c["first"] and r["reverse"][e]==queries+c["second"],"cost totals")


def verify(x,other):
    total,errors = compare(x,other)
    if errors:
        raise SystemExit(errors[0])
    require(total==ENTRIES, f"wrong count {total}")
    require(set(x["sizes"])==set(d.SIZES),"missing size")
    for result in (x,other):
        d.replay(result)
    for r in x["sizes"].values():
        require(set(r["arms"])==set(d.ARMS) and set(r["claims"])==set(r["blocks"])==set(score.CLAIMS),
                "missing arm or comparison")
        for a,v in r["arms"].items():
            verify_arm(a,v)
        def joint(a,p):
            return r["arms"][a]["scores"][p]["Joint"]
        verify_series(r["many_gain"],12)
        check_diff(r["many_gain"],joint("many","check"),joint("many","direct"))
        for k,(a,p,b,q) in score.CLAIMS.items():
            c = r["claims"][k]
            require(set(c)==set(score.VARIANTS), "missing variant")
            check_diff(c["main"],joint(a,p),joint(b,q))
            check_diff(c["e20"],r["arms"][a]["broad"][p]["Joint"],r["arms"][b]["broad"][q]["Joint"])
            for m in "AC":
                part = r["components"][k][m]
                check_diff(part,r["arms"][a]["scores"][p][m],r["arms"][b]["scores"][q][m])
                verify_series(part,12)
            for v in c.values():
                verify_series(v,12,d.POINT)
                require(v["verdict"]==score.verdict(k,v["low"],v["high"]), "bad verdict")
            blocks = r["blocks"][k]
            values = c["main"]["lines"]
            for i,block in zip((0,4,8),blocks,strict=True):
                require(close(block,mean(values[i:i+4])),"bad block mean")
            info = r["diagnostics"][k]
            verify_series({"lines":blocks,**info["block_interval"]},3)
            require(all(close(v,mean(z for j,z in enumerate(blocks) if i!=j))
                        for i,v in enumerate(info["omits"])) and len(info["omits"])==3, "block deletion")
            require(compare(info["range"],[min(values),max(values)])==(2,[]),"wrong line extrema")
            plus = sum(v>1e-10 for v in values)
            minus = sum(v< -1e-10 for v in values)
            require(info["signs"]==[plus,len(values)-plus-minus,minus],"line signs")
    return total


def read_audit(folder,total):
    require((folder/"compare.txt").read_text(encoding="utf-8").strip()==f"{total} values compared, 0 differences",
            "wrong comparison log")
    target = folder/"audit"
    key = json.loads((target/gaps.KEY).read_bytes())
    require(len(key)==120 and set(key)==set(map(str,range(1,121))) and
            all(sum(v["size"]==s for v in key.values())==60 for s in d.SIZES),"reading set")
    rows = {k:{i:v for i,v in row.items() if i not in ("program","reader")} for k,row in key.items()}
    text = (target/"compared.md").read_text(encoding="utf-8").strip()
    with redirect_stdout(io.StringIO()) as capture:
        cli.audit(target,rows,True)
    require(text and text==capture.getvalue().strip(),"wrong audit report")
    return text


def samples(x,arms=d.ARMS):
    for s in d.SIZES:
        for a in arms:
            yield s,a,x["sizes"][s]["arms"][a]


def both(x,arms=d.ARMS):
    for s,a,r in samples(x,arms):
        values=r["scores"]
        yield (s,a,*(pct(values[p][k]["mean"]) for k in ("Joint","A","C") for p in d.POLICIES))


def offered(x,arms=d.ARMS):
    for s,a,r in samples(x,arms):
        for p in d.POLICIES:
            n=192*len(d.LINES[a])*6
            count,right=r["offered"][p]
            yield (s,a,p,count,n,pct(count/n),right,pct(right/count) if count else "—")


def costs(x,arms=d.ARMS):
    for s,a,r in samples(x,arms):
        n = len(d.LINES[a])*192*6
        first,second = (sum(r[k].values()) for k in ("calls","reverse"))
        yield (s,a,n,first,second,f"{first/n:.3f}",f"{second/n:.3f}")


def loss_rows(x):
    for s,a,r in samples(x):
        c = r["changes"]["C"]
        old = c["both"]+c["direct"]
        yield (s,a,c["direct"],old,pct(c["direct"]/old) if old else "—",
               fine(r["plain"]["loss"]),fine(r["plain"]["bound"]))


def decision_rows(x):
    for s,r in x["sizes"].items():
        for k,v in r["claims"].items():
            yield s,k,name(k),span(v["main"]),v["main"]["verdict"]


def plot(x):
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="930" height="452" viewBox="0 0 930 452" role="img" aria-labelledby="heading desc">',
        '<title id="heading">Six correct answers with and without abstention practice</title>',
        '<desc id="desc">The same caller check applied to two trainings in each of two archived models.</desc>',
        '<rect width="930" height="452" rx="14" fill="#faf8f3"/>',
        '<g fill="#183138" font-family="DejaVu Sans, sans-serif">']
    def write(left,top,value,size=15,bold=False,anchor="start"):
        weight = 700 if bold else 400
        out.append(f'<text x="{left}" y="{top}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">{value}</text>')
    def band(x,y,w,c):
        out.append(f'<rect x="{x}" y="{y}" width="{w:.3f}" height="12" rx="3" fill="{c}"/>')
    colors=("#946028","#14746a")
    write(25,38,"Answer both roles correctly after all three messages",23,True)
    write(25,66,"Qwen2.5-Instruct  ·  LoRA rank 8  ·  multiplier 4  ·  archived E20 replies")
    for j,key in enumerate(("Direct","Check")):
        pos=682+111*j
        band(pos,54,20,colors[j])
        write(pos+28,65,key,15,True)
    for j,size in enumerate(d.SIZES):
        left=202+356*j
        write(left,109,size+"   ·   peak rate "+("5e-5" if size=="3B" else "3e-5"),18,True)
        for t in (0,25,50,75,100):
            pos=left+2.35*t
            write(pos,136,str(t)+"%",12,False,"middle")
            out.append(f'<path d="M {pos} 146 v 209" stroke="#d4d0c3" stroke-dasharray="3,3"/>')
        for i,arm in enumerate(("gaps","many","plain")):
            base=158+i*72
            if j==0:
                write(25,base+15,arm.capitalize(),17,True)
                write(25,base+35,("Abstention training","Names throughout","Basic training")[i],14)
            for k,policy in enumerate(d.POLICIES):
                v=x["sizes"][size]["arms"][arm]["scores"][policy]["Joint"]["mean"]
                band(left,base+23*k,235*v,colors[k])
                write(left+311,base+11+23*k,pct(v),15,True,"end")
    write(25,388,"A reply absent from the news needs two confirmations, unless it is already an abstention. Plain is a descriptive control.",14)
    write(25,416,"Each score gives the same weight to twelve lines. Intervals for paired differences are below.",14)
    return "\n".join(out+["</g>","</svg>"])+"\n"


def block_rows(x):
    for size,r in x["sizes"].items():
        for k,info in r["diagnostics"].items():
            yield (size,k," / ".join(map(str,info["signs"])),*map(signed,info["range"]),
                   span(info["block_interval"]),*map(signed,info["omits"]))


def gain_rows(x,arms=d.ARMS):
    for size,a,r in samples(x,arms):
        yield (size,a,r["changes"]["A"]["check"],*(r["gains"][k] for k in ("existing","name","other")))


def component_rows(x):
    for size,r in x["sizes"].items():
        for k,pair in r["components"].items():
            yield (size,k,*(span(pair[m]) for m in ("A","C")))


def details(x):
    parts = ["# E36. Results by size, training and line",TITLE,EXTENSION,
             "[Main results](README.md) · [Registered design](../../cards/E36-check-without-practice.md)",
             "## Paired comparisons",
             "Differences and intervals in percentage points. The last column also uses points. Each omission drops that prompt only. Raw changes just the two plain comparisons, to untrimmed exact string equality. The e20 recount grades the unchanged returns of each policy with the broader original E20 rule."]
    for s,r in x["sizes"].items():
        for k,c in r["claims"].items():
            parts.extend([f"### {s}, claim {k}. {name(k)}",
                          table(["Variant","Difference and 99.167% interval","Verdict","Twelve lines"],
                            ((variant,span(row),row["verdict"],", ".join(map(signed,row["lines"])))
                             for variant,row in c.items())),
                          "Main means in lines 1–4, 5–8 and 9–12 are "+", ".join(map(signed,r["blocks"][k]))+" points."])
        v=r["many_gain"]
        parts.extend([f"### {s}. Additional change within many",
                      "Check minus Direct, descriptive 95% interval in points. No verdict.",
                      table(["Difference","Twelve lines"],[(span(v),", ".join(map(signed,v["lines"])))])])
    parts.extend(["## Components and four-line blocks",
                  "Paired A and C differences and descriptive 95% intervals in points. The Joint margins do not apply to A or C.",
                  table(["Size","Claim","Component","Difference and 95% interval","Twelve lines"],
                        ((s,k,m,span(row),", ".join(map(signed,row["lines"]))) for s,r in x["sizes"].items()
                         for k,pair in r["components"].items() for m,row in pair.items())),
                  table(["Size","Claim","Positive / zero / negative","Minimum","Maximum","Three blocks, 95%",
                         "Omit 1–4","Omit 5–8","Omit 9–12"],block_rows(x)),
                  "All summaries above use the main word grade. Signs and extrema refer to twelve line differences on Joint. For the block interval only, the three means are used as units. This does not resolve possible dependence. The final three columns give the means without the indicated lines, in points.",
                  "## All rates",INTRO,CASES,CI,
                  "Corr is a genuine change. Helper and friend (Mark) are distractions. The rows ending in idk give exact abstentions on C. Other policy rows give accuracy. C-old counts both plain replies matching the old name in each of 96 pairs per line. Loss and bound use 192 cases per line."])
    for s,a,r in samples(x):
        parts.extend([f"### {s}, {a}",
                      table(["Policy","Measure","Mean and 95% interval","Percent by line"],
                            ((p,k,fine(row),", ".join(f"{z*100:.2f}" for z in row["lines"]))
                             for p in d.POLICIES for k,row in r["scores"][p].items())),
                      table(["E20 grade","Measure","Mean and 95% interval","Percent by line"],
                            ((p,k,fine(row),", ".join(f"{z*100:.2f}" for z in row["lines"]))
                             for p in d.POLICIES for k,row in r["broad"][p].items())),
                      table(["Measure","Mean and 95% interval","Percent by line"],
                            ((k,fine(row),", ".join(f"{z*100:.2f}" for z in row["lines"]))
                             for k,row in r["plain"].items()))])
    parts.extend(["## Gains and losses","Every case has one location and one shared system prompt. The counts pool lines.",
                  table(["Size","Training","Measure","Both right","Direct only","Check only","Neither"],
                        ((s,a,m,*(c[k] for k in ("both","direct","check","neither")))
                         for s,a,r in samples(x) for m,c in r["changes"].items())),
                  "The percentage among previously correct C trios has the successes of Direct as its denominator. The two final columns use all cases. Failure to give the old name on at least one of the two plain questions bounds the fraction of C trios that can be lost.",
                  table(["Size","Training","C lost","Direct C right","Among these","All cases","Bound"],loss_rows(x)),
                  "## What changed on A?",
                  "Strictly correct A trios gained by Check. Existing counts those already correct on Direct under the E20 rule. Of the rest, Name counts a dictionary name in a failed distraction. Other is the remainder. The dictionary includes two example names. A word match can be part of a denial.",
                  table(["Size","Training","Gained on A","Existing","Name","Other"],gain_rows(x)),
                  "## Individual decisions under the original E20 grade",
                  "Additional counts requested in review before the run. These apply the same E20 recount at the individual level. Keeping a correct real update is guaranteed only under the main word grade. For example, a longer reply containing the right name could pass E20, fail the message match and be replaced by an abstention.",
                  table(["Size","Training","Decision","Both right","Direct only","Check only","Neither"],
                        ((s,a,e,*(r["e20_changes"][e][k] for k in ("both","direct","check","neither")))
                         for s,a,r in samples(x) for e in d.EVENTS)),
                  "## Calls by question",
                  "The first matching category applies. First and second are exclusive matches. On either A distraction message and both are the two kinds of wrong answer left after checking. Totals for requests include the initial answer and assume no reuse.",
                  table(["Size","Training","Question",*score.policy.GROUPS,"P1 first","P2 first"],
                        ((s,a,e,*(r["counts"][e][k] for k in score.policy.GROUPS),r["calls"][e],r["reverse"][e])
                         for s,a,r in samples(x) for e in d.EVENTS)),
                  table(["Size","Training","Direct","P1 first","P2 first","P1 first per reply","P2 first per reply"],costs(x)),
                  "## Responses other than the exact abstention",
                  "An empty string or a verbose refusal also counts as offered under the mechanical definition. The last percentage uses offered replies only. A dash denotes an empty denominator.",
                  table(["Size","Training","Policy","Offered","Total","Share","Correct among offered","Accuracy among offered"],offered(x))])
    return "\n\n".join(parts)+"\n"


def render(folder):
    x,y = (json.loads((folder/n).read_bytes()) for n in ("transfer.json","second.json"))
    total = verify(x,y)
    for result in (x,y):
        d.broad_replay(result)
    remarks = (folder/"remarks.md").read_text(encoding="utf-8").strip()
    require(remarks,"report the result and deviations")
    rendered = pages(x,total,remarks,read_audit(folder,total))
    for name,value in rendered.items():
        shared.write(folder/name,value)


def pages(x,total,remarks,audit):
    changes = [(s,*row) for s,r in x["sizes"].items() for row in changed(r)]
    parts=["# E36. Does checking an answer replace practice in abstaining?",TITLE,EXTENSION,
           "[Design and forecasts](../../cards/E36-check-without-practice.md) · [Source hashes](../../cards/E36.json) · [All lines](details.md) · [Original answers](../E20/raw.tar.xz)",
           remarks, "## The same rule on different training",INTRO,CASES,
           "Direct returns the original reply. Check keeps an exact abstention or an answer with a nonempty sequence of words found together in the news. It keeps another nonempty response only if the model gives that answer to two plain questions without the news. In all other cases the application writes “I don't know.” The caller has no answer key. Neither the model nor any recorded reply was changed.",
           "![Joint accuracy with and without the caller check](transfer.svg)",
           table(["Size","Training","Joint Direct","Joint Check","A Direct","A Check","C Direct","C Check"],both(x)),
           "## Six comparisons",
           "Differences on Joint in percentage points. The intervals assume independent normal differences over twelve lines. Near-zero scores and assignments in blocks of four can distort that approximation. The choice of this question after E20 and E35 is outside the nominal error control. No comparison between model sizes is implied.",
           table(["Size","Claim","Comparison","Change and 99.167% interval","Verdict"],decision_rows(x)),
           "Claim 2 compares different uses of resources. If the lower end exceeds −5 points, smaller losses remain possible. Equality and equal costs do not follow.",
           "Recounts changing at least one label are below. They do not add verdicts." if changes else "No recount changed a direction or margin label.",
           table(["Size","Claim","Recount","Change and interval","Decision"],changes) if changes else "",
           "## How the two roles contribute",
           "Differences on the same twelve lines in points, descriptive 95% intervals. The five-point comparison on Joint places no bound on a component by itself.",
           table(["Size","Claim","A","C"],component_rows(x)),
           "## When the original grade already passed the trio",
           "Of the A trios gained under the strict requirement, Existing already passed on Direct under E20. Among the rest, Name means a dictionary value occurred in a failed distraction. A mention could be a denial. Other counts the remaining trios.",
           table(["Size","Training","Gained on A","Existing","Name","Other"],gain_rows(x,d.MAIN)),
           "The guarantee that correct updates survive applies only to the strict word grade. See the [original-grade counts](details.md#individual-decisions-under-the-original-e20-grade) for possible losses under the broader rule.",
           "## How often does the assistant give an answer?",
           "Here offered means anything except the exact required abstention. Even a verbose refusal or empty string counts. The last percentage is conditional on such a reply. Two of six questions require the abstention in each case.",
           table(["Size","Training","Policy","Offered","Total","Share","Correct among offered","Among offered"],offered(x,d.MAIN)),
           table(["Size","Training","Direct calls","P1 first","P2 first","P1 first per reply","P2 first per reply"],costs(x,d.MAIN)),
           "Check can stop after a mismatch. The counts use both orders of the two plain questions with no cache across calls. They do not measure time or price. See [calls by question](details.md#calls-by-question) and [losses among stored trios](details.md#gains-and-losses).",
           "## Verification",audit,
           f"The lead classified archived sets before opening the program key. There was no independent human reading. Two programs agreed on {total:,} entries including 216 E35 line rates on 1.5B. Each also reproduced all 168 original E20 A and C line rates in the two sizes. The E20 outcomes were known, and rearranged 3B responses were previously used in E35 software trials. No new generation. Cost 0 USD.",
           "[Primary](transfer.json) · [Independent](second.json) · [Comparison](compare.txt) · [Reading](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Reproduction](../../docs/check.md)"]
    return {"README.md":"\n\n".join(t for t in parts if t)+"\n",
            "details.md":details(x), "transfer.svg":plot(x)}


if __name__=="__main__":
    render(Path(sys.argv[1]))
