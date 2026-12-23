"""The comparison of two models (E04), with numbers that can be followed by hand."""
import copy
import json
import math
import pathlib
import random
import subprocess
import sys
import tempfile
import unittest

from slad.analyse import ratio
from slad.between import RATIOS, SAME, between, same_study

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINES = [f"line-{n:03d}" for n in range(1, 13)]


def study(verdict, ratios):
    return {"verdict": verdict, RATIOS: {n: x for n, x in zip(LINES, ratios) if x is not None}}


def compare(a, b, first="WEAKER", second="WEAKER"):
    return between(study(first, a), study(second, b), LINES)


class Between(unittest.TestCase):
    def test_q_is_taken_within_the_lines(self):
        """The ratios spread widely, but the same way in both models: q is exact although the two intervals of r overlap."""
        r = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0] * 2
        found = compare(r, [x * 1.25 for x in r])
        self.assertAlmostEqual(found["q"]["mean"], 0.8)
        self.assertAlmostEqual(found["q"]["high"], 0.8)
        self.assertEqual(found["the ratios are"], "more than a tenth apart")
        self.assertEqual(found["ratios, line by line"]["line-004"], [0.8, 1.0])

    def test_the_interval_by_hand(self):
        """Logarithms 0.1 and 0.3 in turn: mean 0.2, SD 0.1 x sqrt(12 / 11), t for 11 degrees of freedom 2.200985."""
        q = compare([math.exp(.1), math.exp(.3)] * 6, [1.0] * 12)["q"]
        half = 2.200985 * 0.1 * math.sqrt(12 / 11) / math.sqrt(12)
        for name, by_hand in (("mean", .2), ("low", .2 - half), ("high", .2 + half)):
            self.assertAlmostEqual(q[name], math.exp(by_hand), 6)

    def test_the_verdicts(self):
        for a, b, said in (("WEAKER", "WEAKER", "the same"), ("WEAKER", "WEAKER (not in every comparison)", "the same"), ("ABOUT EQUAL", "ABOUT EQUAL", "the same"),
                           ("WEAKER", "ABOUT EQUAL", "different"), ("STRONGER (not in every comparison)", "WEAKER", "different"), ("WEAKER", "UNCLEAR, but below 1", "not both clear"),
                           ("UNCLEAR", "UNCLEAR", "not both clear"), ("NOT MEASURABLE: facts not learned", "WEAKER", "not both clear"),
                           ("NO LOSS TO EXPLAIN", "NO LOSS TO EXPLAIN", "not both clear")):
            found = compare([.7] * 12, [.7] * 12, a, b)
            self.assertEqual((found["the verdicts are"], found["verdicts"]), (said, [a, b]))

    def test_the_sizes(self):
        """The same limits whichever model comes first; a limit itself is on neither side."""
        near, one = [.96, 1.04] * 6, [1.0] * 12
        for a, b, said in ((near, one, "within a tenth of each other"), ([.85] * 12, one, "more than a tenth apart"), ([.90] * 12, one, "undecided"),
                           ([.901] * 12, one, "within a tenth of each other"), ([.8, 1.1] * 6, one, "undecided"), ([.7, .95] * 6, one, "undecided")):
            for x, y in ((a, b), (b, a)):
                self.assertEqual(compare(x, y)["the ratios are"], said, (x, y))

    def test_different_verdicts_can_go_with_ratios_within_a_tenth(self):
        found = compare([.88] * 12, [.92] * 12, "WEAKER", "ABOUT EQUAL")
        self.assertEqual((found["the verdicts are"], found["the ratios are"]), ("different", "within a tenth of each other"))

    def test_two_different_clear_verdicts_never_leave_1_inside_the_interval_of_q(self):
        """Found by Codex: half of the interval of a difference is at most the sum of the two halves, and the two intervals of r do not overlap."""
        rnd, seen = random.Random(5), 0
        for _ in range(4000):
            common = [rnd.gauss(0, rnd.choice((0, .05, .1))) for _ in LINES]
            r = [[math.exp(math.log(m) + sign * c + rnd.gauss(0, sd)) for c in common] for m, sd, sign in ((rnd.uniform(.7, .9), rnd.choice((.005, .05)), 1),
                                                                                                        (rnd.uniform(.92, 1.05), rnd.choice((.005, .05)), rnd.choice((-1, 1))))]
            one, two = (ratio((x, 1) for x in xs) for xs in r)
            if one["high"] < .9 < two["low"]:
                seen += 1
                self.assertLess(compare(*r)["q"]["high"], 1)
        self.assertGreater(seen, 500)

    def test_without_a_measurement_there_is_no_q(self):
        fine, gone, none = [0.9] * 12, [0.6] * 11 + [-0.2], [0.6] * 11 + [None]
        for a, b, verdict, why in ((gone, fine, "WEAKER", "no signal of stored facts in line-012"), (fine, gone, "WEAKER", "no signal of stored facts in line-012"),
                                   (none, fine, "WEAKER", "no ratio in line-012"), (fine, fine, "NOT MEASURABLE: facts not learned", "one of the two is NOT MEASURABLE")):
            found = compare(a, b, verdict)
            self.assertEqual((found["q"], found["the ratios are"]), (None, f"not compared: {why}"))
            self.assertEqual(found["ratios, line by line"]["line-012"], [a[-1], b[-1]])

    def test_only_two_repetitions_of_the_same_study_are_compared(self):
        card = {"card": "E01", "lines": list(range(1, 13)), "arms": ["fixed", "mix"], "checkpoints": [0, 648],
                "data": {n: {"facts.jsonl": "a", "neutral.json": "b", "train.jsonl": "c", "tests.jsonl": "d"} for n in LINES},
                "settings": {**{k: 1 for k in SAME}, "lr": 1e-4, "model": "one", "system": "x", "loras": 196, "stop_tokens": [1]}}
        other = {**copy.deepcopy(card), "card": "E04"}
        other["settings"].update(lr=2e-4, model="two", system="y", loras=168, stop_tokens=[2])
        other["data"]["line-007"]["tests.jsonl"] = "the wordings of the other model"
        self.assertEqual(same_study(card, other), [])
        for key in SAME:
            self.assertEqual(same_study(card, {**other, "settings": {**other["settings"], key: 2}}), [key])
        for key in ("lines", "arms", "checkpoints"):
            self.assertEqual(same_study(card, {**other, key: other[key][:1]}), [key])
        for name in ("facts.jsonl", "neutral.json", "train.jsonl"):
            wrong = copy.deepcopy(other)
            wrong["data"]["line-007"][name] = "x"
            self.assertEqual(same_study(card, wrong), ["facts, names or training"])
        with tempfile.TemporaryDirectory(prefix="slad-test_") as d:
            d = pathlib.Path(d)
            result = lambda points: {"decision": study("WEAKER", [.7] * 12), "through_the_network": {"fixed": {"closed/start/A/old": [0] * points, "corr/start/A/push": [0] * points}}}
            for name, x in (("card", card), ("other", other), ("wrong", {**wrong, "card": "E04"}), ("one", result(57)), ("four", result(49))):
                (d / name).write_text(json.dumps(x), encoding="utf-8")
            run = lambda *names: subprocess.run([sys.executable, "-X", "utf8", "-m", "slad.between", *(str(d / n) for n in names), "--out", str(d / "out")], cwd=ROOT,
                                                capture_output=True, text=True, encoding="utf-8")
            self.assertIn("differ in facts, names or training", run("one", "card", "four", "wrong").stderr)
            self.assertIn("E01 comes first", run("four", "other", "one", "card").stderr)
            self.assertIn("not an evaluation of E01", run("four", "card", "one", "other").stderr)
            self.assertIn("not an evaluation of E04", run("one", "card", "one", "other").stderr)
            self.assertFalse((d / "out").exists())
            done = run("one", "card", "four", "other")
            self.assertEqual((done.returncode, json.loads((d / "out").read_text(encoding="utf-8"))["the verdicts are"]), (0, "the same"), done.stderr)


if __name__ == "__main__":
    unittest.main()
