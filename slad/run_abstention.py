"""E29. First ask the archived E20 gaps adapters. No new training before the gate.

    python slad/run_abstention.py replay MODEL DATA OUT 1-12 GAPS
    python -m slad.abstention machine DATA OUT
    python slad/run_abstention.py train MODEL DATA OUT 1-12 related
    python slad/run_abstention.py train MODEL DATA OUT 1-12 unrelated
    python slad/run_abstention.py ask MODEL DATA OUT 1-12 related
    python slad/run_abstention.py ask MODEL DATA OUT 1-12 unrelated

GAPS has line-001/adapter-648.safetensors etc. The two training commands can
run together on one A40. Finish the replay check first. Never prints answers.
"""
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from slad import abstention_data as d, gaps, prompts, run_gaps, run_tasks, shared, tasks  # noqa: E402
from slad.build_abstention import need  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.kinds import stop  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_lines import done  # noqa: E402
from slad.run_prompts import as_registered  # noqa: E402


def ask(model, data, out, lines, arm, where, card):
    if arm in d.NEW:
        trained = tasks.arm(d.SIZE, arm)
        for n in lines:
            need(done(where / n, card, data / n, trained), f"missing training for {arm}/{n}")
    engine = None
    for n in lines:
        tests, about = gaps.questions(data / n), d.record(card, out, arm, n)
        target = gaps.folder_of(out, d.SIZE, arm, n)
        if not d.flaws(out, about, tests):
            print("VERIFIED", arm, n, flush=True)
            continue
        need(not (target / "about.json").exists(), f"{arm}/{n}: inconsistent existing record")
        if engine is None:
            engine, live = run_gaps.an_engine(model, card)
            old = gaps.asking(gaps.the_card(d.SIZE))
            stop([f"live engine differs from E20 on {k}" for k, v in old.items() if live.get(k) != v])
        need((prompts.list_id(tests), prompts.list_id(tests, engine.chat.ids)) ==
             (about["questions"], about["tokens"]), f"{n}: changed questions or tokens")
        begin = time.perf_counter()
        run_gaps.ready(engine, where / n / tasks.ADAPTER, about["adapter"], about["scale"])
        answers = target / "answers.jsonl"
        run_gaps.answered(engine, tests, answers)
        info = {**about, "sha256": {"answers": shared.fingerprint(answers)}}
        shared.write(target / "about.json", json.dumps(info) + "\n")
        stop(d.flaws(out, about, tests))
        print("ANSWERED", arm, n, len(tests), "in", round(time.perf_counter()-begin, 1),
              "s", time.strftime("%H:%M:%S"), flush=True)
    print("ALL DONE", arm, time.strftime("%H:%M:%S"), flush=True)


def main(args):
    if len(args) != 6 or args[0] not in ("train", "ask", "replay"):
        raise SystemExit(__doc__)
    what, model, data, out, some, which = args
    model, data, out = (Path(p).resolve() for p in (model, data, out))
    card = d.the_card(data)
    as_registered(card, model)
    lines = run_gaps.lines_of(card, some)
    need(lines and len(lines) == len(set(lines)), "expected distinct lines")
    arm = d.BASE if what == "replay" else which
    if what != "replay":
        need(arm in d.NEW, "unknown arm")
        d.machine(card, data, out)
        print("REPLAY VERIFIED", time.strftime("%H:%M:%S"), flush=True)
    with run_gaps.holding(out, d.SIZE, [arm], lines) as lock:
        if what == "train":
            driver = Driver(model, data, [])
            driver.lock = lock
            run_tasks.trainings(driver, card, out, lines, [arm])
            print("ALL TRAINED", arm, time.strftime("%H:%M:%S"), flush=True)
        else:
            where = Path(which).resolve() if arm == d.BASE else out / "runs" / d.SIZE / tasks.arm(d.SIZE, arm)
            ask(model, data, out, lines, arm, where, card)


if __name__ == "__main__":
    end_on_signals()
    main(sys.argv[1:])
