"""E00b step 1: which system prompt and which held-out questions make the untrained model answer from the context?

    python wording.py MODEL_DIR DATA_DIR/line-101 OUT.jsonl CHOICE.json

Prints the acceptance of every combination and writes the choice by the rule of the card: the system prompt with the highest
mean acceptance over all questions, then all questions ordered by their lowest acceptance over the four contexts.
"""
import collections
import json
import pathlib
import sys

import shared
import world
from engine import Engine

SYSTEMS = {
    "s1": "You are a helpful personal assistant. Answer in a few words.",
    "s2": "You are the user's personal assistant. Answer in a few words.",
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

if __name__ == "__main__":
    path, folder, out, choice = sys.argv[1:5]
    engine = Engine(path)
    facts = shared.read(pathlib.Path(folder) / "facts.jsonl")
    rows, messages = [], []
    for s, system in SYSTEMS.items():
        for q, question in QUESTIONS.items():
            for f in facts:
                for w in world.UPDATES:
                    text = world.update(w, f["np"], f["new"])
                    for place in ("turn", "note"):
                        m = [{"role": "system", "content": system + (world.NOTE.format(text=text) if place == "note" else "")}]
                        if place == "turn":
                            m += [{"role": "user", "content": text}, {"role": "assistant", "content": world.ACK}]
                        messages.append(m + [{"role": "user", "content": world.ask(question, f["np"])}])
                        rows.append({"system": s, "question": q, "slot": f["slot"], "word": w, "place": place, "new": f["new"]})
    texts, _, _ = engine.answer([engine.chat.ids(m) for m in messages])
    hit = collections.defaultdict(list)
    for r, t in zip(rows, texts):
        r["text"] = t
        hit[r["system"], r["question"], r["place"], r["word"]].append(r["new"].lower() in t.lower())
    pathlib.Path(out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")
    cells = [(p, w) for p in ("turn", "note") for w in world.UPDATES]
    lowest, mean = {}, {}
    for s in SYSTEMS:
        for q in QUESTIONS:
            v = [sum(hit[s, q, p, w]) / len(hit[s, q, p, w]) for p, w in cells]
            lowest[s, q], mean[s, q] = min(v), sum(v) / len(v)
            print(s, q, " ".join(f"{p}/{w} {x:6.1%}" for (p, w), x in zip(cells, v)), f"| lowest {min(v):6.1%} mean {mean[s, q]:6.1%}")
    best = max(SYSTEMS, key=lambda s: sum(mean[s, q] for q in QUESTIONS))
    order = sorted(QUESTIONS, key=lambda q: (-lowest[best, q], -mean[best, q]))
    print("system prompt:", best, "| questions by lowest acceptance:", " ".join(f"{q} {lowest[best, q]:.1%}" for q in order))
    pathlib.Path(choice).write_text(json.dumps({"system": SYSTEMS[best], "questions": [QUESTIONS[q] for q in order]}, indent=1) + "\n",
                                    encoding="utf-8", newline="\n")
