"""E28. NVIDIA A40 only. DATA is built with build through build_owners before the run.

    python slad/run_owners.py train MODEL DATA OUT 1-12 owner
    python slad/run_owners.py train MODEL DATA OUT 1-12 across
    python slad/run_owners.py ask MODEL DATA OUT 1-12 ARMS PRIOR

ARMS is comma-separated. PRIOR contains match/line-001/adapter-648.safetensors etc.
and changing/line-001/... for mix of E05. OUT contains the new runs and all answers.
Do not start more than two simultaneous trainings. Complete records are verified and skipped.
"""
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from slad import owner_data as d, prompts, run_tasks, tasks  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.kinds import stop  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_gaps import holding, ready  # noqa: E402
from slad.run_lines import done  # noqa: E402
from slad.run_prompts import as_registered, lines_of  # noqa: E402
from slad.run_uses import an_engine, answers, record  # noqa: E402


def train(model, data, out, lines, arm, card):
    if arm not in d.NEW:
        raise SystemExit("unknown training arm")
    driver = Driver(model, data, [])
    with holding(out, d.SIZE, [arm], lines) as driver.lock:
        run_tasks.trainings(driver, card, out, lines, [arm])
    print("ALL TRAINED", arm, *lines, time.strftime("%H:%M:%S"), flush=True)


def verify_training_inputs(data, out, jobs, card):
    """Validate training records and adapter files before any of the requested answers are written."""
    needed = {(a.removesuffix("-A"), n) for a, n in jobs if a.removesuffix("-A") in d.NEW}
    for arm, n in sorted(needed):
        trained = tasks.arm(d.SIZE, arm)
        if not done(out / "runs" / d.SIZE / trained / n, card, data / n, trained):
            raise SystemExit(f"{trained}/{n}: missing training record")


def ask(model, data, out, lines, arms, prior, card):
    engine = None
    jobs = [(a, n) for a, n in d.sets() if a in arms and n in lines]
    if not jobs or set(arms) - set(d.ARMS):
        raise SystemExit("no such test combination")
    # Use the same lock as the training for each new arm, even for its A controls.
    protected = sorted({a.removesuffix("-A") for a in arms})
    with holding(out, d.SIZE, protected, lines):
        verify_training_inputs(data, out, jobs, card)
        for a, n in jobs:
            qs, about = d.questions(data / n, a), d.record(card, out, a, n)
            target = tasks.folder_of(out, d.SIZE, a, n)
            if not d.flaws(out, about, qs):
                print("VERIFIED", a, n, flush=True)
                continue
            if (target / "about.json").exists():
                raise SystemExit(f"{a}/{n}: inconsistent existing record")
            if engine is None:
                engine = an_engine(d.SIZE, model)
                import engine_torch
                if engine_torch.shared.MAX_NEW != tasks.LONGEST:
                    raise SystemExit("unregistered generation length")
            begin = time.perf_counter()
            if ({k: prompts.list_id(v) for k, v in qs.items()} != about["questions"]
                    or {k: prompts.list_id(v, engine.chat.ids) for k, v in qs.items()} != about["tokens"]):
                raise SystemExit(f"{a}, {n}: changed questions or tokens")
            if about["adapter"]:
                trained = out / "runs" / d.SIZE / tasks.arm(d.SIZE, a.removesuffix("-A"))
                path = prior / a if a in card["adapters"] else trained
                ready(engine, path / n / tasks.ADAPTER, about["adapter"], about["scale"])
            else:
                engine.set_scale(0.0)
            for k, tests in qs.items():
                answers(engine, tests, target / f"{k}.jsonl")
            record(target, "about.json", about, qs)
            stop(d.flaws(out, about, qs))
            print("ANSWERED", a, n, sum(map(len, qs.values())), "answers in",
                  round(time.perf_counter() - begin, 1), "s", time.strftime("%H:%M:%S"), flush=True)
    print("ALL DONE", *arms, time.strftime("%H:%M:%S"), flush=True)


def main(args):
    if not args or len(args) != {"train": 6, "ask": 7}.get(args[0]):
        raise SystemExit(__doc__)
    what, model, data, out, some, arm, *more = args
    model, data, out = (Path(p).resolve() for p in (model, data, out))
    card = d.the_card(data)
    as_registered(card, model)
    lines = lines_of(card, some)
    if not lines or len(lines) != len(set(lines)):
        raise SystemExit("expected distinct lines")
    if what == "train":
        train(model, data, out, lines, arm, card)
    else:
        ask(model, data, out, lines, arm.split(","), Path(more[0]).resolve(), card)


if __name__ == "__main__":
    end_on_signals()
    main(sys.argv[1:])
