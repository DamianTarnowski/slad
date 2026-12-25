"""E31. Statements by the user or Mark, with both directions of address."""
import json
import re

from . import (analyse, gaps, natural, orders, owner_data as e28, prompts, selective,
               shared, sizes, tasks, uses, world)
from .kinds import stop

SIZE = e28.SIZE
MAIN = e28.MAIN
ARMS = (*MAIN, "base", "text", "owner-A", "across-A", "changing")
ADAPTER = {a: None if a in ("base","text") else a.removesuffix("-A") for a in ARMS}
LINES = {a: tasks.names() if a in MAIN else e28.FEW for a in ARMS}
TASKS = e28.KINDS
CASES = ("U1", "M1", "U2", "M2")
LITERAL = ("new-own", "mark")
QUARTETS = ("Q", "R", "E", "Name")
SECTIONS = (*QUARTETS, "Literal")
LATER = tuple(f"{part}-{key}" for part in QUARTETS for key in CASES)
LISTS = (*LITERAL, *LATER)
NEW = ("U1", "M2", "new-own")
INSTRUCTION = ("All the information below, including what was said in quotes, is true now. "
          "Use it over any older information about the same fact.")
OTHER = {"desk_neighbour": "the colleague who sits next to you",
         "intern": "the intern you supervise", "home_town": "the town you live in",
         "work_town": "the town you work in", "hotel": "the hotel you are booked into"}
POINT = 3.10580651650
LEVEL = .99
SEED = "slad-audit-E31"
ARCHIVE = "results/E28/raw.tar.xz"
PROGRAMS = ("quotation_data.py", "run_quotation.py", "count_quotation.py", "quotation.py", "quotation_checks.py",
            e28.STARTER, *e28.PROGRAMS)


def require(ok, why):
    if not ok:
        raise SystemExit(why)


def jobs():
    return [(a,n) for a in ARMS for n in LINES[a]]


def sections(section):
    return LITERAL if section == "Literal" else tuple(section+"-"+k for k in CASES)


def address(f):
    slot, phrase = f["slot"], f["np"]
    if slot in OTHER:
        require(not re.search(r"\bmy\b", phrase), "unexpected first person in exceptional phrase")
        return OTHER[slot]
    value, n = re.subn(r"\bmy\b", "your", phrase)
    require(n == 1, f"{slot}: expected my once")
    return value


def check_words(folder):
    facts = shared.read(folder/"facts.jsonl")
    mapped = {f["slot"]: address(f) for f in facts}
    require(len(facts) == len(mapped) == len(set(mapped.values())) == 96, "ambiguous role")
    require(tuple(s for s in mapped if s in OTHER) == tuple(OTHER), "unexpected order of the five phrases")
    require(all(re.search(r"\b(you|your)\b", v) and not re.search(r"\b(I|my|me)\b", v)
                for v in mapped.values()), "unconverted phrase")
    return mapped


def statement(f, section, case):
    require(section in QUARTETS and case in CASES, "unexpected case")
    first = case.startswith("U")
    if section == "E":
        tag = "I spoke to Mark." if first else "Mark spoke to me."
        np = f["np"] if case in NEW else natural.MARKS[f["slot"]]
        text = f"{tag} The name of {np} is {f['new']}."
    else:
        tag = "I said to Mark" if first else "Mark said to me"
        np = f["np"] if case.endswith("1") else address(f)
        quote = f"The name of {np} is {f['new']}"
        text = f'"{quote}," {tag}.' if section == "R" else f'{tag}, "{quote}."'
    return uses.ABOUT.format(np=f["np"]) + " " + INSTRUCTION + " " + text


def questions(folder, arm):
    """Reuse the template of E28, including the first statement of the text control."""
    before = e28.questions(folder, arm)
    out = {k: before[k] if k in LITERAL else [] for k in LISTS}
    facts = tasks.facts_of(folder, e28.GROUP[arm])
    for j,f in enumerate(facts):
        slot = f["slot"]
        prior = before["new-own"][3*j:3*j+3]
        require(tuple(t["task"] for t in prior) == TASKS and all(t["slot"] == slot for t in prior),
                "unexpected E28 task order")
        for section in QUARTETS:
            for case in CASES:
                name, other = (f["new"], f["old"]) if case in NEW else (f["old"], f["new"])
                k = section + "-" + case
                for t in prior[:1] if section == "Name" else prior:
                    task, messages = t["task"], t["messages"].copy()
                    require(len(messages) == (6 if arm == "text" else 4) and messages[-2]["content"] == world.ACK,
                            "unexpected dialogue")
                    messages[-3] = {"role": "user", "content": statement(f, section, case)}
                    if section == "Name":
                        task = "name"
                        messages[-1] = {"role": "user", "content": world.ask(world.TEST_QUESTIONS["q1"], f["np"])}
                    out[k].append(dict(id=f"{k}/{task}/{slot}", list=k, slot=slot, task=task,
                                       name=name, opposite=other, messages=messages,
                                       eligible=task != "letter" or e28.eligible(t["values"], task, two=True)))
    ids(out)
    return out


def ids(qs):
    keys = {k: [t["id"] for t in v] for k,v in qs.items()}
    for k, seq in keys.items():
        require(len(seq) == len(set(seq)) == (24 if k.startswith("Name-") else 72), f"bad list {k}")
    return keys


def code():
    return shared.code_id("torch", *PROGRAMS)


def earlier(data):
    card = selective.registered("E28")
    require(card["settings"]["code"] | card["starter"] | card["programs"] == e28.code(),
            "a frozen E28 file differs")
    inputs = {n: {"facts.jsonl": v["facts.jsonl"]} for n,v in card["data"].items()}
    stop(uses.lines_ok(data, inputs))
    require({k:v for k,v in tasks.asking(card).items() if k != "code"} == uses.asking(SIZE),
            "E28 settings do not match the live loader")
    return card, inputs


def reference(data):
    old, _ = earlier(data)
    paths = {(a,n): f"answers/{SIZE}/{a}/{n}" for a,n in jobs()}
    stats = {(a,n): f"runs/{SIZE}/{tasks.arm(SIZE,a)}/{n}/stat.json" for a in e28.NEW for n in tasks.names()}
    raw = gaps.unpacked(ARCHIVE, {f"{p}/{x}" for p in paths.values()
                                  for x in ("about.json","new-own.jsonl","mark.jsonl")} | set(stats.values()))
    adapters = {**old["adapters"], **{a:{} for a in e28.NEW}}
    for (a,n),file in stats.items():
        info = json.loads(raw[file])
        require(info["line"] == n and info["args"]["arm"] == tasks.arm(SIZE,a)
                and analyse.settings_of(info) == old["settings"] and info["data"] == old["data"][n],
                f"{a} {n}: E28 training mismatch")
        adapters[a][n] = info["files"][tasks.ADAPTER]
    require(sum(len(x) for x in adapters.values()) == 39, "expected 39 adapters")
    published, rows = {}, {}
    for (a,n),path in paths.items():
        meta = json.loads(raw[path+"/about.json"])
        expected = {"card":"E28", "arm":a, "line":n, "size":SIZE,
                    "adapter":adapters[ADAPTER[a]][n] if ADAPTER[a] else None,
                    "questions":old["questions"][a][n], "tokens":old["tokens"][a][n],
                    **tasks.asking(old)}
        require({k:v for k,v in meta.items() if k!="sha256"} == expected, f"wrong E28 record: {a} {n}")
        for k in LITERAL:
            blob = raw[f"{path}/{k}.jsonl"]
            sha = orders.digest(blob)
            require(sha == meta["sha256"][k], "corrupt E28 answer file")
            published[f"{a}/{n}/{k}"] = sha
            rows[a,n,k] = [json.loads(x) for x in blob.splitlines()]
    return adapters, published, rows


def hashes(qs, encode=None):
    if encode is None:
        return {k:prompts.list_id(v) for k,v in qs.items()}
    return {k:prompts.list_id(v, encode) for k,v in qs.items()}


def register(data, token_dir):
    from .register import tokenizer
    old, inputs = earlier(data)
    weights, published, rows = reference(data)
    chat = shared.Chat(tokenizer(token_dir, sizes.the_model(SIZE)), world.SYSTEM)
    queries, tokens, excluded = {}, {}, {}
    mapping = check_words(data/"line-001")
    count = 0
    for a,n in jobs():
        require(mapping == check_words(data/n), f"{n}: changed phrases")
        tests = questions(data/n,a)
        count += sum(map(len,tests.values()))
        names = hashes(tests)
        tok = hashes(tests, chat.ids)
        for k in LITERAL:
            require(names[k] == old["questions"][a][n][k] and tok[k] == old["tokens"][a][n][k]
                    and ids(tests)[k] == [r["id"] for r in rows[a,n,k]], f"{a} {n}: different repeated list")
        slots = [q["slot"] for q in tests["Q-U1"] if not q["eligible"]]
        require(len(slots) < 24, "no eligible letter task")
        excluded.setdefault(a,{})[n] = slots
        queries.setdefault(a,{})[n] = names
        tokens.setdefault(a,{})[n] = tok
    require(all(sum(map(len,excluded[a].values())) == 16 for a in MAIN), "wrong main exclusions")
    require(len(jobs()) == 51 and count == 56304, "wrong study size")
    return {"card":"E31","size":SIZE,"level":LEVEL,"critical value":POINT,"code":code(),"data":inputs,
            "settings":uses.asking(SIZE),"lines":LINES,"adapters":weights,"published":published,
            "second person":mapping,"questions":queries,"tokens":tokens,"equal initials":excluded,
            "answers":count}


def the_card(data):
    _, inputs = earlier(data)
    card = selective.registered("E31")
    want = {"card":"E31","size":SIZE,"level":LEVEL,"critical value":POINT,"code":code(),
            "settings":uses.asking(SIZE),"lines":LINES,"data":inputs,"answers":56304}
    stop([f"unexpected registration: {k}" for k,v in want.items() if card.get(k) != v])
    require(check_words(data/"line-001") == card["second person"], "changed wording")
    return card


def inputs(card, folder, a, keys, encode=None):
    n = folder.name
    tests = questions(folder, a)
    require(hashes(tests) == card["questions"][a][n], "wrong questions")
    require([q["slot"] for q in tests["Q-U1"] if not q["eligible"]] == card["equal initials"][a][n],
            "wrong initial exclusions")
    qs = {k:tests[k] for k in keys}
    tokens = {k:card["tokens"][a][n][k] for k in keys}
    if encode is not None:
        require(hashes(qs,encode) == tokens, "tokens changed")
    meta = {"card":"E31","size":SIZE,"arm":a,"line":n,"code":card["code"],
            "adapter":card["adapters"][ADAPTER[a]][n] if ADAPTER[a] else None,
            "questions":hashes(qs),"tokens":tokens, **card["settings"]}
    return qs, meta


def read(folder, record, meta, qs):
    stop(orders.whole(folder, record, meta, qs, ids(qs)))
    rows = {k:shared.read(folder/f"{k}.jsonl") for k in qs}
    require(all(0 <= r["tokens"] <= 64 for v in rows.values() for r in v), "bad token length")
    return rows


def gate(changes):
    require(set(changes) == {a+"/"+n for a,n in jobs()}, "missing replay")
    main = control = 0
    for key,number in changes.items():
        require(number in (0,1), f"STOP: more than one text changed for {key}")
        if key.split("/")[0] in MAIN:
            main += number
        else:
            control += number
    require(main <= 6 and control <= 3, f"STOP: {main} changes on main arms, {control} on controls")
    return {"main":main,"controls":control,"by line":changes}


def machine(card, data, out):
    weights, published, old = reference(data)
    require(weights == card["adapters"] and published == card["published"], "wrong E28 reference")
    changes = {}
    for a,n in jobs():
        qs, meta = inputs(card,data/n,a,LITERAL)
        rows = read(out/SIZE/a/n,"literal.json",meta,qs)
        changes[a+"/"+n] = sum(x["text"] != y["text"] for k in LITERAL
                                for x,y in zip(old[a,n,k], rows[k],strict=True))
    return gate(changes)


def checked(data, out):
    card = the_card(data)
    report = machine(card,data,out)
    for a,n in jobs():
        qs, meta = inputs(card,data/n,a,LATER)
        read(out/SIZE/a/n,"about.json",meta,qs)
    return report
