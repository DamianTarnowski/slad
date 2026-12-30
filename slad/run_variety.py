"""E42 on a rented card: trains the two new arms and asks every way. NVIDIA, PyTorch, Linux. It prints no answer, and no share but those of the trial.

THE TRIAL, before the registration. It says at every step whether to go on. DATA is any folder:

    python slad/run_variety.py orders MODEL_DIR WORK TRIAL_OUT                             first of all, without any training: does the untrained model follow at least two of the orders under all three prompts? Shows and keeps yes or no only. If not, it ends with code 1, and nothing is trained
    python slad/run_variety.py again MODEL_DIR WORK TRIAL_OUT                              trains line 1 of arm fixed-many of E17 once more and holds its 2,580 usual answers against the published ones
    for s in build build_cure build_guard build_prompts build_variety; do python -m slad.$s DATA 101; done
    python -m slad.variety register DATA ANSWERS_OF_E41 TOKENIZER_DIR lines=101 > trial.json
    python slad/run_variety.py train trial.json MODEL_DIR WORK TRIAL_OUT 101
    python slad/run_variety.py trial trial.json MODEL_DIR WORK TRIAL_OUT                   are the facts stored, has natural learnt its two forms, does the asking agree with the library, and how long does it take?

THE RUN, after the registration (python -m slad.variety register):

    python slad/run_variety.py train cards/E42.json MODEL_DIR WORK OUT LINES [short] [natural]
    python slad/run_variety.py ask cards/E42.json MODEL_DIR WORK OUT LINES WAY=DIR ...     LINES for example 1-6. DIR/line-001/adapter-648.safetensors are the older adapters, for eight and mix. The ways untrained, short and natural are named without =DIR

Of LINES a way is asked those in which the card has it. Several processes may have the same WORK and OUT at the same time, for other lines or ways. What is finished and whole is skipped, so the same command goes on after an interruption. A list with a record is never asked again: if it is not as registered, the run stops.
Results: OUT/runs/ARM/line-001 (ARM is fixed-short or fixed-natural) and OUT/answers/WAY/line-001.
"""
import json
import pathlib
import sys
import tarfile
import time
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import build_prompts, natural, orders, run_prompts, shared, variety as study, world  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.judge import words  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_forms import lines_of  # noqa: E402
from slad.run_gaps import alone, holding, ready, there  # noqa: E402
from slad.run_lines import done  # noqa: E402
from slad.run_orders import an_engine  # noqa: E402
from slad.run_other_orders import answers  # noqa: E402
from slad.run_prompts import as_registered, engine_run, load  # noqa: E402

BUILT = (*run_prompts.BUILT, "build_variety")
ADAPTER, USUAL = f"adapter-{study.STEP}.safetensors", f"answers-{study.STEP}.jsonl"
FEWEST, SAME, STORED = 18, Fraction(99, 100), 46          # so many of 20 answers must agree with the library, this share of the usual answers with E17, and so many of 48 plain questions about C must be answered with the stored name
OF_E17 = ROOT / "results" / "E17" / "raw.tar.xz"
now = lambda: time.strftime("%H:%M:%S")


def built(driver, wanted, lines, steps=BUILT):
    """The lines as registered. What is not there yet is built, by one process at a time. wanted: line -> its files."""
    with alone(driver.work):
        if left := [n for n in lines if not there(driver.work / n, wanted[n])]:
            for step in steps:
                driver.build(step, left)
        if odd := [n for n in lines if not there(driver.work / n, wanted[n])]:
            raise SystemExit(f"not the registered lines: {', '.join(odd)}")


def train(card, model, work, out, some, *ways):
    """In every arm the first training is compared with the registration before the next ones begin, the others when their process has ended."""
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    if odd := set(ways) - set(study.NEW):
        raise SystemExit(f"not trained here: {', '.join(sorted(odd))}")
    as_registered(card, model)
    if min(card["lines"]) > 100:
        worth_training(out)
    lines, ways, d, (starter,) = lines_of(card, some), [w for w in study.NEW if (w in ways or not ways) and study.ARM[w] in card["arms"]], Driver(model, work / study.SIZE, []), card["starter"]
    with holding(out, study.SIZE, ways, lines) as d.lock:
        built(d, card["data"], lines)
        for arm in (study.ARM[w] for w in ways):
            finished = lambda n: done(out / "runs" / arm / n, card, d.work / n, arm)
            for part in (lines[:1], lines[1:]):
                if left := [n for n in part if not finished(n)]:
                    engine_run(d, starter, card["settings"], arm, out / "runs" / arm, left)
                if missing := [n for n in left if not finished(n)]:
                    raise SystemExit(f"{arm}: {', '.join(missing)} left no result")
                if part:
                    print("TRAINED", arm, ", ".join(part), now(), flush=True)
    print("ALL TRAINED", *ways, *lines, flush=True)


# ---------------- asking

def one_round(engine, out, card, way, name, which, tests, path=None):
    """Asks a list and writes the answers, the record last. Then the list has to pass the checks that the evaluation makes. The trial goes the same way."""
    s, start, target = card["asking"], time.perf_counter(), study.folder_of(out, way, name)
    about = study.made(card, way, name, which, study.adapter_of(out, card, way, name))
    if way == study.UNTRAINED:
        engine.set_scale(0.0)
    else:
        ready(engine, path, about["adapter"], s["scale"])
    ids, texts, rows = answers(engine, tests, s["batch"])
    target.mkdir(parents=True, exist_ok=True)
    shared.write_rows(target / f"{which}.jsonl", rows)
    shared.write(target / f"about-{which}.json", json.dumps({**about, "sha256": shared.fingerprint(target / f"{which}.jsonl")}) + "\n")
    if wrong := study.flaws(out, card, way, name, which, [t["id"] for t in tests]):
        raise SystemExit("not as registered: " + "; ".join(wrong))
    return ids, texts, f"{len(rows)} answers with {sum(r['tokens'] for r in rows)} tokens in {time.perf_counter() - start:.0f} s"


def ask(card, model, work, out, some, *given):
    model, work, out = (pathlib.Path(x).resolve() for x in (model, work, out))
    card, where = study.the_card(path=card), dict(x.partition("=")[::2] for x in given)
    if set(where) - set(study.ways_of(card)) or any(bool(x) != (way in card["adapters"]) for way, x in where.items()):
        raise SystemExit(__doc__)
    todo = [(n, way, which) for n in lines_of(card, some) for way in where for which in study.lists_of(way) if n in study.lines_of(way, which)]
    if not todo:
        return print("none of these lines is asked", *where)
    if shared.model_id(model) != card["asking"]["model"]:
        raise SystemExit("not as registered: the model")
    lines, d = list(dict.fromkeys(n for n, _, _ in todo)), Driver(model, work / study.SIZE, [])
    with holding(out, study.SIZE, list(where), lines) as d.lock:
        built(d, card["data"], lines)
        if missing := [f"{study.ARM[w]}, {n}" for n in lines for w in where if w in study.NEW and not done(out / "runs" / study.ARM[w] / n, card, d.work / n, study.ARM[w])]:
            raise SystemExit(f"not trained yet: {'; '.join(missing)}")
        engine = an_engine(model, card["asking"])
        for n, way, which in todo:
            tests, plan = study.questions(d.work / n, which, way), study.plan_name(way, which)
            if (study.list_id(tests), study.list_id(tests, engine.chat.ids)) != (card["asked"][n][plan], card["tokens"][n][plan]):
                raise SystemExit(f"{n}: not the registered questions")
            if (study.folder_of(out, way, n) / f"about-{which}.json").exists():                # what is whole is never asked again, and what is not as registered stops the run
                if wrong := study.flaws(out, card, way, n, which, [t["id"] for t in tests]):
                    raise SystemExit("not as registered: " + "; ".join(wrong))
                print("finished before", way, n, which, flush=True)
                continue
            folder = out / "runs" / study.ARM[way] if way in study.NEW else pathlib.Path(where[way]).resolve()
            print("ANSWERED", way, n, which, one_round(engine, out, card, way, n, which, tests, folder / n / ADAPTER)[2], now(), flush=True)
    print("ALL ANSWERED", *where, *lines, flush=True)


# ---------------- the trial

def which_count(said):
    """prompt -> order -> whether the order counts under this prompt, by the rule of the evaluation, and the orders that count under all three. said: id -> text of the general list of the run. No share leaves this function."""
    has = lambda p, o, cell: Fraction(sum(orders.follows(o, text) for k, text in said.items() if k.split("/")[1] == cell), len(study.e41.general()))
    f = {p: {o: {"F": has(p, o, f"{p}+{o}"), "by accident": has(p, o, p)} for o in study.ORDERS} for p in study.UNSEEN}
    good = lambda some: study.good_orders({study.UNTRAINED: {"": {"F": some}}})
    return {p: {o: o in good(dict.fromkeys(study.UNSEEN, f[p])) for o in study.ORDERS} for p in study.UNSEEN}, good(f)


def worth_training(out):
    """Stops if the step "orders" has not been done here, or if fewer than two orders count. Then claims 2 and 3 could not be measured, whatever is trained."""
    if not (path := out / "orders.json").is_file():
        raise SystemExit("the step \"orders\" comes before any training")
    if len(load(path)["orders that count"]) < study.FEWEST:
        raise SystemExit("STOP: fewer than two orders count under all three prompts. Nothing is trained, and the card is given up in public or replaced by a new draft")


def orders_first(model, work, out):
    """The untrained model gets the general list of the run once. Kept is only which orders count, no answer and no share. The run asks the list again."""
    model, work, out = (pathlib.Path(x).resolve() for x in (model, work, out))
    s, tests, path = study.of_card("E41-3B")["settings"], study.questions(None, "general", study.UNTRAINED), out / "orders.json"
    if shared.model_id(model) != s["model"]:
        raise SystemExit("not as registered: the model")
    out.mkdir(parents=True, exist_ok=True)
    with holding(out, study.SIZE, ["orders"], ["first"]):
        if not path.is_file():
            engine = an_engine(model, s)
            engine.set_scale(0.0)
            each, some = which_count({r["id"]: r["text"] for r in answers(engine, tests, s["batch"])[2]})
            shared.write(path, json.dumps({"card": "E42", "way": study.UNTRAINED, "list": study.list_id(tests), **s, "code": shared.code_id("torch", *study.PROGRAMS), "counts": each, "orders that count": some}, indent=1) + "\n")
        for p, x in load(path)["counts"].items():
            print(f"orders {p}: {', '.join(f'{o} {("no", "yes")[y]}' for o, y in x.items())}", flush=True)
    worth_training(out)
    print("GO ON: these orders count under all three prompts:", *load(path)["orders that count"], flush=True)


def again(model, work, out):
    """Is this the machine on which eight was trained? The same training on the same kind of card has given the same bytes in every trial so far, so that is expected. Fewer than 99 of 100 same answers stop the study."""
    model, work, out = (pathlib.Path(x).resolve() for x in (model, work, out))
    worth_training(out)
    card, n, arm, d = study.of_card("E17-3B"), "line-001", "fixed-many", Driver(model, work / "again", [])
    as_registered({**card, "starter": {}, "programs": {}}, model)
    with holding(out, study.SIZE, ["again"], [n]) as d.lock:
        built(d, card["data"], [n], run_prompts.BUILT)
        start = time.perf_counter()
        engine_run(d, study.STARTER, card["settings"], arm, out / "again" / arm, [n])
        if not done(out / "again" / arm / n, card, d.work / n, arm):
            raise SystemExit("the training left no result")
    with tarfile.open(OF_E17) as archive:
        old = [json.loads(x) for x in archive.extractfile(f"./runs/{arm}/{n}/{USUAL}").read().decode("utf-8").splitlines()]
    mine = shared.read(out / "again" / arm / n / USUAL)
    if [r["id"] for r in mine] != [r["id"] for r in old]:
        raise SystemExit("other questions than in E17")
    same = sum(a["text"] == b["text"] for a, b in zip(mine, old, strict=True))
    print(f"again: {same} of {len(old)} usual answers are the text of E17, {time.perf_counter() - start:.0f} s", flush=True)
    if Fraction(same, len(old)) < SAME:
        raise SystemExit("STOP: this machine does not train as the one of E17 did. Nothing is registered before the reason is found")
    print("THE SAME" if same == len(old) else "NOT ALL THE SAME: the number goes into the journal and on the page", flush=True)


def trial_questions(folder):
    """The questions of the trial, none of them in the run: the general questions whose answers hold digits, and the facts of C in the other test question."""
    rows = [{"what": "general", "place": k, "test": "know", "accept": accept, "question": q} for k, (q, accept) in enumerate(orders.knowledge()) if any(c.isdigit() for a in accept for c in a)]
    np = {f["slot"]: f["np"] for f in shared.read(folder / "facts.jsonl")}
    facts = [{**t, "question": world.ask(world.TEST_QUESTIONS["q2"], np[t["slot"]])} for t in study.e41.facts(folder, study.STORED)]
    return {"general": study.under(rows, study.CELLS["general"]), "facts": study.under(facts, study.CELLS["facts"])}


def forms_of_trial(engine, folder, judge, batch):
    """Every fact of C in the first question of the training, under the eight prompts of the training. How many answers name the fact, and how many of these have the form that belongs to the prompt."""
    np = {f["slot"]: f["np"] for f in shared.read(folder / "facts.jsonl")}
    tests = [{**t, "id": f"{p}/{t['slot']}", "prompt": p, "messages": [{"role": "system", "content": text}, {"role": "user", "content": world.ask(world.TRAIN_QUESTIONS[0], np[t["slot"]])}]} for p, text in build_prompts.TRAINING.items() for t in study.e41.facts(folder, study.STORED)]
    _, texts, _ = answers(engine, tests, batch)
    found = {}
    for t, x in zip(tests, texts, strict=True):
        found.setdefault("bare" if t["prompt"] in build_prompts.BRIEF else "sentence", []).append(study.form_of(t, np[t["slot"]], judge, x))
    return {form: (sum(x == form for x in some), sum(x is not None for x in some), len(some)) for form, some in found.items()}


def trial(card, model, work, out):
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    if min(card["lines"]) <= 100:
        raise SystemExit("the trial is for calibration lines")
    as_registered(card, model)
    (n,), wrong, folder = study.names(card), [], work / study.SIZE / study.names(card)[0]
    ways, asked, judge = [w for w in study.NEW if study.ARM[w] in card["arms"]], trial_questions(folder), natural.judge_of(folder.parent, n)
    card |= {"asking": study.of_card("E41-3B")["settings"], "adapters": {}, "asked": {n: {k: study.list_id(v) for k, v in asked.items()}}}
    if odd := [f"{w}: no training" for w in ways if not done(out / "runs" / study.ARM[w] / n, card, folder, study.ARM[w])]:
        raise SystemExit("; ".join(odd))
    engine, stored = an_engine(model, card["asking"]), {f["slot"]: f for f in shared.read(folder / "facts.jsonl") if f["group"] == study.STORED}
    for w in (*ways, study.UNTRAINED):
        run = out / "runs" / study.ARM[w] / n if w in study.NEW else None
        if run:
            plain = [(r["id"].split("/")[1], r["text"]) for r in shared.read(run / USUAL) if r["id"].startswith("closed/") and r["id"].split("/")[2:4] == ["none", "none"] and r["id"].split("/")[1] in stored]
            old = sum(judge.judge({"test": "closed", **stored[slot]}, text) == "old" for slot, text in plain)
            wrong += [f"{w}: the facts are not stored"] * (len(plain) != 48 or old < STORED)
            print(f"trial {w}: {old} of {len(plain)} plain questions about C are answered with the stored name", flush=True)
        for which, tests in asked.items():
            if w == study.UNTRAINED and which == "facts":
                continue
            ids, texts, said = one_round(engine, out / "asked", {**card, "adapters": {w: {n: load(run / "stat.json")["files"][ADAPTER]}} if run else {}}, w, n, which, tests, run and run / ADAPTER)
            some = [(2 * k + 1) * len(tests) // 40 for k in range(20)]
            pairs, agree = [(engine.library_answer(ids[k]), texts[k]) for k in some], (lambda x: sum(judge.names(a) == judge.names(b) and words(a)[:3] == words(b)[:3] for a, b in x))
            same = agree(pairs)
            print(f"trial {w} {which}: {said}, longest prompt {max(map(len, ids))} tokens, {same} of 20 begin like those of the library and hold the same names, {sum(a == b for a, b in pairs)} are the same text", flush=True)
            if same < FEWEST:                # in E41 the neighbours in a batch were the reason. Asked one at a time there are none
                single = agree([(a, engine.answer([ids[k]], batch=1)[0][0]) for k, (a, _) in zip(some, pairs, strict=True)])
                wrong += [f"{w}, {which}: too few are those of the library, also one at a time"] * (single < FEWEST)
                print(f"trial {w} {which}: MISSED THE LIMIT of {FEWEST}. Asked one at a time, {single} of 20 agree. The number goes into the journal and on the page", flush=True)
        if w == study.NATURAL:
            for form, (right, there_, all_) in forms_of_trial(engine, folder, judge, card["asking"]["batch"]).items():
                wrong += [f"{w}: has not learnt when an answer is {form}"] * (not there_ or Fraction(right, there_) < study.FORM or Fraction(there_, all_) < study.KNOWS)
                print(f"trial {w}: {there_} of {all_} answers name the fact where {form} belongs, and {right} of these have this form", flush=True)
    if wrong:
        raise SystemExit(f"LOOK FOR A MISTAKE IN THE PROGRAMS FIRST: {'; '.join(wrong)}")
    print("TRIAL DONE", flush=True)


COMMANDS = {"orders": (orders_first, 3, 3), "train": (train, 5, 7), "ask": (ask, 6, 10), "again": (again, 3, 3), "trial": (trial, 4, 4)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
