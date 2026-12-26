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


def capitals_check(data, answers, size, arm, n):
    """Both initials and both sentences right, but one or both capitals missed in Ww."""
    result = Counter()
    for f in d.targets(data,arm,n):
        if not d.source.eligible(f,"letter"):
            continue
        def passes(task, upper=False):
            ok = True
            for key in ("words-own","words-other"):
                text = answers[size,arm,n,key][f"{key}/{task}/{f['slot']}"]
                value = f["new" if key=="words-own" else "old"]
                if upper:
                    text = uppercase_body(text)
                label = grade(text,value,task)
                require(original.LABEL[original.grade(text,value,task)] == label, "capital grades disagree")
                ok &= label == "exact" or (key=="words-other" and label=="forgiven")
            return ok
        if passes("letter") and passes("gap") and not passes("capitals"):
            result["failed"] += 1
            result["passed"] += passes("capitals",True)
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
        for arm in (*d.MAIN,"text"):
            counts = sum((capitals_check(data,answers,size,arm,n) for n in d.LINES[arm]),Counter())
            require(counts["failed"] == base[arm]["initial"]["main"]["pass"]["gap"], "wrong capital group")
            capitalised.append([size,arm,counts["failed"],counts["passed"],counts["failed"]-counts["passed"]])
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
        table(["Size","Practice","Failed capitals pair","Passed after uppercasing","Still failed"],capitalised)
    ])+"\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8",newline="\n")
    print(render(*(Path(p) for p in sys.argv[1:])),end="")
