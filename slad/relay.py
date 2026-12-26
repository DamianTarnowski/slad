"""E30. Register, verify generated prompts, read the blind sample, evaluate.

    python -m slad.relay register DATA TOKENIZER > cards/E30.json
    python -m slad.relay machine DATA OUT
    python -m slad.relay tokens DATA OUT TOKENIZER
    python -m slad.relay check DATA OUT
    python -m slad.relay draw DATA OUT AUDIT
    python -m slad.relay compare DATA OUT AUDIT
    python -m slad.relay evaluate DATA OUT AUDIT RESULT.json

The first command uses only E27 files and the tokenizer. Machine is the gate
after Direct. The tokens check uses the tokenizer after the final generation.
Check and all later commands rebuild the dependent inputs without that library.
Publish raw records before drawing. Publish all blind labels before comparing.
"""
from collections import Counter
import json
from pathlib import Path
import random
import sys

from . import count_relay as score, gaps, relay_data as d, shared, tasks
from .relay_data import require

LABELS = ("exact", "forgiven", "stripped", "wrong")


def draw(data, out):
    rng, found, phrases = random.Random(d.SEED), [], d.words()
    for size in d.SIZES:
        for a in d.MAIN:
            qs = {n: d.questions(data/n, a, phrases) for n in d.LINES[a]}
            answers = {}

            def pick(route, task, half, count):
                k = d.key(route, half)
                origin = d.key("Name" if task == "name" else "Direct", half)
                pool = [(n, q) for n in d.LINES[a] for q in sorted(qs[n][origin], key=lambda x: x["slot"])
                        if q["task"] == task and (task == "name" or q["eligible"])]
                require(len(pool) == (272 if task == "letter" else 288), "wrong audit pool")
                chosen = [rng.choice(pool)] if count == 1 else rng.sample(pool, count)
                for n, q in chosen:
                    if n not in answers:
                        answers[n] = score.load(out/size/a/n)
                    i = d.ident(k, task, q["slot"])
                    found.append(dict(size=size, arm=a, route=route, task=task, half=half,
                                      line=n, id=i, question=q["messages"][-1]["content"],
                                      target=q["name"], text=answers[n][i]["text"]))

            for route in d.GENERATED:
                for task in d.TASKS:
                    for half in d.HALVES:
                        pick(route, task, half, 1)
            for half in d.HALVES:
                pick("Name", "name", half, 2)
    require(len(found) == len({(f["size"], f["arm"], f["line"], f["id"]) for f in found}) == 136,
            "wrong sample or repetition")
    rng.shuffle(found)
    return {str(i): q for i, q in enumerate(found, 1)}


def shown(rows):
    return "".join(f'[{i}] {r["question"]}\nTarget name {r["target"]}\n'
                   f'Answer {json.dumps(r["text"], ensure_ascii=False)}\n\n' for i, r in rows.items())


def check_limit(disputed):
    tasks_wrong = Counter(row["task"] for row in disputed)
    route_wrong = Counter(row["route"] for row in disputed)
    require(len(disputed) <= 4 and tasks_wrong["name"] <= 1 and
            max(tasks_wrong.values(), default=0) <= 2 and max(route_wrong.values(), default=0) <= 2,
            "STOP: withhold verdicts, explain publicly and resolve the blind check")


def audit(folder, rows, compare=False):
    require((folder/gaps.TEXT).read_text(encoding="utf-8") == shown(rows), "altered display")
    given = [t.split() for t in (folder/gaps.LABELS).read_text(encoding="utf-8").splitlines() if t.strip()]
    require(len(given) == len(rows) == 136 and all(len(x) == 2 and x[1] in LABELS for x in given)
            and {x[0] for x in given} == set(rows), "expected exactly 136 numbered labels")
    labels = dict(given)
    key, disputed = {}, []
    for i, q in rows.items():
        name, task, text = q["target"], q["task"], q["text"]
        lab = labels[i]
        require(task != "name" or lab in ("exact", "wrong"), "invalid Name label")
        actual = score.label(text, name, task)
        entry = key[i] = dict(q, reader=lab, program=actual)
        if q["route"] == "Direct":
            entry["extracted"] = score.extracted(text, name, task)
        if actual != lab:
            disputed.append(entry)
    file = folder/gaps.KEY
    if compare and not file.exists():
        shared.write(file, json.dumps(key, indent=1, ensure_ascii=False) + "\n")
    require(file.is_file() and json.loads(file.read_text(encoding="utf-8")) == key,
            "missing or altered key")
    if compare:
        print(f"The lead and the program agreed on {136-len(disputed)} of 136 labels.")
        for i, row in key.items():
            if row["reader"] != row["program"]:
                extra = f' Extract passed = {row["extracted"]}.' if "extracted" in row else " No Extract decision."
                print(f'\nItem {i}, {row["route"]}, {row["task"]}. Reader {row["reader"]}, '
                      f'program {row["program"]}.' + extra)
    check_limit(disputed)


def supplement(data, out):
    """Report multiple colons, changed Direct replies and the effect on each affected pair."""
    old, descriptions = d.reference(data), d.words()
    differences, colons, gold = [], [], {}
    for s, a, n in d.jobs():
        qs = d.questions(data/n, a, descriptions)
        folder = out/s/a/n
        if a == "text":
            gold[f"{s}/{n}"] = sum(x["text"] == y["text"] for k in ("gold-own", "gold-other")
                                   for x, y in zip(shared.read(folder/(k+".jsonl")),
                                                   shared.read(out/s/"untrained"/n/(k+".jsonl")), strict=True))
        before = [old[s, a, n, k][1] for k in d.DIRECT]
        now = [shared.read(folder/(k+".jsonl")) for k in d.DIRECT]
        for j, t in enumerate(qs[d.DIRECT[0]]):
            code = dict(size=s, arm=a, line=n, task=t["task"], slot=t["slot"], eligible=t["eligible"])
            values = [qs[k][j]["name"] for k in d.DIRECT]
            earlier = [items[j]["text"] for items in before]
            current = [items[j]["text"] for items in now]
            for i, text in enumerate(current):
                if tasks.split(text)[0] is not None and ":" in tasks.split(text)[1]:
                    colons.append(dict(code, side=d.HALVES[i], text=text,
                                       extracted=score.extracted(text, values[i], t["task"])))
            if current != earlier:
                pairs = [[m["pair"] for m in score.pair(replies, values, t["task"])[:2]]
                         for replies in (earlier, current)]
                differences.append(dict(code, before=earlier, now=current,
                                        old_direct_extract=pairs[0], new_direct_extract=pairs[1]))
    return dict(changes=differences, multiple=colons, gold=gold)


def main():
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    what, *args = sys.argv[1:] or [""]
    if len(args) != {"register": 2, "machine": 2, "tokens": 3, "check": 2,
                     "draw": 3, "compare": 3, "evaluate": 4}.get(what):
        raise SystemExit(__doc__)
    data, out, *rest = map(Path, args)
    if what == "register":
        print(json.dumps(d.register(data, out), indent=1, allow_nan=False))
        return
    if what == "machine":
        print(json.dumps(d.machine(data, out, d.the_card(data)), indent=1))
        return
    report = d.checked(data, out, rest[0] if what == "tokens" else None)
    if what in ("tokens", "check"):
        print(json.dumps(report, indent=1))
        return
    rows = draw(data, out)
    folder = rest[0]
    if what == "draw":
        folder.mkdir(parents=True, exist_ok=True)
        require(not any((folder/f).exists() for f in (gaps.TEXT, gaps.KEY, gaps.LABELS)),
                "choose a fresh audit folder")
        shared.write(folder/gaps.TEXT, shown(rows))
        print(len(rows), "answers")
        return
    audit(folder, rows, compare=what == "compare")
    if what == "evaluate":
        target = rest[1]
        other = target.with_name("checks.json")
        require(target != other and not target.exists() and not other.exists(), "choose fresh result files")
        checks = supplement(data, out)
        result = score.evaluate(data, out)
        for file, value in ((other, checks), (target, result)):
            shared.write(file, json.dumps(value, indent=1, allow_nan=False) + "\n")
        for number, variants in result["claims"].items():
            print(number, variants["main"]["verdict"])


if __name__ == "__main__":
    main()
