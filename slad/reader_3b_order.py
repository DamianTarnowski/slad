"""slad/reader_3b_light.py with its sums in the order of slad/written_arms.py. This trains the reader of E45:

    python slad/reader_3b_order.py --arm written ARGUMENTS OF engine_mlx.py
    python slad/reader_3b_order.py check MODEL_DIR DATA_DIR LINE STEP          as in reader_3b_light.py

On the way back the input of a layer's attention gets six contributions, two each from its queries, keys and values. In half precision their sum depends on the order. Where the beginning is read once and kept, keys and values come first, because the ends ask for them first. reader_3b_light.py named the layer's output first, and so the queries came first. That made the two gradients 1.06% apart, where the card allows 1%; in single precision it is nothing (slad/reader_3b_rounding.py). Here keys and values are named first. Nothing else is different.
"""
import sys

import reader_3b_light as light          # first, because it opens the way to the other programs
import mlx.nn as nn
import written_arms


def reading(layer):
    """One layer over the beginning, as in reader_3b_light.py."""
    def read(h):
        kept = written_arms.Kept()
        out = layer(h, "causal", kept)
        return *kept.both, out

    again = nn.utils.checkpoint(layer, read)

    def in_order(h):
        keys, values, out = again(h)
        return out, keys, values
    return in_order


if __name__ == "__main__":
    light.reading = reading
    if sys.argv[1] == "check":
        written_arms.check = light.check
    else:
        written_arms.loss_fn = light.loss_fn
    written_arms.main()
