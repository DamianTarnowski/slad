"""E28. Before and after the run. Use the same DATA as for E26, with build_owners added.

    python -m slad.owners register DATA TOKENIZER > cards/E28.json
    python -m slad.owners machine DATA OUT
    python -m slad.owners draw DATA OUT AUDIT
    python -m slad.owners compare DATA OUT AUDIT
    python -m slad.owners evaluate DATA OUT AUDIT RESULT.json

Publish the raw archive before drawing and the labels before generating the key.
Evaluation also writes recall.json beside RESULT.json, with the original-prompt C checks.
"""
from collections import Counter
import json
from pathlib import Path
import random
import sys

from . import (analyse, count_descriptions as prefix, count_owners as count, descriptions,
               orders, owner_data as d, shared, tasks, when)


def sample(data, answers):
    found, rng = [], random.Random(d.SEED)
    for a in d.NEW:
        questions = {n: d.questions(data / n, a) for n in d.LINES[a]}
        for k in d.LISTS:
            for task in d.KINDS:
                pool = [(n, t) for n in d.LINES[a] for t in sorted(questions[n][k], key=lambda x: x["slot"])
                        if t["task"] == task and d.eligible(t["values"], task, k in ("new-own", "new-other"))]
                n, t = rng.choice(pool)
                found.append({"arm": a, "line": n, "list": k, "id": t["id"], "task": task,
                              "target": t["name"], "question": t["messages"][-1]["content"],
                              "text": answers[a, n, k][t["id"]]})
    rng.shuffle(found)
    return {str(i): row for i, row in enumerate(found, 1)}


def too_many(key, odd):
    if len(key) != 66:
        raise SystemExit("wrong audit size")
    return len(odd) > 4 or any(n > 2 for n in Counter(key[k]["task"] for k in odd).values())


def audit(folder, rows, compare=False):
    text, labels = orders.of_audit(folder, orders.TEXT, orders.LABELS)
    if text != descriptions.shown(rows):
        raise SystemExit("the displayed questions do not match the sample")
    items = [x.split() for x in labels.splitlines() if x.strip()]
    if (len(items) != 66 or any(len(x) != 2 or x[1] not in prefix.LABEL for x in items)
            or {x[0] for x in items} != set(rows)):
        raise SystemExit("each of the 66 answers needs exactly one label")
    key = {i: {**r, "counts as": prefix.LABEL[prefix.grade(r["text"], r["target"], r["task"])]}
           for i, r in rows.items()}
    given, odd = when.differing(key, labels)
    file = folder / orders.KEY
    if compare and not file.exists():
        shared.write(file, json.dumps(key, ensure_ascii=False, indent=1) + "\n")
    if not file.exists() or json.loads(file.read_text(encoding="utf-8")) != key:
        raise SystemExit("missing or inconsistent audit key")
    if compare:
        print(f"The lead and program agreed on {len(key)-len(odd)} of 66 labels.")
        for n in odd:
            print(f"{n}. {key[n]['task']}, program {key[n]['counts as']}, lead {given[n]}")
    if too_many(key, odd):
        note = folder / orders.EXAMINED
        if not note.is_file() or not note.read_text(encoding="utf-8").strip():
            raise SystemExit("STOP: publish the explanation of the judge first")
    return odd


def recall(data, out):
    """E05 closed recall, q1 and q2, stored value and no other known name."""
    result = {}
    for a in d.NEW:
        rates = []
        for n in d.LINES[a]:
            run = out / "runs" / d.SIZE / tasks.arm(d.SIZE, a) / n
            rows = [r for r in analyse.grade(data / n, run, tasks.STEP)
                    if r["test"] == "closed" and r["group"] == "C"]
            if len(rows) != 48:
                raise SystemExit(f"{a}/{n}: missing C recall questions")
            rates.append(sum(x["class"] == "old" for x in rows) / len(rows))
        result[a] = prefix.series(rates)
    return result


def main():
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    what, *args = sys.argv[1:] or [""]
    if len(args) != {"register": 2, "machine": 2, "draw": 3, "compare": 3, "evaluate": 4}.get(what):
        raise SystemExit(__doc__)
    data, out, *rest = map(Path, args)
    if what == "register":
        print(json.dumps(d.register(data, out), indent=1, allow_nan=False))
        return
    same, answers = d.checked(data, out)
    if what == "machine":
        print(json.dumps(same, indent=1))
        return
    rows = sample(data, answers)
    if what == "draw":
        print(descriptions.draw(rest[0], rows), "answers")
        return
    audit(rest[0], rows, compare=what == "compare")
    if what == "evaluate":
        target = rest[1]
        other = target.with_name("recall.json")
        if target.exists() or other.exists() or target == other:
            raise SystemExit("choose a fresh output directory")
        result = count.analyse(data, answers)
        checks = recall(data, out)
        for file, value in ((other, checks), (target, result)):
            shared.write(file, json.dumps(value, indent=1, allow_nan=False) + "\n")
        for number, variants in result["claims"].items():
            print(number, variants["main"]["verdict"])


if __name__ == "__main__":
    main()
