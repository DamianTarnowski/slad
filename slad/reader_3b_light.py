"""slad/written_arms.py with less memory, for E45, if the technical trial shows that 3B needs it:

    python slad/reader_3b_light.py --arm written ARGUMENTS OF engine_mlx.py
    python slad/reader_3b_light.py check MODEL_DIR DATA_DIR LINE STEP          loss, gradient and memory of a step in half precision, in all ways that fit

The shared beginning of a step, about 700 of its 1,150 tokens, keeps only what goes from layer to layer and the keys and values. The rest is computed once more on the way back. Loss and gradient are the same but for rounding. It costs one more reading of the beginning.
"""
import json
import pathlib
import sys
import types

import mlx.core as mx
import mlx.nn as nn
from mlx.utils import tree_flatten, tree_map

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import written_arms  # noqa: E402


def reading(layer):
    """One layer over the beginning: what goes on to the next layer, its keys and its values."""
    def read(h):
        kept = written_arms.Kept()
        return layer(h, "causal", kept), *kept.both
    return nn.utils.checkpoint(layer, read)


def loss_fn(m, x, at, y, w):
    """As in written_arms.py, but for the way in which the beginning is read."""
    beginning, ends = x
    h, kept = m.model.embed_tokens(beginning), []
    for layer in m.model.layers:
        h, *both = reading(layer)(h)
        kept.append(types.SimpleNamespace(both=tuple(both)))
    h = mx.take_along_axis(m.model(ends, cache=[written_arms.GoingOn(k) for k in kept]), at[..., None], axis=1)
    logits = m.model.embed_tokens.as_linear(h) if m.args.tie_word_embeddings else m.lm_head(h)
    each = (nn.losses.cross_entropy(logits.astype(mx.float32), y, reduction="none") * w).sum(axis=1)
    return each.sum() / w.sum(), each


def check(engine, shared, batches, path, data, line, step):
    """The check of written_arms.py reads four conversations whole, also in single precision. That does not fit for 3B. Here the shortest example is read whole by the engine, read with its beginning first, and read with less memory. The whole step is read only in the two last ways."""
    model, _, chat = engine.open_model(path, 8, 4.0, "bfloat16")
    rows = sorted(batches(chat, pathlib.Path(data) / f"line-{int(line):03d}", written_arms.ARM)[int(step)], key=lambda r: len(r[0]))
    mx.random.seed(1)
    model.update(tree_map(lambda v: (mx.random.normal(v.shape) * 0.01).astype(v.dtype), model.trainable_parameters()))
    mx.eval(model.parameters())
    split, size = written_arms.split_tensors(engine.tensors), lambda some: mx.sqrt(sum((v * v).sum() for v in some)).item()
    for name, some in (("shortest example", rows[:1]), ("whole step", rows)):
        found = {}
        for way, tensors, loss in (("whole", engine.tensors, engine.loss_fn), ("light", split, loss_fn), ("once", split, written_arms.loss_fn)):          # the one that may not fit comes last
            if way == "whole" and len(some) > 1:
                continue
            mx.clear_cache()
            mx.reset_peak_memory()
            (_, each), grads = nn.value_and_grad(model, loss)(model, *tensors(some))
            found[way] = dict(tree_flatten(tree_map(lambda v: v.astype(mx.float32), grads)))
            mx.eval(each, found[way])
            print(json.dumps({"what": name, "way": way, "peak_gb": round(mx.get_peak_memory() / 1e9, 2), "loss": each.astype(mx.float32).tolist()}), flush=True)
        for a, b in (("whole", "once"), ("once", "light")):
            if a in found:
                print(json.dumps({"what": name, "gradient, apart": size(found[a][k] - found[b][k] for k in found[a]) / size(found[a].values()), "ways": [a, b]}), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "check":
        written_arms.check = check
    else:
        written_arms.loss_fn = loss_fn
    written_arms.main()
