"""E21 on a rented card: trains the new arms and asks every way. NVIDIA, PyTorch, Linux. It never prints an answer or a share.

THE TRIAL, step 2 of the card. DATA is any folder:

    for s in build build_cure build_guard build_prompts build_forms; do python -m slad.$s DATA 101; done
    python -m slad.forms register 3B:101 DATA TOKENIZER_DIR > trial-3B.json                   the same for 1.5B
    python slad/run_forms.py train trial-3B.json MODEL_DIR WORK TRIAL_OUT 101 far             one training for memory and time. It is asked nothing but the usual tests, and these are not looked at

THE REGISTRATION, step 3, with lines 1 to 12 in DATA, built as above:

    python -m slad.forms register SIZE DATA TOKENIZER_DIR > cards/E21-SIZE.json               SIZE is 3B or 1.5B

THE RUN, step 4: the older ways answer first, then the new arms are trained, then they answer.

    python slad/run_forms.py run cards/E21-3B.json MODEL_DIR WORK OUT LINES many=DIR mix=DIR  LINES for example 1-6. With ways=near,far at the end only these ways are trained and asked, and only the older adapters among them need a DIR

DIR has the older adapters of this size as DIR/line-001/adapter-648.safetensors: many is fixed-many (3B) or guard-many (1.5B) of E17, mix is arm mix of E05.
Several processes may have the same WORK and OUT at the same time, for other sizes, lines or ways. Every size builds its lines in a folder of its own, WORK/SIZE, and every line of a way has a lock. So nothing can be made twice at a time.
Results: OUT/runs/SIZE/ARM/line-001 (trainings, ARM for example fixed-near) and OUT/answers/SIZE/WAY/line-001 (answers; the untrained model has no lines, and "again" is "many" of line 1 with the lists that it has answered in E17 and E19). What is finished and whole is skipped, so the same command goes on after an interruption.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import forms, prompts, run_kinds, run_prompts, shared  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_gaps import alone, holding, ready, there  # noqa: E402
from slad.run_lines import done  # noqa: E402
from slad.run_prompts import as_registered, load  # noqa: E402


def lines_of(card, some):
    lines = parse_lines(some)
    if odd := set(lines) - set(prompts.names(card)):
        raise SystemExit(f"not in the card: {', '.join(sorted(odd))}")
    return lines


def built(driver, card, lines):
    """The lines as registered. What is not there yet is built, by one process at a time."""
    with alone(driver.work):
        if left := [n for n in lines if not there(driver.work / n, card["data"][n])]:
            for step in forms.BUILT:
                driver.build(step, left)
        if odd := [n for n in lines if not there(driver.work / n, card["data"][n])]:
            raise SystemExit(f"not the registered lines: {', '.join(odd)}")


def trainings(driver, card, out, lines, ways):
    """In every arm the first training is compared with the registration before the next ones begin, the others when their process has ended."""
    (starter,), runs, size = card["starter"], out / "runs" / card["size"], card["size"]
    for arm in (forms.arm(size, w) for w in ways):
        finished = lambda n: done(runs / arm / n, card, driver.work / n, arm)
        for part in (lines[:1], lines[1:]):
            if left := [n for n in part if not finished(n)]:
                run_prompts.engine_run(driver, starter, card["settings"], arm, runs / arm, left)
            if missing := [n for n in left if not finished(n)]:
                raise SystemExit(f"{arm}: {', '.join(missing)} left no result")
            if part:
                print("TRAINED", size, arm, ", ".join(part), time.strftime("%H:%M:%S"), flush=True)


def train(card, model, work, out, some, *ways):
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    size, lines, d = card["size"], lines_of(card, some), Driver(model, work / card["size"], [])
    if odd := set(ways) - set(forms.NEW):
        raise SystemExit(f"not trained here: {', '.join(sorted(odd))}")
    as_registered(card, model)
    ways = [w for w in forms.NEW if w in ways or not ways]
    with holding(out, size, ways, lines) as d.lock:
        built(d, card, lines)
        trainings(d, card, out, lines, ways)
    print("ALL TRAINED", size, *ways, *lines, flush=True)


# ---------------- asking

def an_engine(model, card):
    """The engine, and what the records say about it."""
    import engine_torch
    s = card["settings"]
    engine = engine_torch.Engine(model, s["rank"], s["scale"])
    return engine, engine_torch.shared, run_kinds.who(engine, model, s["rank"], s["scale"], forms.BATCH) | {"code": shared.code_id("torch", *forms.PROGRAMS)}


def places_of(card, out, given):
    """The ways that are wanted, and way -> the folder with one folder per line in which its adapters are."""
    old = dict(x.split("=", 1) for x in given)
    ways = old.pop("ways").split(",") if "ways" in old else list(forms.ASKED)
    if odd := set(ways) - set(forms.ASKED):
        raise SystemExit(f"not a way that is asked here: {', '.join(sorted(odd))}")
    needed = {forms.ADAPTER_OF.get(w, w) for w in ways} & set(card["adapters"])
    if missing := sorted(needed - set(old)):
        raise SystemExit(f"{card['size']} needs {' '.join(f'{w}=DIR' for w in missing)}")
    return ways, {**{w: pathlib.Path(p).resolve() for w, p in old.items()}, **{w: out / "runs" / card["size"] / forms.arm(card["size"], w) for w in forms.NEW}}


def ask(card, model, data, out, some, which, *given):
    """All questions for these lines: "old" for what exists already, "new" for the adapters that were trained here. Is started by "run", with a process of its own, so that the memory is free again for the trainings."""
    card, model, data, out = load(card), *(pathlib.Path(x).resolve() for x in (model, data, out))
    size, lines, (ways, where) = card["size"], lines_of(card, some), places_of(card, out, given)
    left = [(w, n, sha) for w, n in forms.sets() if w in ways and (w in forms.NEW) == (which == "new") and (n or forms.names()[0]) in lines and forms.flaws(out, card, w, n, sha := forms.adapter_of(out, card, w, n), {k: [t["id"] for t in v] for k, v in forms.lists_of(size, data, w, n).items()})]
    if not left:
        return
    engine, inner, here = an_engine(model, card)
    if odd := [k for k, v in forms.asking(card).items() if here.get(k) != v]:
        raise SystemExit(f"not as registered: {', '.join(odd)}")
    for w, n, sha in left:
        lists, target, start = forms.lists_of(size, data, w, n), forms.folder_of(out, size, w, n), time.perf_counter()
        if ({k: prompts.list_id(v) for k, v in lists.items()}, {k: prompts.list_id(v, engine.chat.ids) for k, v in lists.items()}) != forms.registered_lists(card, w, n):
            raise SystemExit(f"{w}, {n}: not the registered questions")
        if sha:
            ready(engine, where[forms.ADAPTER_OF.get(w, w)] / n / forms.ADAPTER, sha, card["settings"]["scale"])
        else:
            engine.set_scale(0.0)
        for k, tests in lists.items():
            inner.MAX_NEW = forms.LONGEST[k]                    # the engine reads the limit from its own copy of shared.py
            texts, counts, _ = engine.answer([engine.chat.ids(t["messages"]) for t in tests], batch=forms.BATCH)
            target.mkdir(parents=True, exist_ok=True)
            shared.write_rows(target / f"{k}.jsonl", [{"id": t["id"], "text": x, "tokens": c} for t, x, c in zip(tests, texts, counts, strict=True)])
        shared.write(target / "about.json", json.dumps({**forms.made(card, w, n, sha), "sha256": {k: shared.fingerprint(target / f"{k}.jsonl") for k in lists}}) + "\n")
        if wrong := forms.flaws(out, card, w, n, sha, {k: [t["id"] for t in v] for k, v in lists.items()}):
            raise SystemExit("\n".join(wrong))
        print("ANSWERED", size, w, n or "", f"{sum(map(len, lists.values()))} answers in {time.perf_counter() - start:.0f} s", time.strftime("%H:%M:%S"), flush=True)


def run(path, model, work, out, some, *given):
    path, model, work, out = (pathlib.Path(x).resolve() for x in (path, model, work, out))
    card = load(path)
    if not card["programs"]:
        raise SystemExit("this is the registration of the trial")
    as_registered(card, model)
    size, lines, (ways, where) = card["size"], lines_of(card, some), places_of(card, out, given)
    if missing := [f"{w} {n}" for w, x in card["adapters"].items() if w in where for n in lines if n in x and (not (at := where[w] / n / forms.ADAPTER).is_file() or shared.fingerprint(at) != x[n])]:
        raise SystemExit(f"not the registered adapters: {', '.join(missing)}")
    d = Driver(model, work / size, [])
    asks = lambda which: d.run(pathlib.Path(__file__).resolve(), "ask", path, model, d.work, out, ",".join(n[-3:] for n in lines), which, f"ways={','.join(ways)}", *(f"{w}={where[w]}" for w in card["adapters"] if w in where))
    with holding(out, size, ways, lines) as d.lock:
        built(d, card, lines)
        asks("old")
        trainings(d, card, out, lines, [w for w in forms.NEW if w in ways])
        asks("new")
    print("ALL DONE", size, *lines, time.strftime("%H:%M:%S"), flush=True)


COMMANDS = {"train": (train, 5, 7), "run": (run, 5, 8), "ask": (ask, 7, 9)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
