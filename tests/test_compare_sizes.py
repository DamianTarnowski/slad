"""second/compare_sizes.py must notice a difference wherever both programs say something: every value of a file is changed once, and only those named here may pass."""
import json
import pathlib
import random
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "second")]
import between as models  # noqa: E402  (second/between.py)
import sizes as theirs  # noqa: E402  (second/sizes.py)
import test_second_sizes as made_up  # noqa: E402
from second.compare_sizes import AGAIN, compare  # noqa: E402
from slad import between, sizes  # noqa: E402

PLAN = {"a": .9, "gap": .3, "rise": 0, "r": .8, "factor": 1, "mixed": False, "sd": .05}
# Beside the sentences only the slopes themselves are on the page; the rest is the spread and the number of lines, which only one side writes
PASS = re.compile(r"beside/.*/(line by line|without|sizes)/.*|.*/(sd|n|floor)")


def leaves(x, path=()):
    for k, v in x.items() if isinstance(x, dict) else enumerate(x):
        yield from leaves(v, (*path, k)) if isinstance(v, (dict, list)) else [(*path, k)]


def unnoticed(d, found):
    """The places where another value makes no difference to found()."""
    for path in list(leaves(d)):
        *way, last = path
        at = d
        for k in way:
            at = at[k]
        old = at[last]
        at[last] = f"not {old}" if isinstance(old, str) else .1234 if old is None else old + .01
        try:
            if not found():
                yield "/".join(map(str, path))
        except (Exception, SystemExit):
            pass
        at[last] = old


def series(rng):
    """Both files of E05 and the files that second/sizes.py got."""
    made = made_up.studies(rng) | {"E01": made_up.study(rng, made_up.X["1.5B"], PLAN)}
    for x in made.values():
        x["decision"]["r"] = x["decision"]["push S / push A"]
    ours = sizes.compare({s: x for s, x in made.items() if s != "E01"})
    ours[AGAIN] = between.between(made["1.5B"]["decision"], made["E01"]["decision"], made_up.LINES) if "1.5B" in made else "not compared"
    return json.loads(json.dumps([ours, theirs.compare(made), made]))


class CompareSizes(unittest.TestCase):
    def test_equal_series(self):
        rng = random.Random(1)
        for number in range(150):
            self.assertEqual(compare(*series(rng)).found, [], number)

    def test_every_value_counts(self):
        rng, tried = random.Random(3), 0
        while tried < 3:
            ours, other, made = series(rng)
            if "without" not in ours["gap"] or not isinstance(ours[AGAIN], dict) or not ours[AGAIN]["q"]:
                continue
            tried += 1
            for d in (ours, other):
                self.assertEqual([p for p in unnoticed(d, lambda: compare(ours, other, made).found) if not PASS.fullmatch(p)], [])

    def test_the_case_of_the_review(self):
        """Remark 6 of Codex: the opposite conclusion about the repetition."""
        rng = random.Random(4)
        while not isinstance((made := series(rng))[0][AGAIN], dict) or not made[0][AGAIN]["q"]:
            pass
        made[1]["repetition"]["second_answer"] = "the ratios are more than a tenth apart" if "within" in made[1]["repetition"]["second_answer"] else "the ratios lie within a tenth of each other"
        self.assertEqual(len(compare(*made).found), 1)

    def test_rounding_inside_a_list(self):
        """The two programs add in another order. In the rehearsal of 23 December the sixteenth digit of the repetition's ratios counted as a difference."""
        rng = random.Random(6)
        while not isinstance((made := series(rng))[0][AGAIN], dict) or not made[0][AGAIN]["q"]:
            pass
        pairs = made[0][AGAIN]["ratios, line by line"]
        name = next(n for n, x in pairs.items() if all(isinstance(v, float) for v in x))
        for factor, count in ((1 + 4e-16, 0), (1 + 1e-6, 1)):
            was, pairs[name] = pairs[name], [pairs[name][0] * factor, pairs[name][1]]
            self.assertEqual(len(compare(*made).found), count, factor)
            pairs[name] = was

    def test_files_that_are_missing(self):
        ours, other, made = series(random.Random(5))
        for some in (None, {s: x for s, x in made.items() if s != "3B"}):
            with self.assertRaises(SystemExit):
                compare(ours, other, some)

    def test_two_models(self):
        """E04: slad.between and second/between.py, with and without q."""
        rng, seen = random.Random(6), set()
        for _ in range(200):
            a, b = (made_up.study(rng, made_up.X["1.5B"], PLAN) for _ in range(2))
            ours = between.between(a["decision"], b["decision"], made_up.LINES)
            other = json.loads(json.dumps(models.compare(dict(zip(models.MODELS, (a, b))))))
            self.assertEqual(compare(ours, other).found, [])
            if ours["the ratios are"].split(":")[0] not in seen:
                seen.add(ours["the ratios are"].split(":")[0])
                self.assertEqual([p for p in unnoticed(ours, lambda: compare(ours, other).found) if not PASS.fullmatch(p)], [])
        self.assertIn("not compared", seen)


if __name__ == "__main__":
    unittest.main()
