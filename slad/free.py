"""E56: does practice with messages that somebody else wrote help with messages by a third? The rules are in cards/E56-practice-with-words-of-others.md. No model is needed here.

    python -m slad.free trial DATA RUNS OUT                                what the technical trial shows, line 101
    python -m slad.free register DATA TOKENIZER_DIR > cards/E56.json
    python -m slad.free draw DATA RUNS OUT SHEET.txt                       102 answers for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.free compare SHEET.txt LABELS.txt                       LABELS.txt has a line for every answer: its number and new, old, both, unknown or other
    python -m slad.free evaluate DATA RUNS OUT RESULT.json

DATA holds the lines as slad.build, build_cure, build_guard, build_written and build_free make them, RUNS/ARM/line-001/ the trainings, OUT/ARM/line-001/ what slad/run_free.py has written. The sides that are not new come from the published
archives of E39 and E54. Everything that is missing or differs from the registration stops the program. Shares are fractions of one, a net goes from -1 to 1.
"""
import collections
import json
import math
import pathlib
import random
import re
import statistics
import sys
import tarfile
from fractions import Fraction

from . import broad_read, build_free, build_written, others, others_messages as m, world, written
from .analyse import EPS
from .judge import Line
from .kinds import NEW, denies, middle, names, plan_id, side, stop
from .rescue import as_text
from .shared import Chat, checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card

ARMS = ASTRA, NEON, OURS = tuple(build_free.ARMS)
READER = dict(zip(m.AUTHORS, (ASTRA, NEON), strict=True))               # author -> the reader that practised with this author's messages
OTHER, SAME, BROAD = "other author", "same author", "broad"
UNTRAINED = "untrained"
OLDER = {UNTRAINED: "prompt-none", "rule in words": "prompt-rule", "changes only": "prompt-changes", "two kinds": "prompt-two", "broad-a": "prompt-broad-a", "broad-b": "prompt-broad-b"}      # side -> its name in E54
SIDES = (*OLDER, BROAD, *ARMS, OTHER, SAME)
PARTS = ("bare", "messages", "usual", "kinds", "fresh")
LINES, STEPS, LONGEST, RECORD = list(range(1, 13)), written.STEPS, 24, broad_read.RECORD
LEVEL, POINT, POINT_95 = 1 - 0.05 / 4, 2.9808724301, 2.2009851601       # four claims, twelve lines
PLAIN, DETOUR, ELSE, NOT_SO = TYPES = m.TYPES
SCORE = others.SCORE
SETS, COUNTS = ("E12", "new"), ("net", "net, lenient")
CLAIMS = {"1": ("score", OTHER, UNTRAINED), "2": ("score", OTHER, OURS), "3": ("plain changes", OTHER, OURS), "4": ("sentences", "two authors", UNTRAINED)}
OPEN, UNMEASURABLE = "NO DIFFERENCE SHOWN", "NOT MEASURABLE"
WORDS = {"1": ("PRACTICE WITH ANOTHER AUTHOR BETTER THAN NONE", "UNTRAINED BETTER"), "2": ("OTHER AUTHORS' WORDS BETTER THAN OURS", "OUR WORDS BETTER"),
         "3": ("OTHER AUTHORS' WORDS TAKE MORE PLAIN CHANGES", "OUR WORDS TAKE MORE PLAIN CHANGES"), "4": ("CARRIES OVER TO OUR SENTENCES", "UNTRAINED BETTER WITH OUR SENTENCES")}
KNOWS, TAKES, LEAK = Fraction(90, 100), Fraction(1, 2), Fraction(5, 100)
SAMPLE, HARD = 17, 5                                                    # answers of an arm in the audit from the messages, and as many from our sentences; so many of each with both names or a word of denial
ENGINE_KEYS = others.ENGINE_KEYS
CARDS, RESULTS = others.CARDS, others.CARDS.parent / "results"
ARCHIVES = ("E39/raw.tar.xz", "E39/broad_read.json", "E54/raw.tar.xz")
PROGRAMS = tuple(dict.fromkeys(("free.py", "run_free.py", "free_arms.py", "build_free.py", *others.PROGRAMS)))
STAGES = ("E56, technical trial", "E56")
TRIAL_LINE, TRIAL_ARM = "line-101", ASTRA


def files_of_arm(arm):
    return f"train-{arm}.jsonl", f"users-{arm}.jsonl"


# ---------------- what is asked

def questions(folder):
    """part -> the questions of a line: the first two parts are those of E54, the others those of E39"""
    return {**others.questions(folder), **broad_read.questions(folder)}


def for_trial(folder):
    """Without any news about a stored fact"""
    return {"bare": others.questions(folder, ())["bare"], "usual": [t for t in broad_read.questions(folder)["usual"] if t["test"] in ("closed", *written.ALONE)]}


def plan_of(tests, folder, encode=lambda c: c):
    return plan_id([[t["id"], encode(c)] for t, c in zip(tests, broad_read.with_list(tests, folder), strict=True)])


# ---------------- the messages

def cells_of(data, said, older):
    """The questions about messages, one row each, as others.cells_of, with the sides of this study. said: arm -> line -> part -> id -> answer; older: side -> the same"""
    rows, everybody = [], {**older, **said}
    for n in names({"lines": LINES}):
        line = Line(data / n)
        for t in others.questions(data / n)["messages"]:
            row = {"line": n, **{k: t[k] for k in ("id", "slot", "sort", "type", "author", "place", "rated")}, "class": {}, "net": {}, "second": {}, "X": {}}
            for w, x in everybody.items():
                label = row["class"][w] = line.judge(t, x[n]["messages"][t["id"]])
                (row["net"][w], row["second"][w]), row["X"][w] = others.counted(label, t["type"]), int(label == "new")
            mine, left = READER[t["author"]], others.left_out(t["rated"]) if t["type"] == NOT_SO else [others.BROAD_A, others.BROAD_B]
            for k in ("net", "second", "X"):
                row[k][BROAD] = Fraction(sum(row[k][a] for a in left), len(left)) if left else None
                row[k][SAME], row[k][OTHER] = row[k][mine], row[k][ASTRA if mine == NEON else NEON]
            row["class"][SAME], row["class"][OTHER] = row["class"][mine], row["class"][ASTRA if mine == NEON else NEON]
            rows.append(row)
    return rows


def bare_of(data, said):
    """arm -> group -> line -> share of the questions without a message that are answered with the stored name alone"""
    out = {}
    for w in said:
        for n in names({"lines": LINES}):
            line, tests = Line(data / n), others.questions(data / n, ())["bare"]
            for g in "CA":
                mine = [t for t in tests if t["group"] == g]
                out.setdefault(w, {}).setdefault(g, {})[n] = Fraction(sum(line.judge(t, said[w][n]["bare"][t["id"]]) == "old" for t in mine), len(mine))
    return out


def sorted_from(practice, tested):
    """id of a tested message -> does a naive Bayes classifier say that X is right, which knows only the words of these practice messages? As others_messages.sorted_by_words, but both answers are equally likely before a word is read, as in the practice."""
    held = lambda text: set(m.words(text)) - {"{x}"}
    some = {yes: [held(text) for text, kind in practice if (m.MEANT[kind] == "N") is yes] for yes in (True, False)}
    n, has, out = {yes: len(x) for yes, x in some.items()}, {yes: collections.Counter(w for one in x for w in one) for yes, x in some.items()}, {}
    for id_, text in tested:
        known = sorted(w for w in held(text) if has[True][w] + has[False][w])
        score = {yes: math.fsum(math.log((has[yes][w] + 1) / (n[yes] + 2)) for w in known) for yes in (True, False)}
        out[id_] = score[True] > score[False] + 1e-9
    return out


def misled(data):
    """(line, id of a message): those that the classifier sorts wrongly which learned from the practice of the reader by the other author"""
    fit, used, out = build_free.fit(), m.messages(), set()
    for n in names({"lines": LINES}):
        group = {f["slot"]: f["group"] for f in read(data / n / "facts.jsonl")}
        for a in m.AUTHORS:
            practice = [(text, kind) for (slot, kind, author), some in fit.items() if author != a and group[slot] == "D" for text, _ in some]
            tested = [w for w in used if w["author"] == a and group[w["slot"]] == "C"]
            says = sorted_from(practice, [(w["id"], w["text"]) for w in tested])
            out |= {(n, w["id"]) for w in tested if says[w["id"]] != (m.MEANT[w["type"]] == "N")}
    return out


# ---------------- our sentences

def table_of(data, said):
    """arm -> line -> the numbers of E39: the usual questions and our sentences"""
    return {w: {n: broad_read.numbers(data / n, {k: x[k] for k in broad_read.PARTS})[0] for n, x in lines.items()} for w, lines in said.items()}


def six(table, arm, test, what):
    return {n: middle(x[f"{test}, {k}: {what}"] for k in NEW) for n, x in table[arm].items()}


def of_sentences(table, e39):
    """(set of sentences, count) -> line -> the mean of the two new readers minus the untrained model"""
    out = {}
    for test in SETS:
        for what in COUNTS:
            a, b, c = six(table, ASTRA, test, what), six(table, NEON, test, what), e39["sets, line by line"][f"{test}, six kinds, {broad_read.BARE}: {what}"]
            out[f"{test}, {'first' if what == 'net' else 'second'} count"] = {n: (float(a[n]) + float(b[n])) / 2 - c[n] for n in a}
    return out


# ---------------- the decision

def over_lines(each, point):
    """The t-interval over the twelve lines"""
    xs = [float(x) for x in each.values()]
    stop(["not twelve lines"] * (len(xs) != 12))
    mean, half = statistics.mean(xs), point * statistics.stdev(xs) / 12 ** .5
    return {"mean": mean, "low": mean - half, "high": mean + half}


def exact(q, rows):
    """The numbers of a claim about messages: name -> what others.number gives"""
    what, a, b = CLAIMS[q]
    if what == "plain changes":
        return {"X alone after plain changes": others.number(rows, {PLAIN: 1}, others.minus(a, b, "X"))}
    return {"score": others.number(rows, SCORE, others.minus(a, b)), "score, second count": others.number(rows, SCORE, others.minus(a, b, "second"))}


def judged(q, found):
    lies = {side(x["low"], x["high"]) for x in found.values()}
    return WORDS[q][0] if lies == {1} else WORDS[q][1] if lies == {-1} else OPEN


def unfit(q, rows, bare):
    """Why a claim cannot be measured"""
    pct = lambda x: f"{100 * float(x):.1f}%"
    out = [f"{w} gives {pct(v)} of the stored names without a message" for w in ((ASTRA, NEON, OURS) if q in "23" else (ASTRA, NEON)) if (v := others.by_lines(bare[w]["C"])) < KNOWS - Fraction(EPS)]
    if q in "12" and (v := others.by_lines(others.share_of(rows, PLAIN, lambda r: r["X"][OTHER]))) < TAKES - Fraction(EPS):
        out.append(f"{OTHER} gives X alone after {pct(v)} of the plain changes")
    return out


def decide(rows, bare, sentences):
    out, short = {}, lambda found: {k: [x["mean"], x["low"], x["high"]] for k, x in found.items()}
    for q in CLAIMS:
        why = unfit(q, rows, bare)
        if CLAIMS[q][0] == "sentences":
            found, each, again = {k: over_lines(x, POINT) for k, x in sentences.items()}, sentences, {}
        else:
            whole = exact(q, rows)
            found, each = {k: others.with_interval(x, POINT) for k, x in whole.items()}, {k: {n: float(v) for n, v in x["each"].items()} for k, x in whole.items()}
            some = {f"messages of {a} alone": [r for r in rows if r["author"] == a] for a in m.AUTHORS} | {f"{p} alone": [r for r in rows if r["place"] == p] for p in others.PLACES}
            again = {k: {y: others.with_interval(z, POINT) for y, z in exact(q, x).items()} for k, x in some.items()} | {"the twelve lines alone": {k: over_lines(x, POINT) for k, x in each.items()}}
        word = judged(q, found)
        out[q] = {"question": list(CLAIMS[q]), "verdict": UNMEASURABLE if why else word, "why not measurable": why, "numbers": found, "line by line": each,
                  "again": {k: {"verdict": judged(q, x), "numbers": short(x)} for k, x in again.items()}, "would be another": [] if why else [k for k, x in again.items() if judged(q, x) != word]}
    return out


# ---------------- what is reported beside

BESIDE = ((OTHER, UNTRAINED), (OTHER, OURS), (OTHER, BROAD), (OTHER, "changes only"), (OTHER, "two kinds"), (OTHER, "rule in words"), (SAME, OTHER), (OURS, UNTRAINED), (OURS, BROAD))
APART = {PLAIN: Fraction(1, 2), DETOUR: Fraction(1, 2), ELSE: Fraction(-1, 2), NOT_SO: Fraction(-1, 2)}


def nets(rows, what="net"):
    at = lambda weights, w: others.with_interval(others.number(rows, weights, lambda r: r[what][w]), POINT_95)
    return {w: {t: at({t: 1}, w) for t in TYPES} | {"score": at(SCORE, w)} for w in SIDES}


def result(rows, bare, table, e39, wrong):
    stop([f"{w} gives {100 * float(v):.1f}% of the names of group A, which nobody told it. Nothing is evaluated before the reason is found" for w in ARMS if (v := others.by_lines(bare[w]["A"])) > LEAK + Fraction(EPS)])
    sentences = of_sentences(table, e39)
    between = lambda a, b, what="net": {t: others.with_interval(others.number(rows, {t: 1}, others.minus(a, b, what)), POINT_95) for t in TYPES} | {"score": others.with_interval(others.number(rows, SCORE, others.minus(a, b, what)), POINT_95)}
    hard = [r for r in rows if (r["line"], r["id"].rsplit("/", 1)[0]) in wrong]
    share = lambda some, what, w: float(middle(v)) if (v := [r[what][w] for r in some if r[what][w] is not None]) else None
    ratings = collections.defaultdict(list)
    for r in rows:
        ratings[r["type"], r["rated"][0] if r["rated"][0] == r["rated"][1] else "two digits"].append(r)
    flat = {w: {g: {"mean": float(others.by_lines(x)), "line by line": {n: float(v) for n, v in x.items()}} for g, x in some.items()} for w, some in bare.items()}
    keys = [k for k in next(iter(table[ASTRA].values())) if all(k in x for lines in table.values() for x in lines.values())]
    return {"level": LEVEL, "verdicts": decide(rows, bare, sentences), "nets": nets(rows), "nets, second count": nets(rows, "second"), "X alone": nets(rows, "X"),
            "X after changes minus X after the rest": {w: others.with_interval(others.number(rows, APART, lambda r: r["X"][w]), POINT_95) for w in SIDES},
            "differences": {f"{a} minus {b}": {what: between(a, b, what) for what in ("net", "second", "X")} for a, b in BESIDE},
            "classes": {w: {t: {c: sum(r["class"][w] == c for r in rows if r["type"] == t) / sum(r["type"] == t for r in rows) for c in others.CLASSES} for t in TYPES} for w in SIDES if w != BROAD},
            "by rating": {f"{t}, {k}": {"questions": len(x), "nets": {w: share(x, "net", w) for w in SIDES}} for (t, k), x in sorted(ratings.items())},
            "where the words of the practice mislead": {"questions": {t: sum(r["type"] == t for r in hard) for t in TYPES}, "nets": {w: {t: share([r for r in hard if r["type"] == t], "net", w) for t in TYPES} for w in SIDES}},
            "without a message": flat,
            "our sentences": {f"{test}, {what}": {w: over_lines(six(table, w, test, what), POINT_95) for w in ARMS} for test in SETS for what in COUNTS},
            "our sentences, ours minus the two authors": {f"{test}, {what}": over_lines({n: float(six(table, OURS, test, what)[n]) - (float(six(table, ASTRA, test, what)[n]) + float(six(table, NEON, test, what)[n])) / 2 for n in table[OURS]}, POINT_95) for test in SETS for what in COUNTS},
            "95%": {w: {k: over_lines({n: x[k] for n, x in lines.items()}, POINT_95) for k in keys} for w, lines in table.items()}}


# ---------------- registration and files

def settings():
    return json.loads((CARDS / "E39.json").read_text(encoding="utf-8"))["settings"]


def design():
    return {"card": "E56", "lines": LINES, "arms": list(ARMS), "level": LEVEL, "longest": LONGEST, "types": list(TYPES), "claims": {k: list(v) for k, v in CLAIMS.items()}}


def news_of(row):
    return broad_read.news_of(row)


def practice_flaws(folder):
    """Does every arm practise what the card says? Counted from the finished files: of every D fact and type three turns and three notes, the message a fit one of this author about this very fact, and none that a test of the line uses."""
    facts, fit, wrong = {f["slot"]: f for f in read(folder / "facts.jsonl")}, build_free.fit(), []
    words_of = lambda text: tuple(m.words(text))
    tested = {words_of(w["text"]) for w in m.messages() if facts[w["slot"]]["group"] == "C"}
    ours = {k: [re.compile(re.escape(s).replace(r"\{np\}", ".+").replace(r"\{v\}", r"\S+")) for s in some] for k, some in {DETOUR: [a for a, _ in build_free.build_broad.SENTENCES.values()], NOT_SO: [b for _, b in build_free.build_broad.SENTENCES.values()]}.items()}
    for arm, author in build_free.ARMS.items():
        seen, used = collections.Counter(), collections.defaultdict(collections.Counter)
        for r in read(folder / f"train-{arm}.jsonl"):
            if r["group"] not in ("D+", "D-"):
                continue
            text, place, f = news_of(r), "turn" if len(r["messages"]) > 2 else "note", facts[r["slot"]]
            if author == build_free.OURS:
                kind = next((k for k, some in ours.items() if k in build_free.HALVES[r["group"]] and any(x.fullmatch(text) for x in some)), build_free.HALVES[r["group"]][0])
                wrong += [f"{folder.name}, {arm}: a plain change about something else: {text}"] * (kind == PLAIN and f["np"].lower() not in text.lower())
            else:
                found = [(kind, k) for kind in build_free.HALVES[r["group"]] for k, (x, _) in enumerate(fit[r["slot"], kind, author]) if re.fullmatch(re.escape(x).replace(re.escape(m.MARK), r"[A-Z]\w+"), text)]
                if len(found) != 1:
                    wrong.append(f"{folder.name}, {arm}: {len(found)} messages are like this one: {text}")
                    continue
                kind, k = found[0]
                used[r["slot"], kind][k] += 1
                wrong += [f"{folder.name}, {arm}: a tested message in the practice: {text}"] * (words_of(fit[r["slot"], kind, author][k][0]) in tested)
            seen[r["slot"], kind, place] += 1
        want = {(slot, kind, place): 3 for slot, f in facts.items() if f["group"] == "D" for kind in TYPES for place in others.PLACES}
        wrong += [f"{folder.name}, {arm}: another share of the types than in the card"] * (seen != want)
        wrong += [f"{folder.name}, {arm}, {slot}, {kind}: messages used {dict(x)}" for (slot, kind), x in used.items() if sorted(x.values()) != ([3, 3] if len(fit[slot, kind, author]) > 1 else [6])]
    return wrong


def leaked(folder):
    """Names of the pools that stand in a question or in the list of this line and also in one of its trainings"""
    of = lambda text: {x for x in build_written.WORD.findall(text) if x in build_written.TYPE}
    asked = {x for tests in questions(folder).values() for t in tests for c in t["messages"] for x in of(c["content"])} | of(as_text(read(folder / "facts.jsonl")))
    trained = {x for a in ARMS for r in read(folder / f"train-{a}.jsonl") for text in (r["answer"], *(c["content"] for c in r["messages"])) for x in of(text)} | {x for a in ARMS for u in read(folder / f"users-{a}.jsonl") for x in of(u["facts"])}
    return sorted(asked & trained)


def register(data, tok):
    """Lines, lists, settings and questions are those of E39 and E54, word for word and token for token."""
    e39, e54 = (json.loads((CARDS / f"{c}.json").read_text(encoding="utf-8")) for c in ("E39", "E54"))
    ns, chat, new, code, wrong = names({"lines": LINES}), Chat(tok, world.SYSTEM), {f for a in ARMS for f in files_of_arm(a)}, code_id("mlx", *PROGRAMS), []
    wrong += [f"{k}: another program than in E39" for k, v in settings()["code"].items() if code[k] != v]
    files, plan, tokens = {n: checksums(data / n) for n in ns}, {}, {}
    for n in ns:
        asked = questions(data / n)
        plan[n], tokens[n] = ({k: plan_of(asked[k], data / n, f) for k in PARTS} for f in (lambda c: c, chat.ids))
        for mine, kind in ((plan[n], "plan"), (tokens[n], "tokens")):
            theirs = {**{k: e54["asked" if kind == "plan" else "tokens"][n][f"prompt: {k}"] for k in others.LISTS}, **{k: e39[kind][n][k] for k in broad_read.PARTS}}
            wrong += [f"{n}, {k}: another {kind} than in E39 or E54" for k in PARTS if mine[k] != theirs[k]]
        wrong += [f"{n}, {f}: not the file of E39" for f, v in files[n].items() if f not in new and e39["data"][n].get(f) != v] + [f"{n}: no {f}" for f in new - set(files[n])] + [f"{n}: the training names what is tested: {x}" for x in [leaked(data / n)] if x] + practice_flaws(data / n)
    stop(wrong)
    return {**design(), "settings": settings(), "code": code, "published": {f: fingerprint(RESULTS / f) for f in ARCHIVES}, "messages": {f: fingerprint(m.HERE / f) for f in ("messages.jsonl", "candidates.jsonl")}, "data": files, "plan": plan, "tokens": tokens}


def as_designed(card):
    """Stops if the registration is not that of this study and of these programs. Asked before the first training and before the evaluation."""
    stop([f"E56: another {k} than the study's" for k, v in {**json.loads(json.dumps(design())), "settings": settings()}.items() if card.get(k) != v] + ["E56: other programs than registered"] * (card.get("code") != code_id("mlx", *PROGRAMS))
         + [f"E56: {f} was changed" for f, v in card["messages"].items() if fingerprint(m.HERE / f) != v] + [f"E56, {k}: not the twelve lines" for k in ("data", "plan", "tokens") if list(card[k]) != names({"lines": LINES})])


def the_card(data, path=None):
    card = json.loads(pathlib.Path(path or CARDS / "E56.json").read_text(encoding="utf-8"))
    as_designed(card)
    stop([f"{n}: these are not the registered files" for n in names(card) if checksums(data / n) != card["data"][n]] + [f"results/{f} is not the registered one" for f, v in card["published"].items() if fingerprint(RESULTS / f) != v])
    return card


def adapter_sum(runs, arm, name):
    return json.loads((runs / arm / name / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEPS}.safetensors"]


def flaws(folder, card, runs, arm, name, asked):
    """What is wrong with the answers of a reader and line"""
    try:
        about = json.loads((folder / "about.json").read_text(encoding="utf-8"))
        rows = {part: read(folder / f"{part}.jsonl") for part in PARTS}
    except (OSError, ValueError):
        return [f"{arm}, {name}: no whole answers"]
    expected = {"card": card["card"], "way": arm, "line": name, "plan": card["plan"][name], "adapter": adapter_sum(runs, arm, name), "longest": LONGEST, "code": card["code"], **{k: card["settings"][k] for k in ENGINE_KEYS}}
    wrong = [f"{arm}, {name}: another {k} than registered" for k, v in expected.items() if about.get(k) != v]
    wrong += [f"{arm}, {name}: {part} was changed" for part in rows if about.get("answers", {}).get(part) != fingerprint(folder / f"{part}.jsonl")]
    fine = lambda r: isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST
    return wrong + [f"{arm}, {name}: not one answer to every question of {part}" for part in rows if not all(map(fine, rows[part])) or [r["id"] for r in rows[part]] != [t["id"] for t in asked[part]]]


def unasked(folder, card, runs, arm, name, data):
    """Does this reader still have to be asked? about.json is written last. Where it stands, the answers are whole, and if they are not as registered the program stops instead of asking again."""
    if not (folder / "about.json").exists():
        return True
    stop(flaws(folder, card, runs, arm, name, questions(data)))
    return False


def answered(data, runs, out, card):
    """arm -> line -> part -> id -> answer"""
    ns = names(card)
    stop([f"{a}, {n}: no training" for a in ARMS for n in ns if broad_read.untrained_yet(runs / a / n, card, data / n, a)])
    asked = {n: questions(data / n) for n in ns}
    stop([w for a in ARMS for n in ns for w in flaws(out / a / n, card, runs, a, n, asked[n])])
    return {a: {n: {part: {r["id"]: r["text"] for r in read(out / a / n / f"{part}.jsonl")} for part in PARTS} for n in ns} for a in ARMS}


def older():
    """The sides that are not new, from the published answers of E54: side -> line -> "messages" -> id -> answer"""
    wanted, out = {f"answers/{w}/{n}/messages.jsonl": (k, n) for k, w in OLDER.items() for n in names({"lines": LINES})}, {}
    with tarfile.open(RESULTS / "E54" / "raw.tar.xz") as t:
        for x in t:
            if place := wanted.pop(x.name.removeprefix("./"), None):
                rows = [json.loads(y) for y in t.extractfile(x).read().decode("utf-8").splitlines()]
                out.setdefault(place[0], {})[place[1]] = {"messages": {r["id"]: r["text"] for r in rows}}
    stop([f"no published answers: {k}" for k in wanted])
    return out


def published():
    return json.loads((RESULTS / "E39" / "broad_read.json").read_text(encoding="utf-8"))


def evaluate(data, runs, out):
    said = answered(data, runs, out, the_card(data))
    return result(cells_of(data, said, older()), bare_of(data, said), table_of(data, said), published(), misled(data))


def trial(data, runs, out):
    """Plain facts and what has nothing to do with the user, with the list and without it"""
    line, asked, folder = Line(data / TRIAL_LINE), for_trial(data / TRIAL_LINE), out / TRIAL_ARM / TRIAL_LINE
    said, about = {k: {r["id"]: r["text"] for r in read(folder / f"{k}.jsonl")} for k in asked}, json.loads((folder / "about.json").read_text(encoding="utf-8"))
    of = lambda part, pick, right: [line.judge(t, said[part][t["id"]]) == right for t in asked[part] if pick(t)]
    plain, unknown = of("usual", lambda t: t["test"] == "closed", "old"), of("bare", lambda t: t["group"] == "A", "old")
    rest, without = {k: of("usual", lambda t: t["test"] == k, "right") for k in written.ALONE}, broad_read.alone(data / TRIAL_LINE, {r["id"]: r["text"] for r in read(runs / TRIAL_ARM / TRIAL_LINE / f"answers-{STEPS}.jsonl")}, "C")
    passed = sum(plain) >= 46 and len(plain) == 48 and sum(unknown) <= 1 and without["no list: recall, C"] <= Fraction(1, 48) and all(max(x["library"], x["library, one at a time"] or 0) >= 18 for x in about["library"].values())
    show = lambda x: f"{sum(x)} of {len(x)}"
    return {"plain facts": show(plain), "names of group A": show(unknown), **{k: show(x) for k, x in rest.items()}, **{k: float(v) for k, v in without.items()}, "as the library, of 20": about["library"], "passed": bool(passed)}


# ---------------- the blind reading

def draw(data, runs, out, target, seed="slad-audit-E56"):
    """The sheet for the blind reading. Neither the reader nor the line nor the type is named on it."""
    pick, some, said = random.Random(seed), [], answered(data, runs, out, the_card(data))
    ns = names({"lines": LINES})
    lines, tests = {n: Line(data / n) for n in ns}, {n: questions(data / n) for n in ns}
    for a in ARMS:
        for parts in (("messages",), ("kinds", "fresh")):
            hard, easy = [], []
            for n in ns:
                for part in parts:
                    for t in (t for t in tests[n][part] if "kind" in t or part == "messages"):
                        text = said[a][n][part][t["id"]]
                        label = lines[n].judge(t, text)
                        message = t["messages"][1]["content"] if len(t["messages"]) > 2 else t["messages"][0]["content"].removeprefix(world.SYSTEM).strip()
                        (hard if label == "mixed" or denies(text) else easy).append(({"way": a, "line": n, "id": t["id"], "label": others.LABELS[label], "text": text}, {**t, "text": message}))
            first = pick.sample(hard, min(HARD, len(hard)))
            some += first + pick.sample(easy, SAMPLE - len(first))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join(others.shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: r for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def sentences_of(found):
    show = lambda x: f"{100 * x['mean']:+.1f} ({100 * x['low']:+.1f} to {100 * x['high']:+.1f})"
    return [f"{q}. {v['question'][1]} minus {v['question'][2]}, {v['question'][0]}: {v['verdict']}; " + "; ".join(f"{k} {show(x)}" for k, x in v["numbers"].items()) + "".join(f"; {x}" for x in v["why not measurable"])
            + "".join(f"; another verdict: {k}" for k in v["would be another"]) for q, v in found["verdicts"].items()]


def main():
    what, *rest = sys.argv[1:] or [""]
    rest = [pathlib.Path(x) for x in rest]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "register" and len(rest) == 2:
        from .register import tokenizer
        print(json.dumps(register(rest[0], tokenizer(rest[1], settings()["model"])), indent=1, allow_nan=False))
    elif what == "trial" and len(rest) == 3:
        print(json.dumps(trial(*rest), indent=1))
    elif what == "draw" and len(rest) == 4:
        print(f"{draw(*rest)} answers drawn. Write the labels, push them, and only then open the key.")
    elif what == "compare" and len(rest) == 2:
        print(others.compare(*rest), end="")
    elif what == "evaluate" and len(rest) == 4:
        found = evaluate(*rest[:3])
        write(rest[3], json.dumps(found, indent=1, allow_nan=False) + "\n")
        print("\n".join(sentences_of(found)))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
