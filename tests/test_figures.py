"""Tests of the registration files, of the driver's checks and of the figures. The numbers are made up.

    python -m unittest tests.test_figures
"""
import contextlib
import io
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
            used, toy = {**analyse.settings_of(some), "loras": 196}, Toy()
            one = register.register("E01", root / "work", LINES, used, 1.5, tok=toy)
            two = register.register("E02", root / "work", LINES, one["settings"], first=one)
            three = register.register("E03", root / "cure", LINES, one["settings"], first=one, tok=toy)
            self.assertEqual((one["arms"], one["checkpoints"], one["least_push"], one["keep"]), (["fixed", "mix"], [0, 648], 1.5, "162,324"))
            self.assertEqual((three["arms"], three["checkpoints"]), (["read", "conflict"], [648]))
            self.assertEqual((two["arms"], two["checkpoints"], two["settings"]), (["fixed"], [0, 648], one["settings"]))
            self.assertEqual(one["settings"], three["settings"])
            self.assertEqual(set(one["settings"]), set(analyse.SETTINGS))
            self.assertEqual((one["settings"]["lr"], one["settings"]["model"], one["settings"]["system"]), (1e-4, some["model"], world.SYSTEM))
            self.assertEqual(set(one["settings"]["tests"].split(",")), {t["test"] for t in shared.read(root / "work" / "line-001" / "tests.jsonl")})
            self.assertEqual(one["data"], two["data"])
            self.assertEqual((two["code"], "plan" in two), (shared.code_id("torch", "rescue.py"), False))
            self.assertEqual({arm: {tuple(v) for v in x.values()} for arm, x in one["plan"].items()}, {"fixed": {("0", "648")}, "mix": {("648",)}})
            self.assertEqual({arm: {tuple(v) for v in x.values()} for arm, x in three["plan"].items()}, {"read": {("648",)}, "conflict": {("648",)}})
            self.assertTrue(all(list(x) == LINES for c in (one, three) for x in c["plan"].values()))
            chat, folder = shared.Chat(Toy(), world.SYSTEM), root / "work" / "line-002"
            plan = shared.swap_plan(chat, shared.read(folder / "tests.jsonl"), folder, True, "mix")
            scored = [((9.0, 1.0, 2.0), 5, 3.0, 1.5, [1.0], [1.0])] * sum(len(r.get("prompts", ())) for r in plan)
            shared.save_swap(root / "swap-648.jsonl", plan, lambda p, t: scored, mock.Mock(tok=mock.Mock(decode=lambda ids: "x")))
            self.assertEqual(one["plan"]["mix"]["line-002"]["648"], shared.plan_id(shared.read(root / "swap-648.jsonl")), "the file of an engine has the checksum of the plan")
            for n in LINES:
                self.assertEqual(one["data"][n], shared.checksums(root / "work" / n))
                self.assertEqual(three["data"][n], {**one["data"][n], **{k: v for k, v in three["data"][n].items() if k.startswith("train-")}})
                self.assertEqual({k for k in three["data"][n] if k.startswith("train-")}, {f"train-{a}.jsonl" for a in build_cure.ARMS})
            for card, first in itertools.product(("E02", "E03"), (None, {**one, "data": {**one["data"], LINES[4]: {"facts.jsonl": "0"}}},
                                                                  {**one, "data": {n: one["data"][n] for n in LINES[:8]}})):
                with self.subTest(card=card), self.assertRaisesRegex(SystemExit, "E01"):
                    register.register(card, root / "again", LINES, used, first=first, tok=toy if card == "E03" else None)
            self.assertEqual((one["wordings"]["q1"], one["wordings"]["say"], "calibration" in one), (world.TEST_QUESTIONS["q1"], world.SAYBACK, False))
            evidence = {"line-101": {"agreement_A": .97}}
            self.assertEqual(register.register("E01", root / "work", LINES, used, 1.5, calibration=evidence, tok=toy), {**one, "calibration": evidence})
            for card, first, tok in (("E01", None, None), ("E02", one, toy), ("E03", one, None)):
                with self.subTest(tokenizer=card), self.assertRaisesRegex(SystemExit, "tokenizer"):
                    register.register(card, root / "again", LINES, used, 1.5 if card == "E01" else None, first, tok=tok)
            with self.assertRaisesRegex(SystemExit, "programs that train and answer have changed"):
                register.register("E01", root / "work", LINES, {**used, "code": {**used["code"], "shared.py": "0"}}, 1.5, tok=toy)
            for wrong in (dict(lines=LINES[:11]), dict(least=None), dict(least=0.0), dict(least=float("nan")), dict(least=float("inf")),
                          *(dict(settings={**used, k: v}) for k, v in dict(system="Another one", rank=16, scale=2.0, warmup=0, steps=640, lr=0.0, loras=189).items()),
                          dict(settings={**used, "tests": "closed,corr"}), dict(settings={k: v for k, v in used.items() if k != "machine"}),
                          dict(settings={**used, "batch": None})):
                with self.subTest(wrong=list(wrong)), self.assertRaises(SystemExit):
                    register.register("E01", root / "work", wrong.get("lines", LINES), wrong.get("settings", used), wrong.get("least", 1.5), tok=toy)

    def test_the_tokenizer_must_be_that_of_the_model(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict("sys.modules", transformers=mock.Mock()):
            root = pathlib.Path(tmp)
            for name in ("tokenizer.json", "tokenizer_config.json", "vocab.json", "config.json"):
                shared.write(root / name, name)
            model = {"folder": "any", "model.safetensors": "0", **{f.name: shared.fingerprint(f) for f in root.iterdir()}}
            register.tokenizer(root, model)
            for wrong in ({**model, "vocab.json": "0"}, {**model, "merges.txt": "0"}, {k: v for k, v in model.items() if k != "vocab.json"}, {}):
                with self.subTest(wrong), self.assertRaisesRegex(SystemExit, "not the tokenizer"):
                    register.tokenizer(root, wrong)

    def test_what_calibration_hands_over(self):
        """A calibration with known pushes: 10 in group A of line 101 and 20 in line 102, so the least signal is 15 / 4. The rate 5e-5 is too low for the
        facts, 1e-4 is not."""
        good = MEANT["read"]
        with tempfile.TemporaryDirectory() as tmp:
            data, runs, chat, texts = pathlib.Path(tmp) / "work", pathlib.Path(tmp) / "e00b", shared.Chat(Toy(), world.SYSTEM), {}
            for name in calibration.LINES:
                build.build(int(name[-3:]), data)

            def training(name, lr, meant=good, step=648, **changes):
                run = runs / (f"lr-{lr:g}" if step else "base-01") / name
                texts[name] = simulate(run, data / name, "mix", step, int(name[-1]), meant, chat)
                record(name, lr, step, **changes)

            def record(name, lr, step=648, really=None, **changes):
                run = runs / (f"lr-{lr:g}" if step else "base-01") / name
                (run / "stat.json").write_text(stat("mix", data / name, run=run, lr=really or lr, checkpoints=str(step), **changes), encoding="utf-8")

            def result(**x):
                (runs / "result.json").write_text(json.dumps({"base": "base-01", "lr": 1e-4, "note": "", **x}))
            for name in calibration.LINES:
                training(name, 1e-4)
                training(name, 5e-5, (*good[:3], .9, *good[4:]))
                training(name, 0, MEANT["untrained"], 0)
            result()
            shared.write(runs / "checked", "lr-0.0001/line-101\n")
            hands_over = lambda: calibration.chosen(runs, data)
            # in this simulation the said name wins every first token, but only three corrections of four are accepted
            with self.assertRaisesRegex(SystemExit, "step 5"):
                hands_over()
            for name in texts:
                path, new = runs / "lr-0.0001" / name / "answers-648.jsonl", {t["id"]: t.get("new") for t in shared.read(data / name / "tests.jsonl")}
                shared.write_rows(path, [{**r, "text": new[r["id"]] if r["id"].startswith("corr/") else r["text"]} for r in shared.read(path)])
                with self.assertRaisesRegex(SystemExit, f"{name}: answers-648.jsonl is not the file that this training wrote"):
                    hands_over()
                record(name, 1e-4)
            got = hands_over()
            # and its lead is just a tenth of its push, so that ten percent less would lose them all
            self.assertEqual((got["lr"], got["band"], got["stat"]["args"]["arm"]), (1e-4, 1, "mix"))
            self.assertAlmostEqual(got["least"], good[5] * 1.5 / 4, 9)
            self.assertEqual((got["untrained_lowest_prompt"], got["pipeline_checked_on"], got["runs"]),
                             (1, "lr-0.0001/line-101", [f"{d}/{n}" for d in ("base-01", "lr-0.0001", "lr-5e-05") for n in calibration.LINES]))
            self.assertEqual({n: (x["push_A"], x["agreement_strict_A"], x["accept_A"], x["recall_C"]) for n, x in got["lines"].items()},
                             {"line-101": (10, 1, 1, 1), "line-102": (20, 1, 1, 1)})
            for n, x in got["lines"].items():           # the counts behind the shares, from the files
                rows = [r for r in shared.read(runs / "lr-0.0001" / n / "swap-648.jsonl") if r["id"].startswith("corr/") and not r["stem"] and "why" not in r]
                mine = {t["id"] for t in shared.read(data / n / "tests.jsonl") if t.get("group") == "A"} & {r["id"] for r in rows}
                self.assertEqual((x["scored_A"], x["agree_A"], x["agree_strict_A"]), (len(mine),) * 3)
                self.assertGreater(len(mine), 150)
            out = io.StringIO()
            with mock.patch("sys.argv", ["calibration", "--data", str(data), "--runs", str(runs)]), contextlib.redirect_stdout(out):
                calibration.main()
            self.assertIn("for E01: rate 0.0001; least push 3.75;", out.getvalue())
            self.assertRegex(out.getvalue(), r"\n +untrained +5e-05 +0\.0001\n")

            for wrong in (dict(lr=5e-5), dict(lr=None), dict(note="group B not fully learned")):
                result(**wrong)
                with self.subTest(wrong), self.assertRaisesRegex(SystemExit, "do not choose the rate"):
                    hands_over()
            result()
            for lr, step in ((1e-4, 648), (5e-5, 648), (0, 0)):         # the chosen rate, one that was tried and left, the untrained model
                name, others = f"{f'lr-{lr:g}' if step else 'base-01'}/line-102", "not all runs of the calibration had the same settings: .*"
                for change, want in ((dict(batch=8), others), (dict(rank=4), others), (dict(machine="another"), others), (dict(stop_tokens=(7, 8)), others),
                                     (dict(code={"shared.py": "0"}), others), *(((dict(really=2e-4), "trained at the rate 0.0002"),) if step else ())):
                    record("line-102", lr, step, **change)
                    with self.subTest(change, run=name), self.assertRaisesRegex(SystemExit, want + (name if want == others else "")):
                        hands_over()
                record("line-102", lr, step)
            self.assertEqual(hands_over(), got)
            for text in ("", "lr-0.0002/line-101", "lr-0.0001"):        # the check of the pipeline belongs to a training that counts
                shared.write(runs / "checked", text)
                with self.subTest(checked=text), self.assertRaisesRegex(SystemExit, "step 2"):
                    hands_over()
            (runs / "checked").unlink()
            with self.assertRaisesRegex(SystemExit, "step 2"):
                hands_over()
            shared.write(runs / "checked", "lr-0.0001/line-101\n")
            path, one_prompt = runs / "base-01" / "line-102" / "answers-0.jsonl", {t["id"] for t in shared.read(data / "line-102" / "tests.jsonl")
                                                                                  if (t["test"], t.get("place"), t.get("word"), t.get("q")) == ("corr", "note", "w2", "q1")}
            before = path.read_bytes()
            for spoilt, fine in ((19, True), (20, False)):              # of the 96 facts: 80.2% and 79.2% are left
                lose = set(sorted(one_prompt)[:spoilt])
                shared.write_rows(path, [{**r, "text": "" if r["id"] in lose else r["text"]} for r in map(json.loads, before.decode().splitlines())])
                record("line-102", 0, 0)
                with self.subTest(spoilt=spoilt):
                    if fine:
                        self.assertAlmostEqual(hands_over()["untrained_lowest_prompt"], 77 / 96)
                    else:
                        with self.assertRaisesRegex(SystemExit, "step 1"):
                            hands_over()
            path.write_bytes(before)
            record("line-102", 0, 0)
            with mock.patch.dict(world.TEST_QUESTIONS, q1="How do I call {np}?"), self.assertRaisesRegex(SystemExit, "line-101: wordings, facts or tests have changed"):
                hands_over()
            self.assertEqual(hands_over(), got)
            for name in calibration.LINES:              # now no rate stores the facts
                for lr in (1e-4, 2e-4, 4e-4):
                    training(name, lr, (*good[:3], .9, *good[4:]))
            result(lr=None, note="no rate stores the facts: this model is not used for E01")
            with self.assertRaisesRegex(SystemExit, "no learning rate passed"):
                hands_over()
            path = data / "line-102" / "sha256.json"            # the line was built again, with other questions
            path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), "wording": "another"}), encoding="utf-8")
            (data / "line-102" / "wording").write_text("")
            shared.write(path, path.read_text(encoding="utf-8").replace('"another"', f'"{shared.fingerprint(data / "line-102" / "wording")}"'))
            with self.assertRaisesRegex(SystemExit, "line-102: trained on other data"):
                hands_over()


class Driver(unittest.TestCase):
    def test_every_finished_training_is_compared_with_the_card(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            folder, run = build.build(1, root / "work")[0], root / "runs" / "fixed" / "line-001"
            rows = {s: [{"id": f"corr/vet/{s}", "stem": "", "other": "Somebody", "clean": True, "with_new": {}}] for s in (0, 648)}
            card = {"settings": SETTINGS, "data": {"line-001": shared.checksums(folder)}, "arms": ["fixed", "mix"], "checkpoints": [0, 648], "keep": "162,324",
                    "plan": {"fixed": {"line-001": {str(s): shared.plan_id(x) for s, x in rows.items()}}}}
            files = [*(f"{k}-{s}.{end}" for s in (0, 648) for k, end in (("answers", "jsonl"), ("swap", "jsonl"), ("depth", "json"))),
                     *(f"adapter-{s}.safetensors" for s in (162, 324, 648))]
            done = lambda arm="fixed", **changes: run_lines.done(run, {**card, **changes}, folder, arm)
            self.assertFalse(done())
            run.mkdir(parents=True)
            for f in files:
                shared.write(run / f, "something")
            for s, x in rows.items():
                shared.write_rows(run / f"swap-{s}.jsonl", x)
            self.assertFalse(done(), "without its record a training is not finished")
            about = json.loads(stat("fixed", folder, run=run))
            about["files"] = {f: shared.fingerprint(run / f) for f in files}
            record = lambda **args: shared.write(run / "stat.json", json.dumps({**about, "args": {**about["args"], **args}}))
            record()
            self.assertTrue(done())
            for k, v, want in (("checkpoints", "648", "has the checkpoints 648"), ("keep", "162", "keep"), ("save_adapters", 0, "save_adapters")):
                record(**{k: v})
                with self.subTest(k), self.assertRaisesRegex(SystemExit, f"training: {want}$"):
                    done()
            for f in files:                             # a record that does not know one of the files
                shared.write(run / "stat.json", json.dumps({**about, "files": {k: v for k, v in about["files"].items() if k != f}}))
                with self.subTest(f), self.assertRaisesRegex(SystemExit, f"training: {f}$"):
                    done()
            for k, v, want in (("line", "line-002", "calls itself line-002"), ("examples", 5183, "used another number of examples"),
                               ("loss", about["loss"][:-1], "did not write down the loss of all rounds")):
                shared.write(run / "stat.json", json.dumps({**about, k: v}))
                with self.subTest(k), self.assertRaisesRegex(SystemExit, f"training: {want}$"):
                    done()
            record()
            self.assertEqual((run_lines.marks_of(card, "fixed"), run_lines.marks_of(card, "mix")), ([0, 648], [648]))
            for k in SETTINGS:
                with self.subTest(k), self.assertRaisesRegex(SystemExit, f"fixed/line-001 is not the registered training: {k}$"):
                    done(settings={**SETTINGS, k: "another"})
            with self.assertRaisesRegex(SystemExit, "training: data$"):
                done(data={"line-001": {}})
            with self.assertRaisesRegex(SystemExit, "training: ran as arm fixed$"):
                done("mix")
            for s in (0, 648):
                with self.assertRaisesRegex(SystemExit, f"training: swap-{s}.jsonl does not follow the registered plan of scoring$"):
                    done(plan={"fixed": {"line-001": {**card["plan"]["fixed"]["line-001"], str(s): "0"}}})
            shared.write(run / "adapter-648.safetensors", "somethinG")
            with self.assertRaisesRegex(SystemExit, "training: adapter-648.safetensors$"):
                done()
            (run / "answers-0.jsonl").unlink()
            with self.assertRaisesRegex(SystemExit, "answers-0.jsonl, adapter-648|adapter-648.safetensors, answers-0"):
                done()

    def test_other_programs_or_another_model_do_not_even_start(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(e00b, "ENGINE", pathlib.Path("engine_torch.py")), mock.patch.object(run_lines, "ENGINE", pathlib.Path("engine_torch.py")):
            root = pathlib.Path(tmp)
            (root / "model").mkdir()
            shared.write(root / "model" / "config.json", "{}")
            good = {**SETTINGS, "model": shared.model_id(root / "model")}
            for wrong, want in ((dict(engine="mlx"), "not the registered engine or model"), (dict(model=SETTINGS["model"]), "not the registered engine or model"),
                                (dict(code={**SETTINGS["code"], "engine_torch.py": "0"}), "not the registered ones"), (dict(code={}), "not the registered ones")):
                shared.write(root / "card.json", json.dumps({"settings": {**good, **wrong}, "lines": [1], "arms": ["fixed", "mix"]}))
                with self.subTest(wrong), mock.patch("sys.argv", ["run_lines", *(str(root / x) for x in ("card.json", "model", "work", "out"))]), \
                        self.assertRaisesRegex(SystemExit, want):
                    run_lines.main()
                self.assertFalse((root / "work").exists() or (root / "out").exists())

    def test_nothing_starts_by_itself_on_the_shared_machine(self):
        with mock.patch.object(e00b, "ENGINE", pathlib.Path("engine_mlx.py")):
            for prefix in ([], ["nice"], ["python", "impolite.py", "2"], ["python", "/tmp/polite.py", "2"], ["python", "tests/polite.py", "2"]):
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
