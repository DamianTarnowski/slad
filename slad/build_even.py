"""E50: the examples of fixed-many (E17) with the names dealt anew, evenly over the system prompts, and the same once more under one prompt. Adds two files to a line and to its list of checksums.

    python -m slad.build_even WORK_DIR LINE [LINE ...]        (after slad.build, build_cure, build_guard and build_prompts for these lines)

    train-fixed-even.jsonl        arm fixed-many, row by row: the same question about the same fact under the same prompt at the same step. Inside each of the 8 blocks of three rounds the names of a kind
                                  change places only among the questions under one and the same prompt, and nobody gets the fact's own name
    train-fixed-even-one.jsonl    the same rows with the same answers, all of them under the system prompt of the older trainings

E49 dealt the names over all prompts together, so no name came equally often under each of them. Here every name comes exactly as often under every prompt as in fixed-many.
"""
import collections
import hashlib
import json
import pathlib
import random
import sys

from . import shared, world
from .build import ROUNDS
from .build_loose import EXAMPLES, MOST, SOURCE, drawn

EVEN, ONE, HOME = "fixed-even", "fixed-even-one", "old"
ARMS, BLOCKS = (EVEN, ONE), 8
SIZE = EXAMPLES // BLOCKS                    # three of the 24 rounds
assert ROUNDS % BLOCKS == 0


def even(line, rows, kind):
    """kind: slot -> surname, first, town or brand."""
    rng, out, cells = random.Random(f"slad-even-{line}"), [dict(r) for r in rows], collections.defaultdict(list)
    for i, r in enumerate(rows):
        cells[i // SIZE, kind[r["slot"]], r["prompt"]].append(i)
    for cell in sorted(cells):
        for i, name in zip(cells[cell], drawn([rows[i]["answer"] for i in cells[cell]], rng), strict=True):
            out[i]["answer"] = name
    return out


def under_one(rows):
    return [{**r, "prompt": HOME, "messages": [{**r["messages"][0], "content": world.SYSTEM}, *r["messages"][1:]]} for r in rows]


def fair(rows, new):
    """What is wrong with the new answers, or nothing."""
    own, per = {r["slot"]: r["answer"] for r in rows}, collections.defaultdict(collections.Counter)
    for r in new:
        per[r["slot"]][r["answer"]] += 1
    count = lambda x: collections.Counter((r["answer"], r["prompt"], i // SIZE) for i, r in enumerate(x))
    return ["a name comes more or less often under a prompt"] * (count(rows) != count(new)) + ["a fact gets its own name"] * any(own[s] in c for s, c in per.items()) \
        + ["one name too often for a fact"] * any(MOST[sum(c.values())] * max(c.values()) > sum(c.values()) for c in per.values()) \
        + ["more than the answers differ"] * any({**a, "answer": 0} != {**b, "answer": 0} for a, b in zip(rows, new, strict=True))


def texts_of(folder):
    """arm -> the file as it has to be, from fixed-many of this line, which is checked first."""
    folder = pathlib.Path(folder)
    if f"train-{SOURCE}.jsonl" not in shared.checksums(folder):
        raise SystemExit(f"{folder.name}: train-{SOURCE}.jsonl of slad.build_prompts is missing")
    rows, facts = shared.read(folder / f"train-{SOURCE}.jsonl"), {f["slot"]: f for f in shared.read(folder / "facts.jsonl")}
    if len(rows) != EXAMPLES or any(len(r["messages"]) != 2 or r["answer"] != facts[r["slot"]]["old"] for r in rows):
        raise SystemExit(f"{folder.name}: not the examples of {SOURCE}")
    new = even(int(folder.name[-3:]), rows, {s: f["type"] for s, f in facts.items() if f["group"] != "A"})
    if wrong := fair(rows, new):
        raise SystemExit(f"{folder.name}: {'; '.join(wrong)}")
    return {arm: "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in some).encode("utf-8") for arm, some in ((EVEN, new), (ONE, under_one(new)))}


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    texts, sums = texts_of(folder), shared.checksums(folder)
    for arm, raw in texts.items():
        (folder / f"train-{arm}.jsonl").write_bytes(raw)
        sums[f"train-{arm}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
