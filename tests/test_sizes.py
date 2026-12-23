"""The comparison of the sizes (E05) with numbers that can be followed by hand, the search for the rate, and the registration files."""
import copy
import json
import math
import pathlib
import random
import unittest
from fractions import Fraction

from slad import sizes
from slad.analyse import mean, ratio, t95
from slad.sizes import GAP, GRID, LINES, RATIO, SIZES, again, compare, confirmed, one_study, slope, the_model, trend, walk

ROOT = pathlib.Path(__file__).resolve().parent.parent
E01 = json.loads((ROOT / "cards" / "E01.json").read_text(encoding="utf-8"))
NAMES = [f"line-{n:03d}" for n in range(1, 13)]
X = {s: math.log10(v["billions"]) for s, v in SIZES.items()}


def study(verdict="WEAKER", a=.9, s=.5, r=.8, recall=1.0, d=.9, c=.9):
    """What analyse.py writes, as far as the sizes need it. A number stands for all lines, a list for one line after the other. d: push D / push A, c: push C / push D."""
    each = lambda v: dict(zip(NAMES, v if isinstance(v, list) else [v] * 12, strict=True))
    a, s, r, recall, d, c = map(each, (a, s, r, recall, d, c))
    return {"decision": {"verdict": verdict, "push S / push A": ratio((r[n], 1) for n in NAMES), "push S / push A, line by line": r},
            "per_line": {"fixed": {n: {"648": {"accept_A": a[n], "accept_S": s[n], "recall_S": recall[n], "push_A": 20.0, "push_S": 20 * r[n]}} for n in NAMES},
                         "mix": {n: {"648": {"push_A": 10.0, "push_D": 10 * d[n], "push_C": 10 * d[n] * c[n]}} for n in NAMES}}}


def shaken(size, factor, by=.02, at=.8):
    """Ratios that lie by a small amount above and below the trend, in another order in every size."""
    signs = [1, -1] * 6
    random.Random(size).shuffle(signs)
    return [at * factor ** (X[size] - X["1.5B"]) * math.exp(by * k) for k in signs]


class Rate(unittest.TestCase):
    def walked(self, table):
        """table: rate -> (B, C) of line 101 and (B, C) of line 102, in percent. Returns the choice and what was trained."""
        asked = []

        def learned(lr, n):
            asked.append((lr, n))
            return tuple(Fraction(x, 100) for x in table[lr][LINES.index(n)])
        return walk(learned), asked

    def test_the_lowest_rate_that_stores_the_facts(self):
        low, half, good = ((50, 60), (50, 60)), ((94, 100), (95, 100)), ((96, 100), (94, 100))
        found, asked = self.walked({1e-5: low, 2e-5: half, 3e-5: good, 5e-5: good, 1e-4: good, 2e-4: good, 4e-4: good})
        self.assertEqual((found, asked), (3e-5, [(1e-5, "line-101"), (2e-5, "line-101"), (2e-5, "line-102"), (3e-5, "line-101"), (3e-5, "line-102")]))

    def test_the_limits_themselves(self):
        """90% in the first line and 100% in the second one make exactly 95%."""
        self.assertEqual(self.walked({1e-5: ((90, 100), (100, 100))})[0], 1e-5)
        self.assertEqual(self.walked({1e-5: ((95, 95), (95, 95))})[0], 1e-5)
        found, asked = self.walked(dict.fromkeys(GRID, ((100, 89), (100, 100))))
        self.assertEqual((found, len(asked)), (None, len(GRID)))

    def test_a_gap_in_the_middle_does_not_hide_a_lower_rate(self):
        good, bad = ((100, 100), (100, 100)), ((80, 100), (100, 100))
        self.assertEqual(self.walked({1e-5: good, 2e-5: bad})[0], 1e-5)
        self.assertEqual(self.walked({1e-5: bad, 2e-5: good, 3e-5: bad})[0], 2e-5)


class Trend(unittest.TestCase):
    def test_a_straight_line(self):
        y = {s: {n: 3 + (2 + k / 10) * x for k, n in enumerate(NAMES)} for s, x in X.items()}
        self.assertAlmostEqual(slope(y, list(y), "line-004"), 2.3)
        v = trend(y)
        half = t95(11, .975) * math.sqrt(sum((k / 10 - .55) ** 2 for k in range(12)) / 11 / 12)
        self.assertAlmostEqual(t95(11, .975), 2.593, 3)
        self.assertAlmostEqual(v["mean"], 2.55)
        self.assertAlmostEqual(v["low"], 2.55 - half)
        self.assertAlmostEqual(v["high"], 2.55 + half)
        self.assertAlmostEqual(v["line by line"]["line-012"], 3.1)
        self.assertTrue(all(abs(x["mean"] - 2.55) < 1e-9 for x in v["without"].values()))

    def test_least_squares_by_hand(self):
        """The slope is the sum of (x - mean x) y over the sum of (x - mean x)^2."""
        y, middle = dict(zip(X, (1.0, .7, .9, .4, .6))), mean(X.values())
        by_hand = sum((X[s] - middle) * y[s] for s in X) / sum((x - middle) ** 2 for x in X.values())
        self.assertAlmostEqual(slope({s: {"line-001": v} for s, v in y.items()}, list(X), "line-001"), by_hand)

    def test_the_zones_of_the_ratio(self):
        falls, rises, within = (text for text, _ in RATIO)
        for factor, said in ((.80, falls), (.89, falls), (.90, "undecided"), (.95, within), (1.0, within), (1.1, within), (1 / .9, "undecided"), (1.12, rises), (1.3, rises)):
            v = trend({s: {n: x * math.log(factor) for n in NAMES} for s, x in X.items()}, RATIO, "undecided", math.exp)
            self.assertAlmostEqual(v["mean"], factor)
            self.assertEqual(v["sentence"], said, factor)

    def test_the_zones_of_the_gap(self):
        for step, said in ((3, GAP[0][0]), (-3, GAP[1][0]), (0, "no trend of the gap was shown")):
            self.assertEqual(trend({s: dict.fromkeys(NAMES, 40 + step * x) for s, x in X.items()}, GAP, "no trend of the gap was shown")["sentence"], said)

    def test_a_sentence_that_one_size_carries(self):
        """Only the smallest model differs, so without it there is no fall any more."""
        y = {s: dict.fromkeys(NAMES, math.log(1.6 if s == "0.5B" else .8)) for s in X}
        self.assertEqual(trend(y, RATIO, "undecided", math.exp)["sentence"], RATIO[0][0] + ", but not without the model of 0.5 billion")

    def test_a_cliff_at_one_end_of_the_gap(self):
        """The mean slope without the smallest model is still a little above 0, but its interval is not."""
        y = {s: {n: (20 if s == "0.5B" else 50 + .2 * x) + (-1) ** (k + i) for k, n in enumerate(NAMES)} for i, (s, x) in enumerate(X.items())}
        for ends, said in ((("mean",), GAP[0][0]), (("low", "high"), GAP[0][0] + ", but not without the model of 0.5 billion")):
            v = trend(y, GAP, "no trend of the gap was shown", ends=ends)
            self.assertGreater(v["without"]["0.5B"]["mean"], 0)
            self.assertLess(v["without"]["0.5B"]["low"], 0)
            self.assertEqual(v["sentence"], said)

    def test_only_sentences_with_a_zone_are_tried_again(self):
        """Up and down in turn: nothing is shown with all sizes and nothing is added, although it would be without one of them."""
        y = {s: {n: 5 * x + 30 * (-1) ** k for k, n in enumerate(NAMES)} for s, x in X.items()}
        y["0.5B"] = {n: v + 60 * (-1) ** k for k, (n, v) in enumerate(y["0.5B"].items())}
        self.assertEqual(trend(y, GAP, "no trend of the gap was shown", ends=("low", "high"))["sentence"], "no trend of the gap was shown")
        three = trend({s: dict.fromkeys(NAMES, x) for s, x in list(X.items())[:3]}, GAP, "-")
        self.assertNotIn("without", three)

    def test_the_interval_keeps_its_promise(self):
        """Ratios with a true factor of 0.85 and lines that differ: about 97.5% of the intervals hold it."""
        rng, hits = random.Random(5), 0
        for _ in range(400):
            v = trend({s: {n: math.log(.85) * x + rng.gauss(0, .1) for n in NAMES} for s, x in X.items()}, back=math.exp)
            hits += v["low"] <= .85 <= v["high"]
        self.assertGreater(hits, 400 * .95)
        self.assertLess(hits, 400)


class Compare(unittest.TestCase):
    def test_all_sizes_measured(self):
        found = compare({s: study(a=[.9, .8] * 6, s=[.5 + .1 * x, .4 + .1 * x] * 6, r=shaken(s, .8)) for s, x in X.items()})
        self.assertEqual(found["ratio"]["sentence"], RATIO[0][0])
        self.assertAlmostEqual(found["ratio"]["mean"], .8, 1)
        self.assertEqual(found["gap"]["sentence"], GAP[1][0])
        self.assertAlmostEqual(found["gap"]["mean"], -10)                    # points per tenfold size
        self.assertAlmostEqual(found["beside"]["accepted corrections of S"]["mean"], 10)
        self.assertAlmostEqual(found["beside"]["accepted corrections of A"]["mean"], 0)
        self.assertAlmostEqual(found["beside"]["push C / push D, arm mix"]["mean"], 1)
        self.assertAlmostEqual(found["largest factor between two sizes"], .8 ** (X["0.5B"] - X["14B"]), 6)
        self.assertEqual(found["sizes"]["7B"]["gap"]["n"], 12)

    def test_a_zigzag_has_a_flat_trend_and_a_large_factor(self):
        found = compare({s: study(r=r) for s, r in zip(X, (.9, .6, .9, .6, .9))})
        self.assertGreater(found["largest factor between two sizes"], 1.49)

    def test_a_size_that_cannot_be_measured(self):
        """The gap needs recall and acceptance, the ratio every condition of E01."""
        made = {s: study(a=.9, s=.5 + .1 * x, r=shaken(s, .8)) for s, x in X.items()}
        found = compare(made | {"0.5B": study("NOT MEASURABLE: group A accepts too few corrections", a=.4, s=.1)})
        self.assertEqual(found["gap"]["sentence"], "exploratory, without the model of 0.5 billion: " + GAP[1][0])
        self.assertEqual(found["ratio"]["sentence"], "exploratory, without the model of 0.5 billion: " + RATIO[0][0])
        found = compare(made | {"0.5B": study("NOT MEASURABLE: the scores do not describe the answers", s=.5 + .1 * X["0.5B"])})
        self.assertEqual((found["gap"]["sentence"], found["ratio"]["do not count"]), (GAP[1][0], ["0.5B"]))
        half = study(a=.5, s=.4, recall=.95)                                 # both limits themselves
        self.assertNotIn("do not count", compare(made | {"7B": half})["gap"])
        found = compare(made | {s: study("NOT MEASURABLE: facts not learned", recall=.9) for s in ("0.5B", "1.5B", "14B")})
        self.assertEqual(found["gap"]["sentence"], "no sentence: fewer than three sizes can be measured")

    def test_a_push_that_has_vanished(self):
        """It is said first, then what the other sizes show. A negative push is one that has vanished, too; exactly 0.01 is not."""
        gone = [.8] * 10 + [-.2, .005]
        said = "; ".join(f"the push of stored facts has all but vanished in line {k} of the model of 14 billion" for k in (11, 12))
        found = compare({s: study(r=gone if s == "14B" else .8) for s in X})
        self.assertEqual(found["ratio"]["sentence"], f"{said}; exploratory, without the model of 14 billion: {RATIO[2][0]}")
        self.assertEqual(found["ratios that are missing or below 0.01"], {"14B, line-011": {"push_S": -4.0, "push_A": 20.0}, "14B, line-012": {"push_S": .1, "push_A": 20.0}})
        self.assertNotIn("do not count", found["gap"])
        found = compare({s: study(r=[.8] * 11 + [.01] if s == "14B" else .8) for s in X})
        self.assertNotIn("do not count", found["ratio"])
        unseen = study("NOT MEASURABLE: no clear signal in group A", r=gone)
        unseen["decision"]["push S / push A, line by line"].pop("line-003")
        found = compare({s: unseen if s == "14B" else study() for s in X})
        self.assertEqual(found["ratio"]["sentence"], f"exploratory, without the model of 14 billion: {RATIO[2][0]}")
        self.assertEqual(list(found["ratios that are missing or below 0.01"]), ["14B, line-003", "14B, line-011", "14B, line-012"])

    def test_confirmed_needs_every_size(self):
        y = {s: dict.fromkeys(NAMES, 0.0) for s in X}
        self.assertEqual(confirmed(y, [], RATIO, "undecided", math.exp)["sentence"], RATIO[2][0])
        self.assertEqual(confirmed(y, ["3B", "7B"], RATIO, "undecided", math.exp)["sentence"],
                         f"exploratory, without the model of 3 billion and the model of 7 billion: {RATIO[2][0]}")


class Registration(unittest.TestCase):
    def cards(self):
        out = {}
        for s, v in SIZES.items():
            out[s] = copy.deepcopy(E01) | {"card": "E05", "size": s}
            out[s]["settings"] |= {"model": the_model(s), "engine": "torch", "loras": 7 * v["blocks"]}
        return out

    def test_the_model_of_e01_is_the_size_of_1_5_billion(self):
        self.assertEqual(the_model("1.5B"), E01["settings"]["model"])
        self.assertEqual(7 * SIZES["1.5B"]["blocks"], E01["settings"]["loras"])

    def test_one_study(self):
        self.assertEqual(one_study(self.cards(), E01), [])
        for change, said in ((lambda c: c["settings"].update(machine="another card"), "3B: machine"), (lambda c: c["data"].pop("line-003"), "3B: data"),
                             (lambda c: c["settings"].update(model=the_model("7B")), "3B: model"), (lambda c: c["settings"].update(batch=32), "3B: batch")):
            cards = self.cards()
            change(cards["3B"])
            self.assertEqual(one_study(cards, E01), [said])

    def test_the_two_engines(self):
        """The limits of the card: 5 points, and 15% of the push."""
        there = E01["calibration"]["lines"]
        at_rate, near = sizes.calibration.at_rate, lambda **more: {n: (None, {k: v + more.get(k, 0) for k, v in x.items()}) for n, x in there.items()}
        push = mean(x["push_A"] for x in there.values())
        try:
            for change, close in ((dict(), True), (dict(recall_B=-.05), True), (dict(recall_B=-.051), False), (dict(accept_A=-.06), False),
                                  (dict(push_A=.14 * push), True), (dict(push_A=-.16 * push), False)):
                sizes.calibration.at_rate = lambda *_: near(**change)
                self.assertEqual(sizes.engines_agree(None, None, E01)["close"], close, change)
        finally:
            sizes.calibration.at_rate = at_rate

    def test_the_rate_of_another_card(self):
        cards = self.cards()
        with self.assertRaises(SystemExit):
            again(cards["1.5B"], E01)                                        # the same rate
        cards["1.5B"]["settings"]["lr"], cards["7B"]["settings"]["lr"], cards["1.5B"]["least_push"] = 3e-5, 2e-5, 7.0
        mine, side = again(cards["1.5B"], E01), again(cards["7B"], cards["1.5B"])
        self.assertEqual((mine["settings"]["lr"], mine["least_push"], mine["arms"]), (5e-5, E01["least_push"], ["fixed"]))
        self.assertEqual((side["settings"]["lr"], side["least_push"], side["settings"]["model"]), (3e-5, None, the_model("7B")))
        self.assertEqual(cards["1.5B"]["settings"]["lr"], 3e-5)

    def test_every_name_of_a_size_is_in_the_card(self):
        text = (ROOT / "cards" / "E05-larger-models.md").read_text(encoding="utf-8")
        for s, v in SIZES.items():
            self.assertIn(f"{v['billions']:.3f}", text)
            self.assertIn(s, text)
        self.assertIn(", ".join("1e-5 2e-5 3e-5 5e-5 1e-4 2e-4 4e-4".split()), text)
        self.assertEqual(sizes.GRID, tuple(map(float, "1e-5 2e-5 3e-5 5e-5 1e-4 2e-4 4e-4".split())))


if __name__ == "__main__":
    unittest.main()
