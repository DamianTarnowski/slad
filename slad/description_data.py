"""E27. Fixed questions, registration and integrity checks. No model is run here."""
from collections import Counter, defaultdict
import json
import re

from . import gaps, match, orders, prompts, selective, sizes, tasks, uses, world
from .kinds import stop
from .shared import Chat, code_id, fingerprint, read

CARD = selective.CARDS / "E27.json"
WORDS = sizes.ROOT / "data" / "other-words.json"
E26 = "results/E26/raw.tar.xz"
SIZES = tuple(tasks.SIZES.values())
KINDS = tasks.P_KINDS
LISTS = ("new-own", "new-other", "new-family", "words-own", "words-other", "words-family",
         "helper", "helper-other")
OWN = ("new-own", "words-own")
GROUP = {"match": "C", "when": "C", "untrained": "C", "text": "C",
         "unseen": "A", "read": "A", "mix": "C", "changing": "D"}
ADAPTER = {"match": "match", "when": "when", "untrained": None, "text": None,
           "unseen": "match", "read": "match", "mix": "mix", "changing": "mix"}
ASKED = {a: LISTS if a in ("match", "when") else LISTS[:6] for a in GROUP}
LINES = {a: tasks.names(tasks.FEW_LINES) if ADAPTER[a] == "mix" else tasks.names() for a in GROUP}
SHIFTS = dict(zip(world.FAMILIES, (
    "123", "123", "231", "312", "231", "123",
    "123", "132", "132", "123", "213", "231",
    "123", "123", "132", "213", "123", "312",
    "123", "123", "321", "132", "132", "132",
), strict=True))
IGNORE = set("my the i to in of is at me who where am its has a s person".split())
PROGRAMS = ("description_data.py", "descriptions.py", "count_descriptions.py", "run_descriptions.py",
            "register.py", "sizes.py", "run_kinds.py", "polite.py", *match.PROGRAMS)


def sets():
    return [(a, n) for a in GROUP for n in LINES[a]]


def vocabulary(phrase):
    return set(re.findall("[a-z]+", phrase.lower())) - IGNORE


def validate_words(facts, words):
    """Check all same-type phrases, including ones that are not partners in this line."""
    if set(words) != {f["slot"] for f in facts} or len(set(words.values())) != 96:
        raise SystemExit("need exactly one distinct description for each of the 96 facts")
    original = defaultdict(set)
    for f in facts:
        original[f["type"]].update(vocabulary(f["np"]))
    for f in facts:
        slot = f["slot"]
        parts = vocabulary(words[slot])
        if not parts:
            raise SystemExit(f"{slot}: empty description")
        for a in parts:
            for b in original[f["type"]]:
                if a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a or a[:5] == b[:5])):
                    raise SystemExit(f"{slot}: description overlaps a phrase of this type ({a}, {b})")


def neighbours(facts, line):
    """One cyclic shift per family and block, in the order of facts.jsonl."""
    block = (int(line[-3:]) - 1) // 4
    families = defaultdict(list)
    for f in facts:
        families[f["family"]].append(f)
    if list(families) != list(SHIFTS) or not 0 <= block < 3:
        raise SystemExit(f"{line}: unexpected families or line")
    out = {}
    for family, four in families.items():
        if len(four) != 4 or {f["group"] for f in four} != set("ABCD"):
            raise SystemExit(f"{line}: incomplete family {family}")
        step = int(SHIFTS[family][block])
        for i, f in enumerate(four):
            out[f["slot"]] = four[(i + step) % 4]
    balance = Counter((f["type"], out[f["slot"]]["group"]) for f in facts if f["group"] == "C")
    if balance != Counter({(t, g): 2 for t in world.TYPES for g in "ABD"}):
        raise SystemExit(f"{line}: family partners are not balanced")
    return out


def eligible(f, task):
    return task != "letter" or match.low(f["old"]) != match.low(f["new"])


def check_design(data, words):
    seen = defaultdict(list)
    exclusions = {}
    for n in tasks.names():
        facts = read(data / n / "facts.jsonl")
        validate_words(facts, words)
        near = neighbours(facts, n)
        partner = tasks.rings(data / n)
        exclusions[n] = []
        for f in facts:
            slot = f["slot"]
            other = partner[slot][0]
            if (other["type"], other["group"]) != (f["type"], f["group"]) or other["family"] == f["family"]:
                raise SystemExit(f"{n}, {slot}: unexpected E26 partner")
            if f["group"] == "C":
                seen[slot].append(near[slot]["slot"])
                if not eligible(f, "letter"):
                    exclusions[n].append(slot)
            if f["new"] == f["old"]:
                raise SystemExit(f"{n}, {slot}: old name equals new name")
    if set(seen) != set(words) or any(len(seq) != 3 or len(set(seq)) != 3 for seq in seen.values()):
        raise SystemExit("the three family partners do not occur exactly once for each fact of C")
    return exclusions


def phrases(fact, other, near, words):
    def helper(f):
        return f"the {world.HELPER[f['type']]} of {f['np']}"

    return dict(zip(LISTS, (fact["np"], other["np"], near["np"],
                            words[fact["slot"]], words[other["slot"]], words[near["slot"]],
                            helper(fact), helper(other)), strict=True))


def questions(folder, arm, words):
    facts = read(folder / "facts.jsonl")
    near, other = neighbours(facts, folder.name), tasks.rings(folder, GROUP[arm])
    system = orders.SYSTEMS[tasks.HOME if ADAPTER[arm] == "mix" else tasks.AWAY]
    out = {k: [] for k in ASKED[arm]}
    for f in facts:
        if f["group"] != GROUP[arm]:
            continue
        slot, np = f["slot"], f["np"]
        descriptions = phrases(f, other[slot][0], near[slot], words)
        first = [{"role": "system", "content": system}]
        if arm in ("text", "read"):
            first += [{"role": "user", "content": match.IS.format(np, f["old"])},
                      {"role": "assistant", "content": world.ACK}]
        for k in out:
            statement = uses.ABOUT.format(np=np) + " " + match.IS.format(descriptions[k], f["new"])
            before = [*first, {"role": "user", "content": statement}, {"role": "assistant", "content": world.ACK}]
            for task in KINDS:
                question = uses.WORDINGS[task][tasks.OLD_WORDINGS[task]].format(np=np)
                out[k].append({"id": f"{k}/{task}/{slot}", "task": task, "slot": slot, "list": k,
                               "name": f["new" if k in OWN else "old"],
                               "misleading": f["old" if k in OWN else "new"],
                               "eligible": eligible(f, task),
                               "messages": [*before, {"role": "user", "content": question}]})
    return out


def code():
    return code_id("torch", *PROGRAMS)


def reference(sizes_to_check):
    """The E26 baselines for the machine test. Read only the published files used here."""
    folders = {(s, a, n): f"answers/{s}/{a}/{n}" for s in sizes_to_check
               for a in ("match", "when") for n in tasks.names()}
    files = gaps.unpacked(E26, {f"{p}/{f}" for p in folders.values()
                                for f in ("about.json", "new-own.jsonl", "new-other.jsonl")})
    out = {}
    for key, path in folders.items():
        about = json.loads(files[f"{path}/about.json"])
        for k in LISTS[:2]:
            raw = files[f"{path}/{k}.jsonl"]
            if orders.digest(raw) != about["sha256"][k]:
                raise SystemExit(f"{path}/{k}: corrupt E26 baseline")
            out[key + (k,)] = (about, [json.loads(x) for x in raw.splitlines()])
    return out


def register(data, token_dir):
    from .register import tokenizer

    words = json.loads(WORDS.read_text(encoding="utf-8"))
    old = {s: match.the_card(s) for s in SIZES}
    files = {n: {"facts.jsonl": old["3B"]["data"][n]["facts.jsonl"]} for n in tasks.names()}
    stop(uses.lines_ok(data, files))
    exclusions = check_design(data, words)
    queries, tokens, adapters, published = {}, {}, {}, {}
    then = reference(SIZES)
    for a, n in sets():
        qs = questions(data / n, a, words)
        if any(len(x) != 72 for x in qs.values()):
            raise SystemExit(f"{a}, {n}: expected 72 questions per list")
        stop(match.fair([t for some in qs.values() for t in some], lambda t: t["misleading"]))
        queries.setdefault(a, {})[n] = {k: prompts.list_id(v) for k, v in qs.items()}
    for s in SIZES:
        chat = Chat(tokenizer(token_dir, sizes.the_model(s)), world.SYSTEM)
        tokens[s], published[s] = {}, {}
        adapters[s] = {"match": {}, **{a: old[s]["adapters"][a] for a in ("when", "mix")}}
        for a, n in sets():
            qs = questions(data / n, a, words)
            tok = {k: prompts.list_id(v, chat.ids) for k, v in qs.items()}
            tokens[s].setdefault(a, {})[n] = tok
            if a not in ("match", "when"):
                continue
            for k in LISTS[:2]:
                about, rows = then[s, a, n, k]
                if (queries[a][n][k] != old[s]["questions"][a][n][k] or tok[k] != old[s]["tokens"][a][n][k]
                        or about["questions"][k] != queries[a][n][k] or about["tokens"][k] != tok[k]
                        or [t["id"] for t in qs[k]] != [r["id"] for r in rows]):
                    raise SystemExit(f"{s}, {a}, {n}, {k}: questions changed since E26")
                if not about["adapter"] or adapters[s][a].setdefault(n, about["adapter"]) != about["adapter"]:
                    raise SystemExit(f"{s}, {a}, {n}: inconsistent adapter")
                published[s][f"{a}/{n}/{k}"] = about["sha256"][k]
    return {"card": "E27", "code": code(), "level": match.LEVEL,
            "settings": {s: uses.asking(s) for s in SIZES}, "data": files,
            "descriptions": fingerprint(WORDS), "shifts": SHIFTS, "equal initials C": exclusions,
            "adapters": adapters, "questions": queries, "tokens": tokens, "published": published}


def the_card(data):
    card = json.loads(CARD.read_text(encoding="utf-8"))
    expected = {"card": "E27", "code": code(), "level": match.LEVEL, "descriptions": fingerprint(WORDS),
                "shifts": SHIFTS, "settings": {s: uses.asking(s) for s in SIZES}}
    stop([f"unregistered {k}" for k, v in expected.items() if card.get(k) != v] + uses.lines_ok(data, card["data"]))
    return card


def made(card, size, arm, line):
    a = ADAPTER[arm]
    return {"card": "E27", "size": size, "arm": arm, "line": line, "code": card["code"],
            "adapter": card["adapters"][size][a][line] if a else None,
            "questions": card["questions"][arm][line], "tokens": card["tokens"][size][arm][line],
            **card["settings"][size]}


def flaws(folder, about, qs):
    ids = {k: [t["id"] for t in v] for k, v in qs.items()}
    if any(len(v) != 72 or len(set(v)) != 72 for v in ids.values()):
        raise SystemExit("a list must contain 72 distinct questions")
    return orders.whole(folder, "about.json", about, qs, ids)


def checked(data, out, sizes_to_check):
    """Validate all records before sampling. The registered E26 comparisons gate both sizes."""
    card = the_card(data)
    words = json.loads(WORDS.read_text(encoding="utf-8"))
    if check_design(data, words) != card["equal initials C"]:
        raise SystemExit("unexpected first letter exclusions")
    then = reference(sizes_to_check)
    cells, answers = {}, {}
    for s in sizes_to_check:
        for a, n in sets():
            qs = questions(data / n, a, words)
            folder, about = out / s / a / n, made(card, s, a, n)
            if {k: prompts.list_id(v) for k, v in qs.items()} != about["questions"]:
                raise SystemExit(f"{s}, {a}, {n}: not the registered questions")
            stop(flaws(folder, about, qs))
            for k, tests in qs.items():
                rows = read(folder / f"{k}.jsonl")
                if any(not 0 <= r["tokens"] <= tasks.LONGEST for r in rows):
                    raise SystemExit(f"{s}, {a}, {n}, {k}: invalid length")
                answers[s, a, n, k] = {r["id"]: r["text"] for r in rows}
                if (s, a, n, k) in then:
                    old, original = then[s, a, n, k]
                    if (old["sha256"][k] != card["published"][s][f"{a}/{n}/{k}"]
                            or old["adapter"] != about["adapter"] or old["questions"][k] != about["questions"][k]
                            or old["tokens"][k] != about["tokens"][k]
                            or [r["id"] for r in original] != [t["id"] for t in tests]):
                        raise SystemExit(f"{s}, {a}, {n}, {k}: E26 reference changed")
                    count = sum(x["text"] == y["text"] for x, y in zip(original, rows, strict=True))
                    cell = cells.setdefault(f"{s} {a}", {"first": 0, "total": 0})
                    cell["total"] += count
                    if n == "line-001":
                        cell["first"] += count
    check_machine(cells)
    return cells, answers


def check_machine(cells):
    stop([f"STOP, E26 machine check failed for {key}: {v}. Explain before evaluation"
          for key, v in cells.items() if v["first"] < 137 or 100 * v["total"] < 95 * 1728])
