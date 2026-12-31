"""E52 on the reference machine: asks the finished adapters of E48 and the untrained model (Apple silicon, MLX). Nothing is trained. It never shows an answer or a share.

    python slad/run_told.py trial MODEL_DIR WORK_DIR ADAPTERS OUT -- PYTHON -u slad/polite.py TRIES                    before the registration: what E48 has published, and the untrained model on the calibration line
    python slad/run_told.py run CARD.json MODEL_DIR WORK_DIR ADAPTERS OUT LINES -- PYTHON -u slad/polite.py TRIES      LINES for example 13-24
    python slad/run_told.py ask CARD.json MODEL_DIR WORK_DIR ADAPTERS OUT WAY LINE                                     all lists of a way in a line, called by the two above; "trial" in the place of the card

ADAPTERS/fixed-many/line-013/adapter-648.safetensors and so on are those of E48. Each way of a line runs in a process of its own, so that a shared machine is free in between. What is finished and whole is skipped,
so the same command goes on after an interruption. A list with a record is never asked again: if it is not as registered, the run stops. "slad.told trial" says what the trial shows.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import kinds, natural, shared, told as study, variety as e42  # noqa: E402
from slad.judge import words  # noqa: E402

CACHE, LIBRARY, FEWEST = "0", 20, 18          # GB that MLX may keep for later use, see less_memory.py; so many answers of the trial are held against the library, and so many of them must agree
DATA_STEPS = ("build", "build_cure", "build_guard", "build_prompts", "build_variety")
FIRST, CALIBRATION = f"line-{study.LINES[0]:03d}", "line-101"
TRIAL = {(study.EIGHT, FIRST): (study.RECALLED,), (study.NATURAL, FIRST): (study.RECALLED,), (study.UNTRAINED, CALIBRATION): (study.TOLD, study.NEW)}


def lists(card, way, name):
    """In the trial no adapter is told anything."""
    if card is None and (way, name) not in TRIAL:
        raise SystemExit(f"the trial does not ask {way} in {name}")
    return study.lists_of(way) if card else TRIAL[way, name]


def missing(card, out, folder, way, name):
    """The lists without a record. The record is written last. Where it stands the answers are whole, and if they are not as registered the program stops instead of asking again."""
    some = [k for k in lists(card, way, name) if not (study.folder_of(out, way, name) / f"about-{k}.json").exists()]
    kinds.stop([x for k in lists(card, way, name) if k not in some for x in study.flaws(out, card, way, name, k, [t["id"] for t in study.questions(folder, k)])])
    return some


def held_against_library(engine, ids, texts, judge, batch):
    """How many of 20 answers have the same known names and the same first three words as those of the library's own loop. Neighbours in a batch decide near ties, so where too few agree they are asked one at a time."""
    some, agree = [(2 * i + 1) * len(ids) // (2 * LIBRARY) for i in range(LIBRARY)], lambda a, b: judge.names(a) == judge.names(b) and words(a)[:3] == words(b)[:3]
    theirs = [engine.library_answer(ids[k]) for k in some]
    same = sum(agree(a, texts[k]) for k, a in zip(some, theirs, strict=True))
    return {"library": same, "library, one at a time": None if same >= FEWEST else sum(agree(a, engine.answer([ids[k]], batch=1)[0][0]) for k, a in zip(some, theirs, strict=True))}


def ask(path, model, work, adapters, out, way, name):
    sys.path.insert(0, str(ROOT / "slad"))
    import engine_mlx
    import mlx.core as mx
    card, folder, target = None if path == "trial" else study.the_card(path=path), work / name, study.folder_of(out, way, name)
    todo = missing(card, out, folder, way, name)
    if not todo:
        return print(f"{way} {name}: asked already", flush=True)          # polite.py starts a program again that ended badly, perhaps after its last file
    s, sha = card["settings"] if card else study.settings(), study.adapter_of(adapters, way, name)
    engine_mlx.shared.MAX_NEW = study.LONGEST          # the engine reads the limit from its own copy of shared.py, which is not slad.shared
    engine = engine_mlx.Engine(str(model), s["rank"], s["scale"])
    if sha:
        kinds.stop([f"{way} {name}: not the registered adapter"] * (card is not None and card["adapters"][way][name] != sha))
        engine.load_adapter(adapters / study.ARM[way] / name / f"adapter-{study.STEP}.safetensors")
    here = {**engine_mlx.identity(str(model)), "system": engine.chat.system, "stop_tokens": sorted(engine.stops)}
    for which in todo:
        about = study.made(card, way, name, which, sha)
        kinds.stop([f"not as registered: {k}" for k, v in here.items() if k != "code" and about[k] != v])
        tests, start = study.questions(folder, which), time.perf_counter()
        if card and (e42.list_id(tests), e42.list_id(tests, engine.chat.ids)) != (card["asked"][name][which], card["tokens"][name][which]):
            raise SystemExit(f"{name}, {which}: not the registered questions")
        ids = [engine.chat.ids(t["messages"]) for t in tests]
        mx.reset_peak_memory()
        texts, counts, _ = engine.answer(ids, batch=s["batch"])
        more = {"seconds": round(time.perf_counter() - start, 1), "peak_gb": round(mx.get_peak_memory() / 1e9, 2)}
        if card is None:
            more |= held_against_library(engine, ids, texts, natural.judge_of(work, name), s["batch"])
        target.mkdir(parents=True, exist_ok=True)
        shared.write_rows(target / f"{which}.jsonl", [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
        shared.write(target / f"about-{which}.json", json.dumps({**about, **more, "sha256": shared.fingerprint(target / f"{which}.jsonl")}) + "\n")
        print(f"ANSWERED {way} {name} {which}: {len(tests)} answers with {sum(counts)} tokens in {more['seconds']} s, peak {more['peak_gb']} GB", flush=True)


def lines_of_run(path, model, work, adapters, out, some, prefix):
    from slad.analyse import parse_lines
    from slad.e00b import ENGINE, Driver
    from slad.polite import end_on_signals, locked
    end_on_signals()
    card = None if path == "trial" else study.the_card(path=path)
    todo = [(w, n) for n in parse_lines(some) for w in study.WAYS] if card else list(TRIAL)
    lines, s = list(dict.fromkeys(n for _, n in todo)), card["settings"] if card else study.settings()
    if ENGINE.stem != "engine_mlx" or s["model"] != shared.model_id(model) or card and set(lines) - set(kinds.names(card)):
        raise SystemExit("not the reference machine, or not the registered model or lines")
    kinds.stop([f"no adapter of {w} in {n}" for w, n in todo if w in study.ARM and not (adapters / study.ARM[w] / n / f"adapter-{study.STEP}.safetensors").is_file()])
    driver, memory = Driver(model, work, prefix), (ROOT / "slad" / "less_memory.py", CACHE)
    for folder in (work, out):
        folder.mkdir(parents=True, exist_ok=True)
    with locked(work, out) as driver.lock:
        for step in DATA_STEPS:
            driver.build(step, lines)
        if card:
            kinds.stop([f"{n} is not the registered line" for n in lines if shared.checksums(work / n) != card["data"][n]])
        for way, n in todo:
            if missing(card, out, work / n, way, n):
                driver.run(*memory, ROOT / "slad" / "run_told.py", "ask", path, model, work, adapters, out, way, n)
                kinds.stop([f"{way} {n}: {k} left no answers" for k in missing(card, out, work / n, way, n)])
            print(f"DONE {way} {n} {time.strftime('%H:%M:%S')}", flush=True)
    print("ALL DONE", flush=True)


def main():
    own, prefix = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
    what, *rest = own or [""]
    full = lambda some: [pathlib.Path(x).resolve() for x in some]
    card = lambda x: x if x == "trial" else str(pathlib.Path(x).resolve())
    if what == "ask" and len(rest) == 7:
        ask(card(rest[0]), *full(rest[1:5]), *rest[5:])
    elif what == "trial" and len(rest) == 4:
        lines_of_run("trial", *full(rest), "", prefix)
    elif what == "run" and len(rest) == 6 and rest[0] != "trial":
        lines_of_run(card(rest[0]), *full(rest[1:5]), rest[5], prefix)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
