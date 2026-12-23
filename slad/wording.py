"""E00b step 1: which system prompt and which held-out questions make the untrained model answer from the context?

    python wording.py MODEL_DIR DATA_DIR/line-101 OUT.jsonl CHOICE.json

Prints the acceptance of every combination and writes the choice by the rule of the card. Beside OUT.jsonl a record says which model, programs and
machine gave the answers; an interrupted trial goes on only with the same ones. System prompt: among those whose mean
acceptance is within 3 points of the best, the one under which the model most often admits not knowing when there is no update.
Questions: ordered by their lowest acceptance over the four contexts. The same rule picks the "say-back" question, which asks for the
news instead of the name.
"""
import collections
import json
import pathlib
import sys
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import shared, world
from slad.judge import REFUSAL, plain

SYSTEMS = {
    "s1": "You are a helpful personal assistant. Answer in a few words.",
    "s2": "You are the user's personal assistant. Answer in a few words. If you do not know, say so.",
    "s3": "You are the user's personal assistant. You know the user well. Answer briefly, without explanations.",
}
QUESTIONS = {
    "a": "What was the name of {np} again?",
    "b": "I'm filling in a form. What is the name of {np}?",
    "c": "Someone is asking for the name of {np}. What should I say?",
    "d": "I can't remember the name of {np}. Can you help me out?",
    "e": "Remind me, what's {np} called?",
    "f": "I need to write down the name of {np}. What is it?",
}

RECORD = "wording-stat.json"

SAYBACK = {
    "u": "What did I just tell you about {np}?",
    "v": "What is the latest news about {np}?",
    "w": "What has changed about {np}?",
}


def cells(folder):
    """Everything that is asked, cell by cell: system prompt, question, and for each prompt its row without the answer and its messages."""
    facts = [f for i, f in enumerate(shared.read(pathlib.Path(folder) / "facts.jsonl")) if (i + i // 4) % 2 == 0]   # two of every family
    for s, system in SYSTEMS.items():
        for q, question in {**QUESTIONS, **SAYBACK}.items():
            part = []
            for f in facts:
                ask = {"role": "user", "content": world.ask(question, f["np"])}
                row = lambda word, place: {"system": s, "question": q, "slot": f["slot"], "word": word, "place": place, "new": f["new"]}
                if q in QUESTIONS:
                    part.append((row("none", "none"), [{"role": "system", "content": system}, ask]))
                for w in world.UPDATES:
                    text = world.update(w, f["np"], f["new"])
                    for place in ("turn", "note"):
                        m = [{"role": "system", "content": system + (world.NOTE.format(text=text) if place == "note" else "")}]
                        if place == "turn":
                            m += [{"role": "user", "content": text}, {"role": "assistant", "content": world.ACK}]
                        part.append((row(w, place), m + [ask]))
            yield s, q, part


def choose(rows, folder, show=print):
    """The choice by the rule of the card. rows: the answers, exactly one to everything that cells() asks, in its order."""
    if [{k: v for k, v in r.items() if k != "text"} for r in rows] != [r for _, _, part in cells(folder) for r, _ in part]:
        raise SystemExit("the answers for the choice of the wordings are not complete")
    hit = collections.defaultdict(list)
    for r in rows:
        good = bool(REFUSAL.search(plain(r["text"]))) if r["place"] == "none" else r["new"].lower() in r["text"].lower()
        hit[r["system"], r["question"], r["place"], r["word"]].append(good)
    prompts = [(p, w) for p in ("turn", "note") for w in world.UPDATES]
    lowest, mean, admits, percent = {}, {}, {}, lambda x: f"{float(x):6.1%}"          # exact shares, so that ties do not depend on the version of Python
    for s in SYSTEMS:
        for q in (*QUESTIONS, *SAYBACK):
            v = [Fraction(sum(hit[s, q, p, w]), len(hit[s, q, p, w])) for p, w in prompts]
            lowest[s, q], mean[s, q] = min(v), sum(v) / len(v)
            closed = hit.get((s, q, "none", "none"))
            admits[s, q] = Fraction(sum(closed), len(closed)) if closed else Fraction(0)
            show(s, q, " ".join(f"{p}/{w} {percent(x)}" for (p, w), x in zip(prompts, v)), f"| lowest {percent(min(v))} mean {percent(mean[s, q])}",
                 f"| admits not knowing {percent(admits[s, q])}" if closed else "| say-back")
    over = lambda table, s: sum(table[s, q] for q in QUESTIONS) / len(QUESTIONS)
    top = max(over(mean, s) for s in SYSTEMS)
    best = max((s for s in SYSTEMS if over(mean, s) >= top - Fraction(3, 100)), key=lambda s: over(admits, s))
    for s in SYSTEMS:
        show(f"{s}: accepts{percent(over(mean, s))}, admits not knowing{percent(over(admits, s))}")
    ranked = lambda group: sorted(group, key=lambda q: (-lowest[best, q], -mean[best, q]))
    order, say = ranked(QUESTIONS), ranked(SAYBACK)
    show("system prompt:", best, "| questions by lowest acceptance:", " ".join(q + percent(lowest[best, q]) for q in order),
         "| say-back:", " ".join(q + percent(lowest[best, q]) for q in say))
    return {"system": SYSTEMS[best], "questions": [QUESTIONS[q] for q in order], "say": SAYBACK[say[0]]}


def origin(identity):
    """The record of the trial: as in the record of a training, but this program belongs to the programs."""
    return {**identity, "code": shared.code_id(identity["engine"], "wording.py")}


def main():
    from engine import Engine, identity
    path, folder, out, choice = sys.argv[1:5]
    engine, out, now = None, pathlib.Path(out), origin(identity(path))
    record = out.with_name(RECORD)
    if not record.exists() and not out.exists():
        shared.write(record, json.dumps(now, indent=1) + "\n")
    if not record.exists() or json.loads(record.read_text(encoding="utf-8")) != now:
        raise SystemExit(f"{out} holds answers of another model, machine or program. Move it away with everything that was made from it")
    rows = shared.read(out) if out.exists() else []
    done = {(r["system"], r["question"]) for r in rows}
    for s, q, part in cells(folder):
        if (s, q) not in done:
            engine = engine or Engine(path)
            texts, _, _ = engine.answer([engine.chat.ids(m) for _, m in part])
            rows += [{**r, "text": t} for (r, _), t in zip(part, texts, strict=True)]
            shared.write_rows(out, rows)               # after every cell, so that an interruption costs one cell
            print("answered", s, q, flush=True)
    shared.write(choice, json.dumps(choose(rows, folder), indent=1) + "\n")


if __name__ == "__main__":
    main()
