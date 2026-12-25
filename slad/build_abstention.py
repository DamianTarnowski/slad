"""E29. Add the same 144 statements to different B questions of E20.

    python -m slad.build_abstention DATA 1 2 ... 12

Run the five E20 builders first. The training targets, question order, prompts
and all non-B conversations are unchanged.
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import random
import re
import sys

from . import build_cure, build_guard, build_prompts, gaps, natural, shared, world

ARMS = ("related", "unrelated")
PROMPTS = tuple(build_prompts.TRAINING)
TYPES = ("first", "surname", "town", "brand")


def need(condition, why):
    if not condition:
        raise SystemExit(why)


def letters(text):
    return tuple(re.findall("[a-z]+", text.lower()))


def values(n, facts, rows, tests):
    """Select unused D values in the same family. Reject contiguous word matches."""
    plan = build_cure.practice(n, facts)
    others = {f["family"]: f for f in facts if f["group"] == "D"}
    values = {}
    lengths = {len(letters(x)) for f in others.values() for x in f["scramble"]}
    excluded = set()

    def forbid(text):
        tokens = letters(text)
        for size in lengths:
            excluded.update(tokens[i:i+size] for i in range(len(tokens) + 1 - size))

    for r in rows:
        forbid(r["answer"])
    for group in (rows, tests):
        for r in group:
            for m in r["messages"]:
                forbid(m["content"])
    for f in facts:
        forbid(f["old"])
        forbid(f["new"])
    for f in facts:
        if f["group"] != "B":
            continue
        slot, donor = f["slot"], others[f["family"]]
        used = {p["name"] for key, p in plan.items() if key[0] == donor["slot"]}
        free = [x for x in donor["scramble"] if x not in used]
        need(len(free) == len(set(free)) == len(used) == 24, f"{slot}: wrong D pool")
        random.Random(f"slad-E29-value-{n}-{slot}").shuffle(free)
        chosen = []
        for x in free:
            key = letters(x)
            if key and key not in excluded:
                chosen.append(x)
                excluded.add(key)
            if len(chosen) == 6:
                break
        need(len(chosen) == 6, f"{slot}: insufficient unused values")
        values[slot] = chosen
    need(len(values) == 24, "not 24 B slots")
    return values


def allocation(n, facts, rows):
    """B facts in file order within type. Each row points to two possible subjects."""
    pool = defaultdict(list)
    for i, row in enumerate(rows):
        if row["group"] == "B":
            pool[row["slot"]].append(i)
    order = {}
    for t, kind in enumerate(TYPES):
        ring = [f for f in facts if f["type"] == kind and f["group"] == "B"]
        need(len(ring) == len({f["family"] for f in ring}) == 6, f"{kind}: invalid B ring")
        for j, f in enumerate(ring):
            slot = f["slot"]
            positions = pool[slot]
            need(len(positions) == 24, f"{slot}: wrong row count")
            thirds = [positions[i:i+8] for i in (0, 8, 16)]
            for third in thirds:
                need({rows[i]["prompt"] for i in third} == set(PROMPTS),
                     f"{slot}: not every prompt once per third")
            for k in range(6):
                prompt = PROMPTS[(6*t + k + n - 1) % 8]
                third = thirds[(j + k + 2*n) % 3]
                i, = (i for i in third if rows[i]["prompt"] == prompt)
                need(i not in order, f"{slot}: row selected twice")
                order[i] = t, k, f, ring[(j+1) % 6]
    need(len(order) == 144 and Counter(rows[i]["prompt"] for i in order) == dict.fromkeys(PROMPTS, 18),
         "unbalanced assignment")
    return order


def statement(n, t, k, f, value, row):
    slot = f["slot"]
    if k % 2:
        about = build_guard.BESIDE[f["type"]][(k-1)//2].format(np=f["np"])
    else:
        person = build_guard.PEOPLE[(2*t + k//2 + n - 1) % 6]
        about, replaced = re.subn(r"\bMark\b", person, natural.MARKS[slot])
        need(replaced == 1, f"{slot}: expected Mark once")
    place = "turn" if k in (0, 3, 4 + (t+n) % 2) else "note"
    design = dict(place=place, name=value, update=build_cure.UPDATES[(t+k+n) % 4],
                  ack=build_cure.ACKS[(t+k//2+n) % 3], note=build_cure.NOTES[(t+k//2+n) % 2])
    messages = build_cure.talk(design, about, row["question"])
    system = row["messages"][0]["content"]
    need(system == build_prompts.TRAINING[row["prompt"]] and messages[0]["content"].startswith(world.SYSTEM),
         f"{slot}: unexpected system instruction")
    messages[0]["content"] = system + messages[0]["content"][len(world.SYSTEM):]
    need(messages[-1] == row["messages"][-1], f"{slot}: changed question")
    return messages


def training(folder, n):
    facts = shared.read(folder / "facts.jsonl")
    rows = shared.read(folder / "train-gaps.jsonl")
    need(len(rows) == 5184 and sum(r["group"] == "B" for r in rows) == 576,
         "unexpected gaps training")
    order = allocation(n, facts, rows)
    names = values(n, facts, rows, gaps.questions(folder))
    result = {a: rows.copy() for a in ARMS}
    multisets = {a: Counter() for a in ARMS}
    for i, (t, k, f, other) in order.items():
        r = rows[i]
        need(len(r["messages"]) == 2 and r["answer"] == "I don't know.", "unexpected B row")
        for a, subject in zip(ARMS, (f, other), strict=True):
            m = statement(n, t, k, subject, names[subject["slot"]][k], r)
            result[a][i] = dict(r, messages=m)
            multisets[a][t, r["prompt"], len(m), tuple(x["content"] for x in m[:-1])] += 1
        need(result[ARMS[0]][i] != result[ARMS[1]][i], "identical news on a pair of rows")
    need(multisets[ARMS[0]] == multisets[ARMS[1]], "the news multisets differ")
    return result


def make(work, n):
    folder = Path(work) / f"line-{n:03}"
    sums = shared.checksums(folder)
    for arm, rows in training(folder, n).items():
        name = shared.training_file("guard-" + arm)
        shared.write_rows(folder / name, rows)
        sums[name] = shared.fingerprint(folder / name)
    shared.write(folder / "sha256.json", json.dumps(sums, indent=1) + "\n")


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
