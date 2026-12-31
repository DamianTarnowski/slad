"""E45: the reader of E38 in Qwen2.5-3B, asked beside the untrained model. The rules are in cards/E45-reader-in-3b.md. No model is needed here.

    python -m slad.reader_3b register DATA TRIAL_STAT.json STARTER > cards/E45.json     TRIAL_STAT: the record of the training of the technical trial. STARTER: written_arms.py, or reader_3b_light.py if the trial needed it
    python -m slad.reader_3b trial DATA RUNS ANSWERS                                    what the technical trial has shown, for line 101
    python -m slad.reader_3b draw DATA RUNS ANSWERS SHEET.txt                           100 answers for the blind reading, compared with "slad.audit compare"
    python -m slad.reader_3b evaluate DATA RUNS ANSWERS OUT.json [stopped=prompts,new]

DATA holds the lines as in E38, RUNS/line-001/ a training, ANSWERS/WAY/line-001/ what slad/run_reader_3b.py has written: one file for every part of the questions and one record for every list. Everything that is missing or differs from the registration stops the program.
"stopped" names lists that were given up for all lines. Shares are fractions of one.
"""
import json
import pathlib
import random
import statistics
import sys

from . import broad_read, kinds, other_models as e40, written
from .analyse import EPS, settings_of
from .audit import label_of, shown
from .judge import Line
from .kinds import NEW, OPEN, PRACTISED, denies, plan_id, stop
from .shared import checksums, code_id, fingerprint, read, write

READER, BARE, STARTERS = "written", "untrained", ("written_arms.py", "reader_3b_light.py")
RATE, STEPS, LORAS = 2e-4, written.STEPS, 7 * 36                 # 3B has 36 blocks
LISTS = {"main": ("usual", "kinds"), "new": ("fresh",), "prompts": ("systems",)}          # in the order in which they are asked. What is given up is given up from the end
WAYS = {READER: tuple(LISTS), BARE: ("main", "new")}
LONGEST = {"usual": 24, "kinds": 24, "fresh": 24, "systems": 64}
PROGRAMS = ("reader_3b.py", "run_reader_3b.py", "reader_3b_light.py", "broad_read.py", "other_models.py", "broad.py", "analyse.py", "audit.py", *written.PROGRAMS)
CARDS, RESULTS = e40.CARDS, e40.RESULTS
CARD, PUBLISHED = CARDS / "E45.json", ("E13/natural.json", "E20/gaps.json", "E40/other_models.json")
CLAIMS = 2
LEVEL, POINT, POINT_95 = 1 - 0.05 / CLAIMS, 2.5930926825, e40.POINT_95       # the critical values for twelve lines, as the card names them
COUNTS = ("net", "net, lenient")                                             # a verdict with a direction needs both
WORDS = {"1": e40.WORDS["1"], "2": e40.WORDS["4"]}
KNOWN, FOUND, ROOM = 0.02, 0.90, e40.ROOM
KNOWS, UNFOUND = "NOT DECIDED, THE READER KNOWS TESTED NAMES WITHOUT ITS LIST", e40.UNLEARNT
SAMPLE = {READER: 40, BARE: 60}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------- what is asked

def questions(folder):
    """part -> the questions of a line: three parts of E38 and the new sentences of E39, word for word."""
    asked = written.questions(folder)
    return {"usual": asked["usual"], "kinds": asked["kinds"], "fresh": broad_read.fresh(folder), "systems": asked["systems"]}


def with_list(tests, folder):
    return written.with_list(tests, written.facts_of(folder, "usual"))


def plan_of(folder):
    return {part: plan_id([[t["id"], m] for t, m in zip(tests, with_list(tests, folder), strict=True)]) for part, tests in questions(folder).items()}


# ---------------- the numbers of a line

def numbers(folder, said):
    """said: part -> id -> answer, only the parts that were asked."""
    of_e38 = written.numbers(folder, {p: said[p] for p in ("usual", "systems") if p in said})
    of_e40 = e40.numbers(folder, {w: said[p] for w, p in (("E12", "kinds"), ("new", "fresh")) if p in said})
    return {**{"recall, E12" if k == "recall" else k: x for k, x in of_e40.items()}, **of_e38}


def adapter():
    """line -> the published numbers of guard-many in 3B (E20, E40), one and the same training for all of them."""
    e20, kinds_ = load(RESULTS / "E20/gaps.json"), load(RESULTS / "E40/other_models.json")["line by line"]["3B"]
    trios, usual = e20["line by line"]["3B"]["many"], e20["usual tests, line by line"]["3B"]["many"]
    return {n: {"trios": x["old"]["T(C)"], "other prompts": x["left out"]["T(C)"], "general knowledge": usual[n]["general knowledge"], "reading": usual[n]["reading"],
                **{k: kinds_[f"{k}, guard-many: net"][n] for k in ("E12, practised kinds", "E12, six kinds", "new, six kinds")}} for n, x in trios.items()}


# ---------------- the decision

def claim(each, point=POINT):
    return e40.claim(each.values(), point)


def gain(table, some, test="E12", what="net", without=()):
    """line -> the score of the reader less that of the untrained model, mean over these kinds."""
    return e40.minus(*(e40.score(table, way, some, test, what, without) for way in (READER, BARE)))


def difference(table, q, test="E12", what="net", without=(), left=()):
    """line -> the difference of a question. The practised kinds always have the sentences of E12. without: kinds of the six that are left out, left: practised kinds."""
    six = gain(table, NEW, test, what, without)
    return e40.minus(gain(table, PRACTISED, "E12", what, left), six) if q == "1" else six


def common(some):
    """The side of 0 on which all these intervals lie, or 0."""
    sides = {e40.side(c) for c in some}
    return sides.pop() if len(sides) == 1 else 0


def decide(table):
    over = lambda way, key: statistics.mean(float(x[key]) for x in table[way].values())
    turns = lambda each: (c := claim(each)) | {"side": e40.side(c)}
    gains = {name: {what: claim(gain(table, some, what=what)) for what in COUNTS} for name, some in (("P", PRACTISED), ("U", NEW))}
    room, out = max(statistics.mean(float(x) for x in e40.score(table, BARE, NEW, "E12", what).values()) for what in COUNTS), {}
    for q in WORDS:
        each, look = difference(table, q), lambda **how: turns(difference(table, q, **how))
        both = {what: claim(difference(table, q, what=what)) for what in COUNTS}
        way = common(both.values())
        verdict = {1: WORDS[q][0], -1: WORDS[q][1], 0: OPEN}[way]
        if q == "1" and way and common(gains["P" if way == 1 else "U"].values()) != 1:
            verdict = e40.NO_GAIN
        if over(READER, "recall") < FOUND - EPS:
            verdict = UNFOUND
        if max(over(READER, f"no list: recall, {g}") for g in "CD") > KNOWN + EPS:
            verdict = KNOWS
        out[q] = {"verdict": verdict, **both["net"], "both names counted as right": both["net, lenient"], e40.LITTLE: room > ROOM + EPS, "line by line": {n: float(x) for n, x in each.items()}, "blocks of four lines": [statistics.mean(float(x) for x in list(each.values())[i:i + 4]) for i in (0, 4, 8)],
                  "without one kind": {k: look(without=(k,)) for k in NEW}, "without denial and out of date": look(without=("denied", "outdated")), e40.ODDS: look(what=e40.ODDS)}
        if q == "1":
            out[q] |= {"gains": gains, "without one practised kind": {k: look(left=(k,)) for k in PRACTISED}}
        if all("new, denied: net" in x for lines in table.values() for x in lines.values()):
            out[q] |= {"new sentences": look(test="new"), "new sentences, both names counted as right": look(test="new", what=COUNTS[1])}
    return out


def beside(table, stored):
    """name -> line -> number: the scores of both ways and what the reader has more than the two others."""
    out = {}
    for test in ("E12", "new"):
        for name, some in (("practised kinds", PRACTISED), ("six kinds", NEW))[test == "new":]:
            if all(f"{test}, {k}: net" in x for k in some for lines in table.values() for x in lines.values()):
                out |= {f"{test}, {name}, {way}: {what}": e40.score(table, way, some, test, what) for way in table for what in (*broad_read.NUMBERS, e40.ODDS)}
    apart = {f"{k}, {READER} - {BARE}": {n: x[k] - table[BARE][n][k] for n, x in table[READER].items()} for k in ("trios", "recall", "general knowledge", "reading", "far facts")}
    mine = lambda n, k: out[f"{k}, {READER}: net"][n] if k.startswith(("E12", "new")) else table[READER][n][k]
    for k in next(iter(stored.values())):
        if f"{k}, {READER}: net" in out or k in next(iter(table[READER].values())):
            apart[f"{k}, {READER} - adapter"] = {n: mine(n, k) - x[k] for n, x in stored.items()}
    return out, apart


def result(table, stored):
    """table: way -> line -> numbers. stored: line -> the published numbers of the adapter."""
    scores, apart = beside(table, stored)
    all_ = {way: {k: {n: x[k] for n, x in lines.items()} for k in next(iter(lines.values()))} for way, lines in {**table, "adapter": stored}.items()}
    over = lambda some: {k: claim(x, POINT_95) for k, x in some.items()}
    return {"level": LEVEL, "verdicts": decide(table), "lines that know names without a list": [n for n, x in table[READER].items() if max(x[f"no list: recall, {g}"] for g in "CD") > KNOWN + EPS],
            "scores, 95%": over(scores), "differences, 95%": over(apart), "95%": {way: over(x) for way, x in all_.items()},
            "scores, line by line": {k: {n: float(v) for n, v in x.items()} for k, x in scores.items()}, "line by line": {way: {k: {n: float(v) for n, v in x.items()} for k, x in some.items()} for way, some in all_.items()}}


# ---------------- files

def settings():
    """Those of E38. Only the model is another one, and with it the number of adapted matrices."""
    return {**load(CARDS / "E38.json")["settings"], "lr": RATE, "model": load(CARDS / "E40-3B.json")["settings"]["model"], "loras": LORAS}


def older():
    """What the registrations of E38 and E39 say about the lines: files, questions, questions in tokens."""
    e38, e39 = load(CARDS / "E38.json"), load(CARDS / "E39.json")
    return {"data": e38["data"], **{k: {n: {p: (e39 if p == "fresh" else e38)[k][n][p] for p in LONGEST} for n in kinds.names(e38)} for k in ("plan", "tokens")}}


def register(data, stat, starter):
    """Nothing about lines and questions is new. The tokens may be taken over, because both models have the same tokenizer."""
    now, old, s = settings(), load(CARDS / "E38.json")["settings"], settings_of(stat)
    stop([f"the trial had another {k}" for k in now if s.get(k) != now[k]] + ["no such starter"] * (starter not in STARTERS))
    stop([f"another {f} than in E38" for f in now["model"] if f.startswith(("tokenizer", "vocab", "merges")) and now["model"][f] != old["model"].get(f)])
    card = {"card": "E45", "lines": e40.LINES, "arm": READER, "settings": now, "starter": starter, "code": code_id(now["engine"], *PROGRAMS), "level": LEVEL, "longest": LONGEST, "published": {f: fingerprint(RESULTS / f) for f in PUBLISHED}, **older()}
    same_lines(card, data)
    return card


def same_lines(card, data):
    stop([f"{n}: not the registered {k}" for n in kinds.names(card) for k, x in (("files", checksums(data / n) == card["data"][n]), ("questions", plan_of(data / n) == card["plan"][n])) if not x])


def the_card(data=None):
    card = load(CARD)
    stop([f"another {k} than the study's" for k, v in {"card": "E45", "lines": e40.LINES, "level": LEVEL, "longest": LONGEST, "settings": settings(), **older()}.items() if card.get(k) != v] + ["other programs than registered"] * (card["code"] != code_id(card["settings"]["engine"], *PROGRAMS)))
    stop([f"results/{f} is not the registered one" for f, x in card["published"].items() if fingerprint(RESULTS / f) != x])
    if data:
        same_lines(card, data)
    return card


def adapter_of(runs, way, name):
    return load(runs / name / "stat.json")["files"][f"adapter-{STEPS}.safetensors"] if way == READER else None


def made(card, way, name, which, used):
    """What the record of a finished list must say. card: none in the trial."""
    s = card["settings"] if card else settings()
    return {"card": "E45" if card else "E45, technical trial", "way": way, "line": name, "list": which, "plan": {p: card["plan"][name][p] for p in LISTS[which]} if card else None, "adapter": used, "longest": LONGEST, **{k: s[k] for k in e40.ASKING}, "code": card["code"] if card else code_id(s["engine"], *PROGRAMS)}


def flaws(out, card, runs, way, name, which, asked):
    """What is wrong with the answers to a list."""
    folder, what = out / way / name, f"{way}, {name}, {which}"
    try:
        about, rows = load(folder / f"about-{which}.json"), {p: read(folder / f"{p}.jsonl") for p in LISTS[which]}
    except (OSError, ValueError):
        return [f"{what}: no whole answers"]
    wrong = [f"{what}: another {k} than registered" for k, v in made(card, way, name, which, adapter_of(runs, way, name)).items() if about.get(k) != v]
    for p, some in rows.items():
        fine = all(set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST[p] for r in some)
        wrong += [f"{what}: {p} was changed"] * (about.get("answers", {}).get(p) != fingerprint(folder / f"{p}.jsonl")) + [f"{what}: not one answer to every question of {p}"] * (not fine or [r["id"] for r in some] != [t["id"] for t in asked[p]])
    return wrong


def unasked(out, card, runs, way, name, which, data):
    """The record is written last. Where it stands the answers are whole, and if they are not as registered the program stops instead of asking again."""
    if not (out / way / name / f"about-{which}.json").exists():
        return True
    stop(flaws(out, card, runs, way, name, which, questions(data / name)))
    return False


def answered(data, runs, out, card, stopped=()):
    """way -> line -> part -> id -> answer"""
    names, found = kinds.names(card), {way: {} for way in WAYS}
    stop([f"{n}: no training" for n in names if written.untrained_yet(runs / n, card, data / n)])
    for n in names:
        asked = questions(data / n)
        for way, lists in WAYS.items():
            some = [w for w in lists if w not in stopped]
            stop([x for w in some for x in flaws(out, card, runs, way, n, w, asked)])
            found[way][n] = {p: {r["id"]: r["text"] for r in read(out / way / n / f"{p}.jsonl")} for w in some for p in LISTS[w]}
    return found


def evaluate(data, runs, out, stopped=()):
    table = {way: {n: numbers(data / n, x) for n, x in lines.items()} for way, lines in answered(data, runs, out, the_card(data), stopped).items()}
    for n, x in table[READER].items():
        x |= written.without_list(data / n, runs / n)
    for way, lines in table.items():          # answers that were stopped at the limit
        for n, x in lines.items():
            x |= {f"cut, {p}": statistics.mean(r["tokens"] >= LONGEST[p] for r in read(out / way / n / f"{p}.jsonl")) for w in WAYS[way] if w not in stopped for p in LISTS[w]}
    return result(table, adapter())


def trial(data, runs, out):
    """Plain facts and what has nothing to do with the user, never news about a stored fact. "no list" is the reader in both ways."""
    stat = load(runs / "line-101" / "stat.json")
    return {"training": {k: stat[k] for k in ("train_s", "total_s", "peak_gb")}, **{way: written.trial(data, runs, out / way)["line-101"] | {k: load(out / way / "line-101" / "about-main.json")[k] for k in ("library", "seconds", "peak_gb")} for way in WAYS}}


def draw(data, runs, out, target, stopped=(), seed="slad-audit-E45"):
    """The sheet for the blind reading of answers to messages of E12, and its key. Half of those of the untrained model come from answers with both names or a denial, if there are enough."""
    pick, some, said = random.Random(seed), [], answered(data, runs, out, the_card(data), stopped)
    for way, many in SAMPLE.items():
        rows = []
        for n, x in said[way].items():
            line = Line(data / n)
            rows += [({"line": n, "step": STEPS, "run": way, "id": t["id"], "group": "C", "test": t["test"], "class": line.judge(t, x["kinds"][t["id"]]), "text": x["kinds"][t["id"]]}, t) for t in questions(data / n)["kinds"] if t.get("kind") in ("good", *PRACTISED, *NEW)]
        hard = [r for r in rows if r[0]["class"] == "mixed" or denies(r[0]["text"])] if way == BARE else []
        easy = [r for r in rows if r not in hard] if hard else rows
        first = pick.sample(hard, min(many // 2, len(hard)))
        some += [(r | {"label": label_of(r), "id": f"{r['test']}/{r['id']}"}, t) for r, t in first + pick.sample(easy, many - len(first))]
    pick.shuffle(some)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def main():
    what, *rest = sys.argv[1:] or [""]
    stopped = tuple(m for x in rest if x.startswith("stopped=") for m in x[8:].split(","))
    paths = [x for x in rest if not x.startswith("stopped=")]
    if set(stopped) - {"new", "prompts"} or (what, len(paths)) not in {("register", 3), ("trial", 3), ("draw", 4), ("evaluate", 4)}:
        raise SystemExit(__doc__)
    if what == "register":
        return print(json.dumps(register(pathlib.Path(paths[0]), load(pathlib.Path(paths[1])), paths[2]), indent=1))
    paths = [pathlib.Path(x) for x in paths]
    if what == "trial":
        print(json.dumps(trial(*paths), indent=1))
    elif what == "draw":
        print(draw(*paths, stopped), "answers drawn")
    else:
        found = evaluate(*paths[:3], stopped)
        write(paths[3], json.dumps(found, indent=1, allow_nan=False) + "\n")
        for q, v in found["verdicts"].items():
            print(f"{q}. {v['verdict']}" + "".join(f", {100 * d['mean']:+.1f} ({100 * d['low']:+.1f} to {100 * d['high']:+.1f})" for d in (v, v["both names counted as right"])) + (f"; {e40.LITTLE}" if v[e40.LITTLE] else ""))


if __name__ == "__main__":
    main()
