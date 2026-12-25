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


def render(data,raw):
    d.checked(data,raw)
    sources = [json.loads((sizes.ROOT/"results/E30"/f).read_text(encoding="utf-8"))["arms"]
               for f in ("relay.json","second.json")]
    summary, cases, total, changed = [], [], 0, 0
    descriptions = d.words()
    for s in d.SIZES:
        for a in d.ARMS:
            wrong = Counter()
            for n in d.LINES[a]:
                here = raw/s/a/n
                fixed = d.questions(data/n,a,descriptions)
                dependent = d.dependent(data/n,a,fixed,d.replies(here))
                said = score.load(here)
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
    require(total == 10368,"missing target")
    return "\n\n".join([
        "# E30. What was removed before the correct result?",
        "[Main results](README.md) · [Calculation](../../slad/relay_pairs.py)",
        "Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4.",
        "The blind sample had no case labelled stripped. This later inspection covers every eligible Direct reply in the main arms where the suffix passed and the prefix failed. The unit is a single reply, whether or not its partner was correct. A shorter spelling, fragment or extraneous character can fail the prefix check. It need not be a different person's name.",
        table(["Size","Practice",*d.TASKS,"All"],summary),
        "## Mirrored inputs",
        f"Swap exchanges the two first replies before making a new user statement. Each task input therefore matches Fresh on the opposite side. We checked {total:,} Fresh–Swap pairs of task conversations across the main and control arms ({2*total:,} generated replies). The decoded text differed in {changed:,} cases. The reversed Swap score cannot provide an independent replication of Fresh.",
        "## The individual cases",
        "Names are invented. The ID identifies the list, task and target in the public archive.",
        table(["Size","Practice","Line","ID","Target","Full reply"],cases)
    ])+"\n"


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8",newline="\n")
    print(render(*(Path(p) for p in sys.argv[1:])),end="")
