"""Tests of E10: whether the three verdicts and the numbers beside them follow the card, on files and numbers with a known answer. No model needed.

    python -m unittest tests.test_dose
"""
import collections
import contextlib
import copy
import io
import json
import pathlib
import random
import shutil
import sys
import tempfile
import unittest
from fractions import Fraction as F
from unittest import mock

import numpy as np

from slad import analyse, build, dose, selective, shared, world
from tests import test_analyse, test_cure, test_selective
from tests.test_analyse import SETTINGS, Toy, stat

T = 3.72829447                                    # Student's t, 11 degrees of freedom, 99.6667%
LINES = [f"line-{n:03d}" for n in (1, 2, 3, 4)]
# rate -> arm -> what simulate() writes: accepted corrections of A, of B and C, of D; recall; other answers; push of A, of the others; lead of the strongest rival; stored name
BARE = (1, 1, 1, 0, 1, 12, 12, 2, 0)
MEANT = {"5e-5": {"fixed": (.75, .5, .5, 1, .75, 8, 5, 9, 7), "mix": (.875, .75, .875, 1, .75, 8, 6, 9, 7)}, "1e-4": {"fixed": (.75, .5, .5, 1, .75, 8, 6, 9, 7), "mix": (.75, .25, .5, 1, .5, 8, 4, 9, 7)},
         "2e-4": {"fixed": (1, 0, 0, 1, .5, 12, 6, 9, 7), "mix": (.5, .125, .125, 1, .5, 8, 2, 9, 7)}, "4e-4": {"fixed": (.25, .25, .25, 1, .25, 8, 8, 9, 7), "mix": (.375, .25, .25, .5, .25, 8, 8, 9, 7)}}
# Chance of a right answer after the update, the helper and Mark's news. At 2e-4 the trios stay as they are, so that scores and answers fit together and the rule of E01 can speak
RIGHT = {"5e-5": (.6, .4, .1), "1e-4": (.9, .97, .97), "4e-4": (.1, 1, 1)}


def spread(middle, by, n=12):
    """n numbers, half of them above and half of them below the middle, as exact fractions."""
    return [F(middle) + F(by) * (-1) ** i for i in range(n)]


class Picture(unittest.TestCase):
    def ask(self, bare=1, a=1, d=1, c=1, recall=1, by=(0, 0, 0, 0), n=12):
        rows = zip(*(spread(m, e, n) for m, e in zip((bare, a, d, c), by)))
        return dose.which_picture([({"accept_A": u}, {"accept_A": x, "accept_D": y, "accept_C": z, "recall_C": F(recall)}) for u, x, y, z in rows])

    def test_every_verdict(self):
        for a, d, c, want in ((1, 1, 1, "NO PART SHOWN"), (F(3, 4), F(3, 4), F(3, 4), "DEAF"), (1, F(3, 4), F(3, 4), "REFLEX"), (1, 1, F(3, 4), "STUBBORN"),
                              (F(3, 4), F(2, 4), F(2, 4), "DEAF + REFLEX"), (F(3, 4), F(3, 4), F(2, 4), "DEAF + STUBBORN"), (1, F(3, 4), F(1, 2), "REFLEX + STUBBORN"),
                              (F(3, 4), F(2, 4), F(1, 4), "DEAF + REFLEX + STUBBORN"), (F(1, 2), F(3, 4), F(1, 2), "DEAF + STUBBORN"), (F(1, 2), F(1, 2), 1, "DEAF")):
            self.assertEqual(self.ask(1, a, d, c)["verdict"], want, (a, d, c))
        self.assertEqual(self.ask(F(1, 2), 1, 1, 1)["verdict"], "NO PART SHOWN", "training can also help")

    def test_the_parts_add_up(self):
        got = self.ask(F(9, 10), F(8, 10), F(6, 10), F(3, 10))
        self.assertEqual([round(v["mean"], 12) for v in got["parts"].values()], [.1, .2, .3])
        self.assertEqual(got["accepted corrections"], {"untrained": .9, "A": .8, "D": .6, "C": .3})

    def test_the_width_of_the_interval(self):
        """Twelve lines that lie e above and below the mean have the standard error e / sqrt(11)."""
        e = F(1, 100)
        limit = T / 11 ** .5 / 100
        for d, want in ((limit * 1.0001, "REFLEX"), (limit * .9999, "NO PART SHOWN")):
            got = self.ask(1, 1, 1 - F(d), 1 - F(d), by=(0, 0, e, e))
            self.assertEqual(got["verdict"], want)
            self.assertAlmostEqual(got["parts"]["REFLEX"]["high"] - got["parts"]["REFLEX"]["low"], 2 * limit, 8)
        self.assertGreater(limit, 1.6 * analyse.t95(11) / 11 ** .5 / 100)

    def test_recall_and_floor(self):
        self.assertEqual(self.ask(1, 1, 1, F(1, 2), recall=F(95, 100))["verdict"], "STUBBORN")
        self.assertEqual(self.ask(1, 1, 1, F(1, 2), recall=F(95, 100) - F(1, 10 ** 12))["verdict"], "NOT MEASURABLE")
        self.assertEqual(self.ask(1, F(2, 5), F(2, 5), 0)["limited by the floor"], [])
        self.assertEqual(self.ask(1, F(2, 5), F(39, 100), 0)["limited by the floor"], ["D"])
        self.assertEqual(self.ask(1, F(1, 5), F(1, 5), 0)["limited by the floor"], ["A", "D"])

    def test_ties(self):
        for tiny, want in ((F(1, 10 ** 9), "NO PART SHOWN"), (F(3, 10 ** 9), "STUBBORN")):
            self.assertEqual(self.ask(1, 1, 1, 1 - tiny)["verdict"], want)


class RuleOfE01(unittest.TestCase):
    lines = test_analyse.Rule.lines

    def test_wider_intervals_in_both_places(self):
        plain = analyse.interval
        got, usual = (f(self.lines(low=.6, high=.8, loss=(.3, .05)), 0) for f in (dose.weaker_or_outvoted, analyse.verdict))
        self.assertEqual(got["verdict"], "WEAKER")
        wider = T / 2.200985
        self.assertAlmostEqual(got["lost corrections, A-S"]["low"], .3 - .05 * wider, 6)
        log = lambda v: (np.log(v["high"]) - np.log(v["low"])) / 2
        self.assertAlmostEqual(log(got["push S / push A"]) / log(usual["push S / push A"]), wider, 5)
        self.assertEqual({k: v for k, v in got.items() if k not in ("lost corrections, A-S", "push S / push A")}, {k: v for k, v in usual.items() if k not in ("lost corrections, A-S", "push S / push A")})
        self.assertIs(analyse.interval, plain)

    def test_verdicts_between_the_two_levels(self):
        for how, usual, here in (({"loss": (.3, .2)}, "WEAKER", "NO LOSS TO EXPLAIN"), ({"low": .7, "high": .85}, "WEAKER", "UNCLEAR, but below 1"), ({"low": .92, "high": 1.08}, "ABOUT EQUAL", "UNCLEAR")):
            self.assertEqual([analyse.verdict(self.lines(**how), 0)["verdict"], dose.weaker_or_outvoted(self.lines(**how), 0)["verdict"]], [usual, here], how)

    def test_the_least_signal(self):
        self.assertEqual(dose.weaker_or_outvoted(self.lines(), 4.0)["verdict"], "NOT MEASURABLE: no clear signal in group A")

    def test_the_interval_is_put_back_after_an_error(self):
        plain = analyse.interval
        self.assertRaises(Exception, dose.weaker_or_outvoted, [{"accept_A": "none"}], 0)
        self.assertIs(analyse.interval, plain)


class Trios(unittest.TestCase):
    def ask(self, now, before, by=F(1, 100), recall=1, taken=1):
        return dose.both_right(spread(now, by), spread(before, 0), F(recall), F(taken))["verdict"]

    def test_every_verdict(self):
        no, more, fewer, both = "NO DIFFERENCE SHOWN", "MORE OFTEN THAN AT THE LOWEST RATE", "LESS OFTEN THAN AT THE LOWEST RATE", "BOTH, MORE OFTEN THAN NOT"
        limit = F(T / 11 ** .5 / 100)
        for now, before, want in ((F(3, 100), F(3, 100), no), (F(1, 5), F(3, 100), more), (F(3, 100), F(1, 5), fewer), (F(3, 5), F(3, 100), both), (F(1, 2), F(3, 100), more), (F(3, 5), F(3, 5), no),
                                  (F(3, 5), F(4, 5), fewer), (F(1, 2) + limit * F(1001, 1000), F(3, 100), both), (F(1, 2) + limit * F(999, 1000), F(3, 100), more),
                                  (F(3, 100) + limit * F(1001, 1000), F(3, 100), more), (F(3, 100) + limit * F(999, 1000), F(3, 100), no),
                                  (F(3, 100) - limit * F(1001, 1000), F(3, 100), fewer), (F(3, 100) - limit * F(999, 1000), F(3, 100), no)):
            self.assertEqual(self.ask(now, before), want, (float(now), float(before)))

    def test_conditions(self):
        for recall, taken, want in ((F(95, 100), F(1, 2), "BOTH, MORE OFTEN THAN NOT"), (F(9499, 10000), 1, "NOT MEASURABLE"), (1, F(4999, 10000), "NOT MEASURABLE")):
            self.assertEqual(self.ask(F(4, 5), F(1, 5), recall=recall, taken=taken), want)

    def test_no_spread(self):
        self.assertEqual([self.ask(x, F(1, 5), by=0) for x in (F(1, 5), F(1, 5) + F(1, 96), F(1, 5) - F(1, 96), F(1, 2), F(1, 2) + F(1, 96))],
                         ["NO DIFFERENCE SHOWN", "MORE OFTEN THAN AT THE LOWEST RATE", "LESS OFTEN THAN AT THE LOWEST RATE", "MORE OFTEN THAN AT THE LOWEST RATE", "BOTH, MORE OFTEN THAN NOT"])

    def test_differences_are_taken_line_by_line(self):
        before = [F(i, 100) for i in range(12)]
        got = dose.both_right([x + F(1, 100) for x in before], before, F(1), F(1))
        self.assertEqual((got["verdict"], round(got["minus the lowest rate"]["low"], 9)), ("MORE OFTEN THAN AT THE LOWEST RATE", .01))
        self.assertRaises(ValueError, dose.both_right, before[:11], before, F(1), F(1))


class Level(unittest.TestCase):
    def test_fifteen_claims_share_five_percent(self):
        """No true difference anywhere: at least one of the claims appears in no more than 5% of the studies, also if the questions share the same lines."""
        self.assertEqual((dose.CLAIMS, round(dose.LEVEL, 12)), (15, round(1 - .05 / 15, 12)))
        self.assertAlmostEqual(analyse.t95(11, dose.LEVEL), T, 5)
        d = np.random.default_rng(1).normal(0, 1, (6000, 15, 12))
        far = np.abs(d.mean(2)) > T * d.std(2, ddof=1) / np.sqrt(12)
        self.assertLess(abs(far.any(1).mean() - (1 - (1 - .05 / 15) ** 15)), .01)


class FromFiles(unittest.TestCase):
    """Four lines of invented trainings at four rates."""
    say, group = classmethod(test_selective.FromFiles.say.__func__), test_selective.FromFiles.group
    expected = test_selective.FromFiles.expected

    @classmethod
    def setUpClass(cls):
        cls.make()
        cls.publish()
        cls.found = cls("run_it").run_it()

    @classmethod
    def make(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        root = cls.root = pathlib.Path(cls.temp.name)
        cls.rng, cls.meant, cls.kind, chat = random.Random(3), collections.defaultdict(dict), {}, shared.Chat(Toy(), world.SYSTEM)
        cls.cards = {}
        for n, name in enumerate(LINES, 1):
            folder = build.build(n, root / "e01-data")[0]
            for rate, arms in MEANT.items():
                for arm, meant in arms.items():
                    run = root / rate / arm / name
                    if (rate, arm) == ("5e-5", "fixed"):
                        test_cure.simulate(run, folder, arm, 0, n, BARE, chat)
                    test_cure.simulate(run, folder, arm, 648, n, meant, chat)
                    if arm == "fixed" and rate in RIGHT:
                        cls.say(name, folder, rate, run / "answers-648.jsonl", RIGHT[rate])
                    if (rate, arm) == ("2e-4", "fixed"):         # bare names, for the rule of E01 asks whether an answer begins with one
                        tests = {t["id"]: t for t in shared.read(folder / "tests.jsonl")}
                        shared.write_rows(run / "answers-648.jsonl", [{**r, "text": tests[r["id"]]["new" if tests[r["id"]]["group"] == "A" else "old"]} if r["id"].startswith("corr/") else r
                                                                      for r in shared.read(run / "answers-648.jsonl")])
                    cls.record(rate, arm, folder, run)
        for rate in MEANT:
            steps = [0, 648] if rate == "5e-5" else [648]
            cls.cards["E05-1.5B" if rate == "5e-5" else f"E10-{rate}"] = {
                "lines": [1, 2, 3, 4], "arms": ["fixed", "mix"], "checkpoints": steps, "settings": {**SETTINGS, "lr": float(rate)}, "least_push": 1.0,
                "data": {n: shared.checksums(root / "e01-data" / n) for n in LINES}, "plan": analyse.plans(Toy(), root / "e01-data", LINES, ["fixed", "mix"], steps)}
        cls.cards["E07"] = {"lines": [1, 2, 3, 4], "registrations": {}, "trios": {n: [selective.trio_id(selective.trios(shared.read(root / "e01-data" / n / "tests.jsonl"), g)) for g in ("C", "CD")] for n in LINES}}

    @classmethod
    def record(cls, rate, arm, folder, run):
        found = json.loads(stat(arm, folder, run=run))
        if (rate, arm) != ("5e-5", "fixed"):
            found["args"]["checkpoints"], found["tests"] = "648", {"648": found["tests"]["648"]}
        found["args"]["lr"], found["rates"] = float(rate), {k: v * float(rate) / SETTINGS["lr"] for k, v in found["rates"].items()}
        (run / "stat.json").write_text(json.dumps(found), encoding="utf-8")

    @classmethod
    def publish(cls):
        """What E05 and E07 would have published about the lowest rate."""
        root = cls.root
        old = analyse.load(root / "e01-data", root / "5e-5", LINES, [0, 648], ["fixed", "mix"])
        trios = {n: selective.numbers(selective.trios(shared.read(root / "e01-data" / n / "tests.jsonl"), "CD"), selective.Line(root / "e01-data" / n, selective.EXAMPLE_NAMES),
                                      selective.texts(root / "5e-5/fixed" / n / "answers-648.jsonl")) for n in LINES}
        for path, what in (("E05/1.5B/summary.json", {"per_line": old}), ("E07/sizes.json", {"per_line": {"1.5B": trios}})):
            (root / "results" / path).parent.mkdir(parents=True)
            (root / "results" / path).write_text(json.dumps(what, default=float), encoding="utf-8")

    def run_it(self, cards=None, without=(), only={}, **folders):
        root, out, cards = self.root, io.StringIO(), {**self.cards, **(cards or {})}
        words = [folders.get("data", root / "e01-data"), folders.get("old", root / "5e-5"), root / "out.json", *(f"{r}{':' + only[r] if r in only else ''}={'-' if r in without else folders.get(r, root / r)}" for r in dose.RATES)]
        with mock.patch.object(sys, "argv", ["dose", "evaluate", *map(str, words)]), contextlib.redirect_stdout(out), mock.patch.object(selective, "registered", lambda n: cards[n]), \
                mock.patch.object(dose, "RESULTS", folders.get("results", root / "results")), mock.patch.object(analyse, "MIN_LINES", 4):
            try:
                dose.main()
            except SystemExit as stop:
                return f"{out.getvalue()}EXIT {stop.code}"
        return json.loads((root / "out.json").read_text(encoding="utf-8")) | {"printed": out.getvalue()}

    def test_verdicts(self):
        self.assertIsInstance(self.found, dict, self.found)
        got = {r: [self.found["rates"][r][q]["verdict"] for q in "123"] for r in dose.RATES}
        self.assertEqual({r: v[0] for r, v in got.items()}, {"1e-4": "DEAF + REFLEX + STUBBORN", "2e-4": "DEAF + REFLEX", "4e-4": "NOT MEASURABLE"})
        self.assertEqual(got["2e-4"][1:], ["WEAKER", "NO DIFFERENCE SHOWN"])
        self.assertEqual(got["1e-4"][2], "BOTH, MORE OFTEN THAN NOT")
        self.assertEqual(got["4e-4"][2], "NOT MEASURABLE", "A accepts too few corrections")
        self.assertEqual(self.found["rates"]["4e-4"]["1"]["limited by the floor"], ["A", "D"])
        for r, v in got.items():
            for q, x in zip("123", v):
                self.assertIn(f"{q}. {x}", self.found["printed"])

    def test_the_parts(self):
        for r, arms in MEANT.items():
            a, c, d = arms["mix"][:3]
            got = {k: v["mean"] for k, v in self.found["rates"][r]["95%"]["parts"].items()}
            for k, want in {"DEAF": 1 - a, "REFLEX": a - d, "STUBBORN": d - c, "untrained A - C": 1 - c, "untrained C - C": 1 - c}.items():
                self.assertAlmostEqual(got[k], want, 9, (r, k))
            if r != "5e-5":
                self.assertEqual([round(x["mean"], 9) for x in self.found["rates"][r]["1"]["parts"].values()], [round(got[k], 9) for k in dose.PARTS])
                a0, c0, d0 = MEANT["5e-5"]["mix"][:3]
                change = self.found["rates"][r]["change against the lowest rate"]["parts"]
                self.assertAlmostEqual(change["STUBBORN"]["mean"], (d - c) - (d0 - c0), 9)

    def test_the_trios(self):
        self.assertEqual(self.found["rates"]["2e-4"]["3"]["right trios"]["mean"], 0, "every update is missed")
        for r in RIGHT:
            wants = []
            for name in LINES:
                n, want = self.expected(name, r, "CD")
                self.assertEqual(n, 96)
                got = self.found["line by line"][r]["trios"][name]
                for k, v in want.items():
                    self.assertAlmostEqual(got[k], v, 12, (r, name, k))
                wants.append(want)
                if r == "5e-5":
                    self.assertNotIn("gained on the lowest rate", got)
                    continue
                before, facts = self.meant[name]["5e-5"], self.group(name)
                whole = {k: (all(v.values()), all(before[k].values())) for k, v in self.meant[name][r].items() if facts[k[0]] in "CD"}
                self.assertAlmostEqual(got["gained on the lowest rate"], sum(v == (True, False) for v in whole.values()) / 96, 12)
                self.assertAlmostEqual(got["lost on the lowest rate"], sum(v == (False, True) for v in whole.values()) / 96, 12)
            if r != "5e-5":
                third = self.found["rates"][r]["3"]
                self.assertAlmostEqual(third["right trios"]["mean"], np.mean([w["all_three"] for w in wants]), 12)
                self.assertAlmostEqual(third["updates taken, here and at the lowest rate"][0], np.mean([w["updated"] for w in wants]), 12)
                self.assertAlmostEqual(third["minus the lowest rate"]["mean"], np.mean([w["all_three"] - self.expected(n, "5e-5", "CD")[1]["all_three"] for w, n in zip(wants, LINES)]), 12)

    def test_signals_and_the_untrained_model(self):
        for r in ("1e-4", "2e-4"):
            second, (push_a, push_s) = self.found["rates"][r]["2"], MEANT[r]["fixed"][5:7]
            self.assertAlmostEqual(second["push S / push A"]["mean"], push_s / push_a, 3)
            self.assertEqual(set(second["push S / push A, line by line"]), set(LINES))
            x, y = MEANT[r]["mix"][5:7]
            self.assertAlmostEqual(self.found["rates"][r]["signals in arm mix"]["scrambled (D) / A"]["mean"], y / x, 3)
            self.assertTrue(any("before training 100.0%" in s for s in self.found["rates"][r]["remarks of E01"]))
            detail = self.found["rates"][r]["95%"]
            self.assertAlmostEqual(detail["untrained"]["accept_A"]["mean"], 1, 12)
            self.assertAlmostEqual(detail["loss in arm fixed"]["A - S"]["mean"], second["accept_A"] - second["accept_S"], 12)
            self.assertAlmostEqual(detail["update told apart"]["friend S"]["mean"], detail["arm fixed"]["told_apart_friend_S"]["mean"], 12)
            self.assertIn("untrained helper S", detail["update told apart"])
            self.assertIn("reading_kept", detail["arm fixed"])

    def test_a_rate_without_a_result(self):
        got = self.run_it(without=("4e-4", "1e-4"))
        self.assertEqual((got["without a result"], list(got["rates"])), (["1e-4, arm fixed", "1e-4, arm mix", "4e-4, arm fixed", "4e-4, arm mix"], ["5e-5", "2e-4"]))
        self.assertIn("4e-4\n   1. no result: arm mix is not complete\n   2. no result: arm fixed is not complete", got["printed"])
        self.assertEqual(got["rates"]["2e-4"], self.found["rates"]["2e-4"], "the level stays the same")

    def test_a_rate_with_one_arm(self):
        """The arm that is there gives the same verdicts and numbers as before, the other one none, and nobody looks into its folder."""
        for arm, other, questions in (("fixed", "mix", "23"), ("mix", "fixed", "1")):
            with tempfile.TemporaryDirectory() as tmp:
                shutil.copytree(self.root / "2e-4" / arm, pathlib.Path(tmp) / arm)
                got = self.run_it(only={"2e-4": arm}, without=("1e-4", "4e-4"), **{"2e-4": pathlib.Path(tmp)})
            self.assertIsInstance(got, dict, got)
            mine, whole = got["rates"]["2e-4"], self.found["rates"]["2e-4"]
            self.assertEqual({q: mine.get(q) for q in "123"}, {q: whole[q] if q in questions else None for q in "123"})
            self.assertEqual([x for x in got["without a result"] if x[0] == "2"], [f"2e-4, arm {other}"])
            for k, v in mine["95%"].items():
                self.assertEqual(v, {x: whole["95%"][k][x] for x in v}, k)              # the untrained model has no S beside arm mix alone
            self.assertEqual(set(whole["95%"]) - set(mine["95%"]), {"arm mix", "parts"} if arm == "fixed" else {"arm fixed", "loss in arm fixed", "update told apart", "trios"})
            self.assertTrue(set(mine["remarks of E01"]) <= set(whole["remarks of E01"]))
            self.assertIn(f"no result: arm {other} is not complete", got["printed"])

    def test_stops(self):
        card = self.cards["E10-2e-4"]
        for what, words in (({"cards": {"E10-2e-4": {**card, "settings": {**card["settings"], "lr": 1e-4}}}}, "2e-4: fixed/line-001: lr is 0.0002, registered 0.0001"),
                            ({"2e-4": self.root / "1e-4"}, "2e-4: fixed/line-001: lr is 0.0001, registered 0.0002"), ({"2e-4": self.root / "nothing"}, "missing or not registered"),
                            ({"cards": {"E10-2e-4": {**card, "plan": {}}}}, "does not follow the registered plan"), ({"cards": {"E10-2e-4": {**card, "lines": [1, 2, 3]}}}, "other lines than in E07"),
                            ({"old": self.root / "1e-4"}, "5e-5: ")):
            self.assertIn(words, self.run_it(**what), what)
        with mock.patch.object(sys, "argv", ["dose", "evaluate", *map(str, (self.root / "e01-data", self.root / "5e-5", self.root / "no.json", f"1e-4={self.root / '1e-4'}"))]):
            self.assertRaisesRegex(SystemExit, "all three rates", dose.main)
        self.assertFalse((self.root / "no.json").exists())

    def test_a_published_number_that_comes_out_differently(self):
        for path, where in (("E05/1.5B/summary.json", ("per_line", "mix", LINES[2], "648", "accept_C")), ("E07/sizes.json", ("per_line", "1.5B", LINES[1], "kept_twice"))):
            with tempfile.TemporaryDirectory() as tmp:
                for p in ("E05/1.5B/summary.json", "E07/sizes.json"):
                    known = copy.deepcopy(json.loads((self.root / "results" / p).read_text(encoding="utf-8")))
                    if p == path:
                        at = known
                        for k in where[:-1]:
                            at = at[k]
                        at[where[-1]] += 1e-6
                    (pathlib.Path(tmp) / p).parent.mkdir(parents=True)
                    (pathlib.Path(tmp) / p).write_text(json.dumps(known), encoding="utf-8")
                got = self.run_it(results=pathlib.Path(tmp))
                self.assertIn(f"{where[-1]} is published as", got)
                self.assertEqual(got.count("PROBLEM"), 1)


class Registration(unittest.TestCase):
    def test_only_the_rate_is_new(self):
        first = selective.registered("E05-1.5B")
        for rate in dose.RATES:
            card = dose.register(rate)
            self.assertEqual({k for k in first if first[k] != card.get(k)}, {"card", "checkpoints", "settings", "calibration"})
            self.assertEqual([k for k in first["settings"] if first["settings"][k] != card["settings"][k]], ["lr"])
            self.assertEqual((card["settings"]["lr"], card["checkpoints"], card["rate"]), (float(rate), [648], rate))
        self.assertEqual([float(r) / first["settings"]["lr"] for r in dose.RATES], [2, 4, 8])


if __name__ == "__main__":
    unittest.main()
