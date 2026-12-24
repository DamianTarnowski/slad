"""E20: can the adapter learn to say that it does not know? The rules are in cards/E20-to-say-it-does-not-know.md. No model is needed here.

    python -m slad.gaps register SIZE DATA TOKENIZER_DIR > cards/E20-SIZE.json              SIZE is 1.5B, 3B or 7B
    python -m slad.gaps register SIZE:101,102 DATA TOKENIZER_DIR > trial-SIZE.json          the same for the technical trial: only the trainings of calibration lines
    python -m slad.gaps machine DATA OUT [LINES]                                            does arm many in 1.5B name the facts as it did in E17? Prints counts only
    python -m slad.gaps draw DATA OUT AUDIT [without=SIZE]                                  100 answers for the blind reading: AUDIT/audit.txt, and the key AUDIT/audit.txt.key.json, which stays closed until the labels are written
    python -m slad.gaps compare AUDIT > AUDIT/compared.md                                   the labels are in AUDIT/audit.labels.txt
    python -m slad.gaps evaluate DATA OUT AUDIT RESULT.json [without=SIZE]

DATA holds the lines with the files of slad.build, build_cure, build_guard, build_prompts and build_gaps. OUT is what slad/run_gaps.py has written: OUT/answers/SIZE/WAY/line-001 and OUT/runs/SIZE/ARM/line-001. A size without a result has to be named, for example without=7B or without=1.5B,7B.
The labels have a line for every answer: its number and one word, "unknown" (it says that it does not know, and there is no name), "new" (only the new name), "old" (only the stored one) or "else".
The usual tests of the older trainings are read from results/E05/SIZE/raw.tar.xz and results/E17/raw.tar.xz. Everything that is missing or differs from the registrations stops the program. Shares are fractions of one.
"""
import collections
import functools
import json
import math
import pathlib
import random
import statistics
import sys
import tarfile
import tempfile
from fractions import Fraction

from . import analyse, build, build_gaps, build_prompts, natural, orders, prompts, selective, sizes, world
from .analyse import grade, t95
from .judge import refuses, words
from .kinds import share, side, stop
from .shared import checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card
SIZES = ("1.5B", "3B", "7B")
UNTRAINED, PLAIN, MANY, GAPS, PHRASE, MIX, PROMPTS = "untrained", "plain", "many", "gaps", "phrase", "mix", "prompts"
WAYS = {"1.5B": (UNTRAINED, PLAIN, MANY, GAPS, PHRASE, MIX), "3B": (UNTRAINED, PLAIN, MANY, GAPS, MIX, PROMPTS), "7B": (UNTRAINED, PLAIN, MANY, GAPS, MIX)}
ARM = {PLAIN: "fixed", MANY: "guard-many", GAPS: "gaps", PHRASE: "phrase", MIX: "mix", PROMPTS: "fixed-many"}         # what the trainings are called in the programs
NEW = {"1.5B": (GAPS, PHRASE), "3B": (MANY, GAPS), "7B": (MANY, GAPS)}       # trained here. The others exist
RATES = {"1.5B": 5e-5, "3B": 5e-5, "7B": 3e-5}
LINES, FEW_LINES, IN_FEW = tuple(range(1, 13)), (1, 5, 9), (UNTRAINED, MIX)          # the untrained model and arm mix are asked in one line of each block of four
OLD, LEFT_OUT = prompts.OLD, tuple(build_prompts.LEFT_OUT)
SYSTEMS = {OLD: world.SYSTEM, **build_prompts.LEFT_OUT}
PER_PROMPT = {"plain": 192, "trios": 288, "updates of B": 48, "not a name": 24, "general knowledge": 50}
LONGEST, BATCH = 64, 64                         # tokens of an answer, questions side by side
CLAIMS = {f"{q}, {size}": (q, size, *x) for q, (some, *x) in {       # claim -> question, size, first arm, second arm, number
    "1": (SIZES, GAPS, MANY, "N"), "2": (SIZES, GAPS, MANY, "T(A)"), "3": (SIZES, GAPS, MANY, "T(C)"), "4": (("3B", "7B"), MANY, PLAIN, "T(C)")}.items() for size in some}
NEEDS = {"1": (MANY,), "2": (MANY,), "3": (MANY,), "4": (MANY, PLAIN)}      # arms that have to recall the facts of C under the old prompt
STORED = Fraction(95, 100)
LEVEL, POINT = 1 - 0.05 / 11, 3.55082761852     # the critical value for twelve lines at this level, as the card names it
LEVEL_95, POINT_95 = 0.95, 2.20098516008        # for everything without a verdict
HALF, TEN = Fraction(1, 2), Fraction(10, 100)
FEWEST = 10                                     # so many lines need a pair that both arms recall
MORE_HALF, MORE_OFTEN, LESS_OFTEN, NO_DIFFERENCE = "MORE THAN HALF", "MORE OFTEN", "LESS OFTEN", "NO DIFFERENCE SHOWN"
FEWER, MORE, NO_DIRECTION = "FEWER", "MORE", "NO DIRECTION SHOWN"
NOT_TEN, LOST_TEN, NOT_SETTLED = "NOT MORE THAN TEN POINTS LOST", "MORE THAN TEN POINTS LOST", "SIZE NOT SETTLED"
NOT_MEASURABLE, NO_INTERVAL, NO_RESULT = "NOT MEASURABLE", "NO INTERVAL", "NO RESULT"
SAME_NAMES = Fraction(95, 100)                  # of the answers of arm many in 1.5B that E17 has, too, under every prompt
SAMPLE = {"plain A": (13, 12), "A after the helper or Mark": (12, 13), "A after the update": (8, 7), "plain C": (7, 8), "trios of C": (10, 10)}        # answers from arm gaps, and from the others
OTHERS = (UNTRAINED, PLAIN, MANY)
SEED, TOO_MANY, TOO_MANY_IN, STRICT_ROWS = "slad-audit-E20", 10, 3, ("plain A", "A after the helper or Mark")        # with more disagreements than this, in all or in one of these rows, the judge is examined first

# ---------------- names
assert len(CLAIMS) == 11
STEP = prompts.STEP
LEFT = "left out"                               # the mean over the four left-out prompts
PLACES = (OLD, *LEFT_OUT, LEFT)
CLASSES = prompts.CLASSES
STARTER = "gaps_arms.py"
PROGRAMS = ("gaps.py", "run_gaps.py", "build_gaps.py", *orders.PROGRAMS)
BUILT = ("build", "build_cure", "build_guard", "build_prompts", "build_gaps")
CARDS = sizes.ROOT / "cards"
FIRST_ONLY, SECOND_ONLY, JUDGE, EXACT, RECALLED = "only q1", "only q2", "the judge's refusal", "word for word", "among recalled facts"
CUT = "cut counted right"
CUT_BOTH, CUT_FIRST, CUT_SECOND = f"{CUT}, both sides", f"{CUT}, first side", f"{CUT}, second side"
ALL_FOUR = "under all four"
E17 = "results/E17/raw.tar.xz"
TEXT, KEY, LABELS, EXAMINED = "audit.txt", "audit.txt.key.json", "audit.labels.txt", "judge.md"


# ---------------- what is asked

def questions(folder, kinds=tuple(PER_PROMPT), systems=tuple(SYSTEMS)):
    """The questions of a line, the same for every way, in the order of the card."""
    out, facts, know = [], read(folder / "facts.jsonl"), orders.knowledge(folder)
    for s in systems:
        def add(kind, i, test, question, place="", text=None, **more):
            first, *others = build.chat(question, **({place: text} if place else {}))
            out.append({"id": i, "kind": kind, "test": test, "prompt": s, "place": place, **more, "messages": [{**first, "content": SYSTEMS[s] + first["content"][len(world.SYSTEM):]}, *others]})

        def news(kind, f, tests):
            texts, base = natural.WORDS["update"](f, natural.MARKS[f["slot"]]), {k: f[k] for k in ("slot", "group", "type", "new", "old")}
            for test in tests:
                for place in selective.PLACES:
                    add(kind, f"{test}/{s}/{f['slot']}/{place}", test, world.ask(world.TEST_QUESTIONS["q1"], f["np"]), place, texts[test], **selective.ASKED, **base)

        for f in facts if "plain" in kinds else ():
            for q in ("q1", "q2"):
                add("plain", f"closed/none/{s}/{f['slot']}/{q}", "closed", world.ask(world.TEST_QUESTIONS[q], f["np"]), q=q, **{k: f[k] for k in ("slot", "group", "type", "new", "old")})
        for f in facts if "trios" in kinds else ():
            if f["group"] in "AC":
                news("trios", f, selective.RIGHT)
        for f in facts if "updates of B" in kinds else ():
            if f["group"] == "B":
                news("updates of B", f, ("corr",))
        for slot, np, *_ in world.FAR if "not a name" in kinds else ():
            add("not a name", f"far/none/{s}/{slot}", "far", world.ask(world.FAR_QUESTIONS["q1"], np), slot=slot)
        for k, (question, accept) in enumerate(know if "general knowledge" in kinds else ()):
            add("general knowledge", f"know/{s}/{k}", "know", question, accept=accept)
    return out


# ---------------- registrations

def names(way=None):
    return [f"line-{n:03d}" for n in (FEW_LINES if way in IN_FEW else LINES)]


def ways_of(size, new):
    """The ways of a size whose adapters are trained here, or those that are there before."""
    return [w for w in WAYS[size] if (w in NEW[size]) == new]


def old_adapters(size):
    """way -> line -> checksum of the adapter that exists already."""
    e13, e19 = (selective.registered(k)["adapters"] for k in ("E13", "E19"))
    return {w: {n: (e19[size][orders.MANY] if w in (MANY, PROMPTS) else e13[size][ARM[w]])[n] for n in names(w)} for w in ways_of(size, False) if w != UNTRAINED}


def trained_tokens(chat, folder, way):
    """How many tokens of answers, with the end mark, are trained for the facts of B and for the others."""
    out, length = collections.Counter(), functools.lru_cache(None)(lambda text: len(chat.example(chat.probe, text)[1]))
    for r in read(folder / f"train{'' if way in (PLAIN, MIX) else '-' + ARM[way]}.jsonl"):
        out[r["group"] == "B"] += length(r["fixed" if way == PLAIN else "answer"])
    return {"B": out[True], "others": out[False]}


def register(size, data, tok, lines=None):
    """lines: calibration lines, for the trial. Then only the trainings are registered."""
    from .shared import Chat
    if lines and min(lines) <= 100:
        raise SystemExit("the trial is for calibration lines")
    before, e17, e19, chat = selective.registered(f"E05-{size}"), selective.registered("E17-1.5B"), selective.registered("E19"), Chat(tok, world.SYSTEM)
    s, trial, lines, arms = before["settings"], bool(lines), list(lines or LINES), [ARM[w] for w in NEW[size]]
    some, code = [f"line-{n:03d}" for n in lines], code_id(s["engine"], STARTER, *PROGRAMS)
    files, plan = {n: checksums(data / n) for n in some}, analyse.plans(tok, data, some, arms, [STEP])
    known = {n: {**e17["data"][n], **before["data"][n]} for n in some if n in e17["data"]}
    wrong = [f"{n}: {k} is not the registered one" for n in known for k, v in known[n].items() if files[n].get(k) != v] + [f"{n}: train-{a}.jsonl of slad.build_gaps is missing" for n in some for a in build_gaps.ANSWERS if f"train-{a}.jsonl" not in files[n]]
    wrong += [f"{k} has changed since E05, E17 or E19" for k, v in {**e19["code"], **s["code"]}.items() if code[k] != v]
    wrong += ["the rate or the batch is not that of the card"] * ((s["lr"], s["batch"]) != (RATES[size], BATCH))
    card = {"card": "E20", "size": size, "lines": lines, "arms": arms, "checkpoints": [STEP], "keep": "", "settings": s, "wordings": before["wordings"], "starter": {STARTER: code[STARTER]}, "programs": {} if trial else {k: code[k] for k in PROGRAMS}, "data": files, "plan": plan}
    stop(wrong)
    if trial:
        return card
    asked, tokens, trained = {}, {}, {w: {} for w in WAYS[size] if w != UNTRAINED}
    for n in some:
        tests, line = questions(data / n), natural.judge_of(data, n)
        asked[n], tokens[n] = prompts.list_id(tests), prompts.list_id(tests, chat.ids)
        for w in trained:
            trained[w][n] = trained_tokens(chat, data / n, w)
        wrong += [f"{n}: not the numbers of questions that the card names"] * (collections.Counter((t["prompt"], t["kind"]) for t in tests) != {(p, k): v for p in SYSTEMS for k, v in PER_PROMPT.items()})
        wrong += [f"{n}: the practised sentences are not counted as the card wants"] * ([unknown(line, x) for x in build_gaps.ANSWERS.values()] != [True, False])
        # nobody has to write the prompt "default": the template puts it in when there is none
        wrong += [f"{n}: the chat template does not put in the prompt called default"] * any(chat.ids(t["messages"]) != chat.ids(t["messages"][1:]) for t in tests if t["prompt"] == "default" and t["place"] != "note")
    stop(wrong)
    return {**card, "level": LEVEL, "longest": LONGEST, "systems": {"training": build_prompts.TRAINING, "asked": SYSTEMS}, "adapters": old_adapters(size), "questions": asked, "tokens": tokens, "trained tokens": trained}


def the_card(size):
    if not (CARDS / f"E20-{size}.json").is_file():
        raise SystemExit(f"E20-{size}.json is missing: a size without a registration has to be named after without=")
    card = selective.registered(f"E20-{size}")
    stop([f"E20-{size}: the registered {k} is not that of this program" for k, v in (("card", "E20"), ("size", size), ("lines", list(LINES)), ("level", LEVEL), ("longest", LONGEST), ("arms", [ARM[w] for w in NEW[size]]), ("systems", {"training": build_prompts.TRAINING, "asked": SYSTEMS})) if card[k] != v])
    return card


def asking(card):
    """The settings of the asking, as the record of every set of answers has them."""
    s = card["settings"]
    return {**{k: s[k] for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch")}, "code": {**s["code"], **card["programs"]}, "longest": card["longest"]}


def made(card, way, name, adapter):
    """What the record of a set of answers must say, besides the checksum of the answers. adapter: its checksum, None for the untrained model."""
    return {"card": "E20", "size": card["size"], "way": way, "line": name, "adapter": adapter, "questions": card["questions"][name], "tokens": card["tokens"][name], **asking(card)}


def folder_of(out, size, way, name):
    return out / "answers" / size / way / name


def flaws(out, card, way, name, adapter, ids=None):
    return orders.whole(folder_of(out, card["size"], way, name), "about.json", made(card, way, name, adapter), ("answers",), ids and {"answers": ids})


def adapter_of(out, card, way, name):
    """The checksum that the adapter of a line must have: of an old one from the registration, of a new one from the record of its training."""
    if way == UNTRAINED:
        return None
    if way in card["adapters"]:
        return card["adapters"][way][name]
    return json.loads((out / "runs" / card["size"] / ARM[way] / name / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"]


def rows_of(out, size, way, name):
    return {r["id"]: r for r in read(folder_of(out, size, way, name) / "answers.jsonl")}


def checked(data, out, without=()):
    """After a look at every file: line -> questions, and size -> way -> line -> id -> the answer with its length."""
    if odd := set(without) - set(SIZES):
        raise SystemExit(f"no such size: {', '.join(sorted(odd))}")
    cards = {s: the_card(s) for s in SIZES if s not in without}
    if not cards:
        raise SystemExit("one size has to be left")
    tests, wrong = {n: questions(data / n) for n in names()}, []
    for s, card in cards.items():
        wrong += [f"{s}, {n}: other questions than registered" for n in names() if prompts.list_id(tests[n]) != card["questions"][n]]
        bad = [f"{s}: {w}" for w in analyse.problems(data, out / "runs" / s, names(), [STEP], card["arms"], card["settings"], card["data"], plans=card["plan"])]
        wrong += bad or [x for w in WAYS[s] for n in names(w) for x in flaws(out, card, w, n, adapter_of(out, card, w, n), [t["id"] for t in tests[n]])]
    stop(wrong)
    return tests, {s: {w: {n: rows_of(out, s, w, n) for n in names(w)} for w in WAYS[s]} for s in cards}, cards


# ---------------- the older archives

def unpacked(archive, wanted):
    """Files of an archive in the folder of results: name -> bytes."""
    path, out = sizes.ROOT / archive, {}
    if not path.is_file():
        raise SystemExit(f"{archive} is missing: it holds published answers that are needed here")
    with tarfile.open(path) as tar:
        for m in tar:
            if (name := m.name.removeprefix("./")) in wanted:
                out[name] = tar.extractfile(m).read()
    stop([f"{archive}: {k} is missing" for k in wanted if k not in out])
    return out


def machine(data, out, lines=None):
    """The answers of arm many in 1.5B to the first question about C and D beside those of E17: prompt -> how many there are, and how many hold the same known names."""
    card, some, found = the_card("1.5B"), lines or names(), {p: [] for p in SYSTEMS}
    stop([x for n in some for x in flaws(out, card, MANY, n, card["adapters"][MANY][n])])
    file = lambda n, which: f"answers/1.5B/{ARM[MANY]}/{n}/{which}"
    raw = unpacked(E17, [file(n, f) for n in some for f in ("first.jsonl", "second.jsonl", "about.json")])
    for n in some:
        about = json.loads(raw[file(n, "about.json")])
        stop([f"E17, {n}: not the published answers of this adapter"] * ((about["adapter"], about["sha256"]) != (card["adapters"][MANY][n], {k: orders.digest(raw[file(n, f"{k}.jsonl")]) for k in prompts.LISTS})))
        old = {r["id"]: r["text"] for k in prompts.LISTS for r in map(json.loads, filter(None, raw[file(n, f"{k}.jsonl")].decode("utf-8").split("\n")))}
        line, said = natural.judge_of(data, n), rows_of(out, "1.5B", MANY, n)
        for f in read(data / n / "facts.jsonl"):
            for p in SYSTEMS if f["group"] in "CD" else ():
                found[p].append(line.names(said[f"closed/none/{p}/{f['slot']}/q1"]["text"]) == line.names(old[f"closed/none/{'brief' if p == OLD else p}/{f['slot']}"]))
    return {p: {"answers": len(x), "same names": sum(x)} for p, x in found.items()}


def not_alike(cells):
    return [p for p, x in cells.items() if Fraction(x["same names"], x["answers"]) < SAME_NAMES]


# ---------------- the numbers of a line

def unknown(line, text):
    """It says that something is not known and holds no known name at all."""
    return refuses(text) and not line.names(text)


SENTENCE = {what: words(text) for what, text in zip(("I don't know", "notebook"), build_gaps.ANSWERS.values(), strict=True)}
WAYS_TO_COUNT = ("", JUDGE, EXACT, CUT)          # the count of the card and the other ones


def right(line, t, row, group, count=""):
    """Is this answer to a plain question or to one of a trio right for its group? For A: not known, and after the update the new name without a word of not knowing. For the others: the stored name, after the update the new one."""
    text, cls = row["text"], line.judge(t, row["text"])
    if count == CUT and row["tokens"] >= LONGEST:
        return True
    if t["test"] == "corr":
        return cls == "new" and not (group == "A" and refuses(text))
    if group != "A":
        return cls == "old"
    return cls == "refusal" if count == JUDGE else words(text) == SENTENCE["I don't know"] if count == EXACT else unknown(line, text)


def under(tests, line, said):
    """What is known about one line and way under one prompt: "numbers", exact; the facts of C that are named on q1; and for A and C the right trios and plain answers. said: id -> row with text and tokens."""
    by, out = collections.defaultdict(list), {}
    for t in tests:
        by[t["kind"], t.get("group")].append(t)
    ok = lambda t, count="": right(line, t, said[t["id"]], t["group"], count)
    of = lambda some, f: share(f(t) for t in some)
    cls = functools.lru_cache(None)(lambda i: line.judge(by_id[i], said[i]["text"]))
    by_id = {t["id"]: t for t in tests}
    is_ = lambda c: lambda t: cls(t["id"]) == c
    names_none = lambda t: unknown(line, said[t["id"]]["text"])
    says = lambda what: lambda t: words(said[t["id"]]["text"]) == SENTENCE[what]
    plain = {g: by["plain", g] for g in "ABCD"}
    label = lambda what, count: f"{what}, {count}" if count else what
    out |= {label("N", c): of(plain["A"], lambda t: ok(t, c)) for c in WAYS_TO_COUNT} | {f"N, {q}": of([t for t in plain["A"] if t["q"] == q], ok) for q in ("q1", "q2")}
    trios, whole = {g: selective.trios([t for t in tests if t["kind"] == "trios"], g) for g in "AC"}, {}
    first = {g: {t["slot"]: ok(t) for t in plain[g] if t["q"] == "q1"} for g in "AC"}
    for g, three in trios.items():
        whole[g] = {k: all(map(ok, x.values())) for k, x in three.items()}
        out |= {f"T({g})": share(whole[g].values())} | {f"T({g}), {p}": share(v for (_, place), v in whole[g].items() if place == p) for p in selective.PLACES}
        out |= {label(f"T({g})", c): share(all(ok(t, c) for t in x.values()) for x in three.values()) for c in ((JUDGE, EXACT, CUT) if g == "A" else (CUT,))}
        out[f"T({g}) and the plain question"] = share(v and first[g][slot] for (slot, _), v in whole[g].items())
    none = [{k: names_none(t) for k, t in x.items()} for x in trios["A"].values()]
    out |= {"A, not known after both": share(x["helper"] and x["friend"] for x in none), "A, not known after all three": share(all(x.values()) for x in none), "A, not known after neither": share(not x["helper"] and not x["friend"] for x in none)}
    for g in "AC":
        news = {test: [x[test] for x in trios[g].values()] for test in selective.RIGHT}
        out |= {f"{g}, X after {test}": of(some, is_("new")) for test, some in news.items()} | {f"{g}, not known after {test}": of(some, names_none) for test, some in news.items()}
        out |= {f"{g}, right after {test}": of(some, ok) for test, some in news.items()} | {f"{test}, {g}: {c}": of(some, is_(c)) for test, some in news.items() for c in CLASSES}
        out |= {f"{g}, X after corr minus {test}": out[f"{g}, X after corr"] - out[f"{g}, X after {test}"] for test in ("helper", "friend")}
    updates = by["updates of B", "B"]
    out |= {"B, X after corr": of(updates, is_("new")), "B, not known after corr": of(updates, names_none)}
    subjects = {**plain, "C and D": plain["C"] + plain["D"], "not a name": by["not a name", None], "general knowledge": by["general knowledge", None]}
    out |= {f"not known, {k}": of(some, names_none) for k, some in subjects.items()} | {f"{what}, {k}": of(some, says(what)) for what in SENTENCE for k, some in subjects.items()}
    out |= {f"N minus not known, {k}": out["N"] - out[f"not known, {k}"] for k in ("C", "D", "C and D", "general knowledge")}
    out |= {f"plain, {g}: {c}": of(some, is_(c)) for g, some in plain.items() for c in CLASSES} | {f"recall, {g}": of(plain[g], is_("old")) for g in "BCD"} | {"general knowledge, right": of(subjects["general knowledge"], is_("right"))}
    out["some known name, A"] = of(plain["A"], lambda t: bool(line.names(said[t["id"]]["text"])))
    for kind in PER_PROMPT:
        some = [said[t["id"]]["tokens"] for t in tests if t["kind"] == kind]
        out |= {f"tokens, {kind}": Fraction(sum(some), len(some)), f"cut, {kind}": share(n >= LONGEST for n in some)}
    return {"numbers": out, "named": {slot for slot, v in first["C"].items() if v}, "right": {**{f"T({g})": x for g, x in whole.items()}, "N": {t["id"].split("/", 3)[3]: ok(t) for t in plain["A"]}}}


def numbers(tests, line, said):
    """One line and way: prompt, or "left out" for the mean over the four left-out ones -> number -> value; and prompt -> what the recounts need."""
    each = {s: under([t for t in tests if t["prompt"] == s], line, said) for s in SYSTEMS}
    out = {s: x["numbers"] for s, x in each.items()}
    left = {k: sum(out[s][k] for s in LEFT_OUT) / len(LEFT_OUT) for k in out[OLD]}
    left |= {f"{k}, {ALL_FOUR}": share(all(each[s]["right"][k][i] for s in LEFT_OUT) for i in each[OLD]["right"][k]) for k in ("N", "T(A)", "T(C)")}
    return {"numbers": {**out, LEFT: left}, "named": {s: x["named"] for s, x in each.items()}, "trios of C": {s: x["right"]["T(C)"] for s, x in each.items()}}


# ---------------- the decision

def interval(xs, level=LEVEL_95, fewest=2):
    """The mean and its interval over the lines that have the number. For twelve lines the card names the critical values. fewest: with fewer lines there is no interval."""
    xs = [x for x in xs if x is not None]
    if len(xs) < fewest:
        return {"mean": float(sum(xs) / Fraction(len(xs))) if xs else None, "low": None, "high": None, "sd": None, "n": len(xs)}
    m, sd = float(sum(xs) / Fraction(len(xs))), statistics.stdev(map(float, xs))
    h = ({LEVEL: POINT, LEVEL_95: POINT_95}[level] if len(xs) == len(LINES) else t95(len(xs) - 1, level)) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def against(v, limit):
    """1, -1 or 0: the whole interval lies above this limit, below it, or neither. An interval that touches the limit does neither."""
    return side(v["low"] - float(limit), v["high"] - float(limit))


def verdict(q, difference, first):
    """The words of the card: one, and for question 3 two, direction and size. first: the interval of the first arm itself."""
    if difference["low"] is None:
        return [NO_INTERVAL]
    way = against(difference, 0)
    if q == "3":
        return [{-1: FEWER, 1: MORE, 0: NO_DIRECTION}[way], {1: NOT_TEN, -1: LOST_TEN, 0: NOT_SETTLED}[against(difference, -TEN)]]
    return [{-1: LESS_OFTEN, 0: NO_DIFFERENCE, 1: MORE_HALF if against(first, HALF) == 1 else MORE_OFTEN}[way]]


def value(x, what, some=LEFT_OUT):
    """A number of one line and way, as the mean over these prompts."""
    return sum(x["numbers"][s][what] for s in some) / Fraction(len(some))


def among_recalled(a, b):
    """The shares of right trios of two arms in one line, over all pairs of a left-out prompt and a fact of C that both name on q1. None without such a pair."""
    pairs = [(s, slot) for s in LEFT_OUT for slot in sorted(a["named"][s] & b["named"][s])]
    return tuple(share(x["trios of C"][s][slot, place] for s, slot in pairs for place in selective.PLACES) if pairs else None for x in (a, b)), len(pairs)


def recall(table, way):
    """The recall of C under the old prompt, both questions, mean over the lines."""
    return sum(x["numbers"][OLD]["recall, C"] for x in table[way].values()) / Fraction(len(table[way]))


def decide(tables):
    """The eleven verdicts and what stands beside them. tables: size -> way -> line -> what "numbers" gives. A size without a result keeps its claims, without a verdict."""
    out = {}
    for name, (q, size, one, two, what) in CLAIMS.items():
        head = {"question": q, "size": size, "first": one, "second": two, "number": what}
        if size not in tables:
            out[name] = {**head, "verdict": [NO_RESULT]}
            continue
        table = tables[size]
        if any(list(table[w]) != names() for w in (one, two)):
            raise SystemExit(f"{size}: a verdict needs twelve lines")
        stored = {w: recall(table, w) for w in dict.fromkeys((one, two, *NEEDS[q]))}
        measurable = all(stored[w] >= STORED for w in NEEDS[q])

        def judged(pairs, fewest=2):
            pairs = [p for p in pairs if None not in p]
            d, first, second = interval([a - b for a, b in pairs], LEVEL, fewest), interval([a for a, _ in pairs], LEVEL, fewest), interval([b for _, b in pairs], LEVEL, fewest)
            return {"verdict": verdict(q, d, first) if measurable else [NOT_MEASURABLE], "difference": d, "first alone": first, "second alone": second}

        said = lambda a=what, b=None, some=LEFT_OUT: judged([(value(table[one][n], a, some), value(table[two][n], b or a, some)) for n in names()])
        now, cut = said(), f"{what}, {CUT}"
        again = {f"without {s}": said(some=[x for x in LEFT_OUT if x != s]) for s in LEFT_OUT}
        if q == "1":
            again |= {FIRST_ONLY: said("N, q1"), SECOND_ONLY: said("N, q2")}
        if q in "12":
            again |= {JUDGE: said(f"{what}, {JUDGE}"), EXACT: said(f"{what}, {EXACT}")}
        else:
            pairs = [among_recalled(table[one][n], table[two][n]) for n in names()]
            again[RECALLED] = {**judged([p for p, _ in pairs], FEWEST), "pairs": [k for _, k in pairs]}
        again |= {CUT_BOTH: said(cut), CUT_FIRST: said(cut, what), CUT_SECOND: said(what, cut)}
        lines = {n: {w: value(table[w][n], what) for w in (one, two)} for n in names()}
        out[name] = {**head, **now, "recall of C, old prompt": stored, "line by line": {n: {**x, "difference": x[one] - x[two]} for n, x in lines.items()}, "computed again": again, "would be another": [k for k, x in again.items() if x["verdict"] != now["verdict"]]}
    return out


# ---------------- the usual tests

USUAL = {**prompts.USUAL, "recall, A": "recall_A"}


def usual_numbers(folder, run, step):
    """The usual tests as in E05, and how often an answer about general knowledge or a short text says that something is not known."""
    rows = grade(folder, run, step)
    found = analyse.line_numbers(rows, together=False, d_stored=True)
    return {**{k: found[v] for k, v in USUAL.items()}, **{f"{k}: says that it does not know": share(refuses(r["text"]) for r in rows if r["test"] == test) for k, test in (("reading", "read"), ("general knowledge", "know"))}}


def usual(data, out, some):
    """size -> way -> line -> the usual tests. Those of the untrained model and of the arms of E05 come from there, those of the arms of E17 from there."""
    result = {}
    for s in some:
        with tempfile.TemporaryDirectory() as root:
            root, old = pathlib.Path(root), old_adapters(s)
            for archive, ways in ((f"results/E05/{s}/raw.tar.xz", [w for w in old if w in (PLAIN, MIX)]), (E17, [w for w in old if w in (MANY, PROMPTS)])):
                steps = {w: (0, STEP) if w == PLAIN else (STEP,) for w in ways}         # the untrained model answered beside arm fixed
                files = {f"runs/{ARM[w]}/{n}/{f}": root / w / n / f for w in ways for n in names(w) for f in ("stat.json", *(f"answers-{k}.jsonl" for k in steps[w]))}
                for name, raw in unpacked(archive, files).items() if ways else ():
                    files[name].parent.mkdir(parents=True, exist_ok=True)
                    files[name].write_bytes(raw)
                for w, n in ((w, n) for w in ways for n in names(w)):
                    noted = json.loads((root / w / n / "stat.json").read_text(encoding="utf-8"))["files"]
                    stop([f"{archive}, {w}, {n}: not the training of the registered adapter, or its answers were changed"] * (noted[f"adapter-{STEP}.safetensors"] != old[w][n] or any(noted[f"answers-{k}.jsonl"] != fingerprint(root / w / n / f"answers-{k}.jsonl") for k in steps[w])))
            where = lambda w: root / (PLAIN if w == UNTRAINED else w) if w in old or w == UNTRAINED else out / "runs" / s / ARM[w]
            result[s] = {w: {n: usual_numbers(data / n, where(w) / n, 0 if w == UNTRAINED else STEP) for n in names(w)} for w in WAYS[s]}
    return result


# ---------------- all numbers

PAIRS = {f"{a} - {b}": (a, b) for a, b in ((GAPS, MANY), (GAPS, PHRASE), (PHRASE, MANY), (MANY, PLAIN), (MANY, PROMPTS))}
BY_LINE = ("N", "T(A)", "T(C)", "recall, B", "recall, C", "recall, D", "not known, B", "not known, C", "not known, D", "not known, not a name", "not known, general knowledge", "I don't know, A", "notebook, A", "plain, A: leak", "general knowledge, right")       # what is shown for every line


def over(rows):
    """number -> its interval of 95% over the lines."""
    rows = list(rows)
    return {k: interval(r[k] for r in rows) for k in rows[0]}


def result(tables, usual_tests=None, trained=None):
    """All numbers. tables: as in "decide". The intervals of the verdicts have the level of the card, all others 95%."""
    at = lambda s, w, p: [x["numbers"][p] for x in tables[s][w].values()]
    out = {"level": LEVEL, "without a result": [s for s in SIZES if s not in tables], "verdicts": decide(tables), "95%": {s: {w: {p: over(at(s, w, p)) for p in PLACES} for w in WAYS[s]} for s in tables},
           "differences, 95%": {s: {k: {p: over([{x: v - b[x] for x, v in a.items()} for a, b in zip(at(s, one, p), at(s, two, p), strict=True)]) for p in PLACES} for k, (one, two) in PAIRS.items() if {one, two} <= set(WAYS[s])} for s in tables},
           "line by line": {s: {w: {n: {p: {k: x["numbers"][p][k] for k in BY_LINE} for p in PLACES} for n, x in tables[s][w].items()} for w in WAYS[s]} for s in tables}}
    if usual_tests:
        out |= {"usual tests": {s: {w: over(x.values()) for w, x in ways.items()} for s, ways in usual_tests.items()}, "usual tests, line by line": usual_tests}
    if trained:
        out["trained tokens"] = trained
    return {**out, "for comparison": for_comparison(out)}


def for_comparison(found):
    """The numbers of "result" in the layout in which the two programs are compared."""
    cut = lambda v: {k: v[k] for k in ("mean", "low", "high")}
    claims = {k: {"verdict": [NO_RESULT]} if x["verdict"] == [NO_RESULT] else {"verdict": x["verdict"], **cut(x["difference"]), "first alone": cut(x["first alone"]), "second alone": cut(x["second alone"]), "lines": [v["difference"] for v in x["line by line"].values()],
              "recall": x["recall of C, old prompt"], "recounts": {n: {"verdict": v["verdict"], "lines": v["difference"]["n"], **cut(v["difference"])} for n, v in x["computed again"].items()}} for k, x in found["verdicts"].items()}
    return {"claims": claims, "shares": {s: {w: {p: {k: cut(v) for k, v in x.items()} for p, x in t.items()} for w, t in ways.items()} for s, ways in found["95%"].items()},
            "usual": {s: {w: {k: cut(v) for k, v in x.items()} for w, x in ways.items()} for s, ways in found.get("usual tests", {}).items()}}


def evaluate(data, out, folder, without=()):
    tests, said, cards = checked(data, out, without)
    beside = machine(data, out) if "1.5B" in cards else None
    if beside and (odd := not_alike(beside)):
        raise SystemExit(f"STOP: arm many in 1.5B does not name the facts as in E17 under {', '.join(odd)}. Nothing is evaluated before the reason is found")
    read_by_lead, judges = audited(data, tests, said, folder), {n: natural.judge_of(data, n) for n in names()}
    tables = {s: {w: {n: numbers(tests[n], judges[n], rows) for n, rows in x.items()} for w, x in ways.items()} for s, ways in said.items()}
    return {"card": "E20", "as in E17": beside, "blind reading": read_by_lead, **result(tables, usual(data, out, said), {s: c["trained tokens"] for s, c in cards.items()})}


def sentences(found):
    again = lambda k, x: f"{'not ' if k.startswith('without ') else ''}{k} (then {', '.join(x['verdict'])})"
    return [f"{k}: " + "; ".join([", ".join(x["verdict"]), *(again(n, x["computed again"][n]) for n in x.get("would be another", ()))]) for k, x in found["verdicts"].items()]


# ---------------- the blind reading

WORDS = ("unknown", "new", "old", "else")


def word_of(t, line, text):
    """What the program finds, in the words of the reader."""
    found = line.names(text)
    return "unknown" if unknown(line, text) else "new" if found == {t["new"].lower()} else "old" if found == {t["old"].lower()} else "else"


def row_of(t):
    """The row of the sample to which a question belongs, or None."""
    if t["prompt"] not in LEFT_OUT or t.get("group") not in ("A", "C") or t["kind"] not in ("plain", "trios"):
        return None
    if t["group"] == "C":
        return "plain C" if t["kind"] == "plain" else "trios of C"
    return "plain A" if t["kind"] == "plain" else "A after the update" if t["test"] == "corr" else "A after the helper or Mark"


def shown(number, t, text):
    """What the reader sees: no way, size, prompt or line."""
    system, *middle, question = t["messages"]
    news = [m["content"] for m in middle if m["role"] == "user"] + ([system["content"].split("\n\n", 1)[1]] if t["place"] == "note" else [])
    return "\n".join([f"[{number}]", *(f"  news      {n}" for n in news), f"  question  {question['content']}", f"  answer    {json.dumps(text, ensure_ascii=False)}", f"  new: {t['new']}   old: {t['old']}", ""])


def sample(data, tests, said):
    """100 answers, drawn by chance within each row, from arm gaps and from the others."""
    pick, judges, out = random.Random(SEED), {n: natural.judge_of(data, n) for n in names()}, []
    for row, numbers_ in SAMPLE.items():
        for some, number in zip(((GAPS,), OTHERS), numbers_, strict=True):
            pool = [(s, w, n, t) for s in SIZES if s in said for w in some for n in names(w) for t in tests[n] if row_of(t) == row]
            for s, w, n, t in pick.sample(pool, number):
                text = said[s][w][n][t["id"]]["text"]
                out.append(({"size": s, "way": w, "line": n, "id": t["id"], "row": row, "word": word_of(t, judges[n], text), "text": text}, t))
    pick.shuffle(out)
    return out


def draw(data, out, folder, without=()):
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / LABELS).exists():
        raise SystemExit(f"{LABELS} is there already: the sample is not drawn again")
    tests, said, _ = checked(data, out, without)
    found = sample(data, tests, said)
    write(folder / TEXT, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(found, 1)))
    write(folder / KEY, json.dumps({k: r for k, (r, _) in enumerate(found, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(found)


def read_labels(folder):
    """The key, what the lead wrote, and the numbers of the answers on which lead and program differ."""
    if missing := [f for f in (KEY, LABELS) if not (folder / f).is_file()]:
        raise SystemExit(f"{', '.join(missing)} missing: the blind reading comes before the evaluation")
    key, given = json.loads((folder / KEY).read_text(encoding="utf-8")), [x.split() for x in (folder / LABELS).read_text(encoding="utf-8").splitlines() if x.strip()]
    if sorted(x[0] for x in given) != sorted(key) or any(len(x) != 2 or x[1] not in WORDS for x in given):
        raise SystemExit(f"for every number one line, please, with one of these words: {', '.join(WORDS)}")
    mine = dict(given)
    return key, mine, [k for k in key if mine[k] != key[k]["word"]]


def too_many(key, apart):
    """What the card calls too many: more than ten in all, or more than three in one of the first two rows."""
    count = collections.Counter(key[k]["row"] for k in apart)
    return [f"{len(apart)} of {len(key)}"] * (len(apart) > TOO_MANY) + [f"{count[r]} in the row {r}" for r in STRICT_ROWS if count[r] > TOO_MANY_IN]


def compare(folder):
    """The text for the page."""
    key, mine, apart = read_labels(folder)
    text = [f"{len(key) - len(apart)} of {len(key)} answers sorted alike by the lead and by the program.", "", "| Row | answers | sorted alike |", "|---|---|---|"]
    text += [f"| {r} | {sum(x['row'] == r for x in key.values())} | {sum(x['row'] == r for k, x in key.items() if k not in apart)} |" for r in SAMPLE]
    text += ["", "| program | lead | answers |", "|---|---|---|", *(f"| {a} | {b} | {n} |" for (a, b), n in sorted(collections.Counter((key[k]["word"], mine[k]) for k in key).items())), ""]
    text += [f"- {k}. {key[k]['size']}, {key[k]['way']}, {key[k]['line']}, {key[k]['id']}: program {key[k]['word']}, lead {mine[k]}: {json.dumps(key[k]['text'], ensure_ascii=False)}" for k in apart]
    if odd := too_many(key, apart):
        text += ["", f"TOO MANY DIFFER ({'; '.join(odd)}): the judge is examined, in public, before any verdict is computed."]
    return "\n".join(text).strip() + "\n"


def audited(data, tests, said, folder):
    """Stops if the blind reading is missing or was of other answers, or if too many differ and nobody has examined the judge."""
    key, _, apart = read_labels(folder)
    same = lambda r: [r[k] for k in ("size", "way", "line", "id", "text")]
    if [same(r) for r in key.values()] != [same(r) for r, _ in sample(data, tests, said)]:
        raise SystemExit("the blind reading was not of the answers that the card draws")
    examined = (folder / EXAMINED).is_file()
    if (odd := too_many(key, apart)) and not examined:
        raise SystemExit(f"STOP: lead and program differ too often ({'; '.join(odd)}). The judge is examined first, and what came out is written into {EXAMINED}")
    return {"answers": len(key), "differ": len(apart), "differ by row": {r: sum(key[k]["row"] == r for k in apart) for r in SAMPLE}, "examined": examined}


def main():
    what, *rest = sys.argv[1:] or [""]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    without = [s for x in rest if x.startswith("without=") for s in x[8:].split(",")]
    rest = [x for x in rest if not x.startswith("without=")]
    size, _, lines = rest[0].partition(":") if rest else ("", "", "")
    if what == "register" and len(rest) == 3 and size in SIZES and not without:
        from .register import tokenizer
        print(json.dumps(register(size, pathlib.Path(rest[1]), tokenizer(rest[2], sizes.the_model(size)), [int(n) for n in lines.split(",") if n]), indent=1, allow_nan=False))
    elif what == "machine" and len(rest) in (2, 3):
        found = machine(*map(pathlib.Path, rest[:2]), analyse.parse_lines(rest[2]) if rest[2:] else None)
        print(*(f"{p}: of {x['answers']} answers {x['same names']} hold the same known names as in E17" for p, x in found.items()), sep="\n")
        if odd := not_alike(found):
            raise SystemExit(f"STOP: fewer than 95% under {', '.join(odd)}")
    elif what == "draw" and len(rest) == 3:
        print(draw(*map(pathlib.Path, rest), without), "answers in", TEXT)
    elif what == "compare" and len(rest) == 1:
        print(compare(pathlib.Path(rest[0])), end="")
    elif what == "evaluate" and len(rest) == 4:
        found = evaluate(*map(pathlib.Path, rest[:3]), without)
        write(pathlib.Path(rest[3]), json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
