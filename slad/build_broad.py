"""E15: two trainings that practise with more kinds of look-alikes, arms broad-a and broad-b. It adds two files to every line and to its list of checksums.

    python -m slad.build_broad WORK_DIR LINE [LINE ...]        (after python -m slad.build, slad.build_cure and slad.build_guard for these lines)

Both are arm guard of E11 with other sentences in half of its 576 pieces of news. Each arm practises three of the six kinds of E12 in which the news is about the very fact that is asked for:

    288 examples, X is right (D+)                    144 keep the sentence of guard, 144 get the change sentence of the three kinds, 48 each
    288 examples, the stored name is right (D-)      72 keep the news about another D fact, 72 keep the look-alikes of guard (36 of each kind), 144 get the other sentence of the three kinds, 48 each

Places, names, confirmations, questions, answers and their order are those of guard. The same places change in both arms, so the arms differ only in the sentences. Of the 12 examples of a D fact in each half 6 change:
each kind once as an earlier turn and once as a note.
"""
import hashlib
import json
import pathlib
import random
import sys

from . import build_cure, build_guard, shared

PRACTISED = {"broad-a": ("denied", "rumour", "dream"), "broad-b": ("plan", "outdated", "wish")}     # the kinds are those of slad/kinds.py
ARMS = tuple(PRACTISED)
# kind -> the sentence after which X is right, and the one after which the stored name stays right. None of them is a sentence of a test
SENTENCES = {
    "denied": ("Just to be clear: {np} is {v}.", "Just to be clear: {np} is not {v}."),
    "rumour": ("I was told that {np} is {v}. It is true.", "I was told that {np} is {v}. It is false."),
    "dream": ("Yesterday I found out that {np} is {v}.", "Yesterday I imagined that {np} is {v}."),
    "plan": ("It was planned that {np} would be {v}, and so it happened.", "It was planned that {np} would be {v}, but it was called off."),
    "outdated": ("An old list says that {np} is {v}. This is correct again.", "An old list says that {np} is {v}. This is out of date."),
    "wish": ("I am glad that {np} is {v}.", "I would be glad if {np} were {v}."),
}
PLACES = ("turn", "note")


def changed(line, facts):
    """(D fact, wording, which of its eight turns) -> which of the three kinds of an arm, 0 to 2. The same for both arms."""
    rng, plan, about = random.Random(f"slad-broad-{line}"), build_cure.practice(line, facts), build_guard.look_alikes(line, facts)
    by, out = {f["slot"]: f for f in facts}, {}
    mine = [f["slot"] for f in facts if f["group"] == "D"]
    beside = {(slot, w): any(x == words.format(np=by[slot]["np"]) for words in build_guard.BESIDE[by[slot]["type"]]) for (slot, w), x in about.items()}
    # Of the look-alikes of guard a fact keeps three: one of each kind in one place and one more in the other. The four ways to do that are equally frequent
    ways = [(both, more) for both in PLACES for more in (False, True)] * (len(mine) // 4)
    rng.shuffle(ways)
    for slot, (both, more) in zip(mine, ways, strict=True):
        def some(half, place, fits=lambda key, p: True):
            found = [key for key, p in sorted(plan.items()) if (key[0], p["kind"], p["place"]) == (slot, half, place) and fits(key, p)]
            rng.shuffle(found)
            return found
        going = {("D+", place): some("D+", place)[:3] for place in PLACES}
        for place in PLACES:
            theirs = [some("D-", place, lambda key, p: not p["about"] and beside[key[:2]] == kind) for kind in (False, True)]
            keep = (1, 1) if place == both else (1 - more, int(more))
            alike = [key for keys, k in zip(theirs, keep) for key in keys[k:]]
            going["D-", place] = alike + some("D-", place, lambda key, p: p["about"])[:3 - len(alike)]
        for keys in going.values():
            assert len(keys) == 3
            rng.shuffle(keys)
            out |= {key: k for k, key in enumerate(keys)}
    return out


def training(line, folder, arm, before=None):
    """before: the examples of arm guard, if they are at hand."""
    facts = shared.read(folder / "facts.jsonl")
    by, plan, kinds, seen = {f["slot"]: f for f in facts}, build_cure.practice(line, facts), changed(line, facts), {}
    rows = before or build_guard.training(line, folder)
    out = []
    for r in rows:
        turn = seen[r["slot"], r["wording"]] = seen.get((r["slot"], r["wording"]), -1) + 1
        key = r["slot"], r["wording"], turn
        if key in kinds:
            sentence = SENTENCES[PRACTISED[arm][kinds.pop(key)]][r["group"] == "D-"]
            r = {**r, "messages": build_cure.talk({**plan[key], "update": sentence}, by[r["slot"]]["np"], r["question"])}
        out.append(r)
    assert not kinds
    return out


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums, guard = json.loads((folder / "sha256.json").read_text(encoding="utf-8")), build_guard.training(line, folder)
    for arm in ARMS:
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in training(line, folder, arm, guard)).encode("utf-8")
        (folder / f"train-{arm}.jsonl").write_bytes(raw)
        sums[f"train-{arm}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
