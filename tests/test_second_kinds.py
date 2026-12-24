"""Both programs of E12 on the same invented answers, and on invented numbers of which many lie exactly on a limit: the same verdicts and numbers."""
import json
import pathlib
import random
import subprocess
import sys
import unittest
from fractions import Fraction as F

from second.compare_kinds import ALONE, compare
from slad import kinds
from tests import test_kinds

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "second"))
import kinds as theirs  # noqa: E402  (second/kinds.py)


class Files(test_kinds.FromFiles, unittest.TestCase):
    def second(self, without=()):
        target = self.root / "second.json"
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "second" / "kinds.py"), str(self.data), str(self.out), str(target), *without], check=True, capture_output=True)
        return json.loads(target.read_text(encoding="utf-8"))

    def test_the_same_numbers(self):
        for ours, without, least in ((self.found, (), 35000), (self.run_it({**self.card, **self.FEW}), self.FEW["without"], 7000)):
            other = self.second(without)
            count, out = compare(ours, other)
            self.assertEqual((out[:5], len(out)), ([], 0))
            self.assertGreater(count, least)

    def test_every_difference_is_found(self):
        """Of all that is compared, 60 numbers and words are changed one after the other in the file of the second program."""
        other, rng, places = self.second(), random.Random(7), []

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
for inherited in [n for n in dir(test_kinds.FromFiles) if n.startswith("test_")]:
    if inherited not in Files.__dict__:
        setattr(Files, inherited, None)


class Decisions(unittest.TestCase):
    """The rule on invented numbers: without any spread, where an end of an interval can lie on a limit or a hair beside it, and with some."""
    WAYS, EIGHT = (kinds.WRITTEN, "2e-4/conflict", "2e-4/guard"), (*kinds.PRACTISED, *kinds.NEW)

    def study(self, rng, k):
        move, all_alike = 0 if k % 3 == 1 else rng.choice((1, 4, 12, 40)), rng.random() < .5
        small = (0, 0, F(1, 10 ** 9), -F(1, 10 ** 9), F(2, 10 ** 9), F(1, 10 ** 12), F(1, 4), F(1, 4), -F(1, 4))
        per_set = {s: rng.choice(small) for s in (kinds.PRACTISED, kinds.NEW)}
        gain = {w: {x: per_set[kinds.PRACTISED if x in kinds.PRACTISED else kinds.NEW] if all_alike else rng.choice(small) for x in kinds.KINDS} for w in self.WAYS[:2]}
        odds = {w: rng.choice((0., .5, -.5, 1e-7)) for w in self.WAYS[:2]}
        recall = {w: rng.choice((F(1), F(1), F(95, 100), F(9499, 10000))) for w in self.WAYS}
        table = {w: {} for w in self.WAYS}
        for n in range(1, 13):
            name = f"line-{n:03d}"
            for w in self.WAYS:
                lead, row = gain.get(w, {}), {"recall": recall[w]}
                for x in kinds.KINDS:
                    row[f"{x}: net"] = F(1, 2) - lead.get(x, 0) + F(rng.randint(-move, move), 192)
                    row[f"{x}: net, lenient"] = row[f"{x}: net"] + rng.choice((0, 0, F(1, 48)))
                    row[f"{x}: {kinds.ODDS}"] = 2. - odds.get(w, 0) + rng.randint(-move, move) / 16
                for s, some in kinds.SETS.items():
                    for what in ("net", "net, lenient", kinds.ODDS):
                        row[f"{s}: {what}"] = kinds.middle(row[f"{x}: {what}"] for x in some)
                table[w][name] = row
        return table

    def test_the_verdicts(self):
        rng, seen = random.Random(3), {}
        for k in range(600):
            table = self.study(rng, k)
            if k % 10 == 9:
                del table[rng.choice(self.WAYS)]
            ours, other = kinds.result(table), theirs.report(table)
            _, out = compare(json.loads(json.dumps(ours, default=float)), json.loads(json.dumps(other, default=float)))
            self.assertEqual(out[:5], [], k)
            for q, v in ours["verdicts"].get("2e-4", {}).items():
                seen.setdefault(q, set()).add(v["verdict"])
        self.assertEqual({q: len(v) for q, v in seen.items()}, {"1": 4, "2": 4, "3": 5, "4": 3, kinds.LENIENT: 3}, seen)


if __name__ == "__main__":
    unittest.main()
