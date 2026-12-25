"""E26 on a rented card: trains the arm "match" and asks it, "when" of E25, "say" and "use" of E23, "mix" of E05 and the untrained model. NVIDIA, PyTorch, Linux. It never prints an answer or a share.

BEFORE THE RUN, the check of the training:

    python slad/run_tasks.py again MODEL_DIR WORK OUT                                        in 1.5B: arm guard-near of line 1 is trained once more and compared with E21

THE RUN, step 3 of the card, after the registration (python -m slad.match register). "train" is the first half of "run", for the time in which the older adapters are still on their way:

    python slad/run_match.py train cards/E26-3B.json MODEL_DIR WORK OUT LINES
    python slad/run_match.py run cards/E26-3B.json MODEL_DIR WORK OUT LINES when=DIR say=DIR use=DIR mix=DIR         LINES for example 1-6

DIR/line-001/adapter-648.safetensors and so on are the older adapters of this size. When of line 1 also answers a list once more that it has answered in E25. Mix is asked in lines 1, 5 and 9 only.
Several processes may have the same WORK and OUT at the same time, for other sizes or lines. Every size builds its lines in a folder of its own, WORK/SIZE.
Results: OUT/runs/SIZE/ARM/line-001 (trainings, ARM is fixed-match or guard-match) and OUT/answers/SIZE/ARM/line-001 (answers; "again" is the repeated list). What is finished and whole is skipped, so the same command goes on after an interruption.
"""
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import match, prompts, run_kinds, run_tasks, run_uses, shared, tasks  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_forms import lines_of  # noqa: E402
from slad.run_gaps import alone, holding, ready, there  # noqa: E402
from slad.run_prompts import as_registered, load  # noqa: E402

OLDER = (match.WHEN, match.SAY, match.USE, match.MIX)


def built(driver, card, lines):
    """The lines as registered. What is not there yet is built, by one process at a time."""
    with alone(driver.work):
        if left := [n for n in lines if not there(driver.work / n, card["data"][n])]:
            for step in match.BUILT:
                driver.build(step, left)
        if odd := [n for n in lines if not there(driver.work / n, card["data"][n])]:
            raise SystemExit(f"not the registered lines: {', '.join(odd)}")


def older(some):
    """when=DIR, say=DIR, use=DIR and mix=DIR -> the folders of the older adapters."""
    found = {k: pathlib.Path(v).resolve() for k, _, v in (x.partition("=") for x in some)}
    if set(found) != set(OLDER):
        raise SystemExit(f"{', '.join(f'{x}=DIR' for x in OLDER)} are needed")
    return {**found, match.AGAIN: found[match.WHEN]}


def ask(card, model, data, out, some, *others):
    """All questions for these lines. Is started by "run", with a process of its own, so that the memory is free again."""
    import engine_torch
    card, model, data, out, before = load(card), *(pathlib.Path(x).resolve() for x in (model, data, out)), older(others)
    size, s, lines = card["size"], card["settings"], lines_of(card, some)
    left = [(a, n, sha, lists) for a, n in match.sets() if n in lines for lists in [match.lists_of(size, data / n, a)] if match.flaws(out, card, a, n, sha := match.adapter_of(out, card, a, n), {k: [t["id"] for t in v] for k, v in lists.items()})]
    if not left:
        return
    engine_torch.shared.MAX_NEW = tasks.LONGEST             # the engine reads the limit from its own copy of shared.py
    engine = engine_torch.Engine(model, s["rank"], s["scale"])
    here = run_kinds.who(engine, model, s["rank"], s["scale"], tasks.BATCH) | {"code": shared.code_id("torch", *match.PROGRAMS), "longest": tasks.LONGEST}
    if odd := [k for k, v in match.asking(card).items() if here.get(k) != v]:
        raise SystemExit(f"not as registered: {', '.join(odd)}")
    for a, n, sha, lists in left:
        target, start = match.folder_of(out, size, a, n), time.perf_counter()
        if ({k: prompts.list_id(v) for k, v in lists.items()}, {k: prompts.list_id(v, engine.chat.ids) for k, v in lists.items()}) != (card["questions"][a][n], card["tokens"][a][n]):
            raise SystemExit(f"{a}, {n}: not the registered questions")
        if sha is None:
            engine.set_scale(0.0)
        else:
            ready(engine, before.get(a, out / "runs" / size / tasks.arm(size, match.MATCH)) / n / tasks.ADAPTER, sha, s["scale"])
        for k, tests in lists.items():
            run_uses.answers(engine, tests, target / f"{k}.jsonl")
        run_uses.record(target, "about.json", match.made(card, a, n, sha), lists)
        if wrong := match.flaws(out, card, a, n, sha, {k: [t["id"] for t in v] for k, v in lists.items()}):
            raise SystemExit("\n".join(wrong))
        print("ANSWERED", size, a, n, f"{sum(map(len, lists.values()))} answers in {time.perf_counter() - start:.0f} s", time.strftime("%H:%M:%S"), flush=True)


def train(path, model, work, out, some):
    path, model, work, out = (pathlib.Path(x).resolve() for x in (path, model, work, out))
    card = load(path)
    as_registered(card, model)
    size, lines, d = card["size"], lines_of(card, some), Driver(model, work / card["size"], [])
    with holding(out, size, [match.MATCH], lines) as d.lock:
        built(d, card, lines)
        run_tasks.trainings(d, card, out, lines, [match.MATCH])
    print("ALL TRAINED", size, *lines, time.strftime("%H:%M:%S"), flush=True)


def run(path, model, work, out, some, *others):
    path, model, work, out = (pathlib.Path(x).resolve() for x in (path, model, work, out))
    card = load(path)
    as_registered(card, model)
    size, lines, before = card["size"], lines_of(card, some), older(others)
    if odd := [f"{a}, {n}" for a, there_ in card["adapters"].items() for n in lines if n in there_ and (not (f := before[a] / n / tasks.ADAPTER).is_file() or shared.fingerprint(f) != there_[n])]:
        raise SystemExit(f"not the registered older adapter: {'; '.join(odd)}")
    d = Driver(model, work / size, [])
    with holding(out, size, [match.MATCH], lines) as d.lock:
        built(d, card, lines)
        run_tasks.trainings(d, card, out, lines, [match.MATCH])
        d.run(pathlib.Path(__file__).resolve(), "ask", path, model, d.work, out, ",".join(n[-3:] for n in lines), *others)
    print("ALL DONE", size, *lines, time.strftime("%H:%M:%S"), flush=True)


COMMANDS = {"train": (train, 5), "run": (run, 9), "ask": (ask, 9)}

if __name__ == "__main__":
    what, count = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0))
    if not what or len(sys.argv) != count + 2:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
