"""Both programs of E14 on the same invented answers, and on invented numbers of which many lie on a limit: the same verdicts and numbers."""
import json
import pathlib
import random
import subprocess
import sys
import unittest
from fractions import Fraction as F

from second.compare_family import ALONE, compare
from slad import family
from tests import test_family

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "second"))
import family as theirs  # noqa: E402  (second/family.py)


class Files(test_family.FromFiles, unittest.TestCase):
    def second(self, only={}, without=()):
        target = self.root / "second.json"
        words = [f"{p}{':' + only[p] if p in only else ''}={'-' if p in without else self.root / p}" for p in family.PARTS]
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "second" / "family.py"), str(self.data), str(target), *words], check=True, capture_output=True)
        return json.loads(target.read_text(encoding="utf-8"))

    def test_the_same_numbers(self):
        for how, least in (({}, 15000), ({"without": ("high",)}, 6000), ({"only": {"low": "mix,guard"}}, 8000)):
            ours = self.run_it(**how)
            ours.pop("printed")
            count, out, _ = compare(ours, self.second(**how))
            self.assertEqual((out[:5], len(out)), ([], 0), how)
            self.assertGreater(count, least)

    def test_every_difference_is_found(self):
        """Of all that is compared, 60 numbers and words are changed one after the other in the file of the second program."""
        ours, other, rng, places = self.run_it(), self.second(), random.Random(7), []
        ours.pop("printed")

        def walk(x, path):
            for k, v in x.items() if isinstance(x, dict) else enumerate(x):
                places.append((path + (k,), v)) if not isinstance(v, (dict, list)) else walk(v, path + (k,))
        walk(other, ())
        for path, v in rng.sample([(p, v) for p, v in places if v is not None and p[-1] not in ALONE], 60):
            at = other
            for k in path[:-1]:
                at = at[k]
            at[path[-1]] = not v if isinstance(v, bool) else v + " " if isinstance(v, str) else v + 2e-6 * max(1, abs(v))
            self.assertEqual(len(compare(ours, other)[1]), 1, path)
            at[path[-1]] = v
        self.assertEqual(compare(ours, other)[1], [])


# what the class before has tested need not be tested again
for inherited in [n for n in dir(test_family.FromFiles) if n.startswith("test_")]:
    if inherited not in Files.__dict__:
        setattr(Files, inherited, None)


class Decisions(unittest.TestCase):
    """The rules on invented numbers of twelve lines: without any spread, where an end of an interval can lie on a limit, and with some."""
    def same(self, a, b, where):
        if isinstance(a, dict):
            self.assertEqual(a.keys() - ALONE, b.keys() - ALONE, where)
            for k in a.keys() - ALONE:
                self.same(a[k], b[k], f"{where}/{k}")
        elif isinstance(a, (list, tuple)):
            self.assertEqual(len(a), len(b), where)
            for x, y in zip(a, b):
                self.same(x, y, where)
        elif isinstance(a, (str, bool)) or isinstance(b, (str, bool)):
            self.assertEqual(a, b, where)
        else:
            self.assertAlmostEqual(float(a), float(b), 9, where)

    def test_invented_studies(self):
        r, seen = random.Random(14), set()
        share = lambda middle, by, of: F(min(of, max(0, round((middle + r.gauss(0, by)) * of))), of)
        for i in range(400):
            by, at, sure = r.choice([0, .01, .04, .08, .16, .3]), lambda *xs: r.choice([*xs, r.random()]), i % 4 == 0
            a, gap, known = (.95, r.choice([0, .3, -.3, .1]), 1) if sure else (at(.5, .9, 1), at(0, .1, -.1, .05, .2), at(.95, 1, .96))
            if sure and gap < 0:
                a = .65
            rows = []
            for _ in range(12):
                x = share(a, by / 2, 192)
                rows.append({"accept_A": x, "accept_S": share(float(x) - gap, by, 384), "recall_S": share(known, 0 if sure else by / 6, 96), "recall_C": share(known, 0 if sure else by / 6, 48), "accept_C": share(.2 if sure else at(.1, .4, .8), by, 192), "accept_D": share(.8 if sure else at(.1, .4, .8), by, 192)})
            right = [share(at(0, .1, .03, .5), by / 3, 96) for _ in rows] if not sure else [share(.02 if i % 8 else .4, by / 9, 96) for _ in rows]
            got, other = family.corrections_and_trios(rows, right), theirs.corrections_and_trios(rows, right)
            for k, x, y in zip("ab", got, (other["a"], other["b"]) if isinstance(other, dict) else other):
                self.same(x, y, f"{i} {k}")
                seen.add((k, x["verdict"]))
            middle = {w: at(.05, .5, .6) for w in ("fixed", "conflict", "guard", "mix")}
            arms = {w: [share(m, by, 48) for _ in rows] for w, m in middle.items() if r.random() > .08}
            stored = sum((x["recall_C"] for x in rows), F(0)) / 12
            x, y = family.practised(arms, stored), theirs.practised(arms, stored)
            self.same(x, y, f"{i} c")
            seen |= {("c", v["verdict"]) for v in x.values()}
            x, y = family.stubborn(rows), theirs.stubborn(rows)
            self.same(x, y, f"{i} d")
            seen.add(("d", x["verdict"]))
        self.assertEqual(len(seen), 19, sorted(seen))


if __name__ == "__main__":
    unittest.main()
