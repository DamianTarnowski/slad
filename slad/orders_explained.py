"""E19: the evaluation after the reason was found. The card: if one of the eight cells is less like E17 than it asks for, "nothing is evaluated before the reason is found".

    python -m slad.orders_explained DATA ANSWERS AUDIT OUT.json WHY.json [WHY.json ...]

WHY are the counts of slad/why_orders.py. slad/orders.py, which is registered, is not changed and does everything else. Its stop is passed only if

1. the cells that stop it are exactly the one that WHY is about,
2. WHY has all twelve lines and all answers of that cell, each line once,
3. the program of E19 gives at least the share of the text of E17 that the card asks for as soon as the questions stand in the batches of E17,
4. and it gives as large a share of its own text of E19 when it is asked once more in the batches of E19.

3 and 4 together leave only the neighbours in the batch. The verdicts are computed from the answers of the run, as registered, and not from those of WHY.
"""
import json
import pathlib
import sys
from fractions import Fraction

from . import orders


def explained(odd, whys, cells):
    """Stops if the counts do not explain the cells that differ. Returns what goes into the result."""
    names = {w["cell"] for w in whys}
    if set(odd) != names or len(names) != 1:
        raise SystemExit(f"STOP: {'; '.join(odd) or 'no cell'} differs from E17, but the reason was looked for in {'; '.join(sorted(names))}")
    given = [n for w in whys for n in w["lines"]]
    if sorted(given) != sorted(orders.names()):
        raise SystemExit("STOP: the reason needs all twelve lines, each once")
    lines, name = {n: x for w in whys for n, x in w["lines"].items()}, next(iter(names))
    total = {k: sum(x[k] for x in lines.values()) for k in next(iter(lines.values()))}
    if total["answers"] != cells[name]["answers"]:
        raise SystemExit("STOP: the reason was not looked for in all answers of the cell")
    for k in ("as E17, same text as E17", "as E19, same text as E19"):
        if Fraction(total[k], total["answers"]) < orders.SAME_TEXT:
            raise SystemExit(f"STOP: the batches do not explain it: {k} in {total[k]} of {total['answers']}")
    return {"cell": name, "all": total, "lines": {n: lines[n] for n in orders.names()}}


def main(data, answers, audit, out, *whys):
    paths = [pathlib.Path(x) for x in (data, answers, audit, out)]
    there = json.loads((paths[1] / orders.MACHINE).read_text(encoding="utf-8"))
    if there["answers"] != orders.answers_id(paths[1]):
        raise SystemExit(f"{orders.MACHINE} belongs to other answers")
    reason = explained(orders.not_alike(there["cells"]), [json.loads(pathlib.Path(w).read_text(encoding="utf-8")) for w in whys], there["cells"])
    orders.machine_said = lambda _: there["cells"]
    found = {**orders.evaluate(*paths[:3]), "why not as in E17": reason}
    orders.write(paths[3], json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
    print(*orders.sentences(found), sep="\n")


if __name__ == "__main__":
    if len(sys.argv) < 6:
        raise SystemExit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    main(*sys.argv[1:])
