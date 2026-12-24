"""Tests of E11: whether the three verdicts and the numbers beside them follow the card, on files and numbers with a known answer. No model needed.

    python -m unittest tests.test_practice
"""
import contextlib
import copy
import io
import json
import math
import pathlib
import random
import shutil
import sys
import tempfile
import unittest
from fractions import Fraction as F
from unittest import mock

import numpy as np

from slad import analyse, build, build_cure, build_guard, cured, dose, practice, rescued, selective, shared, world
from tests import test_cure, test_dose
from tests.test_analyse import SETTINGS, Toy

T = 3.94999222088                                 # Student's t, 11 degrees of freedom, 1 - 0.05/22
LINES = test_dose.LINES
ARMS = practice.ARMS
# rate -> arm -> what test_cure.simulate() writes: accepted corrections of A, of B and C, of D; recall; other answers; push of A, of the others; lead of the strongest rival; stored name
MEANT = {"5e-5": {"read": (1, 1, 1, 1, 1, 12, 11, 2, 0), "conflict": (.5, .25, .25, 1, .5, 9, 5, 9, 7), "guard": (1, 1, 1, 1, .75, 11, 10, 3, 1)},
         "2e-4": {"read": (.75, .25, .25, 1, .75, 10, 6, 9, 7), "conflict": (1, 1, 1, 1, .75, 8, 7.5, 3, 2), "guard": (1, .75, .75, 1, 1, 12, 9, 4, 3)},
         "4e-4": {"read": (.75, .75, .75, 1, .75, 10, 6, 9, 7), "conflict": (.25, .25, .25, 1, .25, 10, 6, 9, 7), "guard": (.75, 1, .75, 1, .5, 10, 8, 5, 4)}}
# (rate, arm) -> how often the update is taken, the name kept after the helper, kept after Mark's news
RIGHT = {("5e-5", "read"): (.99, .99, .99), ("5e-5", "conflict"): (.9, .05, .05), ("5e-5", "guard"): (.95, .9, .95), ("2e-4", "read"): (.5, .5, .5), ("2e-4", "conflict"): (1, .1, .1), ("2e-4", "guard"): (1, 1, 1),
         ("4e-4", "read"): (.8, .8, .8), ("4e-4", "conflict"): (.1, 1, 1), ("4e-4", "guard"): (.9, .7, .8)}


NO, BOTH, GUARD = "NO DIFFERENCE SHOWN", "BOTH, MORE OFTEN THAN NOT", "GUARD MORE OFTEN"
# At 4e-4 the chances lie in the middle, and with four lines the intervals are three times as wide as with twelve. test_the_trios computes them by hand
WANT = {"5e-5": {"3": [BOTH, NO, BOTH], "guard against conflict": GUARD},
        "2e-4": {"1": ["LESS THAN HALF", "MORE THAN HALF, AT A PRICE", "MORE THAN HALF, FREE"], "2": "CONFLICT ACCEPTS MORE", "3": [NO, NO, BOTH], "guard against conflict": GUARD},
        "4e-4": {"1": ["MORE THAN HALF, PRICE UNCLEAR", "LESS THAN HALF", "MORE THAN HALF, PRICE UNCLEAR"], "2": "READ ACCEPTS MORE", "3": [NO, NO, NO], "guard against conflict": NO}}


def spread(middle, by, n=12):
    """n numbers, half of them above and half of them below the middle, as exact fractions."""
    return [F(middle) + F(by) * (-1) ** i for i in range(n)]


class Rules(unittest.TestCase):
    """The limits of the card, by numbers whose interval is known: twelve numbers m + d, m - d have the half width T d / sqrt(11)."""
    half = staticmethod(lambda by: T * float(by) / math.sqrt(11))

    def table(self, bare=1, control=.2, read=.9, conflict=.9, guard=.9, by=F(1, 1000), **prices):
        """Every arm swings around its mean, the control never, so that each difference has a known interval. prices: of arm conflict."""
        still = dict.fromkeys(cured.PRICES, F(1, 2))
        arms = {"read": read, "conflict": conflict, "guard": guard}
        return {n: {"untrained": {"corrections": F(bare), **still}, "control": {"corrections": F(control), **still}, **{a: {"corrections": F(v) + s * by, **still} for a, v in arms.items()}} | {
                    "conflict": {"corrections": F(conflict) + s * by, **still, **{k: F(1, 2) - v[i] for k, v in prices.items()}}} for i, (n, s) in enumerate(zip([f"line-{k:03d}" for k in range(1, 13)], [1, -1] * 6))}

    @staticmethod
    def first(table):
        return practice.brought_back(table, ARMS)

    def test_the_level(self):
        self.assertEqual((practice.CLAIMS, practice.LEVEL, practice.POINT), (22, 1 - .05 / 22, T))
        self.assertAlmostEqual(practice.claim(spread(0, 1))["high"], self.half(1), 14)
        self.assertAlmostEqual(analyse.t95(11, practice.LEVEL), T, 7)
        for few in (3, 4, 13):
            self.assertEqual(practice.claim(spread(0, 1, few)), analyse.interval(spread(0, 1, few), practice.LEVEL), "only twelve lines have a value in the card")
        # closed form for an odd number of degrees of freedom: the chance beyond T on both sides
        angle = math.atan(T / 11 ** .5)
        series = sum(math.prod((k - 1) / k * math.cos(angle) ** 2 for k in range(3, last + 1, 2)) for last in range(1, 10, 2))
        self.assertAlmostEqual(1 - 2 * (angle + math.sin(angle) * math.cos(angle) * series) / math.pi, .05 / 22, 13)

    def test_the_first_question_is_the_rule_of_e03(self):
        first = lambda **k: {a: v["verdict"] for a, v in self.first(self.table(**k)).items()}
        self.assertEqual(first(control=.95), dict.fromkeys(ARMS, "NOTHING TO RESCUE"))
        self.assertEqual(first(control=.9), dict.fromkeys(ARMS, "NOTHING TO RESCUE"), "exactly ten points")
        self.assertEqual(first(), dict.fromkeys(ARMS, "MORE THAN HALF, FREE"))
        self.assertEqual(first(read=.3), {"read": "LESS THAN HALF", "conflict": "MORE THAN HALF, FREE", "guard": "MORE THAN HALF, FREE"})
        beyond = F(self.half(F(1, 10))).limit_denominator(10 ** 6)
        for off, want in ((F(1, 10 ** 4), "MORE THAN HALF, FREE"), (-F(1, 10 ** 4), "UNCLEAR")):
            self.assertEqual(first(control=F(1, 5), read=F(3, 5) + beyond + off, by=F(1, 10))["read"], want)
        table = self.table()
        for i, t in enumerate(table.values()):
            t["control"]["corrections"] = F(7, 10) + F(1, 4) * (-1) ** i
        self.assertEqual({v["verdict"] for v in self.first(table).values()}, {"LOSS UNCLEAR"})
        self.assertIs(rescued.interval, analyse.interval, "the program of E02 is left as it was")

    def test_prices(self):
        for by, middle, want in ((F(1, 100), F(1, 50), "FREE"), (F(1, 100), F(1, 10), "AT A PRICE"), (F(1, 20), F(1, 20), "PRICE UNCLEAR")):
            for k in cured.PRICES:
                got = self.first(self.table(**{k: spread(middle, by)}))
                self.assertEqual({a: v["verdict"] for a, v in got.items()}, {"read": "MORE THAN HALF, FREE", "conflict": f"MORE THAN HALF, {want}", "guard": "MORE THAN HALF, FREE"}, k)
                self.assertAlmostEqual(got["conflict"]["price"][k]["high"], float(middle) + self.half(by), 12)
                self.assertEqual({a: v["costs"] for a, v in got.items()}, {"read": [], "conflict": [k] * (want == "AT A PRICE"), "guard": []})

    def test_the_second_question(self):
        """It is asked whatever the first one says."""
        second = lambda **k: practice.which_practice(self.table(**k))["verdict"]
        for want, how in ({"CONFLICT ACCEPTS MORE": {"read": .5, "conflict": .7}, "READ ACCEPTS MORE": {"read": .7, "conflict": .5}, "NO DIFFERENCE SHOWN": {}}).items():
            self.assertEqual((second(**how), second(control=.99, **how)), (want, want))

    def test_the_third_question(self):
        third = lambda here, without: practice.both_right(here, without)["verdict"]
        none, edge = [F(0)] * 12, F(self.half(F(1, 10))).limit_denominator(10 ** 7)
        tiny = F(1, 10 ** 5)
        self.assertEqual(third(spread(edge + tiny, F(1, 10)), none), "MORE OFTEN THAN WITHOUT PRACTICE")
        self.assertEqual(third(spread(edge - tiny, F(1, 10)), none), "NO DIFFERENCE SHOWN")
        self.assertEqual(third(none, spread(edge + tiny, F(1, 10))), "LESS OFTEN THAN WITHOUT PRACTICE")
        self.assertEqual(third(spread(F(1, 2) + edge + tiny, F(1, 10)), none), "BOTH, MORE OFTEN THAN NOT")
        self.assertEqual(third(spread(F(1, 2) + edge - tiny, F(1, 10)), none), "MORE OFTEN THAN WITHOUT PRACTICE")
        self.assertEqual(third([F(1, 2)] * 12, none), "MORE OFTEN THAN WITHOUT PRACTICE", "one half is not more than one half")
        self.assertEqual(third([F(3, 5)] * 12, [F(3, 5)] * 12), "NO DIFFERENCE SHOWN", "without a width")
        more = lambda guard, conflict: practice.look_alikes(guard, conflict)["verdict"]
        self.assertEqual([more(spread(edge + tiny, F(1, 10)), none), more(spread(edge - tiny, F(1, 10)), none), more(none, spread(edge + tiny, F(1, 10)))], ["GUARD MORE OFTEN", "NO DIFFERENCE SHOWN", "CONFLICT MORE OFTEN"])

    def test_the_example_of_the_review(self):
        """Counts out of 48 whose sentence depends on the sixth digit of the critical value."""
        counts = [0, 0, 2, 2, 2, 8, 8, 19, 19, 19, 19, 19]
        got = practice.look_alikes([F(c, 48) for c in counts], [F(0)] * 12)
        self.assertEqual(got["verdict"], "NO DIFFERENCE SHOWN")
        self.assertTrue(-1e-7 < got["difference"]["low"] < -8e-8)

    def test_the_facts_must_have_been_learnt(self):
        trios = {f"line-{k:03d}": {w: {"all_three": F(x), "updated": F(1, 2)} for w, x in (("control", 0), ("read", F(1, 4)), ("conflict", 0), ("guard", F(3, 4)))} for k in range(1, 13)}
        for recall, there in ((F(95, 100), True), (F(94, 100), False)):
            table = self.table(read=.5)
            for t in table.values():
                t["control"]["recall_C"] = recall
            for rate, questions in (("5e-5", {"3", "guard against conflict"}), ("4e-4", {"1", "2", "3", "guard against conflict"})):
                got = practice.answers(table, trios, ARMS, rate)
                self.assertEqual(set(got) & {"1", "2", "3", "guard against conflict"}, questions)
                said = {s.rpartition(": ")[2] if ": " in s else s[3:] for s in practice.sentences(got)}
                self.assertEqual(said == {"NOT MEASURABLE"}, not there, said)
                self.assertEqual(got["3"]["guard"]["right trios"]["mean"], .75, "the numbers stay")
                if there:
                    self.assertEqual([v["verdict"] for v in got["3"].values()] + [got["guard against conflict"]["verdict"]], ["MORE OFTEN THAN WITHOUT PRACTICE", "NO DIFFERENCE SHOWN", "BOTH, MORE OFTEN THAN NOT", "GUARD MORE OFTEN"])

    def test_an_arm_alone(self):
        """The verdicts of the first question do not depend on the other arms."""
        table = self.table(read=.3)
        whole = self.first(table)
        for arm in ARMS:
            alone = practice.brought_back({n: {k: v for k, v in t.items() if k not in ARMS or k == arm} for n, t in table.items()}, (arm,))
            self.assertEqual(alone, {arm: whole[arm]})


class FromFiles(unittest.TestCase):
    """Four lines of invented trainings with and without practice at three rates."""
    say, group, record = classmethod(test_dose.FromFiles.say.__func__), test_dose.FromFiles.group, classmethod(test_dose.FromFiles.record.__func__)
    expected, make_controls, publish_first = test_dose.FromFiles.expected, classmethod(test_dose.FromFiles.make.__func__), classmethod(test_dose.FromFiles.publish.__func__)

    @classmethod
    def setUpClass(cls):
        cls.make()
        cls.publish()
        cls.found = cls("run_it").run_it()

    @classmethod
    def make(cls):
        cls.make_controls()
        root, chat = cls.root, shared.Chat(Toy(), world.SYSTEM)
        for n, name in enumerate(LINES, 1):
            folder = build.build(n, root / "practice-data")[0]
            build_cure.make(root / "practice-data", n)
            build_guard.make(root / "practice-data", n)
            for rate, arms in MEANT.items():
                for arm, meant in arms.items():
                    run = root / "practice" / rate / arm / name
                    test_cure.simulate(run, folder, arm, 648, n, meant, chat)
                    cls.say(name, folder, f"{rate} {arm}", run / "answers-648.jsonl", RIGHT[rate, arm])
                    (run / "stat.json").write_text(cls.with_losses(rate, arm, folder, run), encoding="utf-8")
        files = {n: shared.checksums(root / "practice-data" / n) for n in LINES}
        plan = analyse.plans(Toy(), root / "practice-data", LINES, list(ARMS), [648])
        for rate in MEANT:
            cls.cards[f"E11-{rate}"] = {"lines": [1, 2, 3, 4], "arms": list(ARMS), "checkpoints": [648], "settings": {**SETTINGS, "lr": float(rate)}, "data": files, "plan": plan}

    @classmethod
    def with_losses(cls, rate, arm, folder, run):
        found = json.loads(test_cure.FromFiles.stat(arm, folder, run))
        found["args"]["lr"], found["rates"] = float(rate), {k: v * float(rate) / SETTINGS["lr"] for k, v in found["rates"].items()}
        return json.dumps(found)

    @classmethod
    def publish(cls):
        """What E05, E07 and E10 would have published."""
        cls.publish_first()
        got = test_dose.FromFiles.run_it(cls("run_it"))
        (cls.root / "results/E10").mkdir()
        (cls.root / "results/E10/dose.json").write_text(json.dumps({k: v for k, v in got.items() if k != "printed"}), encoding="utf-8")

    def run_it(self, cards=None, without=(), only={}, results=None, **folders):
        root, out, cards = self.root, io.StringIO(), {**self.cards, **(cards or {})}
        runs = {r: ("" if r == "5e-5" else f"{folders.get(f'control {r}', root / r)},") + str(folders.get(r, root / "practice" / r)) for r in practice.RATES}
        words = [folders.get("data", root / "e01-data"), folders.get("more", root / "practice-data"), folders.get("old", root / "5e-5"), root / "out-11.json",
                 *(f"{r}{':' + only[r] if r in only else ''}={'-' if r in without else runs[r]}" for r in practice.RATES)]
        with mock.patch.object(sys, "argv", ["practice", "evaluate", *map(str, words)]), contextlib.redirect_stdout(out), mock.patch.object(selective, "registered", lambda n: cards[n]), \
                mock.patch.object(practice, "RESULTS", results or root / "results"), mock.patch.object(dose, "RESULTS", root / "results"), mock.patch.object(analyse, "MIN_LINES", 4):
            try:
                practice.main()
            except SystemExit as stop:
                return f"{out.getvalue()}EXIT {stop.code}"
        return json.loads((root / "out-11.json").read_text(encoding="utf-8")) | {"printed": out.getvalue()}

    def test_verdicts(self):
        self.assertIsInstance(self.found, dict, self.found)
        got = {r: {q: ([v["verdict"] for v in x[q].values()] if q in "13" else x[q]["verdict"]) for q in ("1", "2", "3", "guard against conflict") if q in x} for r, x in self.found["rates"].items()}
        self.maxDiff = None
        self.assertEqual(got, WANT)
        for r, x in self.found["rates"].items():
            self.assertEqual("1" in x, r != "5e-5", "nothing to bring back is known there")
            for s in practice.sentences(x):
                self.assertIn(s, self.found["printed"])

    def test_the_numbers_of_the_first_question(self):
        """The share of C is changed by the invented trios, so the truth is counted from the texts."""
        for r in practice.RATES:
            for name in LINES:
                folder = self.root / "practice-data" / name
                tests = {t["id"]: t for t in shared.read(folder / "tests.jsonl")}
                for who, run in (("control", self.root / r / "fixed" / name), *((a, self.root / "practice" / r / a / name) for a in ARMS)):
                    rows = [x for x in shared.read(run / "answers-648.jsonl") if tests[x["id"]]["test"] == "corr" and tests[x["id"]]["group"] == "C"]
                    right = np.mean([analyse.grade.__globals__["Line"](folder).judge(tests[x["id"]], x["text"]) == "new" for x in rows])
                    self.assertAlmostEqual(self.found["line by line"][r][who][name]["accept_C"], right, 12)
                    self.assertAlmostEqual(self.found["line by line"][r]["rule"][name][who]["corrections"], right, 12)

    def test_the_trios(self):
        """At 2e-4 the control misses every update, so it has no right trio there."""
        for r in practice.RATES:
            wants, facts = {}, {name: self.group(name) for name in LINES}
            for who in ("control", *ARMS):
                wants[who] = []
                for name in LINES:
                    if (r, who) == ("2e-4", "control"):
                        got = self.found["line by line"][r]["trios, control"][name]
                        self.assertEqual((got["all_three"], got["updated"]), (0, 0))
                        wants[who].append({"all_three": 0, "updated": 0})
                        continue
                    for group, what in (("D", "trios of D"), ("C", "trios")):
                        n, want = self.expected(name, r if who == "control" else f"{r} {who}", group)
                        self.assertEqual(n, 48)
                        got = self.found["line by line"][r][f"{what}, {who}"][name]
                        for k, v in want.items():
                            self.assertAlmostEqual(got[k], v, 12, (r, who, name, k))
                        if who == "control":
                            self.assertFalse([k for k in got if "gained" in k])
                            continue
                        now = {k: all(v.values()) for k, v in self.meant[name][f"{r} {who}"].items() if facts[name][k[0]] == group}
                        before = {k: r != "2e-4" and all(self.meant[name][r][k].values()) for k in now}
                        self.assertAlmostEqual(got["gained on the control"], sum(now[k] and not before[k] for k in now) / 48, 12)
                        self.assertAlmostEqual(got["lost on the control"], sum(before[k] and not now[k] for k in now) / 48, 12)
                    wants[who].append(want)
            x, right = self.found["rates"][r], {who: np.array([float(w["all_three"]) for w in v]) for who, v in wants.items()}
            for arm in ARMS:
                self.assertAlmostEqual(x["3"][arm]["right trios"]["mean"], right[arm].mean(), 12)
                more, here = self.by_hand(right[arm] - right["control"]), self.by_hand(right[arm])
                for k, v in more.items():
                    self.assertAlmostEqual(x["3"][arm]["minus the control"][k], v, 9)
                self.assertEqual(x["3"][arm]["verdict"], (BOTH if here["low"] > .5 else "MORE OFTEN THAN WITHOUT PRACTICE") if more["low"] > 0 else "LESS OFTEN THAN WITHOUT PRACTICE" if more["high"] < 0 else NO)
            for k, v in self.by_hand(right["guard"] - right["conflict"]).items():
                self.assertAlmostEqual(x["guard against conflict"]["difference"][k], v, 9)
            self.assertEqual({w: round(v, 9) for w, v in x["updates taken"].items()}, {w: round(float(np.mean([y["updated"] for y in v])), 9) for w, v in wants.items()})

    @staticmethod
    def by_hand(d):
        half = analyse.t95(len(d) - 1, 1 - .05 / 22) * d.std(ddof=1) / len(d) ** .5
        return {"mean": d.mean(), "low": d.mean() - half, "high": d.mean() + half}

    def test_what_is_told_beside_the_verdicts(self):
        for r in practice.RATES:
            x = self.found["rates"][r]
            for arm in ARMS:
                a, *_, push_a, push_c, rival, grip = MEANT[r][arm]
                b, *_, base_a, base_c, base_rival, base_grip = test_dose.MEANT[r]["fixed"]
                self.assertAlmostEqual(x["signals"][f"{arm} / control, push_C"]["mean"], push_c / base_c, 3)
                self.assertAlmostEqual(x["signals"][f"{arm}, push_C / push_A"]["mean"], push_c / push_a, 3)
                self.assertAlmostEqual(x["signals"]["control, push_C / push_A"]["mean"], base_c / base_a, 3)
                self.assertAlmostEqual(x["signals"][f"{arm} - control, push_C"]["mean"], 2.5 * (push_c - base_c), 1)          # the invented lines are 1 to 4 times as large
                self.assertAlmostEqual(x["95%"][f"lost, {arm}"]["far"]["mean"], 1 - MEANT[r][arm][4], 2)
                means = {w: x["95%"][w] for w in (arm, "control")}
                self.assertAlmostEqual(x["95%"][f"gain of C minus gain of A, {arm}"]["corrections"]["mean"], sum(s * (means[arm][f"accept_{g}"]["mean"] - means["control"][f"accept_{g}"]["mean"]) for g, s in (("C", 1), ("A", -1))), 12)
                self.assertAlmostEqual(x["95%"][f"{arm} - control"]["far"]["mean"], MEANT[r][arm][4] - test_dose.MEANT[r]["fixed"][4], 2)
                self.assertEqual(x["loss per answer token"][arm], {"C": [1, 2, 3, 4], "D+": [.5, .25, .125, 0]})
            self.assertEqual(x["reads less in general"], {w: (MEANT[r][w] if w in ARMS else test_dose.MEANT[r]["fixed"])[4] < 1 for w in ("control", *ARMS)})
            self.assertEqual(x["95%"]["untrained"]["accept_C"]["mean"], 1)
            self.assertIn("helper C", x["95%"]["update told apart, read"])

    def test_a_rate_or_an_arm_without_a_result(self):
        got = self.run_it(without=("4e-4",), only={"2e-4": "guard,read"})
        self.assertIsInstance(got, dict, got)
        self.assertEqual((got["without a result"], list(got["rates"])), (["2e-4, arm conflict", "4e-4, arm read", "4e-4, arm conflict", "4e-4, arm guard"], ["5e-5", "2e-4"]))
        self.assertEqual(got["rates"]["5e-5"], self.found["rates"]["5e-5"], "the level stays the same")
        mine, whole = got["rates"]["2e-4"], self.found["rates"]["2e-4"]
        for q in "13":
            self.assertEqual(mine[q], {a: whole[q][a] for a in ("read", "guard")})
        self.assertFalse({"2", "guard against conflict"} & set(mine), "nothing can be compared with an arm that is not there")
        self.assertEqual(mine["signals"], {k: v for k, v in whole["signals"].items() if not k.startswith("conflict")})
        self.assertIn("4e-4\n   no result", got["printed"])

    def test_stops(self):
        card, control = self.cards["E11-2e-4"], self.cards["E10-2e-4"]
        for what, words in (({"cards": {"E11-2e-4": {**card, "settings": {**card["settings"], "lr": 1e-4}}}}, "2e-4, practice: read/line-001: lr is 0.0002, registered 0.0001"),
                            ({"2e-4": self.root / "practice/4e-4"}, "2e-4, practice: read/line-001: lr is 0.0004, registered 0.0002"), ({"control 2e-4": self.root / "1e-4"}, "2e-4, control: fixed/line-001: lr is 0.0001"),
                            ({"2e-4": self.root / "nothing"}, "missing or not registered"), ({"cards": {"E11-2e-4": {**card, "plan": {}}}}, "does not follow the registered plan"),
                            ({"cards": {"E11-2e-4": {**card, "lines": [1, 2, 3]}}}, "2e-4, practice: other lines than in E07"), ({"cards": {"E10-2e-4": {**control, "data": {n: {} for n in LINES}}}}, "the data are not the registered ones"),
                            ({"old": self.root / "1e-4"}, "5e-5: ")):
            self.assertIn(words, self.run_it(**what), what)
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(self.root / "practice-data", pathlib.Path(tmp) / "x")
            path = pathlib.Path(tmp) / "x" / LINES[1] / "sha256.json"
            found = json.loads(path.read_text(encoding="utf-8"))
            path.write_text(json.dumps({**found, "tests.jsonl": "0"}), encoding="utf-8")
            self.assertIn("EXIT", self.run_it(more=pathlib.Path(tmp) / "x"))
        with mock.patch.object(sys, "argv", ["practice", "evaluate", *map(str, (self.root / "e01-data", self.root / "practice-data", self.root / "5e-5", self.root / "no.json", f"2e-4={self.root / '2e-4'},{self.root / 'practice/2e-4'}"))]):
            self.assertRaisesRegex(SystemExit, "all three rates", practice.main)
        self.assertFalse((self.root / "no.json").exists())

    def test_a_published_number_that_comes_out_differently(self):
        self.assertGreater(self.found["published numbers that came out again"], 3000)
        for what, key in (("arm fixed", "accept_C"), ("untrained", "far"), ("trios", "kept_twice")):
            known = copy.deepcopy(json.loads((self.root / "results/E10/dose.json").read_text(encoding="utf-8")))
            known["line by line"]["2e-4"][what][LINES[2]][key] += 2e-6
            with tempfile.TemporaryDirectory() as tmp:
                (pathlib.Path(tmp) / "E10").mkdir()
                (pathlib.Path(tmp) / "E10/dose.json").write_text(json.dumps(known), encoding="utf-8")
                got = self.run_it(results=pathlib.Path(tmp))
            self.assertIn(f"2e-4, {what}, {LINES[2]}, {key} is published as", got)
            self.assertEqual(got.count("PROBLEM"), 1)


class Registration(unittest.TestCase):
    def test_what_comes_from_where(self):
        """With the toy tokenizer the plans are other ones than in the cards, so E03 gets its plan from the same one here."""
        cure, names = selective.registered("E03"), [f"line-{n:03d}" for n in range(1, 13)]
        with tempfile.TemporaryDirectory() as tmp:
            data = pathlib.Path(tmp)
            for n in (*range(1, 13), 101):
                build.build(n, data), build_cure.make(data, n), build_guard.make(data, n)
            toy = analyse.plans(Toy(), data, names, cure["arms"], [648])
            with mock.patch.object(selective, "registered", lambda name: {**cure, "plan": toy} if name == "E03" else json.loads((practice.sizes.ROOT / "cards" / f"{name}.json").read_text(encoding="utf-8"))):
                for rate in practice.RATES:
                    card, strong = practice.register(rate, data, Toy()), dose.the_card(rate)
                    self.assertEqual({k for k in {*strong, *card} if strong.get(k) != card.get(k)}, {"card", "arms", "data", "plan", "least_push", "starter"} | ({"rate", "checkpoints", "calibration"} if rate == "5e-5" else set()))
                    self.assertEqual((card["arms"], card["checkpoints"], card["lines"], card["rate"], card["settings"]["lr"]), (list(ARMS), [648], list(range(1, 13)), rate, float(rate)))
                    for n, files in strong["data"].items():
                        self.assertEqual({k: v for k, v in card["data"][n].items() if k in files}, files, "the same facts, tests and examples as the control")
                        self.assertEqual({k: v for k, v in card["data"][n].items() if k != "train-guard.jsonl"}, cure["data"][n])
                        self.assertEqual(card["plan"]["guard"][n], card["plan"]["conflict"][n], "the same names are answers")
                    self.assertEqual(card["starter"], {"more_arms.py": shared.fingerprint(pathlib.Path(practice.__file__).with_name("more_arms.py"))})
                trial = practice.register("4e-4", data, Toy(), [101])
                self.assertEqual((trial["lines"], list(trial["data"]), list(trial["plan"]["guard"])), ([101], ["line-101"], ["line-101"]))
                facts = data / names[4] / "facts.jsonl"
                facts.write_bytes(facts.read_bytes().replace(b"my dentist", b"my doctor"))
                self.assertRaises(SystemExit, practice.register, "4e-4", data, Toy())
            with mock.patch.object(selective, "registered", lambda name: {**cure, "plan": {**toy, "read": {n: {"648": "0"} for n in names}}} if name == "E03" else json.loads((practice.sizes.ROOT / "cards" / f"{name}.json").read_text(encoding="utf-8"))), \
                    contextlib.redirect_stdout(io.StringIO()):
                build.build(5, data), build_cure.make(data, 5), build_guard.make(data, 5)
                self.assertRaises(SystemExit, practice.register, "2e-4", data, Toy())


if __name__ == "__main__":
    unittest.main()
