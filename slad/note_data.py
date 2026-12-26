"""E32. Only a two-field note changes, after an unchanged E31 quotation."""
import json

from . import gaps, orders, quotation_data as q, selective, shared, sizes, tasks, uses, world
from .kinds import stop
from .quotation_data import ADAPTER, ARMS, CASES, LINES, MAIN, SIZE, TASKS, jobs, require


VERSIONS = ("Q", "A1", "A2", "P1", "P2")
REPEAT = q.sections("Q")
NOTES = tuple(key for version in VERSIONS[1:] for key in q.sections(version))
LISTS = REPEAT + NOTES
SEED = "slad-audit-E32"
ARCHIVE = "results/E31/raw.tar.xz"
POINT = 3.10580651650
LEVEL = .99
CODE = ("note_data.py", "run_note.py", "count_note.py", "note.py", "page_note.py", "page_descriptions.py", *q.PROGRAMS)
SECOND = ("note.py", "descriptions.py", "compare_descriptions.py")


def suffix(version, case):
    require(version in VERSIONS and case in CASES, "unexpected version or case")
    if version == "Q":
        return ""
    if version.startswith("A"):
        label, user = "Fact about", case in ("U1", "M2")
    else:
        label, user = "Speaker", case in ("U1", "U2")
    y, z = ("me", "Mark") if user else ("Mark", "me")
    fields = [f"{label}: {y}.", f"Other person: {z}."]
    if version.endswith("2"):
        fields.reverse()
    return " " + " ".join(fields)


def questions(folder, arm):
    earlier = q.questions(folder, arm)
    out = {k: earlier[k] for k in REPEAT}
    for key in NOTES:
        version, case = key.split("-")
        source = "Q-" + case
        out[key] = []
        addition = suffix(version, case)
        for t in earlier[source]:
            turns = t["messages"].copy()
            before = turns[-3]
            require(before["role"] == "user" and before["content"].endswith('."'), "wrong source turn")
            turns[-3] = {**before, "content": before["content"] + addition}
            identifier = f"{key}/{t['task']}/{t['slot']}"
            out[key].append({**t, "list": key, "id": identifier, "messages": turns})
    q.ids(out)
    return out


def previous(data):
    """Check all Q lists, their original prompts and the E31 source adapter records."""
    card = q.the_card(data)
    weights, published, _ = q.reference(data)
    require(card["adapters"] == weights and card["published"] == published, "changed E31 sources")
    folders = {(a, n): f"{SIZE}/{a}/{n}" for a, n in jobs()}
    files = ("about.json", *(k+".jsonl" for k in REPEAT))
    saved = gaps.unpacked(ARCHIVE, {folder+"/"+name for folder in folders.values() for name in files})
    checksums, replies = {}, {}
    for (a, n), folder in folders.items():
        meta = json.loads(saved[folder+"/about.json"])
        tests, expected = q.inputs(card, data/n, a, q.LATER)
        require({k:v for k,v in meta.items() if k != "sha256"} == expected,
                f"E31 metadata differs for {a} {n}")
        names = q.ids(tests)
        for k in REPEAT:
            raw = saved[f"{folder}/{k}.jsonl"]
            digest = orders.digest(raw)
            require(meta["sha256"][k] == digest, "E31 checksum changed")
            rows = [json.loads(row) for row in raw.splitlines()]
            require([r["id"] for r in rows] == names[k] and all(type(r["text"]) is str for r in rows),
                    "wrong E31 ids or text")
            checksums[f"{a}/{n}/{k}"] = digest
            replies[a,n,k] = rows
    require(len(checksums) == 204, "missing source lists")
    return card, checksums, replies


def programs():
    return {"code":shared.code_id("torch", *CODE),
            "second":{f:shared.fingerprint(sizes.ROOT/"second"/f) for f in SECOND}}


def check_programs(card):
    require(all(card.get(k) == v for k,v in programs().items()), "E32 program changed")


def constants(old, published):
    return {"card":"E32", "size":SIZE, "level":LEVEL, "critical value":POINT, **programs(),
            "data":old["data"], "lines":LINES, "settings":uses.asking(SIZE),
            "adapters":old["adapters"], "published":published, "equal initials":old["equal initials"],
            "suffixes":{v:{k:suffix(v,k) for k in CASES} for v in VERSIONS},
            "answers":73440, "repeated":14688}


def register(data, token_dir):
    from .register import tokenizer
    old, published, _ = previous(data)
    chat = shared.Chat(tokenizer(token_dir, sizes.the_model(SIZE)), world.SYSTEM)
    prompts, tokens = {}, {}
    count = 0
    for a, n in jobs():
        tests = questions(data/n, a)
        names, tok = q.hashes(tests), q.hashes(tests, chat.ids)
        count += sum(map(len, tests.values()))
        require(all(names[k] == old["questions"][a][n][k] and tok[k] == old["tokens"][a][n][k]
                    for k in REPEAT), f"E31 Q changed for {a} {n}")
        require(set(names) == set(tok) == set(LISTS) and len(set(tok.values())) == 20,
                "missing or duplicated version")
        prompts.setdefault(a,{})[n] = names
        tokens.setdefault(a,{})[n] = tok
    plan = constants(old, published)
    require(len(jobs()) == 51 and count == plan["answers"] and len(published)*72 == plan["repeated"],
            "unexpected number of answers")
    require(all(sum(map(len,plan["equal initials"][a].values())) == 16 for a in MAIN), "wrong exclusions")
    return {**plan, "questions":prompts, "tokens":tokens}


def the_card(data):
    card = selective.registered("E32")
    old, published, _ = previous(data)
    expected = constants(old, published)
    stop([f"unexpected registration: {k}" for k,v in expected.items() if card.get(k) != v])
    for a, n in jobs():
        for key in ("questions", "tokens"):
            group = card[key][a][n]
            require(set(group) == set(LISTS) and all(group[k] == old[key][a][n][k] for k in REPEAT),
                    "changed replay registration")
    return card


def inputs(card, folder, a, keys, encode=None):
    n = folder.name
    tests = questions(folder, a)
    require(q.hashes(tests) == card["questions"][a][n], "questions changed")
    for group in tests.values():
        require([t["slot"] for t in group if not t["eligible"]] == card["equal initials"][a][n],
                "initial exclusions changed")
    subset = {k:tests[k] for k in keys}
    tokens = {k:card["tokens"][a][n][k] for k in keys}
    if encode is not None:
        require(q.hashes(subset,encode) == tokens, "answering tokens changed")
    meta = {"card":"E32","size":SIZE,"arm":a,"line":n,"code":card["code"],
            "adapter":card["adapters"][ADAPTER[a]][n] if ADAPTER[a] else None,
            "questions":q.hashes(subset),"tokens":tokens, **card["settings"]}
    return subset, meta


def preflight(card, data, adapters, encode):
    """No generations until every list, including later notes, and all 39 adapters check out."""
    require(callable(encode), "a real tokenizer is required")
    check_programs(card)
    count = 0
    for name, group in card["adapters"].items():
        for line, expected in group.items():
            path = adapters/name/line/tasks.ADAPTER
            require(path.is_file() and shared.fingerprint(path) == expected, f"wrong weight file {name} {line}")
            count += 1
    require(count == 39, "incomplete adapter check")
    lists = 0
    for a,n in jobs():
        tests, _ = inputs(card,data/n,a,LISTS,encode)
        lists += len(tests)
    require(lists == 1020, "incomplete input check")
    return lists


def read(folder, record, meta, qs):
    info = json.loads((folder/record).read_bytes())
    require(set(info) == set(meta) | {"sha256"} and set(info["sha256"]) == set(qs),
            "unexpected record contents")
    return q.read(folder, record, meta, qs)


def gate(changes):
    require(set(changes) == {a+"/"+n for a,n in jobs()}, "missing replay")
    main = control = 0
    for key, value in changes.items():
        require(type(value) is int and 0 <= value <= 2, f"STOP: replay failed for {key}")
        if key.split("/")[0] in MAIN:
            main += value
        else:
            control += value
    require(main <= 12 and control <= 5, f"STOP: {main} changes on main arms, {control} on controls")
    return {"main":main, "controls":control, "by line":changes}


def machine(card, data, out):
    _, published, old = previous(data)
    require(published == card["published"], "source changed during replay")
    changes = {}
    for a, n in jobs():
        qs, meta = inputs(card,data/n,a,REPEAT)
        fresh = read(out/SIZE/a/n,"replay.json",meta,qs)
        changes[a+"/"+n] = sum(x["text"] != y["text"] for k in REPEAT
                               for x,y in zip(old[a,n,k],fresh[k],strict=True))
    return gate(changes)


def checked(data, out):
    card = the_card(data)
    report = machine(card,data,out)
    expect = {"about.json","replay.json",*(k+".jsonl" for k in LISTS)}
    require({p.relative_to(out/SIZE).as_posix() for p in (out/SIZE).rglob("*") if p.is_file()}
            == {f"{a}/{n}/{name}" for a,n in jobs() for name in expect}, "unexpected or missing files")
    for a, n in jobs():
        tests, meta = inputs(card,data/n,a,NOTES)
        read(out/SIZE/a/n, "about.json", meta, tests)
    return report
