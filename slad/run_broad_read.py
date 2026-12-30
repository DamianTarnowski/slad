"""E39: trains four readers for every line on the reference machine and asks them, the reader of E38 and the untrained model, once with the rule in words (Apple silicon, MLX).

    python slad/run_broad_read.py run CARD.json MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR READERS_DIR LINES -- PYTHON -u slad/polite.py TRIES
    python slad/run_broad_read.py trial MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR -- PYTHON -u slad/polite.py TRIES                       the technical trial: line 101, arm read-broad-a
    python slad/run_broad_read.py ask CARD.json MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR READERS_DIR WAY LINE                             one way and line, called by the two above; "trial" in the place of the card

LINES is for example 1-12. READERS_DIR/line-001/adapter-288.safetensors: the readers of E38, whose checksums the card names. Every line is finished before the next one begins, each training and each round of questions in a process of its own, so that a shared machine is free
in between. What is finished is checked and skipped, so the program can be started again at any time, and it stops where something finished is not as registered. It compares checksums and records, and never shows an answer or a share. In the trial no news about a stored fact is asked, because the study is decided on it. "slad.broad_read trial" then says what it shows.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import broad_read as study, kinds, shared, written  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402

CACHE, FEWEST = "0", 18                 # GB that MLX may keep for later use, see less_memory.py; so many of 20 answers of the trial must be those of the library
STEPS_OF_DATA = ("build", "build_cure", "build_guard", "build_broad", "build_written", "build_broad_read")
SETTINGS = json.loads(study.E38.read_text(encoding="utf-8"))["settings"]
TRAINING = ("lr", "rank", "scale", "warmup", "steps", "batch", "tests", "dtype")
TRIAL_LINE, TRIAL_WAYS = "line-101", (study.BROAD_A, study.BARE, study.TOLD)


def with_card(path):
    return None if path == "trial" else json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def for_trial(way, names):
    if way not in TRIAL_WAYS or names != [TRIAL_LINE]:
        raise SystemExit(f"the trial is for {TRIAL_LINE} and {', '.join(TRIAL_WAYS)}")


def ask(path, model, work, runs, out, readers, way, name):
    import os
    sys.path.insert(0, str(ROOT / "slad"))
    import engine_mlx
    from engine_mlx import Engine, identity
    card, folder, target = with_card(path), work / name, out / way / name
    if card is None:
        for_trial(way, [name])
    elif not study.unasked(target, card, runs, way, name, folder):
        return print(f"{way} {name}: asked already", flush=True)          # polite.py starts a program again that ended badly, perhaps after its last file
    engine = Engine(str(model), SETTINGS["rank"], SETTINGS["scale"])
    about = {**{k: v for k, v in identity(str(model)).items() if k != "code"}, "system": engine.chat.system, "stop_tokens": sorted(engine.stops), "rank": SETTINGS["rank"], "scale": SETTINGS["scale"], "batch": SETTINGS["batch"], "longest": study.LONGEST, "code": shared.code_id("mlx", *study.PROGRAMS)}
    kinds.stop([f"not as registered: {k}" for k, v in about.items() if v != (SETTINGS[k] if k not in ("code", "longest") else card[k] if card else v)])
    parts, whose = study.parts_of(way), study.TOLD if way == study.TOLD else None
    if card and study.plan_of(folder, lambda conversations: [engine.chat.ids(m) for m in conversations], (whose,), parts) != {study.plan_key(way, p): card["tokens"][name][study.plan_key(way, p)] for p in parts}:
        raise SystemExit(f"{way}, {name}: other tokens than registered")
    adapter, used = {study.NARROW: readers / name, study.BARE: None, study.TOLD: None}.get(way, runs / way / name), None
    if adapter:
        used = shared.fingerprint(adapter := adapter / f"adapter-{study.STEPS}.safetensors")
        if card and used != study.adapter_sum(card, runs, way, name):
            raise SystemExit(f"{way}, {name}: not the registered adapter")
        engine.load_adapter(adapter)
    asked = {part: tests for part, tests in study.questions(folder).items() if part in parts}
    if card is None:
        asked = {"usual": [t for t in study.questions(folder)["usual"] if t["test"] in ("closed", *written.ALONE)]}
    target.mkdir(parents=True, exist_ok=True)
    engine_mlx.shared.MAX_NEW, sums, library = study.LONGEST, {}, {}          # the engine reads the limit from its own copy of shared.py, which is not slad.shared
    for part, tests in asked.items():
        ids, start = [engine.chat.ids(m) for m in study.with_list(tests, folder, way)], time.perf_counter()
        if len(os.path.commonprefix(ids)) < 200:
            raise SystemExit(f"{name}, {part}: the list would not be read once")
        texts, counts, _ = engine.answer(ids, batch=SETTINGS["batch"])
        shared.write_rows(target / f"{part}.jsonl", [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
        sums[part] = shared.fingerprint(target / f"{part}.jsonl")
        print(f"{way} {name} {part}: {len(tests)} answers in {time.perf_counter() - start:.0f} s, longest prompt {max(map(len, ids))} tokens", flush=True)
        if card is None:
            picked = [(2 * k + 1) * len(tests) // 40 for k in range(20)]
            library["library"] = same = sum(engine.library_answer(ids[k]) == texts[k] for k in picked)
            print(f"{way} {name} {part}: {same} of 20 are those of the library", "" if same >= FEWEST else "TOO FEW", flush=True)
    shared.write(target / "about.json", json.dumps({"card": card["card"] if card else "E39, technical trial", "way": way, "line": name, "plan": {p: card["plan"][name][study.plan_key(way, p)] for p in asked} if card else None, "adapter": used, **about, **library, "answers": sums}) + "\n")


def lines_of_run(path, model, work, runs, out, readers, some, prefix):
    from slad.e00b import ENGINE, Driver
    from slad.polite import end_on_signals, locked
    end_on_signals()
    card, names = with_card(path), parse_lines(some)
    if ENGINE.stem != "engine_mlx":
        raise SystemExit("this program is for the reference machine")
    if card is None:
        for_trial(study.BROAD_A, names)
    else:
        study.as_designed(card)
        if set(names) - set(kinds.names(card)) or card["settings"]["model"] != shared.model_id(model):
            raise SystemExit("not the registered lines or model")
    driver, memory = Driver(model, work, prefix), (ROOT / "slad" / "less_memory.py", CACHE)
    for folder in (work, runs, out):
        folder.mkdir(parents=True, exist_ok=True)
    with locked(work, runs) as driver.lock:
        for step in STEPS_OF_DATA:
            driver.build(step, names)
        if card:
            kinds.stop([f"{n} is not the registered line" for n in names if shared.checksums(work / n) != card["data"][n]])
            kinds.stop([f"{n}: not the reader of E38" for n in names if shared.fingerprint(readers / n / f"adapter-{study.STEPS}.safetensors") != card["readers"][n]])
        for n in names:
            for arm in study.ARMS if card else TRIAL_WAYS[:1]:
                unasked = card and not (out / arm / n / "about.json").exists()
                if card is None or study.untrained_yet(runs / arm / n, card, work / n, arm, weights=unasked):
                    driver.run(*memory, ROOT / "slad" / "broad_read_arms.py", "--model", model, "--data", work, "--out", runs / arm, "--lines", n[-3:], "--arm", arm, *(x for k in TRAINING for x in (f"--{k}", SETTINGS[k])), "--checkpoints", SETTINGS["steps"], "--keep", "")
                    if card and study.untrained_yet(runs / arm / n, card, work / n, arm):
                        raise SystemExit(f"{arm}, {n} left no training")
            for way in study.WAYS if card else TRIAL_WAYS:
                if card is None or study.unasked(out / way / n, card, runs, way, n, work / n):
                    driver.run(*memory, ROOT / "slad" / "run_broad_read.py", "ask", path, model, work, runs, out, readers, way, n)
                    if card:
                        kinds.stop(study.flaws(out / way / n, card, runs, way, n, study.questions(work / n)))
            print(f"DONE {n} {time.strftime('%H:%M:%S')}", flush=True)
    print("ALL DONE", flush=True)


def main():
    own, prefix = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
    what, *rest = own or [""]
    full = lambda x: x if x == "trial" else str(pathlib.Path(x).resolve())
    if what == "ask" and len(rest) == 8:
        return ask(full(rest[0]), *(pathlib.Path(x).resolve() for x in rest[1:6]), *rest[6:])
    if what == "trial" and len(rest) == 4:
        rest = ["trial", *rest, rest[3], TRIAL_LINE[-3:]]        # there is no reader of E38 in the trial
    elif what != "run" or len(rest) != 7:
        raise SystemExit(__doc__)
    lines_of_run(full(rest[0]), *(pathlib.Path(x).resolve() for x in rest[1:6]), rest[6], prefix)


if __name__ == "__main__":
    main()
