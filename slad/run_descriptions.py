"""Ask the registered E27 questions on an A40. No training. No answers printed.

    python slad/run_descriptions.py SIZE MODEL DATA OUT LINES ADAPTERS [ARMS]

ADAPTERS contains match, when and mix, each with line-001/adapter-648.safetensors etc.
LINES accepts 1-12 or a comma-separated subset. ARMS is a comma-separated subset or
omitted for all. Each complete and verified arm/line is skipped when resuming.
"""
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from slad import description_data as study, prompts, tasks  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402
from slad.kinds import stop  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_gaps import holding, ready  # noqa: E402
from slad.run_uses import an_engine, answers, record  # noqa: E402


def run(size, model, data, out, lines, adapters, arms):
    card = study.the_card(data)
    if size not in study.SIZES or not lines or set(lines) - set(tasks.names()) or not arms or set(arms) - set(study.GROUP):
        raise SystemExit("unregistered size, lines or arms")
    chosen = [(a, n) for a, n in study.sets() if a in arms and n in lines]
    if not chosen:
        raise SystemExit("no such arm/line combination")
    words = json.loads(study.WORDS.read_text(encoding="utf-8"))
    engine = None
    with holding(out, size, arms, lines):
        for a, n in chosen:
            folder, about = out / size / a / n, study.made(card, size, a, n)
            qs = study.questions(data / n, a, words)
            if not study.flaws(folder, about, qs):
                print("VERIFIED", size, a, n, flush=True)
                continue
            if (folder / "about.json").exists():
                raise SystemExit(f"{a}, {n}: an existing record failed verification")
            if engine is None:
                engine = an_engine(size, model)
            start = time.perf_counter()
            for field, encoder in (("questions", lambda m: m), ("tokens", engine.chat.ids)):
                if {k: prompts.list_id(v, encoder) for k, v in qs.items()} != about[field]:
                    raise SystemExit(f"{a}, {n}: not the registered {field}")
            if about["adapter"]:
                ready(engine, adapters / study.ADAPTER[a] / n / tasks.ADAPTER, about["adapter"], about["scale"])
            else:
                engine.set_scale(0.0)
            for k, tests in qs.items():
                answers(engine, tests, folder / f"{k}.jsonl")
            record(folder, "about.json", about, qs)
            stop(study.flaws(folder, about, qs))
            print("ANSWERED", size, a, n, sum(map(len, qs.values())), "answers in",
                  round(time.perf_counter() - start, 1), "s", time.strftime("%H:%M:%S"), flush=True)
    print("ALL DONE", size, *arms, time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    if len(sys.argv) not in (7, 8):
        raise SystemExit(__doc__)
    end_on_signals()
    _, size, model, data, out, lines, adapters, *some = sys.argv
    run(size, Path(model).resolve(), Path(data).resolve(), Path(out).resolve(), parse_lines(lines),
        Path(adapters).resolve(), some[0].split(",") if some else list(study.GROUP))
