"""The count of E54 for our own sentences, from the published answers of the same eleven ways. It stands beside E54, no claim rests on it.

    python -m slad.others_own DATA OUT.json [adapter]

DATA holds lines 1 to 12 as slad.build makes them. The answers come from results/E12, E15, E38 and E39/raw.tar.xz, the messages are those of slad/kinds.py, without the twins. "adapter" leaves the ways with the facts in the prompt out, for a try before E39 is published.
The change of the practice is a plain change, the changes with the words of the six kinds are changes with a detour, news about somebody or something else is something else, and the six kinds are not so. *Broad* counts in *not so* only the training that had not practised the kind, as in E54.
"""
import json
import pathlib
import sys
import tarfile
from fractions import Fraction

from . import broad_read, kinds, others as study
from .judge import Line
from .shared import write

DIGIT = {"denied": "K1", "outdated": "K2", "rumour": "K3", "dream": "K4", "plan": "K5", "wish": "K6"}
TYPE = {("good", kinds.CHANGE): study.PLAIN, **{(k, kinds.OTHER): study.ELSE for k in kinds.PRACTISED}, **{(k, kinds.CHANGE): study.DETOUR for k in kinds.NEW}, **{(k, kinds.OTHER): study.NOT_SO for k in kinds.NEW}}
WHERE = {"adapter-none": ("E12", "answers/2e-4/control/{}/answers.jsonl"), "adapter-changes": ("E12", "answers/2e-4/conflict/{}/answers.jsonl"), "adapter-two": ("E12", "answers/2e-4/guard/{}/answers.jsonl"),
         "adapter-broad-a": ("E15", "answers/2e-4/broad-a/{}/answers.jsonl"), "adapter-broad-b": ("E15", "answers/2e-4/broad-b/{}/answers.jsonl"), "prompt-two": ("E38", "answers/{}/kinds.jsonl"),
         **{f"prompt-{k}": ("E39", f"answers/{way}/{{}}/kinds.jsonl") for k, way in (("none", broad_read.BARE), ("rule", broad_read.TOLD), ("changes", broad_read.CHANGES), ("broad-a", broad_read.BROAD_A), ("broad-b", broad_read.BROAD_B))}}
HOW = ("The messages of [E12](../E12), one sentence for each kind, on the same facts, in the same two places and with the same new names, from the published answers of the same ways (E12, E15, E38, E39). *Plain change* is the sentence of the practice itself, *something else* are its two other sentences, "
       "so three of the four ways to practise had seen them. *Not so* are the six kinds, *change with a detour* the changes in the same words. Nets, points, with 95% intervals of the same make; only sentences of ours are behind them, so they say nothing about other sentences.")


def published(ways, names):
    """way -> line -> id -> text"""
    wanted, out = {(WHERE[w][0], WHERE[w][1].format(n)): (w, n) for w in ways for n in names}, {}
    for card in sorted({c for c, _ in wanted}):
        with tarfile.open(broad_read.RESULTS / card / "raw.tar.xz") as t:
            for x in t:
                if place := wanted.pop((card, x.name.removeprefix("./")), None):
                    out.setdefault(place[0], {})[place[1]] = {r["id"]: r["text"] for r in map(json.loads, t.extractfile(x).read().decode("utf-8").splitlines())}
    kinds.stop([f"no published answers: {k}" for k in wanted])
    return out


def cells(data, said):
    rows, places = [], [p for p in (study.PROMPT, study.ADAPTER) if any(w.startswith(p) for w in said)]
    for n in study.names({"lines": study.LINES}):
        line = Line(data / n)
        for t in kinds.questions(data / n, ("C",)):
            if kind := TYPE.get((t.get("kind"), t.get("said"))):
                row = {"line": n, "slot": t["slot"], "type": kind, "net": {w: study.counted(line.judge(t, some[n][t["id"]]), kind)[0] for w, some in said.items()}}
                may = study.left_out([DIGIT[t["kind"]]]) if kind == study.NOT_SO else [study.BROAD_A, study.BROAD_B]
                for p in places:
                    row["net"][f"{p}-{study.BROAD}"] = Fraction(sum(row["net"][f"{p}-{a}"] for a in may), len(may))
                rows.append(row)
    return rows


def main():
    if len(sys.argv) not in (3, 4) or sys.argv[3:] not in ([], ["adapter"]):
        raise SystemExit(__doc__)
    ways = [w for w in study.WAYS if not sys.argv[3:] or w.startswith(study.ADAPTER)]
    rows = cells(pathlib.Path(sys.argv[1]), published(ways, study.names({"lines": study.LINES})))
    sides = [s for s in study.SIDES if s in rows[0]["net"]]
    write(pathlib.Path(sys.argv[2]), json.dumps({"how": HOW, "nets": study.of_ways(rows, study.SCORE, sides)}, indent=1, allow_nan=False) + "\n")
    print(f"{len(rows)} questions of {len(ways)} ways")


if __name__ == "__main__":
    main()
