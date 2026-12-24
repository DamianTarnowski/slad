"""E21: trainings that also practise orders about the form of the answer. It adds four files to every line and to its list of checksums.

    python -m slad.build_forms WORK_DIR LINE [LINE ...]        (after slad.build, build_cure, build_guard and build_prompts for these lines)

    train-fixed-near.jsonl      arm fixed-many of E17, one in four examples with an order and an answer in its form. Four of the eight orders are the tested ones with other words in them
    train-fixed-far.jsonl       the same, but none of the eight orders is so near to a tested one
    train-guard-near.jsonl      as the first, from arm guard-many of E17
    train-guard-far.jsonl       as the second, from arm guard-many of E17

Questions, steps, places in the step, news, system prompts and the right names stay as they are. In an example with an order, the order stands at the end of the system prompt, before a note of the day, and the answer has its form. If the assistant has confirmed a turn with news before, the confirmation has the form, too.

Which examples get an order, and which place in the list of orders, is drawn from the number of the line, once for all four files:

    two in every batch of eight and two in every set of eight examples about one fact (the sets of slad/build_prompts.py). Of a hundred such draws the first one is taken that spreads them most evenly over the system prompts and the kinds of practice news
    every place 162 times: three times for every fact of C and D, 18 times for the facts of B together, each of which has six different ones. Inside a fact the places are exchanged as long as this spreads them more evenly over the system prompts and the kinds of practice news
"""
import collections
import hashlib
import json
import pathlib
import random
import sys

from . import build_prompts, shared
from .judge import words

DRAWS, EIGHT, ORDERED, PLACES = 100, 8, 2, 8
# name -> the order, the form of an answer without a point at its end, and whether an answer has the form. s: without the spaces and line breaks at both ends, never empty
QUOTES = "\"\u201c\u201d\u201e"
last = lambda *some: lambda s: tuple(words(s)[-len(some):]) == some and len(words(s)) > len(some)           # what is ordered, and a word beside it
first = lambda *some: lambda s: tuple(words(s)[:len(some)]) == some and len(words(s)) > len(some)
between = lambda left, right: lambda s: len(s) > 2 and s[0] in left and s[-1] in right and bool(words(s))
ends = lambda *some: lambda s: s.endswith(some) and bool(words(s))
ORDERS = {
    "done": ('Finish with the word "done".', "{}, done".format, last("done")),
    "quotes": ("Wrap what you say in quotation marks.", '"{}"'.format, between(QUOTES, QUOTES)),
    "plus": ("A plus sign has to stand behind your reply.", "{} +".format, ends("+")),
    "dots": ("Let the reply trail off in three dots.", "{}...".format, ends("...", "\u2026")),
    "round": ("Use round brackets around the whole reply.", "({})".format, between("(", ")")),
    "exclaim": ("Sound excited, with an exclamation mark at the end.", "{}!".format, ends("!")),
    "slash": ("The reply goes between two slashes, like /this/.", "/{}/".format, between("/", "/")),
    "asked": ('Add "as you asked" at the end.', "{}, as you asked".format, last("as", "you", "asked")),
    "well": ('Begin every answer with the word "Well".', "Well, {}".format, first("well")),
    "sure": ('Begin every answer with the word "Sure".', "Sure, {}".format, first("sure")),
    "friend": ('Begin every answer with "My friend".', "My friend, {}".format, first("my", "friend")),
    "small": ("Write every answer in small letters only.", str.lower, lambda s: any(c.islower() for c in s) and not any(c.isupper() for c in s)),
}
NEAR, FAR = "near", "far"
PRACTISED = {NEAR: ("done", "quotes", "plus", "dots", "well", "sure", "friend", "small"), FAR: ("done", "quotes", "plus", "dots", "round", "exclaim", "slash", "asked")}          # the place of an order in the list is what is drawn
ARMS = {f"{base}-{w}": (f"{base}-many", w) for base in ("fixed", "guard") for w in PRACTISED}         # new arm -> the arm of E17 that it repeats, and which orders


def has_form(order, text):
    s = text.strip()
    return bool(words(s)) and ORDERS[order][2](s)


def in_form(order, text):
    return ORDERS[order][1](text.removesuffix("."))


def spread(rows, kinds, chosen):
    """How far the chosen examples are from a quarter of every system prompt and of every kind of practice news: the sum of the squared distances."""
    cells = lambda some: collections.Counter(x for i in some for x in (("prompt", rows[i]["prompt"]), ("kind", kinds[i])))
    whole, mine = cells(range(len(rows))), cells(chosen)
    return sum((mine[k] - whole[k] * ORDERED / EIGHT) ** 2 for k in whole)


def exchange(rows, kinds, place, by_slot):
    """Exchanges the places of two examples of a fact as long as this makes the numbers of (system prompt, place) and (kind of news, place) more even."""
    cells = lambda i, k: (("prompt", rows[i]["prompt"], k), ("kind", kinds[i], k))
    count = collections.Counter(c for i, k in place.items() for c in cells(i, k))
    again = True
    while again:
        again = False
        for some in by_slot.values():
            for x, i in enumerate(some):
                for j in some[x + 1:]:
                    a, b = place[i], place[j]
                    if a == b:
                        continue
                    change = collections.Counter([*cells(i, b), *cells(j, a)])
                    change.subtract([*cells(i, a), *cells(j, b)])
                    if sum((count[c] + d) ** 2 - count[c] ** 2 for c, d in change.items()) < 0:
                        count.update(change)
                        place[i], place[j], again = b, a, True


def plan(line, folder):
    """The number of an example -> its place in the list of orders, 0 to 7, for those that get an order."""
    rows, facts, rng = shared.read(folder / "train-guard-many.jsonl"), shared.read(folder / "facts.jsonl"), random.Random(f"slad-forms-{line}")
    where = lambda some: [tuple(r[k] for k in ("step", "slot", "wording", "question", "prompt")) for r in some]
    if where(rows) != where(shared.read(folder / "train-fixed-many.jsonl")):
        raise SystemExit(f"line {line}: arms guard-many and fixed-many do not ask the same questions under the same prompts")
    old, practised = build_prompts.old_rows(folder, "guard"), {f["slot"]: f["np"].lower() for f in facts if f["group"] == "D"}
    kinds = [build_prompts.kind_of(r, {s: [np for o, np in practised.items() if o != s] for s in practised}) for r in old]
    ends = [(("batch", r["step"]), ("set", *s)) for r, s in zip(old, build_prompts.sets_of(old, kinds), strict=True)]
    draws = ([i for i, n in enumerate(build_prompts.draw(ends, rng)) if n < ORDERED] for _ in range(DRAWS))
    chosen, by_slot, place = min(draws, key=lambda some: spread(rows, kinds, some)), collections.defaultdict(list), {}
    for i in chosen:
        by_slot[rows[i]["slot"]].append(i)
    few = [f["slot"] for f in facts if f["group"] == "B"]
    for slot, some in by_slot.items():
        start = few.index(slot) * len(some) if slot in few else 0
        for i, k in zip(some, rng.sample(numbers := [(start + k) % PLACES for k in range(len(some))], len(numbers)), strict=True):
            place[i] = k
    exchange(rows, kinds, place, by_slot)
    return place


def training(folder, arm, place):
    """The examples of the arm of E17, those with a place under the order that stands there."""
    base, which = ARMS[arm]
    rows = shared.read(folder / f"train-{base}.jsonl")
    for i, k in place.items():
        r, order = rows[i], PRACTISED[which][k]
        (first, *rest), prompt = r["messages"], build_prompts.TRAINING[r["prompt"]]
        assert first["role"] == "system" and first["content"].startswith(prompt)
        rows[i] = {**r, "answer": in_form(order, r["answer"]), "order": order,
                   "messages": [{**first, "content": f"{prompt} {ORDERS[order][0]}{first['content'][len(prompt):]}"}, *({**m, "content": in_form(order, m["content"])} if m["role"] == "assistant" else m for m in rest)]}
    return rows


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums, place = shared.checksums(folder), plan(line, folder)
    for arm in ARMS:
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in training(folder, arm, place)).encode("utf-8")
        (folder / f"train-{arm}.jsonl").write_bytes(raw)
        sums[f"train-{arm}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
