"""E15: trains the arms broad-a and broad-b and asks the finished adapters. NVIDIA card, PyTorch, Linux. Both commands skip what is finished and whole, so they can be started again at any time.

    python slad/run_broad.py train CARD.json MODEL_DIR WORK_DIR OUT_DIR [LINES]               all trainings of cards/E15-RATE.json, as slad/run_practice.py does those of E11
    python slad/run_broad.py ask MODEL_DIR DATA_DIR ADAPTERS_DIR OUT_DIR LINES [WAY ...]      the questions of E12, as slad/run_kinds.py asks them. WAY: 2e-4/broad-a and so on, all registered ones by default
    python slad/run_broad.py trial MODEL_DIR DATA_DIR ADAPTERS_DIR OUT_DIR LINES WAY ...      the same before the registration, for calibration lines only, and only about facts of group A

LINES is for example 1-4. ADAPTERS_DIR/2e-4/broad-a/line-001/adapter-648.safetensors must be the registered file. Prints which lines are done, never an answer or a share. In the trial 20 answers of every line are compared with those of the publisher's library.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import broad, kinds, run_kinds, run_practice  # noqa: E402
from slad.e00b import LINES, Driver  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.shared import code_id, fingerprint  # noqa: E402


class Further(Driver):
    """The driver of the older cards. After the files of arm guard it also builds those of the two new arms."""
    def build(self, step="build", lines=LINES):
        super().build(step, lines)
        if step == "build_guard":
            super().build("build_broad", lines)


def train(card, model, work, out, *some):
    end_on_signals()
    run_practice.Driver = Further
    run_practice.train(*(pathlib.Path(x).resolve() for x in (card, model, work, out)), *some)


def who(engine, model, rank, scale, batch):
    s = run_kinds.who(engine, model, rank, scale, batch)
    return {**s, "code": code_id(s["engine"], *broad.PROGRAMS)}


def ask(model, data, adapters, out, some, *ways):
    from engine_torch import Engine
    model, data, adapters, out = map(pathlib.Path, (model, data, adapters, out))
    card = broad.the_card(data)
    s, ways, lines = card["settings"], ways or tuple(card["adapters"]), run_kinds.lines_of(some)
    if odd := (set(ways) - set(card["adapters"])) | (set(lines) - set(kinds.names(card))):
        raise SystemExit(f"not in the card: {sorted(odd)}")
    engine = Engine(model, s["rank"], s["scale"])
    here = who(engine, model, s["rank"], s["scale"], s["batch"])
    if here != s:
        raise SystemExit(f"not as registered: {', '.join(k for k in {**s, **here} if here.get(k) != s.get(k))}")
    for n in lines:
        if kinds.plan_of(data / n, engine.chat.ids) != card["tokens"][n]:
            raise SystemExit(f"{n}: other tokens than registered")
        for way in ways:
            tests, target, path = kinds.questions(data / n), out / way / n, run_kinds.adapter_of(adapters, way, n)
            if not broad.flaws(target, card, way, n, tests):
                print("finished before", way, n, flush=True)
                continue
            if fingerprint(path) != card["adapters"][way][n]:
                raise SystemExit(f"{way}, {n}: not the registered adapter")
            if (target / "answers.jsonl").exists():
                print("ASKED AGAIN", way, n, broad.flaws(target, card, way, n, tests), flush=True)
            run_kinds.ask(engine, data, n, way, kinds.groups(way), path, target, broad.made(card, way, n))
            if wrong := broad.flaws(target, card, way, n, tests):
                raise SystemExit("\n".join(wrong))
            print("DONE", way, n, time.strftime("%H:%M:%S"), flush=True)
    print("ALL DONE", some, *ways, flush=True)


def trial(model, data, adapters, out, some, *ways):
    lines = run_kinds.lines_of(some)
    if any(int(n[-3:]) <= 100 for n in lines) or not ways or set(ways) - set(broad.WAYS):
        raise SystemExit("the trial is for calibration lines, and for ways that are named")
    from engine_torch import Engine
    model, data, adapters, out = map(pathlib.Path, (model, data, adapters, out))
    engine, few = Engine(model, run_kinds.RANK, run_kinds.SCALE), []
    about = who(engine, model, run_kinds.RANK, run_kinds.SCALE, run_kinds.BATCH)
    for n in lines:
        for way in ways:
            path, start = run_kinds.adapter_of(adapters, way, n), time.perf_counter()
            tests, ids, texts = run_kinds.ask(engine, data, n, way, ("A",), path, out / way / n, {"card": "E15, technical trial", "way": way, "line": n, "groups": ["A"], "adapter": fingerprint(path), **about})
            seconds, picked = time.perf_counter() - start, [k * len(tests) // 20 + 3 for k in range(20)]
            same = sum(engine.library_answer(ids[k]) == texts[k] for k in picked)
            few += [f"{way} {n}"] * (same < run_kinds.FEWEST)
            print(f"trial {way} {n}: {len(tests)} answers in {seconds:.0f} s, longest prompt {max(map(len, ids))} tokens, {same} of 20 are those of the library", flush=True)
    if few:
        raise SystemExit(f"TOO FEW are those of the library: {', '.join(few)}")
    print("TRIAL DONE", flush=True)


if __name__ == "__main__":
    what, args = {"train": (train, 4), "ask": (ask, 5), "trial": (trial, 6)}.get(sys.argv[1] if sys.argv[1:] else "", (None, 0)), sys.argv[2:]
    if not what[0] or len(args) < what[1]:
        raise SystemExit(__doc__)
    what[0](*args)
