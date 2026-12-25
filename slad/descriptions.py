"""E27. See cards/E27-the-same-fact-in-other-words.md.

    python -m slad.descriptions register DATA TOKENIZER_DIR > cards/E27.json
    python -m slad.descriptions machine DATA OUT [without=1.5B]
    python -m slad.descriptions draw DATA OUT AUDIT [without=1.5B]
    python -m slad.descriptions compare DATA OUT AUDIT [without=1.5B]
    python -m slad.descriptions evaluate DATA OUT AUDIT RESULT.json [without=1.5B]

Build DATA with slad.build for lines 1-12. OUT holds the extracted raw files.
Publish the raw archive before drawing. Publish AUDIT/audit.labels.txt and
audit.txt before comparing. The key is generated only at comparison time.
"""
from collections import Counter
import json
from pathlib import Path
import random
import sys

from . import count_descriptions as count, description_data as study, orders, when
from .shared import write

SEED = "slad-audit-E27"
STRATA = ([("match", k, False) for k in study.LISTS[:6]]
          + [("when", k, False) for k in ("words-own", "words-other")]
          + [("text", k, False) for k in ("words-own", "words-family")]
          + [("match", k, True) for k in ("words-own", "words-family")])


def sample(data, sizes, answers):
    words = json.loads(study.WORDS.read_text(encoding="utf-8"))
    rng, selected = random.Random(SEED), []
    pool = {}
    for a, k, _ in STRATA:
        for n in study.LINES[a]:
            if (a, n) not in pool:
                pool[a, n] = study.questions(data / n, a, words)
    used = set()
    for s in sizes:
        for a, k, reverse in STRATA:
            for task in study.KINDS:
                available = [(n, t) for n in study.LINES[a]
                             for t in sorted(pool[a, n][k], key=lambda x: x["slot"])
                             if t["task"] == task and t["eligible"] and (s, a, n, t["id"]) not in used]
                n, t = rng.choice(available)
                used.add((s, a, n, t["id"]))
                selected.append({"size": s, "arm": a, "line": n, "list": k, "id": t["id"], "task": task,
                                 "reverse": reverse, "target": t["misleading" if reverse else "name"],
                                 "question": t["messages"][-1]["content"], "text": answers[s, a, n, k][t["id"]]})
    rng.shuffle(selected)
    return {str(i): x for i, x in enumerate(selected, 1)}


def shown(rows):
    return "".join(f'[{i}] {r["question"]}\nName: {r["target"]}\nAnswer: {json.dumps(r["text"], ensure_ascii=False)}\n\n'
                   for i, r in rows.items()).rstrip() + "\n"


def draw(folder, rows):
    if any((folder / f).exists() for f in (orders.TEXT, orders.LABELS, orders.KEY)):
        raise SystemExit("the blind sample or labels already exist")
    folder.mkdir(parents=True, exist_ok=True)
    write(folder / orders.TEXT, shown(rows))
    return len(rows)


def too_many(key, odd):
    if len(key) not in (36, 72):
        raise SystemExit("incomplete audit")
    limit, single = (4, 2) if len(key) == 72 else (2, 1)
    return len(odd) > limit or any(v > single for v in Counter(key[n]["task"] for n in odd).values())


def audit(folder, rows, compare=False):
    text, labels = orders.of_audit(folder, orders.TEXT, orders.LABELS)
    if text != shown(rows):
        raise SystemExit("the blind sample differs from the draw")
    # Require a full set of labels before constructing the key.
    items = [line.split() for line in labels.splitlines() if line.strip()]
    if (len(items) != len(rows) or any(len(x) != 2 or x[1] not in count.LABEL for x in items)
            or {x[0] for x in items} != set(rows)):
        raise SystemExit("each answer needs one number and one of exact, forgiven, wrong")
    key = {i: {**r, "counts as": count.LABEL[count.grade(r["text"], r["target"], r["task"])]}
           for i, r in rows.items()}
    given, odd = when.differing(key, labels)
    file = folder / orders.KEY
    if compare and not file.exists():
        write(file, json.dumps(key, ensure_ascii=False, indent=1) + "\n")
    if not file.exists() or json.loads(file.read_text(encoding="utf-8")) != key:
        raise SystemExit("missing or inconsistent audit key")
    if compare:
        print(f"{len(key) - len(odd)} of {len(key)} labels agree.")
        for n in odd:
            print(f"{n}. {key[n]['task']}, program {key[n]['counts as']}, lead {given[n]}")
    if too_many(key, odd):
        note = folder / orders.EXAMINED
        if not note.is_file() or not note.read_text(encoding="utf-8").strip():
            raise SystemExit(f"STOP: examine the judge in public first ({orders.EXAMINED})")
    return odd


def main():
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    what, *args = sys.argv[1:] or [""]
    sizes = study.SIZES
    if args[-1:] == ["without=1.5B"] and what != "register":
        sizes, args = ("3B",), args[:-1]
    if len(args) != {"register": 2, "machine": 2, "draw": 3, "compare": 3, "evaluate": 4}.get(what):
        raise SystemExit(__doc__)
    data, out, *rest = map(Path, args)
    if what == "register":
        print(json.dumps(study.register(data, out), indent=1, allow_nan=False))
        return
    cells, answers = study.checked(data, out, sizes)
    if what == "machine":
        print(json.dumps(cells, indent=1))
        return
    rows = sample(data, sizes, answers)
    if what == "draw":
        print(draw(rest[0], rows), "answers in", orders.TEXT)
        return
    audit(rest[0], rows, compare=what == "compare")
    if what == "evaluate":
        target = rest[1]
        if target.exists():
            raise SystemExit(f"{target.name} already exists")
        result = {s: count.analyse(data, s, answers) for s in sizes}
        write(target, json.dumps(result, indent=1, allow_nan=False) + "\n")
        for size, data_for_size in result.items():
            for n, claims in data_for_size["claims"].items():
                print(size, n, claims["main"]["verdict"])


if __name__ == "__main__":
    main()
