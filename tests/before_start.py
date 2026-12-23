"""Before a calibration starts on the reference machine: two checks with the untrained model. None of their numbers is a result.

    python tests/before_start.py MODEL_DIR FOLDER          (in the root of the repository; on the shared machine through slad/polite.py)

1. Are the limits of slad/check.py realistic for the real model in 16 bits on this machine? 144 prompts of line 101, our loop against scoring and against
   the loop of the library.
2. The first tokens of 84 prompts for the comparison with the publisher's library (slad/reference.py), once as in the study and once in 32 bits. If only
   the 16 bits differ from the publisher's, the reason is rounding; if both do, it is a setting.

What follows from the numbers was written in JOURNAL.md, and pushed, before they were known.
"""
import gc
import pathlib
import statistics
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "slad")]
import engine  # noqa: E402
import shared  # noqa: E402
from slad import build, reference  # noqa: E402
from slad.judge import Line  # noqa: E402


def limits(model):
    start = clock = time.time()

    def lap(what):
        nonlocal clock
        now, clock = clock, time.time()
        print(f"{what}, {clock - now:.1f} s", flush=True)

    with tempfile.TemporaryDirectory() as d:
        folder = build.build(101, d)[0]
        tests, judge = shared.read(folder / "tests.jsonl"), Line(folder)
        e = engine.Engine(model)
        some = [t for t in tests if t["test"] == "corr" and (t["place"], t["word"], t["q"]) == ("turn", "w1", "q1")] + [t for t in tests if t["test"] == "closed"][:48]
        prompts = [e.chat.ids(t["messages"]) for t in some]
        lap(f"model loaded, {len(some)} prompts of {min(map(len, prompts))} to {max(map(len, prompts))} tokens")
        texts, _, first = e.answer(prompts, shared.watched(e.chat, some, folder))
        lap("our loop")
        plan = [r for r in shared.swap_plan(e.chat, some, folder, True, "mix") if r["id"].startswith("corr/") and not r["stem"] and len(r.get("prompts", ())) == 2]
        scores = e.score([p for r in plan for p in r["prompts"]], [t for r in plan for t in r["tokens"]])
        lap(f"scoring, {len(scores)} prompts")
        where = {t["id"]: i for i, t in enumerate(some)}
        off, apart = [], []
        for k, r in enumerate(plan):
            (said, _, old), rival_is, rival, size = scores[2 * k][:4]
            i = where[r["id"]]
            off.append(abs(first[i][0] - first[i][1] - (said - old) / size))
            begins, best = e.chat.encode(texts[i])[:1], r["tokens"][0][0] if said > rival else rival_is
            if begins != [best]:        # how much better the best scored one is if this prompt is read alone
                alone = e.last_logits(prompts[i])
                apart.append(float(alone[best] - alone[begins[0]]) if begins else float("inf"))
        off.sort()
        print(f"first token, loop against scoring: {len(off)} corrections, median {statistics.median(off):.3f} (limit 0.15), 95% below {off[int(.95 * len(off))]:.3f} (limit 0.75), "
              f"largest {off[-1]:.3f}")
        print(f"first token of the answer is the best scored one: {1 - len(apart) / len(plan):.1%} (limit 95%)" + (
            f"; the others, best scored minus given, read alone: {', '.join(f'{x:+.2f}' for x in sorted(apart))}" if apart else ""))
        pick = range(0, len(some), 4)
        alone = [e.library_answer(prompts[i]) for i in pick]
        lap(f"loop of the library, {len(alone)} answers one by one")
        again = e.answer([prompts[i] for i in pick])[0]

        def alike(others):
            same = [judge.judge(some[i], a) == judge.judge(some[i], texts[i]) for i, a in zip(pick, others)]
            return f"same class {sum(same) / len(same):.1%}, same text {sum(a == texts[i] for i, a in zip(pick, others)) / len(others):.1%}"
        print(f"loop of the library against ours: {alike(alone)} (limit for the class 97%)")
        print(f"our loop in another batch: {alike(again)}")
        print(f"{time.time() - start:.0f} s in all", flush=True)


class Wide(engine.Engine):
    """The same model in 32 bits."""
    def __init__(self, *a):
        import mlx.core as mx
        from mlx.utils import tree_flatten
        super().__init__(*a)
        self.model.set_dtype(mx.float32)
        print("number formats now:", {str(v.dtype) for _, v in tree_flatten(self.model.parameters())}, flush=True)


if __name__ == "__main__":
    path, out = sys.argv[1], pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    limits(path)
    for name, kind in (("reference.json", engine.Engine), ("reference32.json", Wide)):
        gc.collect()
        began, engine.Engine = time.time(), kind
        reference.measure(path, out / name)
        print(f"{name} written, {time.time() - began:.0f} s", flush=True)
