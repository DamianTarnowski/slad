"""E26: the practice of E25 in which a name is told in the turn before a task also when it belongs to another fact. The rules are in cards/E26-whose-name-was-told.md. It adds two files to every line and to its list of checksums.

    python -m slad.build_match WORK_DIR LINE [LINE ...]        (after slad.build_when for these lines)

    train-fixed-match.jsonl     arm fixed-when of E25, except that in half of its tasks the turn before holds another sentence: in 216 examples the name of another fact is told besides, in 216 the right name is told in the words that are used for the other names
    train-guard-match.jsonl     the same from guard-when

Questions, system prompts and answers are those of "when" at every place. What is changed is drawn from the number of the line, once for both files.
"""
import collections
import hashlib
import json
import pathlib
import random
import sys
from fractions import Fraction

from . import build_tasks, build_when, shared, world
from .build_tasks import CELLS, COMING, DRAWS, PRACTICE

MATCH = "match"
ARMS = {f"{base}-{MATCH}": f"{base}-{build_when.WHEN}" for base in ("fixed", "guard")}        # new arm -> the arm of E25 that it repeats
SENTENCES = ("For {np}, the right name is {v}.", "{v} is the right name for {np}.")
EACH, DISTANCES = 3, (1, 2, 2, 3, 3, 4, 4, 5, 5)                                              # changed examples of every fact, kind and half; how far away in the ring the other names of a fact are
OWN, OTHER = "own", "other"


def uneven(rows, some):
    """The six tables of E23, and a seventh: kind and wording of the task."""
    found, e = collections.Counter(some.values()), Fraction(len(some), len(CELLS))
    return build_tasks.uneven(rows, some) + sum((found[c] - e) ** 2 / e for c in CELLS) / len(CELLS)


def chosen(line, folder):
    """Which of the hundred candidates is used, and which rows it changes: OWN (the right name is told in the new words) and OTHER (another name is told) -> the number of a row -> the kind and the number of the wording."""
    (rows, free), (_, task, told), rng, candidates = build_tasks.places(folder), build_when.plan(line, folder), random.Random(f"slad-E26-match-{line}"), []
    for _ in range(DRAWS):
        one = {OWN: {}, OTHER: {}}
        for some in free.values():
            for kind in PRACTICE:
                mine = sorted(i for i in some if i in task and task[i][0] == kind)
                for half, of in ((OWN, [i for i in mine if i in told]), (OTHER, [i for i in mine if i not in told])):
                    one[half] |= {i: task[i] for i in rng.sample(of, EACH)}
        candidates.append(one)
    worth = [sum(uneven(rows, x) for x in one.values()) for one in candidates]
    k = worth.index(min(worth))
    return k, candidates[k]


def plan(line, folder):
    """The number of the candidate, and the number of a row -> the slot of the fact whose name is told there and the number of the sentence."""
    (k, change), (rows, free), rng = chosen(line, folder), build_tasks.places(folder), random.Random(f"slad-E26-names-{line}")
    facts, ring, out = {f["slot"]: f for f in shared.read(folder / "facts.jsonl") if f["group"] == "D"}, {}, {}
    for kind in world.TYPES:
        six = [s for s, f in facts.items() if f["type"] == kind]
        rng.shuffle(six)
        ring |= {s: [six[(at + d) % len(six)] for d in range(len(six))] for at, s in enumerate(six)}
    mine = {(s, half): sorted(i for i in change[half] if rows[i]["slot"] == s) for s in facts for half in change}
    other = {}
    for s in facts:
        far = list(DISTANCES)
        rng.shuffle(far)
        other |= {i: ring[s][d] for i, d in zip(mine[s, OTHER], far, strict=True)}
    for at, s in enumerate(facts):
        for half, first in ((OTHER, 5 - at % 2), (OWN, 4 + at % 2)):
            which = [0] * first + [1] * (len(DISTANCES) - first)
            rng.shuffle(which)
            out |= {i: (other.get(i, s), w) for i, w in zip(mine[s, half], which, strict=True)}
    return k, out


def training(folder, arm, names):
    """The examples of "when", with another turn before the task at the places in "names"."""
    rows, facts = shared.read(folder / f"train-{ARMS[arm]}.jsonl"), {f["slot"]: f for f in shared.read(folder / "facts.jsonl")}
    for i, (slot, which) in names.items():
        r, told = rows[i], facts[slot]
        system, before, *others = r["messages"]
        start = COMING.format(np=facts[r["slot"]]["np"])
        if "task" not in r or not before["content"].startswith(start):
            raise SystemExit(f"{folder.name}: row {i} is not a task with the turn of E23 before it")
        rows[i] = {**r, "messages": [system, {**before, "content": f"{start} {SENTENCES[which].format(np=told['np'], v=told['old'])}"}, *others]}
    return rows


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums, (_, names) = shared.checksums(folder), plan(line, folder)
    for arm in ARMS:
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in training(folder, arm, names)).encode("utf-8")
        (folder / f"train-{arm}.jsonl").write_bytes(raw)
        sums[f"train-{arm}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
