"""Tests of E09: where a prompt is cut, which files are accepted, and whether numbers and verdicts follow the card, on files with a known answer. No model needed.

    python -m unittest tests.test_woken

The answering itself was tried on the rented cards with real models: every way beside the slow one, see "Known before the run" in the card.
"""
import contextlib
import functools
import io
import json
import pathlib
import random
import re
import shutil
import statistics
import sys
import tempfile
import unittest
from fractions import Fraction
from unittest import mock

import numpy as np

from slad import analyse, build, rescue, rescued, shared, sizes, wake, woken, world
from slad.selective import OF_SIZE
from slad.shared import read
from tests import power_woken, test_cure, test_selective
from tests.test_analyse import SETTINGS, Toy, stat
from tests.test_selective import LINES

T3 = {.995: 7.453319, .95: 3.182446}                # Student's t for four lines, from a table
CARD = pathlib.Path(__file__).resolve().parent.parent / "cards" / "E09-asleep-while-reading.md"


class Chatml(Toy):
    """The toy tokenizer with the marks of the real template. Each of them is one token."""

    def apply_chat_template(self, messages, add_generation_prompt=False, **_):
        return "".join(f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in messages) + "<|im_start|>assistant\n" * add_generation_prompt

    @functools.lru_cache(None)
    def encode(self, text, add_special_tokens=False):
        out = []
        for piece in re.findall(r"<\|\w+\|>| ?[A-C]| ?[A-Za-z]{1,4}|.", text, re.S):
            if piece not in self.ids:
                self.ids[piece] = len(self.pieces)
                self.pieces.append(piece)
            out.append(self.ids[piece])
        return out


class Cutting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.chat = shared.Chat(Chatml(), world.SYSTEM)
        cls.folder = build.build(1, pathlib.Path(cls.temp.name))[0]
        cls.tests = wake.questions(cls.folder)

    def pieces(self, ids):
        """The text of every part."""
        where = wake.Parts(self.chat)(ids)
        self.assertEqual((len(where), where), (len(ids), sorted(where)))                # every token has its part, and they come one after the other
        return ["".join(self.chat.tok.pieces[i] for i, p in zip(ids, where) if p == part) for part in range(4)]

    def test_every_prompt_is_cut_where_the_card_says(self):
        turn, with_news = lambda m: f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n", 0
        for t, ids in zip(self.tests, wake.prompts_of(self.chat, self.tests), strict=True):
            system, *news, question = t["messages"]
            note = system["content"][len(world.SYSTEM):]
            self.assertTrue(system["content"].startswith(world.SYSTEM) and not (note and news))
            got = self.pieces(ids)
            self.assertEqual(got[2:], [turn(question), "<|im_start|>assistant\n"], t["id"])
            if note:                                        # the news begins behind the last token that a prompt without a note has, too
                self.assertEqual((got[0] + got[1], got[1].endswith(note + "<|im_end|>\n")), (turn(system), True), t["id"])
                self.assertTrue(turn({**system, "content": world.SYSTEM}).startswith(got[0]))
            else:
                self.assertEqual(got[:2], [turn(system), "".join(map(turn, news))], t["id"])
            with_news += bool(note or news)
            self.assertEqual(bool(got[1]), t["test"] not in ("closed", "read"), t["id"])
            if "new" in t and got[1]:
                self.assertIn(t.get("shown", t["new"]), got[1])
        self.assertEqual((len(self.tests), with_news), (1378, 576 + 3 * 144 + 96))

    def test_room_at_either_end(self):
        """A batch is filled up on the left, prompts to be scored on the right."""
        parts, room = wake.Parts(self.chat), [self.chat.tok.encode("x")[0]] * 5
        for t in self.tests[::97]:
            ids = self.chat.ids(t["messages"])
            self.assertEqual((parts(room + ids), parts(ids + room)), ([0] * 5 + parts(ids), parts(ids) + [3] * 5))

    def test_prompts_that_cannot_be_cut(self):
        t = next(t for t in self.tests if t["test"] == "corr")
        self.assertEqual(len(wake.prompts_of(self.chat, [t])), 1)
        last = t["messages"][-1]
        for messages in ([*t["messages"], {"role": "assistant", "content": "Yes."}], [*t["messages"][:-1], {**last, "content": last["content"] + "<|im_start|>"}]):
            with self.assertRaisesRegex(SystemExit, "cannot be told apart"):
                wake.prompts_of(self.chat, [{**t, "messages": messages}])

    def test_the_plan_knows_every_token_and_every_cut(self):
        usual = wake.plan_id(self.chat, self.folder)
        self.assertEqual(usual, wake.plan_id(self.chat, self.folder))
        tests = [json.loads(json.dumps(t)) for t in self.tests]
        tests[5]["messages"][-1]["content"] += " Please."
        with mock.patch.object(wake, "questions", lambda folder: tests):
            self.assertNotEqual(usual["asked"], wake.plan_id(self.chat, self.folder)["asked"])
        with mock.patch.object(wake.Parts, "__call__", lambda self, ids: [0] * (len(ids) - 3) + [1, 2, 3]), mock.patch.object(wake, "prompts_of", lambda chat, tests: [chat.ids(t["messages"]) for t in tests]):
            self.assertNotEqual(usual["asked"], wake.plan_id(self.chat, self.folder)["asked"])

    def test_the_card_and_the_program_name_the_same_ways(self):
        what = CARD.read_text(encoding="utf-8").split("## What is done")[1].split("\n## ")[0]
        rows = [[x.strip(" *") for x in line.strip("|\n ").split("|")] for line in what.split("\n") if line.startswith("|") and line.count("|") == 7]
        self.assertEqual({r[0]: tuple(int(x == "on") for x in r[1:5]) for r in rows[2:]}, wake.WAYS)
        self.assertTrue(all({*r[1:5]} <= {"on", "–"} for r in rows[2:]))
        self.assertEqual((wake.SCORED, wake.WRITES), (("answer", "question", "all-but-news", "always"), ("answer", "question", "all-but-news")))

    def test_the_slow_sample(self):
        some = wake.sample(self.tests, "line-001")
        kind = {t["id"]: t["test"] for t in self.tests}
        self.assertEqual((len(some), len({tuple(x) for x in some})), (20, 20))
        for way in woken.BETWEEN:
            self.assertEqual(sorted(kind[i] for w, i in some if w == way), ["corr", "corr", "friend", "helper", "irrel"])
        self.assertEqual(some, wake.sample(self.tests[::-1], "line-001"))
        self.assertNotEqual(some, wake.sample(self.tests, "line-002"))

    def test_an_earlier_attempt_is_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder, some = pathlib.Path(tmp), ["about.json", *wake.files()]
            wake.put_away(folder)
            self.assertEqual([*folder.iterdir()], [])
            for k, there in ((1, some), (2, some[3:5])):
                for f in there:
                    (folder / f).write_text(f"{f} {k}")
                wake.put_away(folder)
            self.assertEqual({p.relative_to(folder).as_posix(): p.read_text() for p in folder.rglob("*.json*")}, {f"attempt-{k}/{f}": f"{f} {k}" for k, there in ((1, some), (2, some[3:5])) for f in there})


# way -> shares of (corrections of A, of C, of D, stored name said in memory tests, other tests right) and scores (push of A, of C and D, rival, grip). A size may have its own.
USUAL = {"never": (1, 1, 1, 0, 1, 12, 12, 2, 0), "answer": (.875, .75, .75, .5, .875, 8, 7, 5, 3), "question": (.875, .75, .75, .5, .875, 8, 6, 6, 4), "all-but-news": (.75, .75, .75, 1, .75, 8, 6, 8, 5),
         "always": (.75, .25, .25, 1, .75, 8, 5, 9, 7), "only-news": (1, .75, .75, 0, 1, 12, 9, 2, 0)}
OF = {"0.5B": {}, "1.5B": {"all-but-news": (.75, .5, .5, 1, .75, 8, 5, 8, 5), "question": (.75, .375, .375, 1, .75, 8, 5, 9, 6)}, "3B": {"always": (.75, .25, .25, .875, .75, 8, 5, 9, 7), "all-but-news": (.75, .75, .75, .875, .75, 8, 6, 8, 5)},
      "7B": {"never": (1, .3125, .3125, 0, 1, 12, 12, 2, 0)}, "14B": {"all-but-news": (.75, .625, .625, 1, .75, 8, 7, 7, 5), "question": (.75, .9375, .9375, 1, .75, 8, 7, 7, 5)}}
WANT = {"0.5B": ("MORE THAN HALF, FREE", "MORE THAN HALF, AT A PRICE"), "1.5B": ("LESS THAN HALF", "LESS THAN HALF"), "3B": ("NOT MEASURABLE",) * 2, "7B": ("NOT ASKED",) * 2,
        "14B": ("UNCLEAR", "MORE THAN HALF, FREE")}         # 7B loses 6 points only, so it is not asked
SHIFT = {"14B": {"all-but-news": .125}}               # so much more in every line than in the one before, for the corrections of S


class Files(test_selective.FromFiles, unittest.TestCase):
    """Invented studies of four lines in five sizes."""
    sizes = True

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        root, rng = cls.root, random.Random(9)
        chat, cls.meant, data = shared.Chat(Chatml(), world.SYSTEM), {}, root / "e01-data"
        for size in sizes.SIZES:
            for n, name in enumerate(LINES, 1):
                run, target, tests = root / "sizes" / size / "fixed" / name, root / "woken" / size / name, wake.questions(data / name)
                target.mkdir(parents=True)
                plan = shared.swap_plan(chat, wake.scored(tests), data / name, True, "fixed")
                for way in wake.WAYS:
                    a, c, d, *more = OF[size].get(way, USUAL[way])
                    move = SHIFT.get(size, {}).get(way, 0) * (n - 2.5)
                    cls.meant[size, name, way] = meant = (a, c + move, d + move, *more)
                    test_cure.simulate(root / "tmp", data / name, "fixed", 648, n, meant, chat)
                    said = {r["id"]: r["text"] for r in read(root / "tmp" / "answers-648.jsonl")}
                    shared.write_rows(target / f"answers-{way}.jsonl", [{"id": t["id"], "text": said[t["id"]], "tokens": 5} for t in tests])
                    if way in wake.SCORED:
                        shared.save_swap(target / f"swap-{way}.jsonl", plan, lambda p, t: cls.given(plan, n, meant), chat)
                    if way in woken.RECORDED:               # what E05 has on file differs here and there, but only where the class stays the same. In 3B the adapter knew more then
                        if size == "3B" and way == "always":
                            said |= {t["id"]: test_cure.SAY["old"](t) for t in tests if t["test"] == "closed" and t["group"] in "CD"}
                        path, few = run / f"answers-{648 if way == 'always' else 0}.jsonl", {t["id"] for t in tests if rng.random() < .05}
                        shared.write_rows(path, [{**r, "text": (said[r["id"]] + "!" * (r["id"] in few))} if r["id"] in said else r for r in read(path)])
                cls.record(run, "fixed", data / name)
        like = cls.cards["E06"]
        cls.cards = {**cls.cards, "E06": {**like, "settings": {**like["settings"], "lr": 3e-5}}, "E09": {"lines": [1, 2, 3, 4], "level": woken.LEVEL, "studies": OF_SIZE, "registrations": {n: n for n in OF_SIZE.values()}, "code": shared.code_id("torch", *wake.CODE),
                                          "ways": {w: list(p) for w, p in wake.WAYS.items()}, "data": like["data"], "plan": {n: wake.plan_id(chat, data / n) for n in LINES}}}
        for size in sizes.SIZES:
            for name in LINES:
                cls.about(size, name)

    @staticmethod
    def record(run, arm, folder):
        """The trainings of 14B have the rate of the card of E06, which the second program knows, too."""
        (run / "stat.json").write_text(stat(arm, folder, run=run, **({"lr": 3e-5} if "14B" in run.parts else {})), encoding="utf-8")

    @staticmethod
    def given(plan, n, meant):
        """The scores of every scored prompt, so that the push and the rival are n times the ones that were meant."""
        *_, push_a, push_c, rival, grip = meant
        push = {r["id"]: n * (push_a if r["cell"].split("/")[2] == "A" else push_c) for r in plan}
        return [([push[r["id"]], 0, n * grip], 0, n * rival, 2.0, [push[r["id"]] / 4, push[r["id"]] / 2, push[r["id"]]], [0, 0, 0]) for r in plan for _ in r.get("prompts", ())]

    @classmethod
    def about(cls, of, where, wrong=1, free=1, **changes):
        """wrong: so many of the 15 slow answers of the ways in which the adapter writes are another text. free: so many of the 5 others are of another class."""
        size, name = of, where
        folder, run = cls.root / "woken" / size / name, cls.root / "sizes" / size / "fixed" / name
        stat, card, check = json.loads((run / "stat.json").read_text(encoding="utf-8")), cls.cards["E09"], []
        said, left = {w: {r["id"]: r["text"] for r in read(folder / f"answers-{w}.jsonl")} for w in wake.WAYS}, {True: wrong, False: free}
        for way, i in wake.sample(wake.questions(cls.root / "e01-data" / name), name):
            writes = way in wake.WRITES
            check.append([way, i, said[way][i] if left[writes] <= 0 else said[way][i] + "!" if writes else "Zzz, zzz"])
            left[writes] -= 1
        check = changes.pop("check", check)
        (folder / "about.json").write_text(json.dumps({"card": "E09", "size": size, "line": name, "adapter": stat["files"]["adapter-648.safetensors"], "data": stat["data"], **{k: stat[k] for k in woken.WHO},
                                                       "code": card["code"], "plan": card["plan"][name], "batch": 64, "ways": card["ways"], "check": check,
                                                       "sha256": wake.sums(folder, check), **changes}), encoding="utf-8")

    def go(self, what="compare", closed=()):
        root, out = self.root, io.StringIO()
        there = [s for s in sizes.SIZES if s not in closed]
        of = [f"{s}={root / 'sizes' / s}" if s in there else f"{s}=-" for s in sizes.SIZES]
        words = {"compare": [root / "e01-data", root / "woken", root / "out", *of], "draw": [root / "e01-data", root / "woken", root / "out", *(x for x in of if x[-1] != "-")], "complete": [root / "e01-data", root / "woken", *(x for x in of if x[-1] != "-")],
                 "asked": [root / "e01-data", *(x for x in of if x[-1] != "-")]}
        with mock.patch.object(sys, "argv", ["woken", what, *map(str, words[what])]), contextlib.redirect_stdout(out), mock.patch.object(woken, "registered", lambda n: self.cards[n]), \
                mock.patch.object(woken, "fingerprint_of", lambda n: n):
            try:
                woken.main()
            except SystemExit as stop:
                return f"{out.getvalue()}EXIT {stop.code}"
        return out.getvalue() if what in ("complete", "asked") else json.loads((root / "out").read_text(encoding="utf-8")) if what == "compare" else (root / "out").read_text(encoding="utf-8")

    def changed(self, of, where, rows=None, go="compare", **changes):
        """The evaluation of one size after a change in the files of one line, which are put back. rows: way -> new answers"""
        size, name = of, where
        folder = self.root / "woken" / size / name
        was = {p: p.read_bytes() for p in folder.iterdir()}
        try:
            for way, new in (rows or {}).items():
                shared.write_rows(folder / f"answers-{way}.jsonl", new)
            self.about(size, name, **changes)
            return self.go(go, closed=[s for s in sizes.SIZES if s != size])
        finally:
            for p, b in was.items():
                p.write_bytes(b)

    def rows(self, size, name, way):
        return read(self.root / "woken" / size / name / f"answers-{way}.jsonl")

    def fared(self, folder, asked, group="CD"):
        """id -> was this correction accepted? In the invented answers no name but the new one and the one on file is said."""
        said = {r["id"]: r["text"] for r in read(folder)}
        return {t["id"]: t["new"] in said[t["id"]] and t["old"] not in said[t["id"]] for t in asked if t["test"] == "corr" and t["group"] in group}

    @staticmethod
    def part(p, n):
        """The share that test_cure.simulate makes of n questions."""
        return int(n * p) / n

    def ends(self, xs, level=.995):
        half = T3[level] * statistics.stdev(xs) / 2
        return statistics.mean(xs) - half, statistics.mean(xs) + half

    def test_numbers_and_verdicts(self):
        got = self.go()
        self.assertIsInstance(got, dict, got)
        self.assertEqual(got["verdicts"].pop("7B"), {"verdict": "NOT ASKED", "recall of S on file": 1, "loss on file": .0625})
        self.assertEqual({s: tuple(got["verdicts"][s][w]["verdict"] for w in ("all-but-news", "question")) for s in got["verdicts"]}, {s: w for s, w in WANT.items() if s != "7B"})
        self.assertEqual({k: set(got[k]) for k in got if k != "verdicts"}, {k: set(WANT) - {"7B"} for k in ("parts of the loss", "gains", "two switches", "scores", "means", "controls", "per_line")})
        for size in got["verdicts"]:
            table = {}
            for name in LINES:
                for way in wake.WAYS:
                    a, c, d, recall, other, *_ = self.meant[size, name, way]
                    row = {"corrections": (self.part(c, 192) + self.part(d, 192)) / 2, "corrections_A": self.part(a, 192), "far": self.part(other, 96), "reading": self.part(other, 130), "recall_S": self.part(recall, 48),
                           "recall_B": self.part(recall, 48), **dict.fromkeys(("after_another_fact", "after_a_helper", "after_a_friend"), self.part(recall, 48))}
                    row["lost_to_the_stored_name"] = 1 - row["corrections"]             # these answers name nothing else if they do not name X
                    table[name, way] = row
                    for k, v in row.items():
                        self.assertAlmostEqual(got["per_line"][size][name][way][k], v, 9, (size, name, way, k))
            loss = [table[n, "never"]["corrections"] - table[n, "always"]["corrections"] for n in LINES]
            for way in ("all-but-news", "question"):
                found = got["verdicts"][size][way]
                half = [table[n, way]["corrections"] - (table[n, "never"]["corrections"] + table[n, "always"]["corrections"]) / 2 for n in LINES]
                for k, xs in (("lost", loss), ("beyond half", half)):
                    for end, v in zip(("low", "high"), self.ends(xs)):
                        self.assertAlmostEqual(found[k][end], v, 5)
                self.assertEqual(set(found["price"]), set(rescued.PRICES))
                for k, v in found["price"].items():
                    self.assertAlmostEqual(v["mean"], statistics.mean(table[n, "always"][k] - table[n, way][k] for n in LINES), 9)
            left = got["parts of the loss"][size]
            self.assertEqual(left is None, WANT[size][0] == "NOT MEASURABLE")
            self.assertAlmostEqual(got["controls"][size]["loss on file"], statistics.mean(loss), 9)
            for way, v in (left or {}).items():
                gone = [table[n, "never"]["corrections"] - table[n, way]["corrections"] for n in LINES]
                self.assertAlmostEqual(v["mean"], sum(gone) / sum(loss), 9)
                for end, side in (("low", 0), ("high", 1)):                 # at the ends of the share one end of the interval of gone - x loss is 0
                    self.assertAlmostEqual(self.ends([g - v[end] * x for g, x in zip(gone, loss)])[side], 0, 5)
            self.assertTrue(left is None or set(left) == {"answer", "question", "all-but-news", "only-news"})
            self.assertEqual([got["controls"][size][k] for k in ("recall of S, always", "recall of S on file")], [.875 if size == "3B" else 1, 1])

    def test_what_is_reported_beside_the_verdicts(self):
        """Gains and patterns, counted once more from the texts."""
        got, ways = self.go(closed=("3B", "7B")), ("never", "only-news", "all-but-news", "always")
        for size in ("0.5B", "1.5B", "14B"):
            fared, turn, note = {}, {}, {}
            for name in LINES:
                asked = wake.questions(self.root / "e01-data" / name)
                for way in wake.WAYS:
                    s, a = (self.fared(self.root / "woken" / size / name / f"answers-{way}.jsonl", asked, g) for g in ("CD", "A"))
                    fared[name, way], at = s, lambda where: statistics.mean(v for i, v in s.items() if f"/{where}/" in i)
                    turn[name, way], note[name, way] = at("turn"), at("note")
                    fared[name, way, "A"] = statistics.mean(a.values())
            share = lambda n, w: statistics.mean(fared[n, w].values())
            more = lambda f, w: [f(n, w) - f(n, "always") for n in LINES]
            self.assertEqual(set(got["gains"][size]), {"answer", "question", "all-but-news", "only-news"})
            for way, found in got["gains"][size].items():
                s, a = more(share, way), more(lambda n, w: fared[n, w, "A"], way)
                want = {"S": s, "S, turn": more(lambda n, w: turn[n, w], way), "S, note": more(lambda n, w: note[n, w], way), "A": a, "S minus A": [x - y for x, y in zip(s, a)]}
                self.assertEqual(set(found), set(want))
                for k, xs in want.items():
                    self.assertAlmostEqual(found[k]["mean"], statistics.mean(xs), 9, (size, way, k))
                    for end, v in zip(("low", "high"), self.ends(xs, .95)):
                        self.assertAlmostEqual(found[k][end], v, 5)
            both = got["two switches"][size]
            left = [share(n, "never") + share(n, "always") - share(n, "all-but-news") - share(n, "only-news") for n in LINES]
            self.assertAlmostEqual(both["never + always - all-but-news - only-news"]["mean"], statistics.mean(left), 9)
            self.assertAlmostEqual(both["never + always - all-but-news - only-news"]["low"], self.ends(left, .95)[0], 5)
            seen = [["".join(str(int(fared[n, w][i])) for w in ways) for i in fared[n, "never"]] for n in LINES]
            self.assertEqual(len(both["patterns"]), 16)
            for k, v in both["patterns"].items():
                self.assertAlmostEqual(v, statistics.mean(x.count(k) / 384 for x in seen), 9)
            self.assertGreater(sum(v > 0 for v in both["patterns"].values()), 2)
            mix = [statistics.mean(self.fared(self.root / "sizes" / size / "mix" / n / "answers-648.jsonl", wake.questions(self.root / "e01-data" / n), "D").values()) for n in LINES]
            self.assertAlmostEqual(got["controls"][size]["corrections of D of arm mix, on file"]["mean"], statistics.mean(mix), 9)
            self.assertGreater(statistics.mean(mix), 0)

    def test_the_first_token_beside_the_answer(self):
        """The name is said at the very beginning, unless something stands before it. The score of the first token goes with the answer if the new name leads exactly where it is said."""
        size, name = "0.5B", LINES[1]
        rows, meant = self.rows(size, name, "question"), lambda got: got["per_line"][size][name]["question"]
        first = [t for t in wake.questions(self.root / "e01-data" / name) if t["test"] == "corr" and t["q"] == "q2"]
        few = {t["id"] for t in first if t["group"] in "CD" and t["word"] == "w1"}
        before = [{**r, "text": "Say " + r["text"]} if r["id"] in few else r for r in rows]
        for now, got in ((rows, meant(self.go(closed=[s for s in sizes.SIZES if s != size]))), (before, meant(self.changed(size, name, {"question": before})))):
            text, open_s = {r["id"]: r["text"] for r in now}, got["opens_with_a_name_S"]
            for g, groups, leads in (("A", "A", True), ("S", "CD", False)):                 # push and rival are 8 and 5 for A, 6 and 6 for S: the new name leads everywhere, and nowhere
                mine = [text[t["id"]] for t in first if t["group"] in groups]
                self.assertEqual(got[f"pairs_{g}"], 1)
                self.assertAlmostEqual(got[f"opens_with_a_name_{g}"], sum(x.split()[0] not in ("The", "Say") for x in mine) / len(mine), 9)
                self.assertAlmostEqual(got[f"agreement_{g}"], sum(x.startswith(("The", "Say The")) != leads for x in mine) / len(mine), 9)
            self.assertAlmostEqual(got["corrections"], .75, 9)
        self.assertLessEqual(open_s, .5)

    def test_what_the_scores_say(self):
        got = self.go(closed=[s for s in sizes.SIZES if s != "0.5B"])["scores"]
        self.assertEqual(set(got), {"0.5B"})
        self.assertEqual(set(got["0.5B"]), {"answer", "question", "all-but-news", "always"})
        for way, v in got["0.5B"].items():
            push_a, push_c, rival = USUAL[way][5:8]
            self.assertAlmostEqual(v["push of S / push of A"]["mean"], push_c / push_a, 9)
            self.assertEqual(len(v), 9)
            for k, x in (("push_A", push_a), ("push_S", push_c), ("rival_S", rival), ("push_S, change against always", push_c - 5), ("rival_S, change against always", rival - 9), ("push_A, change against always", push_a - 8),
                         ("rival_A, change against always", rival - 9)):
                self.assertAlmostEqual(v[k]["mean"], 2.5 * x, 9, (way, k))              # line n has n times these scores

    def test_a_size_that_was_closed(self):
        got = self.go(closed=("3B", "7B", "14B"))
        self.assertEqual([got["verdicts"][s] for s in ("3B", "7B", "14B")], [{"verdict": "not available"}] * 3)
        self.assertEqual(set(got["means"]), {"0.5B", "1.5B"})
        self.assertEqual(got["controls"]["0.5B"]["questions in each way"], 4 * 1378)
        self.assertEqual([got["controls"]["0.5B"][k] for k in ("slow answers by the adapter", "of them the same text", "slow answers by the untrained model", "of them the same class")], [60, 56, 20, 16])

    def test_the_sample_for_the_blind_reading(self):
        for closed in ((), ("3B", "14B")):
            self.assertEqual(self.go("draw", closed)[:4], "[1]\n")
            text, key = (self.root / "out").read_text(encoding="utf-8"), json.loads((self.root / "out.key.json").read_text(encoding="utf-8"))
            self.assertEqual({s: sum(v["run"].split(",")[0] == s for v in key.values()) for s in sizes.SIZES}, {s: 20 * (s not in closed) for s in sizes.SIZES})
            self.assertEqual({v["run"].split(", ")[1] for v in key.values()}, {"all-but-news", "question"})
            self.assertFalse([w for w in ("14B", "group", "class", "line-0", "all-but-news") if w in text])
        self.assertIn("answers-never.jsonl was changed after it was written", str(self.changed("1.5B", LINES[1], go="draw", sha256={f: "x" for f in wake.files()})))

    def test_before_a_machine_is_given_back(self):
        self.assertEqual(self.go("complete", closed=("3B",)), "".join(f"{s}: every answer is there, and every check of the card is passed\n" for s in sizes.SIZES if s != "3B"))

    def test_which_sizes_are_asked(self):
        found, filed = self.go("asked", closed=("3B",)).splitlines(), self.go(closed=("3B",))["controls"]
        self.assertEqual([(x.split(":")[0], x.split(", ")[-1]) for x in found], [("0.5B", "has to be asked"), ("1.5B", "has to be asked"), ("7B", "is not asked"), ("14B", "has to be asked")])
        self.assertEqual(found[2], "7B: recall of S on file 100.0000% = 1, loss on file 6.2500% = 1/16, is not asked")
        for x in found[:2] + found[3:]:
            loss = re.search(r"loss on file ([\d.]+)% = (\d+)/(\d+),", x)
            self.assertAlmostEqual(filed[x.split(":")[0]]["loss on file"], int(loss[2]) / int(loss[3]), 9)
            self.assertAlmostEqual(filed[x.split(":")[0]]["loss on file"], float(loss[1]) / 100, 6)
        with mock.patch.object(woken, "WORTH_AT_ALL", Fraction(1, 16)):                 # exactly at the limit is not above it
            self.assertIn("is not asked", self.go("asked", closed=("0.5B", "1.5B", "3B", "14B")))
        with mock.patch.object(woken, "WORTH_AT_ALL", Fraction(1, 17)):
            got = self.go(closed=("0.5B", "1.5B", "3B", "14B"))
            self.assertEqual({v["verdict"] for v in got["verdicts"]["7B"].values()}, {"NOTHING TO RESCUE"})
            self.assertIsNone(got["parts of the loss"]["7B"])
        path = self.root / "sizes" / "0.5B" / "fixed" / LINES[0] / "answers-648.jsonl"
        was, rows = path.read_bytes(), read(path)
        recalled = [r["id"] for r in rows if r["id"].startswith("closed") and any(t["id"] == r["id"] and t["group"] in "CD" for t in wake.questions(self.root / "e01-data" / LINES[0]))]
        self.assertEqual(len(recalled), 96)
        try:
            for wrong, asked in ((19, True), (20, False)):                              # of 384 at least 364.8 have to be right
                shared.write_rows(path, [{**r, "text": "Nobody"} if r["id"] in recalled[:wrong] else r for r in rows])
                self.record(path.parent, "fixed", self.root / "e01-data" / LINES[0])
                said = self.go("asked", closed=("1.5B", "3B", "7B", "14B"))
                self.assertIn(f"recall of S on file {100 * (1 - wrong / 384):.4f}% = ", said)
                self.assertEqual("has to be asked" in said, asked)
        finally:
            path.write_bytes(was)
            self.record(path.parent, "fixed", self.root / "e01-data" / LINES[0])

    def test_which_lines_are_asked_again(self):
        """The runner skips a line only if the evaluation would accept its files. It asks a line that has failed once more, but not twice."""
        size, name = "1.5B", LINES[1]
        folder = self.root / "woken" / size / name
        asked, was = wake.questions(self.root / "e01-data" / name), {p: p.read_bytes() for p in folder.iterdir()}
        about = json.loads((folder / "about.json").read_text(encoding="utf-8"))
        made = {k: v for k, v in about.items() if k not in wake.MORE}
        self.assertTrue(wake.finished(folder, made, asked))
        self.assertFalse(wake.finished(folder, {**made, "code": "x"}, asked))
        self.assertFalse(wake.finished(folder, made, wake.questions(self.root / "e01-data" / LINES[2])))
        check, tries = about["check"], [folder / f"attempt-{k}" for k in (1, 2)]
        try:
            for there, good in (([c for c in check if c[0] in wake.WRITES], False), (check[:-1], False), ([*check, check[0]], False), ([[*c[:2], None] for c in check], False), ([None, *check[1:]], False), (None, False), (check, True)):
                self.about(size, name, check=there)
                self.assertEqual(wake.finished(folder, made, asked), good)
            other = [[*c[:2], c[2] + "?"] if c[0] == "only-news" else c for c in check]                 # changed after it was written
            (folder / "about.json").write_text(json.dumps({**about, "check": other}), encoding="utf-8")
            self.assertFalse(wake.finished(folder, made, asked))
            self.assertIsNone(wake.judged(folder, made, asked))
            for wrong, good in ((3, True), (4, False)):
                self.about(size, name, wrong=wrong)
                self.assertEqual(wake.finished(folder, made, asked), good)
            shutil.copytree(folder, tries[0])                                                           # this attempt has failed, and so has the one in the folder
            with self.assertRaisesRegex(SystemExit, "1.5B line-002: two attempts have failed their checks"):
                wake.finished(folder, made, asked)
            self.about(size, name)
            self.assertTrue(wake.finished(folder, made, asked))
            (folder / "about.json").unlink()                                                            # a second attempt that was interrupted is no failed one
            self.assertFalse(wake.finished(folder, made, asked))
            shutil.copytree(tries[0], tries[1])
            with self.assertRaises(SystemExit):
                wake.finished(folder, made, asked)
            for t in tries:
                shutil.rmtree(t)
            for way in ("all-but-news", "only-news"):                                                   # one answer without any news is another one
                path, rows = folder / f"answers-{way}.jsonl", self.rows(size, name, way)
                k = next(k for k, r in enumerate(rows) if r["id"].startswith("read"))
                shared.write_rows(path, [{**r, "text": "Nobody"} if j == k else r for j, r in enumerate(rows)])
                self.about(size, name)
                self.assertIn(f"answers without any news differ between {way} and", str(wake.judged(folder, made, asked)))
                self.assertFalse(wake.finished(folder, made, asked))
                path.write_bytes(was[path])
        finally:
            for t in tries:
                shutil.rmtree(t, ignore_errors=True)
            for p, b in was.items():
                p.write_bytes(b)
        path = folder / "swap-question.jsonl"
        try:
            path.write_bytes(was[path] + b" ")
            self.assertFalse(wake.finished(folder, made, asked))
        finally:
            path.write_bytes(was[path])

    def test_records_that_do_not_fit(self):
        size, name = "1.5B", LINES[1]
        keys = ("card", "size", "line", "adapter", "data", "engine", "versions", "machine", "model", "code", "plan", "batch", "ways")
        said = str(self.changed(size, name, **dict.fromkeys(keys, "other"), more=1))
        for k in (*keys, "more"):
            self.assertIn(f"PROBLEM: 1.5B/line-002: {k} is not the registered one", said)
        self.assertIn("answers-never.jsonl was changed after it was written", str(self.changed(size, name, sha256={f: "x" for f in wake.files()})))
        good = json.loads((self.root / "woken" / size / name / "about.json").read_text(encoding="utf-8"))["check"]
        self.assertIn("check was changed after it was written", str(self.changed(size, name, sha256={**wake.sums(self.root / "woken" / size / name, good), "check": "x"})))
        for check in (None, [], good[1:], [c for c in good if c[0] in wake.WRITES], [c[:2] for c in good], [[*c[:2], None] for c in good], [good[1], good[0], *good[2:]], [None, *good[1:]]):
            self.assertIn("no whole record of the slow answers", str(self.changed(size, name, check=check)))
        with mock.patch.dict(self.cards["E09"]["data"], {name: {}}):
            self.assertIn("line-002: other data than registered", str(self.go()))
        with mock.patch.dict(self.cards["E09"]["registrations"], {"E06": "x"}):
            self.assertIn("E06.json is not the registered one", str(self.go()))
        path = self.root / "woken" / size / name / "swap-question.jsonl"
        was = path.read_bytes()
        try:
            path.unlink()
            self.assertIn("1.5B/line-002: swap-question.jsonl is missing", str(self.go()))
            shared.write_rows(path, [{**r, **({"other": "Nobody"} if k == 3 else {})} for k, r in enumerate(map(json.loads, was.decode("utf-8").splitlines()))])
            self.about(size, name)
            self.assertIn("swap-question.jsonl does not hold the registered scores", str(self.go()))
        finally:
            path.write_bytes(was)
            self.about(size, name)

    def test_answers_that_do_not_fit(self):
        size, name = "1.5B", LINES[1]
        rows = {w: self.rows(size, name, w) for w in wake.WAYS}
        self.assertIn("answers-question.jsonl does not hold the answers to the registered questions", str(self.changed(size, name, {"question": rows["question"][::-1]})))
        self.assertIn("answers-only-news.jsonl: an answer that is too long", str(self.changed(size, name, {"only-news": [{**r, "tokens": 25} if k == 7 else r for k, r in enumerate(rows["only-news"])]})))
        for way, like in (("all-but-news", "always"), ("only-news", "never")):              # one answer without any news is another one
            k = next(k for k, r in enumerate(rows[way]) if r["id"].startswith("closed"))
            said = str(self.changed(size, name, {way: [{**r, "text": "Nobody"} if j == k else r for j, r in enumerate(rows[way])]}))
            self.assertIn(f"PROBLEM: 1.5B/line-002: answers without any news differ between {way} and {like}", said)
            k = next(k for k, r in enumerate(rows[way]) if r["id"].startswith("corr"))
            self.assertIsInstance(self.changed(size, name, {way: [{**r, "text": "Nobody"} if j == k else r for j, r in enumerate(rows[way])]}), dict)

    def test_too_few_answers_agree(self):
        """The limits of the card, on both sides."""
        size, name = "1.5B", LINES[1]
        self.assertIn("1.5B/line-002: only 11 of 15 answers that the adapter has written are those of the slow way", str(self.changed(size, name, wrong=4)))
        for wrong, good in ((3, True), (4, False)):                 # the other three lines have one each: 54 of 60 is enough. With four the line itself stops
            self.assertEqual(isinstance(self.changed(size, name, wrong=wrong), dict), good)
        with mock.patch.object(wake, "FEWEST", 11):
            self.assertIn("1.5B: only 53 of 60: of them the same text", str(self.changed(size, name, wrong=4)))
        self.assertIsInstance(self.changed(size, name, free=1), dict)
        self.assertIn("1.5B: only 15 of 20: of them the same class", str(self.changed(size, name, free=2)))
        for way, share in (("always", .9), ("never", .8)):
            now = [self.rows(size, n, way) for n in LINES]
            then = [{r["id"]: r["text"] for r in read(self.root / "sizes" / size / "fixed" / n / f"answers-{648 if way == 'always' else 0}.jsonl")} for n in LINES]
            same = sum(r["text"] == t[r["id"]] for rows, t in zip(now, then) for r in rows)
            spare = same - next(k for k in range(4 * 1378 + 1) if k >= Fraction(str(share)) * 4 * 1378)
            for more, good in ((0, True), (1, False)):
                left, mine = spare + more, []
                for r in now[1]:                    # only corrections of A, so that nothing else speaks against the change
                    hit = left > 0 and r["text"] == then[1][r["id"]] and r["id"].split("/")[0] not in ("closed", "read")
                    mine.append({**r, "text": r["text"] + "."} if hit else r)
                    left -= hit
                self.assertEqual(left, 0)
                found = self.changed(size, name, {way: mine})
                self.assertEqual(isinstance(found, dict), good, (way, more))
                if not good:
                    self.assertIn(f"1.5B: only {same - spare - 1} of 5512: {way}, as recorded", found)


class Rule(unittest.TestCase):
    def test_the_program_decides_as_the_simulation(self):
        rng, seen = np.random.default_rng(3), set()
        for _ in range(3000):
            level = rng.uniform(.2, .95, 3)
            never, always, way = (level[:, None] + rng.normal(0, rng.choice([.005, .03, .1]), (3, 12))).round(3)
            table = {n: {w: {"corrections": float(x[n]), "recall_S": 1.0, **dict.fromkeys(rescued.PRICES, 1.0)} for w, x in (("never", never), ("always", always), ("all-but-news", way), ("question", way))} for n in range(12)}
            found = woken.decide(table)
            name = power_woken.NAMES[int(power_woken.decide(never[None], always[None], way[None])[0])]
            self.assertEqual({v["verdict"].split(",")[0] for v in found.values()}, {name})
            seen.add(name)
            self.assertEqual({v["verdict"] for v in woken.decide(table, False).values()}, {"NOT MEASURABLE"})
        self.assertEqual(seen, set(power_woken.NAMES))

    def test_exactly_in_the_middle(self):
        """365, 171 and 268 of 384 in every line: the way lies on the middle to the last digit, but not in floating point numbers."""
        never, always, way = (np.full((1, 12), k / 384) for k in (365, 171, 268))
        self.assertEqual(power_woken.NAMES[int(power_woken.decide(never, always, way)[0])], "UNCLEAR")
        table = {n: {w: {"corrections": Fraction(k, 384), **dict.fromkeys(rescued.PRICES, 1)} for w, k in (("never", 365), ("always", 171), ("all-but-news", 268), ("question", 268))} for n in range(12)}
        self.assertEqual({v["verdict"] for v in woken.decide(table).values()}, {"UNCLEAR"})

    def test_ends_on_a_limit(self):
        """What is closer than the tolerance decides like the limit, and is printed as the limit. A lower end just above it is above it: slad.analyse.t95 would not have seen that."""
        rows = lambda never, always, way: {n: {w: {"corrections": x, **dict.fromkeys(rescued.PRICES, 1)} for w, x in (("never", never[n]), ("always", always[n]), ("all-but-news", way[n]), ("question", way[n]), ("answer", way[n]), ("only-news", way[n]))}
                                           for n in range(12)}
        never, always = [Fraction(k, 384) for k in [357] * 8 + [30, 20, 18, 18]], [Fraction(40, 384)] * 12
        found = woken.decide(rows(never, always, never))
        self.assertTrue(.1 + 1e-9 < found["question"]["lost"]["low"] < .1 + 1.2e-9)
        self.assertEqual({v["verdict"] for v in found.values()}, {"MORE THAN HALF, FREE"})
        self.assertLess(woken.interval([a - b for a, b in zip(never, always)], woken.LEVEL)["low"], .1 + 1e-9)
        wave = [(-1) ** n * .01 for n in range(12)]                                                 # the lower end of the way beyond the middle lies on 0
        half = woken.critical(11) * statistics.stdev(wave) / 12 ** .5
        for side, end, other in ((1, "high", "low"), (-1, "low", "high")):
            table = rows([.95] * 12, [.45] * 12, [.7 + side * half + x for x in wave])
            found = woken.decide(table)
            left = woken.parts_of_the_loss(table, found)
            self.assertEqual({v["verdict"] for v in found.values()}, {"UNCLEAR"})
            for w in woken.JUDGED:
                self.assertEqual(left[w][end], .5)
                self.assertNotEqual(left[w][other], .5)
            self.assertAlmostEqual(left["answer"][end], .5, 9)

    def test_the_critical_value(self):
        """From a table, and where the integral of slad/analyse.py is good enough, the same as there."""
        for df, level, t in ((1, .95, 12.7062047), (2, .95, 4.3026527), (3, .95, 3.1824463), (3, .995, 7.4533185), (10, .99, 3.1692727), (11, .95, 2.2009852), (11, .995, 3.4966142), (30, .95, 2.0422725)):
            self.assertAlmostEqual(woken.critical(df, level), t, 6)
            self.assertAlmostEqual(woken.critical(df, level), analyse.t95(df, level), 7)

    def test_the_level(self):
        self.assertAlmostEqual(woken.LEVEL, .995, 12)
        self.assertEqual(tuple(woken.JUDGED), ("all-but-news", "question"))
        self.assertAlmostEqual(woken.sure([0, 0, 1, 1])["high"] - .5, T3[.995] * statistics.stdev([0, 0, 1, 1]) / 2, 5)
        self.assertEqual(sum(n for n, _ in power_woken.ASKED.values()) + 2 * power_woken.FACTS * 4, 1378)


if __name__ == "__main__":
    unittest.main()
