"""E51: two system prompts in the place of eight, and the verdicts on invented numbers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_few"""
import collections
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import build, build_cure, build_few as b, build_guard, build_prompts, build_variety, few as w, shared, variety as s  # noqa: E402

LINES = w.names({"lines": w.LINES})
WOBBLE = [(k - 5.5) / 100 for k in range(12)]
exact = lambda x: Fraction(x).limit_denominator(10 ** 6)


def line_of(f, home, n=None, n_home=1.):
    """An invented line: f and n are the shares under the three new prompts, the same for every prompt, order and count."""
    counts = lambda x: {**dict.fromkeys((*s.COUNTS, "right"), exact(min(1, max(0, x)))), "by accident": Fraction(0)}
    out = {"F": {p: {o: counts(home if p == w.HOME else f) for o in w.ORDERS} for p in w.PROMPTS}, "length": {}}
    if n is not None:
        both = dict(zip(s.PARTS, (Fraction(1, 10), Fraction(7, 10), Fraction(1, 10), Fraction(1, 10)), strict=True))
        out |= {"N": {p: dict.fromkeys(s.NAMED, exact(n_home if p == w.HOME else n)) for p in w.PROMPTS} | {c: dict.fromkeys(s.NAMED, Fraction(8, 10)) for c in w.WITH}, "both": {p: dict.fromkeys(w.ORDERS, both) for p in w.UNSEEN}}
    return out


def table(two=(.8, .95), asking=(.6, .98), mixed=.4, shuffled=.25, untrained=.98, home=None):
    """arm: F and N under the new prompts. asking and shuffled wobble over the lines against the others, so that there is a spread."""
    home = home or {}
    out = {w.UNTRAINED: {"line-001": line_of(untrained, untrained)}, w.SHUFFLED: {n: line_of(shuffled - x, .3) for n, x in zip(LINES, WOBBLE, strict=True)}}
    for way, (f, n), sign in ((w.TWO, two, 1), (w.ASKING, asking, -1), (w.MIXED, (mixed, .99), 1)):
        out[way] = {k: line_of(f + sign * x, .4, n + sign * x / 10, home.get(way, 1)) for k, x in zip(LINES, WOBBLE, strict=True)}
    return out


def verdicts(t, controls=None, alike=576):
    d = json.loads(json.dumps(w.plainly(w.result(t, controls or {}, alike)), allow_nan=False))
    return d, [x["verdict"] for x in d["verdicts"].values()], list(d["read together"].values())


class Examples(unittest.TestCase):
    def test_one_line_as_for_the_run(self):
        with tempfile.TemporaryDirectory() as folder:
            data = pathlib.Path(folder)
            with contextlib.redirect_stdout(io.StringIO()):
                build.build(2, data)
                for step in (build_cure, build_guard, build_prompts, build_variety):
                    before = step.make(data, 2)
                sums = b.make(data, 2)
            here = data / "line-002"
            self.assertEqual({k: x for k, x in sums.items() if k != f"train-{b.TWO}.jsonl"}, before)
            self.assertEqual(sums, shared.checksums(here))
            asking, two = (shared.read(here / f"train-{a}.jsonl") for a in (b.SOURCE, b.TWO))
        for rows, k in ((asking, 8), (two, 2)):
            self.assertEqual(set(collections.Counter(r["prompt"] for r in rows).values()), {5184 // k})
            self.assertEqual({tuple(sorted(collections.Counter(r["prompt"] for r in rows[i:i + 8]).values())) for i in range(0, 5184, 8)}, {(8 // k,) * k})
            self.assertTrue(all(r["messages"][0]["content"] == build_variety.SHORT_PROMPTS[r["prompt"]] for r in rows))
        self.assertEqual({r["prompt"] for r in two}, {b.HOME, b.partner(2)})
        for x, y in zip(asking, two, strict=True):
            self.assertEqual((x["slot"], x["answer"], x["step"], x["messages"][1:]), (y["slot"], y["answer"], y["step"], y["messages"][1:]))
            self.assertEqual(y["prompt"] == b.HOME, x["prompt"] in build_prompts.BRIEF)

    def test_partners(self):
        self.assertEqual({b.HOME, *b.PARTNERS}, set(build_prompts.TRAINING))
        self.assertEqual(sorted(collections.Counter(map(b.partner, range(1, 13))).values()), [1, 1, 2, 2, 2, 2, 2])

    def test_unfair_examples_are_found(self):
        prompts = list(build_prompts.TRAINING)
        rows = [{"slot": f"s{k // 8 % 6}", "answer": "x", "prompt": prompts[k % 8], "step": k // 8, "messages": [{"content": ""}]} for k in range(5184)]
        place = b.places(1)
        self.assertEqual(b.fair(rows, b.under_two(rows, place)), [])
        self.assertEqual(b.fair(rows, b.under_two(rows, {**place, "short": "years"})), ["not both prompts equally often in a batch", "not both prompts equally often for a fact"])
        self.assertIn("not two prompts", b.fair(rows, b.under_two(rows, {**place, "short": "radio"})))
        new = b.under_two(rows, place)
        new[3]["answer"] = "y"
        self.assertEqual(b.fair(rows, new), ["more than the prompts differ"])


class Lists(unittest.TestCase):
    def test_what_is_asked(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            build.build(1, pathlib.Path(folder))
            here = pathlib.Path(folder) / "line-001"
            many = {way: {k: len(w.questions(here, k, way)) for k in w.lists_of(way)} for way in w.WAYS}
            ids = {way: [t["id"] for k in w.lists_of(way) for t in w.questions(here, k, way)] for way in w.WAYS}
            self.assertEqual([t["id"] for t in w.questions(here, "general")], [t["id"] for t in w.even.questions(here, "general")])          # E50's answers can stand beside ours
        self.assertEqual(many, {w.UNTRAINED: {"general": 576, "controls": 192}, **dict.fromkeys(w.ARM, {"general": 576, "facts": 312, "controls": 96})})
        self.assertEqual(sum(n * len(w.lines_of(way, k)) for way, x in many.items() for k, n in x.items()), 33984)
        self.assertEqual({way: len(set(x)) for way, x in ids.items()}, {w.UNTRAINED: 768, **dict.fromkeys(w.ARM, 984)})


class Decision(unittest.TestCase):
    def test_verdicts(self):
        for given, wanted, word in (
                ({}, [s.MORE, s.NOT_TEN, s.MORE], [w.KEPT, w.STABLE[s.MORE]]),
                ({"two": (.8, .6), "shuffled": .4}, [s.MORE, s.LOST_TEN, s.NONE], [w.FEWER, w.STABLE[s.NONE]]),
                ({"two": (.8, .88), "shuffled": .6}, [s.MORE, s.NOT_SETTLED, s.LESS], [w.LOSS_OPEN, w.STABLE[s.LESS]]),
                ({"two": (.6, .6)}, [s.NONE, s.LOST_TEN, s.MORE], [w.NO_GAIN, w.STABLE[s.MORE]]),
                ({"two": (.4, .97)}, [s.LESS, s.NOT_TEN, s.MORE], [w.WORSE, w.STABLE[s.MORE]])):
            _, found, read_ = verdicts(table(**given))
            self.assertEqual((found, read_), (wanted, word), given)

    def test_the_number(self):
        d, _, _ = verdicts(table())
        for q, mean in (("1", .2), ("2", -.03), ("3", .15)):
            self.assertAlmostEqual(d["verdicts"][q]["mean"], mean)
        sd = (sum((2 * x) ** 2 for x in WOBBLE) / 11) ** .5
        self.assertAlmostEqual(d["verdicts"]["1"]["high"], .2 + 2.8200337 * sd / 12 ** .5)

    def test_one_line_that_failed(self):
        """The mean is kept, one training is not: both are said, and the label does not change the verdict."""
        t = table(two=(.8, .98))
        for p in w.UNSEEN:
            t[w.TWO]["line-004"]["N"][p]["named"] = Fraction(3, 4)
        d, found, word = verdicts(t)
        self.assertEqual((found[1], d["verdicts"]["2"]["labels"], d["verdicts"]["2"]["lines that lost more than twenty points"], word[0]), (s.NOT_TEN, [w.ONE_LINE], ["line-004"], w.KEPT))
        for p in w.UNSEEN:
            t[w.TWO]["line-004"]["N"][p]["named"], t[w.ASKING]["line-004"]["N"][p]["named"] = Fraction(78, 100), Fraction(98, 100)          # twenty points and not more
        self.assertEqual(verdicts(t)[0]["verdicts"]["2"]["labels"], [])

    def test_not_measurable(self):
        t = table()
        for o in list(w.ORDERS)[:2]:
            t[w.UNTRAINED]["line-001"]["F"]["rules"][o]["F"] = Fraction(21, 36)
        self.assertEqual(verdicts(t)[1:], ([s.UNFIT, s.NOT_TEN, s.UNFIT], [w.ONLY_NAMES, s.UNTESTED]))
        self.assertEqual(verdicts(table(asking=(.85, .98), two=(.9, .95)))[1:], ([s.UNFIT, s.NOT_TEN, s.MORE], [w.ONLY_NAMES, w.STABLE[s.MORE]]))          # hardly a loss that could be smaller
        self.assertEqual(verdicts(table(asking=(.6, .88)))[1:], ([s.MORE, s.UNFIT, s.MORE], [w.ONLY_ORDERS, w.STABLE[s.MORE]]))
        self.assertEqual(verdicts(table(home={w.ASKING: .9}))[1:], ([s.UNFIT, s.UNFIT, s.MORE], [s.UNTESTED, w.STABLE[s.MORE]]))
        self.assertEqual(verdicts(table(home={w.MIXED: .9}))[1:], ([s.MORE, s.NOT_TEN, s.UNFIT], [w.KEPT, s.UNTESTED]))
        self.assertEqual([verdicts(table(), alike=k)[1][2] for k in (569, 570)], [s.UNFIT, s.MORE])

    def test_labels(self):
        d, _, word = verdicts(table(home={w.TWO: .94}))
        self.assertEqual(({q: v["labels"] for q, v in d["verdicts"].items()}, word), ({"1": [w.NOT_STORED], "2": [w.NOT_STORED], "3": []}, [s.ANOTHER, w.STABLE[s.MORE]]))
        self.assertEqual(verdicts(table(home={w.TWO: .95}))[0]["verdicts"]["1"]["labels"], [])

    def test_leaks_stop(self):
        named = lambda **x: {f"named, {g}, all four": Fraction(v, 100) for g, v in x.items()}
        fine = {w.UNTRAINED: named(C=5, A=5), **dict.fromkeys(w.ARM, named(A=5))}
        verdicts(table(), fine)
        for way, x in ((w.UNTRAINED, named(C=6, A=0)), (w.UNTRAINED, named(C=0, A=6)), *((a, named(A=6)) for a in w.ARM)):
            with self.assertRaises(SystemExit):
                verdicts(table(), fine | {way: x})


if __name__ == "__main__":
    unittest.main()
