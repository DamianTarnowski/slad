"""Both programs of E10 on the same invented trainings with awkward answers and scores, and on invented numbers of which many lie exactly on a limit: the same verdicts and numbers."""
import json
import pathlib
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F

from second.compare_dose import compare, rule_of_e01
from second.compare_selective import alike, flat
from slad import analyse, dose, shared
from tests import test_dose
from tests.test_dose import LINES, MEANT

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "second"), str(ROOT / "tests")]
import dose as theirs  # noqa: E402  (second/dose.py)
import test_second as awkward  # noqa: E402


def plain(x):
    return json.loads(json.dumps(x, default=float))


def differ(ours, other):
    a, b = (dict(flat(plain(x))) for x in (ours, other))
    return [(k, a.get(k, "-"), b.get(k, "-")) for k in {*a, *b} if k[-1] not in ("sd", "n", "floor") and not (k in a and k in b and alike(a[k], b[k]))]


class Files(test_dose.FromFiles, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """In every training some answers become awkward, and some scores ties. Then the records are written anew, and both second programs make the files that E05 and E07 would have published."""
        cls.make()
        rng, root = random.Random(5), cls.root
        for rate, arms in MEANT.items():
            for arm in arms:
                for name in LINES:
                    folder, run, share = root / "e01-data" / name, root / rate / arm / name, rng.uniform(.02, .3)
                    group = {t["id"]: t.get("group") for t in shared.read(folder / "tests.jsonl")}
                    for step in (0, 648) if (rate, arm) == ("5e-5", "fixed") else (648,):
                        awkward.spoil(rng, folder, run / f"answers-{step}.jsonl", dict.fromkeys(("corr", "closed", "irrel", "helper", "friend"), share))
                        awkward.ties(rng, run / f"swap-{step}.jsonl", group, gone=(rate, arm) == ("1e-4", "fixed"))
                    cls.record(rate, arm, folder, run)
        cls.publish()
        for words in (["e01.py", root / "e01-data", root / "5e-5", "1.0", root / "E05.json"], ["selective.py", "sizes", root / "e01-data", root / "E07.json", "0.5B=-", f"1.5B={root / '5e-5'}", "3B=-", "7B=-", "14B=-"]):
            subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "second" / words[0]), *map(str, words[1:])], check=True, capture_output=True)

    def second(self, words):
        root = self.root
        run = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "second" / "dose.py"), *map(str, (root / "e01-data", root / "second.json", "1.0", root / "E05.json", root / "E07.json", f"5e-5={root / '5e-5'}", *words))],
                             capture_output=True, text=True, encoding="utf-8")
        return run.stderr if run.returncode else json.loads((root / "second.json").read_text(encoding="utf-8"))

    def test_the_same_numbers(self):
        root = self.root
        for how, words, least in (({}, [f"{r}={root / r}" for r in dose.RATES], 9000), ({"only": {"2e-4": "fixed", "1e-4": "mix"}, "without": ("4e-4",)}, [f"1e-4:mix={root / '1e-4'}", f"2e-4:fixed={root / '2e-4'}", "4e-4=-"], 4000)):
            ours, other = self.run_it(**how), self.second(words)
            self.assertEqual((type(ours), type(other)), (dict, dict), (str(ours)[-600:], str(other)[-600:]))
            count, out, alone = compare(ours, other)
            self.assertEqual((out[:5], len(out)), ([], 0))
            self.assertGreater(count, least)
        self.every_difference_is_found(ours, other)

    def every_difference_is_found(self, ours, other):
        """Of all that was compared, 60 numbers and words are changed one after the other in the file of the second program."""
        rng, places = random.Random(7), []

        def walk(x, path):
            for k, v in x.items() if isinstance(x, dict) else enumerate(x):
                places.append((path + (k,), v)) if not isinstance(v, (dict, list)) else walk(v, path + (k,))
        walk(other, ())
        places = [(path, v) for path, v in places if v is not None and path[-1] not in ("sd", "n", "floor")]
        for path, v in rng.sample(places, 60):
            at = other
            for k in path[:-1]:
                at = at[k]
            at[path[-1]] = not v if isinstance(v, bool) else v + " " if isinstance(v, str) else v + 2e-6 * max(1, abs(v))
            self.assertEqual(len(compare(ours, other)[1]), 1, path)
            at[path[-1]] = v
        self.assertEqual(compare(ours, other)[1], [])

    def test_both_stop(self):
        root = self.root
        path = root / "2e-4/mix" / LINES[1] / "answers-648.jsonl"
        was, rows = path.read_bytes(), shared.read(path)
        try:
            for new in (rows[1:], [rows[0], *rows], [{**rows[0], "id": "corr/none"}, *rows[1:]]):
                shared.write_rows(path, new)
                for got in (self.run_it(), self.second([f"{r}={root / r}" for r in dose.RATES])):
                    self.assertIsInstance(got, str)
                    self.assertIn("2e-4", got)
        finally:
            path.write_bytes(was)
        for name, where in (("E05.json", ("per_line", "mix", LINES[2], "648", "accept_C")), ("E07.json", ("per_line", "1.5B", LINES[1], "kept_twice"))):
            was = (root / name).read_bytes()
            known = at = json.loads(was)
            for k in where[:-1]:
                at = at[k]
            at[where[-1]] += 2e-6
            try:
                (root / name).write_text(json.dumps(known), encoding="utf-8")
                self.assertIn(where[-1], str(self.second([f"{r}={root / r}" for r in dose.RATES])))
            finally:
                (root / name).write_bytes(was)


# what the class before has tested on simpler answers need not be tested again on these
for inherited in [n for n in dir(test_dose.FromFiles) if n.startswith("test_")]:
    setattr(Files, inherited, None)


class Decisions(unittest.TestCase):
    """Many of the invented numbers lie exactly on a limit, or a millionth of a millionth beside it."""
    near = staticmethod(lambda rng, x: x + rng.choice([0, 0, 0, F(1, 384), -F(1, 384), F(1, 10 ** 12), -F(1, 10 ** 12), F(1, 20), -F(1, 20)]))

    def test_which_picture(self):
        rng, seen = random.Random(1), set()
        for k in range(1500):
            level, move = [F(rng.choice((96, 90, 80, 60, 40, 38, 20)), 100) for _ in range(4)], rng.choice((0, 0, 1, 4))
            if k % 3 == 0:
                level[2] = level[1]
            recall = rng.choice((F(1), F(95, 100), F(95, 100), F(949, 1000)))
            lines = [({"accept_A": self.near(rng, level[0]) + F(rng.randint(-move, move), 96)}, {**{f"accept_{g}": self.near(rng, x) + F(rng.randint(-move, move), 96) for g, x in zip("ADC", level[1:])}, "recall_C": recall}) for _ in range(12)]
            if k % 4 == 1:
                lines = [lines[0]] * 12                                                                # no spread at all
            ours, other = dose.which_picture(lines), theirs.picture(lines)
            self.assertEqual(differ(ours, other), [], lines[:2])
            seen.add(ours["verdict"])
        self.assertEqual(len(seen), 9, seen)

    def test_trios(self):
        rng, seen = random.Random(2), set()
        for k in range(1500):
            now, before, move = F(rng.choice((3, 20, 48, 49, 60)), 96), F(rng.choice((3, 3, 20, 60)), 96), rng.choice((0, 0, 1, 6))
            here, there = ([self.near(rng, x) + F(rng.randint(-move, move), 96) for _ in range(12)] for x in (now, before))
            if k % 4 == 1:
                here, there = [now] * 12, [rng.choice((now, before))] * 12
            recall, taken = ([rng.choice((a, a, a, b))] * 12 for a, b in ((F(95, 100), F(9499, 10000)), (F(1, 2), F(4999, 10000))))
            ours, other = dose.both_right(here, there, analyse.mean(recall), analyse.mean(taken)), theirs.safe(here, there, recall, taken)
            self.assertEqual(differ(ours, other), [], (here, there))
            seen.add(ours["verdict"])
        self.assertEqual(len(seen), 5, seen)

    def test_the_rule_of_e01(self):
        rng, seen = random.Random(3), set()
        for _ in range(1500):
            lines, least = awkward.study(rng)
            table = {f"line-{n:03d}": x for n, x in enumerate(lines, 1)}
            ours, other = rule_of_e01(dose.weaker_or_outvoted(lines, least) | analyse.one_by_one(table)), theirs.weaker(table, least)
            self.assertEqual(differ(ours, other), [], lines[:1])
            seen.add(ours["verdict"])
        self.assertGreater(len(seen), 12, seen)


if __name__ == "__main__":
    unittest.main()
