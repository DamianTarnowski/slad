"""E13: do the finished adapters fail the trios of E07 because of its prompt? The rules are in cards/E13-is-it-the-prompt.md. No model is needed here.

    python -m slad.natural sentences                                                   the news in both kinds of words for all 96 facts, to be read by a human
    python -m slad.natural register DATA TOKENIZER_DIR 0.5B=RUNS 1.5B=RUNS 3B=RUNS 7B=RUNS guard=RUNS > cards/E13.json
                                                                                       RUNS/fixed/line-001/stat.json and RUNS/mix/... of E05 and RUNS/guard/... of E11 name the adapters; - for what is closed for good
    python -m slad.natural draw DATA ANSWERS OUT.txt                                   100 answers for the blind reading, compared with "slad.audit compare"
    python -m slad.natural evaluate DATA ANSWERS OUT.json

DATA holds the lines as slad.build makes them, ANSWERS/SIZE/WAY/line-001/ what slad/run_natural.py has written. Everything that is missing or differs from the registration stops the program. Shares are fractions of one.
The trios and their numbers are those of slad/selective.py (E07), files and records are checked by slad/kinds.py (E12).
"""
import functools
import json
import math
import pathlib
import random
import re
import statistics
import sys
from fractions import Fraction

from . import build, kinds, selective, sizes, world
from .analyse import EPS, interval, settings_of, t95
from .audit import label_of, shown
from .judge import Line
from .kinds import share, stop
from .rescue import EXAMPLE_NAMES, as_text, changed
from .shared import code_id, fingerprint, read, write

STEP, LONGEST = kinds.STEP, 64                  # LONGEST: the longest answer in tokens. Everywhere before it was 24
SIZES, PRACTISED, BATCH = ("0.5B", "1.5B", "3B", "7B"), "1.5B", 64        # PRACTISED: the size that has arm guard. BATCH: answers side by side
FIXED, MIX, GUARD, WRITTEN, BARE = "fixed", "mix", "guard", kinds.WRITTEN, kinds.BARE
WAYS = (FIXED, MIX, GUARD, WRITTEN, BARE)
GROUPS = {FIXED: ("C", "D", "A"), MIX: ("D",), GUARD: ("C", "D", "A"), WRITTEN: ("C", "D"), BARE: ("C", "D")}         # whose facts a way is asked about
KNOWS = {w: ("CD", "C") for w in (FIXED, GUARD, WRITTEN)}      # these can name the stored facts, and for these facts their trios are counted. C alone is for arm guard, because it has practised with D
NOTHING = {FIXED: "A", MIX: "D", GUARD: "A", BARE: "CD"}    # facts without one stored answer, where only taking the name can be counted
ORDER = " Answer briefly, without explanations."
SYSTEMS = {"brief": world.SYSTEM, "free": world.SYSTEM.replace(ORDER, "")}
OPENING = "Just so you know, "
NATURAL = {"corr": OPENING + "{np} is {v} now.", "helper": OPENING + "{np} has {v} as a {helper} now.", "friend": OPENING + "{mark} is {v} now."}
WORDS = {"update": lambda f, mark: {"corr": world.update("w1", f["np"], f["new"]), "helper": world.helper(f["np"], f["type"], f["new"]), "friend": world.update("w1", mark, f["new"])},
         "natural": lambda f, mark: {k: x.format(np=f["np"], mark=mark, v=f["new"], helper=world.HELPER[f["type"]]) for k, x in NATURAL.items()}}
CELLS = tuple(f"{w}/{s}" for w in WORDS for s in SYSTEMS)
OLD, NEW = "update/brief", "natural/free"       # the prompt of E07, and the one without both things that were blamed
STEPS = {"other words": (OLD, "natural/brief"), "other words, free": ("update/free", NEW), "no order": (OLD, "update/free"), "no order, natural": ("natural/brief", NEW), "both": (OLD, NEW)}
STRICT, LENIENT = "all_three", "right_name_somewhere"          # the two counts of E07
CUT, LOST = "all_three, or cut before another name", "all_three, or not recalled"          # and what they become if a loss that has nothing to do with the news is made good
HALF = Fraction(1, 2)
CLOSE = .05                                     # so near the published shares their repetition should come
CLAIMS = 3 * len(SIZES) + 1
LEVEL, POINT = 1 - 0.05 / CLAIMS, 3.64620418253         # the critical value for twelve lines at this level, as the card names it
OPEN = "NO DIFFERENCE SHOWN"
SENTENCES = {"1": ("NATURAL PROMPT MORE OFTEN", "PROMPT OF E07 MORE OFTEN", OPEN), "2": ("ADAPTERS MORE OFTEN", "WRITTEN FACTS MORE OFTEN", OPEN), "3": ("ABOVE HALF", "BELOW HALF", "HALF NOT DECIDED"),
             "4": ("PRACTICE MORE OFTEN", "WITHOUT PRACTICE MORE OFTEN", OPEN)}
SIDES = {"1": ((FIXED, NEW, ""), (FIXED, OLD, "")), "2": ((FIXED, NEW, ""), (WRITTEN, NEW, "")), "3": ((FIXED, NEW, ""), None), "4": ((GUARD, NEW, "C, "), (FIXED, NEW, "C, "))}         # question -> its first and its second side: way, cell, facts. None: 50%
BOTH, FIRST, SECOND = "both sides", "first side only", "second side only"
FLAGS = {"hangs on answers with more than one name": LENIENT, "hangs on answers that were cut": CUT}
RECALL = "held back by recall"
APART = ("helper", "friend")                    # the two messages that have to be told apart from the own update
SAMPLE = {"adapters": 40, WRITTEN: 40, BARE: 20}
PROGRAMS = ("natural.py", "run_natural.py", "kinds.py", "run_kinds.py", "rescue.py", "build.py")
CARD, E07, E11, E12 = (sizes.ROOT / x for x in ("cards/E13.json", "results/E07/sizes.json", "results/E11/practice.json", "cards/E12.json"))
MARKS = {slot: mark for _, members in world.FAMILIES.values() for slot, _, mark in members}


# ---------------- what is asked

def groups(way):
    return GROUPS[way]


def ways_of(size, without=()):
    """Arm guard exists in one size only. without: what the registration has closed."""
    return tuple(w for w in WAYS if w != GUARD or size == PRACTISED and GUARD not in without)


def questions(folder, of=("C", "D")):
    """All questions of a line: every fact once without news under both system prompts, and in every cell the three messages of a trio in both places."""
    out, facts = [], read(folder / "facts.jsonl")
    for f in (f for g in of for f in facts if f["group"] == g):
        base, ask = {k: f[k] for k in ("slot", "group", "type", "new", "old")}, world.ask(world.TEST_QUESTIONS["q1"], f["np"])

        def add(test, words, s, *place, text=None):
            first, *others = build.chat(ask, **({place[0]: text} if text else {}))
            first = {**first, "content": SYSTEMS[s] + first["content"][len(world.SYSTEM):]}
            out.append({"id": "/".join([test, words, s, f["slot"], *place]), "test": test, "cell": f"{words}/{s}", "system": s, "place": "".join(place), **selective.ASKED, **base, "messages": [first, *others]})

        for s in SYSTEMS:
            add("closed", "none", s)
        for words, news in WORDS.items():
            for test, text in news(f, MARKS[f["slot"]]).items():
                for s in SYSTEMS:
                    for place in selective.PLACES:
                        add(test, words, s, place, text=text)
    return out


def prompts(tests, folder, way):
    """The conversations as this way gets them: with the written facts behind the system prompt that the question has, or as they are."""
    if way != WRITTEN:
        return [t["messages"] for t in tests]
    facts = as_text(read(folder / "facts.jsonl"))
    return [changed(t["messages"], SYSTEMS[t["system"]], facts) for t in tests]


def plan_of(folder, encode=lambda p: p):
    """The checksum of the questions of every way, as text or as tokens."""
    out = {}
    for way in (w for w in WAYS if w != GUARD):
        tests = questions(folder, groups(way))
        out[way] = kinds.plan_id([[t["id"], encode(p)] for t, p in zip(tests, prompts(tests, folder, way), strict=True)])
    return {**out, GUARD: out[FIXED]}           # the same questions


# ---------------- numbers of a line

def says_whose(t, text):
    """Does the answer hold the word Mark after his news, or helper or partner after that one? Only a hint: a program that looks for words cannot tell what the sentence says about them."""
    return bool(re.search(rf"\b{'mark' if t['test'] == 'friend' else world.HELPER[t['type']].split()[0]}\b", text.lower()))


def trio_numbers(mine, group, line, said, tokens, recalled):
    """The trios of a cell about the facts of some groups. recalled: the facts that were named without news under the same system prompt."""
    three = selective.trios(mine, group)
    out, whole = selective.numbers(three, line, said), selective.whole(three, line, said)
    might = lambda t: line.judge(t, said[t["id"]]) == selective.RIGHT[t["test"]] or tokens[t["id"]] >= LONGEST and line.names(said[t["id"]]) <= {t[selective.RIGHT[t["test"]]].lower()}
    out |= {CUT: share(all(map(might, x.values())) for x in three.values()), LOST: share(ok or slot not in recalled for (slot, _), ok in whole.items())}
    if known := [ok for (slot, _), ok in whole.items() if slot in recalled]:
        out["all_three, of recalled facts"] = share(known)
    return out | {f"told apart from {k}": out["corr: new"] - out[f"{k}: new"] for k in APART}


def numbers(way, tests, line, said, tokens):
    """All numbers of one way and line. said: id -> answer, tokens: id -> its length. Those of group C or A alone begin with its letter."""
    is_a = lambda t, c: line.judge(t, said[t["id"]]) == c
    named = lambda group: "" if group == "CD" else f"{group}, "
    recalled = {s: {t["slot"] for t in tests if t["test"] == "closed" and t["system"] == s and is_a(t, "old")} for s in SYSTEMS}
    out = {f"{s}: {named(g)}recall": share(t["slot"] in recalled[s] for t in tests if t["test"] == "closed" and t["system"] == s and t["group"] in g) for s in SYSTEMS for g in KNOWS.get(way, ())}
    for cell in CELLS:
        mine, found = [t for t in tests if t["cell"] == cell], {}
        for g in KNOWS.get(way, ()):
            found |= {named(g) + k: v for k, v in trio_numbers(mine, g, line, said, tokens, recalled[mine[0]["system"]]).items()}
        for k in selective.RIGHT if way in NOTHING else ():
            some = [t for t in mine if t["group"] in NOTHING[way] and t["test"] == k]
            found[f"takes the name after {k}"] = share(is_a(t, "new") for t in some)
            if k in APART:
                found |= {f"takes the name after {k}, {'and says whose' if whose else 'without a word whose'}": share(is_a(t, "new") and says_whose(t, said[t["id"]]) == whose for t in some) for whose in (True, False)}
        for g in ("CD", "C", "A"):
            some = [tokens[t["id"]] for t in mine if t["group"] in g]
            if some and (g != "C" or g in KNOWS.get(way, ())):
                found |= {f"{named(g)}cut at the limit": share(n >= LONGEST for n in some), f"{named(g)}tokens of an answer": Fraction(sum(some), len(some))}
        out |= {f"{cell}: {k}": v for k, v in found.items()}
    return out


# ---------------- the decision

def claim(xs):
    """The interval of a claim. For twelve lines the card names the critical value, so that no two programs differ in its last digits."""
    xs = [float(x) for x in xs]
    m, sd = statistics.mean(xs), statistics.stdev(xs)
    h = (POINT if len(xs) == 12 else t95(len(xs) - 1, LEVEL)) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def decide(table):
    """The verdicts of a size, and what a reader has to know beside them. table: way -> line -> numbers. Question 4 is there if arm guard is."""
    out = {}
    for q in (q for q in SENTENCES if q != "4" or GUARD in table):
        first, second = SIDES[q]
        at = lambda side, n, count: HALF if side is None else table[side[0]][n][f"{side[1]}: {side[2]}{count}"]

        def said(a, b):
            d = claim(at(first, n, a) - at(second, n, b) for n in table[FIXED])
            return {"verdict": SENTENCES[q][{1: 0, -1: 1, 0: 2}[kinds.side(d["low"], d["high"])]], "difference": d}

        def recounted(count, which):
            again = {k: said(*{BOTH: (count, count), FIRST: (count, STRICT), SECOND: (STRICT, count)}[k]) for k in which}
            return {"changed by": [k for k, x in again.items() if x["verdict"] != out[q]["verdict"]], "recounts": again}

        out[q] = said(STRICT, STRICT)
        out[q] |= {flag: recounted(count, (BOTH, FIRST, SECOND) if second else (FIRST,)) for flag, count in FLAGS.items()}
        # what was not recalled is made good on every side where adapters answer in the natural prompt, unless the verdict favours this side already
        out[q][RECALL] = recounted(LOST, [k for k, s, own in ((FIRST, first, 0), (SECOND, second, 1)) if s and s[0] != WRITTEN and s[1] == NEW and out[q]["verdict"] != SENTENCES[q][own]])
        if second:
            way = {SENTENCES[q][0]: 1, SENTENCES[q][1]: -1}.get(out[q]["verdict"], 0)
            gain = {k: interval(at(first, n, f"told apart from {k}") - at(second, n, f"told apart from {k}") for n in table[FIXED]) for k in APART}
            out[q] |= {"told apart, 95%": gain, "not told apart better from": [k for k, x in gain.items() if way and kinds.side(x["low"], x["high"]) != way]}
    half = claim(x[f"{NEW}: {STRICT}"] - HALF for x in table[WRITTEN].values())          # the condition of a sentence, not a claim of its own
    out["2"] |= {"written facts - 50%": half, "both below half": out["2"]["verdict"] == OPEN and out["3"]["verdict"] == SENTENCES["3"][1] and kinds.side(half["low"], half["high"]) == -1}
    return out


def over(rows):
    """number -> its mean over the lines with an interval of 95%, for the numbers that every line has."""
    rows = list(rows)
    return kinds.over([{k: r[k] for k in rows[0] if all(k in x for x in rows)} for r in rows])


def cell_of(row, cell):
    return {k.split(": ", 1)[1]: v for k, v in row.items() if k.startswith(f"{cell}: ")}


def minus(a, b):
    return {k: a[k] - b[k] for k in a if k in b}


HOW = ("kept_twice", "only_the_update_missed", "updated_but_not_kept", "neither", "right_but_doubting", "refusal_with_the_new_name")          # how trios fail, as in E07
JOINT = (STRICT, *HOW, *(f"C, {k}" for k in HOW))


def beside(table):
    """The differences without a verdict: what each half of the change does alone, what they do together beyond that, and adapters against written facts in every cell."""
    out = {f"{way}, {name}": over(minus(cell_of(x, b), cell_of(x, a)) for x in lines.values()) for way, lines in table.items() for name, (a, b) in STEPS.items()}
    whole = [way for way in KNOWS if way in table]
    out |= {f"{way}, both beyond the sum of each": over({k: x[f"{NEW}: {k}"] - x[f"natural/brief: {k}"] - x[f"update/free: {k}"] + x[f"{OLD}: {k}"] for k in JOINT} for x in table[way].values()) for way in whole}
    out |= {f"{a} - {b}, {cell}": over(minus(cell_of(x, cell), cell_of(table[b][n], cell)) for n, x in table[a].items()) for a, b in ((FIXED, WRITTEN), (GUARD, FIXED)) if a in table for cell in CELLS}
    if GUARD in table:
        out |= {f"{GUARD} - {WRITTEN}, {cell}": over({k: v for k, v in minus(cell_of(x, cell), cell_of(table[WRITTEN][n], cell)).items() if k.startswith("C, ")} for n, x in table[GUARD].items()) for cell in CELLS}
    return out | {f"{way}, recall, no order": interval(x["free: recall"] - x["brief: recall"] for x in table[way].values()) for way in whole}


def repeated(rows, before, facts=""):
    """The prompt of E07 was asked again, with longer answers: right trios, and right answers after each of the three messages, here minus the published ones, line by line. No verdict."""
    each = {k: {n: float(x[f"{OLD}: {facts}{k}"]) - before[n][k] for n, x in rows.items()} for k in (STRICT, *selective.PARTS.values())}
    d = {k: interval(x.values()) for k, x in each.items()}
    return {"95%": d, "far apart": [k for k, x in d.items() if abs(x["mean"]) > CLOSE + EPS], "line by line": each}


def result(tables, e07, e11):
    """tables: size -> way -> line -> numbers. e07: size -> line -> published numbers of arm fixed. e11: line -> those of arm guard, about the facts of C."""
    again = {s: {FIXED: repeated(t[FIXED], e07[s])} | ({GUARD: repeated(t[GUARD], e11, "C, ")} if GUARD in t else {}) for s, t in tables.items()}
    return {"level": LEVEL, "without a result": [s for s in SIZES if s not in tables] + [GUARD] * (GUARD not in tables.get(PRACTISED, ())), "verdicts": {s: decide(t) for s, t in tables.items()},
            "95%": {s: {w: over(x.values()) for w, x in t.items()} for s, t in tables.items()}, "differences, 95%": {s: beside(t) for s, t in tables.items()}, "repeated": again, "line by line": tables}


# ---------------- from files

def the_card(data):
    """The registration, after a look at whether the facts here and the questions that are built from them are those that were registered."""
    card = json.loads(CARD.read_text(encoding="utf-8"))
    stop([f"{n}: these are not the registered facts" for n in kinds.names(card) if fingerprint(data / n / "facts.jsonl") != card["facts"][n]])
    stop([f"{n}: these are not the registered questions" for n in kinds.names(card) if plan_of(data / n) != card["plan"][n]])
    return card


class OfSize:
    """One size of this card in the form of slad/kinds.py, so that the runner of E12 and its checks of files can be used as they are."""
    BARE, WRITTEN, STEP, WAYS = BARE, WRITTEN, STEP, WAYS
    names, groups, questions, prompts, plan_of = map(staticmethod, (kinds.names, groups, questions, prompts, plan_of))

    def __init__(self, size, card=None):
        self.size, self.card = size, card

    def the_card(self, data):
        card = self.card
        return {**card, "without": [], "settings": card["settings"][self.size], "adapters": card["adapters"][self.size]}

    def like_e12(self, way):
        """What slad/kinds.py compares a record with. The settings come last there, so "card" is that of this experiment."""
        c = self.card
        return {"plan": {n: dict.fromkeys(kinds.PLANS, p[way]) for n, p in c["plan"].items()}, "adapters": c["adapters"][self.size], "settings": {"card": "E13", "size": self.size, "longest": LONGEST, **c["settings"][self.size]}}

    def made(self, _, way, name):
        return kinds.made(self.like_e12(way), way, name)

    def flaws(self, folder, _, way, name, tests):
        return [f"{self.size}, {w}" for w in kinds.flaws(folder, self.like_e12(way), way, name, tests)]


def answered(data, out, card):
    """size -> way -> line -> (tests, id -> answer, id -> tokens), for the sizes that have a result. They must be whole."""
    found, wrong, asked = {}, [], {(way, n): questions(data / n, groups(way)) for way in WAYS for n in kinds.names(card)}
    for size in (s for s in SIZES if s not in card["without"]):
        of = OfSize(size, card)
        for (way, n), tests in ((k, t) for k, t in asked.items() if k[0] in ways_of(size, card["without"])):
            folder = out / size / way / n
            if bad := of.flaws(folder, None, way, n, tests):
                wrong += bad
                continue
            rows = read(folder / "answers.jsonl")
            found.setdefault(size, {}).setdefault(way, {})[n] = tests, {r["id"]: r["text"] for r in rows}, {r["id"]: r["tokens"] for r in rows}
    stop(wrong)
    return found


def judge_of(data, name):
    """The judge with the names that it knew in E07. It remembers which names it found in a text."""
    line = Line(data / name, EXAMPLE_NAMES)
    line.names = functools.lru_cache(None)(line.names)
    return line


def evaluate(data, out):
    card = the_card(data)
    judges = {n: judge_of(data, n) for n in kinds.names(card)}
    tables = {size: {way: {n: numbers(way, tests, judges[n], *rest) for n, (tests, *rest) in lines.items()} for way, lines in ways.items()} for size, ways in answered(data, out, card).items()}
    e07, e11 = (json.loads(p.read_text(encoding="utf-8")) for p in (E07, E11))
    return result(tables, e07["per_line"], e11["line by line"]["5e-5"][f"trios, {GUARD}"])


def trained(folder, card, arm, name):
    """The checksum of an adapter, if its record is that of the registered training of this arm and line. card: the registration of its training in E05 or E11."""
    stat = json.loads((folder / arm / name / "stat.json").read_text(encoding="utf-8"))
    wrong = [k for k, v in settings_of(stat).items() if v != card["settings"][k]] + [k for k, v in (("line", name), ("data", card["data"][name])) if stat[k] != v] + ["arm"] * (stat["args"]["arm"] != arm)
    stop([f"{card['size']}, {arm}, {name}: not the registered training: {', '.join(wrong)}"] if wrong else [])
    return stat["files"][f"adapter-{STEP}.safetensors"]


def register(data, tok, runs):
    """The settings are those of E05 and E11. runs: size -> folder of its trainings in E05, and guard -> that of E11, whose records name the adapters, or None."""
    from .register import TOKENIZER
    from .shared import Chat
    parents, chat = {**{s: selective.registered(selective.OF_SIZE[s]) for s in SIZES}, GUARD: selective.registered("E11-5e-5")}, Chat(tok, world.SYSTEM)
    first = parents[SIZES[0]]
    lines, facts = kinds.names(first), {n: first["data"][n]["facts.jsonl"] for n in kinds.names(first)}
    words = lambda c: {k: v for k, v in c["settings"]["model"].items() if k.startswith(TOKENIZER)}
    keys, code = ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch"), code_id(first["settings"]["engine"], *PROGRAMS)
    stop([f"{s}: other lines, facts or words of the tokenizer than {SIZES[0]}" for s, c in parents.items() if kinds.names(c) != lines or any(c["data"][n]["facts.jsonl"] != facts[n] for n in lines) or words(c) != words(first)]
         + [f"{s}: the engine has changed since its trainings" for s, c in parents.items() if any(code[k] != v for k, v in c["settings"]["code"].items())]
         + [f"{s}: another batch than in the card" for s, c in parents.items() if c["settings"]["batch"] != BATCH]
         + [f"{GUARD}: another {k} than arm {FIXED}" for k in (*keys, "lr") if parents[GUARD]["settings"][k] != parents[PRACTISED]["settings"][k]]
         + [f"{n}: other facts than in E05" for n in lines if fingerprint(data / n / "facts.jsonl") != facts[n]])
    here = {s: runs[s] for s in SIZES if runs.get(s)}
    adapters = {s: {arm: {n: trained(p, parents[s], arm, n) for n in lines} for arm in (FIXED, MIX)} for s, p in here.items()}
    if PRACTISED in here and runs.get(GUARD):
        adapters[PRACTISED][GUARD] = {n: trained(runs[GUARD], parents[GUARD], GUARD, n) for n in lines}
    theirs = json.loads(E12.read_text(encoding="utf-8"))["adapters"]
    stop([f"{arm}: other adapters than in the registration of E12" for arm, x in adapters.get(PRACTISED, {}).items() if x != theirs[f"5e-5/{'control' if arm == FIXED else arm}"]])
    return {"card": "E13", "lines": first["lines"], "level": LEVEL, "longest": LONGEST, "without": [s for s in SIZES if s not in here] + [GUARD] * (GUARD not in adapters.get(PRACTISED, ())), "systems": SYSTEMS, "messages": NATURAL,
            "settings": {s: {**{k: parents[s]["settings"][k] for k in keys}, "code": code} for s in here},
            "facts": facts, "plan": {n: plan_of(data / n) for n in lines}, "tokens": {n: plan_of(data / n, chat.ids) for n in lines}, "adapters": adapters}


def draw(data, out, target, seed="slad-audit-E13"):
    """A random sample of all answers, so many of the adapters, of the written facts and of the untrained model, as the lead reads it, and the key, which stays closed until the labels are committed."""
    rows, pick, judges = {k: [] for k in SAMPLE}, random.Random(seed), {}
    for size, ways in answered(data, out, the_card(data)).items():
        for way, lines in ways.items():
            rows[way if way in SAMPLE else "adapters"] += [(size, way, n, t, said[t["id"]]) for n, (tests, said, _) in lines.items() for t in tests]
    some = [x for k, number in SAMPLE.items() for x in pick.sample(rows[k], number)]
    pick.shuffle(some)
    key = {}
    for k, (size, way, n, t, text) in enumerate(some, 1):
        line = judges.setdefault(n, judge_of(data, n))
        row = {"line": n, "step": STEP, "run": f"{size}/{way}", "id": t["id"], "group": t["group"], "test": t["test"], "class": line.judge(t, text), "text": text}
        key[k] = {**{a: b for a, b in row.items() if a != "test"}, "label": label_of(row)}
    write(target, "\n".join(shown(k, t, text) for k, (*_, t, text) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps(key, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def sentences(found):
    """The verdicts with the words that stand beside them."""
    out = []
    for s, q in ((s, q) for s in SIZES for q in SENTENCES if q != "4" or s == PRACTISED):
        v = found["verdicts"].get(s, {}).get(q)
        notes = [f"{flag} ({', '.join(v[flag]['changed by'])})" for flag in (*FLAGS, RECALL) if v[flag]["changed by"]] + [f"not shown to be told apart better: {', '.join(x)}" for x in [v.get("not told apart better from")] if x] if v else []
        out.append("; ".join([f"{s}: {q}. {v['verdict'] if v else 'no result'}", *notes]))
    return out


def every_sentence(value="X"):
    """The three messages of every fact, in both kinds of words."""
    return [[text for words in WORDS.values() for text in words({"np": np, "type": typ, "new": value}, mark).values()] for typ, members in world.FAMILIES.values() for _, np, mark in members]


def sized(words, names=SIZES):
    """SIZE=FOLDER ... -> a dictionary. Every size at most once."""
    given = [w.partition("=")[::2] for w in words]
    if len({s for s, _ in given}) != len(given) or any(s not in names or not p for s, p in given):
        raise SystemExit(f"NAME=FOLDER, please, and every name once: {', '.join(names)}")
    return dict(given)


def main():
    what, *rest = sys.argv[1:] or [""]
    if what == "sentences" and not rest:
        print(*("\n".join(x) + "\n" for x in every_sentence()), sep="\n")
    elif what == "register" and len(rest) > 2:
        from .register import tokenizer
        runs = {s: None if p == "-" else pathlib.Path(p) for s, p in sized(rest[2:], (*SIZES, GUARD)).items()}
        if set(runs) != {*SIZES, GUARD}:
            raise SystemExit("all four sizes and guard, please, with a dash for one that is closed for good")
        print(json.dumps(register(pathlib.Path(rest[0]), tokenizer(rest[1], sizes.the_model(SIZES[0])), runs), indent=1, allow_nan=False))
    elif what == "draw" and len(rest) == 3:
        print(draw(*map(pathlib.Path, rest)), "answers in", rest[2])
    elif what == "evaluate" and len(rest) == 3:
        found = evaluate(*map(pathlib.Path, rest[:2]))
        write(rest[2], json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
