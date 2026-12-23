"""Tests of the registration files, of the driver's checks and of the figures. The numbers are made up.

    python -m unittest tests.test_figures
"""
import collections
import contextlib
import io
import itertools
import json
import pathlib
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as xml
from fractions import Fraction
from unittest import mock

from slad import analyse, build, build_cure, calibration, e00b, figures, register, run_lines, shared, wording, world
from tests import test_reference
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
            one = register.register("E01", root / "work", used, 1.5, tok=toy)
            two = register.register("E02", root / "work", one["settings"], first=one)
            three = register.register("E03", root / "cure", one["settings"], first=one, tok=toy)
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
                    register.register(card, root / "again", used, first=first, tok=toy if card == "E03" else None)
            self.assertEqual((one["wordings"]["q1"], one["wordings"]["say"], "calibration" in one), (world.TEST_QUESTIONS["q1"], world.SAYBACK, False))
            evidence = {"line-101": {"agreement_A": .97}}
            self.assertEqual(register.register("E01", root / "work", used, 1.5, evidence=evidence, tok=toy), {**one, "calibration": evidence})
            for card, first, tok in (("E01", None, None), ("E02", one, toy), ("E03", one, None)):
                with self.subTest(tokenizer=card), self.assertRaisesRegex(SystemExit, "tokenizer"):
                    register.register(card, root / "again", used, 1.5 if card == "E01" else None, first, tok=tok)
            with self.assertRaisesRegex(SystemExit, "programs that train and answer have changed"):
                register.register("E01", root / "work", {**used, "code": {**used["code"], "shared.py": "0"}}, 1.5, tok=toy)
            self.assertEqual(one["lines"], list(range(1, 13)))
            for wrong in (dict(least=None), dict(least=0.0), dict(least=float("nan")), dict(least=float("inf")),
                          *(dict(settings={**used, k: v}) for k, v in dict(system="Another one", rank=16, scale=2.0, warmup=0, steps=640, lr=0.0, loras=189, dtype="float16").items()),
                          dict(settings={**used, "tests": "closed,corr"}), dict(settings={k: v for k, v in used.items() if k != "machine"}),
                          dict(settings={**used, "batch": None})):
                with self.subTest(wrong=list(wrong)), self.assertRaises(SystemExit):
                    register.register("E01", root / "work", wrong.get("settings", used), wrong.get("least", 1.5), tok=toy)

    def test_the_repetition_with_another_model(self):
        """E04: seven projections of 24 blocks, its own rate, least signal and wordings; facts, training examples, programs and machine of E01."""
        with tempfile.TemporaryDirectory() as tmp:
            root, toy = pathlib.Path(tmp), Toy()
            build.build(1, root / "any")
            used = {**analyse.settings_of(json.loads(stat("mix", root / "any" / "line-001", tests=shared.TESTS))), "loras": 196}
            one = register.register("E01", root / "work", used, 1.5, tok=toy)
            other = {**used, "engine": "mlx", "loras": 168, "lr": 2e-4, "model": {"folder": "any", **register.SMOLLM2}, "stop_tokens": [2], "system": wording.SYSTEMS["s1"]}
            other["code"] = shared.code_id("mlx")
            one["settings"].update(engine="mlx", code=other["code"])
            same = {k: other[k] for k in ("model", "engine", "code", "versions", "machine")}
            library = [test_reference.file(**same), test_reference.file("torch", model=other["model"])]
            with mock.patch.multiple(world, SYSTEM=wording.SYSTEMS["s1"], SAYBACK=wording.SAYBACK["u"]), \
                    mock.patch.dict(world.TEST_QUESTIONS, q1=wording.QUESTIONS["a"], q2=wording.QUESTIONS["b"]):
                four = register.register("E04", root / "other", other, 0.7, one, tok=toy, reference=library)
                self.assertNotEqual(four["data"]["line-001"]["tests.jsonl"], one["data"]["line-001"]["tests.jsonl"], "the wordings of this test must differ from those of E01")
                self.assertEqual((four["card"], four["least_push"], four["settings"], four["wordings"]["q1"]), ("E04", 0.7, other, wording.QUESTIONS["a"]))
                self.assertEqual({k: four[k] for k in ("lines", "arms", "checkpoints", "keep")}, {k: one[k] for k in ("lines", "arms", "checkpoints", "keep")})
                self.assertEqual({arm: list(x) for arm, x in four["plan"].items()}, {"fixed": LINES, "mix": LINES})
                self.assertEqual(list(four["reference"]), ["the same best first token", "its log-probability"])
                self.assertEqual(world.TEST_QUESTIONS["q1"], wording.QUESTIONS["a"], "building the tests of E01 again must not leave its wordings behind")
                moved = {**one, "data": {**one["data"], LINES[4]: {**one["data"][LINES[4]], "tests.jsonl": "0"}}}      # a test that was changed after E01
                far = test_reference.file("torch", 1.0, model=other["model"])
                for first, settings, least, files, said in (
                        (one, {**other, "loras": 196}, .7, library, "projections"), (one, other, None, library, "least signal"), (None, other, .7, library, "registration of E01"),
                        (one, {**other, "model": {**other["model"], "model.safetensors": "0"}}, .7, library, "not the model that the card of E04 names"),
                        (one, other, .7, None, "publisher's library"), (one, other, .7, [library[0], far], "publisher's library failed"), (one, other, .7, library[:1] * 2, "engine of the study"),
                        (one, {**other, "machine": "another"}, .7, library, "another machine"), (moved, other, .7, library, "not the lines and tests of E01"),
                        ({**one, "settings": {**one["settings"], "batch": 1}}, other, .7, library, "differ in batch")):       # the complete list: test_between.py
                    with self.subTest(said=said), self.assertRaisesRegex(SystemExit, said):
                        register.register("E04", root / "again", settings, least, first, tok=toy, reference=files)
            for card in ("E01", "E02", "E03"):
                with self.subTest(card=card), self.assertRaisesRegex(SystemExit, "projections"):
                    register.register(card, root / "again", {**used, "loras": 168}, 1.5 if card == "E01" else None, None if card == "E01" else one, tok=None if card == "E02" else toy)

    def test_the_plan_cannot_be_left_out(self):
        for words in (["E01", "work"], ["E03", "work"], ["E04", "work"], ["E02", "work", "--tokenizer", "model"]):
            run = subprocess.run([sys.executable, "-m", "slad.register", *words], cwd=e00b.ROOT, capture_output=True, text=True)
            self.assertIn("E02 needs no --tokenizer, the other cards do", run.stderr)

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

    @mock.patch.multiple(world, SYSTEM=wording.SYSTEMS["s1"], SAYBACK=wording.SAYBACK["u"])
    @mock.patch.dict(world.TEST_QUESTIONS, q1=wording.QUESTIONS["a"], q2=wording.QUESTIONS["b"])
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

            def check(run="lr-0.0001/line-101", results=9, good=True, record=None):
                shared.write(runs / "checked.json", json.dumps({"run": run, "record": record or shared.fingerprint(runs / run / "stat.json"),
                                                                "results": [[f"check {i}", good or i != 4, "."] for i in range(results)]}))

            def trial(best=(1, 1, .9)):
                """First trial of the wordings. best: for the first two questions and the others, the share of the 48 facts that every prompt accepts."""
                rows = [{**r, "text": r["new"] if r["place"] != "none" and i % 48 < 48 * best[min("abcdef".find(q) % 6, 2)] else "I don't know."}
                        for s, q, part in wording.cells(data / "line-101") for i, (r, _) in enumerate(sorted(part, key=lambda x: (x[0]["place"], x[0]["word"])))]
                order = [r for _, _, part in wording.cells(data / "line-101") for r, _ in part]
                texts = {tuple(r[k] for k in ("system", "question", "slot", "word", "place")): r["text"] for r in rows}
                shared.write_rows(runs / "wording.jsonl", [{**r, "text": texts[tuple(r[k] for k in ("system", "question", "slot", "word", "place"))]} for r in order])
                shared.write(runs / "choice.json", json.dumps(wording.choose(shared.read(runs / "wording.jsonl"), data / "line-101", show=lambda *_: None)))
            trial()
            check()
            about = {**{k: SETTINGS[k] for k in ("engine", "versions", "machine", "model")}, "code": {**SETTINGS["code"], **shared.code_id("torch", "wording.py")}}
            shared.write(runs / wording.RECORD, json.dumps(about))
            with calibration.lines_with("Another system.", "Who is {np}?", "And {np}?", "What about {np}?", calibration.LINES) as built:
                other = {n: shared.checksums(built / n) for n in calibration.LINES}
            here = {n: shared.checksums(data / n) for n in calibration.LINES}
            for name in calibration.LINES:              # only the tests depend on the wordings, so the order of the questions can be computed at any time
                self.assertEqual({k for k in here[name] if here[name][k] != other[name][k]}, {"tests.jsonl"})
            self.assertEqual({n: shared.checksums(build.build(int(n[-3:]), pathlib.Path(tmp) / "again")[0]) for n in calibration.LINES}, here, "the wordings are as before")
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
            with self.assertRaisesRegex(SystemExit, "step 2 of E00b: lr-0.0001/line-101 as it is now has not passed"):      # its record has changed since the check
                hands_over()
            check()
            got = hands_over()
            # and its lead is just a tenth of its push, so that ten percent less would lose them all
            self.assertEqual((got["lr"], got["band"], got["stat"]["args"]["arm"]), (1e-4, 1, "mix"))
            self.assertAlmostEqual(got["least"], good[5] * 1.5 / 4, 9)
            self.assertEqual((got["untrained_lowest_prompt"], got["pipeline_checked_on"], got["runs"]),
                             ({q: 1 for q in world.TEST_QUESTIONS.values()}, "lr-0.0001/line-101",
                              [f"{d}/{n}" for d in ("base-01", "lr-0.0001", "lr-5e-05") for n in calibration.LINES]))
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
                    with self.subTest(change, run=name), self.assertRaisesRegex(SystemExit, "wordings were chosen with other things" if name.startswith("base") and want == others and set(change) & {"machine", "code"} else
                                                                                              want + (name if want == others else "")):
                        hands_over()
                record("line-102", lr, step)
            self.assertEqual(hands_over(), got)
            for wrong in (dict(run="base-01/line-101"), dict(run="lr-0.0001/line-102"), dict(run="lr-5e-05/line-101"), dict(results=8), dict(good=False), dict(record="0")):
                check(**wrong)
                with self.subTest(checked=wrong), self.assertRaisesRegex(SystemExit, "step 2"):
                    hands_over()
            (runs / "checked.json").unlink()
            with self.assertRaisesRegex(SystemExit, "step 2"):
                hands_over()
            check()
            path, one_prompt = runs / "base-01" / "line-102" / "answers-0.jsonl", {t["id"] for t in shared.read(data / "line-102" / "tests.jsonl")
                                                                                  if (t["test"], t.get("place"), t.get("word"), t.get("q")) == ("corr", "note", "w2", "q1")}
            before = path.read_bytes()
            for spoilt, fine in ((9, True), (10, False)):               # of the 96 facts: 90.6% and 89.6% are left. Then the next question should have been tried
                lose = set(sorted(one_prompt)[:spoilt])
                shared.write_rows(path, [{**r, "text": "" if r["id"] in lose else r["text"]} for r in map(json.loads, before.decode().splitlines())])
                record("line-102", 0, 0)
                with self.subTest(spoilt=spoilt):
                    if fine:
                        self.assertAlmostEqual(hands_over()["untrained_lowest_prompt"][world.TEST_QUESTIONS["q1"]], 87 / 96)
                    else:
                        with self.assertRaisesRegex(SystemExit, "base-12"):
                            hands_over()
            path.write_bytes(before)
            record("line-102", 0, 0)
            self.assertEqual(hands_over(), got)
            choice = json.loads((runs / "choice.json").read_text(encoding="utf-8"))
            for wrong in ({**choice, "questions": choice["questions"][1::-1] + choice["questions"][2:]}, {**choice, "say": wording.SAYBACK["w"]}, {**choice, "system": "Another one"}):
                shared.write(runs / "choice.json", json.dumps(wrong))
                with self.subTest(wrong), self.assertRaisesRegex(SystemExit, "step 1 of E00b: system prompt or order"):
                    hands_over()
            shared.write(runs / "choice.json", json.dumps(choice))
            lines = shared.read(runs / "wording.jsonl")
            for wrong in (lines[:-1], lines[1:], lines + lines[-1:], [{**lines[0], "new": "Another"}, *lines[1:]]):
                shared.write_rows(runs / "wording.jsonl", wrong)
                with self.assertRaisesRegex(SystemExit, "answers for the choice of the wordings are not complete"):
                    hands_over()
            shared.write_rows(runs / "wording.jsonl", lines)
            for wrong, odd in ((dict(engine="mlx"), "engine"), (dict(model={}), "model"), (dict(machine="another"), "machine"), (dict(versions={}), "versions"),
                               (dict(code={**about["code"], "world.py": "0"}), "world.py"), (dict(code={**about["code"], "wording.py": "0"}), "wording.py"), (dict(code=SETTINGS["code"]), "wording.py")):
                shared.write(runs / wording.RECORD, json.dumps({**about, **wrong}))
                with self.subTest(odd), self.assertRaisesRegex(SystemExit, f"chosen with other things than are used now: .*{odd}"):
                    hands_over()
            shared.write(runs / wording.RECORD, json.dumps(about))
            result(base="base-02")
            with self.assertRaisesRegex(SystemExit, "do not choose the wordings of the folder"):
                hands_over()
            result()
            planned = lambda names: calibration.scored_as_planned(Toy(), runs, data, names)
            planned(got["runs"])
            for run in ("base-01/line-101", "lr-5e-05/line-102"):
                path = next((runs / run).glob("swap-*.jsonl"))
                before = path.read_bytes()
                shared.write_rows(path, [{**r, "other": "Somebody"} if "other" in r else r for r in map(json.loads, before.decode().splitlines())])
                with self.assertRaisesRegex(SystemExit, f"{run}: swap-.*jsonl does not follow the registered plan"):
                    planned(got["runs"])
                path.write_bytes(before)
            with mock.patch.dict(world.TEST_QUESTIONS, q1="How do I call {np}?"), self.assertRaisesRegex(SystemExit, "the wordings are not those that E00b has chosen"):
                hands_over()
            self.assertEqual(hands_over(), got)
            path, extra = data / "line-102" / "sha256.json", data / "line-102" / "wording"          # both trainings used a line that was built in another way
            before = path.read_bytes()
            extra.write_text("")
            path.write_text(json.dumps({**json.loads(before), "wording": shared.fingerprint(extra)}), encoding="utf-8")
            for lr in (1e-4, 5e-5):
                record("line-102", lr)
            with self.assertRaisesRegex(SystemExit, "line-102: facts or tests have changed since the calibration"):
                hands_over()
            path.write_bytes(before)
            extra.unlink()
            for lr in (1e-4, 5e-5):
                record("line-102", lr)
            self.assertEqual(hands_over(), got)
            for name in calibration.LINES:              # now no rate stores the facts
                for lr in (1e-4, 2e-4, 4e-4):
                    training(name, lr, (*good[:3], .9, *good[4:]))
            result(lr=None, note="no rate stores the facts: this model is not used for E01")
            with self.assertRaisesRegex(SystemExit, "no learning rate passed"):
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
            me, other = sys.executable, shutil.which("git")
            for prefix in ([], ["nice"], [me, "impolite.py", "2"], [me, "/tmp/polite.py", "2"], [me, "tests/polite.py", "2"], [me, "other.py", "slad/polite.py", "2"], ["slad/polite.py"],
                           ["slad/polite.py", "2"], [me, "-u"], [me, "slad/polite.py"], [me, "slad/polite.py", "-u"], [me, "slad/polite.py", "2", "2"], [me, "-u", "-u", "slad/polite.py", "2"],
                           [me, "-c", "slad/polite.py", "2"], ["no-such-program", "slad/polite.py", "2"], [other, "slad/polite.py", "2"]):
                with self.subTest(prefix), self.assertRaisesRegex(SystemExit, "polite"):
                    e00b.Driver("model", "work", prefix)
            for prefix in ([me, "slad/polite.py", "2"], [me, "-u", str(e00b.ROOT / "slad" / "polite.py"), "10"]):
                self.assertEqual(e00b.Driver("model", "work", prefix).prefix, prefix)
        with mock.patch.object(e00b, "ENGINE", pathlib.Path("engine_torch.py")):
            e00b.Driver("model", "work", [])


    def test_choice_of_the_wordings(self):
        """The lines must be built with the pair that is used, also if another one was tried last."""
        for lowest, asked, folder in (((.9, .9, 1), [[0, 1]], "base-01"), ((.89, .95, .97), [[0, 1], [1, 2]], "base-12"), ((.95, .89, .8), [[0, 1], [0, 2], [0, 1]], "base-01"),
                                      ((.7, .85, .75), [[0, 1], [1, 2]], None), ((.79, .85, .79), [[0, 1]], None)):
            with self.subTest(lowest), tempfile.TemporaryDirectory() as tmp, mock.patch.object(e00b, "ENGINE", pathlib.Path("engine_torch.py")):
                seen, driver = [], e00b.Driver("model", tmp, [])
                driver.out.mkdir()
                shared.write(driver.out / "choice.json", json.dumps({"system": "", "questions": ["x", "y", "z"], "say": ""}))
                with mock.patch.object(driver, "ask_base", lambda c, pair: (seen.append(pair), [lowest[k] for k in pair])[1]):
                    if folder:
                        with contextlib.redirect_stdout(io.StringIO()) as said:
                            self.assertEqual(driver.wordings(), driver.out / folder)
                        self.assertEqual((seen, "do not reach" in said.getvalue()), (asked, False))
                    else:
                        with self.assertRaisesRegex(SystemExit, "fewer than two questions reach 80%"):
                            driver.wordings()


    def trial(self, folder, about=None, **changes):
        """What stands on the disk after the trial of the wordings and both runs of the untrained model."""
        same = {k: SETTINGS[k] for k in ("engine", "versions", "machine", "model")}
        folder.mkdir(exist_ok=True)
        shared.write(folder / "wording-stat.json", json.dumps({**same, "code": {**SETTINGS["code"], "wording.py": "1"}, **(about or {})}))
        for run, n in itertools.product(("base-01", "lr-0.0001"), e00b.LINES):
            (folder / run / n).mkdir(parents=True, exist_ok=True)
            shared.write(folder / run / n / "stat.json", json.dumps({**same, "code": SETTINGS["code"], **(changes if n == "line-102" else {})}))

    def test_shares_of_the_untrained_model(self):
        """Equal numbers of facts are equal shares, in whichever groups they are. Other programs or another model than in the trial stop the driver."""
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(e00b, "ENGINE", pathlib.Path("engine_torch.py")), mock.patch.object(e00b, "write") as written, \
                contextlib.redirect_stdout(io.StringIO()):
            driver, c = e00b.Driver("model", tmp, []), {"system": "s", "questions": ["x", "y"], "say": "z"}
            by = lambda *hits: {f"accept_{g}": Fraction(h, 24) for g, h in zip("ABCD", hits)}
            of = lambda one, two: {f"{k}_{place}_{word}_{q}": v for q, hits in (("q1", one), ("q2", two)) for k, v in by(*hits).items() for place in ("turn", "note") for word in ("w1", "w2")}
            good = of((24,) * 4, (24,) * 4)
            self.trial(driver.out)
            with mock.patch.multiple(driver, build=lambda: None, engine=lambda *a: None):
                for one, two in (((21, 21, 22, 22), (21, 21, 21, 23)), ((19, 24, 24, 19), (24, 19, 21, 22)), ((23, 22, 21, 20), (20, 22, 22, 22))):
                    for order in (((one, two), None), (None, (one, two))):          # the lowest of both lines
                        with mock.patch.object(driver, "numbers", lambda *_: {n: of(*x) if x else good for n, x in zip(e00b.LINES, order)}):
                            self.assertEqual(driver.ask_base(c, [0, 1]), (Fraction(86, 96), Fraction(86, 96)))
                low = {**good, "accept_B_note_w2_q2": Fraction(13, 24)}
                with mock.patch.object(driver, "numbers", lambda *_: {"line-101": good, "line-102": low}):
                    self.assertEqual(driver.ask_base(c, [0, 1]), (1, Fraction(85, 96)))
                    self.assertEqual(json.loads(written.call_args.args[1]), {"system": "s", "q1": "x", "q2": "y", "say": "z"})
                    for changes, odd in ((dict(model={}), "model"), (dict(engine="mlx"), "engine"), (dict(versions={}), "versions"), (dict(machine="another"), "machine"),
                                         (dict(code={**SETTINGS["code"], "world.py": "0"}), "world.py")):
                        self.trial(driver.out, **changes)
                        with self.subTest(odd), self.assertRaisesRegex(SystemExit, f"other things than base-01/line-102: {odd}$"):
                            driver.ask_base(c, [0, 1])
                        with self.subTest(odd), mock.patch.object(driver, "check") as check, self.assertRaisesRegex(SystemExit, f"other things than lr-0.0001/line-102: {odd}$"):
                            driver.rate(e00b.START)         # a training too, and before the next one starts
                        self.assertEqual(check.call_count, 1)
                    self.trial(driver.out, dict(model={}))
                    with self.assertRaisesRegex(SystemExit, "other things than base-01/line-101: model$"):
                        driver.ask_base(c, [0, 1])

    def test_numbers_are_exact(self):
        """They are computed in another process and come back as they were."""
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(e00b, "ENGINE", pathlib.Path("engine_torch.py")):
            driver, rng = e00b.Driver("model", tmp, []), random.Random(3)
            for n in e00b.LINES:
                build.build(int(n[-3:]), driver.work)
                (driver.out / "base-01" / n).mkdir(parents=True)
                shared.write_rows(driver.out / "base-01" / n / "answers-0.jsonl", [
                    {"id": t["id"], "text": rng.choice((t["new"], t["new"], t["old"], "I don't know."))} for t in shared.read(driver.work / n / "tests.jsonl") if t["test"] == "corr"])
                shared.write(driver.out / "base-01" / n / "stat.json", json.dumps({"data": shared.checksums(driver.work / n)}))
            numbers = driver.numbers(driver.out / "base-01", 0)
            for n in e00b.LINES:
                by = collections.defaultdict(list)
                for r in analyse.grade(driver.work / n, driver.out / "base-01" / n, 0):
                    by[r["group"], r["place"], r["word"], r["q"]].append(r["class"] == "new")
                self.assertEqual((len(by), {len(v) for v in by.values()}), (32, {24}))
                for (g, *prompt), v in by.items():
                    self.assertEqual(numbers[n]["_".join(("accept", g, *prompt))], Fraction(sum(v), 24))

    def test_the_check_belongs_to_its_training(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(e00b, "ENGINE", pathlib.Path("engine_torch.py")):
            driver, ran = e00b.Driver("model", tmp, []), []
            record, passed = driver.out / "lr-0.0001" / "line-101" / "stat.json", driver.out / "checked.json"
            record.parent.mkdir(parents=True)

            def run(script, *args):
                ran.append((script.name, *args))
                shared.write(args[-1], json.dumps({"record": shared.fingerprint(record)}))
            with mock.patch.object(driver, "run", run):
                for text, times in (("first", 1), ("first", 1), ("second", 2), ("second", 2)):      # the training was replaced
                    shared.write(record, text)
                    driver.check()
                    self.assertEqual(len(ran), times)
            self.assertEqual(ran, [("check.py", "model", pathlib.Path(tmp), record.parent.parent, "line-101", passed)] * 2)

    def test_answers_of_two_starts_do_not_mix(self):
        """The trial of the wordings goes on only with the model, programs and machine that began it. The engine here is never started."""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            about = {k: SETTINGS[k] for k in ("engine", "code", "versions", "machine", "model")}
            engine = mock.Mock(Engine=mock.Mock(side_effect=RuntimeError("the engine starts")), identity=lambda path: about)
            folder, out = build.build(101, root / "work")[0], root / "wording.jsonl"

            def start():
                with mock.patch.dict("sys.modules", engine=engine), mock.patch("sys.argv", ["wording.py", "model", str(folder), str(out), str(root / "choice.json")]):
                    wording.main()
            for change in (lambda: None, lambda: None, lambda: shared.write_rows(out, [])):              # a new trial, one that ended before its first cell, one that goes on
                change()
                with self.assertRaisesRegex(RuntimeError, "the engine starts"):
                    start()
            self.assertEqual(json.loads((root / wording.RECORD).read_text(encoding="utf-8")), {**about, "code": {**about["code"], "wording.py": shared.code_id("torch", "wording.py")["wording.py"]}})
            for k in about:
                was, about[k] = about[k], {**about[k], "x": "0"} if isinstance(about[k], dict) else "mlx" if k == "engine" else "another"
                with self.subTest(k), self.assertRaisesRegex(SystemExit, "answers of another model, machine or program") if k != "code" else self.assertRaisesRegex(RuntimeError, "starts"):
                    start()             # the checksums of the programs are taken here and not from the engine
                about[k] = was
            (root / wording.RECORD).unlink()            # answers from nobody knows where
            with self.assertRaisesRegex(SystemExit, "answers of another model, machine or program"):
                start()
            self.assertFalse((root / wording.RECORD).exists())


    def test_order_of_the_wordings_is_exact(self):
        """Two questions with equally many accepted corrections, spread in another way, are tied and keep their order. Before version 3.12, Python added
        numbers as the function below does, so that their order depended on the machine."""
        def plain(xs, total=0):
            for x in xs:
                total = total + x
            return total
        self.assertNotEqual(plain(k / 48 for k in (39, 40, 39, 41)), plain(k / 48 for k in (39, 40, 40, 40)))
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(wording, "sum", plain, create=True):
            folder = build.build(101, tmp)[0]
            for one, two in (((39, 40, 39, 40), (39, 39, 40, 40)), ((39, 40, 39, 41), (39, 40, 40, 40)), ((39, 40, 40, 40), (39, 40, 39, 41))):
                rows = []
                for s, q, part in wording.cells(folder):
                    hits, seen = dict(zip([(p, w) for p in ("turn", "note") for w in world.UPDATES], {"a": one, "b": two}.get(q, (30,) * 4))), {}
                    for r, _ in part:
                        k = r["place"], r["word"]
                        seen[k] = seen.get(k, 0) + 1
                        rows.append({**r, "text": r["new"] if k in hits and seen[k] <= hits[k] else "I don't know."})
                self.assertEqual(wording.choose(rows, folder, show=lambda *_: None)["questions"][:2], [wording.QUESTIONS["a"], wording.QUESTIONS["b"]])


class Search(unittest.TestCase):
    """Steps 3 and 4 of E00b. The rates are 3e-5, 5e-5, 1e-4, 2e-4 and 4e-4; the search begins at 1e-4."""

    def test_the_rules(self):
        good, weak = (.99, .99, .8), (.9, .9, .8)                       # recall of B, recall of C, accepted corrections of A
        self.assertEqual(e00b.GRID[e00b.START], 1e-4)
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


    def test_the_rule_for_the_wordings(self):
        """Two questions that reach 90%, tried two at a time in their order, or else the two best ones if they reach 80%, now as a pair."""
        for lowest, asked, pair in (((.9, .9, 1), ["01"], "01"), ((.89, .95, .97), ["01", "12"], "12"), ((.95, .89, .97), ["01", "02"], "02"),
                                    ((.89, .88, .9, .9), ["01", "23"], "23"), ((.89, .88, .9, .87, .91), ["01", "23", "24"], "24"),
                                    ((.89, .88, .9, .87), ["01", "23", "02"], "02"), ((.8, .95, .7, .75), ["01", "12", "13", "01"], "01"), ((.79, .95, .7), ["01", "12"], None),
                                    ((.85, .85, .85, .85), ["01", "23", "01"], "01"), ((.8, .8), ["01"], "01"), ((.95, .1), ["01"], None), ((.7, .85, .81, .1), ["01", "23", "12"], "12"),
                                    ((.7, .85, .95, .1, .8, .2), ["01", "23", "24", "25", "12"], "12"), ((.7, .85, .95), ["01", "12"], "12"), ((.8, .7, .95), ["01", "02"], "02"),
                                    ((.8, .8, .1), ["01", "02", "01"], "01")):
            tried = []
            with self.subTest(lowest):
                got, seen = e00b.pick(len(lowest), lambda two: (tried.append("".join(map(str, two))), [lowest[k] for k in two])[1])
                self.assertEqual((tried, got and "".join(map(str, got))), (asked, pair))
                self.assertEqual(seen, {int(k): lowest[int(k)] for k in "".join(asked)})
        # the first question passes and fails when it is asked again; the last one must still be tried
        tried, answers = [], iter(((.9, .7), (.89, .7), (.7, .7), (.89, .95)))
        self.assertEqual(e00b.pick(6, lambda two: (tried.append(two), next(answers))[1])[0], [0, 5])
        self.assertEqual(tried, [[0, 1], [0, 2], [3, 4], [0, 5]])
        again = iter(((.89, .85), (.85, .7), (.89, .79)))
        self.assertEqual(e00b.pick(4, lambda two: next(again)), (None, {0: .89, 1: .79, 2: .85, 3: .7}), "the pair that is used must hold, not only its parts")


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
