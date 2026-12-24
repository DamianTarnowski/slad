"""How large must the share of the loss be that goes away, so that E08 gives a verdict? Simulated studies of twelve lines with 48 stored facts and 24 that were never asked, 8 corrections each.

    python -X utf8 tests/power_block.py [SERIES]

Every fact has a level of its own on the logit scale (standard deviation 1.0), every prompt adds 0.5, and every line shifts each kind of answer by 0.2 or 0.5, independently. A correction that is
accepted without the bar stays accepted with it. Not simulated: questions that do not count, and groups that change places from line to line.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad.analyse import t95  # noqa: E402

rng = np.random.default_rng(20261224)
LINES, FACTS, LEVEL = 12, 48, 1 - .05 / 5
A, S = .95, .45
NAMES = ("NO LOSS OF MORE THAN TEN POINTS SHOWN", "LESS THAN HALF", "UNCLEAR", "MORE THAN HALF", "NEARLY ALL")


def chances(level, series, facts, prompts, line_sd):
    """The chance of a right answer for every prompt, with the mean over everything at `level`."""
    x = rng.normal(0, 1, (series, LINES, facts, 1)) + rng.normal(0, .5, (series, LINES, facts, prompts)) + rng.normal(0, line_sd, (series, LINES, 1, 1))
    low, high = -9.0, 9.0
    for _ in range(25):
        middle = (low + high) / 2
        low, high = (middle, high) if (1 / (1 + np.exp(-middle - x[:300]))).mean() < level else (low, middle)
    return 1 / (1 + np.exp(-low - x))


def ends(d):
    half = t95(LINES - 1, LEVEL) * d.std(1, ddof=1) / LINES ** .5
    return d.mean(1) - half, d.mean(1) + half


def decide(loss, gain):
    """Series x lines -> for each series the place in NAMES, by the rule of slad/blocked.py (tests/test_blocked.py compares the two)."""
    (least, _), (low, high), (nearly, _) = ends(loss), ends(gain - .5 * loss), ends(gain - .9 * loss)
    return np.select([least <= .1, high < 0, low <= 0, nearly <= 0], range(4), 4)


def main():
    series = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    print(f"Level {100 * LEVEL:.0f}%. Facts that were never asked accept {100 * A:.0f}%, stored ones {100 * S:.0f}% without the bar. Lines differ by 0.2 / 0.5 on the logit scale")
    for part in (.3, .4, .5, .6, .7, .8, .9, .95, .99):
        out = []
        for sd in (.2, .5):
            a = (rng.random((series, LINES, 24, 8)) < chances(A, series, 24, 8, sd)).mean((2, 3))
            before = rng.random((series, LINES, FACTS, 8)) < chances(S, series, FACTS, 8, sd)
            behind = rng.random(before.shape) < chances(part * (A - S) / (1 - S), series, FACTS, 8, sd)
            loss, gain = a - before.mean((2, 3)), (~before & behind).mean((2, 3))
            found, (low, high) = decide(loss, gain), ends(gain - .5 * loss)
            out.append(" / ".join(f"{100 * (found == k).mean():5.1f}" for k in range(5)) + f"  (+-{100 * ((high - low) / 2).mean():.1f} points)")
        print(f"  {100 * part:.0f}% of the loss goes away: no loss shown / less than half / unclear / more than half / nearly all:   " + "      ".join(out), flush=True)


if __name__ == "__main__":
    main()
