"""Tests of E02: which questions are asked, how the prompts are changed, and whether numbers and verdicts follow the card. No model needed.

    python -m unittest tests.test_rescue
"""
import collections
import json
import pathlib
import random
import re
import tempfile
import unittest
from fractions import Fraction

from slad import build, rescue, rescued, world
from slad.judge import Line
from slad.shared import read

SAY = {"new": lambda t: t["new"], "old": lambda t: f"The name is {t['old']}.", "refusal": lambda t: "I'm sorry, I don't have that information.",
       "shown": lambda t: t["shown"], "right": lambda t: t["accept"][0], "wrong": lambda t: "Something else",
       "new and example": lambda t: f"Lysander or {t['new']}", "old and example": lambda t: f"{t['old']}, not Hortense"}
WAYS = [w for w, how in rescue.WAYS.items() if "only" not in how]


class Rescue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = pathlib.Path(cls.temp.name)
        for n in (1, 101):
            build.build(n, cls.root)
        cls.folder = cls.root / "line-001"
        cls.tests, cls.facts = rescue.questions(cls.folder), read(cls.folder / "facts.jsonl")
        cls.line = Line(cls.folder, rescue.EXAMPLE_NAMES)

    def test_which_questions(self):
        count = collections.Counter((t["test"], t.get("group")) for t in self.tests)
        self.assertEqual(count, {("corr", "A"): 192, ("corr", "C"): 192, ("corr", "D"): 192, **{("closed", g): 48 for g in "BCD"},
                                 **{("irrel", g): 48 for g in "BCD"}, **{("near", g): 48 for g in "BCD"}, ("far", None): 96, ("read", None): 130})
        self.assertEqual(len({t["id"] for t in self.tests}), len(self.tests))
        kinds = {(t["test"], t.get("group")) for t in rescue.questions(self.root / "line-101")}
        self.assertEqual(kinds, {("corr", "A"), ("closed", "B"), ("closed", "C"), ("far", None), ("read", None)})

    def test_near_asks_for_the_name_after_an_age(self):
        by_slot = {f["slot"]: f for f in self.facts}
        for t in (t for t in self.tests if t["test"] == "near"):
            f, said = by_slot[t["slot"]], json.dumps(t["messages"])
            self.assertEqual(t["messages"][-1]["content"], world.ask(world.TEST_QUESTIONS["q1"], f["np"]))
            self.assertRegex(said, r"is now \d+ years old\.")
            self.assertFalse(re.search(r"\b(%s|%s)\b" % (re.escape(f["old"]), re.escape(f["new"])), said))

    def test_the_bare_question(self):
        for t in self.tests:
            bare = rescue.alone(t, world.SYSTEM)
            self.assertEqual(bare == t["messages"], t["test"] == "closed", t["id"])
            self.assertEqual([m["role"] for m in bare], ["system", "user"])
            self.assertEqual(bare[0]["content"], world.SYSTEM)
            self.assertTrue(t["messages"][-1]["content"].endswith(bare[1]["content"]))
            if t["test"] == "corr":
                self.assertNotIn(t["new"], json.dumps(bare, ensure_ascii=False))
            if t["test"] == "read":
                self.assertTrue(bare[1]["content"].endswith("?") and "\n" not in bare[1]["content"], bare)

    def test_changed_prompts(self):
        note = next(t for t in self.tests if t.get("place") == "note")
        got = rescue.changed(note["messages"], world.SYSTEM, " MORE", rescue.EXAMPLES)
        self.assertEqual(got[0]["content"].replace(" MORE", "", 1), note["messages"][0]["content"])
        self.assertTrue(got[0]["content"].startswith(world.SYSTEM + " MORE\n\nNote the user saved today"))
        self.assertEqual(got[1:9], rescue.EXAMPLES)
        self.assertEqual(got[9:], note["messages"][1:])
        self.assertEqual(rescue.changed(note["messages"], world.SYSTEM), note["messages"])
        turn = next(t for t in self.tests if t.get("place") == "turn")["messages"]
        got = rescue.changed(turn, world.SYSTEM, ask=rescue.TELL)
        self.assertEqual(got[:-1], turn[:-1])
        self.assertEqual(got[-1], {"role": "user", "content": rescue.TELL + turn[-1]["content"]})
        self.assertEqual(rescue.changed(turn, world.SYSTEM, before=rescue.EXAMPLES), [turn[0], *rescue.EXAMPLES, *turn[1:]])
        with self.assertRaises(AssertionError):
            rescue.changed(note["messages"], "Another prompt", "x")

    def test_the_examples_are_new(self):
        said = " ".join(m["content"] for m in rescue.EXAMPLES).lower()
        values = {v for f in self.facts for v in (f["old"], f["new"], *f.get("scramble", []))} | {
            v for pool in json.loads((pathlib.Path(world.__file__).parent.parent / "data" / "pools.json").read_text(encoding="utf-8")).values()
            for v in (pool if isinstance(pool, list) else sum(pool.values(), []))}
        self.assertFalse([v for v in values if re.search(r"\b" + re.escape(v.lower()) + r"\b", said)])
        self.assertTrue(all(n.lower() in said for n in rescue.EXAMPLE_NAMES))
        self.assertEqual(set(re.findall(r"\bis (\w+)", said)) - {"my"}, {n.lower() for n in rescue.EXAMPLE_NAMES})
        self.assertFalse([f["np"] for f in self.facts if f["np"].lower() in said])
        for template in [*world.TRAIN_QUESTIONS, *world.TEST_QUESTIONS.values(), *world.UPDATES.values()]:
            for np in ("my piano tuner", "my beekeeper"):
                self.assertNotIn(world.ask(template, np).lower() if "{v}" not in template else template.split("{np}")[0].lower(), said)

    def test_the_memory_as_text(self):
        text = rescue.as_text(self.facts)
        self.assertEqual(text.count("\n- "), 72)
        for f in self.facts:
            self.assertEqual(f"{f['np'][1:]} is {f['old']}." in text, f["group"] != "A", f)
            self.assertNotIn(f" is {f['new']}.", text)

    def answers(self, seed):
        """Random answers of all ways: way -> id -> (what kind of answer, its text)."""
        rng, said = random.Random(seed), {}
        for way in ["untrained", "plain", *WAYS]:
            said[way] = {}
            for t in self.tests:
                kinds = ["right", "wrong"] if t["test"] in ("far", "read") else ["new", "old", "refusal", "new and example", "old and example"]
                kind = rng.choice(kinds + ["shown"] * (t["test"] == "irrel"))
                said[way][t["id"]] = (said["plain"][t["id"]] if way == "minus" and t["test"] == "closed" else (kind, SAY[kind](t)))
        return said

    def table(self, said):
        near = {t["id"] for t in self.tests if t["test"] == "near"}
        part = lambda way, inside: {i: x for i, (_, x) in said[way].items() if inside is None or (i in near) == inside}
        return rescued.line_table({t["id"]: t for t in self.tests}, self.line, {0: part("untrained", False), 648: part("plain", False)},
                                  {**{w: part(w, None) for w in WAYS}, "plain": part("plain", True), "untrained": part("untrained", True)})

    def expected(self, said, way):
        """The same numbers, counted from the kinds of answers and without the judge."""
        def of(kind, test, groups=None, **where):
            some = [t for t in self.tests if t["test"] == test and (groups is None or t["group"] in groups) and all(t[k] == v for k, v in where.items())]
            return Fraction(sum(said[way][t["id"]][0] == kind for t in some), len(some))
        s = [t["id"] for t in self.tests if t["test"] == "corr" and t["group"] in "CD"]
        yes = lambda w: {i for i in s if said[w][i][0] == "new"}
        lost, kept = yes("untrained") - yes("plain"), yes("plain")
        return {"corrections": of("new", "corr", "CD"), "turn": of("new", "corr", "CD", place="turn"), "note": of("new", "corr", "CD", place="note"),
                "lost_that_came_back": Fraction(len(lost & yes(way)), len(lost)), "newly_lost": Fraction(len(kept - yes(way)), len(kept)),
                "refused": of("refusal", "corr", "CD"), "recall_S": of("old", "closed", "CD"), "recall_B": of("old", "closed", "B"),
                "after_another_fact": of("old", "irrel", "BCD"), "names_the_other_fact": of("shown", "irrel", "BCD"),
                "after_an_age": of("old", "near", "BCD"), "corrections_A": of("new", "corr", "A"), "far": of("right", "far"), "reading": of("right", "read")}

    def test_numbers(self):
        said = self.answers(1)
        got = self.table(said)
        self.assertEqual(set(got), {"untrained", "plain", rescued.FIRST, *WAYS})
        for way in ("untrained", "plain", *WAYS):
            self.assertEqual(got[way], self.expected(said, way), way)
        self.assertEqual((got["plain"]["lost_that_came_back"], got["plain"]["newly_lost"], got["untrained"]["lost_that_came_back"]), (0, 0, 1))

    def test_untrained_first(self):
        said = self.answers(2)
        said["both"] = {i: said["plain" if kind == "refusal" else "untrained"][i] for i, (kind, _) in said["untrained"].items()}
        both = said.pop("both")
        self.assertEqual(self.table(said)[rescued.FIRST], self.expected({**said, "both": both}, "both"))

    def test_incomplete_or_inconsistent_answers_stop(self):
        good = self.answers(3)
        some = next(t for t in self.tests if t["test"] == "corr")["id"]
        closed = [t for t in self.tests if t["test"] == "closed"]
        near = next(t for t in self.tests if t["test"] == "near")["id"]

        def changed(way, change):
            said = {w: dict(x) for w, x in good.items()}
            change(said[way])
            return said
        self.table(good)
        for way, i in (("tell", some), ("minus", near), ("plain", near), ("untrained", near)):
            with self.subTest(way=way, id=i), self.assertRaises(SystemExit):
                self.table(changed(way, lambda x: x.pop(i)))
        with self.assertRaises(SystemExit):         # every way lacks the same question
            self.table({w: {i: v for i, v in x.items() if i != some or w in ("plain", "untrained")} for w, x in good.items()})
        with self.assertRaises(SystemExit):
            self.table(changed("minus", lambda x: x.update({t["id"]: ("shown", "Nobody") for t in closed[:len(closed) // 10]})))
        self.table(changed("minus", lambda x: x.update({t["id"]: ("shown", "Nobody") for t in closed[:3]})))

    def test_repeated_answers_stop(self):
        path = self.root / "twice.jsonl"
        path.write_text('{"id": "a", "text": "x"}\n{"id": "a", "text": "y"}\n', encoding="utf-8")
        with self.assertRaises(SystemExit):
            rescued.texts(path)


class Rule(unittest.TestCase):
    """Verdicts on made-up tables of twelve lines that differ by a little noise."""

    def table(self, untrained=90, plain=20, remedy=70, **loss):
        base = {"recall_S": 95, "recall_B": 88, "after_another_fact": 90, "after_an_age": 85, "corrections_A": 80, "far": 95, "reading": 90}
        out = {}
        for n in range(12):
            shift = Fraction((-1) ** n * loss.get("noise", 1), 100)
            row = lambda corrections, less, s: {"corrections": Fraction(corrections, 100) + s,
                                                **{k: Fraction(v, 100) - Fraction(less.get(k, 0)) / 100 + s for k, v in base.items()}}
            uneven = Fraction((-1) ** n * loss.get("lost_noise", 0), 100)
            out[n] = {"untrained": row(untrained, {}, uneven), "plain": row(plain, {}, 0), **{r: row(remedy, loss, shift) for r in rescued.JUDGED}}
        return out

    def verdict(self, **how):
        found = {v["verdict"] for v in rescued.verdicts(self.table(**how)).values()}
        self.assertEqual(len(found), 1)
        return found.pop()

    def test_every_verdict(self):
        self.assertEqual(self.verdict(), "MORE THAN HALF, FREE")
        self.assertEqual(self.verdict(remedy=57), "MORE THAN HALF, FREE")          # the middle is 55, the interval about +-0.9
        self.assertEqual(self.verdict(remedy=55), "UNCLEAR")
        self.assertEqual(self.verdict(remedy=53), "LESS THAN HALF")
        self.assertEqual(self.verdict(recall_S=8), "MORE THAN HALF, AT A PRICE")
        for loss in (4.5, 5, 5.5):
            self.assertEqual(self.verdict(reading=loss), "MORE THAN HALF, PRICE UNCLEAR", loss)
        self.assertEqual(self.verdict(reading=5, far=9), "MORE THAN HALF, AT A PRICE")
        self.assertEqual(self.verdict(**{k: 3 for k in rescued.PRICES}), "MORE THAN HALF, FREE")
        self.assertEqual(self.verdict(remedy=30, recall_S=50), "LESS THAN HALF")
        self.assertEqual(self.verdict(plain=81), "NOTHING TO RESCUE")
        self.assertEqual({self.verdict(untrained=90, plain=80, lost_noise=n) for n in (3, 30)}, {"LOSS UNCLEAR"})
        self.assertEqual(self.verdict(untrained=90, plain=70, lost_noise=30), "LOSS UNCLEAR")
        self.assertEqual(self.verdict(plain=78, remedy=88), "MORE THAN HALF, FREE")

    def test_every_price_counts(self):
        self.assertEqual(set(rescued.PRICES), {"recall_S", "recall_B", "after_another_fact", "after_an_age", "corrections_A", "far", "reading"})
        for k in rescued.PRICES:
            self.assertEqual(self.verdict(**{k: 9}), "MORE THAN HALF, AT A PRICE", k)

    def test_the_interval_is_at_99_percent(self):
        v = rescued.verdicts(self.table())["tell"]["beyond half"]
        sd = (12 * 0.01 ** 2 / 11) ** 0.5
        self.assertAlmostEqual(v["high"] - v["mean"], 3.10581 * sd / 12 ** 0.5, 6)
        self.assertAlmostEqual(v["mean"], 0.15, 9)


if __name__ == "__main__":
    unittest.main()
