"""How large must a difference be, so that E07 finds it? Simulated studies of twelve lines with 48 trios (part 1) or five sizes with 96 trios (part 2).

    python -X utf8 tests/power_selective.py [SERIES]

A trio is right with a chance of its own: a level of the way, plus what the line and the fact add on the logit scale. A fact adds 1.0 (standard deviation), half of its variance common to both ways, because easy names
stay easy. Each place adds 0.3, and each line 0.2 or 0.5, independently for every way. Not simulated: the rotation of the facts over the groups, sizes that do not count, and the words "but not without".
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import selective, sizes  # noqa: E402
from slad.analyse import t95  # noqa: E402

rng = np.random.default_rng(20261223)
LINES, FACT = 12, 1.0


def shares(level, series, facts, line_sd, common):
    """Share of right trios for each series and line, with the mean set to `level`."""
    x = common * .5 ** .5 * FACT + rng.normal(0, FACT * .5 ** .5, (series, LINES, facts, 1)) + rng.normal(0, line_sd, (series, LINES, 1, 1)) + rng.normal(0, .3, (series, LINES, facts, 2))
    low, high = -9.0, 9.0
    for _ in range(25):                                # the level on the logit scale that gives this mean
        middle = (low + high) / 2
        low, high = (middle, high) if (1 / (1 + np.exp(-middle - x[:300]))).mean() < level else (low, middle)
    return (rng.random(x.shape) < 1 / (1 + np.exp(-low - x))).mean((2, 3))


def main():
    series = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    print(f"Part 1: chance of MORE in one comparison at {100 * selective.LEVEL:.4f}%; lines differ by 0.2 / 0.5 on the logit scale")
    for first, others in ((.15, (.15, .20, .25, .30, .35)), (.35, (.35, .45, .50, .55, .60))):
        for true in others:
            out = []
            for sd in (.2, .5):
                common = rng.normal(0, 1, (series, LINES, 24, 1))
                d = shares(true, series, 24, sd, common) - shares(first, series, 24, sd, common)
                half = t95(LINES - 1, selective.LEVEL) * d.std(1, ddof=1) / LINES ** .5
                out.append(f"{100 * (d.mean(1) - half > 0).mean():5.1f}%  (interval +-{100 * half.mean():.1f} points)")
            print(f"  {100 * first:.0f}% and {100 * true:.0f}%: " + "   ".join(out), flush=True)
    print("Part 2: chance of a sentence at 97.5%, 30% at 1.5 billion parameters")
    x = np.log10([v["billions"] for v in sizes.SIZES.values()])
    for per_tenfold in (0, 5, 10):
        out = []
        for sd in (.2, .5):
            common = rng.normal(0, 1, (series, LINES, 48, 1))
            y = np.stack([shares(min(.95, max(.02, .3 + per_tenfold / 100 * (v - np.log10(1.544)))), series, 48, sd, common) for v in x])
            slope = 100 * np.tensordot(x - x.mean(), y, (0, 0)) / ((x - x.mean()) ** 2).sum()
            half = t95(LINES - 1, sizes.LEVEL) * slope.std(1, ddof=1) / LINES ** .5
            out.append(f"rises {100 * (slope.mean(1) - half > 0).mean():5.1f}%, falls {100 * (slope.mean(1) + half < 0).mean():.1f}%  (+-{half.mean():.1f} points)")
        print(f"  {per_tenfold:+d} points per tenfold size: " + "   ".join(out), flush=True)


if __name__ == "__main__":
    main()
