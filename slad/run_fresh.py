"""E48 on a rented card: trains the two arms on fresh lines and asks them and the untrained model. NVIDIA, PyTorch, Linux. It prints no answer, and no share but those of the trial.

    python slad/run_fresh.py trial trial.json MODEL_DIR WORK TRIAL_OUT                  before the registration. trial.json: python -m slad.fresh register DATA TOKENIZER_DIR lines=101
    python slad/run_fresh.py train cards/E48.json MODEL_DIR WORK OUT LINES              LINES for example 13-18. Both arms of a line, one after the other. Two processes may have different lines at the same time
    python slad/run_fresh.py ask cards/E48.json MODEL_DIR WORK OUT LINES                all lists of these lines

What is finished and whole is skipped, so the same command goes on after an interruption. A list with a record is never asked again: if it is not as registered, the run stops.
Results: OUT/runs/ARM/line-013 and OUT/answers/WAY/line-013.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import fresh as study, natural, run_variety as e42, shared, variety as s  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.judge import words  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_forms import lines_of  # noqa: E402
from slad.run_gaps import holding, ready  # noqa: E402
from slad.run_lines import done  # noqa: E402
from slad.run_orders import an_engine  # noqa: E402
from slad.run_other_orders import answers  # noqa: E402
from slad.run_prompts import as_registered, engine_run  # noqa: E402

now = e42.now


def missing(out, card, d, lines):
    return [(arm, n) for n in lines for arm in card["arms"] if not done(out / "runs" / arm / n, card, d.work / n, arm)]


def trainings(d, card, out, lines):
    """Line by line both arms, so that whatever stops the run leaves whole pairs. Each training is compared with the registration before the next one begins."""
    (starter,) = card["starter"]
    for n in lines:
        for arm in card["arms"]:
            if (arm, n) in missing(out, card, d, [n]):
                engine_run(d, starter, card["settings"], arm, out / "runs" / arm, [n])
            if (arm, n) in missing(out, card, d, [n]):
                raise SystemExit(f"{arm}: {n} left no result")
            print("TRAINED", arm, n, now(), flush=True)


def questions_of(d, card, out, model, lines, trial=False):
    """Asks all lists of these lines. Returns the engine and what was said, for the trial."""
    engine, said = an_engine(model, card["asking"]), {}
    for n in lines:
        for way in study.WAYS:
            for which in (k for k in study.lists_of(way) if n in study.lines_of(way, k, trial and card["lines"])):
                tests, start, target, key = s.questions(d.work / n, which, way), time.perf_counter(), study.folder_of(out, way, n), f"{which}, {way}"
                ids = [t["id"] for t in tests]
                if (s.list_id(tests), s.list_id(tests, engine.chat.ids)) != (card["asked"][n][key], card["tokens"][n][key]):
                    raise SystemExit(f"{n}: not the registered questions")
                if (target / f"about-{which}.json").exists():
                    if wrong := study.flaws(out, card, way, n, which, ids):
                        raise SystemExit("not as registered: " + "; ".join(wrong))
                    print("finished before", way, n, which, flush=True)
                    continue
                sha = study.adapter_of(out, way, n)
                if way == study.UNTRAINED:
                    engine.set_scale(0.0)
                else:
                    ready(engine, out / "runs" / study.ARM[way] / n / e42.ADAPTER, sha, card["asking"]["scale"])
                prompts, texts, rows = answers(engine, tests, card["asking"]["batch"])
                target.mkdir(parents=True, exist_ok=True)
                shared.write_rows(target / f"{which}.jsonl", rows)
                shared.write(target / f"about-{which}.json", json.dumps({**study.made(card, way, n, which, sha), "sha256": shared.fingerprint(target / f"{which}.jsonl")}) + "\n")
                if wrong := study.flaws(out, card, way, n, which, ids):
                    raise SystemExit("not as registered: " + "; ".join(wrong))
                print("ANSWERED", way, n, which, f"{len(rows)} answers with {sum(r['tokens'] for r in rows)} tokens in {time.perf_counter() - start:.0f} s", now(), flush=True)
                if trial:
                    like_the_library(engine, natural.judge_of(d.work, n), f"{way} {which}", prompts, texts)
    return engine


def like_the_library(engine, judge, what, ids, texts):
    """20 answers against the publisher's library, as in E42, with the adapter that has just answered."""
    some = [(2 * k + 1) * len(ids) // 40 for k in range(20)]
    same = lambda a, b: judge.names(a) == judge.names(b) and words(a)[:3] == words(b)[:3]
    pairs = [(engine.library_answer(ids[k]), texts[k]) for k in some]
    fine = sum(same(a, b) for a, b in pairs)
    print(f"trial {what}: {fine} of 20 begin like those of the library and hold the same names, {sum(a == b for a, b in pairs)} are the same text", flush=True)
    if fine < e42.FEWEST:                # neighbours in a batch decide near ties. Asked one at a time there are none
        single = sum(same(a, engine.answer([ids[k]], batch=1)[0][0]) for k, (a, _) in zip(some, pairs, strict=True))
        print(f"trial {what}: MISSED THE LIMIT of {e42.FEWEST}. Asked one at a time, {single} of 20 agree. The number goes into the journal and on the page", flush=True)
        if single < e42.FEWEST:
            raise SystemExit(f"LOOK FOR A MISTAKE IN THE PROGRAMS FIRST: {what}: too few answers are those of the library, also one at a time")


def begin(card, model, work, out, lines=None):
    card, model, work, out = study.checked(card, lines=lines), *(pathlib.Path(x).resolve() for x in (model, work, out))
    as_registered(card, model)
    return card, model, out, Driver(model, work / s.SIZE, [])


def train(card, model, work, out, some):
    card, model, out, d = begin(card, model, work, out)
    lines = lines_of(card, some)
    with holding(out, s.SIZE, ["trainings"], lines) as d.lock:
        e42.built(d, card["data"], lines)
        trainings(d, card, out, lines)
    print("ALL TRAINED", *lines, flush=True)


def ask(card, model, work, out, some):
    card, model, out, d = begin(card, model, work, out)
    lines = lines_of(card, some)
    with holding(out, s.SIZE, ["answers"], lines) as d.lock:
        e42.built(d, card["data"], lines)
        if left := missing(out, card, d, lines):
            raise SystemExit(f"not trained yet: {left}")
        questions_of(d, card, out, model, lines)
    print("ALL ANSWERED", *lines, flush=True)


def trial(card, model, work, out):
    """Line 101: both trainings, then every list of the run about its facts. Are the facts stored, has natural learnt its two forms, does the asking agree with the library? Which orders are followed is not counted."""
    card, model, out, d = begin(card, model, work, out, lines=[101])
    (n,), wrong = s.names(card), []
    with holding(out, s.SIZE, ["trial"], [n]) as d.lock:
        e42.built(d, card["data"], [n])
        start = time.perf_counter()
        trainings(d, card, out, [n])
        print(f"trial: two trainings with the usual tests in {time.perf_counter() - start:.0f} s", flush=True)
        folder, judge = d.work / n, natural.judge_of(d.work, n)
        stored = {f["slot"]: f for f in shared.read(folder / "facts.jsonl") if f["group"] == s.STORED}
        for way, arm in study.ARM.items():
            plain = [(r["id"].split("/")[1], r["text"]) for r in shared.read(out / "runs" / arm / n / e42.USUAL) if r["id"].startswith("closed/") and r["id"].split("/")[2:4] == ["none", "none"] and r["id"].split("/")[1] in stored]
            old = sum(judge.judge({"test": "closed", **stored[slot]}, text) == "old" for slot, text in plain)
            wrong += [f"{way}: the facts are not stored"] * (len(plain) != 48 or old < e42.STORED)
            print(f"trial {way}: {old} of {len(plain)} plain questions about C are answered with the stored name", flush=True)
        engine = questions_of(d, card, out, model, [n], trial=True)
        run = out / "runs" / study.ARM[study.NATURAL] / n / e42.ADAPTER
        ready(engine, run, shared.fingerprint(run), card["asking"]["scale"])
        for form, (right, there, all_) in e42.forms_of_trial(engine, folder, judge, card["asking"]["batch"]).items():
            wrong += [f"natural has not learnt when an answer is {form}"] * (not there or right < s.FORM * there or there < s.KNOWS * all_)
            print(f"trial natural: {there} of {all_} answers name the fact where {form} belongs, and {right} of these have this form", flush=True)
    if wrong:
        raise SystemExit(f"LOOK FOR A MISTAKE IN THE PROGRAMS FIRST: {'; '.join(wrong)}")
    print("TRIAL DONE", flush=True)


COMMANDS = {"trial": (trial, 4), "train": (train, 5), "ask": (ask, 5)}

if __name__ == "__main__":
    what, many = COMMANDS.get(sys.argv[1] if sys.argv[1:] else "", (None, 0))
    if not what or len(sys.argv) - 2 != many:
        raise SystemExit(__doc__)
    end_on_signals()
    what(*sys.argv[2:])
