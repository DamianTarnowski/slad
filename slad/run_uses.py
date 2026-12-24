"""E22 on a rented card: asks finished adapters. NVIDIA, PyTorch, Linux. Nothing is trained, and it never prints an answer or a share.

THE CHOICE OF THE WORDINGS, step 2 of the card. DATA holds line-101 of slad.build:

    python slad/run_uses.py choice SIZE MODEL_DIR DATA OUT                                    SIZE is 3B or 1.5B. The untrained model only. Writes OUT/SIZE/choice.jsonl

THE RUN, step 4, after the registration. DATA holds the lines 1 to 12 as registered:

    python slad/run_uses.py run SIZE MODEL_DIR DATA OUT LINES near=DIR many=DIR mix=DIR       LINES for example 1-12. With arms=near,untrained at the end only these arms are asked, and only their adapters need a DIR

DIR has the adapters of this size as DIR/line-001/adapter-648.safetensors: near is fixed-near (3B) or guard-near (1.5B) of E21, many is fixed-many or guard-many of E17, mix is arm mix of E05.
Results: OUT/SIZE/ARM/line-001/LIST.jsonl with a record, about.json. "again" is near of line 1 with the list of facts that it has answered in E21. What is whole is not asked again.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import run_kinds, shared, uses  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_gaps import holding, ready  # noqa: E402


def an_engine(size, model):
    """The engine, after a look at whether machine, model and programs are those of the card."""
    import engine_torch
    wanted = uses.asking(size)
    engine_torch.shared.MAX_NEW = uses.LONGEST              # the engine reads the limit from its own copy of shared.py
    engine = engine_torch.Engine(model, wanted["rank"], wanted["scale"])
    here = run_kinds.who(engine, model, wanted["rank"], wanted["scale"], uses.BATCH)
    if odd := [k for k, v in wanted.items() if k != "longest" and here.get(k) != v]:
        raise SystemExit(f"not as registered: {', '.join(odd)}")
    return engine


def answers(engine, tests, path):
    """All questions of a list in one call."""
    texts, counts, _ = engine.answer([engine.chat.ids(t["messages"]) for t in tests], batch=uses.BATCH)
    path.parent.mkdir(parents=True, exist_ok=True)
    shared.write_rows(path, [{"id": t["id"], "text": x, "tokens": c} for t, x, c in zip(tests, texts, counts, strict=True)])


def record(target, name, about, lists):
    shared.write(target / name, json.dumps({**about, "sha256": {k: shared.fingerprint(target / f"{k}.jsonl") for k in lists}}) + "\n")


def choice(size, model, data, out):
    model, data, out = (pathlib.Path(x).resolve() for x in (model, data, out))
    engine, tests = an_engine(size, model), uses.choice_list(data)
    engine.set_scale(0.0)
    answers(engine, tests, out / size / "choice.jsonl")
    record(out / size, uses.CHOICE_RECORD, uses.made_choice(size, data) | {"tokens": {"choice": uses.prompts.list_id(tests, engine.chat.ids)}, "code": uses.code()}, ("choice",))
    print("ANSWERED", size, "choice", len(tests), "answers", time.strftime("%H:%M:%S"), flush=True)


def run(size, model, data, out, some, *given):
    model, data, out = (pathlib.Path(x).resolve() for x in (model, data, out))
    card, places = uses.the_card(), dict(x.split("=", 1) for x in given)
    arms = places.pop("arms").split(",") if "arms" in places else list(uses.ASKED)
    lines = [f"line-{n:03d}" if isinstance(n, int) else n for n in parse_lines(some)]
    if odd := (set(arms) - set(uses.ASKED)) | (set(lines) - set(uses.names())):
        raise SystemExit(f"not in the card: {', '.join(sorted(odd))}")
    if missing := sorted({uses.ADAPTER_OF.get(a, a) for a in arms if a != uses.UNTRAINED} - set(places)):
        raise SystemExit(f"{size} needs {' '.join(f'{a}=DIR' for a in missing)}")
    if card["code"] != uses.code():
        raise SystemExit("not the registered programs")
    uses.stop(uses.lines_ok(data, card["data"]))
    with holding(out, size, arms, lines):
        left = [(a, n) for a, n in uses.sets() if a in arms and n in lines and uses.flaws(out, card, size, a, n)]
        if left:
            engine = an_engine(size, model)
        for a, n in left:
            start, lists, target, about = time.perf_counter(), uses.lists_of(size, data, a, n), uses.folder_of(out, size, a, n), uses.made(card, size, a, n)
            if ({k: uses.prompts.list_id(v) for k, v in lists.items()}, {k: uses.prompts.list_id(v, engine.chat.ids) for k, v in lists.items()}) != (about["questions"], about["tokens"]):
                raise SystemExit(f"{a}, {n}: not the registered questions")
            if about["adapter"]:
                ready(engine, pathlib.Path(places[uses.ADAPTER_OF.get(a, a)]).resolve() / n / uses.ADAPTER, about["adapter"], uses.asking(size)["scale"])
            else:
                engine.set_scale(0.0)
            for k, tests in lists.items():
                engine_limit(k)
                answers(engine, tests, target / f"{k}.jsonl")
            record(target, "about.json", about, lists)
            uses.stop(uses.flaws(out, card, size, a, n, {k: [t["id"] for t in v] for k, v in lists.items()}))
            print("ANSWERED", size, a, n, f"{sum(map(len, lists.values()))} answers in {time.perf_counter() - start:.0f} s", time.strftime("%H:%M:%S"), flush=True)
    print("ALL DONE", size, *arms, time.strftime("%H:%M:%S"), flush=True)


def engine_limit(what):
    """E21's list of facts had answers of up to 128 tokens, everything of this card has 64."""
    import engine_torch
    engine_torch.shared.MAX_NEW = uses.LONGEST_AGAIN if what == uses.FACTS else uses.LONGEST


COMMANDS = {"choice": (choice, 4, 4), "run": (run, 6, 9)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
