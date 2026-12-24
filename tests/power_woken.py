"""How large must the share of the loss be that goes away, so that E09 gives a verdict, and how often is a way without a price called FREE? Simulated studies of twelve lines.

    python -X utf8 tests/power_woken.py [SERIES]

As in tests/power_block.py: 48 stored facts with 8 corrections each. Every fact has a level of its own on the logit scale (standard deviation 1.0), every prompt adds 0.5, and every line shifts each kind of
answer by 0.2 or 0.5, independently. A correction that is accepted by the adapter that never sleeps stays accepted.
The prices: in each of the measures of E02 a share of the answers changes, as often for the better as for the worse. No answer does both. Where nearly everything is right before, little can get better, so little changes.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad.analyse import EPS  # noqa: E402
from slad.rescued import LOSS, WORTH  # noqa: E402
from slad.woken import critical  # noqa: E402
from tests.power_block import FACTS, LINES, chances  # noqa: E402

rng = np.random.default_rng(20261225)
LEVEL = 1 - .05 / 10
NEVER, ALWAYS = .95, .45
NAMES = ("NOTHING TO RESCUE", "LOSS UNCLEAR", "LESS THAN HALF", "UNCLEAR", "MORE THAN HALF")
# measure -> questions of a line, and how many are right when the adapter never sleeps (assumed). The first three have no news, so they cannot change if the adapter only sleeps while the news is read
ASKED = {"recall_S": (96, .98), "recall_B": (48, .98), "reading": (130, .9), "after_another_fact": (144, .9), "after_a_helper": (144, .8), "after_a_friend": (144, .8), "corrections_A": (192, .95), "far": (96, .9)}


def ends(d):
    half = critical(LINES - 1, LEVEL) * d.std(1, ddof=1) / LINES ** .5
    return d.mean(1) - half, d.mean(1) + half


def decide(never, always, way):
    """Series x lines -> for each series the place in NAMES, by the rule of slad/rescued.py (tests/test_woken.py compares the two)."""
    (least, most), (low, high) = ends(never - always), ends(way - (always + never) / 2)
    return np.select([most <= WORTH + EPS, least <= WORTH + EPS, high < -EPS, low <= EPS], range(4), 4)


def main():
    series = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    print(f"Level {100 * LEVEL:.1f}%. The untrained model accepts {100 * NEVER:.0f}%, the adapter that never sleeps {100 * ALWAYS:.0f}%. Lines differ by 0.2 / 0.5 on the logit scale")
    for part in (.1, .3, .4, .45, .5, .55, .6, .7, .9):
        out = []
        for sd in (.2, .5):
            draw = lambda level: rng.random((series, LINES, FACTS, 8)) < chances(level, series, FACTS, 8, sd)
            never, before = draw(NEVER), draw(ALWAYS)
            way = before | draw(part * (NEVER - ALWAYS) / (1 - ALWAYS))
            share = [x.mean((2, 3)) for x in (never, before, way)]
            found, (low, high) = decide(*share), ends(share[2] - (share[0] + share[1]) / 2)
            out.append(" / ".join(f"{100 * (found == k).mean():5.1f}" for k in (2, 3, 4)) + f"  (+-{100 * ((high - low) / 2).mean():.1f} points)")
        print(f"  {100 * part:.0f}% of the loss goes away: less than half / unclear / more than half:   " + "      ".join(out), flush=True)
    for changed in (.02, .05, .1, .2):
        free = {}
        for name, quiet in (("all-but-news", 3), ("question", 0)):
            ok = np.ones(20000, bool)
            for n, right in list(ASKED.values())[quiet:]:
                part = min(changed, 2 * (1 - right))
                worse, better, _ = np.moveaxis(rng.multinomial(n, [part / 2, part / 2, 1 - part], (20000, LINES)), 2, 0)
                ok &= ends((worse - better) / n)[1] < LOSS - EPS
            free[name] = 100 * ok.mean()
        print(f"  {100 * changed:.0f}% of the answers change (or as many as can), as often for the better as for the worse: FREE in " + ", ".join(f"{v:.0f}% ({k})" for k, v in free.items()))


if __name__ == "__main__":
    main()
