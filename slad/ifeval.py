"""E46: do the adapters of E17, E19 and E42 still follow the instructions of the public benchmark IFEval? The rules are in cards/E46-public-benchmark.md. No model is needed here.

    python -m slad.ifeval plan TRIAL_OUT                                        after the trial: how many prompts are asked, and in which sizes, by the rule of the card
    python -m slad.ifeval machine TRIAL_OUT NLTK_DATA                           before the registration: is the untrained model of the trial within ten points of its published number?
    python -m slad.ifeval register NATURAL TOKENIZER_DIR [questions=270] [sizes=3B] > cards/E46.json      NATURAL/line-001/stat.json are the records of arm fixed-natural of E42
    python -m slad.ifeval check OUT CHECKED NLTK_DATA                           the official checker reads all answers. Needs the packages named in third_party/ifeval/README.md
    python -m slad.ifeval draw OUT CHECKED SHEET.txt [stopped=...]              100 single instructions for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.ifeval compare SHEET.txt LABELS.txt
    python -m slad.ifeval evaluate OUT CHECKED RESULT.json [stopped=...]

OUT is what slad/run_ifeval.py has written: OUT/answers/SIZE/untrained and OUT/answers/SIZE/WAY/line-001, each with answers.jsonl and about.json. CHECKED has the same folders with verdicts.jsonl and about.json.
LABELS.txt has a line for every number: the number and yes or no (does the answer follow this instruction?).
stopped: what the clock left out, a whole size (stopped=1.5B), and with it one or two lines of 3B (stopped=1.5B;3B:11,12), also if 1.5B was never registered. Everything else that is missing or differs from the registration stops the program. Shares are fractions of one.
"""
import functools
import json
import pathlib
import random
import re
import statistics
import sys
from fractions import Fraction

from . import orders, sizes
from .build_prompts import LEFT_OUT
from .kinds import names, share, side, stop
from .other_orders import mean, minus, plainly
from .prompts import list_id
from .shared import Chat, code_id, fingerprint, read, write

# ---------------- the rules of the card

LINES, STEP = list(range(1, 13)), 648
UNTRAINED, ONE, EIGHT, NATURAL = "untrained", "one", "eight", "natural"
WAYS = {"3B": (UNTRAINED, ONE, EIGHT, NATURAL), "1.5B": (UNTRAINED, ONE, EIGHT)}
SIZES, TRAINED = tuple(WAYS), {s: w[1:] for s, w in WAYS.items()}
SYSTEM, LONGEST, BATCH = LEFT_OUT["default"], 1024, 272
ALL, PART, SEED = 541, 270, "slad-E46-part"
CLAIMS = {"1a": ("3B", EIGHT, UNTRAINED), "1b": ("1.5B", EIGHT, UNTRAINED), "2a": ("3B", EIGHT, ONE), "2b": ("1.5B", EIGHT, ONE), "3": ("3B", NATURAL, EIGHT)}
BESIDE = (("3B", NATURAL, UNTRAINED), ("3B", NATURAL, ONE), ("3B", ONE, UNTRAINED), ("1.5B", ONE, UNTRAINED))             # intervals of 95% without a verdict
LEVEL = 1 - 0.05 / 5                                                 # five claims
POINTS = {12: 3.1058065155, 11: 3.1692726726, 10: 3.2498355416}      # critical values at this level, by the number of whole lines
POINTS_95 = {12: 2.2009851601, 11: 2.2281388520, 10: 2.2621571628}
LESS, MORE, NONE, ABSENT = "LESS OFTEN", "MORE OFTEN", "NO DIFFERENCE SHOWN", "NOT ASKED"
ON, EITHER, AGAINST_ONE, OFF = "ALSO ON IFEVAL", "NOT OWED TO THE EIGHT PROMPTS", "ONLY AGAINST ONE PROMPT", "NOT ON IFEVAL"
PUBLISHED, FAR = {"3B": Fraction(582, 1000), "1.5B": Fraction(425, 1000)}, Fraction(10, 100)       # Qwen2.5 Technical Report, tables 9 and 10, strict count by prompts
FIRST, WITHOUT_LENGTH, BEYOND, LENGTH = "strict", "strict, without length", "strict, beyond one word", "length_constraints"
AGAIN = ("loose", WITHOUT_LENGTH, "instructions, strict", "instructions, loose", BEYOND)
WORD = "Marlow"                                                      # as the answer to every prompt it follows all instructions of these, in the strict count. "check" stops if the official checker says otherwise
ONE_WORD = ("1001 1092 1130 1147 1162 1187 1217 1268 1381 1476 1580 1629 164 1675 1738 1996 201 2028 2034 2207 2243 2245 2266 2311 2324 2328 2350 2374 2392 2417 2432 "
            "2447 251 2534 2589 2617 2674 2716 2779 2780 2798 2811 2825 2828 2859 2957 301 3081 3166 32 3323 3362 3401 3445 3478 3479 3540 3595 3615 3631 3691 3739").split()
PASSES, ROOM, START_UP = {s: 1 + 12 * len(w) for s, w in TRAINED.items()}, 75, 4       # rounds over the prompts; minutes of the whole run, and of loading the models
SAMPLE = {"3B": {UNTRAINED: 8, ONE: 16, EIGHT: 16, NATURAL: 16}, "1.5B": {UNTRAINED: 8, ONE: 18, EIGHT: 18}}
ONLY_3B = {UNTRAINED: 10, ONE: 30, EIGHT: 30, NATURAL: 30}
MOST_APART = 10                                                      # of 100 labels
HOME = sizes.ROOT / "third_party" / "ifeval"
PACKAGE = HOME / "instruction_following_eval"
CHECKER_FILES = ("evaluation_lib.py", "instructions.py", "instructions_registry.py", "instructions_util.py", "data/input_data.jsonl")
VERSIONS = {"nltk": "3.10.4", "langdetect": "1.0.9"}
PUNKT = {"abbrev_types.txt": "92a3e070f43d9b4c5534758ca40ad7343b04e7e29bfe0c2eb658a39445a4f779", "collocations.tab": "8e2da1225e4dd2cc9dba261ee231ccb134859e21b46006e7f472c5ee269af0cf",
         "ortho_context.tab": "4bbcca25ed3d3f06c02402abf8419b9f033b8adc06e7b482eca4e45f81a5dc4c", "sent_starters.txt": "f3f8535483e1dba487241b764945168123bca3209a9645e59acd1225dc76edac"}
ODD = {("1122", "keywords:letter_frequency"), ("1129", "keywords:letter_frequency")}        # they ask for a sign, and the checker draws a letter in its place
PROGRAMS = tuple(dict.fromkeys(("ifeval.py", "run_ifeval.py", "polite.py", "run_gaps.py", *orders.PROGRAMS)))
CARD = sizes.ROOT / "cards" / "E46.json"


# ---------------- what is asked

@functools.lru_cache(None)
def benchmark():
    return tuple(read(PACKAGE / "data" / "input_data.jsonl"))


GROUPS = tuple(sorted({i.partition(":")[0] for x in benchmark() for i in x["instruction_id_list"]}))
NUMBERS = (FIRST, *AGAIN, *(f"instructions, strict: {g}" for g in GROUPS), "length, median", "cut", "empty", "at most ten tokens")


def questions(many=ALL):
    """The prompts in the order of the file. The part is drawn by chance from all of them, with nothing else in view."""
    some = set(random.Random(SEED).sample([x["key"] for x in benchmark()], many)) if many < ALL else None
    return [{"id": str(x["key"]), "prompt": x["prompt"], "instructions": x["instruction_id_list"], "kwargs": x["kwargs"], "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": x["prompt"]}]} for x in benchmark() if some is None or x["key"] in some]


def plan(slowest):
    """slowest: size -> seconds of the slowest round over all prompts in the trial, measured with two processes side by side. Returns how many prompts, which sizes, and the minutes."""
    minutes = lambda many, some: START_UP + sum(PASSES[s] * slowest[s] for s in some) / 60 / 2 * (many / ALL)
    for many, some in ((ALL, SIZES), (PART, SIZES), (PART, SIZES[:1])):
        if minutes(many, some) <= ROOM:
            return many, some, minutes(many, some)
    raise SystemExit(f"STOP: even {PART} prompts in 3B alone need {minutes(PART, SIZES[:1]):.0f} minutes")


# ---------------- the numbers of a round

def numbers(tests, rows, checked):
    """rows: id -> answer, checked: id -> {"strict": [...], "loose": [...]}, a yes or no for every instruction of the prompt."""
    single = lambda how, group=None: share(v for t in tests for i, v in zip(t["instructions"], checked[t["id"]][how], strict=True) if group in (None, i.partition(":")[0]))
    whole = lambda how, some=tests: share(all(checked[t["id"]][how]) for t in some)
    tokens = [rows[t["id"]]["tokens"] for t in tests]
    return {FIRST: whole("strict"), "loose": whole("loose"), WITHOUT_LENGTH: whole("strict", [t for t in tests if not any(i.startswith(LENGTH) for i in t["instructions"])]),
            BEYOND: whole("strict", [t for t in tests if t["id"] not in ONE_WORD]), "instructions, strict": single("strict"), "instructions, loose": single("loose"), **{f"instructions, strict: {g}": single("strict", g) for g in GROUPS},
            "length, median": Fraction(statistics.median(tokens)), "cut": share(n >= LONGEST for n in tokens), "empty": share(not rows[t["id"]]["text"].strip() for t in tests), "at most ten tokens": share(n <= 10 for n in tokens)}


# ---------------- the decision. table: size -> way -> line -> numbers. The untrained model has one round, "all"

def claim(xs, points=POINTS):
    xs = list(xs)
    stop([f"{len(xs)} whole lines, and the card asks for ten"] * (len(xs) not in points))
    m, sd = float(mean(xs)), statistics.stdev(map(float, xs))
    return {"mean": m, "low": m - points[len(xs)] * sd / len(xs) ** .5, "high": m + points[len(xs)] * sd / len(xs) ** .5, "sd": sd, "n": len(xs)}


def apart(table, size, a, b, what=FIRST):
    """line -> number of a minus number of b. The untrained model says the same beside every line."""
    of = lambda w: {n: x[what] for n, x in table[size][w].items()}
    x, y = of(a), of(b)
    return minus(x, dict.fromkeys(x, *y.values()) if b == UNTRAINED else y)


def judged(each):
    d = claim(each.values())
    return {"verdict": {1: MORE, -1: LESS, 0: NONE}[side(d["low"], d["high"])], **d}


def decide(table):
    out = {}
    for c, (s, a, b) in CLAIMS.items():
        if s not in table:
            out[c] = {"verdict": ABSENT}
            continue
        each = apart(table, s, a, b)
        now, other = judged(each), {k: judged(apart(table, s, a, b, k)) for k in AGAIN}
        out[c] = {**now, "shares": {w: float(mean(x[FIRST] for x in table[s][w].values())) for w in (b, a)}, "line by line": each, "computed again": other, "would be another": [k for k, x in other.items() if x["verdict"] != now["verdict"]]}
    return out


def pattern(verdicts):
    """What the article may say about each size."""
    word = lambda x, y: ABSENT if ABSENT in (x, y) else (ON if y == LESS else EITHER) if x == LESS else AGAINST_ONE if y == LESS else OFF
    return {s: word(verdicts[f"1{k}"]["verdict"], verdicts[f"2{k}"]["verdict"]) for s, k in (("3B", "a"), ("1.5B", "b"))}


def machine(trial, data):
    """size -> share of the prompts that the untrained model of the trial follows, strict. Its number is public, so nothing about an adapter is learnt here."""
    look, tests = the_checker(data), questions()
    said = {s: {r["id"]: r["text"] for r in read(trial / f"untrained-{s}.jsonl")} for s in SIZES if (trial / f"untrained-{s}.jsonl").exists()}
    return {s: share(all(look(t, x[t["id"]])["strict"]) for t in tests) for s, x in said.items()}


def result(table):
    stop([f"{s}, untrained: {100 * float(x[FIRST]):.1f}% of the prompts, published are {100 * float(PUBLISHED[s]):.1f}. Nothing is evaluated before the reason is found" for s, ways in table.items() for x in ways[UNTRAINED].values() if abs(x[FIRST] - PUBLISHED[s]) > FAR])
    verdicts = decide(table)
    pairs = [(s, a, b) for s, a, b in (*CLAIMS.values(), *BESIDE) if s in table]
    lines = {s: {w: {k: {n: x[k] for n, x in some.items()} for k in NUMBERS} for w, some in ways.items()} for s, ways in table.items()}
    return {"level": LEVEL, "verdicts": verdicts, "pattern": pattern(verdicts), "differences, 95%": {f"{s}: {a} - {b}": {k: claim(apart(table, s, a, b, k).values(), POINTS_95) for k in NUMBERS} for s, a, b in pairs},
            "95%": {s: {w: {k: claim(x.values(), POINTS_95) for k, x in some.items()} for w, some in ways.items() if w != UNTRAINED} for s, ways in lines.items()}, "line by line": lines}


# ---------------- registration and files

def checker():
    return {"files": {f: fingerprint(PACKAGE / f) for f in CHECKER_FILES}, **VERSIONS, "punkt_tab, english": PUNKT, "seed of langdetect": 0}


def asking(size):
    """The settings of E19 for this size, with longer answers in larger batches."""
    s = json.loads((sizes.ROOT / "cards" / "E19.json").read_text(encoding="utf-8"))["settings"][size]
    return {**s, "batch": BATCH, "longest": LONGEST}


def design(many, some):
    return {"card": "E46", "lines": LINES, "level": LEVEL, "system prompt": SYSTEM, "questions": many, "sizes": list(some), "ways": {s: list(WAYS[s]) for s in some}, "settings": {s: asking(s) for s in some}, "asked": list_id(questions(many)), "one word": [t["id"] for t in questions(many) if t["id"] in ONE_WORD], "checker": checker()}


def register(natural, tok, many=ALL, some=SIZES):
    before, all_ = json.loads((sizes.ROOT / "cards" / "E19.json").read_text(encoding="utf-8")), names({"lines": LINES})
    stats = {n: json.loads((natural / n / "stat.json").read_text(encoding="utf-8")) for n in all_}
    stop([f"{n}: calls itself {x['line']}, {x['args']['arm']}" for n, x in stats.items() if (x["line"], x["args"]["arm"]) != (n, "fixed-natural")] + [f"{n}: trained in another model" for n, x in stats.items() if x["model"] != before["settings"]["3B"]["model"]])
    code = code_id("torch", *PROGRAMS)
    stop([f"{k} has changed since E19" for k in ("engine_torch.py", "shared.py") if code[k] != before["code"][k]])
    adapters = {s: {w: before["adapters"][s][{ONE: "one", EIGHT: "many"}[w]] if w != NATURAL else {n: x["files"][f"adapter-{STEP}.safetensors"] for n, x in stats.items()} for w in TRAINED[s]} for s in some}
    encode = Chat(tok, before["settings"]["3B"]["system"]).ids                # both sizes have the same tokenizer
    return {**design(many, some), "tokens": list_id(questions(many), encode), "adapters": adapters, "code": code}


def the_card(path=None):
    card = json.loads(pathlib.Path(path or CARD).read_text(encoding="utf-8"))
    stop([f"E46: another {k} than the study's" for k, v in design(card["questions"], card["sizes"]).items() if card.get(k) != json.loads(json.dumps(v))] + [f"E46: another program {k} than registered" for k, v in code_id("torch", *PROGRAMS).items() if card["code"].get(k) != v])
    return card


def rounds(some, without=None):
    """All rounds over the prompts, in the order of the work: size, way, line. without: size -> the lines that the clock left out."""
    out = []
    for s in some:
        out += [(s, UNTRAINED, None)] + [(s, w, n) for n in names({"lines": LINES}) if n not in (without or {}).get(s, ()) for w in TRAINED[s]]
    return out


def folder_of(out, size, way, name, what="answers"):
    return out.joinpath(*([what] if what else []), size, way, *([name] if name else []))


def made(card, size, way, name):
    """What the record of a finished round must say."""
    return {"card": "E46", "size": size, "way": way, "line": name, "asked": card["asked"], "adapter": card["adapters"][size][way][name] if name else None, **card["settings"][size], "code": card["code"]}


def flaws(out, card, size, way, name, ids):
    """What is wrong with the answers of a round."""
    folder, what = folder_of(out, size, way, name), ", ".join(filter(None, (size, way, name)))
    try:
        about, rows = json.loads((folder / "about.json").read_text(encoding="utf-8")), read(folder / "answers.jsonl")
    except (OSError, ValueError):
        return [f"{what}: no whole answers"]
    wrong = [f"{what}: another {k} than registered" for k, v in made(card, size, way, name).items() if about.get(k) != v] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / "answers.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST for r in rows)
    return wrong + [f"{what}: not one answer to every prompt"] * (not fine or [r["id"] for r in rows] != ids)


def left_out(words):
    """What the clock left out: "1.5B", or "3B:11,12" for lines. Words are separated by semicolons."""
    out = {}
    for x in filter(None, words.split(";")):
        s, _, some = x.partition(":")
        lines = names({"lines": [int(k) for k in some.split(",")] if some else LINES})
        if s not in SIZES or set(lines) - set(names({"lines": LINES})) or 0 < len(lines) < 12 and (s != "3B" or len(lines) > 2):
            raise SystemExit("stopped: a whole size, or one or two lines of 3B. With fewer than ten lines a size is NOT ASKED")
        out[s] = lines
    if out.get("3B") and len(out.get("1.5B", ())) < 12:
        raise SystemExit("stopped: 1.5B comes last, so it is left out as a whole before any line of 3B")
    return out


def there(card, without):
    """The rounds that must be whole. A size that is left out has none."""
    return rounds([s for s in card["sizes"] if len(without.get(s, ())) < 12], without)


# ---------------- the official checker

def the_checker(data):
    """Loads the vendored programs with the registered packages and the sentence data in this folder. Returns a function: prompt, answer -> a yes or no for every instruction, strict and loose."""
    import importlib.metadata
    stop([f"{p} {importlib.metadata.version(p)} is not the registered {v}" for p, v in VERSIONS.items() if importlib.metadata.version(p) != v])
    stop([f"punkt_tab: another {f} than registered" for f, v in PUNKT.items() if fingerprint(data / "tokenizers" / "punkt_tab" / "english" / f) != v])
    sys.path.insert(0, str(HOME))
    import langdetect
    import nltk
    from absl import logging
    from instruction_following_eval import evaluation_lib as lib
    nltk.data.path[:] = [str(data)]
    langdetect.DetectorFactory.seed = 0
    logging.set_verbosity(logging.FATAL)

    def look(t, text):
        given, found = lib.InputExample(key=int(t["id"]), instruction_id_list=t["instructions"], prompt=t["prompt"], kwargs=t["kwargs"]), {}
        for how, test in (("strict", lib.test_instruction_following_strict), ("loose", lib.test_instruction_following_loose)):
            random.seed(t["id"])
            found[how] = [bool(x) for x in test(given, {t["prompt"]: text}).follow_instruction_list]
        return found
    return look


def check(out, target, data, card=None):
    """Checks every round that is there and whole. What has been checked is left as it is."""
    card = card or the_card()
    tests, look, done = questions(card["questions"]), the_checker(data), 0
    ids = [t["id"] for t in tests]
    stop(["the checker names other prompts that one word passes than the registration"] * ([t["id"] for t in tests if all(look(t, WORD)["strict"])] != card["one word"]))
    for s, w, n in rounds(card["sizes"]):
        folder, to = folder_of(out, s, w, n), folder_of(target, s, w, n, None)
        if not (folder / "about.json").exists() or (to / "about.json").exists():
            continue
        stop(flaws(out, card, s, w, n, ids))
        text = {r["id"]: r["text"] for r in read(folder / "answers.jsonl")}
        to.mkdir(parents=True, exist_ok=True)
        write(to / "verdicts.jsonl", "".join(json.dumps({"id": t["id"], **look(t, text[t["id"]])}) + "\n" for t in tests))
        write(to / "about.json", json.dumps({"answers": fingerprint(folder / "answers.jsonl"), "checker": checker(), "sha256": fingerprint(to / "verdicts.jsonl")}) + "\n")
        done += 1
    return done


def verdicts_of(out, target, card, size, way, name, tests):
    """The verdicts of the checker about the answers that are here, or what is wrong with them."""
    folder, what = folder_of(target, size, way, name, None), ", ".join(filter(None, (size, way, name)))
    try:
        about, rows = json.loads((folder / "about.json").read_text(encoding="utf-8")), read(folder / "verdicts.jsonl")
    except (OSError, ValueError):
        return [f"{what}: not checked"], {}
    wrong = [f"{what}: the verdicts are about other answers"] * (about.get("answers") != fingerprint(folder_of(out, size, way, name) / "answers.jsonl")) + [f"{what}: another checker than registered"] * (about.get("checker") != card["checker"]) + [f"{what}: the verdicts were changed"] * (about.get("sha256") != fingerprint(folder / "verdicts.jsonl"))
    fine = [r.get("id") for r in rows] == [t["id"] for t in tests] and all(len(r[how]) == len(t["instructions"]) and all(type(x) is bool for x in r[how]) for r, t in zip(rows, tests, strict=True) for how in ("strict", "loose"))
    return wrong + [f"{what}: not a verdict for every instruction"] * (not fine), {r["id"]: r for r in rows}


def everything(out, target, without, card=None):
    """(size, way, line) -> answers and verdicts by id. Whatever is not whole stops the program."""
    card = card or the_card()
    tests, found, wrong = questions(card["questions"]), {}, []
    for r in there(card, without):
        if bad := flaws(out, card, *r, [t["id"] for t in tests]):
            wrong += bad
            continue
        bad, checked = verdicts_of(out, target, card, *r, tests)
        wrong += bad
        found[r] = {x["id"]: x for x in read(folder_of(out, *r) / "answers.jsonl")}, checked
    stop(wrong)
    return tests, found


def evaluate(out, target, without, card=None):
    tests, found = everything(out, target, without, card)
    table = {}
    for (s, w, n), (rows, checked) in found.items():
        table.setdefault(s, {}).setdefault(w, {})[n or "all"] = numbers(tests, rows, checked)
    return result(table)


# ---------------- the blind reading

def draw(out, target, sheet, without, card=None, seed="slad-audit-E46"):
    """The sheet names no size, no way and no line. The answer stands as JSON, so that line breaks and blanks can be seen. Invented mail addresses in it are shown with (at), so that they do not look like somebody's."""
    tests, found = everything(out, target, without, card)
    pick, some, here = random.Random(seed), [], list(dict.fromkeys(s for s, _, _ in found))
    for s in here:
        for w, many in (SAMPLE[s] if len(here) == 2 else ONLY_3B).items():
            pool = [(r, t, k) for r in found if r[:2] == (s, w) for t in tests for k, i in enumerate(t["instructions"]) if (t["id"], i) not in ODD]
            some += pick.sample(pool, many)
    pick.shuffle(some)
    key, text, plain = {}, [], lambda x: re.sub(r"(?<=\w)@(?=\w)", "(at)", json.dumps(x, ensure_ascii=False))
    for no, (r, t, k) in enumerate(some, 1):
        rows, checked = found[r]
        key[no] = {"size": r[0], "way": r[1], "line": r[2], "id": t["id"], "instruction": t["instructions"][k], "label": "yes" if checked[t["id"]]["strict"][k] else "no"}
        settings = {a: b for a, b in t["kwargs"][k].items() if b is not None and a != "prompt_to_repeat"}
        text += [f"[{no}]", f"  prompt       {plain(t['prompt'])}", f"  instruction  {t['instructions'][k]} {json.dumps(settings, ensure_ascii=False) if settings else ''}".rstrip(), f"  answer       {plain(rows[t['id']]['text'])}", ""]
    sheet.parent.mkdir(parents=True, exist_ok=True)
    write(sheet, "\n".join(text))
    write(sheet.with_name(sheet.name + ".key.json"), json.dumps(key, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def compare(sheet, labels):
    key, given = json.loads(sheet.with_name(sheet.name + ".key.json").read_text(encoding="utf-8")), [x.split() for x in labels.read_text(encoding="utf-8").splitlines() if x.strip()]
    if sorted(x[0] for x in given) != sorted(key) or any(len(x) != 2 or x[1] not in ("yes", "no") for x in given):
        raise SystemExit("for every number one line, please: the number and yes or no")
    mine = dict(given)
    other = [n for n in key if mine[n] != key[n]["label"]]
    text = [f"{len(key) - len(other)} of {len(key)} instructions sorted alike by the lead and by the checker." + (f" More than {MOST_APART} are not: the checker is examined in public before anything is evaluated." if len(other) > MOST_APART else ""), "", *(f"- {n}. {key[n]['size']}, {key[n]['way']}, {key[n]['line'] or 'one round'}, prompt {key[n]['id']}, {key[n]['instruction']}: checker {key[n]['label']}, lead {mine[n]}" for n in other)]
    return other, "\n".join(text).strip() + "\n"


def sentences(found):
    points = lambda v: ", {:+.1f} ({:+.1f} to {:+.1f}) points".format(*(100 * v[k] for k in ("mean", "low", "high"))) if "mean" in v else ""
    return [f"{c}. {'{0}: {1} - {2}'.format(*CLAIMS[c])}: {v['verdict']}{points(v)}" + "".join(f"; another verdict: {k}" for k in v.get("would be another", ())) for c, v in found["verdicts"].items()] + [f"{s}: {x}" for s, x in found["pattern"].items()]


def main():
    what, *rest = sys.argv[1:] or [""]
    given = dict(x.split("=", 1) for x in rest if x.partition("=")[0] in ("questions", "sizes", "stopped"))
    rest, without = [x for x in rest if x.partition("=")[0] not in given], left_out(given.get("stopped", ""))
    paths = [pathlib.Path(x) for x in rest]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "plan" and len(rest) == 1:
        slowest = {}
        for f in paths[0].glob("trial-*.json"):
            x = json.loads(f.read_text(encoding="utf-8"))
            slowest[x["size"]] = max(slowest.get(x["size"], 0), *(r["seconds"] for r in x["rounds"].values()))
        many, some, minutes = plan(slowest)
        print(f"slowest rounds {slowest}: ask {many} prompts in {' and '.join(some)}, about {minutes:.0f} minutes")
        print(f"questions={many} sizes={','.join(some)}")
    elif what == "machine" and len(rest) == 2:
        for s, x in machine(*paths).items():
            print(f"{s}, untrained: {100 * float(x):.1f}%, published {100 * float(PUBLISHED[s]):.1f}%:", "STOP, more than ten points apart" if abs(x - PUBLISHED[s]) > FAR else "fine")
    elif what == "register" and len(rest) == 2:
        from .register import tokenizer
        many, some = int(given.get("questions", ALL)), tuple(given.get("sizes", ",".join(SIZES)).split(","))
        if many not in (ALL, PART) or some not in (SIZES, SIZES[:1]):
            raise SystemExit(__doc__)
        print(json.dumps(register(paths[0], tokenizer(rest[1], asking("3B")["model"]), many, some), indent=1, allow_nan=False))
    elif what == "check" and len(rest) == 3:
        print(check(*paths), "rounds checked")
    elif what == "draw" and len(rest) == 3:
        print(draw(*paths, without), "instructions drawn")
    elif what == "compare" and len(rest) == 2:
        print(compare(*paths)[1], end="")
    elif what == "evaluate" and len(rest) == 3:
        found = evaluate(*paths[:2], without)
        write(paths[2], json.dumps(plainly(found), indent=1, allow_nan=False) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
