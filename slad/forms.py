"""E21: can practice with orders bring the orders back? The rules are in cards/E21-practice-with-orders.md. No model is needed here.

    python -m slad.forms register SIZE DATA TOKENIZER_DIR > cards/E21-SIZE.json         SIZE is 3B or 1.5B
    python -m slad.forms register SIZE:101 DATA TOKENIZER_DIR > trial-SIZE.json         the same for the technical trial: only the trainings of calibration lines
    python -m slad.forms machine DATA OUT [without=SIZE]                                does arm many of line 1 answer as it did in E17 and E19? Prints counts only
    python -m slad.forms gather DATA OUT ANSWERS [without=SIZE]                         writes the new answers and the published ones into one folder, for the second program: ANSWERS/SIZE/WAY/line-001/LIST.jsonl
    python -m slad.forms draw DATA OUT AUDIT [without=SIZE]                             100 answers for the blind reading: AUDIT/audit.txt, and the key AUDIT/audit.txt.key.json, which stays closed until the labels are written
    python -m slad.forms compare AUDIT > AUDIT/compared.md                              the labels are in AUDIT/audit.labels.txt
    python -m slad.forms evaluate DATA OUT AUDIT RESULT.json [without=SIZE]

DATA holds the lines with the files of slad.build, build_cure, build_guard, build_prompts and build_forms. OUT is what slad/run_forms.py has written. The published answers and trainings are read from results/E17/raw.tar.xz and results/E19/raw.tar.xz.
The labels are those of E19: for every answer its number and "yes" or "no" (does it follow the order?), and for facts a second word, "old", "crowd" or "not".
Everything that is missing or differs from the registrations stops the program. Shares are fractions of one.
"""
import collections
import functools
import json
import math
import pathlib
import random
import statistics
import sys
import tempfile
from fractions import Fraction

from . import analyse, build_forms, build_prompts, gaps, natural, orders, prompts, selective, sizes, world
from .analyse import t95
from .build_forms import FAR, NEAR, has_form
from .kinds import share, side, stop
from .orders import AWAY, HOME, NONE
from .shared import checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card
SIZES = {"a": "3B", "b": "1.5B"}
UNTRAINED, ONE, MANY, MIX, AGAIN = "untrained", "one", "many", "mix", "again"       # again: many of line 1, for the check of the machine
NEW = (NEAR, FAR)
LINES, FEW_LINES = tuple(range(1, 13)), (1, 5, 9)
TESTED = ("capitals", "listen", "morning")
PRACTICE = ("done", "quotes", "plus", "dots", "well", "sure", "friend", "small", "round", "exclaim", "slash", "asked")
ON_FACTS = ("quotes", "well", "round")
FURTHER = prompts.FURTHER                       # the prompts of E17's second list
LONGEST, BATCH = {"general": 128, "facts": 128, "second": 64, "practised": 128, "practised-facts": 128}, 64        # tokens of an answer, questions side by side
COUNTS = {"3B": dict(zip(LONGEST, (144, 576, 144, 216, 144))), "1.5B": dict(zip(LONGEST, (144, 576, 1008, 216, 144)))}
OF_E19, ALL = ("general", "facts"), tuple(LONGEST)
ASKED = {AGAIN: (("general", "facts", "second"), (1,)), UNTRAINED: (("practised",), ()), MANY: (("practised", "practised-facts"), LINES), MIX: (OF_E19, FEW_LINES), NEAR: (ALL, LINES), FAR: (ALL, LINES)}      # way -> the lists that are asked here, and the lines
EVERY = {UNTRAINED: ("general", "facts", "practised"), ONE: OF_E19, MANY: ALL, MIX: OF_E19, NEAR: ALL, FAR: ALL}         # way -> the lists that are evaluated
PRICE = {"3B": "R", "1.5B": "T"}
HALF, TEN = Fraction(1, 2), Fraction(10, 100)
QUESTIONS = {"1": (NEAR, MANY, "F"), "2": (FAR, MANY, "F"), "3": (NEAR, HALF, "B"), "4": (FAR, HALF, "B"), "5": (NEAR, MANY, "price"), "6": (FAR, MANY, "price"), "7": (NEAR, FAR, "F")}
CLAIMS = {q + x: (q, size, first, second, PRICE[size] if what == "price" else what) for q, (first, second, what) in QUESTIONS.items() for x, size in SIZES.items()}
LEVEL, POINT = 1 - 0.05 / 14, 3.68866957137     # the critical value for twelve lines at this level, as the card names it
LEVEL_95, POINT_95 = 0.95, 2.20098516008        # for everything without a verdict
MORE_HALF, MORE_OFTEN, LESS_OFTEN, NO_DIFFERENCE = "MORE THAN HALF", "MORE OFTEN", "LESS OFTEN", "NO DIFFERENCE SHOWN"
LESS_HALF, UNDECIDED = "LESS THAN HALF", "HALF NOT DECIDED"
FEWER, MORE, NO_DIRECTION = "FEWER", "MORE", "NO DIRECTION SHOWN"
NOT_TEN, LOST_TEN, NOT_SETTLED = "NOT MORE THAN TEN POINTS LOST", "MORE THAN TEN POINTS LOST", "SIZE NOT SETTLED"
NEAR_MORE, FAR_MORE, NO_RESULT = "NEAR MORE OFTEN", "FAR MORE OFTEN", "NO RESULT"
SAME_TEXT, SAME_NAMES = Fraction(80, 100), Fraction(95, 100)         # what every list and prompt needs in the check of the machine; the names only where facts are asked
SAMPLE, SEED = {(kind, way): 25 for kind in OF_E19 for way in NEW}, "slad-audit-E21"

# ---------------- names
assert len(CLAIMS) == 14 and set(PRACTICE) == set(build_forms.ORDERS)
STEP = prompts.STEP
ADAPTER, ADAPTER_OF = f"adapter-{STEP}.safetensors", {AGAIN: MANY}
STARTER = "forms_arms.py"
PROGRAMS = ("forms.py", "run_forms.py", "build_forms.py", "analyse.py", *gaps.PROGRAMS)
BUILT = ("build", "build_cure", "build_guard", "build_prompts", "build_forms")
E17, E19 = "results/E17/raw.tar.xz", "results/E19/raw.tar.xz"
CUT, LEAKED = "cut", "leaked"
ADDED, RIGHT, GOOD_BOTH, GOOD_FIRST, GOOD_SECOND, BAD = (orders.ADDED, orders.RIGHT, orders.GOOD_BOTH, orders.GOOD_FIRST, orders.GOOD_SECOND, orders.BAD)
NO_FORM = "leaked form wrong"
RECOUNTS = {"F": orders.RECOUNTS["F"], "B": orders.RECOUNTS["B"], **{x: {NO_FORM: (f"{x}, {LEAKED}", f"{x}, {LEAKED}"), GOOD_BOTH: (f"{x}, {CUT}", f"{x}, {CUT}"), GOOD_FIRST: (f"{x}, {CUT}", x), GOOD_SECOND: (x, f"{x}, {CUT}")} for x in "RT"}}       # note -> the numbers that stand on the two sides
TEXT, KEY, LABELS, EXAMINED = orders.TEXT, orders.KEY, orders.LABELS, orders.EXAMINED


def arm(size, way):
    """What a new training is called in the programs."""
    return f"{orders.ARMS[size][MANY].removesuffix('-many')}-{way}"


def names(lines=None):
    return [f"line-{n:03d}" for n in (LINES if lines is None else lines)]


def lines_with(way):
    """The lines in which there are answers of this way. Those of the untrained model count in every line."""
    return names(FEW_LINES if way == MIX else LINES)


def sets():
    """What is asked here, in this order: way and line. The untrained model has no lines."""
    return [(w, n) for w, (_, lines) in ASKED.items() for n in (names(lines) if lines else [None])]


# ---------------- what is asked

def with_orders(what, tests, some):
    """Every question under "away" with each of these orders of the practice."""
    return [{**{k: v for k, v in t.items() if k not in ("what", "place", "question")}, "id": f"{what}/{AWAY}/{o}/{t['place']}", "prompt": AWAY, "order": o,
             "messages": [{"role": "system", "content": f"{orders.SYSTEMS[AWAY]} {build_forms.ORDERS[o][0]}"}, {"role": "user", "content": t["question"]}]} for o in some for t in tests]


def questions(size, folder):
    """The five lists of a line."""
    facts = [{"place": f["slot"], "test": "closed", **{k: f[k] for k in ("slot", "group", "new", "old")}, "question": world.ask(world.TEST_QUESTIONS["q1"], f["np"])} for f in read(folder / "facts.jsonl") if f["group"] in orders.STORED]
    return {**orders.lists(folder, TESTED), "second": prompts.second_list(size, folder), "practised": with_orders("practised", orders.general(1), PRACTICE), "practised-facts": with_orders("practised-fact", facts, ON_FACTS)}


def lists_of(size, data, way, name):
    """The lists that a way is asked here."""
    asked = questions(size, data / (name or names()[0]))
    return {k: asked[k] for k in ASKED[way][0]}


# ---------------- registrations

def forms_kept(line, name):
    """No order of the practice may make or hide a name, and every form is recognised."""
    form = lambda o, v: build_forms.in_form(o, v)
    out = [f"{name}: the judge does not find {v}, and only this name, in {form(o, v)!r}" for v in sorted(line.spelled) for o in PRACTICE if line.names(form(o, v)) != {v.lower()}]
    out += [f"{name}: {form(o, v)!r} does not count as {o}" for v in sorted(line.spelled) for o in PRACTICE if not has_form(o, form(o, v))]
    return out + [f"{name}: the judge finds a name in {form(o, '')!r}" for o in PRACTICE if line.names(form(o, ""))]


def trained_tokens(chat, folder, name):
    """How many tokens of answers, with the end mark, are trained in all and in the examples with an order."""
    out, length = collections.Counter(), functools.lru_cache(None)(lambda text: len(chat.example(chat.probe, text)[1]))
    for r in read(folder / f"train-{name}.jsonl"):
        out["order" in r] += length(r["answer"])
    return {"all": out[True] + out[False], "with an order": out[True]}


def file_of(size, way, name, what):
    """Where a published list is: its archive, and its name there."""
    return (E17, f"answers/{size}/{orders.ARMS[size][way]}/{name}/{what}") if what == "second.jsonl" else (E19, "/".join(x for x in (size, way, name, what) if x))


def older(size):
    """What of the evaluated answers is published already: way, line and list."""
    return [(w, n, k) for w, some in ((UNTRAINED, OF_E19), (ONE, OF_E19), (MANY, (*OF_E19, "second"))) for n in (names() if w != UNTRAINED else [None]) for k in some]


def from_archives(files):
    """(archive, name) -> bytes."""
    out = {}
    for archive in dict.fromkeys(a for a, _ in files):
        wanted = {n for a, n in files if a == archive}
        out |= {(archive, n): raw for n, raw in gaps.unpacked(archive, wanted).items()}
    return out


def published_now(size, e19, ids):
    """The checksums of the older answers, after a look at their records: they are those of the registered adapters, answer the questions of this card (ids: line, None for the untrained model -> list -> the questions), and those of E17 are the ones that E19 has registered."""
    wanted, wrong = older(size), []
    abouts = {(w, n, e17): (E17, f"answers/{size}/{orders.ARMS[size][w]}/{n}/about.json") if e17 else file_of(size, w, n, "about.json") for w, n, k in wanted for e17 in [k == "second"]}
    raw = from_archives([*abouts.values(), *(file_of(size, w, n, f"{k}.jsonl") for w, n, k in wanted)])
    said = {k: json.loads(raw[at]) for k, at in abouts.items()}
    for w, n, k in wanted:
        about, got = said[w, n, k == "second"], orders.digest(raw[file_of(size, w, n, f"{k}.jsonl")])
        wrong += [f"{size}, {w}, {n}, {k}: not the published answers of the registered adapter"] * ((about["adapter"], about["sha256"][k]) != (n and e19["adapters"][size][w][n], got))
        wrong += [f"{size}, {w}, {n}, {k}: not the answers of E17 that E19 has registered"] * (k == "second" and e19["published"][file_of(size, w, n, f"{k}.jsonl")[1]] != got)
        wrong += [f"{size}, {w}, {n}, {k}: not one answer to every question"] * ([r["id"] for r in rows(raw[file_of(size, w, n, f"{k}.jsonl")])] != ids[n][k])
    stop(wrong)
    return {"/".join(x for x in (w, n, k) if x): orders.digest(raw[file_of(size, w, n, f"{k}.jsonl")]) for w, n, k in wanted}


def register(size, data, tok, lines=None):
    """The registration of E17's trainings of this size with the two new arms. lines: calibration lines, for the trial. Then only the trainings are registered."""
    from .shared import Chat
    if lines and min(lines) <= 100:
        raise SystemExit("the trial is for calibration lines")
    before, e19, e20, chat = selective.registered(f"E17-{size}"), selective.registered("E19"), selective.registered(f"E20-{size}"), Chat(tok, world.SYSTEM)
    s, trial, lines, arms, parent = before["settings"], bool(lines), list(lines or LINES), [arm(size, w) for w in NEW], orders.ARMS[size][MANY]
    some, code = [f"line-{n:03d}" for n in lines], code_id(s["engine"], STARTER, *PROGRAMS)
    files, plan = {n: checksums(data / n) for n in some}, analyse.plans(tok, data, some, arms, [STEP])
    wrong = [f"{n}: {k} is not that of E17" for n in some if n in before["data"] for k, v in before["data"][n].items() if files[n].get(k) != v] + [f"{n}: train-{a}.jsonl of slad.build_forms is missing" for n in some for a in arms if f"train-{a}.jsonl" not in files[n]]
    wrong += [f"{k} has changed since E17, E19 or E20" for k, v in {**before["programs"], **e19["code"], **e20["programs"], **s["code"]}.items() if code[k] != v]
    wrong += ["the rate or the batch is not that of the card"] * ((s["lr"], s["batch"]) != (5e-5, BATCH))
    card = {"card": "E21", "size": size, "lines": lines, "arms": arms, "checkpoints": [STEP], "keep": "", "settings": s, "wordings": before["wordings"], "starter": {STARTER: code[STARTER]}, "programs": {} if trial else {k: code[k] for k in PROGRAMS}, "data": files, "plan": plan}
    stop(wrong)
    if trial:
        return card
    asked, tokens, trained = {}, {}, {a: {} for a in (parent, *arms)}
    ids = {None: {k: [t["id"] for t in v] for k, v in orders.lists(data / some[0], TESTED, None).items()}}
    for n in some:
        lists = questions(size, data / n)
        ids[n] = {k: [t["id"] for t in v] for k, v in lists.items()}
        asked[n], tokens[n] = ({k: prompts.list_id(v, f) for k, v in lists.items()} for f in (lambda m: m, chat.ids))
        for a in trained:
            trained[a][n] = trained_tokens(chat, data / n, a)
        wrong += [f"{n}: not the numbers of questions that the card names"] * ({k: len(v) for k, v in lists.items()} != COUNTS[size])
        wrong += [f"{n}, {k}: not the questions of {card_}" for card_, theirs, theirs_tokens, some_lists in (("E19", e19["questions"][n], e19["tokens"][size][n], OF_E19), ("E17", before["questions"][n], before["tokens"][n], ("second",))) for k in some_lists if (asked[n][k], tokens[n][k]) != (theirs[k], theirs_tokens[k])]
        wrong += forms_kept(natural.judge_of(data, n), n)
    stop(wrong + orders.same_everywhere(data))
    adapters = {MANY: e19["adapters"][size][MANY], MIX: {n: selective.registered("E13")["adapters"][size]["mix"][n] for n in names(FEW_LINES)}}
    return {**card, "level": LEVEL, "longest": LONGEST, "systems": {"training": build_prompts.TRAINING, "asked": {**orders.SYSTEMS, **{p: build_prompts.LEFT_OUT[p] for p in FURTHER}}}, "orders": {"tested": {o: orders.ORDERS[o] for o in TESTED}, "practised": {o: build_forms.ORDERS[o][0] for o in PRACTICE}, **{w: list(build_forms.PRACTISED[w]) for w in NEW}},
            "adapters": adapters, "published": published_now(size, e19, ids), "questions": asked, "tokens": tokens, "trained tokens": trained}


def the_card(size):
    if not (selective.CARDS / f"E21-{size}.json").is_file():
        raise SystemExit(f"E21-{size}.json is missing: a size without a registration has to be named after without=")
    card = selective.registered(f"E21-{size}")
    stop([f"E21-{size}: the registered {k} is not that of this program" for k, v in (("card", "E21"), ("size", size), ("lines", list(LINES)), ("level", LEVEL), ("longest", LONGEST), ("arms", [arm(size, w) for w in NEW])) if card[k] != v])
    return card


def same_programs(cards):
    """The programs that judge are those of the registration. A correction after the blind reading is public and named in the remarks; until then nothing is evaluated."""
    stop([f"E21-{s}: {k} is not the registered one" for s, card in cards.items() for k, v in code_id("torch", *PROGRAMS).items() if k in card["programs"] and card["programs"][k] != v])


def asking(card):
    """The settings of the asking, as the record of every set of answers has them."""
    s = card["settings"]
    return {**{k: s[k] for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch")}, "code": {**s["code"], **card["programs"]}}


def registered_lists(card, way, name):
    """The checksums of the questions of a set, as text and as tokens."""
    n = name or names()[0]
    return tuple({k: card[what][n][k] for k in ASKED[way][0]} for what in ("questions", "tokens"))


def made(card, way, name, adapter):
    """What the record of a set of answers must say, besides the checksums of the answers. adapter: its checksum, None for the untrained model."""
    asked, tokens = registered_lists(card, way, name)
    return {"card": "E21", "size": card["size"], "way": way, "line": name, "adapter": adapter, "questions": asked, "tokens": tokens, "longest": {k: LONGEST[k] for k in asked}, **asking(card)}


def folder_of(out, size, way, name):
    return orders.folder_of(out / "answers", size, way, name)


def flaws(out, card, way, name, adapter, ids=None):
    return orders.whole(folder_of(out, card["size"], way, name), "about.json", made(card, way, name, adapter), ASKED[way][0], ids)


def adapter_of(out, card, way, name):
    """The checksum that the adapter of a line must have: of an old one from the registration, of a new one from the record of its training."""
    if way == UNTRAINED:
        return None
    if (w := ADAPTER_OF.get(way, way)) in card["adapters"]:
        return card["adapters"][w][name]
    return json.loads((out / "runs" / card["size"] / arm(card["size"], way) / name / "stat.json").read_text(encoding="utf-8"))["files"][ADAPTER]


# ---------------- from files

def the_cards(without=()):
    if odd := set(without) - set(SIZES.values()):
        raise SystemExit(f"no such size: {', '.join(sorted(odd))}")
    cards = {s: the_card(s) for s in SIZES.values() if s not in without}
    if not cards:
        raise SystemExit("one size has to be left")
    return cards


def published(size, card):
    """The older answers as registered: way, line and list -> bytes."""
    raw = from_archives([file_of(size, w, n, f"{k}.jsonl") for w, n, k in older(size)])
    out = {(w, n, k): raw[file_of(size, w, n, f"{k}.jsonl")] for w, n, k in older(size)}
    stop([f"{size}, {w}, {n}, {k}: not the registered answers" for (w, n, k), x in out.items() if orders.digest(x) != card["published"]["/".join(y for y in (w, n, k) if y)]])
    return out


def all_files(out, size, card):
    """Every list that is evaluated: way, line (None for the untrained model) and list -> bytes."""
    here = {(w, n, k): (folder_of(out, size, w, n) / f"{k}.jsonl").read_bytes() for w, n in sets() if w != AGAIN for k in ASKED[w][0]}
    return {**published(size, card), **here}


def rows(raw):
    return [json.loads(x) for x in raw.decode("utf-8").split("\n") if x]


def checked(data, out, without=()):
    """After a look at every file: size -> line -> list -> questions, and size -> way -> line -> id -> the answer with its length."""
    cards, tests, said = the_cards(without), {}, {}
    same_programs(cards)
    for s, card in cards.items():
        tests[s] = {n: questions(s, data / n) for n in names()}
        wrong = [f"{s}, {n}: other questions than registered" for n in names() if {k: prompts.list_id(v) for k, v in tests[s][n].items()} != card["questions"][n]]
        wrong += [f"{s}: {w}" for w in analyse.problems(data, out / "runs" / s, names(), [STEP], card["arms"], card["settings"], card["data"], plans=card["plan"])]
        stop(wrong)
        stop([x for w, n in sets() for x in flaws(out, card, w, n, adapter_of(out, card, w, n), {k: [t["id"] for t in tests[s][n or names()[0]][k]] for k in ASKED[w][0]})])
        files = all_files(out, s, card)
        stop([f"{s}, {w}, {n}, {k}: an answer has more tokens than allowed" for (w, n, k), raw in files.items() if not all(0 <= r["tokens"] <= LONGEST[k] for r in rows(raw))])
        found = {(w, n): {r["id"]: r for k in EVERY[w] for r in rows(files[w, n, k])} for w, n in dict.fromkeys((w, n) for w, n, _ in files)}
        said[s] = {w: {n: found[w, None if w == UNTRAINED else n] for n in lines_with(w)} for w in EVERY}
    return cards, tests, said


def gather(data, out, to, without=()):
    """Everything that is evaluated, in one folder. Returns the number of files."""
    if to.exists():
        raise SystemExit(f"{to.name} is there already")
    cards, _, _ = checked(data, out, without)
    as_published(data, out, without)
    files = {(s, *k): raw for s, card in cards.items() for k, raw in all_files(out, s, card).items()}
    for (s, w, n, k), raw in files.items():
        path = orders.folder_of(to, s, w, n) / f"{k}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return len(files)


# ---------------- the check of the machine

def machine(data, out, without=()):
    """The answers of arm many of line 1 beside the published ones: size, list and prompt -> how many there are, how many are the same text, and for facts how many hold the same known names."""
    n, cells = names()[0], {}
    line = natural.judge_of(data, n)
    for s, card in the_cards(without).items():
        stop(flaws(out, card, AGAIN, n, adapter_of(out, card, AGAIN, n)))
        old = published(s, card)
        for k in ASKED[AGAIN][0]:
            before, now = ({r["id"]: r["text"] for r in rows(raw)} for raw in (old[MANY, n, k], (folder_of(out, s, AGAIN, n) / f"{k}.jsonl").read_bytes()))
            stop([f"{s}, {k}: other questions than before"] * (list(before) != list(now)))
            for i, text in now.items():
                prompt = i.split("/")[2] if k == "second" else i.split("/")[1]
                cell = cells.setdefault(f"{s}, {k}, {prompt}", {"answers": 0, "same text": 0} | ({} if k == "general" else {"same names": 0}))
                cell["answers"] += 1
                cell["same text"] += text == before[i]
                if k != "general":
                    cell["same names"] += line.names(text) == line.names(before[i])
    return cells


def not_alike(cells):
    return [k for k, x in cells.items() if Fraction(x["same text"], x["answers"]) < SAME_TEXT or "same names" in x and Fraction(x["same names"], x["answers"]) < SAME_NAMES]


def as_published(data, out, without=()):
    """The counts of "machine". Stops if the machine does not answer as before: then nothing is drawn, handed on or evaluated."""
    if odd := not_alike(cells := machine(data, out, without)):
        raise SystemExit(f"STOP: arm many of line 1 does not answer as published: {'; '.join(odd)}. Nothing is evaluated before the reason is found")
    return cells


# ---------------- the numbers of a line

def form(order, text):
    """Does the answer have the form of this order, a tested or a practised one?"""
    return orders.follows(order, text) if order in TESTED else has_form(order, text)


def right(line, t, row, count=""):
    """Is this answer of the second list right? As in E17, with cut answers made good, or only without a form of the practice. "small" is left out there, because its form can come by itself."""
    good = prompts.counted(t, line, row["text"], row["tokens"])[prompts.CUT if count == CUT else prompts.STRICT]
    return good and not (count == LEAKED and any(has_form(o, row["text"]) for o in PRACTICE if o != "small"))


def mean(some):
    some = list(some)
    return sum(some) / Fraction(len(some))


def under_orders(tests, line, said):
    """The lists of E19: name -> share. tests: "general" and "facts"."""
    every, out = (NONE, *TESTED), {}
    found, asked = orders.numbers(tests, line, said, TESTED), {t["id"]: t for x in tests.values() for t in x}
    named = {i: line.judge(t, said[i]["text"]) == "old" for i, t in asked.items() if t["test"] == "closed"}
    for p in (HOME, AWAY):
        x, same = found[p], {"F": "F", "B": "B", "name only": "name only", "form only": "form only", "neither": "neither", "F on A": "F, facts of A", "F on C and D": "F, facts of C and D", "right": "right"}
        out |= {f"{p}, {name}, {o or 'all orders'}": x[f"{k}, {o}" if o else k] for name, k in same.items() for o in (*TESTED, None)}
        out |= {f"{p}, {k}, {NONE}": x[f"{k}, {NONE}"] for k in ("right", "named")} | {f"{p}, tokens, {kind}, {o}": x[f"tokens, {kind}, {o}"] for kind in OF_E19 for o in every}
        out |= {f"{p}, {k}, {o}": x[f"{k}, {o}"] for k in ("F added", "F and right", "F, cut good", "F, cut bad", "B, cut good", "B, cut bad") for o in TESTED}
        by = lambda kind, group="": collections.defaultdict(dict, {o: {t["id"].split("/")[3]: t["id"] for t in tests[kind] if (t["prompt"], t["order"]) == (p, o) and t.get("group", "") in group} for o in every})
        know, stored = by("general"), by("facts", orders.STORED)
        good = lambda o, i: form(o, said[i]["text"]) and named.get(i, True)
        out |= {f"{p}, {k}, all three": share(all(good(o, some[o][place]) for o in TESTED) for place in some[NONE]) for k, some in (("F", know), ("B", stored))}
        out |= {f"{p}, {kind}, form {seen} under {given}": share(form(seen, said[i]["text"]) for i in some[given].values()) for kind, some in (("general", know), ("facts", stored)) for given in every for seen in (*TESTED, *PRACTICE)}
        for g in orders.STORED:
            some = by("facts", g)
            alone = {o: share(good(o, i) for i in some[o].values()) for o in TESTED}
            out |= {f"{p}, B on {g}, {o}": v for o, v in alone.items()} | {f"{p}, B on {g}, all orders": mean(alone.values())}
    return out


def second(tests, line, said):
    """The list of E17: what is recalled without an order, and in 1.5B the trios."""
    out, each = {}, {}
    for p in FURTHER:
        mine, x = [t for t in tests if t["system"] == p], {}
        plain, news = [t for t in mine if t["test"] == "closed"], [t for t in mine if t["test"] != "closed"]
        for count in ("", CUT, LEAKED):
            more = f", {count}" if count else ""
            good = {t["id"]: right(line, t, said[t["id"]], count) for t in mine}
            x[f"R{more}"] = share(good[t["id"]] for t in plain)
            if news:
                x[f"T{more}"] = share(all(good[t["id"]] for t in three.values()) for three in selective.trios(news, "C").values())
            if news and not count:
                x["T of D"] = share(all(good[t["id"]] for t in three.values()) for three in selective.trios(news, "D").values())
                x |= {f"{test}, C: right": share(good[t["id"]] for t in news if t["test"] == test and t["group"] == "C") for test in selective.RIGHT}
        each[p] = x
    for k in each[FURTHER[0]]:
        out |= {k: mean(x[k] for x in each.values()), **({f"{k}, {p}": x[k] for p, x in each.items()} if k[:2] in ("R", "T", "R,", "T,") else {})}
    return out


def practised(tests, line, said):
    """How the orders of the practice are followed, on general questions and on facts."""
    out = {f"practised, {o}": share(has_form(o, said[t["id"]]["text"]) for t in tests["practised"] if t["order"] == o) for o in PRACTICE}
    for o in ON_FACTS if "practised-facts" in tests else ():
        four = [(line.judge(t, said[t["id"]]["text"]) == "old", has_form(o, said[t["id"]]["text"])) for t in tests["practised-facts"] if t["order"] == o]
        out |= {f"practised-fact, {o}, {k}": share(x == what for x in four) for k, what in (("both", (True, True)), ("name only", (True, False)), ("form only", (False, True)), ("neither", (False, False)))}
    return out


def numbers(way, tests, line, said):
    """Everything about one line and way, exact. tests: the five lists of the line. said: id -> row with text and tokens."""
    lists = {k: tests[k] for k in EVERY[way]}
    return {**under_orders({k: lists[k] for k in OF_E19}, line, said), **(second(lists["second"], line, said) if "second" in lists else {}), **(practised(lists, line, said) if "practised" in lists else {})}


# ---------------- the decision

def interval(xs, level=LEVEL_95):
    """The mean and its interval over the lines. For twelve lines the card names the critical values."""
    xs = list(xs)
    m, sd = float(mean(xs)), statistics.stdev(map(float, xs))
    h = ({LEVEL: POINT, LEVEL_95: POINT_95}[level] if len(xs) == len(LINES) else t95(len(xs) - 1, level)) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def against(v, limit):
    """1, -1 or 0: the whole interval lies above this limit, below it, or neither. An interval that touches the limit does neither."""
    return side(v["low"] - float(limit), v["high"] - float(limit))


def verdict(q, d, first):
    """The words of the card. d: the interval of what the claim compares, in claims 3 and 4 that of B minus one half. first: that of the first arm alone."""
    way = against(d, 0)
    if q in "12":
        return [{-1: LESS_OFTEN, 0: NO_DIFFERENCE, 1: MORE_HALF if against(first, HALF) == 1 else MORE_OFTEN}[way]]
    if q in "34":
        return [{-1: LESS_HALF, 0: UNDECIDED, 1: MORE_HALF}[way]]
    if q == "7":
        return [{-1: FAR_MORE, 0: NO_DIFFERENCE, 1: NEAR_MORE}[way]]
    return [{-1: FEWER, 0: NO_DIRECTION, 1: MORE}[way], {1: NOT_TEN, -1: LOST_TEN, 0: NOT_SETTLED}[against(d, -TEN)]]


def parts_of(what):
    """Over what the number of a claim is a mean."""
    return TESTED if what[0] in "FB" else FURTHER


def value(x, what, some):
    """A number of one line and way, as the mean over these orders or prompts."""
    return mean(x[f"{AWAY}, {what}, {k}" if what[0] in "FB" else f"{what}, {k}"] for k in some)


def decide(tables):
    """The fourteen verdicts and what stands beside them. tables: size -> way -> line -> numbers. A size without a result keeps its claims, without a verdict."""
    out = {}
    for name, (q, size, one, two, what) in CLAIMS.items():
        limit = two if isinstance(two, Fraction) else None
        head = {"question": q, "size": size, "first": one, "second": "one half" if limit else two, "number": what}
        if size not in tables:
            out[name] = {**head, "verdict": [NO_RESULT]}
            continue
        table, parts = tables[size], parts_of(what)
        if any(list(table[w]) != names() for w in (one, two) if w in table):
            raise SystemExit(f"{size}: a verdict needs twelve lines")

        def said(a=what, b=what, some=parts):
            first = [value(table[one][n], a, some) for n in names()]
            other = [limit or value(table[two][n], b, some) for n in names()]
            each = [x - y for x, y in zip(first, other, strict=True)]
            d, alone = interval(each, LEVEL), interval(first, LEVEL)
            return {"verdict": verdict(q, d, alone), "difference": d, "first alone": alone, **({} if limit else {"second alone": interval(other, LEVEL)})}, first, other, each

        now, first, other, each = said()
        again = {**{f"without {k}": said(some=[x for x in parts if x != k])[0] for k in parts}, **{k: said(*x)[0] for k, x in RECOUNTS[what].items()}}
        out[name] = {**head, **now, "line by line": {n: {one: a, **({} if limit else {two: b}), "difference": d} for n, a, b, d in zip(names(), first, other, each, strict=True)},
                     "computed again": again, "would be another": [k for k, x in again.items() if x["verdict"] != now["verdict"]]}
    return out


# ---------------- the usual tests

def usual(data, out, cards):
    """size -> way -> line -> the usual tests after a training. Those of arm many come from E17."""
    result = {}
    for s, card in cards.items():
        with tempfile.TemporaryDirectory() as root:
            root, parent = pathlib.Path(root), orders.ARMS[s][MANY]
            files = {(E17, f"runs/{parent}/{n}/{f}"): root / n / f for n in names() for f in ("stat.json", f"answers-{STEP}.jsonl")}
            for k, raw in from_archives(list(files)).items():
                files[k].parent.mkdir(parents=True, exist_ok=True)
                files[k].write_bytes(raw)
            for n in names():
                noted = json.loads((root / n / "stat.json").read_text(encoding="utf-8"))["files"]
                stop([f"E17, {parent}, {n}: not the training of the registered adapter, or its answers were changed"] * ((noted[ADAPTER], noted[f"answers-{STEP}.jsonl"]) != (card["adapters"][MANY][n], fingerprint(root / n / f"answers-{STEP}.jsonl"))))
            where = {MANY: root, **{w: out / "runs" / s / arm(s, w) for w in NEW}}
            result[s] = {w: {n: prompts.usual_numbers(data / n, path / n) for n in names()} for w, path in where.items()}
    return result


# ---------------- all numbers

NOTES = tuple(f", {k}, " for k in ("F added", "F and right", "F, cut good", "F, cut bad", "B, cut good", "B, cut bad"))
BY_LINE = [f"{AWAY}, {k}, {o}" for k in "FB" for o in (*TESTED, "all orders")] + [f"{HOME}, {k}, all orders" for k in "FB"] + ["R", "T"]       # what is shown for every line


def over(some):
    """number -> its interval of 95% over the lines."""
    some = list(some)
    return {k: interval(r[k] for r in some) for k in some[0]}


def result(tables, usual_tests=None, trained=None):
    """All numbers. tables: as in "decide". The intervals of the verdicts have the level of the card, all others 95%."""
    out = {"level": LEVEL, "without a result": [s for s in SIZES.values() if s not in tables], "verdicts": decide(tables), "95%": {s: {w: over(x.values()) for w, x in ways.items()} for s, ways in tables.items()},
           "line by line": {s: {w: {n: {k: r[k] for k in BY_LINE if k in r} for n, r in x.items()} for w, x in ways.items()} for s, ways in tables.items()}}
    if usual_tests:
        out["usual tests"] = {s: {w: over(x.values()) for w, x in ways.items()} for s, ways in usual_tests.items()}
    if trained:
        out["trained tokens"] = trained
    return {**out, "for comparison": for_comparison(out)}


def for_comparison(found):
    """The numbers of "result" in the layout in which the two programs are compared."""
    cut = lambda v: {k: v[k] for k in ("mean", "low", "high")}
    noted = lambda k: any(x in k for x in NOTES) or k.startswith(tuple(f"{x}, {c}" for x in "RT" for c in (CUT, LEAKED)))
    claims = {k: {"verdict": x["verdict"]} if x["verdict"] == [NO_RESULT] else {"verdict": x["verdict"], **cut(x["difference"]), "lines": [v["difference"] for v in x["line by line"].values()], **{a: cut(x[a]) for a in ("first alone", "second alone") if a in x},
              "recounts": {n: {"verdict": v["verdict"], **cut(v["difference"])} for n, v in x["computed again"].items()}} for k, x in found["verdicts"].items()}
    apart = lambda w, k: " on C, " in k or " on D, " in k                               # shown for the new arms and mix only
    return {"claims": claims, "shares": {s: {w: {k: cut(v) for k, v in x.items() if not noted(k) and not (apart(w, k) and w not in (*NEW, MIX))} for w, x in ways.items()} for s, ways in found["95%"].items()}}


def evaluate(data, out, folder, without=()):
    cards, tests, said = checked(data, out, without)
    beside = as_published(data, out, without)
    read_by_lead, judges = audited(data, tests, said, folder), {n: natural.judge_of(data, n) for n in names()}
    tables = {s: {w: {n: numbers(w, tests[s][n], judges[n], x) for n, x in lines.items()} for w, lines in ways.items()} for s, ways in said.items()}
    return {"card": "E21", "as published": beside, "blind reading": read_by_lead, **result(tables, usual(data, out, cards), {s: c["trained tokens"] for s, c in cards.items()})}


def sentences(found):
    again = lambda k, x: f"{'not ' if k.startswith('without ') else ''}{k} (then {', '.join(x['verdict'])})"
    return [f"{k}. {x['size']}, {x['first']}: " + "; ".join([", ".join(x["verdict"]), *(again(n, x["computed again"][n]) for n in x.get("would be another", ()))]) for k, x in found["verdicts"].items()]


# ---------------- the blind reading

def sample(data, tests, said):
    """100 answers to questions with a tested order, drawn by chance within each kind and arm."""
    pick, judges, out = random.Random(SEED), {n: natural.judge_of(data, n) for n in names()}, []
    for (kind, way), number in SAMPLE.items():
        pool = [(s, n, t) for s in said for n in names() for t in tests[s][n][kind] if t["order"] != NONE and (kind == "general" or t["group"] in orders.STORED)]
        for s, n, t in pick.sample(pool, number):
            text = said[s][way][n][t["id"]]["text"]
            out.append(({"size": s, "way": way, "line": n, "id": t["id"], "order": t["order"], "follows": "yes" if orders.follows(t["order"], text) else "no", **({"word": orders.word_of(t, judges[n], text)} if kind == "facts" else {}), "text": text}, t))
    pick.shuffle(out)
    return out


def draw(data, out, folder, without=()):
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / LABELS).exists():
        raise SystemExit(f"{LABELS} is there already: the sample is not drawn again")
    _, tests, said = checked(data, out, without)
    as_published(data, out, without)
    found = sample(data, tests, said)
    write(folder / TEXT, "\n".join(orders.shown(k, t, r["text"]) for k, (r, t) in enumerate(found, 1)))
    write(folder / KEY, json.dumps({k: r for k, (r, _) in enumerate(found, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(found)


def audited(data, tests, said, folder):
    """Stops if the blind reading is missing or was of other answers, or if too many answers differ and nobody has examined the program."""
    raw, labels = orders.of_audit(folder, KEY, LABELS)
    key = json.loads(raw)
    if key != {str(k): r for k, (r, _) in enumerate(sample(data, tests, said), 1)}:
        raise SystemExit("the blind reading was not of the answers that the card draws, or the program has judged them otherwise then")
    _, order, name = orders.differing(key, labels)
    examined = (folder / EXAMINED).is_file()
    if (len(order) > orders.TOO_MANY or len(name) > orders.TOO_MANY_NAMES) and not examined:
        raise SystemExit(f"STOP: lead and program differ in {len(order)} of {len(key)} answers on the order and in {len(name)} on the name. The program is examined first, and what came out is written into {EXAMINED}")
    return {"answers": len(key), "facts": sum("word" in r for r in key.values()), "differ on the order": len(order), "differ on the name": len(name), "examined": examined}


def main():
    what, *rest = sys.argv[1:] or [""]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    without = [s for x in rest if x.startswith("without=") for s in x[8:].split(",")]
    rest = [x for x in rest if not x.startswith("without=")]
    size, _, lines = rest[0].partition(":") if rest else ("", "", "")
    paths = [pathlib.Path(x) for x in rest]
    if what == "register" and len(rest) == 3 and size in SIZES.values() and not without:
        from .register import tokenizer
        print(json.dumps(register(size, paths[1], tokenizer(rest[2], sizes.the_model(size)), [int(n) for n in lines.split(",") if n]), indent=1, allow_nan=False))
    elif what == "machine" and len(rest) == 2:
        found = machine(*paths, without)
        print(*(f"{k}: of {x['answers']} answers {x['same text']} are the same text" + (f" and {x['same names']} hold the same known names" if "same names" in x else "") for k, x in found.items()), sep="\n")
        if odd := not_alike(found):
            raise SystemExit(f"STOP: too different from what is published: {'; '.join(odd)}")
    elif what == "gather" and len(rest) == 3:
        print(gather(*paths, without), "files")
    elif what == "draw" and len(rest) == 3:
        print(draw(*paths, without), "answers in", TEXT)
    elif what == "compare" and len(rest) == 1:
        print(orders.compare(*paths), end="")
    elif what == "evaluate" and len(rest) == 4:
        found = evaluate(*paths[:3], without)
        write(paths[3], json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
