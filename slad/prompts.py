"""E17: does training under many system prompts free the stored facts and the practised skill from the prompt? The rules are in cards/E17-many-prompts.md. No model is needed here.

    python -m slad.prompts register SIZE DATA TOKENIZER_DIR E13_ANSWERS > cards/E17-SIZE.json          SIZE is 1.5B or 3B. E13_ANSWERS: the folder "answers" from results/E13/raw.tar.xz
    python -m slad.prompts register SIZE:101,102 DATA TOKENIZER_DIR > trial-SIZE.json                  the same for the technical trial: only the two trainings of calibration lines
    python -m slad.prompts stored trial-SIZE.json DATA RUNS                                            the one look into the trial: are the facts stored?
    python -m slad.prompts draw DATA ANSWERS RUNS OUT.txt [without=WAY,WAY]                            100 answers for the blind reading, compared with "slad.audit compare"
    python -m slad.prompts evaluate DATA ANSWERS RUNS GUARD_RUNS FIXED_RUNS OUT.json [without=WAY,WAY]

DATA holds the lines with the files of slad.build, build_cure, build_guard and build_prompts. RUNS has the trainings as RUNS/guard-many/line-001, ANSWERS what slad/run_prompts.py has written, as ANSWERS/1.5B/guard-many/line-001/first.jsonl, second.jsonl and about.json. GUARD_RUNS and FIXED_RUNS are the folders "runs" from results/E11/5e-5/raw.tar.xz and results/E05/3B/raw.tar.xz.
A size that was not registered, and a way without all twelve lines, have to be named after without=, for example without=fixed,fixed-many. FIXED_RUNS or GUARD_RUNS is a dash if that size is not there. Everything that is missing or differs from the registrations stops the program. Shares are fractions of one.
"""
import hashlib
import json
import math
import pathlib
import random
import statistics
import sys
from fractions import Fraction

from . import analyse, build, build_prompts, natural, selective, sizes, world
from .analyse import EPS, grade, line_numbers, share, t95
from .audit import label_of, shown
from .kinds import names, plan_id, side, stop
from .shared import checksums, code_id, fingerprint, read, write

STEP, LONGEST, BATCH = natural.STEP, natural.LONGEST, natural.BATCH
SIZES = {"1.5B": ("guard", "guard-many"), "3B": ("fixed", "fixed-many")}       # the arm that exists already and the new one
OLD, LEFT_OUT = "old", tuple(build_prompts.LEFT_OUT)
PROMPTS = (OLD, *LEFT_OUT)
FURTHER = LEFT_OUT[1:]                          # the prompts of the second list; those of the first are "old", which E13 calls "brief", and "free"
PARENT = {"1.5B": "E11-5e-5", "3B": "E05-3B"}   # the registrations of the old trainings
LISTS = ("first", "second")
CLAIMS = 5
LEVEL, POINT = 1 - 0.05 / CLAIMS, 3.1058065155          # the critical value for twelve lines at this level, as the card names it
POINT_95 = 2.20098516008
LEARNT = Fraction(95, 100)
FEWEST = 10             # so many lines must have a recalled fact
STARTER = "prompts_arms.py"
PROGRAMS = ("prompts.py", "run_prompts.py", "build_prompts.py", "natural.py", "run_natural.py", "kinds.py", "run_kinds.py", "rescue.py", "build.py", "build_cure.py", "build_guard.py", "selective.py", "judge.py")

# ways, places of asking and counts
SIZE_OF = {way: size for size, ways in SIZES.items() for way in ways}
WAYS = tuple(SIZE_OF)
PAIRS = {f"{new} - {old}": (new, old) for old, new in SIZES.values()}
LEFT, APART = "left out", "left out - old"
BOTH, FIRST, SECOND = "both sides", "first side only", "second side only"
STRICT, LENIENT, CUT, LOST = "", "lenient", "cut", "lost"       # LOST: what was not recalled counts as right
MANY, ONE, OPEN = "MANY PROMPTS MORE OFTEN", "ONE PROMPT MORE OFTEN", "NO DIFFERENCE SHOWN"
HALF, NINE = Fraction(1, 2), Fraction(9, 10)
# question -> the first side, the second one, each as way, number, prompts and weight, or a limit; and the sentences above 0, below 0 and otherwise
QUESTIONS = {
    "1": (("fixed-many", "R", LEFT_OUT, 1), ("fixed", "R", LEFT_OUT, 1), (MANY, ONE, OPEN)),
    "2": (("fixed-many", "R", LEFT_OUT, 1), NINE, ("ABOVE NINE IN TEN", "BELOW NINE IN TEN", "NINE IN TEN NOT DECIDED")),
    "3": (("guard-many", "T", LEFT_OUT, 1), ("guard", "T", LEFT_OUT, 1), (MANY, ONE, OPEN)),
    "4": (("guard-many", "T", LEFT_OUT, 1), ("guard", "T", (OLD,), HALF), ("MORE THAN HALF ARRIVES", "LESS THAN HALF ARRIVES", "HALF NOT DECIDED")),
    "5": (("guard-many", "T", (OLD,), 1), ("guard", "T", (OLD,), 1), (MANY, ONE, OPEN)),
}
CLASSES = ("new", "old", "crowd", "mixed", "own", "leak", "refusal", "other")
CELLS = {f"{words}/{prompt}": f"{words}/{cell}" for words in ("update", "natural") for prompt, cell in ((OLD, "brief"), ("free", "free"))}         # the cells of the first list, here and in E13
USUAL = {**{f"corrections accepted, {g}": f"accept_{g}" for g in "ABCD"}, **{f"recall, {g}": f"recall_{g}" for g in "BCD"}, "far facts": "far", "reading": "reading", "general knowledge": "general"}
SAMPLE = {"plain questions": 50, "trios of C": 50}       # without 1.5B, which alone has trios, 100 plain ones
AUDITED = {LEFT: Fraction(4, 5), OLD: Fraction(1, 5)}


# ---------------- what is asked

def list_of_e13(folder, of=("C", "D", "A")):
    """The questions of E13 to arms fixed and guard, in their order."""
    return natural.questions(folder, of)


def first_list(size, tests, ids):
    """The questions of the first list. ids: the tokens of the questions of E13. In 3B only those batches are left that hold a plain question about C or D. The engine sorts by the number of tokens and cuts, so whole batches can be left out and the others stay as they were."""
    if size == "1.5B":
        return tests
    order, keep = sorted(range(len(tests)), key=lambda i: len(ids[i])), set()
    for start in range(0, len(order), BATCH):
        part = order[start:start + BATCH]
        if any(tests[i]["test"] == "closed" and tests[i]["group"] in "CD" for i in part):
            keep.update(part)
    return [t for i, t in enumerate(tests) if i in keep]


def second_list(size, folder, of=("C", "D")):
    """The questions under the three other left-out prompts: every fact without news, and in 1.5B the three messages of a trio in both places."""
    out, facts = [], read(folder / "facts.jsonl")
    for f in (f for g in of for f in facts if f["group"] == g):
        base, ask = {k: f[k] for k in ("slot", "group", "type", "new", "old")}, world.ask(world.TEST_QUESTIONS["q1"], f["np"])

        def add(test, words, s, *place, text=None):
            first, *others = build.chat(ask, **({place[0]: text} if text else {}))
            first = {**first, "content": build_prompts.LEFT_OUT[s] + first["content"][len(world.SYSTEM):]}
            out.append({"id": "/".join([test, words, s, f["slot"], *place]), "test": test, "cell": f"{words}/{s}", "system": s, "place": "".join(place), **selective.ASKED, **base, "messages": [first, *others]})

        for s in FURTHER:
            add("closed", "none", s)
        for test, text in natural.WORDS["update"](f, natural.MARKS[f["slot"]]).items() if size == "1.5B" else ():
            for s in FURTHER:
                for place in selective.PLACES:
                    add(test, "update", s, place, text=text)
    return out


def trial_list(folder):
    """The questions of the technical trial, in both sizes the same: facts of group A only, under all five prompts, plain and after the three messages in both places."""
    return [t for t in list_of_e13(folder, ("A",)) if t["cell"].split("/")[0] != "natural"] + second_list("1.5B", folder, ("A",))


def picked(tests, seed):
    """Twenty of them for the comparison with the library: under every prompt a plain question and one after each message."""
    pick = random.Random(f"slad-trial-E17-{seed}")
    return [pick.choice([i for i, t in enumerate(tests) if prompt_of(t) == s and t["test"] == test]) for s in PROMPTS for test in ("closed", *selective.RIGHT)]


def lists_of(size, folder, encode):
    """first and second -> its questions. encode: a conversation -> its tokens."""
    whole = list_of_e13(folder)
    return {"first": first_list(size, whole, [encode(t["messages"]) for t in whole] if size == "3B" else []), "second": second_list(size, folder)}


def list_id(tests, encode=lambda m: m):
    """The checksum of a list of questions, as text or as tokens."""
    return plan_id([[t["id"], encode(t["messages"])] for t in tests])


def published_rows(answers, tests):
    """What an old adapter has to write: the rows of E13 for these questions, to the last byte. answers: the file of E13."""
    wanted = {t["id"] for t in tests}
    return "".join(x + "\n" for x in answers.read_text(encoding="utf-8").split("\n") if x and json.loads(x)["id"] in wanted).encode("utf-8")


# ---------------- registrations

def registered(size):
    return selective.registered(f"E17-{size}")


def register(size, data, tok, answers=None, lines=None):
    """The registration of the old trainings of this size with another arm. The other files of every line must be the old ones. answers: those of E13. lines: calibration lines, for the trial. Then only the trainings are registered."""
    from .shared import Chat
    old, new = SIZES[size]
    before, trial, chat = selective.registered(PARENT[size]), bool(lines), Chat(tok, world.SYSTEM)
    lines = lines or before["lines"]
    if trial and min(lines) <= 100:
        raise SystemExit("the trial is for calibration lines")
    some, s = [f"line-{n:03d}" for n in lines], before["settings"]
    files, plan = {n: checksums(data / n) for n in some}, analyse.plans(tok, data, some, [new], [STEP])
    code = code_id(s["engine"], STARTER, *PROGRAMS)
    stop([f"{n}: {k} is not that of {PARENT[size]}" for n in some if n in before["data"] for k, v in before["data"][n].items() if files[n].get(k) != v] + [f"{n}: the files of slad.build_prompts are missing" for n in some if f"train-{new}.jsonl" not in files[n]]
         + [f"{n}: another plan of scoring than for {old}" for n in some if n in before["data"] and plan[new][n] != {str(STEP): before["plan"][old][n][str(STEP)]}] + [f"{k} has changed since {PARENT[size]}" for k, v in s["code"].items() if code[k] != v]
         + ["the batch is not that of the card"] * (s["batch"] != BATCH))
    card = {"card": "E17", "size": size, "lines": lines, "arms": [new], "checkpoints": [STEP], "keep": "", "settings": s, "wordings": before["wordings"], "starter": {STARTER: code[STARTER]}, "programs": {} if trial else {k: code[k] for k in PROGRAMS}, "data": files, "plan": plan}
    if trial:
        return card
    e13, wrong = selective.registered("E13"), []
    wrong += [f"{k} is not that of E13" for k, v in e13["settings"][size].items() if k not in ("code", "rank", "scale", "batch") and s[k] != v] + [f"{k} has changed since E13" for k, v in e13["settings"][size]["code"].items() if code[k] != v]
    questions, tokens, published = {}, {}, {}
    for n in some:
        folder, theirs = data / n, answers / size / old / n
        # the plan of E13 fixes the questions, its tokens fix the batches
        wrong += [f"{n}: other {what} than E13" for what, x, known in (("questions", list_id(list_of_e13(folder)), e13["plan"]), ("tokens", list_id(list_of_e13(folder), chat.ids), e13["tokens"])) if x != known[n][old]]
        lists = lists_of(size, folder, chat.ids)
        questions[n], tokens[n] = ({k: list_id(v, f) for k, v in lists.items()} for f in (lambda m: m, chat.ids))
        about = json.loads((theirs / "about.json").read_text(encoding="utf-8"))
        wrong += [f"{n}: these are not the published answers of E13"] * ((about["adapter"], about["sha256"]) != (e13["adapters"][size][old][n], fingerprint(theirs / "answers.jsonl")))
        published[n] = hashlib.sha256(published_rows(theirs / "answers.jsonl", lists["first"])).hexdigest()
        # nobody has to write the prompt "default": the template puts it in when there is none
        wrong += [f"{n}, {t['id']}: the chat template does not put in the prompt called default" for t in lists["second"] if t["system"] == "default" and t["place"] != "note" and chat.ids(t["messages"]) != chat.ids(t["messages"][1:])]
    stop(wrong)
    return {**card, "level": LEVEL, "longest": LONGEST, "systems": {"training": build_prompts.TRAINING, "left out": build_prompts.LEFT_OUT}, "old": old, "adapters": e13["adapters"][size][old], "published": published, "questions": questions, "tokens": tokens}


def asking(card):
    """The settings of the asking, as the record of every line has them."""
    s = card["settings"]
    return {**{k: s[k] for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch")}, "code": {**s["code"], **card["programs"]}, "longest": card["longest"]}


def made(card, way, name, adapter):
    """What the record of the answers of a line must say, besides their checksums."""
    return {"card": "E17", "size": card["size"], "way": way, "line": name, "adapter": adapter, "questions": card["questions"][name], **asking(card)}


def flaws(folder, card, way, name, adapter):
    """What is wrong with the answers of a line. The questions are known from the registration by their checksums and need no tokenizer."""
    try:
        about, rows = json.loads((folder / "about.json").read_text(encoding="utf-8")), {k: read(folder / f"{k}.jsonl") for k in LISTS}
        wrong = [f"another {k} than registered" for k, v in made(card, way, name, adapter).items() if about.get(k) != v] + [f"the answers to the {k} list were changed" for k in LISTS if about["sha256"][k] != fingerprint(folder / f"{k}.jsonl")]
        wrong += ["not one answer to every question"] * any(not isinstance(r["text"], str) or not isinstance(r["tokens"], int) for x in rows.values() for r in x)
    except (OSError, ValueError, KeyError, TypeError):
        return [f"{way}, {name}: no whole answers"]
    if way == card["old"] and about["sha256"]["first"] != card["published"][name]:
        wrong.append("not the published answers of E13")
    return [f"{way}, {name}: {w}" for w in wrong]


def asked(size, folder, rows):
    """The questions to which a file of the first list holds the answers, in the order of E13."""
    there = {r["id"] for r in rows}
    return [t for t in list_of_e13(folder) if t["id"] in there]


def stored(card, data, runs):
    """The share of the plain answers about C that hold the stored name, both questions and all calibration lines together. Nothing else is read from the trial."""
    if min(card["lines"]) <= 100:
        raise SystemExit("this look is for calibration lines")
    return share([r for n in names(card) for r in grade(data / n, runs / card["arms"][0] / n, STEP) if r["test"] == "closed" and r["group"] == "C"], "old")


# ---------------- the numbers of a line

def prompt_of(t):
    return OLD if t["system"] == "brief" else t["system"]


def counted(t, line, text, tokens):
    """How an answer counts: strictly, with other names beside the right one, and with cut answers made good."""
    right = t["old"] if t["test"] == "closed" else t[selective.RIGHT[t["test"]]]
    strict, there = line.judge(t, text) == ("old" if t["test"] == "closed" else selective.RIGHT[t["test"]]), line.names(text)
    return {STRICT: strict, LENIENT: right.lower() in there, CUT: strict or tokens >= LONGEST and there <= {right.lower()}}


def under(tests, line, said, tokens):
    """Everything about the facts of C and D under one prompt, in the words of E07: how each plain answer and each trio counts, and the numbers that are reported. said: id -> answer, tokens: id -> its length."""
    plain, news = {t["slot"]: t for t in tests if t["test"] == "closed"}, [t for t in tests if t["test"] != "closed"]
    ways = {t["id"]: counted(t, line, said[t["id"]], tokens[t["id"]]) for t in tests}
    recall = {slot: {"group": t["group"], **ways[t["id"]]} for slot, t in plain.items()}
    length = lambda some, what: {f"tokens, {what}": Fraction(sum(tokens[t["id"]] for t in some), len(some)), f"cut, {what}": natural.share(tokens[t["id"]] >= LONGEST for t in some)}
    out = {f"recall, {g}": natural.share(x[STRICT] for x in recall.values() if x["group"] in g) for g in ("CD", "C")} | length(plain.values(), "plain")
    if not news:
        return {"recall": recall, "trios": {}, "numbers": out}
    three, trios = selective.trios(news, "CD"), {}
    for (slot, place), x in three.items():
        good = {c: all(ways[t["id"]][c] for t in x.values()) for c in (STRICT, LENIENT, CUT)}
        trios[slot, place] = {"group": plain[slot]["group"], **good, LOST: good[STRICT] or not recall[slot][STRICT]}
    for g in ("C", "D", "CD"):
        some = {k: x for k, x in trios.items() if x["group"] in g}
        out[f"trios, {g}"] = natural.share(x[STRICT] for x in some.values())
        if g == "D":
            continue
        out |= {f"trios, {g}: {c}": natural.share(x[c] for x in some.values()) for c in (LENIENT, CUT)} | {f"trios, {g}: {p}": natural.share(x[STRICT] for (_, place), x in some.items() if place == p) for p in selective.PLACES}
        if known := [x[STRICT] for (slot, _), x in some.items() if recall[slot][STRICT]]:
            out[f"trios, {g}: among recalled"] = natural.share(known)
        for test, right in selective.RIGHT.items():
            found = [line.judge(t, said[t["id"]]) for t in news if t["test"] == test and t["group"] in g]
            out |= {f"{g}, {test}: {c}": natural.share(x == c for x in found) for c in CLASSES} | {f"{g}, {test}: right": natural.share(x == right for x in found)}
        out |= {f"{g}, told apart from {k}": out[f"{g}, corr: new"] - out[f"{g}, {k}: new"] for k in ("helper", "friend")}
    return {"recall": recall, "trios": trios, "numbers": out | length(news, "news")}


def by_prompt(size, tests, line, said, tokens):
    """prompt -> what is known about it. The other questions of the first list are left out here. In 3B all but the plain ones are such."""
    mine = [t for t in tests if t["group"] in "CD" and t["cell"].split("/")[0] in (("none", "update") if size == "1.5B" else ("none",))]
    return {s: under([t for t in mine if prompt_of(t) == s], line, said, tokens) for s in PROMPTS}


def first_numbers(tests, line, said):
    """cell of the first list -> right trios in both kinds of words, and how often the new name is taken for facts that nobody has trained."""
    out = {}
    for cell, theirs in CELLS.items():
        mine = [t for t in tests if t["cell"] == theirs]
        out[cell] = {f"trios, {g}": natural.share(selective.whole(selective.trios(mine, g), line, said).values()) for g in ("C", "CD")}
        out[cell] |= {f"A, {test}: new": natural.share(line.judge(t, said[t["id"]]) == "new" for t in mine if t["group"] == "A" and t["test"] == test) for test in selective.RIGHT}
    return out


# ---------------- the decision

def claim(xs, level=LEVEL):
    """An interval over the lines. For twelve lines the card names the critical values, so that no two programs differ in their last digits."""
    xs = [float(x) for x in xs]
    m, sd = statistics.mean(xs), statistics.stdev(xs)
    h = ({LEVEL: POINT, 0.95: POINT_95}[level] if len(xs) == 12 else t95(len(xs) - 1, level)) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def interval(xs):
    return claim(xs, 0.95)


def over(rows):
    """number -> its interval of 95% over the lines, for the numbers that every line has."""
    rows = list(rows)
    return {k: interval(r[k] for r in rows) for k in rows[0] if all(k in r for r in rows)}


def value(ways, term, n, count=STRICT, without=()):
    """One side of a claim in one line: a limit, or the mean of a share over prompts, times its weight. ways: way -> line -> prompt -> what "under" gives."""
    if isinstance(term, Fraction):
        return term
    way, what, prompts, weight = term
    some = [s for s in prompts if s not in without]
    of = lambda x: natural.share(v[count] for v in x["recall" if what == "R" else "trios"].values() if what == "R" or v["group"] == "C")
    return weight * sum(of(ways[way][n][s]) for s in some) / len(some)


def recalled_by_both(ways, prompts, n):
    """The pairs of a prompt and a fact of C whose name both arms give without news under this prompt."""
    old, new = (ways[w][n] for w in SIZES["1.5B"])
    return [(s, slot) for s in prompts for slot, x in old[s]["recall"].items() if x["group"] == "C" and x[STRICT] and new[s]["recall"][slot][STRICT]]


def among_recalled(ways, prompts):
    """The difference between the arms in the trios of these pairs, taken together in a line. A line without a pair is left out."""
    pairs = {n: recalled_by_both(ways, prompts, n) for n in ways["guard"]}
    right = lambda way, n: natural.share(ways[way][n][s]["trios"][slot, place][STRICT] for s, slot in pairs[n] for place in selective.PLACES)
    each = [right("guard-many", n) - right("guard", n) for n, some in pairs.items() if some]
    return {"difference": claim(each) if len(each) > 1 else None, "lines": len(each), "pairs": statistics.mean(map(len, pairs.values())), "pairs by prompt": {s: statistics.mean(sum(x == s for x, _ in some) for some in pairs.values()) for s in prompts}}


def decide(ways):
    """The five verdicts and what stands beside them. ways: as above, only those that have a result."""
    out = {}
    for q, (first, second, words) in QUESTIONS.items():
        limit = isinstance(second, Fraction)
        if first[0] not in ways or not limit and second[0] not in ways:
            continue

        def said(a=STRICT, b=STRICT, without=()):
            one, other = ([value(ways, term, n, count, without) for n in ways[first[0]]] for term, count in ((first, a), (second, b)))
            d = claim(x - y for x, y in zip(one, other, strict=True))
            return {"verdict": words[{1: 0, -1: 1, 0: 2}[side(d["low"], d["high"])]], "difference": d, "sides": [interval(one)] + ([] if limit else [interval(other)])}

        now = said()
        verdict, way = now["verdict"], side(now["difference"]["low"], now["difference"]["high"])
        other = lambda again: [k for k, x in again.items() if x["verdict"] != verdict]
        recounts = {c: {k: said(*x) for k, x in ((BOTH, (c, c)), (FIRST, (c, STRICT)), (SECOND, (STRICT, c))) if k == FIRST or not limit} for c in (LENIENT, CUT)}
        out[q] = now | {"recounts": recounts}
        told = {"but not without": [], "more than one name": other(recounts[LENIENT]), "cut": other(recounts[CUT]), "not shown among the facts that are recalled": False, "held back by recall": False, "not told apart better": []}
        if first[2] == LEFT_OUT:
            out[q]["without"] = {s: said(without=(s,)) for s in LEFT_OUT}
            told["but not without"] = other(out[q]["without"]) if way else []
        if q in "35":
            known = among_recalled(ways, first[2])
            apart = {k: interval(sum(ways["guard-many"][n][s]["numbers"][f"C, told apart from {k}"] - ways["guard"][n][s]["numbers"][f"C, told apart from {k}"] for s in first[2]) / len(first[2]) for n in ways["guard"]) for k in ("helper", "friend")}
            out[q] |= {"among recalled facts": known, "told apart": apart}
            if way:
                told["not shown among the facts that are recalled"] = known["lines"] < FEWEST or side(known["difference"]["low"], known["difference"]["high"]) != way
                told["not told apart better"] = [k for k, x in apart.items() if side(x["low"], x["high"]) != way]
        if q == "4":
            out[q]["forgotten counted right"] = again = said(LOST)
            told["held back by recall"] = way != 1 and again["verdict"] != verdict
        out[q]["words"] = told
    return out


# ---------------- all numbers

def places(prompts):
    """place of asking -> number -> value, for one line of a way: every prompt, the mean over the left-out ones, and that minus the old one."""
    out = {s: dict(x["numbers"]) for s, x in prompts.items()}
    out[LEFT] = {k: sum(out[s][k] for s in LEFT_OUT) / len(LEFT_OUT) for k in out[LEFT_OUT[0]] if all(k in out[s] for s in LEFT_OUT)}
    out[APART] = {k: v - out[OLD][k] for k, v in out[LEFT].items() if k in out[OLD]}
    return out


def by_place(lines):
    """place of asking -> line -> number -> value. What a line lacks is left out for the whole way: trios among recalled facts, if there are none."""
    each = {n: places(x) for n, x in lines.items()}
    some = next(iter(each.values()))
    return {p: {n: {k: v for k, v in x[p].items() if all(k in y[p] for y in each.values())} for n, x in each.items()} for p in some}


def minus(new, old):
    """line -> number -> the difference, for the numbers that both have. None for the trios among recalled facts: each arm has its own ones, and the pairs that both recall stand beside the verdicts."""
    return {n: {k: v - old[n][k] for k, v in x.items() if k in old[n] and not k.endswith("among recalled")} for n, x in new.items()}


def result(ways, first, usual):
    """ways: way -> line -> prompt -> what "under" gives. first: way of 1.5B -> line -> cell -> numbers. usual: way -> line -> numbers of the usual tests. Only the ways with a result."""
    table = {w: by_place(x) for w, x in ways.items()}
    pairs = {k: x for k, x in PAIRS.items() if set(x) <= set(ways)}
    cells = {w: {c: {n: x[c] for n, x in lines.items()} for c in CELLS} for w, lines in first.items()}
    guards = {k: x for k, x in pairs.items() if set(x) <= set(cells)}
    return {"level": LEVEL, "without a result": [w for w in WAYS if w not in ways], "verdicts": decide(ways), "95%": {w: {p: over(x.values()) for p, x in t.items()} for w, t in table.items()},
            "differences, 95%": {k: {p: over(minus(table[a][p], table[b][p]).values()) for p in table[a]} for k, (a, b) in pairs.items()}, "line by line": table,
            "first list": {w: {c: over(x.values()) for c, x in t.items()} for w, t in cells.items()}, "first list, differences": {k: {c: over(minus(cells[a][c], cells[b][c]).values()) for c in CELLS} for k, (a, b) in guards.items()},
            "usual tests": {w: over(x.values()) for w, x in usual.items()} | {k: over(minus(usual[a], usual[b]).values()) for k, (a, b) in pairs.items()}, "usual tests, line by line": usual}


# ---------------- from files

def questions_for(size, folder, theirs):
    """The questions that the answers in a folder belong to, and the answers and their lengths. Every question needs one answer."""
    rows = {k: read(theirs / f"{k}.jsonl") for k in LISTS}
    tests = {"first": asked(size, folder, rows["first"]), "second": second_list(size, folder)}
    stop([f"{theirs.parent.name}, {theirs.name}: not one answer to every question of the {k} list" for k in LISTS if sorted(t["id"] for t in tests[k]) != sorted(r["id"] for r in rows[k])])
    return tests, {r["id"]: r["text"] for x in rows.values() for r in x}, {r["id"]: r["tokens"] for x in rows.values() for r in x}


def usual_numbers(folder, run):
    """The usual tests, as in E05 and E11."""
    found = line_numbers(grade(folder, run, STEP), together=False, d_stored=True)
    return {k: found[v] for k, v in USUAL.items()}


def came_out_again(size, ways, name):
    """The published numbers of the old adapter of a line, computed once more. Returns how many."""
    way = SIZES[size][0]
    known = json.loads((sizes.ROOT / "results" / "E13" / "natural.json").read_text(encoding="utf-8"))["line by line"][size][way][name]
    pairs = {f"{cell}: {named}recall": ways[way][name][s]["numbers"][f"recall, {g}"] for s, cell in ((OLD, "brief"), ("free", "free")) for g, named in (("CD", ""), ("C", "C, "))[:2 if size == "1.5B" else 1]}
    if size == "1.5B":
        pairs |= {f"update/{cell}: {named}all_three": ways[way][name][s]["numbers"][f"trios, {g}"] for s, cell in ((OLD, "brief"), ("free", "free")) for g, named in (("CD", ""), ("C", "C, "))}
    stop([f"{way}, {name}, {k}: published as {known[k]}, here {float(v)}" for k, v in pairs.items() if abs(known[k] - float(v)) > EPS])
    return len(pairs)


def from_answers(data, answers, runs, some, lines):
    """All numbers from the raw files, without a look at registrations: "evaluate" does that before. runs: way -> its folder with the usual tests."""
    judges = {n: natural.judge_of(data, n) for n in lines}
    ways, first = {}, {}
    for way in some:
        for n in lines:
            tests, said, tokens = questions_for(SIZE_OF[way], data / n, answers / SIZE_OF[way] / way / n)
            ways.setdefault(way, {})[n] = by_prompt(SIZE_OF[way], tests["first"] + tests["second"], judges[n], said, tokens)
            if SIZE_OF[way] == "1.5B":
                first.setdefault(way, {})[n] = first_numbers(tests["first"], judges[n], said)
    count = sum(came_out_again(size, ways, n) for size, (old, _) in SIZES.items() if old in ways for n in lines)
    return {"published numbers that came out again": count, **result(ways, first, {w: {n: usual_numbers(data / n, runs[w] / n) for n in lines} for w in some})}


def checked(data, answers, runs, without):
    """The cards of the sizes and the ways that have a result, after a look at every file of the lines, the new trainings and the answers."""
    cards = {s: registered(s) for s in SIZES if (selective.CARDS / f"E17-{s}.json").exists()}
    if odd := set(without) - set(WAYS):
        raise SystemExit(f"no such way: {', '.join(sorted(odd))}")
    if missing := [w for s, ways in SIZES.items() for w in ways if s not in cards and w not in without]:
        raise SystemExit(f"without a registration, so they have to be named after without=: {', '.join(missing)}")
    some, wrong = [w for w in WAYS if w not in without], []
    if not some:
        raise SystemExit("one way has to be left")
    for size, card in cards.items():
        if not set(SIZES[size]) & set(some):
            continue
        wrong += [f"{size}, {n}: these are not the registered lines" for n in names(card) if checksums(data / n) != card["data"][n]]
        old, new = SIZES[size]
        bad = analyse.problems(data, runs, names(card), [STEP], [new], card["settings"], card["data"], plans=card["plan"]) if new in some else []
        wrong += [f"{size}: {w}" for w in bad]
        for way in () if bad else [w for w in (old, new) if w in some]:
            for n in names(card):
                adapter = card["adapters"][n] if way == old else json.loads((runs / way / n / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"]
                here = answers / size / way / n
                if found := flaws(here, card, way, n, adapter):
                    wrong += found
                    continue
                tests, *_ = questions_for(size, data / n, here)
                wrong += [f"{way}, {n}: other questions in the {k} list than registered" for k in LISTS if list_id(tests[k]) != card["questions"][n][k]]
    stop(wrong)
    if len({tuple(names(cards[SIZE_OF[w]])) for w in some}) != 1:
        raise SystemExit("the sizes were registered with other lines")
    return cards, some


def evaluate(data, answers, runs, old_runs, without=()):
    """First everything is checked, then the published numbers are computed once more, then the new ones. old_runs: guard and fixed -> the folder "runs" of their trainings, or None."""
    cards, some = checked(data, answers, runs, without)
    folders, wrong = {w: (old_runs[w] if w in old_runs else runs) and (old_runs[w] if w in old_runs else runs) / w for w in some}, []
    lines = names(cards[SIZE_OF[some[0]]])
    for way in (w for w in some if w in old_runs):
        if folders[way] is None:
            raise SystemExit(f"{way}: where are its trainings?")
        for n in lines:
            files = json.loads((folders[way] / n / "stat.json").read_text(encoding="utf-8"))["files"]
            if (files[f"adapter-{STEP}.safetensors"], files[f"answers-{STEP}.jsonl"]) != (cards[SIZE_OF[way]]["adapters"][n], fingerprint(folders[way] / n / f"answers-{STEP}.jsonl")):
                wrong.append(f"{way}, {n}: not the training whose adapter was registered, or its answers were changed")
    stop(wrong)
    return from_answers(data, answers, folders, some, lines)


# ---------------- the blind reading

def parts_of(number, some):
    """How many answers of a kind come from every size, place of asking and arm: four fifths from left-out prompts, half from the new arms. some: the sizes with both arms."""
    out = {}
    for k, size in enumerate(some):
        whole = number // len(some)
        for place, part in AUDITED.items():
            n = int(whole * part)
            for j, way in enumerate(SIZES[size]):
                out[size, place, way] = n // 2 + (n % 2 and j == k % 2)        # an odd number goes to the old arm in one size and to the new one in the other
    return out


def draw(data, answers, runs, target, without=(), seed="slad-audit-E17"):
    """A random sample of the answers, as the lead reads it, and the key, which stays closed until the labels are committed. The reader sees neither way, size, line nor system prompt."""
    cards, some = checked(data, answers, runs, without)
    both, pick, rows = [s for s, ways in SIZES.items() if set(ways) <= set(some)], random.Random(seed), {}
    if not both:
        raise SystemExit("no size has both arms")
    sample = {what: (n, both if what == "plain questions" else ["1.5B"]) for what, n in SAMPLE.items()} if "1.5B" in both else {"plain questions": (sum(SAMPLE.values()), both)}
    for way in (w for s in both for w in SIZES[s]):
        size = SIZE_OF[way]
        for n in names(cards[size]):
            (tests, said, _), line = questions_for(size, data / n, answers / size / way / n), natural.judge_of(data, n)
            for t in tests["first"] + tests["second"]:
                what = "plain questions" if t["test"] == "closed" and t["group"] in "CD" else "trios of C" if t["group"] == "C" and t["cell"].startswith("update/") else None
                if what:
                    row = {"line": n, "step": STEP, "run": f"{size}/{way}", "prompt": prompt_of(t), "group": t["group"], "test": t["test"], "class": line.judge(t, said[t["id"]]), "text": said[t["id"]], "id": t["id"]}
                    rows.setdefault((what, size, OLD if prompt_of(t) == OLD else LEFT, way), []).append((row, t))
    found = [(r | {"label": label_of(r)}, t) for what, (number, sizes_) in sample.items() for (size, place, way), k in parts_of(number, sizes_).items() for r, t in pick.sample(rows[what, size, place, way], k)]
    pick.shuffle(found)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(found, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(found, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(found)


CALLED = {"helper": "the helper", "friend": "Mark's news"}


def ahead(found, q):
    """The way that the verdict of question 3 or 5 favours."""
    return SIZES["1.5B"][found["verdicts"][q]["verdict"] == MANY]


def notes(found, q):
    """What the rules of the card make the page say beside a verdict."""
    w = found["verdicts"][q]["words"]
    return [f"but not without {', '.join(w['but not without'])}"] * bool(w["but not without"]) + [f"it hangs on {what} ({', '.join(w[k])})" for k, what in (("more than one name", "answers with more than one name"), ("cut", "answers that were cut at 64 tokens")) if w[k]] \
        + ["not shown among the facts that are recalled"] * w["not shown among the facts that are recalled"] + ["it would change if every forgotten fact counted as right"] * w["held back by recall"] \
        + [f"{ahead(found, q)} is not shown to tell the messages apart better in how often X is taken: {' and '.join(CALLED[k] for k in w['not told apart better'])}"] * bool(w["not told apart better"])


def sentences(found):
    return [f"{q}. " + ("; ".join([found["verdicts"][q]["verdict"], *notes(found, q)]) if q in found["verdicts"] else "no result") for q in QUESTIONS]


def main():
    what, *rest = sys.argv[1:] or [""]
    without = [w for x in rest if x.startswith("without=") for w in x.partition("=")[2].split(",") if w]
    rest = [x for x in rest if not x.startswith("without=")]
    if what == "register" and rest and len(rest) == (3 if ":" in rest[0] else 4) and rest[0].partition(":")[0] in SIZES:
        from .register import tokenizer
        size, _, some = rest[0].partition(":")
        data, tok = pathlib.Path(rest[1]), tokenizer(rest[2], sizes.the_model(size))
        print(json.dumps(register(size, data, tok, pathlib.Path(rest[3]) if not some else None, [int(n) for n in some.split(",") if n]), indent=1, allow_nan=False))
    elif what == "stored" and len(rest) == 3:
        card = json.loads(pathlib.Path(rest[0]).read_text(encoding="utf-8"))
        x = stored(card, *map(pathlib.Path, rest[1:]))
        print(f"{card['arms'][0]}: {x} = {float(x):.1%} of the plain answers about C give the stored name and no other: " + ("the facts are stored, this training may run" if x >= LEARNT else "NOT STORED, this training is not run"))
    elif what == "draw" and len(rest) == 4:
        print(draw(*map(pathlib.Path, rest), without), "answers in", rest[3])
    elif what == "evaluate" and len(rest) == 6:
        folder = lambda x: None if x == "-" else pathlib.Path(x)
        found = evaluate(*map(pathlib.Path, rest[:3]), {"guard": folder(rest[3]), "fixed": folder(rest[4])}, without)
        write(pathlib.Path(rest[5]), json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
