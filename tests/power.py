"""How often does the decision rule of E01 give the right answer? Simulated studies with a known ratio r = push S / push A.

    python -X utf8 -m tests.power [STUDIES]      (default 40000 per row)

One study is N independent lines (12 or 24). In every line 24 facts are in group A and 48 in S (groups C and D of arm fixed). Each fact
gets the 8 correction prompts (2 places x 2 update sentences x 2 questions) and 2 prompts after the words of the stem. The push of one
prompt, in units of the mean push of group A, is

    line * r(group) * (1 + fact + value + prompt + rest + wording)        r(A) = 1, r(S) = the ratio of this line

Assumptions. All effects are normal. Their SDs are guesses, not estimates from trained models:
  - fact     0.25   lasting difference between the 96 facts, the same in every line. The facts move through the groups exactly as in
                    slad.build.assign (lines 1 to N), so most of this part cancels over every block of four lines;
  - value    0.25   difference between facts inside one line only (new names in every line). Like the one above it is shared by the
                    prompts of a fact, so these are not independent measurements;
  - prompt   0.15   each of the 10 prompts, the same in all lines and for both groups;
  - rest     0.30   what is left of a single prompt of a single fact;
  - wording  0.03   a prompt that works better or worse for stored facts only, the same in all lines, adding up to zero over the 8;
  - line     0.15   the push of a whole line, both groups alike. It cancels in the ratio;
  - size     0.05   how much the ratio in logits differs from the ratio of the pushes, one number per line;
  - clean pairs     half of the facts of a group, drawn once for every line (counted with the real tokenizer: 8 to 19 of 24 in A, about 25 of
                    48 in S);
  - spread          the true ratio of a line is r * exp(normal) with SD "small" 0.05 or "large" 0.12;
  - the facts were learned, the scores describe the answers, enough pairs of names can be used, group A has a clear signal and accepts
    most corrections, S clearly fewer. So the verdict depends on the ratio alone. Names that begin alike are not simulated.

Truth: r, the geometric mean over all lines that could have been trained. "covered" is the share of 95% intervals that hold it.
"contradicted" is the share of studies whose verdict came with "(not in every comparison)". The verdict is computed on arrays by the
formula of slad.analyse; test_analyse.py checks on a sample that slad.analyse.verdict itself says the same.
"""
import functools
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import analyse, build  # noqa: E402

FACT, VALUE, PROMPT, REST, WORDING, LINE, SIZE = .25, .25, .15, .30, .03, .15, .05
SPREAD = {"small": .05, "large": .12}
RATIOS = (.5, .7, .8, .85, .9, .95, 1.0)
PROMPTS = [(p, w, q) for p in ("turn", "note") for w in ("w1", "w2") for q in ("q1", "q2")]
HALVES = {h: [i for i, p in enumerate(PROMPTS) if h in p] for h in ("turn", "note", "w1", "w2", "q1", "q2")}
MAIN, STEMMED, CLEAN = slice(0, 8), slice(8, 10), slice(10, 11)
VERDICTS = ("WEAKER", "ABOUT EQUAL", "STRONGER", "UNCLEAR, but below 1", "UNCLEAR, but above 1", "UNCLEAR")
PARTLY = " (not in every comparison)"


@functools.cache
def places_of_facts(lines):
    """For A and for S: [line] -> which of the 96 facts are there, in a random order."""
    ids = [s.id for s in build.slots()]
    groups = [build.assign(n) for n in range(1, lines + 1)]
    return [np.random.default_rng(0).permuted(np.array([[i for i, s in enumerate(ids) if g[s] in x] for g in groups]), axis=1) for x in ("A", "CD")]


def simulate(rng, studies, lines, ratio, spread):
    """Mean push [study, line, group (A, S), prompt] over the facts of a group, and what the size does to the ratio [study, line]. After the ten
    prompts stands the mean of the first eight over the clean half of the facts."""
    fact = rng.normal(0, FACT, (studies, 96))
    prompt = rng.normal(0, PROMPT, (studies, 1, 10))
    wording = rng.normal(0, WORDING, (studies, 1, 10))
    wording[:, :, MAIN] -= wording[:, :, MAIN].mean(2, keepdims=True)
    level = 1, ratio * np.exp(rng.normal(0, spread, (studies, lines, 1)))
    push = []
    for k, where in enumerate(places_of_facts(lines)):
        n, halves = where.shape[1] // 2, []
        for some in (where[:, :n], where[:, n:]):
            own = fact[:, some].mean(2) + rng.normal(0, VALUE / np.sqrt(n), (studies, lines))
            rest = rng.normal(0, REST / np.sqrt(n), (studies, lines, 10))
            halves.append(1 + own[..., None] + prompt + rest + k * wording)
        push.append(level[k] * np.concatenate([(halves[0] + halves[1]) / 2, halves[0][..., MAIN].mean(-1, keepdims=True)], -1))
    line = 1 + rng.normal(0, LINE, (studies, lines, 1, 1))
    return np.stack(push, 2) * np.maximum(line, .1), np.exp(rng.normal(0, SIZE, (studies, lines)))


def decide(push, size):
    """The last rules of slad.analyse.verdict for many studies at once. Returns verdicts, mean, low, high, SD of the logarithms."""
    lines = push.shape[1]
    logs = lambda i: np.log(np.maximum(push[:, :, 1][:, :, i].mean(2) / push[:, :, 0][:, :, i].mean(2), .01))
    r = logs(MAIN)
    middle, sd = r.mean(1), r.std(1, ddof=1)
    half = analyse.t95(lines - 1) * sd / np.sqrt(lines)
    low, high = np.exp(middle - half), np.exp(middle + half)
    halves = np.exp([logs(i).mean(1) for i in HALVES.values()])
    others = np.exp([logs(STEMMED).mean(1), logs(CLEAN).mean(1), (r + np.log(size)).mean(1)])
    cases = [(high < .9, "WEAKER", halves >= 1, others >= .9), (low > 1.1, "STRONGER", halves <= 1, others <= 1.1),
             ((low > .9) & (high < 1.1), "ABOUT EQUAL", (halves < .8) | (halves > 1.25), (others <= .9) | (others >= 1.1))]
    names = np.select([c for c, *_ in cases] + [high < 1, low > 1],
                      [np.where(one.any(0) | two.any(0), v + PARTLY, v) for _, v, one, two in cases] + [*VERDICTS[3:5]], VERDICTS[5])
    return names, np.exp(middle), low, high, sd


def row(studies, lines, ratio, spread, seed=1, chunk=2000):
    rng = np.random.default_rng([seed, lines, round(1000 * ratio), round(1000 * spread)])
    parts = [decide(*simulate(rng, min(chunk, studies - start), lines, ratio, spread)) for start in range(0, studies, chunk)]
    names, middle, low, high, sd = (np.concatenate(x) for x in zip(*parts))
    plain = np.char.replace(names, PARTLY, "")
    return {"found": np.exp(np.log(middle).mean()), "SD": sd.mean(), "half": ((high - low) / 2).mean(),
            "covered": ((low <= ratio) & (ratio <= high)).mean(), **{v: (plain == v).mean() for v in VERDICTS},
            "contradicted": np.char.endswith(names, PARTLY).mean()}


def table(studies, lines=(12, 24), spreads=("small", "large"), ratios=RATIOS):
    print(f"{studies} studies per row. SD: of the logarithm of the ratio between lines, as measured. +-: half of the 95% interval. The rest in %\n"
          f"{'lines':>5} {'spread':>6} {'true r':>6} | {'found':>6} {'SD':>5} {'+-':>5} {'covered':>7} | {'WEAKER':>6} {'EQUAL':>6} "
          f"{'STRONGER':>8} | {'UNCLEAR: <1':>11} {'>1':>5} {'open':>5} | {'contradicted':>12}")
    for n in lines:
        for name in spreads:
            for ratio in ratios:
                r = row(studies, n, ratio, SPREAD[name])
                v = [100 * r[k] for k in ("covered", *VERDICTS, "contradicted")]
                print(f"{n:5d} {name:>6} {ratio:6.2f} | {r['found']:6.3f} {r['SD']:5.3f} {r['half']:5.3f} {v[0]:7.1f} | {v[1]:6.1f} {v[2]:6.1f} "
                      f"{v[3]:8.1f} | {v[4]:11.1f} {v[5]:5.1f} {v[6]:5.1f} | {v[7]:12.1f}", flush=True)


if __name__ == "__main__":
    t0 = time.perf_counter()
    table(int(sys.argv[1]) if len(sys.argv) > 1 else 40000)
    print(f"{time.perf_counter() - t0:.0f} s")
