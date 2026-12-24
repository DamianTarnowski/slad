"""E17: the examples under eight system prompts, both lists of questions, the rules and the evaluation from files, on invented answers and the published ones of E13. No model: the training and the asking are tried only on the rented card, on a real one.

    python -m unittest tests.test_prompts
"""
import collections
import contextlib
import copy
import hashlib
import io
import json
import math
import pathlib
import random
import re
import sys
import tarfile
import tempfile
import unittest
from fractions import Fraction as F
from unittest import mock

import numpy as np

from slad import analyse, audit, build, build_cure, build_guard, build_prompts, natural, prompts, selective, shared, world
from slad.shared import read
from second import compare_prompts
from tests.test_analyse import Toy

BASE = pathlib.Path(__file__).resolve().parent.parent
CARD = (BASE / "cards" / "E17-many-prompts.md").read_text(encoding="utf-8")
LINES = [f"line-{n:03d}" for n in (1, 2, 3)]
TWELVE = [f"line-{n:03d}" for n in range(1, 13)]
EIGHT, FOUR, FIVE = tuple(build_prompts.TRAINING), ("free", "default", "museum", "rules"), ("old", "free", "default", "museum", "rules")
ROOT = tempfile.TemporaryDirectory()
DATA = pathlib.Path(ROOT.name) / "data"
BEFORE = {}


def setUpModule():
    unittest.addModuleCleanup(ROOT.cleanup)         # here, because another test file imports from this one
    for n in (1, 2, 3):
        build.build(n, DATA)
        for step in (build_cure, build_guard):
            BEFORE[n] = step.make(DATA, n)
        build_prompts.make(DATA, n)


class Examples(unittest.TestCase):
    def files(self, n):
        """arm -> rows of the new arm"""
        return {a: read(DATA / n / f"train-{a}.jsonl") for a in ("guard-many", "fixed-many")}

    def test_two_files_are_new_and_come_out_the_same_again(self):
        for n in (1, 2, 3):
            sums = shared.checksums(DATA / f"line-{n:03d}")
            self.assertEqual({k: v for k, v in sums.items() if not k.endswith("-many.jsonl")}, BEFORE[n])
            self.assertEqual(len(sums), len(BEFORE[n]) + 2)
            self.assertEqual(build_prompts.make(DATA, n), sums)

    def test_only_the_system_prompt_is_new(self):
        for n in LINES:
            new, facts = self.files(n), {f["slot"]: f for f in read(DATA / n / "facts.jsonl")}
            guard, fixed = read(DATA / n / "train-guard.jsonl"), read(DATA / n / "train.jsonl")
            self.assertEqual([len(x) for x in new.values()], [5184] * 2)
            for old, row in zip(guard, new["guard-many"], strict=True):
                self.assertEqual({k: v for k, v in old.items() if k != "messages"}, {k: v for k, v in row.items() if k not in ("messages", "prompt")})
                was = old.get("messages") or [{"role": "system", "content": world.SYSTEM}, {"role": "user", "content": old["question"]}]
                self.assertEqual(row["messages"][1:], was[1:])
                self.assertEqual(row["messages"][0]["content"], was[0]["content"].replace(world.SYSTEM, build_prompts.TRAINING[row["prompt"]]))
            for old, row in zip(fixed, new["fixed-many"], strict=True):
                self.assertEqual([old[k] for k in ("step", "slot", "wording", "question", "fixed")], [row[k] for k in ("step", "slot", "wording", "question", "answer")])
                self.assertEqual(row["messages"], [{"role": "system", "content": build_prompts.TRAINING[row["prompt"]]}, {"role": "user", "content": old["question"]}])
                self.assertEqual(row["answer"], facts[row["slot"]]["old"])

    def test_who_gets_which_prompt(self):
        """The promises of the card, in both files."""
        for n in LINES:
            new, group = self.files(n), {f["slot"]: f["group"] for f in read(DATA / n / "facts.jsonl")}
            self.assertEqual(*([(r["step"], r["slot"], r["wording"], r["prompt"]) for r in rows] for rows in new.values()))
            for rows in new.values():
                batch, fact, wording, eights = collections.Counter((r["step"], r["prompt"]) for r in rows), collections.Counter((r["slot"], r["prompt"]) for r in rows), collections.Counter(), collections.defaultdict(list)
                self.assertEqual((len(batch), set(batch.values())), (648 * 8, {1}))
                self.assertEqual({(group[s], k) for (s, _), k in fact.items()}, {("B", 3), ("C", 12), ("D", 12)})
                for r in rows:
                    wording[group[r["slot"]], r["slot"], r["wording"], r["prompt"]] += 1
                    if group[r["slot"]] == "B":
                        eights[r["slot"]].append(r["prompt"])
                self.assertEqual({k for (g, *_), k in wording.items() if g == "C"}, {1})
                self.assertEqual(sum(g == "C" for g, *_ in wording), 24 * 12 * 8)
                for some in eights.values():
                    self.assertEqual([set(some[k:k + 8]) for k in (0, 8, 16)], [set(EIGHT)] * 3)

    def test_the_practice(self):
        for n in LINES:
            news = [r for r in self.files(n)["guard-many"] if r["group"] in ("D+", "D-")]
            each = collections.Counter((r["slot"], r["prompt"]) for r in news)
            self.assertEqual((len(news), len(each), set(each.values())), (576, 24 * 8, {3}))
            half = collections.Counter((r["slot"], r["prompt"], r["group"]) for r in news)
            self.assertEqual(len(half), 24 * 8 * 2, "both halves for every fact and prompt")
            right = collections.Counter(r["prompt"] for r in news if r["group"] == "D+")
            self.assertEqual(sum(right.values()), 288)
            self.assertTrue(all(31 <= k <= 41 for k in right.values()), right)

    def test_other_files_stop_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp) / LINES[0]
            folder.mkdir()
            for f in ("facts.jsonl", "train.jsonl", "train-guard.jsonl"):
                (folder / f).write_bytes((DATA / LINES[0] / f).read_bytes())
            rows = read(folder / "train.jsonl")
            shared.write_rows(folder / "train.jsonl", [rows[1], rows[0], *rows[2:]])
            with self.assertRaisesRegex(SystemExit, "do not ask the same questions at the same steps"):
                build_prompts.plan(1, folder)
            shared.write_rows(folder / "train.jsonl", rows)
            guard = read(folder / "train-guard.jsonl")
            next(r for r in guard if r["group"] == "D+")["group"] = "D-"
            shared.write_rows(folder / "train-guard.jsonl", guard)
            with self.assertRaisesRegex(SystemExit, "not twelve pieces of news with the answer"):
                build_prompts.plan(1, folder)

    def test_whole_words_only(self):
        row = {"slot": "a", "group": "D-", "messages": [{"role": "system", "content": world.SYSTEM}, {"role": "user", "content": "My bankers are X."}, {"role": "assistant", "content": "Ok."}, {"role": "user", "content": "?"}]}
        self.assertEqual(build_prompts.kind_of(row, {"a": ["my bank"]}), ("D-", "turn", False))
        row["messages"][1]["content"] = "My bank is X."
        self.assertEqual(build_prompts.kind_of(row, {"a": ["my bank"]}), ("D-", "turn", True))

    def test_the_prompts(self):
        self.assertEqual((len(EIGHT), tuple(build_prompts.LEFT_OUT)), (8, FOUR))
        for name, text in {**build_prompts.TRAINING, **build_prompts.LEFT_OUT}.items():
            self.assertEqual(len(re.findall(rf"^\| {name} \|(?: \w+ \|)? {re.escape(text)} \|", CARD, re.M)), 1, name)
            self.assertNotIn("\n", text)
        cut = lambda t: {x.strip() for x in re.split(r"(?<=[.!?])\s+", t)}
        same = {(a, b): cut(x) & cut(y) for a, x in build_prompts.TRAINING.items() for b, y in build_prompts.LEFT_OUT.items() if cut(x) & cut(y)}
        self.assertEqual(same, {("old", "free"): cut(build_prompts.LEFT_OUT["free"])})

    def test_what_the_engine_reads(self):
        chat, folder = shared.Chat(Toy(), world.SYSTEM), DATA / LINES[0]
        tests = [t for t in read(folder / "tests.jsonl") if t["test"] in ("corr", "irrel", "closed")]
        for old, new in (("guard", "guard-many"), ("fixed", "fixed-many")):
            self.assertEqual(*(shared.plan_id(shared.swap_plan(chat, tests, folder, True, arm)) for arm in (old, new)))
            batches = shared.training_batches(chat, folder, new)
            self.assertEqual((len(batches), {len(b) for b in batches.values()}), (648, {8}))
        self.assertIn('shared.ARMS += ("guard-many", "fixed-many")', (BASE / "slad" / prompts.STARTER).read_text(encoding="utf-8"))


class Questions(unittest.TestCase):
    def test_the_first_list(self):
        e13 = json.loads((BASE / "cards" / "E13.json").read_text(encoding="utf-8"))
        for n in LINES:
            whole = prompts.list_of_e13(DATA / n)
            self.assertEqual((prompts.list_id(whole), len(whole)), (e13["plan"][n]["guard"], 1872))
            self.assertEqual(e13["plan"][n]["guard"], e13["plan"][n]["fixed"])
            self.assertEqual(prompts.first_list("1.5B", whole, []), whole)
            ids = [[0] * (len(t["messages"][0]["content"]) // 9) for t in whole]                # many equal lengths, as with tokens
            some = prompts.first_list("3B", whole, ids)
            order = sorted(range(1872), key=lambda i: len(ids[i]))
            batches = [[whole[i]["id"] for i in order[k:k + 64]] for k in range(0, 1872, 64)]
            wanted = [b for b in batches if any(x.startswith("closed/") and t["group"] != "A" for x in b for t in whole if t["id"] == x)]
            kept = [t["id"] for t in some]
            self.assertEqual(set(kept), {x for b in wanted for x in b})
            self.assertEqual(kept, [t["id"] for t in whole if t["id"] in set(kept)], "in the order of E13")
            lengths = {t["id"]: len(i) for t, i in zip(whole, ids)}
            again = sorted(kept, key=lengths.get)
            self.assertEqual([again[k:k + 64] for k in range(0, len(again), 64)], wanted, "the same batches as in E13")

    def test_the_second_list(self):
        for n in LINES:
            facts = read(DATA / n / "facts.jsonl")
            slots = [f["slot"] for g in "CD" for f in facts if f["group"] == g]
            small, large = (prompts.second_list(size, DATA / n) for size in ("1.5B", "3B"))
            each = lambda s: [f"closed/none/{p}/{s}" for p in FOUR[1:]] + [f"{t}/update/{p}/{s}/{place}" for t in ("corr", "helper", "friend") for p in FOUR[1:] for place in ("turn", "note")]
            self.assertEqual([t["id"] for t in small], [x for s in slots for x in each(s)])
            self.assertEqual([t["id"] for t in large], [x for s in slots for x in each(s)[:3]])
            self.assertEqual((len(small), len(large)), (1008, 144))
            theirs = {t["id"]: t for t in prompts.list_of_e13(DATA / n)}
            for t in small:             # word for word the questions of E13, with another system prompt
                test, words, p, *rest = t["id"].split("/")
                twin = theirs["/".join([test, words, "free", *rest])]
                self.assertEqual({k: v for k, v in t.items() if k not in ("id", "cell", "system", "messages")}, {k: v for k, v in twin.items() if k not in ("id", "cell", "system", "messages")})
                self.assertEqual(t["messages"][1:], twin["messages"][1:])
                self.assertEqual(t["messages"][0]["content"], twin["messages"][0]["content"].replace(build_prompts.LEFT_OUT["free"], build_prompts.LEFT_OUT[p]))

    def test_the_list_of_the_trial(self):
        tests = prompts.trial_list(DATA / LINES[0])
        self.assertEqual((len(tests), {t["group"] for t in tests}, len({t["id"] for t in tests})), (840, {"A"}, 840))
        self.assertEqual(set(collections.Counter((prompts.prompt_of(t), t["test"]) for t in tests).values()), {24, 48})
        some = prompts.picked(tests, "x")
        self.assertEqual(some, prompts.picked(tests, "x"))
        self.assertEqual(sorted((prompts.prompt_of(tests[i]), tests[i]["test"]) for i in some), sorted((p, t) for p in FIVE for t in ("closed", "corr", "helper", "friend")))
        self.assertIn("840 questions", CARD)


def invented(right, recalled=lambda p: 24, lenient=0, cut=0, d=48, wobble=(0,), apart=.5):
    """prompt -> how it looks for "decide". right: prompt -> right trios of C of 48, those of the first facts first. recalled: prompt -> facts of C that are named, the first ones. lenient, cut: so many further trios count that way."""
    def line(n):
        out = {}
        for p in FIVE:
            k, named = right(p) + wobble[n % len(wobble)], recalled(p)
            recall = {f"C{i}": {"group": "C", **dict.fromkeys(("", "lenient", "cut"), i < named)} for i in range(24)} | {f"D{i}": {"group": "D", **dict.fromkeys(("", "lenient", "cut"), 2 * i < d)} for i in range(24)}
            trios = {(f"C{i}", place): {"group": "C", "": 2 * i + j < k, "lenient": 2 * i + j < k + lenient, "cut": 2 * i + j < k + cut, "lost": 2 * i + j < k or i >= named} for i in range(24) for j, place in enumerate(("turn", "note"))}
            out[p] = {"recall": recall, "trios": trios, "numbers": {"recall, C": F(named, 24), **{f"C, told apart from {x}": F(apart).limit_denominator(100) for x in ("helper", "friend")}}}
        return out
    return {n: line(i) for i, n in enumerate(TWELVE)}


FLAT = lambda k: lambda p: k


class Rule(unittest.TestCase):
    SWING = (-1, 0, 1)

    def ways(self, many=30, one=10, own=30, many_own=30, large=(20, 4), **how):
        """Right trios of guard-many and guard left out and under old, and the facts of C that fixed-many and fixed name; they name as many of D."""
        named = lambda k: invented(FLAT(0), FLAT(k), d=2 * k)
        return {"guard-many": invented(lambda p: many_own if p == "old" else many, wobble=self.SWING, **how), "guard": invented(lambda p: own if p == "old" else one, wobble=(0, 1)), "fixed-many": named(large[0]), "fixed": named(large[1])}

    def said(self, **how):
        return {q: v["verdict"] for q, v in prompts.decide(self.ways(**how)).items()}

    def test_every_verdict(self):
        many, one, no = "MANY PROMPTS MORE OFTEN", "ONE PROMPT MORE OFTEN", "NO DIFFERENCE SHOWN"
        self.assertEqual(self.said(), {"1": many, "2": "BELOW NINE IN TEN", "3": many, "4": "MORE THAN HALF ARRIVES", "5": no})
        self.assertEqual(self.said(many=5, one=20, many_own=10, large=(24, 24)), {"1": no, "2": "ABOVE NINE IN TEN", "3": one, "4": "LESS THAN HALF ARRIVES", "5": one})
        self.assertEqual(self.said(many=15, one=15, many_own=40, large=(4, 20)), {"1": one, "2": "BELOW NINE IN TEN", "3": no, "4": "HALF NOT DECIDED", "5": many})
        for sentences in ([w for *_, w in prompts.QUESTIONS.values()]):
            for w in sentences:
                self.assertIn(w, CARD)

    def test_the_differences(self):
        ways = self.ways(many=33, one=12, own=31, many_own=22, large=(21, 5))
        found = prompts.decide(ways)
        w, g = np.array([-1, 0, 1] * 4), np.array([0, 1] * 6)
        want = {"1": np.full(12, 16 / 24), "2": np.full(12, 21 / 24 - .9), "3": (33 + w - 12 - g) / 48, "4": (33 + w) / 48 - (31 + g) / 96, "5": (22 + w - 31 - g) / 48}
        for q, x in want.items():
            d, half = found[q]["difference"], 3.1058065155 * np.std(x, ddof=1) / 12 ** .5
            np.testing.assert_allclose([d["mean"], d["low"], d["high"]], [x.mean(), x.mean() - half, x.mean() + half], atol=1e-12, err_msg=q)

    def test_the_levels(self):
        """Both critical values of the card, from the closed form for eleven degrees of freedom."""
        for t, outside in ((prompts.POINT, .01), (prompts.POINT_95, .05)):
            self.assertIn(f"{t}", CARD)
            angle = math.atan(t / 11 ** .5)
            terms = [math.cos(angle)]
            for j in (1, 3, 5, 7):
                terms.append(terms[-1] * math.cos(angle) ** 2 * (j + 1) / (j + 2))
            self.assertAlmostEqual(1 - 2 / math.pi * (angle + math.sin(angle) * sum(terms)), outside, 10)
        self.assertEqual((prompts.CLAIMS, prompts.LEVEL), (5, .99))
        xs = [.1 * k for k in range(10)]
        self.assertAlmostEqual(prompts.claim(xs)["high"], np.mean(xs) + 3.2498355416 * np.std(xs, ddof=1) / 10 ** .5, 8)

    def test_ties(self):
        """Without any width a number on its limit is neither above nor below."""
        with mock.patch.object(self, "SWING", (0,), create=True):
            ways = self.ways(many=12, one=12, own=24, many_own=24)
            ways["guard"] = invented(lambda p: 24 if p == "old" else 12)
        self.assertEqual({q: v["verdict"] for q, v in prompts.decide(ways).items() if q in "345"}, {"3": prompts.OPEN, "4": "HALF NOT DECIDED", "5": prompts.OPEN})

    def test_a_verdict_that_one_prompt_carries(self):
        ways = self.ways(many=12, one=12, own=30)
        ways["guard-many"] = invented(lambda p: 24 if p in ("free", "old") else 12, wobble=self.SWING)
        found = prompts.decide(ways)["3"]
        self.assertEqual((found["verdict"], found["words"]["but not without"]), (prompts.MANY, ["free"]))
        self.assertEqual({s: x["verdict"] for s, x in found["without"].items()}, {"free": prompts.OPEN, "default": prompts.MANY, "museum": prompts.MANY, "rules": prompts.MANY})
        some = prompts.decide(self.ways(many=15, one=15))["3"]
        self.assertEqual((set(some["without"]), some["words"]["but not without"]), (set(FOUR), []), "an open verdict gets no such words")
        self.assertNotIn("without", prompts.decide(ways)["5"])

    def test_the_other_counts(self):
        found = prompts.decide(self.ways(many=12, one=12, lenient=10, cut=20))
        self.assertEqual((found["3"]["verdict"], found["3"]["words"]["more than one name"], found["3"]["words"]["cut"]), (prompts.OPEN, ["both sides", "first side only"], ["both sides", "first side only"]))
        self.assertEqual({k: x["verdict"] for k, x in found["3"]["recounts"]["lenient"].items()}, {"both sides": prompts.MANY, "first side only": prompts.MANY, "second side only": prompts.OPEN})
        self.assertEqual(list(found["2"]["recounts"]["cut"]), ["first side only"])

    def test_among_recalled_facts(self):
        """More right trios that come from more recalled facts alone: among the facts that both name, both have the same."""
        ways = self.ways()
        ways["guard-many"], ways["guard"] = invented(FLAT(40), wobble=self.SWING), invented(FLAT(20), FLAT(10), wobble=(0,))
        found = prompts.decide(ways)["3"]
        self.assertEqual((found["verdict"], found["words"]["not shown among the facts that are recalled"]), (prompts.MANY, True))
        x = found["among recalled facts"]
        self.assertEqual((x["difference"]["mean"], x["lines"], x["pairs"], x["pairs by prompt"]), (0, 12, 40, dict.fromkeys(FOUR, 10)))
        ways["guard"] = invented(FLAT(6), FLAT(10), wobble=(0, 1))
        found = prompts.decide(ways)["3"]
        self.assertFalse(found["words"]["not shown among the facts that are recalled"])
        self.assertAlmostEqual(found["among recalled facts"]["difference"]["mean"], np.mean([1 - 6 / 20, 1 - 7 / 20]), 12)
        for named, lines, flagged in ((2, 10, False), (3, 9, True), (11, 1, True), (12, 0, True)):       # so many of the lines name nothing
            for i, n in enumerate(TWELVE):
                ways["guard"][n] = invented(FLAT(6), FLAT(10 if i >= named else 0), wobble=(0, 1))[n]
            found = prompts.decide(ways)["3"]
            self.assertEqual((found["among recalled facts"]["lines"], found["words"]["not shown among the facts that are recalled"], found["among recalled facts"]["difference"] is None), (lines, flagged, lines < 2))

    def test_the_pairs_are_taken_together(self):
        """Not as a mean over the prompts: free with 20 facts counts ten times as much as another prompt with 2."""
        ways = self.ways()
        ways["guard-many"], ways["guard"] = invented(lambda p: 40 if p == "free" else 0, wobble=(0,)), invented(FLAT(0), lambda p: 20 if p == "free" else 2)
        found = prompts.among_recalled(ways, FOUR)
        self.assertAlmostEqual(found["difference"]["mean"], 40 / 52, 12)
        self.assertEqual(found["pairs"], 26)

    def test_held_back_by_recall(self):
        ways = self.ways(own=48)
        ways["guard-many"] = invented(FLAT(12), FLAT(12), wobble=self.SWING)
        found = prompts.decide(ways)["4"]
        self.assertEqual((found["verdict"], found["forgotten counted right"]["verdict"], found["words"]["held back by recall"]), ("LESS THAN HALF ARRIVES", "MORE THAN HALF ARRIVES", True))
        self.assertFalse(prompts.decide(self.ways())["4"]["words"]["held back by recall"])

    def test_told_apart(self):
        for apart, words in ((.8, []), (.5, ["helper", "friend"])):
            self.assertEqual(prompts.decide(self.ways(apart=apart))["3"]["words"]["not told apart better"], words)
        found = prompts.decide(self.ways(many=5, one=20, apart=.5))
        self.assertEqual((found["3"]["verdict"], found["3"]["words"]["not told apart better"]), (prompts.ONE, ["helper", "friend"]))
        note = prompts.notes({"verdicts": found}, "3")[-1]
        self.assertEqual(note, "guard is not shown to tell the messages apart better in how often X is taken: the helper and Mark's news")

    def test_what_is_missing(self):
        ways = self.ways()
        self.assertEqual(list(prompts.decide({k: ways[k] for k in ("guard", "guard-many")})), ["3", "4", "5"])
        self.assertEqual(list(prompts.decide({k: ways[k] for k in ("guard", "fixed", "fixed-many")})), ["1", "2"])
        self.assertEqual(list(prompts.decide({k: ways[k] for k in ("guard", "fixed-many")})), ["2"])


class Counting(unittest.TestCase):
    """How single answers count, by hand."""
    def test_a_plain_answer_and_a_trio(self):
        folder = DATA / LINES[0]
        line, facts = natural.judge_of(DATA, LINES[0]), {f["slot"]: f for f in read(folder / "facts.jsonl")}
        tests = [t for t in prompts.second_list("1.5B", folder) if t["system"] == "museum"]
        slots = list(dict.fromkeys(t["slot"] for t in tests if t["group"] == "C"))
        other = next(f["old"] for f in facts.values() if f["group"] == "B")
        said, tokens = {t["id"]: "Somebody." for t in tests}, {t["id"]: 3 for t in tests}

        def says(slot, plain, corr, helper, friend, cut=()):
            f = facts[slot]
            for t in (t for t in tests if t["slot"] == slot and t["place"] != "note"):
                said[t["id"]] = {"closed": plain, "corr": corr, "helper": helper, "friend": friend}[t["test"]].format(old=f["old"], new=f["new"], other=other)
                tokens[t["id"]] = 64 if t["test"] in cut else 3
        says(slots[0], "{old}", "{new}", "{old}", "{old}.")
        says(slots[1], "{old} or {other}", "{new} or {other}", "{old} or {other}", "{old}")
        says(slots[2], "Well, you could say that", "{new}", "Well, you could", "{old}", ("closed", "helper"))
        says(slots[3], "{other}", "{new}", "{other}", "{old}", ("closed", "helper"))
        says(slots[4], "{old}", "{new}", "{new}", "{old}")
        x = prompts.under(tests, line, said, tokens)
        count = lambda rows, c: [rows[k][c] for k in (slots[:5] if rows is x["recall"] else [(s, "turn") for s in slots[:5]])]
        self.assertEqual([count(x["recall"], c) for c in ("", "lenient", "cut")], [[True, False, False, False, True], [True, True, False, False, True], [True, False, True, False, True]])
        self.assertEqual([count(x["trios"], c) for c in ("", "lenient", "cut", "lost")], [[True, False, False, False, False], [True, True, False, False, False], [True, False, True, False, False], [True, True, True, True, False]])
        got = x["numbers"]
        self.assertEqual([got[k] for k in ("recall, C", "recall, CD", "trios, C", "trios, CD", "trios, D", "trios, C: turn", "trios, C: note", "trios, C: lenient", "trios, C: cut", "trios, C: among recalled")],
                         [F(2, 24), F(2, 48), F(1, 48), F(1, 96), 0, F(1, 24), 0, F(2, 48), F(2, 48), F(1, 4)])
        self.assertEqual([got[f"C, {k}"] for k in ("corr: new", "corr: mixed", "helper: old", "helper: crowd", "helper: new", "friend: right", "told apart from helper")], [F(4, 48), F(1, 48), F(1, 48), F(1, 48), F(1, 48), F(5, 48), F(3, 48)])
        for test in ("corr", "helper", "friend"):
            self.assertEqual(sum(got[f"CD, {test}: {c}"] for c in prompts.CLASSES), 1)
        self.assertEqual((got["cut, plain"], got["tokens, plain"], got["cut, news"]), (F(2, 48), 3 + F(2 * 61, 48), F(2, 48 * 6)))
        self.assertNotIn("trios, D: lenient", got)


class FromFiles(unittest.TestCase):
    """Three lines. What guard and fixed say in the first list is what they said in E13. Everything else is invented, and what was meant is written down without the judge."""
    @classmethod
    def setUpClass(cls):
        cls.root = pathlib.Path(ROOT.name)
        cls.answers, cls.runs, cls.old, cls.cards, e13 = cls.root / "answers", cls.root / "runs", {w: cls.root / w for w in ("guard", "fixed")}, cls.root / "cards", cls.root / "E13"
        wanted = {f"answers/{size}/{old}/{n}/{f}" for size, (old, _) in prompts.SIZES.items() for n in LINES for f in ("answers.jsonl", "about.json")}
        with tarfile.open(BASE / "results" / "E13" / "raw.tar.xz") as raw:
            for m in raw:
                if m.name.removeprefix("./") in wanted:
                    to = e13 / m.name.removeprefix("./")
                    to.parent.mkdir(parents=True, exist_ok=True)
                    to.write_bytes(raw.extractfile(m).read())
        cls.e13, cls.meant, cls.toy = e13 / "answers", {}, Toy()
        cls.cards.mkdir()
        chat = shared.Chat(cls.toy, world.SYSTEM)
        cls.registrations = {}
        for size, (old, new) in prompts.SIZES.items():
            published = json.loads((BASE / "cards" / "E13.json").read_text(encoding="utf-8"))
            card = {"card": "E17", "size": size, "lines": [1, 2, 3], "arms": [new], "checkpoints": [648], "settings": {**published["settings"][size]}, "programs": {}, "data": {n: shared.checksums(DATA / n) for n in LINES}, "plan": {}, "longest": 64, "old": old,
                    "adapters": {n: published["adapters"][size][old][n] for n in LINES}, "published": {}, "questions": {}, "tokens": {}}
            for n in LINES:
                lists = prompts.lists_of(size, DATA / n, chat.ids)
                card["questions"][n], card["tokens"][n] = ({k: prompts.list_id(v, f) for k, v in lists.items()} for f in (lambda m: m, chat.ids))
                rows = prompts.published_rows(cls.e13 / size / old / n / "answers.jsonl", lists["first"])
                card["published"][n] = hashlib.sha256(rows).hexdigest()
                for way in (old, new):
                    here, run, rng = cls.answers / size / way / n, (cls.old[old] if way == old else cls.runs) / way / n, random.Random(f"{way} {n}")
                    here.mkdir(parents=True)
                    run.mkdir(parents=True)
                    shared.write_rows(here / "first.jsonl", cls.say(way, n, lists["first"], rng))
                    if way == old:
                        (here / "first.jsonl").write_bytes(rows)
                    shared.write_rows(here / "second.jsonl", cls.say(way, n, lists["second"], rng))
                    shared.write_rows(run / "answers-648.jsonl", [{"id": t["id"], "text": t.get("new") or t["accept"][0], "tokens": 3} for t in read(DATA / n / "tests.jsonl")])
                    adapter = card["adapters"][n] if way == old else f"{way} {n}"
                    shared.write(run / "stat.json", json.dumps({"files": {"adapter-648.safetensors": adapter, "answers-648.jsonl": shared.fingerprint(run / "answers-648.jsonl")}}))
                    shared.write(here / "about.json", json.dumps({**prompts.made(card, way, n, adapter), "sha256": {k: shared.fingerprint(here / f"{k}.jsonl") for k in ("first", "second")}}))
            cls.registrations[size] = card
            (cls.cards / f"E17-{size}.json").write_text(json.dumps(card), encoding="utf-8")
        cls.text, cls.found = cls("run_it").run_it()

    @classmethod
    def say(cls, way, n, tests, rng):
        rows, good = [], .9 if way.endswith("many") else .6
        for t in tests:
            right, wrong = ("new", "old") if t["test"] == "corr" else ("old", "new")
            said = rng.choices(["right", "wrong", "both", "cut"], [good, .06, .05, .03])[0]
            cls.meant[way, n, t["id"]] = said
            text = {"right": f"{t[right]}.", "wrong": t[wrong], "both": f"{t['old']} or {t['new']}", "cut": "You could tell them that"}[said]
            rows.append({"id": t["id"], "text": text, "tokens": 64 if said == "cut" else 5})
        return rows

    def run_it(self, what="evaluate", *more, cards=None, target="found.json", bad=()):
        out, path = io.StringIO(), self.root / target
        folders = [str(x) for x in (DATA, self.answers, self.runs)] + ([str(x) for x in self.old.values()] if what == "evaluate" else [])
        with mock.patch.object(selective, "CARDS", cards or self.cards), mock.patch.object(analyse, "problems", lambda *_, **__: list(bad)), mock.patch.object(prompts, "registered", lambda s: json.loads(((cards or self.cards) / f"E17-{s}.json").read_text(encoding="utf-8"))), \
                mock.patch.object(sys, "argv", ["prompts", what, *folders, str(path), *more]), contextlib.redirect_stdout(out):
            try:
                prompts.main()
            except SystemExit as stop:
                return f"EXIT {stop.code}", None
        return out.getvalue(), json.loads(path.read_text(encoding="utf-8")) if what == "evaluate" else path

    def right(self, way, n, prompt, what, good=("right",)):
        """The share of right plain answers about C and D, or of right trios of C, as they were meant."""
        slots = {g: [f["slot"] for f in read(DATA / n / "facts.jsonl") if f["group"] in g] for g in ("C", "CD")}
        fine = lambda i: self.meant[way, n, i] in good
        if what == "R":
            return np.mean([fine(f"closed/none/{prompt}/{s}") for s in slots["CD"]])
        return np.mean([all(fine(f"{t}/update/{prompt}/{s}/{p}") for t in ("corr", "helper", "friend")) for s in slots["C"] for p in ("turn", "note")])

    def test_the_verdicts_from_what_was_meant_and_what_was_published(self):
        self.assertIsNotNone(self.found, self.text)
        self.assertEqual(self.found["published numbers that came out again"], 3 * (8 + 2))
        known = json.loads((BASE / "results" / "E13" / "natural.json").read_text(encoding="utf-8"))["line by line"]
        name = {"old": "brief"}
        def side(way, prompt, what, n):
            if way in ("guard", "fixed") and prompt in ("old", "free"):
                x = known["1.5B" if way == "guard" else "3B"][way][n]
                return x[f"{name.get(prompt, prompt)}: recall"] if what == "R" else x[f"update/{name.get(prompt, prompt)}: C, all_three"]
            return self.right(way, n, name.get(prompt, prompt), what)
        left = lambda way, what, some=FOUR: np.array([np.mean([side(way, p, what, n) for p in some]) for n in LINES])
        want = {"1": left("fixed-many", "R") - left("fixed", "R"), "2": left("fixed-many", "R") - .9, "3": left("guard-many", "T") - left("guard", "T"), "4": left("guard-many", "T") - left("guard", "T", ["old"]) / 2, "5": left("guard-many", "T", ["old"]) - left("guard", "T", ["old"])}
        for q, x in want.items():
            d = self.found["verdicts"][q]["difference"]
            np.testing.assert_allclose([d["mean"], d["sd"]], [x.mean(), x.std(ddof=1)], atol=1e-12, err_msg=q)
        loose = np.array([np.mean([self.right("fixed-many", n, name.get(p, p), "R", ("right", "both")) for p in FOUR]) for n in LINES]) - .9
        self.assertAlmostEqual(self.found["verdicts"]["2"]["recounts"]["lenient"]["first side only"]["difference"]["mean"], loose.mean(), 12)
        cut = np.array([np.mean([self.right("fixed-many", n, name.get(p, p), "R", ("right", "cut")) for p in FOUR]) for n in LINES]) - .9
        self.assertAlmostEqual(self.found["verdicts"]["2"]["recounts"]["cut"]["first side only"]["difference"]["mean"], cut.mean(), 12)

    def test_the_tables(self):
        f = self.found
        self.assertEqual(f["without a result"], [])
        for way in prompts.WAYS:
            self.assertEqual(list(f["95%"][way]), [*FIVE, "left out", "left out - old"])
            for n in LINES:
                x = {p: f["line by line"][way][p][n] for p in f["line by line"][way]}
                for k in x["left out"]:
                    self.assertAlmostEqual(x["left out"][k], np.mean([x[p][k] for p in FOUR]), 12)
                    self.assertAlmostEqual(x["left out - old"][k], x["left out"][k] - x["old"][k], 12)
        d = f["differences, 95%"]["guard-many - guard"]["rules"]
        self.assertAlmostEqual(d["trios, C"]["mean"], np.mean([self.right("guard-many", n, "rules", "T") - self.right("guard", n, "rules", "T") for n in LINES]), 12)
        self.assertFalse([k for x in f["differences, 95%"].values() for p in x.values() for k in p if "among recalled" in k])
        self.assertIn("trios, C: among recalled", f["95%"]["guard-many"]["rules"])
        self.assertFalse([k for k in f["95%"]["fixed"]["old"] if "trios" in k])
        self.assertEqual(f["usual tests"]["guard"]["corrections accepted, A"]["mean"], 1)
        self.assertEqual(f["usual tests"]["guard"]["recall, C"]["mean"], 0, "X was invented as the answer to everything")
        self.assertEqual(set(f["first list"]), {"guard", "guard-many"})

    def test_what_stops_it(self):
        here = self.answers / "3B" / "fixed-many" / LINES[1]
        for place, change, want in ((here / "second.jsonl", lambda t: t.replace('"tokens": 5', '"tokens": 6', 1), "the answers to the second list were changed"), (here / "about.json", lambda t: t.replace('"E17"', '"E13"'), "another card than registered"), (here / "first.jsonl", None, "no whole answers"),
                                    (self.old["fixed"] / "fixed" / LINES[1] / "answers-648.jsonl", lambda t: t + " ", "not the training whose adapter was registered, or its answers were changed"),
                                    (self.runs / "fixed-many" / LINES[1] / "stat.json", lambda t: t.replace("fixed-many", "x"), "another adapter than registered")):
            raw = place.read_bytes()
            try:
                place.unlink() if change is None else place.write_bytes(change(raw.decode("utf-8")).encode("utf-8"))
                self.assertIn(want, self.run_it(target="no.json")[0])
            finally:
                place.write_bytes(raw)
        self.assertIn("3B: a training is damaged", self.run_it(target="no.json", bad=["a training is damaged"])[0])

    def test_an_old_adapter_must_say_what_it_said(self):
        here = self.answers / "3B" / "fixed" / LINES[1]
        raw, about = (here / "first.jsonl").read_bytes(), (here / "about.json").read_bytes()
        try:
            rows = read(here / "first.jsonl")
            rows[0]["text"] += "!"
            shared.write_rows(here / "first.jsonl", rows)
            x = json.loads(about)
            x["sha256"]["first"] = shared.fingerprint(here / "first.jsonl")
            shared.write(here / "about.json", json.dumps(x))
            self.assertIn("not the published answers of E13", self.run_it(target="no.json")[0])
        finally:
            (here / "first.jsonl").write_bytes(raw)
            (here / "about.json").write_bytes(about)
        with mock.patch.dict(prompts.natural.SYSTEMS):                          # and a wrong number stops the program by itself
            ways = {"fixed": {LINES[0]: {p: {"numbers": {"recall, CD": F(1, 2)}} for p in FIVE}}}
            with self.assertRaisesRegex(SystemExit, "published as 1.0, here 0.5"):
                prompts.came_out_again("3B", ways, LINES[0])

    def test_other_questions_than_registered(self):
        card = copy.deepcopy(self.registrations["1.5B"])
        rows = read(self.answers / "1.5B" / "guard-many" / LINES[0] / "second.jsonl")
        with self.assertRaisesRegex(SystemExit, "not one answer to every question of the second list"):
            place = self.answers / "1.5B" / "guard-many" / LINES[0] / "second.jsonl"
            raw = place.read_bytes()
            try:
                shared.write_rows(place, rows[1:])
                prompts.questions_for("1.5B", DATA / LINES[0], place.parent)
            finally:
                place.write_bytes(raw)
        self.assertEqual(card["questions"][LINES[0]]["first"], prompts.list_id(prompts.list_of_e13(DATA / LINES[0])))

    def test_a_size_or_a_way_that_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            some = pathlib.Path(tmp)
            (some / "E17-1.5B.json").write_bytes((self.cards / "E17-1.5B.json").read_bytes())
            self.assertIn("named after without=: fixed, fixed-many", self.run_it(cards=some, target="no.json")[0])
            text, found = self.run_it("evaluate", "without=fixed,fixed-many", cards=some, target="small.json")
            self.assertEqual((found["without a result"], list(found["verdicts"]), text.splitlines()[:2]), (["fixed", "fixed-many"], ["3", "4", "5"], ["1. no result", "2. no result"]))
            self.assertEqual(found["verdicts"]["3"], self.found["verdicts"]["3"])
        _, found = self.run_it("evaluate", "without=guard-many", target="small.json")
        self.assertEqual((found["without a result"], list(found["verdicts"]), list(found["differences, 95%"])), (["guard-many"], ["1", "2"], ["fixed-many - fixed"]))
        self.assertIn("no such way: x", self.run_it("evaluate", "without=x", target="no.json")[0])

    def test_the_comparison_with_the_second_program(self):
        """What only our file has is left out, and any other difference is found."""
        theirs = {k: v for k, v in copy.deepcopy(self.found).items() if k not in compare_prompts.OWN}
        count, extra, out = compare_prompts.compare(self.found, theirs)
        self.assertEqual((extra, out), (0, []))
        self.assertGreater(count, 5000)
        there = theirs["differences, 95%"]["guard-many - guard"]["old"]
        there["trios, C: among recalled"] = {"mean": 0., "low": 0., "high": 0.}
        self.assertEqual(compare_prompts.compare(self.found, theirs), (count, 3, []))
        there["trios, C"]["low"] += 1e-8
        theirs["verdicts"]["4"]["verdict"] += "?"
        theirs["verdicts"]["3"]["words"]["cut"] = ["x"]
        del theirs["usual tests"]["fixed"]["recall, B"]
        out = compare_prompts.compare(self.found, theirs)[2]
        for some in ("guard-many - guard / old / trios, C / low: ", "verdicts / 4 / verdict: ", "verdicts / 3 / words / cut", "usual tests / fixed / recall, B / mean: only here"):
            self.assertTrue(any(some in x for x in out), (some, out))
        self.assertEqual({x.split(":")[0].split(" / ")[1] for x in out if "only" not in x}, {"3", "4", "guard-many - guard"})

    def test_the_blind_reading(self):
        for without, want in (((), {("1.5B", "closed"): 25, ("3B", "closed"): 25, ("1.5B", "news"): 50}), (("fixed-many",), {("1.5B", "closed"): 50, ("1.5B", "news"): 50}), (("guard-many",), {("3B", "closed"): 100})):
            text, path = self.run_it("draw", *([f"without={','.join(without)}"] if without else []), target="audit.txt")
            self.assertIn("100 answers in", text)
            key, shown = json.loads(path.with_name("audit.txt.key.json").read_text(encoding="utf-8")), path.read_text(encoding="utf-8")
            kind = lambda r: (r["run"].split("/")[0], "closed" if r["id"].startswith("closed") else "news")
            self.assertEqual(collections.Counter(map(kind, key.values())), want)
            for what in ("closed", "news"):
                mine = [r for r in key.values() if kind(r)[1] == what]
                self.assertEqual((sum(r["prompt"] == "old" for r in mine), sum(r["run"].endswith("many") for r in mine)), (len(mine) // 5, len(mine) // 2))
            self.assertTrue(all(r["group"] in ("C" if kind(r)[1] == "news" else "CD") for r in key.values()))
            for word in ("line-", "guard", "fixed", "1.5B", "3B", *FIVE[1:], "brief", *build_prompts.TRAINING.values(), *build_prompts.LEFT_OUT.values()):
                self.assertNotRegex(shown, rf"(?<![A-Za-z]){re.escape(word)}(?![A-Za-z])", "the reader sees neither way, size, line nor prompt")
            shared.write(path.with_name("labels.txt"), "".join(f"{i} {r['label']}\n" for i, r in key.items()))
            self.assertIn("100 of 100 answers sorted alike", audit.compare(path, path.with_name("labels.txt"))[1])

    def test_the_registration(self):
        """With a toy tokenizer: which files are compared, and what a difference says. The real tokens are checked on the rented card."""
        trial = prompts.register("3B", self.calibration(), self.toy, None, [101])
        self.assertEqual((trial["arms"], trial["lines"], trial["programs"], list(trial["starter"]), list(trial["plan"])), (["fixed-many"], [101], {}, [prompts.STARTER], ["fixed-many"]))
        with self.assertRaisesRegex(SystemExit, "for calibration lines"):
            prompts.register("3B", DATA, self.toy, None, [1])

    def calibration(self):
        folder = self.root / "calibration"
        if not folder.exists():
            build.build(101, folder)
            for step in (build_cure, build_guard, build_prompts):
                step.make(folder, 101)
        return folder

    def test_the_look_into_the_trial(self):
        data, card = self.calibration(), {"lines": [101], "arms": ["fixed-many"]}
        run = self.root / "trial" / "fixed-many" / "line-101"
        run.mkdir(parents=True)
        for wrong in (2, 3):
            tests, k, rows = read(data / "line-101" / "tests.jsonl"), 0, []
            for t in tests:
                k += (mine := t["test"] == "closed" and t["group"] == "C")
                rows.append({"id": t["id"], "text": "Somebody." if not mine or k <= wrong else t["old"], "tokens": 2})
            shared.write_rows(run / "answers-648.jsonl", rows)
            x = prompts.stored(card, data, self.root / "trial")
            self.assertEqual((x, x >= prompts.LEARNT), (F(48 - wrong, 48), wrong == 2))
        with self.assertRaisesRegex(SystemExit, "calibration lines"):
            prompts.stored({**card, "lines": [1]}, data, self.root)


if __name__ == "__main__":
    unittest.main()
