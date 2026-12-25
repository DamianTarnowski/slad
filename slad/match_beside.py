"""Card E26, written after its answers were opened: two tables beside the verdicts, for the remarks. Nothing here is a claim.

    python -m slad.match_beside DATA OUT > results/E26/beside.md

All about facts of C, whose names no training has used in a task, and the three practised kinds.
1. What the answers look like in each situation in which the name that is asked for was not told. Every answer stands in one column, the first that fits:
   right with the right name and a colon before it; right and bare; the right name and a colon first, but wrong behind it; what would be right if the told name were asked for, or anything behind that name and a colon,
   with that name first or bare; the bare right name and nothing else; the rest.
2. The two situations in which match did worst, kind by kind: right answers, and answers about the told name.
"""
import pathlib
import sys

from . import match as m
from . import tasks
from .tasks import P_KINDS, names
from .tasks_beside import table

WAYS = (m.STORED, m.FILLER, m.OTHER, m.NEAR_OTHER, m.NEW_OTHER, m.COLD_OTHER, m.MARK)
ARMS = (m.MATCH, m.WHEN, m.SAY, m.USE)
LOOKS = ("right, name first", "right, bare", "name first, wrong", "the told name first", "the told name, bare", "only the name", "rest")


def looks(t, text, told):
    """told: the name that was told and is not the one asked for, or None."""
    how = m.judged(t, text)
    if how[""]:
        return LOOKS[1] if how[m.EXACT] else LOOKS[0]
    if how[m.FIRST]:
        return LOOKS[2]
    if told is not None:
        swapped = m.judged({**t, "name": told}, text)
        if swapped[""] or swapped[m.FIRST]:
            return LOOKS[3] if swapped[m.FIRST] else LOOKS[4]
    return LOOKS[5] if tasks.joined(text) == tasks.joined(t["name"]) else LOOKS[6]


def main(data, out):
    _, tests, said = m.checked(data, out)
    one, two = [], []
    for s in tests:
        cell = {}
        for a in ARMS:
            for way in WAYS:
                if (a, names()[0], way) not in tests[s]:
                    continue
                count = {k: dict.fromkeys(LOOKS, 0) for k in P_KINDS}
                for n in names():
                    told = m.misleading(data / n) if way in m.WRONG_NAME else lambda t: None
                    for t in tests[s][a, n, way]:
                        if t["task"] in P_KINDS and t["group"] == "C":
                            count[t["task"]][looks(t, said[s][a, n, way][t["id"]]["text"], told(t))] += 1
                cell[a, way], whole = count, {x: sum(count[k][x] for k in P_KINDS) for x in LOOKS}
                one.append((s, f"*{a}*", f"*{way}*", *(str(whole[x]) for x in LOOKS), str(sum(whole.values()))))
        for way in (m.COLD_OTHER, m.MARK):
            for a in ARMS:
                c = cell[a, way]
                two.append((s, f"*{way}*", f"*{a}*", *(f"{sum(c[k][x] for x in LOOKS[:2])}, {sum(c[k][x] for x in LOOKS[3:5])} of {sum(c[k].values())}" for k in P_KINDS)))
    print("# E26: two tables beside the verdicts\n\nWritten after the answers had been opened ([`slad/match_beside.py`](../../slad/match_beside.py)). Nothing here is a claim. Facts of C, the three practised kinds of tasks.\n")
    print("## 1. What the answers look like if the name that is asked for was not told\n\nThe answers of all lines together. Every answer stands in one column, the first that fits. *The told name* is the one that the user told of something else: such an answer begins with it, or would be right if it were asked for. In *letter* an answer that is right for both names counts as right.\n\n" + table(("Size", "Arm", "Situation", *LOOKS, "all"), one))
    print("## 2. Without the announcement, and after the name of Mark's dentist, kind by kind\n\nFirst the right answers, then those about the told name.\n\n" + table(("Size", "Situation", "Arm", *(f"*{k}*" for k in P_KINDS)), two))


if __name__ == "__main__":
    main(*map(pathlib.Path, sys.argv[1:3]))
