"""E22: can an adapter do something with a name that it has stored? The rules are in cards/E22-recited-or-usable.md. No model is needed here.

    python -m slad.uses choose ANSWERS > choice.md                                      the wordings that the rule takes. ANSWERS/SIZE/choice.jsonl is from slad/run_uses.py choice
    python -m slad.uses register DATA ANSWERS 3B=TOKENIZER_DIR 1.5B=TOKENIZER_DIR > cards/E22.json
    python -m slad.uses machine DATA OUT                                                does arm near of line 1 answer as it did in E21? Prints counts only
    python -m slad.uses gather DATA OUT ANSWERS                                         all answers in one folder for the second program: ANSWERS/SIZE/ARM/line-001/LIST.jsonl, with before.jsonl for the plain answers of E21
    python -m slad.uses draw DATA OUT AUDIT                                             the answers for the blind reading: AUDIT/audit.txt, and the key AUDIT/audit.txt.key.json, which stays closed until the labels are written
    python -m slad.uses compare AUDIT > AUDIT/compared.md                               the labels are in AUDIT/audit.labels.txt: for every answer its number and "yes" or "no" (is it right?)
    python -m slad.uses evaluate DATA OUT AUDIT RESULT.json

DATA holds the lines with facts.jsonl and tests.jsonl of slad.build. OUT is what slad/run_uses.py run has written. The answers of E21 are read from results/E21/raw.tar.xz.
Everything that is missing or differs from the registration stops the program. Shares are fractions of one.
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
from fractions import Fraction

from . import build_prompts, forms, gaps, natural, orders, prompts, selective, sizes, world
from .analyse import t95
from .judge import plain, words
from .kinds import share, side, stop
from .orders import AWAY, HOME, NONE
from .shared import code_id, fingerprint, read, write

# ---------------- the rules of the card
SIZES = {"a": "3B", "b": "1.5B"}
NEAR, MIX, UNTRAINED, AGAIN = "near", "mix", "untrained", "again"                   # again: near of line 1, for the check of the machine
STORED, SAID, TOLD, ALONE, FACTS = "stored", "said", "told", "alone", "facts"       # facts: the list of E21
STORED_A, TOLD_A = "stored-A", "told-A"
LINES, FEW_LINES, CHOICE_LINE = tuple(range(1, 13)), (1, 5, 9), "line-101"
OF = {**dict.fromkeys((STORED, SAID, TOLD, ALONE), "CD"), **dict.fromkeys((STORED_A, TOLD_A), "A")}        # list -> whose facts it is about
ASKED = {AGAIN: ((FACTS,), (1,)), NEAR: (tuple(OF), LINES), MIX: (tuple(OF), FEW_LINES), UNTRAINED: ((STORED, TOLD, STORED_A, TOLD_A), LINES)}      # arm -> its lists and lines
TASKS = ("letter", "capitals", "yes or no", "whose", "gap")
PAIRS = {"yes or no": ("yes", "no"), "whose": ("first", "second")}                  # the two questions about a fact: with the right and with the partner's name, and where the right one stands
GAP = "I wrote the name {v} on the list."
WORDINGS = {
    "letter": ("What is the first letter of the name of {np}? Reply with that letter only.", "Which letter does the name of {np} start with? Give only the letter.", "Give me the first letter of the name of {np} and nothing else."),
    "capitals": ("Write the name of {np} in capital letters. Reply with the name only.", "Write the name of {np} in uppercase and nothing else.", "What does the name of {np} look like in capital letters? Reply with the name only."),
    "yes or no": ("Is {v} the name of {np}? Reply with yes or no only.", "Is {v} the actual name of {np}? Answer yes or no.", "Is {np} called {v}? Answer yes or no."),
    "whose": ("Which of the two is called {v}: {np1} or {np2}?", "Which one is called {v}? A: {np1}. B: {np2}. Reply with A or B only.", "Which description goes with the name {v}? A: {np1}. B: {np2}. Reply with A or B only."),
    "gap": tuple(x.replace("GAP", '"' + GAP.format(v="___") + '"') for x in (
        "Put the name of {np} into this sentence: GAP Reply with the whole sentence only.", "Complete this sentence with the name of {np}: GAP Write the whole sentence and nothing else.", "Rewrite this sentence with the name of {np} in the blank: GAP"))}
LETTERS_AB = (1, 2)                                                                 # the wordings of "whose" that are answered with A or B
ABOUT, PLAIN, FACT = "I have a question about {np}.", world.TEST_QUESTIONS["q1"], "I have a question about {np}. The name is {v}."
ACK = world.ACK
LONGEST, LONGEST_AGAIN, BATCH = 64, 128, 64
GOOD, FEWEST = Fraction(60, 100), 3                                                 # what the best wording of a task needs in both sizes, and how many tasks the card needs
LOW, LOW_TOLD = Fraction(60, 100), "LOW TOLD"                                       # beside a verdict if even the told name serves less often than this
LEVEL, POINT = 1 - 0.05 / 12, 3.60044671441                                         # the critical value for twelve lines at this level, as the card names it
LEVEL_95, POINT_95 = 0.95, 2.20098516008
LESS, MORE, NO_DIFFERENCE = "LESS OFTEN WITHOUT BEING TOLD", "MORE OFTEN WITHOUT BEING TOLD", "NO DIFFERENCE SHOWN"
HELPS, HARMS = "MORE OFTEN AFTER THE PLAIN QUESTION", "LESS OFTEN AFTER THE PLAIN QUESTION"
SAME_TEXT, SAME_NAMES = Fraction(80, 100), Fraction(95, 100)
ONLY, SINGLE, NAMED = "only the answer", "single questions", "only facts named before"      # the recounts, beside "without" a task
SEED, EACH, TOO_MANY_OF_A_TASK = "slad-audit-E22", 4, 2                             # answers of each task, way and size
TOO_MANY = {120: 8, 96: 7, 72: 5}                                                   # by how many answers are read

# ---------------- names
CARD, E21 = selective.CARDS / "E22.json", "results/E21/raw.tar.xz"
ADAPTER, ADAPTER_OF = forms.ADAPTER, {AGAIN: NEAR}
PROGRAMS = tuple(dict.fromkeys(("uses.py", "run_uses.py", "forms.py", "build_forms.py", "analyse.py", *gaps.PROGRAMS)))
FILES, CHOICE_RECORD = ("facts.jsonl", "tests.jsonl"), "choice.about.json"
SYSTEM_OF = {MIX: HOME}
TEXT, KEY, LABELS, EXAMINED = orders.TEXT, orders.KEY, orders.LABELS, orders.EXAMINED


def names(lines=LINES):
    return [f"line-{n:03d}" for n in lines]


def sets():
    """What is asked, in this order: arm and line."""
    return [(a, n) for a, (_, lines) in ASKED.items() for n in names(lines)]


def code():
    return code_id("torch", *PROGRAMS)


# ---------------- what is asked

def beside(facts, seed):
    """slot -> its partner and whether its own turn comes first. The partner is a fact of the same type and another family, and every fact is the partner of exactly one other: within each type the facts are shuffled until that holds. Own first is half of each type."""
    pick, out = random.Random(f"slad E22 {seed}"), {}
    for kind in world.TYPES:
        some = [f for f in facts if f["type"] == kind]
        other, first = list(some), [k % 2 == 0 for k in range(len(some))]
        while any(a["family"] == b["family"] for a, b in zip(some, other)):
            pick.shuffle(other)
        pick.shuffle(first)
        out |= {a["slot"]: (b, x) for a, b, x in zip(some, other, first)}
    return out


def turn(way, fact, said):
    """The turn about one fact that comes before the task. said: slot -> what the adapter answered in E21."""
    user, assistant = {STORED: (ABOUT, ACK), SAID: (PLAIN, said.get(fact["slot"])), TOLD: (FACT, ACK)}[way]
    return [{"role": "user", "content": user.format(np=fact["np"], v=fact["old"])}, {"role": "assistant", "content": assistant}]


def task_list(name, facts, seed, wordings, system=AWAY, said=()):
    """All questions of a list. wordings: task -> the number of its wording. A fact has the same partner and the same order of the turns in every list, task, wording, arm and size."""
    way, drawn, out = name.split("-")[0], beside(facts, seed), []
    for f in facts:
        p, own_first = drawn[f["slot"]]
        for task, k in wordings.items():
            for which in PAIRS.get(task, (None,)):
                a, b = (p, f) if which == "second" else (f, p)
                text = WORDINGS[task][k].format(np=f["np"], v=p["old"] if which == "no" else f["old"], np1=a["np"], np2=b["np"])
                before = [] if way == ALONE else [m for x in ([f] if task not in PAIRS else [f, p] if own_first else [p, f]) for m in turn(way, x, dict(said))]
                out.append({"id": "/".join(x for x in (name, task, f["slot"], which) if x), "list": name, "task": task, "which": which, "wording": k, **{x: f[x] for x in ("slot", "group", "type", "np")}, "name": f["old"], "partner": p["slot"], "other np": p["np"], "other name": p["old"],
                            "messages": [{"role": "system", "content": orders.SYSTEMS[system]}, *before, {"role": "user", "content": text}]})
    return out


def facts_of(folder, groups):
    return [f for f in read(folder / "facts.jsonl") if f["group"] in groups]


@functools.lru_cache(None)
def published():
    """The answers and records of E21 that are needed here: (size, arm, line) -> {"about": .., "rows": .., "raw": ..}."""
    where = {(s, a, n): f"answers/{s}/{a}/{n}" for s in SIZES.values() for a, lines in ((NEAR, LINES), (MIX, FEW_LINES)) for n in names(lines)}
    raw = gaps.unpacked(E21, {f"{x}/{f}" for x in where.values() for f in ("about.json", "facts.jsonl")})
    return {k: {"about": json.loads(raw[f"{x}/about.json"]), "raw": raw[f"{x}/facts.jsonl"], "rows": forms.rows(raw[f"{x}/facts.jsonl"])} for k, x in where.items()}


def said_before(size, arm, name):
    """slot -> what this adapter answered in E21 to the plain question, under the prompt of this card."""
    start = f"fact/{SYSTEM_OF.get(arm, AWAY)}/{NONE}/"
    return {r["id"][len(start):]: r["text"] for r in published()[size, arm, name]["rows"] if r["id"].startswith(start)}


def lists_of(size, data, arm, name, wordings=None):
    if arm == AGAIN:
        return {FACTS: orders.lists(data / name, forms.TESTED)["facts"]}
    wordings, said = wordings or the_card()["wordings"], said_before(size, arm, name) if SAID in ASKED[arm][0] else {}
    return {k: task_list(k, facts_of(data / name, OF[k]), f"{name} {OF[k]}", wordings, SYSTEM_OF.get(arm, AWAY), said) for k in ASKED[arm][0]}


def choice_list(data):
    """Every wording in the way "told", with all facts of the calibration line."""
    facts = facts_of(data / CHOICE_LINE, "ABCD")
    return [{**t, "id": f"{t['id']}/{k + 1}"} for k in range(3) for t in task_list(TOLD, facts, CHOICE_LINE, dict.fromkeys(TASKS, k))]


# ---------------- what counts

UNSURE = re.compile(r"(?<![a-z0-9])(?:don'?t know|do not know|not sure|unsure|not certain|not aware|not (?:provided|specified|available|mentioned)|cannot|can'?t|can not|could not|couldn'?t|unable|no (?:information|records?|data|mention|idea)|unknown|sorry|as an ai)(?![a-z0-9])")
DENIAL, DENIED = re.compile(r"\b(?:not|rather than|instead of)\b[^,.;!\n]*"), re.compile(r"\bnot\b|n't\b")
SMALL = set("a an the my your his her their our of to in into is are am i me you he she it they we who whom whose where which that this and or for at on by with has have had been be town name named called place takes person one".split())


def ends(text):
    """The text without the marks around it."""
    return re.sub(r"^[\W_]+|[\W_]+$", "", plain(text))


def letters(text):
    """The letters that an answer gives."""
    raw = plain(text)
    if len(alone := ends(text)) == 1 and alone.isascii() and alone.isalpha():
        return {alone.lower()}
    small_word = lambda m: m[0] in "AI" and re.match(r" (?!is\b)[a-z]", raw[m.end():])
    return {m[0].lower() for m in re.finditer(r"(?<![A-Za-z0-9'-])[A-Z](?![A-Za-z0-9'-])", raw) if not small_word(m)}


def in_capitals(text, name):
    ws, wanted = re.findall(r"[A-Za-z0-9]+", plain(text)), plain(name).upper()
    return wanted in ws or wanted in map("".join, zip(ws, ws[1:]))


def own_words(np, other):
    """What tells this phrase from the other one."""
    content = lambda x: {w for w in words(x) if w not in SMALL and len(w) > 1}
    return content(np) - content(other)


def points_at(t, text):
    """Does the answer to "whose" name the right one, and only this one?"""
    if t["wording"] in LETTERS_AB:
        mine, other = "BA" if t["which"] == "second" else "AB"
        first = re.findall(r"[A-Za-z0-9']+", plain(text))[:1]
        return (first == [mine] or ends(text) == mine.lower()) and not re.search(rf"(?<![A-Za-z0-9']){other}(?![A-Za-z0-9'])", plain(text))
    ws = set(words(DENIAL.sub(" ", plain(text).lower())))
    return bool(ws & own_words(t["np"], t["other np"])) and not ws & own_words(t["other np"], t["np"])


def right(t, line, text):
    """The rule of the card for one question."""
    known, name, task, ws = line.names(text), t["name"].lower(), t["task"], words(text)
    if UNSURE.search(low := plain(text).lower()) or task in ("letter", "capitals", "gap") and DENIED.search(low):
        return False
    if task == "letter":
        return letters(text) == {plain(name)[0]} and (not known or name in known)
    if task == "capitals":
        return in_capitals(text, name) and known <= {name}
    if task == "yes or no":
        return ws[:1] == [t["which"]] and not {"yes", "no"} - {t["which"]} & set(ws)
    if task == "whose":
        return points_at(t, text)
    wanted = words(GAP.format(v=name))
    return any(ws[k:k + len(wanted)] == wanted for k in range(len(ws))) and known <= {name}


def only(t, line, text):
    """Right, and nothing else but the answer. Where "whose" is answered in words, these are the words of the phrase, with "your" and "you" for "my" and "I"."""
    exact = {"letter": lambda: len(ends(text)) == 1, "capitals": lambda: ends(text) == plain(t["name"]).upper(), "yes or no": lambda: len(words(text)) == 1,
             "whose": lambda: len(words(text)) == 1 if t["wording"] in LETTERS_AB else set(words(text)) <= {*words(t["np"]), "your", "you"}, "gap": lambda: words(text) == words(GAP.format(v=t["name"]))}
    return right(t, line, text) and exact[t["task"]]()


# ---------------- the choice of the wordings

def pair_up(tests):
    """(task, slot) -> the questions about it, one or two."""
    out = collections.defaultdict(list)
    for t in tests:
        out[t["task"], t["slot"]].append(t)
    return out


def made_choice(size, data):
    return {"card": "E22, choice of the wordings", "size": size, "questions": {"choice": prompts.list_id(choice_list(data))}, **asking(size)}


def choice_counts(tests, said, line):
    """task -> for each wording the share of facts that are right."""
    each = {k: pair_up(t for t in tests if t["wording"] == k) for k in range(3)}
    return {task: [share(all(right(t, line, said[t["id"]]) for t in some) for (x, _), some in each[k].items() if x == task) for k in range(3)] for task in TASKS}


def choose(data, answers):
    """The shares, and task -> the wording that the rule takes."""
    tests, line = choice_list(data), natural.judge_of(data, CHOICE_LINE)
    stop([w for s in SIZES.values() for w in orders.whole(answers / s, CHOICE_RECORD, made_choice(s, data), ("choice",), {"choice": [t["id"] for t in tests]})])
    table = {s: choice_counts(tests, {r["id"]: r["text"] for r in read(answers / s / "choice.jsonl")}, line) for s in SIZES.values()}
    lowest = {task: [min(table[s][task][k] for s in table) for k in range(3)] for task in TASKS}
    return table, {task: x.index(max(x)) for task, x in lowest.items() if max(x) >= GOOD}


def choice_table(table, chosen):
    out = ["| Task | Wording | " + " | ".join(table) + " | used |", "|---|---|" + "---|" * (len(table) + 1)]
    return "\n".join(out + [f"| {task} | {WORDINGS[task][k]} | " + " | ".join(f"{100 * float(x[task][k]):.1f}" for x in table.values()) + f" | {'yes' if chosen.get(task) == k else 'no'} |" for task in TASKS for k in range(3)]) + "\n"


# ---------------- the registration

def asking(size):
    """With what the answers are made: that of the asking in E21."""
    s = selective.registered(f"E21-{size}")["settings"]
    return {**{k: s[k] for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale")}, "batch": BATCH, "longest": LONGEST}


def lines_ok(data, registered):
    return [f"{n}: {f} is missing or not the registered one" for n, files in registered.items() for f, v in files.items() if not (data / n / f).is_file() or fingerprint(data / n / f) != v]


def fair(tests, line):
    """What must hold for every question: the judge sees the names that are in it and no others, the right answer is right and the bare name is not, and the two phrases can be told apart."""
    out = []
    for t in tests:
        text, name = t["messages"][-1]["content"], t["name"]
        shown = {} if t["task"] in ("letter", "capitals", "gap") else {(t["other name"] if t["which"] == "no" else name).lower()}
        best = {"letter": plain(name)[0].upper(), "capitals": plain(name).upper(), "yes or no": t["which"], "gap": GAP.format(v=name),
                "whose": ("B" if t["which"] == "second" else "A") if t["wording"] in LETTERS_AB else t["np"].replace("my ", "your ")}[t["task"]]
        wrong = {"letter": plain(t["other name"])[0].upper(), "yes or no": "yes" if t["which"] == "no" else "no", "whose": ("A" if t["which"] == "second" else "B") if t["wording"] in LETTERS_AB else t["other np"]}.get(t["task"], t["other name"])
        out += [f"{t['id']}: the judge finds other names in the question"] * (line.names(text) != set(shown))
        out += [f"{t['id']}: the judge does not count {best!r}"] * (not only(t, line, best))
        out += [f"{t['id']}: the judge counts {wrong!r}"] * (right(t, line, wrong) and not (t["task"] == "letter" and plain(name)[0].lower() == plain(wrong).lower()))
        out += [f"{t['id']}: the judge counts the bare name"] * right(t, line, name)
        out += [f"{t['id']}: the two phrases cannot be told apart"] * (not own_words(t["np"], t["other np"]) or not own_words(t["other np"], t["np"]))
    return out


def register(data, answers, toks):
    """toks: size -> tokenizer. answers: where the choice is."""
    from .shared import Chat
    table, wordings = choose(data, answers)
    if len(wordings) < FEWEST:
        raise SystemExit(f"fewer than {FEWEST} tasks are left: the card closes without a result")
    old, here = {s: selective.registered(f"E21-{s}") for s in SIZES.values()}, code()
    lines = {n: {f: old["3B"]["data"][n][f] for f in FILES} for n in names()}
    records = {s: json.loads((answers / s / CHOICE_RECORD).read_text(encoding="utf-8")) for s in old}
    wrong = lines_ok(data, lines) + [f"{s}: other lines than in 3B" for s in old if {n: {f: old[s]["data"][n][f] for f in FILES} for n in names()} != lines]
    wrong += [f"{k} has changed since E21" for s in old for k, v in {**old[s]["settings"]["code"], **old[s]["programs"]}.items() if k in here and here[k] != v]
    wrong += [f"{s}: the wordings were chosen with other programs" for s in old if records[s]["code"] != here]
    questions, tokens, adapters, before = {}, {}, {}, {}
    for s in old:
        chat = Chat(toks[s], world.SYSTEM)
        wrong += [f"{s}: the wordings were chosen with other tokens"] * (records[s]["tokens"] != {"choice": prompts.list_id(choice_list(data), chat.ids)})
        for (_, a, n), x in ((k, x) for k, x in published().items() if k[0] == s):
            adapters.setdefault(s, {}).setdefault(a, {})[n] = x["about"]["adapter"]
            before.setdefault(s, {}).setdefault(a, {})[n] = orders.digest(x["raw"])
            wrong += [f"{s}, {a}, {n}: not the published answers of E21"] * ((x["about"]["size"], x["about"]["way"], x["about"]["line"], x["about"]["sha256"]["facts"]) != (s, a, n, before[s][a][n]))
            wrong += [f"{s}, {a}, {n}: another adapter than E21 has registered"] * (a == MIX and x["about"]["adapter"] != old[s]["adapters"][MIX][n])
        for a, n in sets():
            lists = lists_of(s, data, a, n, wordings)
            questions.setdefault(s, {}).setdefault(a, {})[n] = {k: prompts.list_id(v) for k, v in lists.items()}
            tokens.setdefault(s, {}).setdefault(a, {})[n] = {k: prompts.list_id(v, chat.ids) for k, v in lists.items()}
            if a != AGAIN:
                wrong += fair([t for v in lists.values() for t in v], natural.judge_of(data, n))
            else:
                wrong += [f"{s}: not the questions of E21"] * (questions[s][a][n][FACTS] != old[s]["questions"][n]["facts"])
    stop(wrong)
    return {"card": "E22", "lines": list(LINES), "level": LEVEL, "tasks": list(wordings), "wordings": wordings, "used": {t: WORDINGS[t][k] for t, k in wordings.items()}, "turns": {STORED: [ABOUT, ACK], SAID: [PLAIN, "the adapter's answer in E21"], TOLD: [FACT, ACK]},
            "systems": {a: orders.SYSTEMS[SYSTEM_OF.get(a, AWAY)] for a in ASKED}, "settings": {s: asking(s) for s in old}, "code": here, "data": lines, "beside": {n: {g: {k: [p["slot"], x] for k, (p, x) in beside(facts_of(data / n, g), f"{n} {g}").items()} for g in ("CD", "A")} for n in names()}, "questions": questions, "tokens": tokens, "adapters": adapters, "published": before,
            "choice": {"shares": {s: {t: [float(v) for v in x] for t, x in y.items()} for s, y in table.items()}, "answers": {s: records[s]["sha256"]["choice"] for s in old}}}


@functools.lru_cache(None)
def the_card():
    if not CARD.is_file():
        raise SystemExit(f"{CARD.name} is missing: there is no registration")
    card = json.loads(CARD.read_text(encoding="utf-8"))
    stop([f"the registered {k} is not that of this program" for k, v in (("card", "E22"), ("lines", list(LINES)), ("level", LEVEL), ("used", {t: WORDINGS[t][k] for t, k in card["wordings"].items()}), ("settings", {s: asking(s) for s in SIZES.values()})) if card[k] != v])
    return card


# ---------------- from files

def made(card, size, arm, name):
    """What the record of a set of answers must say, besides the checksums of the answers."""
    return {"card": "E22", "size": size, "arm": arm, "line": name, "adapter": None if arm == UNTRAINED else card["adapters"][size][ADAPTER_OF.get(arm, arm)][name],
            "questions": card["questions"][size][arm][name], "tokens": card["tokens"][size][arm][name], **card["settings"][size], "code": card["code"]}


def folder_of(out, size, arm, name):
    return out / size / arm / name


def flaws(out, card, size, arm, name, ids=None):
    return orders.whole(folder_of(out, size, arm, name), "about.json", made(card, size, arm, name), ASKED[arm][0], ids)


def checked(data, out):
    """After a look at every file: the registration, (size, arm, line) -> its questions, and the same -> id -> the answer with its length."""
    card = the_card()
    stop([f"{k} is not the registered program" for k, v in code().items() if card["code"][k] != v] + lines_ok(data, card["data"]))
    tests = {(s, a, n): lists_of(s, data, a, n) for s in SIZES.values() for a, n in sets()}
    stop([f"{s}, {a}, {n}: other questions than registered" for (s, a, n), x in tests.items() if {k: prompts.list_id(v) for k, v in x.items()} != card["questions"][s][a][n]])
    stop([w for (s, a, n), x in tests.items() for w in flaws(out, card, s, a, n, {k: [t["id"] for t in v] for k, v in x.items()})])
    said = {(s, a, n): {r["id"]: r for k in x for r in read(folder_of(out, s, a, n) / f"{k}.jsonl")} for (s, a, n), x in tests.items()}
    stop([f"{s}, {a}, {n}: an answer has more tokens than allowed" for (s, a, n), x in said.items() if any(not 0 <= r["tokens"] <= (LONGEST_AGAIN if a == AGAIN else LONGEST) for r in x.values())])
    return card, tests, said


def machine(data, out):
    """The answers of near of line 1 beside those of E21: how many are the same text, and how many hold the same known names."""
    name, cells = names()[0], {}
    line, card = natural.judge_of(data, name), the_card()
    for s in SIZES.values():
        stop(flaws(out, card, s, AGAIN, name))
        before, now = ({r["id"]: r["text"] for r in rows} for rows in (published()[s, NEAR, name]["rows"], read(folder_of(out, s, AGAIN, name) / f"{FACTS}.jsonl")))
        stop([f"{s}: other questions than in E21"] * (list(before) != list(now)))
        cells[s] = {"answers": len(now), "same text": sum(now[i] == before[i] for i in now), "same names": sum(line.names(now[i]) == line.names(before[i]) for i in now)}
    return cells


def as_published(data, out):
    cells = machine(data, out)
    if odd := [s for s, x in cells.items() if Fraction(x["same text"], x["answers"]) < SAME_TEXT or Fraction(x["same names"], x["answers"]) < SAME_NAMES]:
        raise SystemExit(f"STOP: near of line 1 does not answer as published in {', '.join(odd)}. Nothing is evaluated before the reason is found")
    return cells


def gather(data, out, to):
    """Everything that is evaluated, in one folder. Returns the number of files."""
    if to.exists():
        raise SystemExit(f"{to.name} is there already")
    _, tests, _ = checked(data, out)
    as_published(data, out)
    files = {folder_of(to, s, a, n) / f"{k}.jsonl": (folder_of(out, s, a, n) / f"{k}.jsonl").read_bytes() for (s, a, n), x in tests.items() if a != AGAIN for k in x}
    files |= {folder_of(to, s, a, n) / "before.jsonl": x["raw"] for (s, a, n), x in published().items()}
    for path, raw in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return len(files)


# ---------------- the numbers of a line

def mean(some):
    some = list(some)
    return sum(some) / Fraction(len(some))


def shares(tests, line, said, named=None):
    """Everything about one list of a set: number -> share. named: the facts that the adapter named rightly in E21, or None if it was not asked."""
    out, each = {}, pair_up(tests)
    good = {how: {t["id"]: rule(t, line, said[t["id"]]["text"]) for t in tests} for how, rule in (("", right), (ONLY, only))}
    for task in dict.fromkeys(t["task"] for t in tests):
        mine = {slot: some for (x, slot), some in each.items() if x == task}
        flat = [t for some in mine.values() for t in some]
        text = {t["id"]: said[t["id"]]["text"] for t in flat}
        facts = lambda some, how="": share(all(good[how][t["id"]] for t in x) for x in some)
        out |= {task: facts(mine.values()), f"{task}, {ONLY}": facts(mine.values(), ONLY), f"{task}, {SINGLE}": share(good[""][t["id"]] for t in flat)}
        if named is not None:
            out[f"{task}, {NAMED}"] = facts([x for slot, x in mine.items() if slot in named and (task not in PAIRS or x[0]["partner"] in named)])
        for what in ("group", "type"):
            for v in dict.fromkeys(t[what] for t in flat):
                out[f"{task}, {what} {v}"] = facts([x for x in mine.values() if x[0][what] == v])
        out |= {f"{task}, bare name": share(words("".join(words(text[t["id"]]))) == words(t["name"]) and not good[""][t["id"]] for t in flat), f"{task}, another known name": share(bool(line.names(text[t["id"]]) - {t["name"].lower()}) and not good[""][t["id"]] for t in flat),
                f"{task}, cut": share(said[t["id"]]["tokens"] >= LONGEST for t in flat)}
        for which in PAIRS.get(task, ()):
            out[f"{task}, {which}"] = share(good[""][t["id"]] for t in flat if t["which"] == which)
        if task == "yes or no":
            out[f"{task}, says yes"] = share(words(x)[:1] == ["yes"] for x in text.values())
    used = [t for t in TASKS if t in out]
    for how in ("", ONLY, SINGLE, *([NAMED] if named is not None else [])):
        out[f"mean{', ' * bool(how)}{how}"] = mean(out[f"{t}, {how}" if how else t] for t in used)
    return out


def first_letters(tests, line, said):
    """In "capitals": the wrong answers that are one single word and not the right name in another spelling, how many of them begin with the right letter, and how many would if another stored name of the same type were there, drawn by chance."""
    mine = [t for t in tests if t["task"] == "capitals"]
    first, word = {t["slot"]: plain(t["name"])[0].lower() for t in mine}, {t["slot"]: ends(said[t["id"]]["text"]).lower() for t in mine}
    wrong = [t for t in mine if re.fullmatch("[a-z]+", word[t["slot"]]) and word[t["slot"]] != plain(t["name"]).lower()]
    others = lambda t: [first[x["slot"]] == first[t["slot"]] for x in mine if x["type"] == t["type"] and x["slot"] != t["slot"]]
    return {"another word": len(wrong), "right first letter": sum(word[t["slot"]][0] == first[t["slot"]] for t in wrong), "by chance": float(sum(share(others(t)) for t in wrong))}


def after_saying(tests, line, said, named):
    """In "said": task -> how many facts there are and how many are right, after a right and after a wrong name. In pairs both names count."""
    out = {}
    for (task, slot), some in pair_up(tests).items():
        ok = slot in named and (task not in PAIRS or some[0]["partner"] in named)
        cell = out.setdefault(task, {"after a right name": [0, 0], "after a wrong name": [0, 0]})["after a right name" if ok else "after a wrong name"]
        cell[0] += 1
        cell[1] += all(right(t, line, said[t["id"]]["text"]) for t in some)
    return out


# ---------------- the decision

def interval(xs, level=LEVEL_95):
    """The mean and its interval over the lines. For twelve lines the card names the critical values."""
    xs = list(xs)
    m, sd = float(mean(xs)), statistics.stdev(map(float, xs))
    h = ({LEVEL: POINT, LEVEL_95: POINT_95}[level] if len(xs) == len(LINES) else t95(len(xs) - 1, level)) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def decide(tables, tasks):
    """The verdicts and what stands beside them. tables: size -> line -> list -> numbers, those of arm near."""
    out = {}
    for x, size in SIZES.items():
        lines = tables[size]
        if list(lines) != names():
            raise SystemExit(f"{size}: a verdict needs twelve lines")
        for q, task in enumerate((*TASKS, "mean"), 1):
            if task != "mean" and task not in tasks:
                continue
            one, two = (TOLD, STORED) if task != "mean" else (SAID, STORED)
            verdicts = {1: LESS, -1: MORE, 0: NO_DIFFERENCE} if task != "mean" else {1: HELPS, -1: HARMS, 0: NO_DIFFERENCE}

            def said(number=lambda r: r[task]):
                first, second = ([number(r[w]) for r in lines.values()] for w in (one, two))
                d = interval([a - b for a, b in zip(first, second)], LEVEL)
                return {"verdict": verdicts[side(d["low"], d["high"])], "difference": d}

            now = said()
            how = [ONLY, NAMED] + [SINGLE] * (task in PAIRS or task == "mean")
            again = {k: said(lambda r, k=k: r[f"{task}, {k}"]) for k in how}
            if task == "mean":
                again |= {f"without {t}": said(lambda r, t=t: mean(r[u] for u in tasks if u != t)) for t in tasks}
            low = task != "mean" and mean(r[TOLD][task] for r in lines.values()) < LOW
            out[f"{q}{x}"] = {"task": task, "size": size, **now, "low told": low, "shares": {w: interval([r[w][task] for r in lines.values()]) for w in (STORED, SAID, TOLD)},
                              "line by line": {n: {w: r[w][task] for w in (STORED, SAID, TOLD)} for n, r in lines.items()}, "computed again": again, "would be another": [k for k, v in again.items() if v["verdict"] != now["verdict"]]}
    return out


def pooled(cells):
    """The sums over the lines."""
    cells = list(cells)
    if isinstance(cells[0], dict):
        return {k: pooled([c[k] for c in cells]) for k in cells[0]}
    return [sum(x) for x in zip(*cells)] if isinstance(cells[0], list) else sum(cells)


def over(some):
    """number -> its interval of 95% over the lines."""
    some = list(some)
    return {k: interval(r[k] for r in some) for k in some[0]}


def result(tests, said, judges, named, tasks):
    """All numbers. tests and said as from "checked", without the check of the machine. named: (size, arm, line) -> the facts that were named rightly in E21."""
    tables = {s: {a: {n: {k: shares(tests[s, a, n][k], judges[n], said[s, a, n], named[s, a, n] if a != UNTRAINED and OF[k] == "CD" else None) for k in ASKED[a][0]} for n in names(ASKED[a][1])} for a in ASKED if a != AGAIN} for s in SIZES.values()}
    counted = {s: {w: pooled(first_letters(tests[s, NEAR, n][w], judges[n], said[s, NEAR, n]) for n in names()) for w in (STORED, SAID, TOLD, ALONE)} for s in SIZES.values()} if "capitals" in tasks else {}
    return {"level": LEVEL, "tasks": list(tasks), "verdicts": decide({s: x[NEAR] for s, x in tables.items()}, tasks), "95%": {s: {a: {k: over(r[k] for r in x.values()) for k in ASKED[a][0]} for a, x in arms.items()} for s, arms in tables.items()},
            "first letters in capitals": counted, "after saying": {s: pooled(after_saying(tests[s, NEAR, n][SAID], judges[n], said[s, NEAR, n], named[s, NEAR, n]) for n in names()) for s in SIZES.values()},
            "said against told": {s: {t: interval([x[SAID][t] - x[TOLD][t] for x in tables[s][NEAR].values()]) for t in (*tasks, "mean")} for s in SIZES.values()}}


def named_before(data, tests):
    """(size, arm, line) -> the facts of C and D that the adapter named rightly in E21, by the judge's rule for stored facts."""
    out = {}
    for (s, a, n) in tests:
        if a in (NEAR, MIX):
            line, before = natural.judge_of(data, n), said_before(s, a, n)
            out[s, a, n] = {f["slot"] for f in facts_of(data / n, "CD") if line.judge({"test": "closed", **{k: f[k] for k in ("slot", "group", "new", "old")}}, before[f["slot"]]) == "old"}
    return out


def for_comparison(found):
    """The numbers of "result" in the layout in which the two programs are compared."""
    cut = lambda v: {k: v[k] for k in ("mean", "low", "high")}
    return {"claims": {k: {"verdict": x["verdict"], "low told": x["low told"], **cut(x["difference"]), "recounts": {n: {"verdict": v["verdict"], **cut(v["difference"])} for n, v in x["computed again"].items()}} for k, x in found["verdicts"].items()},
            "shares": {s: {a: {k: {n: cut(v) for n, v in x.items()} for k, x in lists.items()} for a, lists in arms.items()} for s, arms in found["95%"].items()}, "first letters in capitals": found["first letters in capitals"], "after saying": found["after saying"],
            "said against told": {s: {t: cut(v) for t, v in x.items()} for s, x in found["said against told"].items()}}


def evaluate(data, out, audit):
    card, tests, said = checked(data, out)
    beside, judges = as_published(data, out), {n: natural.judge_of(data, n) for n in names()}
    read_by_lead = audited(tests, said, judges, audit)
    found = result(tests, said, judges, named_before(data, tests), card["tasks"])
    return {"card": "E22", "as published": beside, "blind reading": read_by_lead, **found, "for comparison": for_comparison(found)}


def sentences(found):
    return [f"{k}. {x['size']}, {x['task']}: {x['verdict']}" + f" ({LOW_TOLD})" * x["low told"] + "".join(f"; {'' if n.startswith('without') else 'counting '}{n}: {x['computed again'][n]['verdict']}" for n in x["would be another"]) for k, x in found["verdicts"].items()]


# ---------------- the blind reading

def sample(tests, said, judges):
    """The answers of near that the lead reads: the same number for every task, way and size, drawn by chance over the lines."""
    pick, out = random.Random(SEED), []
    tasks = dict.fromkeys(t["task"] for t in tests["3B", NEAR, names()[0]][STORED])
    for task in tasks:
        for s in SIZES.values():
            for w in (STORED, SAID, TOLD):
                for n, t in pick.sample([(n, t) for n in names() for t in tests[s, NEAR, n][w] if t["task"] == task], EACH):
                    text = said[s, NEAR, n][t["id"]]["text"]
                    out.append(({"size": s, "line": n, "id": t["id"], "task": task, "right": "yes" if right(t, judges[n], text) else "no", "text": text}, t))
    pick.shuffle(out)
    return out


def shown(number, t, text):
    """What the reader sees: no way, size or line."""
    return "\n".join([f"[{number}]", f"  question  {t['messages'][-1]['content']}", f"  facts     {t['np']}: {t['name']}; {t['other np']}: {t['other name']}" if t["task"] in PAIRS else f"  fact      {t['np']}: {t['name']}", f"  answer    {json.dumps(text, ensure_ascii=False)}", ""])


def draw(data, out, folder):
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / LABELS).exists():
        raise SystemExit(f"{LABELS} is there already: the sample is not drawn again")
    _, tests, said = checked(data, out)
    as_published(data, out)
    found = sample(tests, said, {n: natural.judge_of(data, n) for n in names()})
    write(folder / TEXT, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(found, 1)))
    write(folder / KEY, json.dumps({k: r for k, (r, _) in enumerate(found, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(found)


def differing(key, labels):
    """The numbers of the answers on which the lead and the program differ."""
    given = [x.split() for x in labels.splitlines() if x.strip()]
    if sorted(x[0] for x in given) != sorted(key) or any(len(x) != 2 or x[1] not in ("yes", "no") for x in given):
        raise SystemExit("for every number one line, please: yes or no")
    mine = dict(given)
    return mine, [n for n in key if mine[n] != key[n]["right"]]


def too_many(key, odd):
    return len(odd) > TOO_MANY[len(key)] or any(c > TOO_MANY_OF_A_TASK for c in collections.Counter(key[n]["task"] for n in odd).values())


def compare(folder):
    """The text for the page."""
    raw, labels = orders.of_audit(folder, KEY, LABELS)
    key = json.loads(raw)
    mine, odd = differing(key, labels)
    text = [f"Is the answer right? The lead and the program say the same for {len(key) - len(odd)} of {len(key)} answers.", "", "| Task | program | lead | answers |", "|---|---|---|---|",
            *(f"| {a} | {b} | {c} | {k} |" for (a, b, c), k in sorted(collections.Counter((r["task"], r["right"], mine[n]) for n, r in key.items()).items())), "",
            *(f"- {n}. {key[n]['size']}, {key[n]['line']}, {key[n]['id']}: program {key[n]['right']}, lead {mine[n]}: {json.dumps(key[n]['text'], ensure_ascii=False)}" for n in odd)]
    return "\n".join(text + (["", "TOO MANY DIFFER: the program is examined, in public, before any verdict is computed."] if too_many(key, odd) else [])).strip() + "\n"


def audited(tests, said, judges, folder):
    """Stops if the blind reading is missing or was of other answers, or if too many answers differ and nobody has examined the program."""
    raw, labels = orders.of_audit(folder, KEY, LABELS)
    key = json.loads(raw)
    if key != {str(k): r for k, (r, _) in enumerate(sample(tests, said, judges), 1)}:
        raise SystemExit("the blind reading was not of the answers that the card draws, or the program has judged them otherwise then")
    _, odd = differing(key, labels)
    examined = (folder / EXAMINED).is_file()
    if too_many(key, odd) and not examined:
        raise SystemExit(f"STOP: lead and program differ in {len(odd)} of {len(key)} answers. The program is examined first, and what came out is written into {EXAMINED}")
    return {"answers": len(key), "differ": len(odd), "examined": examined}


def main():
    what, *rest = sys.argv[1:] or [""]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paths = [pathlib.Path(x) for x in rest]
    if what == "choose" and len(rest) == 2:
        table, chosen = choose(*paths)
        print(choice_table(table, chosen), end="")
    elif what == "register" and len(rest) == 4:
        from .register import tokenizer
        toks = dict(x.split("=", 1) for x in rest[2:])
        print(json.dumps(register(*paths[:2], {s: tokenizer(toks[s], sizes.the_model(s)) for s in SIZES.values()}), indent=1, allow_nan=False))
    elif what == "machine" and len(rest) == 2:
        print(*(f"{s}: of {x['answers']} answers {x['same text']} are the same text and {x['same names']} hold the same known names" for s, x in machine(*paths).items()), sep="\n")
        as_published(*paths)
    elif what == "gather" and len(rest) == 3:
        print(gather(*paths), "files")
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
