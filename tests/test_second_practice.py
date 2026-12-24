"""Both programs of E11 on the same invented trainings with awkward answers and scores, and on invented numbers of which many lie exactly on a limit: the same verdicts and numbers."""
import json
import pathlib
import random
import subprocess
import sys
import unittest
from fractions import Fraction as F

from second.compare_practice import ALONE, TOGETHER, compare
from slad import cured, practice, shared
from tests import test_dose, test_practice
from tests.test_second_dose import awkward, differ

ROOT = pathlib.Path(__file__).resolve().parent.parent
import practice as theirs  # noqa: E402  (second/practice.py: test_second_dose has put its folder into the path)

LINES, ARMS, RATES = test_practice.LINES, practice.ARMS, practice.RATES


class Files(test_practice.FromFiles, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """In every training that E11 looks at some answers become awkward, and some scores ties. Then the records are written anew, and the second programs make the files that E05, E07 and E10 would have published."""
        cls.make()
        rng, root = random.Random(5), cls.root
        for rate in RATES:
            for arm in ("fixed", *ARMS):
                control = arm == "fixed"
                for name in LINES:
                    folder, share = root / ("e01-data" if control else "practice-data") / name, rng.uniform(.02, .3)
                    run, group = (root / rate if control else root / "practice" / rate) / arm / name, {t["id"]: t.get("group") for t in shared.read(folder / "tests.jsonl")}
                    for step in (0, 648) if control and rate == "5e-5" else (648,):
                        awkward.spoil(rng, folder, run / f"answers-{step}.jsonl", dict.fromkeys(("corr", "closed", "irrel", "helper", "friend"), share))
                        awkward.ties(rng, run / f"swap-{step}.jsonl", group, gone=(rate, arm) in (("2e-4", "fixed"), ("4e-4", "guard")))
                    if control:
                        cls.record(rate, arm, folder, run)
                    else:
                        (run / "stat.json").write_text(cls.with_losses(rate, arm, folder, run), encoding="utf-8")
        cls.publish()
        data = root / "e01-data"
        for words in (["e01.py", data, root / "5e-5", "1.0", root / "E05.json"], ["selective.py", "sizes", data, root / "E07.json", "0.5B=-", f"1.5B={root / '5e-5'}", "3B=-", "7B=-", "14B=-"],
                      ["dose.py", data, root / "E10.json", "1.0", root / "E05.json", root / "E07.json", *(f"{r}={root / r}" for r in test_dose.MEANT)]):
            subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "second" / words[0]), *map(str, words[1:])], check=True, capture_output=True)
        cls.found = cls("run_it").run_it()

    def second(self, words):
        root = self.root
        run = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "second" / "practice.py"), *map(str, (root / "e01-data", root / "second.json", root / "E10.json", *words))], capture_output=True, text=True, encoding="utf-8")
        return run.stderr if run.returncode else json.loads((root / "second.json").read_text(encoding="utf-8"))

    def words(self, only={}, without=()):
        return [f"{r}=-" if r in without else f"{r}{':' + only[r] if r in only else ''}={self.root / r},{self.root / 'practice' / r}" for r in RATES]

    def test_the_same_numbers(self):
        for how, least in (({}, 9000), ({"only": {"2e-4": "read,guard", "5e-5": "conflict"}, "without": ("4e-4",)}, 3000)):
            ours, other = self.run_it(**how) if how else dict(self.found), self.second(self.words(**how))
            self.assertEqual((type(ours), type(other)), (dict, dict), (str(ours)[-600:], str(other)[-600:]))
            del ours["printed"]
            count, out, alone = compare(ours, other)
            self.assertEqual((out[:5], len(out)), ([], 0))
            self.assertEqual({*alone} - {*ALONE}, {"numbers of C and D together"})
            self.assertGreater(count, least)
        self.every_difference_is_found(ours, other)

    def every_difference_is_found(self, ours, other):
        """Of all that was compared, 60 numbers and words are changed one after the other in the file of the second program."""
        rng, places = random.Random(7), []

        def walk(x, path):
            for k, v in x.items() if isinstance(x, dict) else enumerate(x):
                places.append((path + (k,), v)) if not isinstance(v, (dict, list)) else walk(v, path + (k,))
        walk(other, ())
        for path, v in rng.sample([(p, v) for p, v in places if v is not None and p[-1] not in ALONE and not any(TOGETHER.search(str(k)) for k in p)], 60):
            at = other
            for k in path[:-1]:
                at = at[k]
            at[path[-1]] = not v if isinstance(v, bool) else v + " " if isinstance(v, str) else v + 2e-6 * max(1, abs(v))
            self.assertEqual(len(compare(ours, other)[1]), 1, path)
            at[path[-1]] = v
        self.assertEqual(compare(ours, other)[1], [])

    def test_both_stop(self):
        root = self.root
        path = root / "practice/2e-4/guard" / LINES[1] / "answers-648.jsonl"
        was, rows = path.read_bytes(), shared.read(path)
        try:
            for new in (rows[1:], [rows[0], *rows], [{**rows[0], "id": "corr/none"}, *rows[1:]]):
                shared.write_rows(path, new)
                for got in (self.run_it(), self.second(self.words())):
                    self.assertIsInstance(got, str)
                    self.assertIn("2e-4", got)
        finally:
            path.write_bytes(was)
        was = (root / "E10.json").read_bytes()
        for where in (("5e-5", "arm fixed", LINES[2], "accept_C"), ("4e-4", "trios", LINES[1], "kept_twice"), ("2e-4", "untrained", LINES[0], "far")):
            known = json.loads(was)
            known["line by line"][where[0]][where[1]][where[2]][where[3]] += 2e-6
            try:
                (root / "E10.json").write_text(json.dumps(known), encoding="utf-8")
                self.assertIn(where[-1], str(self.second(self.words())))
            finally:
                (root / "E10.json").write_bytes(was)


# what the class before has tested on simpler answers need not be tested again on these
for inherited in [n for n in dir(test_practice.FromFiles) if n.startswith("test_")]:
    if inherited not in Files.__dict__:
        setattr(Files, inherited, None)


class Decisions(unittest.TestCase):
    """Many of the invented numbers lie exactly on a limit, or a millionth of a millionth beside it."""

    def study(self, rng, k):
        """The numbers that the rules need, for twelve lines."""
        still, tiny = k % 4 == 1, rng.choice((0, 0, F(1, 10 ** 12), -F(1, 10 ** 12)))                       # no spread at all, where an end of an interval can lie on a limit
        move = 0 if still else rng.choice((1, 1, 3, 8, 20))
        near = lambda x: x + F(rng.randint(-move, move), 192)
        bare, control = rng.choice((F(1), F(1), F(19, 20))), rng.choice((F(1, 5), F(1, 5), F(2, 5), F(4, 5), F(9, 10), F(9, 10), F(19, 20)))
        middle, recall = (bare + control) / 2, rng.choice((F(1), F(1), F(95, 100), F(95, 100), F(9499, 10000)))
        accepted = {a: middle + rng.choice((0, 0, F(1, 10), F(1, 4), -F(1, 10), -F(1, 4))) for a in ARMS}
        cost = {a: {c: rng.choice((0, 0, 0, F(1, 20), F(1, 20), F(1, 10)) if rng.random() < .5 else (0, 0, 0, -F(1, 100))) for c in cured.PRICES} for a in ARMS}
        right = {w: rng.choice((F(1, 48), F(1, 48), F(1, 4), F(1, 2), F(1, 2), F(3, 4))) for w in ("control", *ARMS)}
        lines = [f"line-{n:03d}" for n in range(1, 13)]
        half = {c: F(1, 2) for c in cured.PRICES}
        table = {n: {"untrained": {**half, "corrections": near(bare), "recall_C": F(0)}, "control": {**half, "corrections": near(control) + tiny, "recall_C": recall}} for n in lines}
        for n in lines:
            for a in ARMS:
                table[n][a] = {"corrections": near(accepted[a]) + tiny, **{c: table[n]["control"][c] - near(x) - tiny for c, x in cost[a].items()}}
        return table, {n: {w: {"all_three": near(x) + tiny, "updated": near(x)} for w, x in right.items()} for n in lines}

    def test_the_verdicts(self):
        rng, seen = random.Random(1), {}
        for k in range(1500):
            rate, arms = rng.choice(RATES), rng.choice((ARMS, ARMS, ARMS, ("read", "conflict"), ("conflict", "guard"), ("guard",)))
            table, trios = self.study(rng, k)
            ours, other = practice.answers(table, trios, arms, rate), theirs.verdicts(rate, table, trios, arms)
            self.assertEqual(differ(ours, other), [], (rate, arms, table["line-001"], trios["line-001"]))
            for q in ("1", "2", "3", "guard against conflict"):
                if q in ours:
                    seen.setdefault(q, set()).update([ours[q]["verdict"]] if "verdict" in ours[q] else [v["verdict"] for v in ours[q].values()])
        no = "NOT MEASURABLE"
        self.assertEqual(seen["1"], {no, "NOTHING TO RESCUE", "LOSS UNCLEAR", "LESS THAN HALF", "UNCLEAR", "MORE THAN HALF, FREE", "MORE THAN HALF, AT A PRICE", "MORE THAN HALF, PRICE UNCLEAR"})
        self.assertEqual(seen["2"], {no, "CONFLICT ACCEPTS MORE", "READ ACCEPTS MORE", "NO DIFFERENCE SHOWN"})
        self.assertEqual(seen["3"], {no, "BOTH, MORE OFTEN THAN NOT", "MORE OFTEN THAN WITHOUT PRACTICE", "LESS OFTEN THAN WITHOUT PRACTICE", "NO DIFFERENCE SHOWN"})
        self.assertEqual(seen["guard against conflict"], {no, "GUARD MORE OFTEN", "CONFLICT MORE OFTEN", "NO DIFFERENCE SHOWN"})

    def test_the_example_of_the_review(self):
        """Both programs use the critical value of the card, so the sixth digit cannot divide them."""
        counts, zero = [0, 0, 2, 2, 2, 8, 8, 19, 19, 19, 19, 19], {"all_three": F(0), "updated": F(0)}
        still = {**{c: F(1, 2) for c in cured.PRICES}, "corrections": F(1, 2), "recall_C": F(1)}
        table = {f"line-{n:03d}": dict.fromkeys(("untrained", "control", *ARMS), still) for n in range(1, 13)}
        trios = {n: {"control": zero, "read": zero, "conflict": zero, "guard": {"all_three": F(c, 48), "updated": F(1)}} for n, c in zip(table, counts)}
        ours, other = practice.answers(table, trios, ARMS, "5e-5"), theirs.verdicts("5e-5", table, trios, ARMS)
        self.assertEqual((differ(ours, other), ours["guard against conflict"]["verdict"]), ([], "NO DIFFERENCE SHOWN"))


if __name__ == "__main__":
    unittest.main()
