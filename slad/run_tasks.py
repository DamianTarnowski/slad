"""E23 on a rented card: trains the new arms and asks every arm. NVIDIA, PyTorch, Linux. It never prints an answer or a share.

THE CHOICE OF THE WORDINGS, step 2 of the card. DATA holds line-101 of slad.build. The untrained models only:

    python slad/run_tasks.py choice SIZE MODEL_DIR DATA OUT                                   SIZE is 3B or 1.5B. Writes OUT/SIZE/choice.jsonl

THE TRIAL AND THE CHECK OF THE TRAINING, step 3. DATA is any folder:

    for s in build build_cure build_guard build_prompts build_forms build_tasks; do python -m slad.$s DATA 101; done
    python -m slad.tasks trial 3B:101 DATA TOKENIZER_DIR > trial-3B.json                      the same for 1.5B
    python slad/run_tasks.py train trial-3B.json MODEL_DIR WORK TRIAL_OUT 101 say             one training for memory and time. It is asked nothing but the usual tests, and these are not looked at
    python slad/run_tasks.py again MODEL_DIR WORK OUT                                         in 1.5B: arm guard-near of line 1 is trained once more and compared with E21

THE RUN, step 5, after the registration (python -m slad.tasks register): the older arms answer first, then the new ones are trained, then they answer.

    python slad/run_tasks.py run cards/E23-3B.json MODEL_DIR WORK OUT LINES near=DIR mix=DIR          LINES for example 1-6. With ways=given,use at the end only these arms are trained and asked, and only the older adapters among them need a DIR

DIR has the older adapters of this size as DIR/line-001/adapter-648.safetensors: near is fixed-near (3B) or guard-near (1.5B) of E21, mix is arm mix of E05.
Several processes may have the same WORK and OUT at the same time, for other sizes, lines or arms. Every size builds its lines in a folder of its own, WORK/SIZE, and every line of an arm has a lock. So nothing can be made twice at a time.
Results: OUT/runs/SIZE/ARM/line-001 (trainings, ARM for example fixed-use) and OUT/answers/SIZE/ARM/line-001 (answers; "again" is near of line 1 with a list that it has answered in E22). What is finished and whole is skipped, so the same command goes on after an interruption.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import forms, gaps, prompts, run_forms, run_kinds, run_prompts, run_uses, selective, shared, tasks  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_forms import lines_of  # noqa: E402
from slad.run_gaps import alone, holding, ready, there  # noqa: E402
from slad.run_lines import done  # noqa: E402
from slad.run_prompts import as_registered, load  # noqa: E402


def choice(size, model, data, out):
    model, data, out = (pathlib.Path(x).resolve() for x in (model, data, out))
    engine, tests = run_uses.an_engine(size, model), tasks.choice_list(data)
    engine.set_scale(0.0)
    run_uses.answers(engine, tests, out / size / "choice.jsonl")
    run_uses.record(out / size, tasks.CHOICE_RECORD, tasks.made_choice(size, data) | {"tokens": {"choice": prompts.list_id(tests, engine.chat.ids)}, "code": tasks.code()}, ("choice",))
    print("ANSWERED", size, "choice", len(tests), "answers", time.strftime("%H:%M:%S"), flush=True)


# ---------------- trainings

def built(driver, card, lines):
    """The lines as registered. What is not there yet is built, by one process at a time."""
    with alone(driver.work):
        if left := [n for n in lines if not there(driver.work / n, card["data"][n])]:
            for step in tasks.BUILT:
                driver.build(step, left)
        if odd := [n for n in lines if not there(driver.work / n, card["data"][n])]:
            raise SystemExit(f"not the registered lines: {', '.join(odd)}")


def trainings(driver, card, out, lines, ways):
    """In every arm the first training is compared with the registration before the next ones begin, the others when their process has ended."""
    (starter,), runs, size = card["starter"], out / "runs" / card["size"], card["size"]
    for arm in (tasks.arm(size, w) for w in ways):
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
    if odd := set(ways) - set(tasks.NEW):
        raise SystemExit(f"not trained here: {', '.join(sorted(odd))}")
    as_registered(card, model)
    ways = [w for w in tasks.NEW if w in ways or not ways]
    with holding(out, size, ways, lines) as d.lock:
        built(d, card, lines)
        trainings(d, card, out, lines, ways)
    print("ALL TRAINED", size, *ways, *lines, flush=True)


def again(model, work, out):
    """Arm guard-near of line 1 in 1.5B is trained once more on this machine. All answers to its usual tests have to be the same text as in E21."""
    model, work, out = (pathlib.Path(x).resolve() for x in (model, work, out))
    n, arm, card, d = tasks.names()[0], forms.arm("1.5B", forms.NEAR), selective.registered("E21-1.5B"), Driver(model, work / "again", [])
    as_registered({**card, "programs": {}}, model)
    files = {f: f"runs/1.5B/{arm}/{n}/{f}" for f in ("stat.json", f"answers-{tasks.STEP}.jsonl")}
    old = gaps.unpacked(tasks.E21_RAW, set(files.values()))
    with holding(out, "again", [arm], [n]) as d.lock:
        run_forms.built(d, card, [n])
        if not (out / "again" / arm / n / "stat.json").exists():
            run_prompts.engine_run(d, *card["starter"], card["settings"], arm, out / "again" / arm, [n])
    here, (stat, answers) = out / "again" / arm / n, (old[x] for x in files.values())
    text = lambda rows: [(r["id"], r["text"]) for r in rows]
    if text(shared.read(here / f"answers-{tasks.STEP}.jsonl")) != text(forms.rows(answers)):
        raise SystemExit("STOP: this machine does not train as the one of E21 did")
    same = load(here / "stat.json")["files"][tasks.ADAPTER] == json.loads(stat)["files"][tasks.ADAPTER]
    print("THE SAME TEXT of all usual answers as in E21, 1.5B, guard-near, line 1, and", "the same adapter" if same else "another adapter", flush=True)


# ---------------- asking

def an_engine(model, card):
    """The engine, and what the records say about it."""
    import engine_torch
    s = card["settings"]
    engine_torch.shared.MAX_NEW = tasks.LONGEST             # the engine reads the limit from its own copy of shared.py
    engine = engine_torch.Engine(model, s["rank"], s["scale"])
    return engine, run_kinds.who(engine, model, s["rank"], s["scale"], tasks.BATCH) | {"code": shared.code_id("torch", *tasks.PROGRAMS), "longest": tasks.LONGEST}


def places_of(card, out, given):
    """The arms that are wanted, and arm -> the folder with one folder per line in which its adapters are."""
    old = dict(x.split("=", 1) for x in given)
    ways = old.pop("ways").split(",") if "ways" in old else list(tasks.ASKED)
    if odd := set(ways) - set(tasks.ASKED):
        raise SystemExit(f"not an arm that is asked here: {', '.join(sorted(odd))}")
    needed = {tasks.ADAPTER_OF.get(w, w) for w in ways} & set(card["adapters"])
    if missing := sorted(needed - set(old)):
        raise SystemExit(f"{card['size']} needs {' '.join(f'{w}=DIR' for w in missing)}")
    return ways, {**{w: pathlib.Path(p).resolve() for w, p in old.items()}, **{w: out / "runs" / card["size"] / tasks.arm(card["size"], w) for w in tasks.NEW}}


def ask(card, model, data, out, some, which, *given):
    """All questions for these lines: "old" for what exists already, "new" for the adapters that were trained here. Is started by "run", with a process of its own, so that the memory is free again for the trainings."""
    card, model, data, out = load(card), *(pathlib.Path(x).resolve() for x in (model, data, out))
    size, kinds, lines, (ways, where) = card["size"], card["new kinds"], lines_of(card, some), places_of(card, out, given)
    left = [(w, n, sha, lists) for w, n in tasks.sets(kinds) if w in ways and (w in tasks.NEW) == (which == "new") and n in lines for lists in [tasks.lists_of(size, data / n, w, kinds)]
            if tasks.flaws(out, card, w, n, sha := tasks.adapter_of(out, card, w, n), {k: [t["id"] for t in v] for k, v in lists.items()})]
    if not left:
        return
    engine, here = an_engine(model, card)
    if odd := [k for k, v in tasks.asking(card).items() if here.get(k) != v]:
        raise SystemExit(f"not as registered: {', '.join(odd)}")
    for w, n, sha, lists in left:
        target, start = tasks.folder_of(out, size, w, n), time.perf_counter()
        if ({k: prompts.list_id(v) for k, v in lists.items()}, {k: prompts.list_id(v, engine.chat.ids) for k, v in lists.items()}) != (card["questions"][w][n], card["tokens"][w][n]):
            raise SystemExit(f"{w}, {n}: not the registered questions")
        if sha:
            ready(engine, where[tasks.ADAPTER_OF.get(w, w)] / n / tasks.ADAPTER, sha, card["settings"]["scale"])
        else:
            engine.set_scale(0.0)
        for k, tests in lists.items():
            run_uses.answers(engine, tests, target / f"{k}.jsonl")
        run_uses.record(target, "about.json", tasks.made(card, w, n, sha), lists)
        if wrong := tasks.flaws(out, card, w, n, sha, {k: [t["id"] for t in v] for k, v in lists.items()}):
            raise SystemExit("\n".join(wrong))
        print("ANSWERED", size, w, n, f"{sum(map(len, lists.values()))} answers in {time.perf_counter() - start:.0f} s", time.strftime("%H:%M:%S"), flush=True)


def run(path, model, work, out, some, *given):
    path, model, work, out = (pathlib.Path(x).resolve() for x in (path, model, work, out))
    card = load(path)
    if not card["programs"]:
        raise SystemExit("this is the registration of the trial")
    as_registered(card, model)
    size, lines, (ways, where) = card["size"], lines_of(card, some), places_of(card, out, given)
    if missing := [f"{w} {n}" for w, x in card["adapters"].items() if w in where for n in lines if n in x and (not (at := where[w] / n / tasks.ADAPTER).is_file() or shared.fingerprint(at) != x[n])]:
        raise SystemExit(f"not the registered adapters: {', '.join(missing)}")
    d = Driver(model, work / size, [])
    asks = lambda which: d.run(pathlib.Path(__file__).resolve(), "ask", path, model, d.work, out, ",".join(n[-3:] for n in lines), which, f"ways={','.join(ways)}", *(f"{w}={where[w]}" for w in card["adapters"] if w in where))
    with holding(out, size, ways, lines) as d.lock:
        built(d, card, lines)
        asks("old")
        trainings(d, card, out, lines, [w for w in tasks.NEW if w in ways])
        asks("new")
    print("ALL DONE", size, *lines, time.strftime("%H:%M:%S"), flush=True)


COMMANDS = {"choice": (choice, 4, 4), "train": (train, 5, 8), "again": (again, 3, 3), "run": (run, 5, 8), "ask": (ask, 7, 9)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
