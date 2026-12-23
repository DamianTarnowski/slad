"""How often can E06 tell what becomes of the ratio with the size? tests/power_sizes.py with the four prompts of the question q2 only.

    python -X utf8 -m tests.power_one_question [SERIES [SPREAD]]      (default 4000 per row, in whole thousands, and both spreads)

Assumptions and seeds are those of power_sizes.py. The effect of a wording on stored facts (3% per prompt) adds up to zero over all eight prompts, not over
these four. So the simulated ratio of a size lies about 1% off the true one, in every size by another amount, and the table contains this loss.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from tests import power, power_sizes  # noqa: E402

if __name__ == "__main__":
    power_sizes.MAIN = power.HALVES["q2"]
    series, words = int(sys.argv[1]) if len(sys.argv) > 1 else 4000, sys.argv[2:] or list(power.SPREAD)
    for word in words:
        for sizes in (list(power_sizes.SIZES), [s for s in power_sizes.SIZES if s != "0.5B"]):
            for factor in (1.0, .9, .8, .7):
                r = power_sizes.row(series, factor, power.SPREAD[word], 0, sizes)
                print(f"{word:>6} {len(sizes)} sizes, true factor {factor:.2f}: falls {100 * r['falls']:5.1f}, within {100 * r['within']:5.1f}, covered {100 * r['covered']:5.1f}, +- {r['half']:.3f}", flush=True)
