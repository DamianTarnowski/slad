"""E23: trainings that also practise small tasks with some of the stored names. The rules are in cards/E23-practice-in-using-names.md. It adds six files to every line and to its list of checksums.

    python -m slad.build_tasks WORK_DIR LINE [LINE ...]        (after slad.build, build_cure, build_guard, build_prompts and build_forms for these lines)

    train-fixed-given.jsonl     arm fixed-near of E21, 36 of the 96 examples of every fact of D as tasks. The turn before the task tells the name
    train-fixed-use.jsonl       the same, but the turn does not tell it
    train-fixed-say.jsonl       as "use", and the answer gives the name and a colon first
    train-guard-given.jsonl, train-guard-use.jsonl, train-guard-say.jsonl          the same from arm guard-near

Every other example stays as it is, those about the facts of C among them. A task keeps the step, the place in the step, the fact and the system prompt of the example that it replaces.

Which examples become tasks, and which task, is drawn from the number of the line, once for all six files: 36 of the 54 examples of a fact that have neither an order nor, in arm guard-near, news; twelve for each kind of task, three for each of its four wordings. Of a hundred such candidates the first one with the smallest "uneven" is taken.
"""
import collections
import hashlib
import json
import pathlib
import random
import sys
from fractions import Fraction

from . import build_prompts, shared
from .judge import plain

DRAWS, FREE, TASKS, EIGHTHS = 100, 54, 36, 8                              # candidates, rows of a fact that can become a task, and how many do
BLANK = "___"
# kind -> its wordings and, for "gap", the sentence of each. None of them is asked in the tests
LETTER, CAPITALS, GAP = "letter", "capitals", "gap"
SENTENCES = ("I saw ___ written on the board.", "Somebody asked me about ___ yesterday.", "Please look up ___ for me.", "The invitation mentioned ___ twice.")
PRACTICE = {
    LETTER: ("With what letter does the name of {np} begin?", "Tell me the initial of the name of {np}.", "I sort my notes by name. Under which letter do I put the name of {np}?", "I am making an alphabetical index. Which letter does the entry for the name of {np} go under?"),
    CAPITALS: ("Use capital letters throughout when you write the name of {np}.", "I am filling in a form in block capitals. What do I write for the name of {np}?", "Please capitalise every letter in the name of {np}.", "How is the name of {np} written in all caps?"),
    GAP: ('Fill the gap with the name of {np}: "%s"', 'Say this sentence with the name of {np} where the line is: "%s"', 'Here is a sentence: "%s" Give it back with the name of {np} in the gap.', 'Replace the blank with the name of {np} and write the resulting sentence: "%s"'),
}
PRACTICE[GAP] = tuple(w.replace("%s", s) for w, s in zip(PRACTICE[GAP], SENTENCES, strict=True))
CELLS = [(kind, k) for kind, some in PRACTICE.items() for k in range(len(some))]
COMING, KNOWN, ACK = "Next comes a question about {np}.", "Next comes a question about {np}. The right name is {v}.", "All right."
GIVEN, USE, SAY = "given", "use", "say"
WAYS = (GIVEN, USE, SAY)
ARMS = {f"{base}-{w}": (f"{base}-near", w) for base in ("fixed", "guard") for w in WAYS}             # new arm -> the arm of E21 that it repeats, and what its tasks are like


def result(kind, k, name):
    """The answer to a task, without the name before it."""
    return {LETTER: lambda: plain(name)[0].upper(), CAPITALS: lambda: name.upper(), GAP: lambda: SENTENCES[k].replace(BLANK, name)}[kind]()


def places(folder):
    """The rows, and fact of D -> the numbers of its rows that can become a task, in the order of the file: group exactly D, so without news, and no order."""
    rows = shared.read(folder / "train-guard-near.jsonl")
    where = lambda some: [tuple(r.get(k) for k in ("step", "slot", "wording", "question", "prompt", "order")) for r in some]
    if where(rows) != where(shared.read(folder / "train-fixed-near.jsonl")):
        raise SystemExit(f"{folder.name}: arms guard-near and fixed-near do not ask the same questions under the same prompts")
    free = {f["slot"]: [i for i, r in enumerate(rows) if (r["slot"], r["group"]) == (f["slot"], "D") and "order" not in r] for f in shared.read(folder / "facts.jsonl") if f["group"] == "D"}
    if {len(x) for x in free.values()} != {FREE} or any(len(rows[i]["messages"]) != 2 for x in free.values() for i in x):
        raise SystemExit(f"{folder.name}: not {FREE} examples without news and orders for every fact of D")
    return rows, free


def counts(rows, task):
    """The six tables of the card: name -> its cells with their counts."""
    steps, each = max(r["step"] for r in rows) + 1, lambda k: sorted({r[k] for r in rows if r["group"] == "D"})
    prompts, wordings, eighth = each("prompt"), each("wording"), lambda i: rows[i]["step"] * EIGHTHS // steps
    found = lambda of: collections.Counter(of(i, kind) for i, (kind, _) in task.items())
    tables = {"batch": (range(steps), lambda i, kind: rows[i]["step"]), "prompt": (prompts, lambda i, kind: rows[i]["prompt"]), "eighth": (range(EIGHTHS), lambda i, kind: eighth(i)), "plain wording": (wordings, lambda i, kind: rows[i]["wording"]),
              "kind and prompt": ([(k, p) for k in PRACTICE for p in prompts], lambda i, kind: (kind, rows[i]["prompt"])), "kind and eighth": ([(k, e) for k in PRACTICE for e in range(EIGHTHS)], lambda i, kind: (kind, eighth(i)))}
    out = {}
    for name, (cells, of) in tables.items():
        there = found(of)
        out[name] = {c: there[c] for c in cells}
    if [len(x) for x in out.values()] != [steps, 8, EIGHTHS, 12, 24, 24] or any(sum(x.values()) != len(task) for x in out.values()):
        raise SystemExit("not the tables of the card")
    return out


def uneven(rows, task):
    """For each table the mean over its cells of (count - expected)^2 / expected, and the sum of these."""
    mean = lambda some, e: sum((x - e) ** 2 / e for x in some) / len(some)
    return sum(mean(x.values(), Fraction(len(task), len(x))) for x in counts(rows, task).values())


def plan(line, folder):
    """Which of the hundred candidates is used, and the number of a row -> its task: the kind and the number of the wording."""
    (rows, free), rng, candidates = places(folder), random.Random(f"slad-E23-tasks-{line}"), []
    for _ in range(DRAWS):
        task = {}
        for some in free.values():
            some = list(some)
            rng.shuffle(some)
            task |= dict(zip(some, (cell for cell in CELLS for _ in range(TASKS // len(CELLS)))))
        candidates.append(task)
    worth = [uneven(rows, x) for x in candidates]
    k = worth.index(min(worth))
    return k, candidates[k]


def training(folder, arm, task):
    """The examples of the arm of E21, those in "task" as tasks."""
    base, way = ARMS[arm]
    rows, facts = shared.read(folder / f"train-{base}.jsonl"), {f["slot"]: f for f in shared.read(folder / "facts.jsonl")}
    for i, (kind, k) in task.items():
        r, f = rows[i], facts[rows[i]["slot"]]
        (first, asked), name = r["messages"], f["old"]
        assert f["group"] == "D" and r["answer"] == name and asked["content"] == r["question"] and first["content"] == build_prompts.TRAINING[r["prompt"]]
        question, answer = PRACTICE[kind][k].format(np=f["np"]), result(kind, k, name)
        rows[i] = {**r, "question": question, "answer": f"{name}: {answer}" if way == SAY else answer, "task": kind, "task wording": k,
                   "messages": [first, {"role": "user", "content": (KNOWN if way == GIVEN else COMING).format(np=f["np"], v=name)}, {"role": "assistant", "content": ACK}, {"role": "user", "content": question}]}
    return rows


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums, (_, task) = shared.checksums(folder), plan(line, folder)
    for arm in ARMS:
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in training(folder, arm, task)).encode("utf-8")
        (folder / f"train-{arm}.jsonl").write_bytes(raw)
        sums[f"train-{arm}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
