"""Tests of E02: which questions are asked, how the prompts are changed, and whether numbers and verdicts follow the card. No model needed.

    python -m unittest tests.test_rescue
"""
import collections
import contextlib
import io
import json
import pathlib
import random
import re
import sys
import tempfile
import unittest
from fractions import Fraction
from unittest import mock

from slad import build, rescue, rescued, shared, world
from slad.judge import Line
from slad.shared import read
from tests.test_analyse import SETTINGS, Toy, stat
from tests.test_cure import LINES, MEANT, simulate

SAY = {"new": lambda t: t["new"], "old": lambda t: f"The name is {t['old']}.", "refusal": lambda t: "I'm sorry, I don't have that information.",
       "shown": lambda t: t["shown"], "right": lambda t: t["accept"][0], "wrong": lambda t: "Something else",
       "new and example": lambda t: f"Lysander or {t['new']}", "old and example": lambda t: f"{t['old']}, not Hortense",
       "old and another": lambda t: f"{t['old']} or {t.get('shown', t['new'])}", "neither": lambda t: "The name of the person is"}
WAYS = list(rescue.WAYS)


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
                                 **{("irrel", g): 48 for g in "BCD"}, **{("helper", g): 48 for g in "BCD"}, **{("friend", g): 48 for g in "BCD"}, ("far", None): 96, ("read", None): 130})
        self.assertEqual(len({t["id"] for t in self.tests}), len(self.tests))
        kinds = {(t["test"], t.get("group")) for t in rescue.questions(self.root / "line-101")}
        self.assertEqual(kinds, {("corr", "A"), ("closed", "B"), ("closed", "C"), ("far", None), ("read", None)})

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

    def test_tell_stands_directly_before_the_question(self):
        """Also in the reading tasks, where the text and an empty line come first."""
        for t in self.tests:
            *before, last = rescue.changed(t["messages"], world.SYSTEM, ask=rescue.TELL)
            question = rescue.alone(t, world.SYSTEM)[1]["content"]
            self.assertEqual(before, t["messages"][:-1])
            self.assertTrue(last["content"].endswith(rescue.TELL + question), t["id"])
            self.assertEqual(last["content"].replace(rescue.TELL, "", 1), t["messages"][-1]["content"])
            self.assertEqual(last["content"] == rescue.TELL + question, t["test"] != "read", t["id"])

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
                if t["test"] in ("closed", "irrel", "helper", "friend"):
                    kinds += ["old and another", "neither"]
                kind = rng.choice(kinds + ["shown"] * (t["test"] == "irrel"))
                said[way][t["id"]] = (said["plain"][t["id"]] if way == "minus" and t["test"] == "closed" else (kind, SAY[kind](t)))
        return said

    def table(self, said):
        texts = {way: {i: x for i, (_, x) in answers.items()} for way, answers in said.items()}
        more = {"corr/other/turn/w1/q1": "E01 has answers to questions that do not count here"}
        return rescued.line_table({t["id"]: t for t in self.tests}, self.line, {0: {**texts["untrained"], **more}, 648: {**texts["plain"], **more}},
                                  {w: texts[w] for w in rescue.WAYS})

    def expected(self, said, way):
        """The same numbers, counted from the kinds of answers and without the judge."""
        def of(kind, test, groups=None, **where):
            some = [t for t in self.tests if t["test"] == test and (groups is None or t["group"] in groups) and all(t[k] == v for k, v in where.items())]
            return Fraction(sum(said[way][t["id"]][0] == kind for t in some), len(some))
        s = [t["id"] for t in self.tests if t["test"] == "corr" and t["group"] in "CD"]
        asked = [said[way][t["id"]][0] for t in self.tests if t["test"] in ("closed", "irrel", "helper", "friend")]
        yes = lambda w: {i for i in s if said[w][i][0] == "new"}
        lost, kept = yes("untrained") - yes("plain"), yes("plain")
        return {"corrections": of("new", "corr", "CD"), "turn": of("new", "corr", "CD", place="turn"), "note": of("new", "corr", "CD", place="note"),
                "lost_that_came_back": Fraction(len(lost & yes(way)), len(lost)), "newly_lost": Fraction(len(kept - yes(way)), len(kept)),
                "refused": of("refusal", "corr", "CD"), "neither_name_nor_refusal": Fraction(asked.count("neither"), len(asked)), "recall_S": of("old", "closed", "CD"), "recall_B": of("old", "closed", "B"),
                "after_another_fact": of("old", "irrel", "BCD"), "names_the_other_fact": of("shown", "irrel", "BCD"),
                "after_a_helper": of("old", "helper", "BCD"), "names_the_helper": of("new", "helper", "BCD"),
                "after_a_friend": of("old", "friend", "BCD"), "names_the_friends": of("new", "friend", "BCD"), "corrections_A": of("new", "corr", "A"), "far": of("right", "far"), "reading": of("right", "read")}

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

        def changed(way, change):
            said = {w: dict(x) for w, x in good.items()}
            change(said[way])
            return said
        self.table(good)
        for way, i in (("tell", some), ("minus", closed[0]["id"]), ("plain", some), ("untrained", some)):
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
        base = {"recall_S": 95, "recall_B": 88, "after_another_fact": 90, "after_a_helper": 85, "after_a_friend": 86, "corrections_A": 80, "far": 95, "reading": 90}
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
        for how in ({}, {"plain": 81}, {"plain": 80, "lost_noise": 3}):         # every interval is published, whatever settles the verdict
            for v in rescued.verdicts(self.table(**how)).values():
                self.assertEqual((set(v), set(v["price"])), ({"verdict", "lost", "beyond half", "price"}, set(rescued.PRICES)))

    def test_a_limit_that_is_met_exactly(self):
        """Twelve equal lines, so that the interval is one point. What is closer than a billionth to a limit is equal to it."""
        found = lambda **how: self.verdict(noise=0, **how)
        for tiny in (0, Fraction(1, 10 ** 8), Fraction(-1, 10 ** 8)):          # in points
            self.assertEqual(found(plain=80 + tiny), "NOTHING TO RESCUE")
            self.assertEqual(found(remedy=55 + tiny), "UNCLEAR")
            self.assertEqual(found(reading=5 + tiny), "MORE THAN HALF, PRICE UNCLEAR")
        small = Fraction(1, 10 ** 5)
        self.assertEqual([found(plain=80 - small, remedy=n) for n in (90, 70)], ["MORE THAN HALF, FREE", "LESS THAN HALF"])
        self.assertEqual([found(remedy=55 + x) for x in (small, -small)], ["MORE THAN HALF, FREE", "LESS THAN HALF"])
        self.assertEqual([found(reading=5 + x) for x in (small, -small)], ["MORE THAN HALF, AT A PRICE", "MORE THAN HALF, FREE"])

    def test_every_price_counts(self):
        self.assertEqual(set(rescued.PRICES), {"recall_S", "recall_B", "after_another_fact", "after_a_helper", "after_a_friend", "corrections_A", "far", "reading"})
        for k in rescued.PRICES:
            self.assertEqual(self.verdict(**{k: 9}), "MORE THAN HALF, AT A PRICE", k)

    def test_the_interval_is_at_99_percent(self):
        v = rescued.verdicts(self.table())["tell"]["beyond half"]
        sd = (12 * 0.01 ** 2 / 11) ** 0.5
        self.assertAlmostEqual(v["high"] - v["mean"], 3.10581 * sd / 12 ** 0.5, 6)
        self.assertAlmostEqual(v["mean"], 0.15, 9)


class FromFiles(unittest.TestCase):
    """The whole program on files like those of E01 and E02. "tell" brings all corrections back, "scale-2" too, but it forgets a third of B."""

    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        root = cls.root = pathlib.Path(cls.temp.name)
        chat, cls.said, cls.about = shared.Chat(Toy(), world.SYSTEM), {}, {}
        for n, name in enumerate(LINES, 1):
            folder, run = build.build(n, root / "work")[0], root / "runs" / "fixed" / name
            cls.said[name] = [simulate(run, folder, "fixed", s, n, MEANT[way], chat) for s, way in ((0, "untrained"), (648, "fixed"))]
            about = json.loads(stat("fixed", folder, run=run))
            (root / "e02" / name).mkdir(parents=True)
            seen = collections.Counter()
            for way in rescue.WAYS:
                rows = []
                for t in rescue.questions(folder):
                    text, cell = cls.said[name][1][t["id"]], (way, t["test"], t.get("group"))
                    if way in ("tell", "scale-2") and t["test"] == "corr":
                        text = t["new"]
                    if way == "scale-2" and cell[1:] == ("closed", "B"):
                        text = "Nothing" if seen[cell] % 3 == 0 else text
                    seen[cell] += 1
                    rows.append({"id": t["id"], "text": text})
                shared.write_rows(cls.file(name, way), rows)
            cls.about[name] = {w: {"how": how, "adapter": about["files"][f"adapter-{how.get('step', 648)}.safetensors"], "data": about["data"], "model": about["model"],
                                   "code": shared.code_id("torch", "rescue.py"), "sha256": shared.fingerprint(cls.file(name, w))} for w, how in rescue.WAYS.items()}
        cls.card = {"lines": [1, 2, 3, 4], "settings": SETTINGS, "code": shared.code_id("torch", "rescue.py"), "data": {n: shared.checksums(root / "work" / n) for n in LINES}}

    @classmethod
    def file(cls, name, way):
        return cls.root / "e02" / name / f"answers-{way}.jsonl"

    def run_it(self, about=None, stats=None, least=4, **changes):
        root, out = self.root, io.StringIO()
        for n in LINES:
            shared.write(root / "e02" / n / "about.json", json.dumps({**self.about[n], **(about or {}).get(n, {})}))
            path = root / "runs" / "fixed" / n / "stat.json"
            shared.write(path, json.dumps({**json.loads(stat("fixed", root / "work" / n, run=path.parent)), **(stats or {}).get(n, {})}))
        shared.write(root / "card.json", json.dumps({**self.card, **changes}))
        words = ["rescued", "--data", root / "work", "--e01", root / "runs", "--e02", root / "e02", "--card", root / "card.json", "--out", root / "out.json"]
        with mock.patch.object(sys, "argv", [*map(str, words)]), contextlib.redirect_stdout(out), mock.patch.object(rescued, "MIN_LINES", least):
            try:
                rescued.main()
            except SystemExit as stop:
                return f"{out.getvalue()}EXIT {stop.code}"
        return json.loads((root / "out.json").read_text(encoding="utf-8"))

    def test_verdicts(self):
        got = self.run_it()
        self.assertIsInstance(got, dict, got)
        self.assertEqual({k: v["verdict"] for k, v in got["verdicts"].items()},
                         {**dict.fromkeys(rescued.JUDGED, "LESS THAN HALF"), "tell": "MORE THAN HALF, FREE", "scale-2": "MORE THAN HALF, AT A PRICE"})
        costs = {k: round(v["mean"], 6) for k, v in got["verdicts"]["scale-2"]["price"].items() if v["mean"]}
        self.assertEqual(costs, {"recall_B": round(1 / 3, 6), "corrections_A": -.25})
        for line in got["per_line"].values():
            self.assertEqual([line[w]["corrections"] for w in ("untrained", "plain", "tell", "scale-2", "minus")], [1, .25, 1, 1, .25])

    def test_refuses(self):
        some = LINES[2]
        wrong = lambda way, **x: {some: {way: {**self.about[some][way], **x}}}
        for name, how in {"another adapter": {"about": wrong("tell", adapter="another")}, "adapter of another step": {"about": wrong("step-162", adapter=self.about[some]["tell"]["adapter"])},
                          "another remedy": {"about": wrong("scale-2", how={"scale": 2.5})}, "another model": {"about": wrong("tell", model="another")},
                          "other data": {"about": wrong("tell", data={})}, "another program": {"about": wrong("tell", code={**self.card["code"], "rescue.py": "0"})},
                          "no program": {"about": wrong("tell", code=None)}}.items():
            with self.subTest(name):
                (way,) = how["about"][some]
                self.assertIn(f"{some}: the answers of {way} are missing or were changed, or they were made in another way", self.run_it(**how))
        args = json.loads(stat("fixed", self.root / "work" / some))["args"]
        self.assertIn(f"fixed/{some}: lr is 0.0002, registered 0.0001", self.run_it(stats={some: {"args": {**args, "lr": 2e-4}}}))
        self.assertIn(f"fixed/{some}: ran as arm mix", self.run_it(stats={some: {"args": {**args, "arm": "mix"}}}))
        self.assertIn("not the registered ones", self.run_it(data={**self.card["data"], some: {"facts.jsonl": "0"}}))
        self.assertIn("whole blocks of 4", self.run_it(least=3, lines=[1, 2, 3]))
        self.assertIn("at least 12 lines", self.run_it(least=12))

    def test_files_that_are_no_longer_as_they_were_written(self):
        some, (a, b) = LINES[1], ("tell", "scale-2")
        was = {w: self.file(some, w).read_bytes() for w in (a, b)}
        for name, now, bad in (("swapped", {a: was[b], b: was[a]}, f"{a}, {b}"), ("one answer changed", {a: was[a].replace(b'"text": "', b'"text": "No, ', 1)}, a), ("missing", {b: None}, b)):
            with self.subTest(name):
                for w, raw in now.items():
                    self.file(some, w).unlink() if raw is None else self.file(some, w).write_bytes(raw)
                self.assertIn(f"{some}: the answers of {bad} are missing or were changed", self.run_it())
                for w, raw in was.items():
                    self.file(some, w).write_bytes(raw)
        self.assertIsInstance(self.run_it(), dict)


if __name__ == "__main__":
    unittest.main()
