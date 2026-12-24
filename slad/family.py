"""E14: the whole story once more in a model of another family. The rules are in cards/E14-another-family.md. Calibration and technical checks need the rented card (Linux), everything else no model.

    python slad/family.py look MODEL_DIR WORK_DIR                       are all prompts whole? Needs only the tokenizer
    python slad/family.py calibrate MODEL_DIR WORK_DIR                  untrained model, technical checks, the rates L and H. Finished trainings are skipped
    python slad/family.py price WORK_DIR HOURS_SO_FAR USD_PER_HOUR      the whole price with lines 1 to 12 at the speed of the calibration, one training after the other
    python slad/family.py judge WORK_DIR OUT_DIR                        50 answers of the untrained model and 100 of the calibration for the reading by hand
    python slad/family.py register WORK_DIR CARDS_DIR                   chooses L and H once more from the raw answers and writes E14-low.json and E14-high.json
    python slad/family.py rest CARD.json ARM > REST.json                the same registration without an arm that broke off, for slad/run_practice.py
    python slad/family.py draw DATA OUT.txt low=RUNS high=RUNS          100 answers for the blind reading; the labels are compared by slad/audit.py
    python slad/family.py evaluate DATA OUT.json low=RUNS high=RUNS     all numbers and verdicts

WORK_DIR/e14 holds the answers of the calibration. RUNS holds one folder per arm with one folder per line, as slad/run_practice.py writes them. high:fixed,guard=RUNS if only these arms are complete, high=- if none is. Everything that is missing or differs from the
registrations stops the program. Shares are fractions of one.
"""
import collections
import contextlib
import json
import math
import pathlib
import sys
from fractions import Fraction

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import analyse, audit, cured, dose, practice, selective, shared, sizes  # noqa: E402
from slad.analyse import EPS, grade, line_numbers, mean, settings_of, share  # noqa: E402
from slad.e00b import ENGINE, LINES, Driver  # noqa: E402
from slad.judge import Line  # noqa: E402
from slad.polite import end_on_signals, locked  # noqa: E402
from slad.rescue import EXAMPLE_NAMES  # noqa: E402
from slad.rescued import texts  # noqa: E402
from slad.shared import checksums, code_id, fingerprint, model_id, read, write  # noqa: E402

MODEL = json.loads((ROOT / "data" / "family.json").read_text(encoding="utf-8"))
GRID = (2.5e-5, 5e-5, 1e-4, 2e-4, 4e-4)
TIMES, OTHERWISE = 8, 4                         # H is so many times L
ARMS = ("fixed", "mix", "conflict", "guard")
CEILING, FETCHING = 4.50, 0.3                   # USD for everything, and the hours that fetching the files is given
PARTS = ("low", "high")                         # the two registrations: the rates L and H
LAST, BATCH, STARTER, SEED = 648, 64, "answers_only.py", 1
BARE = "untrained"
CLAIMS = 7                                      # the gap, the trios of the ordinary training, guard against fixed and against conflict at two rates, stubborn
LEVEL = 1 - 0.05 / CLAIMS
POINT = 3.29485911509                           # the critical value for twelve lines at this level, as the card names it
TENTH = 0.10                                    # ten points, and one in ten
OPEN, UNCLEAR, UNLEARNT = practice.OPEN, "UNDECIDED", practice.UNLEARNT
STUBBORN, NOT_STUBBORN = "STUBBORN", "STUBBORN NOT SHOWN"
CHECKS = 9                                      # so many results the technical check writes down
AGREE, NEAR = 0.97, 0.375                       # with the library: the least share of answers that agree, and how far below the best score a near tie may lie
NOTHING = shared.plan_id([])                    # the checksum of an empty plan of scoring
BROKEN = "is not a finite number"               # the words of the engine when a training breaks off
SAME = ("rank", "scale", "warmup", "steps", "tests", "dtype", "batch", "system", "engine", "code", "versions", "machine")       # as in E11


# ---------------- the verdicts

@contextlib.contextmanager
def our_level():
    """The rules of E11 with the interval of this card."""
    kept = practice.POINT, practice.LEVEL
    practice.POINT, practice.LEVEL = POINT, LEVEL
    try:
        yield
    finally:
        practice.POINT, practice.LEVEL = kept


def claim(xs):
    with our_level():
        return practice.claim(xs)


def zone(found, low, high, names):
    """names: below the lower limit, between the two, above the upper one. low may be None: then there is one limit only."""
    if found["low"] > high + EPS:
        return names[2]
    if low is None:
        return names[0] if found["high"] < high - EPS else UNCLEAR
    if found["high"] < low - EPS:
        return names[0]
    return names[1] if found["low"] > low + EPS and found["high"] < high - EPS else UNCLEAR


def corrections_and_trios(rows, right):
    """Questions a and b, arm fixed at L. rows: the numbers of every line, right: its share of right trios among the facts of S."""
    recall, taken = mean(r["recall_S"] for r in rows), mean(r["accept_A"] for r in rows)
    gap, trios = claim(r["accept_A"] - r["accept_S"] for r in rows), claim(right)
    verdicts = zone(gap, -TENTH, TENTH, ("STORED FACTS LOSE LESS", "WITHIN TEN POINTS", "STORED FACTS LOSE MORE")), zone(trios, None, TENTH, ("FEWER THAN ONE IN TEN", None, "MORE THAN ONE IN TEN"))
    if recall < analyse.MIN_RECALL or taken < analyse.MIN_ACCEPTED:
        verdicts = UNLEARNT, UNLEARNT
    beside = {"recall of S": float(recall), "accepted corrections of A": float(taken)}
    return {"verdict": verdicts[0], "A - S": gap, **beside}, {"verdict": verdicts[1], "right trios": trios, "lines without any": sum(x == 0 for x in right), **beside}


def practised(right, recall):
    """Question c at one rate. right: arm -> share of right trios among the facts of C in every line, recall: of C in arm fixed. A comparison without one of its arms is not there."""
    out = {}
    with our_level():
        if {"guard", "fixed"} <= set(right):
            out["guard against fixed"] = practice.both_right(right["guard"], right["fixed"])
        if {"guard", "conflict", "fixed"} <= set(right):        # without the control nobody knows whether the facts were learnt at this rate
            out["guard against conflict"] = practice.look_alikes(right["guard"], right["conflict"])
    for v in out.values():
        v["recall of C in arm fixed"] = float(recall)
        if recall < analyse.MIN_RECALL:
            v["verdict"] = UNLEARNT
    return out


def stubborn(rows):
    """Question d, arm mix at H: the third part of E10."""
    recall, found = mean(r["recall_C"] for r in rows), claim(r["accept_D"] - r["accept_C"] for r in rows)
    means = {g: mean(r[f"accept_{g}"] for r in rows) for g in "ADC"}
    return {"verdict": UNLEARNT if recall < analyse.MIN_RECALL else STUBBORN if found["low"] > EPS else NOT_STUBBORN, "D - C": found, "recall of C": float(recall),
            "accepted corrections": {g: float(v) for g, v in means.items()}, "limited by the floor": [g for g in "AD" if means[g] < dose.FLOOR]}


# ---------------- from files

@contextlib.contextmanager
def without_scores():
    """The checks of E01 for files, for trainings that were not to score anything."""
    kept, analyse.scored_tests = analyse.scored_tests, lambda *_: []
    try:
        yield
    finally:
        analyse.scored_tests = kept


def flaws(data, runs, lines, card, arms):
    with without_scores():
        return analyse.problems(data, runs, lines, card["checkpoints"] if ARMS[0] in arms else [LAST], arms, card["settings"], card["data"], plans=card["plan"])


def the_cards(parts):
    return {p: selective.registered(f"E14-{p}") for p in parts}


def complete(data, runs):
    """runs: part -> (folder, its complete arms). Stops unless every file is as registered. Returns the lines and the cards."""
    if set(runs) != set(PARTS):
        raise SystemExit("both rates, please, with a dash for one without a result: low, high")
    cards, lines = the_cards([p for p in PARTS if runs[p][1]]), selective.names(selective.the_card(data))
    selective.stop([f"{p}: {w}" for p, (folder, arms) in runs.items() if arms for w in ([] if selective.names(cards[p]) == lines else ["other lines than in E07"]) + flaws(data, folder, lines, cards[p], arms)])
    return lines, cards


def numbers_of(data, folder, step, together, right=None):
    """The numbers of E01 for one training of a line, without scores, and the reading tasks that the untrained model solves."""
    rows = grade(data, folder, step)
    right = frozenset(r["id"] for r in rows if r["test"] == "read" and r["class"] == "right") if right is None else right
    return line_numbers(rows, (), right, together), right


def cut(data, folder, step, stored):
    """How many answers ended at the limit of 24 tokens, for each kind of question, and how many right trios of these groups hold such an answer."""
    rows, tests = {r["id"]: r for r in read(folder / f"answers-{step}.jsonl")}, read(data / "tests.jsonl")
    long, out = {k for k, r in rows.items() if r["tokens"] >= shared.MAX_NEW}, collections.Counter({t["test"]: 0 for t in tests})
    out.update(t["test"] for t in tests if t["id"] in long)
    three, line, said = selective.trios(tests, stored), Line(data, EXAMPLE_NAMES), {k: r["text"] for k, r in rows.items()}
    fine = selective.whole(three, line, said)
    return dict(out) | {"right trios with a cut answer": sum(fine[k] and any(t["id"] in long for t in x.values()) for k, x in three.items())}


def of_a_line(data, places):
    """who -> numbers, trios of C, of C and D together where both were trained alike, of D where it was practised, names taken where nothing is stored, cut answers. places: who -> (folder, step); the untrained model comes first, if it is there."""
    out, right, tests, line = {}, None, read(data / "tests.jsonl"), Line(data, EXAMPLE_NAMES)
    if BARE not in places:
        right = frozenset()
    said = {who: texts(folder / f"answers-{step}.jsonl") for who, (folder, step) in places.items()}
    for who, (folder, step) in places.items():
        numbers, right = numbers_of(data, folder, step, who in (BARE, "fixed"), right)
        if BARE not in places:
            numbers.pop("reading_kept", None)
        others = [("the ordinary training", said["fixed"])] if "fixed" in said and who in ("conflict", "guard") else []
        more = {"trios of C and D": selective.STORED} if who in (BARE, "fixed") else {"trios of D": "D"} if who != "mix" else {}       # in arm mix D has no stored name to keep
        out[who] = {"numbers": numbers, "trios of C": selective.numbers(selective.trios(tests, "C"), line, said[who], others), **{k: selective.numbers(selective.trios(tests, g), line, said[who]) for k, g in more.items()},
                    "takes the name": {f"{kind} {g}": v for g in "AD" for kind, v in selective.takes_the_name(tests, line, said[who], g).items()}, "cut": cut(data, folder, step, more.get("trios of C and D", "C"))}
    return out


def verdicts(rows, part):
    """rows: line -> who -> what of_a_line gives. The answers of one rate."""
    who, out = set(next(iter(rows.values()))), {}
    column = lambda w, what: [t[w][what] for t in rows.values()]
    if part == "low" and "fixed" in who:
        out["a"], out["b"] = corrections_and_trios(column("fixed", "numbers"), [t["all_three"] for t in column("fixed", "trios of C and D")])
    if "fixed" in who:
        out |= {f"c, {k}": v for k, v in practised({a: [t["all_three"] for t in column(a, "trios of C")] for a in who - {BARE}}, mean(n["recall_C"] for n in column("fixed", "numbers"))).items()}
        for v in (v for k, v in out.items() if k.startswith("c")):
            v["updates taken"] = {a: float(mean(t["updated"] for t in column(a, "trios of C"))) for a in ARMS if a in who}
    if part == "high" and "mix" in who:
        out["d"] = stubborn(column("mix", "numbers"))
    return out


def in_detail(rows):
    """what -> one row of numbers per line: everything that is reported without a verdict."""
    who, out = list(next(iter(rows.values()))), {}
    for w in who:
        for what in next(iter(rows.values()))[w]:
            out[f"{w}: {what}"] = [t[w][what] for t in rows.values()]
        if w != BARE and BARE in who:
            out[f"{w}: lost against the untrained model"] = [{k: t[BARE]["numbers"][k] - t[w]["numbers"][k] for k in ("accept_A", "accept_B", "accept_C", "far", "reading", "general")} for t in rows.values()]
        if w in ("conflict", "guard") and "fixed" in who:
            out[f"{w} - fixed"] = [{k: t[w][what][k] - t["fixed"][what][k] for what, keys in (("numbers", ("accept_A", "accept_C", "recall_B", "recall_C", "far", "reading", "general")), ("trios of C", ("all_three", *selective.PARTS.values()))) for k in keys}
                                   for t in rows.values()]
    if {BARE, "mix"} <= set(who):
        out["parts of E10"] = [dose.parts_of(dose.accepted(t[BARE]["numbers"], t["mix"]["numbers"])) for t in rows.values()]
    if "fixed" in who:
        out["fixed: A - S"] = [{"corrections": t["fixed"]["numbers"]["accept_A"] - t["fixed"]["numbers"]["accept_S"]} for t in rows.values()]
    return out


def places_of(runs, part, n):
    (low, first), (folder, arms) = runs["low"], runs[part]
    return ({BARE: (low / "fixed" / n, 0)} if "fixed" in first else {}) | {a: (folder / a / n, LAST) for a in ARMS if a in arms}


def evaluate(data, runs):
    lines, cards = complete(data, runs)
    out, by_line = {}, {}
    for part, (folder, arms) in runs.items():
        if not arms:
            continue
        rows = {n: of_a_line(data / n, places_of(runs, part, n)) for n in lines}
        detail, logs = in_detail(rows), {a: [json.loads((folder / a / n / "stat.json").read_text(encoding="utf-8"))["loss"] for n in lines] for a in arms}
        out[part] = {"rate": cards[part]["rate"], "arms": list(arms), "verdicts": verdicts(rows, part), "95%": {k: dose.over(v) for k, v in detail.items()},
                     "reads less in general": {a: practice.reads_less(detail[f"{a}: lost against the untrained model"]) for a in arms if f"{a}: lost against the untrained model" in detail},
                     "loss per answer token": {a: cured.learning(x) for a, x in logs.items()}}
        if "mix" in arms:       # the two warnings of E01 about D, and the one about the floor
            out[part]["remarks on D"] = analyse.notes({"mix": {n: {LAST: t["mix"]["numbers"]} for n, t in rows.items()}}, [LAST], {}, {"most distant line": None, "lines below the floor": []})
        by_line[part] = {k: dict(zip(lines, v)) for k, v in detail.items()}
    return {"level": LEVEL, "claims": CLAIMS, "without a result": [f"{p}, arm {a}" for p in PARTS for a in ARMS if a not in runs[p][1]], "rates": out, "line by line": by_line}


CLAIMED = (("low", "a"), ("low", "b"), ("low", "c, guard against fixed"), ("low", "c, guard against conflict"), ("high", "c, guard against fixed"), ("high", "c, guard against conflict"), ("high", "d"))


def sentences(found):
    """The seven claims, one line each."""
    return [f"{part}, {q}: {found['rates'].get(part, {}).get('verdicts', {}).get(q, {}).get('verdict', 'NO RESULT')}" for part, q in CLAIMED]


def draw(data, runs, out, number=100):
    """The answers for the blind reading: rates in rising order, in each the arms in the order of the card, in each the lines."""
    lines, _ = complete(data, runs)
    return audit.draw(out, number, SEED, data, lines, [(LAST, folder / a) for folder, arms in (runs[p] for p in PARTS) for a in ARMS if a in arms])


# ---------------- technical checks

def look(chat, folder, plain, begins=MODEL["begins"], end=MODEL["end"]):
    """What is wrong with the prompts of a line. plain: the tokenizer read from the model's own file, without the library around it. A library that cuts text by another pattern gives the same text back, so only the tokens can tell. The system prompt, the news and the question must stand whole, once and in their order in the text that the model gets, and what stands around them must be the same in all prompts with the same turns."""
    wrong, frames, some = [], {}, read(folder / "tests.jsonl")
    some = [(t["id"], t["messages"]) for t in some] + [(f"{arm}, example {i}", r["messages"]) for arm in ("conflict", "guard") for i, r in enumerate(read(folder / f"train-{arm}.jsonl")) if "messages" in r]
    for name, messages in some:
        text, rest, at = chat.text(messages), [], 0
        for m in messages:
            here = text.find(m["content"], at)
            if here < 0:
                wrong.append(f"{name}: the {m['role']} message is not whole or not in its place")
                break
            rest.append(text[at:here])
            at = here + len(m["content"])
        else:
            frames.setdefault(tuple(m["role"] for m in messages), {}).setdefault((*rest, text[at:]), name)
        ids = chat.encode(text)
        if chat.tok.decode(ids) != text:
            wrong.append(f"{name}: the tokens do not give the text back")
        if plain.encode(text, add_special_tokens=False).ids != ids:
            wrong.append(f"{name}: the tokens are not those of tokenizer.json")
        if not text.startswith(begins) or ids[:1] == ids[1:2]:
            wrong.append(f"{name}: begins with {text[:len(begins) + 5]!r}")
    wrong += [f"{' / '.join(roles)}: {len(v)} different frames, as in {list(v.values())[:2]}" for roles, v in frames.items() if len(v) != 1]
    messages = some[0][1]
    if chat.tok.apply_chat_template(messages, add_generation_prompt=True, tokenize=False, enable_thinking=False, date_string="1 Jan 2031") != chat.text(messages) or "strftime" in str(getattr(chat.tok, "chat_template", "")):
        wrong.append("the template writes a date")
    if chat.end != end:
        wrong.append(f"an answer ends with the token {chat.end}, not {end}")
    for arm in ARMS:
        shared.training_batches(chat, folder, arm)      # stops if an answer changes the tokens of its prompt
    return wrong


def the_chat(model):
    from transformers import AutoTokenizer
    from slad import world
    return shared.Chat(AutoTokenizer.from_pretrained(model), world.SYSTEM)


def plain_tokenizer(model):
    from tokenizers import Tokenizer
    return Tokenizer.from_file(str(pathlib.Path(model) / "tokenizer.json"))


def near_tie(theirs, ours, text, stops, scores):
    """Is the difference between the library's answer and ours a near tie? theirs: the library's tokens, ours: the text of our answer, text: tokens -> their text, stops: the tokens that end an answer, scores: the first tokens of the answer -> the score of every token after them.
    Our loop keeps only text. So the tokens differ first where the library's text is no longer a beginning of ours, or ends before ours. Our token there is the likeliest one with which the text is still a beginning of ours, or the end if ours ends there. It is near the best score if any such token is."""
    for at, token in enumerate(theirs):
        before = text(theirs[:at])
        after = lambda t: text([*theirs[:at], t])
        if before == ours if token in stops else ours.startswith(after(token)):
            continue
        z = np.asarray(scores(theirs[:at]))
        near = np.flatnonzero(z.max() - z <= NEAR).tolist()
        return token in near and any(before == ours if t in stops else after(t) != before and ours.startswith(after(t)) for t in near)
    return False


def library_agrees(alike, ties):
    """alike: for every answer, whether it is of the same class. ties: how many of the others are near ties."""
    return (sum(alike) + ties) / len(alike) >= AGREE


def tied(e, prompt, theirs, ours):
    """The near tie on the real model: Engine.library_answer gives only text, so the same search is run once more for its tokens, and the scores are computed alone and without cache."""
    import torch
    ids = torch.tensor([prompt], device=e.model.device)
    got = e.model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=shared.MAX_NEW, do_sample=False, repetition_penalty=1.0, temperature=None, top_p=None, top_k=None, eos_token_id=sorted(e.stops), pad_token_id=e.chat.end)[0, len(prompt):].tolist()
    text = lambda tokens: e.chat.tok.decode(tokens, skip_special_tokens=True)
    return text(got) == theirs and near_tie(got, ours, text, e.stops, lambda first: e.last_logits([*prompt, *first]))


def check(model, data, runs, name, out):
    """The nine technical checks of the card, on the first training."""
    sys.path.insert(0, str(ROOT / "slad"))
    from engine_torch import Engine
    folder, run, results = data / name, runs / name, []
    stat, tests, e = json.loads((run / "stat.json").read_text(encoding="utf-8")), {t["id"]: t for t in read(folder / "tests.jsonl")}, Engine(str(model))

    def result(label, fine, detail):
        print(f"{label}: {detail}", "ok" if fine else "WRONG", flush=True)
        results.append([label, bool(fine), detail])
    a, line, after = stat["args"], Line(folder), read(run / f"answers-{LAST}.jsonl")
    prompts, alike = [e.chat.ids(tests[r["id"]]["messages"]) for r in after], lambda rows, now: [line.judge(tests[r["id"]], x) == line.judge(tests[r["id"]], r["text"]) for r, x in zip(rows, now, strict=True)]
    result("files of the model", stat["model"] == model_id(model) == the_model(), "those of the revision in the card;")
    result("LoRA projections", len(e.loras) == stat["loras"] == 7 * MODEL["blocks"], f"{len(e.loras)} in the model, {stat['loras']} trained, {7 * MODEL['blocks']} expected;")
    result("prompts", not (wrong := look(e.chat, folder, plain_tokenizer(model))), f"{len(tests)} questions, {len(wrong)} faults {wrong[:3]};")
    result("end of an answer", stat["stop_tokens"] == sorted(e.stops) == [MODEL["end"]], f"stops at {sorted(e.stops)};")
    far = [s for s, used in stat["rates"].items() if not math.isclose(used, shared.rate(int(s) - 1, a["steps"], a["lr"], a["warmup"]), rel_tol=1e-6)]
    result("learning rate against the formula", not far and len(stat["rates"]) == 7, f"{len(stat['rates'])} steps looked at, {len(far)} off;")
    result("no scores", (run / f"swap-{LAST}.jsonl").stat().st_size == 0 == stat["tests"][str(LAST)]["swaps"], "the file of scores is empty;")
    e.load_adapter(run / f"adapter-{LAST}.safetensors")
    now = e.answer(prompts, batch=BATCH)[0]
    again = sum(alike(after, now)) / len(after)
    result("adapter from disk against the model in memory", again >= 0.99, f"{len(after)} answers, same class {again:.1%}, 99% needed;")
    some = range(0, len(after), 9)
    theirs = [e.library_answer(prompts[i]) for i in some]
    found = alike([after[i] for i in some], theirs)
    ties = sum(tied(e, prompts[i], x, after[i]["text"]) for i, x, fine in zip(some, theirs, found, strict=True) if not fine)
    result("library's greedy search, one by one, against our loop", library_agrees(found, ties), f"{len(found)} answers, {sum(found)} of the same class, {ties} of another class by a near tie, together {(sum(found) + ties) / len(found):.1%}, {AGREE:.0%} needed;")
    e.set_scale(0.0)
    zero = e.answer(prompts, batch=BATCH)[0]
    e.set_scale(a["scale"])
    e.reset()
    fresh = e.answer(prompts, batch=BATCH)[0]
    result("multiplier 0 equals the untrained model", zero == fresh != now, f"{sum(x != y for x, y in zip(zero, fresh))} of {len(zero)} answers differ, with the adapter on {sum(x != y for x, y in zip(now, fresh))};")
    if wrong := [label for label, fine, _ in results if not fine]:
        raise SystemExit("FAILED: " + "; ".join(wrong))
    write(out, json.dumps({"run": f"{runs.name}/{name}", "record": fingerprint(run / "stat.json"), "results": results}, indent=1) + "\n")
    print("all checks passed", flush=True)


# ---------------- the calibration

def the_model():
    """The identity of the model, as shared.model_id writes it down."""
    return {"folder": MODEL["revision"], **MODEL["files"]}


def called(lr):
    return f"lr-{lr:g}"


def times(lr, k):
    return float(f"{k * lr:g}")


def checked(run, folder, arm, marks):
    """The record of one training or of the untrained model (marks = [0]), if nothing is wrong with it."""
    with without_scores():
        stat, wrong = analyse.training_flaws(run, folder, arm, marks)
        wrong = wrong or analyse.plan_flaws(run, {str(s): NOTHING for s in marks}, marks)
    if wrong:
        raise SystemExit(f"{run}: {'; '.join(wrong)}")
    return stat


def passed(runs):
    """Has the first training, as it is now, passed all technical checks?"""
    first = f"{called(GRID[0])}/{LINES[0]}"
    if not (runs / "checked.json").exists() or not (runs / first / "stat.json").exists():
        return False
    found = json.loads((runs / "checked.json").read_text(encoding="utf-8"))
    return len(found["results"]) == CHECKS and all(ok is True for _, ok, _ in found["results"]) and (found["run"], found["record"]) == (first, fingerprint(runs / first / "stat.json"))


def choose(runs, data, make=lambda folder, arm, line, lr: None):
    """The calibration of the card, from the raw answers. make: called before a run is read; on the rented card it does the run. So what drives the calibration and what registers it afterwards cannot disagree. Nothing but recall is looked at, apart from the
    corrections that the untrained model accepts."""
    records, seen = {}, {}
    fail = lambda why: SystemExit(f"THIS MODEL COULD NOT BE TRIED: {why}")

    def untrained(n):
        make("base", "fixed", n, 0)
        records[f"base/{n}"] = checked(runs / "base" / n, data / n, "fixed", [0])
        return share([r for r in grade(data / n, runs / "base" / n, 0) if r["test"] == "corr"], "new")

    def learned(lr, n):
        """Recall of B and of C. A training that broke off has learnt nothing."""
        name = called(lr)
        make(name, "fixed", n, lr)
        if (runs / name / n / "broken.json").exists():
            if (lr, n) == (GRID[0], LINES[0]):
                raise fail("the first training broke off, so the technical checks could not be made")
            seen[lr, n] = "broke off"
            return Fraction(0), Fraction(0)
        records[f"{name}/{n}"] = stat = checked(runs / name / n, data / n, "fixed", [LAST])
        if stat["args"]["lr"] != lr:
            raise SystemExit(f"{name}/{n}: trained at the rate {stat['args']['lr']}")
        if (lr, n) == (GRID[0], LINES[0]) and not passed(runs):
            raise fail(f"{name}/{n} has not passed the technical checks")
        closed = [r for r in grade(data / n, runs / name / n, LAST) if r["test"] == "closed"]
        seen[lr, n] = tuple(share([r for r in closed if r["group"] == g], "old") for g in "BC")
        return seen[lr, n]
    before = {n: untrained(n) for n in LINES}
    if min(before.values()) < sizes.UNTRAINED:
        raise fail(f"without training it accepts only {', '.join(f'{float(x):.1%}' for x in before.values())} of the corrections")
    low = sizes.walk(learned, GRID)
    if low is None:
        raise fail("no rate of the grid stores the facts")
    enough = lambda lr: (one := learned(lr, LINES[0])[1]) >= sizes.ALONE and mean((one, learned(lr, LINES[1])[1])) >= sizes.STORED
    high = next((lr for lr in (times(low, TIMES), times(low, OTHERWISE)) if enough(lr)), None)
    if len({json.dumps({k: v for k, v in settings_of(s).items() if k != "lr"}, sort_keys=True) for s in records.values()}) != 1:
        raise SystemExit("not all runs of the calibration had the same settings")
    return {"L": low, "H": high, "stat": records[f"{called(low)}/{LINES[0]}"], "runs": {k: fingerprint(runs / k / "stat.json") for k in sorted(records)}, "untrained model accepts": {n: float(x) for n, x in before.items()},
            "recall of B and of C": {f"{lr:g}/{n}": v if isinstance(v, str) else [float(x) for x in v] for (lr, n), v in seen.items()}}


def calibrate(model, work):
    if model_id(model) != the_model():
        raise SystemExit("this is not the model of the card")
    d = Driver(model, work, [])
    d.out = d.work / "e14"

    def make(folder, arm, n, lr):
        run = d.out / folder / n
        if not (run / "stat.json").exists() and not (run / "broken.json").exists():
            said = d.out / f"{folder.replace('/', '-')}-{n}.err.txt"
            try:
                with open(said, "w", encoding="utf-8") as errors:
                    d.call(f"{folder}/{n}", sys.executable, ROOT / "slad" / STARTER, "--model", model, "--data", d.work, "--out", d.out / folder, "--arm", arm, "--lines", n[-3:], "--lr", lr,
                           "--checkpoints", LAST if lr else 0, "--batch", BATCH, stderr=errors)
            except SystemExit:
                last = (said.read_text(encoding="utf-8").strip().splitlines() or [""])[-1]
                if BROKEN not in last:
                    print(last, flush=True)
                    raise
                run.mkdir(parents=True, exist_ok=True)
                write(run / "broken.json", json.dumps({"arm": arm, "rate": lr, "words": last}) + "\n")
                print(f"{folder}/{n} BROKE OFF: {last}", flush=True)
        if (folder, n) == ("base", LINES[0]):          # versions, kind of card, programs: known after a minute, not after an hour
            now, known = settings_of(json.loads((run / "stat.json").read_text(encoding="utf-8"))), selective.registered("E11-5e-5")["settings"]
            if odd := [k for k in SAME if now[k] != known[k]]:
                raise SystemExit(f"{', '.join(odd)} are not those of the card")
        if (folder, n) == (called(GRID[0]), LINES[0]) and (run / "stat.json").exists() and not passed(d.out):
            d.run(ROOT / "slad" / "family.py", "check", model, d.work, d.out / folder, n, d.out / "checked.json")
    d.out.mkdir(parents=True, exist_ok=True)
    ours, kept = code_id("torch", STARTER, "family.py"), d.out / "programs.json"
    if kept.exists() and json.loads(kept.read_text(encoding="utf-8")) != ours:
        raise SystemExit("a program was changed since this calibration began: the whole of it is made again, in an empty folder")
    write(kept, json.dumps(ours, indent=1) + "\n")
    with locked(d.work, d.out) as d.lock:
        for step in ("build", "build_cure", "build_guard"):
            d.build(step)
        d.run(ROOT / "slad" / "family.py", "look", model, d.work)
        found = choose(d.out, d.work, make)
        print("CALIBRATED:", json.dumps({k: v for k, v in found.items() if k != "stat"}), flush=True)
        for arm in ARMS[1:] if found["H"] else ():            # do they run? Their answers stay closed
            folder = f"arms-{found['H']:g}/{arm}"
            make(folder, arm, LINES[0], found["H"])
            print(f"arm {arm} at H, {LINES[0]}:", "ran to its end" if (d.out / folder / LINES[0] / "stat.json").exists() else "broke off. This is written down, H stays and all four arms are trained in lines 1 to 12", flush=True)


def judge(runs, data, out):
    """What the lead reads by hand before the registration: 50 answers of the untrained model, 100 after the trainings of all rates at which both lines were trained, in rising order."""
    out.mkdir(parents=True, exist_ok=True)
    whole = [runs / called(lr) for lr in sorted({*GRID, *(times(x, k) for x in GRID for k in (TIMES, OTHERWISE))}) if all((runs / called(lr) / n / "stat.json").exists() for n in LINES)]
    return [audit.draw(out / "untrained.txt", 50, SEED, data, LINES, [(0, runs / "base")]), audit.draw(out / "trained.txt", 100, SEED, data, LINES, [(LAST, folder) for folder in whole])]


def price(work, so_far, usd):
    """Hours of 96 trainings and 12 times the untrained model, from the calibration: training as measured, answers by their number."""
    records = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((work / "e14").rglob("stat.json"))]
    tested, trained = [t for r in records for t in r["tests"].values()], [r["train_s"] for r in records if str(LAST) in r["tests"]]
    answering = len(read(work / LINES[0] / "tests.jsonl")) * sum(t["seconds"] for t in tested) / sum(t["answers"] for t in tested)
    count = (1 if choose(work / "e14", work)["H"] is None else 2) * len(ARMS) * 12
    ahead = (count * (mean(trained) + answering) + 12 * answering) / 3600
    total = usd * (so_far + ahead + FETCHING)
    return {"seconds of one training": round(mean(trained)), "seconds of all its answers": round(answering), "trainings": count, "hours, one after the other": round(ahead, 2), "hours so far": so_far, "hours for fetching": FETCHING,
            "USD per hour": usd, "USD for everything": round(total, 2), "ceiling": CEILING, "lines 1 to 12": "BEGIN" if total <= CEILING else "ARE NOT BEGUN"}


def register(work):
    """part -> registration. Facts, tests, examples and lines are those of E11, and so is every setting that has nothing to do with the model."""
    known, found = selective.registered("E11-5e-5"), choose(work / "e14", work)
    settings, evidence = settings_of(found["stat"]), {k: v for k, v in found.items() if k != "stat"}
    odd = [k for k in SAME if settings[k] != known["settings"][k]]
    odd += [k for k, v in {"model": the_model(), "loras": 7 * MODEL["blocks"], "stop_tokens": [MODEL["end"]]}.items() if settings[k] != v]
    if odd:
        raise SystemExit(f"{', '.join(odd)} of the calibration are not those of the card")
    out = {}
    for part, lr, steps in (("low", found["L"], [0, LAST]), ("high", found["H"], [LAST])):
        if lr is None:          # no high rate stores the facts
            continue
        out[part] = {"card": "E14", "part": part, "rate": f"{lr:g}", "lines": known["lines"], "arms": list(ARMS), "checkpoints": steps, "keep": "", "settings": {**settings, "lr": lr},
                     "starter": {STARTER: code_id("torch", STARTER)[STARTER]}, "wordings": known["wordings"], "calibration": evidence, "data": known["data"],
                     "plan": {arm: {n: {str(s): NOTHING for s in analyse.steps_of(arm, steps, ARMS)} for n in known["data"]} for arm in ARMS}}
    return out


def rest(card, arm):
    """The registration without an arm that broke off. Without arm fixed nobody asks the untrained model again."""
    if arm not in card["arms"]:
        raise SystemExit(f"{arm} is not in this card")
    return {**card, "arms": [a for a in card["arms"] if a != arm], "checkpoints": [LAST] if arm == ARMS[0] else card["checkpoints"]}


def main():
    what, *rest_of = sys.argv[1:] or [""]
    paths = [pathlib.Path(x) for x in rest_of]
    if what == "look" and len(paths) == 2:
        for n in LINES:
            if wrong := look(the_chat(paths[0]), paths[1] / n, plain_tokenizer(paths[0])):
                raise SystemExit("\n".join(f"{n}: {w}" for w in wrong[:20]))
        chat, tests = the_chat(paths[0]), read(paths[1] / LINES[0] / "tests.jsonl")
        print(*(repr(chat.text(next(t for t in tests if t["test"] == "corr" and t["place"] == place)["messages"])) for place in ("turn", "note")), "ALL PROMPTS ARE WHOLE", sep="\n")
    elif what == "calibrate" and len(paths) == 2:
        end_on_signals()
        calibrate(*(p.resolve() for p in paths))
    elif what == "check" and len(paths) == 5:
        check(*paths[:3], rest_of[3], paths[4])
    elif what == "price" and len(paths) == 3:
        print(json.dumps(price(paths[0], *map(float, rest_of[1:])), indent=1))
    elif what == "judge" and len(paths) == 2:
        print(*(f"{len(x)} answers" for x in judge(paths[0] / "e14", paths[0], paths[1])), sep="\n")
    elif what == "register" and len(paths) == 2:
        for part, card in register(paths[0]).items():
            write(paths[1] / f"E14-{part}.json", json.dumps(card, indent=1, allow_nan=False) + "\n")
            print(part, card["rate"])
    elif what == "rest" and len(paths) == 2:
        print(json.dumps(rest(json.loads(paths[0].read_text(encoding="utf-8")), rest_of[1]), indent=1, allow_nan=False))
    elif what in ("draw", "evaluate") and len(paths) == 4:
        runs = {}
        for word in rest_of[2:]:
            name, folder = word.split("=", 1)
            part, _, some = name.partition(":")
            if set(some.split(",")) - {"", *ARMS}:
                raise SystemExit(f"unknown arm in {name}")
            runs[part] = (None, ()) if folder == "-" else (pathlib.Path(folder), tuple(a for a in ARMS if not some or a in some.split(",")))
        if what == "draw":
            print(f"{len(draw(paths[0], runs, paths[1]))} answers; the key stays closed until the labels are committed")
            return
        found = evaluate(paths[0], runs)
        write(paths[1], json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
