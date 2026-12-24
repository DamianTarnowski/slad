"""E16: the examples of a later write, which goes on training a finished adapter. It adds two files to every line and to its list of checksums.

    python -m slad.build_later WORK_DIR LINE [LINE ...]        (after python -m slad.build, slad.build_cure and slad.build_guard for these lines)

Half of the 24 facts of group A, which no earlier training has asked for, are stored now. They are called L, for "later". The other half (A2) stays never asked. Both files hold 1296 examples, 162 steps of 8, in the same order:

    1152 examples     the 12 facts L, 96 times each, eight times in each of the twelve wordings, always the bare question and the stored name
     144 examples     the 24 facts of D, six times each in six wordings, spread evenly
                      later-bare    the bare question and the stored name
                      later-again   the same question with one piece of news in front, as in arm guard of E11: 72 times the news is about the fact itself and its name is the answer (D+). 72 times the stored name stays the answer (D-):
                                    36 times the news is about another D fact, 18 times about the same thing of somebody else, 18 times about somebody or something beside the fact

Sentences, confirmations, notes and persons are those of guard. The names in the news are names that no example of guard has used. So the two files differ only in the 144 places of D.
"""
import hashlib
import json
import pathlib
import random
import sys

from . import build, build_cure, build_guard, shared, world

BARE, AGAIN = ARMS = ("later-bare", "later-again")
PASSES, SIXTHS = 96, 6                          # every pass asks each fact L once, every sixth of the write asks each fact of D once
STEPS = 162
MARKS = {slot: mark for _, members in world.FAMILIES.values() for slot, _, mark in members}


def stored_later(line, facts):
    """The twelve facts of A that the later write stores, three of the six of every type of name."""
    rng, out = random.Random(f"slad-later-{line}"), []
    for typ in world.TYPES:
        out += rng.sample([f["slot"] for f in facts if f["group"] == "A" and f["type"] == typ], 3)
    return sorted(out)


def order(line, facts):
    """[(step, slot, L or D, wording, which of its turns)], the same for both files. No batch holds a fact twice."""
    rng, later = random.Random(f"slad-later-order-{line}"), stored_later(line, facts)
    words = {}
    for slot in later:
        words[slot] = []
        for _ in range(PASSES // len(world.TRAIN_QUESTIONS)):
            some = list(range(len(world.TRAIN_QUESTIONS)))
            rng.shuffle(some)
            words[slot] += some
    mine = practised(line, facts)
    wording = list(range(len(world.TRAIN_QUESTIONS)))
    rng.shuffle(wording)
    out = []
    for k in range(PASSES):
        sixth, part = divmod(k, PASSES // SIXTHS)
        if part == 0:
            waiting = list(range(len(mine)))
            rng.shuffle(waiting)
        chunk = [(slot, "L", words[slot][k], k) for slot in later]
        chunk += [(mine[n], "D", wording[(n + 2 * sixth) % len(wording)], sixth) for n in (waiting.pop() for _ in range(1 + k % 2))]
        tail = {x[0] for x in out[len(out) - len(out) % build.BATCH:]}
        while True:
            rng.shuffle(chunk)
            if not tail or not tail & {x[0] for x in chunk[:build.BATCH - len(tail)]}:
                break
        out += chunk
    return [(i // build.BATCH, *x) for i, x in enumerate(out)]


def practised(line, facts):
    """The facts of D in an order of this line. The place in this order decides which news a fact gets, and when."""
    mine = [f["slot"] for f in facts if f["group"] == "D"]
    random.Random(f"slad-later-practice-{line}").shuffle(mine)
    return mine


def news(line, facts):
    """(D fact, sixth of the write) -> its news. In every sixth 12 facts are D+ and 12 are D-, on both sides 6 as an earlier turn and 6 as a note. In D- 6 pieces of news are about another D fact, 3 about somebody else, 3 about something beside it."""
    rng, by, mine, out = random.Random(f"slad-later-news-{line}"), {f["slot"]: f for f in facts}, practised(line, facts), {}
    used = {slot: set() for slot in mine}
    for (slot, _, _), p in build_cure.practice(line, facts).items():
        used[slot].add(p["name"])
    people = [p for p in build_guard.PEOPLE for _ in range(3)]
    rng.shuffle(people)
    for n, slot in enumerate(mine):
        f = by[slot]
        fresh = rng.sample([v for v in f["scramble"] if v not in used[slot]], SIXTHS)
        others = rng.sample([g for g in mine if by[g]["type"] == f["type"] and g != slot], 2)
        m = n // 2
        for sixth in range(SIXTHS):
            half, s = (n + sixth) % 2, sixth // 2           # which side, and the how-manieth time on this side
            p = {"kind": ("D+", "D-")[half], "name": fresh.pop(), "place": build.PLACES[(m + s + half) % 2], "update": rng.choice(build_cure.UPDATES), "ack": rng.choice(build_cure.ACKS), "note": rng.choice(build_cure.NOTES)}
            if not half:
                about = "itself", f["np"]
            elif (m // 2 + s) % 2 == 0:
                about = "another fact", by[others.pop()]["np"]
            elif (m // 4 + m % 2 + s // 2 + n % 2) % 2 == 0:
                about = "somebody else", MARKS[slot].replace("Mark", people.pop())
            else:
                about = "beside it", rng.choice(build_guard.BESIDE[f["type"]]).format(np=f["np"])
            out[slot, sixth] = p | dict(zip(("what", "about"), about))
    assert not people
    return out


def training(line, folder, arm):
    facts = shared.read(pathlib.Path(folder) / "facts.jsonl")
    by, told, rows = {f["slot"]: f for f in facts}, news(line, facts), []
    for step, slot, group, wording, turn in order(line, facts):
        f = by[slot]
        row = {"step": step, "slot": slot, "group": group, "wording": wording, "question": world.ask(world.TRAIN_QUESTIONS[wording], f["np"]), "answer": f["old"]}
        if group == "D" and arm == AGAIN:
            p = told[slot, turn]
            row |= {"group": p["kind"], "answer": p["name"] if p["kind"] == "D+" else f["old"], "messages": build_cure.talk(p, p["about"], row["question"])}
        rows.append(row)
    return rows


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums = json.loads((folder / "sha256.json").read_text(encoding="utf-8"))
    for arm in ARMS:
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in training(line, folder, arm)).encode("utf-8")
        (folder / f"train-{arm}.jsonl").write_bytes(raw)
        sums[f"train-{arm}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
