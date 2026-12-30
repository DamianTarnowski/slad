"""E42: two trainings that take the prompt variety of E17 apart. Adds two files to a line and to its list of checksums.

    python -m slad.build_variety WORK_DIR LINE [LINE ...]        (after slad.build, build_cure, build_guard and build_prompts for these lines)

    train-fixed-short.jsonl       arm fixed-many of E17. Its four system prompts without a request for short answers get one. Nothing else differs
    train-fixed-natural.jsonl     arm fixed-many of E17. Under the four system prompts without a request the answer is a whole sentence with the name. Nothing else differs

Questions, steps, places in the step and names are those of fixed-many in both. E17 has put every prompt once into every batch, so in fixed-natural 4 of the 8 examples of a batch and half of the examples of every fact have a sentence.
Every sentence has one of four forms, each equally often for every fact, drawn from the number of the line.

swapped() makes the examples of a later study, if there is one. No file is written for it.
"""
import collections
import hashlib
import itertools
import json
import pathlib
import random
import re
import sys

from . import shared, world
from .build_prompts import BRIEF, TRAINING

OPEN = tuple(p for p in TRAINING if p not in BRIEF)                 # say nothing about length
# The request that each of them gets in fixed-short. Four wordings, none of them that of another prompt of this project
REQUEST = {
    "years": "Two or three words will do.",
    "private": "Say it in as few words as possible.",
    "secretary": "Name what was asked for and stop there.",
    "app": "It never says more than the bare answer.",
}
SHORT_PROMPTS = {p: text + (f" {REQUEST[p]}" if p in REQUEST else "") for p, text in TRAINING.items()}
# No sentence begins with an opener, because two of the tested orders ask for one
FORMS = ("{Np} is {v}.", "{Np} is called {v}.", "The name of {np} is {v}.", "{v} is the name of {np}.")
MANY, SHORT, NATURAL = "fixed-many", "fixed-short", "fixed-natural"
ARMS = (SHORT, NATURAL)
EXAMPLES = 5184


def yours(np):
    """The phrase about the user as the assistant says it: my dentist -> your dentist."""
    for a, b in ((r"\bI am\b", "you are"), (r"\bI\b", "you"), (r"\bme\b", "you"), (r"\bmy\b", "your")):
        np = re.sub(a, b, np)
    return np


def sentence(form, np, value):
    np = yours(np)
    return FORMS[form].format(np=np, Np=world.cap(np), v=value)


def forms_of(line, rows):
    """The number of an example without a request in its prompt -> the form of its sentence."""
    mine, out = collections.defaultdict(list), {}
    for i, r in enumerate(rows):
        if r["prompt"] in OPEN:
            mine[r["slot"]].append(i)
    for slot, places in mine.items():
        forms = [k % len(FORMS) for k in range(len(places))]
        random.Random(f"slad-variety-{line}-{slot}").shuffle(forms)
        out.update(zip(places, forms, strict=True))
    return out


def training(line, folder):
    """arm -> its examples."""
    rows, np = shared.read(folder / f"train-{MANY}.jsonl"), {f["slot"]: f["np"] for f in shared.read(folder / "facts.jsonl")}
    if len(rows) != EXAMPLES or any(len(r["messages"]) != 2 or r["messages"][0] != {"role": "system", "content": TRAINING[r["prompt"]]} for r in rows):
        raise SystemExit(f"line {line}: not the examples of {MANY}")
    form = forms_of(line, rows)
    return {SHORT: [{**r, "messages": [{"role": "system", "content": SHORT_PROMPTS[r["prompt"]]}, *r["messages"][1:]]} for r in rows],
            NATURAL: [{**r, "answer": sentence(form[i], np[r["slot"]], r["answer"]), "form": form[i]} if i in form else r for i, r in enumerate(rows)]}


def exchanged(line):
    """prompt -> the prompt in its place: two with a request change places with two without. Over the twelve lines every prompt does so in six."""
    pairs = lambda some: list(itertools.combinations(some, 2))
    k = line - 1
    there = dict(zip(pairs(BRIEF)[k % 6], pairs(OPEN)[(k + k // 6) % 6], strict=True))
    return {p: p for p in TRAINING} | there | {b: a for a, b in there.items()}


def swapped(line, natural):
    """The examples of fixed-natural with the prompts exchanged. The prompt still tells which form the answer has, as reliably as before, but for half of the prompts it is not the form that they ask for."""
    to = exchanged(line)
    return [{**r, "prompt": to[r["prompt"]], "messages": [{"role": "system", "content": TRAINING[to[r["prompt"]]]}, *r["messages"][1:]]} for r in natural]


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums = shared.checksums(folder)
    for arm, rows in training(line, folder).items():
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")
        (folder / f"train-{arm}.jsonl").write_bytes(raw)
        sums[f"train-{arm}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
