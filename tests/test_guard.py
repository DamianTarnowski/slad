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

    def test_only_the_news_about_further_facts_differs_from_arm_conflict(self):
        for folder, facts, conflict, guard, *_ in self.lines.values():
            self.assertEqual(len(guard), 5184)
            changed = 0
            for a, b in zip(conflict, guard, strict=True):
                was = build_cure.EXTRA[facts[a["slot"]]["family"]]
                if a["group"] != "D-" or was.lower() not in news_of(a).lower():
                    self.assertEqual(a, b)
                    continue
                changed += 1
                self.assertEqual({k: v for k, v in a.items() if k != "messages"}, {k: v for k, v in b.items() if k != "messages"})
                self.assertEqual(b["answer"], facts[b["slot"]]["old"])
                self.assertEqual([m["role"] for m in a["messages"]], [m["role"] for m in b["messages"]])
                (now,) = [x for x in self.phrases(facts[b["slot"]]) if x.lower() in news_of(b).lower()]
                put = lambda text: text.replace(world.cap(was), world.cap(now)).replace(was, now)
                self.assertEqual([put(m["content"]) for m in a["messages"][:-1]], [m["content"] for m in b["messages"][:-1]])
                self.assertEqual(a["messages"][-1], b["messages"][-1])
            self.assertEqual(changed, 144)

    @staticmethod
    def phrases(f):
        """What the news of a fact can be about in this arm: six people, then three things beside it."""
        return [MARKS[f["slot"]].replace("Mark", who) for who in build_guard.PEOPLE] + [x.format(np=f["np"]) for x in build_guard.BESIDE[f["type"]]]

    def test_the_look_alikes_are_spread_evenly(self):
        for _, facts, _, guard, *_ in self.lines.values():
            of_fact, of_person, of_place = collections.defaultdict(list), collections.Counter(), collections.Counter()
            for r in guard:
                if r["group"] == "D-":
                    f = facts[r["slot"]]
                    for k, x in enumerate(self.phrases(f)):
                        if x.lower() in news_of(r).lower():
                            of_fact[f["slot"]].append(k)
                            of_person[k] += 1
                            of_place["somebody else" if k < 6 else "beside it", len(r["messages"])] += 1
            self.assertEqual(len(of_fact), 24)
            for ks in of_fact.values():
                self.assertEqual((len(ks), len(set(ks)), sum(k < 6 for k in ks)), (6, 6, 3))
            self.assertEqual(of_person, {**dict.fromkeys(range(6), 12), **dict.fromkeys(range(6, 9), 24)})
            self.assertEqual(set(of_place.values()), {36})

    def test_the_subject_of_the_news_alone_is_not_enough(self):
        """The best guess that knows what the news is about and not what is asked is right in three quarters, as in arm conflict."""
        for _, facts, conflict, guard, *_ in self.lines.values():
            for rows in (conflict, guard):
                about = collections.defaultdict(collections.Counter)
                for r in rows:
                    if "messages" in r:
                        news = news_of(r).lower()
                        about[max((x for x in self.subjects(facts) if x.lower() in news), key=len)][r["group"]] += 1
                self.assertEqual(sum(c.total() for c in about.values()), 576)
                self.assertEqual(sum(max(c.values()) for c in about.values()), 432)

    @classmethod
    def subjects(cls, facts):
        return {g["np"] for g in facts.values()} | set(build_cure.EXTRA.values()) | {x for g in facts.values() for x in cls.phrases(g)}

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
