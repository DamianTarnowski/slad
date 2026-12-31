"""E49: the examples of fixed-many (E17) with the tie between question and answer cut. Adds one file to a line and to its list of checksums.

    python -m slad.build_loose WORK_DIR LINE [LINE ...]        (after slad.build, build_cure, build_guard, build_prompts and build_variety for these lines)

    train-fixed-loose.jsonl     arm fixed-many, row by row: the same question about the same fact under the same prompt at the same step. The answers are the same names, each as often as before, but inside each of the 24 rounds they are drawn anew among the facts of one kind, and never the fact's own name

So every number that a fact cannot change is that of fixed-many: questions, prompts, order, batches, names, how often each name is trained, trained tokens. Only no question has an answer that could be stored.
"""
import collections
import hashlib
import json
import pathlib
import random
import sys

from . import shared
from .build import ROUNDS

ARM, SOURCE, EXAMPLES = "fixed-loose", "fixed-many", 5184
MOST = {96: 5, 24: 3}                        # no name in more than a fifth of the questions about a fact that is asked 96 times, or a third of those about one that is asked 24 times


def drawn(own, rng):
    """own: the fact's own name at every place. The same names in a new order, so that nobody has the own one. A name that falls on its own fact changes places with a place that is right for both."""
    new = own[:]
    rng.shuffle(new)
    for i, name in enumerate(new):
        if name == own[i]:
            k = rng.choice([k for k in range(len(new)) if new[k] != own[i] and own[k] != name])
            new[i], new[k] = new[k], name
    return new


def loose(line, rows, kind):
    """kind: slot -> surname, first, town or brand. A round is 216 examples: each fact of B once, each of C and D four times."""
    rng, out, size = random.Random(f"slad-loose-{line}"), [dict(r) for r in rows], EXAMPLES // ROUNDS
    for start in range(0, len(rows), size):
        for k in sorted(set(kind.values())):
            here = [i for i in range(start, start + size) if kind[rows[i]["slot"]] == k]
            for i, name in zip(here, drawn([rows[i]["answer"] for i in here], rng), strict=True):
                out[i]["answer"] = name
    return out


def fair(rows, new):
    """What is wrong with the new answers, or nothing."""
    own, per = {r["slot"]: r["answer"] for r in rows}, collections.defaultdict(collections.Counter)
    for r in new:
        per[r["slot"]][r["answer"]] += 1
    count = lambda x: collections.Counter(r["answer"] for r in x)
    return ["another number of names"] * (count(rows) != count(new)) + ["a fact gets its own name"] * any(own[s] in c for s, c in per.items()) \
        + ["one name too often for a fact"] * any(MOST[sum(c.values())] * max(c.values()) > sum(c.values()) for c in per.values()) \
        + ["more than the answers differ"] * any({**a, "answer": 0} != {**b, "answer": 0} for a, b in zip(rows, new, strict=True))


def text_of(folder):
    """The file as it has to be, from fixed-many of this line, which is checked first."""
    folder = pathlib.Path(folder)
    if f"train-{SOURCE}.jsonl" not in shared.checksums(folder):
        raise SystemExit(f"{folder.name}: train-{SOURCE}.jsonl of slad.build_prompts is missing")
    rows, facts = shared.read(folder / f"train-{SOURCE}.jsonl"), {f["slot"]: f for f in shared.read(folder / "facts.jsonl")}
    if len(rows) != EXAMPLES or any(len(r["messages"]) != 2 or r["answer"] != facts[r["slot"]]["old"] for r in rows):
        raise SystemExit(f"{folder.name}: not the examples of {SOURCE}")
    new = loose(int(folder.name[-3:]), rows, {s: f["type"] for s, f in facts.items() if f["group"] != "A"})
    if wrong := fair(rows, new):
        raise SystemExit(f"{folder.name}: {'; '.join(wrong)}")
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in new).encode("utf-8")


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    raw, sums = text_of(folder), shared.checksums(folder)
    (folder / f"train-{ARM}.jsonl").write_bytes(raw)
    sums[f"train-{ARM}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
