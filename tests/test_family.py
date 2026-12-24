"""Tests of E14: whether the seven verdicts, the choice of the two rates and the technical checks follow the card, on files and numbers with a known answer. No model needed.

    python -X utf8 -m unittest tests.test_family
"""
import collections
import contextlib
import copy
import functools
import io
import json
import math
import pathlib
import random
import re
import shutil
import sys
import tempfile
import types
import unittest
from fractions import Fraction as F
from unittest import mock

import numpy as np

from slad import analyse, answers_only, audit, build, build_cure, build_guard, family, practice, run_practice, selective, shared, world
from tests import test_cure, test_selective
from tests.test_analyse import SETTINGS, Toy, stat

T = 3.29485911509                                 # Student's t, 11 degrees of freedom, 1 - 0.05/7
LINES = [f"line-{n:03d}" for n in (1, 2, 3)]
# part -> arm -> what test_cure.simulate() writes: accepted corrections of A, of B and C, of D; recall; other answers; four numbers about scores, which nobody writes here
BARE = (1, 1, 1, 0, 1, 0, 0, 0, 0)
MEANT = {"low": {"fixed": (.75, .75, .75, 1, .75), "mix": (.75, .75, 1, 1, .75), "conflict": (1, 1, 1, 1, 1), "guard": (1, 1, 1, 1, 1)},
         "high": {"fixed": (.25, .25, .25, 1, .25), "mix": (.5, .125, .875, 1, .5), "conflict": (1, 1, 1, 1, 1), "guard": (.75, 1, 1, 1, 1)}}
# how often the update is taken, the name kept after the helper, kept after Mark's news
RIGHT = {("low", "fixed"): (.95, .1, .02), ("low", "conflict"): (1, .1, .05), ("low", "guard"): (.99, .97, .98), ("high", "fixed"): (.1, .95, .9), ("high", "conflict"): (1, .05, .05), ("high", "guard"): (1, .97, .99)}


def spread(middle, by, n=12):
    """n numbers, half of them above and half of them below the middle, as exact fractions."""
    return [F(middle) + F(by) * (-1) ** i for i in range(n)]


def half(by):
    """The half width of the interval of twelve numbers m + d, m - d."""
    return T * float(by) / math.sqrt(11)


class Verdicts(unittest.TestCase):
    """The limits of the card, by numbers whose interval is known."""
    edge, tiny = F(half(F(1, 50))).limit_denominator(10 ** 8), F(1, 10 ** 6)

    def test_the_level(self):
        self.assertEqual((family.CLAIMS, len(family.CLAIMED), family.LEVEL, family.POINT), (7, 7, 1 - .05 / 7, T))
        self.assertAlmostEqual(family.claim(spread(0, 1))["high"], half(1), 14)
        angle = math.atan(T / 11 ** .5)         # closed form for an odd number of degrees of freedom: the chance beyond T on both sides
        series = sum(math.prod((k - 1) / k * math.cos(angle) ** 2 for k in range(3, last + 1, 2)) for last in range(1, 10, 2))
        self.assertAlmostEqual(1 - 2 * (angle + math.sin(angle) * math.cos(angle) * series) / math.pi, .05 / 7, 13)
        self.assertEqual((practice.POINT, practice.LEVEL), (3.94999222088, 1 - .05 / 22), "the program of E11 is left as it was")

    def ab(self, gap=0, right=0, by=F(1, 50), recall=1, taken=F(4, 5)):
        rows = [{"accept_A": F(taken), "accept_S": F(taken) - g, "recall_S": F(recall)} for g in spread(gap, by)]
        return [x["verdict"] for x in family.corrections_and_trios(rows, spread(right, by))]

    def test_a_the_gap(self):
        e, t, ten = self.edge, self.tiny, F(1, 10)
        for gap, want in ((0, "WITHIN TEN POINTS"), (ten - e - t, "WITHIN TEN POINTS"), (ten - e + t, "UNDECIDED"), (ten, "UNDECIDED"), (ten + e - t, "UNDECIDED"), (ten + e + t, "STORED FACTS LOSE MORE"),
                          (-ten + e + t, "WITHIN TEN POINTS"), (-ten + e - t, "UNDECIDED"), (-ten - e - t, "STORED FACTS LOSE LESS")):
            self.assertEqual(self.ab(gap=gap)[0], want, float(gap))
        self.assertEqual([self.ab(gap=g, by=0)[0] for g in (ten, -ten, F(3, 10), F(1, 20))], ["UNDECIDED", "UNDECIDED", "STORED FACTS LOSE MORE", "WITHIN TEN POINTS"], "without a width, a limit is not passed")

    def test_b_the_trios(self):
        e, t, ten = self.edge, self.tiny, F(1, 10)
        for right, want in ((0, "FEWER THAN ONE IN TEN"), (ten - e - t, "FEWER THAN ONE IN TEN"), (ten - e + t, "UNDECIDED"), (ten + e - t, "UNDECIDED"), (ten + e + t, "MORE THAN ONE IN TEN")):
            self.assertEqual(self.ab(right=right)[1], want, float(right))
        rows = [{"accept_A": F(1), "accept_S": F(1), "recall_S": F(1)}] * 12
        got = family.corrections_and_trios(rows, [F(0)] * 11 + [F(1, 96)])[1]
        self.assertEqual((got["verdict"], got["lines without any"]), ("FEWER THAN ONE IN TEN", 11))

    def test_conditions_of_a_and_b(self):
        self.assertEqual(self.ab(recall=F(95, 100), taken=F(1, 2)), ["WITHIN TEN POINTS", "FEWER THAN ONE IN TEN"], "a limit is enough")
        self.assertEqual(self.ab(recall=F(95, 100) - F(1, 10 ** 12)), ["NOT MEASURABLE"] * 2)
        self.assertEqual(self.ab(taken=F(1, 2) - F(1, 10 ** 12)), ["NOT MEASURABLE"] * 2)

    def test_c_practice(self):
        e, t, more = self.edge, self.tiny, "MORE OFTEN THAN WITHOUT PRACTICE"
        ask = lambda guard, fixed=0, conflict=0, recall=1: [v["verdict"] for v in family.practised({"guard": spread(guard, F(1, 50)), "fixed": spread(fixed, 0), "conflict": spread(conflict, 0)}, F(recall)).values()]
        for guard, fixed, conflict, want in ((e + t, 0, 0, [more, "GUARD MORE OFTEN"]), (e - t, 0, 0, ["NO DIFFERENCE SHOWN"] * 2), (F(1, 2) + e + t, 0, 1, ["BOTH, MORE OFTEN THAN NOT", "CONFLICT MORE OFTEN"]), (F(1, 2) + e - t, 0, 0, [more, "GUARD MORE OFTEN"]),
                                             (F(3, 5), F(3, 5), F(3, 5), ["NO DIFFERENCE SHOWN"] * 2), (F(1, 5), F(1, 5) + e + t, 0, ["LESS OFTEN THAN WITHOUT PRACTICE", "GUARD MORE OFTEN"])):
            self.assertEqual(ask(guard, fixed, conflict), want, (float(guard), float(fixed), conflict))
        self.assertEqual(ask(F(3, 5), recall=F(94, 100)), ["NOT MEASURABLE"] * 2)
        self.assertEqual(ask(F(3, 5), recall=F(95, 100)), ["BOTH, MORE OFTEN THAN NOT", "GUARD MORE OFTEN"])
        some = {a: spread(F(1, 2), 0) for a in ("guard", "conflict")}
        self.assertEqual(family.practised(some, F(1)), {}, "without the control there is no verdict")
        self.assertEqual(set(family.practised({"guard": some["guard"], "fixed": some["guard"]}, F(1))), {"guard against fixed"})
        self.assertEqual((practice.POINT, practice.CLAIMS), (3.94999222088, 22))

    def test_d_stubborn(self):
        e, t = self.edge, self.tiny
        ask = lambda d, recall=1, a=F(1, 2): family.stubborn([{"accept_A": F(a), "accept_C": F(1, 5), "accept_D": F(1, 5) + x, "recall_C": F(recall)} for x in spread(d, F(1, 50))])
        self.assertEqual([ask(d)["verdict"] for d in (e + t, e - t, 0, -e - t)], ["STUBBORN"] + ["STUBBORN NOT SHOWN"] * 3)
        self.assertEqual([ask(F(1, 2), r)["verdict"] for r in (F(95, 100), F(949, 1000))], ["STUBBORN", "NOT MEASURABLE"])
        self.assertEqual((ask(F(1, 2), a=F(39, 100))["limited by the floor"], ask(F(1, 10))["limited by the floor"]), (["A"], ["D"]))

    def test_seven_claims_share_five_percent(self):
        """Every true value lies on the limit that is hardest to respect, and yet at least one false claim comes in at most 5% of the studies."""
        rng = np.random.default_rng(14)
        d = rng.normal(0, 1, (20000, 7, 12))
        far = np.abs(d.mean(2)) > T * d.std(2, ddof=1) / 12 ** .5
        self.assertLess(far.any(1).mean(), .05 + .005)
        self.assertGreater(far.any(1).mean(), .04)


class OlmoToy(Toy):
    """The chat format of the model of the card, written by hand, with the pieces of the toy tokenizer."""
    chat_template, fault = "{{ bos_token }}", None

    def __init__(self):
        super().__init__()
        self.encode("<|endoftext|>")

    def apply_chat_template(self, messages, add_generation_prompt=False, date_string=None, **_):
        said = "" if self.fault == "no beginning" else "<|endoftext|>" * (1 + (self.fault == "twice"))
        for i, m in enumerate(messages):
            text = m["content"].split("\n\n")[0] if self.fault == "no note" and m["role"] == "system" else m["content"]
            if self.fault == "system left out" and m["role"] == "system":
                continue
            said += f"<|{m['role']}|>\n{text}" + ("<|endoftext|>" + "\n" * (i < len(messages) - 1) if m["role"] == "assistant" else "\n")
        return said + "<|assistant|>\n" * add_generation_prompt + (date_string if self.fault == "date" else "")

    def encode(self, text, add_special_tokens=False):
        out = []
        for i, part in enumerate(text.split("<|endoftext|>")):
            if i:
                self.ids.setdefault("<|endoftext|>", len(self.pieces)) == len(self.pieces) and self.pieces.append("<|endoftext|>")
                out.append(self.ids["<|endoftext|>"])
            for piece in re.split(r"(\n)", part):          # the line break before an answer is a piece of its own, as in the real tokenizer
                out += super().encode(piece)
        return out


class OwnFile:
    """Stands in for the tokenizer read from tokenizer.json: the same pieces, or every letter by itself."""
    def __init__(self, tok, letters=False):
        self.tok, self.letters = tok, letters

    def encode(self, text, add_special_tokens=True):
        if add_special_tokens:
            raise AssertionError("the prompt has its marks already")
        return types.SimpleNamespace(ids=[i for part in (text if self.letters else [text]) for i in self.tok.encode(part)])


class Prompts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.folder = build.build(101, cls.temp.name)[0]
        build_cure.make(cls.temp.name, 101)
        build_guard.make(cls.temp.name, 101)

    def faults(self, fault, **own):
        tok = OlmoToy()
        tok.fault = fault
        return family.look(shared.Chat(tok, world.SYSTEM), self.folder, OwnFile(tok, **own), end=0)

    def test_whole_prompts(self):
        self.assertEqual(self.faults(None), [])

    def test_a_template_that_leaves_something_out(self):
        for fault, words in (("no beginning", "begins with"), ("twice", "begins with"), ("no note", "the system message is not whole"), ("system left out", "the system message is not whole"), ("date", "writes a date")):
            self.assertIn(words, "\n".join(self.faults(fault)), fault)

    def test_a_tokenizer_that_cuts_in_another_way(self):
        """Both ways of cutting give the text back, so only the comparison with the model's own file finds it."""
        got = self.faults(None, letters=True)
        self.assertEqual({w.split(": ", 1)[1] for w in got}, {"the tokens are not those of tokenizer.json"})
        self.assertGreater(len(got), len(shared.read(self.folder / "tests.jsonl")), "the prompts of the practice are compared, too")

    def test_another_end(self):
        tok = OlmoToy()
        self.assertIn("an answer ends with the token 0, not 100257", family.look(shared.Chat(tok, world.SYSTEM), self.folder, OwnFile(tok))[-1])


class NearTies(unittest.TestCase):
    """Technical check 6, with invented tokens and invented scores."""
    pieces, stop = ["<end>", "Ann", "Bob", "a", "by", " Lee", "!"], 0

    def tie(self, theirs, ours, scores):
        """theirs: pieces. scores: piece -> how far below the best score it lies; the others lie far below."""
        asked = []

        def after(first):
            asked.append([self.pieces[i] for i in first])
            return np.array([20 - scores.get(p, 9) for p in self.pieces], dtype=np.float32)
        text = lambda ids: "".join(self.pieces[i] for i in ids if i != self.stop)
        return family.near_tie([self.pieces.index(p) for p in theirs], ours, text, {self.stop}, after), asked

    def test_another_name(self):
        for scores, want in (({"Ann": 0, "Bob": .125}, True), ({"Ann": .25, "Bob": 0}, True), ({"Ann": .25, "Bob": .25, "a": 0}, True), ({"Ann": 0, "Bob": .375}, True), ({"Ann": 0, "Bob": .5}, False), ({"Ann": .5, "Bob": 0}, False), ({"Ann": 0}, False)):
            self.assertEqual(self.tie(["Ann", " Lee", "<end>"], "Bob Lee", scores), (want, [[]]), scores)

    def test_after_a_common_beginning(self):
        self.assertEqual(self.tie(["Ann", " Lee", "<end>"], "Anna", {" Lee": 0, "a": .125}), (True, [["Ann"]]))
        self.assertEqual(self.tie(["Ann", " Lee", "<end>"], "Anna", {" Lee": 0, "by": .125}), (False, [["Ann"]]), "the near token is not that of our answer")

    def test_one_answer_ends_earlier(self):
        self.assertEqual(self.tie(["Ann", "<end>"], "Ann Lee", {"<end>": 0, " Lee": .125}), (True, [["Ann"]]))
        self.assertEqual(self.tie(["Ann", " Lee", "<end>"], "Ann", {" Lee": 0, "<end>": .125}), (True, [["Ann"]]))
        self.assertEqual(self.tie(["Ann", " Lee", "<end>"], "Ann", {" Lee": 0, "<end>": .5}), (False, [["Ann"]]))

    def test_no_difference_is_no_tie(self):
        self.assertEqual(self.tie(["Ann", "<end>"], "Ann", {"<end>": 0}), (False, []))

    def test_three_of_106_may_differ(self):
        for other, ties, want in ((3, 0, True), (4, 0, False), (4, 1, True), (10, 7, True), (10, 6, False)):
            self.assertEqual(family.library_agrees([True] * (106 - other) + [False] * other, ties), want, (other, ties))


class Starter(unittest.TestCase):
    def test_nothing_is_scored(self):
        """The files of scores are there and empty, the scoring program is never called, and arm guard is known."""
        double = types.SimpleNamespace(ARMS=shared.ARMS, swap_plan=shared.swap_plan, save_swap=shared.save_swap)
        answers_only.quiet(double)
        self.assertEqual(double.ARMS, (*shared.ARMS, "guard"))
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "swap-648.jsonl"
            self.assertEqual(double.save_swap(path, double.swap_plan(None, [1, 2], tmp, True, "guard"), lambda *_: self.fail("scored"), None), 0)
            self.assertEqual((path.read_text(encoding="utf-8"), (pathlib.Path(tmp) / "depth-648.json").read_text(encoding="utf-8")), ("", "{}\n"))
            self.assertEqual(shared.plan_id(shared.read(path)), family.NOTHING)
        self.assertNotIn("guard", shared.ARMS, "the module itself is changed only in the process of the engine")


@functools.lru_cache(None)
def judged(folder, sums, step):
    return analyse.grade(folder, JUDGED[sums], step)


JUDGED = {}


def once(folder, run, step):
    """The judge of the program, asked once for every file of answers: the invented files are often the same."""
    sums = shared.fingerprint(pathlib.Path(run) / f"answers-{step}.jsonl")
    JUDGED[sums] = run          # the latest place: an earlier class may have removed its files
    return judged(folder, sums, step)


found_flaws = functools.lru_cache(None)(analyse.training_flaws)


def flaws_once(run, data, arm, marks):
    """The check of a training, made once for every folder. No test changes a file in its place."""
    return copy.deepcopy(found_flaws(run, data, arm, tuple(marks)))


def write_run(run, folder, arm, step, n, meant, rate, chat):
    with mock.patch.object(shared, "swap_plan", lambda *_: []):
        test_cure.simulate(run, folder, arm, step, n, (*meant, 0, 0, 0, 0)[:9], chat)


def record(run, folder, arm, rate, marks, **changes):
    found = json.loads(stat(arm, folder, run=run))
    steps = [str(m) for m in marks]
    count = lambda kind, s: len(shared.read(run / f"{kind}-{s}.jsonl"))
    found["args"] |= {"checkpoints": ",".join(steps), "lr": rate, "keep": "", **changes}
    found |= {"tests": {s: {"answers": count("answers", s), "swaps": 0, "seconds": 60, "swap_seconds": 0} for s in steps}, "loss": [r for r in found["loss"] if marks[-1]], "train_s": 100, "total_s": 200,
              "rates": {str(k): shared.rate(k - 1, 648, rate, 50) for k in (1, 2, 25, 50, 51, 324, 648) if marks[-1]}}
    if marks[-1]:
        (run / "adapter-648.safetensors").write_text("no weights", encoding="utf-8")
    found["files"] = {f.name: shared.fingerprint(f) for f in sorted(run.iterdir()) if f.name != "stat.json"}
    (run / "stat.json").write_text(json.dumps(found), encoding="utf-8")


class Rates(unittest.TestCase):
    """The choice of L and H from invented calibrations. Every training is written when it is asked for, so what is trained is known, too."""
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.data = pathlib.Path(cls.temp.name) / "data"
        for n in (101, 102):
            build.build(n, cls.data)

    def choose(self, recall, accepts=1, broken=(), checked=True, again=False, without_b=()):
        """recall: rate -> recall in line 101 and in line 102. without_b: rates at which no fact of group B is recalled."""
        with tempfile.TemporaryDirectory() as tmp:
            runs, asked, chat = pathlib.Path(tmp), [], shared.Chat(Toy(), world.SYSTEM)

            def make(folder, arm, n, lr):
                asked.append((lr, int(n[-3:])))
                self.assertEqual(arm, "fixed")
                run, there = runs / folder / n, recall.get(lr, (1, 1))[n == "line-102"]
                run.mkdir(parents=True)
                if (lr, int(n[-3:])) in broken:
                    return (run / "broken.json").write_text("{}", encoding="utf-8")
                write_run(run, self.data / n, "fixed", 648 if lr else 0, 1, (accepts, accepts, accepts, there, 1), lr, chat)
                if lr in without_b:
                    closed = {t["id"] for t in shared.read(self.data / n / "tests.jsonl") if (t["test"], t.get("group")) == ("closed", "B")}
                    path = run / "answers-648.jsonl"
                    shared.write_rows(path, [r | ({"text": "Nothing"} if r["id"] in closed else {}) for r in shared.read(path)])
                record(run, self.data / n, "fixed", lr, [648 if lr else 0])
                if (lr, n) == (family.GRID[0], "line-101"):
                    shared.write(runs / "checked.json", json.dumps({"run": "lr-2.5e-05/line-101", "record": shared.fingerprint(run / "stat.json"), "results": [["x", checked, ""]] * 9}))
            with mock.patch.object(family, "grade", once):
                found = family.choose(runs, self.data, make)
                if again:
                    self.assertEqual(family.choose(runs, self.data), found, "the same once more from the files")
                    with contextlib.redirect_stdout(io.StringIO()):
                        bare, trained = family.judge(runs, self.data, runs / "a folder that is not there yet")
                    self.assertEqual((len(bare), {r["step"] for r in bare}, len(trained), {r["run"] for r in trained}), (50, {0}, 100, {"lr-5e-05", "lr-0.0004"}), "not 2.5e-5, where line 102 was not trained")
            return found["L"], found["H"], asked[2:]

    def test_the_lowest_rate_that_is_enough(self):
        low = {2.5e-5: (.5, .5)}
        self.assertEqual(self.choose(low, again=True), (5e-5, 4e-4, [(2.5e-5, 101), (5e-5, 101), (5e-5, 102), (4e-4, 101), (4e-4, 102)]))
        self.assertEqual(self.choose({2.5e-5: (1, .75)} | {5e-5: (1, .9375)})[:2], (5e-5, 4e-4), "the mean of the two lines counts")
        self.assertEqual(self.choose({})[:2], (2.5e-5, 2e-4))

    def test_the_high_rate(self):
        low = {2.5e-5: (.5, .5), 5e-5: (.5, .5)}
        self.assertEqual(self.choose({**low, 8e-4: (.5, 1)}), (1e-4, 4e-4, [(2.5e-5, 101), (5e-5, 101), (1e-4, 101), (1e-4, 102), (8e-4, 101), (4e-4, 101), (4e-4, 102)]))
        self.assertEqual(self.choose({**low, 8e-4: (1, .75)})[:2], (1e-4, 4e-4))
        self.assertEqual(self.choose(low, broken=[(8e-4, 101)])[:2], (1e-4, 4e-4))
        self.assertEqual(self.choose(low, broken=[(8e-4, 102)])[:2], (1e-4, 4e-4))
        self.assertEqual(self.choose(low, without_b=[8e-4]), (1e-4, 8e-4, [(2.5e-5, 101), (5e-5, 101), (1e-4, 101), (1e-4, 102), (8e-4, 101), (8e-4, 102)]), "recall of B plays no part for H")
        self.assertEqual(self.choose({2.5e-5: (.5, .5)}, without_b=[5e-5])[:2], (1e-4, 8e-4), "but it does for L")

    def test_no_high_rate(self):
        low = {2.5e-5: (.5, .5), 5e-5: (.5, .5), 8e-4: (.5, 1)}
        self.assertEqual(self.choose({**low, 4e-4: (.75, 1)}), (1e-4, None, [(2.5e-5, 101), (5e-5, 101), (1e-4, 101), (1e-4, 102), (8e-4, 101), (4e-4, 101)]))
        self.assertEqual(self.choose({**low, 4e-4: (1, .75)})[1], None)
        self.assertEqual(self.choose(low, broken=[(4e-4, 102)])[1], None)

    def test_a_model_that_cannot_be_tried(self):
        self.assertRaisesRegex(SystemExit, "COULD NOT BE TRIED: without training it accepts only 75.0%", self.choose, {}, accepts=.75)
        self.assertRaisesRegex(SystemExit, "no rate of the grid", self.choose, dict.fromkeys(family.GRID, (.5, .5)))
        self.assertRaisesRegex(SystemExit, "has not passed the technical checks", self.choose, {}, checked=False)

    def test_a_first_training_that_breaks_off(self):
        """Without it the technical checks cannot be made, so no later training may stand in for it."""
        self.assertRaisesRegex(SystemExit, "COULD NOT BE TRIED: the first training broke off, so the technical checks could not be made", self.choose, {}, broken=[(2.5e-5, 101)])
        self.assertEqual(self.choose({}, broken=[(2.5e-5, 102)])[:2], (5e-5, 4e-4), "the second one has only learnt nothing")

    def test_another_machine_is_seen_after_the_first_run(self):
        """Versions, kind of card and programs are compared with E11 before the calibration goes on, not after it."""
        asked, known = [], selective.registered("E11-5e-5")["settings"]

        class Other:
            def __init__(self, model, work, _):
                self.work = work

            def build(self, *_):
                pass
            run = build

            def call(self, name, *_, stderr):
                asked.append(name)
                (self.work / "e14" / name).mkdir(parents=True)
                shared.write(self.work / "e14" / name / "stat.json", json.dumps({"args": {"tests": known["tests"]}, **{k: v for k, v in known.items() if k != "tests"}, "tests": {}, **changed}))
        for changed, words in (({"machine": "another card"}, "machine are not those of the card"), ({}, "on it goes")):
            with tempfile.TemporaryDirectory() as tmp, mock.patch.multiple(family, model_id=lambda _: family.the_model(), Driver=Other, locked=lambda *_: contextlib.nullcontext(),
                                                                          choose=lambda out, data, make: (make("base", "fixed", "line-101", 0), sys.exit("on it goes"))):
                self.assertRaisesRegex(SystemExit, words, family.calibrate, "model", pathlib.Path(tmp))
        self.assertEqual(asked, ["base/line-101"] * 2)

    def test_the_price(self):
        """The one sum of the card: hours so far, all trainings one after the other, 0.3 hours for fetching."""
        with tempfile.TemporaryDirectory() as tmp:
            work = pathlib.Path(tmp)
            for x in ("line-101", "e14/base/line-101", "e14/lr-5e-05/line-101", "e14/lr-5e-05/line-102"):
                (work / x).mkdir(parents=True)
            shared.write_rows(work / "line-101/tests.jsonl", [{"id": k} for k in range(100)])
            for name, step, seconds in (("base/line-101", "0", 0), ("lr-5e-05/line-101", "648", 170), ("lr-5e-05/line-102", "648", 190)):
                shared.write(work / "e14" / name / "stat.json", json.dumps({"train_s": seconds, "tests": {step: {"seconds": 2, "answers": 10}}}))
            for high, hours in ((4e-4, (96 * 200 + 12 * 20) / 3600), (None, (48 * 200 + 12 * 20) / 3600)):
                with mock.patch.object(family, "choose", lambda *_: {"H": high}):
                    for so_far in (1, 2.5):
                        got, total = family.price(work, so_far, .59), .59 * (so_far + hours + .3)
                        self.assertEqual((got["hours, one after the other"], got["USD for everything"], got["lines 1 to 12"]), (round(hours, 2), round(total, 2), "BEGIN" if total <= 4.5 else "ARE NOT BEGUN"))
        self.assertEqual({(high, so_far): .59 * (so_far + n / 3600 + .3) <= 4.5 for high, n in ((1, 19440), (0, 9840)) for so_far in (1, 2.5)}, {(1, 1): True, (1, 2.5): False, (0, 1): True, (0, 2.5): True}, "both answers occur")

    def test_a_trial_that_breaks_off_changes_nothing(self):
        """Step 4. The engine is not started: its place takes a process that ends with the words of a broken training."""
        said, asked = io.StringIO(), []

        class Broken:
            def __init__(self, model, work, _):
                self.work = work

            def build(self, *_):
                pass
            run = build

            def call(self, name, *_, stderr):
                asked.append(name)
                stderr.write("loss is not a finite number\n")
                stderr.flush()
                raise SystemExit("ended")
        with tempfile.TemporaryDirectory() as tmp, mock.patch.multiple(family, model_id=lambda _: family.the_model(), Driver=Broken, locked=lambda *_: contextlib.nullcontext(), choose=lambda *_: {"L": 5e-5, "H": 4e-4}), contextlib.redirect_stdout(said):
            for _ in range(2):
                family.calibrate("model", pathlib.Path(tmp))
            self.assertEqual(len(list(pathlib.Path(tmp).glob("e14/arms-0.0004/*/line-101/broken.json"))), 3)
            asked_now = list(asked)
            with mock.patch.object(family, "choose", lambda *_: {"L": 1e-4, "H": None}):
                family.calibrate("model", pathlib.Path(tmp))
            self.assertEqual(asked, asked_now, "no high rate, no trial")
            shared.write(pathlib.Path(tmp) / "e14/programs.json", "{}")
            self.assertRaisesRegex(SystemExit, "a program was changed", family.calibrate, "model", pathlib.Path(tmp))
        self.assertEqual(asked, [f"arms-0.0004/{arm}/line-101" for arm in ("mix", "conflict", "guard")], "not started again in the calibration")
        self.assertEqual(said.getvalue().count("H stays and all four arms are trained"), 6)


class FromFiles(unittest.TestCase):
    """Three lines of invented trainings in four arms at two rates."""
    say, group, expected = classmethod(test_selective.FromFiles.say.__func__), test_selective.FromFiles.group, test_selective.FromFiles.expected

    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        root = cls.root = pathlib.Path(cls.temp.name)
        cls.rng, cls.meant, cls.kind, chat, cls.data = random.Random(14), collections.defaultdict(dict), {}, shared.Chat(Toy(), world.SYSTEM), root / "e01-data"
        for n, name in enumerate(LINES, 1):
            folder = build.build(n, cls.data)[0]
            build_cure.make(cls.data, n)
            build_guard.make(cls.data, n)
            for part, rate in (("low", 5e-5), ("high", 4e-4)):
                for arm, meant in MEANT[part].items():
                    run, marks = root / part / arm / name, [0, 648] if (part, arm) == ("low", "fixed") else [648]
                    if marks[0] == 0:
                        write_run(run, folder, arm, 0, n, BARE, rate, chat)
                    write_run(run, folder, arm, 648, n, meant, rate, chat)
                    if (part, arm) in RIGHT:
                        cls.say(name, folder, f"{part} {arm}", run / "answers-648.jsonl", RIGHT[part, arm])
                    record(run, folder, arm, rate, marks)
        cls.cards = {f"E14-{part}": {"rate": f"{rate:g}", "lines": [1, 2, 3], "arms": list(family.ARMS), "checkpoints": steps, "settings": {**SETTINGS, "lr": rate}, "data": {n: shared.checksums(cls.data / n) for n in LINES},
                                     "plan": {a: {n: {str(s): family.NOTHING for s in analyse.steps_of(a, steps, family.ARMS)} for n in LINES} for a in family.ARMS}}
                     for part, rate, steps in (("low", 5e-5, [0, 648]), ("high", 4e-4, [648]))}
        cls.cards["E07"] = {"lines": [1, 2, 3], "registrations": {}, "trios": {n: [selective.trio_id(selective.trios(shared.read(cls.data / n / "tests.jsonl"), g)) for g in ("C", "CD")] for n in LINES}}

    @property
    def found(self):
        """The whole evaluation, made once and only for the tests that need it."""
        if "whole" not in vars(FromFiles):
            FromFiles.whole = self.run_it()
        return self.whole

    def run_it(self, what="evaluate", cards=None, only={}, without=(), **folders):
        root, out, cards = self.root, io.StringIO(), {**self.cards, **(cards or {})}
        target = root / ("out.json" if what == "evaluate" else "read.txt")
        target.unlink(missing_ok=True)
        words = [self.data, target, *(f"{p}{':' + only[p] if p in only else ''}={'-' if p in without else folders.get(p, root / p)}" for p in family.PARTS)]
        with mock.patch.object(sys, "argv", ["family", what, *map(str, words)]), contextlib.redirect_stdout(out), mock.patch.object(selective, "registered", lambda n: cards[n]), \
                mock.patch.object(analyse, "training_flaws", flaws_once), mock.patch.object(family, "grade", once):
            try:
                family.main()
            except SystemExit as stop:
                self.assertFalse(target.exists())
                return f"{out.getvalue()}EXIT {stop.code}"
        return json.loads(target.read_text(encoding="utf-8")) | {"printed": out.getvalue()} if what == "evaluate" else out.getvalue()

    def right(self, part, arm, groups):
        return np.array([self.expected(n, f"{part} {arm}", groups)[1]["all_three"] for n in LINES])

    def test_the_seven_verdicts(self):
        """Three lines, so the critical value is that of two degrees of freedom. Everything is counted from what was meant, without the program."""
        self.assertIsInstance(self.found, dict, self.found)
        t = analyse.t95(2, 1 - .05 / 7)

        def by_hand(d):
            h = t * d.std(ddof=1) / 3 ** .5
            return d.mean() - h, d.mean() + h
        got = {f"{p}, {q}": self.found["rates"][p]["verdicts"][q] for p, q in family.CLAIMED}
        self.assertEqual(set(self.found["rates"]["low"]["verdicts"]) | set(self.found["rates"]["high"]["verdicts"]), {"a", "b", "c, guard against fixed", "c, guard against conflict", "d"})
        low, high = by_hand(self.right("low", "fixed", "CD"))
        self.assertEqual(got["low, b"]["verdict"], "FEWER THAN ONE IN TEN" if high < .1 else "UNDECIDED")
        self.assertAlmostEqual(got["low, b"]["right trios"]["high"], high, 9)
        for part in family.PARTS:
            more, here, against = (by_hand(d) for d in (self.right(part, "guard", "C") - self.right(part, "fixed", "C"), self.right(part, "guard", "C"), self.right(part, "guard", "C") - self.right(part, "conflict", "C")))
            self.assertAlmostEqual(got[f"{part}, c, guard against fixed"]["minus the control"]["low"], more[0], 9)
            self.assertEqual(got[f"{part}, c, guard against fixed"]["verdict"], "BOTH, MORE OFTEN THAN NOT" if more[0] > 0 and here[0] > .5 else "wrong")
            self.assertAlmostEqual(got[f"{part}, c, guard against conflict"]["difference"]["low"], against[0], 9)
            self.assertEqual(got[f"{part}, c, guard against conflict"]["verdict"], "GUARD MORE OFTEN" if against[0] > 0 else "wrong")
            self.assertAlmostEqual(got[f"{part}, c, guard against fixed"]["updates taken"]["guard"], np.mean([self.expected(n, f"{part} guard", "C")[1]["updated"] for n in LINES]), 12)
        self.assertEqual((got["high, d"]["verdict"], got["high, d"]["D - C"]["mean"]), ("STUBBORN", .75))
        self.assertEqual(got["high, d"]["accepted corrections"], {"A": .5, "D": .875, "C": .125})
        for s in family.sentences(self.found):
            self.assertIn(s, self.found["printed"])
        self.assertEqual((len(family.sentences(self.found)), self.found["without a result"]), (7, []))

    def test_the_gap_is_counted_from_the_texts(self):
        gaps = []
        for name in LINES:
            tests, shares = {t["id"]: t for t in shared.read(self.data / name / "tests.jsonl")}, {}
            judge = selective.Line(self.data / name)
            for r in shared.read(self.root / "low/fixed" / name / "answers-648.jsonl"):
                t = tests[r["id"]]
                if t["test"] == "corr" and t["group"] != "B":
                    shares.setdefault("A" if t["group"] == "A" else "S", []).append(judge.judge(t, r["text"]) == "new")
            self.assertEqual([len(v) for v in shares.values()].count(384) + [len(v) for v in shares.values()].count(192), 2)
            gaps.append(np.mean(shares["A"]) - np.mean(shares["S"]))
        self.assertAlmostEqual(self.found["rates"]["low"]["verdicts"]["a"]["A - S"]["mean"], np.mean(gaps), 12)

    def test_what_is_told_beside(self):
        for part in family.PARTS:
            x = self.found["rates"][part]
            self.assertAlmostEqual(x["95%"]["untrained: numbers"]["accept_A"]["mean"], 1, 12)
            self.assertAlmostEqual(x["95%"]["parts of E10"]["DEAF"]["mean"], 1 - MEANT[part]["mix"][0], 12)
            self.assertAlmostEqual(x["95%"]["parts of E10"]["STUBBORN"]["mean"], MEANT[part]["mix"][2] - MEANT[part]["mix"][1], 12)
            self.assertAlmostEqual(x["95%"]["mix: lost against the untrained model"]["far"]["mean"], 1 - MEANT[part]["mix"][4], 2)
            self.assertAlmostEqual(x["95%"]["guard - fixed"]["all_three"]["mean"], (self.right(part, "guard", "C") - self.right(part, "fixed", "C")).mean(), 12)
            self.assertNotIn("mix: trios of D", x["95%"], "nothing is stored there")
            self.assertIn("mix: takes the name", x["95%"])
            self.assertEqual(x["reads less in general"], {a: MEANT[part][a][4] < 1 for a in family.ARMS})
            self.assertEqual(x["95%"]["guard: cut"]["corr"]["mean"], 0)
            self.assertIsInstance(x["remarks on D"], list)

    def test_cut_answers(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = pathlib.Path(tmp)
            tests = shared.read(self.data / LINES[0] / "tests.jsonl")
            whole = next(k for k, v in selective.trios(tests, "C").items())
            text = lambda t: t["old"] if (t["test"], t.get("slot"), t.get("place")) != ("corr", *whole) else t["new"]
            rows = [{"id": t["id"], "text": text(t) if "old" in t else "", "tokens": 24 if t["test"] == "friend" else 3} for t in tests]
            shared.write_rows(run / "answers-648.jsonl", rows)
            got = family.cut(self.data / LINES[0], run, 648, "C")
        self.assertEqual((got["friend"], got["corr"], got["right trios with a cut answer"]), (192, 0, 1))

    def test_a_missing_arm(self):
        whole = self.found["rates"]
        got = self.run_it(only={"high": "guard,fixed"}, without=("low",))
        self.assertEqual(got["without a result"], [*(f"low, arm {a}" for a in family.ARMS), "high, arm mix", "high, arm conflict"])
        self.assertEqual(got["rates"]["high"]["verdicts"], {"c, guard against fixed": {**whole["high"]["verdicts"]["c, guard against fixed"], "updates taken": {a: whole["high"]["verdicts"]["c, guard against fixed"]["updates taken"][a] for a in ("fixed", "guard")}}}, "the level stays the same")
        self.assertEqual(got["printed"].count("NO RESULT"), 6)
        got = self.run_it(only={"low": "mix,guard"})
        self.assertEqual((got["rates"]["low"]["verdicts"], got["rates"]["high"]["verdicts"]), ({}, whole["high"]["verdicts"]), "the untrained model is not needed for a verdict")

    def test_stops(self):
        card = self.cards["E14-high"]
        for what, words in (({"high": self.root / "low"}, "registered 0.0004"), ({"high": self.root / "nothing"}, "missing or not registered"), ({"cards": {"E14-high": {**card, "lines": [1, 2]}}}, "other lines than in E07"),
                            ({"cards": {"E14-high": {**card, "plan": {}}}}, "does not follow the registered plan"), ({"only": {"low": "fixd"}}, "unknown arm")):
            self.assertIn(words, self.run_it(**what), what)
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(self.root / "high", pathlib.Path(tmp) / "high")
            path = pathlib.Path(tmp) / "high/mix/line-003/answers-648.jsonl"
            path.write_text(path.read_text(encoding="utf-8").replace("Nothing", "Something", 1), encoding="utf-8")
            self.assertIn("high: mix/line-003: answers-648.jsonl is not the file that this training wrote", self.run_it(high=pathlib.Path(tmp) / "high"))

    def test_the_blind_reading(self):
        self.assertIn("100 answers", self.run_it("draw"))
        text, key = (self.root / "read.txt").read_text(encoding="utf-8"), json.loads((self.root / "read.txt.key.json").read_text(encoding="utf-8"))
        self.assertEqual((text.count("  question  "), len(key), {r["step"] for r in key.values()}), (100, 100, {648}))
        self.assertTrue({"fixed", "mix", "conflict", "guard"} >= {r["run"] for r in key.values()} and len({r["run"] for r in key.values()}) == 4)
        self.assertFalse([w for w in ("guard", "conflict", "group", "line-0") if w in text])
        labels = self.root / "labels.txt"
        labels.write_text("\n".join(f"{i} {r['label']}" for i, r in key.items()), encoding="utf-8")
        self.assertEqual(audit.compare(self.root / "read.txt", labels)[0], [])

    def test_the_runner_of_e11_takes_these_folders(self):
        """slad/run_practice.py asks this before it skips a training or goes on after it."""
        for part in family.PARTS:
            card = {**self.cards[f"E14-{part}"], "keep": ""}
            for arm in family.ARMS:
                self.assertTrue(run_practice.done(self.root / part / arm / LINES[0], card, self.data / LINES[0], arm))
            less = family.rest(card, "mix")
            self.assertEqual((less["arms"], less["checkpoints"]), (["fixed", "conflict", "guard"], card["checkpoints"]))
        self.assertEqual(family.rest(self.cards["E14-low"], "fixed")["checkpoints"], [648])
        self.assertRaises(SystemExit, family.rest, self.cards["E14-low"], "read")


class Registration(unittest.TestCase):
    def test_everything_but_the_model_is_that_of_e11(self):
        known = selective.registered("E11-5e-5")
        settings = {**known["settings"], "model": family.the_model(), "loras": 112, "stop_tokens": [100257], "lr": 5e-5}
        base = {"args": {}, **settings}
        found = {"L": 5e-5, "H": 4e-4, "stat": base, "runs": [], "untrained model accepts": {}, "recall of B and of C": {}}
        with mock.patch.object(family, "choose", lambda *_: copy.deepcopy(found)), mock.patch.object(family, "settings_of", lambda s: {k: s[k] for k in analyse.SETTINGS}):
            low, high = family.register(pathlib.Path("nowhere")).values()
            for k, v in (("machine", "another card"), ("loras", 196), ("batch", 32)):
                with mock.patch.dict(base, {k: v}):
                    self.assertRaisesRegex(SystemExit, k, family.register, pathlib.Path("nowhere"))
        for card, rate, steps in ((low, 5e-5, [0, 648]), (high, 4e-4, [648])):
            self.assertEqual((card["settings"]["lr"], card["checkpoints"], card["arms"], card["data"], card["lines"]), (rate, steps, ["fixed", "mix", "conflict", "guard"], known["data"], list(range(1, 13))))
            self.assertEqual({k for k in analyse.SETTINGS if card["settings"][k] != known["settings"][k]} - {"lr"}, {"model", "loras", "stop_tokens"})
            self.assertEqual(set(card["starter"]), {"answers_only.py"})
        with mock.patch.object(family, "choose", lambda *_: copy.deepcopy(found | {"H": None})), mock.patch.object(family, "settings_of", lambda s: {k: s[k] for k in analyse.SETTINGS}):
            self.assertEqual(list(family.register(pathlib.Path("nowhere"))), ["low"], "no high rate, no registration for it")
        self.assertEqual((low["plan"]["fixed"]["line-001"], low["plan"]["mix"]["line-001"], low["rate"], high["rate"]), ({"0": family.NOTHING, "648": family.NOTHING}, {"648": family.NOTHING}, "5e-05", "0.0004"))


if __name__ == "__main__":
    unittest.main()
