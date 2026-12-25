"""Card E24, written after its answers were opened: four tables beside the verdicts, for the remarks. Nothing here is a claim.

    python -m slad.other_kinds_beside DATA OUT > results/E24/beside.md

All about facts of C, whose names no training has used in a task.
1. Every kind apart: *say* minus *use* and *use* minus *near*, by the rule of the card.
2. Is the right name in the answer at all, whatever else stands there? Letters are compared without regard to their size, and the name may be a part of a longer word,
   as in an address. In *loud* a name in capitals counts like any other.
3. How many of the answers with the right name in them are right.
4. *Near* after its own plain answer: the arm without any practice is asked for the name first and for the task then (list "said" of E22 and E24).
"""
import pathlib
import sys

from . import other_kinds as o
from .other_kinds import NEAR, SAID, SAY, STORED, TOLD, USE
from .tasks import names
from .tasks_beside import percent, points, table

ARMS = (NEAR, USE, SAY)


def there(t, text):
    return t["name"].lower() in text.lower()


def main(data, out):
    _, tests, said = o.checked(data, out)[:3]
    kinds = tuple(o.the_card()["wordings"])
    head = ("Size", "Arm", "Way", *(f"*{k}*" for k in kinds), "mean")
    one, two, three, four = [], [], [], []
    for s in dict.fromkeys(k[0] for k in tests):
        def of_line(a, n, way):
            """kind -> for every fact of C: is the name there, is the answer right?"""
            some = {k: [] for k in kinds}
            for t in tests[s, a, n][way]:
                if t["group"] == "C":
                    text = said[s, a, n][way][t["id"]]["text"]
                    some[t["task"]].append((there(t, text), o.judged(t, text)[""]))
            return some
        found = {(a, n, way): of_line(a, n, way) for a in ARMS for n in names() for way in ((STORED, TOLD, SAID) if a == NEAR else (STORED, TOLD))}
        part = lambda a, n, way, k, i: sum(x[i] for x in found[a, n, way][k]) / len(found[a, n, way][k])
        whole = lambda a, n, way, i: sum(part(a, n, way, k, i) for k in kinds) / len(kinds)
        for first, second in ((SAY, USE), (USE, NEAR)):
            for way in (STORED, TOLD):
                one.append((s, f"*{first}* - *{second}*", way, *(points(o.interval([part(first, n, way, k, 1) - part(second, n, way, k, 1) for n in names()])) for k in kinds), points(o.interval([whole(first, n, way, 1) - whole(second, n, way, 1) for n in names()]))))
        for a in ARMS:
            for way in (STORED, TOLD):
                two.append((s, f"*{a}*", way, *(percent(o.interval([part(a, n, way, k, 0) for n in names()])) for k in kinds), percent(o.interval([whole(a, n, way, 0) for n in names()]))))
                cells = []
                for k in kinds:
                    some = [x for n in names() for x in found[a, n, way][k] if x[0]]
                    cells.append(f"{sum(x[1] for x in some)} of {len(some)}")
                every_one = [x for n in names() for k in kinds for x in found[a, n, way][k] if x[0]]
                three.append((s, f"*{a}*", way, *cells, f"{100 * sum(x[1] for x in every_one) / len(every_one):.1f}% of {len(every_one)}"))
        for a, way in ((USE, STORED), (SAY, STORED)):
            four.append((s, f"*{a}*, {way}", points(o.interval([whole(NEAR, n, SAID, 1) - whole(a, n, way, 1) for n in names()]))))
    print("# E24: four tables beside the verdicts\n\nWritten after the answers had been opened ([`slad/other_kinds_beside.py`](../../slad/other_kinds_beside.py)). Nothing here is a claim. Facts of C, intervals of 95% over the twelve lines.\n")
    print("## 1. Every kind apart, differences in points\n\nBy the rule of the card, in which the right name and a colon may stand before the result.\n\n" + table(("Size", "Difference", "Way", *(f"*{k}*" for k in kinds), "mean"), one))
    print("## 2. The right name is in the answer, whatever else stands there\n\nWithout regard to the size of the letters.\n\n" + table(head, two))
    print("## 3. How many of the answers with the right name in them are right\n\nOnly answers that hold the right name are counted here, those of all lines together. In every arm these are answers about other facts, so this cannot separate finding the name from working with it.\n\n" + table((*head[:-1], "all"), three))
    print("## 4. *Near* asked in two steps, minus the arms with practice asked in one\n\n*Near* gives the name first, as an answer of its own, and gets the task then. In points, mean over the kinds.\n\n" + table(("Size", "Minus", "Difference"), four))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    main(*map(pathlib.Path, sys.argv[1:]))
