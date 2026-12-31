"""E54 on the reference machine: asks finished adapters and the untrained model after messages that others wrote (Apple silicon, MLX). Nothing is trained. It never shows an answer or a share.

    python slad/run_others.py trial MODEL_DIR WORK_DIR ADAPTERS OUT -- PYTHON -u slad/polite.py TRIES                    line 1, questions without a message only
    python slad/run_others.py run CARD.json MODEL_DIR WORK_DIR ADAPTERS OUT LINES -- PYTHON -u slad/polite.py TRIES      LINES for example 1-12
    python slad/run_others.py ask WHAT MODEL_DIR WORK_DIR ADAPTERS OUT WAY LINE                                          one way in one line, called by the two above. WHAT is trial or the card

ADAPTERS/WAY/line-001/adapter.safetensors for the nine trained ways. Every way of a line is asked in a process of its own, so that a shared machine is free in between. What is finished and whole is skipped, so the same command goes on
after an interruption. A list with a record is never asked again: if it is not as registered, the run stops. "slad.others trial" says what the trial showed.
"""
import json
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import kinds, others as study, shared  # noqa: E402
from slad.judge import Line, words  # noqa: E402

CACHE, LIBRARY, FEWEST = "0", 20, 18          # GB that MLX may keep for later use, see less_memory.py; so many answers of the trial are held against the library, and so many of them must agree
FIRST = "line-001"


def open_what(what):
    """The stage, the card or nothing, the lines and the lists"""
    if what == "trial":
        return study.STAGES[0], None, [FIRST], study.LISTS[:1]
    card = study.the_card(path=what)
    return study.STAGES[1], card, kinds.names(card), study.LISTS


def asked_of(folder, card):
    """The questions of a line. The trial does not even read the messages."""
    return study.questions(folder) if card else study.questions(folder, ())


def missing(stage, card, lists, folder, out, way, name, sha):
    """The lists without a record. The record is written last. Where it stands the answers are whole, and if they are not as registered the program stops instead of asking again."""
    asked, some = asked_of(folder, card), [k for k in lists if not (out / way / name / f"about-{k}.json").exists()]
    kinds.stop([x for k in lists if k not in some for x in study.flaws(out, stage, way, name, k, asked[k], sha, plan_of(asked[k], folder, way))])
    return some


def plan_of(tests, folder, way, encode=lambda c: c):
    return study.list_id(tests, study.talks(tests, folder, way), encode)


def held_against_library(engine, ids, texts, judge, batch):
    """How many of 20 answers at even distances have the same known names and the same first three words as those of the library's own loop. Neighbours in a batch decide near ties, so where too few agree they are asked one at a time."""
    some, agree = [(2 * i + 1) * len(ids) // (2 * LIBRARY) for i in range(LIBRARY)], lambda a, b: judge.names(a) == judge.names(b) and words(a)[:3] == words(b)[:3]
    theirs = [engine.library_answer(ids[k]) for k in some]
    same = sum(agree(a, texts[k]) for k, a in zip(some, theirs, strict=True))
    return {"library": same, "library, one at a time": None if same >= FEWEST else sum(agree(a, engine.answer([ids[k]], batch=1)[0][0]) for k, a in zip(some, theirs, strict=True))}


def ask(what, model, work, adapters, out, way, name):
    sys.path.insert(0, str(ROOT / "slad"))
    import engine_mlx
    import mlx.core as mx
    (stage, card, _, lists), folder = open_what(what), work / name
    file = None if way in study.BARE_MODEL else study.file_of(adapters, way, name)
    sha = file and shared.fingerprint(file)
    kinds.stop([f"{way} {name}: not the registered adapter"] * (card is not None and file is not None and card["adapters"][way][name] != sha))
    todo = missing(stage, card, lists, folder, out, way, name, sha)
    if not todo:
        return print(f"{way} {name}: asked already", flush=True)          # polite.py starts a program again that ended badly, perhaps after its last file
    s, asked = study.settings(), asked_of(folder, card)
    engine_mlx.shared.MAX_NEW = study.LONGEST          # the engine reads the limit from its own copy of shared.py, which is not slad.shared
    engine = engine_mlx.Engine(str(model), s["rank"], s["scale"])
    if file:
        engine.load_adapter(file)
    here = {**engine_mlx.identity(str(model)), "system": engine.chat.system, "stop_tokens": sorted(engine.stops)}
    for which in todo:
        tests, start, target = asked[which], time.perf_counter(), out / way / name
        about = study.made(stage, way, name, which, plan_of(tests, folder, way), sha)
        kinds.stop([f"not as registered: {k}" for k, v in here.items() if k != "code" and about[k] != v])
        key = f"{study.plan_name(way)}: {which}"
        if card and (about["plan"], plan_of(tests, folder, way, engine.chat.ids)) != (card["asked"][name][key], card["tokens"][name][key]):
            raise SystemExit(f"{way}, {name}, {which}: not the registered questions")
        ids = [engine.chat.ids(c) for c in study.talks(tests, folder, way)]
        if way.startswith(study.PROMPT) and len(os.path.commonprefix(ids)) < 200:
            raise SystemExit(f"{name}, {which}: the list would not be read once")
        mx.reset_peak_memory()
        texts, counts, _ = engine.answer(ids, batch=s["batch"])
        more = {"seconds": round(time.perf_counter() - start, 1), "peak_gb": round(mx.get_peak_memory() / 1e9, 2)}
        if not card:
            more |= held_against_library(engine, ids, texts, Line(folder), s["batch"])
        target.mkdir(parents=True, exist_ok=True)
        shared.write_rows(target / f"{which}.jsonl", [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
        shared.write(target / f"about-{which}.json", json.dumps({**about, **more, "sha256": shared.fingerprint(target / f"{which}.jsonl")}) + "\n")
        print(f"ANSWERED {way} {name} {which}: {len(tests)} answers with {sum(counts)} tokens in {more['seconds']} s, peak {more['peak_gb']} GB", flush=True)


def run(what, model, work, adapters, out, some, prefix):
    from slad.e00b import ENGINE, Driver
    from slad.polite import end_on_signals, locked
    end_on_signals()
    stage, card, lines, lists = open_what(what)
    if some:
        from slad.analyse import parse_lines
        kinds.stop([f"{n} is no line of the study" for n in parse_lines(some) if n not in lines])
        lines = parse_lines(some)
    if ENGINE.stem != "engine_mlx" or study.settings()["model"] != shared.model_id(model):
        raise SystemExit("not the reference machine, or not the registered model")
    files = {(w, n): study.file_of(adapters, w, n) for w in study.TRAINED for n in lines}
    kinds.stop([f"no adapter of {w} in {n}" for (w, n), f in files.items() if not f.is_file()])
    driver, memory = Driver(model, work, prefix), (ROOT / "slad" / "less_memory.py", CACHE)
    for folder in (work, out):
        folder.mkdir(parents=True, exist_ok=True)
    with locked(work, out) as driver.lock:
        driver.build("build", lines)
        if card:
            kinds.stop([f"{n} is not the registered line" for n in lines if shared.checksums(work / n)["facts.jsonl"] != card["facts"][n]])
        for n in lines:
            for way in study.WAYS:
                sha = shared.fingerprint(files[way, n]) if (way, n) in files else None
                if missing(stage, card, lists, work / n, out, way, n, sha):
                    driver.run(*memory, ROOT / "slad" / "run_others.py", "ask", what, model, work, adapters, out, way, n)
                    kinds.stop([f"{way} {n}: {k} left no answers" for k in missing(stage, card, lists, work / n, out, way, n, sha)])
            print(f"DONE {n} {time.strftime('%H:%M:%S')}", flush=True)
    print("ALL DONE", flush=True)


def main():
    own, prefix = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
    what, *rest = own or [""]
    full = lambda some: [pathlib.Path(x).resolve() for x in some]
    if what == "ask" and len(rest) == 7:
        ask(rest[0] if rest[0] == "trial" else str(pathlib.Path(rest[0]).resolve()), *full(rest[1:5]), *rest[5:])
    elif what == "trial" and len(rest) == 4:
        run("trial", *full(rest), "", prefix)
    elif what == "run" and len(rest) == 6 and rest[0] != "trial":
        run(str(pathlib.Path(rest[0]).resolve()), *full(rest[1:5]), rest[5], prefix)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
