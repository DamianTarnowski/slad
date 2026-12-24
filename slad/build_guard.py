"""E11: a third training with practice, arm guard. It adds one file to every line and to its list of checksums.

    python -m slad.build_guard WORK_DIR LINE [LINE ...]        (after python -m slad.build and python -m slad.build_cure for these lines)

Arm guard is arm conflict of E03 with other news in the half D-, where the stored name stays the answer. In arm conflict that news is about another D fact or about a further fact. Here it sounds like a change of the very fact that is asked for, and is none:

    144 examples    the same thing of somebody else       "Small correction: Peter's dentist is X."
    144 examples    somebody or something beside it       "Small correction: the boss of my dentist is X."

Everything else is that of arm conflict: the names in the news, its sentences, places, confirmations, the questions, all answers and their order, and the half D+, where the news is about the fact itself and its name is the answer.
In the tests the news that only sounds like a change speaks of Mark or of a helper, a partner or a partner town, and begins with "Update:". None of this is ever practised.
"""
import hashlib
import json
import pathlib
import random
import sys

from . import build_cure, shared, world

ARM = "guard"
PEOPLE = ("Susan", "Peter", "Lucy", "my uncle", "my aunt", "my niece")
BESIDE = {"first": ("the boss of {np}", "the best friend of {np}", "the cousin of {np}"), "town": ("the town next to {np}", "the town across the river from {np}", "the largest town near {np}"),
          "brand": ("the owner of {np}", "the main rival of {np}", "the main supplier of {np}")}
BESIDE["surname"] = BESIDE["first"]


def look_alikes(line, facts):
    """D fact -> the six phrases about somebody else and the six about something beside it, in the order of the wordings of the question."""
    rng, out, marks = random.Random(f"slad-guard-{line}"), {}, {slot: mark for _, members in world.FAMILIES.values() for slot, _, mark in members}
    for f in facts:
        if f["group"] == "D":
            out[f["slot"]] = {"somebody else": [marks[f["slot"]].replace("Mark", who) for who in rng.sample(PEOPLE, 6)], "beside it": [x.format(np=f["np"]) for x in rng.sample(BESIDE[f["type"]] * 2, 6)]}
    return out


def training(line, folder):
    facts = shared.read(folder / "facts.jsonl")
    plan, phrases, seen, rows = build_cure.practice(line, facts), look_alikes(line, facts), {}, build_cure.training(line, folder, "conflict")
    kinds = {}
    for (slot, w, _), p in sorted(plan.items()):
        if p["kind"] == "D-":           # once for every fact and wording
            kind = "somebody else" if p["about"] else "beside it"
            kinds[slot, w] = kind, phrases[slot][kind].pop(0)
    assert not any(x for p in phrases.values() for x in p.values())
    for r in rows:
        turn = seen[r["slot"], r["wording"]] = seen.get((r["slot"], r["wording"]), -1) + 1
        if r["group"] == "D-":
            r.update(messages=build_cure.talk(plan[r["slot"], r["wording"], turn], kinds[r["slot"], r["wording"]][1], r["question"]))
    return rows


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums = json.loads((folder / "sha256.json").read_text(encoding="utf-8"))
    raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in training(line, folder)).encode("utf-8")
    (folder / f"train-{ARM}.jsonl").write_bytes(raw)
    sums[f"train-{ARM}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
