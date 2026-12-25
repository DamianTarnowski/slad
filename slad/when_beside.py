"""Card E25, written after its answers were opened: two tables beside the verdicts, for the remarks. Nothing here is a claim.

    python -m slad.when_beside DATA OUT > results/E25/beside.md

All about facts of C, whose names no training has used in a task, and the three practised kinds.
1. What the answers look like in each of the five situations. Every answer stands in one column, the first that fits:
   right with the right name and a colon before it; right and bare; the right name and a colon first, but wrong behind it; what would be right if the name of the other fact were asked about
   (only in "other", where that name is told), with that name first or bare; the bare right name and nothing else; the rest.
2. *When* minus *say* and minus *use* in the three situations that no training held, in points. "Filler" and "other" by the main rule, "called" by "exact".
"""
import pathlib
import sys

from . import natural, tasks
from . import when as w
from .tasks import names
from .tasks_beside import points, table

WAYS = (w.STORED, w.FILLER, w.OTHER, w.TOLD, w.CALLED)
ARMS = (w.WHEN, w.SAY, w.USE)
LOOKS = ("right, name first", "right, bare", "name first, wrong", "the other name first", "the other name, bare", "only the name", "rest")


def looks(t, line, text, way):
    how = tasks.judged(t, line, text)
    if how[""]:
        return LOOKS[1] if how[w.EXACT] else LOOKS[0]
    prefix, result = tasks.split(text)
    if prefix is not None and tasks.good_prefix(t, prefix):
        return LOOKS[2]
    if way == w.OTHER:
        swapped = {**t, "name": t["other name"]}
        if tasks.judged(swapped, line, text)[""] or prefix is not None and tasks.good_prefix(swapped, prefix):
            return LOOKS[4] if prefix is None else LOOKS[3]
    return LOOKS[5] if tasks.joined(text) == tasks.joined(t["name"]) else LOOKS[6]


def main(data, out):
    _, tests, said = w.checked(data, out)
    one, two, judges = [], [], {n: natural.judge_of(data, n) for n in names()}
    for s in tests:
        share = {}
        for a in ARMS:
            for way in WAYS:
                count = dict.fromkeys(LOOKS, 0)
                for n in names():
                    lines = [(t, looks(t, judges[n], said[s][a, n, way][t["id"]]["text"], way)) for t in tests[s][a, n, way] if t["task"] in w.P_KINDS and t["group"] == "C"]
                    for _, x in lines:
                        count[x] += 1
                    hit = LOOKS[1:2] if way in (w.TOLD, w.CALLED) else LOOKS[:2]
                    share[a, n, way] = sum(sum(x in hit for t, x in lines if t["task"] == k) / sum(t["task"] == k for t, _ in lines) for k in w.P_KINDS) / len(w.P_KINDS)
                one.append((s, f"*{a}*", f"*{way}*", *(str(count[x]) for x in LOOKS), str(sum(count.values()))))
        for way in (w.FILLER, w.OTHER, w.CALLED):
            two.append((s, f"*{way}*", *(points(w.interval([share[w.WHEN, n, way] - share[a, n, way] for n in names()])) for a in (w.SAY, w.USE))))
    print("# E25: two tables beside the verdicts\n\nWritten after the answers had been opened ([`slad/when_beside.py`](../../slad/when_beside.py)). Nothing here is a claim. Facts of C, the three practised kinds of tasks.\n")
    print("## 1. What the answers look like\n\nThe answers of all lines together. Every answer stands in one column, the first that fits. *The other name* is the one that was told in *other*: such an answer begins with it, or would be right if its fact were asked about.\n\n" + table(("Size", "Arm", "Situation", *LOOKS, "all"), one))
    print("## 2. *When* minus the two other arms, in points\n\nThree situations that were in no training, intervals of 95% over the twelve lines. *Filler* and *other*: the right name may stand first. *Called*: the bare result only.\n\n" + table(("Size", "Situation", "Minus *say*", "Minus *use*"), two))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    main(*map(pathlib.Path, sys.argv[1:]))
