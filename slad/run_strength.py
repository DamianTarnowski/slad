"""E53 on the reference machine: asks finished adapters of E17, E42 and E48 at several strengths, and the untrained model (Apple silicon, MLX). Nothing is trained. It never shows an answer or a share.

    python slad/run_strength.py trial MODEL_DIR WORK_DIR ADAPTERS OUT -- PYTHON -u slad/polite.py TRIES                    line 1: strength 0, 4/8 and 8/8
    python slad/run_strength.py choice MODEL_DIR WORK_DIR ADAPTERS OUT -- PYTHON -u slad/polite.py TRIES                   lines 1 to 12 at every strength, before the registration
    python slad/run_strength.py run CARD.json MODEL_DIR WORK_DIR ADAPTERS OUT LINES -- PYTHON -u slad/polite.py TRIES      LINES for example 13-24, at 8/8 and at the registered strength. OUT is that of the choice
    python slad/run_strength.py ask WHAT MODEL_DIR WORK_DIR ADAPTERS OUT ARM LINE                                          all lists of an adapter at all its strengths, called by the three above. WHAT is trial, choice or the card, ARM may be untrained

ADAPTERS/fixed-many/line-001/adapter-648.safetensors and so on. Each adapter is asked in a process of its own, so that a shared machine is free in between. What is finished and whole is skipped, so the same command
goes on after an interruption. A list with a record is never asked again: if it is not as registered, the run stops. "slad.strength trial" and "slad.strength choose" say what came out.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import kinds, natural, shared, strength as study, variety as e42  # noqa: E402
from slad.judge import words  # noqa: E402

CACHE, LIBRARY, FEWEST, MIDDLE = "0", 20, 18, 4          # GB that MLX may keep for later use, see less_memory.py; so many answers of the trial are held against the library, so many of them must agree, and at this strength
DATA_STEPS = ("build", "build_cure", "build_guard", "build_prompts", "build_variety")
FIRST = f"line-{study.OLD[0]:03d}"
TRIAL = [(study.UNTRAINED, FIRST, study.GENERAL), *((study.at(a, k), FIRST, which) for a in study.ARM for k in (study.WHOLE, MIDDLE, 0) for which in ((study.GENERAL, study.FACTS) if k else (study.GENERAL,)))]          # at strength 0 it must be as if the adapter were not there


def arm_of(way):
    return way if way == study.UNTRAINED else study.part(way)[0]


def open_what(what):
    """The stage, the card or nothing, and what is asked: (way, line, list)"""
    if what in ("trial", "choice"):
        return study.STAGES[what == "choice"], None, TRIAL if what == "trial" else study.asked_for_the_choice()
    card = study.the_card(path=what)
    return study.STAGES[2], card, study.asked_in_the_test(card["chosen"])


def missing(stage, card, asked, folder, out, arm, name, sha):
    """The lists of this adapter without a record. The record is written last. Where it stands the answers are whole, and if they are not as registered the program stops instead of asking again."""
    mine = [(w, k) for w, n, k in asked if n == name and arm_of(w) == arm]
    some = [(w, k) for w, k in mine if not (study.folder_of(out, w, name) / f"about-{k}.json").exists()]
    kinds.stop([x for w, k in mine if (w, k) not in some for x in study.flaws(out, stage, w, name, k, study.questions(folder, k), sha, card and card["asked"][name][k])])
    return some


def held_against_library(engine, ids, texts, judge, batch):
    """How many of 20 answers have the same known names and the same first three words as those of the library's own loop. Neighbours in a batch decide near ties, so where too few agree they are asked one at a time."""
    some, agree = [(2 * i + 1) * len(ids) // (2 * LIBRARY) for i in range(LIBRARY)], lambda a, b: judge.names(a) == judge.names(b) and words(a)[:3] == words(b)[:3]
    theirs = [engine.library_answer(ids[k]) for k in some]
    same = sum(agree(a, texts[k]) for k, a in zip(some, theirs, strict=True))
    return {"library": same, "library, one at a time": None if same >= FEWEST else sum(agree(a, engine.answer([ids[k]], batch=1)[0][0]) for k, a in zip(some, theirs, strict=True))}


def ask(what, model, work, adapters, out, arm, name):
    sys.path.insert(0, str(ROOT / "slad"))
    import engine_mlx
    import mlx.core as mx
    (stage, card, asked), folder = open_what(what), work / name
    file = None if arm == study.UNTRAINED else study.file_of(adapters, study.at(arm, study.WHOLE), name)
    sha = file and shared.fingerprint(file)
    kinds.stop([f"{arm} {name}: not the registered adapter"] * (card is not None and file is not None and card["adapters"][arm][name] != sha))
    todo = missing(stage, card, asked, folder, out, arm, name, sha)
    if not todo:
        return print(f"{arm} {name}: asked already", flush=True)          # polite.py starts a program again that ended badly, perhaps after its last file
    s = study.settings()
    engine_mlx.shared.MAX_NEW = study.LONGEST          # the engine reads the limit from its own copy of shared.py, which is not slad.shared
    engine = engine_mlx.Engine(str(model), s["rank"], s["scale"])
    if file:
        engine.load_adapter(file)
    here = {**engine_mlx.identity(str(model)), "system": engine.chat.system, "stop_tokens": sorted(engine.stops)}
    for way, which in todo:
        engine.set_scale(study.scale_of(way))
        tests, start, target = study.questions(folder, which), time.perf_counter(), study.folder_of(out, way, name)
        about = study.made(stage, way, name, which, e42.list_id(tests), sha)
        kinds.stop([f"not as registered: {k}" for k, v in here.items() if k != "code" and about[k] != v])
        if card and (about["plan"], e42.list_id(tests, engine.chat.ids)) != (card["asked"][name][which], card["tokens"][name][which]):
            raise SystemExit(f"{name}, {which}: not the registered questions")
        ids = [engine.chat.ids(t["messages"]) for t in tests]
        mx.reset_peak_memory()
        texts, counts, _ = engine.answer(ids, batch=s["batch"])
        more = {"seconds": round(time.perf_counter() - start, 1), "peak_gb": round(mx.get_peak_memory() / 1e9, 2)}
        if what == "trial" and file and study.part(way)[1] == MIDDLE:
            more |= held_against_library(engine, ids, texts, natural.judge_of(work, name), s["batch"])
        target.mkdir(parents=True, exist_ok=True)
        shared.write_rows(target / f"{which}.jsonl", [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
        shared.write(target / f"about-{which}.json", json.dumps({**about, **more, "sha256": shared.fingerprint(target / f"{which}.jsonl")}) + "\n")
        print(f"ANSWERED {way} {name} {which}: {len(tests)} answers with {sum(counts)} tokens in {more['seconds']} s, peak {more['peak_gb']} GB", flush=True)


def run(what, model, work, adapters, out, some, prefix):
    from slad.e00b import ENGINE, Driver
    from slad.polite import end_on_signals, locked
    end_on_signals()
    stage, card, asked = open_what(what)
    if some:
        from slad.analyse import parse_lines
        some = parse_lines(some)
        kinds.stop([f"{n} is no line of the test" for n in some if n not in {x for _, x, _ in asked}])
        asked = [x for x in asked if x[1] in some]
    todo, lines = list(dict.fromkeys((arm_of(w), n) for w, n, _ in asked)), list(dict.fromkeys(n for _, n, _ in asked))
    if ENGINE.stem != "engine_mlx" or study.settings()["model"] != shared.model_id(model):
        raise SystemExit("not the reference machine, or not the registered model")
    files = {(a, n): study.file_of(adapters, study.at(a, study.WHOLE), n) for a, n in todo if a != study.UNTRAINED}
    kinds.stop([f"no adapter of {a} in {n}" for (a, n), f in files.items() if not f.is_file()])
    driver, memory = Driver(model, work, prefix), (ROOT / "slad" / "less_memory.py", CACHE)
    for folder in (work, out):
        folder.mkdir(parents=True, exist_ok=True)
    with locked(work, out) as driver.lock:
        for step in DATA_STEPS:
            driver.build(step, lines)
        if card:
            kinds.stop([f"{n} is not the registered line" for n in lines if shared.checksums(work / n) != card["data"][n]])
        for arm, n in todo:
            sha, left = shared.fingerprint(files[arm, n]) if (arm, n) in files else None, lambda: missing(stage, card, asked, work / n, out, arm, n, sha)
            if left():
                driver.run(*memory, ROOT / "slad" / "run_strength.py", "ask", what, model, work, adapters, out, arm, n)
                kinds.stop([f"{w} {n}: {k} left no answers" for w, k in left()])
            print(f"DONE {arm} {n} {time.strftime('%H:%M:%S')}", flush=True)
    print("ALL DONE", flush=True)


def main():
    own, prefix = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
    what, *rest = own or [""]
    full = lambda some: [pathlib.Path(x).resolve() for x in some]
    if what == "ask" and len(rest) == 7:
        ask(rest[0] if rest[0] in ("trial", "choice") else str(pathlib.Path(rest[0]).resolve()), *full(rest[1:5]), *rest[5:])
    elif what in ("trial", "choice") and len(rest) == 4:
        run(what, *full(rest), "", prefix)
    elif what == "run" and len(rest) == 6 and rest[0] not in ("trial", "choice"):
        run(str(pathlib.Path(rest[0]).resolve()), *full(rest[1:5]), rest[5], prefix)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
