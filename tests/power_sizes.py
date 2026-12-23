"""How often can E05 tell whether the ratio of E01 changes with the size of the model? Simulated series of studies of twelve lines with a known trend.

    python -X utf8 -m tests.power_sizes [SERIES [SIZES]]      (default 10000 per row, in whole thousands, and all five sizes)

Every size is simulated as in power.py, with its assumptions, and independently of the others. That is the unfavourable case: what makes a fact or a name
easy in all sizes would cancel in the slope of a line. The true ratio is 0.8 at 1.5 billion parameters and changes by the same factor with every tenfold size.
"odd" is how far a single model lies off this trend, one normal number per model, the same in all of its lines. The interval over lines does not contain it.
"steady": the mean stays in the zone of the verdict whichever size is left out.
"""
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import analyse  # noqa: E402
from tests.power import MAIN, SPREAD, simulate  # noqa: E402

SIZES = {"0.5B": .494, "1.5B": 1.544, "3B": 3.086, "7B": 7.616, "14B": 14.770}      # billions of parameters
LOW, HIGH, LEVEL = .9, 1 / .9, .975


def row(series, factor, spread, odd, sizes, lines=12, chunk=1000):
    rng, x = np.random.default_rng([5, round(1000 * factor), round(1000 * spread), round(1000 * odd), len(sizes)]), np.log10([SIZES[s] for s in sizes])
    slope = lambda logs, x: np.tensordot((x - x.mean()) / ((x - x.mean()) ** 2).sum(), logs, 1)
    slopes, without = [], []
    for _ in range(0, series, chunk):
        logs = []
        for a in x - np.log10(SIZES["1.5B"]):
            push, _ = simulate(rng, chunk, lines, .8 * factor ** a, spread)
            logs.append(np.log(np.maximum(push[:, :, 1][:, :, MAIN].mean(2) / push[:, :, 0][:, :, MAIN].mean(2), analyse.FLOOR)) + rng.normal(0, odd, (chunk, 1)))
        logs = np.stack(logs)                                                   # size, series, line
        slopes.append(slope(logs, x))
        without.append([slope(np.delete(logs.mean(2), i, 0), np.delete(x, i)) for i in range(len(x))])
    b, without = np.concatenate(slopes), np.exp(np.concatenate(without, 1))
    middle, half = b.mean(1), analyse.t95(lines - 1, LEVEL) * b.std(1, ddof=1) / np.sqrt(lines)
    low, high = np.exp(middle - half), np.exp(middle + half)
    falls, within = high < LOW, (low > LOW) & (high < HIGH)
    return {"falls": falls.mean(), "falls, steady": (falls & (without < LOW).all(0)).mean(), "within": within.mean(),
            "within, steady": (within & (without > LOW).all(0) & (without < HIGH).all(0)).mean(), "rises": (low > HIGH).mean(),
            "covered": ((low <= factor) & (factor <= high)).mean(), "half": ((high - low) / 2).mean()}


if __name__ == "__main__":
    t0, series = time.perf_counter(), int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    sizes = sys.argv[2].split(",") if len(sys.argv) > 2 else list(SIZES)
    print(f"{series} series per row of {', '.join(sizes)}; everything in % except half of the interval\n{'spread':>6} {'odd':>5} {'factor':>6} | {'falls':>6} {'steady':>6} {'within':>6} {'steady':>6} {'rises':>6} | {'covered':>7} {'+-':>5}")
    for word, spread in SPREAD.items():
        for odd in (0, .05):
            for factor in (1.0, .9, .8, .7):
                r = row(series, factor, spread, odd, sizes)
                print(f"{word:>6} {odd:5.2f} {factor:6.2f} | " + " ".join(f"{100 * r[k]:6.1f}" for k in ("falls", "falls, steady", "within", "within, steady", "rises")) + f" | {100 * r['covered']:7.1f} {r['half']:5.3f}", flush=True)
    print(f"{time.perf_counter() - t0:.0f} s")
