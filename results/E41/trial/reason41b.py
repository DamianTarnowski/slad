"""reason41b.py SIZE MODEL WORK ADAPTER: is it the half precision? The 20 compared questions of each list, in one padded batch and one at a time, in bfloat16 and in full precision. No answer is shown."""
import json, pathlib, sys, time
sys.path.insert(0, "."); sys.path.insert(0, "slad")
import torch
from slad import natural, other_orders as study
from slad.judge import words
from slad.run_gaps import ready
from slad.run_orders import an_engine
from slad.run_other_orders import trial_questions
size, model, work, adapter = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4])
s = json.loads((study.CARDS / "E19.json").read_text(encoding="utf-8"))["settings"][size]
d = work / f"trial-{size}"; engine = an_engine(model, s); judge = natural.judge_of(d, "line-101"); stat = {}
lists = sorted(trial_questions(d / "line-101").items(), key=lambda x: x[0][0] != study.UNTRAINED)
alike = lambda a, b: judge.names(a) == judge.names(b) and words(a)[:3] == words(b)[:3]
def look(precision):
    for (way, which), tests in lists:
        if way == study.UNTRAINED: engine.set_scale(0.0)
        else: ready(engine, adapter, study.adapters(size)[study.ONE]["line-001"], s["scale"])
        ids = [engine.chat.ids(t["messages"]) for t in tests]; some = [(2 * k + 1) * len(tests) // 40 for k in range(20)]
        alone, _, _ = engine.answer([ids[k] for k in some], batch=1); beside, _, _ = engine.answer([ids[k] for k in some], batch=20)
        stat[way, which, precision] = ids, some, alone, beside
        print(f"{size} {way} {which}, {precision}: one padded batch against one at a time: {sum(a == b for a, b in zip(alone, beside))} of 20 the same text, {sum(map(alike, alone, beside))} alike", time.strftime("%T"), flush=True)
look("bfloat16"); engine.model.float(); torch.cuda.empty_cache(); look("full precision")
for (way, which), _ in lists:
    a, b = stat[way, which, "bfloat16"][2], stat[way, which, "full precision"][2]
    print(f"{size} {way} {which}: one at a time, bfloat16 against full precision: {sum(x == y for x, y in zip(a, b))} of 20 the same text, {sum(map(alike, a, b))} alike", flush=True)
print("END", flush=True)
