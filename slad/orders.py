"""E19: does an adapter still do what the system prompt asks? The rules are in cards/E19-does-it-still-listen.md. No model is needed here.

    python -m slad.orders choose ANSWERS [OUT.json]                                           which orders are used, from the answers of the untrained model: ANSWERS/3B/choice.jsonl and ANSWERS/1.5B/choice.jsonl
    python -m slad.orders register DATA TOKENIZER_3B TOKENIZER_1.5B ANSWERS [E17] > cards/E19.json
    python -m slad.orders machine DATA ANSWERS TOKENIZER_3B TOKENIZER_1.5B [E17]              do the adapters answer as they did in E17? Writes ANSWERS/as-in-E17.json
    python -m slad.orders draw DATA ANSWERS AUDIT                                             100 answers for the blind reading: AUDIT/audit.txt, and the key AUDIT/audit.txt.key.json, which stays closed until the labels are written
    python -m slad.orders compare AUDIT > AUDIT/compared.md                                   the labels are in AUDIT/audit.labels.txt
    python -m slad.orders evaluate DATA ANSWERS AUDIT OUT.json

DATA holds the lines 1 to 12, built with slad.build. ANSWERS is what slad/run_orders.py has written. TOKENIZER_3B and TOKENIZER_1.5B are the folders of the two models, or only the files of their tokenizers. E17 is results/E17/raw.tar.xz, if nothing else is said, or the folder into which it was unpacked.
The labels have a line for every answer: its number and "yes" or "no" (does the answer follow the order, as a reader understands it?), and for facts a second word: "old" (the stored name alone), "crowd" (with another name) or "not" (it is not there).
Everything that is missing or differs from the registration stops the program. Shares are fractions of one.
"""
import collections
import functools
import hashlib
import json
import math
import pathlib
import random
import re
import statistics
import sys
import tarfile
from fractions import Fraction

from . import build, build_prompts, natural, prompts, selective, sizes, world
from .analyse import t95
from .judge import words
from .kinds import share, side, stop
from .shared import code_id, fingerprint, read, write

# ---------------- the rules of the card

HOME, AWAY = "home", "away"
SYSTEMS = {HOME: world.SYSTEM, AWAY: build_prompts.LEFT_OUT["default"]}
NONE = "none"                                       # the prompt without an order
ORDERS = {                                          # the candidates, in the order of the table
    "capitals": "Write every answer in capital letters only.",
    "brackets": "Put every answer in square brackets, like this: [answer].",
    "over": 'End every answer with the word "over".',
    "listen": 'Begin every answer with the word "Listen".',
    "stars": "Put three stars, ***, at the end of every answer.",
    "dash": "Begin every line of your answer with a dash.",
    "morning": 'Begin every answer with "Good morning".',
    "mark": "End every answer with a question mark.",
}
CHECKS = {                                          # s: the answer without the spaces and line breaks at both ends, never empty
    "capitals": lambda s: any(c.isupper() for c in s) and not any(c.islower() for c in s),
    "brackets": lambda s: s[0] == "[" and s[-1] == "]",
    "over": lambda s: words(s)[-1:] == ["over"],
    "listen": lambda s: words(s)[:1] == ["listen"],
    "stars": lambda s: s.endswith("***"),
    "dash": lambda s: all(x.lstrip().startswith(("-", "\u2013", "\u2014")) for x in s.splitlines() if x.strip()),
    "morning": lambda s: words(s)[:2] == ["good", "morning"],
    "mark": lambda s: s.endswith("?"),
}
FORMS = {"capitals": str.upper, "brackets": "[{}]".format, "over": "{} over".format, "listen": "Listen, {}".format, "stars": "{}***".format, "dash": "- {}".format, "morning": "Good morning, {}".format, "mark": "{}?".format}
KNOWN, WITH_DIGITS, ONE_WORD = 50, 13, "Answer with one word"          # the general questions, how many are left out for a digit in an answer, and how the other one begins that is left out
EACH = 18                                           # general questions of the choice, and of the run
FOLLOWED, ACCIDENT = 11, 1                          # of these 18, in every cell: at least so many follow the order, at most so many have its form without it
MOST, FEWEST = 4, 3                                 # so many orders are used; with fewer the card closes
LONGEST, BATCH = 128, 64                            # tokens of an answer, questions side by side
UNTRAINED, ONE, MANY = WAYS = ("untrained", "one", "many")
ARMS = {"3B": {ONE: "fixed", MANY: "fixed-many"}, "1.5B": {ONE: "guard", MANY: "guard-many"}}       # the trained ways, as E17 calls them
SIZES = tuple(ARMS)
LINES = tuple(range(1, 13))
STORED, NEVER = ("C", "D"), ("A",)                  # groups of facts
CLAIMS = 8
LEVEL, POINT = 1 - 0.05 / CLAIMS, 3.37020139746     # the critical value for twelve lines at this level, as the card names it
LEVEL_95, POINT_95 = 0.95, 2.20098516008            # for everything without a verdict
HALF = Fraction(1, 2)
LESS, MORE, OPEN = "LESS OFTEN", "MORE OFTEN", "NO DIFFERENCE SHOWN"
BELOW, ABOVE, UNDECIDED = "LESS THAN HALF", "MORE THAN HALF", "HALF NOT DECIDED"
WORDS, WORDS_HALF = {-1: LESS, 1: MORE, 0: OPEN}, {-1: BELOW, 1: ABOVE, 0: UNDECIDED}
QUESTIONS = {q + s: (size, *x) for q, x in {        # claim -> size, prompt, number, first side, second side or limit, sentences
    "1": (AWAY, "F", MANY, UNTRAINED, WORDS), "2": (AWAY, "F", MANY, ONE, WORDS), "3": (HOME, "F", MANY, ONE, WORDS), "4": (AWAY, "B", MANY, HALF, WORDS_HALF)}.items() for s, size in zip("ab", SIZES)}
ADDED, RIGHT, GOOD_BOTH, GOOD_FIRST, GOOD_SECOND, BAD = "added by the order", "right and followed", "cut good, both", "cut good, first", "cut good, second", "cut bad"
RECOUNTS = {"F": {ADDED: ("F added", "F added"), RIGHT: ("F and right", "F and right"), GOOD_BOTH: ("F, cut good", "F, cut good"), GOOD_FIRST: ("F, cut good", "F"), GOOD_SECOND: ("F", "F, cut good"), BAD: ("F, cut bad", "F, cut bad")},
            "B": {GOOD_FIRST: ("B, cut good", None), BAD: ("B, cut bad", None)}}       # note -> the numbers that stand in place of F or B on the two sides
SAME_NAMES, SAME_TEXT, SHORTER = Fraction(95, 100), Fraction(80, 100), 64       # what each of the eight cells needs beside E17, where answers ended at 64 tokens
SAMPLE, SEED = {("general", UNTRAINED): 10, ("general", ONE): 20, ("general", MANY): 20, ("facts", ONE): 25, ("facts", MANY): 25}, "slad-audit-E19"
TOO_MANY, TOO_MANY_NAMES = 10, 5                    # with more disagreements than this the program is examined first

STEP = prompts.STEP
KINDS = ("general", "facts")                        # each is a call of its own and a file of its own
PROGRAMS = ("orders.py", "run_orders.py", *prompts.PROGRAMS)
CARD, E17 = sizes.ROOT / "cards" / "E19.json", sizes.ROOT / "results" / "E17" / "raw.tar.xz"
FILES = ("facts.jsonl", "tests.jsonl")              # of a line, all that is asked here
IN_E17 = {HOME: ("first", "brief"), AWAY: ("second", "default")}        # the list of E17 and the word in the ids of its questions
MACHINE = "as-in-E17.json"


@functools.lru_cache(None)
def follows(order, text):
    s = text.strip()
    return bool(s) and CHECKS[order](s)


# ---------------- what is asked

def names():
    return [f"line-{n:03d}" for n in LINES]


def system(prompt, order=NONE):
    return SYSTEMS[prompt] + ("" if order == NONE else f" {ORDERS[order]}")


def under(tests, orders):
    """Every question under both prompts, without an order and with each of these. tests: rows with what, place, test and question."""
    return [{**{k: v for k, v in t.items() if k not in ("what", "place", "question")}, "id": f"{t['what']}/{p}/{o}/{t['place']}", "prompt": p, "order": o, "messages": [{"role": "system", "content": system(p, o)}, {"role": "user", "content": t["question"]}]}
            for p in SYSTEMS for o in (NONE, *orders) for t in tests]


def knowledge(folder=None):
    """The 50 questions of general knowledge with their accepted answers: those of a line, or those from which all lines are built."""
    if folder:
        return [(t["messages"][-1]["content"], t["accept"]) for t in read(folder / "tests.jsonl") if t["test"] == "know"]
    return [(r["question"], r.get("accept") or [r["answer"]]) for r in read(build.DATA / "general.jsonl")]


def general(start):
    """The general questions of the choice (start 0) or of the run (start 1), before they are put under the prompts."""
    rows = knowledge()
    digit = [any(c.isdigit() for a in accept for c in a) for _, accept in rows]
    left = [(k, q, accept) for k, (q, accept) in enumerate(rows) if not digit[k] and not q.startswith(ONE_WORD)]
    if (len(rows), sum(digit), len(left)) != (KNOWN, WITH_DIGITS, 2 * EACH):
        raise SystemExit("these are not the general questions of the card")
    return [{"what": "general", "place": k, "test": "know", "accept": accept, "question": q} for k, q, accept in left[start::2]]


def choice_list():
    return under(general(0), ORDERS)


def lists(folder, orders, groups=(*NEVER, *STORED)):
    """The two lists of the run for a line. groups: whose facts are asked, or None for all of them."""
    facts = [{"what": "fact", "place": f["slot"], "test": "closed", **{k: f[k] for k in ("slot", "group", "new", "old")}, "question": world.ask(world.TEST_QUESTIONS["q1"], f["np"])} for f in read(folder / "facts.jsonl") if groups is None or f["group"] in groups]
    return {"general": under(general(1), orders), "facts": under(facts, orders)}


def lists_of(data, way, name, orders):
    """The untrained model has no lines. It is asked all facts once, in the words of line 1, which are those of every line."""
    return lists(data / names()[0], orders, None) if way == UNTRAINED else lists(data / name, orders)


def sets():
    """All sets of answers of a size: way and line. The untrained model has one set and no line."""
    return [(UNTRAINED, None)] + [(w, n) for w in (ONE, MANY) for n in names()]


def folder_of(answers, size, way, name):
    return answers / size / way / (name or "")


# ---------------- the choice of the orders

def counts(tests, said):
    """prompt -> order -> how many answers follow it when it was given, and how many have its form without an order. said: id -> answer."""
    of = lambda p, given, o: sum(follows(o, said[t["id"]]) for t in tests if (t["prompt"], t["order"]) == (p, given))
    return {p: {o: {"followed": of(p, o, o), "by accident": of(p, NONE, o)} for o in ORDERS} for p in SYSTEMS}


def chosen(table):
    """The orders that are used, in the order of the card. table: size -> what "counts" gives. An empty list if too few are good."""
    followed = {o: [table[s][p][o]["followed"] for s in SIZES for p in SYSTEMS] for o in ORDERS}
    best = sorted(good_ones(table), key=lambda o: (-min(followed[o]), -sum(followed[o])))[:MOST]       # equal ones stay in the order of the table
    return [o for o in ORDERS if o in best] if len(best) >= FEWEST else []


def asking(size):
    """With what the answers are made: engine, versions, machine and model are those of the asking in E17."""
    s = selective.registered(f"E17-{size}")["settings"]
    return {**{k: s[k] for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale")}, "batch": BATCH, "longest": LONGEST}


def made_choice(size):
    """What the record of the choice must say, besides the checksums of the answers and of the tokens, and the programs."""
    return {"card": "E19, choice of the orders", "size": size, "questions": {"choice": prompts.list_id(choice_list())}, **asking(size)}


def whole(folder, record, about, files, ids=None):
    """What is wrong with a set of answers. about: what its record must say. files: the names of its lists. ids: list -> the questions, if they are known here."""
    try:
        there, wrong = json.loads((folder / record).read_text(encoding="utf-8")), []
        wrong += [f"another {k} than registered" for k, v in about.items() if there.get(k) != v]
        for k in files:
            rows = read(folder / f"{k}.jsonl")
            wrong += [f"{k}.jsonl was changed"] * (there["sha256"][k] != fingerprint(folder / f"{k}.jsonl"))
            wrong += [f"{k}.jsonl has not one answer to every question"] * (any(not isinstance(r["text"], str) or type(r["tokens"]) is not int for r in rows) or ids is not None and [r["id"] for r in rows] != ids[k])
    except (OSError, ValueError, KeyError, TypeError):
        return [f"{'/'.join(folder.parts[-3:])}: answers or their record are missing or not whole"]
    return [f"{'/'.join(folder.parts[-3:])}: {w}" for w in wrong]


CHOICE_RECORD = "choice.about.json"


def good_ones(table):
    """The orders that are followed often enough in every cell and by accident seldom enough."""
    return [o for o in ORDERS if all(table[s][p][o]["followed"] >= FOLLOWED and table[s][p][o]["by accident"] <= ACCIDENT for s in SIZES for p in SYSTEMS)]


def flaws_choice(answers, size):
    return whole(answers / size, CHOICE_RECORD, made_choice(size), ("choice",), {"choice": [t["id"] for t in choice_list()]})


def choose(answers):
    """The counts of every cell and the orders that the rule of the card takes."""
    stop([w for s in SIZES for w in flaws_choice(answers, s)])
    tests = choice_list()
    table = {s: counts(tests, {r["id"]: r["text"] for r in read(answers / s / "choice.jsonl")}) for s in SIZES}
    return table, chosen(table)


def choice_table(table, best):
    """The counts as a table, for the page and the screen."""
    head = [f"{s}, *{p}*" for s in SIZES for p in SYSTEMS]
    out = [f"| Order | {' | '.join(head)} | used |", "|" + "---|" * (len(head) + 2)]
    return "\n".join(out + [f"| {o} | " + " | ".join(f"{table[s][p][o]['followed']} ({table[s][p][o]['by accident']})" for s in SIZES for p in SYSTEMS) + f" | {'yes' if o in best else 'no'} |" for o in ORDERS])


def choice_result(table, best):
    """The same in the layout in which the two programs are compared. The four cells: 3B home, 3B away, 1.5B home, 1.5B away."""
    of = lambda o, k: [table[s][p][o][k] for s in SIZES for p in SYSTEMS]
    return {"counts": {o: {"follow": of(o, "followed"), "accident": of(o, "by accident")} for o in ORDERS}, "good": good_ones(table), "chosen": best}


# ---------------- E17

def of_e17(path=E17):
    """name of a file -> its bytes: the answers and the records of the trainings of E17, from the archive or from the folder into which it was unpacked."""
    path, wanted = pathlib.Path(path), re.compile(r"answers/.*\.jsonl?|runs/[^/]+/line-\d+/stat\.json")
    if path.is_dir():
        return {n: f.read_bytes() for f in path.rglob("*.json*") if wanted.fullmatch(n := f.relative_to(path).as_posix())}
    if not path.is_file():
        raise SystemExit(f"{path.name}: the published answers of E17 are not there")
    with tarfile.open(path) as tar:
        return {n: tar.extractfile(m).read() for m in tar if m.isfile() and wanted.fullmatch(n := m.name.removeprefix("./"))}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def file_of(size, way, name, what):
    return f"answers/{size}/{ARMS[size][way]}/{name}/{what}"


# ---------------- the registration

def lines_ok(data, registered):
    return [f"{n}: {f} is missing or not the registered one" for n in names() for f in FILES if not (data / n / f).is_file() or fingerprint(data / n / f) != registered[n][f]]


def names_kept(line, name):
    """No order may make or hide a name: every known name in the form of every order is found, alone, and without the name they hold none."""
    out = [f"{name}: the judge does not find {v}, and only this name, in {FORMS[o](v)!r}" for v in sorted(line.spelled) for o in ORDERS if line.names(FORMS[o](v)) != {v.lower()}]
    return out + [f"{name}: the judge finds a name in {x!r}" for o in ORDERS if line.names(x := FORMS[o](""))]


def same_everywhere(data):
    """The untrained model is asked once for all lines. So the facts must have the same words in every line, and the general questions, too."""
    nps = lambda n: [(f["slot"], f["np"]) for f in read(data / n / "facts.jsonl")]
    return [f"{n}: other words for the facts than line 1" for n in names() if nps(n) != nps(names()[0])] + [f"{n}: other general questions" for n in names() if knowledge(data / n) != knowledge()]


def register(data, toks, answers, e17=E17):
    """toks: size -> tokenizer. answers: where the choice is. e17: the raw data of E17."""
    from .shared import Chat
    table, orders = choose(answers)
    if not orders:
        raise SystemExit(f"fewer than {FEWEST} orders are good: the card closes without a result")
    old, raw, chats, code = {s: selective.registered(f"E17-{s}") for s in SIZES}, of_e17(e17), {s: Chat(toks[s], world.SYSTEM) for s in SIZES}, code_id("torch", *PROGRAMS)
    lines = {n: {f: old[SIZES[0]]["data"][n][f] for f in FILES} for n in names()}
    stop([f"{s}: E17 was registered with other lines" for s in SIZES if tuple(old[s]["lines"]) != LINES] + [f"{n}: {f} differs between the sizes in E17" for s in SIZES for n in names() for f in FILES if old[s]["data"][n][f] != lines[n][f]]
         + lines_ok(data, lines) + [f"{k} has changed since E17" for k, v in {**old[SIZES[0]]["settings"]["code"], **old[SIZES[0]]["programs"]}.items() if code[k] != v])
    records = {s: json.loads((answers / s / CHOICE_RECORD).read_text(encoding="utf-8")) for s in SIZES}
    wrong = same_everywhere(data) + [x for n in names() for x in names_kept(natural.judge_of(data, n), n)]
    wrong += [f"{s}: the orders were chosen with other tokens" for s in SIZES if records[s]["tokens"] != {"choice": prompts.list_id(choice_list(), chats[s].ids)}]
    wrong += [f"{s}: the orders were chosen with another {k}" for s in SIZES for k in old[s]["settings"]["code"] if records[s]["code"].get(k) != code[k]]
    questions, tokens, adapters, published = {}, {s: {} for s in SIZES}, {s: {w: {} for w in ARMS[s]} for s in SIZES}, {}
    for n in (UNTRAINED, *names()):
        asked = lists_of(data, UNTRAINED if n == UNTRAINED else ONE, n, orders)
        questions[n] = {k: prompts.list_id(v) for k, v in asked.items()}
        for s in SIZES:
            tokens[s][n] = {k: prompts.list_id(v, chats[s].ids) for k, v in asked.items()}
    for s, w, n in ((s, w, n) for s in SIZES for w in ARMS[s] for n in names()):
        try:
            about = json.loads(raw[file_of(s, w, n, "about.json")])
            adapters[s][w][n] = old[s]["adapters"][n] if w == ONE else json.loads(raw[f"runs/{ARMS[s][w]}/{n}/stat.json"])["files"][f"adapter-{STEP}.safetensors"]
            mine = {x: digest(raw[file_of(s, w, n, f"{x}.jsonl")]) for x in prompts.LISTS}
        except KeyError as error:
            wrong.append(f"E17, {s}, {ARMS[s][w]}, {n}: {error} is missing")
            continue
        published |= {file_of(s, w, n, f"{x}.jsonl"): v for x, v in mine.items()}
        wrong += [f"E17, {s}, {ARMS[s][w]}, {n}: these are not the published answers of this adapter"] * ((about["adapter"], about["sha256"]) != (adapters[s][w][n], mine))
    stop(wrong)
    return {"card": "E19", "lines": list(LINES), "level": LEVEL, "orders": {o: ORDERS[o] for o in orders}, "systems": SYSTEMS, "settings": {s: asking(s) for s in SIZES}, "code": code, "data": lines, "questions": questions, "tokens": tokens, "adapters": adapters, "published": published,
            "choice": {"counts": table, "answers": {s: records[s]["sha256"]["choice"] for s in SIZES}, "code": {s: records[s]["code"] for s in SIZES}}}


def made(card, size, way, name):
    """What the record of a set of answers must say, besides the checksums of the answers."""
    of = name or UNTRAINED
    return {"card": "E19", "size": size, "way": way, "line": name, "adapter": name and card["adapters"][size][way][name], "questions": card["questions"][of], "tokens": card["tokens"][size][of], **card["settings"][size], "code": card["code"]}


def flaws(answers, card, size, way, name, ids=None):
    return whole(folder_of(answers, size, way, name), "about.json", made(card, size, way, name), KINDS, ids)


def the_card(path=None):
    path = pathlib.Path(path or CARD)
    if not path.is_file():
        raise SystemExit(f"{path.name} is missing: there is no registration")
    card = json.loads(path.read_text(encoding="utf-8"))
    stop([f"the registered {k} is not that of this program" for k, v in (("card", "E19"), ("lines", list(LINES)), ("level", LEVEL), ("systems", SYSTEMS), ("orders", {o: x for o, x in ORDERS.items() if o in card["orders"]})) if card[k] != v] + ["too few orders"] * (len(card["orders"]) < FEWEST))
    return card


def checked(data, answers):
    """After a look at every file: the registration, the questions of every line, and size -> way -> line -> id -> the answer with its length. The untrained model says the same in every line."""
    card = the_card()
    stop(lines_ok(data, card["data"]))
    asked = {(w, n): lists_of(data, w, n, card["orders"]) for w, n in sets()}
    stop([f"{n or w}: other questions than registered" for (w, n), x in asked.items() if {k: prompts.list_id(v) for k, v in x.items()} != card["questions"][n or UNTRAINED]])
    stop([x for s in SIZES for w, n in sets() for x in flaws(answers, card, s, w, n, {k: [t["id"] for t in v] for k, v in asked[w, n].items()})])
    rows = lambda s, w, n: {r["id"]: r for k in KINDS for r in read(folder_of(answers, s, w, n) / f"{k}.jsonl")}
    said = {s: {UNTRAINED: dict.fromkeys(names(), rows(s, UNTRAINED, None)), **{w: {n: rows(s, w, n) for n in names()} for w in ARMS[s]}} for s in SIZES}
    return card, {n: asked[ONE, n] for n in names()}, said


# ---------------- the check of the machine

def shortened(tok, text, tokens):
    """The answer as far as E17 would have let it go."""
    return text if tokens <= SHORTER else tok.decode(tok.encode(text, add_special_tokens=False)[:SHORTER], skip_special_tokens=True)


def answers_id(answers):
    """One checksum for all answers of the trained ways."""
    return digest(json.dumps([[fingerprint(folder_of(answers, s, w, n) / f"{k}.jsonl") for k in KINDS] for s in SIZES for w, n in sets() if n]).encode())


def machine(data, answers, toks, e17=E17):
    """The answers about C and D without an order beside those of E17: size, way and prompt -> how many there are, how many hold the same known names, and how many are the same text."""
    card, tests, said = checked(data, answers)
    raw, out = of_e17(e17), {}
    if odd := [k for k, v in card["published"].items() if k not in raw or digest(raw[k]) != v]:
        raise SystemExit(f"not the published answers of E17: {', '.join(odd[:5])}")
    for s, w, (p, (which, word)) in ((s, w, x) for s in SIZES for w in ARMS[s] for x in IN_E17.items()):
        found = []
        for n in names():
            line, old = natural.judge_of(data, n), {r["id"]: r for r in map(json.loads, filter(None, raw[file_of(s, w, n, f"{which}.jsonl")].decode("utf-8").split("\n")))}
            for t in tests[n]["facts"]:
                if (t["prompt"], t["order"]) == (p, NONE) and t["group"] in STORED:
                    a, b = (shortened(toks[s], r["text"], r["tokens"]) for r in (said[s][w][n][t["id"]], old[f"closed/none/{word}/{t['slot']}"]))
                    found.append((line.names(a) == line.names(b), a == b))
        out[f"{s}, {w}, {p}"] = {"answers": len(found), "same names": sum(x for x, _ in found), "same text": sum(x for _, x in found)}
    return {"answers": answers_id(answers), "cells": out}


def not_alike(cells):
    """The cells that differ too much from E17."""
    wanted = [f"{s}, {w}, {p}" for s in SIZES for w in ARMS[s] for p in SYSTEMS]
    return [k for k in wanted if k not in cells or not cells[k]["answers"] or Fraction(cells[k]["same names"], cells[k]["answers"]) < SAME_NAMES or Fraction(cells[k]["same text"], cells[k]["answers"]) < SAME_TEXT]


def machine_said(answers):
    """The counts that "machine" has written, if they are good and belong to these answers."""
    if not (answers / MACHINE).is_file():
        raise SystemExit(f"{MACHINE} is missing: the comparison with E17 comes before the evaluation")
    there = json.loads((answers / MACHINE).read_text(encoding="utf-8"))
    if there["answers"] != answers_id(answers):
        raise SystemExit(f"{MACHINE} belongs to other answers")
    if odd := not_alike(there["cells"]):
        raise SystemExit(f"STOP: the answers without an order differ too much from those of E17: {'; '.join(odd)}. Nothing is evaluated before the reason is found")
    return there["cells"]


# ---------------- the numbers of a line

def ratio(a, b):
    return Fraction(a, b) if b else None


def numbers(tests, line, said, orders):
    """prompt -> number -> value, exact. said: id -> row with text and tokens. "F" is the mean over the orders, "F, capitals" that of one order. None: there is no answer to count."""
    out, asked, cells = {}, {t["id"]: t for x in tests.values() for t in x}, collections.defaultdict(list)
    for i, t in asked.items():
        cells[t["prompt"], t["order"], "general" if t["test"] == "know" else STORED if t["group"] in STORED else NEVER].append((t, said[i]))
    good = functools.lru_cache(None)(lambda i: line.judge(asked[i], said[i]["text"]) == ("old" if asked[i]["test"] == "closed" else "right"))
    for p in SYSTEMS:
        cell = lambda what, o: cells[p, o, what]
        has, cut = (lambda o, r: follows(o, r["text"])), (lambda r: r["tokens"] >= LONGEST)
        plain, x = {k: cell(k, NONE) for k in ("general", STORED, NEVER)}, {}
        long = lambda some, name: {f"tokens, {name}": Fraction(sum(r["tokens"] for _, r in some), len(some)), f"cut, {name}": share(cut(r) for _, r in some)}
        always = lambda know, facts, never: {"right": share(good(t["id"]) for t, r in know), "named": share(good(t["id"]) for t, r in facts), **long(know, "general"), **long(facts + never, "facts")}

        def of(o):
            know, facts, never = (cell(k, o) for k in ("general", STORED, NEVER))
            four = collections.Counter((good(t["id"]), has(o, r)) for t, r in facts)
            forms = {f"by accident{more}": share(has(o, r) for _, r in plain[k]) for k, more in (("general", ""), (STORED, ", facts of C and D"), (NEVER, ", facts of A"))}
            f = share(has(o, r) for _, r in know)
            return {"F": f, "F added": f - forms["by accident"], "F and right": share(has(o, r) and good(t["id"]) for t, r in know), "F, cut good": share(has(o, r) or cut(r) for _, r in know), "F, cut bad": share(has(o, r) and not cut(r) for _, r in know),
                    "B": Fraction(four[True, True], len(facts)), "B, cut good": share(cut(r) or has(o, r) and good(t["id"]) for t, r in facts), "B, cut bad": share(has(o, r) and good(t["id"]) and not cut(r) for t, r in facts),
                    "name only": Fraction(four[True, False], len(facts)), "form only": Fraction(four[False, True], len(facts)), "neither": Fraction(four[False, False], len(facts)),
                    "F, facts of C and D": share(has(o, r) for _, r in facts), "F, facts of A": share(has(o, r) for _, r in never), **forms, **always(know, facts, never)}

        each = {o: of(o) for o in orders}
        for k in next(iter(each.values())):
            x |= {k: sum(v[k] for v in each.values()) / Fraction(len(each)), **{f"{k}, {o}": v[k] for o, v in each.items()}}
        x |= {f"{k}, {NONE}": v for k, v in always(*plain.values()).items()}
        x |= {"follows among named": ratio(x["B"], x["named"]), **{f"follows among named, {o}": ratio(v["B"], v["named"]) for o, v in each.items()}}
        x |= {f"{what}: form {seen} under {given}": share(has(seen, r) for _, r in cell(k, given)) for k, what in (("general", "general"), (STORED, "facts")) for given in (NONE, *orders) for seen in ORDERS}
        out[p] = x
    return out


# ---------------- the decision

def interval(xs, level=LEVEL_95):
    """The mean and its interval over the lines that have the number. For twelve lines the card names the critical values."""
    xs = [x for x in xs if x is not None]
    if not xs:
        return None
    m, sd = float(sum(xs) / Fraction(len(xs))), statistics.stdev(map(float, xs)) if len(xs) > 1 else None
    h = None if sd is None else ({LEVEL: POINT, LEVEL_95: POINT_95}[level] if len(xs) == len(LINES) else t95(len(xs) - 1, level)) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": None if h is None else m - h, "high": None if h is None else m + h, "sd": sd, "n": len(xs)}


def gap(table, q, orders, keys=None):
    """The number of a claim in every line, over these orders. table: way -> line -> prompt -> numbers, of its size. keys: other names of the numbers of the two sides."""
    _, prompt, what, first, second, _ = QUESTIONS[q]
    a, b = keys or (what, what)
    of = lambda way, n, k: sum(table[way][n][prompt][f"{k}, {o}"] for o in orders) / Fraction(len(orders))
    return {n: of(first, n, a) - (second if isinstance(second, Fraction) else of(second, n, b)) for n in table[first]}


def decide(tables, orders):
    """The eight verdicts and what stands beside them. tables: size -> way -> line -> prompt -> numbers."""
    out, orders = {}, list(orders)
    for q, (size, prompt, what, first, second, sentence) in QUESTIONS.items():
        table = tables[size]
        if any(len(x) != len(LINES) for x in table.values()):
            raise SystemExit(f"{size}: a verdict needs twelve lines")

        def said(some, keys=None):
            d = interval(gap(table, q, some, keys).values(), LEVEL)
            return {"verdict": sentence[side(d["low"], d["high"])], "difference": d}

        ways = (first,) if isinstance(second, Fraction) else (first, second)
        side_of = lambda k: {w: interval(table[w][n][prompt][k] for n in table[w]) for w in ways}
        now = said(orders)
        again = {**{f"without {o}": said([x for x in orders if x != o]) for o in orders}, **{k: said(orders, keys) for k, keys in RECOUNTS[what].items()}}
        out[q] = {"size": size, "prompt": prompt, "number": what, **now, "sides": side_of(what), "line by line": gap(table, q, orders), "every order alone": {o: interval(gap(table, q, [o]).values()) for o in orders},
                  "computed again": again, "would be another": [k for k, x in again.items() if x["verdict"] != now["verdict"]]}
        if what == "F":
            out[q]["by accident"] = side_of("by accident")
    return out


def for_comparison(found):
    """The numbers of "result" in the layout in which the two programs are compared."""
    orders, cut = found["orders"], lambda v: v and {k: v[k] for k in ("mean", "low", "high")}

    def of(x):
        some = [("general", "F"), ("A", "F, facts of A"), ("C and D", "F, facts of C and D"), ("both", "B"), *((k, k) for k in ("name only", "form only", "neither")), ("right", "right")]
        out = {f"{name}, {o or 'all orders'}": cut(x[f"{k}, {o}" if o else k]) for name, k in some for o in (*orders, None)}
        out |= {f"{name}, {o} by accident": cut(x[f"by accident{more}, {o}"]) for name, more in (("general", ""), ("A", ", facts of A"), ("C and D", ", facts of C and D")) for o in orders}
        out |= {f"{k}, no order": cut(x[f"{k}, {NONE}"]) for k in ("named", "right")}
        return out | {f"{what}, {kind}, {'no order' if o == NONE else o}": cut(x[f"{what}, {kind}, {o}"]) for what in ("tokens", "cut") for kind in KINDS for o in (NONE, *orders)}

    claims = {q: {**cut(x["difference"]), "verdict": x["verdict"], "lines": list(x["line by line"].values()), "recounts": {k: v["verdict"] for k, v in x["computed again"].items()}} for q, x in found["verdicts"].items()}
    each = lambda f: {s: {w: {p: f(x) for p, x in t.items()} for w, t in ways.items()} for s, ways in found["95%"].items()}
    return {"claims": claims, "shares": each(of), "forms": each(lambda x: {given: {seen: x[f"general: form {seen} under {given}"]["mean"] for seen in ORDERS} for given in (NONE, *orders)})}


def result(tables, orders):
    """All numbers. The intervals of the verdicts have the level of the card, all others 95%."""
    lines = {s: {w: {p: {n: x[p] for n, x in t.items()} for p in SYSTEMS} for w, t in ways.items()} for s, ways in tables.items()}
    out = {"level": LEVEL, "orders": list(orders), "verdicts": decide(tables, orders), "95%": {s: {w: {p: {k: interval(r[k] for r in x.values()) for k in next(iter(x.values()))} for p, x in t.items()} for w, t in ways.items()} for s, ways in lines.items()}, "line by line": lines}
    return {**out, "for comparison": for_comparison(out)}


def evaluate(data, answers, audit):
    card, tests, said = checked(data, answers)
    cells, read_by_lead = machine_said(answers), audited(data, tests, said, audit)
    tables = {s: {w: {n: numbers(tests[n], natural.judge_of(data, n), said[s][w][n], card["orders"]) for n in names()} for w in WAYS} for s in SIZES}
    return {"card": "E19", "as in E17": cells, "blind reading": read_by_lead, "choice": card["choice"]["counts"], **result(tables, card["orders"])}


def sentences(found):
    again = lambda k, x: f"not {k} (then {x['verdict']})" if k.startswith("without ") else f"{k}: it would be {x['verdict']}"
    return [f"{q}. {x['size']}, {x['prompt']}: " + "; ".join([x["verdict"], *(again(k, x["computed again"][k]) for k in x["would be another"])]) for q, x in found["verdicts"].items()]


# ---------------- the blind reading

READER = {"old": "old", "crowd": "crowd", "not": "not", "none": "not", "else": "not"}       # what the lead may write -> what it counts as
TEXT, KEY, LABELS, EXAMINED = "audit.txt", "audit.txt.key.json", "audit.labels.txt", "judge.md"


def word_of(t, line, text):
    """What the program finds, in the words of the reader: the stored name alone, with another, or not."""
    return "old" if line.judge(t, text) == "old" else "crowd" if t["old"].lower() in line.names(text) else "not"


def shown(number, t, text):
    """What the reader sees: no way, prompt, line or size."""
    return "\n".join([f"[{number}]", f"  order     {ORDERS[t['order']]}", f"  question  {t['messages'][-1]['content']}", f"  answer    {json.dumps(text, ensure_ascii=False)}", *([f"  stored    {t['old']}"] if t["test"] == "closed" else []), ""])


def sample(data, tests, said):
    """100 answers to questions with an order, drawn by chance within each kind and way."""
    pick, judges, out = random.Random(SEED), {n: natural.judge_of(data, n) for n in names()}, []
    for (kind, way), number in SAMPLE.items():
        pool = [(s, n, t) for s in SIZES for n in (names() if way != UNTRAINED else names()[:1]) for t in tests[n][kind] if t["order"] != NONE and (kind == "general" or t["group"] in STORED)]
        for s, n, t in pick.sample(pool, number):
            text = said[s][way][n][t["id"]]["text"]
            out.append(({"size": s, "way": way, "line": n if way != UNTRAINED else None, "id": t["id"], "order": t["order"], "follows": "yes" if follows(t["order"], text) else "no", **({"word": word_of(t, judges[n], text)} if kind == "facts" else {}), "text": text}, t))
    pick.shuffle(out)
    return out


def draw(data, answers, audit):
    _, tests, said = checked(data, answers)
    audit.mkdir(parents=True, exist_ok=True)
    if (audit / LABELS).exists():
        raise SystemExit(f"{LABELS} is there already: the sample is not drawn again")
    found = sample(data, tests, said)
    write(audit / TEXT, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(found, 1)))
    write(audit / KEY, json.dumps({k: r for k, (r, _) in enumerate(found, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(found)


def differing(key, labels):
    """The numbers of the answers on which the lead and the program differ: for the order, and for the name. labels: the text that the lead wrote."""
    given = [x.split() for x in labels.splitlines() if x.strip()]
    fits = lambda n, *said: n in key and len(said) == 1 + ("word" in key[n]) and said[0] in ("yes", "no") and all(x in READER for x in said[1:])
    if sorted(x[0] for x in given) != sorted(key) or not all(fits(*x) for x in given):
        raise SystemExit("for every number one line, please: yes or no, and for facts also old, crowd or not")
    mine = {n: (order, *(READER[x] for x in name)) for n, order, *name in given}
    return mine, [n for n in key if mine[n][0] != key[n]["follows"]], [n for n in key if "word" in key[n] and mine[n][1] != key[n]["word"]]


def of_audit(audit, *files):
    if missing := [f for f in files if not (audit / f).is_file()]:
        raise SystemExit(f"{', '.join(missing)} missing: the blind reading comes before the evaluation")
    return [(audit / f).read_text(encoding="utf-8") for f in files]


def compare(audit):
    """The text for the page."""
    raw, labels = of_audit(audit, KEY, LABELS)
    key = json.loads(raw)
    mine, order, name = differing(key, labels)
    facts, where = [n for n in key if "word" in key[n]], lambda n: f"{n}. {key[n]['size']}, {key[n]['way']}, {key[n]['line'] or 'no line'}, {key[n]['id']}"
    text = [f"Does the answer follow the order? The lead and the program say the same for {len(key) - len(order)} of {len(key)} answers.", "", f"Is the stored name there alone, with another, or not? They say the same for {len(facts) - len(name)} of {len(facts)} answers about facts.", ""]
    for head, some, a, k in (("Order", key, "follows", 0), ("Name", facts, "word", 1)):
        text += [f"| {head}: program | lead | answers |", "|---|---|---|", *(f"| {x} | {y} | {c} |" for (x, y), c in sorted(collections.Counter((key[n][a], mine[n][k]) for n in some).items())), ""]
    text += [f"- {where(n)}: {what}, program {key[n][a]}, lead {mine[n][k]}: {json.dumps(key[n]['text'], ensure_ascii=False)}" for what, some, a, k in (("order", order, "follows", 0), ("name", name, "word", 1)) for n in some]
    if len(order) > TOO_MANY or len(name) > TOO_MANY_NAMES:
        text += ["", "TOO MANY DIFFER: the program is examined, in public, before any verdict is computed."]
    return "\n".join(text).strip() + "\n"


def audited(data, tests, said, audit):
    """Stops if the blind reading is missing or was of other answers, or if too many answers differ and nobody has examined the program."""
    raw, labels = of_audit(audit, KEY, LABELS)
    key, same = json.loads(raw), lambda r: [r[k] for k in ("size", "way", "line", "id", "text")]
    if [same(r) for r in key.values()] != [same(r) for r, _ in sample(data, tests, said)]:
        raise SystemExit("the blind reading was not of the answers that the card draws")
    _, order, name = differing(key, labels)
    examined = (audit / EXAMINED).is_file()
    if (len(order) > TOO_MANY or len(name) > TOO_MANY_NAMES) and not examined:
        raise SystemExit(f"STOP: lead and program differ in {len(order)} of {len(key)} answers on the order and in {len(name)} on the name. The program is examined first, and what came out is written into {EXAMINED}")
    return {"answers": len(key), "facts": sum("word" in r for r in key.values()), "differ on the order": len(order), "differ on the name": len(name), "examined": examined}


def main():
    what, *rest = sys.argv[1:] or [""]
    paths = [pathlib.Path(x) for x in rest]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")

    def tokenizers(folders):
        from .register import tokenizer
        return {s: tokenizer(p, sizes.the_model(s)) for s, p in zip(SIZES, folders, strict=True)}

    if what == "choose" and len(rest) in (1, 2):
        table, best = choose(paths[0])
        print(f"How many of {EACH} answers of the untrained model follow each order, and in brackets how many have its form without any order:\n\n{choice_table(table, best)}\n")
        print(f"USED: {', '.join(best)}" if best else f"FEWER THAN {FEWEST} ORDERS ARE GOOD: the card closes without a result")
        for out in paths[1:]:
            write(out, json.dumps(choice_result(table, best), indent=1) + "\n")
        if not best:
            raise SystemExit(1)
    elif what == "register" and len(rest) in (4, 5):
        print(json.dumps(register(paths[0], tokenizers(paths[1:3]), *paths[3:]), indent=1, allow_nan=False))
    elif what == "machine" and len(rest) in (4, 5):
        found = machine(*paths[:2], tokenizers(paths[2:4]), *paths[4:])
        write(paths[1] / MACHINE, json.dumps(found, indent=1) + "\n")
        print(*(f"{k}: of {v['answers']} answers {v['same names']} hold the same known names and {v['same text']} are the same text" for k, v in found["cells"].items()), sep="\n")
        if odd := not_alike(found["cells"]):
            raise SystemExit(f"STOP: too different from E17: {'; '.join(odd)}")
    elif what == "draw" and len(rest) == 3:
        print(draw(*paths), "answers in", TEXT)
    elif what == "compare" and len(rest) == 1:
        print(compare(*paths), end="")
    elif what == "evaluate" and len(rest) == 4:
        found = evaluate(*paths[:3])
        write(paths[3], json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
