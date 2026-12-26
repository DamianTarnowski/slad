"""E32. Run in two stages on a single A40.

    python slad/run_note.py replay MODEL DATA OUT LINES ADAPTERS [ARMS]
    python -m slad.note machine DATA OUT
    python slad/run_note.py rest MODEL DATA OUT LINES ADAPTERS [ARMS]

ADAPTERS has owner, across, match and changing with line-001 etc. LINES is
1-12 or a comma-separated subset. ARMS is a comma-separated list. No answer
or score is printed here. Records are verified before resuming.
"""
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from slad import note_data as d, tasks  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_gaps import holding, ready  # noqa: E402
from slad.run_uses import an_engine, answers, record  # noqa: E402


def run(phase, model, data, out, lines, adapters, arms):
    card = d.the_card(data)
    if (phase not in ("replay", "rest") or not lines or set(lines) - set(tasks.names())
            or not arms or set(arms) - set(d.ARMS) or len(arms) != len(set(arms))
            or len(lines) != len(set(lines))):
        raise SystemExit("unregistered phase, lines or arms")
    jobs = [(a,n) for a,n in d.jobs() if a in arms and n in lines]
    d.require(jobs, "no such arm and line")
    if phase == "rest":
        d.machine(card,data,out)
        print("REPEAT VERIFIED", flush=True)
    file, keys = ("replay.json",d.REPEAT) if phase == "replay" else ("about.json",d.NOTES)
    with holding(out, d.SIZE, arms, lines):
        engine = an_engine(d.SIZE, model)
        import engine_torch
        d.require(engine_torch.shared.MAX_NEW == 64, "unregistered answer length")
        checked = d.preflight(card, data, adapters, engine.chat.ids)
        print("VERIFIED", checked, "lists and 39 adapters before generation", flush=True)
        for a,n in jobs:
            target = out/d.SIZE/a/n
            qs, meta = d.inputs(card,data/n,a,keys,engine.chat.ids)
            if (target/file).is_file():
                d.read(target,file,meta,qs)
                print("VERIFIED", phase, a, n, flush=True)
                continue
            if phase == "replay":
                d.require(not (target/"about.json").exists(), "follow-up answers without replay record")
            if meta["adapter"]:
                ready(engine, adapters/d.ADAPTER[a]/n/tasks.ADAPTER, meta["adapter"], meta["scale"])
            else:
                engine.set_scale(0.0)
            begin = time.perf_counter()
            for k, questions in qs.items():
                answers(engine, questions, target / (k + ".jsonl"))
            record(target, file, meta, qs)
            d.read(target,file,meta,qs)
            print("ANSWERED", phase, a, n, sum(map(len,qs.values())), "answers in",
                  round(time.perf_counter()-begin, 1), "s", time.strftime("%H:%M:%S"), flush=True)
    print("ALL DONE", phase, *arms, time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    if len(sys.argv) not in (7,8):
        raise SystemExit(__doc__)
    end_on_signals()
    _, what, model, data, out, lines, adapters, *some = sys.argv
    run(what, Path(model).resolve(), Path(data).resolve(), Path(out).resolve(),
        parse_lines(lines), Path(adapters).resolve(), some[0].split(",") if some else list(d.ARMS))
