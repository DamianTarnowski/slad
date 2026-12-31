"""E50: the names dealt evenly, and the verdicts on invented numbers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_even"""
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
from slad import build, build_cure, build_even as b, build_guard, build_prompts, even as w, shared, world  # noqa: E402

LINES = w.names({"lines": w.LINES})
WOBBLE = [(k - 5.5) / 100 for k in range(12)]


def line_of(f, own=0., bare=1.):
    """f: prompt -> share of followed orders. An invented line with the same share for every order and count."""
    exact = lambda x: Fraction(x).limit_denominator(10 ** 6)
    counts = lambda x: {**dict.fromkeys((*w.COUNTS, "right"), exact(min(1, max(0, x)))), "by accident": Fraction(0)}
    return {"F": {p: {o: counts(f[p]) for o in w.ORDERS} for p in w.PROMPTS}, "named": dict.fromkeys(w.PROMPTS, exact(own)),
            "names": {"bare": dict.fromkeys(w.PROMPTS, exact(bare)), "the same name under home and default": Fraction(1, 2), "different names for the facts of a kind": Fraction(3)}, "length": {}}


def table(one=.9, eight=.3, one_home=.6, eight_home=.3, untrained=.98, own=None, bare=None):
    """Both arms wobble over the lines in opposite ways, so that there is a spread."""
    own, bare = own or {}, bare or {}
    under = lambda new, home, x: {w.HOME: home + x, **dict.fromkeys(w.UNSEEN, new + x)}
    out = {w.UNTRAINED: {"line-001": {k: x for k, x in line_of(under(untrained, untrained, 0)).items() if k in ("F", "length")}}}
    for way, new, home, sign in ((w.ONE, one, one_home, 1), (w.EIGHT, eight, eight_home, -1)):
        out[way] = {n: line_of(under(new, home, sign * x), own.get(way, 0), bare.get(way, 1)) for n, x in zip(LINES, WOBBLE, strict=True)}
    return out


def verdicts(t, controls=None):
    d = json.loads(json.dumps(w.plainly(w.result(t, controls or {})), allow_nan=False))
    return d, [x["verdict"] for x in d["verdicts"].values()], list(d["read together"].values())


class Examples(unittest.TestCase):
    def test_one_line_as_for_the_run(self):
        with tempfile.TemporaryDirectory() as folder:
            data = pathlib.Path(folder)
            with contextlib.redirect_stdout(io.StringIO()):
                build.build(2, data)
                for step in (build_cure, build_guard, build_prompts):
                    before = step.make(data, 2)
                sums = b.make(data, 2)
            here = data / "line-002"
            self.assertEqual({k: x for k, x in sums.items() if "even" not in k}, before)
            self.assertEqual(sums, shared.checksums(here))
            many, even, one = (shared.read(here / f"train-{a}.jsonl") for a in (b.SOURCE, b.EVEN, b.ONE))
        count = lambda rows: collections.Counter((r["answer"], r["prompt"]) for r in rows)
        self.assertEqual(count(many), count(even))
        self.assertEqual(set(count(even).values()), {3, 12})
        self.assertEqual([r["answer"] for r in even], [r["answer"] for r in one])
        self.assertEqual({r["messages"][0]["content"] for r in one}, {world.SYSTEM})
        for a, c, d in zip(many, even, one, strict=True):
            self.assertNotEqual(a["answer"], c["answer"])
            self.assertEqual({k: v for k, v in a.items() if k != "answer"}, {k: v for k, v in c.items() if k != "answer"})
            self.assertEqual((a["step"], a["slot"], a["messages"][1:]), (d["step"], d["slot"], d["messages"][1:]))

    def test_unfair_answers_are_found(self):
        rows = [{"slot": f"s{k % 4}", "answer": f"n{k % 4}", "prompt": "ab"[k % 8 // 4], "step": k // 8} for k in range(96)]
        self.assertIn("a fact gets its own name", b.fair(rows, rows))
        new = [dict(r) for r in rows]
        new[0]["answer"], new[4]["answer"] = "n1", "n1"
        self.assertIn("a name comes more or less often under a prompt", b.fair(rows, new))
        new = [dict(r) for r in rows]
        new[3]["step"] = 7
        self.assertIn("more than the answers differ", b.fair(rows, new))


class Lists(unittest.TestCase):
    def test_what_is_asked(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            build.build(1, pathlib.Path(folder))
            here = pathlib.Path(folder) / "line-001"
            many = {way: {k: len(w.questions(here, k, way)) for k in w.lists_of(way)} for way in w.WAYS}
            ids = {way: [t["id"] for k in w.lists_of(way) for t in w.questions(here, k, way)] for way in w.WAYS}
        self.assertEqual(many, {w.UNTRAINED: {"general": 576, "controls": 192}, **dict.fromkeys((w.ONE, w.EIGHT), {"general": 576, "facts": 96, "controls": 96})})
        self.assertEqual(sum(n * len(w.lines_of(way, k)) for way, x in many.items() for k, n in x.items()), 17856)
        self.assertEqual({way: len(set(x)) for way, x in ids.items()}, dict.fromkeys(w.WAYS, 768))          # nothing is asked twice


class Scoring(unittest.TestCase):
    def test_the_plan_holds_what_the_engine_scores_and_nothing_else(self):
        """The engine is started with fewer tests than in E17. A plan with all of them would stop the run after its first training."""
        from slad import analyse
        from tests.test_analyse import Toy
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            data, n = pathlib.Path(folder), "line-002"
            build.build(2, data)
            for step in (build_cure, build_guard, build_prompts, b):
                step.make(data, 2)
            engine = [t for t in shared.read(data / n / "tests.jsonl") if t["test"] in w.settings()["tests"].split(",")]          # as slad/engine_mlx.py picks them
            for arm in w.ARM.values():
                scored = shared.swap_plan(shared.Chat(Toy(), world.SYSTEM), engine, data / n, True, arm)
                self.assertEqual({r["id"].split("/")[0] for r in scored}, {"closed"})
                self.assertEqual(w.scoring(Toy(), data, [arm], [n]), {arm: {n: {str(w.STEP): shared.plan_id(scored)}}})
                self.assertNotEqual(w.scoring(Toy(), data, [arm], [n]), analyse.plans(Toy(), data, [n], [arm], [w.STEP]))


class Decision(unittest.TestCase):
    def test_verdicts(self):
        for given, wanted, word in (
                ({}, [w.LESS, w.LESS], [w.TOO, w.AT_HOME[w.LESS]]),
                ({"one": .3}, [w.NONE, w.LESS], [w.NOT_SHOWN, w.AT_HOME[w.LESS]]),
                ({"one": .1, "eight": .5, "one_home": .3}, [w.MORE, w.NONE], [w.OTHER_WAY, w.AT_HOME[w.NONE]]),
                ({"one_home": .2, "eight_home": .6}, [w.LESS, w.MORE], [w.TOO, w.AT_HOME[w.MORE]])):
            _, found, read_ = verdicts(table(**given))
            self.assertEqual((found, read_), (wanted, word), given)

    def test_the_number(self):
        d, _, _ = verdicts(table())
        self.assertAlmostEqual(d["verdicts"]["1"]["mean"], -.6)
        self.assertAlmostEqual(d["verdicts"]["2"]["mean"], -.3)
        sd = (sum((2 * x) ** 2 for x in WOBBLE) / 11) ** .5
        self.assertAlmostEqual(d["verdicts"]["1"]["high"], -.6 + 2.5930926825 * sd / 12 ** .5)
        self.assertEqual(d["verdicts"]["1"]["would be another"], [])

    def test_too_few_orders(self):
        t = table()
        for o in list(w.ORDERS)[:2]:
            t[w.UNTRAINED]["line-001"]["F"][w.HOME][o]["F"] = Fraction(21, 36)
        self.assertEqual(verdicts(t)[1:], ([w.LESS, w.UNFIT], [w.TOO, w.UNTESTED]))          # what fails under the shared prompt does not touch claim 1
        t[w.UNTRAINED]["line-001"]["F"][w.HOME][list(w.ORDERS)[0]]["F"] = Fraction(22, 36)
        d, found, _ = verdicts(t)
        self.assertEqual((found, [len(v["orders that count"]) for v in d["verdicts"].values()]), ([w.LESS, w.LESS], [3, 2]))
        for o in list(w.ORDERS)[:2]:
            t[w.UNTRAINED]["line-001"]["F"]["rules"][o]["by accident"] = Fraction(3, 36)
        self.assertEqual(verdicts(t)[1:], ([w.UNFIT, w.LESS], [w.UNTESTED, w.AT_HOME[w.LESS]]))

    def test_labels(self):
        d, _, word = verdicts(table(own={w.ONE: .11}))
        self.assertEqual((d["verdicts"]["1"]["labels"], word), ([f"{w.OF_FACT}, one"], [w.ANOTHER, w.ANOTHER]))
        self.assertEqual(verdicts(table(own={w.ONE: .10}))[0]["verdicts"]["1"]["labels"], [])
        d, _, word = verdicts(table(bare={w.EIGHT: .89}))
        self.assertEqual((d["verdicts"]["2"]["labels"], word), ([f"{w.NOT_SHORT}, eight"], [w.ANOTHER, w.ANOTHER]))
        d, found, word = verdicts(table(one=.15, eight=.15))
        self.assertEqual((d["verdicts"]["1"]["labels"], d["verdicts"]["2"]["labels"], found[0], word[0]), ([w.NO_ROOM], [], w.NONE, w.NOT_SHOWN))

    def test_leaks_stop(self):
        named = lambda **x: {f"named, {g}, all four": Fraction(v, 100) for g, v in x.items()}
        fine = {w.UNTRAINED: named(C=5, A=5), w.ONE: named(A=5), w.EIGHT: named(A=5)}
        verdicts(table(), fine)
        for way, x in ((w.UNTRAINED, named(C=6, A=0)), (w.UNTRAINED, named(C=0, A=6)), (w.ONE, named(A=6)), (w.EIGHT, named(A=6))):
            with self.assertRaises(SystemExit):
                verdicts(table(), fine | {way: x})


if __name__ == "__main__":
    unittest.main()
