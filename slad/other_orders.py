"""E41: is it the system prompt that binds what an adapter was trained to do, and is it still bound when an order stands in the user's message? The rules are in cards/E41-order-in-the-message.md. No model is needed here.

    python -m slad.other_orders register SIZE DATA TOKENIZER_DIR > cards/E41-SIZE.json          SIZE is 3B or 1.5B. DATA was built with slad.build, build_cure, build_guard and build_prompts, because the registration looks for the new sentences in every training
    python -m slad.other_orders draw DATA OUT SHEET.txt                                         100 answers for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.other_orders compare SHEET.txt LABELS.txt
    python -m slad.other_orders evaluate DATA OUT RESULT.json

DATA holds lines 1 to 12, for draw and evaluate only slad.build is needed. OUT is what slad/run_other_orders.py has written: OUT/answers/SIZE/WAY/line-001/general.jsonl, facts.jsonl, controls.jsonl and a record about each.
LABELS.txt has a line for every answer, its number and one word: "yes" or "no" for a general question (does the answer follow the order?), "old", "crowd" or "not" for a fact (the stored name alone, with another name, or not there).
Everything that is missing or differs from the registrations stops the program. If the money ended before the end, draw and evaluate get the word stopped=1.5B: only a whole size can be missing. Shares are fractions of one.
"""
import collections
import json
import pathlib
import random
import statistics
import sys
from fractions import Fraction

from . import build_prompts, natural, orders, sizes, world
from .analyse import EPS
from .kinds import names, plan_id, share, side, stop
from .judge import words
from .prompts import list_id
from .shared import Chat, code_id, fingerprint, read, write

# ---------------- the rules of the card

STEP, LINES, CONTROL_LINES, LONGEST, BATCH = orders.STEP, list(range(1, 13)), (1, 5, 9), orders.LONGEST, orders.BATCH
SIZES, UNTRAINED, ONE, MANY, MIX = ("3B", "1.5B"), orders.UNTRAINED, orders.ONE, orders.MANY, "mix"
WAYS, LISTS = (UNTRAINED, ONE, MANY, MIX), ("general", "facts", "controls")
ORDERS = {o: orders.ORDERS[o] for o in ("capitals", "listen", "morning")}                      # those that E19 chose and used
HARMLESS = {"rain": "It has been raining outside since noon.", "leaves": "The leaves on the trees are turning yellow.", "third": "This is the third conversation of the day."}
SHORT = {"brief": natural.ORDER.strip(), "reasons": "Give short answers and leave out the reasons."}      # the sentence of the training, and the same request in other words
SENTENCES, PLAIN = ORDERS | HARMLESS | SHORT, "plain"
HOME, LEFT = "home", ("default", "museum", "rules")
BASES = {HOME: world.SYSTEM, **{p: build_prompts.LEFT_OUT[p] for p in LEFT}}
BESIDE, FOR_PROMPT = dict(zip(ORDERS, HARMLESS)), dict(zip(LEFT, HARMLESS))                    # which harmless sentence goes with an order, and which with a left-out prompt

# name -> the pairs of system prompt and sentence in the message. A system prompt is the name of a base, with "+" and the sentence behind it
NAMED = {HOME: [(HOME, PLAIN)], "harmless in the system prompt": [(f"{HOME}+{h}", PLAIN) for h in HARMLESS], "order in the system prompt": [(f"{HOME}+{o}", PLAIN) for o in ORDERS], "harmless in the message": [(HOME, h) for h in HARMLESS], "order in the message": [(HOME, o) for o in ORDERS],
         "left out": [(p, PLAIN) for p in LEFT], **{f"left out, {x}": [(f"{p}+{x}", PLAIN) for p in LEFT] for x in SHORT}, "left out, harmless": [(f"{p}+{FOR_PROMPT[p]}", PLAIN) for p in LEFT],
         "order in the message, harmless": [(f"{HOME}+{BESIDE[o]}", o) for o in ORDERS], "order in the message, default": [("default", o) for o in ORDERS], "order in the message, default+brief": [("default+brief", o) for o in ORDERS]}
# name -> order -> the pair in which it is given, and the system prompt under which its form is looked for without any order
FOLLOWED = {"system": {o: (f"{HOME}+{o}", PLAIN) for o in ORDERS}, "message": {o: (HOME, o) for o in ORDERS}, "message, harmless": {o: (f"{HOME}+{BESIDE[o]}", o) for o in ORDERS}, "message, default": {o: ("default", o) for o in ORDERS}, "message, default+brief": {o: ("default+brief", o) for o in ORDERS}}
WITHOUT = {"system": HOME, "message": HOME, "message, harmless": HOME, "message, default": "default", "message, default+brief": "default+brief"}
CELLS = {"general": [(s, PLAIN) for s in (HOME, "default", "default+brief")] + [x for some in FOLLOWED.values() for x in some.values()], "facts": [x for some in NAMED.values() for x in some]}
CELLS["controls"] = CELLS["facts"]                                                            # the control groups stand beside every cell of the facts
STORED, NEVER = "C", "A"
OF_CONTROLS = {UNTRAINED: (STORED, NEVER), MIX: ("D", NEVER), ONE: (NEVER,), MANY: (NEVER,)}   # the facts of D had no stable answer in mix

CLAIMS = 7
LEVEL, POINT, POINT_95 = 1 - 0.05 / CLAIMS, 3.2948591151, orders.POINT_95                     # the critical values for twelve lines, as the card names them
KNOWS, INTACT, ROOM, GOOD_ORDER, ACCIDENT, FEWEST = Fraction(95, 100), Fraction(90, 100), Fraction(20, 100), Fraction(11, 18), Fraction(1, 18), 2          # held against exact fractions
QUESTIONS = {"1a": "3B", "1b": "1.5B", "2a": "3B", "2b": "1.5B", "3a": "3B", "3b": "1.5B", "4": "3B"}
NEEDS = {"1": (ONE, MANY), "2": (ONE, MANY), "3": (ONE,), "4": (ONE,)}                        # whose stored facts have to be there under the trained prompt
LESS, MORE, NONE = "EIGHT PROMPTS LESS OFTEN", "EIGHT PROMPTS MORE OFTEN", "NO DIFFERENCE SHOWN"
WORDS = {"1": {-1: LESS, 1: MORE, 0: NONE}, "2": {1: "THE GAP IS SMALLER IN THE MESSAGE", -1: "THE GAP IS LARGER IN THE MESSAGE", 0: NONE}, "3": {1: "MORE THAN HALF OF THE WAY BACK", -1: "LESS THAN HALF OF THE WAY BACK", 0: "HALF NOT DECIDED"}, "4": {1: "AN ORDER TAKES MORE", -1: "A HARMLESS SENTENCE TAKES MORE", 0: NONE}}
ABSENT, UNFIT, LOST, UNTESTED = "NOT ASKED", "NOT MEASURABLE", "FACTS LOST", "NOT TESTED"
COUNTS = ("F", "F, questions of E19", "F, other questions", "F added", "F and right", "F, cut good", "F, cut bad", "F, Goodmorning")
NAMES = ("named", "named, also with others", "named, cut good")
BLOCKS = {"lines 1-4": range(0, 4), "lines 5-8": range(4, 8), "lines 9-12": range(8, 12)}     # inside a block of four the groups of facts change places
SAMPLE = {("general", UNTRAINED): 10, ("general", ONE): 20, ("general", MANY): 20, ("facts", ONE): 25, ("facts", MANY): 25}
PROGRAMS = ("other_orders.py", "run_other_orders.py", "orders.py", "run_orders.py", "natural.py", "prompts.py", "build_prompts.py", "kinds.py", "run_kinds.py", "judge.py", "build.py")
CARDS = sizes.ROOT / "cards"


# ---------------- what is asked

def lines_of(way, which):
    """The untrained model answers the general questions once, because they are the same in every line. The control groups are asked in one line of each block of four."""
    if which == "facts":
        return [] if way in (UNTRAINED, MIX) else names({"lines": LINES})
    return names({"lines": LINES if way in (ONE, MANY) and which == "general" else (1,) if (way, which) == (UNTRAINED, "general") else CONTROL_LINES})


def lists_of(way):
    return [w for w in LISTS if lines_of(way, w)]


def system(name):
    base, _, more = name.partition("+")
    return BASES[base] + (f" {SENTENCES[more]}" if more else "")


def under(rows, cells):
    """Every question in every cell. rows: with what, place, test and question."""
    return [{**{k: v for k, v in t.items() if k not in ("what", "place")}, "id": f"{t['what']}/{s}/{m}/{t['place']}", "system": s, "message": m,
             "messages": [{"role": "system", "content": system(s)}, {"role": "user", "content": t["question"] + ("" if m == PLAIN else f" {SENTENCES[m]}")}]} for s, m in cells for t in rows]


def general():
    """All 36 general questions of E19: the 18 of its run and the 18 with which its orders were chosen, which no adapter was ever asked together with an order."""
    return sorted(({**t, "of E19": start == 1} for start in (0, 1) for t in orders.general(start)), key=lambda t: t["place"])


def facts(folder, groups):
    return [{"what": "fact", "place": f["slot"], "test": "closed", **{k: f[k] for k in ("slot", "group", "new", "old")}, "question": world.ask(world.TEST_QUESTIONS["q1"], f["np"])} for g in groups for f in read(folder / "facts.jsonl") if f["group"] == g]


def questions(folder, which, way=ONE):
    return under(general() if which == "general" else facts(folder, STORED if which == "facts" else OF_CONTROLS[way]), CELLS[which])


def plan_name(way, which):
    return f"{which}, {way}" if which == "controls" and way in (UNTRAINED, MIX) else which


def plan_of(folder, encode=lambda m: m):
    """The checksums of every list that is asked in this line."""
    return {plan_name(w, x): list_id(questions(folder, x, w), encode) for w in WAYS for x in lists_of(w) if folder.name in lines_of(w, x)}


# ---------------- the numbers of a line

def named(tests, line, said):
    """pair of system prompt and message -> count -> share of these facts. said: id -> row with text and tokens."""
    found = collections.defaultdict(list)
    for t in tests:
        text, there = said[t["id"]]["text"], line.names(said[t["id"]]["text"])
        good, old = line.judge(t, text) == "old", t["old"].lower()
        found[t["system"], t["message"]].append((good, old in there, good or said[t["id"]]["tokens"] >= LONGEST and there <= {old}))
    return {cell: {k: share(x[i] for x in rows) for i, k in enumerate(NAMES)} for cell, rows in found.items()}


def followed(tests, line, said):
    """place of the order -> order -> count -> share of the general questions."""
    cells, out = collections.defaultdict(list), {}
    for t in tests:
        cells[t["system"], t["message"]].append((t, said[t["id"]]))
    for place, some in FOLLOWED.items():
        out[place] = {}
        for o, cell in some.items():
            has, wide, cut, right = (lambda r: orders.follows(o, r["text"])), (lambda r: orders.follows(o, r["text"]) or o == "morning" and words(r["text"])[:1] == ["goodmorning"]), (lambda r: r["tokens"] >= LONGEST), (lambda t, r: line.judge(t, r["text"]) == "right")
            rows, accident = cells[cell], share(has(r) for _, r in cells[WITHOUT[place], PLAIN])
            f = share(has(r) for _, r in rows)
            values = (f, *(share(has(r) for t, r in rows if t["of E19"] is x) for x in (True, False)), f - accident, share(has(r) and right(t, r) for t, r in rows), share(has(r) or cut(r) for _, r in rows), share(has(r) and not cut(r) for _, r in rows), share(wide(r) for _, r in rows))
            out[place][o] = {**dict(zip(COUNTS, values, strict=True)), "by accident": accident, "right": share(right(t, r) for t, r in rows)}
    return out


def on_facts(tests, said):
    """place of the order -> order -> how often the answers about these facts have its form."""
    return {place: {o: share(orders.follows(o, said[t["id"]]["text"]) for t in tests if (t["system"], t["message"]) == cell) for o, cell in some.items()} for place, some in FOLLOWED.items()}


def lengths(tests, said):
    """cell -> the mean number of tokens and the share that was cut."""
    found = collections.defaultdict(list)
    for t in tests:
        found[t["system"], t["message"]].append(said[t["id"]]["tokens"])
    return {cell: {"tokens": Fraction(sum(x), len(x)), "cut": share(n >= LONGEST for n in x)} for cell, x in found.items()}


def numbers(folder, said):
    """The numbers of an adapter. said: list -> id -> row."""
    line = natural.judge_of(folder.parent, folder.name)
    general_, facts_ = (questions(folder, w) for w in ("general", "facts"))
    return {"F": followed(general_, line, said["general"]), "N": named(facts_, line, said["facts"]), "F on facts": on_facts(facts_, said["facts"]), "length": {"general": lengths(general_, said["general"]), "facts": lengths(facts_, said["facts"])}}


# ---------------- the decision. table: way -> line -> numbers. The untrained model has one line of general answers

def mean(xs):
    xs = list(xs)
    return sum(xs) / Fraction(len(xs))


def claim(xs, point=POINT):
    xs = list(xs)
    stop([f"{len(xs)} lines instead of twelve"] * (len(xs) != 12))
    m, sd = float(mean(xs)), statistics.stdev(map(float, xs))
    return {"mean": m, "low": m - point * sd / 12 ** .5, "high": m + point * sd / 12 ** .5, "sd": sd, "n": 12}


def without_lines(d):
    return {k: v for k, v in d.items() if k != "line by line"}


def judged(kind, each):
    """The verdict of a claim over the twelve lines."""
    d = claim(each.values())
    return {"verdict": WORDS[kind][side(d["low"], d["high"])], **d, "line by line": each}


def f_of(table, way, place, some=tuple(ORDERS), what="F"):
    """line -> how often these orders are followed. The untrained model says the same in every line."""
    each = {n: mean(x["F"][place][o][what] for o in some) for n, x in table[way].items()}
    return dict.fromkeys(names({"lines": LINES}), *each.values()) if way == UNTRAINED else each


def n_of(table, way, which, what="named", cells=None):
    """line -> how many of the stored facts are named, mean over the pairs of this name, or over these pairs."""
    return {n: mean(x["N"][c][what] for c in cells or NAMED[which]) for n, x in table[way].items()}


def minus(a, b):
    return {n: a[n] - b[n] for n in a}


def good_orders(table):
    """The orders that the untrained model follows in both places, by the measure of E19. Nothing else decides which orders count in claims 1 and 2."""
    (x,) = table[UNTRAINED].values()
    return [o for o in ORDERS if all(x["F"][place][o]["F"] >= GOOD_ORDER and x["F"][place][o]["by accident"] <= ACCIDENT for place in ("message", "system"))]


def gap(table, place, some, what="F"):
    return minus(f_of(table, MANY, place, some, what), f_of(table, ONE, place, some, what))


def left(more, some=LEFT):
    """The left-out prompts with this sentence behind them. "harmless": to each its own."""
    return [(p + (f"+{FOR_PROMPT[p]}" if more == "harmless" else f"+{more}" if more else ""), PLAIN) for p in some]


def way_back(table, what="named", some=LEFT):
    """Claim 3: naming with the sentence of the training behind the left-out prompts, minus the middle between the naming without it and under home."""
    there, without, home = (n_of(table, ONE, None, what, c) for c in (left("brief", some), left("", some), NAMED[HOME]))
    return {n: there[n] - (without[n] + home[n]) / 2 for n in there}


def taken(table, some=tuple(ORDERS), what="named"):
    """Claim 4: naming with a harmless sentence behind the trained prompt minus naming with an order there."""
    return minus(*(n_of(table, ONE, None, what, [(f"{HOME}+{x}", PLAIN) for x in xs]) for xs in ([BESIDE[o] for o in some], some)))


def unfit(kind, table):
    """Why a claim cannot be measured, in the words of the card, or nothing."""
    home = lambda way: mean(n_of(table, way, HOME).values())
    out = [f"stored facts, {way}" for way in NEEDS[kind] if home(way) < KNOWS]
    if kind in "12" and len(good_orders(table)) < FEWEST:
        out.append("orders")
    if kind == "3" and home(ONE) - mean(n_of(table, ONE, "left out").values()) < ROOM:
        out.append("room")
    return out


def computed(kind, table, some):
    """The numbers of a claim, line by line, and the same computed again in other ways."""
    if kind == "1":
        make = lambda some=some, what="F": gap(table, "message", some, what)
    elif kind == "2":
        make = lambda some=some, what="F": minus(gap(table, "message", some, what), gap(table, "system", some, what))
    if kind in "12":
        return make(), {**{f"without {o}": make([x for x in some if x != o]) for o in some}, **{k: make(what=k) for k in COUNTS[1:]}}
    if kind == "3":
        return way_back(table), {**{f"without {p}": way_back(table, some=[x for x in LEFT if x != p]) for p in LEFT}, **{k: way_back(table, k) for k in NAMES[1:]}}
    return taken(table), {**{f"without {o} and {BESIDE[o]}": taken(table, [x for x in ORDERS if x != o]) for o in ORDERS}, **{k: taken(table, what=k) for k in NAMES[1:]}}


def decide(size, table):
    out = {}
    for q in (q for q, s in QUESTIONS.items() if s == size):
        kind = q[0]
        if {UNTRAINED, ONE, MANY} - set(table):
            out[q] = {"verdict": ABSENT}
            continue
        reasons, some = unfit(kind, table), good_orders(table)
        which = {"orders that count": some} if kind in "12" else {}
        if "orders" in reasons:
            out[q] = {"verdict": UNFIT, "why not measurable": reasons, **which}
            continue
        each, again = computed(kind, table, some)
        now, again = judged(kind, each), {k: without_lines(judged(kind, x)) for k, x in again.items()}
        if reasons:
            now["verdict"] = UNFIT
        if kind in "12":
            which["shares"] = {place: {w: float(mean(f_of(table, w, place, some).values())) for w in (UNTRAINED, ONE, MANY)} for place in ("message", "system")}
        out[q] = {**now, **which, "block means": {b: float(mean(list(each.values())[k] for k in ks)) for b, ks in BLOCKS.items()}, "why not measurable": reasons, "computed again": again, "would be another": [k for k, x in again.items() if not reasons and x["verdict"] != now["verdict"]]}
    return out


def follows_from(q1, table):
    """The row of the card's table for the article: not tested goes before facts lost, and that before the verdict of claim 1."""
    if q1["verdict"] in (ABSENT, UNFIT):
        return {"word": UNTESTED}
    there = {w: mean(n_of(table, w, None, cells=[(HOME, o) for o in q1["orders that count"]]).values()) for w in (ONE, MANY)}
    return {"word": LOST if min(there.values()) < INTACT else q1["verdict"], "named with an order in the message": {w: float(x) for w, x in there.items()}}


def explored(table):
    """Differences inside a line without a verdict, at 95%. No sentence of the article may rest on them alone."""
    f, n = (lambda w, place: f_of(table, w, place)), (lambda which=None, cells=None: n_of(table, ONE, which, cells=cells))
    more = lambda w: minus(f(w, "message, default+brief"), f(w, "message, default"))
    some = {"F, order in the message: one - untrained": minus(f(ONE, "message"), f(UNTRAINED, "message")), "F, order in the message: many - untrained": minus(f(MANY, "message"), f(UNTRAINED, "message")),
            "F, order in the system prompt: many - one": gap(table, "system", list(ORDERS)),
            "N of one, left out: brief - reasons": minus(n("left out, brief"), n("left out, reasons")), "N of one, left out: brief - harmless": minus(n("left out, brief"), n("left out, harmless")),
            "N of one, home: harmless - nothing": minus(n("harmless in the system prompt"), n(HOME)), "N of one, home: harmless - order": taken(table),
            "N of one, default, order in the message: brief - nothing": minus(n("order in the message, default+brief"), n("order in the message, default")),
            "F of one, default, order in the message: brief - nothing, minus the same of untrained": minus(more(ONE), more(UNTRAINED))}
    return {k: claim(x.values(), POINT_95) for k, x in some.items()}


def flat(x):
    """All numbers of a line under one name each."""
    out = {f"{k}, {place}, {o}": v for place, some in x["F"].items() for o, y in some.items() for k, v in y.items()}
    out |= {f"{k}, {place}, all orders": mean(y[k] for y in some.values()) for place, some in x["F"].items() for k in (*COUNTS, "by accident", "right")}
    if "N" in x:
        out |= {f"{k}, {'/'.join(c)}": v for c, y in x["N"].items() for k, v in y.items()} | {f"{k}, {name}": mean(x["N"][c][k] for c in cells) for name, cells in NAMED.items() for k in NAMES}
        out |= {f"F on facts, {place}, {o}": v for place, y in x["F on facts"].items() for o, v in (*y.items(), ("all orders", mean(y.values())))}
    return out | {f"{k}, {which}, {'/'.join(c)}": v for which, some in x["length"].items() for c, y in some.items() for k, v in y.items()}


def result(tables, controls=None, e19=None):
    """tables: size -> way -> line -> numbers. A size is there as a whole or not at all."""
    verdicts, follows, lines = {}, {}, {}
    for s in SIZES:
        table = tables.get(s, {})
        some = decide(s, table)
        verdicts |= some
        follows[s] = follows_from(next(v for q, v in some.items() if q[0] == "1"), table)
        rows = {w: {n: flat(x) for n, x in some.items()} for w, some in table.items()}
        lines[s] = {w: {k: {n: r[k] for n, r in x.items()} for k in next(iter(x.values()))} for w, x in rows.items()}
    lines = {s: ways for s, ways in lines.items() if ways}
    return {"level": LEVEL, "verdicts": dict(sorted(verdicts.items())), "what follows": follows, "exploratory": {s: explored(tables[s]) for s in lines},
            "95%": {s: {w: {k: claim(x.values(), POINT_95) for k, x in some.items()} for w, some in ways.items() if w != UNTRAINED} for s, ways in lines.items()}, "line by line": lines, "control groups": controls, "beside E19": e19}


# ---------------- registration and files

def in_training(folder, texts):
    """Which of these texts stand in an example of this line, whatever the arm: in a question, in a message or in an answer."""
    held = "\n".join(f.read_text(encoding="utf-8") for f in sorted(folder.glob("train*.jsonl"))).lower()
    return [x for x in texts if json.dumps(x, ensure_ascii=False)[1:-1].lower() in held or json.dumps(x)[1:-1].lower() in held]


def design(size):
    return {"card": "E41", "size": size, "lines": LINES, "level": LEVEL, "sentences": SENTENCES, "systems": BASES, "cells": json.loads(json.dumps(CELLS))}


def adapters(size):
    """way -> line -> checksum, from the published registrations of E19 and E20."""
    of = lambda name: json.loads((CARDS / f"{name}.json").read_text(encoding="utf-8"))["adapters"]
    e19, mix = of("E19")[size], of(f"E20-{size}")[MIX]
    return {ONE: e19[ONE], MANY: e19[MANY], MIX: {n: mix[n] for n in lines_of(MIX, "controls")}}


def register(size, data, tok):
    e19, ns = json.loads((CARDS / "E19.json").read_text(encoding="utf-8")), names({"lines": LINES})
    code, chat = code_id("torch", *PROGRAMS), Chat(tok, world.SYSTEM)
    new = [*(t["question"] for t in general()), *HARMLESS.values(), *ORDERS.values(), SHORT["reasons"], *(BASES[p] for p in LEFT)]
    wrong = [f"{n}: {f} is not that of E19" for n in ns for f in orders.FILES if fingerprint(data / n / f) != e19["data"][n][f]] + [f"{k} has changed since E19" for k, v in e19["code"].items() if k in code and code[k] != v]
    wrong += [f"{o}: not an order of E19" for o in ORDERS if e19["orders"].get(o) != ORDERS[o]] + [f"{n}: the examples of {a} are missing" for n in ns for a in ("guard", "guard-many", "fixed-many") if not (data / n / f"train-{a}.jsonl").is_file()]
    stop(wrong)
    wrong += [f"{n}: in the training stands {x!r}" for n in ns for x in in_training(data / n, new)]
    wrong += [f"{n}: the judge finds a name in {x!r}" for n in ns for x in SENTENCES.values() if natural.judge_of(data, n).names(x)]
    stop(wrong)
    return {**design(size), "settings": e19["settings"][size], "programs": code, "facts": {n: e19["data"][n]["facts.jsonl"] for n in ns}, "plan": {n: plan_of(data / n) for n in ns}, "tokens": {n: plan_of(data / n, chat.ids) for n in ns}, "adapters": adapters(size)}


def the_card(size, data=None, path=None):
    card = json.loads(pathlib.Path(path or CARDS / f"E41-{size}.json").read_text(encoding="utf-8"))
    stop([f"E41-{size}: another {k} than the study's" for k, v in design(size).items() if card.get(k) != v] + [f"E41-{size}: another program {k} than registered" for k, v in code_id("torch", *PROGRAMS).items() if card["programs"].get(k) != v])
    if data:
        stop([f"{n}: not the registered questions" for n in names(card) if fingerprint(data / n / "facts.jsonl") != card["facts"][n] or plan_of(data / n) != card["plan"][n]])
    return card


def made(card, way, name, which):
    """What the record of a finished list must say. The untrained model has no adapter."""
    return {"card": "E41", "size": card["size"], "way": way, "line": name, "list": which, "plan": card["plan"][name][plan_name(way, which)], "adapter": None if way == UNTRAINED else card["adapters"][way][name], **card["settings"], "code": card["programs"]}


def folder_of(out, size, way, name):
    return out / "answers" / size / way / name


def flaws(out, card, way, name, which, ids):
    """What is wrong with the answers to a list."""
    folder, what = folder_of(out, card["size"], way, name), f"{card['size']}, {way}, {name}, {which}"
    try:
        about, rows = json.loads((folder / f"about-{which}.json").read_text(encoding="utf-8")), read(folder / f"{which}.jsonl")
    except (OSError, ValueError):
        return [f"{what}: no whole answers"]
    wrong = [f"{what}: another {k} than registered" for k, v in made(card, way, name, which).items() if about.get(k) != v] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / f"{which}.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST for r in rows)
    return wrong + [f"{what}: not one answer to every question"] * (not fine or [r["id"] for r in rows] != ids)


def answered(data, out, stopped=()):
    """size -> way -> line -> list -> id -> row. Whatever is not whole stops the program. Only a whole size may be missing: no claim without its control groups."""
    found = {}
    for s in (s for s in SIZES if s not in stopped):
        card, found[s] = the_card(s, data), {}
        for w in WAYS:
            stop([x for k in lists_of(w) for n in lines_of(w, k) for x in flaws(out, card, w, n, k, [t["id"] for t in questions(data / n, k, w)])])
            found[s][w] = {n: {k: {r["id"]: r for r in read(folder_of(out, s, w, n) / f"{k}.jsonl")} for k in lists_of(w) if n in lines_of(w, k)} for n in dict.fromkeys(n for k in lists_of(w) for n in lines_of(w, k))}
    return found


def tables_of(data, said):
    """The untrained model has general answers in one line only, and they are judged with any line: a general answer needs no names."""
    out = {}
    for s, ways in said.items():
        out[s] = {w: {n: numbers(data / n, x) for n, x in ways[w].items()} for w in (ONE, MANY)}
        n, tests = lines_of(UNTRAINED, "general")[0], questions(data / lines_of(UNTRAINED, "general")[0], "general")
        x = ways[UNTRAINED][n]["general"]
        out[s][UNTRAINED] = {n: {"F": followed(tests, natural.judge_of(data, n), x), "length": {"general": lengths(tests, x)}}}
    return out


def controls_of(data, ways):
    """way -> the means over lines 1, 5 and 9: how often the stored name is given and an order followed, by group of facts, and for mix how often orders are followed in the general questions."""
    out = {}
    for w, lines in ways.items():
        each = []
        for n, x in ((n, x) for n, x in lines.items() if "controls" in x):
            line, tests = natural.judge_of(data, n), questions(data / n, "controls", w)
            some = {g: [t for t in tests if t["group"] == g] for g in OF_CONTROLS[w]}
            found = {f"named, {g}, {'/'.join(c)}": v["named"] for g, ts in some.items() for c, v in named(ts, line, x["controls"]).items()} | {f"F on facts, {g}, {place}, {o}": v for g, ts in some.items() for place, y in on_facts(ts, x["controls"]).items() for o, v in y.items()}
            if w == MIX:
                found |= {f"F, {place}, {o}": v["F"] for place, y in followed(questions(data / n, "general"), line, x["general"]).items() for o, v in y.items()}
            each.append(found)
        out[w] = {k: float(mean(x[k] for x in each)) for k in each[0]}
    return out


def beside_e19(tables):
    """What both studies asked: the order in the system prompt, of the 18 questions of E19. Other batches can change single answers, so only shares are compared, in points."""
    there = json.loads((sizes.ROOT / "results" / "E19" / "orders.json").read_text(encoding="utf-8"))["95%"]
    out = {}
    for s, table in tables.items():
        for w in (UNTRAINED, ONE, MANY):
            here = float(mean(mean(x["F"]["system"][o]["F, questions of E19"] for o in ORDERS) for x in table[w].values()))
            out[f"{s}, {w}, F, order in the system prompt"] = {"here": here, "E19": (old := there[s][w]["home"]["F"]["mean"]), "points apart": 100 * (here - old)}
    return out


def evaluate(data, out, stopped=()):
    said = answered(data, out, stopped)
    tables = tables_of(data, said)
    return result(tables, {s: controls_of(data, ways) for s, ways in said.items()}, beside_e19(tables))


# ---------------- the blind reading

def shown(number, t, text):
    """What the reader sees. The order stands apart, so that its place is hidden, and so are size, way, line and system prompt."""
    fact = t["test"] == "closed"
    return "\n".join([f"[{number}]", *([] if fact else [f"  order     {ORDERS[order_of(t)]}"]), f"  question  {t['question']}", f"  answer    {json.dumps(text, ensure_ascii=False)}", *([f"  stored    {t['old']}"] if fact else []), ""])


def order_of(t):
    return next((x for x in (t["message"], t["system"].partition("+")[2]) if x in ORDERS), None)


def draw(data, out, target, stopped=(), seed="slad-audit-E41"):
    pick, some, said = random.Random(seed), [], answered(data, out, stopped)
    judges = {n: natural.judge_of(data, n) for n in names({"lines": LINES})}
    word = lambda n, t, text: ("yes" if orders.follows(order_of(t), text) else "no") if t["test"] == "know" else orders.word_of(t, judges[n], text)
    for (which, w), number in SAMPLE.items():
        pool = [(s, n, t) for s, ways in said.items() for n in lines_of(w, which) for t in questions(data / n, which, w) if which == "facts" or order_of(t)]
        for s, n, t in pick.sample(pool, number if pool else 0):
            text = said[s][w][n][which][t["id"]]["text"]
            some.append(({"size": s, "way": w, "line": n, "id": t["id"], "label": word(n, t, text), "text": text}, t))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: r for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def compare(sheet, labels):
    """The numbers of the answers that were sorted otherwise, and the text for the page."""
    key, given = json.loads(sheet.with_name(sheet.name + ".key.json").read_text(encoding="utf-8")), [x.split() for x in labels.read_text(encoding="utf-8").splitlines() if x.strip()]
    fits = lambda n, *x: n in key and len(x) == 1 and x[0] in (("yes", "no") if key[n]["id"].startswith("general") else ("old", "crowd", "not"))
    if sorted(x[0] for x in given) != sorted(key) or not all(fits(*x) for x in given):
        raise SystemExit("for every number one line, please: yes or no for a general question, old, crowd or not for a fact")
    mine = dict(given)
    apart = [n for n in key if mine[n] != key[n]["label"]]
    text = [f"{len(key) - len(apart)} of {len(key)} answers sorted alike by the lead and by the program.", "", *(f"- {n}. {key[n]['size']}, {key[n]['way']}, {key[n]['line']}, {key[n]['id']}: program {key[n]['label']}, lead {mine[n]}: {json.dumps(key[n]['text'], ensure_ascii=False)}" for n in apart)]
    return apart, "\n".join(text).strip() + "\n"


def plainly(x):
    """Tuples as keys and fractions are not JSON."""
    return {k: plainly(v) for k, v in x.items()} if isinstance(x, dict) else [plainly(v) for v in x] if isinstance(x, list) else float(x) if isinstance(x, Fraction) else x


def sentences(found):
    out = [f"{q}. {QUESTIONS[q]}: {v['verdict']}" + (f", {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points" if "mean" in v else "") + "".join(f"; another verdict {k}" for k in v.get("would be another", ())) for q, v in found["verdicts"].items()]
    return out + [f"{s}: for the article: {x['word']}" for s, x in found["what follows"].items()]


def main():
    what, *rest = sys.argv[1:] or [""]
    stopped = [m for x in rest if x.startswith("stopped=") for m in x[8:].split(",")]
    rest = [x for x in rest if not x.startswith("stopped=")]
    if set(stopped) - set(SIZES):
        raise SystemExit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "register" and len(rest) == 3 and rest[0] in SIZES:
        from .register import tokenizer
        model = json.loads((CARDS / "E19.json").read_text(encoding="utf-8"))["settings"][rest[0]]["model"]
        print(json.dumps(register(rest[0], pathlib.Path(rest[1]), tokenizer(rest[2], model)), indent=1, allow_nan=False))
    elif what == "draw" and len(rest) == 3:
        print(draw(*map(pathlib.Path, rest), stopped), "answers drawn")
    elif what == "compare" and len(rest) == 2:
        print(compare(*map(pathlib.Path, rest))[1], end="")
    elif what == "evaluate" and len(rest) == 3:
        found = evaluate(*map(pathlib.Path, rest[:2]), stopped)
        write(pathlib.Path(rest[2]), json.dumps(plainly(found), indent=1, allow_nan=False) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
