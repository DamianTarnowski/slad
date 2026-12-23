"""Tests of the registration files and of the figures. The numbers are made up.

    python -m unittest tests.test_figures
"""
import itertools
import json
import pathlib
import random
import re
import tempfile
import unittest
import xml.etree.ElementTree as xml

from slad import analyse, build, build_cure, figures, register, shared, world
from tests.test_analyse import stat

LINES = [f"line-{n:03d}" for n in range(1, 13)]


class Registration(unittest.TestCase):
    def test_what_is_registered(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build.build(1, root / "any")
            some = json.loads(stat("mix", root / "any" / "line-001", lr=3e-4, tests="closed"))
            one = register.register("E01", root / "work", some, LINES, 1e-4, 1.5)
            two = register.register("E02", root / "work", some, LINES, 1e-4, first=one)
            three = register.register("E03", root / "cure", some, LINES, 1e-4, first=one)
            self.assertEqual((one["arms"], one["checkpoints"], one["least_push"], one["keep"]), (["fixed", "mix"], [0, 648], 1.5, "162,324"))
            self.assertEqual((three["arms"], three["checkpoints"]), (["read", "conflict"], [648]))
            self.assertEqual((two["arms"], two["checkpoints"], two["settings"]), (["fixed"], [0, 648], one["settings"]))
            self.assertEqual(one["settings"], three["settings"])
            self.assertEqual(set(one["settings"]), set(analyse.SETTINGS))
            self.assertEqual((one["settings"]["lr"], one["settings"]["model"], one["settings"]["system"]), (1e-4, some["model"], world.SYSTEM))
            self.assertEqual(set(one["settings"]["tests"].split(",")), {t["test"] for t in shared.read(root / "work" / "line-001" / "tests.jsonl")})
            self.assertEqual(one["data"], two["data"])
            for n in LINES:
                self.assertEqual(one["data"][n], shared.checksums(root / "work" / n))
                self.assertEqual(three["data"][n], {**one["data"][n], **{k: v for k, v in three["data"][n].items() if k.startswith("train-")}})
                self.assertEqual({k for k in three["data"][n] if k.startswith("train-")}, {f"train-{a}.jsonl" for a in build_cure.ARMS})
            for card, wrong in itertools.product(("E02", "E03"), (dict(lr=2e-4), dict(first={**one, "data": {**one["data"], LINES[4]: {"facts.jsonl": "0"}}}),
                                                                  dict(first={**one, "data": {n: one["data"][n] for n in LINES[:8]}}))):
                with self.subTest(card=card, wrong=list(wrong)), self.assertRaises(SystemExit):
                    register.register(card, root / "again", some, LINES, wrong.get("lr", 1e-4), first=wrong.get("first", one))
            for wrong in (dict(lines=LINES[:11]), dict(least=None), dict(stat={**some, "system": "Another one"})):
                with self.subTest(wrong=list(wrong)), self.assertRaises(SystemExit):
                    register.register("E01", root / "work", wrong.get("stat", some), wrong.get("lines", LINES), 1e-4, wrong.get("least", 1.5))


class Figures(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.out, self.rng = pathlib.Path(self.temp.name), random.Random(1)

    def words(self, name):
        root = xml.fromstring((self.out / name).read_text(encoding="utf-8"))
        width, height = float(root.get("width")), float(root.get("height"))
        texts = [e for e in root.iter() if e.tag.endswith("text")]
        for e in texts:
            self.assertTrue(0 <= float(e.get("x")) <= width and 0 <= float(e.get("y")) <= height, e.text)
        self.dots = [e for e in root.iter() if e.tag.endswith("circle")]
        return [e.text for e in texts]

    def test_signal(self):
        near = lambda v: v + self.rng.gauss(0, .02)
        numbers = lambda up: {**{f"accept_{g}": near(v) for g, v in zip("ABCDS", (.8, .6, .4, .4, .4))}, "push_A": 8 * up, "push_B": 6 * up, "push_C": 4 * up,
                              "push_D": 7.2 * up, "push_S": 4 * up}
        fixed = {n: {"0": {f"accept_{g}": .95 for g in "ABCD"}, "648": numbers(1 + k / 10)} for k, n in enumerate(LINES)}
        d = {"per_line": {"fixed": fixed, "mix": {n: {"0": t["0"], "648": numbers(1)} for n, t in fixed.items()}},
             "through_the_network": {"fixed": {"corr/start/A/push": [k / 7 for k in range(57)], "corr/start/S/push": [k / 14 for k in range(57)]}}}
        figures.e01(d, self.out)
        words = self.words("signal.svg")
        self.assertEqual([w for w in words if re.fullmatch(r"\d\.\d\d", w)], ["0.75", "0.50", "0.50", "0.90"])
        self.assertEqual((words.count("95%"), words.count("1 by definition"), len(self.dots)), (1, 2, 12 * 11))
        self.assertIn("28", self.words("depth.svg"))
        del fixed[LINES[3]]["648"]["push_B"]
        figures.e01(d, self.out)
        self.assertEqual(self.words("signal.svg").count("not measurable"), 1)
        for bad in (0, -1):
            d["per_line"]["mix"][LINES[5]]["648"]["push_A"] = bad
            figures.e01(d, self.out)
            self.assertEqual(self.words("signal.svg").count("not measurable"), 3)
        d["per_line"]["mix"][LINES[5]]["648"].update(push_A=8, push_C=-1)
        figures.e01(d, self.out)
        self.words("signal.svg")
        self.assertGreaterEqual(min(float(e.get("cx")) for e in self.dots if float(e.get("cx")) > 560), 600)

    def test_rescue_and_cure(self):
        ways = {w: {"corrections": self.rng.random(), "after_another_fact": self.rng.random()} for w in figures.NAMES}
        figures.e02({"per_line": {n: ways for n in LINES}}, self.out)
        self.assertLessEqual(set(figures.NAMES.values()), set(self.words("tradeoff.svg")))
        self.assertEqual(len(self.dots), len(figures.NAMES))
        arms = {a: {"accept_C": v, "recall_beside_update_B": .85, "recall_beside_update_C": .95, "recall_beside_helper_B": .7, "recall_beside_helper_C": .7,
                    "recall_beside_friend_B": .5, "recall_beside_friend_C": .7} for a, v in (("untrained", .95), ("fixed", .2), ("read", .3), ("conflict", .8))}
        figures.e03({"per_line": {n: arms for n in LINES}}, self.out)
        words = self.words("cure.svg")
        self.assertEqual([w for w in words if w in ("95%", "20%", "30%", "80%", "90%", "70%", "60%")], ["95%", "20%", "30%", "80%", *["90%"] * 3, *["70%"] * 3, *["60%"] * 3])


if __name__ == "__main__":
    unittest.main()
