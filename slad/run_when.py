"""E25 on a rented card: trains the arm "when", asks it, and asks "say" and "use" of E23 the three new lists. NVIDIA, PyTorch, Linux. It never prints an answer or a share.

THE TRIAL AND THE CHECK OF THE TRAINING, step 2 of the card. DATA is any folder:

    for s in build build_cure build_guard build_prompts build_forms build_tasks build_when; do python -m slad.$s DATA 101; done
    python -m slad.when trial 3B:101 DATA TOKENIZER_DIR > trial-3B.json                      the same for 1.5B
    python slad/run_when.py train trial-3B.json MODEL_DIR WORK TRIAL_OUT 101                 one training for memory and time. It is asked nothing but the usual tests, and these are not looked at
    python slad/run_tasks.py again MODEL_DIR WORK OUT                                        in 1.5B: arm guard-near of line 1 is trained once more and compared with E21

THE RUN, step 4, after the registration (python -m slad.when register):

    python slad/run_when.py run cards/E25-3B.json MODEL_DIR WORK OUT LINES say=DIR use=DIR         LINES for example 1-6

DIR/line-001/adapter-648.safetensors and so on are the adapters of arm say and of arm use of E23 in this size. Say of line 1 also answers a list once more that it has answered there.
Several processes may have the same WORK and OUT at the same time, for other sizes or lines. Every size builds its lines in a folder of its own, WORK/SIZE.
Results: OUT/runs/SIZE/ARM/line-001 (trainings, ARM is fixed-when or guard-when) and OUT/answers/SIZE/ARM/line-001 (answers of when, say and use; "again" is the repeated list of say of line 1). What is finished and whole is skipped, so the same command goes on after an interruption.
"""
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import prompts, run_kinds, run_tasks, run_uses, shared, tasks, when  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_forms import lines_of  # noqa: E402
from slad.run_gaps import alone, holding, ready, there  # noqa: E402
from slad.run_prompts import as_registered, load  # noqa: E402


def built(driver, card, lines):
    """The lines as registered. What is not there yet is built, by one process at a time."""
    with alone(driver.work):
        if left := [n for n in lines if not there(driver.work / n, card["data"][n])]:
            for step in when.BUILT:
                driver.build(step, left)
        if odd := [n for n in lines if not there(driver.work / n, card["data"][n])]:
            raise SystemExit(f"not the registered lines: {', '.join(odd)}")


def train(card, model, work, out, some):
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    size, lines, d = card["size"], lines_of(card, some), Driver(model, work / card["size"], [])
    as_registered(card, model)
    with holding(out, size, [when.WHEN], lines) as d.lock:
        built(d, card, lines)
        run_tasks.trainings(d, card, out, lines, [when.WHEN])
    print("ALL TRAINED", size, *lines, flush=True)


def older(some):
    """say=DIR and use=DIR -> the folders of the adapters of E23."""
    found = {k: pathlib.Path(v).resolve() for k, _, v in (x.partition("=") for x in some)}
    if set(found) != {when.SAY, when.USE}:
        raise SystemExit("say=DIR and use=DIR are needed")
    return {**found, when.AGAIN: found[when.SAY]}


def ask(card, model, data, out, some, *others):
    """All questions for these lines. Is started by "run", with a process of its own, so that the memory is free again."""
    import engine_torch
    card, model, data, out, before = load(card), *(pathlib.Path(x).resolve() for x in (model, data, out)), older(others)
    size, s, lines = card["size"], card["settings"], lines_of(card, some)
    left = [(a, n, sha, lists) for a, n in when.sets() if n in lines for lists in [when.lists_of(size, data / n, a)] if when.flaws(out, card, a, n, sha := when.adapter_of(out, card, a, n), {k: [t["id"] for t in v] for k, v in lists.items()})]
    if not left:
        return
    engine_torch.shared.MAX_NEW = tasks.LONGEST             # the engine reads the limit from its own copy of shared.py
    engine = engine_torch.Engine(model, s["rank"], s["scale"])
    here = run_kinds.who(engine, model, s["rank"], s["scale"], tasks.BATCH) | {"code": shared.code_id("torch", *when.PROGRAMS), "longest": tasks.LONGEST}
    if odd := [k for k, v in when.asking(card).items() if here.get(k) != v]:
        raise SystemExit(f"not as registered: {', '.join(odd)}")
    for a, n, sha, lists in left:
        target, start = when.folder_of(out, size, a, n), time.perf_counter()
        if ({k: prompts.list_id(v) for k, v in lists.items()}, {k: prompts.list_id(v, engine.chat.ids) for k, v in lists.items()}) != (card["questions"][a][n], card["tokens"][a][n]):
            raise SystemExit(f"{a}, {n}: not the registered questions")
        where = before.get(a, out / "runs" / size / tasks.arm(size, when.WHEN))
        ready(engine, where / n / tasks.ADAPTER, sha, s["scale"])
        for k, tests in lists.items():
            run_uses.answers(engine, tests, target / f"{k}.jsonl")
        run_uses.record(target, "about.json", when.made(card, a, n, sha), lists)
        if wrong := when.flaws(out, card, a, n, sha, {k: [t["id"] for t in v] for k, v in lists.items()}):
            raise SystemExit("\n".join(wrong))
        print("ANSWERED", size, a, n, f"{sum(map(len, lists.values()))} answers in {time.perf_counter() - start:.0f} s", time.strftime("%H:%M:%S"), flush=True)


def run(path, model, work, out, some, *others):
    path, model, work, out = (pathlib.Path(x).resolve() for x in (path, model, work, out))
    card = load(path)
    if not card["programs"]:
        raise SystemExit("this is the registration of the trial")
    as_registered(card, model)
    size, lines, before = card["size"], lines_of(card, some), older(others)
    if odd := [f"{a}, {n}" for a, there_ in card["adapters"].items() for n in lines if not (f := before[a] / n / tasks.ADAPTER).is_file() or shared.fingerprint(f) != there_[n]]:
        raise SystemExit(f"not the registered adapter of E23: {'; '.join(odd)}")
    d = Driver(model, work / size, [])
    with holding(out, size, [when.WHEN], lines) as d.lock:
        built(d, card, lines)
        run_tasks.trainings(d, card, out, lines, [when.WHEN])
        d.run(pathlib.Path(__file__).resolve(), "ask", path, model, d.work, out, ",".join(n[-3:] for n in lines), *others)
    print("ALL DONE", size, *lines, time.strftime("%H:%M:%S"), flush=True)


COMMANDS = {"train": (train, 5, 5), "run": (run, 7, 7), "ask": (ask, 7, 7)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
