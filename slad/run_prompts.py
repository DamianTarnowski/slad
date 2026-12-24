"""E17 on a rented card: asks the old adapters, trains the new ones and asks them. NVIDIA, PyTorch, Linux. It never prints an answer or a share.

THE TRIAL, step 2 of the card. SIZE is 1.5B or 3B, E13 the folder "answers" of results/E13/raw.tar.xz, OLD has the registered adapters as OLD/1.5B/guard/line-001/adapter-648.safetensors and OLD/3B/fixed/..., DATA is any folder:

    for s in build build_cure build_guard build_prompts; do python -m slad.$s DATA 101 102; done
    python -m slad.prompts register SIZE:101,102 DATA TOKENIZER_DIR > trial-SIZE.json
    python slad/run_prompts.py train trial-SIZE.json MODEL_DIR WORK TRIAL_OUT 101              side by side with the same for 102 and with the next one
    python slad/run_prompts.py again SIZE MODEL_DIR WORK TRIAL_OUT FIRST_RUNS                  trains line 1 of the old arm once more and compares it with FIRST_RUNS/guard/line-001 (from results/E11/5e-5/raw.tar.xz) or FIRST_RUNS/fixed/line-001 (from results/E05/3B/raw.tar.xz)
    python -m slad.prompts stored trial-SIZE.json DATA TRIAL_OUT/runs                          are the facts stored?
    python slad/run_prompts.py trial trial-SIZE.json MODEL_DIR WORK TRIAL_OUT 101-102          the new adapters answer questions about group A under all five prompts, 20 answers of each are compared with the library's
    python slad/run_prompts.py first SIZE MODEL_DIR WORK OLD TRIAL_OUT E13                     the registered adapter of line 1 answers the first list, which has to be the text of E13. Not while "again" of this size is running
                                                                                               side by side: train 101, train 102 and again, of both sizes. Before "trial" both trainings of the size must have ended

THE REGISTRATION, step 3, with lines 1 to 12 in DATA, built as above:

    python -m slad.prompts register SIZE DATA TOKENIZER_DIR E13 > cards/E17-SIZE.json

THE RUN, step 4: the old adapters of these lines answer, then the new ones are trained, then they answer.

    python slad/run_prompts.py run cards/E17-SIZE.json MODEL_DIR WORK OLD OUT LINES            LINES for example 1-4

Several processes may have the same WORK and OUT at the same time, also of both sizes. Every size builds its lines in a folder of its own, WORK/SIZE, and every line of an arm has a lock, OUT/locks/ARM/line-001. So the same line cannot be done twice at a time.
Results: OUT/runs/guard-many/line-001 (trainings) and OUT/answers/1.5B/guard-many/line-001 (answers). What is finished and whole is skipped, so the same command goes on after an interruption. An old adapter that does not answer as published stops its process before anything is trained.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import natural, prompts, run_kinds, selective, shared  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402
from slad.e00b import ENGINE, Driver  # noqa: E402
from slad.polite import end_on_signals, locked  # noqa: E402
from slad.run_lines import done  # noqa: E402
from slad.run_natural import longer  # noqa: E402

ADAPTER = f"adapter-{prompts.STEP}.safetensors"
BUILT = ("build", "build_cure", "build_guard", "build_prompts")


def load(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def lines_of(card, some):
    lines = parse_lines(some) if some else prompts.names(card)
    if odd := set(lines) - set(prompts.names(card)):
        raise SystemExit(f"not in the card: {', '.join(sorted(odd))}")
    return lines


def holding(out, arm, lines):
    """One lock for every line of an arm."""
    folders = [out / "locks" / arm / n for n in lines]
    for f in folders:
        f.mkdir(parents=True, exist_ok=True)
    return locked(*folders)


def built(driver, card, lines):
    driver.work.mkdir(parents=True, exist_ok=True)
    for step in BUILT:
        driver.build(step, lines)
    if odd := [n for n in lines if n in card["data"] and any(shared.checksums(driver.work / n).get(k) != v for k, v in card["data"][n].items())]:
        raise SystemExit(f"not the registered lines: {', '.join(odd)}")


def as_registered(card, model):
    s, more = card["settings"], card["starter"] | card["programs"]
    if (s["engine"], s["model"], s["code"] | more) != (ENGINE.stem.split("_")[1], shared.model_id(model), shared.code_id(s["engine"], *more)):
        raise SystemExit("this is not the registered engine, model or code")


def engine_run(driver, starter, s, arm, to, lines):
    driver.run(ROOT / "slad" / starter, "--model", driver.model, "--data", driver.work, "--out", to, "--lines", ",".join(n[-3:] for n in lines), "--arm", arm, "--lr", s["lr"], "--rank", s["rank"], "--scale", s["scale"], "--warmup", s["warmup"],
               "--steps", s["steps"], "--batch", s["batch"], "--tests", s["tests"], "--dtype", s["dtype"], "--checkpoints", prompts.STEP, "--keep", "")


def trainings(driver, card, out, lines):
    """The first training of the process is compared with the registration before the next ones begin, the others when their process has ended."""
    (arm,), (starter,) = card["arms"], card["starter"]
    finished = lambda n: done(out / "runs" / arm / n, card, driver.work / n, arm)
    for part in (lines[:1], lines[1:]):
        if left := [n for n in part if not finished(n)]:
            engine_run(driver, starter, card["settings"], arm, out / "runs" / arm, left)
        if missing := [n for n in left if not finished(n)]:
            raise SystemExit(f"{arm}: {', '.join(missing)} left no result")
        if part:
            print("TRAINED", arm, ", ".join(part), time.strftime("%H:%M:%S"), flush=True)


def train(card, model, work, out, some=None):
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    as_registered(card, model)
    lines, d = lines_of(card, some), Driver(model, work / card["size"], [])
    with holding(out, card["arms"][0], lines) as d.lock:
        built(d, card, lines)
        trainings(d, card, out, lines)
    print("ALL TRAINED", card["size"], *lines, flush=True)


# ---------------- asking

def an_engine(model, card=None):
    """The engine with answers of up to 64 tokens, and what the records say about it."""
    import engine_torch
    longer(engine_torch)
    engine = engine_torch.Engine(model, *((card["settings"][k] for k in ("rank", "scale")) if card else (run_kinds.RANK, run_kinds.SCALE)))
    here = {**run_kinds.who(engine, model, run_kinds.RANK, run_kinds.SCALE, prompts.BATCH), "code": shared.code_id("torch", *prompts.PROGRAMS), "longest": engine_torch.shared.MAX_NEW}
    return engine, here


def written(engine, tests, path):
    """All questions of a list in one call. Returns their tokens, the answers and the lengths."""
    ids = [engine.chat.ids(t["messages"]) for t in tests]
    texts, counts, _ = engine.answer(ids, batch=prompts.BATCH)
    path.parent.mkdir(parents=True, exist_ok=True)
    shared.write_rows(path, [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
    return ids, texts, counts


def ready(engine, path, checksum):
    if not path.is_file() or shared.fingerprint(path) != checksum:
        raise SystemExit(f"{path.parent.name}: not the registered adapter")
    engine.load_adapter(path)
    engine.set_scale(run_kinds.SCALE)


def the_adapter(card, way, adapters, name):
    """The checksum that the adapter of a line must have: of an old one from the registration, of a new one from the record of its training."""
    return card["adapters"][name] if way == card["old"] else load(adapters / name / "stat.json")["files"][ADAPTER]


def ask(card, model, data, adapters, out, some, way):
    """Both lists for these lines. adapters: the folder with one folder per line. Is started by "run", with a process of its own, so that the memory is free again for the trainings."""
    card, model, data, adapters, out = load(card), *(pathlib.Path(x).resolve() for x in (model, data, adapters, out))
    left = {n: sha for n in lines_of(card, some) if prompts.flaws(out / card["size"] / way / n, card, way, n, sha := the_adapter(card, way, adapters, n))}
    if not left:
        print("ANSWERED before", way, some, flush=True)
        return
    engine, here = an_engine(model, card)
    if odd := [k for k, v in prompts.asking(card).items() if here.get(k) != v]:
        raise SystemExit(f"not as registered: {', '.join(odd)}")
    for n, sha in left.items():
        target, lists = out / card["size"] / way / n, prompts.lists_of(card["size"], data / n, engine.chat.ids)
        if odd := [k for k, v in lists.items() if (prompts.list_id(v), prompts.list_id(v, engine.chat.ids)) != (card["questions"][n][k], card["tokens"][n][k])]:
            raise SystemExit(f"{n}: not the registered questions: {', '.join(odd)} list")
        ready(engine, adapters / n / ADAPTER, sha)
        written(engine, lists["first"], target / "first.jsonl")
        if way == card["old"] and shared.fingerprint(target / "first.jsonl") != card["published"][n]:
            raise SystemExit(f"STOP: {way}, {n} does not answer as published in E13. Nothing goes on before the reason is found")
        written(engine, lists["second"], target / "second.jsonl")
        shared.write(target / "about.json", json.dumps({**prompts.made(card, way, n, sha), "sha256": {k: shared.fingerprint(target / f"{k}.jsonl") for k in prompts.LISTS}}) + "\n")
        if wrong := prompts.flaws(target, card, way, n, sha):
            raise SystemExit("\n".join(wrong))
        print("ANSWERED", way, n, time.strftime("%H:%M:%S"), flush=True)


def run(path, model, work, old, out, some=None):
    path, model, work, old, out = (pathlib.Path(x).resolve() for x in (path, model, work, old, out))
    card = load(path)
    if not card["programs"]:
        raise SystemExit("this is the registration of the trial")
    as_registered(card, model)
    size, (new,), lines = card["size"], card["arms"], lines_of(card, some)
    d = Driver(model, work / size, [])
    asks = lambda way, adapters: d.run(pathlib.Path(__file__).resolve(), "ask", path, model, d.work, adapters, out / "answers", ",".join(n[-3:] for n in lines), way)
    if missing := [n for n in lines if not (at := old / size / card["old"] / n / ADAPTER).is_file() or shared.fingerprint(at) != card["adapters"][n]]:
        raise SystemExit(f"{card['old']}: not the registered adapters: {', '.join(missing)}")
    with holding(out, new, lines) as d.lock:
        built(d, card, lines)
        asks(card["old"], old / size / card["old"])
        trainings(d, card, out, lines)
        asks(new, out / "runs" / new)
    print("ALL DONE", size, *lines, time.strftime("%H:%M:%S"), flush=True)


# ---------------- the trial

def again(size, model, work, out, first_runs):
    """Line 1 of the old arm is trained once more on this machine. Its answers and scores have to be the published ones."""
    model, work, out, first_runs = (pathlib.Path(x).resolve() for x in (model, work, out, first_runs))
    arm, n, card, d = prompts.SIZES[size][0], "line-001", selective.registered(prompts.PARENT[size]), Driver(model, work / size, [])
    as_registered({**card, "starter": card.get("starter", {}), "programs": {}}, model)
    with holding(out, f"{arm}-again", [n]) as d.lock:
        built(d, card, [n])
        engine_run(d, "more_arms.py" if arm == "guard" else ENGINE.name, card["settings"], arm, out / "again" / arm, [n])
    alike = {f: (out / "again" / arm / n / f).read_bytes() == (first_runs / arm / n / f).read_bytes() for f in (f"answers-{prompts.STEP}.jsonl", f"swap-{prompts.STEP}.jsonl", f"depth-{prompts.STEP}.json")}
    print(*(f"{'SAME' if ok else 'DIFFERENT'} {size} {arm}/{n}/{f}" for f, ok in alike.items()), sep="\n", flush=True)
    if not all(alike.values()):
        raise SystemExit("STOP: this machine does not train as the old one did")


def first(size, model, work, old, out, answers):
    """The registered adapter of line 1 answers the first list. It has to be the text of E13."""
    model, work, old, out, answers = (pathlib.Path(x).resolve() for x in (model, work, old, out, answers))
    way, n, e13, d = prompts.SIZES[size][0], "line-001", selective.registered("E13"), Driver(model, work / size, [])
    with holding(out, f"{way}-again", [n]) as d.lock:           # "again" builds the same line
        built(d, selective.registered(prompts.PARENT[size]), [n])
    engine, here = an_engine(model)
    if odd := [k for k, v in e13["settings"][size].items() if k != "code" and here[k] != v]:
        raise SystemExit(f"not as in E13: {', '.join(odd)}")
    ready(engine, old / size / way / n / ADAPTER, e13["adapters"][size][way][n])
    tests, target, start = prompts.lists_of(size, d.work / n, engine.chat.ids)["first"], out / "first" / size / way / n / "first.jsonl", time.perf_counter()
    written(engine, tests, target)
    same = target.read_bytes() == prompts.published_rows(answers / size / way / n / "answers.jsonl", tests)
    print(f"{'SAME' if same else 'DIFFERENT'} {size} {way}/{n}: {len(tests)} answers of the first list in {time.perf_counter() - start:.0f} s", flush=True)
    if not same:
        raise SystemExit("STOP: the old adapter does not answer as published in E13")


def trial(card, model, work, out, some=None):
    """The new adapters of calibration lines answer a list of their own: all five prompts, plain and after the three messages, but only about facts of group A, which no training has asked for."""
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    lines, size, (way,), few = lines_of(card, some), card["size"], card["arms"], []
    if min(card["lines"]) <= 100:
        raise SystemExit("the trial is for calibration lines")
    import torch
    engine, here = an_engine(model, card)
    if odd := [k for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch") if here[k] != card["settings"][k]]:
        raise SystemExit(f"not as in the trainings: {', '.join(odd)}")
    for n in lines:
        folder, target, path = work / size / n, out / "trial" / size / way / n, out / "runs" / way / n / ADAPTER
        if not done(path.parent, card, folder, way):
            raise SystemExit(f"{way}, {n}: no training")
        ready(engine, path, load(path.parent / "stat.json")["files"][ADAPTER])
        line, start = natural.judge_of(work / size, n), time.perf_counter()
        ids, texts, counts = written(engine, tests := prompts.trial_list(folder), target / "answers.jsonl")
        seconds, slow = time.perf_counter() - start, {k: engine.library_answer(ids[k]) for k in prompts.picked(tests, f"{way}-{n}")}
        same, alike = (sum(f(x) == f(texts[k]) for k, x in slow.items()) for f in (str, line.names))
        nobody = sum(not line.names(x) and not line.names(texts[k]) for k, x in slow.items())
        shared.write(target / "about.json", json.dumps({"card": "E17, technical trial", "size": size, "way": way, "line": n, "groups": ["A"], "adapter": shared.fingerprint(path), "sha256": shared.fingerprint(target / "answers.jsonl"), **here}) + "\n")
        few += [n] * (alike < run_kinds.FEWEST)
        print(f"trial {size} {way} {n}: {len(ids)} answers in {seconds:.0f} s, longest prompt {max(map(len, ids))} and longest answer {max(counts)} tokens, {sum(x >= prompts.LONGEST for x in counts)} cut, at most {torch.cuda.max_memory_allocated() / 2 ** 30:.1f} GB; "
              f"of {len(slow)} answers {alike} hold the names of the library's, {nobody} of them no known name at all, and {same} are the same text", "" if alike >= run_kinds.FEWEST else "TOO FEW", flush=True)
    if few:
        raise SystemExit(f"TOO FEW agree with the library: {', '.join(few)}")
    print("TRIAL DONE", size, flush=True)


COMMANDS = {"train": (train, 4, 5), "ask": (ask, 7, 7), "run": (run, 5, 6), "again": (again, 5, 5), "first": (first, 6, 6), "trial": (trial, 4, 5)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most or what in (again, first) and sys.argv[2] not in prompts.SIZES:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
