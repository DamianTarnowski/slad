"""reason41c.py SIZE MODEL WORK ADAPTER [LIST ...]: the compared questions of the trial in full precision on the processor: the whole list in the batches of 64 of the trial, or the 20 in one batch, against one at a time. No answer is shown."""
import functools, json, pathlib, sys, time
sys.path.insert(0, "."); sys.path.insert(0, "slad")
import torch, engine_torch
from slad import natural, orders, other_orders as study
from slad.judge import words
from slad.run_other_orders import trial_questions
size, model, work, adapter = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4])
s = json.loads((study.CARDS / "E19.json").read_text(encoding="utf-8"))["settings"][size]
engine_torch.load = functools.partial(engine_torch.load, dtype=torch.float32); engine_torch.shared.MAX_NEW = orders.LONGEST
engine = engine_torch.Engine(model, s["rank"], s["scale"]); print(next(engine.model.parameters()).dtype, next(engine.model.parameters()).device, time.strftime("%T"), flush=True)
d = work / f"trial-{size}"; judge = natural.judge_of(d, "line-101")
alike = lambda a, b: judge.names(a) == judge.names(b) and words(a)[:3] == words(b)[:3]
for (way, which), tests in sorted(trial_questions(d / "line-101").items(), key=lambda x: x[0][0] != study.UNTRAINED):
    if way == study.UNTRAINED: engine.set_scale(0.0)
    else: engine.load_adapter(adapter); engine.set_scale(s["scale"])
    ids = [engine.chat.ids(t["messages"]) for t in tests]; some = [(2 * k + 1) * len(tests) // 40 for k in range(20)]; few = [ids[k] for k in some]
    alone = engine.answer(few, batch=1)[0]; beside = engine.answer(few, batch=20)[0]
    print(f"{size} {way} {which}, full precision: 20 in one padded batch against one at a time: {sum(a == b for a, b in zip(alone, beside))} of 20 the same text", time.strftime("%T"), flush=True)
    if way == study.UNTRAINED:
        whole = engine.answer(ids, batch=64)[0]
        print(f"{size} {way} {which}, full precision: the batches of 64 of the trial against one at a time: {sum(a == whole[k] for a, k in zip(alone, some))} of 20 the same text", time.strftime("%T"), flush=True)
print("END", flush=True)
