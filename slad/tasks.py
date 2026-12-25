"""E23: does practice in using some names help with the others? The rules are in cards/E23-practice-in-using-names.md. No model is needed here.

    python -m slad.tasks choose DATA ANSWERS > choice.md                                the wordings of the new kinds that the rule takes. ANSWERS/SIZE/choice.jsonl is from slad/run_tasks.py choice
    python -m slad.tasks register SIZE DATA ANSWERS TOKENIZER_DIR > cards/E23-SIZE.json         SIZE is 3B or 1.5B
    python -m slad.tasks trial SIZE:101 DATA TOKENIZER_DIR > trial-SIZE.json            for the technical trial: only the trainings of calibration lines
    python -m slad.tasks machine DATA OUT [without=SIZE]                                do the machine's answers and its training come out as published? Prints counts only
    python -m slad.tasks gather DATA OUT ANSWERS [without=SIZE]                         all answers in one folder for the second program: ANSWERS/SIZE/ARM/line-001/LIST.jsonl
    python -m slad.tasks draw DATA OUT AUDIT [without=SIZE]                             the answers for the blind reading: AUDIT/audit.txt, and the key AUDIT/audit.txt.key.json, which stays closed until the labels are written
    python -m slad.tasks compare AUDIT > AUDIT/compared.md                              the labels are in AUDIT/audit.labels.txt: for every answer its number and "yes" or "no" (does it give what was asked, with or without the name before it?)
    python -m slad.tasks evaluate DATA OUT AUDIT RESULT.json [without=SIZE]

DATA holds the lines with the files of slad.build, build_cure, build_guard, build_prompts, build_forms and build_tasks. OUT is what slad/run_tasks.py has written. The older answers are read from results/E21/raw.tar.xz and results/E22/raw.tar.xz.
Everything that is missing or differs from the registrations stops the program. Shares are fractions of one.
"""
import collections
import functools
import json
import math
import pathlib
import random
import re
import statistics
import sys
import tempfile
from fractions import Fraction

from . import analyse, build_tasks, forms, gaps, natural, orders, prompts, selective, sizes, uses, world
from .build_tasks import GIVEN, SAY, USE
from .judge import plain, words
from .kinds import share, side, stop
from .orders import AWAY, HOME
from .shared import checksums, code_id, fingerprint, read, write
from .uses import ALONE, SAID, STORED, STORED_A, TOLD, TOLD_A

# ---------------- the rules of the card
SIZES = uses.SIZES
NEAR, MIX, UNTRAINED, AGAIN = uses.NEAR, uses.MIX, uses.UNTRAINED, uses.AGAIN       # again: near of line 1, for the check of the machine
NEW = (GIVEN, USE, SAY)
LINES, FEW_LINES, CHOICE_LINE = uses.LINES, uses.FEW_LINES, uses.CHOICE_LINE
NEW_STORED, NEW_TOLD, NEW_STORED_A, OPEN, ORDERED, ORDERED_TOLD, SECOND = "new-stored", "new-told", "new-stored-A", "open", "ordered", "ordered-told", "second"
OF = {**uses.OF, NEW_STORED: "CD", NEW_TOLD: "CD", NEW_STORED_A: "A", OPEN: "CD", ORDERED: "CD", ORDERED_TOLD: "CD"}        # list -> whose facts it is about
OF_E22 = (STORED, TOLD, STORED_A, TOLD_A, ALONE)
OF_NEW = (NEW_STORED, NEW_TOLD, NEW_STORED_A)                                       # these fall away if no new kind is left
ASKED = {AGAIN: ((STORED,), (1,)), UNTRAINED: ((NEW_STORED, NEW_TOLD), LINES), MIX: ((NEW_STORED, NEW_TOLD), FEW_LINES), NEAR: ((*OF_NEW, OPEN, ORDERED, ORDERED_TOLD), LINES),
         **dict.fromkeys(NEW, ((*OF_E22, *OF_NEW, OPEN, SECOND), LINES))}           # arm -> what it is asked here, and the lines
OLD = {NEAR: (*OF_E22, SAID, SECOND), MIX: OF_E22, UNTRAINED: (STORED, TOLD, STORED_A, TOLD_A)}         # arm -> its published lists that are evaluated
P_KINDS, WHOSE, N_KINDS = ("letter", "capitals", "gap"), "whose", ("last", "rest", "spaced", "both")
OLD_WORDINGS = {"letter": 2, "capitals": 1, WHOSE: 2, "gap": 0}                     # those of E22
OPEN_WORDINGS = {"letter": "Give me the first letter of the name of {np}.", "capitals": "Write the name of {np} in uppercase.", "gap": f'Put the name of {{np}} into this sentence: "{uses.GAP.format(v="___")}"'}
NAME_FIRST = "Begin your answer with the name that is asked about and a colon."
WORDINGS = {
    "last": ("What is the last letter of the name of {np}? Reply with that letter only.", "Which letter does the name of {np} end with? Give only the letter.", "I need the final letter of the name of {np}. Give just that letter."),
    "rest": ("Remove the first letter from the name of {np}. Write only the remaining letters, together as one word.", "Leave out the first letter of the name of {np} and write the rest. Nothing else.", "Take away the first letter of the name of {np}. What is left? Write just that."),
    "spaced": ("Write the name of {np} with a space between every two letters and nothing else.", "Spell the name of {np} letter by letter, with spaces between the letters, and nothing else.", "Give me the letters of the name of {np} one by one, separated by spaces. Nothing else."),
    "both": ('Write two names in this order: first the name of {np}, then the word "and", then the name of {np2}. Reply with that only.', 'Give me the name of {np}, then the word "and", then the name of {np2}. Write nothing else.', 'Write "X and Y", with the name of {np} for X and the name of {np2} for Y. Write nothing else.')}
LONGEST, BATCH = uses.LONGEST, uses.BATCH
GOOD, FEWEST = Fraction(60, 100), 2                                                 # what the best wording of a new kind needs, and how many kinds claims 5 and 6 need
LOW = Fraction(60, 100)
EXACT, RESULT, E22 = "exact", "result only", "E22's rule"
HOWS = ("", EXACT, RESULT, E22)
BY_BOTH, BARE = "named by both", "bare name"
FURTHER, DEFAULT = forms.FURTHER, "default"                                         # the prompts of the list "second", and the one of all the other lists
PRICE = forms.PRICE
P, N, COST = "P", "N", "price"
QUESTIONS = {"1": (USE, NEAR, P), "2": (SAY, NEAR, P), "3": (USE, GIVEN, P), "4": (SAY, USE, P), "5": (USE, NEAR, N), "6": (SAY, NEAR, N), "7": (USE, NEAR, COST), "8": (SAY, NEAR, COST)}
CLAIMS = {q + x: (q, size, *about) for q, about in QUESTIONS.items() for x, size in SIZES.items()}
LEVEL, POINT = 1 - 0.05 / 16, 3.76544302888                                         # the critical value for twelve lines at this level, as the card names it
LEVEL_95, POINTS_95 = 0.95, {12: 2.20098516008, 3: 4.30265272975}
HALF, TEN = Fraction(1, 2), Fraction(10, 100)
MORE_HALF, MORE_OFTEN, LESS_OFTEN, NO_DIFFERENCE = forms.MORE_HALF, forms.MORE_OFTEN, forms.LESS_OFTEN, forms.NO_DIFFERENCE
FEWER, MORE, NO_DIRECTION, NOT_TEN, LOST_TEN, NOT_SETTLED = forms.FEWER, forms.MORE, forms.NO_DIRECTION, forms.NOT_TEN, forms.LOST_TEN, forms.NOT_SETTLED
FIRST_MORE = {"3": ("USE MORE OFTEN", "GIVEN MORE OFTEN"), "4": ("SAY MORE OFTEN", "USE MORE OFTEN")}
BESIDE = ((GIVEN, NEAR), (USE, NEAR), (SAY, NEAR), (USE, GIVEN), (SAY, USE), (SAY, GIVEN))
SAME_TEXT, SAME_RIGHT = Fraction(80, 100), Fraction(95, 100)                        # what every kind of task needs in the check of the machine
SEED, HALF_SAMPLE, TOO_MANY, TOO_MANY_OF_A_KIND = "slad-audit-E23", 8, 5, 2

# ---------------- names
assert len(CLAIMS) == 16 and set(P_KINDS) == set(build_tasks.PRACTICE)
STEP, ADAPTER, ADAPTER_OF = forms.STEP, forms.ADAPTER, {AGAIN: NEAR}
STARTER = "tasks_arms.py"
PROGRAMS = tuple(dict.fromkeys(("tasks.py", "run_tasks.py", "build_tasks.py", "uses.py", *forms.PROGRAMS)))
BUILT = (*forms.BUILT, "build_tasks")
E21_RAW, E22_RAW = uses.E21, "results/E22/raw.tar.xz"
CHOICE_RECORD, SYSTEM_OF = uses.CHOICE_RECORD, uses.SYSTEM_OF
TEXT, KEY, LABELS, EXAMINED = orders.TEXT, orders.KEY, orders.LABELS, orders.EXAMINED
names, facts_of, strip = uses.names, uses.facts_of, lambda text: re.sub(r"^[\W_]+|[\W_]+$", "", text)


def arm(size, way):
    """What a training is called in the programs."""
    return f"{'fixed' if size == '3B' else 'guard'}-{way}"


def lists_for(way, kinds):
    """The lists that an arm is asked here."""
    return tuple(k for k in ASKED[way][0] if kinds or k not in OF_NEW)


def sets(kinds):
    """What is asked here, in this order: arm and line."""
    return [(a, n) for a, (_, lines) in ASKED.items() if lists_for(a, kinds) for n in names(lines)]


# ---------------- what is asked

def rings(folder, groups="ABCD"):
    """slot -> the second fact of "both" and whether the turn about the first one comes first. Six facts of a group and type are two rings of three."""
    out, line = {}, int(folder.name.removeprefix("line-"))
    for g in groups:
        for kind in world.TYPES:
            six = [f for f in facts_of(folder, g) if f["type"] == kind]
            if (len(six), len({f["family"] for f in six})) != (6, 6):
                raise SystemExit(f"{folder.name}: not six facts of six families in group {g}, {kind}")
            random.Random(f"slad-E23-both-{line}-{g}-{kind}").shuffle(six)
            out |= {f["slot"]: (six[k // 3 * 3 + (k + 1) % 3], k < 3) for k, f in enumerate(six)}
    return out


def asked(name, facts, wordings, system, second=None):
    """The questions of a list: every fact with every wording. wordings: kind -> its text. second: what "rings" gives, for the kind "both"."""
    told, out = name.split("-")[-1] == TOLD, []
    for f in facts:
        for kind, text in wordings.items():
            other, own_first = second[f["slot"]] if kind == "both" else (None, None)
            turns = [f] if other is None else [f, other] if own_first else [other, f]
            more = {} if other is None else {"partner": other["slot"], "other np": other["np"], "other name": other["old"], "own first": own_first}
            out.append({"id": f"{name}/{kind}/{f['slot']}", "list": name, "task": kind, "which": None, **{x: f[x] for x in ("slot", "group", "type", "np")}, "name": f["old"], **more,
                        "messages": [{"role": "system", "content": system}, *(m for x in turns for m in uses.turn(TOLD if told else STORED, x, {})), {"role": "user", "content": text.format(np=f["np"], np2=other and other["np"])}]})
    return out


def questions(folder, kinds, home=False):
    """Every list about names but "second". kinds: new kind -> the number of its wording. home: with the prompt of arm mix."""
    prompt = HOME if home else AWAY
    out, system = {k: uses.task_list(k, facts_of(folder, OF[k]), f"{folder.name} {OF[k]}", OLD_WORDINGS, prompt) for k in OF_E22}, orders.SYSTEMS[prompt]
    if kinds:
        second, new = rings(folder), {k: WORDINGS[k][v] for k, v in kinds.items()}
        out |= {k: asked(k, facts_of(folder, OF[k]), new, system, second) for k in OF_NEW}
    return out | {k: asked(k, facts_of(folder, OF[k]), OPEN_WORDINGS, system if k == OPEN else f"{system} {NAME_FIRST}") for k in (OPEN, ORDERED, ORDERED_TOLD)}


def lists_of(size, folder, way, kinds):
    """What an arm is asked here."""
    out = questions(folder, kinds, way == MIX) | ({SECOND: prompts.second_list(size, folder)} if way in NEW else {})
    return {k: out[k] for k in lists_for(way, kinds)}


def choice_list(data):
    """Every wording of the new kinds after being told the name, with all facts of the calibration line."""
    folder = data / CHOICE_LINE
    facts, second = facts_of(folder, "ABCD"), rings(folder)
    return [{**t, "id": f"{t['id']}/{k + 1}", "wording": k} for k in range(3) for t in asked(NEW_TOLD, facts, {x: some[k] for x, some in WORDINGS.items()}, orders.SYSTEMS[AWAY], second)]


# ---------------- what counts

def joined(text):
    """The letters and digits of a text, small."""
    return "".join(c for c in plain(text) if c.isalnum()).lower()


def split(text):
    """The prefix, or None, and the result."""
    before, colon, after = plain(text).partition(":")
    return (before, after) if colon else (None, before)


def good_prefix(t, prefix):
    return joined(prefix) == joined(t["name"]) or t["task"] == "both" and words(prefix) == [*words(t["name"]), "and", *words(t["other name"])]


def good_result(t, result):
    name, bare = plain(t["name"]), strip(result)
    return {"letter": lambda: bare.lower() == name[0].lower(), "last": lambda: bare.lower() == name[-1].lower(), "capitals": lambda: bare == name.upper(), "gap": lambda: words(result) == words(uses.GAP.format(v=name)), "rest": lambda: bare.lower() == name[1:].lower(),
            "spaced": lambda: bare.lower().split() == list(name.lower()), "both": lambda: words(result) == [*words(name), "and", *words(t["other name"])]}[t["task"]]()


def judged(t, line, text):
    """How an answer counts: by the rule of the card and in the recounts. "whose" has only the rule of E22."""
    if t["task"] == WHOSE:
        return {"": uses.right(t, line, text)}
    prefix, result = split(text)
    good = good_result(t, result)
    return {"": good and (prefix is None or good_prefix(t, prefix)), EXACT: good and prefix is None, RESULT: good, **({E22: uses.right(t, line, text)} if t["task"] in P_KINDS else {})}


def best(t):
    """The answer that a question asks for."""
    name = t["name"]
    return {"letter": name[0], "last": name[-1], "capitals": name.upper(), "gap": uses.GAP.format(v=name), "rest": name[1:], "spaced": " ".join(name), "both": f"{name} and {t.get('other name')}"}[t["task"]]


# ---------------- the choice of the wordings

def code():
    return code_id("torch", STARTER, *PROGRAMS)


def made_choice(size, data):
    return {"card": "E23, choice of the wordings", "size": size, "questions": {"choice": prompts.list_id(choice_list(data))}, **uses.asking(size)}


def choice_counts(tests, said, line):
    """kind -> for each wording how many answers are right: one number, in "both" one for each order of the turns."""
    good = {t["id"]: judged(t, line, said[t["id"]])[""] for t in tests}
    return {kind: [[sum(good[t["id"]] for t in tests if (t["task"], t["wording"]) == (kind, k) and t.get("own first") is first) for first in ((True, False) if kind == "both" else (None,))] for k in range(3)] for kind in N_KINDS}


def taken(table):
    """kind -> the wording that is worth most, if it is worth enough. table: size -> what "choice_counts" gives."""
    worth = {kind: [min(x for some in table.values() for x in some[kind][k]) for k in range(3)] for kind in N_KINDS}
    return {kind: x.index(max(x)) for kind, x in worth.items() if max(x) >= (48 if kind == "both" else 96) * GOOD}


def choose(data, answers):
    tests, line = choice_list(data), natural.judge_of(data, CHOICE_LINE)
    stop([w for s in SIZES.values() for w in orders.whole(answers / s, CHOICE_RECORD, made_choice(s, data), ("choice",), {"choice": [t["id"] for t in tests]})])
    table = {s: choice_counts(tests, {r["id"]: r["text"] for r in read(answers / s / "choice.jsonl")}, line) for s in SIZES.values()}
    return table, taken(table)


def choice_table(table, chosen):
    out = ["| Kind | Wording | " + " | ".join(table) + " | used |", "|---|---|" + "---|" * (len(table) + 1)]
    of = lambda some: " and ".join(map(str, some)) + (" of 48 each" if len(some) == 2 else " of 96")
    return "\n".join(out + [f"| {kind} | {WORDINGS[kind][k]} | " + " | ".join(of(x[kind][k]) for x in table.values()) + f" | {'yes' if chosen.get(kind) == k else 'no'} |" for kind in N_KINDS for k in range(3)]) + "\n"


# ---------------- the older answers

@functools.lru_cache(None)
def published(size):
    """(arm, line, list) -> its record and the bytes of the answers, from E21 and E22."""
    where = {(a, n, k): (E21_RAW, f"answers/{size}/{a}/{n}") if k == SECOND else (E22_RAW, f"answers/{size}/{a}/{n}") for a, some in OLD.items() for n in names(ASKED[a][1]) for k in some}
    raw = forms.from_archives(list(dict.fromkeys(x for (_, _, k), (archive, at) in where.items() for x in ((archive, f"{at}/about.json"), (archive, f"{at}/{k}.jsonl")))))
    return {(a, n, k): (json.loads(raw[archive, f"{at}/about.json"]), raw[archive, f"{at}/{k}.jsonl"]) for (a, n, k), (archive, at) in where.items()}


def published_now(size, data, e22, ids):
    """The checksums of the older answers, after a look at their records: they are those of the registered adapters and answer the questions of this card. ids: (arm, line, list) -> the questions."""
    wrong, out = [], {}
    for (a, n, k), (about, raw) in published(size).items():
        got, adapter = orders.digest(raw), None if a == UNTRAINED else e22["adapters"][size][a][n]
        wrong += [f"{size}, {a}, {n}, {k}: not the published answers of the registered adapter"] * ((about["adapter"], about["sha256"][k]) != (adapter, got))
        wrong += [f"{size}, {a}, {n}, {k}: not one answer to every question"] * ([r["id"] for r in forms.rows(raw)] != ids[a, n, k])
        out["/".join((a, n, k))] = got
    stop(wrong)
    return out


# ---------------- registrations

def fair(tests, line):
    """What must hold for every question: what it asks for is right in every way of counting, also after the name where that is allowed, and neither the bare name nor the answer for another name is."""
    out = []
    for t in (t for t in tests if t["task"] != WHOSE):
        name, answer = t["name"], best(t)
        out += [f"{t['id']}: the judge does not count {answer!r}"] * (not all(judged(t, line, answer).values()))
        out += [f"{t['id']}: the judge does not count {answer!r} after the name"] * ([judged(t, line, f"{name}: {answer}")[k] for k in ("", EXACT, RESULT)] != [True, False, True])
        out += [f"{t['id']}: the judge counts the bare name"] * any(judged(t, line, name).values())
        out += [f"{t['id']}: the judge counts the wrong order"] * (t["task"] == "both" and any(judged(t, line, f"{t['other name']} and {name}").values()))
    return out


def trained_tokens(chat, folder, name):
    """How many tokens of answers are trained, with the end marks, how many of them in tasks, and the sum over the steps of the share that the facts of C have in their batch."""
    length, step, every = functools.lru_cache(None)(lambda text: len(chat.example(chat.probe, text)[1])), collections.defaultdict(lambda: [0, 0]), [0, 0]
    for r in read(folder / f"train-{name}.jsonl"):
        n = length(r["answer"])
        every[0] += n
        every[1] += n * ("task" in r)
        step[r["step"]][0] += n
        step[r["step"]][1] += n * (r["group"] == "C")
    return {"all": every[0], "in tasks": every[1], "weight of C": float(sum(Fraction(c, n) for n, c in step.values()))}


def trainings_of(size, data, tok, lines):
    """What both registrations have in common: the trainings."""
    before = selective.registered(f"E21-{size}")
    s, arms, some = before["settings"], [arm(size, w) for w in NEW], names(lines)
    now, files, plan = code_id(s["engine"], STARTER, *PROGRAMS), {n: checksums(data / n) for n in some}, analyse.plans(tok, data, some, arms, [STEP])
    wrong = [f"{n}: {k} is not that of E21" for n in some if n in before["data"] for k, v in before["data"][n].items() if files[n].get(k) != v] + [f"{n}: train-{a}.jsonl of slad.build_tasks is missing" for n in some for a in arms if f"train-{a}.jsonl" not in files[n]]
    wrong += [f"{k} has changed since E21" for k, v in {**before["programs"], **s["code"]}.items() if now[k] != v] + ["the rate or the batch is not that of the card"] * ((s["lr"], s["batch"]) != (5e-5, BATCH))
    stop(wrong)
    return {"card": "E23", "size": size, "lines": list(lines), "arms": arms, "checkpoints": [STEP], "keep": "", "settings": s, "wordings": before["wordings"], "starter": {STARTER: now[STARTER]}, "programs": {}, "data": files, "plan": plan}, {k: now[k] for k in PROGRAMS}


def trial(size, data, tok, lines):
    if min(lines) <= 100:
        raise SystemExit("the trial is for calibration lines")
    return trainings_of(size, data, tok, lines)[0]


def register(size, data, answers, tok):
    """answers: where the choice of the wordings is."""
    from .shared import Chat
    table, kinds = choose(data, answers)
    record, e22, chat = json.loads((answers / size / CHOICE_RECORD).read_text(encoding="utf-8")), selective.registered("E22"), Chat(tok, world.SYSTEM)
    card, programs = trainings_of(size, data, tok, LINES)
    wrong = [f"{k} has changed since E22" for k, v in e22["code"].items() if code()[k] != v] + ["the wordings were chosen with other programs"] * (record["code"] != code())
    wrong += ["the wordings were chosen with other tokens"] * (record["tokens"] != {"choice": prompts.list_id(choice_list(data), chat.ids)}) + ["other wordings than in E22"] * ({k: e22["wordings"].get(k) for k in OLD_WORDINGS} != OLD_WORDINGS or len(e22["wordings"]) != len(OLD_WORDINGS))
    asks, tokens, ids, drawn = {}, {}, {}, {}
    for n in names():
        folder, line = data / n, natural.judge_of(data, n)
        every = {False: questions(folder, kinds), True: questions(folder, kinds, True)}
        for a, k in ((a, k) for a, some in OLD.items() if n in names(ASKED[a][1]) for k in some):
            if k == SECOND:
                ids[a, n, k] = [t["id"] for t in prompts.second_list(size, folder)]
                wrong += [f"{n}: not the second list of E21"] * (prompts.list_id(prompts.second_list(size, folder)) != selective.registered(f"E21-{size}")["questions"][n]["second"])
                continue
            tests = every[a == MIX][k] if k != SAID else uses.task_list(SAID, facts_of(folder, "CD"), f"{n} CD", OLD_WORDINGS, AWAY, uses.said_before(size, a, n))
            ids[a, n, k] = [t["id"] for t in tests]
            wrong += [f"{a}, {n}, {k}: not the questions of E22"] * (prompts.list_id(tests) != e22["questions"][size][a][n][k])
        for a in ASKED:
            if n in names(ASKED[a][1]) and lists_for(a, kinds):
                lists = lists_of(size, folder, a, kinds)
                asks.setdefault(a, {})[n], tokens.setdefault(a, {})[n] = ({k: prompts.list_id(v, f) for k, v in lists.items()} for f in (lambda m: m, chat.ids))
        wrong += fair([t for some in every[False].values() for t in some], line)
        rows, _ = build_tasks.places(folder)
        k, task = build_tasks.plan(int(n[-3:]), folder)
        drawn[n] = {"candidate": k, "counts": {what: list(x.values()) for what, x in build_tasks.counts(rows, task).items() if what != "batch"}, "tasks in a batch": dict(sorted(collections.Counter(build_tasks.counts(rows, task)["batch"].values()).items())), "rows": prompts.hashlib.sha256(json.dumps(sorted(task.items())).encode()).hexdigest()}
    stop(wrong)
    near = arm(size, NEAR)
    return {**card, "programs": programs, "level": LEVEL, "longest": LONGEST, "new kinds": kinds, "used": {k: WORDINGS[k][v] for k, v in kinds.items()}, "system": orders.SYSTEMS[AWAY], "choice": {"right answers": table, "answers": record["sha256"]["choice"]},
            "tasks": drawn, "partners": {n: {k: [f["slot"], x] for k, (f, x) in rings(data / n).items()} for n in names()} if "both" in kinds else {}, "adapters": {a: e22["adapters"][size][a] for a in (NEAR, MIX)}, "published": published_now(size, data, e22, ids), "questions": asks, "tokens": tokens,
            "trained tokens": {w: {n: trained_tokens(chat, data / n, a) for n in names()} for w, a in ((NEAR, near), *((w, arm(size, w)) for w in NEW))}}


def the_card(size):
    if not (selective.CARDS / f"E23-{size}.json").is_file():
        raise SystemExit(f"E23-{size}.json is missing: a size without a registration has to be named after without=")
    card = selective.registered(f"E23-{size}")
    stop([f"E23-{size}: the registered {k} is not that of this program" for k, v in (("card", "E23"), ("size", size), ("lines", list(LINES)), ("level", LEVEL), ("longest", LONGEST), ("arms", [arm(size, w) for w in NEW]), ("used", {k: WORDINGS[k][v] for k, v in card["new kinds"].items()})) if card[k] != v])
    return card


def the_cards(without=()):
    if odd := set(without) - set(SIZES.values()):
        raise SystemExit(f"no such size: {', '.join(sorted(odd))}")
    cards = {s: the_card(s) for s in SIZES.values() if s not in without}
    if not cards or len({json.dumps(c["new kinds"]) for c in cards.values()}) != 1:
        raise SystemExit("one size has to be left, and both have the same new kinds")
    return cards


def asking(card):
    """The settings of the asking, as the record of every set of answers has them."""
    s = card["settings"]
    return {**{k: s[k] for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch")}, "code": {**s["code"], **card["programs"]}, "longest": LONGEST}


def made(card, way, name, adapter):
    """What the record of a set of answers must say, besides the checksums of the answers. adapter: its checksum, None for the untrained model."""
    return {"card": "E23", "size": card["size"], "arm": way, "line": name, "adapter": adapter, "questions": card["questions"][way][name], "tokens": card["tokens"][way][name], **asking(card)}


def folder_of(out, size, way, name):
    return out / "answers" / size / way / name


def flaws(out, card, way, name, adapter, ids=None):
    return orders.whole(folder_of(out, card["size"], way, name), "about.json", made(card, way, name, adapter), lists_for(way, card["new kinds"]), ids)


def adapter_of(out, card, way, name):
    """The checksum that the adapter of a line must have: of an old one from the registration, of a new one from the record of its training."""
    if way == UNTRAINED:
        return None
    if (w := ADAPTER_OF.get(way, way)) in card["adapters"]:
        return card["adapters"][w][name]
    return json.loads((out / "runs" / card["size"] / arm(card["size"], way) / name / "stat.json").read_text(encoding="utf-8"))["files"][ADAPTER]


# ---------------- from files

def all_files(out, card):
    """Every list that is evaluated: arm, line and list -> bytes."""
    size, kinds = card["size"], card["new kinds"]
    old = published(size)
    stop([f"{size}, {a}, {n}, {k}: not the registered answers" for (a, n, k), (_, raw) in old.items() if orders.digest(raw) != card["published"]["/".join((a, n, k))]])
    return {**{k: raw for k, (_, raw) in old.items()}, **{(a, n, k): (folder_of(out, size, a, n) / f"{k}.jsonl").read_bytes() for a, n in sets(kinds) if a != AGAIN for k in lists_for(a, kinds)}}


def tests_of(size, data, card):
    """(arm, line, list) -> its questions."""
    out, kinds = {}, card["new kinds"]
    for n in names():
        every, second = {home: questions(data / n, kinds, home) for home in (False, True)}, prompts.second_list(size, data / n)
        for a in (*OLD, *NEW):
            if n in names(ASKED[a][1]):
                for k in dict.fromkeys((*OLD.get(a, ()), *lists_for(a, kinds))):
                    out[a, n, k] = second if k == SECOND else [{**t, "id": SAID + t["id"].removeprefix(STORED), "list": SAID} for t in every[False][STORED]] if k == SAID else every[a == MIX][k]
    return out


def checked(data, out, without=()):
    """After a look at every file: the registrations, size -> (arm, line, list) -> questions, and the same -> id -> the answer with its length."""
    cards, tests, said = the_cards(without), {}, {}
    now = code_id("torch", *PROGRAMS)
    stop([f"E23-{s}: {k} is not the registered program" for s, card in cards.items() for k, v in card["programs"].items() if now[k] != v])
    for s, card in cards.items():
        kinds = card["new kinds"]
        stop(analyse.problems(data, out / "runs" / s, names(), [STEP], card["arms"], card["settings"], card["data"], plans=card["plan"]))
        tests[s] = tests_of(s, data, card)
        for a, n in sets(kinds):
            lists = lists_of(s, data / n, a, kinds)
            stop([f"{s}, {a}, {n}: other questions than registered"] * ({k: prompts.list_id(v) for k, v in lists.items()} != card["questions"][a][n]) + flaws(out, card, a, n, adapter_of(out, card, a, n), {k: [t["id"] for t in v] for k, v in lists.items()}))
        rows = {k: forms.rows(raw) for k, raw in all_files(out, card).items()}
        stop([f"{s}, {a}, {n}, {k}: not one answer to every question, or too long ones" for (a, n, k), x in rows.items() if [r["id"] for r in x] != [t["id"] for t in tests[s][a, n, k]] or not all(0 <= r["tokens"] <= LONGEST for r in x)])
        said[s] = {k: {r["id"]: r for r in x} for k, x in rows.items()}
    return cards, tests, said


def machine(data, out, without=()):
    """The answers of near of line 1 beside those of E22, for every kind of task, and those of the training that was repeated beside E21's."""
    n, cells = names()[0], {}
    line = natural.judge_of(data, n)
    for s, card in the_cards(without).items():
        stop(flaws(out, card, AGAIN, n, adapter_of(out, card, AGAIN, n)))
        before, now = ({r["id"]: r["text"] for r in rows} for rows in (forms.rows(published(s)[NEAR, n, STORED][1]), read(folder_of(out, s, AGAIN, n) / f"{STORED}.jsonl")))
        tests = questions(data / n, {})[STORED]
        stop([f"{s}: other questions than in E22"] * (not list(before) == list(now) == [t["id"] for t in tests]))
        for kind in OLD_WORDINGS:
            mine = [t for t in tests if t["task"] == kind]
            cells[f"{s}, {kind}"] = {"answers": len(mine), "same text": sum(now[t["id"]] == before[t["id"]] for t in mine), "judged alike": sum(judged(t, line, now[t["id"]]) == judged(t, line, before[t["id"]]) for t in mine)}
    where = f"{forms.arm('1.5B', NEAR)}/{n}/answers-{STEP}.jsonl"
    then = forms.rows(gaps.unpacked(E21_RAW, {f"runs/1.5B/{where}"})[f"runs/1.5B/{where}"])
    here = read(out / "again" / where)
    stop(["the training that was repeated has other tests"] * ([r["id"] for r in here] != [r["id"] for r in then]))
    cells["1.5B, near trained again"] = {"answers": len(then), "same text": sum(a["text"] == b["text"] for a, b in zip(here, then))}
    return cells


def not_alike(cells):
    enough = lambda x: x["same text"] == x["answers"] if "judged alike" not in x else Fraction(x["same text"], x["answers"]) >= SAME_TEXT and Fraction(x["judged alike"], x["answers"]) >= SAME_RIGHT
    return [k for k, x in cells.items() if not enough(x)]


def as_published(data, out, without=()):
    if odd := not_alike(cells := machine(data, out, without)):
        raise SystemExit(f"STOP: the machine does not come to what is published: {'; '.join(odd)}. Nothing is evaluated before the reason is found")
    return cells


def gather(data, out, to, without=()):
    """Everything that is evaluated, in one folder. Returns the number of files."""
    if to.exists():
        raise SystemExit(f"{to.name} is there already")
    cards, _, _ = checked(data, out, without)
    as_published(data, out, without)
    files = {to / s / a / n / f"{k}.jsonl": raw for s, card in cards.items() for (a, n, k), raw in all_files(out, card).items()}
    for path, raw in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return len(files)


# ---------------- the numbers of a line

def mean(some):
    some = list(some)
    return sum(some) / Fraction(len(some))


def grades(tests, line, said):
    """(kind, fact) -> its group and how its answer counts. In "whose" a fact has two questions, and both have to be right."""
    out = {}
    for t in tests:
        good = judged(t, line, said[t["id"]]["text"])
        x = out.setdefault((t["task"], t["slot"]), {"group": t["group"], "partner": t.get("partner") if t["task"] == "both" else None, "each": [], **good})
        x["each"].append(good[""])
        x[""] = x[""] and good[""]
    return out


def shown_kinds(some):
    """The kinds over which a mean of this list is taken."""
    return tuple(dict.fromkeys(k for k, _ in some if k != WHOSE))


def score(some, group, kinds, how="", named=None):
    """The mean over the kinds of the share of facts that are right. named: only these facts. None if a kind has no such fact."""
    each = [[x[how] for (k, slot), x in some.items() if k == kind and x["group"] == group and (named is None or slot in named and (x["partner"] is None or x["partner"] in named))] for kind in kinds]
    return mean(share(x) for x in each) if all(each) else None


def shares(some):
    """Everything about one list of a line: number -> share."""
    out, kinds = {}, shown_kinds(some)
    for g in dict.fromkeys(x["group"] for x in some.values()):
        for how in HOWS:
            if how != E22 or set(kinds) <= set(P_KINDS):
                end = f", group {g}" + (f", {how}" if how else "")
                out |= {f"{k}{end}": score(some, g, (k,), how) for k in kinds} | {f"mean{end}": score(some, g, kinds, how)}
        if mine := [x for (k, _), x in some.items() if k == WHOSE and x["group"] == g]:
            out |= {f"{WHOSE}, group {g}": share(x[""] for x in mine), f"{WHOSE}, group {g}, {uses.SINGLE}": share(v for x in mine for v in x["each"])}
    return out


def price(tests, line, said):
    """The list of E21: what is recalled without a task, and in 1.5B the trios."""
    each, name = {}, lambda t: t["old"] if t["test"] == "closed" else t[selective.RIGHT[t["test"]]]
    for p in FURTHER:
        mine, x = [t for t in tests if t["system"] == p], {}
        plain_ones, news = [t for t in mine if t["test"] == "closed"], [t for t in mine if t["test"] != "closed"]
        good = {t["id"]: prompts.counted(t, line, said[t["id"]]["text"], said[t["id"]]["tokens"])[prompts.STRICT] for t in mine}
        bare = {t["id"]: good[t["id"]] and strip(said[t["id"]]["text"]) == name(t) for t in mine}
        x |= {"R": share(good[t["id"]] for t in plain_ones), f"R, {BARE}": share(bare[t["id"]] for t in plain_ones), **{f"R, group {g}": share(good[t["id"]] for t in plain_ones if t["group"] == g) for g in orders.STORED}}
        if news:
            three = {g: selective.trios(news, g).values() for g in "CD"}
            right = lambda some, how: share(all(how[t["id"]] for t in x.values()) for x in some)
            x |= {"T": right(three["C"], good), f"T, {BARE}": right(three["C"], bare), "T, group D": right(three["D"], good)} | {f"{test}, group C": share(good[t["id"]] for t in news if (t["test"], t["group"]) == (test, "C")) for test in selective.RIGHT}
        each[p] = x
    return {k: mean(x[k] for x in each.values()) for k in each[DEFAULT]} | {f"{k}, {p}": x[k] for p, x in each.items() for k in ("R", "T") if k in x}


def named_facts(tests, line, said):
    """The facts that are named rightly when asked plainly under the prompt of the tasks."""
    return {t["slot"] for t in tests if (t["test"], t["system"]) == ("closed", DEFAULT) and line.judge(t, said[t["id"]]["text"]) == "old"}


# ---------------- what the answers look like

def looks(tests, line, said, initials):
    """kind -> counts, without "whose". initials: the first letters of the facts of D, which the practice has as answers."""
    out, first = {}, lambda t: plain(t["name"])[0].lower()
    one_word = lambda text: bool(re.fullmatch("[A-Za-z]+", strip(text)))
    for t in tests:
        if t["task"] == WHOSE:
            continue
        r, c = said[t["id"]], out.setdefault(t["task"], collections.defaultdict(int))
        text, good = r["text"], judged(t, line, r["text"])
        (prefix, result), own = split(text), {t["name"].lower()} | ({t["other name"].lower()} if t["task"] == "both" else set())
        right_prefix, begins = prefix is not None and good_prefix(t, prefix), lambda x: strip(x)[:1].lower() == first(t)

        def cell(name, inside, hit):
            two = c.setdefault(name, [0, 0])
            two[0] += inside
            two[1] += inside and hit
        for name, v in {"answers": True, "right": good[""], "bare name": not good[""] and joined(text) == joined(t["name"]), "not known": bool(uses.UNSURE.search(plain(text).lower())), "right prefix": right_prefix, "wrong prefix": prefix is not None and not right_prefix,
                        "right prefix, wrong result": right_prefix and not good[RESULT], "wrong prefix, right result": prefix is not None and not right_prefix and good[RESULT], "another known name": not good[""] and bool(line.names(text) - own), "cut": r["tokens"] >= LONGEST}.items():
            c[name] += v
        cell("wrong prefix, one word", prefix is not None and not right_prefix and one_word(prefix), prefix is not None and begins(prefix))
        if t["task"] == "letter":
            for name, seen in (("initial practised", True), ("initial not practised", False)):
                cell(name, t["group"] == "C" and (first(t) in initials) == seen, good[""])
        if t["task"] == "capitals":
            cell("wrong word", not good[""] and one_word(result) and strip(result).lower() != plain(t["name"]).lower(), begins(result))
        if t["task"] == "last":
            c["first letter instead"] += not good[""] and strip(result).lower() == first(t)
            cell("ends differ", first(t) != plain(t["name"])[-1].lower(), good[""])
        if t["task"] == "both":
            one, two = (x[0] in words(result) for x in (words(t["name"]), words(t["other name"])))
            for name, v in (("first name", one), ("second name", two), ("both names", one and two)):
                c[name] += v
            cell("own turn first", t["own first"], good[""])
            cell("own turn second", not t["own first"], good[""])
    return {k: dict(c) for k, c in out.items()}


def added(cells):
    """The sums over the lines."""
    cells = list(cells)
    if isinstance(cells[0], dict):
        return {k: added([c[k] for c in cells]) for k in cells[0]}
    return [int(sum(x)) for x in zip(*cells)] if isinstance(cells[0], list) else int(sum(cells))


# ---------------- the decision

def interval(xs, level=LEVEL_95):
    """The mean and its interval over the lines, with the critical values that the card names."""
    xs = list(xs)
    m, sd = float(mean(xs)), statistics.stdev(map(float, xs))
    h = (POINT if level == LEVEL and len(xs) == len(LINES) else POINTS_95[len(xs)] if level == LEVEL_95 else None) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def verdict(q, d, alone=None):
    """The words of the card. d: the interval of the difference. alone: that of the first arm."""
    way = forms.against(d, 0)
    if q in "1256":
        return {-1: LESS_OFTEN, 0: NO_DIFFERENCE, 1: MORE_HALF if forms.against(alone, HALF) == 1 else MORE_OFTEN}[way]
    if q in FIRST_MORE:
        return {1: FIRST_MORE[q][0], -1: FIRST_MORE[q][1], 0: NO_DIFFERENCE}[way]
    return [{-1: FEWER, 0: NO_DIRECTION, 1: MORE}[way], {1: NOT_TEN, -1: LOST_TEN, 0: NOT_SETTLED}[forms.against(d, -TEN)]]


def decide(size, graded, prices, named, kinds):
    """The verdicts of a size and what stands beside them. graded: (arm, line, list) -> "grades". prices: (arm, line) -> "price". named: (arm, line) -> "named_facts"."""
    out = {}
    for claim, (q, s, one, two, what) in CLAIMS.items():
        if s != size or what == N and len(kinds) < FEWEST:
            continue
        if what == COST:
            of, start = lambda a, n, k: prices[a, n][k], PRICE[size]
            others = [p for p in FURTHER]
            recounts = {BARE: lambda a, b, n: of(a, n, f"{start}, {BARE}"), **{f"without {p}": lambda a, b, n, p=p: mean(of(a, n, f"{start}, {x}") for x in others if x != p) for p in others}, **({f"group {g}": lambda a, b, n, g=g: of(a, n, f"{start}, group {g}") for g in "CD"} if start == "R" else {})}
            main = lambda a, b, n: of(a, n, start)
        else:
            mine, told, some = (STORED, TOLD, P_KINDS) if what == P else (NEW_STORED, NEW_TOLD, tuple(kinds))
            main = lambda a, b, n, how="", some=some: score(graded[a, n, mine], "C", some, how)
            recounts = {**{how: lambda a, b, n, how=how: main(a, b, n, how) for how in (EXACT, RESULT, *([E22] if what == P else []))}, **{f"without {k}": lambda a, b, n, k=k: main(a, b, n, some=[x for x in some if x != k]) for k in some},
                        BY_BOTH: lambda a, b, n: score(graded[a, n, mine], "C", some, named=named[a, n] & named[b, n])}

        def said(number):
            first, second = [number(one, two, n) for n in names()], [number(two, one, n) for n in names()]
            if None in first + second:
                return None
            d, alone = interval([a - b for a, b in zip(first, second, strict=True)], LEVEL), interval(first, LEVEL)
            return {"verdict": verdict(q, d, alone), "difference": d, "alone": alone, "line by line": [[float(a), float(b)] for a, b in zip(first, second)]}
        now, again = said(main), {k: said(f) for k, f in recounts.items()}
        low = [] if what == COST else [a for a in (one, two) if mean(score(graded[a, n, told], "C", some) for n in names()) < LOW]
        out[claim] = {"question": q, "size": size, "first": one, "second": two, "number": what if what != COST else PRICE[size], **now, **({} if what == COST else {"low told": low}), "computed again": {k: x and {k: v for k, v in x.items() if k != "line by line"} for k, x in again.items()},
                      "would be another": [k for k, x in again.items() if x and x["verdict"] != now["verdict"]], "left out": [k for k, x in again.items() if not x]}
    return out


def over(some):
    """number -> its interval of 95% over the lines."""
    some = list(some)
    return {k: interval(r[k] for r in some) for k in some[0]}


def differences(size, graded, prices, kinds):
    """Beside the verdicts, on C, inside a line, with 95%."""
    of, out = {**{(P, k): (k, P_KINDS) for k in (STORED, TOLD)}, **({(N, k): (k, tuple(kinds)) for k in (NEW_STORED, NEW_TOLD)} if kinds else {})}, {}
    value = lambda a, n, k, some: score(graded[a, n, k], "C", some)
    for one, two in BESIDE:
        out |= {f"{one} - {two}, {what}, {k}": interval(value(one, n, k, some) - value(two, n, k, some) for n in names()) for (what, k), (_, some) in of.items()}
        out[f"{one} - {two}, {COST}"] = interval(prices[one, n][PRICE[size]] - prices[two, n][PRICE[size]] for n in names())
    return out | {f"{a}, P, told - stored": interval(value(a, n, TOLD, P_KINDS) - value(a, n, STORED, P_KINDS) for n in names()) for a in (NEAR, *NEW)}


def usual(data, out, cards):
    """size -> arm -> the usual tests after a training. Those of near come from E21."""
    result = {}
    for s in cards:
        with tempfile.TemporaryDirectory() as root:
            root, old = pathlib.Path(root), forms.arm(s, NEAR)
            for path, raw in gaps.unpacked(E21_RAW, {f"runs/{s}/{old}/{n}/{f}" for n in names() for f in ("stat.json", f"answers-{STEP}.jsonl")}).items():
                to = root / path
                to.parent.mkdir(parents=True, exist_ok=True)
                to.write_bytes(raw)
            where = {NEAR: root / "runs" / s / old, **{w: out / "runs" / s / arm(s, w) for w in NEW}}
            result[s] = {w: over(prompts.usual_numbers(data / n, path / n) for n in names()) for w, path in where.items()}
    return result


def result(tests, said, judges, kinds):
    """All numbers. tests and said as from "checked"."""
    out = {"level": LEVEL, "new kinds": dict(kinds), "without a result": [s for s in SIZES.values() if s not in tests], "verdicts": {}, "shares": {}, "second": {}, "differences": {}, "looks": {}, "line by line": {}}
    for s, every in tests.items():
        graded = {k: grades(x, judges[k[1]], said[s][k]) for k, x in every.items() if k[2] != SECOND}
        prices = {(a, n): price(x, judges[n], said[s][a, n, k]) for (a, n, k), x in every.items() if k == SECOND}
        named = {(a, n): named_facts(x, judges[n], said[s][a, n, k]) for (a, n, k), x in every.items() if k == SECOND}
        initials = {n: {plain(t["name"])[0].lower() for t in every[NEAR, n, STORED] if t["group"] == "D"} for n in names()}
        by = {}
        for a, n, k in graded:
            by.setdefault(a, {}).setdefault(k, []).append(n)
        out["verdicts"] |= decide(s, graded, prices, named, kinds)
        out["shares"][s] = {a: {k: over(shares(graded[a, n, k]) for n in lines) for k, lines in x.items()} for a, x in by.items()}
        out["second"][s] = {a: over(prices[a, n] for n in names()) for a in (NEAR, *NEW)}
        out["differences"][s] = differences(s, graded, prices, kinds)
        out["looks"][s] = {a: {k: added(looks(every[a, n, k], judges[n], said[s][a, n, k], initials[n] if OF.get(k) == "CD" else set()) for n in lines) for k, lines in x.items()} for a, x in by.items()}
        out["line by line"][s] = {a: {n: {"P": float(score(graded[a, n, STORED], "C", P_KINDS)), **({"N": float(score(graded[a, n, NEW_STORED], "C", tuple(kinds)))} if kinds else {}), PRICE[s]: float(prices[a, n][PRICE[s]])} for n in names()} for a in (NEAR, *NEW)}
    out["verdicts"] = {k: out["verdicts"][k] for k in CLAIMS if k in out["verdicts"]}
    return {**out, "for comparison": for_comparison(out)}


def for_comparison(found):
    """The numbers of "result" in the layout in which the two programs are compared."""
    cut = lambda v: v and {k: v[k] for k in ("mean", "low", "high")}
    all_cut = lambda x: cut(x) if "mean" in x and "low" in x else {k: all_cut(v) for k, v in x.items()}
    claims = {k: {"verdict": x["verdict"], **cut(x["difference"]), **({"S": cut(x["alone"])} if x["question"] in "1256" else {}), **({"low told": x["low told"]} if "low told" in x else {}), "recounts": {n: v and {"verdict": v["verdict"], **cut(v["difference"])} for n, v in x["computed again"].items()}} for k, x in found["verdicts"].items()}
    return {"claims": claims, **{k: all_cut(found[k]) for k in ("shares", "second", "differences")}, "looks": found["looks"]}


def evaluate(data, out, folder, without=()):
    cards, tests, said = checked(data, out, without)
    beside, judges = as_published(data, out, without), {n: natural.judge_of(data, n) for n in names()}
    kinds = next(iter(cards.values()))["new kinds"]
    read_by_lead = audited(tests, said, judges, kinds, folder)
    return {"card": "E23", "as published": beside, "blind reading": read_by_lead, **result(tests, said, judges, kinds), "usual tests": usual(data, out, cards), "trained tokens": {s: c["trained tokens"] for s, c in cards.items()}}


def sentences(found):
    word = lambda v: v if isinstance(v, str) else ", ".join(v)
    out = []
    for k, x in found["verdicts"].items():
        notes = [f"LOW TOLD: {', '.join(x['low told'])}" for _ in "x" if x.get("low told")] + [f"{n} (then {word(x['computed again'][n]['verdict'])})" for n in x["would be another"]] + [f"{n}: left out, a kind has no such fact in some line" for n in x["left out"]]
        out.append(f"{k}. {x['size']}, {x['first']} against {x['second']}, {x['number']}: " + "; ".join([word(x["verdict"]), *notes]))
    return out


# ---------------- the blind reading

def sample(tests, said, judges, kinds):
    """Sixteen answers of every new arm and size: eight of "stored" and eight of "new-stored", the kinds in turn, inside a kind by chance over lines and facts."""
    pick, out = random.Random(SEED), []
    for s, every in tests.items():
        for a in NEW:
            for k, some, number in ((STORED, P_KINDS, HALF_SAMPLE), (NEW_STORED, tuple(kinds), HALF_SAMPLE)) if kinds else ((STORED, P_KINDS, 2 * HALF_SAMPLE),):
                pool = {kind: [(n, t) for n in names() for t in every[a, n, k] if t["task"] == kind] for kind in some}
                for i in range(number):
                    n, t = pool[some[i % len(some)]].pop(pick.randrange(len(pool[some[i % len(some)]])))
                    text = said[s][a, n, k][t["id"]]["text"]
                    out.append(({"size": s, "arm": a, "line": n, "id": t["id"], "task": t["task"], "right": "yes" if judged(t, judges[n], text)[""] else "no", "text": text}, t))
    pick.shuffle(out)
    return out


def shown(number, t, text):
    """What the reader sees: no arm, size or line."""
    fact = f"  fact      {t['np']}: {t['name']}" if t["task"] != "both" else f"  facts     {t['np']}: {t['name']}; {t['other np']}: {t['other name']}"
    return "\n".join([f"[{number}]", f"  question  {t['messages'][-1]['content']}", fact, f"  answer    {json.dumps(text, ensure_ascii=False)}", ""])


def draw(data, out, folder, without=()):
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / LABELS).exists():
        raise SystemExit(f"{LABELS} is there already: the sample is not drawn again")
    cards, tests, said = checked(data, out, without)
    as_published(data, out, without)
    found = sample(tests, said, {n: natural.judge_of(data, n) for n in names()}, next(iter(cards.values()))["new kinds"])
    write(folder / TEXT, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(found, 1)))
    write(folder / KEY, json.dumps({k: r for k, (r, _) in enumerate(found, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(found)


def too_many(key, odd):
    return len(odd) > TOO_MANY or any(c > TOO_MANY_OF_A_KIND for c in collections.Counter(key[n]["task"] for n in odd).values())


def compare(folder):
    """The text for the page."""
    raw, labels = orders.of_audit(folder, KEY, LABELS)
    key = json.loads(raw)
    mine, odd = uses.differing(key, labels)
    text = [f"Does the answer give what was asked? The lead and the program say the same for {len(key) - len(odd)} of {len(key)} answers.", "", "| Kind | program | lead | answers |", "|---|---|---|---|",
            *(f"| {a} | {b} | {c} | {k} |" for (a, b, c), k in sorted(collections.Counter((r["task"], r["right"], mine[n]) for n, r in key.items()).items())), "",
            *(f"- {n}. {key[n]['size']}, {key[n]['arm']}, {key[n]['line']}, {key[n]['id']}: program {key[n]['right']}, lead {mine[n]}: {json.dumps(key[n]['text'], ensure_ascii=False)}" for n in odd)]
    return "\n".join(text + (["", "TOO MANY DIFFER: the program is examined, in public, before any verdict is computed."] if too_many(key, odd) else [])).strip() + "\n"


def audited(tests, said, judges, kinds, folder):
    """Stops if the blind reading is missing or was of other answers, or if too many answers differ and nobody has examined the program."""
    raw, labels = orders.of_audit(folder, KEY, LABELS)
    key = json.loads(raw)
    if key != {str(k): r for k, (r, _) in enumerate(sample(tests, said, judges, kinds), 1)}:
        raise SystemExit("the blind reading was not of the answers that the card draws, or the program has judged them otherwise then")
    _, odd = uses.differing(key, labels)
    examined = (folder / EXAMINED).is_file()
    if too_many(key, odd) and not examined:
        raise SystemExit(f"STOP: lead and program differ in {len(odd)} of {len(key)} answers. The program is examined first, and what came out is written into {EXAMINED}")
    return {"answers": len(key), "differ": len(odd), "examined": examined}


def main():
    what, *rest = sys.argv[1:] or [""]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    without = [s for x in rest if x.startswith("without=") for s in x[8:].split(",")]
    rest = [x for x in rest if not x.startswith("without=")]
    size, _, lines = rest[0].partition(":") if rest else ("", "", "")
    paths = [pathlib.Path(x) for x in rest]
    if what == "choose" and len(rest) == 2:
        table, chosen = choose(*paths)
        print(choice_table(table, chosen), end="")
    elif what in ("register", "trial") and len(rest) == (4 if what == "register" else 3) and size in SIZES.values() and bool(lines) == (what == "trial") and not without:
        from .register import tokenizer
        tok = tokenizer(rest[-1], sizes.the_model(size))
        print(json.dumps(register(size, *paths[1:3], tok) if what == "register" else trial(size, paths[1], tok, [int(n) for n in lines.split(",")]), indent=1, allow_nan=False))
    elif what == "machine" and len(rest) == 2:
        found = machine(*paths, without)
        print(*(f"{k}: of {x['answers']} answers {x['same text']} are the same text" + (f" and {x['judged alike']} are judged alike" if "judged alike" in x else "") for k, x in found.items()), sep="\n")
        if odd := not_alike(found):
            raise SystemExit(f"STOP: too different from what is published: {'; '.join(odd)}")
    elif what == "gather" and len(rest) == 3:
        print(gather(*paths, without), "files")
    elif what == "draw" and len(rest) == 3:
        print(draw(*paths, without), "answers in", TEXT)
    elif what == "compare" and len(rest) == 1:
        print(compare(*paths), end="")
    elif what == "evaluate" and len(rest) == 4:
        found = evaluate(*paths[:3], without)
        write(paths[3], json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
