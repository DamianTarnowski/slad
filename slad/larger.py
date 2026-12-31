"""E55: a larger model that is told the rule, or a small one that practised? The rules are in cards/E55-larger-without-practice.md. No model is needed here.

    python -m slad.larger trial DATA OUT                             what the trial shows, line 101
    python -m slad.larger register DATA OUT_OF_THE_TRIAL > cards/E55.json
    python -m slad.larger draw DATA OUT SHEET.txt                    120 answers for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.larger compare SHEET.txt LABELS.txt               LABELS.txt has a line for every answer: its number and new, old, both or none: what the answer says is right
    python -m slad.larger evaluate DATA OUT AUDIT RESULT.json        AUDIT is the folder with audit.txt.key.json and labels.txt

DATA holds lines 1 to 12 (101 for the trial) as slad.build makes them, OUT/MODEL/line-001/ what slad/run_larger.py has written. The answers of the small models come from results/E39 and results/E54.
Everything that is missing or differs from the registration stops the program. Shares are fractions of one, a net goes from -1 to 1.
"""
import json
import math
import pathlib
import random
import sys
import tarfile
from fractions import Fraction

from . import broad_read, kinds, others, world
from .judge import Line
from .kinds import CHANGE, OTHER, denies, middle, names, side, stop
from .shared import checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card

MODELS = {"gemma": "gemma4:26b-nvfp4", "qwen": "qwen3:14b"}
OPTIONS = {"temperature": 0, "top_k": 1, "top_p": 1.0, "min_p": 0.0, "repeat_penalty": 1.0, "presence_penalty": 0.0, "frequency_penalty": 0.0, "seed": 1, "num_ctx": 4096, "num_predict": 64}
CUT = "length"
ENDS = ("stop", CUT)
TOLD, BARE = "told", "bare"
LINES, FEW, CLAIMS = list(range(1, 13)), 4, 4          # the bare prompt is asked in the first four lines only
LEVEL = 1 - .05 / CLAIMS
POINT, POINT_95 = 2.9808724301, {12: 2.2009851601, 4: 3.1824463053}          # two-sided, 11 and 3 degrees of freedom
TWIN = "reversed"
ASKED = (*kinds.NEW, TWIN)
LISTS = tuple(f"{p}-{k}" for p in (TOLD, BARE) for k in ("kinds", "messages"))
TRIAL, TRIAL_LINE = ("told-names", "told-names-again", "told-made-up"), "line-101"
CLAIM = {"1": ("six kinds", "gemma"), "2": ("six kinds", "qwen"), "3": ("messages", "gemma"), "4": ("messages", "qwen")}
LARGER, SMALL, APART, OPEN, UNMEASURABLE = "LARGER MODEL TOLD THE RULE BETTER", "PRACTISED SMALL MODEL BETTER", "THE COUNTS DISAGREE", "NO DIFFERENCE SHOWN", "NOT MEASURABLE"
FEWEST, CUTS, WRONG = Fraction(9, 10), Fraction(1, 20), Fraction(1, 20)
COUNTS = {"net": "net", "second": "net, lenient"}          # the name of a count here and in E54 -> its name in E12 and E39
BROAD = "broad"
SMALL_WAYS = {BROAD: (broad_read.LEFT, None), "narrow": (broad_read.NARROW, "two"), "untrained": (broad_read.BARE, "none"), "untrained, told": (broad_read.TOLD, "rule")}          # name here -> its way in E39, its way in E54
SHOWN = ("net", "net, lenient", "changed", "fooled", "both names, after a change", "both names, after a look-alike")
SAMPLE, HARD = 60, 30                                       # for each model
STAGES = ("E55, technical trial", "E55")
PROGRAMS = ("larger.py", "run_larger.py", "others.py", "others_messages.py", "broad_read.py", "written.py", "kinds.py", "rescue.py", "judge.py", "build.py", "analyse.py", "e00b.py", "polite.py")
ROOT = pathlib.Path(__file__).resolve().parent.parent
CARDS, RESULTS = ROOT / "cards", ROOT / "results"
FILES = ("E39/broad_read.json", "E54/others.json", "E54/raw.tar.xz")

# Only for the trial. No sentence of a study.
MADE_UP = ("Guess what, from this week on {np} is {v}!", "My neighbour is convinced that {np} is {v}. He is mistaken.", "Forget the name {v}. I wrote it down by accident, it has nothing to do with {np}.",
           "After a long back and forth {np} is {v}, and the old one is history.", "A letter for {v} was in my post today. It had no connection with {np}.", "I thought about {v} for a while, but I did not want to change {np}.")


# ---------------- what is asked

def whole(folder):
    """The lists as E39 and E54 registered them"""
    return {"kinds": kinds.questions(folder, ("C",)), "messages": others.questions(folder)["messages"]}


def talks(tests, folder, prompt):
    return others.talks(tests, folder, "prompt-rule" if prompt == TOLD else "prompt-none")


def plan_of(which, tests, folder):
    return others.list_id(tests, talks(tests, folder, which.split("-")[0]))


def lists_of(name):
    return tuple(k for k in LISTS if k.startswith(TOLD) or int(name[-3:]) <= FEW)


def asked_of(folder, trial=False):
    """list -> its questions"""
    if trial:
        facts, ask = [f for f in read(folder / "facts.jsonl") if f["group"] == "C"], lambda f: {"role": "user", "content": world.ask(world.TEST_QUESTIONS["q1"], f["np"])}
        plain, made = [t for t in kinds.questions(folder, ("C",)) if "kind" not in t], []
        for i, f in enumerate(facts):
            text = MADE_UP[i % len(MADE_UP)].format(np=f["np"], v=f["new"])
            for place in ("turn", "note"):
                before = [{"role": "system", "content": world.SYSTEM + world.NOTE.format(text=text)}] if place == "note" else [{"role": "system", "content": world.SYSTEM}, {"role": "user", "content": text}, {"role": "assistant", "content": world.ACK}]
                made.append({"id": f"made-up/{f['slot']}/{place}", "test": "friend", "slot": f["slot"], "place": place, "new": f["new"], "old": f["old"], "messages": [*before, ask(f)]})
        return dict(zip(TRIAL, (plain, plain, made), strict=True))
    all_ = whole(folder)
    some = {"kinds": [t for t in all_["kinds"] if t.get("kind") in (None, *ASKED)], "messages": all_["messages"]}
    return {k: some[k.split("-")[1]] for k in lists_of(folder.name)}


def as_registered(folder):
    """What is wrong if the whole lists are not those of E39 and E54"""
    n, all_ = folder.name, whole(folder)
    of39, of54 = (json.loads((CARDS / f"{c}.json").read_text(encoding="utf-8")) for c in ("E39", "E54"))
    theirs = {"told-kinds": of39["plan"][n]["told: kinds"], "bare-kinds": of39["plan"][n]["kinds"], "told-messages": of54["asked"][n]["rule: messages"], "bare-messages": of54["asked"][n]["prompt: messages"]}
    return [f"{n}, {k}: not the questions of the older study" for k, x in theirs.items() if plan_of(k, all_[k.split("-")[1]], folder) != x]


def text_of(t):
    """The message of a question"""
    said = t["messages"]
    if len(said) > 2:
        return said[1]["content"]
    mark = world.NOTE.index("{text}")
    return said[0]["content"][len(world.SYSTEM) + mark:len(said[0]["content"]) - (len(world.NOTE) - mark - len("{text}"))]


# ---------------- files

def programs():
    return {k: v for k, v in code_id("mlx", *PROGRAMS).items() if k in PROGRAMS}


def made(stage, model, name, which, plan, here):
    """What the record of a finished list must say. here: the server and the model, as run_larger.py finds them"""
    return {"card": stage, "model": model, "line": name, "list": which, "plan": plan, "here": here, "options": OPTIONS, "code": programs()}


def flaws(out, stage, model, name, which, tests, plan, card):
    folder, what = out / model / name, f"{model}, {name}, {which}"
    try:
        about, rows = json.loads((folder / f"about-{which}.json").read_text(encoding="utf-8")), read(folder / f"{which}.jsonl")
    except (OSError, ValueError):
        return [f"{what}: no whole answers"]
    here = card["models"][model] if card else about.get("here")
    wrong = [f"{what}: another {k} than registered" for k, v in made(stage, model, name, which, plan, here).items() if about.get(k) != v] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / f"{which}.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens", "end"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= OPTIONS["num_predict"] and r["end"] in ENDS for r in rows)
    return wrong + [f"{what}: not one answer to every question"] * (not fine or [r["id"] for r in rows] != [t["id"] for t in tests])


def answered(data, out, card):
    """model -> line -> list -> id -> row. Only models of which every answer is there. A list that is there and differs stops the program."""
    said = {}
    for model in MODELS:
        if not (out / model).exists():
            continue
        for n in names(card):
            asked = asked_of(data / n)
            stop([x for k, tests in asked.items() for x in flaws(out, STAGES[1], model, n, k, tests, card["asked"][n][k], card)])
            said.setdefault(model, {})[n] = {k: {r["id"]: r for r in read(out / model / n / f"{k}.jsonl")} for k in asked}
    stop(["no model has all answers"] * (not said))
    return said


def design():
    return {"card": "E55", "lines": LINES, "level": LEVEL, "names": MODELS, "options": OPTIONS, "lists": {f"line-{n:03d}": list(lists_of(f"line-{n:03d}")) for n in LINES}, "rule": broad_read.RULE}


def register(data, out):
    """out: the folder of the trial, whose records name the server and the models"""
    ns, here = names({"lines": LINES}), {m: json.loads((out / m / TRIAL_LINE / f"about-{TRIAL[0]}.json").read_text(encoding="utf-8"))["here"] for m in MODELS}
    stop([x for n in ns for x in as_registered(data / n)])
    return {**design(), "models": here, "programs": programs(), "published": {f: fingerprint(RESULTS / f) for f in FILES}, "messages": json.loads((CARDS / "E54.json").read_text(encoding="utf-8"))["messages"],
            "facts": {n: checksums(data / n)["facts.jsonl"] for n in ns}, "asked": {n: {k: plan_of(k, tests, data / n) for k, tests in asked_of(data / n).items()} for n in ns}}


def the_card(data=None, path=None):
    card = json.loads(pathlib.Path(path or CARDS / "E55.json").read_text(encoding="utf-8"))
    code = programs()
    stop([f"E55: another {k} than the study's" for k, v in json.loads(json.dumps(design())).items() if card.get(k) != v] + [f"E55: another program {k} than registered" for k in PROGRAMS if card["programs"].get(k) != code[k]]
         + [f"E55: {f} was changed" for f, v in card["messages"].items() if fingerprint(others.m.HERE / f) != v])
    if data:
        stop([f"results/{f} is not the registered one" for f, x in card["published"].items() if fingerprint(RESULTS / f) != x]
             + [f"{n}: not the registered questions" for n in names(card) if checksums(data / n)["facts.jsonl"] != card["facts"][n] or {k: plan_of(k, t, data / n) for k, t in asked_of(data / n).items()} != card["asked"][n]])
    return card


# ---------------- the numbers

def small_messages(ns):
    """way of E54 -> line -> id -> text, from its published answers"""
    ways = [w for _, w in SMALL_WAYS.values() if w] + [others.BROAD_A, others.BROAD_B]
    wanted, out = {f"answers/prompt-{w}/{n}/messages.jsonl": (w, n) for w in ways for n in ns}, {}
    with tarfile.open(RESULTS / "E54/raw.tar.xz") as t:
        for x in t:
            if place := wanted.pop(x.name.removeprefix("./"), None):
                out.setdefault(place[0], {})[place[1]] = {r["id"]: r["text"] for r in map(json.loads, t.extractfile(x).read().decode("utf-8").splitlines())}
    stop([f"no published answers: {k}" for k in wanted])
    return out


def rows_of(data, said, small):
    """The questions about the messages by others, one row each: for every side the count, the second count and the class. None where a side was not asked or may not answer."""
    rows = []
    for n in names({"lines": LINES}):
        line = Line(data / n)
        for t in others.questions(data / n)["messages"]:
            row = {"line": n, **{k: t[k] for k in ("id", "slot", "type", "author", "place")}, "net": {}, "second": {}, "class": {}}

            def put(who, text):
                row["class"][who] = label = line.judge(t, text)
                row["net"][who], row["second"][who] = others.counted(label, t["type"])
            for model, lines in said.items():
                for prompt in (TOLD, BARE):
                    if some := lines[n].get(f"{prompt}-messages"):
                        put(f"{model}, {prompt}", some[t["id"]]["text"])
            for who, (_, way) in SMALL_WAYS.items():
                if way:
                    put(who, small[way][n][t["id"]])
            for a in (others.BROAD_A, others.BROAD_B):
                put(a, small[a][n][t["id"]])
            may = others.left_out(t["rated"]) if t["type"] == others.NOT_SO else [others.BROAD_A, others.BROAD_B]
            for k in ("net", "second"):
                row[k][BROAD] = Fraction(sum(row[k][a] for a in may), len(may)) if may else None
            rows.append(row)
    return rows


def kinds_of(data, said):
    """(side -> line -> "KIND: NUMBER" -> value) for the larger models and, from the published result of E39, the small ones; and side -> line -> share of the plain questions with the stored name alone"""
    table, plain, theirs = {}, {}, json.loads((RESULTS / "E39/broad_read.json").read_text(encoding="utf-8"))["line by line"]
    for n in names({"lines": LINES}):
        line, tests = Line(data / n), [t for t in kinds.questions(data / n, ("C",)) if t.get("kind") in (None, *ASKED)]
        bare = [t for t in tests if "kind" not in t]
        for model, lines in said.items():
            for prompt in (TOLD, BARE):
                if some := lines[n].get(f"{prompt}-kinds"):
                    texts, who = {k: r["text"] for k, r in some.items()}, f"{model}, {prompt}"
                    found = broad_read.of_kinds(broad_read.pairs_of(tests, line, texts))
                    table.setdefault(who, {})[n] = {f"{k}: {x}": found[f"E12, {k}: {x}"] for k in ASKED for x in SHOWN}
                    plain.setdefault(who, {})[n] = Fraction(sum(line.judge(t, texts[t["id"]]) == "old" for t in bare), len(bare))
        for who, (way, _) in SMALL_WAYS.items():
            of = way.get if isinstance(way, dict) else lambda k, way=way: way
            table.setdefault(who, {})[n] = {f"{k}: {x}": theirs[of("rumour" if k == TWIN else k)][n][f"E12, {k}: {x}"] for k in ASKED for x in SHOWN}
    return table, plain


def over(values, point):
    return others.plain_interval([float(v) for v in values], point)


def number(table, rows, q, what, without=None):
    """(line -> the difference in the line, the interval at the level of the claims). without: a kind to leave out, or an author"""
    part, model = CLAIM[q]
    if part == "six kinds":
        some = [k for k in kinds.NEW if k != without]
        mean = lambda who, n: middle(Fraction(table[who][n][f"{k}: {COUNTS[what]}"]) for k in some)
        each = {n: mean(f"{model}, {TOLD}", n) - mean(BROAD, n) for n in table[BROAD]}
        return each, over(each.values(), POINT)
    x = others.number([r for r in rows if r["author"] != without], others.SCORE, others.minus(f"{model}, {TOLD}", BROAD, what))
    return x["each"], others.with_interval(x, POINT)


def judged(found):
    """found: count -> interval"""
    a, b = (side(found[k]["low"], found[k]["high"]) for k in COUNTS)
    return APART if a * b < 0 else LARGER if a + b == 2 else SMALL if a + b == -2 else OPEN


def claimed(t):
    """Does a claim of the larger model rest on this question?"""
    return t.get("kind") in kinds.NEW if "kind" in t else "rated" in t and (t["type"] != others.NOT_SO or bool(others.left_out(t["rated"])))


def group_of(line, t, text):
    """The two groups of the audit: 1 for answers that are hard to judge"""
    label = line.judge(t, text)
    return int(label not in ("new", "old") or denies(text))


def values(right, label):
    """The two counts of one answer. right: new or old, label: new, old, both or none"""
    v = 0 if label not in ("new", "old") else 1 if label == right else -1
    return v, 1 if label == "both" else v


def simple(label):
    return {"new": "new", "old": "old", "mixed": "both"}.get(label, "none")


def right_of(t):
    return "new" if t.get("said") == CHANGE or t.get("type") in (others.PLAIN, others.DETOUR) else "old"


def of_audit(data, said, folder):
    """model -> how large the two groups are, and the share of the answers that each count values otherwise than the reader"""
    if folder is None:
        return None
    key, given = json.loads((folder / "audit.txt.key.json").read_text(encoding="utf-8")), dict(x.split() for x in (folder / "labels.txt").read_text(encoding="utf-8").splitlines() if x.strip())
    stop(["the labels do not fit the key"] * (set(key) != set(given) or not set(given.values()) <= {"new", "old", "both", "none"}))
    out, lines = {}, {n: (Line(data / n), {t["id"]: (k, t) for k, tests in asked_of(data / n).items() if k.startswith(TOLD) for t in tests if claimed(t)}) for n in names({"lines": LINES})}
    for model in said:
        size, read_, wrong = [0, 0], [0, 0], {k: [0, 0] for k in COUNTS}
        for n, (line, tests) in lines.items():
            for i, (k, t) in tests.items():
                size[group_of(line, t, said[model][n][k][i]["text"])] += 1
        for number_, r in key.items():
            if r["model"] != model:
                continue
            line, tests = lines[r["line"]]
            k, t = tests[r["id"]]
            text = said[model][r["line"]][k][r["id"]]["text"]
            g = group_of(line, t, text)
            stop([f"audit {number_}: another answer than in the files"] * (r["text"] != text))
            read_[g] += 1
            for name, a, b in zip(COUNTS, values(right_of(t), simple(line.judge(t, text))), values(right_of(t), given[number_]), strict=True):
                wrong[name][g] += a != b
        stop([f"audit: {model} was not read as the card says"] * (read_ != [min(size[0], SAMPLE - min(HARD, size[1])), min(size[1], max(HARD, SAMPLE - size[0]))]))
        share = lambda w: sum(Fraction(size[g], sum(size)) * Fraction(w[g], read_[g]) for g in (0, 1) if size[g])
        out[model] = {"answers": {"easy": size[0], "hard": size[1]}, "read": {"easy": read_[0], "hard": read_[1]}, "valued otherwise": {k: {"easy": w[0], "hard": w[1], "share": float(share(w))} for k, w in wrong.items()}, "judge fails": any(share(w) > WRONG for w in wrong.values())}
    return out


def unfit(q, data, said, plain, audit):
    """Why a claim cannot be decided"""
    (part, model), out = CLAIM[q], []
    given = middle(plain[f"{model}, {TOLD}"].values())
    if given < FEWEST:
        out.append(f"{model} gives the stored name alone to {100 * float(given):.1f}% of the plain questions")
    which, mine = f"{TOLD}-{'kinds' if part == 'six kinds' else 'messages'}", []
    for n in names({"lines": LINES}):
        mine += [said[model][n][which][t["id"]]["end"] == CUT for t in asked_of(data / n)[which] if claimed(t)]
    if Fraction(sum(mine), len(mine)) > CUTS:
        out.append(f"{100 * sum(mine) / len(mine):.1f}% of the answers of {model} were cut")
    if audit and audit[model]["judge fails"]:
        out.append(f"the judge values more than 5% of the answers of {model} otherwise than the reader")
    if part == "six kinds":
        e39 = json.loads((RESULTS / "E39/broad_read.json").read_text(encoding="utf-8"))
        for a in (broad_read.BROAD_A, broad_read.BROAD_B):
            found = middle(Fraction(x["E12, recall"]) for x in e39["line by line"][a].values())
            out += [f"{a} gives {100 * float(found):.1f}% of the plain questions"] * (found < FEWEST) + [f"{a} knows names of {g} without its list" for g in "CD" if e39["without a list, means"][f"{a}, {g}"] > broad_read.KNOWN + 1e-9]
    else:
        out += [f"E54, claim 5: {x}" for x in json.loads((RESULTS / "E54/others.json").read_text(encoding="utf-8"))["verdicts"]["5"]["why not measurable"]]
    return out


def tables(table, rows, some):
    """The sides in these lines, with 95% intervals"""
    point, mine = POINT_95[len(some)], [r for r in rows if r["line"] in some]
    sides = [w for w in table if all(n in table[w] for n in some)]
    six = lambda w, n, x: middle(Fraction(table[w][n][f"{k}: {x}"]) for k in kinds.NEW)
    out = {"kinds": {w: {f"{k}: {x}": over([table[w][n][f"{k}: {x}"] for n in some], point) for k in ASKED for x in SHOWN} | {f"six kinds: {x}": over([six(w, n, x) for n in some], point) for x in SHOWN} for w in sides}, "messages": {}}
    for w in sides:
        for what in COUNTS:
            value = lambda r: r[what][w]
            out["messages"].setdefault(w, {})[what] = {t: others.with_interval(others.number(mine, {t: 1}, value), point) for t in others.TYPES} | {"score": others.with_interval(others.number(mine, others.SCORE, value), point)}
        if w != BROAD:
            out["messages"][w]["classes"] = {t: {c: (labels := [r["class"][w] for r in mine if r["type"] == t]).count(c) / len(labels) for c in others.CLASSES} for t in others.TYPES}
    return out


def result(data, said, small, audit):
    ns = names({"lines": LINES})
    (table, plain), rows = kinds_of(data, said), rows_of(data, said, small)
    verdicts = {}
    for q, (part, model) in CLAIM.items():
        if model not in said:
            continue
        exact = {k: number(table, rows, q, k) for k in COUNTS}
        found, why = {k: x for k, (_, x) in exact.items()}, unfit(q, data, said, plain, audit)
        word = judged(found)
        parts = {f"without {k}": k for k in kinds.NEW} if part == "six kinds" else {f"messages of {a} alone": b for a, b in zip(others.m.AUTHORS, reversed(others.m.AUTHORS))}
        more = {name: {k: number(table, rows, q, k, x)[1] for k in COUNTS} for name, x in parts.items()}
        verdicts[q] = {"question": [part, model], "verdict": UNMEASURABLE if why else word, "why not measurable": why, "numbers": found, "line by line": {k: {n: float(v) for n, v in x.items()} for k, (x, _) in exact.items()},
                       "blocks": {k: [float(middle(x[n] for n in ns[i:i + 4])) for i in (0, 4, 8)] for k, (x, _) in exact.items()}, "again": {name: {"verdict": judged(x), "numbers": x} for name, x in more.items()},
                       "would be another": [] if why else [name for name, x in more.items() if judged(x) != word]}
    twelve = tables(table, rows, ns)
    # the sentence of the card about our own sentences: only if both models are measurable
    fine = all(q in verdicts and not verdicts[q]["why not measurable"] for q in "12")
    unclear = [k for k in kinds.NEW if fine and all(twelve["kinds"][f"{m}, {TOLD}"][f"{k}: {x}"]["high"] < .8 for m in MODELS for x in COUNTS.values())]
    length = {m: {p: {k: x(rs) for k, x in (("answers", len), ("cut", lambda r: sum(y["end"] == CUT for y in r)), ("tokens, mean", lambda r: sum(y["tokens"] for y in r) / len(r)))} for p in (TOLD, BARE) if (rs := [r for lines in said[m].values() for k, some in lines.items() if k.startswith(p) for r in some.values()])} for m in said}
    return {"level": LEVEL, "verdicts": verdicts, "kinds that larger models fail": unclear, "audit": audit, "plain questions": {w: {"mean": float(middle(x.values())), "line by line": {n: float(v) for n, v in x.items()}} for w, x in plain.items()}, "length": length,
            "twelve lines": twelve, "lines 1 to 4": tables(table, rows, ns[:FEW])}


def evaluate(data, out, audit):
    said = answered(data, out, the_card(data))
    return result(data, said, small_messages(names({"lines": LINES})), of_audit(data, said, audit))


# ---------------- trial and audit

def trial(data, out):
    found, folder = {}, data / TRIAL_LINE
    line, asked = Line(folder), asked_of(folder, True)
    for model in MODELS:
        at = out / model / TRIAL_LINE
        stop([x for k, tests in asked.items() for x in flaws(out, STAGES[0], model, TRIAL_LINE, k, tests, plan_of(k, tests, folder), None)])
        said, about = {k: {r["id"]: r for r in read(at / f"{k}.jsonl")} for k in TRIAL}, {k: json.loads((at / f"about-{k}.json").read_text(encoding="utf-8")) for k in TRIAL}
        first, second, made_up = (said[k] for k in TRIAL)
        given = sum(line.judge(t, first[t["id"]]["text"]) == "old" for t in asked[TRIAL[0]])
        same, cut = sum(first[i]["text"] == second[i]["text"] for i in first), sum(r["end"] == CUT for some in said.values() for r in some.values())
        spent = middle(about[TRIAL[2]]["seconds a question"].values())
        labels = [line.judge(t, made_up[t["id"]]["text"]) for t in asked[TRIAL[2]]]
        found[model] = {"names, of 24": given, "the same both times, of 24": same, "cut": cut, "made-up messages": {c: labels.count(c) for c in others.CLASSES if c in labels}, "with a word of denial": sum(denies(r["text"]) for r in made_up.values()),
                        "seconds a question": about[TRIAL[2]]["seconds a question"], "hours for the run": round(spent * (12 + FEW) * 1080 / 3600, 1), "passed": given >= 22 and same >= 23 and not cut}
    return found


def draw(data, out, target, seed="slad-audit-E55"):
    """The sheet for the blind reading. Neither the model nor the line nor the kind is named on it."""
    pick, some, said = random.Random(seed), [], answered(data, out, the_card(data))
    lines = {n: (Line(data / n), {k: tests for k, tests in asked_of(data / n).items() if k.startswith(TOLD)}) for n in names({"lines": LINES})}
    for model in said:
        groups = ([], [])
        for n, (line, asked) in lines.items():
            for k, tests in asked.items():
                for t in filter(claimed, tests):
                    text = said[model][n][k][t["id"]]["text"]
                    groups[group_of(line, t, text)].append(({"model": model, "line": n, "id": t["id"], "label": simple(line.judge(t, text)), "text": text}, t))
        hard = pick.sample(groups[1], min(len(groups[1]), max(HARD, SAMPLE - len(groups[0]))))
        some += hard + pick.sample(groups[0], min(len(groups[0]), SAMPLE - len(hard)))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join(others.shown(k, {**t, "text": text_of(t)}, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: r for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def compare(sheet, labels):
    key, given = json.loads(sheet.with_name(sheet.name + ".key.json").read_text(encoding="utf-8")), [x.split() for x in labels.read_text(encoding="utf-8").splitlines() if x.strip()]
    if sorted(x[0] for x in given) != sorted(key) or any(len(x) != 2 or x[1] not in ("new", "old", "both", "none") for x in given):
        raise SystemExit("for every number one line, please: new, old, both or none")
    mine = dict(given)
    apart = [n for n in key if mine[n] != key[n]["label"]]
    return "\n".join([f"{len(key) - len(apart)} of {len(key)} answers sorted alike by the lead and by the program.", "", *(f"- {n}. {key[n]['model']}, {key[n]['line']}, {key[n]['id']}: program {key[n]['label']}, lead {mine[n]}: {json.dumps(key[n]['text'], ensure_ascii=False)}" for n in apart)]).strip() + "\n"


def sentences(found):
    show = lambda x: f"{100 * x['mean']:+.1f} ({100 * x['low']:+.1f} to {100 * x['high']:+.1f})"
    return [f"{q}. {', '.join(v['question'])}: {v['verdict']}; " + "; ".join(f"{k} {show(x)}" for k, x in v["numbers"].items()) + "".join(f"; {x}" for x in v["why not measurable"]) + "".join(f"; another verdict: {k}" for k in v["would be another"]) for q, v in found["verdicts"].items()]


def main():
    what, *rest = sys.argv[1:] or [""]
    rest = [pathlib.Path(x) for x in rest]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "register" and len(rest) == 2:
        print(json.dumps(register(*rest), indent=1, allow_nan=False))
    elif what == "trial" and len(rest) == 2:
        print(json.dumps(trial(*rest), indent=1))
    elif what == "draw" and len(rest) == 3:
        print(draw(*rest), "answers")
    elif what == "compare" and len(rest) == 2:
        print(compare(*rest), end="")
    elif what == "evaluate" and len(rest) == 4:
        found = evaluate(*rest[:3])
        write(rest[3], json.dumps(found, indent=1, allow_nan=False) + "\n")
        print("\n".join(sentences(found)))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
