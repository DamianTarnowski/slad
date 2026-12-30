"""E40 on a rented card: trains six arms in OLMo 2 and asks all adapters and the untrained models. NVIDIA, PyTorch, Linux. It never prints an answer or a share.

THE TRIAL, before the registration. An adapter is asked only about the facts of another line, which it never stored:

    python slad/run_other_models.py trial MODEL MODEL_DIR WORK OUT [ADAPTER_FILE]                      MODEL is 3B, 7B or olmo. For olmo line 101 is trained as broad-a and asked about line 102, for the others the file is that of line 1, asked about line 101

THE RUN, after the registration (python -m slad.other_models register):

    python slad/run_other_models.py train cards/E40-olmo.json MODEL_DIR WORK OUT LINES ARM,ARM         LINES for example 1-6
    python slad/run_other_models.py ask cards/E40-3B.json MODEL_DIR WORK OUT LINES LIST WAY=DIR ...    LIST is E12, new or controls. DIR/line-001/adapter-648.safetensors are the adapters of a way. For olmo the ways are named without =DIR, and what is not trained yet is waited for. The way "untrained" never has a DIR

Mix is trained, and controls are asked, in lines 1, 5 and 9 only, whatever LINES says.

Several processes may have the same WORK and OUT at the same time, for other models, lines, ways or lists. Every model builds its lines in a folder of its own, WORK/MODEL. What is finished and whole is skipped, so the same command goes on after an interruption.
Results: OUT/runs/olmo/ARM/line-001 and OUT/answers/MODEL/WAY/line-001.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import other_models as study, run_kinds, run_prompts, shared  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_gaps import alone, holding, lines_of, ready, there  # noqa: E402
from slad.run_lines import done  # noqa: E402

BUILT = ("build", "build_cure", "build_guard", "build_broad")
ADAPTER, FEWEST, PATIENCE = f"adapter-{study.STEP}.safetensors", 18, 7200         # so many of 20 answers of the trial must be those of the library; so many seconds a process waits for a training of another one
FIRST, READY, REASON = "line-001", "ready.json", "reason.json"           # READY is written when a training was checked, and only then it is asked. REASON is written by hand
load = run_prompts.load
now = lambda: time.strftime("%H:%M:%S")


def built(driver, card, lines):
    """The lines as registered. What is not there yet is built, by one process at a time."""
    fine = lambda n: (driver.work / n / "facts.jsonl").exists() and shared.fingerprint(driver.work / n / "facts.jsonl") == card["facts"][n] and ("data" not in card or there(driver.work / n, card["data"][n]))
    with alone(driver.work):
        if left := [n for n in lines if not fine(n)]:
            for step in BUILT:
                driver.build(step, left)
        if odd := [n for n in lines if not fine(n)]:
            raise SystemExit(f"not the registered lines: {', '.join(odd)}")


def as_registered(card, model):
    s, more = card["settings"], card["programs"] | card.get("starter", {})
    if (s["engine"], s["model"], s["code"] | more) != ("torch", shared.model_id(model), shared.code_id("torch", *more)):
        raise SystemExit("this is not the registered engine, model or code")


def train(card, model, work, out, some, arms):
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    size, lines, arms = card["size"], lines_of(card, some), arms.split(",")
    if size != study.TRAINED or set(arms) - set(card["arms"]):
        raise SystemExit("not an arm of this card")
    as_registered(card, model)
    card["plan"] = dict.fromkeys(card["arms"], card["plan of scores"])          # in the registration "plan" is that of the questions
    d, (starter,) = Driver(model, work / size, []), card["starter"]
    with holding(out, f"{size}-trainings", arms, lines) as d.lock:
        built(d, card, lines)
        for arm in arms:
            theirs = [n for n in lines if arm != study.MIX or n in study.lines_of("controls")]
            finished = lambda n: done(out / "runs" / size / arm / n, card, d.work / n, arm)
            if arm in study.REPEATED and theirs and theirs[0] != FIRST:
                wait_for(out / "runs" / size / arm / FIRST / READY, out)          # another process trains the first line of this arm, which has to come out as in E14
            for part in ((theirs[:1], theirs[1:]) if theirs[:1] == [FIRST] else (theirs,)):
                if left := [n for n in part if not finished(n)]:
                    run_prompts.engine_run(d, starter, card["settings"], arm, out / "runs" / size / arm, left)
                if missing := [n for n in left if not finished(n)]:
                    raise SystemExit(f"{arm}: {', '.join(missing)} left no result")
                for n in part:
                    folder = out / "runs" / size / arm / n
                    as_before = shared.fingerprint(folder / f"answers-{study.STEP}.jsonl") == card["usual answers of E14"][arm][n] if arm in study.REPEATED else None
                    print("TRAINED", size, arm, n, now(), "NOT AS IN E14" if as_before is False else "", flush=True)
                    if as_before is False and n == FIRST and not (folder / REASON).exists():
                        raise SystemExit(f"the first training of {arm} is not the published one: look for the reason first and write it into {REASON}")
                    shared.write(folder / READY, json.dumps({"usual answers as in E14": as_before}) + "\n")
    print("ALL TRAINED", size, *arms, *lines, flush=True)


def an_engine(model, s):
    """The engine, and what the records say about it."""
    from engine_torch import Engine
    engine = Engine(model, s["rank"], s["scale"])
    here = run_kinds.who(engine, model, s["rank"], s["scale"], s["batch"])
    if odd := [k for k in study.ASKING if here[k] != s[k]]:
        raise SystemExit(f"not as registered: {', '.join(odd)}")
    return engine


def answers(engine, tests, batch):
    ids = [engine.chat.ids(t["messages"]) for t in tests]
    texts, counts, _ = engine.answer(ids, batch=batch)
    return ids, texts, [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)]


def wait_for(path, out):
    """Another process trains. If one of them has given up, the script that started it leaves a file STOPPED."""
    start = time.time()
    while not path.is_file():
        if any(out.glob("STOPPED*")):
            raise SystemExit("a training was given up, so nobody waits for it")
        if time.time() - start > PATIENCE:
            raise SystemExit(f"no training {'/'.join(path.parts[-3:-1])}")
        time.sleep(5)


def ask(card, model, work, out, some, which, *given):
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    size, s, where = card["size"], card["settings"], dict(x.partition("=")[::2] for x in given)
    if which not in study.LISTS or not where or any(way not in (*study.WAYS[size], study.UNTRAINED, study.MIX) or which not in study.lists_of(way) or bool(x) == (size == study.TRAINED or way == study.UNTRAINED) for way, x in where.items()):
        raise SystemExit(__doc__)
    if not (lines := [n for n in lines_of(card, some) if n in study.lines_of(which)]):
        return print("none of these lines is asked", which)
    as_registered(card, model)
    where = {way: pathlib.Path(x).resolve() if x else out / "runs" / size / way for way, x in where.items()}
    d = Driver(model, work / size, [])
    with holding(out, f"{size}-{which}", list(where), lines) as d.lock:
        built(d, card, lines)
        engine = an_engine(model, s)
        for n in lines:
            for way, folder in where.items():
                tests, plan = study.questions(d.work / n, which, way), study.plan_name(way, which)
                if (study.plan_id([[t["id"], t["messages"]] for t in tests]), study.plan_id([[t["id"], engine.chat.ids(t["messages"])] for t in tests])) != (card["plan"][n][plan], card["tokens"][n][plan]):
                    raise SystemExit(f"{n}: not the registered questions")
                if size == study.TRAINED and way != study.UNTRAINED:
                    wait_for(folder / n / READY, out)
                start, target, sha, ids = time.perf_counter(), study.folder_of(out, size, way, n), study.adapter_of(out, card, way, n), [t["id"] for t in tests]
                if (target / f"about-{which}.json").exists():                # what is whole is never asked again, and what is not as registered stops the run
                    if wrong := study.flaws(out, card, way, n, which, ids):
                        raise SystemExit("not as registered: " + "; ".join(wrong))
                    print("finished before", size, way, n, which, flush=True)
                    continue
                if way == study.UNTRAINED:
                    engine.set_scale(0.0)
                else:
                    ready(engine, folder / n / ADAPTER, sha, s["scale"])
                _, _, rows = answers(engine, tests, s["batch"])
                target.mkdir(parents=True, exist_ok=True)
                shared.write_rows(target / f"{which}.jsonl", rows)
                shared.write(target / f"about-{which}.json", json.dumps({**study.made(card, way, n, which, sha), "sha256": shared.fingerprint(target / f"{which}.jsonl")}) + "\n")
                if wrong := study.flaws(out, card, way, n, which, ids):
                    raise SystemExit("\n".join(wrong))
                print("ANSWERED", size, way, n, which, f"{len(rows)} answers in {time.perf_counter() - start:.0f} s", now(), flush=True)
    print("ALL ANSWERED", size, which, *where, *lines, flush=True)


def trial(size, model, work, out, *adapter):
    model, work, out = (pathlib.Path(x).resolve() for x in (model, work, out))
    if size not in study.MODELS or bool(adapter) == (size == study.TRAINED):
        raise SystemExit(__doc__)
    s, d = json.loads((study.CARDS / f"{study.PARENT[size]}.json").read_text(encoding="utf-8"))["settings"], Driver(model, work / f"trial-{size}", [])
    with holding(out, f"trial-{size}", ["trial"], ["line-101"]) as d.lock:
        with alone(d.work):
            for step in BUILT:
                d.build(step, ["line-101", "line-102"])
        path, n = (pathlib.Path(adapter[0]), "line-101") if adapter else (out / "trial" / size / "line-101" / ADAPTER, "line-102")
        if not adapter:
            start = time.perf_counter()
            run_prompts.engine_run(d, study.STARTER, s, "broad-a", out / "trial" / size, ["line-101"])
            print(f"trial {size}: one training with its usual answers in {time.perf_counter() - start:.0f} s", flush=True)
            card = {"settings": s, "keep": "", "checkpoints": [study.STEP], "arms": ["broad-a"], "data": {"line-101": shared.checksums(d.work / "line-101")}, "plan": {"broad-a": {"line-101": {str(study.STEP): shared.plan_id([])}}}}
            if not done(out / "trial" / size / "line-101", card, d.work / "line-101", "broad-a"):         # the same check that every training of the run has to pass
                raise SystemExit("the training left no whole result")
        engine = an_engine(model, s)
        ready(engine, path, shared.fingerprint(path), s["scale"])
        few = []
        for which in study.LISTS:
            if which == "new" and not (study.CARDS / "E39.json").exists():
                print("the new sentences are not asked before E39 is registered", flush=True)
                continue
            tests, start = study.questions(d.work / n, which), time.perf_counter()
            ids, texts, _ = answers(engine, tests, s["batch"])
            seconds = time.perf_counter() - start
            same = sum(engine.library_answer(ids[k]) == texts[k] for k in ((2 * k + 1) * len(tests) // 40 for k in range(20)))
            print(f"trial {size} {which}: {len(tests)} answers in {seconds:.0f} s, longest prompt {max(map(len, ids))} tokens, {same} of 20 are those of the library", "" if same >= FEWEST else "TOO FEW", flush=True)
            few += [which] * (same < FEWEST)
        if few:
            raise SystemExit(f"too few answers are those of the library: {', '.join(few)}. Look for the reason before the registration")
    print("TRIAL DONE", size, flush=True)


COMMANDS = {"train": (train, 6, 6), "ask": (ask, 7, 99), "trial": (trial, 4, 5)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
