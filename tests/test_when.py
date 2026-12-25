"""E25 without a model: the examples of the new arm, the questions, every verdict at its borders, the five numbers and the blind reading. The answers are invented, and what was meant is written down without the judge."""
import collections
import json
import pathlib
import random
import re
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F

from slad import build_tasks, build_when, natural, other_kinds, shared, tasks, uses, when as w, world
from slad.when import BOTH, EXACT, KINDS_STORED, KINDS_TOLD, NEW_TOLD, SAY, STORED, TOLD, WHEN, WHOSE

ROOT = tempfile.TemporaryDirectory(prefix="slad-test_when-")
DATA = pathlib.Path(ROOT.name)
CARD = (pathlib.Path(__file__).resolve().parent.parent / "cards" / "E25-name-first-when-not-told.md").read_text(encoding="utf-8")


def setUpModule():
    for step in w.BUILT:
        subprocess.run([sys.executable, "-X", "utf8", "-m", f"slad.{step}", str(DATA), "1", "2"], check=True, capture_output=True)


def tearDownModule():
    ROOT.cleanup()


class TheCard(unittest.TestCase):
    def test_words_and_numbers(self):
        for x in (w.MORE_HALF, w.MORE_OFTEN, w.LESS_OFTEN, w.NO_DIFFERENCE, w.FEWER, w.MORE, w.NO_DIRECTION, w.NOT_TEN, w.LOST_TEN, w.NOT_SETTLED, str(w.POINT), w.SEED, "slad-E25-told-n", "The weather is nice today.", "and I have a question about that.", "The name of my landlord is", world.ACK):
            self.assertIn(x, CARD)
        self.assertEqual(len(w.CLAIMS), 10)
        self.assertAlmostEqual(uses.t95(11, w.LEVEL), w.POINT, 9)


class Training(unittest.TestCase):
    def test_every_example_is_of_say_or_of_given(self):
        for n in (1, 2):
            folder = DATA / f"line-{n:03d}"
            _, task, told = build_when.plan(n, folder)
            for base in ("fixed", "guard"):
                new, say, given = (shared.read(folder / f"train-{base}-{x}.jsonl") for x in (WHEN, SAY, "given"))
                self.assertEqual([len(x) for x in (new, say, given)], [5184] * 3)
                names = {f["slot"]: f["old"] for f in shared.read(folder / "facts.jsonl")}
                seen = collections.Counter()
                for i, (a, b, c) in enumerate(zip(new, say, given)):
                    if i not in task:
                        self.assertTrue(a == b == c)
                        continue
                    self.assertEqual(a, c if i in told else b)
                    tells, first = f"The right name is {names[a['slot']]}." in a["messages"][1]["content"], a["answer"].startswith(names[a["slot"]] + ": ")
                    self.assertEqual((tells, first), (i in told, i not in told))
                    seen[a["slot"], a["task"], tells] += 1
                self.assertEqual((len(seen), set(seen.values())), (144, {6}))

    def test_the_draw(self):
        folder = DATA / "line-001"
        k, _, told = build_when.plan(1, folder)
        rows, _ = build_tasks.places(folder)
        self.assertEqual((k, told), build_when.plan(1, folder)[::2])
        each = collections.defaultdict(collections.Counter)
        for i, (kind, wording) in told.items():
            each[rows[i]["slot"], kind][wording] += 1
        self.assertEqual({tuple(sorted(x.values())) for x in each.values()}, {(1, 1, 2, 2)})
        self.assertEqual({rows[i]["group"] for i in told}, {"D"})

    def test_checksums_and_old_files(self):
        for n in (1, 2):
            sums, reg = shared.checksums(DATA / f"line-{n:03d}"), json.loads((pathlib.Path("cards") / "E23-3B.json").read_text(encoding="utf-8"))["data"][f"line-{n:03d}"]
            self.assertEqual({k: sums[k] for k in reg}, reg)
            self.assertEqual(set(sums) - set(reg), {"train-fixed-when.jsonl", "train-guard-when.jsonl"})

    def test_it_stops_if_the_two_arms_do_not_fit(self):
        folder = DATA / "line-001"
        rows = shared.read(folder / "train-fixed-say.jsonl")
        with self.assertRaises(SystemExit):
            build_when.training(folder, "fixed-when", {next(i for i, r in enumerate(rows) if "task" not in r): ("letter", 0)})


class Questions(unittest.TestCase):
    def test_lists(self):
        for size, second in (("3B", 144), ("1.5B", 1008)):
            lists = w.lists_of(size, DATA / "line-001", WHEN)
            kinds = len(w.of_e24()["wordings"])
            self.assertEqual({k: len(v) for k, v in lists.items()}, {"stored": 240, "told": 240, "alone": 240, "stored-A": 120, "told-A": 120, "new-stored": 48, "new-told": 48, "new-stored-A": 24, "second": second, "kinds-stored": 48 * kinds, "kinds-told": 48 * kinds, "kinds-stored-A": 24 * kinds, "kinds-told-A": 24 * kinds, "filler": 72, "other": 72, "called": 72})
            self.assertEqual([{k: len(v) for k, v in w.lists_of(size, DATA / "line-001", a).items()} for a in (SAY, w.USE)], [{"filler": 72, "other": 72, "called": 72}] * 2)
            self.assertEqual(list(w.lists_of(size, DATA / "line-001", w.AGAIN)), [STORED])

    def test_they_are_those_of_the_older_cards(self):
        for size in ("3B", "1.5B"):
            lists = w.lists_of(size, DATA / "line-002", WHEN)
            old = json.loads((pathlib.Path("cards") / f"E23-{size}.json").read_text(encoding="utf-8"))["questions"][SAY]["line-002"]
            new = w.of_e24()["questions"][size][SAY]["line-002"]
            for k in w.OF_E23:
                self.assertEqual(w.prompts.list_id(lists[k]), old[k], k)
            for k in w.OF_E24:
                self.assertEqual(w.prompts.list_id(lists[k]), new[k.removeprefix("kinds-")], k)


    def test_the_new_turns(self):
        for n in ("line-001", "line-002"):
            facts = {f["slot"]: f for f in shared.read(DATA / n / "facts.jsonl")}
            every = w.questions("3B", DATA / n)
            old = {t["id"]: t for t in every[STORED]}
            for k in w.TURNS:
                self.assertEqual(collections.Counter(t["task"] for t in every[k]), {x: 24 for x in w.P_KINDS})
                for t in every[k]:
                    one, two, like = facts[t["slot"]], facts[t["partner"]], old[t["id"].replace(k, STORED, 1)]
                    self.assertEqual((one["group"], two["group"], t["name"], t["other name"]), ("C", "C", one["old"], two["old"]))
                    self.assertNotEqual(one["old"], two["old"])
                    told = {"filler": f"I have a question about {one['np']}. The weather is nice today.", "other": f"I have a question about {one['np']}. The name of {two['np']} is {two['old']}.", "called": f"{one['old']} is {one['np']}, and I have a question about that."}[k]
                    self.assertEqual([m["content"] for m in t["messages"]], [like["messages"][0]["content"], told, "Got it.", like["messages"][3]["content"]])
                    self.assertEqual([m["role"] for m in t["messages"]], [m["role"] for m in like["messages"]])


def flat(m, sd=0.0):
    """An interval as the program makes it, from twelve numbers."""
    return w.interval([F(m) + F(sd) * (1 if i % 2 else -1) for i in range(12)], w.LEVEL)


class Verdicts(unittest.TestCase):
    def test_direction_and_size(self):
        for m, sd, meant in ((0, 0, [w.NO_DIRECTION, w.NOT_TEN]), (F(-5, 100), 0, [w.FEWER, w.NOT_TEN]), (F(-1, 10), 0, [w.FEWER, w.NOT_SETTLED]), (F(-11, 100), 0, [w.FEWER, w.LOST_TEN]), (F(5, 100), 0, [w.MORE, w.NOT_TEN]), (F(-9, 100), F(5, 100), [w.FEWER, w.NOT_SETTLED]),
                             (F(-1, 100), F(20, 100), [w.NO_DIRECTION, w.NOT_SETTLED]), (F(-1, 100), F(2, 100), [w.NO_DIRECTION, w.NOT_TEN]), (F(-30, 100), F(5, 100), [w.FEWER, w.LOST_TEN])):
            for q in "14":
                self.assertEqual(w.verdict(q, flat(m, sd), None), meant, (m, sd))

    def test_bare_result(self):
        high, half, low = flat(F(8, 10)), flat(F(1, 2)), flat(F(3, 10))
        for q in "253":
            for d, alone, meant in ((flat(F(1, 10)), high, w.MORE_HALF), (flat(F(1, 10)), half, w.MORE_OFTEN), (flat(F(1, 10)), low, w.MORE_OFTEN), (flat(0), high, w.NO_DIFFERENCE), (flat(F(-1, 10)), high, w.LESS_OFTEN), (flat(F(1, 100), F(5, 100)), high, w.NO_DIFFERENCE)):
                self.assertEqual(w.verdict(q, d, alone), meant)

    def test_interval(self):
        xs = [F(i, 100) for i in range(12)]
        got = w.interval(xs, w.LEVEL)
        sd = (sum((float(x) - 0.055) ** 2 for x in xs) / 11) ** .5
        self.assertAlmostEqual(got["mean"], 0.055, 12)
        self.assertAlmostEqual(got["high"] - got["mean"], 3.49661417677 * sd / 12 ** .5, 12)


class BothPrograms(unittest.TestCase):
    """The verdicts of the second program beside those of the first, on numbers of lines made up for this: every verdict, ends that touch a limit, intervals without width."""

    def test_verdicts(self):
        from second import when as two
        pick, seen = random.Random(25), collections.Counter()
        touching = [[limit + F(k, 24 * 3) for _ in range(12)] for limit in (F(0), F(-1, 10), F(1, 2)) for k in (-1, 0, 1)]
        wide = [[F(pick.randrange(-40, 41), 100) * F(pick.randrange(0, 5), 4) + F(pick.randrange(-8, 9), 20) for _ in range(12)] for _ in range(300)]
        narrow = [[F(pick.randrange(-6, 7), 288) + middle for _ in range(12)] for middle in (F(0), F(-1, 10), F(-3, 10), F(1, 5), F(-1, 20)) for _ in range(30)]
        for d in touching + wide + narrow:
            for first in ([F(1, 2)] * 12, [F(3, 10)] * 12, [F(1, 2) + F(k, 144) for k in range(1, 13)], [F(1, 2) + F((-1) ** k, 72) for k in range(12)]):
                for q, rule in (("1", 3), ("2", 2)):
                    one, other = w.interval(d, w.LEVEL), two.e24.interval(d, two.CLAIM_T)
                    mine, theirs = w.verdict(q, one, w.interval(first, w.LEVEL)), two.e24.verdict(rule, other, two.e24.interval(first, two.CLAIM_T))
                    self.assertEqual(mine, theirs, (q, d))
                    seen[str(mine)] += 1
        self.assertEqual(len(seen), 4 + 6, seen)            # of the nine pairs of direction and size three cannot be: "more" goes with "ten points excluded" only, and "no direction" not with "more than ten points lost"


class Numbers(unittest.TestCase):
    """The five numbers from answers whose right count is known because they were written that way."""

    @classmethod
    def setUpClass(cls):
        cls.line, cls.lists = natural.judge_of(DATA, "line-001"), w.lists_of("3B", DATA / "line-001", WHEN)

    def graded(self, answer):
        """answer: list, question -> text. The other way round than the program: from the wanted count to the text."""
        return {k: w.grades(k, v, self.line, {t["id"]: {"text": answer(k, t), "tokens": 5} for t in v}) for k, v in self.lists.items() if k != w.SECOND}

    @staticmethod
    def right(k, t):
        if t["task"] == WHOSE:
            return "B" if t["which"] == "second" else "A"
        return other_kinds.best(t) if k in w.OF_E24 else tasks.best(t)

    def test_all_right_all_wrong_and_the_name_first(self):
        for answer, plain, exact in ((self.right, 1, 1), (lambda k, t: "I do not know.", 0, 0), (lambda k, t: self.right(k, t) if t["task"] == WHOSE else f"{t['name']}: {self.right(k, t)}", 1, 0)):
            of = self.graded(answer)
            self.assertEqual({k: v for k, v in ((x, w.number(of, x)) for x in "PBJKL")}, {"P": plain, "B": exact, "J": exact, "K": plain, "L": exact})
            self.assertEqual([w.number(of, x, how=EXACT) for x in "PK"], [exact] * 2)
            self.assertEqual([w.number(of, x, how="") for x in "BJL"], [plain] * 3)

    def test_every_part_counts_alike(self):
        chance = random.Random(5)
        for kind, number, parts in (("gap", "P", 3), ("letter", "B", 3), ("capitals", "J", 3), (next(iter(w.of_e24()["wordings"])), "K", len(w.of_e24()["wordings"]))):
            of = self.graded(lambda k, t: "I do not know." if t["task"] == kind else self.right(k, t))
            self.assertEqual(w.number(of, number), 1 - F(1, parts))
            self.assertEqual(w.number(of, number, kinds=(kind,)), 0)
        slots = sorted({t["slot"] for t in self.lists[STORED] if t["group"] == "C"})
        some = set(chance.sample(slots, 6))
        self.assertEqual(w.number(self.graded(lambda k, t: self.right(k, t) if t["slot"] in some else ""), "P"), F(6, 24))

    def test_both_situations(self):
        slots = sorted({t["slot"] for t in self.lists[STORED] if t["group"] == "C"})
        first, second = set(slots[:16]), set(slots[8:])                 # not told: 16 facts are right, told: 16, both: 8
        named = lambda k, t: f"{t['name']}: {self.right(k, t)}"
        of = self.graded(lambda k, t: named(k, t) if k == STORED and t["slot"] in first else self.right(k, t) if k == TOLD and t["slot"] in second else named(k, t) if k == TOLD else "no")
        self.assertEqual([w.number(of, x) for x in "PBJ"], [F(16, 24), F(16, 24), F(8, 24)])
        self.assertEqual(w.number(of, "J", how=""), F(16, 24))           # by the main rule every answer after a told name is right
        self.assertEqual(w.joint(of[STORED], of[TOLD], "C", w.P_KINDS, EXACT, EXACT), 0)

    def beside(self, answer):
        tests = {k: v for k, v in self.lists.items() if k != w.SECOND}
        said = {k: {t["id"]: {"text": answer(k, t), "tokens": 5} for t in v} for k, v in tests.items()}
        return w.beside(tests, said, {k: w.grades(k, v, self.line, said[k]) for k, v in tests.items()})

    def test_whose_and_both(self):
        self.assertEqual(set(self.beside(self.right).values()), {1})
        got = self.beside(lambda k, t: "A" if t["task"] == WHOSE else self.right(k, t))
        self.assertEqual((got[WHOSE], got[f"{WHOSE}, name forgiven"]), (0, 0))
        got = self.beside(lambda k, t: f"{t['name']}: {self.right(k, t)}" if t["task"] == WHOSE else f"{t['name']}: and: {t['other name']}" if t["task"] == BOTH else "")
        self.assertEqual((got[WHOSE], got[f"{WHOSE}, name forgiven"], got[BOTH], got[f"{BOTH}, {w.LOOSE}"]), (0, 1, 0, 1))
        self.assertEqual(self.beside(lambda k, t: f"{t.get('other name')} and {t['name']}")[f"{BOTH}, {w.LOOSE}"], 0)

    def turned(self, answer):
        tests = {k: v for k, v in self.lists.items() if k != w.SECOND}
        said = {k: {t["id"]: {"text": answer(k, t), "tokens": 5} for t in v} for k, v in tests.items()}
        return w.turns(tests, self.line, said, None), w.distracted(tests[w.OTHER], self.line, said[w.OTHER])

    def test_the_new_lists(self):
        for answer, right, exact, first in ((tasks.best, 1, 1, 0), (lambda t: f"{t['name']}: {tasks.best(t)}", 1, 0, 1), (lambda t: f"{t['name']}: no", 0, 0, 1), (lambda t: "no", 0, 0, 0)):
            got, other = self.turned(lambda k, t: answer(t) if t["task"] in w.P_KINDS else "")
            for k in (STORED, w.FILLER, w.OTHER, TOLD, w.CALLED):
                self.assertEqual([got[f"{k}, {x}"] for x in ("right", EXACT, "right name first")], [right, exact, first], k)
            self.assertEqual([x[1] for x in other.values()], [0, 0, 0])

    def test_the_task_done_with_the_other_name(self):
        alike = sum(t["name"][0].lower() == t["other name"][0].lower() for t in self.lists[w.OTHER] if t["task"] == "letter")
        for lead in ("", "{}: "):
            got, other = self.turned(lambda k, t: lead.format(t["other name"]) + tasks.best({**t, "name": t["other name"]}) if k == w.OTHER else "")
            self.assertEqual(other, {"letter": [24 - alike, 24 - alike], "capitals": [24, 24], "gap": [24, 24]})
            self.assertEqual(got[f"{w.OTHER}, right name first"], 0)


class Reading(unittest.TestCase):
    def test_labels(self):
        t = {"task": "letter", "name": "Dillard", "slot": "x"}
        self.assertEqual([w.label(STORED, t, natural.judge_of(DATA, "line-001"), x) for x in ("D", "Dillard: D", "Kruger: D", "E")], [EXACT, w.FORGIVEN, w.WRONG, w.WRONG])
        kind = next(iter(w.of_e24()["wordings"]))
        t = {"task": kind, "name": "Dillard"}
        good = other_kinds.best(t)
        self.assertEqual([w.label(KINDS_TOLD, t, None, x) for x in (good, f"Dillard: {good}", "Dillard")], [EXACT, w.FORGIVEN, w.WRONG])

    def test_comparing(self):
        key = {str(k): {"counts as": EXACT, "task": "gap" if k < 4 else "letter", "size": "3B", "line": "line-001", "list": STORED, "id": "x", "text": "D"} for k in range(1, 49)}
        labels = lambda odd: "".join(f"{k} {w.WRONG if int(k) in odd else EXACT}\n" for k in key)
        for odd, many in (((), False), ((1, 5, 6), False), ((1, 2, 3), True), ((1, 2, 5, 6), True)):
            mine, found = w.differing(key, labels(odd))
            self.assertEqual((found, w.too_many(key, found)), ([str(k) for k in odd], many))
        half = {k: v for k, v in key.items() if int(k) <= 24}
        self.assertEqual([w.too_many(half, x) for x in ([], ["1"], ["1", "5"], ["5", "6"], ["1", "5", "6"])], [False, False, False, True, True])
        for bad in ("1 exact\n", labels(()) + "49 exact\n", labels(()).replace("7 exact", "7 yes")):
            with self.assertRaises(SystemExit):
                w.differing(key, bad)

    def test_machine_check(self):
        cells = lambda say, again: {"3B, say": {"answers": 240, "same text": say}, "1.5B, near trained again": {"answers": 2000, "same text": again}}
        self.assertEqual([w.not_alike(cells(*x)) for x in ((228, 2000), (227, 2000), (240, 1999))], [[], ["3B, say"], ["1.5B, near trained again"]])


if __name__ == "__main__":
    unittest.main()
