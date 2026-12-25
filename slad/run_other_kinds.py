"""E24 on a rented card: asks finished adapters. NVIDIA, PyTorch, Linux. Nothing is trained, and it never prints an answer or a share.

THE CHOICE OF THE WORDINGS, step 2 of the card. DATA holds line-101 of slad.build:

    python slad/run_other_kinds.py choice SIZE MODEL_DIR DATA OUT                       SIZE is 3B or 1.5B. The untrained model only. Writes OUT/SIZE/choice.jsonl

THE RUN, step 4, after the registration. DATA holds the lines 1 to 12 as registered:

    python slad/run_other_kinds.py run SIZE MODEL_DIR DATA OUT LINES near=DIR use=DIR say=DIR mix=DIR       LINES for example 1-12. With arms=near,untrained at the end only these arms are asked, and only their adapters need a DIR

DIR has the adapters of this size as DIR/line-001/adapter-648.safetensors: near is fixed-near (3B) or guard-near (1.5B) of E21, use and say are those of E23, mix is arm mix of E05.
Results: OUT/SIZE/ARM/line-001/LIST.jsonl with a record, about.json. "near-again" and "say-again" are these adapters of line 1 with the list of E22 that they have answered before. What is whole is not asked again.
"""
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import other_kinds, uses  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_gaps import holding, ready  # noqa: E402
from slad.run_uses import an_engine, answers, record  # noqa: E402


def choice(size, model, data, out):
    model, data, out = (pathlib.Path(x).resolve() for x in (model, data, out))
    engine, tests = an_engine(size, model), other_kinds.choice_list(data)
    engine.set_scale(0.0)
    answers(engine, tests, out / size / "choice.jsonl")
    record(out / size, other_kinds.CHOICE_RECORD, other_kinds.made_choice(size, data) | {"tokens": {"choice": other_kinds.prompts.list_id(tests, engine.chat.ids)}, "code": other_kinds.code()}, ("choice",))
    print("ANSWERED", size, "choice", len(tests), "answers", time.strftime("%H:%M:%S"), flush=True)


def run(size, model, data, out, some, *given):
    model, data, out = (pathlib.Path(x).resolve() for x in (model, data, out))
    card, places = other_kinds.the_card(), dict(x.split("=", 1) for x in given)
    arms = places.pop("arms").split(",") if "arms" in places else list(other_kinds.ASKED)
    lines = [f"line-{n:03d}" if isinstance(n, int) else n for n in parse_lines(some)]
    if odd := (set(arms) - set(other_kinds.ASKED)) | (set(lines) - set(other_kinds.names())):
        raise SystemExit(f"not in the card: {', '.join(sorted(odd))}")
    if missing := sorted({other_kinds.AGAIN.get(a, a) for a in arms if a != other_kinds.UNTRAINED} - set(places)):
        raise SystemExit(f"{size} needs {' '.join(f'{a}=DIR' for a in missing)}")
    if card["code"] != other_kinds.code():
        raise SystemExit("not the registered programs")
    other_kinds.stop(uses.lines_ok(data, card["data"]))
    with holding(out, size, arms, lines):
        left = [(a, n) for a, n in other_kinds.sets() if a in arms and n in lines and other_kinds.flaws(out, card, size, a, n)]
        if left:
            engine = an_engine(size, model)
        for a, n in left:
            start, lists, target, about = time.perf_counter(), other_kinds.lists_of(size, data, a, n), other_kinds.folder_of(out, size, a, n), other_kinds.made(card, size, a, n)
            if ({k: other_kinds.prompts.list_id(v) for k, v in lists.items()}, {k: other_kinds.prompts.list_id(v, engine.chat.ids) for k, v in lists.items()}) != (about["questions"], about["tokens"]):
                raise SystemExit(f"{a}, {n}: not the registered questions")
            if about["adapter"]:
                ready(engine, pathlib.Path(places[other_kinds.AGAIN.get(a, a)]).resolve() / n / other_kinds.ADAPTER, about["adapter"], uses.asking(size)["scale"])
            else:
                engine.set_scale(0.0)
            for k, tests in lists.items():
                answers(engine, tests, target / f"{k}.jsonl")
            record(target, "about.json", about, lists)
            other_kinds.stop(other_kinds.flaws(out, card, size, a, n, {k: [t["id"] for t in v] for k, v in lists.items()}))
            print("ANSWERED", size, a, n, f"{sum(map(len, lists.values()))} answers in {time.perf_counter() - start:.0f} s", time.strftime("%H:%M:%S"), flush=True)
    print("ALL DONE", size, *arms, time.strftime("%H:%M:%S"), flush=True)


COMMANDS = {"choice": (choice, 4, 4), "run": (run, 6, 10)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
