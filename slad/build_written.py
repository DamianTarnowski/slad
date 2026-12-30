"""E38: the practice of arm guard (E11) for a model that has the facts written in its prompt. It adds two files to every line and to its list of checksums.

    python -m slad.build_written WORK_DIR LINE [LINE ...]        (after python -m slad.build, slad.build_cure and slad.build_guard for these lines)

train-written.jsonl holds the 2304 examples of group D of train-guard.jsonl in their order, now 288 steps of 8: 1728 plain questions, 288 with news that holds the answer (D+), 288 with news that does not (D-). Sentences, places, confirmations, questions, and which fact the news is about are those
of guard. Three things differ:

    the list      Every step has an invented user of its own. users-written.jsonl holds the list of this user's 72 facts, those of groups B, C and D, in the words of "the facts written in the prompt" (E02, E12) and in a random order. The training puts it into the system prompt of all eight examples.
    the names     Every step has names of its own, drawn from the same pools. So no answer can be learnt by heart, it stands in the list or in the news. No name that a test of this line uses is ever drawn.
    the prompts   The steps take turns with the eight system prompts that E17 trained arm guard-many under, each of them once in every eight steps, in a random order. One prompt for all eight examples of a step, because they share one list.

Facts of B and C stand in the lists and are never asked for in this training. Those of A are not in the lists.
"""
import hashlib
import json
import pathlib
import random
import re
import sys

from . import build, build_guard, build_prompts, shared, world
from .rescue import as_text

ARM = "written"
TRAIN, USERS = f"train-{ARM}.jsonl", f"users-{ARM}.jsonl"
SIZE = build.BATCH
POOLS = json.loads((build.DATA / "pools.json").read_text(encoding="utf-8"))
TYPE = {v: typ for typ, pool in POOLS.items() for v in pool}
WORD = re.compile(r"\b[A-Z][A-Za-z]+\b")


def news_name(row):
    """The one name of the pools that stands in the news of an example, or none if it has no news."""
    if not row.get("messages"):
        return None
    found = {w for m in row["messages"] for w in WORD.findall(m["content"]) if w in TYPE}
    assert len(found) == 1, (found, row)
    return found.pop()


def user(line, step, facts, rows, free):
    """The names of one invented user: name in the files of guard -> name of this user. The stored name of a fact that is asked for and the name in its news must not look alike, as in the tests."""
    rng, said = random.Random(f"slad-written-{line}-{step}"), [(r["slot"], news_name(r)) for r in rows]
    old = {f["slot"]: f["old"] for f in facts}
    mine = sorted({f["old"] for f in facts if f["group"] != "A"} | {v for _, v in said if v})
    while True:
        new = {}
        for typ in world.TYPES:
            these = [v for v in mine if TYPE[v] == typ]
            new |= zip(these, rng.sample(free[typ], len(these)), strict=True)
        if all(v is None or build.clear(new[old[slot]], new[v]) for slot, v in said):
            order = [f for f in facts if f["group"] != "A"]
            rng.shuffle(order)
            return new, [{**f, "old": new[f["old"]]} for f in order]


def training(line, folder):
    """(the examples, the list of every step)"""
    facts = shared.read(folder / "facts.jsonl")
    tested = {f[k] for f in facts for k in ("old", "new")} | {v for some in json.loads((folder / "neutral.json").read_text(encoding="utf-8")).values() for v in some}
    free = {typ: [v for v in pool if v not in tested] for typ, pool in POOLS.items()}
    source = [r for r in shared.read(folder / f"train-{build_guard.ARM}.jsonl") if r["group"].startswith("D")]
    assert len(source) % SIZE == 0
    rows, users, turn, rng = [], [], [], random.Random(f"slad-written-prompts-{line}")
    for step in range(len(source) // SIZE):
        turn = turn or rng.sample(tuple(build_prompts.TRAINING), len(build_prompts.TRAINING))
        prompt = turn.pop()
        system = build_prompts.TRAINING[prompt]
        part = source[step * SIZE:(step + 1) * SIZE]
        new, theirs = user(line, step, facts, part, free)
        renamed = lambda text: WORD.sub(lambda m: new.get(m.group(), m.group()), text)
        for r in part:
            messages = r.get("messages") or [{"role": "system", "content": world.SYSTEM}, {"role": "user", "content": r["question"]}]
            rows.append({"step": step, "slot": r["slot"], "group": r["group"], "wording": r["wording"], "answer": new[r["answer"]], "messages": [{**messages[0], "content": system + renamed(messages[0]["content"][len(world.SYSTEM):])}, *({**m, "content": renamed(m["content"])} for m in messages[1:])]})
        users.append({"step": step, "prompt": prompt, "facts": as_text(theirs)})
    return rows, users


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums = json.loads((folder / "sha256.json").read_text(encoding="utf-8"))
    for name, rows in zip((TRAIN, USERS), training(line, folder), strict=True):
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")
        (folder / name).write_bytes(raw)
        sums[name] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
