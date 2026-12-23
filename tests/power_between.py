"""How often can E04 tell whether the ratios of two models are the same? Simulated pairs of studies of twelve lines with a known q.

    python -X utf8 -m tests.power_between [STUDIES]      (default 20000 per row)

Both studies are simulated as in power.py, with its assumptions, and independently of each other. That is the unfavourable case: if a fact or a name is
easy in both models, the comparison within the lines gains from it. The ratio of the second model is 0.8, that of the first one 0.8 times q.
"""
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import analyse, between  # noqa: E402
from tests.power import MAIN, SPREAD, simulate  # noqa: E402

TRUE = (1.0, .95, .9, .85, .8, .7)


def row(studies, q, spread, lines=12, chunk=2000):
    rng, parts = np.random.default_rng([4, round(1000 * q), round(1000 * spread)]), []
    for start in range(0, studies, chunk):
        logs = []
        for ratio in (.8 * q, .8):
            push, _ = simulate(rng, min(chunk, studies - start), lines, ratio, spread)
            logs.append(np.log(np.maximum(push[:, :, 1][:, :, MAIN].mean(2) / push[:, :, 0][:, :, MAIN].mean(2), analyse.FLOOR)))
        parts.append(logs[0] - logs[1])
    d = np.concatenate(parts)
    middle, half = d.mean(1), analyse.t95(lines - 1) * d.std(1, ddof=1) / np.sqrt(lines)
    low, high = np.exp(middle - half), np.exp(middle + half)
    within, apart = (low > between.LOW) & (high < between.HIGH), (high < between.LOW) | (low > between.HIGH)
    return {"within a tenth": within.mean(), "more than a tenth apart": apart.mean(), "undecided": (~within & ~apart).mean(), "covered": ((low <= q) & (q <= high)).mean(),
            "half": ((high - low) / 2).mean()}


if __name__ == "__main__":
    t0, studies = time.perf_counter(), int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    print(f"{studies} pairs of studies per row; everything in % except half of the interval\n{'spread':>6} {'true q':>6} | {'within':>7} {'apart':>7} {'undecided':>9} | {'covered':>7} {'+-':>5}")
    for name, spread in SPREAD.items():
        for q in TRUE:
            r = row(studies, q, spread)
            print(f"{name:>6} {q:6.2f} | {100 * r['within a tenth']:7.1f} {100 * r['more than a tenth apart']:7.1f} {100 * r['undecided']:9.1f} | {100 * r['covered']:7.1f} {r['half']:5.3f}", flush=True)
    print(f"{time.perf_counter() - t0:.0f} s")
