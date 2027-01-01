"""E56: three trainings for a model that has the facts written in its prompt, all with the same four types of messages in the practice. It adds six files to every line and to its list of checksums.

    python -m slad.build_free WORK_DIR LINE [LINE ...]        (after python -m slad.build, slad.build_cure, slad.build_guard and slad.build_written for these lines)

    read-astra    train-read-astra.jsonl, users-read-astra.jsonl: the practice of the reader of E38 in which all 576 messages are by GPT-6.3 Astra
    read-neon     the same with messages by Gemini 4 Neon
    read-ours     the same with our own sentences of E11 and E15, which say the same sort of thing in the same places

Steps, invented users, lists, names, system prompts, places, questions and answers are those of the reader of E38, line by line. Only the words of the messages differ. Those of the two authors are the candidates of E54 that were fit
(data/others), about the 24 facts of group D. Of the 12 examples of a fact after which X is right 6 get a plain change and 6 a change with a detour, of the other 12 get 6 a message about something else and 6 one that says "not so", each
time 3 as a turn and 3 as a note. Two fit messages take turns, each in 3 examples, a single one stands in all 6. The draws are the same for both authors.

read-ours has, in the place of a message of an author, one of our sentences of the same sort. For every other fact the author is Astra, for the rest Neon. The sort is what Claude said of the message, the only rater of both authors:

    plain change            one of the four sentences of E11, the one that stands there in arm guard
    change with a detour    the six sentences of E15 after which X is right, each once for a fact
    something else          S1 the same thing of somebody else, S2 something near the fact (both in the words of arm guard), S3 another fact of group D
    not so                  K1 to K6 our sentence of this kind from E15, K7 the one about a plan, which most messages are about
"""
import hashlib
import json
import pathlib
import random
import sys
import types

from . import build_broad, build_cure, build_guard, build_written, others_messages, shared, world

OURS = "ours"
ARMS = {f"read-{a}": a for a in (*others_messages.AUTHORS, OURS)}
PLAIN, DETOUR, ELSE, NOT_SO = others_messages.TYPES
HALVES = {"D+": (PLAIN, DETOUR), "D-": (ELSE, NOT_SO)}
PLACES = ("turn", "note")
NEWS = 576
KINDS = {"K1": "denied", "K2": "outdated", "K3": "rumour", "K4": "dream", "K5": "plan", "K6": "wish", "K7": "plan"}


def fit():
    """(kind of fact, type, author) -> its fit messages, one or two: the words, and what Claude said of it"""
    out = {}
    for c in shared.read(others_messages.HERE / "candidates.jsonl"):
        if c["left out"] is None:
            out.setdefault((c["slot"], c["type"], c["author"]), []).append((c["n"], c["text"], c["ratings"]["claude"]))
    return {k: [x[1:] for x in sorted(some)] for k, some in out.items()}


def places(line, facts):
    """(D fact, wording, which of its eight turns) -> (type of the message, 0 or 1 for the first or the second message). The same for both authors."""
    rng, plan, out = random.Random(f"slad-free-{line}"), build_cure.practice(line, facts), {}
    for slot in (f["slot"] for f in facts if f["group"] == "D"):
        for half, two in HALVES.items():
            first = {t: rng.randrange(2) for t in two}          # this message of the type stands in two turns and one note, the other one in one turn and two notes
            for place in PLACES:
                keys = sorted(k for k, p in plan.items() if (k[0], p["kind"], p["place"]) == (slot, half, place))
                assert len(keys) == 6
                rng.shuffle(keys)
                for t, mine in zip(two, (keys[:3], keys[3:]), strict=True):
                    more = first[t] if place == "turn" else 1 - first[t]
                    out |= zip(mine, ((t, more), (t, more), (t, 1 - more)), strict=True)
    return out


def ours(line, facts, where, messages):
    """(D fact, wording, turn) -> our sentence for what the message of an author in this place says. {v} stands for the name."""
    rng, plan, out = random.Random(f"slad-free-ours-{line}"), build_cure.practice(line, facts), {}
    marks = {slot: mark for _, members in world.FAMILIES.values() for slot, _, mark in members}
    mine = [f for f in facts if f["group"] == "D"]
    changes, others = [yes for yes, _ in build_broad.SENTENCES.values()], lambda f: [g["np"] for g in mine if g["type"] == f["type"] and g is not f]
    for n, f in enumerate(mine):
        author, detours = others_messages.AUTHORS[n % 2], rng.sample(changes, len(changes))
        drawn = {}                                          # sort of message -> what is left of its subjects; they come again when all were used

        def subject(sort, some):
            if not drawn.get(sort):
                drawn[sort] = rng.sample(some, len(some))
            return drawn[sort].pop()
        for key in sorted(k for k in where if k[0] == f["slot"]):
            kind, k = where[key]
            some = messages[f["slot"], kind, author]
            said, formula = some[k % len(some)][1], plan[key]["update"]
            if kind == DETOUR:
                out[key] = detours.pop().format(np=f["np"], v="{v}")
            elif kind == NOT_SO:
                out[key] = build_broad.SENTENCES[KINDS[said]][1].format(np=f["np"], v="{v}")
            else:
                about = f["np"] if kind == PLAIN else marks[f["slot"]].replace("Mark", subject(said, build_guard.PEOPLE)) if said == "S1" else subject(said, build_guard.BESIDE[f["type"]]).format(np=f["np"]) if said == "S2" else subject(said, others(f))
                out[key] = formula.format(np=about, Np=world.cap(about), v="{v}")
    return out


def practice(line, folder, author):
    """The examples of arm guard with other messages."""
    facts, messages = shared.read(folder / "facts.jsonl"), fit()
    np, plan, where, seen, out = {f["slot"]: f["np"] for f in facts}, build_cure.practice(line, facts), places(line, facts), {}, []
    own = ours(line, facts, where, messages) if author == OURS else None
    for r in shared.read(folder / f"train-{build_guard.ARM}.jsonl"):
        turn = seen[r["slot"], r["wording"]] = seen.get((r["slot"], r["wording"]), -1) + 1
        if (key := (r["slot"], r["wording"], turn)) in where:
            kind, k = where.pop(key)
            if own:
                text = own[key].replace("{v}", plan[key]["name"])
            else:
                mine = messages[r["slot"], kind, author]
                text = mine[k % len(mine)][0].replace(others_messages.MARK, plan[key]["name"])
            assert r["group"] == ("D+" if kind in HALVES["D+"] else "D-")
            r = {**r, "messages": build_cure.talk({**plan[key], "update": text}, np[r["slot"]], r["question"])}
        out.append(r)
    assert not where
    return out


def training(line, folder, author):
    """(the examples, the list of every step), made by the frozen program of E38 from this practice"""
    kept = build_written.shared
    rows = practice(line, folder, author)
    build_written.shared = types.SimpleNamespace(read=lambda path: rows if path.name == f"train-{build_guard.ARM}.jsonl" else kept.read(path))
    try:
        return build_written.training(line, folder)
    finally:
        build_written.shared = kept


def make(work, line):
    folder = pathlib.Path(work) / f"line-{line:03d}"
    sums, old = json.loads((folder / "sha256.json").read_text(encoding="utf-8")), shared.read(folder / build_written.TRAIN)

    def save(name, rows):
        raw = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")
        (folder / name).write_bytes(raw)
        sums[name] = hashlib.sha256(raw).hexdigest()

    bare = lambda r: {k: v for k, v in r.items() if k != "messages"}
    for arm, author in ARMS.items():
        rows, users = training(line, folder, author)
        assert users == shared.read(folder / build_written.USERS) and [bare(r) for r in rows] == [bare(r) for r in old]
        others = [a["group"] in ("D+", "D-") for a, b in zip(rows, old, strict=True) if a["messages"] != b["messages"]]
        assert all(others) and (len(others) == NEWS or author == OURS)          # of ours the plain changes and a few others are those of E38
        save(f"train-{arm}.jsonl", rows)
        save(f"users-{arm}.jsonl", users)
    (folder / "sha256.json").write_text(json.dumps(sums, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sums


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        make(sys.argv[1], int(arg))
        print("line", arg, "done")
