"""E28. Question design, token and training checks, machine controls."""
from collections import Counter
import hashlib
import json

from . import (analyse, build_owners, gaps, match, natural, orders, prompts, selective,
               shared, sizes, tasks, uses, world)
from .kinds import stop

SIZE = "3B"
MAIN = ("owner", "across", "match")
ARMS = (*MAIN, "owner-A", "across-A", "base", "text", "changing")
GROUP = {a: "A" if a.endswith("-A") else "D" if a == "changing" else "C" for a in ARMS}
LINES = {a: tasks.names(tasks.FEW_LINES) if a == "changing" else tasks.names() for a in ARMS}
FEW = tasks.names(tasks.FEW_LINES)
SINGLES = ("new-own", "mark", "new-other")
DOUBLE = tuple(f"{half}-{i}" for i in range(1, 5) for half in ("pos", "neg"))
ROBERT = ("robert", *(f"robert-{k}" for k in DOUBLE))
LISTS = (*SINGLES, *DOUBLE)
SEED = "slad-audit-E28"
NEW = build_owners.ARMS
KINDS = tasks.P_KINDS
CARD = selective.CARDS / "E28.json"
LEVEL, POINT = 0.9875, 2.98087243005
TRAINED = [tasks.arm(SIZE, a) for a in NEW]
STARTER = "owners_arms.py"
PROGRAMS = tuple(dict.fromkeys(("owner_data.py", "build_owners.py", "owners.py", "run_owners.py",
                              "count_owners.py", "count_descriptions.py", "description_data.py", "descriptions.py",
                              "register.py", "polite.py", "sizes.py", "e00b.py",
                              "run_lines.py", "run_kinds.py", *match.PROGRAMS)))


def sets():
    return [(a, n) for a in ARMS for n in LINES[a]]


def lists(arm, n):
    return (*LISTS, *ROBERT) if arm in MAIN and n in FEW else LISTS


def test_names(f, partner):
    return {"S": f["old"], "X": f["new"], "Y": partner["new"]}


def eligible(names, task, two=False):
    keys = "SX" if two else "SXY"
    return task != "letter" or len({match.low(names[k]) for k in keys}) == len(keys)


def turns(f, other, person):
    """List -> (what the user says, expected value code). No announcement on two statements."""
    x, y = f["new"], other["new"]
    u, v, m = f["np"], other["np"], build_owners.role(f["slot"], person)
    start = uses.ABOUT.format(np=u) + " "
    named = match.IS.format
    if person == "Mark":
        yield "new-own", start + named(u, x), "X"
        yield "mark", start + named(m, x), "S"
        yield "new-other", start + named(v, x), "S"
        prefix = ""
    else:
        yield "robert", start + named(m, x), "S"
        prefix = "robert-"
    for idx, (user_name, foreign_name) in enumerate(((x, y), (x, y), (y, x), (y, x)), 1):
        for half, role in (("pos", u), ("neg", v)):
            parts = [named(role, user_name), named(m, foreign_name)]
            if idx in (2, 4):
                parts.reverse()
            expected = "S" if half == "neg" else "X" if idx < 3 else "Y"
            yield f"{prefix}{half}-{idx}", " ".join(parts), expected


def questions(folder, arm):
    group = GROUP[arm]
    ring = tasks.rings(folder, group)
    prompt = orders.SYSTEMS[tasks.HOME if arm == "changing" else tasks.AWAY]
    out = {k: [] for k in lists(arm, folder.name)}
    for f in tasks.facts_of(folder, group):
        slot = f["slot"]
        other = ring[slot][0]
        names = test_names(f, other)
        if len(set(names.values())) != 3:
            raise SystemExit(f"{folder.name}, {slot}: three distinct values required")
        first = [{"role": "system", "content": prompt}]
        if arm == "text":
            first += [{"role": "user", "content": match.IS.format(f["np"], names["S"])},
                      {"role": "assistant", "content": world.ACK}]
        for person in (("Mark", "Robert") if "robert" in out else ("Mark",)):
            for k, utterance, expected in turns(f, other, person):
                before = [*first, {"role": "user", "content": utterance},
                          {"role": "assistant", "content": world.ACK}]
                for task in KINDS:
                    question = uses.WORDINGS[task][tasks.OLD_WORDINGS[task]].format(np=f["np"])
                    out[k].append({"id": f"{k}/{task}/{slot}", "slot": slot, "task": task, "list": k,
                                   "name": names[expected], "target": expected, "values": names,
                                   "messages": [*before, {"role": "user", "content": question}]})
    return out


def references():
    """Only the three repeated lists of E26. Keep the strings for the machine test."""
    paths = {n: f"answers/3B/match/{n}" for n in tasks.names()}
    raw = gaps.unpacked("results/E26/raw.tar.xz", {f"{p}/{k}" for p in paths.values()
                                                     for k in ("about.json", *(x + ".jsonl" for x in SINGLES))})
    old, out = match.the_card(SIZE), {}
    for n, path in paths.items():
        rec = json.loads(raw[f"{path}/about.json"])
        for k in SINGLES:
            data = raw[f"{path}/{k}.jsonl"]
            if (orders.digest(data) != rec["sha256"][k]
                    or rec["questions"][k] != old["questions"]["match"][n][k]
                    or rec["tokens"][k] != old["tokens"]["match"][n][k]):
                raise SystemExit(f"{n}, {k}: changed E26 record")
            out[n, k] = rec, [json.loads(row) for row in data.splitlines()]
    return out


def validate_training(folder, chat, previous):
    """Check all rows, including unchanged rows, against the registered E26 training."""
    rows, slots, assignment = build_owners.plan(folder)
    n = folder.name
    if Counter(r["step"] for r in rows) != Counter({i: 8 for i in range(648)}):
        raise SystemExit(f"{n}: incomplete training")
    weights = previous["trained tokens"][n]
    for arm in NEW:
        suffix = tasks.arm(SIZE, arm)
        source = folder / f"train-{suffix}.jsonl"
        wanted = build_owners.changed_turns(rows, slots, assignment, arm)
        if source.read_bytes() != build_owners.encoded(wanted):
            raise SystemExit(f"{n}: {arm} does not match the assigned edits")
        edits = [i for i, (a, b) in enumerate(zip(rows, wanted, strict=True)) if a != b]
        if len(edits) != 216 or set(edits) != set(assignment["rows"]):
            raise SystemExit(f"{n}: wrong changed examples")
        for i in edits:
            before, after = rows[i], wanted[i]
            messages = after["messages"].copy()
            messages[1] = before["messages"][1]
            if {**after, "messages": messages} != before:
                raise SystemExit(f"{n}, {i}: changed more than the user turn")
            # Check actual template boundaries, not only the count of words.
            ends = [chat.example(r["messages"], r["answer"])[1] for r in (before, after)]
            if ends[0] != ends[1]:
                raise SystemExit(f"{n}, {i}: changed supervised tokens")
        if tasks.trained_tokens(chat, folder, suffix) != weights:
            raise SystemExit(f"{n}: changed trained weights")
    rows = assignment["rows"]
    digest = hashlib.sha256(json.dumps(assignment, sort_keys=True).encode()).hexdigest()
    return {"candidate": assignment["candidate"], "score": assignment["score"], "sha256": digest,
            "people": dict(sorted(Counter(x["person"] for x in rows.values()).items())),
            "sections": dict(Counter(x["section"] for x in rows.values())),
            "trained tokens": weights}


def code():
    return shared.code_id("torch", STARTER, *PROGRAMS)


def check_engine_settings(card):
    """The frozen E22 loader verifies these settings against the live engine and model."""
    expected = tasks.asking(card)
    if {k: v for k, v in expected.items() if k != "code"} != uses.asking(SIZE):
        raise SystemExit("inconsistent asking settings between registration and engine loader")


def register(data, token_dir):
    from .register import tokenizer
    before, previous = match.the_card(SIZE), references()
    check_engine_settings(before)
    tok = tokenizer(token_dir, sizes.the_model(SIZE))
    chat = shared.Chat(tok, world.SYSTEM)
    now = code()
    old = before["programs"] | before["settings"]["code"]
    stop([f"frozen E26 program changed: {k}" for k, v in old.items() if now.get(k) != v])
    files = {n: shared.checksums(data / n) for n in tasks.names()}
    for n, sums in files.items():
        new_files = {f"train-{arm}.jsonl" for arm in TRAINED}
        if (set(sums) != set(before["data"][n]) | new_files
                or any(sums.get(k) != v for k, v in before["data"][n].items())):
            raise SystemExit(f"{n}: wrong inputs for E28")
    draws = {n: validate_training(data / n, chat, before) for n in tasks.names()}
    queries, tokens, published, exclusions = {}, {}, {}, {}
    total = 0
    for a, n in sets():
        qs = questions(data / n, a)
        if tuple(qs) != lists(a, n) or any(len(x) != 72 for x in qs.values()):
            raise SystemExit(f"{n}, {a}: wrong list count")
        total += sum(map(len, qs.values()))
        queries.setdefault(a, {})[n] = {k: prompts.list_id(v) for k, v in qs.items()}
        tokens.setdefault(a, {})[n] = {k: prompts.list_id(v, chat.ids) for k, v in qs.items()}
        flat = [t for items in qs.values() for t in items]
        for j in (0, 1):
            stop(match.fair(flat, lambda t: [v for k, v in t["values"].items() if k != t["target"]][j]))
        if a == "match":
            exclusions[n] = {label: [t["slot"] for t in qs["new-own"] if not eligible(t["values"], t["task"], two)]
                             for label, two in (("three", False), ("two", True))}
            for k in SINGLES:
                about, rows = previous[n, k]
                if (queries[a][n][k] != about["questions"][k] or tokens[a][n][k] != about["tokens"][k]
                        or [r["id"] for r in rows] != [q["id"] for q in qs[k]]):
                    raise SystemExit(f"{n}, {k}: not the E26 baseline")
                published[f"{n}/{k}"] = about["sha256"][k]
    if total != 74736 or [sum(len(x[k]) for x in exclusions.values()) for k in ("three", "two")] != [51, 16]:
        raise SystemExit("unexpected total or initial ties")
    plan = analyse.plans(tok, data, tasks.names(), TRAINED, [tasks.STEP])
    return {"card": "E28", "size": SIZE, "lines": list(tasks.LINES), "arms": TRAINED, "checkpoints": [tasks.STEP],
            "keep": "", "settings": before["settings"], "starter": {STARTER: now[STARTER]},
            "programs": {k: now[k] for k in PROGRAMS}, "level": LEVEL, "critical value": POINT,
            "data": files, "plan": plan, "draws": draws, "initial ties": exclusions, "question count": total,
            "adapters": {"match": {n: previous[n, "mark"][0]["adapter"] for n in tasks.names()},
                         "changing": before["adapters"]["mix"]},
            "published": published, "questions": queries, "tokens": tokens}


def the_card(data):
    card = selective.registered("E28")
    if (card["card"], card["size"], card["arms"], card["level"], card["critical value"]) != (
            "E28", SIZE, TRAINED, LEVEL, POINT):
        raise SystemExit("not the E28 registration")
    if card["starter"] | card["programs"] | card["settings"]["code"] != code():
        raise SystemExit("not the registered programs")
    check_engine_settings(card)
    stop(uses.lines_ok(data, card["data"]))
    return card


def adapter(card, out, arm, n):
    if arm in ("base", "text"):
        return None
    if arm in card["adapters"]:
        return card["adapters"][arm][n]
    path = out / "runs" / SIZE / tasks.arm(SIZE, arm.removesuffix("-A")) / n / "stat.json"
    return json.loads(path.read_text(encoding="utf-8"))["files"][tasks.ADAPTER]


def record(card, out, arm, n):
    return {"card": "E28", "size": SIZE, "arm": arm, "line": n, "adapter": adapter(card, out, arm, n),
            "questions": card["questions"][arm][n], "tokens": card["tokens"][arm][n], **tasks.asking(card)}


def flaws(out, about, qs):
    ids = {k: [t["id"] for t in questions] for k, questions in qs.items()}
    if any(len(some) != 72 or len(set(some)) != 72 for some in ids.values()):
        raise SystemExit("expected 72 distinct questions")
    folder = tasks.folder_of(out, SIZE, about["arm"], about["line"])
    return orders.whole(folder, "about.json", about, qs, ids)


def check_machine(cells):
    if set(cells) != set(SINGLES) or any(100 * n < 95 * 864 for n in cells.values()):
        raise SystemExit(f"STOP: E26 reproduction below 95%, explain publicly before evaluation: {cells}")


def checked(data, out):
    """No grading. The three machine comparisons use raw string equality."""
    card = the_card(data)
    stop(analyse.problems(data, out / "runs" / SIZE, tasks.names(), [tasks.STEP], TRAINED,
                          card["settings"], card["data"], plans=card["plan"]))
    answers, previous = {}, references()
    same = dict.fromkeys(SINGLES, 0)
    for a, n in sets():
        about, qs = record(card, out, a, n), questions(data / n, a)
        folder = tasks.folder_of(out, SIZE, a, n)
        if {k: prompts.list_id(v) for k, v in qs.items()} != about["questions"]:
            raise SystemExit(f"{a}, {n}: question mismatch")
        stop(flaws(out, about, qs))
        for k in qs:
            rows = shared.read(folder / f"{k}.jsonl")
            if any(not 0 <= r["tokens"] <= tasks.LONGEST for r in rows):
                raise SystemExit(f"{a}, {n}: invalid lengths")
            answers[a, n, k] = {r["id"]: r["text"] for r in rows}
            if a == "match" and k in SINGLES:
                rec, then = previous[n, k]
                if (rec["sha256"][k] != card["published"][f"{n}/{k}"] or rec["adapter"] != about["adapter"]
                        or [r["id"] for r in then] != [r["id"] for r in rows]):
                    raise SystemExit(f"{n}, {k}: E26 record differs")
                same[k] += sum(x["text"] == y["text"] for x, y in zip(then, rows, strict=True))
    check_machine(same)
    return same, answers
