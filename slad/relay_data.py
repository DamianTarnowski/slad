"""E30. Fixed words, generated dependencies and the E27 machine check."""
import json
from pathlib import Path
import re

from . import (description_data as e27, gaps, match, orders, prompts, selective,
               shared, sizes, tasks, uses, world)
from .kinds import stop

SIZES = ("3B", "1.5B")
MAIN = ("match", "when")
ARMS = (*MAIN, "text", "untrained", "read", "changing")
LINES = {a: tasks.names() if a in MAIN else tasks.names(tasks.FEW_LINES) for a in ARMS}
TASKS = tasks.P_KINDS
HALVES = ("own", "other")
GENERATED = ("Direct", "Fresh", "Keep", "Swap", "Gold")
ROUTES = ("Direct", "Extract", *GENERATED[1:])
DIRECT = ("words-own", "words-other")
NAMES = ("name-own", "name-other")
STATIC = (*DIRECT, *NAMES, "gold-own", "gold-other")
DYNAMIC = tuple(f"{k}-{h}" for k in ("fresh", "keep", "swap") for h in HALVES)
LISTS = (*STATIC, *DYNAMIC)
POINT = 3.37020139492
LEVEL = .99375
SEED = "slad-audit-E30"
PROGRAMS = ("relay_data.py", "run_relay.py", "count_relay.py", "relay.py", *e27.PROGRAMS)
E27_ARCHIVE = "results/E27/raw.tar.xz"
FEW = tasks.names(tasks.FEW_LINES)


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def sets():
    return [(a, n) for a in ARMS for n in LINES[a]]


def jobs():
    return [(s, a, n) for s in SIZES for a, n in sets()]


def key(route, half):
    return ("words" if route in ("Direct", "Extract") else route.lower()) + "-" + half


def ident(k, task, slot):
    return f"{k}/{task}/{slot}"


def item(q, k, task, messages):
    return {**q, "list": k, "id": ident(k, task, q["slot"]), "task": task, "messages": messages}


def fresh(q, np, reply):
    """The new user message has just the verbatim reply, no old conversation."""
    statement = uses.ABOUT.format(np=np) + " " + match.IS.format(np, reply)
    return [q["messages"][0], {"role": "user", "content": statement},
            {"role": "assistant", "content": world.ACK}, q["messages"][-1]]


def nouns(folder, arm):
    return {f["slot"]: f["np"] for f in shared.read(folder / "facts.jsonl")
            if f["group"] == e27.GROUP[arm]}


def questions(folder, arm, descriptions):
    """The six fixed lists. The task-independent name question is asked once per side."""
    phrases = nouns(folder, arm)
    prior = e27.questions(folder, arm, descriptions)
    out = {k: [] for k in STATIC}
    for half in HALVES:
        direct, name, gold = (key(a, half) for a in ("Direct", "Name", "Gold"))
        out[direct] = prior[direct]
        for j, (slot, np) in enumerate(phrases.items()):
            three = out[direct][j*3:(j+1)*3]
            require(tuple(q["task"] for q in three) == TASKS and all(q["slot"] == slot for q in three),
                    f"{folder.name}: wrong task order")
            one = three[0]
            before = one["messages"][:-1]
            require(all(q["messages"][:-1] == before and q["name"] == one["name"] for q in three),
                    f"{folder.name}: task-dependent name question")
            prompt = world.ask(world.TEST_QUESTIONS["q1"], np)
            out[name].append(item(one, name, "name", [*before, {"role": "user", "content": prompt}]))
            for q in three:
                out[gold].append(item(q, gold, q["task"], fresh(q, np, q["name"])))
    ids(out)
    return out


def dependent(folder, arm, static, supplied):
    """Only slot, message history and raw Name texts go into these questions."""
    phrases = nouns(folder, arm)
    need = {q["id"] for k in NAMES for q in static[k]}
    require(set(supplied) == need and all(isinstance(v, str) for v in supplied.values()),
            "incomplete name inputs")
    out = {k: [] for k in DYNAMIC}
    for h, opposite in zip(HALVES, reversed(HALVES), strict=True):
        name_list = key("Name", h)
        for i, t in enumerate(static[key("Direct", h)]):
            q = static[name_list][i//3]
            slot = t["slot"]
            require(slot == q["slot"], "mismatched Name and task slots")
            np = phrases[slot]
            reply = supplied[q["id"]]
            other = supplied[ident(key("Name", opposite), "name", slot)]
            keep = [*q["messages"], {"role": "assistant", "content": reply}, t["messages"][-1]]
            for route, messages in (("Fresh", fresh(t, np, reply)), ("Keep", keep), ("Swap", fresh(t, np, other))):
                k = key(route, h)
                out[k].append(item(t, k, t["task"], messages))
    ids(out)
    return out


def ids(qs):
    keys = {k: [q["id"] for q in tests] for k, tests in qs.items()}
    for k, seq in keys.items():
        require(len(seq) == len(set(seq)) == (24 if k in NAMES else 72), f"invalid list {k}")
    return keys


def digests(qs, encode=None):
    if encode is None:
        return {k: prompts.list_id(v) for k, v in qs.items()}
    return {k: prompts.list_id(v, encode) for k, v in qs.items()}


def code():
    return shared.code_id("torch", *PROGRAMS)


def words():
    return json.loads(e27.WORDS.read_text(encoding="utf-8"))


def reference(data):
    """Only the E27 lists repeated here. No assessment of their answers."""
    old = e27.the_card(data)
    paths = {(s, a, n): f"{s}/{a}/{n}" for s, a, n in jobs()}
    raw = gaps.unpacked(E27_ARCHIVE, {f"{p}/{file}" for p in paths.values()
                                     for file in ("about.json", "words-own.jsonl", "words-other.jsonl")})
    result = {}
    for (s, a, n), path in paths.items():
        meta = json.loads(raw[f"{path}/about.json"])
        require({k: v for k, v in meta.items() if k != "sha256"} == e27.made(old, s, a, n),
                f"{path}: E27 record changed")
        for k in DIRECT:
            blob = raw[f"{path}/{k}.jsonl"]
            sha = orders.digest(blob)
            require(sha == meta["sha256"][k], f"{path}: E27 list changed")
            result[s, a, n, k] = sha, [json.loads(row) for row in blob.splitlines()]
    return result


def published(reference_rows):
    return {"/".join(key): value[0] for key, value in reference_rows.items()}


def register(data, token_dir):
    from .register import tokenizer
    old, descriptions = e27.the_card(data), words()
    records = reference(data)
    checks, queries, tokens = code(), {}, {}
    require(all(checks[k] == v for k, v in old["code"].items()), "changed E27 code")
    exclusions = e27.check_design(data, descriptions)
    require(sum(map(len, exclusions.values())) == 16, "wrong letter exclusions on C")
    for s in SIZES:
        chat = shared.Chat(tokenizer(token_dir, sizes.the_model(s)), world.SYSTEM)
        tokens[s] = {}
        for a, n in sets():
            qs = questions(data / n, a, descriptions)
            text, tok = digests(qs), digests(qs, chat.ids)
            require(queries.setdefault(a, {}).setdefault(n, text) == text, "mismatched static prompts")
            tokens[s].setdefault(a, {})[n] = tok
            for k in DIRECT:
                require(text[k] == old["questions"][a][n][k] and tok[k] == old["tokens"][s][a][n][k]
                        and ids(qs)[k] == [r["id"] for r in records[s, a, n, k][1]],
                        f"{s}, {a}, {n}: Direct mismatch")
    require(len(jobs()) == 72 and len(records) == 144, "unexpected size")
    return {"card": "E30", "level": LEVEL, "critical value": POINT, "code": checks, "data": old["data"],
            "descriptions": old["descriptions"], "settings": old["settings"], "adapters": old["adapters"],
            "lines": LINES, "questions": queries, "tokens": tokens, "published": published(records),
            "dependent": list(DYNAMIC), "answers": 55296, "equal initials C": exclusions}


def the_card(data):
    old, card = e27.the_card(data), selective.registered("E30")
    wanted = {"card": "E30", "code": code(), "level": LEVEL, "critical value": POINT, "lines": LINES,
              "answers": 55296, "dependent": list(DYNAMIC)}
    wanted.update({k: old[k] for k in ("settings", "descriptions", "data", "adapters", "equal initials C")})
    stop([f"unexpected registration field {k}" for k, v in wanted.items() if card.get(k) != v])
    return card


def static_check(card, size, a, n, qs, encode=None):
    require(digests(qs) == card["questions"][a][n], f"{a}/{n}: changed questions")
    if encode is not None:
        require(digests(qs, encode) == card["tokens"][size][a][n], f"{size}/{a}/{n}: changed tokens")


def about(card, s, a, n, qs, tokens):
    method = e27.ADAPTER[a]
    return {"card": "E30", "size": s, "arm": a, "line": n, "code": card["code"],
            "adapter": card["adapters"][s][method][n] if method else None,
            "questions": digests(qs), "tokens": tokens, **card["settings"][s]}


def target(card, s, a, n, qs, dynamic=None):
    static = card["tokens"][s][a][n]
    values = {k: static[k] for k in qs if k in static}
    if dynamic is not None:
        require(set(dynamic) == set(DYNAMIC) and all(isinstance(t, str) and re.fullmatch("[0-9a-f]{64}", t)
                                                    for t in dynamic.values()), "invalid dependent token hashes")
        values.update(dynamic)
    require(set(values) == set(qs), "incomplete token hashes")
    return about(card, s, a, n, qs, values)


def read(folder, record, meta, qs):
    stop(orders.whole(folder, record, meta, qs, ids(qs)))
    out = {}
    for k in qs:
        rows = shared.read(folder / f"{k}.jsonl")
        require(all(0 <= r["tokens"] <= 64 for r in rows), f"{folder.name}: bad token length")
        out[k] = rows
    return out


def gate(changes):
    require(set(changes) == {"/".join(job) for job in jobs()}, "missing Direct combination")
    main = control = 0
    for name, value in changes.items():
        require(value in (0, 1), f"STOP: more than one changed Direct reply for {name}")
        if name.split("/")[1] in MAIN:
            main += value
        else:
            control += value
    require(main <= 6 and control <= 3,
            f"STOP: E27 replay failed, {main} changes on main arms and {control} on controls")
    return {"main": main, "controls": control, "by line": changes}


def machine(data, out, card):
    old, descriptions = reference(data), words()
    require(published(old) == card["published"], "unregistered E27 reference")
    changes = {}
    for s, a, n in jobs():
        qs = questions(data / n, a, descriptions)
        static_check(card, s, a, n, qs)
        direct = {k: qs[k] for k in DIRECT}
        rows = read(out/s/a/n, "direct.json", target(card, s, a, n, direct), direct)
        changes[f"{s}/{a}/{n}"] = sum(x["text"] != y["text"] for k in DIRECT
                                      for x, y in zip(old[s, a, n, k][1], rows[k], strict=True))
    return gate(changes)


def replies(folder):
    return {r["id"]: r["text"] for k in NAMES for r in shared.read(folder / (k + ".jsonl"))}


def check_more(card, data, out, s, a, n, qs, encode=None):
    folder = out/s/a/n
    extra = dependent(data/n, a, qs, replies(folder))
    more = {k: qs[k] for k in STATIC if k not in DIRECT} | extra
    if encode is None:
        meta = json.loads((folder/"about.json").read_text(encoding="utf-8"))
        tok = {k: meta["tokens"][k] for k in DYNAMIC}
    else:
        tok = digests(extra, encode)
    return read(folder, "about.json", target(card, s, a, n, more, tok), more)


def checked(data, out, token_dir=None):
    card, descriptions = the_card(data), words()
    report = machine(data, out, card)
    for s in SIZES:
        encode = None
        if token_dir is not None:
            from .register import tokenizer
            tok = tokenizer(token_dir, sizes.the_model(s))
            encode = shared.Chat(tok, world.SYSTEM).ids
        for a, n in sets():
            qs = questions(data/n, a, descriptions)
            static_check(card, s, a, n, qs, encode)
            check_more(card, data, out, s, a, n, qs, encode)
    return report
