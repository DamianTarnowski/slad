"""Is the distance between the two training programs of E45 only rounding? For the reference machine (Apple silicon, MLX):

    python slad/reader_3b_rounding.py MODEL_DIR DATA_DIR LINE STEP LAYERS

"python slad/reader_3b_light.py check" found the gradients of slad/written_arms.py (here: once) and of slad/reader_3b_light.py (here: light) 1.06% apart in half precision, where the card of E45 allows 1%. Three measurements:

    first layers      The model with its first LAYERS layers only, which fits in single precision. The whole step is read in both ways, in single and in half precision. A fault in one of the programs stays in single precision, rounding does not.
    the same twice    Each way a second time in half precision. If the numbers change, the machine itself does not repeat them.
    whole model       The eight examples one by one with less memory in single precision, put together to the gradient of the step. That is the measure for both ways in half precision.

The adapter gets the random numbers of the check. Distances are shares of the size of the gradient that stands first.
"""
import json
import pathlib
import sys

import mlx.core as mx
from mlx.utils import tree_map

HERE = pathlib.Path(__file__).resolve().parent


def main(path, data, line, step, layers):
    sys.path[:0] = [str(HERE), str(HERE.parent)]        # as in written_arms.py
    import engine_mlx as engine
    import shared
    import world
    from slad import build_prompts, rescue
    from slad import reader_3b_light as light
    from slad import written_arms as once
    from slad.written_rounding import gradient, one_by_one
    shared.ARMS += (once.ARM,)
    batches, split = once.with_lists(shared, world, rescue, build_prompts.TRAINING), once.split_tensors(engine.tensors)
    ways = {"once": once.loss_fn, "light": light.loss_fn}
    size = lambda values: mx.sqrt(sum((v * v).sum() for v in values)).item()

    def apart(a, b):
        assert set(a) == set(b) and a
        return size(a[k] - b[k] for k in a) / size(a.values())

    def opened(dtype, first=None):
        model, _, chat = engine.open_model(path, 8, 4.0, dtype)
        mx.random.seed(1)
        model.update(tree_map(lambda v: (mx.random.normal(v.shape) * 0.01).astype(v.dtype), model.trainable_parameters()))
        if first:
            model.model.layers = model.model.layers[:first]
        mx.eval(model.parameters())
        mx.clear_cache()
        mx.reset_peak_memory()
        return model, sorted(batches(chat, pathlib.Path(data) / f"line-{int(line):03d}", once.ARM)[int(step)], key=lambda r: len(r[0]))

    def told(**what):
        print(json.dumps({**what, "peak_gb": round(mx.get_peak_memory() / 1e9, 2)}), flush=True)

    for dtype in ("float32", "bfloat16"):
        model, rows = opened(dtype, int(layers))
        found = {way: gradient(model, split, loss, rows) for way, loss in ways.items()}
        told(what="first layers", layers=int(layers), precision=dtype, apart=apart(found["once"][0], found["light"][0]), losses_alike=found["once"][1] == found["light"][1])
        if dtype == "bfloat16":
            told(what="the same twice", **{way: apart(found[way][0], gradient(model, split, loss, rows)[0]) for way, loss in ways.items()})
            by = {}
            for k in found["once"][0]:
                n = next(x for x in k.split(".") if x.isdigit())
                by.setdefault(int(n), []).append(k)
            told(what="by layer", apart={n: round(apart(*({k: found[way][0][k] for k in names} for way in ways)), 5) for n, names in sorted(by.items())})
        del model, found
        mx.clear_cache()

    model, rows = opened("float32")
    exact, losses, _ = one_by_one(model, split, light.loss_fn, rows)
    told(what="whole model", precision="float32", losses=losses)
    del model
    mx.clear_cache()
    model, rows = opened("bfloat16")
    half = {}
    for way in ("light", "once"):          # the one that needs more memory comes last
        half[way] = gradient(model, split, ways[way], rows)[0]
        told(what="whole model", precision="bfloat16", way=way, from_single_precision=apart(exact, half[way]))
    told(what="whole model", precision="bfloat16", apart=apart(half["once"], half["light"]))


if __name__ == "__main__":
    if len(sys.argv) != 6:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
