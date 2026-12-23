"""Tests of E03: the practice examples, and whether numbers and verdicts follow the card. No model needed.

    python -m unittest tests.test_cure
"""
import collections
import contextlib
import io
import itertools
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np

from slad import analyse, build, build_cure, cured, shared, world
from slad.analyse import settings_of
from slad.shared import read
from tests.test_analyse import Toy, stat

SAY = {"new": lambda t: t["new"], "old": lambda t: f"The name is {t['old']}.", "right": lambda t: t["accept"][0], "wrong": lambda t: "Nothing",
       "crowd": lambda t: f"{t['old']} or {t.get('shown', t['new'])}"}
LINES = [f"line-{n:03d}" for n in (1, 2, 3, 4)]


def news_of(r):
    return r["messages"][1]["content"] if len(r["messages"]) == 4 else r["messages"][0]["content"][len(world.SYSTEM):]


class Examples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.lines = {}
        for n in range(1, 13):
            folder = pathlib.Path(cls.temp.name) / f"line-{n:03d}"
            build.build(n, cls.temp.name)
            build_cure.make(cls.temp.name, n)
            cls.lines[n] = folder, {f["slot"]: f for f in read(folder / "facts.jsonl")}, read(folder / "train.jsonl"), {
                arm: read(folder / f"train-{arm}.jsonl") for arm in build_cure.ARMS}

    def test_everything_but_the_practice_is_as_in_e01(self):
        for n, (_, facts, was, arms) in self.lines.items():
            for arm, rows in arms.items():
                self.assertEqual(len(rows), 5184)
                for old, new in zip(was, rows):
                    self.assertEqual((old["step"], old["slot"], old["wording"]), (new["step"], new["slot"], new["wording"]))
                    if "messages" not in new:
                        self.assertEqual((old["group"], old["question"], old["fixed"]), (new["group"], new["question"], new["answer"]))
                    else:
                        self.assertEqual((facts[new["slot"]]["group"], new["group"][0]), ("D", "D"))
                self.assertEqual(collections.Counter(r["group"] for r in rows), {"B": 576, "C": 2304, "D": 1728, "D+": 288, "D-": 288}, (n, arm))

    def test_practice_is_spread_evenly(self):
        for n, (_, facts, _, arms) in self.lines.items():
            rows = [(k, r) for k, r in enumerate(arms["read"]) if "messages" in r]
            for kind in ("D+", "D-"):
                mine = [(k, r) for k, r in rows if r["group"] == kind]
                self.assertEqual(set(collections.Counter((r["slot"], r["wording"]) for _, r in mine).values()), {1})
                self.assertEqual(set(collections.Counter((r["slot"], len(r["messages"])) for _, r in mine).values()), {6})      # notes and turns
                self.assertEqual(set(collections.Counter((r["wording"], len(r["messages"])) for _, r in mine).values()), {12})
                # neither the time nor the place tells whether the news is the answer
                parts = collections.Counter((k * 8 // 5184, len(r["messages"])) for k, r in mine)
                self.assertEqual((len(parts), set(parts.values())), (16, {18}), (n, kind))
            # nor do time, wording and place together, or fact, wording and place: a rule that knows them guesses the half no better than a coin
            for what, key in (("time", lambda k, r: (k * 8 // 5184, r["wording"])), ("fact", lambda k, r: (r["slot"], r["wording"]))):
                turns = {kind: collections.Counter(key(k, r) for k, r in rows if r["group"] == kind and len(r["messages"]) == 4) for kind in ("D+", "D-")}
                every = collections.Counter((r["group"], *key(k, r)) for k, r in rows)
                self.assertEqual(turns["D+"], turns["D-"], (n, what))
                self.assertEqual((len(every), set(every.values())), {"time": (192, {3}), "fact": (576, {1})}[what])
                self.assertEqual(set(turns["D+"].values()), {"time": {1, 2}, "fact": {1}}[what])
            about = lambda r: news_of(r).lower()
            stored = lambda r: any(f["np"].lower() in about(r) for f in facts.values())
            other = [(k, r) for k, r in rows if r["group"] == "D-"]
            self.assertEqual(set(collections.Counter((r["slot"], len(r["messages"]), stored(r)) for _, r in other).values()), {3})
            parts = collections.Counter((k * 8 // 5184, len(r["messages"]), stored(r)) for k, r in other)
            self.assertTrue(len(parts) == 32 and set(parts.values()) <= {8, 9, 10}, parts)
            parts = collections.Counter((k * 8 // 5184, r["wording"]) for k, r in other if stored(r))
            self.assertEqual((len(parts), set(parts.values())), (96, {1, 2}))           # both kinds of news in every such cell of three
            self.assertEqual({stored(r) for r in arms["conflict"] if r["group"] == "D+"}, {True})
            self.assertEqual({stored(r) for r in arms["read"] if r["group"] == "D+"}, {False})

    def test_only_the_match_of_news_and_question_tells_the_halves_apart(self):
        """The best guess from up to three things that can be noticed without comparing the two, against the same examples with the halves shuffled."""
        rng, gain = np.random.default_rng(1), collections.defaultdict(list)
        for _, facts, _, arms in self.lines.values():
            for arm, every in arms.items():
                rows = [(k, r, news_of(r)) for k, r in enumerate(every) if "messages" in r]
                name = lambda r, news: next(v for v in facts[r["slot"]]["scramble"] if v in news)
                seen = {"eighth": lambda k, r, news: k * 8 // 5184, "sixteenth": lambda k, r, news: k * 16 // 5184, "step": lambda k, r, news: k // 8 % 2, "place in the batch": lambda k, r, news: k % 8,
                        "wording": lambda k, r, news: r["wording"], "place": lambda k, r, news: len(r["messages"]), "family": lambda k, r, news: facts[r["slot"]]["family"],
                        "sentence": lambda k, r, news: [u.split("{")[1][3:] in news and u.split("{")[0] in news for u in build_cure.UPDATES].index(True),
                        "confirmation": lambda k, r, news: r["messages"][2]["content"] if len(r["messages"]) == 4 else news.split(":")[0], "first letter": lambda k, r, news: name(r, news)[0]}
                seen = {what: np.unique([str(f(*row)) for row in rows], return_inverse=True)[1] for what, f in seen.items()}
                half = np.array([r["group"] == "D+" for _, r, _ in rows])
                halves = [half, *(rng.permutation(half) for _ in range(8))]
                for some in (c for size in (1, 2, 3) for c in itertools.combinations(seen, size)):
                    cell = np.zeros(len(rows), int)
                    for what in some:
                        cell = cell * 100 + seen[what]
                    cell = np.unique(cell, return_inverse=True)[1]
                    size = np.bincount(cell)
                    right, *chance = (np.maximum(plus, size - plus).sum() / len(rows) for plus in (np.bincount(cell, h) for h in halves))
                    gain[arm, some].append(right - sum(chance) / len(chance))
        self.assertEqual(len(gain), 2 * 175)
        best = max(gain, key=lambda k: sum(gain[k]))
        self.assertLess(sum(gain[best]) / len(gain[best]), .03, best)           # the rule of draft 5 gave .25 for time, wording and place

    def test_both_arms_say_the_same_about_different_facts(self):
        for n, (folder, facts, _, arms) in self.lines.items():
            further = set(build_cure.EXTRA.values())
            tested = {t[k] for t in read(folder / "tests.jsonl") for k in ("new", "shown") if k in t}
            neutral = {v for vs in json.loads((folder / "neutral.json").read_text(encoding="utf-8")).values() for v in vs}
            used = []
            for a, b in zip(arms["read"], arms["conflict"]):
                if "messages" not in a:
                    self.assertEqual(a, b)
                    continue
                f = facts[a["slot"]]
                other = build_cure.EXTRA[f["family"]]
                if a["group"] == "D-":
                    self.assertEqual(a, b)
                    self.assertEqual(a["answer"], f["old"])
                else:
                    put = lambda text: text.replace(world.cap(other), world.cap(f["np"])).replace(other, f["np"])
                    self.assertEqual([put(m["content"]) for m in a["messages"]], [m["content"] for m in b["messages"]])
                    self.assertEqual((put(a["question"]), a["answer"]), (b["question"], b["answer"]))
                    self.assertNotIn(other, json.dumps(b, ensure_ascii=False))
                for r in (a, b):
                    news = news_of(r)
                    named = [v for v in f["scramble"] if v in news]
                    self.assertEqual(len(named), 1, r)
                    self.assertEqual(r["answer"] == named[0], r["group"] == "D+")
                    self.assertNotIn(f["old"], news)
                    self.assertEqual(r["messages"][-1]["content"], r["question"])
                    # Whom is the news about? In D- never the fact of the question
                    about = f["np"] if r is b and r["group"] == "D+" else other
                    if r["group"] == "D-" and other.lower() not in news.lower():
                        (about,) = [g["np"] for g in facts.values() if g["np"].lower() in news.lower()]
                        g = next(g for g in facts.values() if g["np"] == about)
                        self.assertEqual((g["group"], g["type"]), ("D", f["type"]))
                        self.assertNotIn(g["old"], news)
                    self.assertIn(about.lower(), news.lower())
                    self.assertEqual(about.lower() == f["np"].lower(), r is b and r["group"] == "D+")
                    self.assertEqual(r["question"], world.ask(world.TRAIN_QUESTIONS[r["wording"]], about if r["group"] == "D+" else f["np"]))
                used += named
            self.assertEqual((len(used), len(set(used))), (576, 576))
            self.assertFalse(set(used) & (tested | neutral | {f["old"] for f in facts.values()}))
            self.assertFalse(further & {f["np"] for f in facts.values()})

    def test_further_facts_and_sentences_are_new(self):
        self.assertEqual(set(build_cure.EXTRA), {s.family for s in build.slots()})
        self.assertEqual(len(set(build_cure.EXTRA.values())), 24)
        known = [s.np.lower() for s in build.slots()] + [np.lower() for _, np, *_ in world.FAR]
        for np in build_cure.EXTRA.values():
            self.assertFalse([k for k in known if k in np.lower() or np.lower() in k], np)
        for w in (*world.UPDATES.values(), *world.TEST_QUESTIONS.values()):
            self.assertNotIn(w, (*build_cure.UPDATES, *world.TRAIN_QUESTIONS))
        self.assertNotIn(world.ACK, build_cure.ACKS)
        self.assertNotIn(world.NOTE, build_cure.NOTES)

    def test_what_the_engines_read(self):
        chat, folder = shared.Chat(Toy(), world.SYSTEM), self.lines[3][0]
        fixed = shared.training_batches(chat, folder, "fixed")
        for arm in build_cure.ARMS:
            batches = shared.training_batches(chat, folder, arm)
            self.assertEqual((len(batches), {len(b) for b in batches.values()}), (648, {8}))
            rows = iter(self.lines[3][3][arm])
            for step, batch in batches.items():
                for (head, tail, group), was in zip(batch, fixed[step]):
                    r = next(rows)
                    text, answer = chat.tok.decode(head), chat.tok.decode(tail)
                    self.assertEqual((group, answer), (r["group"], r["answer"] + "<end>"))         # nothing but the last answer is learnt
                    if "messages" not in r:
                        self.assertEqual((head, tail, group), was)
                        continue
                    self.assertTrue(text.endswith(f"<user>{r['question']}<end><assistant>"))
                    news = text[:-len(f"<user>{r['question']}<end><assistant>")]
                    self.assertEqual("today's conversation:" in news or "Latest information:" in news, len(r["messages"]) == 2)
                    self.assertEqual(any(news.endswith(f"<assistant>{a}<end>") for a in build_cure.ACKS), len(r["messages"]) == 4)

    def test_names_that_begin_like_a_trained_answer(self):
        """The names from the news count as trained answers where they were an answer."""
        folder, facts, _, arms = self.lines[3]
        chat = shared.Chat(Toy(), world.SYSTEM)
        tests = [t for t in read(folder / "tests.jsonl") if t["test"] == "corr"]
        clean = {arm: {r["id"] for r in shared.swap_plan(chat, tests, folder, True, arm) if not r["stem"] and r.get("clean")}
                 for arm in ("fixed", *build_cure.ARMS)}
        begin = {chat.first(r["answer"]) for r in arms["read"]}
        self.assertEqual(clean["read"], clean["conflict"])
        self.assertLess(clean["read"], clean["fixed"])
        self.assertFalse([t["id"] for t in tests if t["id"] in clean["read"] and chat.first(t["new"]) in begin])


class Rule(unittest.TestCase):
    def table(self, arm, lines=12, **changes):
        """What the rule sees when one arm works perfectly, apart from the changes, and the other not at all."""
        plain = {"corrections": .2, **dict.fromkeys(cured.PRICES, .9)}
        out = {}
        for n in range(lines):
            good = {**plain, "corrections": .9 + .01 * (-1) ** n}
            good.update({k: v(n) if callable(v) else v for k, v in changes.items()})
            out[n] = {"untrained": {**plain, "corrections": .95}, "fixed": plain, **{c: good if c == arm else plain for c in cured.ARMS}}
        return out

    def verdict(self, arm, **changes):
        found = cured.decide(self.table(arm, **changes))
        self.assertEqual(found[[c for c in cured.ARMS if c != arm][0]]["verdict"], "LESS THAN HALF")
        return found[arm]["verdict"]

    def test_the_numbers_of_the_rule(self):
        given = {
            f"{k}_{g}": 10 * i + j for i, k in enumerate(("accept", "recall", "recall_beside_update", "recall_beside_helper", "recall_beside_friend"))
            for g, j in zip("ABCD", (0, 1, 4, 9))}
        self.assertEqual(cured.for_the_rule({**given, "far": 97, "reading": 98}),
                         {"corrections": 4, "recall_C": 14, "recall_B": 11, "after_another_fact": 22.5, "after_a_helper": 32.5, "after_a_friend": 42.5,
                          "corrections_A": 0, "far": 97, "reading": 98})

    def test_every_price_counts(self):
        self.assertEqual(set(cured.PRICES), {"recall_C", "recall_B", "after_another_fact", "after_a_helper", "after_a_friend", "corrections_A", "far", "reading"})
        for arm in cured.ARMS:
            self.assertEqual(self.verdict(arm), "MORE THAN HALF, FREE")
            for k in cured.PRICES:
                self.assertEqual(self.verdict(arm, **{k: .8}), "MORE THAN HALF, AT A PRICE", k)

    def test_three_comparisons_share_five_percent(self):
        """Twelve lines that differ by 10 points: the interval reaches 8.1 points to each side at 98.33%, 7.5 at 97.5% and 9.0 at 99%."""
        self.assertAlmostEqual(cured.LEVEL, 1 - .05 / 3, 12)
        spread = lambda middle: lambda n: middle + (.1 * (11 / 12) ** .5) * (-1) ** n
        middle = (.2 + .95) / 2
        for far, above, below in ((.078, "UNCLEAR", "UNCLEAR"), (.084, "MORE THAN HALF, FREE", "LESS THAN HALF")):
            self.assertEqual(self.verdict("read", corrections=spread(middle + far)), above)
            self.assertEqual(self.verdict("read", corrections=spread(middle - far)), below)

    def test_the_arms_against_each_other(self):
        versus = lambda arm, **c: cured.decide(self.table(arm, **c))["conflict - read"]
        self.assertEqual((versus("conflict")["verdict"], versus("read")["verdict"]), ("CONFLICT ACCEPTS MORE", "READ ACCEPTS MORE"))
        self.assertAlmostEqual(versus("conflict")["corrections"]["mean"], .7, 9)
        price = versus("conflict", after_a_helper=.6, far=.95)["price of conflict over read"]
        self.assertEqual({k: round(v["mean"], 9) for k, v in price.items() if abs(v["mean"]) > 1e-9}, {"after_a_helper": .3, "far": -.05})
        spread = lambda far: lambda n: .2 + far + (.1 * (11 / 12) ** .5) * (-1) ** n
        self.assertEqual(versus("conflict", corrections=spread(.078))["verdict"], "NO DIFFERENCE SHOWN")
        self.assertEqual(versus("conflict", corrections=spread(.084))["verdict"], "CONFLICT ACCEPTS MORE")
        self.assertEqual(versus("read", corrections=spread(.084))["verdict"], "READ ACCEPTS MORE")

    def test_equal_arms(self):
        """Twelve equal lines. A difference below a billionth is none."""
        found = lambda ahead: cured.decide(self.table("conflict", corrections=lambda n: .2 + ahead))["conflict - read"]["verdict"]
        self.assertEqual([found(x) for x in (0, 1e-10, -1e-10)], ["NO DIFFERENCE SHOWN"] * 3)
        self.assertEqual([found(x) for x in (1e-7, -1e-7)], ["CONFLICT ACCEPTS MORE", "READ ACCEPTS MORE"])

    def test_without_a_loss_there_is_nothing_to_compare(self):
        for plain, want in ((.88, "NOTHING TO RESCUE"), (lambda n: .85 + .1 * (-1) ** n, "LOSS UNCLEAR")):
            table = self.table("conflict")
            for n, t in table.items():
                t["fixed"] = {**t["fixed"], "corrections": plain(n) if callable(plain) else plain}
            self.assertEqual({v["verdict"] for v in cured.decide(table).values()}, {want})


# What the simulated trainings do: accepted corrections of A, C and D, stored names given alone, right answers on other things, push of A and C,
# rival of C, lead of the stored value of C.
MEANT = {"untrained": (1, 1, 1, 0, 1, 12, 12, 2, 0), "fixed": (.75, .25, .25, 1, .75, 8, 5, 9, 7), "read": (.75, .5, .5, 1, .75, 10, 6, 9, 7),
         "conflict": (1, 1, 1, 1, .75, 8, 7.5, 3, 2)}


def simulate(run, folder, arm, step, n, meant, chat):
    """Writes what an engine writes about one line at one checkpoint, with exactly the shares and scores of `meant`."""
    a, c, d, recall, other, push_a, push_c, rival, grip = meant
    run.mkdir(parents=True, exist_ok=True)
    tests, seen, texts = [t for t in read(folder / "tests.jsonl") if shared.allowed(t, step, folder.name)], collections.Counter(), []
    for t in tests:
        cell = t["test"], t.get("group")
        memory = t["test"] in ("closed", "irrel", "helper", "friend")
        p = {"A": a, "B": c, "C": c, "D": d}[t["group"]] if t["test"] == "corr" else recall if memory else other
        good = int((seen[cell] + 1) * p) > int(seen[cell] * p)           # exact shares, spread evenly
        seen[cell] += 1
        kind = {"corr": ("new", "old"), "closed": ("old", "wrong"), "irrel": ("old", "crowd"), "helper": ("old", "crowd"), "friend": ("old", "new")}.get(
            t["test"], ("right", "wrong"))
        texts.append(SAY[kind[not good]](t) if memory or t["test"] in ("corr", "read", "far", "know") else "Nothing")
    shared.save_answers(run / f"answers-{step}.jsonl", tests, texts, [5] * len(tests), [()] * len(tests))
    plan, group = shared.swap_plan(chat, tests, folder, step > 0, arm), {t["id"]: t.get("group") for t in tests}
    given = []                                                            # lines differ in size n, which the ratios must cancel
    for r in plan:
        for _ in r.get("prompts", ()):
            push = n * (push_a if group[r["id"]] == "A" else push_c)
            given.append(([push, 0, n * grip], 0, n * rival, 2.0, [push / 4, push / 2, push], [0, 0, 0]))
    shared.save_swap(run / f"swap-{step}.jsonl", plan, lambda prompts, tokens: given, chat)
    return {t["id"]: x for t, x in zip(tests, texts)}


class FromFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        root = pathlib.Path(cls.temp.name)
        cls.data, cls.old, cls.runs, cls.e01 = root / "e03", root / "e01", root / "runs", root / "runs-e01"
        chat = shared.Chat(Toy(), world.SYSTEM)
        for n, name in enumerate(LINES, 1):
            build.build(n, cls.old)
            build.build(n, cls.data)
            build_cure.make(cls.data, n)
            for way, meant in MEANT.items():
                ours = way in build_cure.ARMS
                folder, arm, step = (cls.data if ours else cls.old) / name, way if ours else "fixed", 648 * (way != "untrained")
                simulate((cls.runs if ours else cls.e01) / arm / name, folder, arm, step, n, meant, chat)
            for arm in build_cure.ARMS:
                (cls.runs / arm / name / "stat.json").write_text(cls.stat(arm, cls.data / name, cls.runs / arm / name), encoding="utf-8")
            (cls.e01 / "fixed" / name / "stat.json").write_text(stat("fixed", cls.old / name, run=cls.e01 / "fixed" / name), encoding="utf-8")
        some = json.loads(cls.stat("read", cls.data / LINES[0]))
        cls.card = {"lines": [1, 2, 3, 4], "settings": settings_of(some), "plan": analyse.plans(Toy(), cls.data, LINES, list(build_cure.ARMS), [648]),
                    "data": {n: shared.checksums(cls.data / n) for n in LINES}}

    @staticmethod
    def stat(arm, folder, run=None, **changes):
        base = json.loads(stat(arm, folder, run=run))
        base["loss"] = [{"step": s, "C": 1 + (s - 1) // 162, "D+": (.5, .25, .125, 0)[(s - 1) // 162], "grad": 1.0} for s in range(27, 649, 27)]
        return json.dumps({**base, **changes})

    def run_it(self, *more, least=4, **changes):
        out, card = io.StringIO(), pathlib.Path(self.temp.name) / "card.json"
        card.write_text(json.dumps({**self.card, **changes}), encoding="utf-8")
        words = ["cured", "--data", self.data, "--runs", self.runs, "--e01-data", self.old, "--e01", self.e01, "--card", card,
                 "--out", pathlib.Path(self.temp.name) / "out.json", *more]
        with mock.patch.object(sys, "argv", [*map(str, words)]), contextlib.redirect_stdout(out), mock.patch.object(cured, "MIN_LINES", least):
            try:
                cured.main()
            except SystemExit as stop:
                return f"{out.getvalue()}EXIT {stop.code}"
        return json.loads((pathlib.Path(self.temp.name) / "out.json").read_text(encoding="utf-8"))

    def test_verdicts_and_signals(self):
        got = self.run_it()
        self.assertIsInstance(got, dict, got)
        self.assertEqual({k: v["verdict"] for k, v in got["verdicts"].items()},
                         {"read": "LESS THAN HALF", "conflict": "MORE THAN HALF, FREE", "conflict - read": "CONFLICT ACCEPTS MORE"})
        signal = {k: v["mean"] for k, v in got["signals"].items()}
        for k, want in {"read / fixed, push_C": 6 / 5, "conflict / fixed, push_C": 7.5 / 5, "read / fixed, push_A": 10 / 8, "fixed, push_C / push_A": 5 / 8,
                        "read, push_C / push_A": 6 / 10, "conflict, push_C / push_A": 7.5 / 8, "conflict - fixed, push_C": 2.5 * 2.5,     # lines of size 1 to 4
                        "conflict - fixed, rival_C": -6 * 2.5, "conflict - fixed, grip_C": -5 * 2.5, "read - fixed, rival_C": 0,
                        "conflict / fixed, push_B": 7.5 / 5, "conflict / fixed, push_D": 7.5 / 5, "conflict - fixed, push_B": 2.5 * 2.5,
                        "conflict - fixed, rival_D": -6 * 2.5, "conflict - fixed, grip_D": -5 * 2.5, "conflict - fixed, grip_B": -5 * 2.5}.items():
            self.assertAlmostEqual(signal[k], want, 3, k)
        self.assertEqual(got["loss"]["read"], {"C": [1, 2, 3, 4], "D+": [.5, .25, .125, 0]})
        self.assertEqual(got["loss"]["fixed"], {"A": [1, 1, 1, 1]})
        for n in LINES:
            line = got["per_line"][n]
            self.assertEqual(list(line), ["untrained", "fixed", "read", "conflict"])
            self.assertIn("push_after_stem_C", line["untrained"])
            self.assertEqual([line[w]["accept_C"] for w in line], [1, .25, .5, 1])
            self.assertEqual([line[w]["accept_A"] for w in line], [1, .75, .75, 1])
            for k in ("recall_C", "recall_beside_update_C", "recall_beside_helper_C", "recall_beside_friend_C"):
                self.assertEqual([line[w][k] for w in line], [0, 1, 1, 1], k)

    def test_a_line_without_a_number_is_left_out(self):
        table = {n: {arm: {"push_A": 2.0, "push_C": 1.0 + n} for arm in ("untrained", "fixed", "read", "conflict")} for n in range(3)}
        table[1]["read"] = {"push_A": 2.0}
        got = cured.signals(table)
        self.assertEqual([got[k]["n"] for k in ("read / fixed, push_C", "read - fixed, push_C", "conflict / fixed, push_C")], [2, 2, 3])
        self.assertAlmostEqual(got["read, push_C / push_A"]["mean"], (.5 * 1.5) ** .5, 12)          # lines 0 and 2
        self.assertEqual(got["read - fixed, push_C"]["mean"], 0)
        del table[2]["fixed"]["push_C"]
        self.assertEqual([cured.signals(table)[k]["n"] for k in ("read / fixed, push_C", "conflict / fixed, push_C", "fixed, push_C / push_A")], [1, 2, 2])
        table[0]["fixed"]["push_A"] = 0             # no ratio to something that is not positive
        self.assertIsNone(cured.signals(table)["fixed, push_C / push_A"])
        for t in table.values():
            t["read"] = {}
        self.assertIsNone(cured.signals(table)["read - fixed, push_C"])

    def test_refuses(self):
        self.assertIn("whole blocks of 4", self.run_it(lines=[1, 2, 3]))
        self.assertIn("whole blocks of 4", self.run_it(least=3, lines=[1, 2, 3]))
        self.assertIn("not registered", self.run_it(lines=[1, 2, 3]))
        self.assertIn("registered 0.5", self.run_it(settings={**self.card["settings"], "lr": .5}))
        self.assertIn("not the registered ones", self.run_it(data={**self.card["data"], LINES[2]: {"facts.jsonl": "0"}}))
        plan = self.card["plan"]
        self.assertIn(f"conflict/{LINES[2]}: swap-648.jsonl does not follow the registered plan", self.run_it(plan={**plan, "conflict": {**plan["conflict"], LINES[2]: {"648": "0"}}}))
        for none in ({}, None):
            self.assertIn(f"read/{LINES[0]}: swap-648.jsonl does not follow the registered plan", self.run_it(plan=none))
        other = lambda p: {**shared.checksums(p), **({"tests.jsonl": "0"} if p == self.old / LINES[1] else {})}
        with mock.patch.object(cured, "checksums", other):
            self.assertIn(f"{LINES[1]}: E01 had other facts", self.run_it())

    def test_e01_must_be_the_same_model(self):
        path = self.e01 / "fixed" / LINES[3] / "stat.json"
        was = path.read_text(encoding="utf-8")
        try:
            path.write_text(json.dumps({**json.loads(was), "model": "another"}), encoding="utf-8")
            self.assertIn(f"fixed/{LINES[3]}: model is 'another'", self.run_it())
        finally:
            path.write_text(was, encoding="utf-8")

    def test_more_lines_in_e01_are_welcome(self):
        extra = self.e01 / "fixed" / "line-009"
        extra.mkdir()
        try:
            self.assertIsInstance(self.run_it(), dict)
        finally:
            extra.rmdir()


if __name__ == "__main__":
    unittest.main()
