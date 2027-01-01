"""E56: trains three readers for every line on the reference machine and asks them (Apple silicon, MLX).

    python slad/run_free.py run CARD.json MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR LINES -- PYTHON -u slad/polite.py TRIES
    python slad/run_free.py trial MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR -- PYTHON -u slad/polite.py TRIES           the technical trial: line 101, read-astra, no news about a stored fact
    python slad/run_free.py ask CARD.json MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR ARM LINE                            one reader, called by the two above; "trial" in the place of the card

LINES is for example 1-12. Every line is finished before the next one begins, each training and each round of questions in a process of its own, started through the command after "--", which waits until nobody else needs the machine. What is
finished is checked and skipped, so the program can be started again at any time, and it stops where something finished is not as registered. It compares checksums and records, and never shows an answer or a share.
"""
import json
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import broad_read, free as study, kinds, run_others, shared  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402
from slad.judge import Line  # noqa: E402

CACHE = "0"                              # GB that MLX may keep for later use, see less_memory.py
STEPS_OF_DATA = ("build", "build_cure", "build_guard", "build_written", "build_free")
TRAINING = ("lr", "rank", "scale", "warmup", "steps", "batch", "tests", "dtype")


def with_card(path):
    return None if path == "trial" else json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def ask(path, model, work, runs, out, arm, name):
    sys.path.insert(0, str(ROOT / "slad"))
    import engine_mlx
    import mlx.core as mx
    card, folder, target, s = with_card(path), work / name, out / arm / name, study.settings()
    if card is None and (arm, name) != (study.TRIAL_ARM, study.TRIAL_LINE):
        raise SystemExit(f"the trial is for {study.TRIAL_LINE} and {study.TRIAL_ARM}")
    if card and not study.unasked(target, card, runs, arm, name, folder):
        return print(f"{arm} {name}: asked already", flush=True)          # polite.py starts a program again that ended badly, perhaps after its last file
    engine_mlx.shared.MAX_NEW = study.LONGEST          # the engine reads the limit from its own copy of shared.py, which is not slad.shared
    engine = engine_mlx.Engine(str(model), s["rank"], s["scale"])
    about = {**{k: v for k, v in engine_mlx.identity(str(model)).items() if k != "code"}, "system": engine.chat.system, "stop_tokens": sorted(engine.stops), "rank": s["rank"], "scale": s["scale"], "batch": s["batch"],
             "longest": study.LONGEST, "code": shared.code_id("mlx", *study.PROGRAMS)}
    kinds.stop([f"not as registered: {k}" for k, v in about.items() if k not in ("code", "longest") and v != s[k]] + ["other programs than registered"] * (card is not None and about["code"] != card["code"]))
    adapter = runs / arm / name / f"adapter-{study.STEPS}.safetensors"
    used = shared.fingerprint(adapter)
    kinds.stop([f"{arm}, {name}: not the adapter of the training"] * (used != study.adapter_sum(runs, arm, name)))
    engine.load_adapter(adapter)
    asked, sums, library = study.questions(folder) if card else study.for_trial(folder), {}, {}
    plan = {k: study.plan_of(tests, folder) for k, tests in asked.items()}
    if card and (plan, {k: study.plan_of(tests, folder, engine.chat.ids) for k, tests in asked.items()}) != (card["plan"][name], card["tokens"][name]):
        raise SystemExit(f"{arm}, {name}: not the registered questions")
    target.mkdir(parents=True, exist_ok=True)
    mx.reset_peak_memory()
    for part, tests in asked.items():
        ids, start = [engine.chat.ids(c) for c in broad_read.with_list(tests, folder)], time.perf_counter()
        if len(os.path.commonprefix(ids)) < 200:
            raise SystemExit(f"{name}, {part}: the list would not be read once")
        texts, counts, _ = engine.answer(ids, batch=s["batch"])
        shared.write_rows(target / f"{part}.jsonl", [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
        sums[part] = shared.fingerprint(target / f"{part}.jsonl")
        print(f"ANSWERED {arm} {name} {part}: {len(tests)} answers in {time.perf_counter() - start:.0f} s, peak {mx.get_peak_memory() / 1e9:.2f} GB", flush=True)
        if card is None:
            library[part] = run_others.held_against_library(engine, ids, texts, Line(folder), s["batch"])
    shared.write(target / "about.json", json.dumps({"card": study.STAGES[card is not None], "way": arm, "line": name, "plan": plan, "adapter": used, **about, **({"library": library} if card is None else {}), "answers": sums}) + "\n")


def run(path, model, work, runs, out, some, prefix):
    from slad.e00b import ENGINE, Driver
    from slad.polite import end_on_signals, locked
    end_on_signals()
    card, lines, s = with_card(path), parse_lines(some), study.settings()
    if ENGINE.stem != "engine_mlx" or s["model"] != shared.model_id(model):
        raise SystemExit("not the reference machine, or not the registered model")
    if card:
        study.as_designed(card)
        kinds.stop([f"{n} is no line of the study" for n in lines if n not in kinds.names(card)])
    driver, memory = Driver(model, work, prefix), (ROOT / "slad" / "less_memory.py", CACHE)
    for folder in (work, runs, out):
        folder.mkdir(parents=True, exist_ok=True)
    with locked(work, runs) as driver.lock:
        for step in STEPS_OF_DATA:
            driver.build(step, lines)
        if card:
            kinds.stop([f"{n} is not the registered line" for n in lines if shared.checksums(work / n) != card["data"][n]])
        for n in lines:
            for arm in study.ARMS if card else (study.TRIAL_ARM,):
                done = lambda: (out / arm / n / "about.json").exists()
                trained = lambda weights=False: not broad_read.untrained_yet(runs / arm / n, card, work / n, arm, weights=weights) if card else (runs / arm / n / "stat.json").exists()
                if not trained(weights=not done()):
                    driver.run(*memory, ROOT / "slad" / "free_arms.py", "--model", model, "--data", work, "--out", runs / arm, "--lines", n[-3:], "--arm", arm, *(x for k in TRAINING for x in (f"--{k}", s[k])), "--checkpoints", s["steps"], "--keep", "")
                    if not trained():
                        raise SystemExit(f"{arm}, {n} left no training")
                if not done() or card and study.unasked(out / arm / n, card, runs, arm, n, work / n):
                    driver.run(*memory, ROOT / "slad" / "run_free.py", "ask", path, model, work, runs, out, arm, n)
                    if card:
                        kinds.stop(study.flaws(out / arm / n, card, runs, arm, n, study.questions(work / n)))
            print(f"DONE {n} {time.strftime('%H:%M:%S')}", flush=True)
    print("ALL DONE", flush=True)


def main():
    own, prefix = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
    what, *rest = own or [""]
    full = lambda some: [pathlib.Path(x).resolve() for x in some]
    first = lambda x: x if x == "trial" else str(pathlib.Path(x).resolve())
    if what == "ask" and len(rest) == 7:
        ask(first(rest[0]), *full(rest[1:5]), *rest[5:])
    elif what == "trial" and len(rest) == 4:
        run("trial", *full(rest), study.TRIAL_LINE[-3:], prefix)
    elif what == "run" and len(rest) == 6 and rest[0] != "trial":
        run(first(rest[0]), *full(rest[1:5]), rest[5], prefix)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
