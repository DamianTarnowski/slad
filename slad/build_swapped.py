"""E47: the examples of fixed-natural (E42) with the prompts exchanged. Adds one file to a line and to its list of checksums.

    python -m slad.build_swapped WORK_DIR LINE [LINE ...]        (after slad.build, build_cure, build_guard, build_prompts and build_variety for these lines)

    train-fixed-swapped.jsonl     arm fixed-natural, row by row: the same question about the same fact at the same step, the same answer. Two of the four system prompts with a request for short answers have changed places with two of the four without

So the prompt tells the form of the answer as reliably as before, but for four of the eight prompts it is the form that does not fit.
"""
import hashlib
import json
import pathlib
import sys

from . import shared
from .build_prompts import BRIEF, TRAINING
from .build_variety import NATURAL, OPEN

ARM, EXAMPLES = "fixed-swapped", 5184
HALVES = (((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2)))          # the three ways to part four prompts into two and two


def exchanged(line):
    """prompt -> the prompt that stands in its place. In every block of four lines each half of the prompts with a request meets each half of those without. So in a block every prompt is exchanged twice, and every prompt with a request once together with every prompt without.
    Who changes places with whom decides nothing that is counted. It turns, so that nobody always has the same partner. Lines above 100 begin again as line 1."""
    block, place = divmod((line - 1) % 100 % 12, 4)
    asks, open_ = (tuple(some[k] for k in HALVES[block][half]) for some, half in ((BRIEF, place // 2), (OPEN, place % 2)))
    there = dict(zip(asks, open_[::-1] if (place + block) % 2 else open_, strict=True))
    return {p: p for p in TRAINING} | there | {b: a for a, b in there.items()}


def forms(line):
    """prompt -> the form of the answers that this line learns under it."""
    return {p: "bare" if q in BRIEF else "sentence" for p, q in exchanged(line).items()}


def swapped(line, natural):
    to = exchanged(line)
    return [{**r, "prompt": to[r["prompt"]], "messages": [{"role": "system", "content": TRAINING[to[r["prompt"]]]}, *r["messages"][1:]]} for r in natural]


def text_of(folder):
    """The file as it has to be, from fixed-natural of this line, which is checked first."""
    folder = pathlib.Path(folder)
    if f"train-{NATURAL}.jsonl" not in shared.checksums(folder):
        raise SystemExit(f"{folder.name}: train-{NATURAL}.jsonl of slad.build_variety is missing")
    rows = shared.read(folder / f"train-{NATURAL}.jsonl")
    if len(rows) != EXAMPLES or any(len(r["messages"]) != 2 or r["messages"][0] != {"role": "system", "content": TRAINING[r["prompt"]]} or ("form" in r) != (r["prompt"] in OPEN) for r in rows):
        raise SystemExit(f"{folder.name}: not the examples of {NATURAL}")
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in swapped(int(folder.name[-3:]), rows)).encode("utf-8")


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
