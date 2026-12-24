"""E19 on a rented card: asks the untrained model and the finished adapters. NVIDIA, PyTorch, Linux. No training. It never prints an answer or a share.

THE CHOICE OF THE ORDERS, step 2 of the card, untrained model only. SIZE is 3B or 1.5B:

    python slad/run_orders.py choose MODEL_DIR SIZE OUT                                       writes OUT/SIZE/choice.jsonl and choice.about.json. Then "python -m slad.orders choose OUT" says which orders are used

THE RUN, step 4, after the registration:

    python slad/run_orders.py run cards/E19.json SIZE MODEL_DIR WORK OLD NEW OUT LINES        LINES for example 1-12

OLD has the adapters of the older trainings as OLD/1.5B/guard/line-001/adapter-648.safetensors and OLD/3B/fixed/line-001/..., NEW those of E17 as NEW/guard-many/line-001/adapter-648.safetensors and NEW/fixed-many/line-001/...
The lines are taken from WORK/SIZE/line-001 if they are there, and built there if not. The untrained model has no lines: it is asked by the process that has line 1.
Writes OUT/SIZE/untrained and OUT/SIZE/WAY/line-001, each with general.jsonl, facts.jsonl and about.json, which says with what they were made. What is finished and whole is skipped, so the same command goes on after an interruption.
Several processes may have the same WORK and OUT at the same time, for other sizes or other lines. Every set of answers has a lock, OUT/locks/SIZE/WAY/line-001, so the same set cannot be made twice at a time.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import build, orders, prompts, run_kinds, shared  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402
from slad.polite import end_on_signals, locked  # noqa: E402

ADAPTER = f"adapter-{orders.STEP}.safetensors"


def an_engine(model, wanted):
    """The engine with answers of up to 128 tokens, and what the records say about it. wanted: the settings that it must have."""
    import engine_torch
    engine_torch.shared.MAX_NEW = orders.LONGEST        # the engine reads the limit from its own copy of this module, which is not slad.shared
    engine = engine_torch.Engine(model, wanted["rank"], wanted["scale"])
    here = {**run_kinds.who(engine, model, wanted["rank"], wanted["scale"], orders.BATCH), "longest": engine_torch.shared.MAX_NEW}
    if odd := [k for k, v in wanted.items() if here.get(k) != v]:
        raise SystemExit(f"not as registered: {', '.join(odd)}")
    return engine


def written(engine, tests, path):
    """All questions of a list in one call."""
    texts, counts, _ = engine.answer([engine.chat.ids(t["messages"]) for t in tests], batch=orders.BATCH)
    path.parent.mkdir(parents=True, exist_ok=True)
    shared.write_rows(path, [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])


def tokens_of(engine, lists):
    return {k: prompts.list_id(v, engine.chat.ids) for k, v in lists.items()}


def lock_of(out, size, way, name=None):
    folder = out / "locks" / size / way / (name or "")
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def choose(model, size, out):
    model, out = (pathlib.Path(x).resolve() for x in (model, out))
    with locked(lock_of(out, size, "choice")):
        if not orders.flaws_choice(out, size):
            print("ANSWERED before", size, "choice", flush=True)
            return
        engine, lists, start = an_engine(model, orders.asking(size)), {"choice": orders.choice_list()}, time.perf_counter()
        engine.set_scale(0.0)
        written(engine, lists["choice"], path := out / size / "choice.jsonl")
        shared.write(out / size / orders.CHOICE_RECORD, json.dumps({**orders.made_choice(size), "tokens": tokens_of(engine, lists), "code": shared.code_id("torch", *orders.PROGRAMS), "sha256": {"choice": shared.fingerprint(path)}}) + "\n")
        if wrong := orders.flaws_choice(out, size):
            raise SystemExit("\n".join(wrong))
    print("ANSWERED", size, "choice,", len(lists["choice"]), f"answers in {time.perf_counter() - start:.0f} s", flush=True)


def there(work, card, name):
    """A line as registered. It is built if it is not there. A folder with other files is left alone and stops the program."""
    if not (work / name).exists():
        build.build(int(name[-3:]), work)
    if odd := [f for f in orders.FILES if not (work / name / f).is_file() or shared.fingerprint(work / name / f) != card["data"][name][f]]:
        raise SystemExit(f"{name}: not the registered line: {', '.join(odd)}")


def run(path, size, model, work, old, new, out, some):
    path, model, work, old, new, out = (pathlib.Path(x).resolve() for x in (path, model, work, old, new, out))
    card, lines, work = orders.the_card(path), parse_lines(some), work / size
    if card["code"] != shared.code_id("torch", *orders.PROGRAMS):
        raise SystemExit("these are not the registered programs")
    if odd := set(lines) - set(orders.names()):
        raise SystemExit(f"not in the card: {', '.join(sorted(odd))}")
    first = orders.names()[0]
    mine = [(w, n) for w, n in orders.sets() if n in lines or n is None and first in lines]
    adapter = {(w, n): (old / size if w == orders.ONE else new) / orders.ARMS[size][w] / n / ADAPTER for w, n in mine if n}
    if missing := [f"{w}, {n}" for (w, n), f in adapter.items() if not f.is_file() or shared.fingerprint(f) != card["adapters"][size][w][n]]:
        raise SystemExit(f"not the registered adapters: {'; '.join(missing)}")
    with locked(*(lock_of(out, size, w, n) for w, n in mine)):
        for n in lines:
            there(work, card, n)
        left = [(w, n) for w, n in mine if orders.flaws(out, card, size, w, n)]
        engine = an_engine(model, card["settings"][size]) if left else None
        for w, n in left:
            lists, target, start = orders.lists_of(work, w, n, card["orders"]), orders.folder_of(out, size, w, n), time.perf_counter()
            if ({k: prompts.list_id(v) for k, v in lists.items()}, tokens_of(engine, lists)) != (card["questions"][n or w], card["tokens"][size][n or w]):
                raise SystemExit(f"{n or w}: not the registered questions")
            if n:
                engine.load_adapter(adapter[w, n])
            engine.set_scale(card["settings"][size]["scale"] if n else 0.0)
            for k in orders.KINDS:
                written(engine, lists[k], target / f"{k}.jsonl")
            shared.write(target / "about.json", json.dumps({**orders.made(card, size, w, n), "sha256": {k: shared.fingerprint(target / f"{k}.jsonl") for k in orders.KINDS}}) + "\n")
            if wrong := orders.flaws(out, card, size, w, n, {k: [t["id"] for t in v] for k, v in lists.items()}):
                raise SystemExit("\n".join(wrong))
            print("ANSWERED", size, w, n or "", f"{sum(map(len, lists.values()))} answers in {time.perf_counter() - start:.0f} s", time.strftime("%H:%M:%S"), flush=True)
    print("ALL DONE", size, *lines, flush=True)


COMMANDS = {"choose": (choose, 3), "run": (run, 8)}

if __name__ == "__main__":
    what, many = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0))
    if not what or len(sys.argv) - 2 != many or sys.argv[3] not in orders.SIZES:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
