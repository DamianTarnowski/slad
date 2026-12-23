"""Tests of the registration files, of the driver's checks and of the figures. The numbers are made up.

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
from unittest import mock

from slad import analyse, build, build_cure, calibration, e00b, figures, register, run_lines, shared, world
from tests.test_analyse import SETTINGS, Toy, stat
from tests.test_cure import MEANT, simulate

LINES = [f"line-{n:03d}" for n in range(1, 13)]


class Registration(unittest.TestCase):
    def test_what_is_registered(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build.build(1, root / "any")
            some = json.loads(stat("mix", root / "any" / "line-001", tests=shared.TESTS))
            used = analyse.settings_of(some)
            one = register.register("E01", root / "work", LINES, used, 1.5)
            two = register.register("E02", root / "work", LINES, one["settings"], first=one)
            three = register.register("E03", root / "cure", LINES, one["settings"], first=one)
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
            for card, first in itertools.product(("E02", "E03"), (None, {**one, "data": {**one["data"], LINES[4]: {"facts.jsonl": "0"}}},
                                                                  {**one, "data": {n: one["data"][n] for n in LINES[:8]}})):
                with self.subTest(card=card), self.assertRaises(SystemExit):
                    register.register(card, root / "again", LINES, used, first=first)
            for wrong in (dict(lines=LINES[:11]), dict(least=None), dict(least=0.0), dict(least=float("nan")), dict(settings={**used, "system": "Another one"}),
                          dict(settings={**used, "tests": "closed,corr"}), dict(settings={k: v for k, v in used.items() if k != "machine"}),
                          dict(settings={**used, "batch": None})):
                with self.subTest(wrong=list(wrong)), self.assertRaises(SystemExit):
                    register.register("E01", root / "work", wrong.get("lines", LINES), wrong.get("settings", used), wrong.get("least", 1.5))

    def test_what_calibration_hands_over(self):
        """Two calibration trainings with known pushes. Group A has a push of 5 in line 101 and 10 in line 102, so the least signal is 7.5 / 4."""
        with tempfile.TemporaryDirectory() as tmp:
            data, runs = pathlib.Path(tmp) / "work", pathlib.Path(tmp) / "e00b"
            chat, texts = shared.Chat(Toy(), world.SYSTEM), {}
            for n, name in enumerate(("line-101", "line-102"), 1):
                folder, run = build.build(100 + n, data)[0], runs / "lr-0.0001" / name
                texts[name] = simulate(run, folder, "mix", 648, n, MEANT["read"], chat)
                (run / "stat.json").write_text(stat("mix", folder, run=run), encoding="utf-8")
            write = lambda **x: (runs / "result.json").write_text(json.dumps({"base": "base-01", "lr": 1e-4, "note": "", **x}))
            write()
            # in this simulation the said name wins every first token, but only three corrections of four are accepted
            with self.assertRaisesRegex(SystemExit, "step 5"):
                calibration.chosen(runs, data)
            for name in texts:
                path, new = runs / "lr-0.0001" / name / "answers-648.jsonl", {t["id"]: t.get("new") for t in shared.read(data / name / "tests.jsonl")}
                shared.write_rows(path, [{**r, "text": new[r["id"]] if r["id"].startswith("corr/") else r["text"]} for r in shared.read(path)])
            got = calibration.chosen(runs, data)
            # and its lead is just a tenth of its push, so that ten percent less would lose them all
            self.assertEqual((got["lr"], got["agreement"], got["band"], got["stat"]["args"]["arm"]), (1e-4, 1, 1, "mix"))
            self.assertAlmostEqual(got["least"], MEANT["read"][5] * 1.5 / 4, 9)
            write(lr=None)
            with self.assertRaisesRegex(SystemExit, "no learning rate"):
                calibration.chosen(runs, data)
            write()
            path = data / "line-102" / "sha256.json"            # the line was built again, with other questions
            path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), "wording": "another"}), encoding="utf-8")
            (data / "line-102" / "wording").write_text("")
            shared.write(path, path.read_text(encoding="utf-8").replace('"another"', f'"{shared.fingerprint(data / "line-102" / "wording")}"'))
            with self.assertRaisesRegex(SystemExit, "line-102 was run on other data"):
                calibration.chosen(runs, data)


class Driver(unittest.TestCase):
    def test_every_finished_training_is_compared_with_the_card(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            folder, run = build.build(1, root / "work")[0], root / "runs" / "fixed" / "line-001"
            card = {"settings": SETTINGS, "data": {"line-001": shared.checksums(folder)}, "arms": ["fixed", "mix"], "checkpoints": [0, 648], "keep": "162,324"}
            files = [*(f"{k}-{s}.{end}" for s in (0, 648) for k, end in (("answers", "jsonl"), ("swap", "jsonl"), ("depth", "json"))),
                     *(f"adapter-{s}.safetensors" for s in (162, 324, 648))]
            done = lambda arm="fixed", **changes: run_lines.done(run, {**card, **changes}, "line-001", arm)
            self.assertFalse(done())
            run.mkdir(parents=True)
            for f in files:
                shared.write(run / f, "something")
            self.assertFalse(done(), "without its record a training is not finished")
            about = json.loads(stat("fixed", folder, run=run))
            about["files"] = {f: shared.fingerprint(run / f) for f in files}
            record = lambda **args: shared.write(run / "stat.json", json.dumps({**about, "args": {**about["args"], **args}}))
            record()
            self.assertTrue(done())
            for k, v in dict(checkpoints="648", keep="162", save_adapters=0).items():
                record(**{k: v})
                with self.subTest(k), self.assertRaisesRegex(SystemExit, f"training: {k}$"):
                    done()
            for f in files:                             # a record that does not know one of the files
                shared.write(run / "stat.json", json.dumps({**about, "files": {k: v for k, v in about["files"].items() if k != f}}))
                with self.subTest(f), self.assertRaisesRegex(SystemExit, f"training: {f}$"):
                    done()
            shared.write(run / "stat.json", json.dumps({**about, "line": "line-002"}))
            with self.assertRaisesRegex(SystemExit, "training: line$"):
                done()
            record()
            self.assertEqual(run_lines.output(card, "mix"), {"checkpoints": "648", "keep": "162,324", "save_adapters": 1})
            for k in SETTINGS:
                with self.subTest(k), self.assertRaisesRegex(SystemExit, f"fixed/line-001 is not the registered training: {k}$"):
                    done(settings={**SETTINGS, k: "another"})
            with self.assertRaisesRegex(SystemExit, "training: data$"):
                done(data={"line-001": {}})
            with self.assertRaisesRegex(SystemExit, "training: arm, checkpoints$"):
                done("mix")
            shared.write(run / "adapter-648.safetensors", "somethinG")
            with self.assertRaisesRegex(SystemExit, "training: adapter-648.safetensors$"):
                done()
            (run / "answers-0.jsonl").unlink()
            with self.assertRaisesRegex(SystemExit, "answers-0.jsonl, adapter-648|adapter-648.safetensors, answers-0"):
                done()

    def test_nothing_starts_by_itself_on_the_shared_machine(self):
        with mock.patch.object(e00b, "ENGINE", pathlib.Path("engine_mlx.py")):
            for prefix in ([], ["nice"], ["python", "impolite.py", "2"]):
                with self.subTest(prefix), self.assertRaisesRegex(SystemExit, "polite"):
                    e00b.Driver("model", "work", prefix)
            self.assertEqual(e00b.Driver("model", "work", ["python", "-u", "slad/polite.py", "2"]).prefix[-1], "2")
        with mock.patch.object(e00b, "ENGINE", pathlib.Path("engine_torch.py")):
            e00b.Driver("model", "work", [])


class Search(unittest.TestCase):
    """Steps 3 and 4 of E00b. The rates are 3e-5, 5e-5, 1e-4, 2e-4 and 4e-4; the search begins at 1e-4."""

    def test_the_rules(self):
        good, weak = (.99, .99, .8), (.9, .9, .8)                       # recall of B, recall of C, accepted corrections of A
        for name, rates, chosen, tried, remark in (
                ("lowest good one", {1: good, 0: weak}, 1, [0, 1, 2], ""),
                ("all the way down", {1: good, 0: good}, 0, [0, 1, 2], ""),
                ("up", {2: weak, 3: good}, 3, [2, 3], ""),
                ("nothing learnt", {2: weak, 3: weak, 4: weak}, None, [2, 3, 4], "no rate stores"),
                ("C alone is not enough", {2: (.9, .99, .8), 3: good}, 3, [2, 3], ""),
                ("exactly the limits", {2: (.95, .95, .5), 1: weak}, 2, [1, 2], ""),
                ("one lower rate with C alone", {2: (.96, 1, .45), 1: (.9, .98, .6)}, 1, [1, 2], "B not fully learned"),
                ("the lower rate does not help A, and there is no third try", {2: (.96, 1, .45), 1: (.9, .98, .48), 0: (.8, .96, .55)}, None, [1, 2], "too few"),
                ("the lower rate does not store C", {2: (.96, 1, .45), 1: (.9, .94, .6)}, None, [1, 2], "too few"),
                ("no lower rate left", {1: good, 0: (.99, .99, .4)}, None, [0, 1, 2], "too few")):
            seen = []

            def rate(i):
                seen.append(i)
                return rates.get(i, good)
            with self.subTest(name):
                i, note, numbers = e00b.search(rate)
                self.assertEqual((i, sorted(seen), sorted(numbers)), (chosen, tried, tried))
                self.assertTrue(remark in note and bool(remark) == bool(note), note)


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
