"""Both programs of E08 on the same invented files, and on invented shares of which many lie exactly on a limit: the same verdicts and numbers."""
import json
import pathlib
import random
import shutil
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction

from second.compare_blocked import compare
from slad import block, blocked, shared, sizes
from slad.shared import read
from tests import test_blocked
from tests.test_blocked import LINES

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "second"))
import blocked as theirs  # noqa: E402  (second/blocked.py)


def plain(x):
    return json.loads(json.dumps(x, default=float))


class Files(test_blocked.Files, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """The second program reads from the registration which tokens end an answer. In the invented studies that is number 7, so it runs from a copy with a registration of its own."""
        super().setUpClass()
        cls.program = shutil.copytree(ROOT / "second", cls.root / "alone" / "second", ignore=shutil.ignore_patterns("__pycache__")) / "blocked.py"
        (cls.root / "alone" / "cards").mkdir()
        (cls.root / "alone" / "cards" / "E05-0.5B.json").write_text(json.dumps({"settings": {"stop_tokens": [7]}}), encoding="utf-8")

    def second(self, closed=()):
        root = self.root
        words = [root / "e01-data", root / "barred", root / "second.json", *(f"{s}={'-' if s in closed else root / 'sizes' / s}" for s in sizes.SIZES), "1-4"]
        run = subprocess.run([sys.executable, "-X", "utf8", str(self.program), *map(str, words)], capture_output=True, text=True, encoding="utf-8")
        return run.stderr if run.returncode else json.loads((root / "second.json").read_text(encoding="utf-8"))

    def test_the_same_numbers(self):
        for closed in ((), ("7B", "14B")):
            ours, other = self.go(closed=closed), self.second(closed)
            self.assertEqual((type(ours), type(other)), (dict, dict), (str(ours)[:300], str(other)[:300]))
            count, out, alone = compare(ours, other)
            self.assertEqual(out[:5], [])
            self.assertEqual(alone, ["n", "sd"])
            self.assertGreater(count, 1500 - 600 * bool(closed))

    def test_both_stop(self):
        """At answers that are missing or twice there, that are not those on file, that differ although the bar changed nothing, or that the slow way does not find."""
        folder = self.root / "barred" / "3B" / LINES[2]
        rows, was = read(folder / block.FILE), {p: p.read_bytes() for p in folder.iterdir()}
        try:
            for bad, more in ((rows[1:], {}), ([rows[0], *rows], {}), ([{**r, "free_text": r["free_text"] + " else"} if r["first"] != r["free_first"] else r for r in rows], {}), ([{**r, "text": r["text"] + " else"} if r["first"] == r["free_first"] else r for r in rows], {}),
                              (rows, self.slow("3B", LINES[2], 8))):
                shared.write_rows(folder / block.FILE, bad)
                self.about("3B", LINES[2], **more)
                others = [s for s in sizes.SIZES if s != "3B"]
                for said in (self.go(closed=others), self.second(others)):
                    self.assertIsInstance(said, str)
        finally:
            for p, b in was.items():
                p.write_bytes(b)


    def test_rows_and_records_that_cannot_be_true(self):
        """The second program refuses every row and every record that the first one refuses, and nothing else is wrong with the files: unchanged they pass."""
        size, name, alone = "1.5B", LINES[1], self.root / "alone"
        rows, about = read(self.root / "barred" / size / name / block.FILE), json.loads((self.root / "barred" / size / name / "about.json").read_text(encoding="utf-8"))
        cases = [(rows, about), *(([*rows[:k], bad, *rows[k + 1:]], about) for k, bad, why in self.impossible(size, name)), *((rows, about | record) for record in self.no_records(size, name))]

        def judged(number, answers, record):
            folder = alone / str(number) / size / name
            folder.mkdir(parents=True)
            shared.write_rows(folder / block.FILE, answers)
            (folder / "about.json").write_text(json.dumps(record), encoding="utf-8")
            words = [self.root / "e01-data", alone / str(number), alone / f"{number}.json", *(f"{s}={self.root / 'sizes' / s if s == size else '-'}" for s in sizes.SIZES), "2-2"]
            run = subprocess.run([sys.executable, "-X", "utf8", str(self.program), *map(str, words)], capture_output=True, text=True, encoding="utf-8")
            return run.returncode, run.stderr
        with ThreadPoolExecutor(4) as pool:
            first, *found = pool.map(judged, range(len(cases)), *zip(*cases))
        self.assertEqual(first, (0, ""))
        for code, said in found:
            self.assertEqual((code, said[:5], "Traceback" in said), (1, "E08: ", False), said)
        self.assertGreater(len(found), 38)


class Decisions(unittest.TestCase):
    def test_the_verdicts(self):
        """Shares in 384ths, often with the same loss and gain in every line, so that many lie exactly on 10 points, one half or nine tenths."""
        rng, seen, edges = random.Random(5), set(), 0
        for _ in range(4000):
            s, loss = rng.randrange(60, 200), rng.choice((0, 38, 40, 80, 120, 160))
            part, spread = rng.choice((0, Fraction(1, 4), Fraction(1, 2), Fraction(1, 2), Fraction(3, 4), Fraction(9, 10), 1)), rng.choice((0, 0, 1, 3, 12))
            lines = []
            for _ in range(12):
                a, mine = s + loss + rng.randint(-spread, spread), s + rng.randint(-spread, spread)
                gain = part * (a - mine) + (rng.randint(-spread, spread) if rng.random() < .7 else 0)
                lines.append({"accepted_A": Fraction(a, 384), "accepted_S": Fraction(mine, 384), "accepted_S_barred": (mine + gain) / Fraction(384)})
            measurable = rng.random() < .9
            ours, other = plain(blocked.verdict(lines, measurable)), plain(theirs.verdict(lines, measurable))
            wrap = lambda x: {"verdicts": {"3B": x}, "means": {}, "controls": {}, "per_line": {}}
            self.assertEqual(compare(wrap(ours), wrap(other))[1], [])
            seen.add(ours["verdict"])
            edges += spread == 0
        self.assertEqual(seen, {blocked.NOT_MEASURABLE, blocked.NO_LOSS, blocked.LESS, blocked.UNCLEAR, blocked.MORE, blocked.NEARLY_ALL})
        self.assertGreater(edges, 1000)


class Comparison(unittest.TestCase):
    def test_every_difference_is_named(self):
        ours = {"verdicts": {"3B": {"verdict": "UNCLEAR", "loss": {"mean": .5, "low": .4, "high": .6, "sd": .1, "n": 12}}}, "means": {"3B": {"accepted_A": None}}, "controls": {"3B": {"questions": 10368}}, "per_line": {"3B": {"line-001": {"accepted_A": .5}}}}
        self.assertEqual(compare(ours, plain(ours)), (9, [], []))
        for part, change in (("verdicts", {"3B": {"verdict": "LESS THAN HALF", "loss": {"mean": .5, "low": .4, "high": .6}}}), ("means", {"3B": {"accepted_A": 0}}), ("controls", {"3B": {"questions": 10367}}), ("controls", {"3B": {}}),
                             ("per_line", {"3B": {"line-001": {"accepted_A": .5000001}}}), ("per_line", {"3B": {"line-001": {"accepted_A": .5, "more": 1}}})):
            self.assertGreaterEqual(len(compare(ours, {**plain(ours), part: change})[1]), 1, part)
        with self.assertRaises(SystemExit):
            compare(ours, {"trend": {}})


if __name__ == "__main__":
    unittest.main()
