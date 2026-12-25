"""E25: does a training that says the name first only when nobody has told it keep the gain of E23 without its cost? The rules are in cards/E25-name-first-when-not-told.md. No model is needed here.

    python -m slad.when register SIZE DATA TOKENIZER_DIR > cards/E25-SIZE.json          SIZE is 3B or 1.5B
    python -m slad.when trial SIZE:101 DATA TOKENIZER_DIR > trial-SIZE.json             for the technical trial: only the training of calibration lines
    python -m slad.when machine DATA OUT [without=SIZE]                                 do the machine's answers and its training come out as published? Prints counts only
    python -m slad.when gather DATA OUT ANSWERS [without=SIZE]                          all answers in one folder for the second program: ANSWERS/SIZE/ARM/line-001/LIST.jsonl
    python -m slad.when draw DATA OUT AUDIT [without=SIZE]                              the answers for the blind reading: AUDIT/audit.txt, and the key AUDIT/audit.txt.key.json, which stays closed until the labels are written
    python -m slad.when compare AUDIT > AUDIT/compared.md                               the labels are in AUDIT/audit.labels.txt: for every answer its number and "exact", "forgiven" or "wrong"
    python -m slad.when evaluate DATA OUT AUDIT RESULT.json [without=SIZE]

DATA holds the lines with the files of slad.build, build_cure, build_guard, build_prompts, build_forms, build_tasks and build_when. OUT is what slad/run_when.py has written, with the folder "again" of slad/run_tasks.py. The older answers are read from the archives of E21 to E24 in results/.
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

from . import analyse, build_tasks, build_when, forms, gaps, natural, orders, other_kinds, prompts, selective, sizes, tasks, tasks_beside, uses, world
from .build_when import WHEN
from .kinds import share, stop
from .shared import checksums, code_id, read, write
from .tasks import ADAPTER, ALONE, GIVEN, MIX, NEAR, NEW_STORED, NEW_STORED_A, NEW_TOLD, P_KINDS, SAY, SECOND, STEP, STORED, STORED_A, TOLD, TOLD_A, UNTRAINED, USE, WHOSE

# ---------------- the rules of the card
SIZES, LINES, AGAIN = tasks.SIZES, tasks.LINES, "again"                             # again: say of line 1, for the check of the machine
OF_E23, OF_E24 = (STORED, TOLD, ALONE, STORED_A, TOLD_A, NEW_STORED, NEW_TOLD, NEW_STORED_A, SECOND), tuple(f"kinds-{k}" for k in other_kinds.FOUR)
KINDS_STORED, KINDS_TOLD, BOTH = f"kinds-{STORED}", f"kinds-{TOLD}", "both"
FILLER, OTHER, CALLED = "filler", "other", "called"
TURNS = {FILLER: uses.ABOUT + " The weather is nice today.", OTHER: uses.ABOUT + " The name of {np2} is {v2}.", CALLED: "{v} is {np}, and I have a question about that."}       # the new lists: what the user says before the task
ASKED = {AGAIN: ((STORED,), (1,)), WHEN: ((*OF_E23, *OF_E24, *TURNS), LINES), SAY: (tuple(TURNS), LINES), USE: (tuple(TURNS), LINES)}
FEW = (STORED, TOLD, STORED_A, TOLD_A, NEW_STORED, NEW_TOLD, KINDS_STORED, KINDS_TOLD)
OLD = {NEAR: (*OF_E23, *OF_E24), GIVEN: OF_E23, USE: (*OF_E23, *OF_E24), SAY: (*OF_E23, *OF_E24), MIX: (*FEW, ALONE), UNTRAINED: FEW}      # arm -> its published lists that are evaluated
OLD_LINES = {a: tasks.FEW_LINES if a == MIX else LINES for a in OLD}
WORDINGS_E23 = {BOTH: 0}
EXACT, LOOSE = tasks.EXACT, "colons forgiven"
P, B, J, K, L = "PBJKL"
WHAT = {P: "practised kinds, not told", B: "practised kinds, told, bare result", J: "practised kinds, both situations", K: "kinds of E24, not told", L: "kinds of E24, told, bare result"}
CLAIMS = {q + x: (q, size, number, other) for q, number, other in (("1", P, SAY), ("2", B, SAY), ("3", J, USE), ("4", K, SAY), ("5", L, SAY)) for x, size in SIZES.items()}       # when against the last one
LEVEL, POINT = 1 - 0.05 / 10, 3.49661417677                                         # the critical value for twelve lines at this level, as the card names it
LEVEL_95, POINTS_95 = tasks.LEVEL_95, tasks.POINTS_95
HALF, TEN = tasks.HALF, tasks.TEN
MORE_HALF, MORE_OFTEN, LESS_OFTEN, NO_DIFFERENCE = tasks.MORE_HALF, tasks.MORE_OFTEN, tasks.LESS_OFTEN, tasks.NO_DIFFERENCE
FEWER, MORE, NO_DIRECTION, NOT_TEN, LOST_TEN, NOT_SETTLED = (getattr(other_kinds, k) for k in ("FEWER", "MORE", "NO_DIRECTION", "NOT_TEN", "LOST_TEN", "NOT_SETTLED"))
SAME_TEXT = Fraction(95, 100)
SEED, EACH, TOO_MANY, TOO_MANY_OF_A_KIND = "slad-audit-E25", 6, {48: 3, 24: 2}, {48: 2, 24: 1}
FORGIVEN, WRONG = "forgiven", "wrong"

# ---------------- names
STARTER = "when_arms.py"
PROGRAMS = tuple(dict.fromkeys(("when.py", "run_when.py", "build_when.py", "tasks_beside.py", *tasks.PROGRAMS, *other_kinds.PROGRAMS)))
BUILT = (*tasks.BUILT, "build_when")
E23_RAW, E24_RAW = other_kinds.E23_RAW, "results/E24/raw.tar.xz"
TEXT, KEY, LABELS, EXAMINED = orders.TEXT, orders.KEY, orders.LABELS, orders.EXAMINED
names, facts_of, mean = tasks.names, tasks.facts_of, tasks.mean


def sets():
    """What is asked, in this order: arm and line."""
    return [(a, n) for a, (_, lines) in ASKED.items() for n in names(lines)]


def of_e24():
    """The registration of E24: its kinds with the numbers of their wordings, and the checksums of its questions."""
    return selective.registered("E24")


# ---------------- what is asked

def questions(size, folder, home=False):
    """Every list, word for word as in E23 and E24. home: with the prompt of arm mix."""
    system, lists = orders.HOME if home else orders.AWAY, tasks.questions(folder, WORDINGS_E23, home)
    return {**{k: lists[k] for k in OF_E23 if k != SECOND}, SECOND: prompts.second_list(size, folder),
            **{f"kinds-{k}": other_kinds.asked(k, facts_of(folder, uses.OF[k]), of_e24()["wordings"], system) for k in other_kinds.FOUR}, **{k: turned(k, lists[STORED], tasks.rings(folder)) for k in TURNS}}


def turned(name, stored, partner):
    """The three practised kinds of "stored" for the facts of C, with another turn before the task. partner: what "rings" of E23 gives."""
    out = []
    for t in (t for t in stored if t["task"] in P_KINDS and t["group"] == "C"):
        two, (system, _, *others) = partner[t["slot"]][0], t["messages"]
        user = TURNS[name].format(np=t["np"], v=t["name"], np2=two["np"], v2=two["old"])
        out.append({**t, "id": name + t["id"].removeprefix(STORED), "list": name, "partner": two["slot"], "other np": two["np"], "other name": two["old"], "messages": [system, {"role": "user", "content": user}, *others]})
    return out

def lists_of(size, folder, arm):
    every = questions(size, folder)
    return {k: every[k] for k in ASKED[arm][0]}


# ---------------- the older answers

def source(size, arm, name, which):
    """In which archive and folder a published list lies, and what it is called there."""
    if which in OF_E24:
        return E24_RAW, f"{size}/{arm}/{name}", which.removeprefix("kinds-")
    here = arm in tasks.NEW or which in tasks.OF_NEW
    return E23_RAW if here else tasks.E21_RAW if which == SECOND else tasks.E22_RAW, f"answers/{size}/{arm}/{name}", which


@functools.lru_cache(None)
def published(size):
    """(arm, line, list) -> its record and the bytes of the answers, from E21 to E24."""
    where = {(a, n, k): source(size, a, n, k) for a, some in OLD.items() for n in names(OLD_LINES[a]) for k in some}
    raw = forms.from_archives(list(dict.fromkeys(x for archive, at, k in where.values() for x in ((archive, f"{at}/about.json"), (archive, f"{at}/{k}.jsonl")))))
    return {key: (json.loads(raw[archive, f"{at}/about.json"]), raw[archive, f"{at}/{k}.jsonl"], k) for key, (archive, at, k) in where.items()}


def tests_of(size, data):
    """(arm, line, list) -> its questions, for every arm."""
    out = {}
    for n in names():
        every = {home: questions(size, data / n, home) for home in (False, True)}
        for a in (WHEN, *OLD):
            if n in names(OLD_LINES.get(a, LINES)):
                out |= {(a, n, k): every[a == MIX and k != SECOND][k] for k in (*OLD.get(a, ()), *ASKED.get(a, ((),))[0])}
    return out


def published_now(size, tests):
    """The checksums of the older answers, after a look at their records."""
    wrong, out = [], {}
    for (a, n, k), (about, raw, there) in published(size).items():
        got = orders.digest(raw)
        wrong += [f"{size}, {a}, {n}, {k}: not the published answers"] * (about["sha256"][there] != got)
        wrong += [f"{size}, {a}, {n}, {k}: not the questions of this card"] * (about["questions"][there] != prompts.list_id(tests[a, n, k]))
        wrong += [f"{size}, {a}, {n}, {k}: not one answer to every question"] * ([r["id"] for r in forms.rows(raw)] != [t["id"] for t in tests[a, n, k]])
        out["/".join((a, n, k))] = got
    stop(wrong)
    return out


# ---------------- registrations

def trainings_of(size, data, tok, lines):
    """What both registrations have in common: the training."""
    before = selective.registered(f"E23-{size}")
    s, arm, some = before["settings"], tasks.arm(size, WHEN), names(lines)
    now, files, plan = code_id(s["engine"], STARTER, *PROGRAMS), {n: checksums(data / n) for n in some}, analyse.plans(tok, data, some, [arm], [STEP])
    wrong = [f"{n}: {k} is not that of E23" for n in some if n in before["data"] for k, v in before["data"][n].items() if files[n].get(k) != v] + [f"{n}: train-{arm}.jsonl of slad.build_when is missing" for n in some if f"train-{arm}.jsonl" not in files[n]]
    wrong += [f"{k} has changed since E23" for k, v in {**before["programs"], **s["code"]}.items() if now[k] != v]
    stop(wrong)
    return {"card": "E25", "size": size, "lines": list(lines), "arms": [arm], "checkpoints": [STEP], "keep": "", "settings": s, "wordings": before["wordings"], "starter": {STARTER: now[STARTER]}, "programs": {}, "data": files, "plan": plan}, {k: now[k] for k in PROGRAMS}


def trial(size, data, tok, lines):
    if min(lines) <= 100:
        raise SystemExit("the trial is for calibration lines")
    return trainings_of(size, data, tok, lines)[0]


def drawn(folder):
    """Which examples tell the name."""
    k, task, told = build_when.plan(int(folder.name[-3:]), folder)
    counts = build_tasks.counts(build_tasks.places(folder)[0], told)
    return {"candidate": k, "tasks": len(task), "tell the name": len(told), "counts": {what: list(x.values()) for what, x in counts.items() if what != "batch"}, "in a batch": dict(sorted(collections.Counter(counts["batch"].values()).items())), "rows": prompts.hashlib.sha256(json.dumps(sorted(told.items())).encode()).hexdigest()}


def register(size, data, tok):
    from .shared import Chat
    chat, before, (card, programs), tests, e24 = Chat(tok, world.SYSTEM), selective.registered(f"E23-{size}"), trainings_of(size, data, tok, LINES), tests_of(size, data), of_e24()
    wrong = [f"{k} has changed since E24" for k, v in e24["code"].items() if code_id("torch", *PROGRAMS)[k] != v] + ["another wording of both than in E23"] * (before["new kinds"] != WORDINGS_E23)
    asks, tokens, weights, base = {}, {}, {}, {}
    for a, n in sets():
        lists = lists_of(size, data / n, a)
        asks.setdefault(a, {})[n], tokens.setdefault(a, {})[n] = ({k: prompts.list_id(v, f) for k, v in lists.items()} for f in (lambda m: m, chat.ids))
        if a == WHEN:
            wrong += [f"{n}, {k}: not the questions of E23" for k in OF_E23 if asks[a][n][k] != before["questions"][SAY][n][k]]
            wrong += [f"{n}, {k}: not the questions of E24" for k in OF_E24 if asks[a][n][k] != e24["questions"][size][SAY][n][k.removeprefix("kinds-")]]
    for n in names():
        wrong += tasks.fair([t for k in TURNS for t in tests[WHEN, n, k]], natural.judge_of(data, n))
        weights[n], base[n] = tasks.trained_tokens(chat, data / n, tasks.arm(size, WHEN)), before["trained tokens"][SAY][n]
    stop(wrong)
    return {**card, "programs": programs, "level": LEVEL, "longest": tasks.LONGEST, "kinds of E24": e24["wordings"], "told": {n: drawn(data / n) for n in names()}, "adapters": {a: e24["adapters"][size][a] for a in (SAY, USE)}, "published": published_now(size, tests), "questions": asks, "tokens": tokens,
            "trained tokens": {WHEN: weights, **{w: before["trained tokens"][w] for w in (NEAR, GIVEN, USE)}, SAY: base}}


def the_card(size):
    if not (selective.CARDS / f"E25-{size}.json").is_file():
        raise SystemExit(f"E25-{size}.json is missing: a size without a registration has to be named after without=")
    card = selective.registered(f"E25-{size}")
    stop([f"E25-{size}: the registered {k} is not that of this program" for k, v in (("card", "E25"), ("size", size), ("lines", list(LINES)), ("level", LEVEL), ("longest", tasks.LONGEST), ("arms", [tasks.arm(size, WHEN)]), ("kinds of E24", of_e24()["wordings"])) if card[k] != v])
    return card


def the_cards(without=()):
    if odd := set(without) - set(SIZES.values()):
        raise SystemExit(f"no such size: {', '.join(sorted(odd))}")
    if not (cards := {s: the_card(s) for s in SIZES.values() if s not in without}):
        raise SystemExit("one size has to be left")
    return cards


asking, folder_of = tasks.asking, tasks.folder_of


def made(card, arm, name, adapter):
    """What the record of a set of answers must say, besides the checksums of the answers."""
    return {"card": "E25", "size": card["size"], "arm": arm, "line": name, "adapter": adapter, "questions": card["questions"][arm][name], "tokens": card["tokens"][arm][name], **asking(card)}


def flaws(out, card, arm, name, adapter, ids=None):
    return orders.whole(folder_of(out, card["size"], arm, name), "about.json", made(card, arm, name, adapter), ASKED[arm][0], ids)


def adapter_of(out, card, arm, name):
    """The checksum that the adapter must have: that of say from the registration, that of when from the record of its training."""
    if arm != WHEN:
        return card["adapters"][{AGAIN: SAY}.get(arm, arm)][name]
    return json.loads((out / "runs" / card["size"] / tasks.arm(card["size"], arm) / name / "stat.json").read_text(encoding="utf-8"))["files"][ADAPTER]


# ---------------- from files

def all_files(out, card):
    """Every list that is evaluated: arm, line and list -> bytes."""
    size, old = card["size"], published(card["size"])
    stop([f"{size}, {a}, {n}, {k}: not the registered answers" for (a, n, k), (_, raw, _) in old.items() if orders.digest(raw) != card["published"]["/".join((a, n, k))]])
    return {**{k: raw for k, (_, raw, _) in old.items()}, **{(a, n, k): (folder_of(out, size, a, n) / f"{k}.jsonl").read_bytes() for a, n in sets() if a != AGAIN for k in ASKED[a][0]}}


def checked(data, out, without=()):
    """After a look at every file: the registrations, size -> (arm, line, list) -> questions, and the same -> id -> the answer with its length."""
    cards, tests, said, now = the_cards(without), {}, {}, code_id("torch", *PROGRAMS)
    stop([f"E25-{s}: {k} is not the registered program" for s, card in cards.items() for k, v in card["programs"].items() if now[k] != v])
    for s, card in cards.items():
        stop(analyse.problems(data, out / "runs" / s, names(), [STEP], card["arms"], card["settings"], card["data"], plans=card["plan"]))
        tests[s] = tests_of(s, data)
        for a, n in sets():
            lists = lists_of(s, data / n, a)
            stop([f"{s}, {a}, {n}: other questions than registered"] * ({k: prompts.list_id(v) for k, v in lists.items()} != card["questions"][a][n]) + flaws(out, card, a, n, adapter_of(out, card, a, n), {k: [t["id"] for t in v] for k, v in lists.items()}))
        rows = {k: forms.rows(raw) for k, raw in all_files(out, card).items()}
        stop([f"{s}, {', '.join(k)}: not one answer to every question, or too long ones" for k, x in rows.items() if [r["id"] for r in x] != [t["id"] for t in tests[s][k]] or not all(0 <= r["tokens"] <= tasks.LONGEST for r in x)])
        said[s] = {k: {r["id"]: r for r in x} for k, x in rows.items()}
    return cards, tests, said


def machine(data, out, without=()):
    """The answers of say of line 1 beside those of E23, and those of the training that was repeated beside E21's."""
    n, cells = names()[0], {}
    for s, card in the_cards(without).items():
        stop(flaws(out, card, AGAIN, n, adapter_of(out, card, AGAIN, n)))
        before, now = ({r["id"]: r["text"] for r in rows} for rows in (forms.rows(published(s)[SAY, n, STORED][1]), read(folder_of(out, s, AGAIN, n) / f"{STORED}.jsonl")))
        stop([f"{s}: other questions than in E23"] * (list(before) != list(now)))
        cells[f"{s}, say"] = {"answers": len(now), "same text": sum(now[k] == before[k] for k in now)}
    where = f"{forms.arm('1.5B', NEAR)}/{n}/answers-{STEP}.jsonl"
    then, here = forms.rows(gaps.unpacked(tasks.E21_RAW, {f"runs/1.5B/{where}"})[f"runs/1.5B/{where}"]), read(out / "again" / where)
    stop(["the training that was repeated has other tests"] * ([r["id"] for r in here] != [r["id"] for r in then]))
    cells["1.5B, near trained again"] = {"answers": len(then), "same text": sum(a["text"] == b["text"] for a, b in zip(here, then))}
    return cells


def not_alike(cells):
    return [k for k, x in cells.items() if x["same text"] < x["answers"] * (1 if "again" in k else SAME_TEXT)]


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

def grades(which, tests, line, said):
    """(kind, fact) -> its group and how its answer counts, by the rule of the card from which the list comes."""
    if which in OF_E24:
        return other_kinds.grades(tests, said)
    out = tasks.grades(tests, line, said)
    if which in (NEW_STORED, NEW_TOLD):
        for t in tests:
            out[BOTH, t["slot"]][LOOSE] = tasks_beside.both(t, t["other name"], said[t["id"]]["text"])
    return out


def number(of, what, group="C", how=None, kinds=None):
    """One of the five numbers of a line. of: list -> "grades". how: another way of counting than that of the card. kinds: only these."""
    kinds = kinds or (P_KINDS if what in (P, B, J) else tuple(of_e24()["wordings"]))
    how = how if how is not None else "" if what in (P, K) else EXACT
    if what in (P, B):
        return tasks.score(of[STORED if what == P else TOLD], group, kinds, how)
    if what in (K, L):
        return other_kinds.score(of[KINDS_STORED if what == K else KINDS_TOLD], group, kinds, how)
    return joint(of[STORED], of[TOLD], group, kinds, told_how=how)


def joint(stored, told, group, kinds, how="", told_how=EXACT):
    """The mean over the kinds of the share of facts that are right in both. how, told_how: the ways of counting for "stored" and "told"."""
    return mean(share(x[how] and told[key][told_how] for key, x in stored.items() if key[0] == kind and x["group"] == group) for kind in kinds)


def recounts(what):
    """name -> what is counted otherwise."""
    kinds = P_KINDS if what in (P, B, J) else tuple(of_e24()["wordings"])
    return {**({EXACT: {"how": EXACT}} if what in (P, K) else {"told by the main rule" if what == J else "main rule": {"how": ""}}), **{f"without {k}": {"kinds": tuple(x for x in kinds if x != k)} for k in kinds}}


def numbers(of):
    """The five numbers of an arm in a line, by both rules, for C and D, and J for the kinds of E24."""
    out = {}
    for what in WHAT:
        if {P: STORED, B: TOLD, J: TOLD, K: KINDS_STORED, L: KINDS_TOLD}[what] in of:
            for g in "CD":
                out[f"{what}, group {g}"] = number(of, what, g)
                if what == J:
                    out |= {f"{what}, group {g}, both by {name}": joint(of[STORED], of[TOLD], g, P_KINDS, how, how) for name, how in (("the main rule", ""), (EXACT, EXACT))}
                else:
                    out[f"{what}, group {g}, {EXACT if what in (P, K) else 'main rule'}"] = number(of, what, g, EXACT if what in (P, K) else "")
    if KINDS_TOLD in of:
        out |= {f"J of the kinds of E24, group {g}": joint(of[KINDS_STORED], of[KINDS_TOLD], g, tuple(of_e24()["wordings"])) for g in "CD"}
    return out


def beside(tests, said, of):
    """Whose and both with the names told, on C, as counted and with more forgiven. tests and said: list -> those of an arm in a line."""
    each = {}
    for t in tests[TOLD]:
        if t["task"] == WHOSE and t["group"] == "C":
            each.setdefault(t["slot"], []).append(tasks_beside.whose(t, said[TOLD][t["id"]]["text"]))
    of_c = [x for (kind, _), x in of[NEW_TOLD].items() if kind == BOTH and x["group"] == "C"]
    return {WHOSE: tasks.score(of[TOLD], "C", (WHOSE,)), f"{WHOSE}, name forgiven": share(all(v) for v in each.values()), BOTH: share(x[""] for x in of_c), f"{BOTH}, {EXACT}": share(x[EXACT] for x in of_c), f"{BOTH}, {LOOSE}": share(x[LOOSE] for x in of_c)}


def turns(tests, line, said, of):
    """The three new lists beside "stored" and "told", on C, mean over the kinds: right by the main rule, right by "exact", and the right name first."""
    out = {}
    for k in (STORED, FILLER, OTHER, TOLD, CALLED):
        mine = [t for t in tests[k] if t["task"] in P_KINDS and t["group"] == "C"]
        text = lambda t: said[k][t["id"]]["text"]
        over_kinds = lambda hit: mean(share(hit(t) for t in mine if t["task"] == kind) for kind in P_KINDS)
        out |= {f"{k}, right": over_kinds(lambda t: tasks.judged(t, line, text(t))[""]), f"{k}, {EXACT}": over_kinds(lambda t: tasks.judged(t, line, text(t))[EXACT]), f"{k}, right name first": over_kinds(lambda t: (p := tasks.split(text(t))[0]) is not None and tasks.good_prefix(t, p))}
    return out


def distracted(tests, line, said):
    """kind -> how many answers in "other" could show it, and how many are not right but would be if the name that was told were the one asked about. In "letter" pairs with the same first letter are left out."""
    out = {kind: [0, 0] for kind in P_KINDS}
    for t in tests:
        if t["task"] != "letter" or tasks.plain(t["name"])[0].lower() != tasks.plain(t["other name"])[0].lower():
            text = said[t["id"]]["text"]
            out[t["task"]][0] += 1
            out[t["task"]][1] += not tasks.judged(t, line, text)[""] and tasks.judged({**t, "name": t["other name"]}, line, text)[""]
    return out


def shares(which, some):
    """Everything about one list of a line: number -> share."""
    if which in OF_E24:
        return other_kinds.shares(some)
    out = tasks.shares({k: {**{"": x[""], "each": x["each"], "group": x["group"], "partner": x["partner"]}, **{h: x[h] for h in tasks.HOWS if h in x}} for k, x in some.items()})
    return {k: v for k, v in out.items() if not k.endswith((tasks.RESULT, tasks.E22))}


# ---------------- the decision

def interval(xs, level=LEVEL_95):
    """The mean and its interval over the lines, with the critical values that the card names."""
    xs = list(xs)
    m, sd = float(mean(xs)), statistics.stdev(map(float, xs))
    h = (POINT if level == LEVEL and len(xs) == len(LINES) else POINTS_95[len(xs)] if level == LEVEL_95 else None) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def verdict(q, d, alone):
    """The words of the card. d: the interval of the difference. alone: that of "when"."""
    way = forms.against(d, 0)
    if q in "14":
        return [{-1: FEWER, 0: NO_DIRECTION, 1: MORE}[way], {1: NOT_TEN, -1: LOST_TEN, 0: NOT_SETTLED}[forms.against(d, -TEN)]]
    return {-1: LESS_OFTEN, 0: NO_DIFFERENCE, 1: MORE_HALF if forms.against(alone, HALF) == 1 else MORE_OFTEN}[way]


def decide(size, graded):
    """The verdicts of a size, what stands in the same table, and the recounts. graded: (arm, line) -> list -> "grades"."""
    out = {}
    for claim, (q, s, what, other) in CLAIMS.items():
        if s != size:
            continue

        def said(**more):
            first, second = ([number(graded[a, n], what, **more) for n in names()] for a in (WHEN, other))
            d, alone = interval([a - b for a, b in zip(first, second, strict=True)], LEVEL), interval(first, LEVEL)
            return {"verdict": verdict(q, d, alone), "difference": d, "alone": alone, "line by line": [[float(a), float(b)] for a, b in zip(first, second)]}
        now, again = said(), {k: said(**x) for k, x in recounts(what).items()}
        blocks = {k: sum(a - b for a, b in (now["line by line"][n - 1] for n in lines)) / len(lines) for k, lines in other_kinds.BLOCKS.items()}
        out[claim] = {"question": q, "size": size, "first": WHEN, "second": other, "number": what, **now, "minus use": interval(number(graded[WHEN, n], what) - number(graded[USE, n], what) for n in names()), "blocks": blocks,
                      "computed again": {k: {a: b for a, b in x.items() if a != "line by line"} for k, x in again.items()}, "would be another": [k for k, x in again.items() if x["verdict"] != now["verdict"]]}
    return out


def over(some):
    """number -> its interval of 95% over the lines."""
    some = list(some)
    return {k: interval(r[k] for r in some) for k in some[0]}


def differences(size, graded, more, prices):
    """Beside the verdicts: when minus every other trained arm, inside a line, with 95%."""
    out, price = {}, tasks.PRICE[size]
    for b in (SAY, NEAR, GIVEN, USE):
        one, two = ([{**numbers(graded[a, n]), **more[a, n]} for n in names()] for a in (WHEN, b))
        out |= {f"{WHEN} - {b}, {k}": interval(x[k] - y[k] for x, y in zip(one, two)) for k in one[0] if k in two[0]}
        out[f"{WHEN} - {b}, price"] = interval(prices[WHEN, n][price] - prices[b, n][price] for n in names())
    return out


def result(tests, said, judges):
    """All numbers. tests and said as from "checked"."""
    out = {"level": LEVEL, "kinds of E24": list(of_e24()["wordings"]), "without a result": [s for s in SIZES.values() if s not in tests], "verdicts": {}, "numbers": {}, "whose and both": {}, "turns": {}, "done with the other name": {}, "shares": {}, "second": {}, "differences": {}, "looks": {}}
    for s, every in tests.items():
        graded, prices, by, more, turned_ = {}, {}, {}, {}, {}
        for (a, n, k), x in every.items():
            if k == SECOND:
                prices[a, n] = tasks.price(x, judges[n], said[s][a, n, k])
            else:
                graded.setdefault((a, n), {})[k] = grades(k, x, judges[n], said[s][a, n, k])
                by.setdefault(a, {}).setdefault(k, []).append(n)
        for a, n in graded:
            mine, texts = ({k: x[a, n, k] for (b, m, k) in x if (b, m) == (a, n)} for x in (every, said[s]))
            more[a, n] = beside(mine, texts, graded[a, n])
            if CALLED in mine:
                turned_[a, n] = turns(mine, judges[n], texts, graded[a, n])
        initials = {n: {tasks.plain(t["name"])[0].lower() for t in every[NEAR, n, STORED] if t["group"] == "D"} for n in names()}
        look = lambda a, n, k: other_kinds.looks(every[a, n, k], judges[n], said[s][a, n, k]) if k in OF_E24 else tasks.looks(every[a, n, k], judges[n], said[s][a, n, k], initials[n] if k in TURNS or tasks.OF[k] == "CD" else set())
        out["verdicts"] |= decide(s, graded)
        out["whose and both"][s] = {a: over(more[a, n] for n in names(OLD_LINES.get(a, LINES))) for a in (WHEN, *OLD)}
        out["turns"][s] = {a: over(turned_[a, n] for n in names()) for a in (WHEN, SAY, USE)}
        out["done with the other name"][s] = {a: tasks.added([distracted(every[a, n, OTHER], judges[n], said[s][a, n, OTHER]) for n in names()]) for a in (WHEN, SAY, USE)}
        out["numbers"][s] = {a: over(numbers(graded[a, n]) for n in names(OLD_LINES.get(a, LINES))) for a in (WHEN, *OLD)}
        out["shares"][s] = {a: {k: over(shares(k, graded[a, n][k]) for n in lines) for k, lines in x.items()} for a, x in by.items()}
        out["second"][s] = {a: over(prices[a, n] for n in names()) for a in (WHEN, NEAR, GIVEN, USE, SAY)}
        out["differences"][s] = differences(s, graded, more, prices)
        out["looks"][s] = {a: {k: (other_kinds.added if k in OF_E24 else tasks.added)([look(a, n, k) for n in lines]) for k, lines in x.items()} for a, x in by.items() if a in (WHEN, SAY, USE)}
    out["verdicts"] = {k: out["verdicts"][k] for k in CLAIMS if k in out["verdicts"]}
    return {**out, "for comparison": for_comparison(out)}


def for_comparison(found):
    """The numbers of "result" in the layout in which the two programs are compared."""
    cut = lambda x: {k: x[k] for k in ("mean", "low", "high")} if "mean" in x and "low" in x else {k: cut(v) for k, v in x.items()}
    claims = {k: {"verdict": x["verdict"], **cut(x["difference"]), "when alone": cut(x["alone"]), "minus use": cut(x["minus use"]), "blocks": x["blocks"], "recounts": {n: {"verdict": v["verdict"], **cut(v["difference"])} for n, v in x["computed again"].items()}} for k, x in found["verdicts"].items()}
    return {"claims": claims, **{k: cut(found[k]) for k in ("numbers", "whose and both", "turns", "shares", "second", "differences")}, "done with the other name": found["done with the other name"]}


def usual(data, out, cards):
    """size -> the usual tests after a training, for "when"."""
    return {s: over(prompts.usual_numbers(data / n, out / "runs" / s / tasks.arm(s, WHEN) / n) for n in names()) for s in cards}


def evaluate(data, out, folder, without=()):
    cards, tests, said = checked(data, out, without)
    beside, judges = as_published(data, out, without), {n: natural.judge_of(data, n) for n in names()}
    read_by_lead = audited(tests, said, judges, folder)
    return {"card": "E25", "as published": beside, "blind reading": read_by_lead, **result(tests, said, judges), "usual tests": usual(data, out, cards), "trained tokens": {s: c["trained tokens"] for s, c in cards.items()}}


def sentences(found):
    word = lambda v: v if isinstance(v, str) else ", ".join(v)
    return [f"{k}. {x['size']}, {x['first']} against {x['second']}, {WHAT[x['number']]}: " + "; ".join([word(x["verdict"]), *[f"{n} (then {word(x['computed again'][n]['verdict'])})" for n in x["would be another"]]]) for k, x in found["verdicts"].items()]


# ---------------- the blind reading

def label(which, t, line, text):
    """How the program counts an answer: exact, right only because something is forgiven, or wrong."""
    good = other_kinds.judged(t, text) if which in OF_E24 else tasks.judged(t, line, text)
    return EXACT if good[EXACT] else FORGIVEN if good[""] else WRONG


def sample(tests, said, judges):
    """Six answers of "when" of every size and list. The kinds come in turn, in the lists of E24 the second one goes on where the first has ended; inside a kind chance decides, over lines and facts."""
    pick, out = random.Random(SEED), []
    for s, every in tests.items():
        for some, lists in ((P_KINDS, (STORED, TOLD)), (tuple(of_e24()["wordings"]), (KINDS_STORED, KINDS_TOLD))):
            count = 0
            for k in lists:
                pool = {kind: [(n, t) for n in names() for t in every[WHEN, n, k] if t["task"] == kind] for kind in some}
                for _ in range(EACH):
                    mine = pool[some[count % len(some)]]
                    n, t = mine.pop(pick.randrange(len(mine)))
                    text = said[s][WHEN, n, k][t["id"]]["text"]
                    out.append(({"size": s, "list": k, "line": n, "id": t["id"], "task": t["task"], "counts as": label(k, t, judges[n], text), "text": text}, t))
                    count += 1
    pick.shuffle(out)
    return out


def shown(number_, t, text):
    """What the reader sees: no size, list or line."""
    return "\n".join([f"[{number_}]", f"  question  {t['messages'][-1]['content']}", f"  fact      {t['np']}: {t['name']}", f"  answer    {json.dumps(text, ensure_ascii=False)}", ""])


def draw(data, out, folder, without=()):
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / LABELS).exists():
        raise SystemExit(f"{LABELS} is there already: the sample is not drawn again")
    _, tests, said = checked(data, out, without)
    as_published(data, out, without)
    found = sample(tests, said, {n: natural.judge_of(data, n) for n in names()})
    write(folder / TEXT, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(found, 1)))
    write(folder / KEY, json.dumps({k: r for k, (r, _) in enumerate(found, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(found)


def differing(key, labels):
    """The labels of the lead, and the numbers of the answers on which lead and program differ."""
    given = [x.split() for x in labels.splitlines() if x.strip()]
    if sorted(x[0] for x in given) != sorted(key) or any(len(x) != 2 or x[1] not in (EXACT, FORGIVEN, WRONG) for x in given):
        raise SystemExit(f"for every number one line, please: {EXACT}, {FORGIVEN} or {WRONG}")
    mine = dict(given)
    return mine, [n for n in key if mine[n] != key[n]["counts as"]]


def too_many(key, odd):
    return len(odd) > TOO_MANY[len(key)] or any(c > TOO_MANY_OF_A_KIND[len(key)] for c in collections.Counter(key[n]["task"] for n in odd).values())


def compare(folder):
    """The text for the page."""
    raw, labels = orders.of_audit(folder, KEY, LABELS)
    key = json.loads(raw)
    mine, odd = differing(key, labels)
    text = [f"Exactly what was asked, right only because something is forgiven (the right name first, or a colon), or wrong? The lead and the program say the same for {len(key) - len(odd)} of {len(key)} answers.", "", "| Kind | program | lead | answers |", "|---|---|---|---|",
            *(f"| {a} | {b} | {c} | {k} |" for (a, b, c), k in sorted(collections.Counter((r["task"], r["counts as"], mine[n]) for n, r in key.items()).items())), "",
            *(f"- {n}. {key[n]['size']}, {key[n]['line']}, {key[n]['list']}, {key[n]['id']}: program {key[n]['counts as']}, lead {mine[n]}: `{json.dumps(key[n]['text'], ensure_ascii=False)}`" for n in odd)]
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
    without = [s for x in rest if x.startswith("without=") for s in x[8:].split(",")]
    rest = [x for x in rest if not x.startswith("without=")]
    size, _, lines = rest[0].partition(":") if rest else ("", "", "")
    paths = [pathlib.Path(x) for x in rest]
    if what in ("register", "trial") and len(rest) == 3 and size in SIZES.values() and bool(lines) == (what == "trial") and not without:
        from .register import tokenizer
        tok = tokenizer(rest[-1], sizes.the_model(size))
        print(json.dumps(register(size, paths[1], tok) if what == "register" else trial(size, paths[1], tok, [int(n) for n in lines.split(",")]), indent=1, allow_nan=False))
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
