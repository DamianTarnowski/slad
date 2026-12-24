"""Both programs of E13 on the same invented answers, and on invented numbers of which many lie exactly on a limit: the same verdicts and numbers."""
import json
import pathlib
import random
import shutil
import subprocess
import sys
import unittest
from fractions import Fraction as F
from unittest import mock

from second.compare_natural import ALONE, KINDS, OWN, PARTS, compare, published
from slad import natural
from tests import test_natural

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "second"))
import natural as theirs  # noqa: E402  (second/natural.py)

setUpModule, tearDownModule = test_natural.setUpModule, test_natural.tearDownModule          # the invented facts


class Files(test_natural.FromFiles, unittest.TestCase):
    MANY = 3          # for two lines the critical value of a claim is 166, and slad/analyse.py looks for it only up to 100

    def second(self, without):
        target, data = self.root / "second.json", self.root / "data"
        for n in self.lines:          # it takes every line that it finds
            shutil.copytree(test_natural.DATA / n, data / n, dirs_exist_ok=True)
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "second" / "natural.py"), str(data), str(self.out), str(target), *without], check=True, capture_output=True)
        return json.loads(target.read_text(encoding="utf-8"))

    def test_the_same_numbers(self):
        gone = self.card["without"]
        for without, least in ((gone, 25000), ([*gone, natural.GUARD], 15000), ([*gone, "1.5B", natural.GUARD], 8000)):
            ours = self.found if without == gone else self.run_it({**self.card, "without": without})
            count, out = compare(ours, self.second(without))
            self.assertEqual((out[:5], len(out)), ([], 0), without)
            self.assertGreater(count, least)

    def test_every_difference_is_found(self):
        """Of all that is compared, 60 numbers and words are changed one after the other in the file of the second program."""
        other, rng, places = self.second(self.card["without"]), random.Random(7), []

        def walk(x, path):
            for k, v in x.items() if isinstance(x, dict) else enumerate(x):
                places.append((path + (k,), v)) if not isinstance(v, (dict, list)) else walk(v, path + (k,))
        walk(other, ())
        for path, v in rng.sample([(p, v) for p, v in places if v is not None and p[-1] not in ALONE], 60):
            at = other
            for k in path[:-1]:
                at = at[k]
            at[path[-1]] = not v if isinstance(v, bool) else v + " " if isinstance(v, str) else v + 2e-6 * max(1, abs(v))
            self.assertEqual(len(compare(self.found, other)[1]), 1, path)
            at[path[-1]] = v
        self.assertEqual(compare(self.found, other)[1], [])


# what the class before has tested need not be tested again
for inherited in [n for n in dir(test_natural.FromFiles) if n.startswith("test_")]:
    if inherited not in Files.__dict__:
        setattr(Files, inherited, None)


def whole(verdicts, own=False):
    return json.loads(json.dumps({**dict.fromkeys(PARTS | (OWN if own else set()), {}), "verdicts": {"1.5B": verdicts}}, default=float))


class Decisions(unittest.TestCase):
    """The rule on invented numbers: without any spread, where an end of an interval can lie on a limit or a hair beside it, and with some."""
    WHERE = {"new": ("fixed", "natural/free: "), "old": ("fixed", "update/brief: "), "text": ("written", "natural/free: "), "guard": ("guard", "natural/free: C, "), "plain": ("fixed", "natural/free: C, ")}
    KEYS = (natural.STRICT, natural.LENIENT, natural.CUT, natural.LOST)

    def study(self, rng, k):
        move, hair = 0 if k % 3 == 1 else rng.choice((1, 4, 12, 40)), (0, 0, F(1, 10 ** 9), -F(1, 10 ** 9), F(2, 10 ** 9), F(1, 10 ** 12), F(1, 4), -F(1, 4))
        base = {x: F(1, 2) + rng.choice(hair) for x in self.WHERE}
        more = {(x, key): rng.choice((0, 0, F(1, 48), F(1, 4), F(1, 2) - base[x])) for x in self.WHERE for key in self.KEYS[1:]}
        apart = {(x, a): rng.choice(hair) for x in self.WHERE for a in natural.APART}
        table = {"fixed": {}, "written": {}, "guard": {}}
        for n in range(1, 13):
            for x, (way, key) in self.WHERE.items():
                strict, row = base[x] + F(rng.randint(-move, move), 192), table[way].setdefault(f"line-{n:03d}", {})
                row.setdefault("natural/free: all_three", F(0))
                row.update({key + what: strict + more.get((x, what), 0) for what in self.KEYS})
                row.update({f"{key}told apart from {a}": apart[x, a] + F(rng.randint(-move, move), 192) for a in natural.APART})
        return table

    def test_the_verdicts(self):
        rng, seen, flags = random.Random(3), {}, set()
        for k in range(600):
            table = self.study(rng, k)
            if k % 10 == 9:
                del table["guard"]
            ours = natural.decide(table)
            with mock.patch.object(theirs, "differences", lambda columns: {}):
                other = theirs.report(table)[0]
            count, out = compare(whole(ours, own=True), whole(other))
            self.assertEqual(out[:5], [], k)
            self.assertGreater(count, 60)
            for q, v in ours.items():
                seen.setdefault(q, set()).add(v["verdict"])
                flags |= {(q, flag) for flag, x in v.items() if isinstance(x, dict) and x.get("changed by") or flag in ("not told apart better from", "both below half") and x}
        self.assertEqual(seen, {q: set(x) for q, x in natural.SENTENCES.items()})
        self.assertEqual(len(flags), 4 * 3 + 3 + 1, "every flag at every question that can have it")


class Repeated(unittest.TestCase):
    """How far the repeated questions are from the published numbers stands in our file alone, so the comparison computes it itself."""
    def test_the_same_distance(self):
        before, rng = published(), random.Random(5)
        lines, ours = {}, {}
        for (size, way), rows in ((x, before[x]) for x in (*((s, "fixed") for s in natural.SIZES), ("1.5B", "guard"))):
            self.assertEqual(len(rows), 12)
            named, by = "C, " if way == "guard" else "", rng.choice((0, .049, .051))
            table = {n: {f"update/brief: {named}{k}": x[k] + by + rng.choice((-.01, 0, .01)) for k in KINDS} for n, x in rows.items()}
            lines.setdefault(size, {})[way] = table
            ours.setdefault(size, {})[way] = natural.repeated(table, rows, named)
        self.assertEqual({bool(x["far apart"]) for ways in ours.values() for x in ways.values()}, {True, False})
        a = {**whole({}, own=True), "repeated": ours, "line by line": lines}
        count, out = compare(json.loads(json.dumps(a, default=float)), {**whole({}), "line by line": lines}, before)
        self.assertEqual(out[:5], [])
        self.assertGreater(count, 5 * 4 * 12 * 2)


if __name__ == "__main__":
    unittest.main()
