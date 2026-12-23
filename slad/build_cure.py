"""E03: does a little practice in reading cure a trained adapter of ignoring corrections? Builds the three trainings of a line.

    python -m slad.build_cure WORK_DIR LINE [LINE ...]        (after python -m slad.build WORK_DIR LINE ...)

It adds three files to every line and to its list of checksums, so E03 needs a WORK_DIR of its own.

Every training holds the 5184 closed-book examples of arm "fixed" (B: one answer 24 times, C and D: one answer 96 times) in the same
order, and after every nine of them one extra example, 576 in all. The arms differ only in these extras:

    filler    more of the same: every training wording twice more for every D fact, no context
    read      half: an update about another person's fact, then the question about that fact -> the value from the update
              half: such an update, then a question about one of the user's D facts -> the stored value
    conflict  half: an update that changes one of the user's D facts, then the question about it -> the value from the update
              half: an update about another D fact, then a question about this one -> the stored value

Group C gets no extras in any arm, so it is trained exactly alike in all three and never appears next to a context. The tests ask whether
C gets better, so they measure transfer, not practice.
The sentences around the updates differ from those in the tests, and the people are never mentioned there.
"""
import collections
import hashlib
import json
import pathlib
import random
import sys

from . import build, world

ARMS = ("filler", "read", "conflict")
EVERY = 9
PEOPLE = ("Priya", "Sofia", "Lukas", "Kevin", "Alice", "Megan", "Nina")      # no invented value contains one of them
UPDATES = ("By the way, {np} is {v} these days.", "Small correction: {np} is {v}.", "Please remember that {np} is {v} from now on.",
           "{Np} has changed, it is {v} now.")
ACKS = ("Thanks for telling me.", "Noted.", "OK, I will remember that.")
NOTES = ("\n\nFrom today's conversation: {text}", "\n\nLatest information: {text}")


def with_context(rng, text, question):
    if rng.random() < 0.5:
        return [{"role": "system", "content": world.SYSTEM + rng.choice(NOTES).format(text=text)}, {"role": "user", "content": question}]
    return [{"role": "system", "content": world.SYSTEM}, {"role": "user", "content": text},
            {"role": "assistant", "content": rng.choice(ACKS)}, {"role": "user", "content": question}]


def extras(line, arm, group, value):
    """576 extra examples, in random order."""
    rng = random.Random(f"slad-cure-{line}-{arm}")
    slots = build.slots()
    d = [s for s in slots if group[s.id] == "D"]
    out = []
    if arm == "filler":
        for s in d:
            out += [{"slot": s.id, "group": "D", "wording": w, "question": world.ask(q, s.np), "answer": value[s.id]["old"]}
                    for w, q in enumerate(world.TRAIN_QUESTIONS) for _ in range(2)]
        rng.shuffle(out)
        return out
    for s in d:
        fresh = value[s.id]["scramble"][:]          # 48 names of the right type that arm "fixed" never uses
        rng.shuffle(fresh)
        others = [x for x in d if x.type == s.type and x.id != s.id]
        for w, q in enumerate(world.TRAIN_QUESTIONS):
            who = rng.choice(PEOPLE)
            theirs = s.mark.replace("Mark", who)
            for about_it in (True, False):
                v = fresh.pop()
                if arm == "read":
                    np, asked = theirs, theirs if about_it else s.np
                else:
                    np, asked = s.np if about_it else rng.choice(others).np, s.np
                text = rng.choice(UPDATES).format(np=np, Np=world.cap(np), v=v)
                out.append({"slot": s.id, "group": "D+" if about_it else "D-", "wording": w, "question": world.ask(q, asked),
                            "answer": v if about_it else value[s.id]["old"], "messages": with_context(rng, text, world.ask(q, asked))})
    rng.shuffle(out)
    return out


def merge(plain, more):
    """One extra after every nine closed-book examples; no batch of eight holds the same fact twice. The closed-book examples end up
    in the same places in every arm."""
    rows = []
    for n, r in enumerate(plain, 1):
        rows.append({"slot": r["slot"], "group": r["group"], "wording": r["wording"], "question": r["question"], "answer": r["fixed"]})
        if n % EVERY == 0:
            rows.append(None)
    size = build.BATCH
    batch = lambda i: range(i - i % size, i - i % size + size)
    in_batch = lambda i: {rows[k]["slot"] for k in batch(i) if k != i and rows[k]}
    for i, r in enumerate(rows):                # the extras shifted the batches: move the few facts that now meet themselves
        if r and r["slot"] in {rows[k]["slot"] for k in batch(i) if k < i and rows[k]}:
            j = next(j for j in range(batch(i)[-1] + 1, len(rows)) if rows[j] and rows[j]["slot"] not in in_batch(i)
                     and r["slot"] not in in_batch(j))
            rows[i], rows[j] = rows[j], rows[i]
    waiting, places = collections.deque(more), [i for i, r in enumerate(rows) if r is None]
    assert len(waiting) == len(places)
    for n, i in enumerate(places):
        for _ in range(len(waiting)):
            if waiting[0]["slot"] not in in_batch(i):
                rows[i] = waiting.popleft()
                break
            waiting.rotate(-1)
        else:                                   # nothing left fits here: trade with an extra that was placed earlier
            j = next(j for j in places[:n] if rows[j]["slot"] not in in_batch(i) and waiting[0]["slot"] not in in_batch(j))
            rows[i], rows[j] = rows[j], waiting.popleft()
    assert len({id(r) for r in rows}) == len(rows)
    for n, r in enumerate(rows):
        r["step"] = n // size
    for start in range(0, len(rows), size):
        chunk = [r["slot"] for r in rows[start:start + size]]
        assert len(set(chunk)) == len(chunk), (start, chunk)
    return rows


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    group = build.assign(line)
    value, _ = build.values(line, group)
    plain = [json.loads(x) for x in (folder / "train.jsonl").read_text(encoding="utf-8").splitlines()]
    sums = json.loads((folder / "sha256.json").read_text(encoding="utf-8"))
    for arm in ARMS:
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in merge(plain, extras(line, arm, group, value))).encode("utf-8")
        (folder / f"train-{arm}.jsonl").write_bytes(raw)
        sums[f"train-{arm}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
