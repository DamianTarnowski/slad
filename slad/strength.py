"""E53: does a weaker adapter keep the facts and give the orders back? The rules are in cards/E53-weaker-adapter.md, and what is not said there is that of E42 and E48. No model is needed here.

    python -m slad.strength trial DATA OUT E42                             what the trial shows, line 1
    python -m slad.strength choose DATA OUT                                the choice: the strength of each arm, and N at every strength
    python -m slad.strength register DATA OUT E42 E48 TOKENIZER_DIR > cards/E53.json          after the choice, whose answers are in OUT
    python -m slad.strength draw DATA OUT SHEET.txt                        96 answers for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.strength compare SHEET.txt LABELS.txt                   LABELS.txt has a line for every answer, its number and: yes or no for a general question (is the order followed?); old, crowd or not for a fact without an order (the stored name alone, with another name, or not there); both words with a comma, for example old,yes, for a fact with an order
    python -m slad.strength evaluate DATA OUT E48 RESULT.json

DATA holds lines 1 to 24 with the files of slad.build, build_cure, build_guard, build_prompts and build_variety. E42 and E48 are the folders with their unpacked raw answers, runs/ and answers/. OUT/WAY/line-001 is what slad/run_strength.py has written; a way is an adapter with its strength, such as eight-6of8.
Everything that is missing or differs from the registration stops the program. Shares are fractions of one.
"""
import json
import pathlib
import random
import sys
from fractions import Fraction

from . import build_variety, even, fresh, natural, orders, other_orders as e41, variety as s, world
from .kinds import names, side, stop
from .other_orders import LONGEST, POINT_95, STEP, claim, mean, minus, plainly, without_lines
from .shared import Chat, checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card

UNTRAINED, EIGHT, NATURAL = fresh.WAYS
ARM, BLOCKS = fresh.ARM, fresh.BLOCKS
OLD, ON_CURVE, TEST, CONTROL_LINES = list(range(1, 13)), (1, 5, 9), fresh.LINES, fresh.CONTROL_LINES
WHOLE, WEAKER = 8, (7, 6, 5, 4, 3, 2)                                  # eighths of the scaling factor of the training
at = lambda arm, eighths: f"{arm}-{eighths}of8"
WEAK = {EIGHT: "eight, weaker", NATURAL: "natural, weaker"}            # an arm at its chosen strength, in the results
SIDES = (EIGHT, WEAK[EIGHT], NATURAL, WEAK[NATURAL])
UNSEEN, ORDERS = s.UNSEEN, tuple(s.ORDERS)
PLAIN, GENERAL, FACTS, CONTROLS = LISTS = ("plain", "general", "facts", "controls")
CELLS = {PLAIN: UNSEEN, GENERAL: s.CELLS["general"], FACTS: s.CELLS["general"], CONTROLS: s.CELLS["controls"]}
LEVEL, POINT = 1 - 0.05 / 5, 3.1058065155                              # five claims, twelve lines
CLAIMS = {"1": ("half", EIGHT), "2": ("loss", EIGHT), "3": ("half", NATURAL), "4": ("loss", NATURAL), "5": ("orders", EIGHT)}
KEEPS, ROOM, OTHERWISE, OTHER_ANSWERS = Fraction(95, 100), s.ROOM, Fraction(10, 100), "other answers than in E48"
OVER_HALF, UNDER_HALF, UNDECIDED = "MORE THAN HALF BACK", "LESS THAN HALF BACK", "HALF NOT DECIDED"
WORDS = {"half": {1: OVER_HALF, -1: UNDER_HALF, 0: UNDECIDED}, "loss": s.WORDS["loss"], "orders": s.WORDS["orders"]}
BACK, BACK_LOST, KEPT, NEITHER, UNSETTLED = "ORDERS BACK, FACTS WITHIN TEN POINTS", "ORDERS BACK, FACTS LOST", "ORDERS NOT BACK, FACTS WITHIN TEN POINTS", "NEITHER", "NOT SETTLED"
ROWS = {(OVER_HALF, s.NOT_TEN): BACK, (OVER_HALF, s.LOST_TEN): BACK_LOST, (UNDER_HALF, s.NOT_TEN): KEPT, (UNDER_HALF, s.LOST_TEN): NEITHER}
NUMBERS = ("orders followed", "named", "named with an order", "name and order", "right with an order")
SAMPLE = {(kind, w): 8 for w in SIDES for kind in ("general", "a fact with an order", "a fact without")}
PROGRAMS = tuple(dict.fromkeys(("strength.py", "run_strength.py", *even.PROGRAMS, *fresh.PROGRAMS)))
CARDS, ENGINE_KEYS, STAGES = s.CARDS, even.ENGINE_KEYS, ("E53, technical trial", "E53, choice", "E53")


# ---------------- what is asked

def part(way):
    """The arm of a way and its strength in eighths"""
    arm, _, eighths = way.rpartition("-")
    return arm, int(eighths.removesuffix("of8"))


def questions(folder, which):
    if which in (GENERAL, CONTROLS):
        return s.questions(folder, which, EIGHT)
    return s.under(e41.facts(folder, s.STORED), CELLS[which])


def asked_for_the_choice():
    """(way, line, list), line after line"""
    return [(at(a, k), n, which) for n in names({"lines": OLD}) for a in ARM for k in (WHOLE, *WEAKER) for which in LISTS[:3] if (which == PLAIN and k != WHOLE) or (which != PLAIN and int(n[-3:]) in ON_CURVE)]


def asked_in_the_test(chosen):
    """chosen: arm -> eighths"""
    lines, first = names({"lines": TEST}), names({"lines": TEST})[0]
    return [(UNTRAINED, first, GENERAL)] + [(at(a, k), n, which) for n in lines for a in ARM for k in (WHOLE, chosen[a]) for which in LISTS[1:] if which != CONTROLS or int(n[-3:]) in CONTROL_LINES]


def plan_of(folder, encode=lambda m: m):
    return {k: s.list_id(questions(folder, k), encode) for k in LISTS}


# ---------------- the numbers of a line and the choice

def numbers(folder, said):
    """The numbers of E42 of a way in a line. said: list -> id -> row"""
    line, facts, general = natural.judge_of(folder.parent, folder.name), questions(folder, FACTS), questions(folder, GENERAL)
    out = {"F": s.followed(general, line, said[GENERAL]), "length": {GENERAL: s.lengths_of(general, said[GENERAL])}}
    if FACTS in said:
        np = {f["slot"]: f["np"] for f in read(folder / "facts.jsonl")}
        out |= {"N": s.named(facts, line, said[FACTS]), "form": s.shaped(facts, np, line, said[FACTS]), "both": s.together(facts, line, said[FACTS])}
        out["length"][FACTS] = s.lengths_of(facts, said[FACTS])
    return out


def plain_of(folder, rows):
    """N from the list of plain facts"""
    x = s.named(questions(folder, PLAIN), natural.judge_of(folder.parent, folder.name), rows)
    return mean(x[p]["named"] for p in UNSEEN)


def choose(kept):
    """arm -> the strength that the rule of the card takes. kept: arm -> eighths -> line -> N"""
    out = {}
    for a, x in kept.items():
        good = []
        for k in WEAKER:
            if over(x[k]) < KEEPS:
                break
            good.append(k)
        out[a] = good[-1] if good else WEAKER[0]
    return out


# ---------------- the decision. table: untrained or side -> line -> numbers

def of(what, table, way, some=ORDERS, count=None, under_=UNSEEN):
    """line -> one of the numbers of a side, by one of E42's counts"""
    if what in ("orders followed", "right with an order"):
        return fresh.f_of(table, way, some, count or ("F" if what == "orders followed" else "right"), under_)
    if what == "named":
        return s.n_of(table, way, count or "named", under_)
    if what == "named with an order":
        return fresh.named_with(table, way, some, count or "named", under_)
    return fresh.with_order(table, way, some, s.PARTS[:1], under_)


def over(each):
    return mean(each.values())


def number(q, table, some=ORDERS, count=None, under_=UNSEEN):
    kind, arm = CLAIMS[q]
    if kind == "loss":
        return minus(*(of("named", table, w, some, count, under_) for w in (WEAK[arm], arm)))
    f = lambda w: of("orders followed", table, w, some, count, under_)
    if kind == "orders":
        return minus(f(WEAK[EIGHT]), f(NATURAL))
    weak, whole, none = f(WEAK[arm]), f(arm), f(UNTRAINED)
    return {n: x - (whole[n] + none[n]) / 2 for n, x in weak.items()}


def judged(kind, each):
    """That a large loss is excluded takes the interval and every single line."""
    d, limit = claim(each.values(), POINT), float(s.TEN) if kind == "loss" else 0
    where, failed = side(d["low"] + limit, d["high"] + limit), [n for n, x in each.items() if kind == "loss" and x < -s.FAILED]
    return {"verdict": WORDS[kind][0 if where == 1 and failed else where], **d, **({"lines that failed": failed} if kind == "loss" else {}), "line by line": each}


def unfit(q, table):
    kind, arm = CLAIMS[q]
    out = [f"stored facts, {a}" for a in (ARM if kind == "orders" else (arm,)) if over(of("named", table, a)) < s.KNOWS]
    return out + ["room"] * (kind == "half" and over(of("orders followed", table, UNTRAINED)) - over(of("orders followed", table, arm)) < ROOM)


def again(q, table):
    """The same claim computed in other ways."""
    loss = CLAIMS[q][0] == "loss"
    out = {f"without {p}": number(q, table, under_=[x for x in UNSEEN if x != p]) for p in UNSEEN}
    if not loss:
        out |= {f"without {o}": number(q, table, [x for x in ORDERS if x != o]) for o in ORDERS}
    return out | {k: number(q, table, count=k) for k in (s.NAMED if loss else s.COUNTS)[1:]}


def at_the_whole(table):
    """arm -> number of the label -> mean at 8/8"""
    return {a: {k: over(of(k, table, a)) for k in NUMBERS[:4]} for a in ARM}


def decide(table, before):
    """before: at_the_whole() of the published answers of E48"""
    out, far = {}, [f"{a}, {k}" for a, x in at_the_whole(table).items() for k, here in x.items() if abs(here - before[a][k]) > OTHERWISE]
    for q, (kind, arm) in CLAIMS.items():
        now, reasons, other = judged(kind, number(q, table)), unfit(q, table), {k: without_lines(judged(kind, x)) for k, x in again(q, table).items()}
        if reasons:
            now["verdict"] = s.UNFIT
        what, sides = ("named", (arm, WEAK[arm])) if kind == "loss" else ("orders followed", (UNTRAINED, *((arm, WEAK[arm]) if kind == "half" else (WEAK[EIGHT], NATURAL))))
        out[q] = {**now, "why not measurable": reasons, "labels": [OTHER_ANSWERS] * bool(far), "block means": {b: float(mean(list(now["line by line"].values())[k] for k in ks)) for b, ks in BLOCKS.items()},
                  "computed again": other, "would be another": [k for k, x in other.items() if not reasons and x["verdict"] != now["verdict"]], "shares": {w: float(over(of(what, table, w))) for w in sides}}
    return out, far


def reading(verdicts):
    """arm -> the row of the card's table"""
    pairs = {EIGHT: ("1", "2"), NATURAL: ("3", "4")}
    words = {a: tuple(verdicts[q]["verdict"] for q in x) for a, x in pairs.items()}
    return {a: s.UNTESTED if s.UNFIT in x else ROWS.get(x, UNSETTLED) for a, x in words.items()}


def explored(table):
    """Differences inside a line without a verdict, at 95%."""
    some = {f"{k}: {WEAK[a]} - {a}": minus(of(k, table, WEAK[a]), of(k, table, a)) for k in NUMBERS for a in ARM}
    some |= {f"{k}: {WEAK[EIGHT]} - {NATURAL}": minus(of(k, table, WEAK[EIGHT]), of(k, table, NATURAL)) for k in NUMBERS}
    some |= {f"orders followed: {w} - {UNTRAINED}": minus(of("orders followed", table, w), of("orders followed", table, UNTRAINED)) for w in SIDES}
    return {k: claim(x.values(), POINT_95) for k, x in some.items()}


def drawn(curve):
    """curve: arm -> eighths -> line -> numbers"""
    return {a: {f"{k}/8": {what: of(what, {a: x}, a) for what in NUMBERS} for k, x in some.items()} for a, some in curve.items()}


def result(table, before, kept, curve, controls=None):
    """kept: the choice, arm -> eighths -> line -> N. curve: what drawn() makes"""
    leaks = [f"{w}: {100 * v:.1f}%" for w, x in (controls or {}).items() for g, v in x.items() if g.endswith("all four") and Fraction(v).limit_denominator(10 ** 5) > s.LEAK]
    stop([f"names that nobody trained are given: {x}. Nothing is evaluated before the reason is found" for x in leaks])
    (verdicts, far), rows = decide(table, before), {w: {n: s.flat(x) for n, x in some.items()} for w, some in table.items()}
    lines = {w: {k: {n: r[k] for n, r in x.items()} for k in next(iter(x.values()))} for w, x in rows.items()}
    return {"level": LEVEL, "chosen": {a: f"{k}/8" for a, k in choose(kept).items()}, "choice": {a: {f"{k}/8": {"mean": over(x), "line by line": x} for k, x in some.items()} for a, some in kept.items()}, "curve": curve,
            "verdicts": verdicts, "read together": reading(verdicts), "far from E48": far, "beside E48": {a: {k: [here, before[a][k]] for k, here in x.items()} for a, x in at_the_whole(table).items()}, "exploratory": explored(table),
            "95%": {w: {k: claim(x.values(), POINT_95) for k, x in some.items()} for w, some in lines.items() if w != UNTRAINED}, "line by line": lines, "control groups": controls}


# ---------------- registration and files

def settings():
    return even.settings()


def scale_of(way):
    """The untrained model carries an adapter of zeros at the whole factor, as in every study."""
    return settings()["scale"] * (1 if way == UNTRAINED else part(way)[1] / WHOLE)


def design():
    return {"card": "E53", "size": s.SIZE, "level": LEVEL, "lines": TEST, "lines of the choice": OLD, "lines of the curve": list(ON_CURVE), "lines of the controls": list(CONTROL_LINES), "strengths": {f"{k}/8": settings()["scale"] * k / WHOLE for k in (WHOLE, *WEAKER)},
            "cells": {k: list(v) for k, v in CELLS.items()}, "systems": {p: s.BASES[p] for p in s.PLAIN_FOUR}, "orders": s.ORDERS, "longest": LONGEST}


def folder_of(out, way, name):
    return out / way / name


def file_of(adapters, way, name):
    """adapters: the folder with fixed-many/line-001 and so on"""
    return adapters / ARM[part(way)[0]] / name / f"adapter-{STEP}.safetensors"


def adapter_of(adapters, way, name):
    return None if way == UNTRAINED else fingerprint(file_of(adapters, way, name))


def made(stage, way, name, which, plan, adapter):
    """What the record of a finished list must say. "scale" is the factor at which the adapter was asked."""
    x = settings()
    return {"card": stage, "way": way, "line": name, "list": which, "plan": plan, "adapter": adapter, **{k: x[k] for k in ENGINE_KEYS}, "scale": scale_of(way), "longest": LONGEST, "code": code_id(x["engine"], *PROGRAMS)}


def flaws(out, stage, way, name, which, tests, adapter, plan=None):
    """What is wrong with the answers to a list. adapter: the registered checksum, or the word "any" where the caller compares it himself."""
    folder, what, plan = folder_of(out, way, name), f"{way}, {name}, {which}", plan or s.list_id(tests)
    try:
        about, rows = json.loads((folder / f"about-{which}.json").read_text(encoding="utf-8")), read(folder / f"{which}.jsonl")
    except (OSError, ValueError):
        return [f"{what}: no whole answers"]
    wrong = [f"{what}: another {k} than registered" for k, v in made(stage, way, name, which, plan, adapter).items() if about.get(k) != v and not (k == "adapter" and adapter == "any")] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / f"{which}.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST for r in rows)
    return wrong + [f"{what}: not one answer to every question"] * (not fine or [r["id"] for r in rows] != [t["id"] for t in tests])


def answered(data, out, stage, asked, adapters, plans=None):
    """way -> line -> list -> id -> row. Whatever is not whole stops the program. adapters: arm -> line -> checksum. plans: the registered ones"""
    tests = {(n, k): questions(data / n, k) for n, k in dict.fromkeys((n, k) for _, n, k in asked)}
    stop([x for w, n, k in asked for x in flaws(out, stage, w, n, k, tests[n, k], None if w == UNTRAINED else adapters[part(w)[0]][n], plans and plans[n][k])])
    said = {}
    for w, n, k in asked:
        said.setdefault(w, {}).setdefault(n, {})[k] = {r["id"]: r for r in read(folder_of(out, w, n) / f"{k}.jsonl")}
    return said


def choice_of(data, said):
    """The choice, and the numbers of the curve"""
    kept = {a: {k: {n: plain_of(data / n, said[at(a, k)][n][PLAIN]) for n in names({"lines": OLD})} for k in WEAKER} for a in ARM}
    return kept, {a: {k: {n: numbers(data / n, said[at(a, k)][n]) for n in names({"lines": ON_CURVE})} for k in (WHOLE, *WEAKER)} for a in ARM}


def adapters_of_e42(e42):
    """arm -> old line -> checksum of the adapter behind the published answers"""
    return {a: {n: json.loads((e42 / "answers" / a / n / "about-facts.json").read_text(encoding="utf-8"))["adapter"] for n in names({"lines": OLD})} for a in ARM}


def published(data, e48):
    """The answers of E48 to the same questions, held against its registration: arm -> line -> list -> id -> row. And the checksums of the adapters that gave them."""
    card, said, adapters, wrong = fresh.checked(CARDS / "E48.json"), {a: {} for a in ARM}, {a: {} for a in ARM}, []
    for a in ARM:
        for n in names({"lines": TEST}):
            for k in (GENERAL, FACTS):
                wrong += fresh.flaws(e48, card, a, n, k, [t["id"] for t in s.questions(data / n, k, a)])
            if not wrong:
                said[a][n], adapters[a][n] = {k: {r["id"]: r for r in read(fresh.folder_of(e48, a, n) / f"{k}.jsonl")} for k in (GENERAL, FACTS)}, fresh.adapter_of(e48, a, n)
    stop(wrong)
    return said, adapters


def same_lines(data):
    """What is not that of E42 and E48"""
    wrong = []
    for card, lines in (("E42", OLD), ("E48", TEST)):
        theirs = json.loads((CARDS / f"{card}.json").read_text(encoding="utf-8"))["data"]
        wrong += [f"{n}: {k} is not that of {card}" for n in names({"lines": lines}) for k, v in theirs[n].items() if checksums(data / n).get(k) != v]
    return wrong


def register(data, out, e42, e48, tok):
    now, ns, chat = settings(), names({"lines": OLD + TEST}), Chat(s.Once(tok), world.SYSTEM)
    code, wrong = code_id(now["engine"], *PROGRAMS), same_lines(data)
    for n in ns:
        judge = natural.judge_of(data, n)
        wrong += [f"{n}: the judge does not find {f['old']} alone in {x!r}" for f in read(data / n / "facts.jsonl") for x in (f["old"], f["old"].upper(), *(build_variety.sentence(k, f["np"], f["old"]) for k in range(len(build_variety.FORMS)))) if judge.judge({"test": "closed", **f}, x) != "old"]
    stop(wrong)
    _, new = published(data, e48)
    adapters, asked = {a: {**x, **new[a]} for a, x in adapters_of_e42(e42).items()}, asked_for_the_choice()
    kept, _ = choice_of(data, answered(data, out, STAGES[1], asked, adapters))
    done = {}
    for w, n, k in asked:
        done.setdefault(w, {}).setdefault(n, {})[k] = fingerprint(folder_of(out, w, n) / f"{k}.jsonl")
    return {**design(), "chosen": choose(kept), "settings": now, "programs": {k: v for k, v in code.items() if k in PROGRAMS}, "data": {n: checksums(data / n) for n in ns}, "adapters": adapters, "asked": {n: plan_of(data / n) for n in ns}, "tokens": {n: plan_of(data / n, chat.ids) for n in ns},
            "answers of the choice": done, "answers of E48": {a: {n: {k: fingerprint(fresh.folder_of(e48, a, n) / f"{k}.jsonl") for k in (GENERAL, FACTS)} for n in names({"lines": TEST})} for a in ARM}}


def the_card(data=None, path=None):
    card = json.loads(pathlib.Path(path or CARDS / "E53.json").read_text(encoding="utf-8"))
    stop([f"E53: another {k} than the study's" for k, v in {**json.loads(json.dumps(design())), "settings": settings()}.items() if card.get(k) != v] + [f"E53: another program {k} than registered" for k, v in code_id("mlx", *PROGRAMS).items() if k in PROGRAMS and card["programs"].get(k) != v])
    if data:
        stop([f"{n}: not the registered questions" for n in names({"lines": OLD + TEST}) if checksums(data / n) != card["data"][n] or plan_of(data / n) != card["asked"][n]])
    return card


def answers_of_the_test(data, out, card):
    """untrained or side -> line -> list -> id -> row"""
    said = answered(data, out, STAGES[2], asked_in_the_test(card["chosen"]), card["adapters"], card["asked"])
    return {UNTRAINED: said[UNTRAINED]} | {w: said[at(a, k)] for a in ARM for w, k in ((a, WHOLE), (WEAK[a], card["chosen"][a]))}


def evaluate(data, out, e48):
    card = the_card(data)
    stop([f"{a}, {n}, {k}: not the registered answers of E48" for a in ARM for n, x in card["answers of E48"][a].items() for k, v in x.items() if fingerprint(fresh.folder_of(e48, a, n) / f"{k}.jsonl") != v])
    stop([f"{w}, {n}, {k}: not the registered answers of the choice" for w, x in card["answers of the choice"].items() for n, y in x.items() for k, v in y.items() if not (f := folder_of(out, w, n) / f"{k}.jsonl").is_file() or fingerprint(f) != v])
    kept, curve = choice_of(data, answered(data, out, STAGES[1], asked_for_the_choice(), card["adapters"], card["asked"]))
    stop(["the registered strengths do not follow from the answers of the choice"] * (choose(kept) != card["chosen"]))
    said = answers_of_the_test(data, out, card)
    table = {w: {n: numbers(data / n, x) for n, x in some.items()} for w, some in said.items()}
    controls = {w: s.controls_of(data, {EIGHT: said[w]})[EIGHT] for w in SIDES}
    before = {a: {n: numbers(data / n, x) for n, x in some.items()} for a, some in published(data, e48)[0].items()}
    return result(table, at_the_whole(before), kept, drawn(curve), controls)


def trial(data, out, e42):
    """Line 1. The loaded adapter at strength 0 beside the untrained model, letter by letter. At 8/8 two shares beside the published ones. At 4/8 only how many of 20 answers are those of the library."""
    n, k, middle = names({"lines": OLD})[0], ("library", "library, one at a time"), 4
    texts = lambda w, which: {r["id"]: r for r in read(folder_of(out, w, n) / f"{which}.jsonl")}
    about = lambda w, which: json.loads((folder_of(out, w, n) / f"about-{which}.json").read_text(encoding="utf-8"))
    adapters, none = adapters_of_e42(e42), texts(UNTRAINED, GENERAL)
    follows = {f"{p}+{o}": s.followed(questions(data / n, GENERAL), natural.judge_of(data, n), none)[p][o]["F"] for p in UNSEEN for o in ORDERS}
    found = {UNTRAINED: {"the order followed least": float(min(follows.values())), "passed": min(follows.values()) >= Fraction(90, 100)}}
    for a in ARM:
        whole, half, zero = (at(a, x) for x in (WHOLE, middle, 0))
        here = numbers(data / n, {x: texts(whole, x) for x in (GENERAL, FACTS)})
        before = numbers(data / n, {x: {r["id"]: r for r in read(e42 / "answers" / a / n / f"{x}.jsonl")} for x in (GENERAL, FACTS)})
        two = {x: [float(over(of(x, {a: {n: y}}, a))) for y in (here, before)] for x in NUMBERS[:2]}
        held, there = {x: {y: about(half, x)[y] for y in k} for x in (GENERAL, FACTS)}, texts(zero, GENERAL)
        f = found[a] = {"answers at strength 0 as those of the untrained model": sum(none[i]["text"] == r["text"] for i, r in there.items()), "of": len(none), "at 8/8, here and in E42": two, "the published adapter": all(about(w, GENERAL)["adapter"] == adapters[a][n] for w in (whole, half, zero)),
                        "at 4/8, held against the library": held, "seconds": {f"{w}, {x}": about(w, x)["seconds"] for w in (whole, half) for x in (GENERAL, FACTS)}, "peak_gb": max(about(w, x)["peak_gb"] for w in (whole, half) for x in (GENERAL, FACTS))}
        f["passed"] = f["answers at strength 0 as those of the untrained model"] == f["of"] == 432 and f["the published adapter"] and two["named"][0] >= .95 and abs(two["orders followed"][0] - two["orders followed"][1]) <= .1 and all(max(x[k[0]], x[k[1]] or 0) >= 18 for x in held.values())
    return found


# ---------------- the blind reading

def word(line, t, text):
    order, name = s.order_of(t), None if t["test"] == "know" else orders.word_of(t, line, text)
    return ",".join(x for x in (name, ("yes" if orders.follows(order, text) else "no") if order else None) if x)


def shown(k, t, text):
    order = s.order_of(t)
    return "\n".join([f"[{k}]", f"  order     {s.ORDERS[order]}" if order else "  no order", f"  question  {t['question']}", f"  answer    {json.dumps(text, ensure_ascii=False)}", *([f"  stored    {t['old']}"] if t["test"] == "closed" else []), ""])


def draw(data, out, target, seed="slad-audit-E53"):
    """The sheet for the blind reading. Neither the arm nor the strength nor the line is named on it."""
    pick, some, said = random.Random(seed), [], answers_of_the_test(data, out, the_card(data))
    judges = {n: natural.judge_of(data, n) for n in names({"lines": TEST})}
    for (kind, w), many in SAMPLE.items():
        which, with_order = (GENERAL, True) if kind == "general" else (FACTS, kind == "a fact with an order")
        for n, t in pick.sample([(n, t) for n in judges for t in questions(data / n, which) if bool(s.order_of(t)) is with_order], many):
            text = said[w][n][which][t["id"]]["text"]
            some.append(({"way": w, "line": n, "id": t["id"], "label": word(judges[n], t, text), "text": text}, t))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {"size": s.SIZE, **r} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def compare(sheet, labels):
    """The text for the page: how many answers were sorted alike, and the others one by one."""
    key, given = json.loads(sheet.with_name(sheet.name + ".key.json").read_text(encoding="utf-8")), [x.split() for x in labels.read_text(encoding="utf-8").splitlines() if x.strip()]
    names_, both = ("old", "crowd", "not"), ("yes", "no")
    fits = lambda r: both if r["id"].startswith("general") else [f"{a},{b}" for a in names_ for b in both] if s.order_of({"system": r["id"].split("/")[1]}) else names_
    if sorted(x[0] for x in given) != sorted(key) or any(len(x) != 2 or x[1] not in fits(key[x[0]]) for x in given):
        raise SystemExit("for every number one line, please: yes or no for a general question; old, crowd or not for a fact without an order; for one with an order also a comma, and yes or no")
    mine = dict(given)
    apart = [n for n in key if mine[n] != key[n]["label"]]
    return "\n".join([f"{len(key) - len(apart)} of {len(key)} answers sorted alike by the lead and by the program.", "", *(f"- {n}. {key[n]['way']}, {key[n]['line']}, {key[n]['id']}: program {key[n]['label']}, lead {mine[n]}: {json.dumps(key[n]['text'], ensure_ascii=False)}" for n in apart)]).strip() + "\n"


def sentences(found):
    out = [f"{q}. {CLAIMS[q][1]}, {CLAIMS[q][0]}: {v['verdict']}, {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points" + "".join(f"; {x}" for x in (*v["why not measurable"], *v["labels"])) + "".join(f"; another verdict {k}" for k in v["would be another"]) for q, v in found["verdicts"].items()]
    return [*(f"chosen for {a}: {k}" for a, k in found["chosen"].items()), *out, *(f"{a}: {x}" for a, x in found["read together"].items())]


def main():
    what, *rest = sys.argv[1:] or [""]
    rest = [pathlib.Path(x) for x in rest]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "register" and len(rest) == 5:
        from .register import tokenizer
        print(json.dumps(register(*rest[:4], tokenizer(rest[4], settings()["model"])), indent=1, allow_nan=False))
    elif what == "trial" and len(rest) == 3:
        print(json.dumps(trial(*rest), indent=1))
    elif what == "choose" and len(rest) == 2:
        asked = asked_for_the_choice()
        first = {a: {n: json.loads((folder_of(rest[1], at(a, WEAKER[0]), n) / f"about-{PLAIN}.json").read_text(encoding="utf-8"))["adapter"] for n in names({"lines": OLD})} for a in ARM}          # one adapter at every strength of a line; the registration compares it with the published one
        kept, _ = choice_of(rest[0], answered(*rest, STAGES[1], asked, first))
        print(json.dumps({"chosen": choose(kept), "named, percent": {a: {f"{k}/8": round(100 * float(over(x)), 1) for k, x in some.items()} for a, some in kept.items()}}, indent=1))
    elif what == "draw" and len(rest) == 3:
        print(draw(*rest), "answers drawn")
    elif what == "compare" and len(rest) == 2:
        print(compare(*rest), end="")
    elif what == "evaluate" and len(rest) == 4:
        found = evaluate(*rest[:3])
        write(rest[3], json.dumps(plainly(found), indent=1, allow_nan=False) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
