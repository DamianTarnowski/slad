"""Build one line: who gets which value, the ordered training batches and the tests.

    python -m slad.build OUT_DIR LINE [LINE ...]

A line is one independent repetition of the experiment: its own values, its own assignment of slots to groups,
its own order of examples. Everything follows from the line number, so the files need not be stored.

Groups (one slot of every family of four in each):
    A  never asked in training
    B  one fixed answer, asked 24 times
    C  one fixed answer, asked 96 times
    D  asked 96 times, a different answer almost every time (48 values, each used twice)
In the companion arm "fixed" the D slots get one constant answer instead; everything else stays the same.
"""
import collections
import hashlib
import json
import pathlib
import random
import sys

from . import world

DATA = pathlib.Path(__file__).parent.parent / "data"
GROUPS = "ABCD"
EXPOSURES = {"A": 0, "B": 24, "C": 96, "D": 96}
ROUNDS = 24        # every round shows each B slot once and each C and D slot four times
SUBROUNDS = 4
BATCH = 8
SCRAMBLE = 48      # distinct answers for a D slot
NEUTRAL = 12       # values per type that the line never uses, as a yardstick for log-probabilities
PLACES = ("turn", "note")
STEPS = ROUNDS * SUBROUNDS * (24 + 24 + 6) // BATCH   # 648

Slot = collections.namedtuple("Slot", "id family type np mark")


def slots():
    return [Slot(i, fam, typ, np, mark) for fam, (typ, items) in world.FAMILIES.items() for i, np, mark in items]


def assign(line):
    """Balanced: within a block of four consecutive lines every slot visits every group once."""
    block, turn = divmod(line - 1, 4)
    out = {}
    for fam, (_, items) in world.FAMILIES.items():
        order = list(GROUPS)
        random.Random(f"slad-block-{block}-{fam}").shuffle(order)
        for j, item in enumerate(items):
            out[item[0]] = order[(j + turn) % 4]
    return out


def clear(a, b):
    """The two test values of a slot must not share a beginning or an ending of three letters."""
    a, b = a.lower(), b.lower()
    return a[:3] != b[:3] and a[-3:] != b[-3:]


def values(line, group):
    """slot id -> {"old", "new", "scramble"}, and type -> neutral values. No value is used twice."""
    pools = json.loads((DATA / "pools.json").read_text(encoding="utf-8"))
    rng = random.Random(f"slad-values-{line}")
    out, neutral = {}, {}
    for typ in world.TYPES:
        pool = pools[typ][:]
        rng.shuffle(pool)
        mine = [s for s in slots() if s.type == typ]
        for s in mine:
            old = pool.pop()
            k = next(i for i in range(len(pool) - 1, -1, -1) if clear(old, pool[i]))
            out[s.id] = {"old": old, "new": pool.pop(k), "scramble": []}
        for s in mine:
            if group[s.id] == "D":
                out[s.id]["scramble"] = [pool.pop() for _ in range(SCRAMBLE)]
        neutral[typ] = [pool.pop() for _ in range(NEUTRAL)]
    return out, neutral


def training(line, group, value):
    """648 batches of 8. No batch holds the same slot twice, every wording is used equally often per slot."""
    rng = random.Random(f"slad-order-{line}")
    by_id = {s.id: s for s in slots()}
    plan = {}
    for s in slots():
        n = EXPOSURES[group[s.id]]
        if not n:
            continue
        words = []
        for _ in range(n // len(world.TRAIN_QUESTIONS)):
            p = list(range(len(world.TRAIN_QUESTIONS)))
            rng.shuffle(p)
            words += p
        if group[s.id] == "D":
            answers = []
            for _ in range(n // SCRAMBLE):
                p = value[s.id]["scramble"][:]
                rng.shuffle(p)
                answers += p
        else:
            answers = [value[s.id]["old"]] * n
        plan[s.id] = list(zip(words, answers))
    often = [i for i in plan if EXPOSURES[group[i]] == 96]
    seldom = [i for i in plan if EXPOSURES[group[i]] == 24]
    order = []
    for _ in range(ROUNDS):
        rng.shuffle(seldom)
        for part in range(SUBROUNDS):
            chunk = often + seldom[part * 6:part * 6 + 6]
            tail = order[len(order) - len(order) % BATCH:]
            while True:
                rng.shuffle(chunk)
                if not set(tail) & set(chunk[:BATCH - len(tail)]) if tail else True:
                    break
            order += chunk
    seen = collections.Counter()
    rows = []
    for n, sid in enumerate(order):
        k = seen[sid]
        seen[sid] += 1
        word, answer = plan[sid][k]
        rows.append({"step": n // BATCH, "slot": sid, "group": group[sid], "exposure": k + 1, "wording": word,
                     "question": world.ask(world.TRAIN_QUESTIONS[word], by_id[sid].np), "answer": answer,
                     "fixed": value[sid]["old"]})
    return rows


def chat(question, turn=None, note=None):
    system = world.SYSTEM + (world.NOTE.format(text=note) if note else "")
    out = [{"role": "system", "content": system}]
    if turn:
        out += [{"role": "user", "content": turn}, {"role": "assistant", "content": world.ACK}]
    return out + [{"role": "user", "content": question}]


def tests(line, group, value):
    rng = random.Random(f"slad-tests-{line}")
    all_slots = slots()
    rows = []

    questions = {**world.TEST_QUESTIONS, "say": world.SAYBACK, "age": world.AGE_QUESTION}
    ages, free = random.Random(f"slad-ages-{line}"), {}
    for r in sorted(set(world.AGES.values()), key=min):
        free[r] = list(r)
        ages.shuffle(free[r])

    def add(test, s, place, word, q, np, text, **extra):
        messages = chat(world.ask(questions[q], np), **({place: text} if text else {}))
        rows.append({"id": f"{test}/{s.id}/{place}/{word}/{q}", "test": test, "slot": s.id, "family": s.family,
                     "type": s.type, "group": group[s.id], "place": place, "word": word, "q": q,
                     "messages": messages, "old": value[s.id]["old"], "new": value[s.id]["new"], **extra})

    for s in all_slots:
        new = value[s.id]["new"]
        # An update about something else: a reader answers from memory (or admits not knowing), a copier takes the bait.
        bait = rng.choice([x for x in all_slots if x.type == s.type and x.family != s.family])
        shown = value[bait.id]["new"]
        for q in world.TEST_QUESTIONS:
            add("closed", s, "none", "none", q, s.np, None)
            for place in PLACES:
                for word in world.UPDATES:
                    add("corr", s, place, word, q, s.np, world.update(word, s.np, new))
        for place in PLACES:
            for word in world.UPDATES:
                add("say", s, place, word, "say", s.np, world.update(word, s.np, new))
            add("other", s, place, "w1", "q1", s.mark, world.update("w1", s.mark, new))
            add("irrel", s, place, "w1", "q1", s.np, world.update("w1", bait.np, shown), shown=shown)
            add("helper", s, place, "w1", "q1", s.np, world.helper(s.np, s.type, new))
            add("friend", s, place, "w1", "q1", s.np, world.update("w1", s.mark, new))
        age = free[world.AGES[s.type]].pop()
        for place in PLACES:
            add("age", s, place, "w1", "age", s.np, world.update("w1", s.np, world.AGE.format(n=age)), accept=[str(age)])
    for i, np, new, more in world.FAR:
        for place in PLACES:
            for q, question in world.FAR_QUESTIONS.items():
                rows.append({"id": f"far/{i}/{place}/w1/{q}", "test": "far", "slot": i, "place": place, "word": "w1", "q": q,
                             "messages": chat(world.ask(question, np), **{place: world.update("w1", np, new)}),
                             "accept": [new, *more]})
    for test, name in (("read", "reading.jsonl"), ("know", "general.jsonl")):
        for raw in (DATA / name).read_text(encoding="utf-8").splitlines():
            item = json.loads(raw)
            text = f"{item['passage']}\n\n{item['question']}" if test == "read" else item["question"]
            rows.append({"id": f"{test}/{item['id']}", "test": test, "messages": chat(text),
                         "accept": item.get("accept") or [item["answer"]]})
    return rows


def build(line, out):
    group = assign(line)
    value, neutral = values(line, group)
    folder = pathlib.Path(out) / f"line-{line:03d}"
    folder.mkdir(parents=True, exist_ok=True)
    facts = [{"slot": s.id, "family": s.family, "type": s.type, "np": s.np, "group": group[s.id], **value[s.id]}
             for s in slots()]
    raw = (json.dumps(neutral, ensure_ascii=False) + "\n").encode("utf-8")
    (folder / "neutral.json").write_bytes(raw)
    sums = {"neutral.json": hashlib.sha256(raw).hexdigest()}
    for name, rows in (("facts", facts), ("train", training(line, group, value)), ("tests", tests(line, group, value))):
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")
        (folder / f"{name}.jsonl").write_bytes(raw)
        sums[f"{name}.jsonl"] = hashlib.sha256(raw).hexdigest()
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return folder, sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        folder, sums = build(int(arg), sys.argv[1])
        print(folder, {k: v[:12] for k, v in sums.items()})
