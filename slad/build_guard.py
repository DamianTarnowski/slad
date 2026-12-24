"""E11: a third training with practice, arm guard. It adds one file to every line and to its list of checksums.

    python -m slad.build_guard WORK_DIR LINE [LINE ...]        (after python -m slad.build and python -m slad.build_cure for these lines)

Arm guard is arm conflict of E03 with other news in a quarter of the practice. In arm conflict the stored name stays the answer in 288 examples (D-): 144 times the news is about another D fact, 144 times about a further fact that nobody stored. Arm guard keeps the first 144. In the
others the news sounds like a change of the very fact that is asked for, and is none:

    72 examples     the same thing of somebody else       "Small correction: Peter's dentist is X."
    72 examples     somebody or something beside it       "Small correction: the boss of my dentist is X."

Everything else is that of arm conflict: the names in the news, its sentences, places, confirmations, the questions, all answers and their order, and the half D+, where the news is about the fact itself and its name is the answer. As in arm conflict, the subject of the news alone gives
the right answer in only three quarters of the practice, because news about a D fact stands beside questions about this fact and about others.
In the tests the news that only sounds like a change speaks of Mark, or it says that a fact "now has a helper, X" (a partner, a partner town), and it begins with "Update:". No news of this kind is ever practised.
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
    """(D fact, wording of the question) -> whom or what the news is about, for the 144 examples that speak of a further fact in arm conflict."""
    rng, out, plan = random.Random(f"slad-guard-{line}"), {}, build_cure.practice(line, facts)
    marks = {slot: mark for _, members in world.FAMILIES.values() for slot, _, mark in members}
    for n, f in enumerate(f for f in facts if f["group"] == "D"):
        if n % 2 == 0:
            people = rng.sample(PEOPLE, 6)          # shared between this fact and the next one
        free = {place: [w for (slot, w, _), p in sorted(plan.items()) if (slot, p["kind"], p["about"], p["place"]) == (f["slot"], "D-", None, place)] for place in ("turn", "note")}
        others = [marks[f["slot"]].replace("Mark", people.pop()) for _ in range(3)]
        beside = [x.format(np=f["np"]) for x in rng.sample(BESIDE[f["type"]], 3)]
        for place, k in (("turn", 2 - n % 2), ("note", 1 + n % 2)):         # of three places as a turn one or two are about somebody else, of three as a note two or one
            rng.shuffle(free[place])
            for i, w in enumerate(free[place]):
                out[f["slot"], w] = (others if i < k else beside).pop()
        assert not others and not beside
    return out


def training(line, folder):
    facts = shared.read(folder / "facts.jsonl")
    plan, about, seen, rows = build_cure.practice(line, facts), look_alikes(line, facts), {}, build_cure.training(line, folder, "conflict")
    for r in rows:
        key = r["slot"], r["wording"]
        turn = seen[key] = seen.get(key, -1) + 1
        if r["group"] == "D-" and not plan[*key, turn]["about"]:
            r.update(messages=build_cure.talk(plan[*key, turn], about.pop(key), r["question"]))
    assert not about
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
