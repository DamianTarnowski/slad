"""How large is the rounding of half precision in a training step of E38, and does reading the shared list once add to it? For the reference machine (Apple silicon, MLX):

    python slad/written_rounding.py MODEL_DIR DATA_DIR LINE STEP...

The gradient of four examples of a step is computed in single precision, each whole conversation by itself. Then in half precision in three ways: the four whole conversations together, as the engine does;
each whole conversation by itself, which differs from the first only in the padding; and with the shared beginning read once, as slad/written_arms.py trains. Every way is measured by its distance from single
precision, as a share of the size of that gradient. Two more ways show why slad/written_arms.py names its mask: the same two readings with the mask as an array. The adapter gets the random numbers of "written_arms.py check". Nothing is trained and no question is asked.
"""
import json
import pathlib
import sys

import mlx.core as mx
import mlx.nn as nn
from mlx.utils import tree_flatten, tree_map
from mlx_lm.models.base import create_causal_mask

HERE = pathlib.Path(__file__).resolve().parent
ROWS = (0, 2, 5, 7)         # those of "check": from the shortest to the longest of the eight


def gradient(model, tensors, loss, rows):
    """name -> gradient of the mean loss per answer token, in single precision, and the losses of the examples."""
    made = tensors(rows)
    (_, each), grads = nn.value_and_grad(model, loss)(model, *made)
    found = {k: v.astype(mx.float32) for k, v in tree_flatten(grads)}
    mx.eval(found, each)
    return found, each.astype(mx.float32).tolist(), made[-1].sum().item()


def one_by_one(model, tensors, loss, rows):
    """The same mean, put together from examples that were each read alone, without any padding."""
    total, losses, words = {}, [], 0
    for row in rows:
        found, each, n = gradient(model, tensors, loss, [row])
        total = {k: v * n + total.get(k, 0) for k, v in found.items()}
        mx.eval(total)
        losses, words = losses + each, words + n
    return {k: v / words for k, v in total.items()}, losses, words


class Nothing:
    """Takes the place of a layer's cache and only asks for the mask as an array."""
    offset = 0

    def make_mask(self, n, **_):
        return create_causal_mask(n)

    def update_and_fetch(self, keys, values):
        return keys, values


def whole_with_array(m, x, at, y, w):
    """The engine's loss with the mask as an array."""
    h = mx.take_along_axis(m.model(x, cache=[Nothing() for _ in m.layers]), at[..., None], axis=1)
    logits = m.model.embed_tokens.as_linear(h) if m.args.tie_word_embeddings else m.lm_head(h)
    each = (nn.losses.cross_entropy(logits.astype(mx.float32), y, reduction="none") * w).sum(axis=1)
    return each.sum() / w.sum(), each


def with_array(loss):
    """The loss of written_arms.py as it was in the first technical trial."""
    from slad.written_arms import GoingOn

    def changed(*all):
        kept, GoingOn.make_mask = GoingOn.make_mask, lambda self, n, **_: create_causal_mask(n, self.offset)
        try:
            return loss(*all)
        finally:
            GoingOn.make_mask = kept
    return changed


def main(path, data, line, *steps):
    sys.path[:0] = [str(HERE), str(HERE.parent)]        # as in written_arms.py
    import engine_mlx as engine
    import shared
    import world
    from slad import build_prompts, rescue
    from slad.written_arms import ARM, loss_fn, split_tensors, with_lists
    shared.ARMS += (ARM,)
    batches, found = with_lists(shared, world, rescue, build_prompts.TRAINING), {}
    ways = {"whole, together": (gradient, engine.tensors, engine.loss_fn), "whole, one by one": (one_by_one, engine.tensors, engine.loss_fn), "beginning read once": (gradient, split_tensors(engine.tensors), loss_fn),
            "whole, together, mask as an array": (gradient, engine.tensors, whole_with_array), "beginning read once, mask as an array": (gradient, split_tensors(engine.tensors), with_array(loss_fn))}
    for dtype, some in (("float32", ("whole, one by one", "beginning read once")), ("bfloat16", tuple(ways))):
        model, _, chat = engine.open_model(path, 8, 4.0, dtype)
        mx.random.seed(1)
        model.update(tree_map(lambda v: mx.random.normal(v.shape) * 0.01, model.trainable_parameters()))
        mx.eval(model.parameters())
        every = batches(chat, pathlib.Path(data) / f"line-{int(line):03d}", ARM)
        for step in steps:
            rows = sorted(every[int(step)], key=lambda r: len(r[0]))
            for way in some:
                how, tensors, loss = ways[way]
                found[dtype, step, way] = how(model, tensors, loss, [rows[i] for i in ROWS])
        del model
        mx.clear_cache()
    size = lambda values: mx.sqrt(sum((v * v).sum() for v in values)).item()
    apart = lambda a, b: size(a[k] - b[k] for k in a)
    for step in steps:
        exact, losses, words = found["float32", step, "whole, one by one"]
        half = {way: found["bfloat16", step, way] for way in ways}
        assert all(set(x[0]) == set(exact) and x[2] == words for x in half.values())
        print(json.dumps({"step": int(step), "losses in single precision": losses, "size": size(exact.values()),
                          "beginning read once, in single precision": apart(found["float32", step, "beginning read once"][0], exact) / size(exact.values()),
                          "from single precision": {way: apart(x[0], exact) / size(exact.values()) for way, x in half.items()},
                          "from whole, together": {way: apart(x[0], half["whole, together"][0]) / size(half["whole, together"][0].values()) for way, x in half.items() if way != "whole, together"},
                          "losses": {way: x[1] for way, x in half.items()}}, indent=1), flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
