"""E38: trains the reader on the reference machine and asks it with the facts in the prompt (Apple silicon, MLX).

    python slad/run_written.py run CARD.json MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR LINES -- PYTHON -u slad/polite.py TRIES
    python slad/run_written.py trial MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR LINES -- PYTHON -u slad/polite.py TRIES         the technical trial, only for calibration lines
    python slad/run_written.py ask MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR LINE CARD.json                                    one line, called by the two above; "trial" in the place of the card
    python slad/polite.py TRIES PYTHON slad/less_memory.py 0 slad/run_written.py bridge MODEL_DIR WORK_DIR ADAPTERS_DIR OUT_DIR       before the registration: the published adapters of guard answer the trios of C on this machine

LINES is for example 1-12. Every line is trained and asked before the next one begins, each in a process of its own, so that a shared machine is free in between. What is finished and whole is skipped, so the program can be started again at any time.
It compares checksums and records, and never shows an answer or a share. In the trial the adapters are asked for plain facts, reading, general knowledge and far facts. No news about a stored fact is asked there, because the study is decided on it.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import kinds, shared, world, written  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402

CACHE = "0"                 # GB that MLX may keep for later use, see less_memory.py
FEWEST = 18                 # so many of 20 answers of the trial must be those of the library
SETTINGS = {"lr": written.RATE, "rank": 8, "scale": 4.0, "warmup": 50, "steps": written.STEPS, "batch": 64, "tests": written.WITHOUT_LIST, "dtype": "bfloat16"}


def with_card(path):
    return None if path == "trial" else json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def ask(model, work, runs, out, name, path):
    """All questions of a line, one call for every system prompt, so that each list is read once."""
    import os
    sys.path.insert(0, str(ROOT / "slad"))
    import engine_mlx
    from engine_mlx import Engine, identity
    card, folder, target = with_card(path), work / name, out / name
    if card is None and int(name[-3:]) <= 100:
        raise SystemExit("the trial is for calibration lines")
    adapter = runs / name / f"adapter-{written.STEPS}.safetensors"
    engine = Engine(str(model), SETTINGS["rank"], SETTINGS["scale"])
    about = {**{k: v for k, v in identity(str(model)).items() if k != "code"}, "system": engine.chat.system, "stop_tokens": sorted(engine.stops), "rank": SETTINGS["rank"], "scale": SETTINGS["scale"], "batch": SETTINGS["batch"], "longest": written.LONGEST, "code": shared.code_id("mlx", *written.PROGRAMS)}
    if card:
        if wrong := [k for k, v in about.items() if (card[k] if k in ("code", "longest") else card["settings"][k]) != v]:
            raise SystemExit(f"not as registered: {', '.join(wrong)}")
        if written.plan_of(folder, engine.chat.ids) != card["tokens"][name]:
            raise SystemExit(f"{name}: other tokens than registered")
    engine.load_adapter(adapter)
    asked, sums = written.questions(folder), {}
    if card is None:
        asked = {"usual": [t for t in asked["usual"] if t["test"] in ("closed", *written.ALONE)]}
    target.mkdir(parents=True, exist_ok=True)
    for part, tests in asked.items():
        ids, start = [engine.chat.ids(m) for m in written.with_list(tests, written.facts_of(folder, part))], time.perf_counter()
        texts, counts = [None] * len(tests), [None] * len(tests)
        engine_mlx.shared.MAX_NEW = written.LONGEST[part]          # the engine reads the limit from its own copy of shared.py, which is not slad.shared
        for system in dict.fromkeys(map(written.system_of, tests)):
            mine = [i for i, t in enumerate(tests) if written.system_of(t) == system]
            if len(os.path.commonprefix([ids[i] for i in mine])) < 200:
                raise SystemExit(f"{name}, {part}: the list would not be read once")
            some, lengths, _ = engine.answer([ids[i] for i in mine], batch=SETTINGS["batch"])
            for i, text, n in zip(mine, some, lengths, strict=True):
                texts[i], counts[i] = text, n
        shared.write_rows(target / f"{part}.jsonl", [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
        sums[part] = shared.fingerprint(target / f"{part}.jsonl")
        print(f"{name} {part}: {len(tests)} answers in {time.perf_counter() - start:.0f} s, longest prompt {max(map(len, ids))} tokens", flush=True)
        if card is None:
            picked = [(2 * k + 1) * len(tests) // 40 for k in range(20)]
            same = sum(engine.library_answer(ids[k]) == texts[k] for k in picked)
            print(f"{name} {part}: {same} of 20 are those of the library", "" if same >= FEWEST else "TOO FEW", flush=True)
    shared.write(target / "about.json", json.dumps({"card": card["card"] if card else "E38, technical trial", "line": name, "plan": card["plan"][name] if card else None, "adapter": shared.fingerprint(adapter), **about, "answers": sums}) + "\n")


def bridge(model, work, adapters, out):
    """The adapters of guard at 2e-4 were trained and asked on another machine. They answer the trios of C here, without any list, as they did there."""
    sys.path.insert(0, str(ROOT / "slad"))
    from engine_mlx import Engine, identity
    card, sums, used = with_card(written.E11), {}, {}
    engine = Engine(str(model), SETTINGS["rank"], SETTINGS["scale"])
    for k, v in {"model": identity(str(model))["model"], "system": engine.chat.system, "stop_tokens": sorted(engine.stops), "rank": SETTINGS["rank"], "scale": SETTINGS["scale"]}.items():
        if card["settings"][k] != v:
            raise SystemExit(f"E11 had another {k}")
    out.mkdir(parents=True, exist_ok=True)
    for name in kinds.names(card):
        adapter, tests = adapters / name / "adapter-648.safetensors", written.of_the_bridge(work / name)
        used[name] = written.guard_adapter(adapters / name, card, name)
        if shared.fingerprint(adapter) != used[name] or shared.checksums(work / name) != {k: card["data"][name][k] for k in shared.checksums(work / name)}:
            raise SystemExit(f"{name}: not the published adapter or not the published line")
        engine.load_adapter(adapter)
        texts, counts, _ = engine.answer([engine.chat.ids(t["messages"]) for t in tests], batch=SETTINGS["batch"])
        shared.write_rows(out / f"{name}.jsonl", [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
        sums[name] = shared.fingerprint(out / f"{name}.jsonl")
        print(f"bridge {name}: {len(tests)} answers", flush=True)
    shared.write(out / "about.json", json.dumps({"card": "E38, bridge", **{k: v for k, v in identity(str(model)).items() if k != "code"}, "code": shared.code_id("mlx", *written.PROGRAMS), "batch": SETTINGS["batch"], "adapters": used, "answers": sums}) + "\n")


def lines_of_run(path, model, work, runs, out, some, prefix):
    from slad.e00b import ENGINE, Driver
    from slad.polite import end_on_signals, locked
    end_on_signals()
    card, names = with_card(path), parse_lines(some)
    if ENGINE.stem != "engine_mlx":
        raise SystemExit("this program is for the reference machine")
    if card is None and any(int(n[-3:]) <= 100 for n in names):
        raise SystemExit("the trial is for calibration lines")
    if card and (set(names) - set(kinds.names(card)) or card["code"] != shared.code_id("mlx", *written.PROGRAMS) or card["settings"]["model"] != shared.model_id(model)):
        raise SystemExit("not the registered lines, programs or model")
    driver, memory = Driver(model, work, prefix), (ROOT / "slad" / "less_memory.py", CACHE)
    for folder in (work, runs, out):
        folder.mkdir(parents=True, exist_ok=True)
    with locked(work, runs) as driver.lock:
        for step in ("build", "build_cure", "build_guard", "build_written"):
            driver.build(step, names)
        if card:
            kinds.stop([f"{n} is not the registered line" for n in names if shared.checksums(work / n) != card["data"][n]])
        for n in names:
            if written.untrained_yet(runs / n, card, work / n):
                s = card["settings"] if card else SETTINGS
                driver.run(*memory, ROOT / "slad" / "written_arms.py", "--model", model, "--data", work, "--out", runs, "--lines", n[-3:], "--arm", written.ARM, *(x for k in SETTINGS for x in (f"--{k}", s[k])), "--checkpoints", s["steps"], "--keep", "")
                if written.untrained_yet(runs / n, card, work / n):
                    raise SystemExit(f"{n} left no training")
            if card is None or written.flaws(out / n, card, n, written.questions(work / n), runs / n):
                driver.run(*memory, ROOT / "slad" / "run_written.py", "ask", model, work, runs, out, n, path)
                if card:
                    kinds.stop(written.flaws(out / n, card, n, written.questions(work / n), runs / n))
            print(f"DONE {n} {time.strftime('%H:%M:%S')}", flush=True)
    print("ALL DONE", flush=True)


def main():
    own, prefix = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
    what, *rest = own
    if what == "ask" and len(rest) == 6:
        return ask(*(pathlib.Path(x).resolve() for x in rest[:4]), *rest[4:])
    if what == "bridge" and len(rest) == 4:
        return bridge(*(pathlib.Path(x).resolve() for x in rest))
    if what == "trial" and len(rest) == 5:
        rest = ["trial", *rest]
    elif what != "run" or len(rest) != 6:
        raise SystemExit(__doc__)
    path = rest[0] if rest[0] == "trial" else str(pathlib.Path(rest[0]).resolve())
    lines_of_run(path, *(pathlib.Path(x).resolve() for x in rest[1:5]), rest[5], prefix)


if __name__ == "__main__":
    main()
