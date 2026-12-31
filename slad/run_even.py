"""E50 on the reference machine: trains fixed-even-one and fixed-even in Qwen2.5-3B and asks them and the untrained model (Apple silicon, MLX). It never shows an answer or a share.

    python slad/run_even.py trial MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR -- PYTHON -u slad/polite.py TRIES                    before the registration: line 101
    python slad/run_even.py run CARD.json MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR LINES -- PYTHON -u slad/polite.py TRIES      LINES for example 1-12
    python slad/run_even.py ask CARD.json MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR WAY LINE LIST                                one list, called by the two above; "trial" in the place of the card

Both trainings of a line follow one another, then their lists, then the next line. Each piece runs in a process of its own, so that a shared machine is free in between. What is finished and whole is skipped,
so the same command goes on after an interruption. A list with a record is never asked again: if it is not as registered, the run stops. "slad.even trial" says what the trial shows.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import analyse, even as study, kinds, natural, other_orders as e41, shared, variety as e42, world  # noqa: E402
from slad.judge import words  # noqa: E402

CACHE, TRIAL_LINE, LIBRARY, FEWEST = "0", "line-101", 20, 18          # GB that MLX may keep for later use, see less_memory.py; so many answers of the trial are held against the library, and so many of them must agree
SCRIPT, DATA_STEPS = "run_even.py", ("build", "build_cure", "build_guard", "build_prompts", "build_even")
TRAINING = ("lr", "rank", "scale", "warmup", "steps", "batch", "tests", "dtype")


def trial_facts(folder):
    """The facts of C under the four prompts in the other test question, which the run does not ask."""
    np = {f["slot"]: f["np"] for f in shared.read(folder / "facts.jsonl")}
    return e42.under([{**t, "question": world.ask(world.TEST_QUESTIONS["q2"], np[t["slot"]])} for t in e41.facts(folder, study.STORED)], study.PROMPTS)


def asked_of(card, folder, which, way):
    return study.questions(folder, which, way) if card else trial_facts(folder)


def there(runs, out, card, way, name, which, folder):
    """The record is written last. Where it stands the answers are whole, and if they are not as registered the program stops instead of asking again."""
    if not (study.folder_of(out, way, name) / f"about-{which}.json").exists():
        return False
    kinds.stop(study.flaws(runs, out, card, way, name, which, [t["id"] for t in asked_of(card, folder, which, way)]))
    return True


def ask(path, model, work, runs, out, way, name, which):
    sys.path.insert(0, str(ROOT / "slad"))
    import engine_mlx
    import mlx.core as mx
    card, folder, target = None if path == "trial" else study.the_card(path=path), work / name, study.folder_of(out, way, name)
    if card is None and (name, which) != (TRIAL_LINE, "facts"):
        raise SystemExit(f"the trial is for {TRIAL_LINE}")
    if there(runs, out, card, way, name, which, folder):
        return print(f"{way} {name} {which}: asked already", flush=True)          # polite.py starts a program again that ended badly, perhaps after its last file
    s = card["settings"] if card else study.settings()
    engine_mlx.shared.MAX_NEW = study.LONGEST          # the engine reads the limit from its own copy of shared.py, which is not slad.shared
    engine, sha = engine_mlx.Engine(str(model), s["rank"], s["scale"]), study.adapter_of(runs, way, name)
    if sha:
        adapter = runs / study.ARM[way] / name / f"adapter-{study.STEP}.safetensors"
        kinds.stop([f"{way} {name}: not the adapter of its record"] * (shared.fingerprint(adapter) != sha))
        engine.load_adapter(adapter)
    about = study.made(card, way, name, which, sha)
    here = {**engine_mlx.identity(str(model)), "system": engine.chat.system, "stop_tokens": sorted(engine.stops)}
    kinds.stop([f"not as registered: {k}" for k, v in here.items() if k != "code" and about[k] != v])
    tests, start, plan = asked_of(card, folder, which, way), time.perf_counter(), study.plan_name(way, which)
    if card and (e42.list_id(tests), e42.list_id(tests, engine.chat.ids)) != (card["asked"][name][plan], card["tokens"][name][plan]):
        raise SystemExit(f"{name}, {which}: not the registered questions")
    ids = [engine.chat.ids(t["messages"]) for t in tests]
    mx.reset_peak_memory()
    texts, counts, _ = engine.answer(ids, batch=s["batch"])
    more = {"seconds": round(time.perf_counter() - start, 1), "peak_gb": round(mx.get_peak_memory() / 1e9, 2)}
    if card is None:
        some, judge = [(2 * i + 1) * len(tests) // (2 * LIBRARY) for i in range(LIBRARY)], natural.judge_of(work, name)
        theirs, agree = [engine.library_answer(ids[k]) for k in some], lambda a, b: judge.names(a) == judge.names(b) and words(a)[:3] == words(b)[:3]
        more["library"], more["library, one at a time"] = sum(agree(a, texts[k]) for k, a in zip(some, theirs)), None
        if more["library"] < FEWEST:                # neighbours in a batch decide near ties. Asked one at a time there are none
            more["library, one at a time"] = sum(agree(a, engine.answer([ids[k]], batch=1)[0][0]) for k, a in zip(some, theirs))
    target.mkdir(parents=True, exist_ok=True)
    shared.write_rows(target / f"{which}.jsonl", [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
    shared.write(target / f"about-{which}.json", json.dumps({**about, **more, "sha256": shared.fingerprint(target / f"{which}.jsonl")}) + "\n")
    print(f"ANSWERED {way} {name} {which}: {len(tests)} answers with {sum(counts)} tokens in {more['seconds']} s, peak {more['peak_gb']} GB", flush=True)


def trained(run, card, folder, arm):
    """Is the training there and whole? Without a card, in the trial, only the settings and the files are looked at."""
    from slad.run_lines import done
    if card:
        return done(run, card, folder, arm)
    if not (run / "stat.json").exists():
        return False
    stat, wanted = json.loads((run / "stat.json").read_text(encoding="utf-8")), study.settings()
    theirs = analyse.settings_of(stat)
    kinds.stop([f"{arm}: another {k} than planned" for k, v in wanted.items() if theirs.get(k) != v] + [f"{arm}: other data"] * (stat["data"] != shared.checksums(folder)) + [f"{arm}: {f} was changed" for f, x in stat["files"].items() if not (run / f).exists() or shared.fingerprint(run / f) != x])
    return True


def lines_of_run(path, model, work, runs, out, some, prefix):
    from slad.analyse import parse_lines
    from slad.e00b import ENGINE, Driver
    from slad.polite import end_on_signals, locked
    end_on_signals()
    card, todo = None if path == "trial" else study.the_card(path=path), parse_lines(some)
    s = card["settings"] if card else study.settings()
    if ENGINE.stem != "engine_mlx" or s["model"] != shared.model_id(model) or card and set(todo) - set(kinds.names(card)):
        raise SystemExit("not the reference machine, or not the registered model or lines")
    arms = study.ARM if card else {w: study.ARM[w] for w in study.TRIAL}
    driver, memory = Driver(model, work, prefix), (ROOT / "slad" / "less_memory.py", CACHE)
    for folder in (work, runs, out):
        folder.mkdir(parents=True, exist_ok=True)
    with locked(work, runs) as driver.lock:
        for step in DATA_STEPS:
            driver.build(step, todo)
        if card:
            kinds.stop([f"{n} is not the registered line" for n in todo if shared.checksums(work / n) != card["data"][n]])

        def lists(way, n):
            for which in study.LISTS if card else ("facts",):
                if (card is None or n in study.lines_of(way, which)) and not there(runs, out, card, way, n, which, work / n):
                    driver.run(*memory, ROOT / "slad" / SCRIPT, "ask", path, model, work, runs, out, way, n, which)
                    there(runs, out, card, way, n, which, work / n) or kinds.stop([f"{way} {n} {which}: left no answers"])

        for n in todo:
            for way, arm in arms.items():
                if not trained(runs / arm / n, card, work / n, arm):
                    driver.run(*memory, ROOT / "slad" / study.STARTER, "--model", model, "--data", work, "--out", runs / arm, "--lines", n[-3:], "--arm", arm, *(x for k in TRAINING for x in (f"--{k}", s[k])), "--checkpoints", study.STEP, "--keep", "")
                    trained(runs / arm / n, card, work / n, arm) or kinds.stop([f"{arm} {n} left no training"])
                print(f"TRAINED {arm} {n} {time.strftime('%H:%M:%S')}", flush=True)
            for way in study.WAYS if card else arms:
                lists(way, n)
            print(f"DONE {n} {time.strftime('%H:%M:%S')}", flush=True)
    print("ALL DONE", flush=True)


def main():
    own, prefix = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
    what, *rest = own or [""]
    full = lambda some: [pathlib.Path(x).resolve() for x in some]
    card = lambda x: x if x == "trial" else str(pathlib.Path(x).resolve())
    if what == "ask" and len(rest) == 8:
        ask(card(rest[0]), *full(rest[1:5]), *rest[5:])
    elif what == "trial" and len(rest) == 4:
        lines_of_run("trial", *full(rest), TRIAL_LINE[-3:], prefix)
    elif what == "run" and len(rest) == 6 and rest[0] != "trial":
        lines_of_run(card(rest[0]), *full(rest[1:5]), rest[5], prefix)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
