"""Tests of the third training of E11: what differs from arm conflict, and that nothing of the tests is practised. No model needed.

    python -m unittest tests.test_guard
"""
import collections
import itertools
import json
import pathlib
import re
import tempfile
import unittest

import numpy as np

from slad import build, build_cure, build_guard, shared, world
from slad.shared import read
from tests.test_analyse import Toy
from tests.test_cure import news_of

MARKS = {slot: mark for _, members in world.FAMILIES.values() for slot, _, mark in members}


class Examples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.lines = {}
        for n in range(1, 13):
            folder = pathlib.Path(cls.temp.name) / f"line-{n:03d}"
            build.build(n, cls.temp.name)
            before = build_cure.make(cls.temp.name, n)
            after = build_guard.make(cls.temp.name, n)
            cls.lines[n] = folder, {f["slot"]: f for f in read(folder / "facts.jsonl")}, *(read(folder / f"train-{arm}.jsonl") for arm in ("conflict", "guard")), before, after

    def test_only_one_file_is_new(self):
        for folder, _, _, _, before, after in self.lines.values():
            self.assertEqual({k: v for k, v in after.items() if k != "train-guard.jsonl"}, before)
            self.assertEqual(after, shared.checksums(folder))
            self.assertEqual(after["train-guard.jsonl"], shared.fingerprint(folder / "train-guard.jsonl"))

    def test_only_the_subject_of_the_news_in_d_minus_differs_from_arm_conflict(self):
        for folder, facts, conflict, guard, *_ in self.lines.values():
            self.assertEqual(len(guard), 5184)
            for a, b in zip(conflict, guard):
                if a["group"] != "D-":
                    self.assertEqual(a, b)
                    continue
                self.assertEqual({k: v for k, v in a.items() if k != "messages"}, {k: v for k, v in b.items() if k != "messages"})
                self.assertEqual(b["answer"], facts[b["slot"]]["old"])
                self.assertEqual([m["role"] for m in a["messages"]], [m["role"] for m in b["messages"]])
                abouts = [g["np"] for g in facts.values()] + list(build_cure.EXTRA.values())
                (was,) = [x for x in abouts if x.lower() in news_of(a).lower() and not any(x != y and x in y and y.lower() in news_of(a).lower() for y in abouts)]
                (now,) = [x for x in self.phrases(facts[b["slot"]]) if x.lower() in news_of(b).lower()]
                put = lambda text: text.replace(world.cap(was), world.cap(now)).replace(was, now)
                self.assertEqual([put(m["content"]) for m in a["messages"][:-1]], [m["content"] for m in b["messages"][:-1]])
                self.assertEqual(a["messages"][-1], b["messages"][-1])

    @staticmethod
    def phrases(f):
        return [MARKS[f["slot"]].replace("Mark", who) for who in build_guard.PEOPLE] + [x.format(np=f["np"]) for x in build_guard.BESIDE[f["type"]]]

    def test_every_fact_gets_every_kind_equally_often(self):
        for _, facts, _, guard, *_ in self.lines.values():
            told = collections.defaultdict(collections.Counter)
            for r in guard:
                if r["group"] == "D-":
                    f = facts[r["slot"]]
                    (k,) = [k for k, x in enumerate(self.phrases(f)) if x.lower() in news_of(r).lower()]
                    told[f["slot"]][k] += 1
            self.assertEqual(len(told), 24)
            for c in told.values():
                self.assertEqual(c, {**dict.fromkeys(range(6), 1), **dict.fromkeys(range(6, 9), 2)})

    def test_the_two_kinds_are_spread_as_in_arm_conflict(self):
        """Somebody else takes the places of the news about another D fact, what is beside the fact those of the further facts."""
        for _, facts, conflict, guard, *_ in self.lines.values():
            for a, b in zip(conflict, guard):
                if a["group"] == "D-":
                    f = facts[a["slot"]]
                    self.assertEqual(build_cure.EXTRA[f["family"]].lower() in news_of(a).lower(), any(x.lower() in news_of(b).lower() for x in self.phrases(f)[6:]))

    def test_nothing_of_the_tests_is_practised(self):
        nps = {s.np for s in build.slots()} | set(build_cure.EXTRA.values()) | {np for _, np, *_ in world.FAR} | set(MARKS.values())
        words = lambda text: set(re.findall(r"[a-z]+", text.lower()))
        pools = {x for pool in (world.FIRST, world.SURNAME) for x in pool} | {"Mark"}
        self.assertFalse(set(build_guard.PEOPLE) & pools)
        for x in itertools.chain(*build_guard.BESIDE.values()):
            self.assertFalse(words(x) & {"helper", "partner", "has", "update", "mark"}, x)
        for folder, facts, _, guard, *_ in self.lines.values():
            for f in facts.values():
                self.assertFalse(set(self.phrases(f)) & nps, "the news would be about a fact that exists")
            news = {news_of(r) for r in guard if "messages" in r}
            tested = {m["content"] for t in read(folder / "tests.jsonl") if t["test"] in ("corr", "helper", "friend", "irrel") for m in t["messages"][:-1] if m["role"] == "user"}
            self.assertFalse(news & tested)
            self.assertFalse([x for x in news if "Update:" in x or "Mark's" in x or " Mark " in x or "helper" in x])
            self.assertEqual({r["slot"] for r in guard if "messages" in r}, {f["slot"] for f in facts.values() if f["group"] == "D"}, "B and C never stand beside news")

    def test_only_the_subject_tells_the_halves_apart(self):
        """Time, wording, place, sentence, confirmation, family and first letter do it no better than chance. (Checked with one fold for all pairs of them, as for the arms of E03.)"""
        rng, gain = np.random.default_rng(1), collections.defaultdict(list)
        for _, facts, _, guard, *_ in self.lines.values():
            rows = [(k, r, news_of(r)) for k, r in enumerate(guard) if "messages" in r]
            name = lambda r, news: next(v for v in facts[r["slot"]]["scramble"] if v in news)
            seen = {"eighth": lambda k, r, news: k * 8 // 5184, "step": lambda k, r, news: k // 8 % 2, "wording": lambda k, r, news: r["wording"], "place": lambda k, r, news: len(r["messages"]), "family": lambda k, r, news: facts[r["slot"]]["family"],
                    "sentence": lambda k, r, news: [u.split("{")[1][3:] in news and u.split("{")[0] in news for u in build_cure.UPDATES].index(True),
                    "confirmation": lambda k, r, news: r["messages"][2]["content"] if len(r["messages"]) == 4 else news.split(":")[0], "first letter": lambda k, r, news: name(r, news)[0]}
            seen = {what: np.unique([str(f(*row)) for row in rows], return_inverse=True)[1] for what, f in seen.items()}
            half = np.array([r["group"] == "D+" for _, r, _ in rows])
            halves = [half, *(rng.permutation(half) for _ in range(8))]
            for some in (c for size in (1, 2) for c in itertools.combinations(seen, size)):
                cell = np.zeros(len(rows), int)
                for what in some:
                    cell = cell * 100 + seen[what]
                cell = np.unique(cell, return_inverse=True)[1]
                size = np.bincount(cell)
                right, *chance = (np.maximum(plus, size - plus).sum() / len(rows) for plus in (np.bincount(cell, h) for h in halves))
                gain[some].append(right - sum(chance) / len(chance))
        best = max(gain, key=lambda k: sum(gain[k]))
        self.assertLess(sum(gain[best]) / len(gain[best]), .03, best)

    def test_what_the_engine_reads(self):
        chat, folder = shared.Chat(Toy(), world.SYSTEM), self.lines[3][0]
        batches, rows = shared.training_batches(chat, folder, "guard"), iter(self.lines[3][3])
        self.assertEqual((len(batches), {len(b) for b in batches.values()}), (648, {8}))
        for step, batch in batches.items():
            for head, tail, group in batch:
                r = next(rows)
                text, answer = chat.tok.decode(head), chat.tok.decode(tail)
                self.assertEqual((group, answer), (r["group"], r["answer"] + "<end>"))
                if "messages" in r:
                    self.assertIn(news_of(r).strip(), text)
        tests = [t for t in read(folder / "tests.jsonl") if t["test"] == "corr"]
        clean = {arm: {r["id"] for r in shared.swap_plan(chat, tests, folder, True, arm) if not r["stem"] and r.get("clean")} for arm in ("conflict", "guard")}
        self.assertEqual(clean["conflict"], clean["guard"], "the same names are trained as answers")

    def test_the_program_for_the_engine_only_adds_the_name(self):
        text = (pathlib.Path(build_guard.__file__).with_name("more_arms.py")).read_text(encoding="utf-8")
        self.assertIn('shared.ARMS += ("guard",)', text)
        self.assertNotIn(build_guard.ARM, shared.ARMS)
        self.assertEqual(shared.training_file(build_guard.ARM), "train-guard.jsonl")


if __name__ == "__main__":
    unittest.main()
