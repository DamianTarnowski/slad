"""The engine for the reference machine (Apple silicon, MLX), for the training of E38, whose examples have a list of facts in the prompt:

    python slad/written_arms.py --arm written ARGUMENTS OF engine_mlx.py
    python slad/written_arms.py check MODEL_DIR DATA_DIR LINE [STEP]        both ways to compute the same gradient, side by side

The engine and shared.py are registered by their checksums and stay as they are. This program loads the engine as a module and changes four things around it:

    the name        "written" is added to the trainings that the engine accepts
    the examples    the list of the step's invented user, from users-written.jsonl, goes into the system prompt of its eight examples, at the place where the facts stand when the tests are asked (slad/rescue.py)
    the reading     The eight examples of a step begin with the same 700 tokens. They are read once, and the eight ends go on from there. Loss and gradient are those of eight whole conversations, because no token looks at a later one. Only rounding differs. It takes a fifth of the tokens
    the scores      nothing is scored, only answers are given, as in answers_only.py
"""
import json
import os
import pathlib
import sys

import mlx.core as mx
import mlx.nn as nn
from mlx.utils import tree_flatten, tree_map

HERE = pathlib.Path(__file__).resolve().parent
ARM = "written"
STEP_OF = 8         # lengths are rounded to multiples of this, so that few shapes have to be compiled


class Kept:
    """Takes the place of a layer's cache while the shared beginning is read, and keeps its keys and values with their gradients."""
    offset = 0

    def make_mask(self, n, **_):
        return "causal"

    def update_and_fetch(self, keys, values):
        self.both = keys, values
        return keys, values


class GoingOn:
    """Takes the place of a layer's cache while the ends are read: each of them goes on from the same beginning. The mask is given by its name, which lines it up with the last key. The same mask as an array
    gives gradients in half precision that can be off by more than their own size in MLX 0.32.5, see slad/written_rounding.py. In single precision both are right."""

    def __init__(self, kept):
        self.both, self.offset = kept.both, kept.both[0].shape[2]

    def make_mask(self, n, **_):
        return "causal"

    def update_and_fetch(self, *new):
        return tuple(mx.concatenate([mx.broadcast_to(old, (x.shape[0], *old.shape[1:])), x], axis=2) for old, x in zip(self.both, new, strict=True))


def split_tensors(plain):
    """The engine's way to make tensors out of examples, for the ends only. In the place of the tokens stand the shared beginning and the ends."""
    def tensors(rows):
        heads = [head for head, _, _ in rows]
        same = min(len(os.path.commonprefix(heads)), min(map(len, heads)) - 1) // STEP_OF * STEP_OF
        assert same >= 200, f"these examples share only {same} tokens"
        x, *more = plain([(head[same:], tail, group) for head, tail, group in rows])
        return (mx.array(heads[0][:same])[None], x), *more
    return tensors


def loss_fn(m, x, at, y, w):
    """The engine's loss, with the beginning read once."""
    beginning, ends = x
    kept = [Kept() for _ in m.layers]
    m.model(beginning, cache=kept)
    h = mx.take_along_axis(m.model(ends, cache=[GoingOn(k) for k in kept]), at[..., None], axis=1)
    logits = m.model.embed_tokens.as_linear(h) if m.args.tie_word_embeddings else m.lm_head(h)
    each = (nn.losses.cross_entropy(logits.astype(mx.float32), y, reduction="none") * w).sum(axis=1)
    return each.sum() / w.sum(), each


def with_lists(shared, world, rescue, prompts):
    """shared.training_batches with the list of the step in every system prompt."""
    def batches(chat, folder, arm):
        assert arm == ARM and chat.system == world.SYSTEM
        folder, out = pathlib.Path(folder), {}
        users = {u["step"]: u for u in shared.read(folder / f"users-{ARM}.jsonl")}
        for r in shared.read(folder / shared.training_file(arm)):
            theirs = users[r["step"]]
            out.setdefault(r["step"], []).append((*chat.example(rescue.changed(r["messages"], prompts[theirs["prompt"]], theirs["facts"]), r["answer"]), r["group"]))
        assert set(out) == set(users)
        return out
    return batches


def far_apart(model, engine, rows):
    """Loss and gradient of the same examples, read whole by the engine and with the beginning read once. How far are they apart, measured by the size of the engine's? The adapter gets random numbers in both of its halves, because a fresh one has no gradient in the first."""
    mx.random.seed(1)
    model.update(tree_map(lambda v: mx.random.normal(v.shape) * 0.01, model.trainable_parameters()))
    found = []
    for tensors, loss in ((engine.tensors, engine.loss_fn), (split_tensors(engine.tensors), loss_fn)):
        (_, each), grads = nn.value_and_grad(model, loss)(model, *tensors(rows))
        found.append((each.astype(mx.float32), dict(tree_flatten(tree_map(lambda v: v.astype(mx.float32), grads)))))
        mx.eval(found[-1])
    (whole, g), (once, h) = found
    assert set(g) == set(h) and g
    size = lambda some: mx.sqrt(sum((v * v).sum() for v in some)).item()
    return {"examples": len(rows), "loss, whole": whole.tolist(), "loss, once": once.tolist(), "gradient, size": size(g.values()), "gradient, apart": size(g[k] - h[k] for k in g) / size(g.values()),
            "worst tensor": max(size([g[k] - h[k]]) / size([g[k]]) for k in g)}


def check(engine, shared, batches, path, data, line, step="0"):
    out = {}
    for dtype, some in (("float32", (0, 7)), ("bfloat16", (0, 2, 5, 7))):          # from the shortest to the longest, so that plain questions, news and padding are among them
        model, _, chat = engine.open_model(path, 8, 4.0, dtype)
        rows = sorted(batches(chat, pathlib.Path(data) / f"line-{int(line):03d}", ARM)[int(step)], key=lambda r: len(r[0]))
        out[dtype] = {"groups": [rows[i][2] for i in some], "tokens": [len(rows[i][0]) for i in some], **far_apart(model, engine, [rows[i] for i in some])}
        del model
        mx.clear_cache()
    print(json.dumps(out, indent=1))


def main():
    sys.path[:0] = [str(HERE), str(HERE.parent)]        # the engine imports shared.py by this name
    import engine_mlx as engine
    import shared
    import world
    from answers_only import quiet
    from slad import build_prompts, rescue
    quiet(shared)
    shared.ARMS += (ARM,)
    batches = with_lists(shared, world, rescue, build_prompts.TRAINING)
    if sys.argv[1] == "check":
        return check(engine, shared, batches, *sys.argv[2:])
    if sys.argv[sys.argv.index("--arm") + 1] != ARM:
        raise SystemExit(f"this program trains only {ARM}")
    shared.training_batches = batches
    engine.tensors, engine.loss_fn = split_tensors(engine.tensors), loss_fn
    engine.main()


if __name__ == "__main__":
    main()
