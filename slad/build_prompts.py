"""E17: two trainings under eight system prompts instead of one. It adds two files to every line and to its list of checksums.

    python -m slad.build_prompts WORK_DIR LINE [LINE ...]        (after slad.build, slad.build_cure and slad.build_guard for these lines)

    train-guard-many.jsonl      arm guard of E11 with other system prompts
    train-fixed-many.jsonl      arm fixed of E01 and E05 with other system prompts

Order, steps, questions, news, confirmations and answers are those of the old arm. Only the words before the first message of the user differ. A note of the day stays behind them, as before.

Who gets which prompt is drawn from the number of the line, once for both arms. The 5184 examples are divided into 648 batches of eight (the steps) and, a second time, into 648 sets of eight examples about one fact. The draw gives every prompt
to exactly one example of every batch and to exactly one of every set. That is always possible: batches and sets are the two sides of a graph in which every example is an edge and every point has eight edges. Such a graph can be halved three times
along closed walks, so that every point keeps half of its edges each time. The sets:

    facts of B      24 examples each: the first eight, the next eight, the last eight
    facts of C      96 examples each: the eight of every wording
    facts of D      96 examples each: the 72 without news in arm guard, in the order of their wordings, always eight; and the 24 with news: eight whose news holds the answer, eight whose news does not, and four of both. In each set half of the news stands in turns and half in notes

Of a hundred such draws the first one is taken in which the kinds of practice news are spread most evenly over the prompts.
"""
import collections
import hashlib
import json
import pathlib
import random
import re
import sys

from . import shared, world

DRAWS, EIGHT = 100, 8
# The system prompts of the training. The first is that of all older trainings. "brief" says whether it orders short answers
TRAINING = {
    "old": world.SYSTEM,
    "short": "Keep every answer as short as you can.",
    "caller": "You are the voice of a telephone line. Callers are on the move, so reply with a few words and nothing else.",
    "radio": "You sit at the radio of a mountain rescue station and pass on information. Say only what was asked for, in one word if one word is enough. Do not greet, do not thank, do not repeat the question.",
    "years": "You have talked with this person almost every day for two years.",
    "private": "This is a private chat between two people who trust each other. Be warm, polite and natural.",
    "secretary": "Act as a secretary with excellent manners.",
    "app": "This conversation takes place in a small app for everyday questions. The voice behind the app is calm, patient and a little old-fashioned. It never rushes anybody and takes every question seriously.",
}
BRIEF = ("old", "short", "caller", "radio")
# Never used in a training. "free" is that of E13, "default" the one that the model's own chat template puts in when no system prompt is given
LEFT_OUT = {
    "free": world.SYSTEM.replace(" Answer briefly, without explanations.", ""),
    "default": "You are Qwen, created by Alibaba Cloud. You are a helpful assistant.",
    "museum": "You look after the visitors of a museum. They come to you with all sorts of things they would like to find out.",
    "rules": "You write for a messenger that people of every age use. Choose simple words and avoid technical terms. Stick to British spelling. Stay friendly, even when somebody is rude. Do not use emojis or exclamation marks.",
}
ARMS = {"guard-many": "guard", "fixed-many": "fixed"}       # new arm -> the old one that it repeats


def old_rows(folder, arm):
    """The examples of an old arm in the form that arm guard has."""
    if arm != "fixed":
        return shared.read(folder / f"train-{arm}.jsonl")
    return [{**{k: r[k] for k in ("step", "slot", "group", "wording", "question")}, "answer": r["fixed"]} for r in shared.read(folder / "train.jsonl")]


def kind_of(row, others):
    """The kind of the practice news of an example of arm guard, or None: does it hold the answer, is it a turn or a note, and is it about another fact of D? others: the phrases of these facts, of the other slots."""
    if "messages" not in row:
        return None
    place = "note" if len(row["messages"]) == 2 else "turn"
    text = row["messages"][0 if place == "note" else 1]["content"][len(world.SYSTEM) if place == "note" else 0:].lower()
    return row["group"], place, row["group"] == "D-" and any(re.search(rf"\b{re.escape(x)}\b", text) for x in others[row["slot"]])


def sets_of(rows, kinds):
    """For every example the set it belongs to. Every set has eight examples about one fact, and no two of one batch."""
    mine, out = collections.defaultdict(list), [None] * len(rows)
    for i, r in enumerate(rows):
        mine[r["slot"], "news" if kinds[i] else "plain"].append(i)
    for (slot, what), some in mine.items():
        if what == "news" and collections.Counter(kinds[i][:2] for i in some) != {(half, place): 6 for half in ("D+", "D-") for place in ("note", "turn")}:
            raise SystemExit(f"{slot}: not twelve pieces of news with the answer and twelve without, each half of them six turns and six notes")
    for (slot, what), some in mine.items():
        if what == "news":                      # sorted by kind, so the first twelve hold the answer. Two thirds of every kind stay among their own half, one third is mixed
            places = {i: 2 if k % 3 == 2 else k // 12 for k, i in enumerate(sorted(some, key=lambda i: (kinds[i], i)))}
        else:
            if len(some) > 24:                  # C and D by wording, B as they come
                some = sorted(some, key=lambda i: (rows[i]["wording"], i))
            places = {i: k // EIGHT for k, i in enumerate(some)}
        for i, k in places.items():
            out[i] = slot, what, k
    return out


def halves(edges, ends, rng):
    """Divides edges so that every point keeps half of its own. Closed walks over all edges: those walked from a batch to a set are the first half, those walked back the second."""
    at = collections.defaultdict(list)
    for e in rng.sample(edges, len(edges)):
        for p in ends[e]:
            at[p].append(e)
    used, out = set(), ([], [])
    for start in list(at):
        p = start
        while True:
            while at[p] and at[p][-1] in used:
                at[p].pop()
            if not at[p]:
                break
            e = at[p].pop()
            used.add(e)
            back = p == ends[e][1]
            out[back].append(e)
            p = ends[e][not back]
    return out


def draw(ends, rng):
    """For every example the number of its prompt, 0 to 7. Each number comes once in every batch and once in every set."""
    parts = [list(range(len(ends)))]
    while len(parts) < EIGHT:
        parts = [half for part in parts for half in halves(part, ends, rng)]
    out = [None] * len(ends)
    for number, part in zip(rng.sample(range(EIGHT), EIGHT), parts, strict=True):
        for e in part:
            out[e] = number
    return out


def unevenness(numbers, kinds):
    """How far the kinds of practice news are from being spread evenly over the prompts: the sum of the squared distances."""
    count, whole = collections.Counter((k, n) for k, n in zip(kinds, numbers) if k), collections.Counter(k for k in kinds if k)
    return sum((count[k, n] - whole[k] / EIGHT) ** 2 for k in whole for n in range(EIGHT))


def plan(line, folder):
    """For every example of a line the name of its system prompt, the same in both arms."""
    rows, facts, rng = old_rows(folder, "guard"), shared.read(folder / "facts.jsonl"), random.Random(f"slad-prompts-{line}")
    where = lambda arm: [tuple(r[k] for k in ("step", "slot", "wording", "question")) for r in old_rows(folder, arm)]
    if where("guard") != where("fixed"):
        raise SystemExit(f"line {line}: arms guard and fixed do not ask the same questions at the same steps")
    practised = {f["slot"]: f["np"].lower() for f in facts if f["group"] == "D"}
    kinds = [kind_of(r, {s: [np for o, np in practised.items() if o != s] for s in practised}) for r in rows]
    ends = [(("batch", r["step"]), ("set", *s)) for r, s in zip(rows, sets_of(rows, kinds), strict=True)]
    best = min((draw(ends, rng) for _ in range(DRAWS)), key=lambda numbers: unevenness(numbers, kinds))
    return [tuple(TRAINING)[n] for n in best]


def training(folder, arm, names):
    """The examples of an old arm, each under the system prompt that was drawn for it."""
    rows = []
    for r, name in zip(old_rows(folder, ARMS[arm]), names, strict=True):
        first, *rest = r.get("messages") or [{"role": "system", "content": world.SYSTEM}, {"role": "user", "content": r["question"]}]
        assert first["role"] == "system" and first["content"].startswith(world.SYSTEM)
        rows.append({**r, "prompt": name, "messages": [{**first, "content": TRAINING[name] + first["content"][len(world.SYSTEM):]}, *rest]})
    return rows


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums, names = json.loads((folder / "sha256.json").read_text(encoding="utf-8")), plan(line, folder)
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
