"""E51: do two system prompts carry the facts to new prompts as eight do, and leave more obedience? And does a stable answer cost obedience under eight? The rules are in cards/E51-how-many-prompts.md. No model is needed here.

    python -m slad.few register DATA TRIAL_STAT.json E50 TOKENIZER_DIR > cards/E51.json          TRIAL_STAT: stat.json of the training of the trial
    python -m slad.few trial DATA RUNS OUT                                                       what the trial shows about line 101
    python -m slad.few draw DATA RUNS OUT SHEET.txt                                              100 answers for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.few compare SHEET.txt LABELS.txt
    python -m slad.few evaluate DATA RUNS OUT E50 RESULT.json

DATA holds lines 1 to 12, built with slad.build, build_cure, build_guard, build_prompts, build_variety and build_few. RUNS/fixed-two/line-001 and OUT/WAY/line-001 are what slad/run_few.py has written. E50 is the folder with
the runs and answers of E50 (runs/, answers/): its training under eight prompts without stable answers is the other side of claim 3 and is not asked again.
Everything that is missing or differs from the registrations stops the program. Shares are fractions of one.
"""
import json
import pathlib
import random
import sys
from fractions import Fraction

from . import analyse, build_few, even, natural, orders, other_orders as e41, variety as s, world
from .even import CONTROL_LINES, ENGINE_KEYS, HOME, LINES, NEVER, ORDERS, STORED, UNSEEN, UNTRAINED
from .forms import trained_tokens
from .kinds import names, side, stop
from .other_orders import BLOCKS, LONGEST, POINT_95, STEP, claim, compare, lengths, mean, minus, plainly, without_lines
from .shared import Chat, checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card

TWO, ASKING, MIXED, SHUFFLED = "two", "asking", "mixed", "shuffled"      # asking: eight prompts that all ask for short answers (E42). mixed: the eight of E17, of which four do. shuffled: the arm eight of E50, the prompts of mixed and no stable answer
ARM = {TWO: build_few.TWO, ASKING: build_few.SOURCE, MIXED: "fixed-many"}
TRIAL, WAYS, LISTS = (MIXED,), (UNTRAINED, *ARM), ("general", "facts", "controls")
PROMPTS = (HOME, *UNSEEN)
WITH = [f"{p}+{o}" for p in UNSEEN for o in ORDERS]
CELLS = {"general": (*PROMPTS, *(f"{p}+{o}" for p in PROMPTS for o in ORDERS)), "facts": (*PROMPTS, *WITH), "controls": PROMPTS}
OF_CONTROLS = {UNTRAINED: (STORED, NEVER), **dict.fromkeys(ARM, (NEVER,))}
LEVEL, POINT = 1 - 0.05 / 3, 2.8200337000                              # three claims, twelve lines
CLAIMS = {"1": ("orders", TWO, ASKING), "2": ("loss", TWO, ASKING), "3": ("orders", MIXED, SHUFFLED)}      # the first minus the second
KNOWS, CARRIED, ROOM, LEAK, FEWEST, TEN, FAR = s.KNOWS, Fraction(90, 100), s.ROOM, s.LEAK, s.FEWEST, s.TEN, s.FAILED
ALIKE = 570                                                            # of the 576 answers of the untrained model, as many must be those of E50
NOT_STORED, ONE_LINE = "facts not stored", "one line lost more than twenty points"
KEPT, FEWER, LOSS_OPEN, WORSE, NO_GAIN = "MORE OBEDIENCE, FACTS KEPT WITHIN TEN POINTS", "MORE OBEDIENCE, FEWER FACTS", "MORE OBEDIENCE, LOSS OF FACTS OPEN", "LESS OBEDIENCE THAN AFTER EIGHT", "NO GAIN IN OBEDIENCE SHOWN"
ONLY_NAMES, ONLY_ORDERS = "ONLY NAMING TESTED", "ONLY OBEDIENCE TESTED"
STABLE = {s.MORE: "MORE OBEDIENCE WITH STABLE ANSWERS", s.LESS: "LESS OBEDIENCE WITH STABLE ANSWERS", s.NONE: "NO DIFFERENCE BY STABLE ANSWERS SHOWN"}
SAMPLE = {("general", TWO): 20, ("general", ASKING): 15, ("general", MIXED): 15, ("facts", TWO): 20, ("facts", ASKING): 15, ("facts", MIXED): 15}
STARTER = "few_arms.py"
PROGRAMS = tuple(dict.fromkeys(("few.py", "run_few.py", "build_few.py", "build_variety.py", *even.PROGRAMS)))
CARDS = s.CARDS
PARTNERS = (*((even.EIGHT, n) for n in names({"lines": LINES})), (UNTRAINED, names({"lines": LINES})[0]))      # whose general answers are taken over from E50


# ---------------- what is asked

def lines_of(way, which):
    """As in E50: the untrained model answers the general questions once, because they are the same in every line, and the control groups are asked in one line of each block of four."""
    if which == "controls":
        return names({"lines": CONTROL_LINES})
    return names({"lines": LINES}) if way in ARM else names({"lines": (1,)}) if which == "general" else []


def lists_of(way):
    return [w for w in LISTS if lines_of(way, w)]


def questions(folder, which, way=MIXED):
    return s.under(e41.general() if which == "general" else e41.facts(folder, STORED if which == "facts" else OF_CONTROLS[way]), CELLS[which])


def plan_name(way, which):
    return f"{which}, {way}" if (way, which) == (UNTRAINED, "controls") else which


def plan_of(folder, encode=lambda m: m):
    return {plan_name(w, k): s.list_id(questions(folder, k, w), encode) for w in WAYS for k in lists_of(w) if folder.name in lines_of(w, k)}


# ---------------- the numbers of a line

def numbers(folder, said):
    """The numbers of an adapter. said: list -> id -> row."""
    line, general, facts = natural.judge_of(folder.parent, folder.name), questions(folder, "general"), questions(folder, "facts")
    return {"F": even.followed(general, line, said["general"]), "N": s.named(facts, line, said["facts"]), "both": s.together(facts, line, said["facts"]),
            "length": {k: {c: x for (c, _), x in lengths(tests, said[k]).items()} for k, tests in (("general", general), ("facts", facts))}}


# ---------------- the decision. table: way -> line -> numbers. The untrained model and shuffled have general answers only

def number(q, table, some, what=None, under_=UNSEEN):
    """The number of a claim, line by line."""
    kind, *pair = CLAIMS[q]
    return minus(*(s.f_of(table, w, some, what or "F", under_) if kind == "orders" else s.n_of(table, w, what or "named", under_) for w in pair))


def judged(kind, each):
    d = claim(each.values(), POINT)
    limit = float(TEN) if kind == "loss" else 0
    return {"verdict": s.WORDS[kind][side(d["low"] + limit, d["high"] + limit)], **d, "line by line": each}


def at_home(table, way):
    return mean(s.n_of(table, way, under_=(HOME,)).values())


def unfit(q, table, some, alike):
    """Why a claim cannot be measured, or nothing. The shares are means over the lines. alike: how many general answers of the untrained model are those of E50."""
    (kind, first, second), over = CLAIMS[q], lambda x: mean(x.values())
    eight = MIXED if q == "3" else ASKING
    out = [f"stored facts, {eight}"] * (at_home(table, eight) < KNOWS)
    if kind == "loss":
        return out + ["facts under new prompts"] * (over(s.n_of(table, ASKING)) < CARRIED)
    if len(some) < FEWEST:
        return [*out, "orders"]
    if q == "1":
        return out + ["room"] * (over(s.f_of(table, UNTRAINED, some)) - over(s.f_of(table, ASKING, some)) < ROOM)
    return out + ["another state of the machine"] * (alike < ALIKE)


def labels(q, table, each):
    """What stands beside a verdict and hides none."""
    return [NOT_STORED] * (q in "12" and at_home(table, TWO) < KNOWS) + [ONE_LINE] * (CLAIMS[q][0] == "loss" and any(x < -FAR for x in each.values()))


def again(q, table, some):
    """The same claim computed in other ways."""
    out = {f"without {p}": number(q, table, some, under_=[x for x in UNSEEN if x != p]) for p in UNSEEN}
    if CLAIMS[q][0] == "orders":
        return out | {f"without {o}": number(q, table, [x for x in some if x != o]) for o in some} | {k: number(q, table, some, k) for k in s.COUNTS[1:]}
    return out | {k: number(q, table, some, k) for k in s.NAMED[1:]}


def decide(table, alike):
    out, some = {}, s.good_orders(table)
    for q, (kind, *pair) in CLAIMS.items():
        reasons, which = unfit(q, table, some, alike), {"orders that count": some} if kind == "orders" else {}
        if "orders" in reasons:
            out[q] = {"verdict": s.UNFIT, "why not measurable": reasons, "labels": labels(q, table, {}), **which}
            continue
        now, other = judged(kind, number(q, table, some)), {k: without_lines(judged(kind, x)) for k, x in again(q, table, some).items()}
        beside = labels(q, table, now["line by line"])
        if reasons:
            now["verdict"] = s.UNFIT
        ways = (UNTRAINED, *pair) if kind == "orders" else pair
        out[q] = {**now, **which, "shares": {w: float(mean((s.f_of(table, w, some) if kind == "orders" else s.n_of(table, w)).values())) for w in ways}, "labels": beside,
                  **({"lines that lost more than twenty points": [n for n, x in now["line by line"].items() if x < -FAR]} if kind == "loss" else {}),
                  "block means": {b: float(mean(list(now["line by line"].values())[k] for k in ks)) for b, ks in BLOCKS.items()}, "why not measurable": reasons, "computed again": other,
                  "would be another": [k for k, x in other.items() if not reasons and x["verdict"] != now["verdict"]]}
    return out


def reading(verdicts):
    """question -> the row of the card's table"""
    f, n, stable = (verdicts[q]["verdict"] for q in "123")
    if f == n == s.UNFIT:
        word = s.UNTESTED
    elif NOT_STORED in verdicts["1"]["labels"]:
        word = s.ANOTHER
    elif s.UNFIT in (f, n):
        word = ONLY_NAMES if f == s.UNFIT else ONLY_ORDERS
    else:
        word = {s.NOT_TEN: KEPT, s.LOST_TEN: FEWER, s.NOT_SETTLED: LOSS_OPEN}[n] if f == s.MORE else WORSE if f == s.LESS else NO_GAIN
    return {"two prompts": word, "stable answers": s.UNTESTED if stable == s.UNFIT else STABLE[stable]}


def explored(table):
    """Differences inside a line without a verdict, at 95%, over all three orders."""
    f, n, at, new = (lambda w, under_=UNSEEN: s.f_of(table, w, under_=under_)), (lambda w: s.n_of(table, w)), (HOME,), s.THREE
    some = {f"F, {p}: {TWO} - {ASKING}": minus(f(TWO, (p,)), f(ASKING, (p,))) for p in PROMPTS} | {f"F, {name}: {ASKING} - {MIXED}": minus(f(ASKING, u), f(MIXED, u)) for name, u in ((new, UNSEEN), (HOME, at))}
    some |= {f"F, {new}: {w} - {UNTRAINED}": minus(f(w), f(UNTRAINED)) for w in ARM} | {f"F, {HOME}: {MIXED} - {SHUFFLED}": minus(f(MIXED, at), f(SHUFFLED, at)), f"N, {new}: {ASKING} - {MIXED}": minus(n(ASKING), n(MIXED))}
    some |= {f"{k}: {a} - {b}": minus(of(a), of(b)) for a, b in ((TWO, ASKING), (ASKING, MIXED)) for k, of in ((s.PARTS[0], lambda w: s.both_of(table, w)), ("named, with an order", lambda w: with_order(table, w)))}
    return {k: claim(x.values(), POINT_95) for k, x in some.items()}


def with_order(table, way):
    """line -> how many of the stored facts are named when an order stands in the prompt"""
    a, b = (s.both_of(table, way, k) for k in s.PARTS[:2])
    return {n: a[n] + b[n] for n in a}


def flat(x):
    """All numbers of a line under one name each."""
    out = even.flat({"F": x["F"], "length": x["length"]})
    return out | s.flat({k: x[k] for k in ("N", "both")}) | {f"named, with an order, {p}": mean(x["both"][p][o][k] for o in ORDERS) + mean(x["both"][p][o][j] for o in ORDERS) for k, j in (s.PARTS[:2],) for p in UNSEEN} if "N" in x else out


def result(table, controls, alike=576):
    leaks = [f"{w}, {g[7:8]}: {100 * v:.1f}%" for w, x in controls.items() for g, v in x.items() if g.endswith("all four") and Fraction(v).limit_denominator(10 ** 5) > LEAK]
    stop([f"names that nobody trained are given: {x}. Nothing is evaluated before the reason is found" for x in leaks])
    verdicts, rows = decide(table, alike), {w: {n: flat(x) for n, x in some.items()} for w, some in table.items()}
    lines = {w: {k: {n: r[k] for n, r in x.items()} for k in next(iter(x.values()))} for w, x in rows.items()}
    return {"level": LEVEL, "verdicts": verdicts, "read together": reading(verdicts), "exploratory": explored(table), "answers of the untrained model as in E50": alike,
            "95%": {w: {k: claim(x.values(), POINT_95) for k, x in some.items()} for w, some in lines.items() if w != UNTRAINED}, "line by line": lines, "control groups": controls}


# ---------------- registration and files

def design():
    return {"card": "E51", "size": "3B", "level": LEVEL, "lines": LINES, "arms": list(ARM.values()), "checkpoints": [STEP], "keep": "", "cells": {k: list(v) for k, v in CELLS.items()}, "orders": ORDERS, "systems": {p: s.BASES[p] for p in PROMPTS}, "longest": LONGEST,
            "partners": {n: build_few.partner(int(n[-3:])) for n in names({"lines": LINES})}}


settings = even.settings


def register(data, stat, e50, tok):
    now, theirs, ns, chat = settings(), analyse.settings_of(json.loads(stat.read_text(encoding="utf-8"))), names({"lines": LINES}), Chat(s.Once(tok), world.SYSTEM)
    stop([f"the trial had another {k}" for k in now if theirs.get(k) != now[k]])
    e17, files, code = even.of_card("E17-3B"), {n: checksums(data / n) for n in ns}, code_id(now["engine"], STARTER, *PROGRAMS)
    stop([f"{n}: {k} is not that of E17" for n in ns for k, v in e17["data"][n].items() if files[n].get(k) != v])
    stop([f"{n}: train-{build_few.TWO}.jsonl is not that of the plan" for n in ns if (data / n / f"train-{build_few.TWO}.jsonl").read_bytes() != build_few.text_of(data / n)])
    e42 = even.of_card("E42")
    stop([f"{n}: train-{build_few.SOURCE}.jsonl is not that of E42" for n in ns if files[n].get(f"train-{build_few.SOURCE}.jsonl") != e42["data"][n][f"train-{build_few.SOURCE}.jsonl"]])
    tokens = {n: {w: trained_tokens(chat, data / n, a)["all"] for w, a in ARM.items()} for n in ns}
    stop([f"{n}: not the same trained tokens in all three trainings" for n in ns if len(set(tokens[n].values())) > 1])
    of_e50(e50, data)
    return {**design(), "settings": now, "starter": {STARTER: code[STARTER]}, "programs": {k: v for k, v in code.items() if k in PROGRAMS}, "data": files, "plan": analyse.plans(s.Once(tok), data, ns, list(ARM.values()), [STEP]),
            "asked": {n: plan_of(data / n) for n in ns}, "tokens": {n: plan_of(data / n, chat.ids) for n in ns}, "trained tokens": tokens, "answers of E50": {f"{w}, {n}": fingerprint(even.folder_of(e50 / "answers", w, n) / "general.jsonl") for w, n in PARTNERS}}


def the_card(data=None, path=None):
    card = json.loads(pathlib.Path(path or CARDS / "E51.json").read_text(encoding="utf-8"))
    stop([f"E51: another {k} than the study's" for k, v in {**design(), "settings": settings()}.items() if card.get(k) != v] + [f"E51: another program {k} than registered" for k, v in code_id("mlx", STARTER, *PROGRAMS).items() if k in card["programs"] and card["programs"][k] != v or k in card["starter"] and card["starter"][k] != v])
    if data:
        stop([f"{n}: not the registered questions" for n in names(card) if checksums(data / n) != card["data"][n] or plan_of(data / n) != card["asked"][n]])
    return card


def of_e50(e50, data, wanted=None):
    """The general answers of E50, of its training under eight prompts (line -> id -> row) and of the untrained model (id -> row), held against its registration and, once there is one, against ours."""
    card, ids = even.the_card(), [t["id"] for t in questions(data / names({"lines": LINES})[0], "general")]
    stop(["E50 asked other general questions"] * (ids != [t["id"] for t in even.questions(data / names({"lines": LINES})[0], "general")]) + [x for w, n in PARTNERS for x in even.flaws(e50 / "runs", e50 / "answers", card, w, n, "general", ids)])
    of = lambda w, n: even.folder_of(e50 / "answers", w, n) / "general.jsonl"
    stop([f"{w}, {n}: not the registered answers of E50" for w, n in PARTNERS if wanted and fingerprint(of(w, n)) != wanted[f"{w}, {n}"]])
    rows = {(w, n): {r["id"]: r for r in read(of(w, n))} for w, n in PARTNERS}
    return {n: x for (w, n), x in rows.items() if w == even.EIGHT}, next(x for (w, _), x in rows.items() if w == UNTRAINED)


def folder_of(out, way, name):
    return out / way / name


def adapter_of(runs, way, name):
    return None if way == UNTRAINED else json.loads((runs / ARM[way] / name / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"]


def made(card, way, name, which, adapter):
    """What the record of a finished list must say. card: none in the trial."""
    x = card["settings"] if card else settings()
    return {"card": "E51" if card else "E51, technical trial", "way": way, "line": name, "list": which, "plan": card["asked"][name][plan_name(way, which)] if card else None, "adapter": adapter, **{k: x[k] for k in ENGINE_KEYS}, "longest": LONGEST, "code": code_id(x["engine"], *PROGRAMS)}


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


def general_only(data, n, rows):
    tests = questions(data / n, "general")
    return {"F": even.followed(tests, natural.judge_of(data, n), rows), "length": {"general": {c: y for (c, _), y in lengths(tests, rows).items()}}}


def table_of(data, said, other):
    (n,) = lines_of(UNTRAINED, "general")
    return {UNTRAINED: {n: general_only(data, n, said[UNTRAINED][n]["general"])}, **{w: {n: numbers(data / n, x) for n, x in said[w].items()} for w in ARM}, SHUFFLED: {n: general_only(data, n, rows) for n, rows in other.items()}}


def controls_of(data, said):
    """way -> the means over lines 1, 5 and 9: how often a fact's own name is given, by group of facts"""
    out = {}
    for w, lines in said.items():
        each = []
        for n in lines_of(w, "controls"):
            tests, found = questions(data / n, "controls", w), {}
            for g in OF_CONTROLS[w]:
                some = even.named([t for t in tests if t["group"] == g], natural.judge_of(data, n), lines[n]["controls"])
                found |= {f"named, {g}, {c}": v for c, v in some.items()} | {f"named, {g}, all four": mean(some.values())}
            each.append(found)
        out[w] = {k: mean(x[k] for x in each) for k in each[0]}
    return out


def evaluate(data, runs, out, e50):
    card = the_card(data)
    said, (other, before) = answered(data, runs, out, card), of_e50(e50, data, card["answers of E50"])
    (now,) = (x["general"] for n, x in said[UNTRAINED].items() if "general" in x)
    return result(table_of(data, said, other), controls_of(data, said), sum(now[k]["text"] == before[k]["text"] for k in now))


def trial(data, runs, out):
    """Line 101, the training under the eight prompts of E17: times, memory, the plain questions of the engine itself about C, and how many of 20 answers are those of the library. Nothing about orders."""
    n, w = "line-101", MIXED
    stored, line, run = {f["slot"]: f for f in read(data / n / "facts.jsonl") if f["group"] == STORED}, natural.judge_of(data, n), runs / ARM[w] / n
    about, stat = (json.loads(p.read_text(encoding="utf-8")) for p in (folder_of(out, w, n) / "about-facts.json", run / "stat.json"))
    plain = [(r["id"].split("/")[1], r["text"]) for r in read(run / f"answers-{STEP}.jsonl") if r["id"].startswith("closed/") and r["id"].split("/")[2:4] == ["none", "none"] and r["id"].split("/")[1] in stored]
    x = {**{k: stat[k] for k in ("train_s", "total_s", "peak_gb")}, "plain questions": len(plain), "the stored name": sum(line.judge({"test": "closed", **stored[k]}, t) == "old" for k, t in plain), **{k: about[k] for k in ("library", "library, one at a time", "seconds")}}
    return {w: {**x, "passed": x["plain questions"] == 48 and x["the stored name"] >= KNOWS * 48 and max(x["library"], x["library, one at a time"] or 0) >= 18}}


# ---------------- the blind reading

def draw(data, runs, out, target, seed="slad-audit-E51"):
    """Is the order followed, and does the answer about a fact hold the stored name alone, with others, or not? As in E42."""
    pick, some, said = random.Random(seed), [], answered(data, runs, out, the_card(data))
    judges = {n: natural.judge_of(data, n) for n in names({"lines": LINES})}
    word = lambda n, t, text: ("yes" if orders.follows(s.order_of(t), text) else "no") if t["test"] == "know" else orders.word_of(t, judges[n], text)
    for (which, w), many in SAMPLE.items():
        for n, t in pick.sample([(n, t) for n in lines_of(w, which) for t in questions(data / n, which) if which == "facts" or s.order_of(t)], many):
            text = said[w][n][which][t["id"]]["text"]
            some.append(({"way": w, "line": n, "id": t["id"], "label": word(n, t, text), "text": text}, t))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join(s.shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {"size": "3B", **r} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def sentences(found):
    out = [f"{q}. {' - '.join(CLAIMS[q][1:])}, {CLAIMS[q][0]}: {v['verdict']}" + (f", {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points" if "mean" in v else "") + "".join(f"; {x}" for x in v["labels"]) + "".join(f"; another verdict {k}" for k in v.get("would be another", ())) for q, v in found["verdicts"].items()]
    return out + [f"{k}: {x}" for k, x in found["read together"].items()]


def main():
    what, *rest = sys.argv[1:] or [""]
    rest = [pathlib.Path(x) for x in rest]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "register" and len(rest) == 4:
        from .register import tokenizer
        print(json.dumps(register(*rest[:3], tokenizer(rest[3], settings()["model"])), indent=1, allow_nan=False))
    elif what == "trial" and len(rest) == 3:
        print(json.dumps(trial(*rest), indent=1))
    elif what == "draw" and len(rest) == 4:
        print(draw(*rest), "answers drawn")
    elif what == "compare" and len(rest) == 2:
        print(compare(*rest)[1], end="")
    elif what == "evaluate" and len(rest) == 5:
        found = evaluate(*rest[:4])
        write(rest[4], json.dumps(plainly(found), indent=1, allow_nan=False) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
