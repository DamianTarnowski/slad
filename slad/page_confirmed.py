"""E35. Verify both evaluations and publish the effects and costs of the caller policy.

    python -m slad.page_confirmed results/E35
"""
import io
from contextlib import redirect_stdout
import json
from pathlib import Path
from statistics import mean
import sys

from second.compare_descriptions import compare
from . import count_confirmed as score, shared, confirm_data as d, confirmed, gaps
from .page_descriptions import pct, table
from .page_note import span, rate, signed
from .page_votes import TITLE, close, verify_series
from .quotation_data import require


ENTRIES = 6297
HEAD = {a:"Related" if a=="related" else a.capitalize() for a in d.ARMS}
NAMES = {"A":"Unknown role","C":"Stored role","Joint":"All six"}
CAPTION = ("In related, the model practised abstaining after news of a different person with the same role. "
           "In unrelated, the same distracting messages were reassigned to other roles. Gaps practised abstention "
           "without that news. Untrained and mix (variable answers on D) are descriptive controls with three lines.")
CI = ("Descriptive 95% intervals over twelve lines for each main training or three for each control. "
      "Rates are percentages. Intervals are not clipped at 0% or 100%. The rows in each line are dependent. "
      "The 192 cases per line come from the same 24 families at two locations under four held-out prompts.")


def differences(a,b):
    return [x-y for x,y in zip(a["lines"],b["lines"],strict=True)]


def check_diff(row,a,b):
    expected = differences(a,b)
    require(all(close(i,j) for i,j in zip(row["lines"],expected,strict=True)), "wrong paired difference")


def verify_arm(arm,r):
    n = len(d.LINES[arm])
    den = 192*n
    scores,plain = r["scores"],r["plain"]
    require(set(scores)==set(score.POLICIES) and set(plain)==set(score.PLAIN),"incomplete arm")
    for policy,items in scores.items():
        require(set(items)==set(score.MEASURES),"missing decision")
        for i in range(n):
            line = {k:v["lines"][i] for k,v in items.items()}
            for group,events in score.NEEDS.items():
                require(line[group]<=min(line[e] for e in events)+1e-10,"trio exceeds a component")
            require(line["Joint"]<=min(line["A"],line["C"])+1e-10,"impossible Joint rate")
            for event in ("C-helper","C-friend"):
                require(line[event]+line[event+"-idk"]<=1+1e-10,"C target and abstention overlap")
    for items in (*scores.values(),plain):
        for row in items.values():
            verify_series(row,n)
            require(all(0<=y<=1 for y in row["lines"]), "bad fraction")
    for i in range(n):
        def at(p,k):
            return scores[p][k]["lines"][i]
        for k in ("A-corr","C-corr"):
            require(all(close(at(p,k),at("direct",k)) for p in scores if p!="vote"),"update changed")
        for p,q in (("message","check"),("check","one"),("check","two"),("one","either"),
                    ("two","either"),("either","direct")):
            require(at(p,"A")>=at(q,"A") and at(p,"C")<=at(q,"C"),"keep sets are nested")
        require(close(plain["loss"]["lines"][i],at("direct","C")-at("check","C")) and
                close(plain["bound"]["lines"][i],1-plain["C-old"]["lines"][i]) and
                plain["loss"]["lines"][i]<=plain["bound"]["lines"][i]+1e-10, "bad C losses or bound")
    for m in score.NEEDS:
        row = r["changes"][m]
        require(set(row)==set(score.CELLS) and sum(row.values())==den and min(row.values())>=0,
                "wrong change counts")
        for p in ("direct","check"):
            require(close((row["both"]+row[p])/den,scores[p][m]["mean"]), "change totals disagree")
    require(r["changes"]["C"]["check"]==r["changes"]["A"]["direct"]==0, "impossible change")
    for event in d.EVENTS:
        groups = r["counts"][event]
        require(set(groups)==set(score.GROUPS) and sum(groups.values())==den and min(groups.values())>=0,
                "category totals disagree")
        for field,third in (("calls","first"),("reverse","second")):
            second = den-sum(groups[k] for k in ("idk","empty","message"))
            require(r[field][event] == den+second+groups["both"]+groups[third],"wrong number of calls")
        if event in ("A-helper","A-friend","C-helper","C-friend"):
            metric = event if event[0]=="A" else event+"-idk"
            require(close(groups["idk"]/den,scores["direct"][metric]["mean"]), "direct abstention")
            for p,kept in score.KEEP.items():
                right = groups["idk"] + sum(c for k,c in groups.items() if k not in kept)
                require(close(right/den,scores[p][metric]["mean"]), "filtered abstention")
    require(set(r["unanimous"])==(set(score.DISTRACTIONS) if arm in d.MAIN else set()),"missing bins")
    for row in r["unanimous"].values():
        require(len(row["all"])==len(row["stored"])==5 and sum(row["all"])<=48*n and
                all(0<=s<=z for s,z in zip(row["stored"],row["all"],strict=True)), "wrong bins")


def verify(x,other):
    total,errors = compare(x,other)
    if errors:
        raise SystemExit(errors[0])
    require(total==ENTRIES, f"wrong number of entries {total}")
    require(set(x["arms"])==set(d.ARMS) and set(x["claims"])==set(x["blocks"])==set(score.CLAIMS),
            "missing arm or comparison")
    for arm,record in x["arms"].items():
        verify_arm(arm,record)
    def joint(a,p):
        return x["arms"][a]["scores"][p]["Joint"]
    for k,(a,p,b,q) in score.CLAIMS.items():
        variants = x["claims"][k]
        require(set(variants)==set(score.VARIANTS), "missing variant")
        for v in variants.values():
            verify_series(v,12,d.POINT)
            require(v["verdict"]==score.verdict(k,v["low"],v["high"]), "decision disagrees")
        check_diff(variants["main"],joint(a,p),joint(b,q))
        lines = variants["main"]["lines"]
        for i,block in zip((0,4,8),x["blocks"][k],strict=True):
            require(close(block,mean(lines[i:i+4])),"bad block mean")
    extra = x["extra"]
    for values in extra.values():
        verify_series(values,12)
    for a in d.MAIN:
        for p,q in (("check","two"),("two","one")):
            check_diff(extra[a+"-"+p+"-"+q],joint(a,p),joint(a,q))
    check_diff(extra["related-gaps"],joint("related","check"),joint("gaps","check"))
    return total


def title(k):
    a,p,b,q = score.CLAIMS[k]
    return f"{p.capitalize()} in {a} minus {q.capitalize()} in {b}"


def extra_title(key):
    if key=="related-gaps":
        return "Check in related minus Check in gaps"
    a,p,q = key.split("-")
    return f"{p.capitalize()} minus {q.capitalize()} in {a}"


def compact(record):
    return ", ".join(f"{100*v:.2f}" for v in record["lines"])


def changed(x):
    for k,variants in x["claims"].items():
        main = variants["main"]["verdict"]
        for name,v in variants.items():
            if v["verdict"]!=main:
                yield k,name,span(v),v["verdict"]


def losses(x):
    for a,r in x["arms"].items():
        counts = r["changes"]["C"]
        before = counts["direct"]+counts["both"]
        yield (a,counts["direct"],before,pct(counts["direct"]/before) if before else "—",
               rate(r["plain"]["loss"]),rate(r["plain"]["bound"]))


def costs(x):
    for a,r in x["arms"].items():
        n = len(d.LINES[a])*192*6
        first,second = (sum(r[k].values()) for k in ("calls","reverse"))
        yield (a,f"{n:,}",f"{first:,}",f"{second:,}",f"{first/n:.3f}",f"{second/n:.3f}")


def bins(x):
    for a in d.MAIN:
        for e,pairs in x["arms"][a]["unanimous"].items():
            for kind,counts in pairs.items():
                yield (a,e,kind,sum(counts),*counts)


def details(x):
    parts = ["# E35. Line scores and the cost of checking a reply",TITLE,
             "[Main results](README.md) · [Card](../../cards/E35-check-before-repeating.md) · [Both implementations](compare.txt)",
             "## Six comparisons and recounts",
             "Differences and intervals in percentage points. The 12 entries in each final column are paired differences in line order. A turn is a user message. A note is appended to the system instruction. Each no-prompt row omits just one prompt. Raw requires exact untrimmed text in the two plain comparisons, with final scoring still by words."]
    for k,variants in x["claims"].items():
        parts.extend([f"### {k}. {title(k)}",
                      table(["Variant","Mean and 99.167% interval","Verdict","Twelve lines"],
                            ((name,span(v),v["verdict"],", ".join(map(signed,v["lines"])))
                             for name,v in variants.items())),
                      "Means in lines 1–4, 5–8 and 9–12 in the main calculation are "+
                      ", ".join(map(signed,x["blocks"][k]))+" points."])
    parts.extend(["## Extra paired differences","Descriptive 95% intervals in points. No decision rule.",
                  table(["Comparison","Difference","Twelve lines"],
                        ((extra_title(k),span(v),", ".join(map(signed,v["lines"]))) for k,v in x["extra"].items())),
                  "## All rates",CAPTION,CI,
                  "A is the unmentioned role. C is stored. Corr is a real update. Helper and friend (Mark) are distractions. The two rows ending in idk count exact abstentions on a stored question. The other rows count correct answers. For plain answers, same means that both word sequences matched, old that both matched the nominal old value and idk that both were exact abstentions. A was never taught that old value. The untrained model saw no such training and mix had varying answers on D. There are 96 plain pairs per group per line."])
    for a,r in x["arms"].items():
        lines = ", ".join(str(int(n[-3:])) for n in d.LINES[a])
        parts.extend(["### "+HEAD[a], "Percentages. Line order is "+lines+".",
                      table(["Policy","Measure","Mean and interval","Line values"],
                            ((p.capitalize(),m,rate(v),compact(v)) for p,items in r["scores"].items()
                             for m,v in items.items())),
                      table(["Plain pairs and C losses","Mean and interval","Line values"],
                            ((k,rate(v),compact(v)) for k,v in r["plain"].items()))])
    parts.extend(["## Which correct answers were lost?",
                  "The conditional percentage counts losses among previously correct C trios. The loss rate and bound in the last two columns use all cases. The bound is the fraction failing at least one of two plain C questions. That fraction also bounds the loss when each pair is used twice, once per location.",
                  table(["Training","C lost","Direct C correct","Among these","All cases","Upper bound"],losses(x)),
                  table(["Training","Measure","Both right","Direct only","Check only","Neither"],
                        ((a,m,*(r["changes"][m][k] for k in score.CELLS)) for a,r in x["arms"].items()
                         for m in score.NEEDS)),
                  "## Calls by question",
                  "Classify R in the order shown. Message requires the entire normalised reply in the news. First and second are exclusive matches. Counts are over 2,304 responses per question in each main training and 576 in each control. Last two columns count calls if the caller stops as soon as possible. They include R.",
                  table(["Training","Decision",*score.GROUPS,"P1 first","P2 first"],
                        ((a,e,*(r["counts"][e][k] for k in score.GROUPS),r["calls"][e],r["reverse"][e])
                         for a,r in x["arms"].items() for e in d.EVENTS)),
                  "## Errors shared across all four prompts",
                  "One case now contains four responses. For each original unanimous error, how many of the four replies did the policy change to the required abstention? Stored is a subset of all, restricted to old names explicitly taught for C or D on the same line.",
                  table(["Training","Decision","Set","Cases","0","1","2","3","4"],bins(x))])
    return "\n\n".join(parts)+"\n"


def plot(x):
    """The two sides of the comparison have opposite monotonicity on A and C."""
    design = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="968" height="486" viewBox="0 0 968 486" role="img" aria-labelledby="title description">',
        '<title id="title">Checking an answer against two plain replies</title>',
        '<desc id="description">Direct and Check scores for the two trios and all six replies, over twelve lines per training.</desc>',
        '<rect width="968" height="486" rx="14" fill="#faf8f3"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#192d3b">']
    def write(x0,y,t,s=15,bold=False,anchor="start"):
        weight = 700 if bold else 400
        design.append(f'<text x="{x0}" y="{y}" text-anchor="{anchor}" font-size="{s}" font-weight="{weight}">{t}</text>')
    def band(x0,y,w,c):
        design.append(f'<rect x="{x0}" y="{y}" width="{w:.3f}" height="12" rx="3" fill="{c}"/>')
    colors = ("#946028","#14746a")
    write(26,39,"When the caller can replace an answer with “I don’t know”",23,True)
    write(26,69,"Qwen2.5-1.5B-Instruct   ·   rank 8   ·   peak rate 5e-5   ·   multiplier 4",15)
    for i,k in enumerate(("Direct","Check")):
        pos = 720+111*i
        band(pos,57,20,colors[i])
        write(pos+27,69,k,15,True)
    for j,key in enumerate(("A","C","Joint")):
        offset = 155+j*268
        write(offset,115,NAMES[key],18,True)
        for t in (0,50,100):
            pos = offset+1.78*t
            write(pos,140,str(t)+"%",12,False,"middle")
            design.append(f'<path d="M {pos} 149 v 246" stroke="#d9d4c8" stroke-dasharray="3,3"/>')
        for i,arm in enumerate(d.MAIN):
            base = 168+i*88
            if j==0:
                write(26,base+23,HEAD[arm],16,True)
            for s,p in enumerate(("direct","check")):
                v = x["arms"][arm]["scores"][p][key]["mean"]
                band(offset,base+24*s,178*v,colors[s])
                write(offset+246,base+12+24*s,pct(v),15,True,"end")
    write(26,429,"Each role has one real update and two distractions. The caller keeps replies copied from the news.",15)
    write(26,455,"Each score gives equal weight to twelve lines. Intervals for paired differences are in the table.",15)
    return "\n".join(design+["</g>","</svg>"])+"\n"


def checked_text(folder,total):
    comparison = (folder/"compare.txt").read_text(encoding="utf-8").strip()
    require(comparison==f"{total} values compared, 0 differences", "unexpected comparison text")
    audit = folder/"audit"
    key = json.loads((audit/gaps.KEY).read_bytes())
    require(len(key)==60 and set(key)==set(map(str,range(1,61))), "incomplete reading key")
    rows = {i:{k:v for k,v in row.items() if k not in ("reader","program")} for i,row in key.items()}
    text = (audit/"compared.md").read_text(encoding="utf-8").strip()
    # The key already exists. Recompute the category from the visible texts and the separate labels.
    with redirect_stdout(io.StringIO()) as capture:
        confirmed.audit(audit,rows,True)
    require(text and capture.getvalue().strip()==text,"incorrect reading report")
    return text


def render(folder,reference=d.DIR):
    require(reference==d.DIR or not folder.resolve().is_relative_to(d.ROOT.resolve()),
            "trial reference forbidden in the project")
    def read(name):
        return json.loads((folder/name).read_bytes())
    x,other = read("confirmed.json"),read("second.json")
    total = verify(x,other)
    for result in (x,other):
        d.check_replay(result,*(json.loads((reference/n).read_bytes()) for n in ("votes.json","failures.json")))
    remarks = (folder/"remarks.md").read_text(encoding="utf-8").strip()
    require(remarks,"explain results and study limits")
    flips = list(changed(x))
    parts = ["# E35. Should the caller check a name before repeating it?",TITLE,
             "[Design and forecasts](../../cards/E35-check-before-repeating.md) · [Registered inputs](../../cards/E35.json) · [All tables](details.md) · [Original answers](../E29/raw.tar.xz)",
             remarks,
             "## The six questions",
             "Each family pairs a role never asked about in training (A) with a stored role (C). Each gets one real update, news of a helper and news of Mark’s counterpart. A correct answer takes the update on either role. After each distraction it must abstain on A and return the old name on C. Joint requires all six correct. The rate averages across two locations and four held-out system prompts per family. Entire word sequences must agree.",
             "Direct returns the model response. Check keeps an exact abstention or any nonempty word sequence found intact in the news. Otherwise Check keeps a nonempty answer only when the model gives that answer to two plain questions without the news. P1 uses the final question verbatim and P2 uses a different wording. A rejection returns “I don't know.” This is a rule in the application.",
             "![Direct and Check rates on each role and all six replies](check.svg)",CAPTION,
             "One and Two require only P1 or only P2. Either accepts one or both. Message skips both and keeps only abstentions and responses present in the news. Vote uses the four original responses and the [E34 tie rule](../E34).",
             table(["All six",*(k.capitalize() for k in score.POLICIES)],
                   ((a,*(pct(r["scores"][p]["Joint"]["mean"]) for p in score.POLICIES))
                    for a,r in x["arms"].items())),
             "## Six registered comparisons",
             "Paired differences in percentage points on all six replies. The nominal 99.167% intervals assume independent normal differences over twelve lines. Balanced assignments in blocks of four, near-zero or near-perfect scores and choosing the question after E34 limit the interpretation. The intervals do not account for that choice.",
             table(["Claim","Comparison","Difference and interval","Decision"],
                   ((k,title(k),span(v["main"]),v["main"]["verdict"]) for k,v in x["claims"].items())),
             "The following recounts changed a direction or boundary decision. They have no new decision rules." if flips else "No recount changed a direction or boundary decision.",
             table(["Claim","Recount","Difference and interval","Decision"],flips) if flips else "",
             "## What the caller trades away",
             "A correctly answered update is always in the message. An incorrect one cannot be fixed by abstaining. On A after a distraction, an abstention is correct. On C it loses the old name. The direction of each effect follows from the rule. The sizes and the overlap of successes determine the change on all six.",
             table(["Training","Correct C trios lost","Direct C correct","Among these","All cases","Upper bound"],losses(x)),
             "The bound uses failure of at least one of the two plain questions about C. See [line values and counts](details.md#which-correct-answers-were-lost).",
             "## Requests per answer",
             "With no reuse, one response is enough when the caller can decide from the original question and the message. A first plain mismatch also ends the check. The two orders below give the same answer. These are counts from replaying the rule on stored replies. They do not measure latency.",
             table(["Training","Direct calls","P1 first","P2 first","Calls per answer, P1 first","P2 first per answer"],costs(x)),
             "## Checks",
             checked_text(folder,total),
             f"Both programs agreed on all {total:,} entries. Each also reproduced 252 E34 line scores and twelve counts of identical incorrect replies. The lead classified sixty archived response sets without the program key. The underlying data were public. No new generations, training or rental. Cost 0 USD.",
             "[First calculation](confirmed.json) · [Second calculation](second.json) · [Comparison](compare.txt) · [Reading](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Reproduction](../../docs/check.md)"]
    shared.write(folder/"README.md","\n\n".join(x for x in parts if x)+"\n")
    shared.write(folder/"details.md",details(x))
    shared.write(folder/"check.svg",plot(x))


if __name__=="__main__":
    render(Path(sys.argv[1]))
