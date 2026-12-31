"""E43: the counting and the verdicts on invented answers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_own_prompts"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import own_prompts as s, shared  # noqa: E402
from slad.kinds import NEW, OPEN, PRACTISED  # noqa: E402
from slad.other_models import LITTLE, NO_GAIN, UNLEARNT, broad_read, TWINS  # noqa: E402

LINES = [f"line-{n:03d}" for n in s.LINES]
UPS = "+-+-+-+-+-+-", "++--++--++--", "+++---+++---"          # six up and six down each
P, N, UP, DOWN = "MORE IN THE PRACTISED KINDS", "MORE IN THE NEW KINDS", "HIGHER WITH PRACTICE", "LOWER WITH PRACTICE"
BASE = {"guard-many": (.93, .32), "fixed-many": (.2, .1), "fixed": (.17, .04)}
KNOWN = {"both gain, the practised ones more": ({}, P, UP), "as in 3B": ({"fixed-many": (.48, .46)}, P, DOWN), "only the practised ones gain": ({"fixed-many": (.2, .32)}, P, OPEN), "the new ones gain more": ({"fixed-many": (.9, .1)}, N, UP),
         "the same gain": ({"fixed-many": (.73, .12)}, OPEN, UP), "a difference that comes from losses": ({"fixed-many": (.95, .95)}, NO_GAIN, DOWN), "nothing at all": ({"fixed-many": (.93, .32)}, OPEN, OPEN)}


def of(net):
    out = dict.fromkeys(broad_read.NUMBERS, 0.0) | {"net": net, s.e40.LENIENT: net, "right": net, "changed": 1.0, "kept": net, "fooled": 1 - net}
    return out | {"changed, not denied": 1.0, "fooled, not denied": 1 - net, s.e40.ODDS: 4 * net}


def tables(change=(), recall=(), new=True):
    out = {}
    for i, (arm, (practised, six)) in enumerate((BASE | dict(change)).items()):
        for k, line in enumerate(LINES):
            shift, x = .02 if UPS[i][k] == "+" else -.02, {}
            for kind in (*PRACTISED, *NEW, *TWINS):
                x |= {f"{t}, {kind}: {what}": v for t in ("E12", "new")[:1 + (new and kind in NEW)] for what, v in of(practised + shift if kind in PRACTISED else six - shift).items()}
            x |= {f"new, {broad_read.CROSSED}: {what}": v for what, v in of(.3 + shift).items()} if new else {}
            out.setdefault(arm, {})[line] = x | {"recall": dict(recall).get(arm, 1.0)}
    return out


class Verdicts(unittest.TestCase):
    def test_every_verdict_is_the_known_one(self):
        for name, (change, one, two) in KNOWN.items():
            with self.subTest(name):
                found = s.result(tables(change))["verdicts"]
                self.assertEqual((found["1"]["verdict"], found["2"]["verdict"]), (one, two))

    def test_stored_names_just_at_and_below_the_limit(self):
        for arm in ("fixed-many", "guard-many"):
            self.assertEqual({v["verdict"] for v in s.decide(tables(recall={arm: .95})).values()}, {P, UP})
            self.assertEqual({v["verdict"] for v in s.decide(tables(recall={arm: .9499})).values()}, {UNLEARNT})
        self.assertEqual({v["verdict"] for v in s.decide(tables(recall={"fixed": .94})).values()}, {P, UP})           # the old arm stands in no verdict

    def test_numbers_by_hand(self):
        found = s.result(tables())
        self.assertAlmostEqual(found["verdicts"]["1"]["mean"], (.93 - .2) - (.32 - .1))
        self.assertAlmostEqual(found["verdicts"]["2"]["mean"], .32 - .1)
        self.assertAlmostEqual(found["eight prompts alone"]["P"]["mean"], .03)
        self.assertAlmostEqual(found["eight prompts alone"]["P - U"]["mean"], .03 - .06)
        v = found["verdicts"]["2"]
        self.assertAlmostEqual(v["high"] - v["mean"], 3.2948591151 * v["sd"] / 12 ** .5)

    def test_little_room(self):
        self.assertTrue(s.decide(tables({"fixed-many": (.2, .81)}))["1"][LITTLE])
        self.assertFalse(s.decide(tables({"fixed-many": (.2, .8)}))["1"][LITTLE])

    def test_without_the_new_sentences(self):
        found = s.result(tables(new=False), new=False)
        self.assertNotIn("new sentences", found["verdicts"]["1"])
        self.assertEqual(found["verdicts"]["1"]["verdict"], P)

    def test_eleven_lines_are_not_enough(self):
        some = {arm: dict(list(x.items())[:11]) for arm, x in tables().items()}
        with self.assertRaises(SystemExit):
            s.decide(some)

    def test_a_kind_can_be_left_out(self):
        some = tables()
        for x in some["fixed-many"].values():
            x["E12, denied: net"] -= 6 * .22           # one kind carries the whole gain of the six
        v = s.decide(some)["2"]
        self.assertLess(v["without one kind"]["denied"]["mean"], v["mean"])


class Asked(unittest.TestCase):
    def test_the_words_are_those_of_the_study(self):
        self.assertEqual((s.CLAIMS, s.SIZE), (("1", "2"), "7B"))
        self.assertEqual(s.lines_of("controls"), ["line-001", "line-005", "line-009"])

    def test_plain_questions_only_after_the_training(self):
        row = {"test": "closed", "group": "C"}
        self.assertTrue(shared.allowed(row, s.STEP, "line-101"))


if __name__ == "__main__":
    unittest.main()
