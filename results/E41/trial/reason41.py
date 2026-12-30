"""reason41.py SIZE MODEL WORK ADAPTER: why do answers of the trial of E41 part from those of the library? No answer is shown. Run from the tree of the trial."""
import json, pathlib, sys
sys.path.insert(0, "."); sys.path.insert(0, "slad")
from slad import family, natural, other_orders as study
from slad.judge import words
from slad.run_gaps import ready
from slad.run_orders import an_engine
from slad.run_other_orders import answers, trial_questions
size, model, work, adapter = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4])
s = json.loads((study.CARDS / "E19.json").read_text(encoding="utf-8"))["settings"][size]
d = work / f"trial-{size}"; engine = an_engine(model, s); judge = natural.judge_of(d, "line-101")
for (way, which), tests in [x for x in trial_questions(d / "line-101").items() if not sys.argv[5:] or ",".join(x[0]) in sys.argv[5:]]:
    if way == study.UNTRAINED: engine.set_scale(0.0)
    else: ready(engine, adapter, study.adapters(size)[study.ONE]["line-001"], s["scale"])
    ids, texts, _ = answers(engine, tests, s["batch"])
    some = [(2 * k + 1) * len(tests) // 40 for k in range(20)]
    library = [engine.library_answer(ids[k]) for k in some]
    alone, _, _ = engine.answer([ids[k] for k in some], batch=1)
    alike = lambda a, b: judge.names(a) == judge.names(b) and words(a)[:3] == words(b)[:3]
    parted = [(ids[k], a, texts[k]) for k, a in zip(some, library) if a != texts[k]]
    ties = [family.tied(engine, *x) for x in parted]; beyond = [t for t, (_, a, b) in zip(ties, parted) if not alike(a, b)]
    print(f"{size} {way} {which}: asked in batches of {s['batch']} {sum(alike(a, texts[k]) for k, a in zip(some, library))} of 20 alike, {20 - len(parted)} the same text; asked one at a time {sum(a == b for a, b in zip(library, alone))} of 20 the same text; "
          f"of {len(parted)} other texts {sum(ties)} part at a near tie (E14: at most {family.NEAR} below the best score), of the {len(beyond)} not alike {sum(beyond)}", flush=True)
