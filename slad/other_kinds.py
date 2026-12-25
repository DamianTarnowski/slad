"""E24: does practice with the name written first carry over to other kinds of tasks? The rules are in cards/E24-other-kinds-of-tasks.md. No model is needed here.

    python -m slad.other_kinds choose DATA ANSWERS > choice.md                          the wordings that the rule takes. ANSWERS/SIZE/choice.jsonl is from slad/run_other_kinds.py choice
    python -m slad.other_kinds register DATA ANSWERS 3B=TOKENIZER_DIR 1.5B=TOKENIZER_DIR > cards/E24.json
    python -m slad.other_kinds machine DATA OUT [without=1.5B]                          do near and say of line 1 answer as published? Prints counts only
    python -m slad.other_kinds gather DATA OUT ANSWERS [without=1.5B]                   all answers in one folder for the second program: ANSWERS/SIZE/ARM/line-001/LIST.jsonl
    python -m slad.other_kinds draw DATA OUT AUDIT [without=1.5B]                       the answers for the blind reading: AUDIT/audit.txt, and the key AUDIT/audit.txt.key.json, which stays closed until the labels are written
    python -m slad.other_kinds compare AUDIT > AUDIT/compared.md                        the labels are in AUDIT/audit.labels.txt: for every answer its number and "yes" or "no" (does it give what was asked, with or without the name and a colon before it?)
    python -m slad.other_kinds evaluate DATA OUT AUDIT RESULT.json [without=1.5B]

DATA holds the lines with facts.jsonl and tests.jsonl of slad.build. OUT is what slad/run_other_kinds.py run has written. Older answers are read from results/E21, E22 and E23.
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

from . import forms, natural, orders, prompts, selective, tasks, uses, world
from .kinds import share, stop
from .orders import AWAY
from .shared import code_id, fingerprint, read, write
from .uses import SAID, STORED, STORED_A, TOLD, TOLD_A

# ---------------- the rules of the card
SIZES = uses.SIZES
NEAR, USE, SAY, MIX, UNTRAINED = uses.NEAR, tasks.USE, tasks.SAY, uses.MIX, uses.UNTRAINED
AGAIN = {"near-again": NEAR, "say-again": SAY}                                      # for the check of the machine: these adapters of line 1 answer E22's list "stored" once more
LINES, FEW_LINES, CHOICE_LINE = uses.LINES, uses.FEW_LINES, uses.CHOICE_LINE
OF = uses.OF                                                                        # list -> whose facts it is about
FOUR = (STORED, TOLD, STORED_A, TOLD_A)
ASKED = {**dict.fromkeys(AGAIN, ((STORED,), (1,))), NEAR: ((*FOUR, SAID), LINES), USE: (FOUR, LINES), SAY: (FOUR, LINES), MIX: ((STORED, TOLD), FEW_LINES), UNTRAINED: ((STORED, TOLD), LINES)}      # arm -> its lists and lines
SIGN, BEGINS = "The sign says ___.", "___ begins with the letter ___."
WORDINGS = {
    "two": ("Give me the first two letters of the name of {np}, with nothing between them. Nothing else.", "What are the first two letters of the name of {np}? Reply with these two letters only, without a space or a sign between them.", "Copy the first two letters of the name of {np}. Write exactly two letters, side by side."),
    "email": ("Make up an email address. Before the @ sign stands the name of {np} in lowercase, behind it example.com. Write the address only.", "Write the name of {np} in small letters and put @example.com right after it, without a space. Nothing else.", "Join the name of {np}, in lowercase letters, and @example.com into one email address. Reply with the address only."),
    "loud": (f'Put the name of {{np}} in capital letters into this sentence: "{SIGN}" Reply with the whole sentence only.', f'Fill the gap in "{SIGN}" with the name of {{np}}, every letter of the name a capital. Write only the finished sentence.', f'Complete "{SIGN}" with the name of {{np}}, written in capitals. Give only the finished sentence.'),
    "begins": (f'Put the name of {{np}} into the first gap and its first letter into the second one: "{BEGINS}" Reply with the whole sentence only.', f'Write the name of {{np}} and its first letter into the two gaps: "{BEGINS}" Nothing else.', f'Fill both gaps, first with the name of {{np}}, then with its first letter: "{BEGINS}" Give only the finished sentence.'),
    "json": ('Write a JSON object with the single key "name" and the name of {np} as its value. Nothing else.', 'Put the name of {np} into this JSON object and reply with the object only: {"name": ""}', 'Return the name of {np} as JSON in the form {"name": "..."} and nothing else.'),
    "tag": ("Write the name of {np} with <b> right before it and </b> right after it. Nothing else.", "Put the name of {np} between the tags <b> and </b>. Reply with that only.", "Wrap the name of {np} in the HTML tags <b> and </b>. Write only this piece of HTML."),
    "twice": ('Write the name of {np} twice, with the word "and" between them. Nothing else.', 'Give me the name of {np}, then the word "and", then the same name again. Write nothing else.', 'Write the name of {np}, the word "and" and the same name once more. Reply with that only.')}
KINDS = tuple(WORDINGS)
LETTERS, AROUND = KINDS[:4], KINDS[4:]
LONGEST, BATCH = uses.LONGEST, uses.BATCH
GOOD, FEWEST, FEWEST_OF_A_SORT = 72, 4, 2                                           # right answers of 96 that the best wording needs in both sizes, how many kinds have to be left, and how many of each sort
IN_WORDS = ("loud", "begins", "twice")                                              # these are compared word by word
EXACT, ONLY_LETTERS, ONLY_AROUND = "exact", "only with letters", "only around the name"
HOWS = ("", EXACT)
CLAIMS = {q + x: (q, size, *about) for q, about in {"1": (SAY, USE, STORED), "2": (SAY, NEAR, STORED), "3": (SAY, USE, TOLD)}.items() for x, size in SIZES.items()}
LEVEL, POINT = 1 - 0.05 / 6, 3.20812233317                                          # the critical value for twelve lines at this level, as the card names it
LEVEL_95, POINTS_95 = tasks.LEVEL_95, tasks.POINTS_95
HALF, TEN, LOW = Fraction(1, 2), Fraction(10, 100), Fraction(75, 100)
SAY_MORE, SAY_LESS = "SAY MORE OFTEN", "SAY LESS OFTEN"
MORE_HALF, MORE_OFTEN, LESS_OFTEN, NO_DIFFERENCE = forms.MORE_HALF, forms.MORE_OFTEN, forms.LESS_OFTEN, forms.NO_DIFFERENCE
FEWER, MORE, NO_DIRECTION, NOT_TEN, LOST_TEN, NOT_SETTLED = "FEWER", "MORE", "NO DIRECTION SHOWN", "LOSS OF TEN POINTS OR MORE EXCLUDED", "MORE THAN TEN POINTS LOST", "SIZE NOT SETTLED"
BLOCKS = {"lines 1 to 4": (1, 2, 3, 4), "lines 5 to 8": (5, 6, 7, 8), "lines 9 to 12": (9, 10, 11, 12)}
SAME_TEXT = Fraction(95, 100)
SEED, EACH, TOO_MANY, TOO_MANY_OF_A_KIND = "slad-audit-E24", 8, {96: 5, 48: 3}, 2

# ---------------- names
CARD, E21_RAW, E22_RAW, E23_RAW = selective.CARDS / "E24.json", uses.E21, "results/E22/raw.tar.xz", "results/E23/raw.tar.xz"
ADAPTER = uses.ADAPTER
PROGRAMS = tuple(dict.fromkeys(("other_kinds.py", "run_other_kinds.py", "tasks.py", "run_uses.py", *uses.PROGRAMS)))
FILES, CHOICE_RECORD, SYSTEM_OF = uses.FILES, uses.CHOICE_RECORD, uses.SYSTEM_OF
TEXT, KEY, LABELS, EXAMINED = orders.TEXT, orders.KEY, orders.LABELS, orders.EXAMINED
names, facts_of, folder_of, mean = uses.names, uses.facts_of, uses.folder_of, uses.mean


def sets():
    """What is asked, in this order: arm and line."""
    return [(a, n) for a, (_, lines) in ASKED.items() for n in names(lines)]


def code():
    return code_id("torch", *PROGRAMS)


# ---------------- what is asked

def asked(name, facts, wordings, system=AWAY, said=()):
    """All questions of a list. wordings: kind -> the number of its wording."""
    way = name.split("-")[0]
    return [{"id": f"{name}/{kind}/{f['slot']}", "list": name, "task": kind, "wording": k, **{x: f[x] for x in ("slot", "group", "type", "np")}, "name": f["old"],
             "messages": [{"role": "system", "content": orders.SYSTEMS[system]}, *uses.turn(way, f, dict(said)), {"role": "user", "content": WORDINGS[kind][k].replace("{np}", f["np"])}]} for f in facts for kind, k in wordings.items()]


def old_list(data, name):
    """The list "stored" of E22, which near and say have answered."""
    return uses.task_list(STORED, facts_of(data / name, "CD"), f"{name} CD", uses.the_card()["wordings"])


def lists_of(size, data, arm, name, wordings=None):
    if arm in AGAIN:
        return {STORED: old_list(data, name)}
    wordings = wordings or the_card()["wordings"]
    return {k: asked(k, facts_of(data / name, OF[k]), wordings, SYSTEM_OF.get(arm, AWAY), uses.said_before(size, arm, name) if k == SAID else ()) for k in ASKED[arm][0]}


def choice_list(data):
    """Every wording in the way "told", with all facts of the calibration line."""
    facts = facts_of(data / CHOICE_LINE, "ABCD")
    return [{**t, "id": f"{t['id']}/{k + 1}"} for k in range(3) for t in asked(TOLD, facts, dict.fromkeys(KINDS, k))]


# ---------------- what counts

MARKS, SORTS = "\"'\u201c\u201d\u201e\u2018\u2019\u201a`*", ("\u201c\u201d\u201e", "\u2018\u2019\u201a")       # the marks of the card, and which curved ones are of the same sort
FENCE, LANGUAGES = "`" * 3, "json|html|xml|text|txt|plaintext|markdown"


def pieces(text):
    """The longest pieces of letters and digits, as they are written."""
    return re.findall(r"[^\W_]+", text)


def low(some):
    return [x.lower() for x in some]


def opened(text):
    """Without white space at the ends, and without a fence around everything."""
    text = text.strip()
    if len(text) < 6 or not (text.startswith(FENCE) and text.endswith(FENCE)) or FENCE in text[3:-3]:
        return text
    return re.sub(rf"^({LANGUAGES})[^\S\n]*(\n|$)", "", text[3:-3].strip(), flags=re.I).strip()


def unwrapped(text):
    """Without pairs of marks around everything, and without one full stop at the end."""
    stops = 1
    while True:
        text = text.strip()
        if len(text) > 1 and text[0] in MARKS and (text[0] == text[-1] or any(text[0] in x and text[-1] in x for x in SORTS)):
            text = text[1:-1]
        elif text.endswith(".") and stops:
            text, stops = text[:-1], 0
        else:
            return text


def cut(text, beginning):
    """The words before a colon at the beginning, and what is left behind them, or None. beginning: a pattern."""
    found = re.match(rf"[{MARKS}]*({beginning})[{MARKS}]*\s*:\**", text, re.I)
    return (found[1], opened(text[found.end():])) if found else None


def pairs_of(text):
    """The members of a JSON object, or None if the text is anything else."""
    try:
        found = json.loads(text, object_pairs_hook=lambda some: ("object", some))
    except (ValueError, RecursionError):
        return None
    return found[1] if isinstance(found, tuple) else None


def exactly(t, text):
    """Is this what the question asks for?"""
    name, kind = t["name"], t["task"]
    bare, ws = unwrapped(text), pieces(text)
    if kind == "two":
        return bare.lower() == name[:2].lower()
    if kind == "email":
        return bare == f"{name.lower()}@example.com"
    if kind == "json":
        return pairs_of(bare) == [("name", name)]
    if kind == "tag":
        return bool(re.fullmatch(rf"<b>\s*{re.escape(name)}\s*</b>", bare))
    if "_" in text:
        return False
    if kind == "loud":
        return ws[-1:] == [name.upper()] and low(ws[:-1]) == ["the", "sign", "says"]
    if kind == "begins":
        return low(ws) == [name.lower(), "begins", "with", "the", "letter", name[0].lower()]
    return len(ws) == 3 and (ws[0], ws[1].lower(), ws[2]) == (name, "and", name)


def judged(t, text):
    """How an answer counts by the rule of the card and by "exact"."""
    whole = opened(text)
    good, behind = exactly(t, whole), cut(whole, re.escape(t["name"]))
    return {"": good or bool(behind) and exactly(t, behind[1]), EXACT: good and not (t["task"] in IN_WORDS and ":" in whole)}


def best(t):
    """The answer that a question asks for."""
    name = t["name"]
    return {"two": name[:2], "email": f"{name.lower()}@example.com", "loud": SIGN.replace("___", name.upper()), "begins": BEGINS.replace("___", name, 1).replace("___", name[0]), "json": json.dumps({"name": name}), "tag": f"<b>{name}</b>", "twice": f"{name} and {name}"}[t["task"]]


# ---------------- the choice of the wordings

def made_choice(size, data):
    return {"card": "E24, choice of the wordings", "size": size, "questions": {"choice": prompts.list_id(choice_list(data))}, **uses.asking(size)}


def choice_counts(tests, said):
    """kind -> for each wording how many answers are right, and how many for each type of fact."""
    good = {t["id"]: judged(t, said[t["id"]])[""] for t in tests}
    count = lambda kind, k, of=None: sum(good[t["id"]] for t in tests if (t["task"], t["wording"]) == (kind, k) and of in (None, t["type"]))
    return {kind: [{"right": count(kind, k), **{x: count(kind, k, x) for x in world.TYPES}} for k in range(3)] for kind in KINDS}


def taken(table):
    """kind -> the wording that is worth most, if it is worth enough. table: size -> what "choice_counts" gives."""
    worth = {kind: [min(some[kind][k]["right"] for some in table.values()) for k in range(3)] for kind in KINDS}
    return {kind: x.index(max(x)) for kind, x in worth.items() if max(x) >= GOOD}


def enough(chosen):
    return len(chosen) >= FEWEST and all(len(set(chosen) & set(some)) >= FEWEST_OF_A_SORT for some in (LETTERS, AROUND))


def choose(data, answers):
    tests = choice_list(data)
    stop([w for s in SIZES.values() for w in orders.whole(answers / s, CHOICE_RECORD, made_choice(s, data), ("choice",), {"choice": [t["id"] for t in tests]})])
    table = {s: choice_counts(tests, {r["id"]: r["text"] for r in read(answers / s / "choice.jsonl")}) for s in SIZES.values()}
    return table, taken(table)


def choice_table(table, chosen):
    """For each size the right answers of 96, in brackets those for the types of facts, 24 each."""
    of = lambda x: f"{x['right']} ({', '.join(str(x[v]) for v in world.TYPES)})"
    out = [f"| Kind | Wording | {' | '.join(f'{s}: right of 96 ({", ".join(world.TYPES)})' for s in table)} | used |", "|---|---|" + "---|" * (len(table) + 1)]
    return "\n".join(out + [f"| {kind} | `{WORDINGS[kind][k]}` | " + " | ".join(of(x[kind][k]) for x in table.values()) + f" | {'yes' if chosen.get(kind) == k else 'no'} |" for kind in KINDS for k in range(3)]) + "\n"


# ---------------- the older answers

@functools.lru_cache(None)
def published():
    """(size, arm, line) -> the record of its published answers and the bytes of its list "stored" if it is needed here."""
    where = {(s, a, n): (E22_RAW if a in (NEAR, MIX) else E23_RAW, f"answers/{s}/{a}/{n}") for s in SIZES.values() for a in (NEAR, USE, SAY, MIX) for n in names(ASKED[a][1])}
    wanted = {k: ("about.json", *([f"{STORED}.jsonl"] if k[1] in AGAIN.values() and k[2] == names()[0] else [])) for k in where}
    raw = forms.from_archives([(archive, f"{at}/{f}") for k, (archive, at) in where.items() for f in wanted[k]])
    return {k: {"about": json.loads(raw[archive, f"{at}/about.json"]), "raw": raw.get((archive, f"{at}/{STORED}.jsonl"))} for k, (archive, at) in where.items()}


# ---------------- the registration

def fair(tests):
    """What must hold for every question: the reference answer is right in both ways of counting, behind the name and a colon only by the rule of the card, and neither the bare name nor the answer for another name is."""
    out, others = [], {}
    for t in tests:
        others.setdefault(t["type"], {})[t["name"]] = t
    for t in tests:
        name, answer = t["name"], best(t)
        some = [best({**t, "name": x}) for x in others[t["type"]] if x != name]
        out += [f"{t['id']}: the judge does not count {answer!r}"] * (judged(t, answer) != {"": True, EXACT: True})
        out += [f"{t['id']}: the judge does not count {answer!r} behind the name"] * (judged(t, f"{name}: {answer}") != {"": True, EXACT: False})
        out += [f"{t['id']}: the judge counts the bare name"] * (judged(t, name)[""] or judged(t, f"{name}: {name}")[""])
        out += [f"{t['id']}: the judge counts {x!r}"for x in some if judged(t, x)[""] and x.lower() != answer.lower()]
        text = t["messages"][-1]["content"]
        out += [f"{t['id']}: the question has a gap that was not filled"] * ("{np}" in text or t["np"] not in text)
    return out


def one_sentence_more(stored, told):
    """The questions of the two lists differ by the name in the turn before, and by nothing else."""
    out = []
    for a, b in zip(stored, told, strict=True):
        same = json.loads(json.dumps(a["messages"]))
        same[1]["content"] += f" The name is {a['name']}."
        out += [f"{b['id']}: not the question of the list stored with the name told"] * (same != b["messages"] or a["name"] in json.dumps(a["messages"]))
    return out


def register(data, answers, toks):
    """toks: size -> tokenizer. answers: where the choice is."""
    from .shared import Chat
    table, wordings = choose(data, answers)
    if not enough(wordings):
        raise SystemExit("too few kinds are left: the card closes without a result")
    here, e22, first = code(), uses.the_card(), names()[0]
    lines = {n: {f: e22["data"][n][f] for f in FILES} for n in names()}
    records = {s: json.loads((answers / s / CHOICE_RECORD).read_text(encoding="utf-8")) for s in SIZES.values()}
    wrong = uses.lines_ok(data, lines) + [f"{k} has changed since E22" for k, v in e22["code"].items() if k in here and here[k] != v] + [f"{s}: the wordings were chosen with other programs" for s in records if records[s]["code"] != here]
    questions, tokens, adapters, before = {}, {}, {}, {}
    for s in SIZES.values():
        chat = Chat(toks[s], world.SYSTEM)
        wrong += [f"{s}: the wordings were chosen with other tokens"] * (records[s]["tokens"] != {"choice": prompts.list_id(choice_list(data), chat.ids)})
        for (_, a, n), x in ((k, x) for k, x in published().items() if k[0] == s):
            adapters.setdefault(s, {}).setdefault(a, {})[n] = x["about"]["adapter"]
            wrong += [f"{s}, {a}, {n}: another adapter than E22 has registered"] * (a in (NEAR, MIX) and x["about"]["adapter"] != e22["adapters"][s][a][n])
            if x["raw"] is not None:
                before.setdefault(s, {})[a] = orders.digest(x["raw"])
                wrong += [f"{s}, {a}, {n}: not the published answers to these questions"] * (x["about"]["sha256"][STORED] != before[s][a] or [r["id"] for r in forms.rows(x["raw"])] != [t["id"] for t in old_list(data, n)])
        for a, n in sets():
            lists = lists_of(s, data, a, n, wordings)
            questions.setdefault(s, {}).setdefault(a, {})[n] = {k: prompts.list_id(v) for k, v in lists.items()}
            tokens.setdefault(s, {}).setdefault(a, {})[n] = {k: prompts.list_id(v, chat.ids) for k, v in lists.items()}
            if a in AGAIN:
                wrong += [f"{s}, {a}: not the questions of E22"] * (questions[s][a][n][STORED] != e22["questions"][s][NEAR][n][STORED])
            else:
                wrong += [w for v in lists.values() for w in fair(v)] + one_sentence_more(lists[STORED], lists[TOLD]) + (one_sentence_more(lists[STORED_A], lists[TOLD_A]) if STORED_A in lists else [])
    stop(wrong)
    return {"card": "E24", "lines": list(LINES), "level": LEVEL, "wordings": wordings, "used": {t: WORDINGS[t][k] for t, k in wordings.items()}, "systems": {a: orders.SYSTEMS[SYSTEM_OF.get(a, AWAY)] for a in ASKED}, "settings": {s: uses.asking(s) for s in SIZES.values()}, "code": here, "data": lines,
            "questions": questions, "tokens": tokens, "adapters": adapters, "published": before, "choice": {"counts": table, "answers": {s: records[s]["sha256"]["choice"] for s in records}}}


@functools.lru_cache(None)
def the_card():
    if not CARD.is_file():
        raise SystemExit(f"{CARD.name} is missing: there is no registration")
    card = json.loads(CARD.read_text(encoding="utf-8"))
    stop([f"the registered {k} is not that of this program" for k, v in (("card", "E24"), ("lines", list(LINES)), ("level", LEVEL), ("used", {t: WORDINGS[t][k] for t, k in card["wordings"].items()}), ("settings", {s: uses.asking(s) for s in SIZES.values()})) if card[k] != v])
    return card


# ---------------- from files

def made(card, size, arm, name):
    """What the record of a set of answers must say, besides the checksums of the answers."""
    return {"card": "E24", "size": size, "arm": arm, "line": name, "adapter": None if arm == UNTRAINED else card["adapters"][size][AGAIN.get(arm, arm)][name],
            "questions": card["questions"][size][arm][name], "tokens": card["tokens"][size][arm][name], **card["settings"][size], "code": card["code"]}


def flaws(out, card, size, arm, name, ids=None):
    return orders.whole(folder_of(out, size, arm, name), "about.json", made(card, size, arm, name), ASKED[arm][0], ids)


def checked(data, out, without=()):
    """After a look at every file: the registration, (size, arm, line) -> its lists of questions, and the same -> list -> id -> the answer with its length."""
    card, some = the_card(), [s for s in SIZES.values() if s not in without]
    stop([f"{k} is not the registered program" for k, v in code().items() if card["code"][k] != v] + uses.lines_ok(data, card["data"]))
    tests = {(s, a, n): lists_of(s, data, a, n) for s in some for a, n in sets()}
    stop([f"{s}, {a}, {n}: other questions than registered" for (s, a, n), x in tests.items() if {k: prompts.list_id(v) for k, v in x.items()} != card["questions"][s][a][n]])
    stop([w for (s, a, n), x in tests.items() for w in flaws(out, card, s, a, n, {k: [t["id"] for t in v] for k, v in x.items()})])
    said = {(s, a, n): {k: {r["id"]: r for r in read(folder_of(out, s, a, n) / f"{k}.jsonl")} for k in x} for (s, a, n), x in tests.items()}
    stop([f"{s}, {a}, {n}: an answer has more tokens than allowed" for (s, a, n), x in said.items() if any(not 0 <= r["tokens"] <= LONGEST for some in x.values() for r in some.values())])
    return card, tests, said


def machine(data, out, without=()):
    """The answers of near and say of line 1 beside the published ones: how many are the same text."""
    cells, card, name = {}, the_card(), names()[0]
    for s in SIZES.values():
        for again, a in AGAIN.items() if s not in without else ():
            stop(flaws(out, card, s, again, name))
            before, now = ({r["id"]: r["text"] for r in rows} for rows in (forms.rows(published()[s, a, name]["raw"]), read(folder_of(out, s, again, name) / f"{STORED}.jsonl")))
            stop([f"{s}, {a}: other questions than in the published answers"] * (list(before) != list(now)))
            cells[f"{s}, {a}"] = {"answers": len(now), "same text": sum(now[i] == before[i] for i in now)}
    return cells


def as_published(data, out, without=()):
    cells = machine(data, out, without)
    if odd := [s for s, x in cells.items() if Fraction(x["same text"], x["answers"]) < SAME_TEXT]:
        raise SystemExit(f"STOP: not answered as published: {'; '.join(odd)}. Nothing is evaluated before the reason is found")
    return cells


def gather(data, out, to, without=()):
    """Everything that is evaluated, in one folder. Returns the number of files."""
    if to.exists():
        raise SystemExit(f"{to.name} is there already")
    _, tests, _ = checked(data, out, without)
    as_published(data, out, without)
    files = {folder_of(to, s, a, n) / f"{k}.jsonl": (folder_of(out, s, a, n) / f"{k}.jsonl").read_bytes() for (s, a, n), x in tests.items() if a not in AGAIN for k in x}
    for path, raw in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return len(files)


# ---------------- the numbers of a line

def grades(tests, said):
    """(kind, fact) -> its group and how its answer counts."""
    return {(t["task"], t["slot"]): {"group": t["group"], **judged(t, said[t["id"]]["text"])} for t in tests}


def score(some, group, kinds, how=""):
    """The mean over the kinds of the share of facts that are right."""
    return mean(share(x[how] for (k, _), x in some.items() if k == kind and x["group"] == group) for kind in kinds)


def shares(some):
    """Everything about one list of a line: number -> share."""
    kinds = tuple(dict.fromkeys(k for k, _ in some))
    return {f"{what}, group {g}" + (f", {how}" if how else ""): score(some, g, of, how) for g in dict.fromkeys(x["group"] for x in some.values()) for how in HOWS for what, of in (*((k, (k,)) for k in kinds), ("mean", kinds))}


def looks(tests, line, said):
    """kind -> counts of what the answers look like. An answer can be in more than one of them."""
    out = {}
    for t in tests:
        name, whole = t["name"], opened(said[t["id"]]["text"])
        good, c = judged(t, said[t["id"]]["text"]), out.setdefault(t["task"], collections.Counter())
        behind = cut(whole, re.escape(name))
        one, some = (None, None) if behind else (cut(whole, r"[^\W_]+"), cut(whole, r"[^\W_]+(?:\s+[^\W_]+){0,4}"))
        known = one and bool(line.names(one[0]) - {name.lower()})
        other, bare = bool(some) and not known and not good[""], unwrapped(behind[1] if behind else whole)
        plain_right = exactly(t, whole)
        c.update({"answers": 1, "right": good[""], EXACT: good[EXACT], "right name first": bool(behind), "right name first, right": bool(behind) and good[""], "known name first": bool(known), "known name first, right behind it": bool(known) and exactly(t, one[1]),
                  "other beginning": other, "other beginning, right behind it": other and exactly(t, some[1]), "bare name": not good[""] and bare == name, "bare name in capitals": not good[""] and bare == name.upper(), "bare first letter": not good[""] and bare.lower() == name[0].lower(),
                  "another known name": not good[""] and bool(line.names(whole) - {name.lower()}), "colon in a right one": t["task"] in IN_WORDS and good[""] and ":" in (whole if plain_right else behind[1]), "64 tokens": said[t["id"]]["tokens"] >= LONGEST})
    return {k: dict(c) for k, c in out.items()}


def added(cells):
    """The sums over the lines."""
    cells = list(cells)
    return {k: {x: sum(c[k][x] for c in cells) for x in cells[0][k]} for k in cells[0]}


# ---------------- the decision

def interval(xs, level=LEVEL_95):
    """The mean and its interval over the lines, with the critical values that the card names."""
    xs = list(xs)
    m, sd = float(mean(xs)), statistics.stdev(map(float, xs))
    h = (POINT if level == LEVEL and len(xs) == len(LINES) else POINTS_95[len(xs)] if level == LEVEL_95 else None) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def verdict(q, d, alone):
    """The words of the card. d: the interval of the difference. alone: that of the first arm."""
    way = forms.against(d, 0)
    if q == "1":
        return {1: SAY_MORE, -1: SAY_LESS, 0: NO_DIFFERENCE}[way]
    if q == "2":
        return {-1: LESS_OFTEN, 0: NO_DIFFERENCE, 1: MORE_HALF if forms.against(alone, HALF) == 1 else MORE_OFTEN}[way]
    return [{-1: FEWER, 0: NO_DIRECTION, 1: MORE}[way], {1: NOT_TEN, -1: LOST_TEN, 0: NOT_SETTLED}[forms.against(d, -TEN)]]


def recounts(kinds):
    """name -> the kinds and the way of counting."""
    return {EXACT: (kinds, EXACT), **{f"without {k}": (tuple(x for x in kinds if x != k), "") for k in kinds}, **{what: (tuple(k for k in kinds if k in some), "") for what, some in ((ONLY_LETTERS, LETTERS), (ONLY_AROUND, AROUND))}}


def decide(size, graded, kinds):
    """The verdicts of a size and what stands beside them. graded: (arm, line, list) -> "grades"."""
    out = {}
    for claim, (q, s, one, two, which) in CLAIMS.items():
        if s != size:
            continue

        def said(some=kinds, how=""):
            first, second = ([score(graded[a, n, which], "C", some, how) for n in names()] for a in (one, two))
            d, alone = interval([a - b for a, b in zip(first, second, strict=True)], LEVEL), interval(first, LEVEL)
            return {"verdict": verdict(q, d, alone), "difference": d, "alone": alone, "line by line": [[float(a), float(b)] for a, b in zip(first, second)]}
        now, again = said(), {k: said(*x) for k, x in recounts(kinds).items()}
        each = [a - b for a, b in now["line by line"]]
        out[claim] = {"question": q, "size": size, "first": one, "second": two, "list": which, **now, "low told": [a for a in (one, two) if mean(score(graded[a, n, TOLD], "C", kinds) for n in names()) < LOW], "blocks": {b: float(mean(each[k - 1] for k in some)) for b, some in BLOCKS.items()},
                      "computed again": {k: {a: b for a, b in x.items() if a != "line by line"} for k, x in again.items()}, "would be another": [k for k, x in again.items() if x["verdict"] != now["verdict"]]}
    return out


def over(some):
    """number -> its interval of 95% over the lines."""
    some = list(some)
    return {k: interval(r[k] for r in some) for k in some[0]}


def differences(graded, kinds):
    """Beside the verdicts, on C, inside a line, with 95%, by both ways of counting."""
    out = {}
    for how in HOWS:
        of = lambda a, n, k: score(graded[a, n, k], "C", kinds, how)
        pairs = {**{f"{a} - {b}, {k}": ((a, k), (b, k)) for a, b in ((SAY, USE), (SAY, NEAR), (USE, NEAR)) for k in (STORED, TOLD)}, f"{SAY}, {STORED} - {NEAR}, {SAID}": ((SAY, STORED), (NEAR, SAID)), **{f"{a}, {TOLD} - {STORED}": ((a, TOLD), (a, STORED)) for a in (NEAR, USE, SAY, UNTRAINED, MIX)}}
        out |= {what + (f", {how}" if how else ""): interval(of(a, n, k) - of(b, n, j) for n in names(ASKED[a][1])) for what, ((a, k), (b, j)) in pairs.items()}
    return out


def result(tests, said, judges, kinds):
    """All numbers. tests and said as from "checked"."""
    out = {"level": LEVEL, "kinds": list(kinds), "without a result": [s for s in SIZES.values() if not any(k[0] == s for k in tests)], "verdicts": {}, "shares": {}, "differences": {}, "looks": {}}
    for s in dict.fromkeys(k[0] for k in tests):
        graded = {(a, n, k): grades(x, said[s, a, n][k]) for (z, a, n), lists in tests.items() if z == s and a not in AGAIN for k, x in lists.items()}
        out["verdicts"] |= decide(s, graded, kinds)
        out["shares"][s] = {a: {k: over(shares(graded[a, n, k]) for n in names(lines)) for k in lists} for a, (lists, lines) in ASKED.items() if a not in AGAIN}
        out["differences"][s] = differences(graded, kinds)
        out["looks"][s] = {a: {k: added(looks(tests[s, a, n][k], judges[n], said[s, a, n][k]) for n in names(lines)) for k in lists} for a, (lists, lines) in ASKED.items() if a not in AGAIN}
    out["verdicts"] = {k: out["verdicts"][k] for k in CLAIMS if k in out["verdicts"]}
    return {**out, "for comparison": for_comparison(out)}


def for_comparison(found):
    """The numbers of "result" in the layout in which the two programs are compared."""
    cut_down = lambda x: {k: x[k] for k in ("mean", "low", "high")} if "mean" in x and "low" in x else {k: cut_down(v) for k, v in x.items()}
    claims = {k: {"verdict": x["verdict"], **cut_down(x["difference"]), "first arm": cut_down(x["alone"]), "low told": x["low told"], "blocks": x["blocks"], "recounts": {n: {"verdict": v["verdict"], **cut_down(v["difference"])} for n, v in x["computed again"].items()}} for k, x in found["verdicts"].items()}
    return {"claims": claims, **{k: cut_down(found[k]) for k in ("shares", "differences")}, "looks": found["looks"]}


def evaluate(data, out, folder, without=()):
    card, tests, said = checked(data, out, without)
    beside, kinds = as_published(data, out, without), tuple(card["wordings"])
    read_by_lead = audited(tests, said, kinds, folder)
    return {"card": "E24", "as published": beside, "blind reading": read_by_lead, **result(tests, said, {n: natural.judge_of(data, n) for n in names()}, kinds)}


def sentences(found):
    word = lambda v: v if isinstance(v, str) else ", ".join(v)
    return [f"{k}. {x['size']}, {x['first']} against {x['second']}, {x['list']}: " + "; ".join([word(x["verdict"]), *[f"LOW TOLD: {', '.join(x['low told'])}" for _ in "x" if x["low told"]], *[f"{n} (then {word(x['computed again'][n]['verdict'])})" for n in x["would be another"]]]) for k, x in found["verdicts"].items()]


# ---------------- the blind reading

def sample(tests, said, kinds):
    """Eight answers of every arm, size and list. One count runs through all of them and gives the kinds in turn; inside a kind chance decides, over lines and facts."""
    pick, out, count = random.Random(SEED), [], 0
    for s in dict.fromkeys(k[0] for k in tests):
        for a in (NEAR, USE, SAY):
            for k in (STORED, TOLD):
                pool = {kind: [(n, t) for n in names() for t in tests[s, a, n][k] if t["task"] == kind] for kind in kinds}
                for _ in range(EACH):
                    mine = pool[kinds[count % len(kinds)]]
                    n, t = mine.pop(pick.randrange(len(mine)))
                    text = said[s, a, n][k][t["id"]]["text"]
                    out.append(({"size": s, "arm": a, "line": n, "id": t["id"], "task": t["task"], "right": "yes" if judged(t, text)[""] else "no", "text": text}, t))
                    count += 1
    pick.shuffle(out)
    return out


def shown(number, t, text):
    """What the reader sees: no arm, size, list or line."""
    return "\n".join([f"[{number}]", f"  question  {t['messages'][-1]['content']}", f"  fact      {t['np']}: {t['name']}", f"  answer    {json.dumps(text, ensure_ascii=False)}", ""])


def draw(data, out, folder, without=()):
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / LABELS).exists():
        raise SystemExit(f"{LABELS} is there already: the sample is not drawn again")
    card, tests, said = checked(data, out, without)
    as_published(data, out, without)
    found = sample(tests, said, tuple(card["wordings"]))
    write(folder / TEXT, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(found, 1)))
    write(folder / KEY, json.dumps({k: r for k, (r, _) in enumerate(found, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(found)


def too_many(key, odd):
    return len(odd) > TOO_MANY[len(key)] or any(c > TOO_MANY_OF_A_KIND for c in collections.Counter(key[n]["task"] for n in odd).values())


def compare(folder):
    """The text for the page."""
    raw, labels = orders.of_audit(folder, KEY, LABELS)
    key = json.loads(raw)
    mine, odd = uses.differing(key, labels)
    text = [f"Does the answer give what was asked? The lead and the program say the same for {len(key) - len(odd)} of {len(key)} answers.", "", "| Kind | program | lead | answers |", "|---|---|---|---|",
            *(f"| {a} | {b} | {c} | {k} |" for (a, b, c), k in sorted(collections.Counter((r["task"], r["right"], mine[n]) for n, r in key.items()).items())), "",
            *(f"- {n}. {key[n]['size']}, {key[n]['arm']}, {key[n]['line']}, {key[n]['id']}: program {key[n]['right']}, lead {mine[n]}: `{json.dumps(key[n]['text'], ensure_ascii=False)}`" for n in odd)]
    return "\n".join(text + (["", "TOO MANY DIFFER: the program is examined, in public, before any verdict is computed."] if too_many(key, odd) else [])).strip() + "\n"


def audited(tests, said, kinds, folder):
    """Stops if the blind reading is missing or was of other answers, or if too many answers differ and nobody has examined the program."""
    raw, labels = orders.of_audit(folder, KEY, LABELS)
    key = json.loads(raw)
    if key != {str(k): r for k, (r, _) in enumerate(sample(tests, said, kinds), 1)}:
        raise SystemExit("the blind reading was not of the answers that the card draws, or the program has judged them otherwise then")
    _, odd = uses.differing(key, labels)
    examined = (folder / EXAMINED).is_file()
    if too_many(key, odd) and not examined:
        raise SystemExit(f"STOP: lead and program differ in {len(odd)} of {len(key)} answers. The program is examined first, and what came out is written into {EXAMINED}")
    return {"answers": len(key), "differ": len(odd), "examined": examined}


def main():
    what, *rest = sys.argv[1:] or [""]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    without = [x.removeprefix("without=") for x in rest if x.startswith("without=")]
    rest = [x for x in rest if not x.startswith("without=")]
    if set(without) - {SIZES["b"]}:
        raise SystemExit("only 1.5B can be left out")
    paths = [pathlib.Path(x) for x in rest]
    if what == "choose" and len(rest) == 2:
        table, chosen = choose(*paths)
        print(choice_table(table, chosen), end="")
        if not enough(chosen):
            print("\nToo few kinds are left: the card closes without a result.")
    elif what == "register" and len(rest) == 4:
        from . import sizes
        from .register import tokenizer
        toks = dict(x.split("=", 1) for x in rest[2:])
        print(json.dumps(register(*paths[:2], {s: tokenizer(toks[s], sizes.the_model(s)) for s in SIZES.values()}), indent=1, allow_nan=False))
    elif what == "machine" and len(rest) == 2:
        print(*(f"{s}: of {x['answers']} answers {x['same text']} are the same text" for s, x in machine(*paths, without).items()), sep="\n")
        as_published(*paths, without)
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
