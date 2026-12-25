"""Card E23, written after its answers were opened: four tables beside the verdicts, for the remarks. Nothing here is a claim.

    python -m slad.tasks_beside DATA OUT > results/E23/beside.md

1. Every kind of task apart: how far each arm is above *near* with the names of C, which no training used in a task, and how far D, whose names
   were used in tasks, is above C.
2. *whose* once more, with a name and a colon before the letter forgiven. The rule of E22 does not forgive them.
3. *both* once more, with every colon taken for a mark like a comma, and the first name or both names allowed once before the result.
   The rule of the card cuts at the first colon, so "Preshurst: and: Tamley" is wrong there.
4. *stored* and *told* for the kinds of the practice, for the names the training used in tasks and the names it did not.
"""
import pathlib
import sys

from . import natural, tasks
from .judge import plain
from .tasks import NEAR, NEW, NEW_STORED, NEW_TOLD, P_KINDS, STORED, TOLD, WHOSE, names


def letters(text):
    """The words of an answer in small letters, whatever marks stand between them."""
    return "".join(c if c.isalnum() else " " for c in text).split()


def whose(t, text):
    """One of the two letters stands alone in the answer, and it is the right one."""
    said = {w for w in letters(text) if w in ("A", "B")}
    return said == {"B" if t["which"] == "second" else "A"}


def both(t, other, text):
    said, right = [w.lower() for w in letters(plain(text))], [w.lower() for w in (*letters(t["name"]), "and", *letters(other))]
    return said in (right, letters(t["name"].lower()) + right, right + right)


def percent(x):
    return f"{100 * x['mean']:.1f}%"


def points(x):
    return f"{100 * x['mean']:+.1f} ({100 * x['low']:+.1f} to {100 * x['high']:+.1f})"


def share(some):
    some = list(some)
    return sum(some) / len(some)


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|---" * len(head) + "|", *("| " + " | ".join(r) + " |" for r in rows)]) + "\n"


def main(data, out):
    cards, tests, said = tasks.checked(data, out)
    judges, inside = {n: natural.judge_of(data, n) for n in names()}, lambda f: tasks.interval([f(n) for n in names()])
    one, two, three, four = [], [], [], []
    for s, every in tests.items():
        graded = {k: tasks.grades(x, judges[k[1]], said[s][k]) for k, x in every.items() if k[2] in (STORED, TOLD)}
        part = lambda a, n, way, kind, group: float(tasks.score(graded[a, n, way], group, (kind,)))
        for a in NEW:
            one.append([s, f"*{a}*", *(points(inside(lambda n: part(a, n, STORED, k, "C") - part(NEAR, n, STORED, k, "C"))) for k in P_KINDS), *(points(inside(lambda n: part(a, n, STORED, k, "D") - part(a, n, STORED, k, "C"))) for k in P_KINDS)])
        for a in (NEAR, *NEW):
            four.append([s, f"*{a}*", *(percent(inside(lambda n: float(tasks.score(graded[a, n, way], g, P_KINDS)))) for g in "CD" for way in (STORED, TOLD))])
            row, single = [s, f"*{a}*"], []
            for way in (STORED, TOLD):
                good = {n: {} for n in names()}
                for n in names():
                    for t in every[a, n, way]:
                        if t["task"] == WHOSE:
                            good[n].setdefault(t["slot"], []).append(whose(t, said[s][a, n, way][t["id"]]["text"]))
                row += [percent(inside(lambda n: float(share(x[""] for (k, _), x in graded[a, n, way].items() if k == WHOSE)))), percent(inside(lambda n: share(all(v) for v in good[n].values())))]
            two.append(row)
            row = [s, f"*{a}*"]
            for way in (NEW_STORED, NEW_TOLD):
                name = {(n, t["slot"]): t["name"] for n in names() for t in every[a, n, way]}
                asked = {n: [t for t in every[a, n, way] if t["task"] == "both" and t["group"] == "C"] for n in names()}
                counted = {n: tasks.grades(every[a, n, way], judges[n], said[s][a, n, way]) for n in names()}
                row += [percent(inside(lambda n: float(tasks.score(counted[n], "C", ("both",))))), percent(inside(lambda n: share(both(t, name[n, t["partner"]], said[s][a, n, way][t["id"]]["text"]) for t in asked[n])))]
            three.append(row)
    print("# E23: four tables beside the verdicts\n\nWritten by `slad/tasks_beside.py` after the answers were opened, for the remarks. Means over the twelve lines, intervals of 95%. Nothing here is a claim.\n")
    print("## Every kind of task apart, *stored*\n\nThe names of C were never used in a task, those of D were.\n\n" + table(["Size", "Arm", *(f"{k}, C: arm minus *near*" for k in P_KINDS), *(f"{k}: D minus C" for k in P_KINDS)], one))
    print("## The names that were used in tasks and the others\n\nMean over *letter*, *capitals* and *gap*.\n\n" + table(["Size", "Arm", "C, stored", "C, told", "D, stored", "D, told"], four))
    print("## *Whose* with a name before the letter forgiven\n\nBoth questions about a fact right, C and D. A guess gives a quarter.\n\n" + table(["Size", "Arm", "stored, as counted", "stored, name forgiven", "told, as counted", "told, name forgiven"], two))
    print("## *Both* with every colon taken for a mark\n\nFacts of C. The first name or both names may stand once before the result.\n\n" + table(["Size", "Arm", "stored, as counted", "stored, colons forgiven", "told, as counted", "told, colons forgiven"], three), end="")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    main(*map(pathlib.Path, sys.argv[1:3]))
