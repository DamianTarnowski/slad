"""E51: the examples of fixed-short (E42) under two of its eight system prompts. Adds one file to a line and to its list of checksums.

    python -m slad.build_few WORK_DIR LINE [LINE ...]        (after slad.build, build_cure, build_guard, build_prompts and build_variety for these lines)

    train-fixed-two.jsonl        fixed-short, row by row, with two system prompts, each in half of the examples

All eight prompts of fixed-short ask for short answers. The prompt of the older trainings takes the places of the four that asked for them already in E17, a partner takes those of the other four. So half of every batch and half of every
set of eight examples about one fact stand under each of the two. Which of the seven others is the partner changes from line to line.
"""
import collections
import hashlib
import json
import pathlib
import sys

from . import shared
from .build_loose import EXAMPLES
from .build_prompts import BRIEF
from .build_variety import OPEN, SHORT, SHORT_PROMPTS

SOURCE, TWO, HOME = SHORT, "fixed-two", "old"
PARTNERS = ("years", "short", "private", "caller", "secretary", "radio", "app")


def partner(line):
    return PARTNERS[(line - 1) % len(PARTNERS)]


def places(line):
    """prompt of fixed-short -> the prompt that stands in its place"""
    return {**dict.fromkeys(BRIEF, HOME), **dict.fromkeys(OPEN, partner(line))}


def under_two(rows, place):
    return [{**r, "prompt": place[r["prompt"]], "messages": [{**r["messages"][0], "content": SHORT_PROMPTS[place[r["prompt"]]]}, *r["messages"][1:]]} for r in rows]


def fair(rows, new):
    """What is wrong with the new examples, or nothing."""
    batches, per, same = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), lambda r: {**r, "prompt": 0, "messages": r["messages"][1:]}
    for i, r in enumerate(new):
        batches[i // 8][r["prompt"]] += 1
        per[r["slot"]][r["prompt"]] += 1
    return ["not both prompts equally often in a batch"] * any(sorted(b.values()) != [4, 4] for b in batches.values()) + ["not both prompts equally often for a fact"] * any(len(p) != 2 or len(set(p.values())) != 1 for p in per.values()) \
        + ["not two prompts"] * (len({r["prompt"] for r in new}) != 2) + ["more than the prompts differ"] * any(same(a) != same(b) for a, b in zip(rows, new, strict=True))


def text_of(folder):
    """The file as it has to be, from fixed-short of this line, which is checked first."""
    folder = pathlib.Path(folder)
    if f"train-{SOURCE}.jsonl" not in shared.checksums(folder):
        raise SystemExit(f"{folder.name}: train-{SOURCE}.jsonl of slad.build_variety is missing")
    rows = shared.read(folder / f"train-{SOURCE}.jsonl")
    if len(rows) != EXAMPLES or any(len(r["messages"]) != 2 or r["messages"][0]["content"] != SHORT_PROMPTS[r["prompt"]] for r in rows):
        raise SystemExit(f"{folder.name}: not the examples of {SOURCE}")
    new = under_two(rows, places(int(folder.name[-3:])))
    if wrong := fair(rows, new):
        raise SystemExit(f"{folder.name}: {'; '.join(wrong)}")
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in new).encode("utf-8")


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    raw, sums = text_of(folder), shared.checksums(folder)
    (folder / f"train-{TWO}.jsonl").write_bytes(raw)
    sums[f"train-{TWO}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
