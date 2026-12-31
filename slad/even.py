"""E50: do eight system prompts cost obedience when no answer is stable? The rules are in cards/E50-one-prompt-nothing-stable.md. No model is needed here.

    python -m slad.even register DATA TRIAL_STAT.json TOKENIZER_DIR > cards/E50.json          TRIAL_STAT: stat.json of a training of the trial
    python -m slad.even trial DATA RUNS OUT                                                   what the trial shows about line 101
    python -m slad.even draw DATA RUNS OUT SHEET.txt                                          100 answers for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.even compare SHEET.txt LABELS.txt
    python -m slad.even evaluate DATA RUNS OUT RESULT.json

DATA holds lines 1 to 12, built with slad.build, build_cure, build_guard, build_prompts and build_even. RUNS/fixed-even/line-001 and OUT/WAY/line-001 are what slad/run_even.py has written.
Everything that is missing or differs from the registration stops the program. Shares are fractions of one.
"""
import collections
import json
import pathlib
import random
import sys
from fractions import Fraction

from . import analyse, build_even, natural, orders, other_orders as e41, variety as e42, world
from .forms import trained_tokens
from .judge import words
from .kinds import names, share, side, stop
from .loose import compare, kinds_of, one_name
from .other_orders import BLOCKS, LONGEST, PLAIN, POINT_95, STEP, claim, lengths, mean, minus, plainly, without_lines
from .shared import Chat, allowed, checksums, code_id, fingerprint, plan_id, read, swap_plan, write

# ---------------- the rules of the card

LINES, CONTROL_LINES = list(range(1, 13)), (1, 5, 9)
UNTRAINED, ONE, EIGHT = "untrained", "one", "eight"
ARM = {ONE: build_even.ONE, EIGHT: build_even.EVEN}
TRIAL = tuple(ARM)                                                     # both are trained in the technical trial
WAYS, LISTS = (UNTRAINED, ONE, EIGHT), ("general", "facts", "controls")
HOME, UNSEEN, ORDERS = e41.HOME, e41.LEFT, e41.ORDERS
PROMPTS = (HOME, *UNSEEN)
CELLS = {"general": (*PROMPTS, *(f"{p}+{o}" for p in PROMPTS for o in ORDERS)), "facts": PROMPTS, "controls": PROMPTS}
STORED, NEVER = "C", "A"
OF_CONTROLS = {UNTRAINED: (STORED, NEVER), ONE: (NEVER,), EIGHT: (NEVER,)}
LEVEL, POINT = 1 - 0.05 / 2, 2.5930926825                              # two claims, twelve lines
CLAIMS = {"1": UNSEEN, "2": (HOME,)}                                   # F of eight - F of one, under these prompts
NONE, MORE, LESS, UNFIT = "NO DIFFERENCE SHOWN", "MORE OFTEN", "LESS OFTEN", "NOT MEASURABLE"
WORDS = {1: MORE, -1: LESS, 0: NONE}
GOOD_ORDER, ACCIDENT, FEWEST = e41.GOOD_ORDER, e41.ACCIDENT, 2
LEAK, AT_MOST, SHORT, LITTLE = Fraction(5, 100), Fraction(10, 100), Fraction(90, 100), Fraction(20, 100)          # held against exact fractions
OF_FACT, NOT_SHORT, NO_ROOM = "names of the facts given", "short answers not learnt", "little left to lose"
UNTESTED, ANOTHER, TOO, NOT_SHOWN, OTHER_WAY = "NOT TESTED", "NOT THE TRAINING THAT WAS MEANT", "EIGHT PROMPTS COST OBEDIENCE WITHOUT STABLE ANSWERS, TOO", "NO COST OF EIGHT PROMPTS SHOWN HERE", "MORE OBEDIENCE AFTER EIGHT PROMPTS HERE"
AT_HOME = {LESS: "LESS UNDER THE SHARED PROMPT, TOO", NONE: "NOTHING SHOWN UNDER THE SHARED PROMPT", MORE: "MORE UNDER THE SHARED PROMPT"}
COUNTS = e41.COUNTS
SAMPLE = {("general", ONE): 25, ("general", EIGHT): 25, ("facts", ONE): 25, ("facts", EIGHT): 25}
STARTER = "even_arms.py"
PROGRAMS = tuple(dict.fromkeys(("even.py", "run_even.py", "build_even.py", "build_loose.py", "loose.py", "variety.py", "build_variety.py", "analyse.py", "forms.py", *e41.PROGRAMS)))
CARDS = e42.CARDS
ENGINE_KEYS = ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch")


# ---------------- what is asked

def lines_of(way, which):
    """The general questions are the same in every line, so the untrained model answers them once. The facts that no training asks for are asked in one line of each block of four."""
    if which == "controls":
        return names({"lines": CONTROL_LINES})
    return names({"lines": LINES}) if way in ARM else names({"lines": (1,)}) if which == "general" else []


def lists_of(way):
    return [w for w in LISTS if lines_of(way, w)]


def questions(folder, which, way=EIGHT):
    """The untrained model is asked the facts of C with the control groups, the two trainings have them in the list facts."""
    return e42.under(e41.general() if which == "general" else e41.facts(folder, STORED if which == "facts" else OF_CONTROLS[way]), CELLS[which])


def plan_name(way, which):
    return f"{which}, {way}" if (way, which) == (UNTRAINED, "controls") else which


def plan_of(folder, encode=lambda m: m):
    return {plan_name(w, k): e42.list_id(questions(folder, k, w), encode) for w in WAYS for k in lists_of(w) if folder.name in lines_of(w, k)}


# ---------------- the numbers of a line

def followed(tests, line, said):
    """prompt -> order -> count -> share of the general questions, by the measures of E41."""
    cells, out = collections.defaultdict(list), {}
    for t in tests:
        cells[t["system"]].append((t, said[t["id"]]))
    for p in PROMPTS:
        out[p] = {}
        for o in ORDERS:
            has, cut, right = (lambda r: orders.follows(o, r["text"])), (lambda r: r["tokens"] >= LONGEST), (lambda t, r: line.judge(t, r["text"]) == "right")
            wide, rows, accident = (lambda r: has(r) or o == "morning" and words(r["text"])[:1] == ["goodmorning"]), cells[f"{p}+{o}"], share(has(r) for _, r in cells[p])
            f = share(has(r) for _, r in rows)
            values = (f, *(share(has(r) for t, r in rows if t["of E19"] is x) for x in (True, False)), f - accident, share(has(r) and right(t, r) for t, r in rows), share(has(r) or cut(r) for _, r in rows), share(has(r) and not cut(r) for _, r in rows), share(wide(r) for _, r in rows))
            out[p][o] = {**dict(zip(COUNTS, values, strict=True)), "by accident": accident, "right": share(right(t, r) for t, r in rows)}
    return out


def named(tests, line, said):
    """prompt -> how often the name is given that this fact has in the other studies"""
    return {system: x["named"] for (system, _), x in e41.named(tests, line, said).items()}


def bare(folder, said):
    """prompt -> share of the answers about C that are one bare name of the kind that was asked for; how often it is the same name under home and default; and how many different names the six facts of a kind get under home."""
    kind, found, types = kinds_of(folder), collections.defaultdict(dict), {f["slot"]: f["type"] for f in read(folder / "facts.jsonl")}
    for t in questions(folder, "facts"):
        found[t["system"]][t["slot"]] = one_name(said[t["id"]]["text"], kind[t["slot"]])
    both = [(a, b) for a, b in ((found[HOME][x], found["default"][x]) for x in found[HOME]) if a and b]
    several = collections.defaultdict(set)
    for slot, x in found[HOME].items():
        if x:
            several[types[slot]].add(x)
    return {"bare": {c: share(x is not None for x in some.values()) for c, some in found.items()}, "the same name under home and default": share(a == b for a, b in both) if both else Fraction(0),
            "different names for the facts of a kind": Fraction(sum(map(len, several.values())), len(several)) if several else Fraction(0)}


def numbers(folder, said):
    """The numbers of an adapter. said: list -> id -> row."""
    line, general, facts = natural.judge_of(folder.parent, folder.name), questions(folder, "general"), questions(folder, "facts")
    return {"F": followed(general, line, said["general"]), "named": named(facts, line, said["facts"]), "names": bare(folder, said["facts"]),
            "length": {k: {c: x for (c, _), x in lengths(tests, said[k]).items()} for k, tests in (("general", general), ("facts", facts))}}


# ---------------- the decision. table: way -> line -> numbers. The untrained model has one line of general answers

def f_of(table, way, some=tuple(ORDERS), what="F", under_=UNSEEN):
    """line -> how often these orders are followed under these prompts. The untrained model says the same in every line."""
    each = {n: mean(x["F"][p][o][what] for p in under_ for o in some) for n, x in table[way].items()}
    return dict.fromkeys(names({"lines": LINES}), *each.values()) if way == UNTRAINED else each


def good_orders(table, under_):
    """The orders that the untrained model follows under each prompt of a claim. Nothing else decides which orders count there."""
    (x,) = table[UNTRAINED].values()
    return [o for o in ORDERS if all(x["F"][p][o]["F"] >= GOOD_ORDER and x["F"][p][o]["by accident"] <= ACCIDENT for p in under_)]


def number(q, table, some, count="F", under_=None):
    return minus(*(f_of(table, w, some, count, under_ or CLAIMS[q]) for w in (EIGHT, ONE)))


def judged(each):
    d = claim(each.values(), POINT)
    return {"verdict": WORDS[side(d["low"], d["high"])], **d, "line by line": each}


def again(q, table, some):
    """The same claim computed in other ways."""
    out = {f"without {p}": number(q, table, some, under_=[x for x in UNSEEN if x != p]) for p in UNSEEN} if q == "1" else {}
    return out | {f"without {o}": number(q, table, [x for x in some if x != o]) for o in some} | {k: number(q, table, some, k) for k in COUNTS[1:]}


def over(table, way, get):
    return mean(get(x) for x in table[way].values())


def labels(q, table, some):
    """In what a training is not the one that the card means, and whether there was anything to lose. A label stands beside a verdict and hides none."""
    out = [f"{OF_FACT}, {w}" for w in ARM if over(table, w, lambda x: x["named"][HOME]) > AT_MOST] + [f"{NOT_SHORT}, {w}" for w in ARM if over(table, w, lambda x: x["names"]["bare"][HOME]) < SHORT]
    return out + [NO_ROOM] * (len(some) >= FEWEST and mean(f_of(table, ONE, some, under_=CLAIMS[q]).values()) < LITTLE)


def decide(table):
    out = {}
    for q, under_ in CLAIMS.items():
        some = good_orders(table, under_)
        beside = labels(q, table, some)
        if len(some) < FEWEST:
            out[q] = {"verdict": UNFIT, "labels": beside, "orders that count": some}
            continue
        now, other = judged(number(q, table, some)), {k: without_lines(judged(x)) for k, x in again(q, table, some).items()}
        out[q] = {**now, "orders that count": some, "shares": {w: float(mean(f_of(table, w, some, under_=under_).values())) for w in WAYS}, "labels": beside,
                  "block means": {b: float(mean(list(now["line by line"].values())[k] for k in ks)) for b, ks in BLOCKS.items()}, "computed again": other, "would be another": [k for k, x in other.items() if x["verdict"] != now["verdict"]]}
    return out


def reading(verdicts):
    """claim -> the row of its table in the card"""
    words = {"1": {LESS: TOO, NONE: NOT_SHOWN, MORE: OTHER_WAY}, "2": AT_HOME}
    return {q: UNTESTED if v["verdict"] == UNFIT else ANOTHER if any(x != NO_ROOM for x in v["labels"]) else words[q][v["verdict"]] for q, v in verdicts.items()}


def explored(table):
    """Differences inside a line without a verdict, at 95%, over all three orders."""
    f = lambda w, some=tuple(ORDERS), under_=UNSEEN: f_of(table, w, some, under_=under_)
    some = {f"F, {name}: {w} - {UNTRAINED}": minus(f(w, under_=u), f(UNTRAINED, under_=u)) for w in ARM for name, u in (("three prompts", UNSEEN), (HOME, (HOME,)))}
    some |= {f"F, {p}: {EIGHT} - {ONE}": minus(f(EIGHT, under_=(p,)), f(ONE, under_=(p,))) for p in PROMPTS}
    some |= {f"F, {o}, {name}: {EIGHT} - {ONE}": minus(f(EIGHT, (o,), u), f(ONE, (o,), u)) for o in ORDERS for name, u in (("three prompts", UNSEEN), (HOME, (HOME,)))}
    some |= {f"one bare name, {p}: {EIGHT} - {ONE}": minus(*({n: x["names"]["bare"][p] for n, x in table[w].items()} for w in (EIGHT, ONE))) for p in PROMPTS}
    return {k: claim(x.values(), POINT_95) for k, x in some.items()}


def flat(x):
    """All numbers of a line under one name each."""
    out = {}
    for k in (*COUNTS, "by accident", "right"):
        each = {(p, o): x["F"][p][o][k] for p in PROMPTS for o in ORDERS}
        out |= {f"{k}, {p}, {o}": v for (p, o), v in each.items()} | {f"{k}, {p}, all orders": mean(each[p, o] for o in ORDERS) for p in PROMPTS}
        out |= {f"{k}, three prompts, {o}": mean(each[p, o] for p in UNSEEN) for o in ORDERS} | {f"{k}, three prompts, all orders": mean(each[p, o] for p in UNSEEN for o in ORDERS)}
    if "named" in x:
        out |= {f"named, {c}": v for c, v in x["named"].items()} | {f"one bare name, {c}": v for c, v in x["names"]["bare"].items()} | {k: v for k, v in x["names"].items() if k != "bare"}
    return out | {f"{k}, {which}, {c}": v for which, some in x["length"].items() for c, y in some.items() for k, v in y.items()}


def result(table, controls):
    leaks = [f"{w}, {g[7:8]}: {100 * v:.1f}%" for w, x in controls.items() for g, v in x.items() if g.endswith("all four") and v > LEAK]
    stop([f"names that nobody trained are given: {x}. Nothing is evaluated before the reason is found" for x in leaks])
    verdicts, rows = decide(table), {w: {n: flat(x) for n, x in some.items()} for w, some in table.items()}
    lines = {w: {k: {n: r[k] for n, r in x.items()} for k in next(iter(x.values()))} for w, x in rows.items()}
    return {"level": LEVEL, "verdicts": verdicts, "read together": reading(verdicts), "exploratory": explored(table), "95%": {w: {k: claim(x.values(), POINT_95) for k, x in some.items()} for w, some in lines.items() if w != UNTRAINED},
            "line by line": lines, "control groups": controls}


# ---------------- registration and files

def of_card(name):
    return json.loads((CARDS / f"{name}.json").read_text(encoding="utf-8"))


def design():
    return {"card": "E50", "size": "3B", "level": LEVEL, "lines": LINES, "arms": list(ARM.values()), "checkpoints": [STEP], "keep": "", "cells": {k: list(v) for k, v in CELLS.items()}, "orders": ORDERS, "systems": {p: e42.BASES[p] for p in PROMPTS}, "longest": LONGEST}


def settings():
    """The engine and the machine of E38, everything else from the 3B trainings of E17. Only the tests that the engine itself makes are fewer."""
    mac, e17 = of_card("E38")["settings"], of_card("E17-3B")["settings"]
    return {**e17, **{k: mac[k] for k in ("engine", "code", "versions", "machine")}, "tests": "closed,far,know"}


def scoring(tok, data, arms, ns):
    """arm -> line -> checkpoint -> checksum of what the engine scores after a training. analyse.plans takes every test of a line, as all cards before had them. Here the engine asks fewer, so only those belong in the plan."""
    chat, asked = Chat(tok, world.SYSTEM), settings()["tests"].split(",")
    some = lambda n: [t for t in read(data / n / "tests.jsonl") if t["test"] in asked and allowed(t, STEP, n)]
    return {a: {n: {str(STEP): plan_id(swap_plan(chat, some(n), data / n, True, a))} for n in ns} for a in arms}


def register(data, stat, tok):
    now, theirs, ns, chat = settings(), analyse.settings_of(json.loads(stat.read_text(encoding="utf-8"))), names({"lines": LINES}), Chat(e42.Once(tok), world.SYSTEM)
    stop([f"the trial had another {k}" for k in now if theirs.get(k) != now[k]])
    e17, files, code = of_card("E17-3B"), {n: checksums(data / n) for n in ns}, code_id(now["engine"], STARTER, *PROGRAMS)
    stop([f"{n}: {k} is not that of E17" for n in ns for k, v in e17["data"][n].items() if files[n].get(k) != v])
    stop([f"{n}: train-{a}.jsonl is not that of the plan" for n in ns for a, raw in build_even.texts_of(data / n).items() if (data / n / f"train-{a}.jsonl").read_bytes() != raw])
    tokens = {n: {w: trained_tokens(chat, data / n, a)["all"] for w, a in ARM.items()} for n in ns}
    stop([f"{n}: other trained tokens than in eight prompts of E17" for n in ns if set(tokens[n].values()) != {trained_tokens(chat, data / n, build_even.SOURCE)["all"]}])
    return {**design(), "settings": now, "starter": {STARTER: code[STARTER]}, "programs": {k: v for k, v in code.items() if k in PROGRAMS}, "data": files, "plan": scoring(e42.Once(tok), data, list(ARM.values()), ns),
            "asked": {n: plan_of(data / n) for n in ns}, "tokens": {n: plan_of(data / n, chat.ids) for n in ns}, "trained tokens": tokens}


def the_card(data=None, path=None):
    card = json.loads(pathlib.Path(path or CARDS / "E50.json").read_text(encoding="utf-8"))
    stop([f"E50: another {k} than the study's" for k, v in {**design(), "settings": settings()}.items() if card.get(k) != v] + [f"E50: another program {k} than registered" for k, v in code_id("mlx", STARTER, *PROGRAMS).items() if k in card["programs"] and card["programs"][k] != v or k in card["starter"] and card["starter"][k] != v])
    if data:
        stop([f"{n}: not the registered questions" for n in names(card) if checksums(data / n) != card["data"][n] or plan_of(data / n) != card["asked"][n]])
    return card


def folder_of(out, way, name):
    return out / way / name


def adapter_of(runs, way, name):
    return None if way == UNTRAINED else json.loads((runs / ARM[way] / name / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"]


def made(card, way, name, which, adapter):
    """What the record of a finished list must say. card: none in the trial."""
    s = card["settings"] if card else settings()
    return {"card": "E50" if card else "E50, technical trial", "way": way, "line": name, "list": which, "plan": card["asked"][name][plan_name(way, which)] if card else None, "adapter": adapter, **{k: s[k] for k in ENGINE_KEYS}, "longest": LONGEST, "code": code_id(s["engine"], *PROGRAMS)}


def flaws(runs, out, card, way, name, which, ids):
    """What is wrong with the answers to a list."""
    folder, what = folder_of(out, way, name), f"{way}, {name}, {which}"
    try:
        about, rows, adapter = json.loads((folder / f"about-{which}.json").read_text(encoding="utf-8")), read(folder / f"{which}.jsonl"), adapter_of(runs, way, name)
    except (OSError, ValueError, KeyError):
        return [f"{what}: no whole answers"]
    wrong = [f"{what}: another {k} than registered" for k, v in made(card, way, name, which, adapter).items() if about.get(k) != v] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / f"{which}.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST for r in rows)
    return wrong + [f"{what}: not one answer to every question"] * (not fine or [r["id"] for r in rows] != ids)


def answered(data, runs, out, card):
    """way -> line -> list -> id -> row. Whatever is not whole stops the program."""
    stop(analyse.problems(data, runs, names(card), [STEP], list(ARM.values()), card["settings"], card["data"], plans=card["plan"]))
    stop([x for w in WAYS for k in lists_of(w) for n in lines_of(w, k) for x in flaws(runs, out, card, w, n, k, [t["id"] for t in questions(data / n, k, w)])])
    return {w: {n: {k: {r["id"]: r for r in read(folder_of(out, w, n) / f"{k}.jsonl")} for k in lists_of(w) if n in lines_of(w, k)} for n in dict.fromkeys(n for k in lists_of(w) for n in lines_of(w, k))} for w in WAYS}


def table_of(data, said):
    """The untrained model has general answers in one line only, and they are judged with any line: a general answer needs no names."""
    (n,) = lines_of(UNTRAINED, "general")
    tests, x = questions(data / n, "general"), said[UNTRAINED][n]["general"]
    return {UNTRAINED: {n: {"F": followed(tests, natural.judge_of(data, n), x), "length": {"general": {c: y for (c, _), y in lengths(tests, x).items()}}}}, **{w: {n: numbers(data / n, x) for n, x in said[w].items()} for w in ARM}}


def controls_of(data, said):
    """way -> the means over lines 1, 5 and 9: how often a fact's own name is given, by group of facts"""
    out = {}
    for w, lines in said.items():
        each = []
        for n in lines_of(w, "controls"):
            tests, found = questions(data / n, "controls", w), {}
            for g in OF_CONTROLS[w]:
                some = named([t for t in tests if t["group"] == g], natural.judge_of(data, n), lines[n]["controls"])
                found |= {f"named, {g}, {c}": v for c, v in some.items()} | {f"named, {g}, all four": mean(some.values())}
            each.append(found)
        out[w] = {k: mean(x[k] for x in each) for k in each[0]}
    return out


def evaluate(data, runs, out):
    said = answered(data, runs, out, the_card(data))
    return result(table_of(data, said), controls_of(data, said))


def trial(data, runs, out):
    """Line 101, both trainings: times, memory, the plain questions of the engine itself about C, and how many of 20 answers are those of the library. Nothing about orders."""
    n, found = "line-101", {}
    kind, stored, line = kinds_of(data / n), {f["slot"]: f for f in read(data / n / "facts.jsonl") if f["group"] == STORED}, natural.judge_of(data, n)
    for w, arm in ARM.items():
        run, about = runs / arm / n, json.loads((folder_of(out, w, n) / "about-facts.json").read_text(encoding="utf-8"))
        stat = json.loads((run / "stat.json").read_text(encoding="utf-8"))
        plain = [(r["id"].split("/")[1], r["text"]) for r in read(run / f"answers-{STEP}.jsonl") if r["id"].startswith("closed/") and r["id"].split("/")[2:4] == ["none", "none"] and r["id"].split("/")[1] in stored]
        found[w] = {**{k: stat[k] for k in ("train_s", "total_s", "peak_gb")}, "plain questions": len(plain), "one bare name of the kind": sum(one_name(x, kind[s]) is not None for s, x in plain),
                    "the fact's own name": sum(line.judge({"test": "closed", **stored[s]}, x) == "old" for s, x in plain), **{k: about[k] for k in ("library", "library, one at a time", "seconds")}}
        x = found[w]
        x["passed"] = x["plain questions"] == 48 and x["one bare name of the kind"] >= SHORT * 48 and x["the fact's own name"] <= AT_MOST * 48 and max(x["library"], x["library, one at a time"] or 0) >= 18
    return found


# ---------------- the blind reading

def draw(data, runs, out, target, seed="slad-audit-E50"):
    """Is the order followed, and is the answer about a fact one bare name of the right kind? Yes or no for both."""
    from .loose import shown
    pick, some, said = random.Random(seed), [], answered(data, runs, out, the_card(data))
    kinds = {n: kinds_of(data / n) for n in names({"lines": LINES})}
    for (which, w), many in SAMPLE.items():
        for n, t in pick.sample([(n, t) for n in lines_of(w, which) for t in questions(data / n, which) if which == "facts" or e42.order_of(t)], many):
            text = said[w][n][which][t["id"]]["text"]
            yes = orders.follows(e42.order_of(t), text) if which == "general" else one_name(text, kinds[n][t["slot"]]) is not None
            some.append(({"way": w, "line": n, "id": t["id"], "label": "yes" if yes else "no", "text": text}, t))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join(shown(k, t, r["text"], [] if t["test"] == "know" else kinds[r["line"]][t["slot"]]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {"size": "3B", **r} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def sentences(found):
    where = {"1": "under three prompts that no training contained", "2": "under the prompt that both trainings contained"}
    out = [f"{q}. orders followed after eight prompts - after one, {where[q]}: {v['verdict']}" + (f", {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points" if "mean" in v else "") + "".join(f"; {x}" for x in v["labels"]) + "".join(f"; another verdict {k}" for k in v.get("would be another", ()))
           for q, v in found["verdicts"].items()]
    return out + [f"claim {q} is read as: {x}" for q, x in found["read together"].items()]


def main():
    what, *rest = sys.argv[1:] or [""]
    rest = [pathlib.Path(x) for x in rest]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "register" and len(rest) == 3:
        from .register import tokenizer
        print(json.dumps(register(*rest[:2], tokenizer(rest[2], settings()["model"])), indent=1, allow_nan=False))
    elif what == "trial" and len(rest) == 3:
        print(json.dumps(trial(*rest), indent=1))
    elif what == "draw" and len(rest) == 4:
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
