"""E43 on a rented card: trains fixed-many in Qwen2.5-7B and asks it. NVIDIA, PyTorch, Linux. It never prints an answer, and no share but the one of the trial that the card names.

    python slad/run_own_prompts.py trial trial.json MODEL_DIR WORK TRIAL_OUT               before the registration. trial.json: python -m slad.own_prompts register DATA E40 TOKENIZER_DIR lines=101 (or 102, if too few facts were stored)
    python slad/run_own_prompts.py train cards/E43.json MODEL_DIR WORK OUT LINES           LINES for example 1-12
    python slad/run_own_prompts.py ask cards/E43.json MODEL_DIR WORK OUT LINES LIST ...    LIST is E12, controls (lines 1, 5 and 9 only) or new

What is finished and whole is skipped, so the same command goes on after an interruption. A list with a record is never asked again: if it is not as registered, the run stops.
Results: OUT/runs/fixed-many/line-001 and OUT/answers/line-001.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import other_models as e40, own_prompts as study, shared  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.judge import Line  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_gaps import alone, holding, lines_of, ready, there  # noqa: E402
from slad.run_lines import done  # noqa: E402
from slad.run_other_models import answers  # noqa: E402
from slad.run_prompts import BUILT, as_registered, engine_run, load  # noqa: E402

ARM, ADAPTER, USUAL = study.NEWARM, f"adapter-{study.STEP}.safetensors", f"answers-{study.STEP}.jsonl"
FEWEST, STORED = 18, 46          # so many of 20 answers must be those of the library, and so many of 48 plain questions about C must be answered with the stored name
now = lambda: time.strftime("%H:%M:%S")


def built(driver, wanted, lines):
    """The lines as registered. What is not there yet is built, by one process at a time. wanted: line -> its files, or nothing."""
    fine = lambda n: there(driver.work / n, wanted[n]) if n in wanted else (driver.work / n / f"train-{ARM}.jsonl").exists()
    with alone(driver.work):
        if left := [n for n in lines if not fine(n)]:
            for step in BUILT:
                driver.build(step, left)
        if odd := [n for n in lines if not fine(n)]:
            raise SystemExit(f"not the registered lines: {', '.join(odd)}")


def trainings(d, card, out, lines):
    """The first training is compared with the registration before the next ones begin, the others when their process has ended."""
    (starter,), finished = card["starter"], lambda n: done(out / "runs" / ARM / n, card, d.work / n, ARM)
    for part in (lines[:1], lines[1:]):
        if left := [n for n in part if not finished(n)]:
            engine_run(d, starter, card["settings"], ARM, out / "runs" / ARM, left)
        if missing := [n for n in left if not finished(n)]:
            raise SystemExit(f"{ARM}: {', '.join(missing)} left no result")
        if part:
            print("TRAINED", ARM, ", ".join(part), now(), flush=True)


def an_engine(model, s):
    from engine_torch import Engine
    from slad import run_kinds
    engine = Engine(model, s["rank"], s["scale"])
    here = run_kinds.who(engine, model, s["rank"], s["scale"], s["batch"])
    if odd := [k for k in e40.ASKING if here[k] != s[k]]:
        raise SystemExit(f"not as registered: {', '.join(odd)}")
    return engine


def train(card, model, work, out, some):
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    as_registered(card, model)
    lines, d = lines_of(card, some), Driver(model, work / study.SIZE, [])
    with holding(out, study.SIZE, ["trainings"], lines) as d.lock:
        built(d, card["data"], lines)
        trainings(d, card, out, lines)
    print("ALL TRAINED", ARM, *lines, flush=True)


def ask(card, model, work, out, some, *lists):
    model, work, out = (pathlib.Path(x).resolve() for x in (model, work, out))
    card = study.the_card(path=card)
    if not lists or set(lists) - set(study.LISTS):
        raise SystemExit(__doc__)
    if shared.model_id(model) != card["asking"]["model"]:
        raise SystemExit("not as registered: the model")
    lines, d = lines_of(card, some), Driver(model, work / study.SIZE, [])
    with holding(out, study.SIZE, lists, lines) as d.lock:
        built(d, card["data"], lines)
        if missing := [n for n in lines if not done(out / "runs" / ARM / n, card, d.work / n, ARM)]:
            raise SystemExit(f"not trained yet: {', '.join(missing)}")
        engine = an_engine(model, card["asking"])
        for which in lists:
            for n in (n for n in lines if n in study.lines_of(which)):
                tests, start, target = study.questions(d.work / n, which), time.perf_counter(), study.folder_of(out, n)
                ids = [t["id"] for t in tests]
                if (study.plan_id([[t["id"], t["messages"]] for t in tests]), study.plan_id([[t["id"], engine.chat.ids(t["messages"])] for t in tests])) != (card["asked"][n][which], card["tokens"][n][which]):
                    raise SystemExit(f"{n}: not the registered questions")
                if (target / f"about-{which}.json").exists():
                    if wrong := study.flaws(out, card, n, which, ids):
                        raise SystemExit("not as registered: " + "; ".join(wrong))
                    print("finished before", n, which, flush=True)
                    continue
                sha = study.adapter_of(out, n)
                ready(engine, out / "runs" / ARM / n / ADAPTER, sha, card["asking"]["scale"])
                _, _, rows = answers(engine, tests, card["asking"]["batch"])
                target.mkdir(parents=True, exist_ok=True)
                shared.write_rows(target / f"{which}.jsonl", rows)
                shared.write(target / f"about-{which}.json", json.dumps({**study.made(card, n, which, sha), "sha256": shared.fingerprint(target / f"{which}.jsonl")}) + "\n")
                if wrong := study.flaws(out, card, n, which, ids):
                    raise SystemExit("not as registered: " + "; ".join(wrong))
                print("ANSWERED", n, which, f"{len(rows)} answers in {time.perf_counter() - start:.0f} s", now(), flush=True)
    print("ALL ANSWERED", *lists, *lines, flush=True)


def trial(card, model, work, out):
    """The calibration line 101 is trained. Does it store its facts? Then its adapter answers the questions of line 102, whose facts it has never seen."""
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    if min(card["lines"]) <= 100:
        raise SystemExit("the trial is for calibration lines")
    as_registered(card, model)
    (n,), d = study.names(card), Driver(model, work / study.SIZE, [])
    other = "line-102" if n == "line-101" else "line-101"
    with holding(out, study.SIZE, ["trial"], [n]) as d.lock:
        built(d, card["data"], [n, other])
        start = time.perf_counter()
        trainings(d, card, out, [n])
        print(f"trial: one training in {time.perf_counter() - start:.0f} s", flush=True)
        run, line, facts = out / "runs" / ARM / n, Line(d.work / n), {f["slot"]: f for f in shared.read(d.work / n / "facts.jsonl") if f["group"] == "C"}
        plain = [r for r in shared.read(run / USUAL) if r["id"].split("/")[0] == "closed" and r["id"].split("/")[1] in facts and r["id"].split("/")[2:4] == ["none", "none"]]
        old = sum(line.judge({"test": "closed", **facts[r["id"].split("/")[1]]}, r["text"]) == "old" for r in plain)
        print(f"trial: {old} of {len(plain)} plain questions about C are answered with the stored name", flush=True)
        if len(plain) != 48 or old < STORED:
            raise SystemExit("STOP: too few facts are stored. The card says what comes now")
        s = {**{k: card["settings"][k] for k in e40.ASKING}, "batch": load(study.CARDS / "E40-7B.json")["settings"]["batch"]}
        engine = an_engine(model, s)
        ready(engine, run / ADAPTER, shared.fingerprint(run / ADAPTER), s["scale"])
        tests, start = study.questions(d.work / other, "E12"), time.perf_counter()
        ids, texts, _ = answers(engine, tests, s["batch"])
        seconds, some = time.perf_counter() - start, [(2 * k + 1) * len(tests) // 40 for k in range(20)]
        same = sum(engine.library_answer(ids[k]) == texts[k] for k in some)
        print(f"trial E12: {len(tests)} answers in {seconds:.0f} s, longest prompt {max(map(len, ids))} tokens, {same} of 20 are those of the library", flush=True)
        if same < FEWEST:
            raise SystemExit("too few answers are those of the library. Look for the reason before the registration")
    print("TRIAL DONE", flush=True)


COMMANDS = {"trial": (trial, 4, 4), "train": (train, 5, 5), "ask": (ask, 6, 8)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
