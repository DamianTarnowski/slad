"""E41 on a rented card: asks finished adapters and the untrained models. NVIDIA, PyTorch, Linux. No training. It never prints an answer or a share.

THE TRIAL, before the registration, for each size. ADAPTER_FILE is that of way "one" of line 1:

    python slad/run_other_orders.py trial SIZE MODEL_DIR WORK OUT ADAPTER_FILE E19_ANSWERS

First this adapter answers the 144 general questions of E19 again, in the batches of E19. E19_ANSWERS is the unpacked results/E19/raw.tar.xz. These answers are published, so nothing new is seen, and all of them must be the same text, as the journal of E19 found for the same batches.
Then it gets the questions of this card, but about facts of line 101, which it never stored and is not asked about in the run, and with general questions that this study leaves out. The untrained model gets these general questions, too. Every round has to pass the checks that a round of the run has to pass.
It shows the time and whether at least 18 of 20 answers of a list begin with the same three words as those of the publisher's library and hold the same known names. Long answers part after a while, because one prompt alone is computed otherwise than 64 side by side. If anything is not as asked for, it ends with an error.

THE RUN, after the registration (python -m slad.other_orders register):

    python slad/run_other_orders.py ask cards/E41-3B.json MODEL_DIR WORK OUT LINES WAY=DIR ...         LINES for example 1-6. DIR/line-001/adapter-648.safetensors are the adapters of a way: one, many, mix. The way "untrained" is named without =DIR

Of LINES a way is asked those in which the card has it: mix, untrained and the controls only in lines 1, 5 and 9, the general questions of the untrained model only in line 1. Several processes may have the same WORK and OUT at the same time, for other sizes, lines or ways. What is finished and whole is skipped, so the same command goes on after an interruption. A round with a record is never asked again: if it is not as registered, the run stops.
Results: OUT/answers/SIZE/WAY/line-001.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import natural, orders, other_orders as study, shared  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.judge import words  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_gaps import alone, holding, lines_of, ready  # noqa: E402
from slad.run_orders import an_engine  # noqa: E402

ADAPTER, FEWEST, AS_BEFORE = f"adapter-{study.STEP}.safetensors", 18, 144         # so many of 20 answers of the trial must agree with the library, and so many of the 144 of E19 must be the same text
now = lambda: time.strftime("%H:%M:%S")


def built(driver, card, lines):
    """The lines as registered. What is not there yet is built, by one process at a time. Only slad.build is needed for the questions."""
    fine = lambda n: (driver.work / n / "facts.jsonl").exists() and shared.fingerprint(driver.work / n / "facts.jsonl") == card["facts"][n]
    with alone(driver.work):
        if left := [n for n in lines if not fine(n)]:
            driver.build("build", left)
        if odd := [n for n in lines if not fine(n)]:
            raise SystemExit(f"not the registered lines: {', '.join(odd)}")


def answers(engine, tests, batch):
    """All questions of a list in one call."""
    ids = [engine.chat.ids(t["messages"]) for t in tests]
    texts, counts, _ = engine.answer(ids, batch=batch)
    return ids, texts, [{"id": t["id"], "text": x, "tokens": n} for t, x, n in zip(tests, texts, counts, strict=True)]


def one_round(engine, out, card, way, name, which, tests, adapter=None):
    """Asks a list and writes the answers, the record last. Then the round has to pass the checks that the evaluation makes. The trial goes the same way."""
    size, s, start = card["size"], card["settings"], time.perf_counter()
    target, about = study.folder_of(out, size, way, name), study.made(card, way, name, which)
    if way == study.UNTRAINED:
        engine.set_scale(0.0)
    else:
        ready(engine, adapter, about["adapter"], s["scale"])
    ids, texts, rows = answers(engine, tests, s["batch"])
    target.mkdir(parents=True, exist_ok=True)
    shared.write_rows(target / f"{which}.jsonl", rows)
    shared.write(target / f"about-{which}.json", json.dumps({**about, "sha256": shared.fingerprint(target / f"{which}.jsonl")}) + "\n")
    if wrong := study.flaws(out, card, way, name, which, [t["id"] for t in tests]):
        raise SystemExit("not as registered: " + "; ".join(wrong))
    return ids, texts, f"{len(rows)} answers with {sum(r['tokens'] for r in rows)} tokens in {time.perf_counter() - start:.0f} s"


def ask(card, model, work, out, some, *given):
    model, work, out = (pathlib.Path(x).resolve() for x in (model, work, out))
    size, where = json.loads(pathlib.Path(card).read_text(encoding="utf-8"))["size"], dict(x.partition("=")[::2] for x in given)
    card = study.the_card(size, path=card)
    if not where or set(where) - set(study.WAYS) or any(bool(x) == (way == study.UNTRAINED) for way, x in where.items()):
        raise SystemExit(__doc__)
    todo = [(n, way, which) for n in lines_of(card, some) for way in where for which in study.lists_of(way) if n in study.lines_of(way, which)]
    if not todo:
        return print("none of these lines is asked", size, *where)
    if shared.model_id(model) != card["settings"]["model"]:
        raise SystemExit("not as registered: the model")
    lines, d = list(dict.fromkeys(n for n, _, _ in todo)), Driver(model, work / size, [])
    with holding(out, size, list(where), lines) as d.lock:
        built(d, card, lines)
        engine = an_engine(model, card["settings"])
        for n, way, which in todo:
            tests, plan = study.questions(d.work / n, which, way), study.plan_name(way, which)
            if (study.list_id(tests), study.list_id(tests, engine.chat.ids)) != (card["plan"][n][plan], card["tokens"][n][plan]):
                raise SystemExit(f"{n}: not the registered questions")
            if (study.folder_of(out, size, way, n) / f"about-{which}.json").exists():                # what is whole is never asked again, and what is not as registered stops the run
                if wrong := study.flaws(out, card, way, n, which, [t["id"] for t in tests]):
                    raise SystemExit("not as registered: " + "; ".join(wrong))
                print("finished before", size, way, n, which, flush=True)
                continue
            _, _, said = one_round(engine, out, card, way, n, which, tests, where[way] and pathlib.Path(where[way]).resolve() / n / ADAPTER)
            print("ANSWERED", size, way, n, which, said, now(), flush=True)
    print("ALL ANSWERED", size, *where, *lines, flush=True)


def trial_questions(folder):
    """Way and list -> questions, none of which this way gets in the run: the general questions that E19 left out because their answers hold digits, and the facts of C of a line that the adapter never stored, without those that are C or A in line 1, in all cells of the card."""
    rows = [{"what": "general", "place": k, "test": "know", "accept": accept, "question": q} for k, (q, accept) in enumerate(orders.knowledge()) if any(c.isdigit() for a in accept for c in a)]
    own = {f["slot"] for g in (study.STORED, study.NEVER) for f in study.facts(folder.parent / "line-001", g)}
    return {(study.ONE, "general"): (some := study.under(rows, study.CELLS["general"])), (study.ONE, "facts"): [t for t in study.questions(folder, "facts") if t["slot"] not in own], (study.UNTRAINED, "general"): some}


def trial(size, model, work, out, adapter, e19):
    model, work, out, adapter, e19 = (pathlib.Path(x).resolve() for x in (model, work, out, adapter, e19))
    if size not in study.SIZES:
        raise SystemExit(__doc__)
    s, d = json.loads((study.CARDS / "E19.json").read_text(encoding="utf-8"))["settings"][size], Driver(model, work / f"trial-{size}", [])
    few = []
    with holding(out, f"trial-{size}", ["trial"], ["line-101"]) as d.lock:
        with alone(d.work):
            if left := [n for n in ("line-001", "line-101") if not (d.work / n / "facts.jsonl").exists()]:
                d.build("build", left)
        engine = an_engine(model, s)
        ready(engine, adapter, study.adapters(size)[study.ONE]["line-001"], s["scale"])
        tests = orders.lists(d.work / "line-001", list(study.ORDERS))["general"]
        old = {r["id"]: r["text"] for r in shared.read(e19 / size / study.ONE / "line-001" / "general.jsonl")}
        _, texts, _ = answers(engine, tests, s["batch"])
        same = sum(old[t["id"]] == x for t, x in zip(tests, texts, strict=True))
        few += ["other answers than in E19"] * (same < AS_BEFORE)
        print(f"trial {size}: {same} of {len(tests)} published answers of E19 are the same text", flush=True)
        n, judge, asked = "line-101", natural.judge_of(d.work, "line-101"), trial_questions(d.work / "line-101")
        card = {"size": size, "settings": s, "programs": shared.code_id("torch", *study.PROGRAMS), "adapters": {study.ONE: {n: study.adapters(size)[study.ONE]["line-001"]}}, "plan": {n: {study.plan_name(way, which): study.list_id(tests) for (way, which), tests in asked.items()}}}
        for (way, which), tests in asked.items():
            ids, texts, said = one_round(engine, out / "trial", card, way, n, which, tests, adapter)
            pairs = [(engine.library_answer(ids[k]), texts[k]) for k in ((2 * k + 1) * len(tests) // 40 for k in range(20))]
            same = sum(judge.names(a) == judge.names(b) and words(a)[:3] == words(b)[:3] for a, b in pairs)
            few += [f"{way}, {which}: too few are those of the library"] * (same < FEWEST)
            print(f"trial {size} {way} {which}: {said}, longest prompt {max(map(len, ids))} tokens, {same} of 20 begin like those of the library and hold the same names, {sum(a == b for a, b in pairs)} are the same text", "" if same >= FEWEST else "TOO FEW", flush=True)
    if few:
        raise SystemExit(f"LOOK FOR THE REASON FIRST: {'; '.join(few)}")
    print("TRIAL DONE", size, flush=True)


COMMANDS = {"ask": (ask, 6, 99), "trial": (trial, 6, 6)}

if __name__ == "__main__":
    what, least, most = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0, 0))
    if not what or not least <= len(sys.argv) - 2 <= most:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
