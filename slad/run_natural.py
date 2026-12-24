"""E13: asks finished adapters of four sizes, and the models without any, the trios of E07 in two kinds of words under two system prompts. No training. NVIDIA card, PyTorch.

    python slad/run_natural.py DATA_DIR ADAPTERS_DIR OUT_DIR LINES SIZE=MODEL_DIR ... [WAY ...]           LINES for example 1-12 or 3, WAY as in slad/natural.py (by default all that the size has)

ADAPTERS_DIR/7B/fixed/line-001/adapter-648.safetensors and so on must be the registered files. The sizes are asked one after another, the smallest first. Writes OUT_DIR/SIZE/WAY/line-001/answers.jsonl and about.json, which
says with what they were made. What is finished and whole is skipped, so the same command goes on after an interruption. Prints which lines are done, never an answer or a share.

    python slad/run_natural.py trial DATA_DIR ADAPTERS_DIR OUT_DIR 101-102 SIZE=MODEL_DIR ...             the technical trial before the registration, only for calibration lines

The trial asks the written facts and the untrained model in every size and line, and the six stored adapters of calibration lines: 0.5B/fixed, 0.5B/mix and 7B/mix of the lines 101 and 102. They are asked only about facts of group A, which they were never
trained on, because calibration lines may not answer such questions about stored facts. Of every way and line 20 answers, five from each cell, are compared with those of the publisher's library. The work is done by
slad/run_kinds.py, the runner of E12; here it is given other questions and longer answers.
"""
import gc
import pathlib
import random
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import natural, run_kinds, shared  # noqa: E402


STORED = {"0.5B": (natural.FIXED, natural.MIX), "7B": (natural.MIX,)}        # the adapters of calibration lines that still exist, for both lines
EACH = 5                                                # so many answers of every cell are compared with the library's


def longer(engine):
    """Longer answers. The engine reads the limit from the module that it has imported itself under the name "shared". That is another copy than slad.shared, and changing only the latter would do nothing."""
    engine.shared.MAX_NEW = natural.LONGEST


def ready(size, card=None):
    """The runner of E12 takes its questions, checks and names of programs from here on from this card and size."""
    run_kinds.kinds, run_kinds.PROGRAMS = natural.OfSize(size, card), natural.PROGRAMS
    return run_kinds.kinds


def split(words):
    """SIZE=MODEL_DIR ... and names of ways, in any order -> the models in the order of the sizes, and the ways of each."""
    models, ways = natural.sized([w for w in words if "=" in w]), [w for w in words if "=" not in w]
    if not models or set(ways) - {w for s in models for w in natural.ways_of(s)}:
        raise SystemExit(f"at least one SIZE=MODEL_DIR, and of the ways only those of these sizes: {', '.join(natural.WAYS)}, {natural.GUARD} only for {natural.PRACTISED}")
    return {s: models[s] for s in natural.SIZES if s in models}, {s: tuple(w for w in natural.ways_of(s) if w in ways or not ways) for s in models}


def left(of, data, out, some, ways):
    """What is not there yet, or not whole."""
    return [(way, n) for n in run_kinds.lines_of(some) for way in ways if of.flaws(out / way / n, None, way, n, of.questions(data / n, of.groups(way)))]


def emptied():
    """The model of the last size leaves the memory of the card."""
    import torch
    gc.collect()
    torch.cuda.empty_cache()


def run(data, adapters, out, some, *words):
    (models, ways), card = split(words), natural.the_card(data)
    if odd := set(models) & set(card["without"]) | set(run_kinds.lines_of(some)) - set(natural.kinds.names(card)):
        raise SystemExit(f"not in the card: {sorted(odd)}")
    for size, model in models.items():
        mine = [w for w in ways[size] if w in natural.ways_of(size, card["without"])]
        if not left(ready(size, card), data, out / size, some, mine):
            print("finished before", size, some, *mine, flush=True)
            continue
        import engine_torch
        longer(engine_torch)
        print("SIZE", size, time.strftime("%H:%M:%S"), flush=True)
        run_kinds.run(model, data, adapters / size, out / size, some, *mine)
        emptied()
    print("ALL SIZES DONE", *models, flush=True)


def of_trial(adapters, size, name):
    """The ways of a size and line in the trial. An adapter that is missing stops it before a model is loaded."""
    ways = (*STORED.get(size, ()), natural.WRITTEN, natural.BARE)
    if missing := [str(p) for w in ways if (p := run_kinds.adapter_of(adapters / size, w, name)) and not p.is_file()]:
        raise SystemExit(f"no such adapter: {', '.join(missing)}")
    return ways


def picked(tests, seed):
    """Twenty questions for the comparison with the library, five from each cell."""
    pick = random.Random(f"slad-trial-E13-{seed}")
    return [k for cell in natural.CELLS for k in pick.sample([k for k, t in enumerate(tests) if t["cell"] == cell], EACH)]


def trial(data, adapters, out, some, *words):
    models, names = natural.sized(words), run_kinds.lines_of(some)
    if any(int(n[-3:]) <= 100 for n in names):
        raise SystemExit("the trial is for calibration lines")
    models = {s: models[s] for s in natural.SIZES if s in models}
    ways = {(s, n): of_trial(adapters, s, n) for s in models for n in names}
    import engine_torch
    import torch
    longer(engine_torch)
    few = []
    for size, model in models.items():
        of = ready(size)
        engine = engine_torch.Engine(model, run_kinds.RANK, run_kinds.SCALE)
        about = {**run_kinds.who(engine, model, run_kinds.RANK, run_kinds.SCALE, natural.BATCH), "size": size, "longest": engine_torch.shared.MAX_NEW}
        for n in names:
            line = natural.judge_of(data, n)
            for way in ways[size, n]:
                path, target, start = run_kinds.adapter_of(adapters / size, way, n), out / size / way / n, time.perf_counter()
                asked = ("A",) if path else of.groups(way)
                tests, ids, texts = run_kinds.ask(engine, data, n, way, asked, path, target, {"card": "E13, technical trial", "way": way, "line": n, "groups": asked, "adapter": path and shared.fingerprint(path), **about})
                seconds = time.perf_counter() - start
                slow = {k: engine.library_answer(ids[k]) for k in picked(tests, f"{size}-{way}-{n}")}
                same, alike = (sum(f(x) == f(texts[k]) for k, x in slow.items()) for f in (str, line.names))         # a long answer can go on in other words after a near tie; what counts is which names it holds
                nobody = sum(not line.names(x) and not line.names(texts[k]) for k, x in slow.items())
                lengths = [r["tokens"] for r in shared.read(target / "answers.jsonl")]
                few += [f"{size} {way} {n}"] * (alike < run_kinds.FEWEST)
                print(f"trial {size} {way} {n}: {len(tests)} answers in {seconds:.0f} s, longest prompt {max(map(len, ids))} and longest answer {max(lengths)} tokens, {sum(x >= natural.LONGEST for x in lengths)} cut, "
                      f"at most {torch.cuda.max_memory_allocated() / 2 ** 30:.1f} GB; of 20 answers {alike} hold the names of the library's, {nobody} of them no known name at all, and {same} are the same text", "" if alike >= run_kinds.FEWEST else "TOO FEW", flush=True)
        del engine
        emptied()
    if few:
        raise SystemExit(f"TOO FEW agree with the library: {', '.join(few)}")
    print("TRIAL DONE", flush=True)


if __name__ == "__main__":
    what, args = (trial, sys.argv[2:]) if sys.argv[1:2] == ["trial"] else (run, sys.argv[1:])
    if len(args) < 5:
        raise SystemExit(__doc__)
    what(*map(pathlib.Path, args[:3]), *args[3:])
