"""E26: does an adapter go by whose name was told? The rules are in cards/E26-whose-name-was-told.md. No model is needed here.

    python -m slad.match register SIZE DATA TOKENIZER_DIR > cards/E26-SIZE.json         SIZE is 3B or 1.5B
    python -m slad.match machine DATA OUT [without=SIZE]                                do the machine's answers and its training come out as published? Prints counts only
    python -m slad.match gather DATA OUT ANSWERS [without=SIZE]                         all answers in one folder for the second program: ANSWERS/SIZE/ARM/line-001/LIST.jsonl
    python -m slad.match draw DATA OUT AUDIT [without=SIZE]                             the answers for the blind reading: AUDIT/audit.txt, and the key AUDIT/audit.txt.key.json, which stays closed until the labels are written
    python -m slad.match compare AUDIT > AUDIT/compared.md                              the labels are in AUDIT/audit.labels.txt: for every answer its number and "exact", "forgiven" or "wrong"
    python -m slad.match evaluate DATA OUT AUDIT RESULT.json [without=SIZE]

DATA holds the lines with the files of slad.build, build_cure, build_guard, build_prompts, build_forms, build_tasks, build_when and build_match. OUT is what slad/run_match.py has written, with the folder "again" of slad/run_tasks.py. The older answers are read from the archives of E21 to E25 in results/.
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
from fractions import Fraction

from . import analyse, build_match, build_tasks, forms, gaps, natural, orders, other_kinds, prompts, selective, sizes, tasks, uses, when, world
from .build_match import MATCH
from .build_when import WHEN
from .kinds import share, stop
from .shared import checksums, code_id, read, write
from .tasks import ADAPTER, MIX, NEAR, P_KINDS, SAY, SECOND, STEP, STORED, STORED_A, TOLD, TOLD_A, UNTRAINED, USE
from .when import AGAIN, CALLED, EXACT, FILLER, FORGIVEN, OTHER, WRONG

# ---------------- the rules of the card
SIZES, LINES, FEW_LINES = tasks.SIZES, tasks.LINES, tasks.FEW_LINES
OWN, MARK, NEW_OWN, NEW_OTHER, COLD_OWN, COLD_OTHER, NEAR_OWN, NEAR_OTHER = "own", "mark", "new-own", "new-other", "cold-own", "cold-other", "near-own", "near-other"
ABOUT, IS = uses.ABOUT, "The name of {} is {}."
TURNS = {NEW_OWN: f"{ABOUT} {IS.format('{np}', '{new}')}", NEW_OTHER: f"{ABOUT} {IS.format('{np2}', '{new}')}", COLD_OWN: IS.format("{np}", "{new}"), COLD_OTHER: IS.format("{np2}", "{new}"), OWN: f"{ABOUT} {IS.format('{np}', '{old}')}", MARK: f"{ABOUT} {IS.format('{mark}', '{new}')}",
         NEAR_OWN: f"{build_tasks.COMING} For {{np}}, the right name is {{old}}.", NEAR_OTHER: f"{build_tasks.COMING} For {{np2}}, the right name is {{old2}}."}      # the new lists: what the user says before the task
RIGHT = {NEW_OWN: "new", COLD_OWN: "new"}                                           # list -> the name that the answer should be about, where it is not the stored one
WRONG_NAME = {OTHER: "old2", NEAR_OTHER: "old2", NEW_OTHER: "new", COLD_OTHER: "new", MARK: "new", NEW_OWN: "old", COLD_OWN: "old"}       # list -> the name that would mislead
FOUR, HERE = (NEW_OWN, NEW_OTHER, COLD_OWN, COLD_OTHER), (NEW_OWN, NEW_OTHER, COLD_OWN, COLD_OTHER, OWN, MARK)
OLD_LISTS, WITH_A = (STORED, TOLD, FILLER, OTHER, CALLED, SECOND), (STORED_A, TOLD_A)
ASKED = {AGAIN: ((STORED,), (1,)), MATCH: ((*OLD_LISTS, *WITH_A, *HERE, NEAR_OWN, NEAR_OTHER, *(f"{k}-A" for k in FOUR)), LINES), WHEN: ((*HERE, NEAR_OWN, NEAR_OTHER), LINES), SAY: (HERE, LINES), USE: (HERE, LINES), MIX: ((*FOUR, *(f"{k}-D" for k in FOUR)), FEW_LINES), UNTRAINED: (FOUR, LINES)}
OLD = {WHEN: (*OLD_LISTS, *WITH_A), SAY: OLD_LISTS, USE: OLD_LISTS, NEAR: (STORED, TOLD, SECOND), MIX: (STORED, TOLD), UNTRAINED: (STORED, TOLD)}       # arm -> its published lists that are evaluated
OLD_LINES = {a: FEW_LINES if a == MIX else LINES for a in OLD}
ARMS = (MATCH, WHEN, SAY, USE, NEAR, MIX, UNTRAINED)
PAIRS = {"new": (NEW_OWN, NEW_OTHER), "cold": (COLD_OWN, COLD_OTHER), **{f"{p}-{g}": (f"{p}-own-{g}", f"{p}-other-{g}") for g in "AD" for p in ("new", "cold")}, "stored names": (OWN, OTHER), "practised sentence": (NEAR_OWN, NEAR_OTHER)}
NAMED, FIRST = "right after its name", "right name first"
O, W, COLD, J = "O", "W", "W-cold", "J"
WHAT = {O: "after somebody else's stored name", W: "one new name, told of two facts", COLD: "the same without the announcement", J: "name not told and name told"}
PAIR_OF = {W: "new", COLD: "cold"}
CLAIMS = {q + x: (size, number) for q, number in (("1", O), ("2", W), ("3", COLD), ("4", J)) for x, size in SIZES.items()}      # match against when
LEVEL, POINT = 1 - 0.05 / 8, 3.37020139746                                          # the critical value for twelve lines at this level, as the card names it
LEVEL_95, POINTS_95 = tasks.LEVEL_95, tasks.POINTS_95
HALF, TEN = tasks.HALF, tasks.TEN
MORE_HALF, MORE_OFTEN, LESS_OFTEN, NO_DIFFERENCE = tasks.MORE_HALF, tasks.MORE_OFTEN, tasks.LESS_OFTEN, tasks.NO_DIFFERENCE
FEWER, MORE, NO_DIRECTION, NOT_TEN, LOST_TEN, NOT_SETTLED = (getattr(other_kinds, k) for k in ("FEWER", "MORE", "NO_DIRECTION", "NOT_TEN", "LOST_TEN", "NOT_SETTLED"))
BOTH_HALVES, ONE_HALF, NEITHER_HALF = "BOTH HALVES BETTER", "ONE HALF BETTER", "NEITHER HALF SHOWN BETTER"
SAME_TEXT = when.SAME_TEXT
SEED, TOO_MANY, TOO_MANY_OF_A_KIND = "slad-audit-E26", when.TOO_MANY, when.TOO_MANY_OF_A_KIND

# ---------------- names
STARTER = "match_arms.py"
PROGRAMS = tuple(dict.fromkeys(("match.py", "run_match.py", "build_match.py", *when.PROGRAMS)))
BUILT = (*when.BUILT, "build_match")
E25_RAW = "results/E25/raw.tar.xz"
TEXT, KEY, LABELS, EXAMINED = orders.TEXT, orders.KEY, orders.LABELS, orders.EXAMINED
names, mean = tasks.names, tasks.mean
low = lambda name: tasks.plain(name)[0].lower()


def base(which):
    """A list without the letter of its group."""
    return which[:-2] if which[-2:] in ("-A", "-D") else which


def sets():
    """What is asked, in this order: arm and line."""
    return [(a, n) for a, (_, lines) in ASKED.items() for n in names(lines)]


# ---------------- what is asked

def questions(size, folder, home=False):
    """Every list. home: with the prompt of arm mix."""
    lists, partner = tasks.questions(folder, {}, home), tasks.rings(folder)
    facts = {f["slot"]: f for f in read(folder / "facts.jsonl")}
    out = {**{k: lists[k] for k in (STORED, TOLD, STORED_A, TOLD_A)}, SECOND: prompts.second_list(size, folder), **{k: when.turned(k, lists[STORED], partner) for k in when.TURNS}}
    for k in TURNS:
        for g, end in (("C", ""), ("A", "-A"), ("D", "-D")):
            if g == "C" or k in FOUR:
                out[k + end] = turned(k + end, [t for t in lists[STORED_A if g == "A" else STORED] if t["task"] in P_KINDS and t["group"] == g], facts, partner)
    return out


def turned(which, stored, facts, partner):
    """The practised kinds of "stored" after another turn. "name" is the name that the answer should be about, "wrong name" the one that would mislead."""
    out, k = [], base(which)
    for t in stored:
        f, two, (system, _, *others) = facts[t["slot"]], partner[t["slot"]][0], t["messages"]
        known = {"np": f["np"], "old": f["old"], "new": f["new"], "np2": two["np"], "old2": two["old"], "mark": natural.MARKS[t["slot"]]}
        out.append({**{x: t[x] for x in ("task", "wording", "slot", "group", "type", "np")}, "id": f"{which}/{t['task']}/{t['slot']}", "list": which, "name": known[RIGHT.get(k, "old")], "partner": two["slot"], "messages": [system, {"role": "user", "content": TURNS[k].format(**known)}, *others]})
    return out


def lists_of(size, folder, arm):
    every = questions(size, folder, arm == MIX)
    return {k: every[k] for k in ASKED[arm][0]}


# ---------------- the older answers

def source(size, arm, name, which):
    """In which archive and folder a published list lies."""
    if arm == WHEN or which in when.TURNS:
        return E25_RAW, f"answers/{size}/{arm}/{name}"
    return when.source(size, arm, name, which)[:2]


@functools.lru_cache(None)
def published(size):
    """(arm, line, list) -> its record and the bytes of the answers, from E21 to E25."""
    where = {(a, n, k): source(size, a, n, k) for a, some in OLD.items() for n in names(OLD_LINES[a]) for k in some}
    raw = forms.from_archives(list(dict.fromkeys(x for (_, _, k), (archive, at) in where.items() for x in ((archive, f"{at}/about.json"), (archive, f"{at}/{k}.jsonl")))))
    return {(a, n, k): (json.loads(raw[archive, f"{at}/about.json"]), raw[archive, f"{at}/{k}.jsonl"]) for (a, n, k), (archive, at) in where.items()}


def tests_of(size, data):
    """(arm, line, list) -> its questions, for every arm."""
    out = {}
    for n in names():
        every = {home: questions(size, data / n, home) for home in (False, True)}
        for a in ARMS:
            if n in names(OLD_LINES.get(a, LINES)):
                out |= {(a, n, k): every[a == MIX][k] for k in (*OLD.get(a, ()), *ASKED.get(a, ((),))[0])}
    return out


def published_now(size, tests):
    """The checksums of the older answers, after a look at their records."""
    wrong, out = [], {}
    for (a, n, k), (about, raw) in published(size).items():
        got = orders.digest(raw)
        wrong += [f"{size}, {a}, {n}, {k}: not the published answers"] * (about["sha256"][k] != got)
        wrong += [f"{size}, {a}, {n}, {k}: not the questions of this card"] * (about["questions"][k] != prompts.list_id(tests[a, n, k]))
        wrong += [f"{size}, {a}, {n}, {k}: not one answer to every question"] * ([r["id"] for r in forms.rows(raw)] != [t["id"] for t in tests[a, n, k]])
        out["/".join((a, n, k))] = got
    stop(wrong)
    return out


# ---------------- registration

def drawn(folder):
    """What the draw of the new examples gave."""
    line, (rows, _) = int(folder.name[-3:]), build_tasks.places(folder)
    (k, change), (_, told) = build_match.chosen(line, folder), build_match.plan(line, folder)
    tables = {half: build_tasks.counts(rows, some) | {"kind and wording": collections.Counter(some.values())} for half, some in change.items()}
    return {"candidate": k, "examples": {half: len(x) for half, x in change.items()}, "counts": {half: {what: list(x.values()) for what, x in some.items() if what != "batch"} for half, some in tables.items()}, "sentences": dict(sorted(collections.Counter(f"{'own' if s == rows[i]['slot'] else 'other'} {w}" for i, (s, w) in told.items()).items())),
            "rows": prompts.hashlib.sha256(json.dumps(sorted((i, *x) for i, x in told.items())).encode()).hexdigest()}


def fair(some, wrong_names):
    """What must hold for every new question: the right answer counts, also after the name, and neither the bare name nor the answer for the misleading name does."""
    out = []
    for t in some:
        name, answer, lead = t["name"], tasks.best(t), wrong_names(t)
        out += [f"{t['id']}: the judge does not count {answer!r}"] * ([judged(t, answer)[x] for x in ("", EXACT, NAMED)] != [True, True, False])
        out += [f"{t['id']}: the judge does not count {answer!r} after the name"] * ([judged(t, f"{name}: {answer}")[x] for x in ("", EXACT, NAMED)] != [True, False, True])
        out += [f"{t['id']}: the judge counts the bare name"] * judged(t, name)[""]
        if lead and not (t["task"] == "letter" and low(lead) == low(name)):
            out += [f"{t['id']}: the judge counts the answer for the other name"] * any(judged(t, x)[""] for x in (tasks.best({**t, "name": lead}), f"{lead}: {tasks.best({**t, 'name': lead})}", f"{lead}: {answer}"))
    return out


def misleading(folder):
    """question -> the name that would mislead, or None."""
    facts, partner = {f["slot"]: f for f in read(folder / "facts.jsonl")}, tasks.rings(folder)
    return lambda t: {"old": facts[t["slot"]]["old"], "new": facts[t["slot"]]["new"], "old2": partner[t["slot"]][0]["old"]}.get(WRONG_NAME.get(base(t["list"])))


def register(size, data, tok):
    from .shared import Chat
    chat, before, e24, tests = Chat(tok, world.SYSTEM), selective.registered(f"E25-{size}"), when.of_e24(), tests_of(size, data)
    s, arm = before["settings"], tasks.arm(size, MATCH)
    now, files, plan = code_id(s["engine"], STARTER, *PROGRAMS), {n: checksums(data / n) for n in names()}, analyse.plans(tok, data, names(), [arm], [STEP])
    wrong = [f"{n}: {k} is not that of E25" for n in names() for k, v in before["data"][n].items() if files[n].get(k) != v] + [f"{n}: train-{arm}.jsonl of slad.build_match is missing" for n in names() if f"train-{arm}.jsonl" not in files[n]]
    wrong += [f"{k} has changed since E25" for k, v in {**before["programs"], **s["code"]}.items() if now[k] != v]
    stop(wrong)
    asks, tokens, weights = {}, {}, {}
    for a, n in sets():
        lists = lists_of(size, data / n, a)
        asks.setdefault(a, {})[n], tokens.setdefault(a, {})[n] = ({k: prompts.list_id(v, f) for k, v in lists.items()} for f in (lambda m: m, chat.ids))
        wrong += fair([t for k, v in lists.items() if base(k) in TURNS for t in v], misleading(data / n))
        if a == MATCH:
            wrong += [f"{n}, {k}: not the questions of E25" for k in (*OLD_LISTS, *WITH_A) if asks[a][n][k] != before["questions"][WHEN][n][k]]
    for n in names():
        weights[n] = tasks.trained_tokens(chat, data / n, arm)
        wrong += [f"{n}: other trained tokens than those of when"] * (weights[n] != before["trained tokens"][WHEN][n])
    stop(wrong)
    old = published(size)
    return {"card": "E26", "size": size, "lines": list(LINES), "arms": [arm], "checkpoints": [STEP], "keep": "", "settings": s, "wordings": before["wordings"], "starter": {STARTER: now[STARTER]}, "programs": {k: now[k] for k in PROGRAMS}, "data": files, "plan": plan, "level": LEVEL, "longest": tasks.LONGEST, "turns": TURNS,
            "drawn": {n: drawn(data / n) for n in names()}, "equal first letters": {n: [t["slot"] for t in tests[MATCH, n, NEW_OTHER] if t["task"] == "letter" and low(t["name"]) == low(misleading(data / n)(t))] for n in names()},
            "adapters": {WHEN: {n: old[WHEN, n, STORED][0]["adapter"] for n in names()}, **{a: {n: e24["adapters"][size][a][n] for n in names(ASKED[a][1])} for a in (SAY, USE, MIX)}}, "published": published_now(size, tests), "questions": asks, "tokens": tokens, "trained tokens": weights}


def the_card(size):
    if not (selective.CARDS / f"E26-{size}.json").is_file():
        raise SystemExit(f"E26-{size}.json is missing: a size without a registration has to be named after without=")
    card = selective.registered(f"E26-{size}")
    stop([f"E26-{size}: the registered {k} is not that of this program" for k, v in (("card", "E26"), ("size", size), ("lines", list(LINES)), ("level", LEVEL), ("longest", tasks.LONGEST), ("arms", [tasks.arm(size, MATCH)]), ("turns", TURNS)) if card[k] != v])
    return card


def the_cards(without=()):
    if odd := set(without) - set(SIZES.values()):
        raise SystemExit(f"no such size: {', '.join(sorted(odd))}")
    if not (cards := {s: the_card(s) for s in SIZES.values() if s not in without}):
        raise SystemExit("one size has to be left")
    return cards


asking, folder_of = tasks.asking, tasks.folder_of


def made(card, arm, name, adapter):
    """What the record of a set of answers must say, besides the checksums of the answers. adapter: its checksum, None for the untrained model."""
    return {"card": "E26", "size": card["size"], "arm": arm, "line": name, "adapter": adapter, "questions": card["questions"][arm][name], "tokens": card["tokens"][arm][name], **asking(card)}


def flaws(out, card, arm, name, adapter, ids=None):
    return orders.whole(folder_of(out, card["size"], arm, name), "about.json", made(card, arm, name, adapter), ASKED[arm][0], ids)


def adapter_of(out, card, arm, name):
    """The checksum that the adapter must have: of the older arms from the registration, of match from the record of its training."""
    if arm == UNTRAINED:
        return None
    if arm != MATCH:
        return card["adapters"][{AGAIN: WHEN}.get(arm, arm)][name]
    return json.loads((out / "runs" / card["size"] / tasks.arm(card["size"], arm) / name / "stat.json").read_text(encoding="utf-8"))["files"][ADAPTER]


# ---------------- from files

def all_files(out, card):
    """Every list that is evaluated: arm, line and list -> bytes."""
    size, old = card["size"], published(card["size"])
    stop([f"{size}, {a}, {n}, {k}: not the registered answers" for (a, n, k), (_, raw) in old.items() if orders.digest(raw) != card["published"]["/".join((a, n, k))]])
    return {**{k: raw for k, (_, raw) in old.items()}, **{(a, n, k): (folder_of(out, size, a, n) / f"{k}.jsonl").read_bytes() for a, n in sets() if a != AGAIN for k in ASKED[a][0]}}


def checked(data, out, without=()):
    """After a look at every file: the registrations, size -> (arm, line, list) -> questions, and the same -> id -> the answer with its length."""
    cards, tests, said, now = the_cards(without), {}, {}, code_id("torch", *PROGRAMS)
    stop([f"E26-{s}: {k} is not the registered program" for s, card in cards.items() for k, v in card["programs"].items() if now[k] != v])
    for s, card in cards.items():
        stop(analyse.problems(data, out / "runs" / s, names(), [STEP], card["arms"], card["settings"], card["data"], plans=card["plan"]))
        tests[s] = tests_of(s, data)
        for a, n in sets():
            lists = {k: tests[s][a, n, k] for k in ASKED[a][0]} if a != AGAIN else lists_of(s, data / n, a)
            stop([f"{s}, {a}, {n}: other questions than registered"] * ({k: prompts.list_id(v) for k, v in lists.items()} != card["questions"][a][n]) + flaws(out, card, a, n, adapter_of(out, card, a, n), {k: [t["id"] for t in v] for k, v in lists.items()}))
        rows = {k: forms.rows(raw) for k, raw in all_files(out, card).items()}
        stop([f"{s}, {', '.join(k)}: not one answer to every question, or too long ones" for k, x in rows.items() if [r["id"] for r in x] != [t["id"] for t in tests[s][k]] or not all(0 <= r["tokens"] <= tasks.LONGEST for r in x)])
        said[s] = {k: {r["id"]: r for r in x} for k, x in rows.items()}
    return cards, tests, said


def machine(data, out, without=()):
    """The answers of when of line 1 beside those of E25, and those of the training that was repeated beside E21's."""
    n, cells = names()[0], {}
    for s, card in the_cards(without).items():
        stop(flaws(out, card, AGAIN, n, adapter_of(out, card, AGAIN, n)))
        before, now = ({r["id"]: r["text"] for r in rows} for rows in (forms.rows(published(s)[WHEN, n, STORED][1]), read(folder_of(out, s, AGAIN, n) / f"{STORED}.jsonl")))
        stop([f"{s}: other questions than in E25"] * (list(before) != list(now)))
        cells[f"{s}, when"] = {"answers": len(now), "same text": sum(now[k] == before[k] for k in now)}
    where = f"{forms.arm('1.5B', NEAR)}/{n}/answers-{STEP}.jsonl"
    then, here = forms.rows(gaps.unpacked(tasks.E21_RAW, {f"runs/1.5B/{where}"})[f"runs/1.5B/{where}"]), read(out / "again" / where)
    stop(["the training that was repeated has other tests"] * ([r["id"] for r in here] != [r["id"] for r in then]))
    cells["1.5B, near trained again"] = {"answers": len(then), "same text": sum(a["text"] == b["text"] for a, b in zip(here, then))}
    return cells


not_alike = when.not_alike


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

def judged(t, text):
    """How an answer counts: by the main rule of E23, by "exact", right after the name and a colon, and whether the right name stands first at all."""
    prefix, result = tasks.split(text)
    good, name = tasks.good_result(t, result), prefix is not None and tasks.good_prefix(t, prefix)
    return {"": good and (prefix is None or name), EXACT: good and prefix is None, NAMED: good and name, FIRST: name}


def grades(tests, said):
    """(kind, fact) -> its group and how its answer counts, for the three practised kinds."""
    return {(t["task"], t["slot"]): {"group": t["group"], **judged(t, said[t["id"]]["text"])} for t in tests if t["task"] in P_KINDS}


def score(some, how="", group="C", kinds=P_KINDS, out=()):
    """The mean over the kinds of the share of facts that are right. out: facts that do not count in "letter"."""
    return mean(share(x[how] for (k, slot), x in some.items() if k == kind and x["group"] == group and not (kind == "letter" and slot in out)) for kind in kinds)


def both(one, two, how_one=EXACT, how_two="", group="C", kinds=P_KINDS, out=()):
    """The same for facts that are right in two lists."""
    return score({k: {"group": x["group"], "": x[how_one] and two[k][how_two]} for k, x in one.items()}, "", group, kinds, out)


def number(of, alike, what, how=None, kinds=P_KINDS):
    """One of the four numbers of a line. of: list -> "grades". alike: the facts of C whose names begin with the same letter, {"new": stored and new name, "partner": stored name and the partner's}. how: one of the other ways of counting in "recounts"."""
    if what == O:
        return score(of[OTHER], kinds=kinds, out=alike["partner"] if how == "partner" else ())
    if what == J:
        return both(of[TOLD], of[STORED], "" if how == "main" else EXACT, kinds=kinds)
    one, two = PAIRS[PAIR_OF[what]]
    return both(of[one], of[two], "" if how == "main" else EXACT, kinds=kinds, out=() if how == "all" else alike["new"])


def recounts(what):
    """name -> what is counted otherwise."""
    other = {O: {"without equal first letters": "partner"}, J: {"told by the main rule": "main"}}.get(what, {"told by the main rule": "main", "with equal first letters": "all"})
    return {**{k: {"how": v} for k, v in other.items()}, **{f"without {k}": {"kinds": tuple(x for x in P_KINDS if x != k)} for k in P_KINDS}}


def pairs(of, alike):
    """Every pair that an arm has in a line: its numbers, and [pairs that count, pairs that are right, of these with a bare result for the told name and the name first in the other answer]."""
    out, counts = {}, {}
    for p, (one, two) in PAIRS.items():
        if one in of and two in of:
            (g,), a, b = {x["group"] for x in of[one].values()} & {x["group"] for x in of[two].values()}, of[one], of[two]
            some = {"group": g, "out": alike["new"] if p.split("-")[0] in ("new", "cold") else ()}
            mine = {k: x for k, x in a.items() if not (k[0] == "letter" and k[1] in some["out"])}
            out[p] = {"pair": both(a, b, **some), "pair, main rule": both(a, b, "", **some), "own": score(a, EXACT, **some), "own, main rule": score(a, **some), "other": score(b, **some), f"other, {EXACT}": score(b, EXACT, **some), "own bare and other named": both(a, b, EXACT, NAMED, **some)}
            counts[p] = [len(mine), sum(x[EXACT] and b[k][""] for k, x in mine.items()), sum(x[EXACT] and b[k][NAMED] for k, x in mine.items())]
    return out, counts


def lists(of):
    """Every list by itself: number -> share."""
    out = {}
    for which, some in of.items():
        x = out[which] = {}
        for g in sorted({v["group"] for v in some.values()}):
            x |= {f"right, group {g}": score(some, "", g), f"{EXACT}, group {g}": score(some, EXACT, g), f"{FIRST}, group {g}": score(some, FIRST, g)}
            x |= {f"{k}, group {g}{end}": score(some, how, g, (k,)) for k in P_KINDS for how, end in (("", ""), (EXACT, f", {EXACT}"))}
    return out


def misled(tests, said, wrong_name):
    """kind -> how many answers could show it, and how many are not right but would be if the misleading name were the right one."""
    out = {kind: [0, 0] for kind in P_KINDS}
    for t in tests:
        lead = wrong_name(t)
        if t["task"] != "letter" or low(lead) != low(t["name"]):
            text = said[t["id"]]["text"]
            out[t["task"]][0] += 1
            out[t["task"]][1] += not judged(t, text)[""] and judged({**t, "name": lead}, text)[""]
    return out


def situations(of):
    return {f"{J}, group {g}{end}": both(of[TOLD], of[STORED], how, group=g) for g in "CD" for how, end in ((EXACT, ""), ("", ", told by the main rule"))}


# ---------------- the decision

def interval(xs, level=LEVEL_95):
    """The mean and its interval over the lines, with the critical values that the card names."""
    xs = list(xs)
    m, sd = float(mean(xs)), statistics.stdev(map(float, xs))
    h = (POINT if level == LEVEL and len(xs) == len(LINES) else POINTS_95[len(xs)] if level == LEVEL_95 else None) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def verdict(what, d, alone):
    """The words of the card. d: the interval of the difference. alone: that of match."""
    way = forms.against(d, 0)
    if what == J:
        return [{-1: FEWER, 0: NO_DIRECTION, 1: MORE}[way], {1: NOT_TEN, -1: LOST_TEN, 0: NOT_SETTLED}[forms.against(d, -TEN)]]
    return {-1: LESS_OFTEN, 0: NO_DIFFERENCE, 1: MORE_HALF if forms.against(alone, HALF) == 1 else MORE_OFTEN}[way]


def addition(said, halves):
    """What a verdict of claims 2 and 3 says about the halves of its pair."""
    if said not in (MORE_HALF, MORE_OFTEN):
        return ""
    better = [k for k, d in halves.items() if forms.against(d, 0) == 1]
    return BOTH_HALVES if len(better) == 2 else f"{ONE_HALF}: {better[0]}" if better else NEITHER_HALF


def decide(size, of, alike, paired):
    """The verdicts of a size, what stands in the same table, and the recounts. of: (arm, line) -> list -> "grades". paired: (arm, line) -> pair -> its numbers."""
    out = {}
    for claim, (s, what) in CLAIMS.items():
        if s != size:
            continue

        def said(**more):
            first, second = ([number(of[a, n], alike[n], what, **more) for n in names()] for a in (MATCH, WHEN))
            d, alone = interval([a - b for a, b in zip(first, second, strict=True)], LEVEL), interval(first, LEVEL)
            return {"verdict": verdict(what, d, alone), "difference": d, "alone": alone, "line by line": [[float(a), float(b)] for a, b in zip(first, second)]}, [a - b for a, b in zip(first, second)]
        (now, each), again = said(), {k: said(**x)[0] for k, x in recounts(what).items()}
        minus = {a: interval(number(of[MATCH, n], alike[n], what) - number(of[a, n], alike[n], what) for n in names()) for a in (SAY, USE)}
        out[claim] = {"size": size, "number": what, **now, "minus say": minus[SAY], "minus use": minus[USE], "blocks": {k: float(mean(each[n - 1] for n in lines)) for k, lines in other_kinds.BLOCKS.items()},
                      "computed again": {k: {a: b for a, b in x.items() if a != "line by line"} for k, x in again.items()}, "would be another": [k for k, x in again.items() if x["verdict"] != now["verdict"]]}
        if what in PAIR_OF:
            p = PAIR_OF[what]
            halves = {half: interval(paired[MATCH, n][p][half] - paired[WHEN, n][p][half] for n in names()) for half in ("own", "other")}
            out[claim] |= {"halves": halves, "addition": addition(now["verdict"], halves)}
    return out


def over(some):
    """number -> its interval of 95% over the lines."""
    some = list(some)
    return {k: interval(r[k] for r in some) for k in some[0]}


def flat(some):
    """Two levels of names in one."""
    return {f"{a}, {b}": v for a, x in some.items() for b, v in x.items()}


def result(tests, said, judges, data):
    """All numbers. tests and said as from "checked"."""
    out = {"level": LEVEL, "without a result": [s for s in SIZES.values() if s not in tests], "verdicts": {}, **{k: {} for k in ("pairs", "forms", "lists", "done with the wrong name", "both situations", "second", "differences")}}
    lead = {n: misleading(data / n) for n in names()}
    for s, every in tests.items():
        of, prices, wrong, alike = {}, {}, {}, {}
        for (a, n, k), x in every.items():
            if k == SECOND:
                prices[a, n] = tasks.price(x, judges[n], said[s][a, n, k])
            else:
                of.setdefault((a, n), {})[k] = grades(x, said[s][a, n, k])
                if base(k) in WRONG_NAME:
                    wrong.setdefault(a, {}).setdefault(k, []).append(misled(x, said[s][a, n, k], lead[n]))
        for n in names():
            alike[n] = {"new": {t["slot"] for a in (NEW_OTHER, f"{NEW_OTHER}-A") for t in every[MATCH, n, a] if low(t["name"]) == low(lead[n](t))} | {t["slot"] for t in every.get((MIX, n, f"{NEW_OTHER}-D"), ()) if low(t["name"]) == low(lead[n](t))},
                        "partner": {t["slot"] for t in every[MATCH, n, NEAR_OTHER] if low(t["name"]) == low(lead[n](t))}}
        lines, both_ways = (lambda a: names(OLD_LINES.get(a, LINES))), {k: pairs(x, alike[k[1]]) for k, x in of.items()}
        paired, each, sit = {k: x for k, (x, _) in both_ways.items()}, {k: lists(x) for k, x in of.items()}, {k: situations(x) for k, x in of.items()}
        out["verdicts"] |= decide(s, of, alike, paired)
        out["pairs"][s] = {a: {p: over(paired[a, n][p] for n in lines(a)) for p in paired[a, "line-001"]} for a in ARMS if paired[a, "line-001"]}
        out["forms"][s] = {a: tasks.added([both_ways[a, n][1] for n in lines(a)]) for a in out["pairs"][s]}
        out["lists"][s] = {a: {k: over(each[a, n][k] for n in lines(a)) for k in each[a, "line-001"]} for a in ARMS}
        out["done with the wrong name"][s] = {a: {k: tasks.added(x) for k, x in some.items()} for a, some in wrong.items()}
        out["both situations"][s] = {a: over(sit[a, n] for n in lines(a)) for a in ARMS}
        out["second"][s] = {a: over(prices[a, n] for n in names()) for a in (MATCH, WHEN, SAY, USE, NEAR)}
        for b in (WHEN, SAY, USE):
            def row(a, n):
                return {**flat(paired[a, n]), **{f"{k}, {short}": x[f"{short}, group C"] for k, x in each[a, n].items() for short in ("right", EXACT) if f"{short}, group C" in x}, J: sit[a, n][f"{J}, group C"], "price": prices[a, n][tasks.PRICE[s]]}
            one, two = ([row(a, n) for n in names()] for a in (MATCH, b))
            out["differences"].setdefault(s, {}).update({f"{MATCH} - {b}, {k}": interval(x[k] - y[k] for x, y in zip(one, two)) for k in one[0] if k in two[0]})
    out["verdicts"] = {k: out["verdicts"][k] for k in CLAIMS if k in out["verdicts"]}
    return {**out, "for comparison": for_comparison(out)}


def for_comparison(found):
    """The numbers of "result" in the layout in which the two programs are compared."""
    cut = lambda x: {k: x[k] for k in ("mean", "low", "high")} if "mean" in x and "low" in x else {k: cut(v) for k, v in x.items()}
    claims = {k: {"verdict": x["verdict"], **cut(x["difference"]), "match alone": cut(x["alone"]), "minus say": cut(x["minus say"]), "minus use": cut(x["minus use"]), "blocks": x["blocks"], "recounts": {n: {"verdict": v["verdict"], **cut(v["difference"])} for n, v in x["computed again"].items()},
                  **({"halves": cut(x["halves"]), "addition": x["addition"]} if "halves" in x else {})} for k, x in found["verdicts"].items()}
    return {"claims": claims, **{k: cut(found[k]) for k in ("pairs", "lists", "both situations", "second", "differences")}, **{k: found[k] for k in ("forms", "done with the wrong name")}}


def evaluate(data, out, folder, without=()):
    cards, tests, said = checked(data, out, without)
    beside, judges = as_published(data, out, without), {n: natural.judge_of(data, n) for n in names()}
    read_by_lead = audited(tests, said, folder)
    usual = {s: over(prompts.usual_numbers(data / n, out / "runs" / s / tasks.arm(s, MATCH) / n) for n in names()) for s in cards}
    return {"card": "E26", "as published": beside, "blind reading": read_by_lead, **result(tests, said, judges, data), "usual tests": usual, "trained tokens": {s: c["trained tokens"] for s, c in cards.items()}}


def sentences(found):
    word = lambda v: v if isinstance(v, str) else ", ".join(v)
    return [f"{k}. {x['size']}, {WHAT[x['number']]}: " + "; ".join([word(x["verdict"]), *([x["addition"]] if x.get("addition") else []), *[f"{n} (then {word(x['computed again'][n]['verdict'])})" for n in x["would be another"]]]) for k, x in found["verdicts"].items()]


# ---------------- the blind reading

def label(t, text):
    """How the program counts an answer: exact, right only because the name before it is forgiven, or wrong."""
    good = judged(t, text)
    return EXACT if good[EXACT] else FORGIVEN if good[""] else WRONG


def sample(tests, said):
    """Two answers of match of every size, kind and list of the two pairs, drawn over lines and facts."""
    pick, out = random.Random(SEED), []
    for s, every in tests.items():
        for k in FOUR:
            for kind in P_KINDS:
                for n, t in pick.sample([(n, t) for n in names() for t in every[MATCH, n, k] if t["task"] == kind], 2):
                    text = said[s][MATCH, n, k][t["id"]]["text"]
                    out.append(({"size": s, "list": k, "line": n, "id": t["id"], "task": kind, "counts as": label(t, text), "text": text}, t))
    pick.shuffle(out)
    return out


def shown(number_, t, text, stored):
    """What the reader sees: no size, list or line, and not which name counts."""
    return "\n".join([f"[{number_}]", f"  before    {t['messages'][1]['content']}", f"  question  {t['messages'][-1]['content']}", f"  stored    {t['np']}: {stored}", f"  answer    {json.dumps(text, ensure_ascii=False)}", ""])


def draw(data, out, folder, without=()):
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / LABELS).exists():
        raise SystemExit(f"{LABELS} is there already: the sample is not drawn again")
    _, tests, said = checked(data, out, without)
    as_published(data, out, without)
    found, stored = sample(tests, said), {n: {f["slot"]: f["old"] for f in read(data / n / "facts.jsonl")} for n in names()}
    write(folder / TEXT, "\n".join(shown(k, t, r["text"], stored[r["line"]][t["slot"]]) for k, (r, t) in enumerate(found, 1)))
    write(folder / KEY, json.dumps({k: r for k, (r, _) in enumerate(found, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(found)


differing, too_many, compare = when.differing, when.too_many, when.compare


def audited(tests, said, folder):
    """Stops if the blind reading is missing or was of other answers, or if too many answers differ and nobody has examined the program."""
    raw, labels = orders.of_audit(folder, KEY, LABELS)
    key = json.loads(raw)
    if key != {str(k): r for k, (r, _) in enumerate(sample(tests, said), 1)}:
        raise SystemExit("the blind reading was not of the answers that the card draws, or the program has judged them otherwise then")
    _, odd = differing(key, labels)
    examined = (folder / EXAMINED).is_file()
    if too_many(key, odd) and not examined:
        raise SystemExit(f"STOP: lead and program differ in {len(odd)} of {len(key)} answers. The program is examined first, and what came out is written into {EXAMINED}")
    return {"answers": len(key), "differ": len(odd), "examined": examined}


def main():
    what, *rest = sys.argv[1:] or [""]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    without = [s for x in rest if x.startswith("without=") for s in x[8:].split(",")]
    rest = [x for x in rest if not x.startswith("without=")]
    paths = [pathlib.Path(x) for x in rest]
    if what == "register" and len(rest) == 3 and rest[0] in SIZES.values() and not without:
        from .register import tokenizer
        print(json.dumps(register(rest[0], paths[1], tokenizer(rest[-1], sizes.the_model(rest[0]))), indent=1, allow_nan=False))
    elif what == "machine" and len(rest) == 2:
        found = machine(*paths, without)
        print(*(f"{k}: of {x['answers']} answers {x['same text']} are the same text" for k, x in found.items()), sep="\n")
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
