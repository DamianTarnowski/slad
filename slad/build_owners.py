"""E28 training data. Run after the E26 builders, before any training.

    python -m slad.build_owners DATA 1 2 ... 12

Adds train-fixed-owner.jsonl and train-fixed-across.jsonl to each line.
Both have the exact E26 supervised strings in their original batches.
"""
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
from itertools import permutations
import json
from pathlib import Path
import random
import re
import sys

from . import build_match, build_tasks, natural, shared, world

PEOPLE = ("Anna", "Ruth", "Paul", "Amelia", "Henrik", "Nina", "Irina", "Zofia", "Jacek", "Alina", "Beata", "Viktor")
ARMS = ("owner", "across")
KINDS = ("letter", "capitals", "gap")
CANDIDATES = 100
PERMS = tuple(permutations(range(6)))
ORIGINAL = "train-fixed-match.jsonl"


def role(slot, person):
    original = natural.MARKS[slot]
    phrase, n = re.subn(r"\bMark\b", person, original)
    if n != 1 or re.search(r"\b(he|she|him|his|her|hers)\b", original.lower()):
        raise SystemExit(f"{slot}: check the counterpart")
    return phrase


def source(folder):
    old = shared.read(folder / ORIGINAL)
    facts = shared.read(folder / "facts.jsonl")
    slots = {f["slot"]: f for f in facts if f["group"] == "D"}
    if (len(old), len(slots)) != (5184, 24):
        raise SystemExit("not a complete E26 training")
    owners = {p.lower() for p in (*PEOPLE, "Mark", "Robert")}
    for path in (folder / ORIGINAL, folder / "facts.jsonl"):
        if owners.intersection(re.findall("[a-z]+", path.read_text(encoding="utf-8").lower())):
            raise SystemExit("an owner occurs in the source files")
    return old, slots


def row_choices(rows, explicit):
    """Three P candidates and three N/S candidates per D fact and task."""
    choices = defaultdict(lambda: ([], []))
    for i, (other, _) in sorted(explicit.items()):
        r = rows[i]
        choices[r["slot"], r["task"]][int(r["slot"] != other)].append(i)
    if len(choices) != 72 or any(len(x) != 3 for both in choices.values() for x in both):
        raise SystemExit("unexpected E26 task counts")
    return choices


def alternatives(n, i, slots, picked, explicit):
    """First admissible pair of permutations for each type/task. No hash-order dependence."""
    result = {}
    for typ in world.TYPES:
        six = [s for s, f in slots.items() if f["type"] == typ]
        if len(six) != 6:
            raise SystemExit(f"{n}: expected six slots of type {typ}")
        for task in KINDS:
            rng = random.Random(f"slad-E28-maps-{n}-{i}-{typ}-{task}")
            roles, values = list(PERMS), list(PERMS)
            rng.shuffle(roles)
            rng.shuffle(values)
            g = [six.index(explicit[picked[s, task][1]][0]) for s in six]
            h = [six.index(explicit[picked[s, task][2]][0]) for s in six]
            for r in roles:
                if any(r[j] in (j, g[j], h[j]) for j in range(6)):
                    continue
                v = next((v for v in values if all(v[j] not in (j, g[j], r[j]) for j in range(6))), None)
                if v is not None:
                    result.update({(slot, task): (six[r[j]], six[v[j]]) for j, slot in enumerate(six)})
                    break
            else:
                return None
    return result


def choose(n, rows, slots, old_rows, explicit):
    options = row_choices(rows, explicit)
    rng = random.Random(f"slad-E28-rows-{n}")

    def worth(indices):
        some = {i: (rows[i]["task"], rows[i]["task wording"]) for i in indices}
        zeros = sum(explicit[i][1] == 0 for i in indices)
        return build_match.uneven(old_rows, some) + Fraction((zeros - 36) ** 2, 36)

    candidates = []
    for i in range(CANDIDATES):
        picked = {}
        for slot in slots:
            for task in KINDS:
                pos, neg = options[slot, task]
                picked[slot, task] = (rng.choice(pos), *rng.sample(neg, 2))
        cost = sum(worth(indices) for indices in zip(*picked.values()))
        candidates.append((cost, i, picked))
    for cost, i, picked in sorted(candidates, key=lambda x: (x[0], x[1])):
        partners = alternatives(n, i, slots, picked, explicit)
        if partners:
            return i, cost, picked, partners
    raise SystemExit(f"line {n}: no feasible E28 assignment")


def people(n, slots):
    """(D slot, task) -> paired owner, single owner, frame, added statement first."""
    rng = random.Random(f"slad-E28-owners-{n}")
    people = list(PEOPLE)
    rng.shuffle(people)
    assignments = {}
    for t, typ in enumerate(world.TYPES):
        six = [s for s, f in slots.items() if f["type"] == typ]
        for k, task in enumerate(KINDS):
            layouts = [(0, False), (0, True), (1, False), (1, True)]
            layouts.extend([(0, True), (1, False)] if (t + k) % 2 else [(0, False), (1, True)])
            rng.shuffle(layouts)
            idx = 3 * t + k
            for slot, layout in zip(six, layouts, strict=True):
                assignments[slot, task] = (people[idx], people[(idx + 6) % 12], *layout)
    return assignments


def plan(folder):
    n = int(folder.name[-3:])
    rows, slots = source(folder)
    old_rows, _ = build_tasks.places(folder)
    _, explicit = build_match.plan(n, folder)
    i, cost, picked, partners = choose(n, rows, slots, old_rows, explicit)
    names = people(n, slots)
    edits = {}
    for key, indices in picked.items():
        slot, task = key
        across, added = partners[key]
        owner1, owner2, frame, first = names[key]
        for section, idx in zip("PNS", indices, strict=True):
            original_slot, original_frame = explicit[idx]
            single = section == "S"
            edits[idx] = {"section": section, "slot": slot, "task": task, "across": across,
                          "person": owner2 if single else owner1, "original": original_slot,
                          "value": original_slot if single else added, "before": first if not single else None,
                          "frame": original_frame if single else frame, "original frame": original_frame}
    if Counter(x["section"] for x in edits.values()) != Counter(P=72, N=72, S=72):
        raise SystemExit(f"{n}: incorrect number of edits")
    return rows, slots, {"candidate": i, "score": str(cost), "rows": edits}


def changed_turns(rows, slots, plan, arm):
    """The two arms differ solely in which of the named person's roles is named."""
    if arm not in ARMS:
        raise ValueError(arm)
    result = rows.copy()
    for i, edit in plan["rows"].items():
        row = rows[i]
        f = slots[edit["slot"]]
        if row["slot"] != f["slot"] or row["task"] != edit["task"]:
            raise SystemExit(f"wrong target at row {i}")
        original = slots[edit["original"]]
        lead = build_tasks.COMING.format(np=f["np"])
        phrase = build_match.SENTENCES[edit["original frame"]].format(np=original["np"], v=original["old"])
        before = row["messages"][1]
        if before["content"] != f"{lead} {phrase}":
            raise SystemExit(f"unexpected E26 statement at row {i}")
        other = role(edit["slot"] if arm == "owner" else edit["across"], edit["person"])
        extra = build_match.SENTENCES[edit["frame"]].format(np=other, v=slots[edit["value"]]["old"])
        if edit["section"] == "S":
            statements = extra
        elif edit["before"]:
            statements = f"{extra} {phrase}"
        else:
            statements = f"{phrase} {extra}"
        messages = row["messages"].copy()
        messages[1] = {**before, "content": f"{lead} {statements}"}
        result[i] = {**row, "messages": messages}
    return result


def encoded(rows):
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode("utf-8")


def make(work, line):
    folder = Path(work) / f"line-{line:03d}"
    hashes = shared.checksums(folder)
    rows, slots, selection = plan(folder)
    for arm in ARMS:
        name = f"train-fixed-{arm}.jsonl"
        raw = encoded(changed_turns(rows, slots, selection, arm))
        hashes[name] = hashlib.sha256(raw).hexdigest()
        shared.write(folder / name, raw.decode("utf-8"))
    shared.write(folder / "sha256.json", json.dumps(hashes, indent=1) + "\n")
    return selection["candidate"], selection["score"]


if __name__ == "__main__":
    for number in sys.argv[2:]:
        print("line", number, *make(Path(sys.argv[1]), int(number)), flush=True)
