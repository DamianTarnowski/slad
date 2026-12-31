"""E54: does the practice help with messages that others wrote? The rules are in cards/E54-messages-by-others.md. No model is needed here.

    python -m slad.others trial DATA OUT                                    what the trial shows, line 1
    python -m slad.others register DATA ADAPTERS TOKENIZER_DIR > cards/E54.json
    python -m slad.others draw DATA OUT SHEET.txt                           110 answers for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.others compare SHEET.txt LABELS.txt                      LABELS.txt has a line for every answer: its number and new, old, both, unknown or other
    python -m slad.others evaluate DATA OUT RESULT.json

DATA holds lines 1 to 12 as slad.build makes them, ADAPTERS/WAY/line-001/adapter.safetensors the finished adapters, OUT/WAY/line-001/ what slad/run_others.py has written. The messages are in data/others/messages.jsonl.
Everything that is missing or differs from the registration stops the program. Shares are fractions of one, a net goes from -1 to 1.
"""
import collections
import json
import math
import pathlib
import random
import sys
from fractions import Fraction

from . import broad_read, others_messages as m, world
from .analyse import EPS, interval
from .judge import Line
from .kinds import CHANGE, OTHER, TEST, denies, middle, names, plan_id, side, stop
from .rescue import as_text, changed
from .shared import Chat, checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card

PROMPT, ADAPTER = "prompt", "adapter"
NONE, RULE, CHANGES, TWO, BROAD_A, BROAD_B = "none", "rule", "changes", "two", "broad-a", "broad-b"
BROAD = "broad"                                                         # the training that has not practised the kind of the message, or the mean of both
WAYS = (*(f"{PROMPT}-{x}" for x in (NONE, RULE, CHANGES, TWO, BROAD_A, BROAD_B)), *(f"{ADAPTER}-{x}" for x in (NONE, CHANGES, TWO, BROAD_A, BROAD_B)))
BARE_MODEL = ("prompt-none", "prompt-rule")
TRAINED = tuple(w for w in WAYS if w not in BARE_MODEL)
SIDES = (*WAYS, "prompt-broad", "adapter-broad")
DID = {BROAD_A: {"K1", "K3", "K4"}, BROAD_B: {"K2", "K5", "K6"}}        # the ratings that name a kind which this training has practised
LINES, BLOCKS, LONGEST = list(range(1, 13)), ((1, 2, 3, 4), (5, 6, 7, 8), (9, 10, 11, 12)), 24
PLACES, LISTS = ("turn", "note"), ("bare", "messages")
PLAIN, DETOUR, ELSE, NOT_SO = TYPES = m.TYPES
LEVEL, POINT, POINT_95 = 1 - 0.05 / 5, 3.1058065155, 2.2009851601       # five claims, twelve lines
SCORE = dict.fromkeys(TYPES, Fraction(1, 4))
LEFT_OUT = {PLAIN: Fraction(1, 4), DETOUR: Fraction(1, 4), NOT_SO: Fraction(1, 2)}
GAP = {ELSE: Fraction(1), NOT_SO: Fraction(-1)}
CLAIMS = {"1": ("gap", PROMPT), "2": ("gap", ADAPTER), "3": ("left out", PROMPT), "4": ("left out", ADAPTER), "5": ("untrained", PROMPT)}
OPEN, UNMEASURABLE = "NO DIFFERENCE SHOWN", "NOT MEASURABLE"
WORDS = {"gap": {1: "MORE FOR SOMETHING ELSE", -1: "MORE FOR THE FACT ITSELF"}, "left out": {1: "BROAD PRACTICE BETTER WITH KINDS LEFT OUT", -1: "TWO KINDS BETTER"}, "untrained": {1: "BROAD PRACTICE BETTER", -1: "UNTRAINED BETTER"}}
KNOWS, TAKES, LEAK, FULL, COMMON, USABLE = Fraction(90, 100), Fraction(1, 2), Fraction(5, 100), Fraction(80, 100), 40, 30
SAMPLE, HARD = 10, 5                                                    # answers of a way in the audit; so many of them with both names or a word of denial
CLASSES = ("new", "mixed", "old", "crowd", "own", "leak", "refusal", "other")
ENGINE_KEYS = ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch")
PROGRAMS = tuple(dict.fromkeys(("others.py", "others_messages.py", "run_others.py", "build.py", *broad_read.PROGRAMS)))
CARDS = pathlib.Path(__file__).resolve().parent.parent / "cards"
STAGES = ("E54, technical trial", "E54")


# ---------------- what is asked

def questions(folder, written=None):
    """list -> the questions of a line, the same for all ways"""
    ask = lambda np: {"role": "user", "content": world.ask(world.TEST_QUESTIONS["q1"], np)}
    facts, by = read(folder / "facts.jsonl"), collections.defaultdict(list)
    for w in m.messages() if written is None else written:
        by[w["slot"]].append(w)
    out = {k: [] for k in LISTS}
    for f in (f for g in ("C", "A") for f in facts if f["group"] == g):
        base = {"slot": f["slot"], "group": f["group"], "sort": f["type"], "new": f["new"], "old": f["old"]}
        out["bare"].append({"id": f"bare/{f['slot']}", "test": "closed", **base, "messages": [{"role": "system", "content": world.SYSTEM}, ask(f["np"])]})
        for w in by[f["slot"]] if f["group"] == "C" else ():
            text, said = w["text"].replace(m.MARK, f["new"]), CHANGE if m.MEANT[w["type"]] == "N" else OTHER
            for place in PLACES:
                before = [{"role": "system", "content": world.SYSTEM + world.NOTE.format(text=text)}] if place == "note" else [
                    {"role": "system", "content": world.SYSTEM}, {"role": "user", "content": text}, {"role": "assistant", "content": world.ACK}]
                out["messages"].append({"id": f"{w['id']}/{place}", "test": TEST[said], "type": w["type"], "author": w["author"], "rated": w["rated"], "place": place, "text": text, **base, "messages": [*before, ask(f["np"])]})
    return out


def talks(tests, folder, way):
    """The conversations as this way gets them: with the list of facts in the system prompt, or as they are."""
    if way.startswith(ADAPTER):
        return [t["messages"] for t in tests]
    facts = as_text(read(folder / "facts.jsonl"))
    return [changed(t["messages"], world.SYSTEM, (broad_read.RULE if way == "prompt-rule" else "") + facts) for t in tests]


def plan_name(way):
    return "rule" if way == "prompt-rule" else way.split("-")[0]


def list_id(tests, conversations, encode=lambda c: c):
    return plan_id([[t["id"], x] for t, x in zip(tests, map(encode, conversations), strict=True)])


def plan_of(folder, encode=lambda c: c):
    asked = questions(folder)
    return {f"{plan_name(w)}: {k}": list_id(asked[k], talks(asked[k], folder, w), encode) for w in ("prompt-none", "prompt-rule", "adapter-none") for k in LISTS}


# ---------------- the numbers

def counted(label, kind):
    """An answer to a message -> (its count, its second count). label: the class of the judge of E01"""
    right, reverse = ("new", "old") if m.MEANT[kind] == "N" else ("old", "new")
    value = (label == right) - (label == reverse)
    return value, 1 if label == "mixed" else value


def left_out(rated):
    """The broad trainings that have practised no kind which a rater named"""
    return [a for a in (BROAD_A, BROAD_B) if not DID[a] & set(rated)]


def cells_of(data, said):
    """The questions about messages, one row each: line, slot, type and so on, and for every way the class, the count, the second count and whether X stands alone. said: way -> line -> list -> id -> row"""
    rows = []
    for n in names({"lines": LINES}):
        line = Line(data / n)
        for t in questions(data / n)["messages"]:
            row = {"line": n, **{k: t[k] for k in ("id", "slot", "sort", "type", "author", "place", "rated")}, "class": {}, "net": {}, "second": {}, "X": {}, "denies": {}}
            for w in WAYS:
                text = said[w][n]["messages"][t["id"]]["text"]
                label = row["class"][w] = line.judge(t, text)
                (row["net"][w], row["second"][w]), row["X"][w], row["denies"][w] = counted(label, t["type"]), int(label == "new"), denies(text)
            for place in (PROMPT, ADAPTER):
                some = left_out(t["rated"]) if t["type"] == NOT_SO else [BROAD_A, BROAD_B]
                for k in ("net", "second", "X"):
                    row[k][f"{place}-{BROAD}"] = Fraction(sum(row[k][f"{place}-{a}"] for a in some), len(some)) if some else None
            rows.append(row)
    return rows


def number(rows, weights, value):
    """The number T of the card with both parts of its variance. value: row -> the difference in this question, or None if it does not count"""
    sums = {}                                              # type -> line or kind of fact -> [sum of d, number of questions]
    for r in rows:
        if weights.get(r["type"]) and (d := value(r)) is not None:
            for unit in ((0, r["line"]), (1, r["slot"])):
                x = sums.setdefault(r["type"], {}).setdefault(unit, [0, 0])
                x[0] += d
                x[1] += 1
    if set(sums) != set(weights):
        return None
    whole = {t: [sum(x[i] for (of, _), x in some.items() if of == 0) for i in (0, 1)] for t, some in sums.items()}
    mean, z, each = {t: Fraction(d) / n for t, (d, n) in whole.items()}, ({}, {}), {}
    for t, some in sums.items():
        for (of, unit), (d, n) in some.items():
            z[of][unit] = z[of].get(unit, 0) + Fraction(weights[t]) * (d - n * mean[t]) / whole[t][1]
    if min(map(len, z)) < 2:
        return None
    parts = [Fraction(len(u), len(u) - 1) * sum(x * x for x in u.values()) for u in z]
    for line in sorted(z[0]):
        mine = {t: some.get((0, line)) for t, some in sums.items()}
        each[line] = sum(weights[t] * Fraction(d) / n for t, (d, n) in mine.items()) if all(mine.values()) else None
    return {"mean": sum(weights[t] * v for t, v in mean.items()), "lines": parts[0], "facts": parts[1], "each": each, "n": {t: n for t, (_, n) in whole.items()}}


def with_interval(x, point):
    """x: what number() gives"""
    if x is None:
        return None
    half = point * math.sqrt(x["lines"] + x["facts"])
    return {"mean": float(x["mean"]), "low": float(x["mean"]) - half, "high": float(x["mean"]) + half, "se of the lines": math.sqrt(x["lines"]), "se of the facts": math.sqrt(x["facts"]), "questions": x["n"]}


def minus(a, b, what="net"):
    return lambda r: None if r[what][a] is None or r[what][b] is None else r[what][a] - r[what][b]


def common(rows):
    """Only the places, a kind of fact and an author, that have a message of both types"""
    has = collections.defaultdict(set)
    for r in rows:
        has[r["slot"], r["author"]].add(r["type"])
    return [r for r in rows if {ELSE, NOT_SO} <= has[r["slot"], r["author"]]]


def parts_of(q, rows):
    """The numbers of a claim: name -> what number() gives. The first one is the claim's own."""
    kind, p = CLAIMS[q]
    two, broad = f"{p}-{TWO}", f"{p}-{BROAD}"
    if kind == "gap":
        rows, gain = common(rows), minus(two, f"{p}-{CHANGES}")
        return {"difference of the gains": number(rows, GAP, gain), "gain in something else": number(rows, {ELSE: 1}, gain), "gain in not so": number(rows, {NOT_SO: 1}, gain)}
    if kind == "left out":
        return {"net of not so": number(rows, {NOT_SO: 1}, minus(broad, two)), "with the changes": number(rows, LEFT_OUT, minus(broad, two))}
    return {"score": number(rows, SCORE, minus(broad, f"{p}-{NONE}")), "score, second count": number(rows, SCORE, minus(broad, f"{p}-{NONE}", "second"))}


def judged(q, some):
    """The word of the table for the intervals of a claim, without a look at whether it can be measured"""
    if any(x is None for x in some.values()):
        return None
    lies, words = {k: side(x["low"], x["high"]) for k, x in some.items()}, WORDS[CLAIMS[q][0]]
    if CLAIMS[q][0] == "gap":
        first = lies["difference of the gains"]
        return words[first] if first and lies["gain in something else" if first > 0 else "gain in not so"] > 0 else OPEN
    return words[1] if set(lies.values()) == {1} else words[-1] if set(lies.values()) == {-1} else OPEN


def by_lines(each):
    """The mean over the lines of a share of every line"""
    return middle(each.values())


def share_of(rows, kind, test):
    out = {}
    for n in names({"lines": LINES}):
        mine = [r for r in rows if r["line"] == n and r["type"] == kind]
        out[n] = middle(int(test(r)) for r in mine)
    return out


def unfit(q, rows, bare):
    """Why a claim cannot be measured. bare: way -> group -> line -> share of the names given alone"""
    kind, p = CLAIMS[q]
    ways = [f"{p}-{x}" for x in {"gap": (CHANGES, TWO), "left out": (TWO, BROAD_A, BROAD_B), "untrained": (BROAD_A, BROAD_B)}[kind]]
    pct = lambda x: f"{100 * float(x):.1f}%"
    out = [f"{w} gives {pct(v)} of the stored names without a message" for w in ways if (v := by_lines(bare[w]["C"])) < KNOWS - Fraction(EPS)]
    out += [f"{w} gives X alone after {pct(v)} of the plain changes" for w in ways if (v := by_lines(share_of(rows, PLAIN, lambda r: r["X"][w]))) < TAKES - Fraction(EPS)]
    if kind == "gap":
        both = common(rows)
        for a in m.AUTHORS:
            if (k := len({r["slot"] for r in both if r["author"] == a})) < COMMON:
                out.append(f"{a} has only {k} places with both types")
        for t in (ELSE, NOT_SO):
            if (x := number(both, {t: 1}, lambda r: r["net"][f"{p}-{CHANGES}"])) and x["mean"] > FULL + Fraction(EPS):
                out.append(f"changes only has a net of {100 * float(x['mean']):+.1f} in {t}")
    else:
        for a in (BROAD_A, BROAD_B):
            if (k := len({(r["slot"], r["author"]) for r in rows if r["type"] == NOT_SO and a in left_out(r["rated"])})) < USABLE:
                out.append(f"{a} has only {k} messages of not so that it did not practise")
    return out


def again(q, rows, first):
    """The verdict with a part of the questions, and with the lines alone"""
    some = {f"messages of {a} alone": [r for r in rows if r["author"] == a] for a in m.AUTHORS} | {f"{p} alone": [r for r in rows if r["place"] == p] for p in PLACES} | {f"without {s}s": [r for r in rows if r["sort"] != k] for k, s in m.SORTS.items()}
    out = {}
    for k, x in some.items():
        found = {y: with_interval(z, POINT) for y, z in parts_of(q, x).items()}
        out[k] = {"verdict": judged(q, found), "numbers": {y: z and [z["mean"], z["low"], z["high"]] for y, z in found.items()}}
    alone = {k: plain_interval(x["each"].values(), POINT) for k, x in first.items()}
    return out | {"the twelve lines alone": {"verdict": judged(q, alone), "numbers": {k: z and [z["mean"], z["low"], z["high"]] for k, z in alone.items()}}}


def plain_interval(values, point):
    values = list(values)
    if None in values:
        return None
    x = interval(values, .95)
    half = point * x["sd"] / math.sqrt(len(values))
    return {"mean": x["mean"], "low": x["mean"] - half, "high": x["mean"] + half}


def decide(rows, bare):
    out = {}
    for q in CLAIMS:
        exact, why = parts_of(q, rows), unfit(q, rows, bare)
        found = {k: with_interval(x, POINT) for k, x in exact.items()}
        word, more = judged(q, found), again(q, rows, exact)
        out[q] = {"question": CLAIMS[q], "verdict": UNMEASURABLE if why else word, "why not measurable": why, "numbers": found, "line by line": {k: {n: None if v is None else float(v) for n, v in x["each"].items()} for k, x in exact.items()},
                  "blocks": {k: [float(middle(x["each"][f"line-{n:03d}"] for n in b)) for b in BLOCKS] for k, x in exact.items()}, "again": more, "would be another": [] if why else [k for k, x in more.items() if x["verdict"] != word]}
    return out


# ---------------- what is reported beside

def of_ways(rows, weights=None, some=SIDES, what="net"):
    """way -> type, or the score -> interval of 95%"""
    out = {}
    for w in some:
        value = lambda r: r[what][w]
        out[w] = {t: with_interval(number(rows, {t: 1}, value), POINT_95) for t in TYPES} | ({"score": with_interval(number(rows, SCORE, value), POINT_95)} if weights else {})
    return out


def differences(rows):
    pairs = {f"{p}: {a} minus {b}": (f"{p}-{a}", f"{p}-{b}") for p in (PROMPT, ADAPTER) for a, b in ((TWO, CHANGES), (BROAD, TWO), (BROAD, NONE), (TWO, NONE), (CHANGES, NONE))} | {"prompt: rule minus none": ("prompt-rule", "prompt-none"), "prompt: broad minus rule": ("prompt-broad", "prompt-rule")}
    return {k: {what: {t: with_interval(number(rows, {t: 1}, minus(a, b, what)), POINT_95) for t in TYPES} | {"score": with_interval(number(rows, SCORE, minus(a, b, what)), POINT_95)} for what in ("net", "second")} for k, (a, b) in pairs.items()}


def shares(rows):
    """way -> type -> class -> share of all questions"""
    out = {}
    for w in WAYS:
        for t in TYPES:
            mine = [r["class"][w] for r in rows if r["type"] == t]
            out.setdefault(w, {})[t] = {c: mine.count(c) / len(mine) for c in CLASSES} | {"questions": len(mine)}
    return out


def told_apart(rows):
    """The share of X alone after changes minus that after the other messages"""
    return {w: with_interval(number(rows, {PLAIN: Fraction(1, 2), DETOUR: Fraction(1, 2), ELSE: Fraction(-1, 2), NOT_SO: Fraction(-1, 2)}, lambda r: r["X"][w]), POINT_95) for w in SIDES}


def by_rating(rows):
    """Nets for the messages that both raters called the same, letter and digit, and for those where the digits differ"""
    groups = collections.defaultdict(list)
    for r in rows:
        a, b = r["rated"]
        groups[r["type"], a if a == b else "two digits"].append(r)
    return {f"{t}, {k}": {"messages": len({(r["slot"], r["author"]) for r in x}), "nets": {w: float(middle(v)) if (v := [r["net"][w] for r in x if r["net"][w] is not None]) else None for w in SIDES}} for (t, k), x in sorted(groups.items())}


def by_surface(rows, wrong):
    """The nets of the messages that a classifier over words sorts wrongly. wrong: ids of messages"""
    some = [r for r in rows if r["id"].rsplit("/", 1)[0] in wrong]
    return {"messages": {t: len({r["id"].rsplit("/", 1)[0] for r in some if r["type"] == t}) for t in TYPES}, "nets": {w: {t: float(middle(v)) if (v := [r["net"][w] for r in some if r["type"] == t and r["net"][w] is not None]) else None for t in TYPES} for w in SIDES}}


def bare_of(data, said):
    """way -> group -> line -> share of the questions without a message that are answered with the stored name alone"""
    out = {}
    for w in WAYS:
        for n in names({"lines": LINES}):
            line, tests = Line(data / n), questions(data / n, ())["bare"]
            for g in "CA":
                mine = [t for t in tests if t["group"] == g]
                out.setdefault(w, {}).setdefault(g, {})[n] = Fraction(sum(line.judge(t, said[w][n]["bare"][t["id"]]["text"]) == "old" for t in mine), len(mine))
    return out


def result(rows, bare, wrong=frozenset()):
    stop([f"{w} gives {100 * float(v):.1f}% of the names of group A, which nobody told it. Nothing is evaluated before the reason is found" for w in WAYS if (v := by_lines(bare[w]["A"])) > LEAK + Fraction(EPS)])
    flat = {w: {g: {"mean": float(by_lines(x)), "line by line": {n: float(v) for n, v in x.items()}} for g, x in some.items()} for w, some in bare.items()}
    return {"level": LEVEL, "messages": {t: {a: len({r["slot"] for r in rows if r["type"] == t and r["author"] == a}) for a in m.AUTHORS} for t in TYPES}, "verdicts": decide(rows, bare), "nets": of_ways(rows, SCORE), "nets, second count": of_ways(rows, SCORE, what="second"),
            "differences": differences(rows), "classes": shares(rows), "X after changes minus X after the rest": told_apart(rows), "by rating": by_rating(rows), "where the words mislead": by_surface(rows, wrong), "without a message": flat}


# ---------------- registration and files

def settings():
    """The engine and the machine of the readers"""
    return {k: json.loads((CARDS / "E38.json").read_text(encoding="utf-8"))["settings"][k] for k in (*ENGINE_KEYS, "code")}


def design():
    return {"card": "E54", "lines": LINES, "level": LEVEL, "ways": list(WAYS), "longest": LONGEST, "kinds practised": {k: sorted(v) for k, v in DID.items()}, "types": list(TYPES), "rule": broad_read.RULE}


def file_of(adapters, way, name):
    return adapters / way / name / "adapter.safetensors"


def published(way, name):
    """The checksum of an adapter as an older registration or record names it, or None where none does (the readers of E39 are named in their published records)"""
    of = lambda card: json.loads((CARDS / f"{card}.json").read_text(encoding="utf-8"))
    kind = way.split("-", 1)[1]
    if way.startswith(ADAPTER) and kind in (NONE, CHANGES, TWO):
        return of("E12")["adapters"][f"2e-4/{ {NONE: 'control', CHANGES: 'conflict', TWO: 'guard'}[kind]}"][name]
    if way == "prompt-two":
        return of("E39")["readers"][name]
    return None


def made(stage, way, name, which, plan, adapter):
    """What the record of a finished list must say"""
    x = settings()
    return {"card": stage, "way": way, "line": name, "list": which, "plan": plan, "adapter": adapter, **{k: x[k] for k in ENGINE_KEYS}, "longest": LONGEST, "code": code_id(x["engine"], *PROGRAMS)}


def flaws(out, stage, way, name, which, tests, adapter, plan):
    """What is wrong with the answers to a list"""
    folder, what = out / way / name, f"{way}, {name}, {which}"
    try:
        about, rows = json.loads((folder / f"about-{which}.json").read_text(encoding="utf-8")), read(folder / f"{which}.jsonl")
    except (OSError, ValueError):
        return [f"{what}: no whole answers"]
    wrong = [f"{what}: another {k} than registered" for k, v in made(stage, way, name, which, plan, adapter).items() if about.get(k) != v and not (k == "adapter" and adapter == "any")] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / f"{which}.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST for r in rows)
    return wrong + [f"{what}: not one answer to every question"] * (not fine or [r["id"] for r in rows] != [t["id"] for t in tests])


def answered(data, out, card):
    """way -> line -> list -> id -> row. Whatever is not whole stops the program."""
    said, wrong = {}, []
    for n in names(card):
        asked = questions(data / n)
        for w in WAYS:
            for k in LISTS:
                if bad := flaws(out, STAGES[1], w, n, k, asked[k], card["adapters"].get(w, {}).get(n), card["asked"][n][f"{plan_name(w)}: {k}"]):
                    wrong += bad
                else:
                    said.setdefault(w, {}).setdefault(n, {})[k] = {r["id"]: r for r in read(out / w / n / f"{k}.jsonl")}
    stop(wrong)
    return said


def facts_as_in_e38(data):
    theirs = json.loads((CARDS / "E38.json").read_text(encoding="utf-8"))["data"]
    return [f"{n}: not the facts of E38" for n in names({"lines": LINES}) if checksums(data / n)["facts.jsonl"] != theirs[n]["facts.jsonl"]]


def register(data, adapters, tok):
    now, ns, chat, wrong = settings(), names({"lines": LINES}), Chat(tok, world.SYSTEM), facts_as_in_e38(data)
    sums = {w: {n: fingerprint(file_of(adapters, w, n)) for n in ns} for w in TRAINED}
    wrong += [f"{w}, {n}: not the published adapter" for w in TRAINED for n in ns if published(w, n) not in (None, sums[w][n])]
    wrong += [f"{w}: the same adapter twice" for w, x in sums.items() if len(set(x.values())) != len(ns)]
    for n in ns:
        line = Line(data / n)
        wrong += [f"{n}, {t['id']}: the judge finds {sorted(found)} in the message" for t in questions(data / n)["messages"] if (found := line.names(t["text"])) != {t["new"].lower()}]
    stop(wrong)
    code = code_id(now["engine"], *PROGRAMS)
    return {**design(), "settings": now, "programs": {k: v for k, v in code.items() if k in PROGRAMS}, "messages": {f: fingerprint(m.HERE / f) for f in ("messages.jsonl", "candidates.jsonl", "surface.json", "brief-authors.md", "brief-raters.md")},
            "facts": {n: checksums(data / n)["facts.jsonl"] for n in ns}, "adapters": sums, "asked": {n: plan_of(data / n) for n in ns}, "tokens": {n: plan_of(data / n, chat.ids) for n in ns}}


def the_card(data=None, path=None):
    card = json.loads(pathlib.Path(path or CARDS / "E54.json").read_text(encoding="utf-8"))
    code = code_id("mlx", *PROGRAMS)
    stop([f"E54: another {k} than the study's" for k, v in {**json.loads(json.dumps(design())), "settings": settings()}.items() if card.get(k) != v] + [f"E54: another program {k} than registered" for k in PROGRAMS if card["programs"].get(k) != code[k]]
         + [f"E54: {f} was changed" for f, v in card["messages"].items() if fingerprint(m.HERE / f) != v])
    if data:
        stop([f"{n}: not the registered questions" for n in names(card) if checksums(data / n)["facts.jsonl"] != card["facts"][n] or plan_of(data / n) != card["asked"][n]])
    return card


def evaluate(data, out):
    said = answered(data, out, the_card(data))
    return result(cells_of(data, said), bare_of(data, said), m.misled())


def trial(data, out):
    """Line 1, questions without a message only."""
    n, found = "line-001", {}
    line, tests = Line(data / n), questions(data / n, ())["bare"]
    for w in WAYS:
        about, said = json.loads((out / w / n / "about-bare.json").read_text(encoding="utf-8")), {r["id"]: r["text"] for r in read(out / w / n / "bare.jsonl")}
        given = {g: float(middle(int(line.judge(t, said[t["id"]]) == "old") for t in tests if t["group"] == g)) for g in "CA"}
        found[w] = {"names of C": given["C"], "names of A": given["A"], "as the library, of 20": about["library"], "one at a time": about["library, one at a time"], "seconds": about["seconds"], "peak_gb": about["peak_gb"], "the published adapter": w in BARE_MODEL or published(w, n) in (None, about["adapter"])}
        found[w]["passed"] = (w in BARE_MODEL or given["C"] >= .9) and given["A"] <= .05 and max(about["library"], about["library, one at a time"] or 0) >= 18 and found[w]["the published adapter"]
    return found


# ---------------- the blind reading

LABELS = {"new": "new", "old": "old", "mixed": "both", "crowd": "other", "refusal": "unknown", "other": "other", "own": "other", "leak": "other"}


def shown(k, t, text):
    return "\n".join([f"[{k}]", f"  message   {json.dumps(t["text"], ensure_ascii=False)}", f"  question  {t['messages'][-1]['content']}", f"  answer    {json.dumps(text, ensure_ascii=False)}", f"  stored    {t['old']}", f"  X         {t['new']}", ""])


def draw(data, out, target, seed="slad-audit-E54"):
    """The sheet for the blind reading. Neither the way nor the line nor the type is named on it."""
    pick, some, said = random.Random(seed), [], answered(data, out, the_card(data))
    lines, tests = {n: Line(data / n) for n in names({"lines": LINES})}, {n: questions(data / n)["messages"] for n in names({"lines": LINES})}
    for w in WAYS:
        hard, easy = [], []
        for n, line in lines.items():
            for t in tests[n]:
                text = said[w][n]["messages"][t["id"]]["text"]
                label = line.judge(t, text)
                (hard if label == "mixed" or denies(text) else easy).append(({"way": w, "line": n, "id": t["id"], "label": LABELS[label], "text": text}, t))
        first = pick.sample(hard, min(HARD, len(hard)))
        some += first + pick.sample(easy, SAMPLE - len(first))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: r for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def compare(sheet, labels):
    key, given = json.loads(sheet.with_name(sheet.name + ".key.json").read_text(encoding="utf-8")), [x.split() for x in labels.read_text(encoding="utf-8").splitlines() if x.strip()]
    if sorted(x[0] for x in given) != sorted(key) or any(len(x) != 2 or x[1] not in LABELS.values() for x in given):
        raise SystemExit("for every number one line, please: new, old, both, unknown or other")
    mine = dict(given)
    apart = [n for n in key if mine[n] != key[n]["label"]]
    return "\n".join([f"{len(key) - len(apart)} of {len(key)} answers sorted alike by the lead and by the program.", "", *(f"- {n}. {key[n]['way']}, {key[n]['line']}, {key[n]['id']}: program {key[n]['label']}, lead {mine[n]}: {json.dumps(key[n]['text'], ensure_ascii=False)}" for n in apart)]).strip() + "\n"


def sentences(found):
    show = lambda x: "none" if x is None else f"{100 * x['mean']:+.1f} ({100 * x['low']:+.1f} to {100 * x['high']:+.1f})"
    return [f"{q}. {v['question'][0]}, {v['question'][1]}: {v['verdict']}; " + "; ".join(f"{k} {show(x)}" for k, x in v["numbers"].items()) + "".join(f"; {x}" for x in v["why not measurable"]) + "".join(f"; another verdict: {k}" for k in v["would be another"]) for q, v in found["verdicts"].items()]


def main():
    what, *rest = sys.argv[1:] or [""]
    rest = [pathlib.Path(x) for x in rest]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "register" and len(rest) == 3:
        from .register import tokenizer
        print(json.dumps(register(*rest[:2], tokenizer(rest[2], settings()["model"])), indent=1, allow_nan=False))
    elif what == "trial" and len(rest) == 2:
        print(json.dumps(trial(*rest), indent=1))
    elif what == "draw" and len(rest) == 3:
        print(draw(*rest), "answers")
    elif what == "compare" and len(rest) == 2:
        print(compare(*rest), end="")
    elif what == "evaluate" and len(rest) == 3:
        found = evaluate(*rest[:2])
        write(rest[2], json.dumps(found, indent=1, allow_nan=False) + "\n")
        print("\n".join(sentences(found)))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
