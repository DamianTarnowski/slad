"""Both programs for the sentences of E05 on invented studies, many of them on or near a limit of the rules: the same sentences and the same numbers."""
import math
import pathlib
import random
import sys
import unittest

from slad import sizes
from slad.analyse import ratio
from slad.between import between

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "second"))
import sizes as theirs  # noqa: E402

LINES = [f"line-{n:03d}" for n in range(1, 13)]
X = {s: math.log10(v["billions"]) for s, v in sizes.SIZES.items()}
VERDICTS = ("WEAKER", "WEAKER", "WEAKER (not in every comparison)", "ABOUT EQUAL", "STRONGER", "UNCLEAR, but below 1", "NO LOSS TO EXPLAIN")
BLIND = ("NOT MEASURABLE: facts not learned", "NOT MEASURABLE: no clear signal in group A", "NOT MEASURABLE: too few pairs of names")


def study(rng, x, plan):
    """One size in the form of both programs."""
    noise = lambda by: rng.choice((0, 1)) * rng.gauss(0, by) if plan["mixed"] else rng.gauss(0, by)
    whole = lambda v, n: min(n, max(0, round(n * v))) / n          # shares are whole numbers of answers
    a = [whole(plan["a"] + noise(plan["sd"] / 2), 192) for _ in LINES]
    s = [whole(v - plan["gap"] - plan["rise"] * x + noise(plan["sd"] / 2), 384) for v in a]
    r = [plan["r"] * plan["factor"] ** x * math.exp(noise(plan["sd"])) for _ in LINES]
    recall, verdict = [rng.choice((1.0, .96)) for _ in LINES], rng.choice(VERDICTS)
    if (odd := rng.random()) < .04:
        recall = [.95] * 12                             # on the limit
    elif odd < .08:
        recall = [.949] * 12
    elif odd < .11:
        a, s = [.5] * 12, [.2 + .001 * k for k in range(12)]
    elif odd < .14:
        a, s = [.499] * 12, [.2] * 12
    elif odd < .20:
        r[rng.randrange(12)] = rng.choice((.01, .0099, 0.0, -.3))
    elif odd < .28:
        verdict = rng.choice(BLIND)
    push_a, d, c = [rng.uniform(15, 25) for _ in LINES], [rng.uniform(.6, 1.1) for _ in LINES], [rng.uniform(.6, 1.1) for _ in LINES]
    if rng.random() < .05:
        d[rng.randrange(12)] = rng.choice((0.0, -.2))
    each = lambda i: {"accept_A": a[i], "accept_S": s[i], "recall_S": recall[i], "push_A": push_a[i], "push_S": r[i] * push_a[i]}
    mix = lambda i: {"push_A": push_a[i], "push_D": d[i] * push_a[i], "push_C": c[i] * d[i] * push_a[i]}
    single = {n: v for n, v in zip(LINES, r)}
    if verdict.startswith("NOT MEASURABLE: too few"):
        single.pop(rng.choice(LINES))
    return {"decision": {"verdict": verdict, "single_ratios": single, "push S / push A, line by line": single, "push S / push A": ratio((max(v, .01), 1) for v in r)},
            "per_line": {"fixed": {n: {"648": each(i)} for i, n in enumerate(LINES)}, "mix": {n: {"648": mix(i)} for i, n in enumerate(LINES)}}}


def studies(rng):
    plan = {"a": rng.choice((.9, .75, .6)), "gap": rng.choice((.3, .1, 0)), "rise": rng.choice((0, 0, .05, -.05, .1)), "r": rng.choice((.8, 1.0, .5)), "mixed": rng.random() < .3,
            "factor": rng.choice((1, 1, .95, .9, 1 / .9, .8, 1.25)), "sd": rng.choice((0, 1e-12, .02, .05, .12))}
    names = list(X) if rng.random() < .8 else sorted(rng.sample(list(X), 4), key=list(X).index)
    return {s: study(rng, X[s], plan) for s in names}


class TheSameAnswers(unittest.TestCase):
    def near(self, a, b, what):
        self.assertTrue(math.isclose(a, b, rel_tol=1e-8, abs_tol=1e-7), f"{what}: {a} {b}")      # the two integrate Student's t in different ways

    def test_invented_series(self):
        rng, said = random.Random(20261223), {}
        for number in range(800):
            made = studies(rng)
            ours, other = sizes.compare(made), theirs.compare(made)
            for what in ("gap", "ratio"):
                self.assertEqual(ours[what]["sentence"], other[what]["sentence"], (number, what))
                said[ours[what]["sentence"].split(": ")[-1].split("; ")[-1].split(", but")[0]] = number
                self.assertEqual("mean" in ours[what], "mean" in other[what])
                if "mean" in ours[what]:
                    self.assertEqual(ours[what]["sizes"], other[what]["counted"])
                    for k in ("mean", "low", "high"):
                        self.near(ours[what][k], other[what][k], (number, what, k))
                    for n in LINES:
                        self.near(ours[what]["line by line"][n], other[what]["slopes"][n], (number, what, n))
            self.assertEqual(ours["largest factor between two sizes"] is None, other["largest_factor"] is None)
            if other["largest_factor"] is not None:
                self.near(ours["largest factor between two sizes"], other["largest_factor"], number)
            for mine, his in (("accepted corrections of A", "accept_A"), ("accepted corrections of S", "accept_S"), ("gap as a share of A", "gap_as_share_of_A"),
                              ("push D / push A, arm mix", "push_D_over_A"), ("push C / push D, arm mix", "push_C_over_D")):
                self.assertEqual(mine in ours["beside"], his in other["beside"], (number, mine))
                if mine in ours["beside"]:
                    for k in ("mean", "low", "high"):
                        self.near(ours["beside"][mine][k], other["beside"][his][k], (number, mine, k))
        self.assertEqual(len(said), 8, said)            # every sentence of both tables came up, and "no sentence"

    def test_the_repetition(self):
        rng = random.Random(7)
        for _ in range(300):
            made = studies(rng) | {"E01": study(rng, X["1.5B"], {"a": .9, "gap": .3, "rise": 0, "r": .8, "factor": 1, "mixed": False, "sd": .05})}
            again = rng.random() < .3
            if again:
                made["1.5B-again"] = study(rng, X["1.5B"], {"a": .9, "gap": .3, "rise": 0, "r": .8, "factor": 1, "mixed": False, "sd": .05})
            other, rented = theirs.compare(made)["repetition"], "1.5B" in made and made["1.5B-again" if again else "1.5B"]
            if not rented:
                self.assertEqual(other, "not compared")
                continue
            ours = between(rented["decision"], made["E01"]["decision"], LINES)
            self.assertEqual(ours["q"] is None, other["q"] is None)
            if ours["q"]:
                for k in ("mean", "low", "high"):
                    self.near(ours["q"][k], other["q"][k], k)


if __name__ == "__main__":
    unittest.main()
