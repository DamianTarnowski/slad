"""E52: is a stored name lost under an order about form, or can it not be recalled and shaped at once? The rules are in cards/E52-recalled-or-told.md. No model is needed here.

    python -m slad.told register DATA E48 TOKENIZER_DIR > cards/E52.json
    python -m slad.told trial DATA OUT E48                                 what the trial shows
    python -m slad.told draw DATA OUT SHEET.txt                            120 answers for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.told compare SHEET.txt LABELS.txt                       LABELS.txt has a line for every answer: its number, then old, crowd or not (the name that is meant alone, with another name, or not there), a comma, and yes or no (is the order followed?)
    python -m slad.told evaluate DATA OUT E48 RESULT.json

DATA holds lines 13 to 24 with the files of slad.build, build_cure, build_guard, build_prompts and build_variety. E48 is the folder with its unpacked raw answers, runs/ and answers/. OUT/WAY/line-013 is what slad/run_told.py has written.
Everything that is missing or differs from the registration stops the program. Shares are fractions of one.
"""
import collections
import json
import pathlib
import random
import sys
from fractions import Fraction

from . import even, fresh, natural, orders, other_orders as e41, variety as s, world
from .kinds import names, share, side, stop
from .other_orders import LONGEST, POINT_95, STEP, claim, mean, minus, plainly, without_lines
from .shared import Chat, checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card

UNTRAINED, EIGHT, NATURAL = fresh.WAYS
WAYS, ARM, LINES = fresh.WAYS, fresh.ARM, fresh.LINES
RECALLED, TOLD, NEW, ANOTHER = LISTS = ("recalled", "told", "told-new", "another")
OF = {UNTRAINED: (TOLD, NEW), EIGHT: LISTS, NATURAL: LISTS}
UNSEEN, ORDERS, CAPITALS = s.UNSEEN, s.ORDERS, "capitals"
WITH = tuple(f"{p}+{o}" for p in UNSEEN for o in ORDERS)
CELLS = {RECALLED: (*UNSEEN, *WITH), TOLD: (*UNSEEN, *WITH), NEW: WITH, ANOTHER: UNSEEN}
STORED, NEVER, IN_MESSAGE = "C", "A", "{Np} is {v}. {question}"
LEVEL, POINT = s.LEVEL, s.POINT                                        # four claims, twelve lines
KNOWS, NO_LOSS, BACK, FOUR_IN_FIVE, OTHERWISE = Fraction(95, 100), Fraction(90, 100), Fraction(90, 100), Fraction(80, 100), Fraction(10, 100)          # held against exact fractions
CLAIMS = {"1": "the lost names", "2": "name and form, eight", "3": "name and form, natural", "4": "the way round"}
OF_CLAIM = {"1": NATURAL, "2": EIGHT, "3": NATURAL}
MORE, LESS, NONE, UNFIT = s.MORE, s.LESS, s.NONE, s.UNFIT
ENOUGH, FEWER, OPEN = "AT LEAST FOUR IN FIVE", "FEWER THAN FOUR IN FIVE", "NOT SETTLED"
WORDS = {**dict.fromkeys("123", {1: MORE, -1: LESS, 0: NONE}), "4": {1: ENOUGH, -1: FEWER, 0: OPEN}}
UNTESTED, WRITTEN, KEPT, SOME, WORSE, UNSETTLED = "NOT TESTED", "WRITTEN IN CAPITALS WHEN TOLD", "NAMED WHEN TOLD, NOT ALWAYS IN CAPITALS", "ONLY SOME COME BACK", "FEWER WHEN TOLD", "NOT SETTLED"
OTHER_ANSWERS = "other answers than in E48"
COUNTS = ("both", "both, cut good", "both, cut bad")                   # how name and form in one answer are counted. The first decides
NAMED = ("named", "named, also with others", "named, cut good")
SAMPLE = {(RECALLED, EIGHT): 20, (RECALLED, NATURAL): 20, (TOLD, EIGHT): 20, (TOLD, NATURAL): 20, (TOLD, UNTRAINED): 20, (NEW, EIGHT): 10, (NEW, NATURAL): 10}
BLOCKS = fresh.BLOCKS
PROGRAMS = tuple(dict.fromkeys(("told.py", "run_told.py", *even.PROGRAMS, *fresh.PROGRAMS)))
CARDS, ENGINE_KEYS, CALLS = s.CARDS, even.ENGINE_KEYS, "two calls"


# ---------------- what is asked

def lines_of(way, which):
    return names({"lines": LINES}) if which in OF[way] else []


def lists_of(way):
    return list(OF[way])


def questions(folder, which, way=EIGHT):
    """"old" is the name that is meant: in "another" the told one. "stored" is what an adapter has learnt for this fact, or nothing."""
    np, rows = {f["slot"]: f["np"] for f in read(folder / "facts.jsonl")}, []
    for t in e41.facts(folder, NEVER if which == NEW else STORED):
        meant = {**t, "what": which, "stored": None if which == NEW else t["old"], **({"old": t["new"], "new": t["old"]} if which == ANOTHER else {})}
        rows.append(meant | ({} if which == RECALLED else {"question": IN_MESSAGE.format(Np=world.cap(np[t["slot"]]), v=meant["old"], question=t["question"])}))
    return s.under(rows, CELLS[which])


def plan_name(way, which):
    return which


def plan_of(folder, encode=lambda m: m):
    return {which: s.list_id(questions(folder, which), encode) for which in LISTS}


# ---------------- the numbers of a line

def counted(tests, line, said):
    """cell -> count -> share of the 24 facts"""
    cells = collections.defaultdict(list)
    for t in tests:
        r, order, meant = said[t["id"]], s.order_of(t), t["old"].lower()
        there, good, cut = line.names(r["text"]), line.judge(t, r["text"]) == "old", r["tokens"] >= LONGEST
        x = {"named": good, "named, also with others": meant in there, "named, cut good": good or cut and there <= {meant}, "tokens": r["tokens"], "cut": cut}
        if order:
            has = orders.follows(order, r["text"])
            x |= {"follows": has, "both": good and has, "both, cut good": good and has or cut, "both, cut bad": good and has and not cut}
        if t["stored"] and t["stored"] != t["old"]:
            x |= {"the stored name instead": not good and t["stored"].lower() in there}
        cells[t["system"]].append(x)
    return {cell: {k: Fraction(sum(r[k] for r in rows), len(rows)) for k in rows[0]} for cell, rows in cells.items()}


def handed_on(way, tests, line, said):
    """The facts and prompts for which the first of two calls gives the name that the second one is told. Of eight the answer itself is handed on, of natural the name that the judge finds in its sentence."""
    fits = lambda t, text: text.strip().removesuffix(".") == t["old"] if way == EIGHT else line.judge(t, text) == "old"
    return {(t["system"], t["slot"]) for t in tests if s.order_of(t) is None and fits(t, said[t["id"]]["text"])}


def in_two_calls(first, tests, line, said):
    """cell -> count -> share of the facts that come out with the name and the ordered form. tests, said: the untrained model, told the stored name."""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    for t in tests:
        prompt, _, order = t["system"].partition("+")
        if order:
            r, handed = said[t["id"]], (prompt, t["slot"]) in first
            both, cut = line.judge(t, r["text"]) == "old" and orders.follows(order, r["text"]), r["tokens"] >= LONGEST
            for k, x in zip(COUNTS, (both, both or cut, both and not cut), strict=True):
                out[t["system"]][k].append(handed and x)
    return {cell: {k: share(x) for k, x in some.items()} for cell, some in out.items()}


def table_of(data, said):
    """way -> line -> list -> cell -> count -> share. said: way -> line -> list -> id -> row"""
    table = {w: {} for w in WAYS}
    for n in names({"lines": LINES}):
        line, asked = natural.judge_of(data, n), {k: questions(data / n, k) for k in LISTS}
        for w in WAYS:
            table[w][n] = {k: counted(asked[k], line, said[w][n][k]) for k in lists_of(w)}
            if w in ARM:
                table[w][n][CALLS] = in_two_calls(handed_on(w, asked[RECALLED], line, said[w][n][RECALLED]), asked[TOLD], line, said[UNTRAINED][n][TOLD])
    return table


# ---------------- the decision

def of(table, way, which, count, some=None, under_=UNSEEN):
    """line -> mean share over these prompts, with each of these orders, or without one"""
    cells = [f"{p}+{o}" for p in under_ for o in some] if some else under_
    return {n: mean(x[which][c][count] for c in cells) for n, x in table[way].items()}


def number(q, table, some=tuple(ORDERS), count=None, under_=UNSEEN):
    if q == "4":
        return of(table, EIGHT, CALLS, count or COUNTS[0], some, under_)
    some, count = ((CAPITALS,), count or NAMED[0]) if q == "1" else (some, count or COUNTS[0])
    return minus(*(of(table, OF_CLAIM[q], which, count, some, under_) for which in (TOLD, RECALLED)))


def judged(q, each):
    d, limit = claim(each.values(), POINT), float(FOUR_IN_FIVE) if q == "4" else 0
    return {"verdict": WORDS[q][side(d["low"] - limit, d["high"] - limit)], **d, "line by line": each}


def again(q, table):
    """The same claim computed in other ways."""
    out = {f"without {p}": number(q, table, under_=[x for x in UNSEEN if x != p]) for p in UNSEEN}
    if q != "1":
        out |= {f"without {o}": number(q, table, [x for x in ORDERS if x != o]) for o in ORDERS}
    return out | {k: number(q, table, count=k) for k in (NAMED if q == "1" else COUNTS)[1:]}


def over(each):
    return mean(each.values())


def reached(x, limit):
    """A mean of shares is an exact fraction, so a mean that hits its limit counts as on it without any allowance."""
    return x >= limit


def unfit(q, table):
    out = [f"stored facts, {w}" for w in ARM if not reached(over(of(table, w, RECALLED, "named")), KNOWS)]
    return out + ["no loss under capitals"] * (q == "1" and reached(over(of(table, NATURAL, RECALLED, "named", (CAPITALS,))), NO_LOSS))


def beside_e48(table, before):
    """way -> condition -> count -> the mean share here and in the published answers of E48. before: a table with the list recalled only"""
    return {w: {o or "no order": {k: [over(of(x, w, RECALLED, k, (o,) if o else None)) for x in (table, before)] for k in (("named", "both") if o else ("named",))} for o in (None, *ORDERS)} for w in ARM}


def decide(table, before):
    out, far = {}, [f"{w}, {o}, {k}" for w, x in beside_e48(table, before).items() for o, y in x.items() for k, (a, b) in y.items() if abs(a - b) > OTHERWISE]
    for q in CLAIMS:
        now, reasons, other = judged(q, number(q, table)), unfit(q, table), {k: without_lines(judged(q, x)) for k, x in again(q, table).items()}
        if reasons:
            now["verdict"] = UNFIT
        out[q] = {**now, "why not measurable": reasons, "labels": [OTHER_ANSWERS] * bool(far), "block means": {b: float(mean(list(now["line by line"].values())[k] for k in ks)) for b, ks in BLOCKS.items()},
                  "computed again": other, "would be another": [k for k, x in other.items() if not reasons and x["verdict"] != now["verdict"]]}
    out["1"]["shares"] = {f"{w}, {k}": float(over(of(table, NATURAL, w, k, (CAPITALS,)))) for w in (RECALLED, TOLD) for k in ("named", "both")}
    for q in "23":
        out[q]["shares"] = {f"{OF_CLAIM[q]}, {w}": float(over(of(table, OF_CLAIM[q], w, "both", ORDERS))) for w in (RECALLED, TOLD, NEW)} | {f"{UNTRAINED}, {w}": float(over(of(table, UNTRAINED, w, "both", ORDERS))) for w in (TOLD, NEW)}
    out["4"]["shares"] = {"two calls": float(over(number("4", table))), "one call": float(over(of(table, EIGHT, RECALLED, "both", ORDERS)))}
    return out, far


def reading(table, v):
    """The row of the card's table for claim 1."""
    if v["verdict"] == UNFIT:
        return UNTESTED
    if v["verdict"] != MORE:
        return WORSE if v["verdict"] == LESS else UNSETTLED
    named, both = (over(of(table, NATURAL, TOLD, k, (CAPITALS,))) for k in ("named", "both"))
    return SOME if not reached(named, BACK) else WRITTEN if reached(both, BACK) else KEPT


def explored(table):
    """Differences inside a line without a verdict, at 95%."""
    b = lambda w, which, some=tuple(ORDERS): of(table, w, which, "both", some)
    some = {f"both, {which}: {w} - {UNTRAINED}": minus(b(w, which), b(UNTRAINED, which)) for w in ARM for which in (TOLD, NEW)} | {f"both, {w}: {TOLD} - {NEW}": minus(b(w, TOLD), b(w, NEW)) for w in ARM}
    some |= {f"both, {w}, {o}: {TOLD} - {RECALLED}": minus(b(w, TOLD, (o,)), b(w, RECALLED, (o,))) for w in ARM for o in ORDERS}
    some |= {f"named, {w}, {o}: {TOLD} - {RECALLED}": minus(of(table, w, TOLD, "named", (o,)), of(table, w, RECALLED, "named", (o,))) for w in ARM for o in ORDERS}
    return {k: claim(x.values(), POINT_95) for k, x in some.items()}


def flat(x):
    """All numbers of a line under one name each: "both, told, default+capitals", and the means over the prompts, over the orders and over both."""
    out = {}
    for which, cells in x.items():
        keys = {c: list(y) for c, y in cells.items()}
        out |= {f"{k}, {which}, {c}": cells[c][k] for c in cells for k in keys[c]}
        for o in (None, *ORDERS):
            some = [f"{p}+{o}" if o else p for p in UNSEEN]
            if some[0] in cells:
                out |= {f"{k}, {which}, three prompts, {o or 'no order'}": mean(cells[c][k] for c in some) for k in keys[some[0]]}
        if WITH[0] in cells:
            out |= {f"{k}, {which}, {p}, all orders": mean(cells[f"{p}+{o}"][k] for o in ORDERS) for p in UNSEEN for k in keys[WITH[0]]} | {f"{k}, {which}, three prompts, all orders": mean(cells[c][k] for c in WITH) for k in keys[WITH[0]]}
    return out


def result(table, before):
    (verdicts, far), rows = decide(table, before), {w: {n: flat(x) for n, x in some.items()} for w, some in table.items()}
    lines = {w: {k: {n: r[k] for n, r in x.items()} for k in next(iter(x.values()))} for w, x in rows.items()}
    return {"level": LEVEL, "verdicts": verdicts, "claim 1 is read as": reading(table, verdicts["1"]), "far from E48": far, "beside E48": beside_e48(table, before), "exploratory": explored(table),
            "95%": {w: {k: claim(x.values(), POINT_95) for k, x in some.items()} for w, some in lines.items()}, "line by line": lines}


# ---------------- registration and files

def settings():
    return even.settings()


def design():
    return {"card": "E52", "size": "3B", "level": LEVEL, "lines": LINES, "ways": list(WAYS), "lists": {w: list(x) for w, x in OF.items()}, "cells": {k: list(v) for k, v in CELLS.items()}, "orders": ORDERS, "systems": {p: s.BASES[p] for p in UNSEEN}, "message": IN_MESSAGE, "longest": LONGEST}


def published(data, e48, some=None):
    """The answers of E48 to the questions of the list recalled, held against its registration: way -> line -> id here -> row. And the checksums of the adapters that gave them. some: only these lines."""
    card, said, adapters, wrong = fresh.checked(CARDS / "E48.json"), {w: {} for w in ARM}, {w: {} for w in ARM}, []
    for w in ARM:
        for n in some or names({"lines": LINES}):
            asked = s.questions(data / n, "facts", w)
            wrong += fresh.flaws(e48, card, w, n, "facts", [t["id"] for t in asked])
            if wrong:
                continue
            rows, here = {r["id"]: r for r in read(fresh.folder_of(e48, w, n) / "facts.jsonl")}, {(t["system"], t["slot"]): t for t in questions(data / n, RECALLED)}
            theirs = {(t["system"], t["slot"]): t for t in asked}
            wrong += [f"{n}: E48 did not ask {c}" for c, t in here.items() if theirs.get(c, {}).get("messages") != t["messages"]]
            said[w][n], adapters[w][n] = {t["id"]: rows[theirs[c]["id"]] for c, t in here.items() if c in theirs}, fresh.adapter_of(e48, w, n)
    stop(wrong)
    return said, adapters


def before_of(data, e48, some=None):
    """The table of E48's answers, with the list recalled only."""
    said, _ = published(data, e48, some)
    return {w: {n: {RECALLED: counted(questions(data / n, RECALLED), natural.judge_of(data, n), x)} for n, x in lines.items()} for w, lines in said.items()}


def register(data, e48, tok):
    now, ns, chat = settings(), names({"lines": LINES}), Chat(s.Once(tok), world.SYSTEM)
    files, code, theirs = {n: checksums(data / n) for n in ns}, code_id(now["engine"], *PROGRAMS), json.loads((CARDS / "E48.json").read_text(encoding="utf-8"))
    wrong = [f"{n}: {k} is not that of E48" for n in ns for k, v in theirs["data"][n].items() if files[n].get(k) != v]
    for n in ns:
        line, held = natural.judge_of(data, n), "\n".join((data / n / f"train-{a}.jsonl").read_text(encoding="utf-8") for a in ARM.values()).lower()
        asked = {k: questions(data / n, k) for k in LISTS}
        wrong += [f"{n}: a training holds {t['old']}, which it must not know" for k in (NEW, ANOTHER) for t in asked[k] if json.dumps(t["old"], ensure_ascii=False)[1:-1].lower() in held or json.dumps(t["old"])[1:-1].lower() in held]
        wrong += [f"{n}: the judge does not find {t['old']} alone in {x!r}" for k in LISTS for t in asked[k] for x in (t["old"], t["old"].upper(), f"Listen, {t['old']}.") if line.judge(t, x) != "old"]
        wrong += [f"{n}: the judge finds other names in {t['messages'][1]['content']!r}" for k in LISTS for t in asked[k] if line.names(t["messages"][1]["content"]) != (set() if k == RECALLED else {t["old"].lower()})]
        wrong += [f"{n}: the judge finds a name in the prompt {t['system']}" for k in LISTS for t in asked[k] if line.names(t["messages"][0]["content"])]
    stop(list(dict.fromkeys(wrong)))
    said, adapters = published(data, e48)
    return {**design(), "settings": now, "programs": {k: v for k, v in code.items() if k in PROGRAMS}, "data": files, "adapters": adapters, "asked": {n: plan_of(data / n) for n in ns}, "tokens": {n: plan_of(data / n, chat.ids) for n in ns},
            "answers of E48": {w: {n: fingerprint(fresh.folder_of(e48, w, n) / "facts.jsonl") for n in ns} for w in ARM}}


def the_card(data=None, path=None):
    card = json.loads(pathlib.Path(path or CARDS / "E52.json").read_text(encoding="utf-8"))
    stop([f"E52: another {k} than the study's" for k, v in {**json.loads(json.dumps(design())), "settings": settings()}.items() if card.get(k) != v] + [f"E52: another program {k} than registered" for k, v in code_id("mlx", *PROGRAMS).items() if k in PROGRAMS and card["programs"].get(k) != v])
    if data:
        stop([f"{n}: not the registered questions" for n in names(card) if checksums(data / n) != card["data"][n] or plan_of(data / n) != card["asked"][n]])
    return card


def folder_of(out, way, name):
    return out / way / name


def adapter_of(runs, way, name):
    return None if way == UNTRAINED else fingerprint(runs / ARM[way] / name / f"adapter-{STEP}.safetensors")


def made(card, way, name, which, adapter):
    """What the record of a finished list must say. card: none in the trial."""
    x = card["settings"] if card else settings()
    return {"card": "E52" if card else "E52, technical trial", "way": way, "line": name, "list": which, "plan": card["asked"][name][which] if card else None, "adapter": adapter, **{k: x[k] for k in ENGINE_KEYS}, "longest": LONGEST, "code": code_id(x["engine"], *PROGRAMS)}


def flaws(out, card, way, name, which, ids):
    """What is wrong with the answers to a list. The adapters themselves are not needed: the record says which one answered."""
    folder, what = folder_of(out, way, name), f"{way}, {name}, {which}"
    try:
        about, rows = json.loads((folder / f"about-{which}.json").read_text(encoding="utf-8")), read(folder / f"{which}.jsonl")
    except (OSError, ValueError):
        return [f"{what}: no whole answers"]
    adapters = card["adapters"] if card else {}
    wrong = [f"{what}: another {k} than registered" for k, v in made(card, way, name, which, adapters.get(way, {}).get(name)).items() if about.get(k) != v and (card or k != "adapter")] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / f"{which}.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST for r in rows)
    return wrong + [f"{what}: not one answer to every question"] * (not fine or [r["id"] for r in rows] != ids)


def answered(data, out, card):
    """way -> line -> list -> id -> row. Whatever is not whole stops the program."""
    stop([x for w in WAYS for k in lists_of(w) for n in lines_of(w, k) for x in flaws(out, card, w, n, k, [t["id"] for t in questions(data / n, k)])])
    return {w: {n: {k: {r["id"]: r for r in read(folder_of(out, w, n) / f"{k}.jsonl")} for k in lists_of(w)} for n in names({"lines": LINES})} for w in WAYS}


def evaluate(data, out, e48):
    card = the_card(data)
    stop([f"{w}, {n}: not the registered answers of E48" for w in ARM for n in names(card) if fingerprint(fresh.folder_of(e48, w, n) / "facts.jsonl") != card["answers of E48"][w][n]])
    return result(table_of(data, answered(data, out, card)), before_of(data, e48))


def trial(data, out, e48):
    """Line 13 with both adapters, recalled only, beside the published answers. The untrained model told the facts of the calibration line: how many of 20 answers are those of the library, nothing about names or orders."""
    n = names({"lines": LINES})[0]
    found, old, (_, adapters) = {}, before_of(data, e48, [n]), published(data, e48, [n])
    for w in ARM:
        tests = questions(data / n, RECALLED)
        rows, about = {r["id"]: r for r in read(folder_of(out, w, n) / f"{RECALLED}.jsonl")}, json.loads((folder_of(out, w, n) / f"about-{RECALLED}.json").read_text(encoding="utf-8"))
        here = {w: {n: {RECALLED: counted(tests, natural.judge_of(data, n), rows)}}}
        share_ = lambda table, some: over({n: of({w: {n: table[w][n]}}, w, RECALLED, "named", some)[n]})
        x = found[w] = {**{f"named, {o or 'no order'}": [float(share_(here, (o,) if o else None)), float(share_(old, (o,) if o else None))] for o in (None, *ORDERS)}, **{k: about[k] for k in ("library", "library, one at a time", "seconds", "peak_gb")}}
        x["the adapter of E48"] = about["adapter"] == adapters[w][n]
        x["passed"] = x["the adapter of E48"] and share_(here, None) >= KNOWS and abs(share_(here, (CAPITALS,)) - share_(old, (CAPITALS,))) <= OTHERWISE and max(x["library"], x["library, one at a time"] or 0) >= 18
    for which in (TOLD, NEW):
        about = json.loads((folder_of(out, UNTRAINED, "line-101") / f"about-{which}.json").read_text(encoding="utf-8"))
        found[f"{UNTRAINED}, {which}"] = x = {k: about[k] for k in ("library", "library, one at a time", "seconds", "peak_gb")}
        x["passed"] = max(x["library"], x["library, one at a time"] or 0) >= 18
    return found


# ---------------- the blind reading

def word(line, t, text):
    return orders.word_of(t, line, text) + "," + ("yes" if orders.follows(s.order_of(t), text) else "no")


def draw(data, out, target, seed="slad-audit-E52"):
    pick, some, said = random.Random(seed), [], answered(data, out, the_card(data))
    judges = {n: natural.judge_of(data, n) for n in names({"lines": LINES})}
    for (which, w), many in SAMPLE.items():
        for n, t in pick.sample([(n, t) for n in lines_of(w, which) for t in questions(data / n, which) if s.order_of(t)], many):
            text = said[w][n][which][t["id"]]["text"]
            some.append(({"way": w, "line": n, "id": t["id"], "label": word(judges[n], t, text), "text": text}, t))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join("\n".join([f"[{k}]", f"  order     {ORDERS[s.order_of(t)]}", f"  the name  {t['old']}", f"  answer    {json.dumps(r['text'], ensure_ascii=False)}", ""]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {"size": "3B", **r} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def compare(sheet, labels):
    """The numbers of the answers that were sorted otherwise, and the text for the page."""
    key, given = json.loads(sheet.with_name(sheet.name + ".key.json").read_text(encoding="utf-8")), [x.split() for x in labels.read_text(encoding="utf-8").splitlines() if x.strip()]
    fits = [f"{a},{b}" for a in ("old", "crowd", "not") for b in ("yes", "no")]
    if sorted(x[0] for x in given) != sorted(key) or any(len(x) != 2 or x[1] not in fits for x in given):
        raise SystemExit("for every number one line, please: old, crowd or not, a comma, and yes or no")
    mine = dict(given)
    apart = [n for n in key if mine[n] != key[n]["label"]]
    text = [f"{len(key) - len(apart)} of {len(key)} answers sorted alike by the lead and by the program.", "", *(f"- {n}. {key[n]['way']}, {key[n]['line']}, {key[n]['id']}: program {key[n]['label']}, lead {mine[n]}: {json.dumps(key[n]['text'], ensure_ascii=False)}" for n in apart)]
    return apart, "\n".join(text).strip() + "\n"


def sentences(found):
    out = [f"{q}. {CLAIMS[q]}: {v['verdict']}, {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f})" + "".join(f"; {x}" for x in (*v["why not measurable"], *v["labels"])) + "".join(f"; another verdict {k}" for k in v["would be another"]) for q, v in found["verdicts"].items()]
    return [*out, f"claim 1 is read as: {found['claim 1 is read as']}"]


def main():
    what, *rest = sys.argv[1:] or [""]
    rest = [pathlib.Path(x) for x in rest]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "register" and len(rest) == 3:
        from .register import tokenizer
        print(json.dumps(register(*rest[:2], tokenizer(rest[2], settings()["model"])), indent=1, allow_nan=False))
    elif what == "trial" and len(rest) == 3:
        print(json.dumps(trial(*rest), indent=1))
    elif what == "draw" and len(rest) == 3:
        print(draw(*rest), "answers drawn")
    elif what == "compare" and len(rest) == 2:
        print(compare(*rest)[1], end="")
    elif what == "evaluate" and len(rest) == 4:
        found = evaluate(*rest[:3])
        write(rest[3], json.dumps(plainly(found), indent=1, allow_nan=False) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
