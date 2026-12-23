"""E06, the corrections with one question only: the numbers from files whose content is known, the rule, the sentences, and the registration from the published calibrations."""
import json
import math
import pathlib
import sys
import tarfile
import tempfile
import unittest
from fractions import Fraction as F

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import test_analyse as made_up  # noqa: E402
import test_sizes  # noqa: E402
from slad import analyse, build, calibration, one_question, sizes  # noqa: E402
from slad.analyse import mean  # noqa: E402

CARDS = {s: json.loads(p.read_text(encoding="utf-8")) for s in sizes.SIZES if (p := ROOT / "cards" / f"E05-{s}.json").exists()}
CARD = json.loads(p.read_text(encoding="utf-8")) if (p := ROOT / "cards" / "E06.json").exists() else None


class FromFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.made = made_up.Study(tmp.name, range(1, 4), seed=6)
        cls.card = json.loads(made_up.registration(tmp.name, cls.made.data, cls.made.names).read_text(encoding="utf-8")) | {"size": "14B"}
        cls.found, cls.whole = one_question.study(cls.made.data, cls.made.runs, cls.card, 1.0)

    def meant(self, arm, line, groups, questions=("q2",)):
        """Accepted corrections, push and rival, from what the study was made of."""
        here = lambda t: t["test"] == "corr" and t["group"] in groups and t["q"] in questions
        said = [c == "new" for t, c, _ in self.made.answers[arm, line, 648] if here(t)]
        pairs = [p for p in self.made.pairs[arm, line, 648] if here(p["t"]) and not p["stem"] and "why" not in p]
        both = lambda key: float(mean(F(p[w][key], 2000) for p in pairs for w in made_up.BOTH) * 2)
        return sum(said) / len(said), both("push"), both("rival")

    def test_only_one_question_counts(self):
        for arm, groups in (("fixed", ("A", "S")), ("mix", ("A", "C", "D"))):
            for line in self.made.names:
                now = self.found["per_line"][arm][line]["648"]
                for g in groups:
                    for key, want in zip(("accept", "push", "rival"), self.meant(arm, line, "CD" if g == "S" else g)):
                        self.assertAlmostEqual(now[f"{key}_{g}"], want, 6, (arm, line, g, key))
                self.assertFalse([k for k in now if "stem" in k or "q1" in k])

    def test_every_other_test_stays_whole(self):
        for line in self.made.names:
            rows = analyse.grade(self.made.data / line, self.made.runs / "fixed" / line, 648)
            whole, now = analyse.line_numbers(rows, together=True), self.found["per_line"]["fixed"][line]["648"]
            self.assertEqual({r["q"] for r in rows if r["test"] == "closed"}, {"q1", "q2"})
            for k in ("recall_S", "recall_B", "say_S", "age_S", "mark_A", "far", "general"):
                self.assertAlmostEqual(now[k], float(whole[k]), 9, k)

    def test_the_gap_from_all_eight_prompts(self):
        for line in self.made.names:
            a, s = (self.meant("fixed", line, g, ("q1", "q2"))[0] for g in ("A", "CD"))
            self.assertAlmostEqual(self.whole[line], 100 * (a - s), 9)

    def test_trainings_that_were_not_registered(self):
        other = self.card | {"settings": {**self.card["settings"], "lr": 3e-5}}
        with self.assertRaisesRegex(SystemExit, "PROBLEM: 14B: fixed/line-001: lr is 0.0001, registered 3e-05"):
            one_question.study(self.made.data, self.made.runs, other, 1.0)

    def test_three_lines_are_too_few(self):
        self.assertEqual(self.found["decision"]["verdict"], "NO VERDICT: too few lines")


class Rule(unittest.TestCase):
    def verdict(self, **checks):
        """Lines of a clear loss as they look with one question: nothing of the other one and nothing after the stem."""
        lines = made_up.Rule().lines(checks=checks)
        return one_question.rule([{k: v for k, v in x.items() if "stem" not in k and "q1" not in k and "q2" not in k} for x in lines], 0.0)["verdict"]

    def test_six_comparisons(self):
        self.assertEqual(self.verdict(), "WEAKER")
        for name in ("turn", "note", "w1", "w2", "in logits", "clean pairs"):
            self.assertEqual(self.verdict(**{name: 1.2}), "WEAKER" + made_up.PARTLY, name)

    def test_the_rule_of_e01_is_as_before(self):
        kept = dict(analyse.MARGINS), dict(analyse.MEASURES)
        self.verdict()
        with self.assertRaises(Exception):
            one_question.rule([{}] * 12, 0.0)
        self.assertEqual((dict(analyse.MARGINS), dict(analyse.MEASURES)), kept)
        self.assertEqual(len(kept[0]) + len(kept[1]), 9)

    def test_the_calibration_is_as_before(self):
        kept = calibration.line_numbers
        with self.assertRaises(ValueError), one_question.with_one_question():
            self.assertIsNot(calibration.line_numbers, kept)
            raise ValueError
        self.assertIs(calibration.line_numbers, kept)


class Sentences(unittest.TestCase):
    def test_over_five_sizes(self):
        made = {s: test_sizes.study(a=.9, s=.5 + .1 * x, r=test_sizes.shaken(s, .8)) for s, x in test_sizes.X.items()}
        whole = {s: {n: 40 - 5 * x for n in test_sizes.NAMES} for s, x in test_sizes.X.items()}
        found = one_question.compare(made, whole)
        self.assertEqual(found["ratio"]["sentence"], f"with one question: {sizes.RATIO[0][0]}")
        self.assertEqual(found["gap"]["sentence"], f"with one question: {sizes.GAP[1][0]}")
        self.assertAlmostEqual(found["gap"]["mean"], -10)
        self.assertAlmostEqual(found["beside"]["gap from all eight prompts"]["mean"], -5)
        self.assertNotIn("sentence", found["beside"]["gap from all eight prompts"])

    def test_a_size_that_does_not_count(self):
        """For the ratio, for the gap (then the gap from all prompts leaves it out, too, whatever it says there), and too few sizes for a sentence."""
        whole = {s: {n: 40 - 5 * x for n in test_sizes.NAMES} for s, x in test_sizes.X.items()}
        made = {s: test_sizes.study(r=.8) for s in test_sizes.X}
        found = one_question.compare(made | {"0.5B": test_sizes.study("NOT MEASURABLE: the answers do not begin with a name")}, whole)
        self.assertEqual(found["ratio"]["sentence"], f"with one question: exploratory, without the model of 0.5 billion: {sizes.RATIO[2][0]}")
        self.assertEqual(found["beside"]["gap from all eight prompts"]["sizes"], list(sizes.SIZES))
        found = one_question.compare(made | {"0.5B": test_sizes.study(a=.4, s=.1)}, whole | {"0.5B": dict.fromkeys(test_sizes.NAMES, 1000.0)})
        self.assertTrue(found["gap"]["sentence"].startswith("with one question: exploratory, without the model of 0.5 billion: "))
        self.assertEqual(found["beside"]["gap from all eight prompts"]["sizes"], list(sizes.SIZES)[1:])
        self.assertAlmostEqual(found["beside"]["gap from all eight prompts"]["mean"], -5)
        found = one_question.compare(made | {s: test_sizes.study(recall=.9) for s in ("0.5B", "1.5B", "14B")}, whole)
        self.assertEqual(found["gap"]["sentence"], "with one question: no sentence: fewer than three sizes can be measured")
        self.assertNotIn("gap from all eight prompts", found["beside"])

    def test_a_push_that_has_vanished(self):
        gone = test_sizes.study(r=[.8] * 11 + [.005])
        found = one_question.compare({s: gone if s == "14B" else test_sizes.study(r=.8) for s in test_sizes.X}, {s: dict.fromkeys(test_sizes.NAMES, 1.0) for s in test_sizes.X})
        self.assertEqual(found["ratio"]["sentence"], "with one question: the push of stored facts has all but vanished in line 12 of the model of 14 billion; "
                                                     f"exploratory, without the model of 14 billion: {sizes.RATIO[2][0]}")


@unittest.skipUnless(CARD, "not registered yet")
class Registration(unittest.TestCase):
    def test_it_follows_from_the_published_calibrations(self):
        """The rates and the least signals of all sizes, once with both questions (E05) and once with one (E06)."""
        with tempfile.TemporaryDirectory() as tmp:
            work = pathlib.Path(tmp)
            for f in (ROOT / "results" / "E05" / "calibration").glob("*.tar.xz"):
                with tarfile.open(f) as tar:
                    tar.extractall(work, filter="data")
            for n in sizes.LINES:
                build.build(int(n[-3:]), work)
            find = lambda s: sizes.chosen(s, work / "e05" / s, work)
            for s, c in CARDS.items():
                if (found := find(s))["lr"] == c["settings"]["lr"]:                  # not so for a side look at another rate
                    self.assertEqual(found["least"], c["least_push"], s)
            with self.assertRaisesRegex(SystemExit, "14B IS LEFT OUT, step 5: the first token tells the outcome in only 89.2%"):
                find("14B")
            with one_question.with_one_question():
                found = find("14B")
            self.assertEqual((found["least"], found["lr"], found["lines"]["line-101"]["agreement_strict_A"]), (CARD["least"]["14B"], CARD["settings"]["lr"], 1))
            for s, want in CARD["least"].items():
                self.assertEqual(one_question.least(s, (CARDS | {"14B": CARD})[s]["settings"]["lr"], work), want, s)

    def test_it_differs_from_the_others_only_where_it_must(self):
        self.assertEqual(sizes.one_study({**CARDS, "14B": CARD}, sizes.e01()), [])
        self.assertEqual((CARD["card"], CARD["size"], CARD["question"], CARD["least"]["14B"]), ("E06", "14B", "q2", CARD["least_push"]))
        self.assertEqual(set(CARD["least"]), set(sizes.SIZES))

    def test_the_four_smaller_sizes_are_needed(self):
        with self.assertRaisesRegex(SystemExit, "E05 has registered other sizes: 1.5B, 3B, 7B"):
            one_question.register(None, None, None, {s: c for s, c in CARDS.items() if s != "0.5B"})


if __name__ == "__main__":
    unittest.main()
