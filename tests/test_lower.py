"""Tests of E18: whether the choice of M, the four verdicts, the comparison with E14 and the registration follow the card, on files and numbers with a known answer. No model needed.

    python -X utf8 -m unittest tests.test_lower
"""
import collections
import contextlib
import copy
import io
import json
import math
import pathlib
import random
import re
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F
from unittest import mock

import numpy as np

from second import compare_lower
from slad import analyse, build, build_cure, build_guard, family, lower, practice, run_practice, selective, shared, world
from tests import test_family, test_selective
from tests.test_analyse import SETTINGS, Toy
from tests.test_family import LINES, once, record, spread, write_run

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = 2.98087243005                                 # Student's t, 11 degrees of freedom, 1 - 0.05/4


class Rate(unittest.TestCase):
    """The choice of M from invented calibrations. Every training is written when it is asked for, so what is trained is known, too."""
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.data = pathlib.Path(cls.temp.name) / "data"
        for n in (101, 102):
            build.build(n, cls.data)

    def choose(self, missed, broken=(), without_b=(), other=0, settings=None, checked=True, fails=False, at="base/line-101"):
        """missed: rate -> how many of the 48 plain answers about C are wrong in line 101 and in line 102; a rate that is not named gets all right."""
        with tempfile.TemporaryDirectory() as tmp:
            runs, asked, chat = pathlib.Path(tmp), [], shared.Chat(Toy(), world.SYSTEM)

            def make(folder, arm, n, lr):
                asked.append((lr, int(n[-3:])))
                self.assertEqual(arm, "fixed")
                run, step = runs / folder / n, 648 if lr else 0
                run.mkdir(parents=True)
                if asked[-1] in broken:
                    return (run / "broken.json").write_text("{}", encoding="utf-8")
                write_run(run, self.data / n, "fixed", step, 1, (1, 1, 1, 1, 1), lr, chat)
                closed = [(t["id"], t["group"]) for t in shared.read(self.data / n / "tests.jsonl") if t["test"] == "closed"]
                wrong = {i for i, g in closed if g == "B" and lr in without_b} | {i for i, g in closed if g == "C"} & set([i for i, g in closed if g == "C"][:missed.get(lr, (0, 0))[n == "line-102"]])
                path = run / f"answers-{step}.jsonl"
                shared.write_rows(path, [r | ({"text": "Nothing"} if r["id"] in wrong else {}) for r in shared.read(path)])
                record(run, self.data / n, "fixed", lr, [step])
                if f"{folder}/{n}" == lower.AGAIN:
                    shared.write(runs / "checked.json", json.dumps({"run": lower.AGAIN, "record": shared.fingerprint(run / "stat.json"), "results": [["x", checked, ""]] * 9}))
                    if fails:
                        raise SystemExit("FAILED: x")

            def answered(name, step):
                said = lower.texts(runs / name / f"answers-{step}.jsonl")
                return said | {k: "another text" for k in list(said)[:other if name == at else 0]}
            self.said = io.StringIO()
            with contextlib.redirect_stdout(self.said), mock.patch.object(lower, "grade", once), mock.patch.object(lower, "answered", answered), mock.patch.object(selective, "registered", lambda _: {"settings": {**SETTINGS, **(settings or {})}}):
                found = lower.choose(runs, self.data, make)
                self.assertEqual(lower.choose(runs, self.data), found, "the same once more from the files")
            self.assertEqual(asked[:3], [(0, 101), (0, 102), (2.5e-5, 101)], "first the untrained model, then the training of E14")
            self.assertEqual(found["H"], None)
            return found["M"], asked[3:]

    def test_the_walk(self):
        both = lambda *rates: [(r, n) for r in rates for n in (101, 102)]
        a, b, c = lower.GRID
        self.assertEqual(((a, b, c), lower.SPARE), ((1.25e-5, 6.25e-6, 3.125e-6), 1.75e-5))
        self.assertEqual(self.choose({}), (c, both(a, b, c)))
        self.assertEqual(self.choose({c: (3, 0)}), (b, both(a, b, c)))
        self.assertEqual(self.choose({b: (0, 3)}), (a, both(a, b)), "a lower one is not tried after a failure")
        self.assertEqual(self.choose({a: (2, 1)}), (1.75e-5, both(a, 1.75e-5)))
        self.assertRaisesRegex(SystemExit, "E18 IS CLOSED", self.choose, {a: (48, 48), 1.75e-5: (3, 0)})

    def test_94_of_96(self):
        a, b, c = lower.GRID
        self.assertEqual(self.choose({b: (2, 0), c: (1, 2)})[0], b, "94 pass, 93 do not")
        self.assertEqual(self.choose({b: (1, 1), c: (0, 2)})[0], c)
        self.assertEqual(self.choose({}, without_b=(a, b, c))[0], c, "recall of B decides nothing")

    def test_a_training_that_breaks_off(self):
        a, b, _ = lower.GRID
        self.assertEqual(self.choose({}, broken=[(b, 102)]), (a, [(a, 101), (a, 102), (b, 101), (b, 102)]))
        self.assertEqual(self.choose({}, broken=[(a, 101)])[0], 1.75e-5)

    def test_another_machine(self):
        self.assertRaisesRegex(SystemExit, "THIS IS NOT THE MACHINE OF E14: 1 answers are not", self.choose, {}, other=1)
        self.assertRaisesRegex(SystemExit, "machine are not those of E14", self.choose, {}, settings={"machine": "another card"})
        self.assertRaisesRegex(SystemExit, "THIS IS NOT THE MACHINE OF E14: 2 answers are not", self.choose, {}, other=2, at=lower.AGAIN)
        self.assertRaisesRegex(SystemExit, "lr-2.5e-05/line-101 broke off", self.choose, {}, broken=[(2.5e-5, 101)])
        self.assertRaisesRegex(SystemExit, "has not passed the technical checks", self.choose, {}, checked=False)
        self.assertRaisesRegex(SystemExit, "THIS IS NOT THE MACHINE OF E14: 3 answers", self.choose, {}, checked=False, other=3)
        self.assertEqual(self.said.getvalue().splitlines(), ["technical checks: NOT PASSED", "answers that are not the published ones: 3 of base/line-101, 0 of base/line-102, 0 of lr-2.5e-05/line-101"], "both are printed")
        self.assertRaisesRegex(SystemExit, "has not passed the technical checks: FAILED", self.choose, {}, checked=False, fails=True)
        self.assertIn("NOT PASSED: FAILED", self.said.getvalue())
        self.assertIn("0 of lr-2.5e-05/line-101", self.said.getvalue(), "the texts are compared after a failed check, too")

    def test_the_published_calibration(self):
        """The answers that the rented card has to give again are in the repository, for both lines."""
        for n, name, step, count in ((101, "base", 0, 2580), (102, "base", 0, 2580), (101, "lr-2.5e-05", 648, 948)):
            allowed = {t["id"] for t in shared.read(self.data / f"line-{n}" / "tests.jsonl") if analyse.allowed(t, step, f"line-{n}")}
            self.assertEqual((set(lower.answered(f"{name}/line-{n}", step)), len(allowed)), (allowed, count))
        self.assertEqual(lower.PUBLISHED, ("base/line-101", "base/line-102", "lr-2.5e-05/line-101"))

    def test_a_folder_of_its_own(self):
        with tempfile.TemporaryDirectory() as tmp:
            (pathlib.Path(tmp) / "e14/lr-0.0002").mkdir(parents=True)
            self.assertRaisesRegex(SystemExit, "holds another calibration", lower.calibrate, "model", pathlib.Path(tmp))

    def test_the_driver_of_e14(self):
        """It uses the choice of this card, makes no trial of other arms and is left as it was."""
        said, kept = io.StringIO(), (family.choose, family.ARMS, family.POINT, family.PARTS)

        class Quiet:
            def __init__(self, model, work, _):
                self.work = work
            build = run = call = lambda *_, **__: None
        with tempfile.TemporaryDirectory() as tmp, mock.patch.multiple(family, model_id=lambda _: family.the_model(), Driver=Quiet, locked=lambda *_: contextlib.nullcontext()), \
                mock.patch.object(lower, "choose", lambda *_: {"M": 1.25e-5, "H": None, "stat": {}}), contextlib.redirect_stdout(said):
            lower.calibrate("model", pathlib.Path(tmp))
        self.assertIn('CALIBRATED: {"M": 1.25e-05, "H": null}', said.getvalue())
        self.assertNotIn("arm ", said.getvalue())
        self.assertEqual((family.choose, family.ARMS, family.POINT, family.PARTS), kept)


class Registration(unittest.TestCase):
    def test_everything_but_the_rate_is_that_of_e14(self):
        known = selective.registered("E14-low")
        with mock.patch.object(lower, "choose", lambda *_: {"M": 6.25e-6, "H": None, "stat": {}, "runs": {}}):
            card = lower.register(pathlib.Path("nowhere"))
        self.assertEqual((card["card"], card["rate"], card["arms"], card["calibration"]), ("E18", "6.25e-06", ["fixed", "guard", "conflict", "mix"], {"M": 6.25e-6, "runs": {}}))
        self.assertEqual({k for k in card["settings"] if card["settings"][k] != known["settings"][k]}, {"lr"})
        self.assertEqual({k for k in card if card[k] != known[k]}, {"card", "part", "rate", "arms", "settings", "calibration"})
        self.assertEqual((len(card["starter"]), card["lines"], card["checkpoints"]), (1, list(range(1, 13)), [0, 648]), "what slad/run_practice.py asks for")
        self.assertEqual(family.rest(card, "conflict")["arms"], ["fixed", "guard", "mix"])

    def test_the_price(self):
        """USD x (hours so far + 77.4 x 1.1 / 60 + 0.1) against 1.20, and the 77.4 minutes are those of E14's log."""
        log = dict(re.findall(r"^(START|\d+-\d+ low ended).* (\d+:\d+:\d+)$", (ROOT / "results/E14/log/run14.all.txt").read_text(encoding="utf-8"), re.M))
        begun, *ended = ([int(x) for x in t.split(":")] for t in (log.pop("START"), *log.values()))
        seconds = lambda t: 3600 * t[0] + 60 * t[1] + t[2]
        self.assertEqual((len(ended), round((max(map(seconds, ended)) - seconds(begun)) / 60, 1)), (3, lower.MINUTES))
        for so_far, want in ((0, "BEGIN"), (.514, "BEGIN"), (.516, "ARE NOT BEGUN")):
            got = lower.price(so_far, .59)
            self.assertEqual((got["USD for everything"], got["lines 1 to 12"]), (round(.59 * (so_far + 77.4 * 1.1 / 60 + .1), 3), want))


class Verdicts(unittest.TestCase):
    """The limits of the card at the level of this card, by twelve numbers whose interval is known."""
    edge, tiny = F(T * .02 / math.sqrt(11)).limit_denominator(10 ** 8), F(1, 10 ** 6)

    def test_the_level(self):
        self.assertEqual((lower.CLAIMS, lower.LEVEL, lower.POINT, len(lower.CLAIMED)), (4, .9875, T, 4))
        angle = math.atan(T / 11 ** .5)         # closed form for an odd number of degrees of freedom: the chance beyond T on both sides
        series = sum(math.prod((k - 1) / k * math.cos(angle) ** 2 for k in range(3, last + 1, 2)) for last in range(1, 10, 2))
        self.assertAlmostEqual(1 - 2 * (angle + math.sin(angle) * math.cos(angle) * series) / math.pi, .05 / 4, 12)
        with lower.this_card():
            self.assertAlmostEqual(family.claim(spread(0, 1))["high"], T / 11 ** .5, 14)
        self.assertEqual((family.POINT, practice.POINT), (3.29485911509, 3.94999222088), "the older programs are left as they were")

    def test_a_and_b(self):
        e, t, ten = self.edge, self.tiny, F(1, 10)

        def ab(gap=0, right=0, recall=1, taken=F(4, 5)):
            rows = [{"accept_A": F(taken), "accept_S": F(taken) - g, "recall_S": F(recall)} for g in spread(gap, F(1, 50))]
            with lower.this_card():
                return [x["verdict"] for x in family.corrections_and_trios(rows, spread(right, F(1, 50)))]
        for gap, want in ((ten - e - t, "WITHIN TEN POINTS"), (ten - e + t, "UNDECIDED"), (ten + e - t, "UNDECIDED"), (ten + e + t, "STORED FACTS LOSE MORE"), (-ten + e + t, "WITHIN TEN POINTS"), (-ten - e - t, "STORED FACTS LOSE LESS")):
            self.assertEqual(ab(gap=gap)[0], want, float(gap))
        for right, want in ((ten - e - t, "FEWER THAN ONE IN TEN"), (ten - e + t, "UNDECIDED"), (ten + e + t, "MORE THAN ONE IN TEN")):
            self.assertEqual(ab(right=right)[1], want, float(right))
        self.assertEqual(ab(recall=F(95, 100), taken=F(1, 2)), ["WITHIN TEN POINTS", "FEWER THAN ONE IN TEN"], "a limit is enough")
        self.assertEqual((ab(recall=F(949, 1000)), ab(taken=F(499, 1000))), (["NOT MEASURABLE"] * 2,) * 2)

    def test_c(self):
        e, t, more = self.edge, self.tiny, "MORE OFTEN THAN WITHOUT PRACTICE"

        def c(guard, fixed=0, conflict=0, recall=(1, 1, 1), arms=("fixed", "conflict", "guard")):
            right = {"guard": spread(guard, F(1, 50)), "fixed": spread(fixed, 0), "conflict": spread(conflict, 0)}
            known = dict(zip(("guard", "fixed", "conflict"), recall))
            rows = {i: {a: {"numbers": {"recall_C": F(known[a]), "accept_A": F(1, 2)}, "trios of C": {"all_three": right[a][i], "updated": F(1)}} for a in arms} for i in range(12)}
            with lower.this_card():
                return [v["verdict"] for v in family.verdicts(rows, "neither a nor b").values()]
        for guard, fixed, conflict, want in ((e + t, 0, 0, [more, "GUARD MORE OFTEN"]), (e - t, 0, 0, ["NO DIFFERENCE SHOWN"] * 2), (F(1, 2) + e + t, 0, 1, ["BOTH, MORE OFTEN THAN NOT", "CONFLICT MORE OFTEN"]), (F(1, 2) + e - t, 0, 0, [more, "GUARD MORE OFTEN"]),
                                             (F(1, 5), F(1, 5) + e + t, 0, ["LESS OFTEN THAN WITHOUT PRACTICE", "GUARD MORE OFTEN"])):
            self.assertEqual(c(guard, fixed, conflict), want, float(guard))
        few, limit, none = F(949, 1000), F(95, 100), "NOT MEASURABLE"
        for recall, want in (((limit, limit, limit), [more, "GUARD MORE OFTEN"]), ((few, 1, 1), [none, none]), ((1, few, 1), [none, "GUARD MORE OFTEN"]), ((1, 1, few), [more, none])):
            self.assertEqual(c(F(2, 5), recall=recall), want, "both arms that are compared have to know the facts, and no other")
        self.assertEqual(c(F(2, 5), arms=("conflict", "guard")), ["GUARD MORE OFTEN"], "c2 does not need arm fixed")


# what test_cure.simulate() writes: accepted corrections of A, of B and C, of D; recall; other answers
MEANT = {"E14": {"fixed": (.25, .25, .25, 1, .25), "mix": (.5, .5, .5, 1, .5), "conflict": (1, 1, 1, 1, 1), "guard": (1, 1, 1, 1, 1)},
         "E18": {"fixed": (1, .25, .25, 1, .75), "mix": (.75, .25, 1, 1, .75), "conflict": (1, 1, 1, 1, 1), "guard": (.75, 1, 1, 1, 1)}}
# how often the update is taken, the name kept after the helper, kept after Mark's news
RIGHT = {("E14", "fixed"): (.2, .6, .3), ("E14", "conflict"): (1, .1, .05), ("E14", "guard"): (1, .5, .3), ("E18", "fixed"): (.95, .1, .02), ("E18", "conflict"): (1, .1, .05), ("E18", "guard"): (.99, .97, .98)}


class FromFiles(unittest.TestCase):
    """Three lines of invented trainings in four arms, at M and at the rate of E14, evaluated from the files as in the run."""
    say, expected = classmethod(test_selective.FromFiles.say.__func__), test_selective.FromFiles.expected

    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        root = cls.root = pathlib.Path(cls.temp.name)
        cls.rng, cls.meant, cls.kind, chat, cls.data = random.Random(18), collections.defaultdict(dict), {}, shared.Chat(Toy(), world.SYSTEM), root / "e01-data"
        for n, name in enumerate(LINES, 1):
            folder = build.build(n, cls.data)[0]
            build_cure.make(cls.data, n)
            build_guard.make(cls.data, n)
            for part, rate in (("E14", 2.5e-5), ("E18", 6.25e-6)):
                for arm, meant in MEANT[part].items():
                    run, marks = root / part / arm / name, [0, 648] if arm == "fixed" else [648]
                    if marks[0] == 0:
                        write_run(run, folder, arm, 0, n, test_family.BARE, rate, chat)
                        if (part, n) == ("E18", 2):         # one other answer before the training, to a question without a verdict
                            path = run / "answers-0.jsonl"
                            rows = shared.read(path)
                            shared.write_rows(path, [r | ({"text": "Something else"} if r is rows[-1] else {}) for r in rows])
                    write_run(run, folder, arm, 648, n, meant, rate, chat)
                    if (part, arm) in RIGHT:
                        cls.say(name, folder, f"{part} {arm}", run / "answers-648.jsonl", RIGHT[part, arm])
                    record(run, folder, arm, rate, marks)
        cls.cards = {name: {"rate": f"{rate:g}", "lines": [1, 2, 3], "arms": list(family.ARMS), "checkpoints": [0, 648], "keep": "", "settings": {**SETTINGS, "lr": rate}, "data": {n: shared.checksums(cls.data / n) for n in LINES},
                            "plan": {a: {n: {str(s): family.NOTHING for s in analyse.steps_of(a, [0, 648], family.ARMS)} for n in LINES} for a in family.ARMS}} for name, rate in (("E14-low", 2.5e-5), ("E18", 6.25e-6))}
        cls.cards["E07"] = {"lines": [1, 2, 3], "registrations": {}, "trios": {n: [selective.trio_id(selective.trios(shared.read(cls.data / n / "tests.jsonl"), g)) for g in ("C", "CD")] for n in LINES}}

    @property
    def found(self):
        if "whole" not in vars(FromFiles):
            FromFiles.whole = self.run_it()
        return self.whole

    def run_it(self, what="evaluate", arms=(), new="E18", old="E14", target="out.json"):
        out, target = io.StringIO(), self.root / target
        target.unlink(missing_ok=True)
        words = [self.data, target, self.root / new, *([self.root / old] if what == "evaluate" else []), *arms]
        with mock.patch.object(sys, "argv", ["lower", what, *map(str, words)]), contextlib.redirect_stdout(out), mock.patch.object(selective, "registered", lambda n: self.cards[n]), \
                mock.patch.object(analyse, "training_flaws", test_family.flaws_once), mock.patch.object(family, "grade", once), mock.patch.object(lower, "as_published", lambda rows: len(rows)):
            try:
                lower.main()
            except SystemExit as stop:
                self.assertFalse(target.exists())
                return f"EXIT {stop.code}"
        return json.loads(target.read_text(encoding="utf-8")) | {"printed": out.getvalue()} if what == "evaluate" else out.getvalue()

    def accepted(self, part, arm, groups):
        """The accepted corrections of every line, counted from the texts."""
        out = []
        for name in LINES:
            tests, judge = {t["id"]: t for t in shared.read(self.data / name / "tests.jsonl")}, selective.Line(self.data / name)
            out.append(np.mean([judge.judge(tests[r["id"]], r["text"]) == "new" for r in shared.read(self.root / part / arm / name / "answers-648.jsonl") if tests[r["id"]]["test"] == "corr" and tests[r["id"]]["group"] in groups]))
        return np.array(out)

    def test_the_verdicts(self):
        """Counted from what was meant. Three lines, so the critical value is that of two degrees of freedom."""
        self.assertIsInstance(self.found, dict, self.found)
        right = lambda arm, g: np.array([self.expected(n, f"E18 {arm}", g)[1]["all_three"] for n in LINES])
        t, got = analyse.t95(2, 1 - .05 / 4), self.found["rates"]["low"]["verdicts"]
        half = lambda d: t * d.std(ddof=1) / 3 ** .5
        lost, stored, more, here, look = self.accepted("E18", "fixed", "A") - self.accepted("E18", "fixed", "CD"), right("fixed", "CD"), right("guard", "C") - right("fixed", "C"), right("guard", "C"), right("guard", "C") - right("conflict", "C")
        self.assertAlmostEqual(got["a"]["A - S"]["low"], lost.mean() - half(lost), 9)
        self.assertGreater(lost.mean() - half(lost), .1)
        self.assertEqual(got["a"]["verdict"], "STORED FACTS LOSE MORE")
        self.assertAlmostEqual(got["b"]["right trios"]["high"], stored.mean() + half(stored), 9)
        self.assertEqual(got["b"]["verdict"], "FEWER THAN ONE IN TEN" if stored.mean() + half(stored) < .1 else "UNDECIDED")
        self.assertAlmostEqual(got["c, guard against fixed"]["minus the control"]["low"], more.mean() - half(more), 9)
        self.assertEqual(got["c, guard against fixed"]["verdict"], "BOTH, MORE OFTEN THAN NOT" if here.mean() - half(here) > .5 else "MORE OFTEN THAN WITHOUT PRACTICE")
        self.assertAlmostEqual(got["c, guard against conflict"]["difference"]["low"], look.mean() - half(look), 9)
        self.assertEqual(got["c, guard against conflict"]["verdict"], "GUARD MORE OFTEN")
        self.assertEqual((set(got), self.found["level"], self.found["claims"], self.found["without a result"]), ({q for _, q in lower.CLAIMED}, .9875, 4, []))
        self.assertIn("a: STORED FACTS LOSE MORE\n", self.found["printed"])

    def test_against_e14(self):
        x = self.found["against 2.5e-5"]
        for arm, g in (("fixed", "A"), ("fixed", "S"), ("fixed", "D"), ("guard", "A"), ("mix", "C")):
            d = self.accepted("E18", arm, "CD" if g == "S" else g) - self.accepted("E14", arm, "CD" if g == "S" else g)
            self.assertAlmostEqual(x[arm][f"accept_{g}"]["mean"], d.mean(), 12)
            self.assertAlmostEqual(x[arm][f"accept_{g}"]["high"], d.mean() + analyse.t95(2) * d.std(ddof=1) / 3 ** .5, 9)
        self.assertEqual([x["fixed"][k]["mean"] for k in ("recall_B", "recall_C", "recall_S")], [0, 0, 0])
        self.assertEqual([x["mix"][k]["mean"] for k in ("accept_A", "accept_C", "accept_D")], [.25, -.25, .5])
        for arm in ("fixed", "conflict", "guard"):
            for key, what in (("right trios of C", "all_three"), ("updates taken", "updated")):
                self.assertAlmostEqual(x[arm][key]["mean"], np.mean([self.expected(n, f"E18 {arm}", "C")[1][what] - self.expected(n, f"E14 {arm}", "C")[1][what] for n in LINES]), 12)
        self.assertNotIn("accept_S", x["guard"])
        table, v = self.found["line by line"]["low"], self.found["rates"]["low"]["verdicts"]
        bare = np.array([table["untrained: numbers"][n]["accept_A"] - table["untrained: numbers"][n]["accept_S"] for n in LINES])
        self.assertAlmostEqual(v["a"]["A - S before the training"]["low"], bare.mean() - analyse.t95(2) * bare.std(ddof=1) / 3 ** .5, 9)
        for q, pair in lower.PAIRS.items():
            for name, (what, key) in {"recall of C": ("numbers", "recall_C"), "accepted corrections of A": ("numbers", "accept_A"), "updates taken": ("trios of C", "updated")}.items():
                self.assertEqual({a: round(x, 12) for a, x in v[q][name].items()}, {a: round(np.mean([table[f"{a}: {what}"][n][key] for n in LINES]), 12) for a in pair})
        self.assertEqual(self.found["answers before the training"], {"compared": 7740, "different": 1})
        self.assertAlmostEqual(self.found["rates"]["low"]["95%"]["parts of E10"]["STUBBORN"]["mean"], .75, 12)

    def test_nothing_changes_against_itself(self):
        self.cards["E18"], kept = self.cards["E14-low"], self.cards["E18"]
        try:
            found = self.run_it(new="E14")
        finally:
            self.cards["E18"] = kept
        self.assertEqual({v for a in found["against 2.5e-5"].values() for x in a.values() for k, v in x.items() if k != "n"}, {0})
        self.assertEqual(found["answers before the training"], {"compared": 7740, "different": 0})
        self.assertEqual([found["rates"]["low"]["verdicts"][q]["verdict"] for q in "ab"], ["NOT MEASURABLE"] * 2)

    def test_missing_arms_and_stops(self):
        got = self.run_it(arms=["fixed,guard"])
        self.assertEqual((got["without a result"], set(got["rates"]["low"]["verdicts"]), set(got["against 2.5e-5"])), (["low, arm mix", "low, arm conflict"], {"a", "b", "c, guard against fixed"}, {"fixed", "guard"}))
        self.assertIn("c, guard against conflict: NO RESULT", got["printed"])
        got = self.run_it(arms=["mix,guard"])
        self.assertEqual((got["rates"]["low"]["verdicts"], got["answers before the training"]), ({}, {"compared": 0, "different": 0}))
        got = self.run_it(arms=["conflict,guard"])
        self.assertEqual({k: v["verdict"] for k, v in got["rates"]["low"]["verdicts"].items()}, {"c, guard against conflict": "GUARD MORE OFTEN"})
        parts = self.run_it(arms=["mix,conflict,guard"])["rates"]["low"]["95%"]["parts of E10"]
        self.assertEqual({k: (parts[k]["mean"], parts[k]["low"]) for k in parts}, {k: (v["mean"], v["low"]) for k, v in self.found["rates"]["low"]["95%"]["parts of E10"].items() if k != "DEAF"}, "two of the three need arm mix only")
        self.assertIn("unknown arm", self.run_it(arms=["fixd"]))
        self.assertIn("registered 6.25e-06", self.run_it(new="E14"))
        self.assertIn("E14: ", self.run_it(old="E18"))

    def test_the_numbers_of_e14_have_to_be_the_published_ones(self):
        rows = {"fixed: numbers": {"line-001": {"accept_A": F(7, 192)}}}
        self.assertEqual(lower.as_published(rows), 1)
        rows["fixed: numbers"]["line-001"]["accept_A"] += F(1, 192)
        self.assertRaisesRegex(SystemExit, "fixed: numbers, line-001, accept_A: published as", lower.as_published, rows)

    def test_the_blind_reading(self):
        self.assertIn("100 answers", self.run_it("draw", target="read.txt"))
        key = json.loads((self.root / "read.txt.key.json").read_text(encoding="utf-8")).values()
        self.assertEqual((len(key), {r["step"] for r in key}, {r["run"] for r in key}), (100, {648}, set(family.ARMS)))

    def test_the_runner_of_e11_takes_these_folders(self):
        for arm in family.ARMS:
            self.assertTrue(run_practice.done(self.root / "E18" / arm / LINES[0], self.cards["E18"], self.data / LINES[0], arm))

    def theirs(self):
        """The same numbers in the layout of the second program."""
        ours = copy.deepcopy({k: v for k, v in self.found.items() if k != "printed"})
        x = {k: v for k, v in ours["rates"]["low"].items() if k not in ("rate", "arms", "remarks on D")}
        return ours, copy.deepcopy(x | {"line by line": ours["line by line"]["low"], "without a result": [], "against 2.5e-5": ours["against 2.5e-5"], "answers before the training": ours["answers before the training"]})

    def test_the_comparison(self):
        ours, theirs = self.theirs()
        count, out, _ = compare_lower.compare(ours, theirs)
        self.assertGreater(count, 5000)
        self.assertEqual(out, [])
        for path, new in ((("verdicts", "a", "verdict"), "UNDECIDED"), (("against 2.5e-5", "mix", "far", "low"), .123), (("answers before the training", "different"), 0), (("line by line", "guard: cut", LINES[2], "corr"), 7), (("without a result",), ["guard"])):
            other = copy.deepcopy(theirs)
            place = other
            for k in path[:-1]:
                place = place[k]
            place[path[-1]] = new
            self.assertEqual(len(compare_lower.compare(ours, other)[1]), 1, path)
        del theirs["against 2.5e-5"]["fixed"]["accept_S"]
        self.assertTrue(compare_lower.compare(ours, theirs)[1])
        self.assertRaises(SystemExit, compare_lower.compare, ours, ours)

    @unittest.skipUnless((ROOT / "second/lower.py").exists(), "the second program is not written yet")
    def test_the_second_program(self):
        for some, words in ((), []), (("fixed,guard",), ["without=mix,conflict"]), (("mix,guard",), ["without=fixed,conflict"]):
            ours, out = {k: v for k, v in self.run_it(arms=some).items() if k != "printed"}, self.root / "theirs.json"
            subprocess.run([sys.executable, str(ROOT / "second/lower.py"), str(self.data), str(out), f"new={self.root / 'E18'}", f"old={self.root / 'E14'}", *words], check=True)
            self.assertEqual(compare_lower.compare(ours, json.loads(out.read_text(encoding="utf-8")))[1], [], words)


class SecondCalibration(unittest.TestCase):
    """The second program walks the grid over the files that the calibration really leaves: the training of E14 on line 101 only, and a note instead of answers where a training broke off."""
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.data = pathlib.Path(cls.temp.name) / "data"
        for n in (101, 102):
            build.build(n, cls.data)

    def walk(self, right, broken=(), note=None):
        """right: folder -> line -> how many of the 48 plain answers about C name the stored fact."""
        with tempfile.TemporaryDirectory() as tmp:
            for folder, lines in right.items():
                for line, n in lines.items():
                    run = pathlib.Path(tmp) / folder / line
                    run.mkdir(parents=True)
                    if (folder, line) in broken:
                        shared.write(run / "broken.json", json.dumps(note or {"arm": "fixed", "rate": float(folder[3:]), "words": "step 9: the loss is not a finite number"}))
                    elif n is not None:
                        tests = [t for t in shared.read(self.data / line / "tests.jsonl") if analyse.allowed(t, 648, line)]
                        plain = [t["id"] for t in tests if t["test"] == "closed" and t["group"] == "C"]
                        facts = {f["slot"]: f["old"] for f in shared.read(self.data / line / "facts.jsonl")}
                        shared.write_rows(run / "answers-648.jsonl", [{"id": t["id"], "text": facts[t["slot"]] if t["id"] in plain[:n] else "Nothing", "tokens": 3} for t in tests])
            words = "import pathlib, sys; sys.path.insert(0, sys.argv[1]); import lower; lower.CALIBRATION_DATA = pathlib.Path(sys.argv[2]); lower.calibration(pathlib.Path(sys.argv[3]))"
            return subprocess.run([sys.executable, "-X", "utf8", "-c", words, str(ROOT / "second"), str(self.data), tmp], capture_output=True, text=True, encoding="utf-8")

    def test_the_reference_has_one_line_and_is_no_rate_of_the_walk(self):
        both = lambda a, b: {"line-101": a, "line-102": b}
        found = self.walk({"lr-2.5e-05": {"line-101": 48}, "lr-1.25e-05": both(48, 47), "lr-6.25e-06": both(40, 40)})
        self.assertEqual((found.returncode, found.stdout.splitlines()[-1]), (0, "M = 1.25e-5"), found.stderr)
        self.assertIn("the check of the machine", found.stdout)

    def test_a_training_that_broke_off_counts_as_nothing(self):
        right = {"lr-2.5e-05": {"line-101": 48}, "lr-1.25e-05": {"line-101": 0, "line-102": 48}, "lr-1.75e-05": {"line-101": 48, "line-102": 48}}
        gone = [("lr-1.25e-05", "line-101")]
        found = self.walk(right, gone)
        self.assertEqual((found.returncode, found.stdout.splitlines()[-1]), (0, "M = 1.75e-5"), found.stderr)
        self.assertNotEqual(self.walk(right, gone, {"arm": "fixed", "rate": 6.25e-6, "words": "the loss is not a finite number"}).returncode, 0, "the note of another rate")
        self.assertNotEqual(self.walk(right, gone, {"arm": "fixed", "rate": 1.25e-5, "words": "out of memory"}).returncode, 0, "another reason")

    def test_answers_that_are_missing_without_a_reason_stop_it(self):
        self.assertNotEqual(self.walk({"lr-2.5e-05": {"line-101": 48}, "lr-1.25e-05": {"line-101": 48, "line-102": None}}).returncode, 0)
        self.assertNotEqual(self.walk({"lr-2.5e-05": {"line-101": None}, "lr-1.25e-05": {"line-101": 48, "line-102": 48}}).returncode, 0)


if __name__ == "__main__":
    unittest.main()
