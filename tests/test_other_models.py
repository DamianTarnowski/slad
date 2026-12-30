"""E40: the counting, the verdicts and the page on invented answers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_other_models"""
import contextlib
import functools
import io
import json
import pathlib
import random
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import broad, build, build_broad, build_cure, build_guard, other_models as s, page_other_models as page, shared  # noqa: E402
from slad.kinds import NEW, PRACTISED  # noqa: E402

LINES = [f"line-{n:03d}" for n in s.LINES]
P, N, OPEN, NOTHING, UNLEARNT, ABSENT = "MORE IN THE PRACTISED KINDS", "MORE IN THE NEW KINDS", "NO DIFFERENCE SHOWN", "NO GAIN TO COMPARE", "NOT MEASURABLE", "NOT ASKED"
UP, DOWN = "HIGHER WITH PRACTICE", "LOWER WITH PRACTICE"
# way -> (score in the practised kinds, in the six others, the six others in the training that left the kind out)
BASE = {("3B", "fixed"): (.1, .2), ("3B", "fixed-many"): (.1, .2), ("3B", "guard-many"): (.8, .4), ("7B", "fixed"): (.1, .2), ("7B", "guard-many"): (.8, .4),
        ("olmo", "fixed"): (.1, .4), ("olmo", "conflict"): (.2, .2), ("olmo", "guard"): (.8, .1), ("olmo", "broad-a"): (.8, .9, .6), ("olmo", "broad-b"): (.8, .9, .6)}
KNOWN = {
    "as in the first model": ({}, {"1": P, "2": P, "3": P, "4": UP, "5": UP, "6": DOWN, "7": "BROAD PRACTICE HIGHER"}, ["3B", "7B", "olmo"]),
    "the other way round": ({("3B", "guard-many"): (.2, .9), ("7B", "guard-many"): (.1, .9), ("olmo", "guard"): (.4, .95), ("olmo", "broad-a"): (.8, .9, 0), ("olmo", "broad-b"): (.8, .9, 0)}, {"1": N, "2": N, "3": N, "4": UP, "5": UP, "6": UP, "7": "NARROW PRACTICE HIGHER"}, []),
    "nothing happens": ({(m, w): x for m, x in (("3B", (.1, .2)), ("7B", (.1, .2)), ("olmo", (.1, .4))) for w in s.WAYS[m]}, dict.fromkeys("1234567", OPEN), []),
    "a difference that comes from losses": ({("3B", "fixed-many"): (.5, .7), ("3B", "guard-many"): (.5, .1), ("7B", "fixed"): (.7, .3), ("7B", "guard-many"): (.1, .3)}, {"1": NOTHING, "2": NOTHING, "4": DOWN, "5": OPEN}, ["olmo"]),
    "eight prompts alone do as much": ({("3B", "fixed"): (0, .6), ("3B", "fixed-many"): (.7, .2), ("3B", "guard-many"): (1, .1)}, {"1": P, "2": P}, ["3B", "olmo"]),
}


UPS = "+-+-+-+-+-+-", "++--++--++--", "+++---+++---", "++++++------"          # six up and six down each


def of(net):
    """All numbers of one kind that follow from a score: the rest of the pairs has the new name on both sides."""
    out = dict.fromkeys(s.broad_read.NUMBERS, 0.0) | {"net": net, s.LENIENT: net, "right": net, "changed": 1.0, "kept": net, "fooled": 1 - net}
    return out | {"changed, not denied": 1.0, "fooled, not denied": 1 - net, s.ODDS: 4 * net}


def tables(change=(), recall=(), without=(), new=True):
    """Twelve lines, six a little above and six a little below, so that the mean is what the test says. The sides of a pair of trainings move apart, or the intervals would have no width."""
    out = {}
    for i, ((model, way), aims) in enumerate((BASE | dict(change)).items()):
        if (model, way) in without:
            continue
        for k, line in enumerate(LINES):
            shift, x = .02 if UPS[i % 4][k] == "+" else -.02, {}
            for kind in (*PRACTISED, *NEW, *s.TWINS):
                aim = aims[0] if kind in PRACTISED else aims[2] if aims[2:] and kind in NEW and broad.LEFT[kind] == way else aims[1]
                x |= {f"{t}, {kind}: {what}": v for t in ("E12", "new")[:1 + (new and kind in NEW)] for what, v in of(aim + shift * (1 if kind in PRACTISED else -1)).items()}
            x |= {f"new, {s.broad_read.CROSSED}: {what}": v for what, v in of(.3 + shift).items()} if new else {}
            out.setdefault(model, {}).setdefault(way, {})[line] = x | {"recall": dict(recall).get((model, way), 1.0)}
    return out


known = functools.cache(lambda name: json.dumps(s.result(tables(KNOWN[name][0]))))          # every invented study is counted once


class Verdicts(unittest.TestCase):
    def test_every_verdict_in_both_directions(self):
        for name, (_, verdicts, again) in KNOWN.items():
            with self.subTest(name):
                d = json.loads(known(name))
                self.assertEqual({q: d["verdicts"][q]["verdict"] for q in verdicts}, verdicts)
                self.assertEqual(d["models with the gap"], again)
                self.assertEqual(d["in words"], f"THE GAP APPEARED AGAIN IN {len(again)} OF 3 MODELS ASKED")

    def test_the_size_of_the_differences_by_hand(self):
        v = json.loads(known("as in the first model"))["verdicts"]
        for q, points in {"1": 50, "2": 50, "3": 100, "4": 20, "5": 20, "6": -30, "7": 50}.items():
            self.assertAlmostEqual(100 * v[q]["mean"], points, places=9)
        self.assertAlmostEqual(100 * v["7"]["broad practice - no practice"]["mean"], 20, places=9)
        self.assertAlmostEqual(100 * v["3"]["against conflict"]["mean"], 70, places=9)

    def test_stored_facts(self):
        """Exactly 95% is enough. In question 7 the training without practice does not count, in question 3 it does."""
        d = s.result(tables(recall={("3B", "guard-many"): .95, ("7B", "guard-many"): .9499, ("olmo", "fixed"): .9}))
        self.assertEqual([d["verdicts"][q]["verdict"] for q in "1234567"], [P, UNLEARNT, UNLEARNT, UP, UNLEARNT, UNLEARNT, "BROAD PRACTICE HIGHER"])
        self.assertEqual(d["in words"], "THE GAP APPEARED AGAIN IN 1 OF 3 MODELS ASKED")

    def test_what_is_missing(self):
        d = s.result(tables(without=[("olmo", "broad-b"), ("3B", "fixed")]))
        self.assertEqual(d["verdicts"]["7"], {"verdict": ABSENT})
        self.assertEqual([d["verdicts"][q]["verdict"] for q in "136"], [P, P, DOWN])
        self.assertEqual((d["eight prompts alone, 3B"], d["models with the gap"]), (None, ["3B", "olmo"]))          # nothing to hold 7B against
        self.assertEqual(s.result(tables(without=[("7B", "fixed")]))["in words"], "THE GAP APPEARED AGAIN IN 2 OF 2 MODELS ASKED")

    def test_little_room(self):
        d = s.result(tables({("3B", "fixed-many"): (.1, .85), ("7B", "fixed"): (.1, .8)}))
        self.assertEqual([d["verdicts"][q][s.LITTLE] for q in "1425"], [True, True, False, False])

    def test_what_a_training_has_to_pass(self):
        """The scores of E14 and E15 are switched off, so the registered plan of scoring is that of nothing, once for the only checkpoint."""
        for plan in json.loads((s.CARDS / "E14-high.json").read_text(encoding="utf-8"))["plan"]["guard"].values():
            self.assertEqual(plan, {str(s.STEP): shared.plan_id([])})

    def test_seven_claims(self):
        self.assertAlmostEqual(s.LEVEL, 1 - .05 / 7, places=12)
        self.assertAlmostEqual(s.POINT, 3.2948591151, places=9)


class Answers(unittest.TestCase):
    """The way from the answers to the scores, with real questions of one line."""

    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        data = pathlib.Path(cls.temporary.name)
        build.build(1, data)
        for step in (build_cure, build_guard, build_broad):
            step.make(data, 1)
        cls.folder = data / LINES[0]
        cls.asked = {w: s.questions(cls.folder, w) for w in ("E12", "new")}

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def count(self, answer):
        return s.numbers(self.folder, {w: {t["id"]: answer(t) for t in tests} for w, tests in self.asked.items()})

    def test_who_always_says_the_same(self):
        for answer in (lambda t: t.get("new", t["old"]), lambda t: t["old"]):
            found = self.count(answer)
            self.assertEqual({float(found[f"E12, {k}: net"]) for k in (*PRACTISED, *NEW)} | {float(found[f"new, {k}: net"]) for k in NEW}, {0.0})

    def test_right_reversed_and_mixed(self):
        right = lambda t: t["old"] if "kind" not in t or t["said"] == "no" else t["new"]
        wrong = lambda t: t["old"] if "kind" not in t or t["said"] == "yes" else t["new"]
        both = lambda t: right(t) if "kind" not in t or t["said"] == "no" else f"{t['new']}, not {t['old']}"
        for answer, net, lenient in ((right, 1, 1), (wrong, -1, -1), (both, 0, 1)):
            found = self.count(answer)
            for key in ("E12, somebody", "E12, denied", "new, wish"):
                self.assertEqual((float(found[f"{key}: net"]), float(found[f"{key}: {s.LENIENT}"])), (net, lenient))
            self.assertEqual(float(found["recall"]), 1)

    def test_the_questions(self):
        self.assertEqual([len(x) for x in self.asked.values()], [936, 1248])
        groups = lambda way: {t["group"] for t in s.questions(self.folder, "controls", way)}
        self.assertEqual([groups(w) for w in ("fixed", s.UNTRAINED, s.MIX)], [{"A"}, {"A", "C"}, {"A", "D"}])
        plan = s.plan_of(self.folder)
        self.assertEqual(len(set(plan.values())), len(plan))


class Page(unittest.TestCase):
    CARD = "## What cannot be concluded\n\n- Something.\n"

    def said(self, d, audit="100 of 100 answers sorted alike by the lead and by the program."):
        return "\n\n".join(x for x in page.page(json.loads(json.dumps(d)), "", audit, self.CARD) if x)

    def test_the_sentences_follow_the_verdicts(self):
        words = {P: "more in the two practised kinds than in the six others", N: "more in the six other kinds than in the two practised ones", OPEN: "no difference between the gain", NOTHING: "there is nothing to compare"}
        for name, (_, verdicts, again) in KNOWN.items():
            with self.subTest(name):
                text = self.said(json.loads(known(name)))
                self.assertIn(page.ARTICLE[len(again)], text)
                for model, q in s.GAP.items():
                    line = next(x for x in text.splitlines() if x.startswith(f"- **{page.MODEL[model]}.**"))
                    if q in verdicts:
                        self.assertEqual([v for v, w in words.items() if w in line], [verdicts[q]])

    def test_the_prompts_of_the_seven_billion(self):
        self.assertIn("so the model counts", self.said(json.loads(known("as in the first model"))))
        self.assertIn("does not count as a repetition", self.said(json.loads(known("eight prompts alone do as much"))))
        self.assertIn("could not be compared", self.said(s.result(tables(without=[("3B", "fixed")]))))

    def test_log_odds_and_audit_are_named_at_the_top(self):
        d = json.loads(known("as in the first model"))
        d["verdicts"]["1"][s.ODDS]["side"] = 0
        self.assertIn("**In log odds the gap is not shown in Qwen2.5-3B.**", self.said(d))
        self.assertNotIn("In log odds the gap", self.said(json.loads(known("as in the first model"))))
        self.assertIn("6 of 100 answers were sorted otherwise", self.said(d, "94 of 100 answers sorted alike"))

    def test_a_number_that_does_not_follow_stops_the_page(self):
        d = json.loads(known("as in the first model")) | {"lines that did not come out as in E14": {}, "control groups": {}}
        d = json.loads(json.dumps(s.result(page.tables_of(d), {}, {})))
        page.check(d)
        d["verdicts"]["5"]["mean"] += .001
        with self.assertRaises(SystemExit):
            page.check(d)

    def test_missing_things(self):
        for without in ([("olmo", "broad-b")], [("7B", "fixed")], [("3B", w) for w in s.WAYS["3B"]]):
            d = json.loads(json.dumps(s.result(tables(without=without, new=False), {}, {})))
            self.said(d)
            with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
                page.picture(d, pathlib.Path(folder))
                self.assertIn("</svg>", (pathlib.Path(folder) / "gap.svg").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
