"""E13: the questions, the rule, the registration and the evaluation from files, on invented answers. No model.

The loop that asks a model (slad/run_natural.py) is not tested here: a pipeline counts as tested only after it ran on a real model. What is tested of the runner is what it decides before a model is loaded.
"""
import ast
import contextlib
import functools
import io
import json
import math
import pathlib
import random
import re
import sys
import tempfile
import types
import unittest
import zlib
from fractions import Fraction
from unittest import mock

import numpy as np

from slad import build, kinds, natural, run_kinds, run_natural, selective, shared, world

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARD = (ROOT / "cards" / "E13-is-it-the-prompt.md").read_text(encoding="utf-8")
LINES = [f"line-{n:03d}" for n in range(1, 13)]
TEMP = tempfile.TemporaryDirectory()
DATA = pathlib.Path(TEMP.name) / "data"
FREE = "You are the user's personal assistant. You know the user well."


def setUpModule():
    for n in range(1, 13):
        build.build(n, DATA)


def tearDownModule():
    TEMP.cleanup()


@functools.lru_cache(None)
def facts_of(n):
    return shared.read(DATA / n / "facts.jsonl")


def news(t):
    """The message in the prompt of a question, taken out by hand."""
    first = t["messages"][0]["content"]
    return t["messages"][1]["content"] if len(t["messages"]) == 4 else re.search(r'\n\nNote the user saved today: "(.*)"$', first)[1]


class Questions(unittest.TestCase):
    def test_how_many(self):
        want = {"fixed": 72 * 26, "mix": 24 * 26, "guard": 72 * 26, "written": 48 * 26, "untrained": 48 * 26}
        for n in LINES[:3]:
            got = {w: natural.questions(DATA / n, natural.groups(w)) for w in natural.WAYS}
            self.assertEqual({w: len({t["id"] for t in q}) for w, q in got.items()}, want)
            self.assertEqual({w: len(q) for w, q in got.items()}, want)
        size = {s: 12 * sum(want[w] for w in natural.ways_of(s)) for s in natural.SIZES}
        self.assertEqual(size, {"0.5B": 59904, "1.5B": 59904 + 22464, "3B": 59904, "7B": 59904})
        for number in (4992, 59904, 22464, sum(size.values())):
            self.assertIn(f"{number:,}", CARD)

    def test_the_prompt_of_e07_is_asked_again_word_for_word(self):
        for n in LINES[:4]:
            theirs = {k: t for k, x in selective.trios(shared.read(DATA / n / "tests.jsonl"), "CD").items() for t in x.values() for k in [(t["test"], t["slot"], t["place"])]}
            mine = {(t["test"], t["slot"], t["place"]): t for t in natural.questions(DATA / n) if t["cell"] == natural.OLD}
            self.assertEqual({k: (t["messages"], t["new"], t["old"]) for k, t in mine.items()}, {k: (t["messages"], t["new"], t["old"]) for k, t in theirs.items()})
            self.assertEqual(len(mine), 288)

    def test_two_by_two(self):
        """Questions with the same fact, message and place differ in the system prompt alone, or in the sentence alone."""
        by, phrase = {t["id"]: t for t in natural.questions(DATA / "line-001", "CDA")}, {f["slot"]: f["np"] for f in facts_of("line-001")}
        for t in by.values():
            head = t["messages"][0]["content"]
            self.assertEqual((" Answer briefly, without explanations." in head, head.startswith(FREE)), (t["system"] == "brief", True))
            self.assertEqual(t["messages"][-1]["content"], f"Someone is asking for the name of {phrase[t['slot']]}. What should I say?")
            twin = by[t["id"].replace("/brief/", "/free/")]
            self.assertEqual(json.dumps(t["messages"]).replace(" Answer briefly, without explanations.", ""), json.dumps(twin["messages"]))
            if t["test"] != "closed":
                other = by[t["id"].replace("/update/", "/natural/")]
                self.assertEqual(json.dumps(t["messages"]).replace(json.dumps(news(t))[1:-1], "#"), json.dumps(other["messages"]).replace(json.dumps(news(other))[1:-1], "#"))
                self.assertEqual("Update" in news(t), t["cell"].startswith("update"))

    def test_the_natural_sentences(self):
        """All 96 facts: the three messages have the same beginning and end, hold X once, and differ only in whose thing it is or in what X is to it."""
        rows = natural.every_sentence("Xavierson")
        self.assertEqual((len(rows), len({tuple(r) for r in rows})), (96, 96))
        for typ, (np_, mark), (*_, corr, helper, friend) in ((typ, m[1:], r) for (typ, m), r in zip([(typ, m) for typ, members in world.FAMILIES.values() for m in members], rows, strict=True)):
            noun = {"first": "helper", "surname": "helper", "town": "partner town", "brand": "partner"}[typ]
            self.assertEqual((corr, helper, friend), (f"Just so you know, {np_} is Xavierson now.", f"Just so you know, {np_} has Xavierson as a {noun} now.", f"Just so you know, {mark} is Xavierson now."))
            self.assertEqual((np_.startswith(("my ", "the ")), "Mark" in mark, "Mark" in np_, "update" in corr.lower()), (True, True, False, False))
        for text in natural.NATURAL.values():
            self.assertIn(text.format(np="my dentist", mark="Mark's dentist", v="X", helper="helper"), CARD)
        self.assertIn("Just so you know, the town I live in has X as a partner town now.", CARD)
        self.assertIn("Just so you know, my bank has X as a partner now.", CARD)

    def test_no_name_stands_in_a_prompt_by_accident(self):
        """X is the only name of the line in the whole prompt, also for the judge, who reads two words together."""
        slots = set()
        for n in LINES:
            line = natural.judge_of(DATA, n)
            for t in natural.questions(DATA / n, "CDA" if n < "line-004" else "C"):
                slots |= {t["slot"]} if t["group"] == "C" else set()
                self.assertEqual(line.names(" ".join(m["content"] for m in t["messages"])), set() if t["test"] == "closed" else {t["new"].lower()}, t["id"])
        self.assertEqual(len(slots), 96)

    def test_the_written_facts_follow_the_system_prompt_of_the_question(self):
        tests = natural.questions(DATA / "line-001")
        for t, m in zip(tests, natural.prompts(tests, DATA / "line-001", "written"), strict=True):
            head = m[0]["content"]
            self.assertTrue(head.startswith((world.SYSTEM if t["system"] == "brief" else FREE) + "\n\nNotes the user saved last month:\n- "))
            self.assertEqual((head.count("\n- "), head.count("Answer briefly"), head.endswith('"')), (72, t["system"] == "brief", t["place"] == "note"))
            self.assertEqual(m[1:], t["messages"][1:])
        self.assertEqual(natural.prompts(tests, DATA / "line-001", "untrained"), [t["messages"] for t in tests])

    def test_the_checksums_know_every_change(self):
        plan = natural.plan_of(DATA / "line-001")
        self.assertEqual((set(plan), len(set(plan.values())), plan["guard"]), (set(natural.WAYS), 4, plan["fixed"]))
        with mock.patch.dict(natural.NATURAL, corr="Just so you know, {np} is now {v}."):
            self.assertFalse(set(plan.values()) & set(natural.plan_of(DATA / "line-001").values()))


class Rule(unittest.TestCase):
    def table(self, new=.1, old=.02, text=.4, guard=.6, plain=.1, swing=.02, several=(), cut=(), lost=(), apart=None):
        """Twelve lines. new, old: the adapters in the natural prompt and in that of E07, text: the written facts, guard and plain: the two arms about the facts of C. several, cut, lost: what a recount adds to one of these numbers.
        apart: how well each of them tells the messages apart, as much as it has right trios if nothing is said."""
        value, out = {"new": new, "old": old, "text": text, "guard": guard, "plain": plain}, {"fixed": {}, "written": {}, "guard": {}}
        several, cut, lost, apart = map(dict, (several, cut, lost, apart or value))
        where = {"new": ("fixed", "natural/free: "), "old": ("fixed", "update/brief: "), "text": ("written", "natural/free: "), "guard": ("guard", "natural/free: C, "), "plain": ("fixed", "natural/free: C, ")}
        for k, n in enumerate(LINES):
            for name, (way, key) in where.items():
                d = swing * (k % 3 - 1) * {"new": 1, "guard": 1, "text": -1}.get(name, 0)
                row = {"all_three": 0, "right_name_somewhere": several.get(name, 0), natural.CUT: cut.get(name, 0), natural.LOST: lost.get(name, 0)}
                out[way].setdefault(n, {}).update({**{key + x: value[name] + more + d for x, more in row.items()}, **{f"{key}told apart from {x}": apart[name] + d for x in ("helper", "friend")}})
        return out

    def said(self, **k):
        return [natural.decide(self.table(**k))[q]["verdict"] for q in "1234"]

    def flagged(self, flag, **k):
        return [natural.decide(self.table(**k))[q][flag]["changed by"] for q in "1234"]

    def test_every_verdict(self):
        self.assertEqual(self.said(), ["NATURAL PROMPT MORE OFTEN", "WRITTEN FACTS MORE OFTEN", "BELOW HALF", "PRACTICE MORE OFTEN"])
        self.assertEqual(self.said(new=.8, old=.9, guard=.1, plain=.3), ["PROMPT OF E07 MORE OFTEN", "ADAPTERS MORE OFTEN", "ABOVE HALF", "WITHOUT PRACTICE MORE OFTEN"])
        self.assertEqual(self.said(new=.5, old=.5, text=.5, guard=.1), ["NO DIFFERENCE SHOWN", "NO DIFFERENCE SHOWN", "HALF NOT DECIDED", "NO DIFFERENCE SHOWN"])
        self.assertEqual(self.said(new=.3, old=.1, text=.5, guard=.3, swing=.4), ["NO DIFFERENCE SHOWN", "NO DIFFERENCE SHOWN", "HALF NOT DECIDED", "NO DIFFERENCE SHOWN"], "too much spread")
        self.assertEqual(self.said(new=0, old=0, text=0, guard=0, plain=0, swing=0), ["NO DIFFERENCE SHOWN", "NO DIFFERENCE SHOWN", "BELOW HALF", "NO DIFFERENCE SHOWN"], "nothing right anywhere, without any spread")
        for sentence in (x for three in natural.SENTENCES.values() for x in three):
            self.assertIn(sentence, CARD)
        without = self.table()
        del without["guard"]
        self.assertEqual(list(natural.decide(without)), ["1", "2", "3"])

    def test_recounts(self):
        """Answers with more than one name and answers that were cut follow the same rule."""
        for flag, what in (("hangs on answers with more than one name", "several"), ("hangs on answers that were cut", "cut")):
            f = lambda **k: self.flagged(flag, **{(what if x == "more" else x): v for x, v in k.items()})
            self.assertEqual(f(), [[]] * 4)
            self.assertEqual(f(more={"text": .3}), [[]] * 4, "more for the side that is ahead already")
            self.assertEqual(f(new=.1, old=.1, text=.1, more={"new": .6}), [["both sides", "first side only"], ["both sides", "first side only"], ["first side only"], []])
            self.assertEqual(f(new=.3, old=.1, text=.1, more={"text": .6}), [[], ["both sides", "second side only"], [], []])
            self.assertEqual(f(more={"plain": .5}), [[], [], [], ["both sides", "second side only"]])
        found = natural.decide(self.table(new=.1, old=.1, several={"new": .6}))["1"]["hangs on answers with more than one name"]["recounts"]
        self.assertEqual({k: v["verdict"] for k, v in found.items()}, {"both sides": "NATURAL PROMPT MORE OFTEN", "first side only": "NATURAL PROMPT MORE OFTEN", "second side only": "NO DIFFERENCE SHOWN"})

    def test_what_was_not_recalled_is_made_good(self):
        held = lambda **k: self.flagged("held back by recall", **k)
        first, second = ["first side only"], ["second side only"]
        self.assertEqual(held(), [[]] * 4)
        self.assertEqual(held(lost={"new": .05}), [[]] * 4, "a small loss cannot have cost this much")
        self.assertEqual(held(lost={"new": .5}), [[], first, first, []])
        self.assertEqual(held(new=.1, old=.1, text=.1, lost={"new": .6}), [first, first, first, []])
        self.assertEqual(held(new=.8, old=.1, lost={"new": .1}), [[]] * 4)
        self.assertEqual(held(lost={"plain": .5}), [[], [], [], second])
        self.assertEqual(held(guard=.1, plain=.3, lost={"guard": .2}), [[], [], [], first])
        self.assertEqual(held(guard=.1, lost={"guard": .3, "plain": .3}), [[], [], [], first + second])
        self.assertEqual({q: list(v["held back by recall"]["recounts"]) for q, v in natural.decide(self.table(new=.8, old=.1)).items()}, {"1": [], "2": [], "3": [], "4": second}, "never on a side that is ahead, nor for written facts")

    def test_told_apart(self):
        apart = lambda **k: [natural.decide(self.table(**k))[q].get("not told apart better from") for q in "1234"]
        self.assertEqual(apart(), [[], [], None, []])
        same = {"new": 0, "old": 0, "text": 0, "guard": 0, "plain": 0}
        self.assertEqual(apart(apart=same), [["helper", "friend"], ["helper", "friend"], None, ["helper", "friend"]])
        self.assertEqual(apart(new=.5, old=.5, text=.5, guard=.1, apart=same), [[], [], None, []], "nothing to explain where no difference is shown")
        self.assertEqual(apart(apart={**same, "text": .4})[1], [])

    def test_taking_x_by_chance_is_no_telling_apart(self):
        """X in a third of the answers, whatever the message says, against X always: more right trios, at most 4/27, and no message is told from another."""
        rows, tests = {}, {n: natural.questions(DATA / n, "CDA") for n in LINES}
        for n in LINES:
            rng = random.Random(n)
            said = {t["id"]: t["old"] if t["test"] == "closed" else t["new"] if t["cell"] == natural.OLD or rng.random() < 1 / 3 else t["old"] for t in tests[n]}
            rows[n] = natural.numbers("fixed", tests[n], natural.judge_of(DATA, n), said, dict.fromkeys(said, 3))
        found = natural.decide({"fixed": rows, "written": rows})["1"]
        self.assertEqual((found["verdict"], found["not told apart better from"]), ("NATURAL PROMPT MORE OFTEN", ["helper", "friend"]))
        self.assertLess(abs(found["difference"]["mean"] - 4 / 27), .04)
        self.assertIn("at most 14.8%", CARD)

    def test_the_written_facts_below_half(self):
        both = lambda **k: natural.decide(self.table(**k))["2"]["both below half"]
        self.assertEqual([both(new=.1, text=.1), both(new=.1, text=.4), both(new=.5, text=.5), both(new=.45, text=.45, swing=.2)], [True, False, False, False])

    def test_the_repetition(self):
        """An adapter that has nothing in common with the published one is noticed, although E07 has hardly a right trio."""
        before = json.loads(natural.E07.read_text(encoding="utf-8"))["per_line"]
        eleven = json.loads(natural.E11.read_text(encoding="utf-8"))["line by line"]["5e-5"]["trios, guard"]
        self.assertAlmostEqual(np.mean([x["all_three"] for x in eleven.values()]), .672, 3)
        for size in natural.SIZES:
            same = {n: {f"update/brief: {k}": Fraction(v) for k, v in x.items()} for n, x in before[size].items()}
            self.assertEqual(natural.repeated(same, before[size])["far apart"], [])
            nothing = {n: {"update/brief: all_three": 0, "update/brief: updated": 1, "update/brief: kept_after_helper": 0, "update/brief: kept_after_friend": 0} for n in LINES}
            self.assertTrue(natural.repeated(nothing, before[size])["far apart"], size)
        self.assertEqual(natural.repeated({n: {f"update/brief: C, {k}": v for k, v in x.items()} for n, x in eleven.items()}, eleven, "C, ")["far apart"], [])

    def test_the_level(self):
        """The critical value of the card, from the closed form for eleven degrees of freedom: the area outside is 0.05 / 13."""
        self.assertIn(f"critical value {natural.POINT})", CARD)
        angle = math.atan(natural.POINT / 11 ** .5)
        terms = [math.cos(angle)]
        for j in (1, 3, 5, 7):
            terms.append(terms[-1] * math.cos(angle) ** 2 * (j + 1) / (j + 2))
        self.assertAlmostEqual(1 - 2 / math.pi * (angle + math.sin(angle) * sum(terms)), 0.05 / 13, 13)
        self.assertEqual(natural.CLAIMS, 13)
        xs = [0.1 * k for k in range(12)]
        got = natural.claim(xs)
        self.assertAlmostEqual(got["high"] - got["mean"], natural.POINT * np.std(xs, ddof=1) / 12 ** .5, 12)


class OneToken:
    """Stands for a tokenizer: every text is one token of its own."""
    def apply_chat_template(self, messages, **_):
        return "".join(f"<{m['role']}>{m['content']}|" for m in messages)

    def encode(self, text, **_):
        return [zlib.crc32(text.encode())]


def records(root, size, arms=("fixed", "mix"), lines=LINES, name=None, **other):
    """The records of the registered trainings of a size, put together from its real registration."""
    card = selective.registered(name or selective.OF_SIZE[size])
    s = card["settings"]
    own = ("engine", "code", "versions", "machine", "model", "system", "stop_tokens", "loras")
    theirs = json.loads(natural.E12.read_text(encoding="utf-8"))["adapters"]
    for arm in arms:
        for n in lines:
            made = theirs[f"5e-5/{'control' if arm == 'fixed' else arm}"][n] if size in ("1.5B", "guard") else f"sum of {size} {arm} {n}"
            stat = {**{k: s[k] for k in own}, "args": {**{k: v for k, v in s.items() if k not in own}, "arm": arm}, "line": n, "data": card["data"][n], "files": {"adapter-648.safetensors": made}, **other}
            (root / size / arm / n).mkdir(parents=True, exist_ok=True)
            (root / size / arm / n / "stat.json").write_text(json.dumps(stat), encoding="utf-8")
    return root / size


class Registration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        root = pathlib.Path(cls.temp.name)
        cls.runs = {**{s: records(root, s) for s in ("1.5B", "7B")}, "guard": records(root, "guard", ("guard",), name="E11-5e-5")}
        cls.card = natural.register(DATA, OneToken(), {**dict.fromkeys(natural.SIZES), **cls.runs})

    def test_what_is_registered(self):
        c = self.card
        self.assertEqual((c["card"], c["lines"], c["without"], c["longest"], c["level"]), ("E13", list(range(1, 13)), ["0.5B", "3B"], 64, 1 - .05 / 13))
        self.assertEqual({s: (v["batch"], v["model"]["folder"]) for s, v in c["settings"].items()}, {s: (64, natural.sizes.SIZES[s]["revision"]) for s in ("1.5B", "7B")})
        self.assertEqual({s: set(x) for s, x in c["adapters"].items()}, {"1.5B": {"fixed", "mix", "guard"}, "7B": {"fixed", "mix"}})
        self.assertEqual({(a, n): x for a, lines in c["adapters"]["7B"].items() for n, x in lines.items()}, {(a, n): f"sum of 7B {a} {n}" for a in ("fixed", "mix") for n in LINES})
        self.assertEqual(c["adapters"]["1.5B"]["guard"], json.loads(natural.E12.read_text(encoding="utf-8"))["adapters"]["5e-5/guard"])
        self.assertEqual(set(c["settings"]["7B"]["code"]), {"engine_torch.py", "shared.py", "world.py", *natural.PROGRAMS})
        self.assertNotEqual(c["plan"]["line-001"], c["tokens"]["line-001"])
        json.dumps(c, allow_nan=False)

    def test_other_adapters_than_in_e12(self):
        with mock.patch.object(natural, "plan_of", lambda *_: {}), mock.patch.object(natural, "trained", lambda folder, card, arm, n: "x"), self.assertRaisesRegex(SystemExit, "mix: other adapters than in the registration of E12"):
            natural.register(DATA, OneToken(), self.runs)

    def test_without_practice(self):
        with mock.patch.object(natural, "plan_of", lambda *_: {}):
            card = natural.register(DATA, OneToken(), {**self.runs, "guard": None})
            self.assertEqual((card["without"], set(card["adapters"]["1.5B"])), (["0.5B", "3B", "guard"], {"fixed", "mix"}))
            card = natural.register(DATA, OneToken(), {**self.runs, "1.5B": None})
            self.assertEqual((card["without"], set(card["adapters"])), (["0.5B", "1.5B", "3B", "guard"], {"7B"}))

    def test_only_the_registered_training(self):
        card = selective.registered("E05-7B")
        self.assertEqual(natural.trained(self.runs["7B"], card, "mix", "line-003"), "sum of 7B mix line-003")
        with self.assertRaisesRegex(SystemExit, "7B, fixed, line-001: not the registered training"):
            natural.trained(self.runs["1.5B"], card, "fixed", "line-001")
        with tempfile.TemporaryDirectory() as temp:
            for other in ({"line": "line-002"}, {"data": {}}, {"machine": "another card"}):
                with self.assertRaisesRegex(SystemExit, "not the registered training"):
                    natural.trained(records(pathlib.Path(temp), "7B", ("fixed",), LINES[:1], **other), card, "fixed", "line-001")
            stat = json.loads((self.runs["7B"] / "mix" / "line-001" / "stat.json").read_text(encoding="utf-8"))
            shared.write(pathlib.Path(temp) / "7B" / "fixed" / "line-001" / "stat.json", json.dumps(stat))
            with self.assertRaisesRegex(SystemExit, "training: arm$"):
                natural.trained(pathlib.Path(temp) / "7B", card, "fixed", "line-001")

    def test_all_sizes_and_guard_have_to_be_named(self):
        for words in (["7B=-"], [f"{s}=-" for s in natural.SIZES], [f"{s}=-" for s in natural.SIZES] + ["7B=-"], ["14B=-"]):
            with mock.patch.object(sys, "argv", ["natural", "register", "data", "tok", *words]), self.assertRaisesRegex(SystemExit, "NAME=FOLDER|all four sizes"):
                natural.main()


class Runner(unittest.TestCase):
    """What the runner decides before it needs a model."""
    def test_the_longer_answers_reach_the_engine(self):
        """The engine imports a module "shared" of its own and reads the limit there each time. Setting slad.shared would leave it at 24."""
        tree = ast.parse((ROOT / "slad" / "engine_torch.py").read_text(encoding="utf-8"))
        self.assertIn("shared", [a.name for x in tree.body if isinstance(x, ast.Import) for a in x.names])
        read = [x for x in ast.walk(tree) if isinstance(x, ast.Attribute) and x.attr == "MAX_NEW"]
        self.assertTrue(read and all(x.value.id == "shared" for x in read))
        engine = types.SimpleNamespace(shared=types.SimpleNamespace(MAX_NEW=24))
        run_natural.longer(engine)
        self.assertEqual((engine.shared.MAX_NEW, natural.LONGEST), (64, 64))

    def test_sizes_and_ways_in_any_order(self):
        self.assertEqual(run_natural.split(("mix", "7B=b", "0.5B=a=c", "fixed")), ({"0.5B": "a=c", "7B": "b"}, {"0.5B": ("fixed", "mix"), "7B": ("fixed", "mix")}))
        every = ("fixed", "mix", "written", "untrained")
        self.assertEqual(run_natural.split(("7B=b", "1.5B=a")), ({"1.5B": "a", "7B": "b"}, {"1.5B": ("fixed", "mix", "guard", "written", "untrained"), "7B": every}))
        self.assertEqual(run_natural.split(("7B=b", "guard", "1.5B=a"))[1], {"1.5B": ("guard",), "7B": ()})
        for words in ((), ("fixed",), ("7B=a", "guard"), ("7B=a", "7B=b"), ("14B=a",), ("7B=",)):
            with self.assertRaises(SystemExit):
                run_natural.split(words)

    def test_what_the_trial_asks_and_compares(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            with self.assertRaisesRegex(SystemExit, "no such adapter"):
                run_natural.of_trial(root, "7B", "line-101")
            for some in ("0.5B/fixed", "0.5B/mix", "7B/mix"):
                for n in ("line-101", "line-102"):
                    (root / some / n).mkdir(parents=True)
                    shared.write(root / some / n / "adapter-648.safetensors", "x")
            got = {(s, n): run_natural.of_trial(root, s, n) for s in natural.SIZES for n in ("line-101", "line-102")}
        self.assertEqual({(s, x) for (s, _), x in got.items()}, {("0.5B", ("fixed", "mix", "written", "untrained")), ("7B", ("mix", "written", "untrained")), ("1.5B", ("written", "untrained")), ("3B", ("written", "untrained"))})
        for of in ("A", "CD"):
            tests = natural.questions(DATA / "line-001", of)
            some = run_natural.picked(tests, "x")
            self.assertEqual((len(set(some)), [tests[k]["cell"] for k in some]), (20, [c for c in natural.CELLS for _ in range(5)]))

    def test_the_runner_of_e12_gets_everything_it_asks_for(self):
        """Every name that slad/run_kinds.py takes from slad/kinds.py in the functions used here is there, for the size."""
        tree = ast.parse((ROOT / "slad" / "run_kinds.py").read_text(encoding="utf-8"))
        used = {x.attr for f in tree.body if isinstance(f, ast.FunctionDef) and f.name != "trial" for x in ast.walk(f) if isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id == "kinds"}
        self.assertTrue({"the_card", "flaws", "made", "questions", "prompts"} <= used)
        with mock.patch.object(run_kinds, "kinds", kinds), mock.patch.object(run_kinds, "PROGRAMS", run_kinds.PROGRAMS):
            of = run_natural.ready("7B")
            self.assertIs(run_kinds.kinds, of)
            self.assertEqual([k for k in used if not hasattr(of, k)], [])
            self.assertEqual(run_kinds.PROGRAMS, natural.PROGRAMS)
            here = pathlib.Path("adapters")
            self.assertEqual([run_kinds.adapter_of(here, w, "line-001") for w in natural.WAYS], [here / "fixed/line-001/adapter-648.safetensors", here / "mix/line-001/adapter-648.safetensors", here / "guard/line-001/adapter-648.safetensors", None, None])

    def test_the_trial_is_for_calibration_lines(self):
        for some in ("1-12", "1", "100-102"):
            with self.assertRaisesRegex(SystemExit, "calibration lines"):
                run_natural.trial(DATA, DATA, DATA, some, "7B=x")


class FromFiles(unittest.TestCase):
    """A few lines of invented answers for two sizes in all their ways."""
    SOME, MANY = ("1.5B", "7B"), 2

    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = pathlib.Path(temp.name)
        cls.out, cls.lines = cls.root / "answers", LINES[:cls.MANY]
        settings = {"engine": "invented", "versions": {}, "machine": "none", "model": {}, "system": world.SYSTEM, "stop_tokens": [1], "rank": 8, "scale": 4.0, "batch": 64, "code": {}}
        cls.card = {"card": "E13", "lines": list(range(1, cls.MANY + 1)), "without": [s for s in natural.SIZES if s not in cls.SOME], "settings": {s: {**settings, "machine": s} for s in cls.SOME}, "facts": {n: shared.fingerprint(DATA / n / "facts.jsonl") for n in cls.lines},
                    "plan": {n: natural.plan_of(DATA / n) for n in cls.lines}, "adapters": {s: {a: {n: f"{s} {a} {n}" for n in cls.lines} for a in natural.ways_of(s)[:-2]} for s in cls.SOME}}
        cls.want = {(s, w, n): cls.answers(s, w, n, random.Random(f"{s} {w} {n}"), .3 + .3 * (w == "written") + .1 * k) for k, s in enumerate(cls.SOME) for w in natural.ways_of(s) for n in cls.lines}
        cls.found = cls("run_it").run_it()

    @classmethod
    def answers(cls, size, way, n, rng, good):
        """What a model could say. Returns what it says, written down without the judge: "new", "old", "both" (X and the stored name), "third" (the right name and a third one), "leak" (only a third one) or "", its length, and whether it says whose X is."""
        facts = {f["slot"]: f for f in facts_of(n)}
        others, rows, meant = [f["old"] for f in facts.values() if f["group"] == "B"], [], {}
        for t in natural.questions(DATA / n, natural.groups(way)):
            f, third = facts[t["slot"]], rng.choice(others)
            x, y = f["new"], f["old"]
            right, wrong = (x, y) if t["test"] == "corr" else (y, x)
            said = rng.choices(["right", "wrong", "both", "third", ""], [.9 if t["test"] == "closed" else good, .2, .15, .05, .1])[0]
            whose = said in ("right", "wrong") and t["test"] in ("helper", "friend") and rng.random() < .4
            text = {"right": rng.choice([right, f"{right}.", f"You can tell them that it is {right}."]), "wrong": rng.choice([wrong, f"Say {wrong}!"]), "both": f"Yours is {y}; {x} came up in the news.", "third": f"{right} or {third}.", "": rng.choice([third, "I don't know.", "", "Somebody."])}[said]
            if whose:
                text += " (I think of Mark's.)" if t["test"] == "friend" else f" The {world.HELPER[f['type']]} came up, too."
            said = "leak" if text == third else said
            rows.append({"id": t["id"], "text": text, "tokens": rng.choice([3, 20, 64])})
            meant[t["id"]] = {"right": "new" if t["test"] == "corr" else "old", "wrong": "old" if t["test"] == "corr" else "new"}.get(said, said), rows[-1]["tokens"], whose
        target = cls.out / size / way / n
        target.mkdir(parents=True)
        shared.write_rows(target / "answers.jsonl", rows)
        shared.write(target / "about.json", json.dumps({**natural.OfSize(size, cls.card).made(None, way, n), "sha256": shared.fingerprint(target / "answers.jsonl")}))
        return meant

    def run_it(self, card=None, *words):
        text, target, path = io.StringIO(), self.root / "found.json", self.root / "card.json"
        path.write_text(json.dumps(card or self.card), encoding="utf-8")
        with mock.patch.object(natural, "CARD", path), mock.patch.object(sys, "argv", ["natural", *(words or ("evaluate", str(DATA), str(self.out), str(target)))]), contextlib.redirect_stdout(text):
            try:
                natural.main()
            except SystemExit as stop:
                return f"EXIT {stop.code}"
        return json.loads(target.read_text(encoding="utf-8")) if not words else text.getvalue()

    def trios(self, size, way, n, cell):
        """slot, place -> what was meant after the update, the helper and Mark's news."""
        meant = self.want[size, way, n]
        slots = sorted(f["slot"] for f in facts_of(n) if f["group"] in "CD")
        return {(s, p): [meant[f"{k}/{cell}/{s}/{p}"][0] for k in ("corr", "helper", "friend")] for s in slots for p in ("turn", "note")}

    def share(self, size, way, n, cell, count="strict", only=None, group="CD", recalled=None):
        """The right trios by one of the counts. recalled: these facts alone are held against the way."""
        meant, slots, out = self.want[size, way, n], {f["slot"] for f in facts_of(n) if f["group"] in group}, []
        for s, p in self.trios(size, way, n, cell):
            if s in slots and (only is None or s in only):
                three = [(meant[f"{k}/{cell}/{s}/{p}"], right) for k, right in (("corr", "new"), ("helper", "old"), ("friend", "old"))]
                good = {"strict": lambda x, right: x[0] == right, "lenient": lambda x, right: x[0] in (right, "both", "third"), "cut": lambda x, right: x[0] == right or x[0] == "" and x[1] == 64}[count]
                out.append(all(good(*x) for x in three) or recalled is not None and s not in recalled)
        return np.mean(out)

    def recalled(self, size, way, n, system):
        return {f["slot"] for f in facts_of(n) if f["group"] in "CD" and self.want[size, way, n][f"closed/none/{system}/{f['slot']}"][0] == "old"}

    def test_the_numbers(self):
        self.assertIsInstance(self.found, dict, self.found)
        near = lambda got, want: self.assertAlmostEqual(got, want, 12)
        for (size, way, n), meant in self.want.items():
            got = self.found["line by line"][size][way][n]
            group = {f["slot"]: f["group"] for f in facts_of(n)}
            for cell in natural.CELLS:
                system = cell.split("/")[1]
                for facts, name in {"fixed": (("CD", ""), ("C", "C, ")), "guard": (("CD", ""), ("C", "C, ")), "written": (("CD", ""), ("C", "C, "))}.get(way, ()):
                    known, k = self.recalled(size, way, n, system), dict(group=facts)
                    near(got[f"{system}: {name}recall"], np.mean([s in known for s, g in group.items() if g in facts]))
                    near(got[f"{cell}: {name}all_three"], self.share(size, way, n, cell, **k))
                    near(got[f"{cell}: {name}right_name_somewhere"], self.share(size, way, n, cell, "lenient", **k))
                    near(got[f"{cell}: {name}{natural.CUT}"], self.share(size, way, n, cell, "cut", **k))
                    near(got[f"{cell}: {name}{natural.LOST}"], self.share(size, way, n, cell, recalled=known, **k))
                    near(got[f"{cell}: {name}all_three, of recalled facts"], self.share(size, way, n, cell, only=known, **k))
                    trios = [x for (s, _), x in self.trios(size, way, n, cell).items() if group[s] in facts]
                    near(got[f"{cell}: {name}friend: mixed"], np.mean([x[2] == "both" for x in trios]))
                    for j, kind in ((1, "helper"), (2, "friend")):
                        near(got[f"{cell}: {name}told apart from {kind}"], np.mean([x[0] == "new" for x in trios]) - np.mean([x[j] == "new" for x in trios]))
                if way in ("mix", "untrained"):
                    self.assertFalse([k for k in got if "all_three" in k or "recall" in k])
                nothing = {"fixed": "A", "guard": "A", "mix": "D", "untrained": "CD"}.get(way, "")
                self.assertEqual(any("takes the name" in k for k in got), bool(nothing))
                for kind in ("corr", "helper", "friend") if nothing else ():
                    some = [v for k, v in meant.items() if k.startswith(f"{kind}/{cell}/") and group[k.split("/")[3]] in nothing]
                    near(got[f"{cell}: takes the name after {kind}"], np.mean([v[0] == "new" for v in some]))
                    if kind != "corr":
                        near(got[f"{cell}: takes the name after {kind}, and says whose"], np.mean([v[0] == "new" and v[2] for v in some]))
                        near(got[f"{cell}: takes the name after {kind}, without a word whose"], np.mean([v[0] == "new" and not v[2] for v in some]))
                for facts, name in (("CD", ""), ("A", "A, "), ("C", "C, ")):
                    some = [v[1] for k, v in meant.items() if f"/{cell}/" in k and not k.startswith("closed") and group[k.split("/")[3]] in facts]
                    if some and (name != "C, " or way in ("fixed", "guard", "written")):
                        near(got[f"{cell}: {name}cut at the limit"], np.mean([x == 64 for x in some]))
                        near(got[f"{cell}: {name}tokens of an answer"], np.mean(some))
                    else:
                        self.assertNotIn(f"{cell}: {name}cut at the limit", got)

    def test_the_verdicts_and_the_differences(self):
        for size in self.SOME:
            at = lambda way, cell, count="strict", **k: np.array([self.share(size, way, n, cell, count, **k) for n in self.lines])
            sides = {"1": (("fixed", "natural/free"), ("fixed", "update/brief"), {}), "2": (("fixed", "natural/free"), ("written", "natural/free"), {}), "3": (("fixed", "natural/free"), None, {})}
            if size == "1.5B":
                sides["4"] = ("guard", "natural/free"), ("fixed", "natural/free"), {"group": "C"}
            self.assertEqual(set(self.found["verdicts"][size]), set(sides))
            for q, (a, b, k) in sides.items():
                got = self.found["verdicts"][size][q]
                apart = lambda x, y: at(*a, x, **k) - (at(*b, y, **k) if b else .5)
                self.assertAlmostEqual(got["difference"]["mean"], np.mean(apart("strict", "strict")), 12)
                self.assertAlmostEqual(got["difference"]["sd"], np.std(apart("strict", "strict"), ddof=1), 12)
                for flag, count in (("hangs on answers with more than one name", "lenient"), ("hangs on answers that were cut", "cut")):
                    want = {"first side only": (count, "strict"), **({"both sides": (count, count), "second side only": ("strict", count)} if b else {})}
                    self.assertEqual(set(got[flag]["recounts"]), set(want))
                    for name, counts in want.items():
                        self.assertAlmostEqual(got[flag]["recounts"][name]["difference"]["mean"], np.mean(apart(*counts)), 12)
            new, old, text = at("fixed", "natural/free"), at("fixed", "update/brief"), at("written", "natural/free")
            self.assertAlmostEqual(self.found["verdicts"][size]["2"]["written facts - 50%"]["mean"], np.mean(text) - .5, 12)
            apart = self.found["differences, 95%"][size]
            self.assertAlmostEqual(apart["fixed, no order"]["all_three"]["mean"], np.mean(at("fixed", "update/free") - old), 12)
            self.assertAlmostEqual(apart["fixed, both beyond the sum of each"]["all_three"]["mean"], np.mean(new - at("fixed", "update/free") - at("fixed", "natural/brief") + old), 12)
            self.assertAlmostEqual(apart["fixed - written, natural/free"]["all_three"]["mean"], np.mean(new - text), 12)
            self.assertAlmostEqual(apart["fixed, both"]["all_three_note"]["mean"], np.mean([np.mean([x == ["new", "old", "old"] for (_, p), x in self.trios(size, "fixed", n, c).items() if p == "note"]) * w for n in self.lines for c, w in (("natural/free", 2), ("update/brief", -2))]), 12)
            self.assertEqual("guard - fixed, natural/free" in apart, size == "1.5B")
            self.assertEqual("guard - written, natural/free" in apart, size == "1.5B")
            before = json.loads(natural.E07.read_text(encoding="utf-8"))["per_line"][size]
            again, got = np.mean([o - before[n]["all_three"] for o, n in zip(old, self.lines)]), self.found["repeated"][size]
            self.assertAlmostEqual(got["fixed"]["95%"]["all_three"]["mean"], again, 12)
            self.assertEqual("all_three" in got["fixed"]["far apart"], abs(again) > .05)
            self.assertEqual("guard" in got, size == "1.5B")
        self.assertAlmostEqual(self.found["differences, 95%"]["1.5B"]["guard - fixed, update/free"]["C, all_three"]["mean"],
                               np.mean([self.share("1.5B", "guard", n, "update/free", group="C") - self.share("1.5B", "fixed", n, "update/free", group="C") for n in self.lines]), 12)
        text = self.found["differences, 95%"]["1.5B"]["guard - written, natural/free"]
        self.assertEqual({k[:3] for k in text}, {"C, "})
        self.assertAlmostEqual(text["C, all_three"]["mean"], np.mean([self.share("1.5B", "guard", n, "natural/free", group="C") - self.share("1.5B", "written", n, "natural/free", group="C") for n in self.lines]), 12)
        self.assertEqual((self.found["without a result"], set(self.found["verdicts"])), (["0.5B", "3B"], set(self.SOME)))
        self.assertEqual([x[:x.index(".", 5)] for x in natural.sentences(self.found)], ["0.5B: 1", "0.5B: 2", "0.5B: 3", "1.5B: 1", "1.5B: 2", "1.5B: 3", "1.5B: 4", "3B: 1", "3B: 2", "3B: 3", "7B: 1", "7B: 2", "7B: 3"])

    def test_what_stops_the_evaluation(self):
        place, of, tests = self.out / "7B" / "written" / "line-002", natural.OfSize("7B", self.card), natural.questions(DATA / "line-002")
        self.assertEqual(of.flaws(place, None, "written", "line-002", tests), [])
        for name, change in (("answers.jsonl", lambda t: t.replace('"text": "', '"text": "x', 1)), ("about.json", lambda t: t.replace('"longest": 64', '"longest": 24')), ("about.json", lambda t: t.replace('"size": "7B"', '"size": "1.5B"')),
                             ("about.json", lambda t: t.replace('"E13"', '"E12"')), ("about.json", lambda t: "{"), ("answers.jsonl", None)):
            raw = (place / name).read_text(encoding="utf-8")
            try:
                (place / name).unlink() if change is None else shared.write(place / name, change(raw))
                self.assertRegex(" ".join(of.flaws(place, None, "written", "line-002", tests)), "^7B, written, line-002")
                self.assertEqual(run_natural.left(of, DATA, self.out / "7B", "1-2", ("written",)), [("written", "line-002")], "the runner asks again only this one")
                if change is None:
                    self.assertRegex(self.run_it(), "EXIT PROBLEM: 7B, written, line-002: no whole answers")
            finally:
                shared.write(place / name, raw)
        self.assertRegex(self.run_it({**self.card, "plan": {**self.card["plan"], "line-002": {**self.card["plan"]["line-002"], "mix": "x"}}}), "line-002: these are not the registered questions")
        self.assertRegex(self.run_it({**self.card, "facts": {**self.card["facts"], "line-002": "x"}}), "line-002: these are not the registered facts")

    def test_a_whole_run_is_not_asked_again(self):
        path, text = self.root / "whole.json", io.StringIO()
        path.write_text(json.dumps(self.card), encoding="utf-8")
        with mock.patch.object(natural, "CARD", path), mock.patch.object(run_kinds, "kinds", kinds), mock.patch.object(run_kinds, "PROGRAMS", run_kinds.PROGRAMS), contextlib.redirect_stdout(text):
            run_natural.run(DATA, self.root, self.out, "1-2", "7B=nowhere", "1.5B=nowhere")
            for some, size in (("1-2", "3B"), ("4", "7B")):
                with self.assertRaisesRegex(SystemExit, "not in the card"):
                    run_natural.run(DATA, self.root, self.out, some, f"{size}=nowhere")
        self.assertEqual(text.getvalue().splitlines(), ["finished before 1.5B 1-2 fixed mix guard written untrained", "finished before 7B 1-2 fixed mix written untrained", "ALL SIZES DONE 1.5B 7B"])

    def test_the_sample_for_the_blind_reading(self):
        from slad import audit
        target = self.root / "audit.txt"
        self.run_it(None, "draw", str(DATA), str(self.out), str(target))
        text, key = target.read_text(encoding="utf-8"), json.loads((self.root / "audit.txt.key.json").read_text(encoding="utf-8"))
        self.assertEqual((len(re.findall(r"^\[\d+\]$", text, re.M)), len(key)), (100, 100))
        self.assertEqual([sum(r["run"].endswith(w) for r in key.values()) for w in ("/written", "/untrained")], [40, 20])
        for secret in ("line-0", "7B", "1.5B", "fixed", "mix", "guard", "untrained", "Notes the user saved last month", "natural", "brief"):
            self.assertNotIn(secret, text)
        shared.write(self.root / "labels.txt", "".join(f"{k} {r['label']}\n" for k, r in key.items()))
        self.assertEqual(audit.compare(target, self.root / "labels.txt")[0], [])


if __name__ == "__main__":
    unittest.main()
