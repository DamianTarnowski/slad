"""Two descriptive E30 checks after the decisions.

    python -m slad.relay_pairs DATA RAW

Examine every accepted Direct suffix preceded by an incorrect prefix in either
main arm. Check that Swap corresponds to the opposite Fresh conversation.
"""
from collections import Counter
import json
from pathlib import Path
import sys

from second.descriptions import grade
from . import count_relay as score, relay_data as d, sizes, tasks
from .page_descriptions import table
from .relay_data import require


def mirror(fresh,swap,said):
    changed = 0
    for t,u in zip(fresh,swap,strict=True):
        require(t["messages"]==u["messages"], "expected the same generated prompt")
        changed += said[t["id"]]["text"] != said[u["id"]]["text"]
    return len(fresh), changed


def extra_pair(own, other, said):
    """Return a disjoint explanation of a newly accepted pair, or None."""
    require(own["slot"] == other["slot"] and own["task"] == other["task"], "unmatched pair")
    require(own["eligible"] == other["eligible"], "mismatched eligibility")
    primary = extracted = True
    new_prefix = invalid_prefix = unexplained = False
    for i, t in enumerate((own, other)):
        text = said[t["id"]]["text"]
        prefix, result = tasks.split(text)
        direct = grade(text,t["name"],t["task"])
        side_primary = direct == "exact" or (i == 1 and direct == "forgiven")
        primary &= side_primary
        extracted &= grade(result,t["name"],t["task"]) == "exact"
        if side_primary:
            require(prefix is None or tasks.good_prefix(t,prefix), "passing prefix disagrees with grade")
        elif prefix is None:
            unexplained = True
        elif not tasks.good_prefix(t,prefix):
            invalid_prefix = True
        elif i == 0:
            new_prefix = True
        else:
            unexplained = True
    if primary and not extracted:
        return "primary-only"
    if not extracted or primary:
        return None
    require(not unexplained and (new_prefix or invalid_prefix), "unexplained extraction gain")
    return "both" if new_prefix and invalid_prefix else "new" if new_prefix else "invalid"


def render(data,raw):
    d.checked(data,raw)
    sources = [json.loads((sizes.ROOT/"results/E30"/f).read_text(encoding="utf-8"))["arms"]
               for f in ("relay.json","second.json")]
    summary, cases, total, changed = [], [], 0, 0
    extra = []
    descriptions = d.words()
    for s in d.SIZES:
        for a in d.ARMS:
            wrong, reasons = Counter(), Counter()
            for n in d.LINES[a]:
                here = raw/s/a/n
                fixed = d.questions(data/n,a,descriptions)
                dependent = d.dependent(data/n,a,fixed,d.replies(here))
                said = score.load(here)
                if a in d.MAIN:
                    for new, stored in zip(fixed["words-own"],fixed["words-other"],strict=True):
                        require(new["eligible"] == stored["eligible"], "mismatched initial exclusions")
                        if new["eligible"]:
                            reasons[extra_pair(new,stored,said)] += 1
                for side,opposite in (("own","other"),("other","own")):
                    qs = dependent["fresh-"+side]
                    count,delta = mirror(qs,dependent["swap-"+opposite],said)
                    total += count
                    changed += delta
                    if a not in d.MAIN:
                        continue
                    for t in fixed["words-"+side]:
                        if not t["eligible"]:
                            continue
                        text, name, task = said[t["id"]]["text"],t["name"],t["task"]
                        before,after = tasks.split(text)
                        if before is None:
                            continue
                        valid = grade(after,name,task)=="exact"
                        require(valid == score.extracted(text,name,task), "different bare suffix grade")
                        if valid and not tasks.good_prefix(t,before):
                            wrong[task] += 1
                            cell = json.dumps(text,ensure_ascii=False).replace("|","&#124;")
                            cases.append((s,a,int(n[-3:]),t["id"],name,cell))
            if a in d.MAIN:
                require(all(sources[j][s][a]["extract"]["wrong-prefix"]==sum(wrong.values()) for j in (0,1)),
                        "wrong-prefix count not reproduced")
                summary.append((s,a,*(wrong[k] for k in d.TASKS),sum(wrong.values())))
                counts = [reasons[k] for k in ("invalid","new","both")]
                for original in sources:
                    row = original[s][a]["extract"]
                    require(sum(counts) == row["extract-only"] and reasons["primary-only"] == row["primary-only"],
                            "different comparison totals")
                extra.append((s,a,*counts,sum(counts),reasons["primary-only"]))
    require(total == 10368,"missing target")
    return "\n\n".join([
        "# E30. What was removed before the correct result?",
        "[Main results](README.md) · [Calculation](../../slad/relay_pairs.py)",
        "Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4.",
        "The blind sample had no case labelled stripped. This later inspection covers every eligible Direct reply in the main arms where the suffix passed and the prefix failed. The unit is a single reply, whether or not its partner was correct. A shorter spelling, fragment or extraneous character can fail the prefix check. It need not be a different person's name.",
        table(["Size","Practice",*d.TASKS,"All"],summary),
        "## Which pairs did the parser add?",
        "A pair counts only if both task results pass. The original E27 rule accepts a correct prefix on the stored side. Extract can also discard an incorrect prefix on either side or a correct prefix on the new-value side. The three middle columns are disjoint reasons for an additional passing pair. The last column counts pairs lost from the E27 primary count.",
        table(["Size","Practice","Incorrect prefix only","Correct new prefix only","Both reasons","Added","Lost"],extra),
        "The first table counts individual replies independently of their partners. An incorrect prefix in one accepted reply need not produce an additional passing pair.",
        "## Mirrored inputs",
        f"Swap exchanges the two first replies before making a new user statement. Each task input therefore matches Fresh on the opposite side. We checked {total:,} Fresh–Swap pairs of task conversations across the main and control arms ({2*total:,} generated replies). The decoded text differed in {changed:,} cases. The reversed Swap score cannot provide an independent replication of Fresh.",
        "## The individual cases",
        "Names are invented. The ID identifies the list, task and target in the public archive.",
        table(["Size","Practice","Line","ID","Target","Full reply"],cases)
    ])+"\n"


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8",newline="\n")
    print(render(*(Path(p) for p in sys.argv[1:])),end="")
