"""E45: trains the reader of E38 in Qwen2.5-3B on the reference machine and asks it and the untrained model, both with the facts in the prompt (Apple silicon, MLX).

    python slad/run_reader_3b.py run CARD.json MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR LINES -- PYTHON -u slad/polite.py TRIES
    python slad/run_reader_3b.py trial STARTER MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR -- PYTHON -u slad/polite.py TRIES          the technical trial: line 101
    python slad/run_reader_3b.py ask CARD.json MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR WAY LINE LIST                              one list, called by the two above; "trial" in the place of the card

First come training and list "main" of line after line, then "new" for all lines, then "prompts". The later lists wait until all registered lines have the first one. Each piece runs in a process of its own, so that a shared machine is free in between. What is finished is checked and skipped, so the program can be started again at any time.
It compares checksums and records, and never shows an answer or a share. In the trial no news about a stored fact is asked, because the study is decided on it. "slad.reader_3b trial" then says what it shows.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import kinds, reader_3b as study, shared, written  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402

CACHE, FEWEST, TRIAL_LINE = "0", 18, "line-101"          # GB that MLX may keep for later use, see less_memory.py; so many of 20 answers of the trial must be those of the library
DATA_STEPS = ("build", "build_cure", "build_guard", "build_written")
TRAINING = ("lr", "rank", "scale", "warmup", "steps", "batch", "tests", "dtype")


def ask(path, model, work, runs, out, way, name, which):
    import os
    sys.path.insert(0, str(ROOT / "slad"))
    import engine_mlx
    import mlx.core as mx
    from engine_mlx import Engine, identity
    card, folder, target = None if path == "trial" else study.the_card(), work / name, out / way / name
    if card is None and (name, which) != (TRIAL_LINE, "main"):
        raise SystemExit(f"the trial is for {TRIAL_LINE}")
    if card and not study.unasked(out, card, runs, way, name, which, work):
        return print(f"{way} {name} {which}: asked already", flush=True)          # polite.py starts a program again that ended badly, perhaps after its last file
    s = study.settings()
    engine, adapter, used = Engine(str(model), s["rank"], s["scale"]), runs / name / f"adapter-{study.STEPS}.safetensors", None
    if way == study.READER:
        used = shared.fingerprint(adapter)
        if used != study.adapter_of(runs, way, name):
            raise SystemExit(f"{name}: not the adapter of its record")
        engine.load_adapter(adapter)
    about = study.made(card, way, name, which, used)
    here = {**identity(str(model)), "system": engine.chat.system, "stop_tokens": sorted(engine.stops), "code": shared.code_id("mlx", *study.PROGRAMS)}
    kinds.stop([f"not as registered: {k}" for k, v in here.items() if about[k] != v])
    asked = {p: study.questions(folder)[p] for p in study.LISTS[which]}
    if card is None:
        asked = {"usual": [t for t in asked["usual"] if t["test"] in ("closed", *written.ALONE)]}
    target.mkdir(parents=True, exist_ok=True)
    sums, more, start = {}, {}, time.perf_counter()
    mx.reset_peak_memory()
    for part, tests in asked.items():
        ids = [engine.chat.ids(m) for m in study.with_list(tests, folder)]
        if card and kinds.plan_id([[t["id"], x] for t, x in zip(tests, ids, strict=True)]) != card["tokens"][name][part]:
            raise SystemExit(f"{name}, {part}: other tokens than registered")
        texts, counts = [None] * len(tests), [None] * len(tests)
        engine_mlx.shared.MAX_NEW = study.LONGEST[part]          # the engine reads the limit from its own copy of shared.py, which is not slad.shared
        for system in dict.fromkeys(map(written.system_of, tests)):
            mine = [i for i, t in enumerate(tests) if written.system_of(t) == system]
            if len(os.path.commonprefix([ids[i] for i in mine])) < 200:
                raise SystemExit(f"{name}, {part}: the list would not be read once")
            some, lengths, _ = engine.answer([ids[i] for i in mine], batch=s["batch"])
            for i, text, n in zip(mine, some, lengths, strict=True):
                texts[i], counts[i] = text, n
        shared.write_rows(target / f"{part}.jsonl", [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
        sums[part] = shared.fingerprint(target / f"{part}.jsonl")
        more = {"seconds": round(time.perf_counter() - start, 1), "peak_gb": round(mx.get_peak_memory() / 1e9, 2)}
        print(f"{way} {name} {part}: {len(tests)} answers, {more['seconds']} s so far, peak {more['peak_gb']} GB, longest prompt {max(map(len, ids))} tokens", flush=True)
        if card is None:
            more["library"] = same = sum(engine.library_answer(ids[k]) == texts[k] for k in [(2 * k + 1) * len(tests) // 40 for k in range(20)])
            print(f"{way} {name} {part}: {same} of 20 are those of the library", "" if same >= FEWEST else "TOO FEW", flush=True)
    shared.write(target / f"about-{which}.json", json.dumps({**about, **more, "answers": sums}) + "\n")


def lines_of_run(path, starter, model, work, runs, out, some, prefix):
    from slad.e00b import ENGINE, Driver
    from slad.polite import end_on_signals, locked
    end_on_signals()
    card, names, s = None if path == "trial" else study.the_card(), parse_lines(some), study.settings()
    starter = card["starter"] if card else starter
    if ENGINE.stem != "engine_mlx" or starter not in study.STARTERS or s["model"] != shared.model_id(model) or card and set(names) - set(kinds.names(card)):
        raise SystemExit("not the reference machine, or not the registered model, lines or starter")
    driver, memory = Driver(model, work, prefix), (ROOT / "slad" / "less_memory.py", CACHE)
    for folder in (work, runs, out):
        folder.mkdir(parents=True, exist_ok=True)
    with locked(work, runs) as driver.lock:
        for step in DATA_STEPS:
            driver.build(step, names)
        if card:
            kinds.stop([f"{n} is not the registered line" for n in names if shared.checksums(work / n) != card["data"][n]])

        def lists(n, which):
            for way in (w for w, x in study.WAYS.items() if which in x):
                if card is None or study.unasked(out, card, runs, way, n, which, work):
                    driver.run(*memory, ROOT / "slad" / "run_reader_3b.py", "ask", path, model, work, runs, out, way, n, which)
                    if card:
                        kinds.stop(study.flaws(out, card, runs, way, n, which, study.questions(work / n)))

        for n in names:
            if written.untrained_yet(runs / n, card, work / n):
                driver.run(*memory, ROOT / "slad" / starter, "--model", model, "--data", work, "--out", runs, "--lines", n[-3:], "--arm", study.READER, *(x for k in TRAINING for x in (f"--{k}", s[k])), "--checkpoints", s["steps"], "--keep", "")
                if written.untrained_yet(runs / n, card, work / n):
                    raise SystemExit(f"{n} left no training")
            lists(n, "main")
            print(f"DONE {n} {time.strftime('%H:%M:%S')}", flush=True)
        for which, before in (("new", "main"), ("prompts", "new")) if card else ():
            if not all((out / way / n / f"about-{before}.json").exists() for way in study.WAYS for n in kinds.names(card)):
                print(f"{which}: waits for the other lines", flush=True)
                break
            for n in names:
                lists(n, which)
            print(f"DONE {which} {time.strftime('%H:%M:%S')}", flush=True)
    print("ALL DONE", flush=True)


def main():
    own, prefix = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
    what, *rest = own or [""]
    full = lambda some: [pathlib.Path(x).resolve() for x in some]
    if what == "ask" and len(rest) == 8:
        return ask(rest[0], *full(rest[1:5]), *rest[5:])
    if what == "trial" and len(rest) == 5:
        return lines_of_run("trial", rest[0], *full(rest[1:]), TRIAL_LINE[-3:], prefix)
    if what != "run" or len(rest) != 6 or pathlib.Path(rest[0]).resolve() != study.CARD.resolve():
        raise SystemExit(__doc__)
    lines_of_run(str(study.CARD), None, *full(rest[1:5]), rest[5], prefix)


if __name__ == "__main__":
    main()
