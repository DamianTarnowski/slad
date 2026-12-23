"""Both programs of E07 on the same invented files, and on invented shares of which many lie exactly on a limit: the same verdicts, sentences and numbers."""
import json
import pathlib
import random
import subprocess
import sys
import unittest
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "second")]
import selective as theirs  # noqa: E402  (second/selective.py)
import test_selective  # noqa: E402
from second.compare_selective import compare  # noqa: E402
from slad import selective, sizes  # noqa: E402

LINES = [f"line-{n:03d}" for n in range(1, 13)]


def plain(x):
    return json.loads(json.dumps(x, default=float))


class Files(test_selective.FromFiles):
    def second(self, what, **closed):
        root = self.root
        where = {k: root / k for k in ("e01", "e02", "e03")} | closed
        words = [root / "e01-data", *where.values(), root / "second.json"] if what == "ways" else [
            root / "e01-data", root / "second.json", *(f"{s}={'-' if s in closed.get('sizes', ()) else root / 'sizes' / s}" for s in sizes.SIZES)]
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "second" / "selective.py"), what, *map(str, words)], check=True, capture_output=True, text=True, encoding="utf-8")
        return json.loads((root / "second.json").read_text(encoding="utf-8"))

    def same(self, ours, other):
        count, out, alone = compare(ours, other)
        self.assertEqual(out[:5], [])
        self.assertLessEqual({*alone}, {"sd", "n", "way", "other"})
        return count


class Ways(Files, unittest.TestCase):
    ways = True

    def test_the_remedies(self):
        self.assertGreater(self.same(self.usual(), self.second("ways")), 5000)

    def test_an_experiment_that_was_closed(self):
        self.same(self.run_it("ways", e02="-"), self.second("ways", e02="-"))
        self.same(self.run_it("ways", e03="-", e03_data="-"), self.second("ways", e03="-"))
        self.same(self.run_it("ways", e02="-", e03="-", e03_data="-"), self.second("ways", e02="-", e03="-"))


class Sizes(Files, unittest.TestCase):
    sizes = True

    def test_the_sizes(self):
        self.assertGreater(self.same(self.usual(), self.second("sizes")), 1700)

    def test_a_size_that_was_closed(self):
        for some in (("7B",), ("7B", "14B")):
            self.same(self.run_it("sizes", closed=some), self.second("sizes", sizes=some))


class Decisions(unittest.TestCase):
    def test_the_verdicts(self):
        """Shares in 48ths, often with the same difference in every line or with a mean of 0."""
        rng, seen = random.Random(5), set()
        for _ in range(400):
            ways = [w for w in ("plain", "text", *selective.JUDGED_HERE) if w == "plain" or rng.random() < .9]
            table = {n: {} for n in LINES}
            for w in ways:
                middle, spread = rng.randrange(6, 40), rng.choice((0, 0, 1, 2, 6))
                for n in LINES:
                    table[n][w] = {"all_three": Fraction(middle + rng.randint(-spread, spread), 48)}
            ours, other = selective.decide(table), theirs.decide(table)
            self.assertEqual({k: v["verdict"] for k, v in ours.items()}, {k: v["verdict"] for k, v in other.items()})
            seen |= {v["verdict"] for v in ours.values()}
        self.assertEqual(len(seen), 8)                      # MORE and FEWER against three others, no difference, not available

    def test_the_sentences_over_the_sizes(self):
        rng, seen = random.Random(6), set()
        for _ in range(600):
            here = [s for s in selective.OF_SIZE if rng.random() < .97]
            small = [s for s in here if rng.random() < rng.choice((0, 0, .1, .4))]
            start, rise, spread = rng.randrange(20, 60), rng.choice((-4, -1, 0, 0, 1, 4)), rng.choice((0, 1, 5))
            points = {s: {n: 100 * Fraction(start + rise * k + rng.randint(-spread, spread) + rng.choice((0, 0, 3)) * (k == 4), 96) for n in LINES} for k, s in enumerate(here)}
            missing = [s for s in selective.OF_SIZE if s not in here]
            ours = {"sentence": f"no sentence: without {sizes.named(missing)} the five registered sizes are not complete"} if missing else sizes.confirmed(
                {s: {n: float(x) for n, x in v.items()} for s, v in points.items()}, small, selective.TREND, selective.NO_TREND, ends=("low", "high"))
            other = theirs.trend(points, small)
            self.assertEqual(ours["sentence"], other["sentence"])
            for k in ("mean", "low", "high"):
                self.assertAlmostEqual(ours.get(k, 0), other.get(k, 0), 7)
            seen.add(ours["sentence"].split(": ")[0].split(", without")[0].split(" with the size")[0])
        self.assertGreaterEqual(len(seen), 5, seen)


class Comparison(unittest.TestCase):
    """Whatever differs between the two files is named."""
    def setUp(self):
        table = {n: {w: {"all_three": Fraction(k + i, 48)} for i, w in enumerate(("plain", "text", "minus"))} for k, n in enumerate(LINES)}
        self.ours = plain({"verdicts": selective.decide(table), "means": selective.over_lines(table), "message by message": {}, "controls": {}, "controls line by line": {}, "per_line": table})

    def test_every_value(self):
        def leaves(x, where=()):
            return [y for k, v in x.items() for y in leaves(v, (*where, k))] if isinstance(x, dict) and x else [where]
        self.assertEqual(compare(self.ours, plain(self.ours))[1], [])
        for where in leaves(self.ours):
            for change in ("other", "gone"):
                other = plain(self.ours)
                *way, last = where
                at = other
                for k in way:
                    at = at[k]
                if change == "gone":
                    del at[last]
                else:
                    at[last] = at[last] + .001 if isinstance(at[last], float) else "x"
                if last in ("message by message", "controls", "controls line by line") and change == "gone":
                    with self.assertRaises(SystemExit):
                        compare(self.ours, other)
                    continue
                count = len(compare(self.ours, other)[1])
                self.assertEqual(count > 0, not (change == "gone" and last in ("sd", "n", "way", "other")), (where, change))

    def test_two_different_parts(self):
        with self.assertRaises(SystemExit):
            compare(self.ours, {"trend": {}})


if __name__ == "__main__":
    unittest.main()
