"""Tests of E37: does the second question get the verdict that was put into made-up lines, and is the registration that of E04 plus two files? No model needed.

    python -m unittest tests.test_again
"""
import contextlib
import importlib.util
import io
import itertools
import json
import pathlib
import random
import sys
import tempfile
import unittest
from unittest import mock

from slad import build_cure, elsewhere, page_again, register_again
from slad.shared import fingerprint

ROOT = pathlib.Path(__file__).resolve().parent.parent


def lines(back, noise=0.0, lost=(.45, .43), seed=1):
    """Twelve made-up lines. back: (arm, test) -> which part of the loss is undone, one half if nothing is said."""
    rng, out = random.Random(seed), {}
    for n in range(12):
        row = {way: {k: .7 for k in elsewhere.BESIDE} for way in ("untrained", "fixed", *elsewhere.ARMS)}
        for test, much in zip(elsewhere.TESTS, lost):
            gone = much + rng.uniform(-.1, .1)
            row["untrained"][test], row["fixed"][test] = .95, .95 - gone
            for arm in elsewhere.ARMS:
                row[arm][test] = .95 - gone + gone * back.get((arm, test), .5) + rng.gauss(0, noise)
        out[f"line-{n + 1:03d}"] = row
    return out


class Rule(unittest.TestCase):
    def verdicts(self, *a, **k):
        return {name: v["verdict"] for name, v in elsewhere.decide(lines(*a, **k))["verdicts"].items()}

    def test_each_comparison_gets_its_own_verdict(self):
        found = self.verdicts({("read", "reading"): .9, ("read", "general"): .1, ("conflict", "reading"): .1, ("conflict", "general"): .9}, noise=.03)
        self.assertEqual(found, {"read, reading": "MORE THAN HALF", "read, general": "LESS THAN HALF",
                                 "conflict, reading": "LESS THAN HALF", "conflict, general": "MORE THAN HALF"})

    def test_exactly_half_and_much_noise_are_unclear(self):
        self.assertEqual(set(self.verdicts({}).values()), {"UNCLEAR"})
        self.assertEqual(set(self.verdicts({(a, t): .6 for a in elsewhere.ARMS for t in elsewhere.TESTS}, noise=.3).values()), {"UNCLEAR"})

    def test_no_loss_and_an_unclear_loss_come_first(self):
        self.assertEqual({v["verdict"] for v in elsewhere.decide(lines({(a, t): 1 for a in elsewhere.ARMS for t in elsewhere.TESTS}, lost=(0, 0)))["verdicts"].values()}, {"NOTHING TO RESCUE"})
        flat = lines({})
        for n, row in enumerate(flat.values()):
            for t in elsewhere.TESTS:
                row["fixed"][t] = row["untrained"][t] - (.3 if n % 2 else -.05)
        self.assertEqual({v["verdict"] for v in elsewhere.decide(flat)["verdicts"].values()}, {"LOSS UNCLEAR"})

    def test_the_level_is_that_of_four_comparisons(self):
        v = elsewhere.decide(lines({}, noise=.05))["verdicts"]["read, reading"]["beyond half"]
        self.assertAlmostEqual((v["high"] - v["mean"]) / (v["sd"] / 12 ** .5), 2.9810, places=3)     # t with 11 degrees of freedom, 98.75%

    def test_the_wrong_rate_under_an_exact_half(self):
        wrong = sum("UNCLEAR" not in v["verdict"] for seed in range(500) for v in elsewhere.decide(lines({}, noise=.08, seed=seed))["verdicts"].values())
        self.assertLess(wrong / 2000, .025)          # 1.25% for each comparison

    def test_what_may_be_said_about_the_gain(self):
        at = lambda low, high: elsewhere.returned({"low": low, "high": high})
        self.assertEqual([at(.01, .3), at(.01, .05), at(-.3, -.01), at(-.02, .1), at(-.02, .11), at(0, .3), at(-.2, 0)],
                         ["A PART CAME BACK", "A PART CAME BACK", "MORE WAS LOST", "AT MOST TEN POINTS", "NOT SETTLED", "NOT SETTLED", "AT MOST TEN POINTS"])
        found = elsewhere.decide(lines({("read", "reading"): .3, ("read", "general"): 0, ("conflict", "reading"): -.3, ("conflict", "general"): 1}, noise=.02))["verdicts"]
        self.assertEqual({k: v["returned"] for k, v in found.items()}, {"read, reading": "A PART CAME BACK", "read, general": "AT MOST TEN POINTS",
                                                                          "conflict, reading": "MORE WAS LOST", "conflict, general": "A PART CAME BACK"})

    def test_a_line_or_an_arm_or_a_number_too_few_stops_it(self):
        for spoil in (lambda t: t.pop("line-003"), lambda t: t["line-003"].pop("read"), lambda t: t["line-003"]["read"].update(far=float("nan")),
                      lambda t: t.update({"line-013": t.pop("line-003")})):
            with tempfile.TemporaryDirectory() as tmp:
                table = lines({})
                spoil(table)
                path = pathlib.Path(tmp) / "s.json"
                path.write_text(json.dumps({"per_line": table}), encoding="utf-8")
                with mock.patch.object(sys, "argv", ["elsewhere", str(path)]), contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
                    elsewhere.main()


class Second(unittest.TestCase):
    def test_both_programs_read_the_limits_alike(self):
        with mock.patch.object(sys, "path", [str(ROOT / "second"), *sys.path]):
            spec = importlib.util.spec_from_file_location("second_elsewhere", ROOT / "second" / "elsewhere.py")
            other = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(other)
        near = [x + d for x in (-.1, 0, .05, .1, .3) for d in (-1e-3, -1e-12, 0, 1e-12, 1e-3)]
        for low, high in itertools.combinations_with_replacement(sorted(near), 2):
            one = {"low": low, "high": high}
            self.assertEqual(elsewhere.returned(one), other.decide_returned(one), one)
            for lost in (one, {"low": .2, "high": .4}):
                self.assertEqual(elsewhere.verdict(lost, one), other.decide(lost, one), (lost, one))
        self.assertEqual((other.LEVEL, other.LINES), (elsewhere.LEVEL, tuple(elsewhere.LINES)))


class Page(unittest.TestCase):
    def test_there_is_a_sentence_for_every_outcome(self):
        ends = [-.3, -.05, .05, .1, .2]
        pairs = [{"low": a, "high": b} for a in ends for b in ends if a <= b]
        self.assertEqual({elsewhere.verdict(x, y) for x in pairs for y in pairs}, set(page_again.HALF))
        self.assertEqual({elsewhere.returned(x) for x in pairs}, set(page_again.GAIN))

    def test_an_adapter_that_forgot_is_noticed(self):
        price = lambda b, c: {"verdicts": {"read": {"price": {"recall_B": {"low": -.01, "high": b}, "recall_C": {"low": -.01, "high": c}}}}}
        self.assertEqual([page_again.forgot(price(*p), "read") for p in ((.04, .04), (.05, 0), (0, .06))], [False, True, True])


class Registration(unittest.TestCase):
    def test_it_is_that_of_e04_with_two_more_files(self):
        path = ROOT / "cards" / "E37.json"
        if not path.exists():
            self.skipTest("not registered yet")
        ours, e04 = (json.loads((ROOT / "cards" / f"{c}.json").read_text(encoding="utf-8")) for c in ("E37", "E04"))
        self.assertEqual([ours[k] for k in ("settings", "wordings", "lines")], [e04[k] for k in ("settings", "wordings", "lines")])
        self.assertEqual((ours["arms"], ours["checkpoints"], ours["keep"], ours["control"]), (list(build_cure.ARMS), [648], "", {"card": "E04", "arm": "fixed"}))
        self.assertEqual(ours["practice"], {"build_cure.py": fingerprint(build_cure.__file__)})
        for n, files in e04["data"].items():
            self.assertEqual({k: v for k, v in ours["data"][n].items() if k in files}, files)
            self.assertEqual(set(ours["data"][n]) - set(files), {"train-read.jsonl", "train-conflict.jsonl"})
            self.assertEqual(ours["plan"]["read"][n], ours["plan"]["conflict"][n])

    def test_with_the_wordings_of_e01_it_refuses(self):
        e04 = json.loads((ROOT / "cards" / "E04.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(SystemExit, "wordings"):
            register_again.register(tmp, e04, None)


if __name__ == "__main__":
    unittest.main()
