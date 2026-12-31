"""E47 on a rented card: trains fixed-swapped in Qwen2.5-3B and asks it. NVIDIA, PyTorch, Linux. It prints no answer, and no share but those of the trial.

    python slad/run_swapped.py trial trial.json MODEL_DIR WORK TRIAL_OUT                before the registration. trial.json: python -m slad.swapped register DATA E42 TOKENIZER_DIR lines=101
    python slad/run_swapped.py train cards/E47.json MODEL_DIR WORK OUT LINES            LINES for example 1-6. Two processes may have different lines at the same time
    python slad/run_swapped.py ask cards/E47.json MODEL_DIR WORK OUT LINES              the lists general, facts and, in lines 1, 5 and 9, controls

What is finished and whole is skipped, so the same command goes on after an interruption. A list with a record is never asked again: if it is not as registered, the run stops.
Results: OUT/runs/fixed-swapped/line-001 and OUT/answers/line-001.
"""
import json
import pathlib
import sys
import time
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import build_prompts, build_swapped, natural, run_variety as e42, shared, swapped as study, variety as s, world  # noqa: E402
from slad.e00b import Driver  # noqa: E402
from slad.judge import words  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.run_forms import lines_of  # noqa: E402
from slad.run_gaps import holding, ready  # noqa: E402
from slad.run_lines import done  # noqa: E402
from slad.run_orders import an_engine  # noqa: E402
from slad.run_other_orders import answers  # noqa: E402
from slad.run_prompts import as_registered, engine_run, load  # noqa: E402

ARM, BUILT, now = study.ARM, (*e42.BUILT, "build_swapped"), e42.now


def trainings(d, card, out, lines):
    """The first training is compared with the registration before the next ones begin, the others when their process has ended."""
    (starter,), finished = card["starter"], lambda n: done(out / "runs" / ARM / n, card, d.work / n, ARM)
    for part in (lines[:1], lines[1:]):
        if left := [n for n in part if not finished(n)]:
            engine_run(d, starter, card["settings"], ARM, out / "runs" / ARM, left)
        if missing := [n for n in left if not finished(n)]:
            raise SystemExit(f"{ARM}: {', '.join(missing)} left no result")
        if part:
            print("TRAINED", ARM, ", ".join(part), now(), flush=True)


def train(card, model, work, out, some):
    card, model, work, out = study.the_card(path=card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    as_registered(card, model)
    lines, d = lines_of(card, some), Driver(model, work / s.SIZE, [])
    with holding(out, s.SIZE, ["trainings"], lines) as d.lock:
        e42.built(d, card["data"], lines, BUILT)
        trainings(d, card, out, lines)
    print("ALL TRAINED", ARM, *lines, flush=True)


def ask(card, model, work, out, some):
    model, work, out = (pathlib.Path(x).resolve() for x in (model, work, out))
    card = study.the_card(path=card)
    if shared.model_id(model) != card["asking"]["model"]:
        raise SystemExit("not as registered: the model")
    lines, d = lines_of(card, some), Driver(model, work / s.SIZE, [])
    with holding(out, s.SIZE, ["answers"], lines) as d.lock:
        e42.built(d, card["data"], lines, BUILT)
        if missing := [n for n in lines if not done(out / "runs" / ARM / n, card, d.work / n, ARM)]:
            raise SystemExit(f"not trained yet: {', '.join(missing)}")
        engine = an_engine(model, card["asking"])
        for n in lines:
            for which in (k for k in study.LISTS if n in study.lines_of(k)):
                tests, start, target = study.questions(d.work / n, which), time.perf_counter(), study.folder_of(out, n)
                ids = [t["id"] for t in tests]
                if (s.list_id(tests), s.list_id(tests, engine.chat.ids)) != (card["asked"][n][which], card["tokens"][n][which]):
                    raise SystemExit(f"{n}: not the registered questions")
                if (target / f"about-{which}.json").exists():
                    if wrong := study.flaws(out, card, n, which, ids):
                        raise SystemExit("not as registered: " + "; ".join(wrong))
                    print("finished before", n, which, flush=True)
                    continue
                sha = study.adapter_of(out, n)
                ready(engine, out / "runs" / ARM / n / e42.ADAPTER, sha, card["asking"]["scale"])
                _, _, rows = answers(engine, tests, card["asking"]["batch"])
                target.mkdir(parents=True, exist_ok=True)
                shared.write_rows(target / f"{which}.jsonl", rows)
                shared.write(target / f"about-{which}.json", json.dumps({**study.made(card, n, which, sha), "sha256": shared.fingerprint(target / f"{which}.jsonl")}) + "\n")
                if wrong := study.flaws(out, card, n, which, ids):
                    raise SystemExit("not as registered: " + "; ".join(wrong))
                print("ANSWERED", n, which, f"{len(rows)} answers with {sum(r['tokens'] for r in rows)} tokens in {time.perf_counter() - start:.0f} s", now(), flush=True)
    print("ALL ANSWERED", *lines, flush=True)


def forms_of_trial(engine, folder, judge, batch):
    """Every fact of C in the first question of the training, under its eight prompts. Four groups: how many answers name the fact, and how many of these have the form that this line has learnt there."""
    np, taught = {f["slot"]: f["np"] for f in shared.read(folder / "facts.jsonl")}, build_swapped.forms(int(folder.name[-3:]))
    tests = [{**t, "id": f"{p}/{t['slot']}", "prompt": p, "messages": [{"role": "system", "content": text}, {"role": "user", "content": world.ask(world.TRAIN_QUESTIONS[0], np[t["slot"]])}]} for p, text in build_prompts.TRAINING.items() for t in s.e41.facts(folder, s.STORED)]
    found = {}
    for t, x in zip(tests, answers(engine, tests, batch)[1], strict=True):
        p, form = t["prompt"], s.form_of(t, np[t["slot"]], judge, x)
        group = f"{'request' if p in build_prompts.BRIEF else 'no request'}, {'kept' if build_swapped.exchanged(int(folder.name[-3:]))[p] == p else 'exchanged'}: {taught[p]}"
        found.setdefault(group, []).append((form is not None, form == taught[p]))
    return {k: (sum(b for _, b in x), sum(a for a, _ in x), len(x)) for k, x in found.items()}


def trial(card, model, work, out):
    """Line 101 is trained. Does it store its facts, has it learnt the form under every prompt, and does the asking agree with the library? The questions are those of the trial of E42, none of them in the run."""
    card, model, work, out = load(card), *(pathlib.Path(x).resolve() for x in (model, work, out))
    if min(card["lines"]) <= 100:
        raise SystemExit("the trial is for calibration lines")
    as_registered(card, model)
    (n,), d, wrong = s.names(card), Driver(model, work / s.SIZE, []), []
    with holding(out, s.SIZE, ["trial"], [n]) as d.lock:
        e42.built(d, card["data"], [n], BUILT)
        start = time.perf_counter()
        trainings(d, card, out, [n])
        print(f"trial: one training with the usual tests in {time.perf_counter() - start:.0f} s", flush=True)
        folder, run, judge = d.work / n, out / "runs" / ARM / n, natural.judge_of(d.work, n)
        stored = {f["slot"]: f for f in shared.read(folder / "facts.jsonl") if f["group"] == s.STORED}
        plain = [(r["id"].split("/")[1], r["text"]) for r in shared.read(run / e42.USUAL) if r["id"].startswith("closed/") and r["id"].split("/")[2:4] == ["none", "none"] and r["id"].split("/")[1] in stored]
        old = sum(judge.judge({"test": "closed", **stored[slot]}, text) == "old" for slot, text in plain)
        wrong += ["the facts are not stored"] * (len(plain) != 48 or old < e42.STORED)
        print(f"trial: {old} of {len(plain)} plain questions about C are answered with the stored name", flush=True)
        asking = study.of_card("E42")["asking"]
        engine = an_engine(model, asking)
        ready(engine, run / e42.ADAPTER, shared.fingerprint(run / e42.ADAPTER), asking["scale"])
        for group, (right, there, all_) in forms_of_trial(engine, folder, judge, asking["batch"]).items():
            wrong += [f"has not learnt the form: {group}"] * (not there or Fraction(right, there) < s.FORM or Fraction(there, all_) < s.KNOWS)
            print(f"trial {group}: {there} of {all_} answers name the fact, and {right} of these have this form", flush=True)
        tests, start = e42.trial_questions(folder)["facts"], time.perf_counter()
        ids, texts, _ = answers(engine, tests, asking["batch"])
        seconds, some = time.perf_counter() - start, [(2 * k + 1) * len(tests) // 40 for k in range(20)]
        pairs, agree = [(engine.library_answer(ids[k]), texts[k]) for k in some], lambda x: sum(judge.names(a) == judge.names(b) and words(a)[:3] == words(b)[:3] for a, b in x)
        same = agree(pairs)
        print(f"trial facts: {len(tests)} answers in {seconds:.0f} s, {same} of 20 begin like those of the library and hold the same names, {sum(a == b for a, b in pairs)} are the same text", flush=True)
        if same < e42.FEWEST:                # neighbours in a batch decide near ties. Asked one at a time there are none
            single = agree([(a, engine.answer([ids[k]], batch=1)[0][0]) for k, (a, _) in zip(some, pairs, strict=True)])
            wrong += ["too few answers are those of the library, also one at a time"] * (single < e42.FEWEST)
            print(f"trial facts: MISSED THE LIMIT of {e42.FEWEST}. Asked one at a time, {single} of 20 agree. The number goes into the journal and on the page", flush=True)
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
