"""E12: asks finished adapters, and the model without any, about news of other kinds. No training. NVIDIA card, PyTorch.

    python slad/run_kinds.py MODEL_DIR DATA_DIR ADAPTERS_DIR OUT_DIR LINES [WAY ...]           LINES for example 1-12 or 3, WAY as in slad/kinds.py (all registered ones by default)

ADAPTERS_DIR/5e-5/control/line-001/adapter-648.safetensors and so on must be the registered files. Writes OUT_DIR/WAY/line-001/answers.jsonl and about.json, which says with what they were made. What is finished and
whole is skipped. Prints which lines are done, never an answer or a share.

    python slad/run_kinds.py trial MODEL_DIR DATA_DIR ADAPTERS_DIR OUT_DIR LINES WAY ...       the technical trial before the registration, only for calibration lines

In the trial an adapter is asked only about facts of group A, which it was never trained on, because calibration lines may not answer such questions about stored facts. The model without adapter is asked about group C, too. Of
every way 20 answers are compared with those of the publisher's library.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import kinds, shared  # noqa: E402

RANK, SCALE, BATCH = 8, 4.0, 64         # of the trial; the run takes them from the registration
FEWEST = 18                             # so many of 20 answers of the trial must be those of the library
PROGRAMS = ("kinds.py", "run_kinds.py", "rescue.py")


def ask(engine, data, name, way, of, path, target, about):
    """One way and line: all questions in one call. path: the adapter, or none."""
    tests = kinds.questions(data / name, of)
    if path is None:
        engine.set_scale(0.0)
    else:
        engine.load_adapter(path)
        engine.set_scale(about["scale"])
    ids = [engine.chat.ids(m) for m in kinds.prompts(tests, data / name, way)]
    texts, counts, _ = engine.answer(ids, batch=about["batch"])
    target.mkdir(parents=True, exist_ok=True)
    shared.write_rows(target / "answers.jsonl", [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)])
    shared.write(target / "about.json", json.dumps({**about, "sha256": shared.fingerprint(target / "answers.jsonl")}) + "\n")
    return tests, ids, texts


def lines_of(text):
    first, last = (int(x) for x in (text.split("-") * 2)[:2])
    return [f"line-{n:03d}" for n in range(first, last + 1)]


def adapter_of(adapters, way, name):
    return None if way in (kinds.BARE, kinds.WRITTEN) else adapters / way / name / f"adapter-{kinds.STEP}.safetensors"


def who(engine, path, rank, scale, batch):
    from engine_torch import identity
    return {**{k: v for k, v in identity(path).items() if k in ("engine", "versions", "machine", "model")}, "system": engine.chat.system, "stop_tokens": sorted(engine.stops),
            "rank": rank, "scale": scale, "batch": batch, "code": shared.code_id("torch", *PROGRAMS)}


def run(model, data, adapters, out, some, *ways):
    from engine_torch import Engine
    card = kinds.the_card(data)
    s, ways = card["settings"], ways or tuple(w for w in kinds.WAYS if w not in card["without"])
    if odd := (set(ways) - set(kinds.WAYS)) | (set(ways) & set(card["without"])) | (set(lines_of(some)) - set(kinds.names(card))):
        raise SystemExit(f"not in the card: {sorted(odd)}")
    engine = Engine(model, s["rank"], s["scale"])
    here = who(engine, model, s["rank"], s["scale"], s["batch"])
    if here != s:
        raise SystemExit(f"not as registered: {', '.join(k for k in {**s, **here} if here.get(k) != s.get(k))}")
    for n in lines_of(some):
        if kinds.plan_of(data / n, engine.chat.ids) != card["tokens"][n]:
            raise SystemExit(f"{n}: other tokens than registered")
        for way in ways:
            tests, target, path = kinds.questions(data / n, kinds.groups(way)), out / way / n, adapter_of(adapters, way, n)
            if not kinds.flaws(target, card, way, n, tests):
                print("finished before", way, n, flush=True)
                continue
            if path and shared.fingerprint(path) != card["adapters"][way][n]:
                raise SystemExit(f"{way}, {n}: not the registered adapter")
            if (target / "answers.jsonl").exists():
                print("ASKED AGAIN", way, n, kinds.flaws(target, card, way, n, tests), flush=True)
            ask(engine, data, n, way, kinds.groups(way), path, target, kinds.made(card, way, n))
            if wrong := kinds.flaws(target, card, way, n, tests):
                raise SystemExit("\n".join(wrong))
            print("DONE", way, n, time.strftime("%H:%M:%S"), flush=True)
    print("ALL DONE", some, *ways, flush=True)


def trial(model, data, adapters, out, some, *ways):
    from engine_torch import Engine
    if any(int(n[-3:]) <= 100 for n in lines_of(some)) or not ways or set(ways) - set(kinds.WAYS):
        raise SystemExit("the trial is for calibration lines, and for ways that are named")
    few = []
    engine = Engine(model, RANK, SCALE)
    about = who(engine, model, RANK, SCALE, BATCH)
    for n in lines_of(some):
        for way in ways:
            path, start = adapter_of(adapters, way, n), time.perf_counter()
            of = ("A",) if path else ("C", "A")
            tests, ids, texts = ask(engine, data, n, way, of, path, out / way / n, {"card": "E12, technical trial", "way": way, "line": n, "groups": of, "adapter": path and shared.fingerprint(path), **about})
            seconds, picked = time.perf_counter() - start, [k * len(tests) // 20 + 3 for k in range(20)]
            same = sum(engine.library_answer(ids[k]) == texts[k] for k in picked)
            few += [f"{way} {n}"] * (same < FEWEST)
            print(f"trial {way} {n}: {len(tests)} answers in {seconds:.0f} s, longest prompt {max(map(len, ids))} tokens, {same} of 20 are those of the library", "" if same >= FEWEST else "TOO FEW", flush=True)
    if few:
        raise SystemExit(f"TOO FEW are those of the library: {', '.join(few)}")
    print("TRIAL DONE", flush=True)


if __name__ == "__main__":
    what, args = (trial, sys.argv[2:]) if sys.argv[1:2] == ["trial"] else (run, sys.argv[1:])
    if len(args) < 5:
        raise SystemExit(__doc__)
    what(args[0], *map(pathlib.Path, args[1:4]), *args[4:])
