"""E20 on a rented card: trains the new arms and asks every way. NVIDIA, PyTorch, Linux. It never prints an answer, and of the shares only the recall that the trial is for.

THE TRIAL, step 2 of the card. DATA is any folder:

    for s in build build_cure build_guard build_prompts build_gaps; do python -m slad.$s DATA 101 102; done
    python -m slad.gaps register 3B:101,102 DATA TOKENIZER_DIR > trial-3B.json                 the same for 7B
    python slad/run_gaps.py train trial-3B.json MODEL_DIR WORK TRIAL_OUT 101 many              side by side with the same for 102. The same in 7B
    python slad/run_gaps.py train trial-7B.json MODEL_DIR WORK TRIAL_OUT 101 gaps              after "many" of line 101, for memory and time. It is asked nothing
    python slad/run_gaps.py trial trial-3B.json MODEL_DIR WORK TRIAL_OUT 101-102               arm many answers the plain questions about C under the old prompt, and its recall is printed. The same in 7B
    python slad/run_gaps.py again MODEL_DIR WORK TRIAL_OUT                                     in 1.5B: arm many of line 1 is trained once more and compared with E17

THE REGISTRATION, step 3, with lines 1 to 12 in DATA, built as above:

    python -m slad.gaps register SIZE DATA TOKENIZER_DIR > cards/E20-SIZE.json

THE RUN, step 4: the untrained model and the older adapters answer, then the new ones are trained, then they answer.

    python slad/run_gaps.py run cards/E20-1.5B.json MODEL_DIR WORK OUT LINES plain=DIR many=DIR mix=DIR             LINES for example 1-4
    python slad/run_gaps.py run cards/E20-3B.json MODEL_DIR WORK OUT LINES plain=DIR mix=DIR prompts=DIR
    python slad/run_gaps.py run cards/E20-7B.json MODEL_DIR WORK OUT LINES plain=DIR mix=DIR

With ways=many,gaps at the end only these ways are trained and asked, and only the older adapters among them need a DIR. Without it, all of the size.

DIR has the older adapters of this size and way as DIR/line-001/adapter-648.safetensors: plain is arm fixed and mix arm mix of E05, many is arm guard-many and prompts arm fixed-many of E17.
Several processes may have the same WORK and OUT at the same time, for other sizes, lines or ways. Every size builds its lines in a folder of its own, WORK/SIZE, and every line of a way has a lock, OUT/locks/SIZE/WAY/line-001. So the same line of a way cannot be done twice at a time.
Results: OUT/runs/SIZE/ARM/line-001 (trainings, ARM is guard-many, gaps or phrase) and OUT/answers/SIZE/WAY/line-001 (answers). What is finished and whole is skipped, so the same command goes on after an interruption. The folders OUT of two machines can be put together, if each did other sizes.
"""
import contextlib
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import gaps, natural, prompts, run_kinds, run_prompts, selective, shared  # noqa: E402
from slad.analyse import parse_lines  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.polite import end_on_signals, locked  # noqa: E402
from slad.run_lines import done  # noqa: E402
from slad.run_prompts import ADAPTER, as_registered, load  # noqa: E402


def lines_of(card, some):
    lines = parse_lines(some)
    if odd := set(lines) - set(prompts.names(card)):
        raise SystemExit(f"not in the card: {', '.join(sorted(odd))}")
    return lines


def holding(out, size, ways, lines):
    """One lock for every line of a way."""
    folders = [out / "locks" / size / w / n for w in ways for n in lines]
    for f in folders:
        f.mkdir(parents=True, exist_ok=True)
    return locked(*folders)


def there(folder, wanted):
    try:
        return shared.checksums(folder) == wanted
    except (OSError, ValueError, SystemExit):
        return False


@contextlib.contextmanager
def alone(folder):
    """Waits until no other process builds lines in this folder. The kernel ends the claim with the process that has it."""
    import fcntl
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "building", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def built(driver, card, lines):
    """The lines as registered. What is not there yet is built, by one process at a time, because others may need the same lines for other ways."""
    with alone(driver.work):
        build_missing(driver, card, lines)


def build_missing(driver, card, lines):
    if left := [n for n in lines if not there(driver.work / n, card["data"][n])]:
        for step in gaps.BUILT:
            driver.build(step, left)
    if odd := [n for n in lines if not there(driver.work / n, card["data"][n])]:
        raise SystemExit(f"not the registered lines: {', '.join(odd)}")


def trainings(driver, card, out, lines, ways):
    """In every arm the first training is compared with the registration before the next ones begin, the others when their process has ended."""
    (starter,), runs = card["starter"], out / "runs" / card["size"]
    for arm in (gaps.ARM[w] for w in ways):
        finished = lambda n: done(runs / arm / n, card, driver.work / n, arm)
        for part in (lines[:1], lines[1:]):
            if left := [n for n in part if not finished(n)]:
                run_prompts.engine_run(driver, starter, card["settings"], arm, runs / arm, left)
            if missing := [n for n in left if not finished(n)]:
                raise SystemExit(f"{arm}: {', '.join(missing)} left no result")
            if part:
                print("TRAINED", card["size"], arm, ", ".join(part), time.strftime("%H:%M:%S"), flush=True)


def train(card, model, work, out, some, *ways):
    """Only trainings: all new arms of the size, or those that are named."""
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    size, lines, d = card["size"], lines_of(card, some), Driver(model, work / card["size"], [])
    if odd := set(ways) - set(gaps.NEW[size]):
        raise SystemExit(f"not trained in {size}: {', '.join(sorted(odd))}")
    as_registered(card, model)
    ways = [w for w in gaps.NEW[size] if w in ways or not ways]
    with holding(out, size, ways, lines) as d.lock:
        built(d, card, lines)
        trainings(d, card, out, lines, ways)
    print("ALL TRAINED", size, *ways, *lines, flush=True)


# ---------------- asking

def an_engine(model, card):
    """The engine with answers of up to 64 tokens, and what the records say about it."""
    import engine_torch
    engine_torch.shared.MAX_NEW = gaps.LONGEST          # the engine reads the limit from its own copy of this module, which is not slad.shared
    s = card["settings"]
    engine = engine_torch.Engine(model, s["rank"], s["scale"])
    return engine, {**run_kinds.who(engine, model, s["rank"], s["scale"], gaps.BATCH), "code": shared.code_id("torch", *gaps.PROGRAMS), "longest": engine_torch.shared.MAX_NEW}


def ready(engine, path, checksum, scale):
    if not path.is_file() or shared.fingerprint(path) != checksum:
        raise SystemExit(f"{'/'.join(path.parts[-3:])}: not the registered adapter")
    engine.load_adapter(path)
    engine.set_scale(scale)


def answered(engine, tests, path):
    """All questions in one call."""
    ids = [engine.chat.ids(t["messages"]) for t in tests]
    texts, counts, _ = engine.answer(ids, batch=gaps.BATCH)
    path.parent.mkdir(parents=True, exist_ok=True)
    shared.write_rows(path, [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
    return texts


def places_of(card, out, given):
    """The ways that are wanted, and way -> the folder with one folder per line in which its adapters are. given: WAY=DIR for the older ones, and ways=WAY,WAY or nothing for all."""
    size, old = card["size"], dict(x.split("=", 1) for x in given)
    ways = old.pop("ways").split(",") if "ways" in old else gaps.WAYS[size]
    if odd := set(ways) - set(gaps.WAYS[size]):
        raise SystemExit(f"not a way of {size}: {', '.join(sorted(odd))}")
    if missing := [f"{w}=DIR" for w in card["adapters"] if w in ways and w not in old]:
        raise SystemExit(f"{size} needs {' '.join(missing)}")
    return [w for w in gaps.WAYS[size] if w in ways], {**{w: pathlib.Path(p).resolve() for w, p in old.items()}, **{w: out / "runs" / size / gaps.ARM[w] for w in gaps.NEW[size]}}


def ask(card, model, data, out, some, which, *given):
    """All questions for these lines: "old" for the untrained model and the older adapters, "new" for those that were trained here. Is started by "run", with a process of its own, so that the memory is free again for the trainings."""
    card, model, data, out = load(card), *(pathlib.Path(x).resolve() for x in (model, data, out))
    size, lines, (ways, where) = card["size"], lines_of(card, some), places_of(card, out, given)
    left = {(n, w): sha for n in lines for w in ways if (w in gaps.NEW[size]) == (which == "new") and n in gaps.names(w) and gaps.flaws(out, card, w, n, sha := gaps.adapter_of(out, card, w, n))}
    if not left:
        print("ANSWERED before", size, which, some, flush=True)
        return
    engine, here = an_engine(model, card)
    if odd := [k for k, v in gaps.asking(card).items() if here.get(k) != v]:
        raise SystemExit(f"not as registered: {', '.join(odd)}")
    for n in dict.fromkeys(n for n, _ in left):
        tests = gaps.questions(data / n)
        if (prompts.list_id(tests), prompts.list_id(tests, engine.chat.ids)) != (card["questions"][n], card["tokens"][n]):
            raise SystemExit(f"{n}: not the registered questions")
        for w, sha in ((w, sha) for (m, w), sha in left.items() if m == n):
            target, start = gaps.folder_of(out, size, w, n), time.perf_counter()
            if w == gaps.UNTRAINED:
                engine.set_scale(0.0)
            else:
                ready(engine, where[w] / n / ADAPTER, sha, card["settings"]["scale"])
            answered(engine, tests, target / "answers.jsonl")
            shared.write(target / "about.json", json.dumps({**gaps.made(card, w, n, sha), "sha256": {"answers": shared.fingerprint(target / "answers.jsonl")}}) + "\n")
            if wrong := gaps.flaws(out, card, w, n, sha, [t["id"] for t in tests]):
                raise SystemExit("\n".join(wrong))
            print("ANSWERED", size, w, n, f"{len(tests)} answers in {time.perf_counter() - start:.0f} s", time.strftime("%H:%M:%S"), flush=True)


def run(path, model, work, out, some, *given):
    path, model, work, out = (pathlib.Path(x).resolve() for x in (path, model, work, out))
    card = load(path)
    if not card["programs"]:
        raise SystemExit("this is the registration of the trial")
    as_registered(card, model)
    size, lines, (ways, where) = card["size"], lines_of(card, some), places_of(card, out, given)
    if missing := [f"{w} {n}" for w, x in card["adapters"].items() if w in ways for n in lines if n in x and (not (at := where[w] / n / ADAPTER).is_file() or shared.fingerprint(at) != x[n])]:
        raise SystemExit(f"not the registered adapters: {', '.join(missing)}")
    d = Driver(model, work / size, [])
    asks = lambda which: d.run(pathlib.Path(__file__).resolve(), "ask", path, model, d.work, out, ",".join(n[-3:] for n in lines), which, f"ways={','.join(ways)}", *(f"{w}={where[w]}" for w in card["adapters"] if w in ways))
    with holding(out, size, ways, lines) as d.lock:
        built(d, card, lines)
        asks("old")
        trainings(d, card, out, lines, [w for w in gaps.NEW[size] if w in ways])
        asks("new")
    print("ALL DONE", size, *lines, time.strftime("%H:%M:%S"), flush=True)


# ---------------- the trial

def trial(card, model, work, out, some):
    """Arm many of calibration lines answers the plain questions about C under the old prompt, and nothing else. Its recall is printed, both questions and all lines together, and nothing of any other test."""
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    size, arm, lines = card["size"], gaps.ARM[gaps.MANY], lines_of(card, some)
    if min(card["lines"]) <= 100 or arm not in card["arms"]:
        raise SystemExit("the trial is for arm many of calibration lines in 3B and 7B")
    if missing := [n for n in lines if not done(out / "runs" / size / arm / n, card, work / size / n, arm)]:
        raise SystemExit(f"{arm}: no training of {', '.join(missing)}")
    import torch
    engine, here = an_engine(model, card)
    if odd := [k for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch") if here[k] != card["settings"][k]]:
        raise SystemExit(f"not as in the trainings: {', '.join(odd)}")
    good = []
    for n in lines:
        at, line = out / "runs" / size / arm / n, natural.judge_of(work / size, n)
        ready(engine, at / ADAPTER, load(at / "stat.json")["files"][ADAPTER], card["settings"]["scale"])
        tests, start = [t for t in gaps.questions(work / size / n, ("plain",), (gaps.OLD,)) if t["group"] == "C"], time.perf_counter()
        texts = answered(engine, tests, out / "trial" / size / n / "answers.jsonl")
        good += [line.judge(t, x) == "old" for t, x in zip(tests, texts, strict=True)]
        print(f"trial {size} {n}: {len(tests)} answers in {time.perf_counter() - start:.1f} s, at most {torch.cuda.max_memory_allocated() / 2 ** 30:.1f} GB while asking", flush=True)
    print(f"RECALL OF C under the old prompt, {size}, arm many, {len(lines)} lines together: {sum(good)} of {len(good)} = {sum(good) / len(good):.1%}", flush=True)
    print("TRIAL DONE" if sum(good) >= gaps.STORED * len(good) else "LESS THAN 95%: this size is left out of the registration", size, flush=True)


def again(model, work, out):
    """Arm many of line 1 in 1.5B is trained once more on this machine. The adapter has to be that of E17, or else at least the text of its usual answers."""
    model, work, out = (pathlib.Path(x).resolve() for x in (model, work, out))
    n, arm, card, d = gaps.names()[0], gaps.ARM[gaps.MANY], selective.registered("E17-1.5B"), Driver(model, work / "again", [])
    as_registered({**card, "programs": {}}, model)
    old = gaps.unpacked(gaps.E17, [f"runs/{arm}/{n}/{f}" for f in ("stat.json", f"answers-{gaps.STEP}.jsonl")])
    with holding(out, "again", [arm], [n]) as d.lock:
        run_prompts.built(d, card, [n])
        run_prompts.engine_run(d, *card["starter"], card["settings"], arm, out / "again" / arm, [n])
    here, texts = out / "again" / arm / n, lambda raw: [(r["id"], r["text"]) for r in map(json.loads, filter(None, raw.decode("utf-8").split("\n")))]
    if load(here / "stat.json")["files"][ADAPTER] == json.loads(old[f"runs/{arm}/{n}/stat.json"])["files"][ADAPTER]:
        print("SAME ADAPTER as in E17, 1.5B, arm many, line 1", flush=True)
    elif texts((here / f"answers-{gaps.STEP}.jsonl").read_bytes()) == texts(old[f"runs/{arm}/{n}/answers-{gaps.STEP}.jsonl"]):
        print("ANOTHER ADAPTER than in E17, 1.5B, arm many, line 1, but THE SAME TEXT of all usual answers", flush=True)
    else:
        raise SystemExit("STOP: this machine does not train as the one of E17 did")


COMMANDS = {"train": (train, 5, 7), "trial": (trial, 5, 5), "again": (again, 3, 3), "run": (run, 5, 9), "ask": (ask, 7, 10)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
