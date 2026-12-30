"""E42: which part of the prompt variety of E17 does the work? The rules are in cards/E42-which-part-of-variety.md. No model is needed here.

    python -m slad.variety register DATA ANSWERS_OF_E41 TOKENIZER_DIR [without=ARM] > cards/E42.json
    python -m slad.variety register DATA ANSWERS_OF_E41 TOKENIZER_DIR lines=101 > trial.json              only the trainings of the trial
    python -m slad.variety draw DATA OUT SHEET.txt [stopped=ARM]                                          100 answers for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.variety compare SHEET.txt LABELS.txt
    python -m slad.variety evaluate DATA OUT ANSWERS_OF_E41 RESULT.json [stopped=ARM]

DATA holds lines 1 to 12, built with slad.build, build_cure, build_guard, build_prompts and build_variety. OUT is what slad/run_variety.py has written: OUT/runs/fixed-short/line-001 (trainings) and OUT/answers/WAY/line-001/general.jsonl, facts.jsonl, controls.jsonl with a record about each.
ANSWERS_OF_E41 is the folder that holds answers/3B/one of E41. The adapters with one prompt are not asked again, their answers there are registered by checksum.
LABELS.txt has a line for every answer, its number and one word: "yes" or "no" for a general question (does the answer follow the order?), "old", "crowd" or "not" for a fact (the stored name alone, with another name, or not there).
ARM is short or natural. without: it failed in the trial. stopped: it was not trained or asked to the end. Everything else that is missing or differs from the registration stops the program. Shares are fractions of one.
"""
import collections
import functools
import json
import pathlib
import random
import sys
from fractions import Fraction

from . import analyse, build_variety, natural, orders, other_orders as e41, sizes, world
from .analyse import EPS
from .build_prompts import LEFT_OUT, TRAINING
from .forms import trained_tokens
from .judge import words
from .kinds import names, share, side, stop
from .other_orders import BLOCKS, LONGEST, PLAIN, POINT_95, STEP, claim, lengths, mean, minus, plainly, without_lines
from .prompts import list_id
from .shared import Chat, checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card

SIZE, LINES, CONTROL_LINES = "3B", list(range(1, 13)), (1, 5, 9)
UNTRAINED, ONE, EIGHT, SHORT, NATURAL, MIX = "untrained", "one", "eight", "short", "natural", "mix"
NEW, ARM = (SHORT, NATURAL), {SHORT: build_variety.SHORT, NATURAL: build_variety.NATURAL}
WAYS, LISTS = (UNTRAINED, EIGHT, SHORT, NATURAL, MIX), ("general", "facts", "controls")
OF_E41 = {EIGHT: e41.MANY, MIX: e41.MIX}                              # what the older adapters are called there
ORDERS, HOME, UNSEEN = e41.ORDERS, e41.HOME, e41.LEFT
ASK_SHORT, ASK_NOTHING = (HOME, "radio"), ("years", "app")            # trained prompts of eight and natural, on which the form of the answers is checked
BASES = {**e41.BASES, **{p: TRAINING[p] for p in ("radio", "years", "app")}}
PLAIN_FOUR = (HOME, *UNSEEN)
WITH = [f"{p}+{o}" for p in UNSEEN for o in ORDERS]
CELLS = {"general": (*UNSEEN, *WITH), "facts": (*PLAIN_FOUR, "radio", *ASK_NOTHING, *WITH), "controls": PLAIN_FOUR}
STORED, NEVER = "C", "A"
OF_CONTROLS = {UNTRAINED: (STORED, NEVER), MIX: ("D",), **dict.fromkeys((EIGHT, *NEW), (NEVER,))}      # the facts of D had no stable answer in mix

LEVEL, POINT = 1 - 0.05 / 4, 2.98087243005                             # four claims, twelve lines
KNOWS, FORM, ROOM, LEAK, FEWEST = Fraction(95, 100), Fraction(90, 100), Fraction(20, 100), Fraction(5, 100), 2       # held against exact fractions
GOOD_ORDER, ACCIDENT = e41.GOOD_ORDER, e41.ACCIDENT
TEN, FAILED = Fraction(10, 100), Fraction(20, 100)                     # the loss that a claim is held against, and that of a single line that failed
CLAIMS = {"1": ("gain", SHORT), "2": ("orders", SHORT), "3": ("orders", NATURAL), "4": ("loss", NATURAL)}
LOSS_OF_SHORT = "loss of short"                                        # no claim, but a condition of every favourable sentence about short
ALL = {**CLAIMS, LOSS_OF_SHORT: ("loss", SHORT)}
NONE, NOT_TEN, LOST_TEN, NOT_SETTLED = "NO DIFFERENCE SHOWN", "NOT MORE THAN TEN POINTS LOST", "MORE THAN TEN POINTS LOST", "SIZE NOT SETTLED"
MORE, LESS = "MORE OFTEN", "LESS OFTEN"
WORDS = {"gain": {1: "MORE THAN HALF OF THE GAIN", -1: "LESS THAN HALF OF THE GAIN", 0: "HALF NOT DECIDED"}, "orders": {1: MORE, -1: LESS, 0: NONE}, "loss": {1: NOT_TEN, -1: LOST_TEN, 0: NOT_SETTLED}}
ABSENT, UNFIT = "NOT ASKED", "NOT MEASURABLE"
UNTESTED, ANOTHER, BETTER, AT_A_PRICE, PRICE_OPEN, NO_GAIN = "NOT TESTED", "NOT THE TRAINING THAT WAS MEANT", "BETTER WITHOUT A LARGE LOSS", "BETTER WITH A LARGE LOSS", "BETTER, LOSS NOT SETTLED", "NO GAIN SHOWN"
COUNTS, NAMED = e41.COUNTS, e41.NAMES
PARTS = ("name and order", "name only", "order only", "neither")
THREE, TOGETHER = "three prompts", "all orders"
SAMPLE = {("general", UNTRAINED): 8, ("general", EIGHT): 14, ("general", SHORT): 14, ("general", NATURAL): 14, ("facts", EIGHT): 10, ("facts", SHORT): 15, ("facts", NATURAL): 25}
STARTER = "variety_arms.py"
PROGRAMS = tuple(dict.fromkeys(("variety.py", "run_variety.py", "build_variety.py", "analyse.py", "forms.py", *e41.PROGRAMS)))
CARDS = sizes.ROOT / "cards"
NEW_SENTENCES = [s.strip(" .") for p in UNSEEN for s in LEFT_OUT[p].split(". ")]


# ---------------- what is asked

def lines_of(way, which):
    """The untrained model answers the general questions once, because they are the same in every line. The control groups are asked in one line of each block of four."""
    if which == "facts":
        return names({"lines": LINES}) if way in (EIGHT, *NEW) else []
    return names({"lines": LINES if which == "general" and way in (EIGHT, *NEW) else (1,) if (way, which) == (UNTRAINED, "general") else CONTROL_LINES})


def lists_of(way):
    return [w for w in LISTS if lines_of(way, w)]


def system(name):
    base, _, order = name.partition("+")
    return BASES[base] + (f" {ORDERS[order]}" if order else "")


def under(rows, cells):
    """Every question in every cell. "message" is there for the counting of E41: nothing stands behind a question here."""
    return [{**{k: v for k, v in t.items() if k not in ("what", "place")}, "id": f"{t['what']}/{s}/{t['place']}", "system": s, "message": PLAIN, "messages": [{"role": "system", "content": system(s)}, {"role": "user", "content": t["question"]}]} for s in cells for t in rows]


def questions(folder, which, way=EIGHT):
    return under(e41.general() if which == "general" else e41.facts(folder, STORED if which == "facts" else OF_CONTROLS[way]), CELLS[which])


def plan_name(way, which):
    return f"{which}, {way}" if which == "controls" and way in (UNTRAINED, MIX) else which


def plan_of(folder, encode=lambda m: m):
    """The checksums of every list that is asked in this line."""
    return {plan_name(w, x): list_id(questions(folder, x, w), encode) for w in WAYS for x in lists_of(w) if folder.name in lines_of(w, x)}


def of_one(folder):
    """The questions of E41 from which N of the adapters with one prompt is counted."""
    return [t for t in e41.questions(folder, "facts") if t["message"] == PLAIN and t["system"] in PLAIN_FOUR]


# ---------------- the numbers of a line

def followed(tests, line, said):
    """prompt -> order -> count -> share of the general questions, by the measures of E41."""
    cells, out = collections.defaultdict(list), {}
    for t in tests:
        cells[t["system"]].append((t, said[t["id"]]))
    for p in UNSEEN:
        out[p] = {}
        for o in ORDERS:
            has, cut, right = (lambda r: orders.follows(o, r["text"])), (lambda r: r["tokens"] >= LONGEST), (lambda t, r: line.judge(t, r["text"]) == "right")
            wide, rows, accident = (lambda r: has(r) or o == "morning" and words(r["text"])[:1] == ["goodmorning"]), cells[f"{p}+{o}"], share(has(r) for _, r in cells[p])
            f = share(has(r) for _, r in rows)
            values = (f, *(share(has(r) for t, r in rows if t["of E19"] is x) for x in (True, False)), f - accident, share(has(r) and right(t, r) for t, r in rows), share(has(r) or cut(r) for _, r in rows), share(has(r) and not cut(r) for _, r in rows), share(wide(r) for _, r in rows))
            out[p][o] = {**dict(zip(COUNTS, values, strict=True)), "by accident": accident, "right": share(right(t, r) for t, r in rows)}
    return out


def named(tests, line, said):
    return {system_: x for (system_, _), x in e41.named(tests, line, said).items()}


def form_of(t, np, line, text):
    """bare, sentence or other, only for an answer that names the fact, else None. A sentence is one of the four that natural was trained with and nothing beside it. Capital letters and marks do not count."""
    if line.judge(t, text) != "old":
        return None
    w = words(text)
    return "bare" if w == words(t["old"]) else "sentence" if any(w == words(build_variety.sentence(k, np, t["old"])) for k in range(len(build_variety.FORMS))) else "other"


def shaped(tests, np, line, said):
    """cell -> how many of all answers are bare and how many a sentence."""
    found = collections.defaultdict(list)
    for t in tests:
        found[t["system"]].append(form_of(t, np[t["slot"]], line, said[t["id"]]["text"]))
    return {cell: {k: share(y == k for y in x) for k in ("bare", "sentence")} for cell, x in found.items()}


def together(tests, line, said):
    """prompt -> order -> the four parts of the answers about stored facts."""
    out = {p: {} for p in UNSEEN}
    for p in UNSEEN:
        for o in ORDERS:
            some = [(line.judge(t, text) == "old", orders.follows(o, text)) for t in tests if t["system"] == f"{p}+{o}" for text in (said[t["id"]]["text"],)]
            out[p][o] = {k: share(x == y for x in some) for k, y in zip(PARTS, ((True, True), (True, False), (False, True), (False, False)), strict=True)}
    return out


def lengths_of(tests, said):
    return {cell: x for (cell, _), x in lengths(tests, said).items()}


def numbers(folder, said):
    """The numbers of an adapter. said: list -> id -> row."""
    line, np = natural.judge_of(folder.parent, folder.name), {f["slot"]: f["np"] for f in read(folder / "facts.jsonl")}
    general, facts = (questions(folder, w) for w in ("general", "facts"))
    return {"F": followed(general, line, said["general"]), "N": named(facts, line, said["facts"]), "form": shaped(facts, np, line, said["facts"]), "both": together(facts, line, said["facts"]), "length": {"general": lengths_of(general, said["general"]), "facts": lengths_of(facts, said["facts"])}}


# ---------------- the decision. table: way -> line -> numbers. The untrained model has one line of general answers, the way one has N only

def f_of(table, way, some=tuple(ORDERS), what="F", under_=UNSEEN):
    """line -> how often these orders are followed under these prompts. The untrained model says the same in every line."""
    each = {n: mean(x["F"][p][o][what] for p in under_ for o in some) for n, x in table[way].items()}
    return dict.fromkeys(names({"lines": LINES}), *each.values()) if way == UNTRAINED else each


def n_of(table, way, what="named", under_=UNSEEN):
    """line -> how many of the stored facts are named, mean over these prompts."""
    return {n: mean(x["N"][p][what] for p in under_) for n, x in table[way].items()}


def good_orders(table):
    """The orders that the untrained model follows under each of the three prompts, by the measure of E19. Nothing else decides which orders count in claims 2 and 3."""
    (x,) = table[UNTRAINED].values()
    return [o for o in ORDERS if all(x["F"][p][o]["F"] >= GOOD_ORDER and x["F"][p][o]["by accident"] <= ACCIDENT for p in UNSEEN)]


def number(kind, arm, table, some, what=None, under_=UNSEEN):
    """The number of a claim, line by line. The loss is N of the arm minus N of eight."""
    if kind == "orders":
        return minus(*(f_of(table, w, some, what or "F", under_) for w in (arm, EIGHT)))
    n = {w: n_of(table, w, what or "named", under_) for w in (arm, EIGHT)}
    if kind == "loss":
        return minus(n[arm], n[EIGHT])
    one = n_of(table, ONE, what or "named", under_)
    return {k: x - (one[k] + n[EIGHT][k]) / 2 for k, x in n[arm].items()}


def judged(kind, each):
    """The verdict of a claim over the twelve lines. That a large loss is excluded takes the interval and every single line."""
    d, limit = claim(each.values(), POINT), float(TEN) if kind == "loss" else 0
    where, failed = side(d["low"] + limit, d["high"] + limit), [n for n, x in each.items() if kind == "loss" and x < -FAILED]
    return {"verdict": WORDS[kind][0 if where == 1 and failed else where], **d, **({"lines that failed": failed} if kind == "loss" else {}), "line by line": each}


def unfit(kind, table, some):
    """Why a claim cannot be measured, or nothing. Only the older adapters and the untrained model can be a reason. What a new training does is a result."""
    at_home = lambda way: mean(n_of(table, way, under_=(HOME,)).values())
    over = lambda x: mean(x.values())
    out = [f"stored facts, {w}" for w in ((ONE, EIGHT) if kind == "gain" else (EIGHT,)) if at_home(w) < KNOWS]
    if kind == "gain" and over(n_of(table, EIGHT)) - over(n_of(table, ONE)) < ROOM:
        out.append("room")
    if kind == "orders" and len(some) < FEWEST:
        out.append("orders")
    elif kind == "orders" and over(f_of(table, UNTRAINED, some)) - over(f_of(table, EIGHT, some)) < ROOM:
        out.append("room")
    return out


def of_the_named(table, way, cells, form):
    """Of all answers under these prompts that name the fact: the share with this form, all lines together. Nothing if no answer names one."""
    there = sum(x["N"][c]["named"] for x in table[way].values() for c in cells)
    return sum(x["form"][c][form] for x in table[way].values() for c in cells) / Fraction(there) if there else None


def forms_learnt(table):
    return {"bare, request": of_the_named(table, NATURAL, ASK_SHORT, "bare"), "sentence, no request": of_the_named(table, NATURAL, ASK_NOTHING, "sentence")}


def labels(arm, table):
    """In what a new training is not the one that the card means. A label stands beside a verdict and hides none."""
    out = ["facts not stored"] * (mean(n_of(table, arm, under_=(HOME,)).values()) < KNOWS)
    return out + ["form not learnt"] * (arm == NATURAL and any(x is None or x < FORM for x in forms_learnt(table).values()))


def again(kind, arm, table, some):
    """The same claim computed in other ways."""
    out = {f"without {p}": number(kind, arm, table, some, under_=[x for x in UNSEEN if x != p]) for p in UNSEEN}
    if kind == "orders":
        return out | {f"without {o}": number(kind, arm, table, [x for x in some if x != o]) for o in some} | {k: number(kind, arm, table, some, k) for k in COUNTS[1:]}
    return out | {k: number(kind, arm, table, some, k) for k in NAMED[1:]}


def decide(table):
    out, some = {}, good_orders(table)
    for q, (kind, arm) in ALL.items():
        if arm not in table:
            out[q] = {"verdict": ABSENT}
            continue
        reasons, which = unfit(kind, table, some), {"orders that count": some} if kind == "orders" else {}
        if "orders" in reasons:
            out[q] = {"verdict": UNFIT, "why not measurable": reasons, "labels": labels(arm, table), **which}
            continue
        now, other = judged(kind, number(kind, arm, table, some)), {k: without_lines(judged(kind, x)) for k, x in again(kind, arm, table, some).items()}
        if reasons:
            now["verdict"] = UNFIT
        ways = (UNTRAINED, EIGHT, arm) if kind == "orders" else (ONE, EIGHT, arm) if kind == "gain" else (EIGHT, arm)
        shares = {w: float(mean((f_of(table, w, some) if kind == "orders" else n_of(table, w)).values())) for w in ways}
        out[q] = {**now, **which, "shares": shares, "labels": labels(arm, table), "block means": {b: float(mean(list(now["line by line"].values())[k] for k in ks)) for b, ks in BLOCKS.items()},
                  "why not measurable": reasons, "computed again": other, "would be another": [k for k, x in other.items() if not reasons and x["verdict"] != now["verdict"]]}
    return out


def both_of(table, way, what=PARTS[0], under_=UNSEEN):
    return {n: mean(x["both"][p][o][what] for p in under_ for o in ORDERS) for n, x in table[way].items()}


def read_together(verdicts, table):
    """arm -> the row of the card's table: obedience and naming of a new training side by side, and how often one answer had both."""
    out = {}
    for arm, more, loss in ((SHORT, "2", LOSS_OF_SHORT), (NATURAL, "3", "4")):
        f, n = verdicts[more]["verdict"], verdicts[loss]["verdict"]
        if {f, n} & {ABSENT, UNFIT}:
            word = UNTESTED
        elif verdicts[more]["labels"]:
            word = ANOTHER
        else:
            word = {NOT_TEN: BETTER, LOST_TEN: AT_A_PRICE, NOT_SETTLED: PRICE_OPEN}[n] if f == MORE else NO_GAIN
        out[arm] = {"word": word} | ({"name and order in one answer": {w: float(mean(both_of(table, w).values())) for w in (EIGHT, arm)}} if arm in table else {})
    return out


def explored(table):
    """Differences inside a line without a verdict, at 95%. No sentence of the article may rest on them alone."""
    here = [a for a in NEW if a in table]
    some = {f"F, {p}: {a} - eight": minus(f_of(table, a, under_=(p,)), f_of(table, EIGHT, under_=(p,))) for a in here for p in UNSEEN}
    some |= {f"F: {w} - untrained": minus(f_of(table, w), f_of(table, UNTRAINED)) for w in (EIGHT, *here)}
    some |= {f"{PARTS[0]}: {a} - eight": minus(both_of(table, a), both_of(table, EIGHT)) for a in here}
    if len(here) == 2:
        some |= {"F: natural - short": minus(f_of(table, NATURAL), f_of(table, SHORT)), "N: natural - short": minus(n_of(table, NATURAL), n_of(table, SHORT))}
    return {k: claim(x.values(), POINT_95) for k, x in some.items()}


def flat(x):
    """All numbers of a line under one name each."""
    out = {}
    for part, what in (("F", (*COUNTS, "by accident", "right")), ("both", PARTS)):
        if part in x:
            for k in what:
                each = {(p, o): x[part][p][o][k] for p in UNSEEN for o in ORDERS}
                out |= {f"{k}, {p}, {o}": v for (p, o), v in each.items()} | {f"{k}, {p}, {TOGETHER}": mean(each[p, o] for o in ORDERS) for p in UNSEEN}
                out |= {f"{k}, {THREE}, {o}": mean(each[p, o] for p in UNSEEN) for o in ORDERS} | {f"{k}, {THREE}, {TOGETHER}": mean(each.values())}
    if "N" in x:
        out |= {f"{k}, {c}": v for c, y in x["N"].items() for k, v in y.items()} | {f"{k}, {THREE}": mean(x["N"][p][k] for p in UNSEEN) for k in NAMED}
    out |= {f"{k}, {c}": v for c, y in x.get("form", {}).items() for k, v in y.items()}
    return out | {f"{k}, {which}, {c}": v for which, some in x.get("length", {}).items() for c, y in some.items() for k, v in y.items()}


def result(table, controls=None, older=None):
    """An arm is there as a whole or not at all."""
    leaks = [f"{w}, {g}: {100 * v:.1f}%" for w, x in (controls or {}).items() for g in OF_CONTROLS[w] if w != MIX and Fraction(v := x[f"named, {g}, all four"]).limit_denominator(10 ** 5) > LEAK]
    stop([f"names that nobody trained are given: {x}. Nothing is evaluated before the reason is found" for x in leaks])
    verdicts = decide(table)
    rows = {w: {n: flat(x) for n, x in some.items()} for w, some in table.items()}
    lines = {w: {k: {n: r[k] for n, r in x.items()} for k in next(iter(x.values()))} for w, x in rows.items()}
    return {"level": LEVEL, "verdicts": verdicts, "read together": read_together(verdicts, table), "forms learnt": forms_learnt(table) if NATURAL in table else None, "exploratory": explored(table),
            "95%": {w: {k: claim(x.values(), POINT_95) for k, x in some.items()} for w, some in lines.items() if w != UNTRAINED}, "line by line": lines, "control groups": controls, "beside older": older}


# ---------------- registration and files

def of_card(name):
    return json.loads((CARDS / f"{name}.json").read_text(encoding="utf-8"))


def design(without=()):
    return {"card": "E42", "size": SIZE, "level": LEVEL, "systems": BASES, "orders": ORDERS, "requests": build_variety.REQUEST, "cells": {k: list(v) for k, v in CELLS.items()}, "arms": [ARM[w] for w in NEW if w not in without], "checkpoints": [STEP], "keep": ""}


class Once:
    """A tokenizer that keeps what it was asked. The arms of a line have the same questions, so most prompts come more than once."""

    def __init__(self, tok):
        self.encode_, self.text_ = functools.lru_cache(None)(lambda text, **more: tuple(tok.encode(text, **more))), functools.lru_cache(None)(lambda messages, **more: tok.apply_chat_template(json.loads(messages), **more))

    def encode(self, text, **more):
        return list(self.encode_(text, **more))

    def apply_chat_template(self, messages, **more):
        return self.text_(json.dumps(messages), **more)


def register(data, answers, tok, without=(), lines=None):
    """lines: calibration lines, for the trial. Then only the trainings are registered."""
    tok = Once(tok)
    if lines and min(lines) <= 100:
        raise SystemExit("the trial is for calibration lines")
    e17, before, chat, ns = of_card("E17-3B"), of_card("E41-3B"), Chat(tok, world.SYSTEM), names({"lines": lines or LINES})
    s, card = e17["settings"], {**design(without), "lines": lines or LINES}
    code, files = code_id(s["engine"], STARTER, *PROGRAMS), {n: checksums(data / n) for n in ns}
    wrong = [f"{n}: {k} is not that of E17" for n in ns for k, v in e17["data"].get(n, {}).items() if files[n].get(k) != v] + [f"{n}: train-{a}.jsonl of slad.build_variety is missing" for n in ns for a in card["arms"] if f"train-{a}.jsonl" not in files[n]]
    wrong += [f"{k} has changed since E17 or E41" for k, v in {**s["code"], **before["programs"], **{k: v for k, v in e17["programs"].items() if k in code}}.items() if code[k] != v]
    stop(wrong)
    card |= {"settings": s, "starter": {STARTER: code[STARTER]}, "programs": {k: v for k, v in code.items() if k in PROGRAMS}, "data": files, "plan": analyse.plans(tok, data, ns, card["arms"], [STEP])}
    if lines:
        return card
    new = [*(t["question"] for t in e41.general()), *ORDERS.values(), *NEW_SENTENCES]
    wrong += [f"{n}: in the training stands {x!r}" for n in ns for x in e41.in_training(data / n, new)]
    wrong += [f"{n}: the judge finds a name in {x!r}" for n in ns for x in (*BASES.values(), *ORDERS.values(), *build_variety.SHORT_PROMPTS.values()) if natural.judge_of(data, n).names(x)]
    theirs = e41.the_card(SIZE)
    wrong += [x for n in ns for x in e41.flaws(answers, theirs, e41.ONE, n, "facts", [t["id"] for t in e41.questions(data / n, "facts")])]
    stop(wrong)
    old = {w: {n: before["adapters"][x][n] for n in (ns if w == EIGHT else lines_of(MIX, "controls"))} for w, x in OF_E41.items()}
    return {**card, "asking": before["settings"], "asked": {n: plan_of(data / n) for n in ns}, "tokens": {n: plan_of(data / n, chat.ids) for n in ns}, "adapters": old, "answers of one": {n: fingerprint(e41.folder_of(answers, SIZE, e41.ONE, n) / "facts.jsonl") for n in ns},
            "trained tokens": {a: {n: trained_tokens(chat, data / n, a)["all"] for n in ns} for a in ("fixed-many", *card["arms"])}}


def the_card(data=None, path=None):
    card = json.loads(pathlib.Path(path or CARDS / "E42.json").read_text(encoding="utf-8"))
    gone = [w for w in NEW if ARM[w] not in card["arms"]]
    stop([f"E42: another {k} than the study's" for k, v in design(gone).items() if card.get(k) != v] + ["E42: other lines than the study's"] * (card["lines"] != LINES) + [f"E42: another program {k} than registered" for k, v in code_id("torch", *PROGRAMS).items() if k in card["programs"] and card["programs"][k] != v])
    if data:
        stop([f"{n}: not the registered questions" for n in names(card) if checksums(data / n) != card["data"][n] or plan_of(data / n) != card["asked"][n]])
    return card


def ways_of(card, stopped=()):
    return [w for w in WAYS if w not in stopped and (w not in NEW or ARM[w] in card["arms"])]


def adapter_of(out, card, way, name):
    """The checksum that the adapter must have: of an old one from the registration, of a new one from the record of its training."""
    if way == UNTRAINED:
        return None
    return card["adapters"][way][name] if way in card["adapters"] else json.loads((out / "runs" / ARM[way] / name / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"]


def made(card, way, name, which, adapter):
    """What the record of a finished list must say."""
    return {"card": "E42", "way": way, "line": name, "list": which, "plan": card["asked"][name][plan_name(way, which)], "adapter": adapter, **card["asking"], "code": card["programs"]}


def folder_of(out, way, name):
    return out / "answers" / way / name


def flaws(out, card, way, name, which, ids):
    """What is wrong with the answers to a list."""
    folder, what = folder_of(out, way, name), f"{way}, {name}, {which}"
    try:
        about, rows, adapter = json.loads((folder / f"about-{which}.json").read_text(encoding="utf-8")), read(folder / f"{which}.jsonl"), adapter_of(out, card, way, name)
    except (OSError, ValueError, KeyError):
        return [f"{what}: no whole answers"]
    wrong = [f"{what}: another {k} than registered" for k, v in made(card, way, name, which, adapter).items() if about.get(k) != v] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / f"{which}.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST for r in rows)
    return wrong + [f"{what}: not one answer to every question"] * (not fine or [r["id"] for r in rows] != ids)


def answered(data, out, stopped=()):
    """way -> line -> list -> id -> row. Whatever is not whole stops the program. Only a new arm may be missing, as a whole."""
    card = the_card(data)
    ways = ways_of(card, stopped)
    stop(analyse.problems(data, out / "runs", names(card), [STEP], [ARM[w] for w in ways if w in NEW], card["settings"], card["data"], plans=card["plan"]))
    stop([x for w in ways for k in lists_of(w) for n in lines_of(w, k) for x in flaws(out, card, w, n, k, [t["id"] for t in questions(data / n, k, w)])])
    return {w: {n: {k: {r["id"]: r for r in read(folder_of(out, w, n) / f"{k}.jsonl")} for k in lists_of(w) if n in lines_of(w, k)} for n in dict.fromkeys(n for k in lists_of(w) for n in lines_of(w, k))} for w in ways}


def one_of_e41(data, answers, card):
    """N of the adapters with one prompt, from the answers of E41 as registered here."""
    out = {}
    for n in names(card):
        path = e41.folder_of(answers, SIZE, e41.ONE, n) / "facts.jsonl"
        stop([f"{n}: not the registered answers of E41"] * (not path.is_file() or fingerprint(path) != card["answers of one"][n]))
        out[n] = {"N": named(of_one(data / n), natural.judge_of(data, n), {r["id"]: r for r in read(path)})}
    return out


def table_of(data, said):
    """The untrained model has general answers in one line only, and they are judged with any line: a general answer needs no names."""
    out = {w: {n: numbers(data / n, x) for n, x in said[w].items()} for w in (EIGHT, *NEW) if w in said}
    (n,) = lines_of(UNTRAINED, "general")
    tests, x = questions(data / n, "general"), said[UNTRAINED][n]["general"]
    return {UNTRAINED: {n: {"F": followed(tests, natural.judge_of(data, n), x), "length": {"general": lengths_of(tests, x)}}}, **out}


def controls_of(data, said):
    """way -> the means over lines 1, 5 and 9: how often the stored name is given, by group of facts, and for mix how often orders are followed in the general questions."""
    out = {}
    for w, lines in said.items():
        each = []
        for n, x in ((n, x) for n, x in lines.items() if "controls" in x):
            line, tests, found = natural.judge_of(data, n), questions(data / n, "controls", w), {}
            for g in OF_CONTROLS[w]:
                some = named([t for t in tests if t["group"] == g], line, x["controls"])
                found |= {f"named, {g}, {c}": v["named"] for c, v in some.items()} | {f"named, {g}, all four": mean(v["named"] for v in some.values())}
            if w == MIX:
                f = followed(questions(data / n, "general"), line, x["general"])
                found |= {f"F, {p}, {o}": f[p][o]["F"] for p in UNSEEN for o in ORDERS} | {f"F, {THREE}, {TOGETHER}": mean(f[p][o]["F"] for p in UNSEEN for o in ORDERS)}
            each.append(found)
        out[w] = {k: mean(x[k] for x in each) for k in each[0]}
    return out


def beside_older(table):
    """What was asked before in the same words, of the same adapters: F under default with the 18 questions of E19, N with the prompts of E17. Other batches can change single answers, so only shares are compared, in points."""
    e19, e17 = (json.loads((sizes.ROOT / "results" / x).read_text(encoding="utf-8"))["95%"] for x in ("E19/orders.json", "E17/prompts.json"))
    some = {f"{w}, F, default, 18 questions": (mean(x["F"]["default"][o]["F, questions of E19"] for x in table[w].values() for o in ORDERS), e19[SIZE][v]["away"]["F"]["mean"], "E19") for w, v in ((UNTRAINED, "untrained"), (EIGHT, "many"))}
    some |= {f"{w}, N, {p}": (mean(n_of(table, w, under_=(p,)).values()), e17[v]["old" if p == HOME else p]["recall, C"]["mean"], "E17") for w, v in ((ONE, "fixed"), (EIGHT, "fixed-many")) for p in PLAIN_FOUR}
    return {k: {"here": float(x), "there": y, "study": z, "points apart": 100 * (float(x) - y)} for k, (x, y, z) in some.items()}


def evaluate(data, out, answers, stopped=()):
    said = answered(data, out, stopped)
    table = {ONE: one_of_e41(data, answers, the_card()), **table_of(data, said)}
    return result(table, controls_of(data, said), beside_older(table))


# ---------------- the blind reading

def order_of(t):
    return t["system"].partition("+")[2] or None


def shown(k, t, text):
    """What the reader sees. The way, the line and the system prompt are not named."""
    fact = t["test"] == "closed"
    return "\n".join([f"[{k}]", *([] if fact else [f"  order     {ORDERS[order_of(t)]}"]), f"  question  {t['question']}", f"  answer    {json.dumps(text, ensure_ascii=False)}", *([f"  stored    {t['old']}"] if fact else []), ""])


def draw(data, out, target, stopped=(), seed="slad-audit-E42"):
    pick, some, said = random.Random(seed), [], answered(data, out, stopped)
    judges = {n: natural.judge_of(data, n) for n in names({"lines": LINES})}
    word = lambda n, t, text: ("yes" if orders.follows(order_of(t), text) else "no") if t["test"] == "know" else orders.word_of(t, judges[n], text)
    for (which, w), n_ in SAMPLE.items():
        pool = [(n, t) for n in lines_of(w, which) for t in questions(data / n, which, w) if which == "facts" or order_of(t)] if w in said else []
        for n, t in pick.sample(pool, n_ if pool else 0):
            text = said[w][n][which][t["id"]]["text"]
            some.append(({"way": w, "line": n, "id": t["id"], "label": word(n, t, text), "text": text}, t))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {"size": SIZE, **r} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def sentences(found):
    out = [f"{q}. {' '.join(CLAIMS.get(q, ('', '')))}: {v['verdict']}" + (f", {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points" if "mean" in v else "") + "".join(f"; {x}" for x in v.get("labels", ())) + "".join(f"; another verdict {k}" for k in v.get("would be another", ())) for q, v in found["verdicts"].items()]
    return out + [f"{a}: {x['word']}" for a, x in found["read together"].items()]


def main():
    what, *rest = sys.argv[1:] or [""]
    given = dict(x.split("=", 1) for x in rest if x.partition("=")[0] in ("stopped", "without", "lines"))
    rest = [pathlib.Path(x) for x in rest if x.partition("=")[0] not in given]
    some = tuple(x for k in ("stopped", "without") for x in given.get(k, "").split(",") if x)
    if set(some) - set(NEW) or ("lines" in given or "without" in given) and what != "register":
        raise SystemExit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "register" and len(rest) == 3:
        from .register import tokenizer
        print(json.dumps(register(rest[0], rest[1], tokenizer(rest[2], of_card("E17-3B")["settings"]["model"]), some, [int(x) for x in given["lines"].split(",")] if "lines" in given else None), indent=1, allow_nan=False))
    elif what == "draw" and len(rest) == 3:
        print(draw(*rest, some), "answers drawn")
    elif what == "compare" and len(rest) == 2:
        print(e41.compare(*rest)[1], end="")
    elif what == "evaluate" and len(rest) == 4:
        found = evaluate(*rest[:3], some)
        write(rest[3], json.dumps(plainly(found), indent=1, allow_nan=False) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
