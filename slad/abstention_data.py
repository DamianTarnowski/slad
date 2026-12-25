"""E29. Registration, checks on the archived controls and the mandatory E20 replay."""
from collections import Counter
import json

from . import (analyse, build_abstention, gaps, orders, prompts, selective, shared,
               sizes, tasks, uses, world)
from .build_abstention import need
from .kinds import stop

SIZE = "1.5B"
NEW = build_abstention.ARMS
BASE = "gaps"
MAIN = (*NEW, BASE)
CONTROLS = ("untrained", "mix")
ARMS = (*MAIN, *CONTROLS)
LINES = {a: gaps.names(a) for a in ARMS}
TRAINED = [tasks.arm(SIZE, a) for a in NEW]
STARTER = "abstention_arms.py"
PROGRAMS = tuple(dict.fromkeys((
    "abstention.py", "abstention_data.py", "count_abstention.py", "build_abstention.py",
    "run_abstention.py", "run_tasks.py", "tasks.py", "register.py", "polite.py", "sizes.py",
    "e00b.py", "run_lines.py", "run_kinds.py", "analyse.py", "uses.py", *gaps.PROGRAMS)))
POINT = 3.37020139492
LEVEL = 0.99375
E20 = "results/E20/raw.tar.xz"
PRIMARY_MAX = 11
PROMPT_MAX = 6


def code():
    return shared.code_id("torch", STARTER, *PROGRAMS)


def sets(ways=ARMS):
    return [(a, n) for a in ways for n in LINES[a]]


def ids(questions):
    keys = [t["id"] for t in questions]
    need(len(keys) == len(set(keys)) == 3010, "expected 3,010 different questions")
    return keys


def answer_rows(blob, keys):
    rows = [json.loads(x) for x in blob.splitlines()]
    need([r["id"] for r in rows] == keys and all(
        isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= gaps.LONGEST
        for r in rows), "missing or invalid answers")
    return rows


def references(data):
    """The archive supplies both the controls and the test for the repeated gaps lists."""
    previous = gaps.the_card(SIZE)
    paths = {(a, n): f"answers/{SIZE}/{a}/{n}" for a, n in sets((BASE, *CONTROLS))}
    records = {n: f"runs/{SIZE}/{BASE}/{n}/stat.json" for n in LINES[BASE]}
    raw = gaps.unpacked(E20, {f"{p}/{file}" for p in paths.values()
                              for file in ("about.json", "answers.jsonl")} | set(records.values()))
    weights, published, controls, texts = {}, {}, {}, {}
    for n, file in records.items():
        stat = json.loads(raw[file])
        stop(analyse.record_flaws(stat, n, BASE, [gaps.STEP], data / n))
        need(analyse.settings_of(stat) == previous["settings"] and stat["data"] == previous["data"][n],
             f"{n}: gaps training conditions changed")
        weights[n] = stat["files"][tasks.ADAPTER]
    questions = {n: gaps.questions(data / n) for n in LINES[BASE]}
    for (a, n), path in paths.items():
        qs = questions[n]
        record, answers = (raw[f"{path}/{file}"] for file in ("about.json", "answers.jsonl"))
        rows = answer_rows(answers, ids(qs))
        sha = weights[n] if a == BASE else None if a == "untrained" else previous["adapters"][a][n]
        expected = gaps.made(previous, a, n, sha)
        digest = orders.digest(answers)
        need(prompts.list_id(qs) == expected["questions"] and
             json.loads(record) == {**expected, "sha256": {"answers": digest}},
             f"{a} {n}: E20 questions, adapter, answers or settings changed")
        published[f"{a}/{n}"] = digest
        if a == BASE:
            texts[n] = [r["text"] for r in rows]
        else:
            controls[a, n] = record, answers
    return weights, published, controls, texts


def validate_training(folder, chat, previous):
    """Check all choices and compare actual supervised token sequences on the changed rows."""
    n = folder.name
    original = shared.read(folder / "train-gaps.jsonl")
    planned = build_abstention.training(folder, int(n.split("-")[1]))
    changed = {}
    for arm, expected in planned.items():
        new = shared.read(folder / shared.training_file(tasks.arm(SIZE, arm)))
        need(new == expected, f"{arm}/{n}: not the specified assignment")
        changed[arm] = [i for i, (x, y) in enumerate(zip(original, new, strict=True)) if x != y]
        need(len(changed[arm]) == 144, f"{arm}/{n}: expected 144 changes")
        for i in changed[arm]:
            x, y = original[i], new[i]
            need(x["group"] == "B" and {**y, "messages": x["messages"]} == x and
                 x["messages"][-1] == y["messages"][-1] and
                 chat.example(x["messages"], x["answer"])[1] == chat.example(y["messages"], y["answer"])[1],
                 f"{arm}/{n}, row {i}: changed target or question")
        need(Counter(len(new[i]["messages"]) for i in changed[arm]) == {2: 72, 4: 72},
             f"{arm}/{n}: not half notes")
    need(changed[NEW[0]] == changed[NEW[1]], f"{n}: different row assignments")
    tokens = gaps.trained_tokens(chat, folder, BASE)
    need(tokens == previous["trained tokens"][BASE][n], f"{n}: E20 target weights changed")
    return tokens


def register(data, token_dir):
    from .register import tokenizer
    before = gaps.the_card(SIZE)
    tok = tokenizer(token_dir, sizes.the_model(SIZE))
    chat = shared.Chat(tok, world.SYSTEM)
    now = code()
    frozen = before["settings"]["code"] | before["programs"]
    stop([f"frozen E20 program changed: {k}" for k, v in frozen.items() if now.get(k) != v])
    weights, published, _, _ = references(data)
    files, targets = {}, {}
    for n in LINES[BASE]:
        files[n] = shared.checksums(data / n)
        extra = {shared.training_file(a) for a in TRAINED}
        need(set(files[n]) == set(before["data"][n]) | extra and
             all(files[n].get(k) == v for k, v in before["data"][n].items()), f"{n}: changed E20 data")
        targets[n] = validate_training(data / n, chat, before)
        qs = gaps.questions(data / n)
        need(prompts.list_id(qs) == before["questions"][n] and
             prompts.list_id(qs, chat.ids) == before["tokens"][n], f"{n}: changed questions or tokens")
    plan = analyse.plans(tok, data, LINES[BASE], TRAINED, [gaps.STEP])
    # Recheck after tokenisation and planning, in case the inputs changed during registration.
    stop(uses.lines_ok(data, files))
    return {"card": "E29", "size": SIZE, "lines": list(gaps.LINES), "arms": TRAINED,
            "checkpoints": [gaps.STEP], "keep": "", "settings": before["settings"],
            "starter": {STARTER: now[STARTER]}, "programs": {k: now[k] for k in PROGRAMS},
            "data": files, "plan": plan, "level": LEVEL, "critical value": POINT, "longest": gaps.LONGEST,
            "systems": before["systems"], "trained tokens": targets, "adapters": {BASE: weights},
            "questions": before["questions"], "tokens": before["tokens"], "published": published,
            "new answers": 108360, "max changes": {"prompt per line": PROMPT_MAX, "primary": PRIMARY_MAX}}


def the_card(data):
    card = selective.registered("E29")
    before = gaps.the_card(SIZE)
    for k in ("size", "lines", "settings", "systems", "questions", "tokens", "longest", "checkpoints"):
        need(card[k] == before[k], f"not the E20 {k}")
    need((card["card"], card["arms"], card["level"], card["critical value"], card["max changes"]) ==
         ("E29", TRAINED, LEVEL, POINT, {"prompt per line": PROMPT_MAX, "primary": PRIMARY_MAX}),
         "not the E29 registration")
    need(card["starter"] | card["programs"] | card["settings"]["code"] == code(),
         "not the registered programs")
    stop(uses.lines_ok(data, card["data"]))
    return card


def adapter(card, out, arm, n):
    if arm == BASE:
        return card["adapters"][BASE][n]
    path = out / "runs" / SIZE / tasks.arm(SIZE, arm) / n / "stat.json"
    return json.loads(path.read_text(encoding="utf-8"))["files"][tasks.ADAPTER]


def record(card, out, arm, n):
    return {**gaps.made(card, arm, n, adapter(card, out, arm, n)), "card": "E29"}


def flaws(out, about, qs):
    folder = gaps.folder_of(out, SIZE, about["way"], about["line"])
    return orders.whole(folder, "about.json", about, ("answers",), {"answers": ids(qs)})


def read_set(card, data, out, a, n):
    qs = gaps.questions(data / n)
    need(prompts.list_id(qs) == card["questions"][n], f"{a}/{n}: unregistered questions")
    stop(flaws(out, record(card, out, a, n), qs))
    blob = (gaps.folder_of(out, SIZE, a, n) / "answers.jsonl").read_bytes()
    return qs, answer_rows(blob, ids(qs))


def repeated(questions, archived, current):
    """Count changed texts, never whether a reply is correct."""
    totals, changes = Counter(), Counter()
    primary = affected = 0
    for q, x, y in zip(questions, archived, current, strict=True):
        p = q["prompt"]
        diff = x != y
        totals[p] += 1
        changes[p] += diff
        if p in gaps.LEFT_OUT and (q["kind"] == "trios" or
                                  (q["kind"] == "plain" and q["group"] == "A")):
            primary += 1
            affected += diff
    need(totals == dict.fromkeys(gaps.SYSTEMS, 602) and primary == 1344, "incomplete replay")
    return {"by prompt": dict(changes), "primary": affected}


def gate(report):
    need(set(report) == set(LINES[BASE]), "replay missing a line")
    for n, r in report.items():
        by = r["by prompt"]
        need(set(by) == set(gaps.SYSTEMS) and all(0 <= x <= PROMPT_MAX for x in by.values())
             and 0 <= r["primary"] <= sum(by[p] for p in gaps.LEFT_OUT), f"STOP: replay failed on {n}, {r}")
    total = sum(r["primary"] for r in report.values())
    need(total <= PRIMARY_MAX, f"STOP: too many changed primary answers, {total} of 16128")


def machine(card, data, out, install=False):
    weights, published, controls, old = references(data)
    need(weights == card["adapters"][BASE] and published == card["published"],
         "published E20 controls or adapters differ")
    report = {}
    for n in LINES[BASE]:
        qs, rows = read_set(card, data, out, BASE, n)
        report[n] = repeated(qs, old[n], [r["text"] for r in rows])
    gate(report)
    for (a, n), contents in controls.items():
        folder = gaps.folder_of(out, SIZE, a, n)
        for file, payload in zip(("about.json", "answers.jsonl"), contents, strict=True):
            target = folder / file
            if install and not target.exists():
                folder.mkdir(parents=True, exist_ok=True)
                target.write_bytes(payload)
            need(target.read_bytes() == payload, f"{a}/{n}/{file}: not the published control")
    return report


def checked(data, out):
    card = the_card(data)
    report = machine(card, data, out)
    stop(analyse.problems(data, out / "runs" / SIZE, LINES[BASE], [gaps.STEP], TRAINED,
                          card["settings"], card["data"], plans=card["plan"]))
    for a, n in sets(NEW):
        read_set(card, data, out, a, n)
    return report
