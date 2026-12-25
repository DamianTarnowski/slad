"""After E28. Compare like denominators with the earlier E26 headline.

    python -m slad.owners_beside DATA RAW

No new test or interval. The headline counts all replies in the Mark list,
including cases where the old and new names begin with the same letter.
"""
from pathlib import Path
import sys

from second.descriptions import grade, plain
from . import count_owners as score, owner_data as design
from .page_descriptions import pct, table

METHODS = ("owner", "across", "match", "text")
CHECKS = ("whole Mark list", "eligible Mark", "Singles", "Double", "W")


def tally(rows):
    out = {}
    for key in CHECKS:
        metric = "foreign" if key in CHECKS[:2] else key
        group = [i for i in rows if key == CHECKS[0] or i.keep(metric)]
        out[key] = (len(group), sum(i.score(metric) for i in group),
                    sum(i.score(metric, "strict") for i in group))
    return out


def recount(data, answers, arm, with_ties=False):
    """Check all pooled totals again directly from questions and independent grades."""
    out = {k: [0,0,0] for k in CHECKS}
    partition = [0, 0, 0]
    for n in design.LINES[arm]:
        groups = design.questions(data/n, arm)
        for i, t in enumerate(groups["mark"]):
            s, x, y = (t["values"][v] for v in "SXY")
            actual = answers[arm,n,"mark"][t["id"]]
            if grade(actual, s, t["task"]) == "exact":
                initials = [plain(v)[0].lower() for v in (s,x,y)]
                if t["task"] != "letter" or len(set(initials)) == 3:
                    partition[2] += 1
                elif initials[0] == initials[1]:
                    partition[0] += 1
                else:
                    partition[1] += 1
            criteria = ((CHECKS[0], ("mark",), ()),
                        (CHECKS[1], ("mark",), (s,x,y)),
                        ("Singles", ("new-own","mark"), (s,x,y)),
                        ("Double", tuple(f"{half}-{j}" for j in range(1,5) for half in ("pos","neg")), (s,x,y)),
                        ("W", ("new-own","new-other"), (s,x)))
            for key, lists, values in criteria:
                if t["task"] == "letter" and len({plain(v)[0].lower() for v in values}) != len(values):
                    continue
                primary = strict = True
                for item in lists:
                    q = groups[item][i]
                    if (q["task"],q["slot"]) != (t["task"],t["slot"]):
                        raise ValueError("unmatched tasks")
                    what = grade(answers[arm,n,item][q["id"]], q["name"], q["task"])
                    primary &= what == "exact" or (q["name"] == s and what == "forgiven")
                    strict &= what == "exact"
                out[key][0] += 1
                out[key][1] += primary
                out[key][2] += strict
    out = {k: tuple(v) for k,v in out.items()}
    return (out, partition) if with_ties else out


def build(data, raw):
    _, answers = design.checked(data,raw)
    by, tied = {}, {}
    for arm in METHODS:
        rows = [r for n in design.LINES[arm] for r in score.items(data,answers,arm,n)]
        by[arm] = tally(rows)
        groups = ([r for r in rows if not r.two], [r for r in rows if r.two and not r.three],
                  [r for r in rows if r.three])
        if list(map(len, groups)) != [16,35,813]:
            raise SystemExit("unexpected initial exclusions")
        tied[arm] = [sum(r.score("foreign", "strict") for r in group) for group in groups]
        if sum(tied[arm]) != by[arm][CHECKS[0]][2]:
            raise SystemExit("incomplete partition")
        if (by[arm], tied[arm]) != recount(data,answers,arm,with_ties=True):
            raise SystemExit(f"{arm}: disagreement in the pooled counts")
    intro = [
        "# E28. Comparing the same replies as the earlier 18.4%",
        "[Registered results](README.md) · [Earlier test](../E26) · [Counting program](../../slad/owners_beside.py)",
        "Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4.",
        "This is an exploratory count after the verdicts. The 18.4% in E26 used all three tasks on all 24 targets on each of twelve lines. It counted only the reply after news about Mark. It did not require a second reply or three different initials.",
        "The first row per arm restores those 864 answers. The W rule removes the 16 cases in which the initial of S, the stored name, equals the initial of X, the new one. Singles and Double exclude another 35 because the third value Y has an initial in common with S or X. Eligible Mark keeps only the resulting 813 cases used in Singles. Singles requires both replies. Double requires all eight and W uses a different two-initial exclusion.",
        "The primary column permits the correct name and a colon before a stored result only. Bare permits no such prefix. Both counts are pooled. The registered means in the main report first weight tasks equally within a line, so dividing counts need not give the same percentages.",
        table(["Arm","Requirement","Cases","Primary","Primary share","Bare","Bare share"],
              ((a,k,n,ok,pct(ok/n),bare,pct(bare/n)) for a in METHODS
               for k,(n,ok,bare) in by[a].items())),
        "### Bare results on Mark alone, by initial exclusions",
        "In the first column either of the two names in the single-statement comparison would give the same letter. A correct-looking initial does not distinguish them. The third column includes all capitalisation and sentence tasks.",
        table(["Arm", "S and X tied (16)", "Additional Y ties (35)", "Retained (813)"],
              ((a, *tied[a]) for a in METHODS)),
        "The text control supplies the old value in an earlier message to the untrained model. No claim concerns its difference from a trained arm. The two grading implementations agreed on the counts."
    ]
    return "\n\n".join(intro)+"\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    print(build(*(Path(v) for v in sys.argv[1:])),end="")
