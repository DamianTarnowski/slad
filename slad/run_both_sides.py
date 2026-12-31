"""E44 on a rented card: trains fixed-many in OLMo 2 1B and asks both models. NVIDIA, PyTorch, Linux. It prints no answer, and no share but the one of the trial that the card names.

THE TRIAL, before the registration:

    python slad/run_both_sides.py orders MODEL MODEL_DIR WORK TRIAL_OUT                            first of all: which orders does the untrained model follow? MODEL is olmo or 7B. Shows and keeps yes or no only. Code 1 if fewer than two count under the unseen prompts
    python slad/run_both_sides.py train trial.json MODEL_DIR WORK TRIAL_OUT 101                    trial.json: python -m slad.both_sides register olmo DATA OLDER TOKENIZER_DIR lines=101
    python slad/run_both_sides.py trial MODEL MODEL_DIR WORK TRIAL_OUT RUN                         RUN is the folder of the training of line 101 with eight prompts. Are the facts stored, and does the asking agree with the library?

THE RUN, after the registration:

    python slad/run_both_sides.py train cards/E44-olmo.json MODEL_DIR WORK OUT LINES
    python slad/run_both_sides.py ask cards/E44-MODEL.json MODEL_DIR WORK OUT LINES WAY=DIR ...    DIR/line-001/adapter-648.safetensors are the older adapters. untrained, and eight of OLMo, are named without =DIR

What is finished and whole is skipped, so the same command goes on after an interruption. A list with a record is never asked again: if it is not as registered, the run stops.
Results: OUT/runs/olmo/fixed-many/line-001 and OUT/answers/MODEL/WAY/line-001.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import both_sides as study, natural, shared  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.judge import words  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_gaps import holding, lines_of, ready  # noqa: E402
from slad.run_lines import done  # noqa: E402
from slad.run_orders import an_engine  # noqa: E402
from slad.run_other_orders import answers  # noqa: E402
from slad.run_own_prompts import built  # noqa: E402
from slad.run_prompts import as_registered, engine_run, load  # noqa: E402

ADAPTER, USUAL = f"adapter-{study.STEP}.safetensors", f"answers-{study.STEP}.jsonl"
FEWEST, STORED = 18, 44          # so many of 20 answers must agree with the library, and so many of 48 plain questions about C must be answered with the stored name
now = lambda: time.strftime("%H:%M:%S")
paths = lambda *xs: (pathlib.Path(x).resolve() for x in xs)


def asking(model):
    """The settings of the asking before there is a registration, as the registration makes them."""
    s = study.of_card(f"E40-{model}")["settings"]
    return {k: s[k] for k in study.e40.ASKING if k != "batch"} | {"batch": study.orders.BATCH, "longest": study.LONGEST}


def train(card, model, work, out, some):
    card, model, work, out = load(card), *paths(model, work, out)
    as_registered(card, model)
    lines, d, (starter,) = lines_of(card, some), Driver(model, work, []), card["starter"]
    finished = lambda n: done(study.run_of(out, n), card, d.work / n, study.ARM)
    with holding(out, "olmo", ["trainings"], lines) as d.lock:
        built(d, card["data"], lines)
        for part in (lines[:1], lines[1:]):                    # the first training is compared with the registration before the next ones begin
            if left := [n for n in part if not finished(n)]:
                engine_run(d, starter, card["settings"], study.ARM, study.run_of(out, "x").parent, left)
            if missing := [n for n in left if not finished(n)]:
                raise SystemExit(f"{', '.join(missing)} left no result")
            if part:
                print("TRAINED", ", ".join(part), now(), flush=True)
    print("ALL TRAINED", *lines, flush=True)


def ask(card, model, work, out, some, *given):
    size, model, work, out = load(card)["size"], *paths(model, work, out)
    card, where = study.the_card(size, path=card), dict(x.partition("=")[::2] for x in given)
    if set(where) - set(study.WAYS) or any(bool(x) != (way in card["adapters"]) for way, x in where.items()):
        raise SystemExit(__doc__)
    if shared.model_id(model) != card["asking"]["model"]:
        raise SystemExit("not as registered: the model")
    todo = [(n, way, which) for n in lines_of(card, some) for way in where for which in study.lists_of(way) if n in study.lines_of(way, which)]
    lines, d = list(dict.fromkeys(n for n, _, _ in todo)), Driver(model, work, [])
    if not todo:
        return print("none of these lines is asked", *where)
    with holding(out, size, list(where), lines) as d.lock:
        built(d, card["data"], lines)
        if size == "olmo" and study.EIGHT in where and (missing := [n for n in lines if not done(study.run_of(out, n), card, d.work / n, study.ARM)]):
            raise SystemExit(f"not trained yet: {', '.join(missing)}")
        engine = an_engine(model, card["asking"])
        for n, way, which in todo:
            tests, plan, target, start = study.questions(size, d.work / n, which, way), study.plan_name(way, which), study.folder_of(out, size, way, n), time.perf_counter()
            ids, about = [t["id"] for t in tests], target / f"about-{which}.json"
            if (study.list_id(tests), study.list_id(tests, engine.chat.ids)) != (card["asked"][n][plan], card["tokens"][n][plan]):
                raise SystemExit(f"{n}: not the registered questions")
            if about.exists():
                if wrong := study.flaws(out, card, way, n, which, ids):
                    raise SystemExit("not as registered: " + "; ".join(wrong))
                print("finished before", way, n, which, flush=True)
                continue
            sha = study.adapter_of(out, card, way, n)
            if way == study.UNTRAINED:
                engine.set_scale(0.0)
            else:
                ready(engine, (pathlib.Path(where[way]).resolve() / n if where[way] else study.run_of(out, n)) / ADAPTER, sha, card["asking"]["scale"])
            _, _, rows = answers(engine, tests, card["asking"]["batch"])
            target.mkdir(parents=True, exist_ok=True)
            shared.write_rows(target / f"{which}.jsonl", rows)
            shared.write(about, json.dumps({**study.made(card, way, n, which, sha), "sha256": shared.fingerprint(target / f"{which}.jsonl")}) + "\n")
            if wrong := study.flaws(out, card, way, n, which, ids):
                raise SystemExit("not as registered: " + "; ".join(wrong))
            print("ANSWERED", way, n, which, f"{len(rows)} answers with {sum(r['tokens'] for r in rows)} tokens in {time.perf_counter() - start:.0f} s", now(), flush=True)
    print("ALL ANSWERED", size, *where, *lines, flush=True)


# ---------------- the trial

def orders_first(size, model, work, out):
    """The untrained model gets the general list of the run once. Kept is only which orders count, no answer and no share. The run asks the list again."""
    model, work, out = paths(model, work, out)
    d, n, s = Driver(model, work, []), "line-101", asking(size)
    if shared.model_id(model) != s["model"]:
        raise SystemExit("not as registered: the model")
    out.mkdir(parents=True, exist_ok=True)
    with holding(out, size, ["orders"], ["first"]) as d.lock:
        built(d, {}, [n])
        engine, tests = an_engine(model, s), study.questions(size, d.work / n, "general")
        engine.set_scale(0.0)
        table = {study.UNTRAINED: {n: {"F": study.followed(tests, natural.judge_of(d.work, n), {r["id"]: r for r in answers(engine, tests, s["batch"])[2]})}}}
        found = {p: study.good_orders(table, (p,)) for p in study.PROMPTS} | {study.THREE: study.good_orders(table, study.UNSEEN)}
        shared.write(out / f"orders-{size}.json", json.dumps({"card": "E44", "size": size, "list": study.list_id(tests), **s, "code": shared.code_id("torch", *study.PROGRAMS), "orders that count": found}, indent=1) + "\n")
    for p, some in found.items():
        print(f"orders {size}, {p}: {', '.join(some) or 'none'}", flush=True)
    if len(found[study.THREE]) < study.FEWEST:
        raise SystemExit(f"STOP: fewer than two orders count under the unseen prompts. {size} is given up")
    print("GO ON", size, flush=True)


def trial(size, model, work, out, run):
    """Line 101 has learnt its facts with eight prompts. Then its adapter answers the lists of line 102, whose facts it has never seen."""
    model, work, out, run = paths(model, work, out, run)
    d, n, other, s = Driver(model, work, []), "line-101", "line-102", asking(size)
    if shared.model_id(model) != s["model"]:
        raise SystemExit("not as registered: the model")
    with holding(out, size, ["trial"], [n]) as d.lock:
        built(d, {}, [n, other])
        facts, judge, wrong = {f["slot"]: f for f in shared.read(d.work / n / "facts.jsonl") if f["group"] == study.STORED}, natural.judge_of(d.work, n), []
        plain = [r for r in shared.read(run / USUAL) if r["id"].split("/")[0] == "closed" and r["id"].split("/")[1] in facts and r["id"].split("/")[2:4] == ["none", "none"]]
        old = sum(judge.judge({"test": "closed", **facts[r["id"].split("/")[1]]}, r["text"]) == "old" for r in plain)
        print(f"trial {size}: {old} of {len(plain)} plain questions about C are answered with the stored name", flush=True)
        if len(plain) != 48 or old < STORED:
            raise SystemExit("STOP: the facts are not stored")
        engine, judge = an_engine(model, s), natural.judge_of(d.work, other)
        ready(engine, run / ADAPTER, shared.fingerprint(run / ADAPTER), s["scale"])
        for which in ("general", "facts"):
            tests, start = study.questions(size, d.work / other, which), time.perf_counter()
            ids, texts, rows = answers(engine, tests, s["batch"])
            seconds, some = time.perf_counter() - start, [(2 * k + 1) * len(tests) // 40 for k in range(20)]
            theirs, alike = [engine.library_answer(ids[k]) for k in some], lambda a, b: judge.names(a) == judge.names(b) and words(a)[:3] == words(b)[:3]
            same = sum(alike(a, texts[k]) for a, k in zip(theirs, some, strict=True))
            print(f"trial {size} {which}: {len(tests)} answers with {sum(r['tokens'] for r in rows)} tokens in {seconds:.0f} s, longest prompt {max(map(len, ids))} tokens, {same} of 20 begin like those of the library and hold the same names", flush=True)
            if same < FEWEST:                # in E41 the neighbours in a batch were the reason. Asked one at a time there are none
                single = sum(alike(a, engine.answer([ids[k]], batch=1)[0][0]) for a, k in zip(theirs, some, strict=True))
                wrong += [which] * (single < FEWEST)
                print(f"trial {size} {which}: MISSED THE LIMIT of {FEWEST}. Asked one at a time, {single} of 20 agree. The number goes into the journal and on the page", flush=True)
        if wrong:
            raise SystemExit(f"too few answers are those of the library, also one at a time: {', '.join(wrong)}. Look for the reason before the registration")
    print("TRIAL DONE", size, flush=True)


COMMANDS = {"orders": (orders_first, 4, 4), "train": (train, 5, 5), "trial": (trial, 5, 5), "ask": (ask, 6, 9)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
