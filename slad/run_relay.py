"""E30, A40. Complete Direct everywhere before the second command group.

    python slad/run_relay.py direct SIZE MODEL DATA OUT LINES ADAPTERS [ARMS]
    python -m slad.relay machine DATA OUT
    python slad/run_relay.py rest SIZE MODEL DATA OUT LINES ADAPTERS [ARMS]
    python -m slad.relay tokens DATA OUT TOKENIZER

Use the E27 layout of ADAPTERS (match, when, mix). LINES accepts 1-12 or
comma-separated subsets. Optional ARMS is comma-separated. No text is printed.
"""
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from slad import relay_data as d, tasks  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_gaps import holding, ready  # noqa: E402
from slad.run_uses import an_engine, answers, record  # noqa: E402


def ask_more(engine, card, data, out, s, a, n, qs):
    """The two independent Name calls are the only source of generated inputs."""
    folder = out/s/a/n
    for k in d.NAMES:
        answers(engine, qs[k], folder / (k + ".jsonl"))
    extra = d.dependent(data/n, a, qs, d.replies(folder))
    more = {k: qs[k] for k in d.STATIC if k not in d.DIRECT} | extra
    meta = d.target(card, s, a, n, more, d.digests(extra, engine.chat.ids))
    for k, questions in more.items():
        if k not in d.NAMES:
            answers(engine, questions, folder / (k + ".jsonl"))
    record(folder, "about.json", meta, more)
    d.check_more(card, data, out, s, a, n, qs, engine.chat.ids)


def run(phase, size, model, data, out, lines, adapters, arms):
    card = d.the_card(data)
    if (phase not in ("direct", "rest") or size not in d.SIZES or not lines
            or set(lines) - set(tasks.names()) or not arms or set(arms) - set(d.ARMS)
            or len(lines) != len(set(lines)) or len(arms) != len(set(arms))):
        raise SystemExit("unregistered phase, size, lines or arms")
    chosen = [(a, n) for a, n in d.sets() if a in arms and n in lines]
    d.require(chosen, "no such arm and line")
    if phase == "rest":
        d.machine(data, out, card)
        print("DIRECT VERIFIED", flush=True)
    words = d.words()
    engine = None
    with holding(out, size, arms, lines):
        for a, n in chosen:
            folder, qs = out/size/a/n, d.questions(data/n, a, words)
            direct = {k: qs[k] for k in d.DIRECT}
            meta = d.target(card, size, a, n, direct)
            if engine is None:
                engine = an_engine(size, model)
                import engine_torch
                d.require(engine_torch.shared.MAX_NEW == 64, "unregistered answer length")
            d.static_check(card, size, a, n, qs, engine.chat.ids)
            if phase == "direct" and (folder / "direct.json").is_file():
                d.read(folder, "direct.json", meta, direct)
                print("VERIFIED", phase, size, a, n, flush=True)
                continue
            if phase == "rest" and (folder / "about.json").is_file():
                d.check_more(card, data, out, size, a, n, qs, engine.chat.ids)
                print("VERIFIED", phase, size, a, n, flush=True)
                continue
            if meta["adapter"]:
                ready(engine, adapters / d.e27.ADAPTER[a] / n / tasks.ADAPTER, meta["adapter"], meta["scale"])
            else:
                engine.set_scale(0.0)
            start = time.perf_counter()
            if phase == "direct":
                d.require(not (folder / "about.json").exists(), "dependent answers without a Direct record")
                for k, questions in direct.items():
                    answers(engine, questions, folder / (k + ".jsonl"))
                record(folder, "direct.json", meta, direct)
                d.read(folder, "direct.json", meta, direct)
            else:
                ask_more(engine, card, data, out, size, a, n, qs)
            print("ANSWERED", phase, size, a, n, 144 if phase == "direct" else 624, "in",
                  round(time.perf_counter()-start, 1), "s", time.strftime("%H:%M:%S"), flush=True)
    print("ALL DONE", phase, size, *arms, time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    if len(sys.argv) not in (8, 9):
        raise SystemExit(__doc__)
    end_on_signals()
    _, what, size, model, data, out, lines, adapters, *some = sys.argv
    run(what, size, Path(model).resolve(), Path(data).resolve(), Path(out).resolve(),
        parse_lines(lines), Path(adapters).resolve(), some[0].split(",") if some else list(d.ARMS))
