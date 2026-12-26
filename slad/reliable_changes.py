"""Descriptive checks after E33. Which of the same targets passed in both trainings?

    python -m slad.reliable_changes DATA RAW

No new decisions. Score each set again from individual replies with both graders.
"""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
from statistics import mean
import sys

from second.descriptions import grade
from second.compare_descriptions import compare
from . import count_descriptions as original, reliable_data as d, tasks
from .page_descriptions import table
from .quotation_data import require


DEST = d.ROOT/"results/E33"
CATEGORIES = ("both","earlier","expanded","neither")


def match_targets(data, n):
    def lookup(arm):
        return {f["slot"]:(f["old"],f["new"]) for f in d.targets(data,arm,n)}
    require(lookup("when") == lookup("match"), "different name assignments")


def uppercase_body(text):
    before, after = tasks.split(text)
    return ("" if before is None else before+":") + after.upper()


def capitals_check(data, answers, size, arm, n, rescued=None):
    """Both initials and both sentences right, but one or both capitals missed in Ww."""
    result = Counter()
    for f in d.targets(data,arm,n):
        if not d.source.eligible(f,"letter"):
            continue
        result["n"] += 1

        def failures(task, upper=False):
            failed = set()
            for key, name, side in (("words-own","new","X"), ("words-other","old","S")):
                text = answers[size,arm,n,key][f"{key}/{task}/{f['slot']}"]
                if upper:
                    text = uppercase_body(text)
                label = grade(text,f[name],task)
                require(original.LABEL[original.grade(text,f[name],task)] == label, "capital grades disagree")
                if label != "exact" and not (side == "S" and label == "forgiven"):
                    failed.add(side)
            return failed

        if failures("letter") or failures("gap"):
            continue
        before, after = failures("capitals"), failures("capitals",True)
        require(after <= before, "uppercasing lost an originally right result")
        if not before:
            result["original"] += 1
            continue
        group = "both" if len(before) == 2 else next(iter(before))
        result["failed"] += 1
        result["failed-"+group] += 1
        result["passed"] += not after
        result["passed-"+group] += not after
        if not after and rescued is not None:
            rescued.add((n,f["slot"]))
    return result

def success(data, answers, size, arm, line):
    """Return one value per role, or None for a tied initial. Check all eighteen individual labels."""
    result = {}
    for f in d.targets(data,arm,line):
        slot = f["slot"]
        if not d.source.eligible(f,"letter"):
            result[slot] = None
            continue
        flags = []
        for key in d.LISTS:
            update = key in d.source.OWN
            expected = f["new" if update else "old"]
            for task in d.TASKS:
                text = answers[size,arm,line,key][f"{key}/{task}/{slot}"]
                which = grade(text,expected,task)
                require(which == original.LABEL[original.grade(text,expected,task)], "individual grade differs")
                flags.append(which == "exact" or (not update and which == "forgiven"))
        require(len(flags) == 18, "incomplete target")
        result[slot] = all(flags)
    return result


def changes(early, expanded):
    require(set(early) == set(expanded), "unmatched tasks")
    counts = Counter()
    for slot,a in early.items():
        b = expanded[slot]
        require((a is None) == (b is None), "unmatched exclusions")
        if a is not None:
            counts[CATEGORIES[2*int(not a)+int(not b)]] += 1
    return counts


def split(early, expanded):
    delta = {k:mean(expanded[k]["lines"]) - mean(early[k]["lines"]) for k in ("J","B","J-B")}
    require(abs(delta["J"] - delta["B"] - delta["J-B"]) < 1e-10,"unexplained difference")
    return [delta[k] for k in ("J","B","J-B")]


def role_table(roles, expected):
    require(len(roles)==96 and all(len(v)==3 for v in roles.values()), "wrong number of assignments")
    frequencies = Counter((sum(v is not None for v in row),sum(v is True for v in row))
                          for row in roles.values())
    require(sum(k*cnt for (k,_),cnt in frequencies.items()) == 272, "wrong repeated denominators")
    require(sum(k*cnt for (_,k),cnt in frequencies.items()) == expected, "wrong repeated successes")
    return frequencies


def render(data,raw):
    answers = d.checked(data,raw)
    first, second = [json.loads((DEST/file).read_bytes()) for file in ("reliable.json","second.json")]
    count, errors = compare(first,second)
    require(not errors and count==11944, "incomplete original comparison")
    summary,lines,role_counts,parts,spread,capitalised = [],[],[],[],[],[]
    require(d.LINES["when"] == d.LINES["match"], "different training lines")
    repaired, by_side, overlap = [], [], []
    for size in d.SIZES:
        totals = Counter()
        by_arm = {arm:defaultdict(list) for arm in d.MAIN}
        for i,n in enumerate(d.LINES["match"]):
            match_targets(data,n)
            flags = {a:success(data,answers,size,a,n) for a in d.MAIN}
            cells = changes(flags["when"],flags["match"])
            for arm,values in flags.items():
                for slot,v in values.items():
                    by_arm[arm][slot].append(v)
                keep = [x for x in values.values() if x is not None]
                observed = Fraction(sum(keep),len(keep))
                for reference in (first,second):
                    expected = reference["results"][size][arm]["by-rule"]["main"]["J"]["lines"][i]
                    require(abs(observed-expected) < 1e-10, f"line mismatch for {size} {arm} {n}")
            totals.update(cells)
            lines.append([size,i+1,*(cells[k] for k in CATEGORIES)])
        require(sum(totals.values())==272, "wrong target count")
        summary.append([size,*(totals[k] for k in CATEGORIES)])
        for arm,roles in by_arm.items():
            frequencies = role_table(roles, totals["both"]+totals["expanded" if arm=="match" else "earlier"])
            for n in range(4):
                row = [frequencies[n,k] if k <= n else "—" for k in range(4)]
                role_counts.append([size,arm,n,sum(frequencies[n,k] for k in range(4)),*row])
        base = first["results"][size]
        shifts = split(base["when"]["by-rule"]["main"],base["match"]["by-rule"]["main"])
        parts.append([size,*(f"{100*k:+.3f}" for k in shifts)])
        for k in ("J","B","J-B"):
            v = [100*(a-b) for a,b in zip(*(base[arm]["by-rule"]["main"][k]["lines"]
                                              for arm in ("match","when")),strict=True)]
            spread.append([size,k,f"{min(v):+.2f}",f"{max(v):+.2f}",
                           sum(y>1e-10 for y in v),sum(abs(y)<=1e-10 for y in v),sum(y< -1e-10 for y in v)])
        improved = {}
        for arm in (*d.MAIN,"text"):
            corrected = improved[arm] = set()
            lines_by_arm = [capitals_check(data,answers,size,arm,n,corrected) for n in d.LINES[arm]]
            counts = sum(lines_by_arm,Counter())
            require(counts["failed"] == base[arm]["initial"]["main"]["pass"]["gap"], "wrong capital group")
            require(counts["original"] == base[arm]["initial"]["main"]["pass"]["both"]
                    and counts["passed"] == len(corrected), "wrong original or repaired total")
            capitalised.append([size,arm,counts["failed"],counts["passed"],counts["failed"]-counts["passed"]])
            for outcome in ("failed","passed"):
                require(sum(counts[outcome+"-"+k] for k in ("X","S","both")) == counts[outcome],
                        "incomplete partition")
            by_side.append([size,arm,*(f'{counts["passed-"+k]} / {counts["failed-"+k]}' for k in ("X","S","both"))])
            initial = [Fraction(r["original"],r["n"]) for r in lines_by_arm]
            final = [Fraction(r["original"]+r["passed"],r["n"]) for r in lines_by_arm]
            for ref in (first,second):
                old = ref["results"][size][arm]["scores"]["different"]["lines"]
                require(all(abs(a-b)<1e-10 for a,b in zip(initial,old,strict=True)), "original six-reply rate differs")
            repaired.append([size,arm,counts["original"],counts["original"]+len(corrected),
                             f"{float(mean(initial)):.2%}",f"{float(mean(final)):.2%}"])
        shared_fixes = len(improved["match"] & improved["when"])
        overlap.append([size,shared_fixes,len(improved["when"])-shared_fixes,len(improved["match"])-shared_fixes])
    return "\n\n".join([
        "# E33. Is it the same set of facts?",
        "[Results](README.md) · [Calculation](../../slad/reliable_changes.py) · [Raw replies](../E27/raw.tar.xz)",
        "Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4.",
        "Descriptive counts added after the decisions. Match the same slot and values in the same line across earlier (when) and expanded (match) practice. Require all eighteen correct. A correct prefix is allowed on the stored side. The two tables count line and slot combinations without giving lines equal weight.",
        table(["Size","Both","Earlier only","Expanded only","Neither"],summary),
        table(["Size","Line","Both","Earlier only","Expanded only","Neither"],lines),
        "## Three assignments of the same role",
        "Each role occurs on C in three training lines. The names, weights and other facts can differ across those lines. A tie between the initials of the stored and new value excludes a whole assignment. The last four columns partition the roles by how often they passed the eighteen-reply test among the eligible assignments. A dash marks an impossible number of successes.",
        table(["Size","Practice","Eligible assignments","Roles","Zero","One","Two","Three"],role_counts),
        "## Arithmetic behind the difference",
        "Expanded minus earlier in percentage points, now with the registered line weights. J is the full rate. B is the expected rate under the within-type shuffle. The last two columns add to the first difference before rounding.",
        table(["Size","Change in J","Change in B","Change in J minus B"],parts),
        table(["Size","Measure","Minimum","Maximum","Positive","Zero","Negative"],spread),
        "The minimum and maximum are individual paired line differences in points. The signs use a 1e-12 tolerance on fractions.",
        "The identity describes where the observed difference appears in the table. The margins and the excess can both depend on how individual names, descriptions and role types fit these tasks. The identity gives no causal allocation and adds no verdict. Both graders were checked on every eligible main-arm response and all 48 original line shares were reproduced.",
        "## Is it only the letter case?",
        "Take the two different-family descriptions. Restrict to targets passing both initials and both sentence tasks but failing one or both capitalisations. Uppercase only the result after E27 normalisation, leaving any name prefix and the original acceptance rule in place. The second column of counts records when both capitalisations then pass. Other failures can involve spelling, added material or the choice of name.",
        table(["Size","Practice","Failed capitals pair","Passed after uppercasing","Still failed"],capitalised),
        "The original error can affect the real change (X), the distraction (S) or both. Cells show repaired pairs / affected pairs. A zero denominator means there was no example. The comparison of a stored-name prefix already ignores case. Any prefix on X still fails, even when its spelling is correct.",
        table(["Size","Practice","X only","S only","Both"],by_side),
        "The following figures cover the six replies on the different-family descriptions. All 272 eligible targets count in each row. Changes to the result case are post-decision and apply only to capitalisation. The means give the twelve training lines equal weight.",
        table(["Size","Practice","Original count","Revised count","Original mean","Revised mean"],repaired),
        "Overlap of repaired six-reply targets across the two trainings, matching by line and slot. The original eighteen-reply score and all verdicts stay unchanged.",
        table(["Size","Both","Earlier only","Expanded only"],overlap)
    ])+"\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8",newline="\n")
    print(render(*(Path(p) for p in sys.argv[1:])),end="")
