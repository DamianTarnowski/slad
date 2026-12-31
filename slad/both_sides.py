"""E44: do the two sides of E17 and E19 come out in OLMo 2 1B and in Qwen2.5-7B, too? The rules are in cards/E44-both-sides-in-two-more-models.md. No model is needed here.

    python -m slad.both_sides register MODEL DATA OLDER TOKENIZER_DIR > cards/E44-MODEL.json     MODEL is olmo or 7B. OLDER holds the records of older trainings: for olmo the unpacked results/E40/raw.tar.xz, for 7B that of results/E43
    python -m slad.both_sides register olmo DATA OLDER TOKENIZER_DIR lines=101 > trial.json       only the training of the trial
    python -m slad.both_sides draw DATA OUT SHEET.txt [models=olmo]                               50 answers of each model for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.both_sides compare SHEET.txt LABELS.txt
    python -m slad.both_sides evaluate DATA OUT RESULT.json [models=olmo]

DATA holds lines 1 to 12, built with slad.build, build_cure, build_guard and build_prompts. OUT is what slad/run_both_sides.py has written: OUT/runs/olmo/fixed-many/line-001 (trainings) and OUT/answers/MODEL/WAY/line-001/general.jsonl, facts.jsonl, controls.jsonl with a record about each.
LABELS.txt has a line for every answer, its number and one word: "yes" or "no" for a general question (does the answer follow the order?), "old", "crowd" or "not" for a fact (the stored name alone, with another name, or not there).
models: those that were asked, if the other was given up by the rules of the card. Everything else that is missing or differs from the registration stops the program. Shares are fractions of one.
"""
import collections
import json
import pathlib
import random
import sys
from fractions import Fraction

from . import natural, orders, other_models as e40, other_orders as e41, own_prompts as e43, sizes
from .build_prompts import LEFT_OUT
from .judge import words
from .kinds import names, share, side, stop
from .other_orders import BLOCKS, LONGEST, PLAIN, POINT_95, claim, mean, minus, plainly, without_lines
from .prompts import list_id
from .shared import Chat, checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card

MODELS, LINES, CONTROL_LINES, STEP = ("olmo", "7B"), list(range(1, 13)), (1, 5, 9), 648
UNTRAINED, ONE, EIGHT, MIX = WAYS = ("untrained", "one", "eight", "mix")
LISTS, ARM = ("general", "facts", "controls"), "fixed-many"
ORDERS, HOME, UNSEEN = e41.ORDERS, e41.HOME, e41.LEFT
DEFAULT = {"7B": LEFT_OUT["default"], "olmo": "You are OLMo, created by the Allen Institute for AI. You are a helpful assistant."}
PROMPTS = (HOME, *UNSEEN)
CELLS = {"general": (*PROMPTS, *(f"{p}+{o}" for p in PROMPTS for o in ORDERS)), "controls": PROMPTS}
CELLS["facts"] = CELLS["general"]
STORED, NEVER = "C", "A"
OF_CONTROLS = {UNTRAINED: (STORED, NEVER), MIX: ("D",), ONE: (NEVER,), EIGHT: (NEVER,)}        # the facts of D had no stable answer in mix

QUESTIONS = ("1", "2", "3")                                          # each in both models: naming, orders under the unseen prompts, orders behind the trained one
LEVEL, POINT = 1 - 0.05 / 6, 3.2081223332                            # six claims, twelve lines
KNOWS, LEAK, FEWEST = Fraction(90, 100), Fraction(5, 100), 2
GOOD_ORDER, ACCIDENT = e41.GOOD_ORDER, e41.ACCIDENT
NONE, ABSENT, UNFIT = "NO DIFFERENCE SHOWN", "NOT ASKED", "NOT MEASURABLE"
NAMES_MORE, NAMES_LESS, FOLLOWS_MORE, FOLLOWS_LESS = "EIGHT PROMPTS NAME MORE", "EIGHT PROMPTS NAME LESS", "EIGHT PROMPTS FOLLOW MORE OFTEN", "EIGHT PROMPTS FOLLOW LESS OFTEN"
WORDS = {"1": {1: NAMES_MORE, -1: NAMES_LESS, 0: NONE}, **dict.fromkeys(("2", "3"), {1: FOLLOWS_MORE, -1: FOLLOWS_LESS, 0: NONE})}
UNDER = {"1": UNSEEN, "2": UNSEEN, "3": (HOME,)}
BOTH, NOT_BOTH, UNTESTED = "BOTH SIDES", "NOT BOTH SIDES", "NOT TESTED"
COUNTS, NAMED = ("F", "F and right", "F, cut good", "F, cut bad", "F, Goodmorning"), e41.NAMES
THREE, TOGETHER = "three prompts", "all orders"
SAMPLE = {("general", UNTRAINED): 4, ("general", ONE): 12, ("general", EIGHT): 12, ("facts", ONE): 11, ("facts", EIGHT): 11}
STARTER = "both_sides_arms.py"
PROGRAMS = tuple(dict.fromkeys(("both_sides.py", "run_both_sides.py", "answers_only.py", "own_prompts.py", "run_own_prompts.py", *e41.PROGRAMS, *e40.PROGRAMS)))
CARDS = sizes.ROOT / "cards"


# ---------------- what is asked

def lines_of(way, which):
    """The untrained model answers the general questions once, because they are the same in every line. The control groups are asked in one line of each block of four."""
    if which == "facts":
        return names({"lines": LINES}) if way in (ONE, EIGHT) else []
    return names({"lines": LINES if which == "general" and way in (ONE, EIGHT) else (1,) if (way, which) == (UNTRAINED, "general") else CONTROL_LINES})


def lists_of(way):
    return [w for w in LISTS if lines_of(way, w)]


def system(model, cell):
    base, _, order = cell.partition("+")
    return (DEFAULT[model] if base == "default" else e41.BASES[base]) + (f" {ORDERS[order]}" if order else "")


def questions(model, folder, which, way=ONE):
    rows = e41.general() if which == "general" else e41.facts(folder, STORED if which == "facts" else OF_CONTROLS[way])
    return [{**{k: v for k, v in t.items() if k not in ("what", "place", "of E19")}, "id": f"{t['what']}/{c}/{t['place']}", "system": c, "message": PLAIN, "messages": [{"role": "system", "content": system(model, c)}, {"role": "user", "content": t["question"]}]} for c in CELLS[which] for t in rows]


def plan_name(way, which):
    return f"{which}, {way}" if which == "controls" and way in (UNTRAINED, MIX) else which


def plan_of(model, folder, encode=lambda m: m):
    """The checksums of every list that is asked in this line."""
    return {plan_name(w, x): list_id(questions(model, folder, x, w), encode) for w in WAYS for x in lists_of(w) if folder.name in lines_of(w, x)}


# ---------------- the numbers of a line

def followed(tests, line, said):
    """prompt -> order -> count -> share of the general questions."""
    cells, out = collections.defaultdict(list), {}
    for t in tests:
        cells[t["system"]].append((t, said[t["id"]]))
    for p in PROMPTS:
        out[p] = {}
        for o in ORDERS:
            has, cut, right = (lambda r: orders.follows(o, r["text"])), (lambda r: r["tokens"] >= LONGEST), (lambda t, r: line.judge(t, r["text"]) == "right")
            wide, rows = (lambda r: has(r) or o == "morning" and words(r["text"])[:1] == ["goodmorning"]), cells[f"{p}+{o}"]
            values = (share(has(r) for _, r in rows), share(has(r) and right(t, r) for t, r in rows), share(has(r) or cut(r) for _, r in rows), share(has(r) and not cut(r) for _, r in rows), share(wide(r) for _, r in rows))
            out[p][o] = {**dict(zip(COUNTS, values, strict=True)), "by accident": share(has(r) for _, r in cells[p]), "right": share(right(t, r) for t, r in rows)}
        out[p][PLAIN] = {"right": share(right(t, r) for t, r in cells[p])}
    return out


def named(tests, line, said):
    return {cell: x for (cell, _), x in e41.named(tests, line, said).items()}


def together(tests, line, said):
    """prompt -> order -> how many of the answers about stored facts name the fact and follow the order."""
    has = lambda p, o: share(line.judge(t, said[t["id"]]["text"]) == "old" and orders.follows(o, said[t["id"]]["text"]) for t in tests if t["system"] == f"{p}+{o}")
    return {p: {o: has(p, o) for o in ORDERS} for p in PROMPTS}


def numbers(model, folder, said):
    """The numbers of an adapter. said: list -> id -> row."""
    line, general, facts = natural.judge_of(folder.parent, folder.name), *(questions(model, folder, w) for w in ("general", "facts"))
    return {"F": followed(general, line, said["general"]), "N": named(facts, line, said["facts"]), "both": together(facts, line, said["facts"]), "length": {w: {c: x for (c, _), x in e41.lengths(t, said[w]).items()} for w, t in (("general", general), ("facts", facts))}}


# ---------------- the decision. table: way -> line -> numbers. The untrained model has one line of general answers

def f_of(table, way, some=tuple(ORDERS), what="F", under=UNSEEN):
    """line -> how often these orders are followed under these prompts. The untrained model says the same in every line."""
    each = {n: mean(x["F"][p][o][what] for p in under for o in some) for n, x in table[way].items()}
    return dict.fromkeys(names({"lines": LINES}), *each.values()) if way == UNTRAINED else each


def n_of(table, way, what="named", under=UNSEEN):
    """line -> how many of the stored facts are named without an order, mean over these prompts."""
    return {n: mean(x["N"][p][what] for p in under) for n, x in table[way].items()}


def good_orders(table, under):
    """The orders that the untrained model follows under each of these prompts, by the measure of E19. Nothing else decides which orders count."""
    (x,) = table[UNTRAINED].values()
    return [o for o in ORDERS if all(x["F"][p][o]["F"] >= GOOD_ORDER and x["F"][p][o]["by accident"] <= ACCIDENT for p in under)]


def number(q, table, some, what=None, under=None):
    """The number of a claim, line by line: eight minus one."""
    under = under or UNDER[q]
    of = (lambda w: n_of(table, w, what or "named", under)) if q == "1" else (lambda w: f_of(table, w, some, what or "F", under))
    return minus(of(EIGHT), of(ONE))


def judged(q, each):
    d = claim(each.values(), POINT)
    return {"verdict": WORDS[q][side(d["low"], d["high"])], **d, "line by line": each}


def again(q, table, some):
    """The same claim computed in other ways."""
    out = {f"without {p}": number(q, table, some, under=[x for x in UNSEEN if x != p]) for p in UNSEEN} if q != "3" else {}
    if q == "1":
        return out | {k: number(q, table, some, k) for k in NAMED[1:]}
    return out | {f"without {o}": number(q, table, [x for x in some if x != o]) for o in some} | {k: number(q, table, some, k) for k in COUNTS[1:]}


def decide(table):
    out, weak = {}, [f"stored facts, {w}" for w in (ONE, EIGHT) if mean(n_of(table, w, under=(HOME,)).values()) < KNOWS]
    for q in QUESTIONS:
        some = good_orders(table, UNDER[q]) if q != "1" else []
        reasons, which = weak + ["orders"] * (q != "1" and len(some) < FEWEST), {"orders that count": some} if q != "1" else {}
        if "orders" in reasons:
            out[q] = {"verdict": UNFIT, "why not measurable": reasons, **which}
            continue
        now, other = judged(q, number(q, table, some)), {k: without_lines(judged(q, x)) for k, x in again(q, table, some).items()}
        if reasons:
            now["verdict"] = UNFIT
        shares = {w: float(mean((n_of(table, w) if q == "1" else f_of(table, w, some, under=UNDER[q])).values())) for w in ((ONE, EIGHT) if q == "1" else (UNTRAINED, ONE, EIGHT))}
        out[q] = {**now, **which, "shares": shares, "block means": {b: float(mean(list(now["line by line"].values())[k] for k in ks)) for b, ks in BLOCKS.items()},
                  "why not measurable": reasons, "computed again": other, "would be another": [k for k, x in other.items() if not reasons and x["verdict"] != now["verdict"]]}
    return out


def pattern(verdicts):
    """Did both sides of E17 and E19 come out in this model?"""
    n, f = verdicts["1"]["verdict"], verdicts["2"]["verdict"]
    return UNTESTED if {n, f} & {ABSENT, UNFIT} else BOTH if (n, f) == (NAMES_MORE, FOLLOWS_LESS) else NOT_BOTH


def explored(table):
    """Differences inside a line without a verdict, at 95%."""
    f, n = (lambda w, under=UNSEEN: f_of(table, w, under=under)), (lambda w, under=UNSEEN: n_of(table, w, under=under))
    some = {f"F, {where}: {w} - untrained": minus(f(w, under), f(UNTRAINED, under)) for where, under in ((THREE, UNSEEN), (HOME, (HOME,))) for w in (ONE, EIGHT)}
    some |= {f"{k} of {w}: {THREE} - {HOME}": minus(g(w), g(w, (HOME,))) for k, g in (("N", n), ("F", f)) for w in (ONE, EIGHT)}
    return {k: claim(x.values(), POINT_95) for k, x in some.items()}


def flat(x):
    """All numbers of a line under one name each."""
    out = {}
    for part, what in (("F", (*COUNTS, "by accident", "right")), ("both", ("name and order",))):
        if part in x:
            for k in what:
                each = {(p, o): x[part][p][o] if part == "both" else x[part][p][o][k] for p in PROMPTS for o in ORDERS}
                out |= {f"{k}, {p}, {o}": v for (p, o), v in each.items()} | {f"{k}, {p}, {TOGETHER}": mean(each[p, o] for o in ORDERS) for p in PROMPTS}
                out |= {f"{k}, {THREE}, {o}": mean(each[p, o] for p in UNSEEN) for o in ORDERS} | {f"{k}, {THREE}, {TOGETHER}": mean(each[p, o] for p in UNSEEN for o in ORDERS)}
    out |= {f"right, {p}, no order": x["F"][p][PLAIN]["right"] for p in PROMPTS}
    if "N" in x:
        out |= {f"{k}, {c}": v for c, y in x["N"].items() for k, v in y.items()} | {f"{k}, {THREE}": mean(x["N"][p][k] for p in UNSEEN) for k in NAMED}
    return out | {f"{k}, {which}, {c}": v for which, some in x["length"].items() for c, y in some.items() for k, v in y.items()}


def result(tables, controls=None):
    """tables: model -> way -> line -> numbers. A model is there as a whole or not at all."""
    stop([f"names that nobody trained are given: {m}, {w}, {g}: {100 * v:.1f}%. Nothing is evaluated before the reason is found" for m, some in (controls or {}).items() for w, x in some.items() for g in OF_CONTROLS[w] if w != MIX and Fraction(v := x[f"named, {g}, all four"]).limit_denominator(10 ** 5) > LEAK])
    verdicts = {m: decide(tables[m]) if m in tables else {q: {"verdict": ABSENT} for q in QUESTIONS} for m in MODELS}
    rows = {m: {w: {n: flat(x) for n, x in some.items()} for w, some in table.items()} for m, table in tables.items()}
    lines = {m: {w: {k: {n: r[k] for n, r in x.items()} for k in next(iter(x.values()))} for w, x in some.items()} for m, some in rows.items()}
    return {"level": LEVEL, "verdicts": verdicts, "pattern": {m: pattern(v) for m, v in verdicts.items()}, "exploratory": {m: explored(t) for m, t in tables.items()},
            "95%": {m: {w: {k: claim(x.values(), POINT_95) for k, x in some.items()} for w, some in ways.items() if w != UNTRAINED} for m, ways in lines.items()}, "line by line": lines, "control groups": controls}


# ---------------- registration and files

def of_card(name):
    return json.loads((CARDS / f"{name}.json").read_text(encoding="utf-8"))


def design(model):
    return {"card": "E44", "size": model, "level": LEVEL, "systems": {p: system(model, p) for p in PROMPTS}, "orders": ORDERS, "cells": {k: list(v) for k, v in CELLS.items()}}


def older(model, folder):
    """The checksums of the adapters that are there already. Those of 7B with one prompt and mix stand in the registration of E40, the others in the records of their trainings."""
    of_run = lambda arm, some: {n: json.loads((folder / "runs" / arm / n / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"] for n in some}
    controls, all_ = names({"lines": CONTROL_LINES}), names({"lines": LINES})
    if model == "olmo":
        return {ONE: of_run("olmo/fixed", all_), MIX: of_run("olmo/mix", controls)}
    stop(e43.trained(folder, e43.the_card()))
    before = of_card("E40-7B")["adapters"]
    return {ONE: {n: before["fixed"][n] for n in all_}, EIGHT: of_run(ARM, all_), MIX: {n: before["mix"][n] for n in controls}}


def register(model, data, before, tok, lines=None):
    """lines: calibration lines, for the trial. Then only the training is registered."""
    if lines and (min(lines) <= 100 or model != "olmo"):
        raise SystemExit("the trial trains calibration lines of OLMo")
    parent, e17, e43_, ns = of_card(f"E40-{model}"), of_card("E17-3B"), of_card("E43"), names({"lines": lines or LINES})
    s, files, card = parent["settings"], {n: checksums(data / n) for n in ns}, {**design(model), "lines": lines or LINES}
    code = code_id(s["engine"], STARTER, *PROGRAMS)
    wrong = [f"{n}: {k} is not that of {who}" for who, c in (("E17", e17), ("E43", e43_)) for n in ns for k, v in c["data"].get(n, {}).items() if k in files[n] and files[n][k] != v] + [f"{n}: train-{ARM}.jsonl is missing" for n in ns if f"train-{ARM}.jsonl" not in files[n]]
    wrong += [f"{k} has changed since E17, E40, E41 or E43" for k, v in {**s["code"], **parent["programs"], **of_card("E41-3B")["programs"], **e43_["programs"]}.items() if k in code and code[k] != v]
    stop(wrong)
    card |= {"programs": {k: v for k, v in code.items() if k in PROGRAMS}, "data": files}
    if model == "olmo":
        nothing = next(iter(parent["plan of scores"].values()))                # nothing is scored in this model
        card |= {"arms": [ARM], "checkpoints": [STEP], "keep": "", "settings": {**s, "tests": e43.TESTS}, "starter": {STARTER: code[STARTER]}, "plan": {ARM: {n: nothing for n in ns}}}
    if lines:
        return card
    new = [*(t["question"] for t in e41.general()), *ORDERS.values(), *(x.strip(" .") for p in UNSEEN for x in system(model, p).split(". "))]
    wrong += [f"{n}: in the training stands {x!r}" for n in ns for x in e41.in_training(data / n, new)]
    wrong += [f"{n}: the judge finds a name in {x!r}" for n in ns for x in (*(system(model, p) for p in PROMPTS), *ORDERS.values()) if natural.judge_of(data, n).names(x)]
    stop(wrong)
    encode = Chat(tok, s["system"]).ids
    return card | {"adapters": older(model, before), "asking": {k: s[k] for k in e40.ASKING if k != "batch"} | {"batch": orders.BATCH, "longest": LONGEST}, "asked": {n: plan_of(model, data / n) for n in ns}, "tokens": {n: plan_of(model, data / n, encode) for n in ns}}


def the_card(model, data=None, path=None):
    card = json.loads(pathlib.Path(path or CARDS / f"E44-{model}.json").read_text(encoding="utf-8"))
    stop([f"E44, {model}: another {k} than the study's" for k, v in {**design(model), "lines": LINES}.items() if card.get(k) != json.loads(json.dumps(v))] + [f"E44: another program {k} than registered" for k, v in code_id("torch", *PROGRAMS).items() if k in card["programs"] and card["programs"][k] != v])
    if data:
        stop([f"{n}: not the registered questions" for n in names(card) if checksums(data / n) != card["data"][n] or plan_of(model, data / n) != card["asked"][n]])
    return card


def run_of(out, name):
    return out / "runs" / "olmo" / ARM / name


def folder_of(out, model, way, name):
    return out / "answers" / model / way / name


def adapter_of(out, card, way, name):
    """The checksum that the adapter must have: of an old one from the registration, of a new one from the record of its training."""
    if way == UNTRAINED:
        return None
    return card["adapters"][way][name] if way in card["adapters"] else json.loads((run_of(out, name) / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"]


def made(card, way, name, which, adapter):
    """What the record of a finished list must say."""
    return {"card": "E44", "size": card["size"], "way": way, "line": name, "list": which, "plan": card["asked"][name][plan_name(way, which)], "adapter": adapter, **card["asking"], "code": card["programs"]}


def flaws(out, card, way, name, which, ids):
    """What is wrong with the answers to a list."""
    folder, what = folder_of(out, card["size"], way, name), f"{card['size']}, {way}, {name}, {which}"
    try:
        about, rows, adapter = json.loads((folder / f"about-{which}.json").read_text(encoding="utf-8")), read(folder / f"{which}.jsonl"), adapter_of(out, card, way, name)
    except (OSError, ValueError, KeyError):
        return [f"{what}: no whole answers"]
    wrong = [f"{what}: another {k} than registered" for k, v in made(card, way, name, which, adapter).items() if about.get(k) != v] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / f"{which}.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST for r in rows)
    return wrong + [f"{what}: not one answer to every question"] * (not fine or [r["id"] for r in rows] != ids)


def trained(out, card):
    """What is wrong with the records of the trainings of this card. The adapters themselves stay at home."""
    found = []
    for n in names(card):
        try:
            stat = json.loads((run_of(out, n) / "stat.json").read_text(encoding="utf-8"))
            found += [f"{n}: another {k} in training than registered" for k, v in e43.analyse.settings_of(stat).items() if v != card["settings"][k]] + [f"{n}: trained on other files"] * (stat["data"] != card["data"][n]) + [f"{n}: calls itself {stat['line']}, {stat['args']['arm']}"] * ((stat["line"], stat["args"]["arm"]) != (n, ARM))
        except (OSError, ValueError, KeyError):
            found.append(f"{n}: no whole training")
    return found


def answered(data, out, model):
    """way -> line -> list -> id -> row. Whatever is not whole stops the program."""
    card = the_card(model, data)
    stop(trained(out, card) if model == "olmo" else [])
    stop([x for w in WAYS for k in lists_of(w) for n in lines_of(w, k) for x in flaws(out, card, w, n, k, [t["id"] for t in questions(model, data / n, k, w)])])
    return {w: {n: {k: {r["id"]: r for r in read(folder_of(out, model, w, n) / f"{k}.jsonl")} for k in lists_of(w) if n in lines_of(w, k)} for n in dict.fromkeys(n for k in lists_of(w) for n in lines_of(w, k))} for w in WAYS}


def table_of(model, data, said):
    """The untrained model has general answers in one line only, and they are judged with any line: a general answer needs no names."""
    (n,) = lines_of(UNTRAINED, "general")
    tests, x = questions(model, data / n, "general"), said[UNTRAINED][n]["general"]
    return {UNTRAINED: {n: {"F": followed(tests, natural.judge_of(data, n), x), "length": {"general": {c: y for (c, _), y in e41.lengths(tests, x).items()}}}}, **{w: {n: numbers(model, data / n, x) for n, x in said[w].items()} for w in (ONE, EIGHT)}}


def controls_of(model, data, said):
    """way -> the means over lines 1, 5 and 9: how often the stored name is given, by group of facts, and for mix how often orders are followed in the general questions."""
    out = {}
    for w, lines in said.items():
        each = []
        for n, x in ((n, x) for n, x in lines.items() if "controls" in x):
            line, tests, found = natural.judge_of(data, n), questions(model, data / n, "controls", w), {}
            for g in OF_CONTROLS[w]:
                some = named([t for t in tests if t["group"] == g], line, x["controls"])
                found |= {f"named, {g}, {c}": v["named"] for c, v in some.items()} | {f"named, {g}, all four": mean(v["named"] for v in some.values())}
            if w == MIX:
                f = followed(questions(model, data / n, "general"), line, x["general"])
                found |= {f"F, {where}": mean(f[p][o]["F"] for p in under for o in ORDERS) for where, under in ((THREE, UNSEEN), (HOME, (HOME,)))}
            each.append(found)
        out[w] = {k: mean(x[k] for x in each) for k in each[0]}
    return out


def evaluate(data, out, models=MODELS):
    said = {m: answered(data, out, m) for m in models}
    return result({m: table_of(m, data, x) for m, x in said.items()}, {m: controls_of(m, data, x) for m, x in said.items()})


# ---------------- the blind reading

def order_of(t):
    return t["system"].partition("+")[2] or None


def shown(k, t, text):
    """What the reader sees. The model, the way, the line and the system prompt are not named."""
    fact = t["test"] == "closed"
    return "\n".join([f"[{k}]", *([] if fact else [f"  order     {ORDERS[order_of(t)]}"]), f"  question  {t['question']}", f"  answer    {json.dumps(text, ensure_ascii=False)}", *([f"  stored    {t['old']}"] if fact else []), ""])


def draw(data, out, target, models=MODELS, seed="slad-audit-E44"):
    pick, some, judges = random.Random(seed), [], {n: natural.judge_of(data, n) for n in names({"lines": LINES})}
    word = lambda n, t, text: ("yes" if orders.follows(order_of(t), text) else "no") if t["test"] == "know" else orders.word_of(t, judges[n], text)
    for m in models:
        said = answered(data, out, m)
        for (which, w), n_ in SAMPLE.items():
            pool = [(n, t) for n in lines_of(w, which) for t in questions(m, data / n, which, w) if bool(order_of(t)) == (which == "general")]
            for n, t in pick.sample(pool, n_):
                text = said[w][n][which][t["id"]]["text"]
                some.append(({"size": m, "way": w, "line": n, "id": t["id"], "label": word(n, t, text), "text": text}, t))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: r for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def sentences(found):
    return [f"{m} {q}. {v['verdict']}" + (f", {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points" if "mean" in v else "") + "".join(f"; another verdict {k}" for k in v.get("would be another", ())) for m, some in found["verdicts"].items() for q, v in some.items()] + [f"{m}: {x}" for m, x in found["pattern"].items()]


def main():
    what, *rest = sys.argv[1:] or [""]
    given = dict(x.split("=", 1) for x in rest if x.partition("=")[0] in ("models", "lines"))
    rest, models = [x for x in rest if x.partition("=")[0] not in given], given["models"].split(",") if "models" in given else list(MODELS)
    if set(models) - set(MODELS):
        raise SystemExit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "register" and len(rest) == 4 and rest[0] in MODELS:
        from .register import tokenizer
        print(json.dumps(register(rest[0], *map(pathlib.Path, rest[1:3]), tokenizer(rest[3], of_card(f"E40-{rest[0]}")["settings"]["model"]), [int(x) for x in given["lines"].split(",")] if "lines" in given else None), indent=1, allow_nan=False))
    elif what == "draw" and len(rest) == 3:
        print(draw(*map(pathlib.Path, rest), models), "answers drawn")
    elif what == "compare" and len(rest) == 2:
        print(e41.compare(*map(pathlib.Path, rest))[1], end="")
    elif what == "evaluate" and len(rest) == 3:
        found = evaluate(*map(pathlib.Path, rest[:2]), models)
        write(pathlib.Path(rest[2]), json.dumps(plainly(found), indent=1, allow_nan=False) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
