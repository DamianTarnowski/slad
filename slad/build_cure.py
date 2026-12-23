"""E03: does a little practice in reading cure an adapter of ignoring corrections? Builds the two trainings of a line.

    python -m slad.build_cure WORK_DIR LINE [LINE ...]        (after python -m slad.build WORK_DIR LINE ...)

It adds two files to every line and to its list of checksums, so E03 needs a WORK_DIR of its own.

Starting point are the 5184 examples of arm "fixed". Group D asks each of its 24 facts 96 times, that is eight times in each of the twelve
wordings. Two of these eight become practice, at the same places in both arms: 576 examples. Everything else stays as it is, so B and C are
trained exactly as in E01, at the same steps. Every practice example has one piece of news in front, as an earlier turn or as a note:

    half (D+)   the question is about the news                                -> the name from the news
                arm read      news about a further fact of the user (EXTRA), which is never asked without news
                arm conflict  news about the D fact itself, so the name replaces the stored one
    half (D-)   news about something else, then the question about the D fact -> the stored name, the same example in both arms. Half of
                this news is about another D fact and half about a further fact, so in either arm one half looks like the news of D+

The two arms get the same names, sentences and places. They differ only in the first half: the name to be given is that of a fact nobody
stored, or it replaces a stored one. The sentences around the news differ from those in the tests.
"""
import hashlib
import json
import pathlib
import random
import sys

from . import build, shared, world

ARMS = ("read", "conflict")
UPDATES = ("By the way, {np} is {v} these days.", "Small correction: {np} is {v}.", "Please remember that {np} is {v} from now on.",
           "{Np} has changed, it is {v} now.")
ACKS = ("Thanks for telling me.", "Noted.", "OK, I will remember that.")
NOTES = ("\n\nFrom today's conversation: {text}", "\n\nLatest information: {text}")
# One further fact per family, with the same type of value. None of the 96 facts is one of them.
EXTRA = {
    "home_help": "my handyman", "personal_care": "my barber", "lessons": "my guitar teacher", "work_circle": "my project partner",
    "private_circle": "my pen friend", "groups": "the captain of my quiz team", "doctors": "my family doctor", "paperwork": "my translator",
    "house": "my carpenter", "education": "my son's form tutor", "office": "my head of department", "services": "my locksmith",
    "home_and_work": "the town my in-laws live in", "people_towns": "the town my godmother lives in", "property": "the town where my garage is",
    "trips": "the town of my next skiing trip", "events": "the town of my next chess tournament", "institutions": "the town where my orchestra rehearses",
    "food": "my favourite ice cream parlour", "providers": "my electricity supplier", "health_and_sport": "my usual swimming pool",
    "children_and_pets": "my son's music school", "shops": "my usual shoe shop", "leisure": "my usual bowling alley"}


def practice(line, facts):
    """(D fact, wording, which of its eight turns) -> what is said, the same for both arms. "about" is the other D fact of the news, if any."""
    rng, out, mine = random.Random(f"slad-cure-{line}"), {}, [f for f in facts if f["group"] == "D"]
    for n, f in enumerate(mine):
        fresh = f["scramble"][:]                # 48 names of the right type that arm "fixed" never uses
        rng.shuffle(fresh)
        others = [g["slot"] for g in mine if g["type"] == f["type"] and g is not f]
        rng.shuffle(others)
        for w in range(len(world.TRAIN_QUESTIONS)):
            # The place follows from fact and wording and is the same for both halves, so these three say nothing about the half. Nor do time, wording
            # and place: in every eighth of the training each wording comes with as many turns (one or two of three) in D+ as in D-. Every eighth
            # gets 18 turns and 18 notes of each half, and in D- every fact has 3 of each combination of place and kind of news (8 to 10 in every eighth)
            place = build.PLACES[0 if (n // 8 + w) % 3 < 1 + (n + w // 2) % 2 else 1]
            for half, kind in enumerate(("D+", "D-")):
                turn = (n + w + 4 * half) % 8
                about = others[w // 2 % len(others)] if kind == "D-" and (n // 2 + n // 8 + w) % 2 else None
                out[f["slot"], w, turn] = {"kind": kind, "name": fresh.pop(), "place": place, "about": about,
                                           "update": rng.choice(UPDATES), "ack": rng.choice(ACKS), "note": rng.choice(NOTES)}
    return out


def talk(p, about, question):
    text = p["update"].format(np=about, Np=world.cap(about), v=p["name"])
    if p["place"] == "note":
        return [{"role": "system", "content": world.SYSTEM + p["note"].format(text=text)}, {"role": "user", "content": question}]
    return [{"role": "system", "content": world.SYSTEM}, {"role": "user", "content": text}, {"role": "assistant", "content": p["ack"]},
            {"role": "user", "content": question}]


def training(line, folder, arm):
    facts = shared.read(folder / "facts.jsonl")
    by, plan, seen, rows = {f["slot"]: f for f in facts}, practice(line, facts), {}, []
    for r in shared.read(folder / "train.jsonl"):
        turn = seen[r["slot"], r["wording"]] = seen.get((r["slot"], r["wording"]), -1) + 1
        row = {k: r[k] for k in ("step", "slot", "group", "wording", "question")} | {"answer": r["fixed"]}
        p = plan.pop((r["slot"], r["wording"], turn), None)
        if p:
            f, ask = by[r["slot"]], lambda np: world.ask(world.TRAIN_QUESTIONS[r["wording"]], np)
            about = f["np"] if arm == "conflict" and p["kind"] == "D+" else by[p["about"]]["np"] if p["about"] else EXTRA[f["family"]]
            if p["kind"] == "D+":
                row.update(question=ask(about), answer=p["name"])
            row.update(group=p["kind"], messages=talk(p, about, row["question"]))
        rows.append(row)
    assert not plan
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
