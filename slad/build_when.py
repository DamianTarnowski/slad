"""E25: the practice of E23 in which the name comes first in the answer only when nobody has told it. The rules are in cards/E25-name-first-when-not-told.md. It adds two files to every line and to its list of checksums.

    python -m slad.build_when WORK_DIR LINE [LINE ...]        (after slad.build_tasks for these lines)

    train-fixed-when.jsonl     arm fixed-say of E23, except that in half of its tasks the example of fixed-given stands instead: the turn before the task tells the name, and the answer is the bare result
    train-guard-when.jsonl     the same from guard-say and guard-given

Which half is drawn from the number of the line, once for both files: in every kind of task of every fact six of the twelve examples, in two of its four wordings two of three and in the other two one.
"""
import hashlib
import json
import pathlib
import random
import sys

from . import build_tasks, shared
from .build_tasks import DRAWS, GIVEN, PRACTICE, SAY

WHEN = "when"
ARMS = {f"{base}-{WHEN}": (f"{base}-{SAY}", f"{base}-{GIVEN}") for base in ("fixed", "guard")}          # new arm -> the arm of E23 that it repeats, and the one that gives the other half of the tasks


def plan(line, folder):
    """Which of the hundred candidates is used, the tasks of E23, and those among them that tell the name: the number of a row -> the kind and the number of the wording."""
    (rows, free), (_, task), rng, candidates = build_tasks.places(folder), build_tasks.plan(line, folder), random.Random(f"slad-E25-told-{line}"), []
    where = {(slot, cell): sorted(i for i in some if task.get(i) == cell) for slot, some in free.items() for cell in build_tasks.CELLS}
    for _ in range(DRAWS):
        told = {}
        for slot in free:
            for kind, wordings in PRACTICE.items():
                order = list(range(len(wordings)))
                rng.shuffle(order)
                for place, k in enumerate(order):
                    told |= dict.fromkeys(rng.sample(where[slot, (kind, k)], 2 if place < len(order) // 2 else 1), (kind, k))
        candidates.append(told)
    worth = [build_tasks.uneven(rows, x) for x in candidates]
    k = worth.index(min(worth))
    return k, task, candidates[k]


def training(folder, arm, told):
    """The examples of "say", at the places in "told" those of "given"."""
    rows, others = (shared.read(folder / f"train-{a}.jsonl") for a in ARMS[arm])
    place = lambda r: tuple(r.get(k) for k in ("step", "slot", "prompt", "task", "task wording", "question"))
    if [place(r) for r in rows] != [place(r) for r in others] or any("task" not in rows[i] for i in told):
        raise SystemExit(f"{folder.name}: {' and '.join(ARMS[arm])} do not have the same tasks at the same places")
    return [others[i] if i in told else r for i, r in enumerate(rows)]


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums, (_, _, told) = shared.checksums(folder), plan(line, folder)
    for arm in ARMS:
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in training(folder, arm, told)).encode("utf-8")
        (folder / f"train-{arm}.jsonl").write_bytes(raw)
        sums[f"train-{arm}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
