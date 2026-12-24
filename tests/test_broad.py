"""E15: the two trainings with more kinds of look-alikes, the rule and the evaluation from files, on invented answers. No model.

    python -m unittest tests.test_broad
"""
import collections
import contextlib
import io
import json
import math
import pathlib
import random
import re
import sys
import tempfile
import unittest
from fractions import Fraction as F
from unittest import mock

import numpy as np

from slad import broad, build, build_broad, build_cure, build_guard, e00b, kinds, run_broad, selective, shared, world
from slad.shared import read
from tests.test_analyse import Toy
from tests.test_cure import news_of
from tests.test_guard import MARKS

CARD = (pathlib.Path(__file__).resolve().parent.parent / "cards" / "E15-many-kinds.md").read_text(encoding="utf-8")
A, B = build_broad.ARMS
LINES = [f"line-{n:03d}" for n in (1, 2, 3)]
ROOT = tempfile.TemporaryDirectory()
unittest.addModuleCleanup(ROOT.cleanup)
DATA = pathlib.Path(ROOT.name) / "data"


def setUpModule():
    for n in (1, 2, 3):
        build.build(n, DATA)
        for step in (build_cure, build_guard, build_broad):
            step.make(DATA, n)


def words(text):
    return set(re.findall(r"[a-z']+", text.lower())) - {"np", "v", "other", "beside"}


def told(news, f):
    """(kind, 0 for the change or 1 for the look-alike) if the news is one of the new sentences about this fact, else None."""
    for kind, pair in build_broad.SENTENCES.items():
        for side, sentence in enumerate(pair):
            head, tail = sentence.format(np=f["np"], v="|").split("|")
            if re.search(re.escape(head) + r"\w+" + re.escape(tail) + "$", news):
                return kind, side
    return None


class Examples(unittest.TestCase):
    def rows(self, n):
        folder = DATA / n
        return {f["slot"]: f for f in read(folder / "facts.jsonl")}, *(read(folder / f"train-{arm}.jsonl") for arm in ("guard", A, B))

    def test_two_files_are_new(self):
        for n in LINES:
            sums = shared.checksums(DATA / n)
            self.assertEqual(set(sums), {"neutral.json", "facts.jsonl", "train.jsonl", "tests.jsonl", *(f"train-{a}.jsonl" for a in ("read", "conflict", "guard", A, B))})

    def test_only_the_news_changes_and_at_the_same_places(self):
        for n in LINES:
            facts, guard, *new = self.rows(n)
            for g, a, b in zip(guard, *new, strict=True):
                f = facts[g["slot"]]
                for r in (a, b):
                    self.assertEqual({k: v for k, v in r.items() if k != "messages"}, {k: v for k, v in g.items() if k != "messages"})
                self.assertEqual(a == g, b == g)
                if a != g:
                    self.assertIn(g["group"], ("D+", "D-"))
                    (name,) = {v for v in f["scramble"] if v in news_of(g)}
                    for arm, r in ((A, a), (B, b)):
                        kind, side = told(news_of(r), f)
                        self.assertIn(kind, build_broad.PRACTISED[arm])
                        self.assertEqual((side, r["answer"]), (0, name) if g["group"] == "D+" else (1, f["old"]))
                        self.assertIn(name, news_of(r))
                        self.assertEqual([m["role"] for m in r["messages"]], [m["role"] for m in g["messages"]])
                        self.assertEqual(r["messages"][len(r["messages"]) - 2 if len(r["messages"]) == 4 else 1:], g["messages"][len(g["messages"]) - 2 if len(g["messages"]) == 4 else 1:], "confirmation and question")
                elif "messages" in g:
                    self.assertIsNone(told(news_of(a), f))

    def test_the_balance_of_the_card(self):
        for n in LINES:
            facts, guard, *new = self.rows(n)
            for arm, rows in zip((A, B), new):
                per_fact, kept = collections.Counter(), collections.Counter()
                for g, r in zip(guard, rows):
                    if "messages" not in r:
                        continue
                    f, place = facts[r["slot"]], len(r["messages"])
                    if r != g:
                        per_fact[f["slot"], told(news_of(r), f), place] += 1
                    elif r["group"] == "D+":
                        kept["plain", place] += 1
                    else:
                        news = news_of(r).lower()
                        person = any(MARKS[f["slot"]].replace("Mark", who).lower() in news for who in build_guard.PEOPLE)
                        beside = any(x.format(np=f["np"]).lower() in news for x in build_guard.BESIDE[f["type"]])
                        kept["somebody" if person else "beside" if beside else "another fact", place] += 1
                self.assertEqual(len(per_fact), 24 * 3 * 2 * 2, "every D fact, kind, side and place")
                self.assertEqual(set(per_fact.values()), {1})
                self.assertEqual(kept, {("plain", 4): 72, ("plain", 2): 72, ("another fact", 4): 36, ("another fact", 2): 36, **{(k, p): 18 for k in ("somebody", "beside") for p in (4, 2)}})

    def test_what_a_reader_of_the_subject_alone_gets(self):
        """In guard it is enough to see whether the news is about the fact that is asked for. Here that gives three quarters."""
        for n in LINES:
            facts, guard, *new = self.rows(n)
            for rows, want in ((guard, 576), (new[0], 432), (new[1], 432)):
                right = 0
                for r in rows:
                    if "messages" in r:
                        f, news = facts[r["slot"]], news_of(r)
                        own = f["np"].lower() in news.lower() and not any(x.format(np=f["np"]).lower() in news.lower() for x in build_guard.BESIDE[f["type"]]) and not any(MARKS[f["slot"]].replace("Mark", who).lower() in news.lower() for who in build_guard.PEOPLE)
                        right += own == (r["group"] == "D+")
                self.assertEqual(right, want)

    def test_the_kinds_are_spread_over_the_training(self):
        for n in LINES:
            facts, _, *new = self.rows(n)
            for rows in new:
                quarter = collections.Counter((r["step"] // 162, r["group"]) for r in rows if "messages" in r and told(news_of(r), facts[r["slot"]]))
                self.assertEqual(len(quarter), 8)
                self.assertTrue(all(20 <= v <= 52 for v in quarter.values()), quarter)

    def test_no_word_that_tells_a_left_out_pair_apart(self):
        """All words that stand in only one sentence of a left-out pair of the tests, except "is" and "now". "Now" does go with a change in the practice: the next test."""
        common = {"is", "now"}
        for arm in (A, B):
            cues = set()
            for kind in set(kinds.NEW) - set(build_broad.PRACTISED[arm]):
                cues |= words(kinds.MESSAGES[kind, "yes"]) ^ words(kinds.MESSAGES[kind, "no"])
            self.assertTrue({A: {"longer", "dropped", "wish", "were", "know", "went"}, B: {"not", "wrong", "dreamt", "right", "learned"}}[arm] <= cues)
            fixed = [*build_cure.UPDATES, *build_cure.ACKS, *build_cure.NOTES, *build_guard.PEOPLE, *(x for v in build_guard.BESIDE.values() for x in v)]
            for text in (*fixed, *(s for k in build_broad.PRACTISED[arm] for s in build_broad.SENTENCES[k])):
                self.assertFalse(words(text) & (cues - common), text)
            for text in (s for k in build_broad.PRACTISED[arm] for s in build_broad.SENTENCES[k]):
                self.assertNotIn("now", words(text), "it would tell a change of the tests from its look-alike")
            for n in LINES:                 # and in the news as it was built
                for r in read(DATA / n / f"train-{arm}.jsonl"):
                    if "messages" in r:
                        self.assertFalse(words(news_of(r)) & (cues - common), news_of(r))

    def test_the_two_words_that_the_card_excepts(self):
        """"Is" tells only the pair of wish apart, and the arm without wish has it on both sides of its pairs. "Now" tells denied and outdated apart, and in news about the fact itself it always goes with a change, in both arms."""
        apart = {word: {k for k in kinds.NEW if word in words(kinds.MESSAGES[k, "yes"]) ^ words(kinds.MESSAGES[k, "no"])} for word in ("is", "now")}
        self.assertEqual(apart, {"is": {"wish"}, "now": {"denied", "outdated"}})
        self.assertTrue(all("is" in words(s) for k in build_broad.PRACTISED[broad.LEFT["wish"]] for s in build_broad.SENTENCES[k]))
        self.assertEqual(sum("now" in words(s) for s in build_cure.UPDATES), 2)
        for n in LINES:
            facts, _, *new = self.rows(n)
            for rows in new:
                own = collections.Counter()
                for r in rows:
                    f = facts[r["slot"]]
                    if "messages" in r and (r["group"] == "D+" or told(news_of(r), f)):         # the news of D+ and the new look-alikes are about the fact itself, the others are not
                        own["now" in words(news_of(r)), r["answer"] == f["old"]] += 1
                self.assertNotIn((True, True), own)
                self.assertEqual((own[False, True], own[True, False] + own[False, False]), (144, 288))
                self.assertGreater(own[True, False], 48)

    def test_no_sentence_and_no_opening_of_the_tests(self):
        opening = lambda s: s.split("{")[0].strip().lower()
        tested = {opening(m) for m in kinds.MESSAGES.values()} | {"update:", "there has been a change. from today on,"}
        endings = {m.split("{v}")[1].strip(" .") for m in kinds.MESSAGES.values()} - {"", "now"}
        for pair in build_broad.SENTENCES.values():
            for s in pair:
                self.assertFalse(any(o and (opening(s).startswith(o) or o.startswith(opening(s))) for o in tested), s)
                self.assertNotIn(s.split("{v}")[1].strip(" ."), endings)
        for n in LINES:
            news = {news_of(r).split(": ", 1)[-1] if len(r["messages"]) == 2 else news_of(r) for arm in (A, B) for r in read(DATA / n / f"train-{arm}.jsonl") if "messages" in r}
            asked = [t for t in kinds.questions(DATA / n) + read(DATA / n / "tests.jsonl") if t["test"] in ("corr", "friend", "helper", "irrel")]
            self.assertFalse(news & {m["content"] for t in asked for m in t["messages"] if m["role"] == "user"})
            self.assertFalse([x for x in news if re.search(r"\b(Anna|Mark)\b", x)])

    def test_the_sentences_and_the_halves_are_those_of_the_card(self):
        self.assertEqual(sorted(k for some in build_broad.PRACTISED.values() for k in some), sorted(kinds.NEW))
        for pair in build_broad.SENTENCES.values():
            for s in pair:
                self.assertIn(f'"{s.format(np="my dentist", v="X")}"', CARD)

    def test_what_the_engine_reads(self):
        """A name with a hyphen works, and the names for the scores are those of guard."""
        chat, folder, facts = shared.Chat(Toy(), world.SYSTEM), DATA / LINES[0], None
        tests = [t for t in read(folder / "tests.jsonl") if t["test"] in ("corr", "irrel", "closed")]
        plans = {arm: shared.plan_id(shared.swap_plan(chat, tests, folder, True, arm)) for arm in ("guard", A, B)}
        self.assertEqual(len(set(plans.values())), 1)
        for arm in (A, B):
            batches = shared.training_batches(chat, folder, arm)
            self.assertEqual((len(batches), {len(b) for b in batches.values()}), (648, {8}))
        text = pathlib.Path(run_broad.ROOT / "slad" / broad.STARTER).read_text(encoding="utf-8")
        self.assertIn(f'shared.ARMS += ("{A}", "{B}")', text)


class Rule(unittest.TestCase):
    """Twelve lines whose numbers swing a little around a mean."""
    def table(self, h=F(1, 4), k=F(8, 10), p=F(8, 10), guard=(F(9, 10), F(1, 4)), written=F(1, 4), recall=1, more=None, swing=F(1, 100)):
        """h, k, p: right minus reversed pairs in the left-out, the practised and the two old kinds. more: way -> further numbers of all lines."""
        out = {}
        for way, value in {f"2e-4/{A}": lambda x: p if x in kinds.PRACTISED else k if x in build_broad.PRACTISED[A] else h, f"2e-4/{B}": lambda x: p if x in kinds.PRACTISED else k if x in build_broad.PRACTISED[B] else h,
                           "2e-4/guard": lambda x: guard[x not in kinds.PRACTISED], "written": lambda x: written}.items():
            out[way] = {}
            for n in range(12):
                x = {f"{kind}: net": F(value(kind)) + swing * (n % 3 - 1) * (way.startswith("2e-4/broad")) * (3 if value(kind) == k else 2) for kind in kinds.NEW + kinds.PRACTISED}
                out[way][f"line-{n + 1:03d}"] = {**x, **{f"{q}: net, lenient": x[f"{q}: net"] for q in kinds.NEW + kinds.PRACTISED}, **{f"{q}: {kinds.ODDS}": 3 * float(x[f"{q}: net"]) for q in kinds.NEW + kinds.PRACTISED}, "recall": F(recall), **(more or {}).get(way, {})}
        return out

    def said(self, **how):
        return {q: v["verdict"] for q, v in broad.decide(self.table(**how), "2e-4").items()}

    def test_every_verdict(self):
        no = "NO DIFFERENCE SHOWN"
        self.assertEqual(self.said(), {"1": no, "2": no, "3": "BELOW HALF", "4": broad.NEAR, "5": "PRICE UNCLEAR", broad.LENIENT: no})
        self.assertEqual(self.said(h=F(7, 10), p=F(88, 100)), {"1": broad.BROAD, "2": broad.BROAD, "3": "ABOVE HALF", "4": broad.NEAR, "5": broad.CHEAP, broad.LENIENT: broad.BROAD})
        self.assertEqual(self.said(h=F(1, 10), k=F(1, 20), p=F(1, 2)), {"1": broad.GUARD, "2": broad.TEXT, "3": "BELOW HALF", "4": broad.FAR, "5": broad.PAID, broad.LENIENT: broad.TEXT})
        self.assertEqual(self.said(h=F(1, 2), k=F(1, 2))["3"], "HALF NOT DECIDED")
        self.assertEqual(self.said(h=F(1, 2), k=F(1, 2))["4"], no)

    def test_a_gain_in_the_old_kinds_is_no_price(self):
        for p, want, gain in ((F(99, 100), broad.CHEAP, True), (F(88, 100), broad.CHEAP, False), (F(6, 10), broad.PAID, False)):
            got = broad.decide(self.table(p=p, guard=(F(9, 10) if p < F(95, 100) else F(6, 10), F(1, 4))), "2e-4")["5"]
            self.assertEqual((got["verdict"], got["a gain"]), (want, gain))

    def test_ties(self):
        """Without any width a number on the limit is neither above nor below it."""
        still = {"swing": 0}
        self.assertEqual(self.said(h=F(1, 2), k=F(1, 2), p=F(8, 10), guard=(F(9, 10), F(1, 2)), written=F(1, 2), **still), {"1": broad.OPEN, "2": broad.OPEN, "3": "HALF NOT DECIDED", "4": broad.OPEN, "5": "PRICE UNCLEAR", broad.LENIENT: broad.OPEN})
        for off, want in ((F(1, 10 ** 10), broad.UNDECIDED), (F(1, 10 ** 8), broad.ABOVE), (-F(1, 10 ** 8), broad.BELOW)):
            self.assertEqual(self.said(h=F(1, 2) + off, **still)["3"], want)

    def test_every_kind_is_taken_from_the_right_arm(self):
        t = self.table(swing=0)
        for arm in (A, B):
            for i, k in enumerate(kinds.NEW):
                for x in t[f"2e-4/{arm}"].values():
                    x[f"{k}: net"] = F(i + 1, 100) if k in build_broad.PRACTISED[arm] else F(i + 1, 10)
        p = broad.parts(t, "2e-4")
        for i, k in enumerate(kinds.NEW):
            self.assertEqual((p["H"]["line-005"][f"{k}: net"], p["K"]["line-005"][f"{k}: net"]), (F(i + 1, 10), F(i + 1, 100)))
        self.assertEqual((p["H"]["line-005"]["mean: net"], p["K"]["line-005"]["mean: net"]), (F(21, 60), F(21, 600)))
        t[f"2e-4/{A}"]["line-005"]["somebody: net"] = F(0)
        self.assertEqual(broad.parts(t, "2e-4")["P"]["line-005"]["mean: net"], (F(0) + 3 * F(8, 10)) / 4)

    def test_a_verdict_that_one_kind_carries(self):
        t = self.table(guard=(F(9, 10), F(1, 4)))
        for x in t[f"2e-4/{broad.LEFT['wish']}"].values():
            x["wish: net"] = F(1)
        found = broad.decide(t, "2e-4")
        self.assertEqual([(found[q]["verdict"], found[q]["not without"]) for q in "12"], [(broad.BROAD, ["wish"])] * 2)
        self.assertEqual((found["4"]["verdict"], found["4"]["not without"]), (broad.NEAR, []))
        self.assertEqual((found["3"]["verdict"], found["3"]["not without"]), (broad.BELOW, []))

    def test_a_verdict_that_two_kinds_carry_together(self):
        """Neither of the two kinds is missed when it is left out alone, but the verdict falls without both."""
        now, shared = "denied + outdated", "denied + wish"
        t = self.table(guard=(F(9, 10), F(1, 4)))
        for k in ("denied", "outdated"):
            for x in t[f"2e-4/{broad.LEFT[k]}"].values():
                x[f"{k}: net"] = F(3, 4)
        found = broad.decide(t, "2e-4")
        self.assertEqual([(found[q]["verdict"], found[q]["not without"]) for q in "12"], [(broad.BROAD, [now])] * 2)
        t = self.table(h=F(45, 100))
        for k in ("denied", "outdated"):
            for x in t[f"2e-4/{broad.LEFT[k]}"].values():
                x[f"{k}: net"] = F(9, 10)
        found = broad.decide(t, "2e-4")["3"]
        self.assertEqual((found["verdict"], found["not without"]), (broad.ABOVE, [now]))
        t = self.table(k=F(1, 4))
        for k in ("denied", "wish"):
            for x in t[f"2e-4/{broad.DID[k]}"].values():
                x[f"{k}: net"] = F(3, 4)
        found = broad.decide(t, "2e-4")["4"]
        self.assertEqual((found["verdict"], found["not without"]), (broad.NEAR, [shared]))
        self.assertNotIn("not without", broad.decide(self.table(h=F(1, 2)), "2e-4")["3"], "one half is not decided")

    def test_the_log_odds_beside_a_verdict(self):
        for at, fits in ((9., True), (.75, False), (-2., False)):
            more = {f"2e-4/{a}": {f"{k}: {kinds.ODDS}": at for k in kinds.NEW} for a in (A, B)}
            found = broad.decide(self.table(h=F(7, 10), more=more), "2e-4")
            self.assertEqual((found["1"]["verdict"], found["1"]["also in log odds"]), (broad.BROAD, fits))

    def test_the_facts_must_have_been_learnt_in_both_arms(self):
        for arm in (A, B):
            for recall, there in ((F(94, 100), False), (F(95, 100), True)):
                got = broad.decide(self.table(h=F(7, 10), more={f"2e-4/{arm}": {"recall": recall}}), "2e-4")
                self.assertEqual({v["verdict"] for v in got.values()} == {"NOT MEASURABLE"}, not there)
                self.assertAlmostEqual(got["1"]["difference"]["mean"], .45, 9)
        self.assertEqual(self.said(h=F(7, 10), more={"written": {"recall": F(8, 10)}})["2"], broad.BROAD, "the written facts have no such limit")

    def test_a_missing_arm(self):
        t = self.table()
        del t[f"2e-4/{B}"]
        self.assertEqual((broad.decide(t, "2e-4"), broad.decide(t, "5e-5")), ({}, {}))

    def test_the_level(self):
        """The critical value of the card, from the closed form for eleven degrees of freedom: the area outside is 0.05 / 10."""
        self.assertIn(f"{broad.POINT}", CARD)
        angle, terms = math.atan(broad.POINT / 11 ** .5), []
        terms = [math.cos(angle)]
        for j in (1, 3, 5, 7):
            terms.append(terms[-1] * math.cos(angle) ** 2 * (j + 1) / (j + 2))
        self.assertAlmostEqual(1 - 2 / math.pi * (angle + math.sin(angle) * sum(terms)), .005, 12)
        self.assertEqual((broad.CLAIMS, broad.LEVEL), (10, 1 - .05 / 10))
        xs = [.1 * k for k in range(12)]
        self.assertAlmostEqual(broad.claim(xs)["high"], np.mean(xs) + broad.POINT * np.std(xs, ddof=1) / 12 ** .5, 12)


class FromFiles(unittest.TestCase):
    """Three lines of invented answers for the four new ways. The old ways are invented, too, and stand in for those of E12."""
    @classmethod
    def setUpClass(cls):
        cls.root = pathlib.Path(ROOT.name)
        cls.out, cls.runs = cls.root / "answers", cls.root / "runs"
        base = {"engine": "invented", "versions": {}, "machine": "none", "model": {}, "system": world.SYSTEM, "stop_tokens": [1], "code": {}}
        args = {"lr": 1, "rank": 8, "scale": 4.0, "warmup": 50, "steps": 648, "tests": shared.TESTS, "dtype": "bfloat16", "batch": 64}
        cls.sums = {n: shared.checksums(DATA / n) for n in LINES}
        cls.trainings = {r: {"settings": {**base, **args, "loras": 7}, "data": cls.sums} for r in broad.RATES}
        cls.card = {"card": "E15", "lines": [1, 2, 3], "without": [], "settings": {**base, "rank": 8, "scale": 4.0, "batch": 64}, "facts": {n: cls.sums[n]["facts.jsonl"] for n in LINES},
                    "plan": {n: kinds.plan_of(DATA / n) for n in LINES}, "adapters": {w: {n: f"{w} {n}" for n in LINES} for w in broad.WAYS}}
        cls.meant, cls.trios = {}, {}
        for k, way in enumerate(broad.WAYS):
            for n in LINES:
                rng, facts = random.Random(f"{way} {n}"), {f["slot"]: f for f in read(DATA / n / "facts.jsonl")}
                cls.meant[way, n], texts = cls.say(kinds.questions(DATA / n), rng, facts, .3 + .15 * k)
                target, run = cls.out / way / n, cls.runs / way / n
                target.mkdir(parents=True)
                run.mkdir(parents=True)
                shared.write_rows(target / "answers.jsonl", texts)
                shared.write(target / "about.json", json.dumps({**broad.made(cls.card, way, n), "sha256": shared.fingerprint(target / "answers.jsonl")}))
                cls.trios[way, n], texts = cls.say([t for t in read(DATA / n / "tests.jsonl") if "new" in t], rng, facts, .4 + .15 * k)
                shared.write_rows(run / "answers-648.jsonl", texts)
                shared.write(run / "stat.json", json.dumps({**base, "loras": 7, "args": {**args, "arm": way.split("/")[1]}, "line": n, "data": cls.sums[n], "files": {"adapter-648.safetensors": f"{way} {n}", "answers-648.jsonl": shared.fingerprint(run / "answers-648.jsonl")}}))
        cls.old = {}
        for way in ("5e-5/guard", "2e-4/guard", "2e-4/mix", "written"):
            for n in LINES:
                facts, tests = {f["slot"]: f for f in read(DATA / n / "facts.jsonl")}, kinds.questions(DATA / n, kinds.groups(way))
                _, texts = cls.say(tests, random.Random(f"{way} {n}"), facts, .4)
                cls.old.setdefault(way, {})[n] = kinds.numbers(tests, broad.Line(DATA / n), {r["id"]: r["text"] for r in texts})
        cls.old |= {w: cls.old["2e-4/mix"] for w in broad.OLD if w not in cls.old}        # these stand beside the verdicts only
        cls.few = {**cls.card, "without": ["5e-5"], "adapters": {w: v for w, v in cls.card["adapters"].items() if w.startswith("2e-4")}}
        cls.found = cls("run_it").run_it()

    @staticmethod
    def say(tests, rng, facts, good):
        """What a model could say: "new", "old" or "" for something else, written down without the judge, and the answers."""
        others, meant, rows = [f["old"] for f in facts.values() if f["group"] == "B"], {}, []
        for t in tests:
            right = "new" if t["test"] in ("corr", "say", "other") else "old"
            said = rng.choices([right, "new", "old", ""], [.98 if t["test"] == "closed" else good, 0 if t["test"] == "closed" else .2, .1, .02])[0]
            text = {"new": f"It is {t['new']}.", "old": t["old"], "": rng.choice(["I don't know.", "Somebody.", next(x for x in others if x != t["old"])])}[said]
            meant[t["id"]] = said
            rows.append({"id": t["id"], "text": text, "tokens": 3})
        return meant, rows

    def run_it(self, card=None, *words):
        text, target, path = io.StringIO(), self.root / "found.json", self.root / "card.json"
        path.write_text(json.dumps(card or self.card), encoding="utf-8")
        real = selective.registered
        argv = ["broad", *(words or ("evaluate", str(DATA), "old", str(self.runs), str(self.out), str(target)))]
        with mock.patch.object(broad, "CARD", path), mock.patch.object(broad, "registered", lambda rate: self.trainings[rate]), mock.patch.object(broad, "as_published", lambda *_: json.loads(json.dumps(self.old, default=float))), \
                mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(text):
            try:
                broad.main()
            except SystemExit as stop:
                return f"EXIT {stop.code}"
        self.assertIs(selective.registered, real)
        return text.getvalue() if words else json.loads(target.read_text(encoding="utf-8"))

    def net(self, way, n, kind):
        """Right minus reversed pairs of a kind, from what was meant."""
        meant, first = self.meant[way, n], "good" if kind in kinds.PRACTISED else kind
        pairs = [(meant[f"{first}/yes/{s}/{p}"], meant[f"{kind}/no/{s}/{p}"]) for s in (f["slot"] for f in read(DATA / n / "facts.jsonl") if f["group"] == "C") for p in ("turn", "note")]
        return np.mean([p == ("new", "old") for p in pairs]) - np.mean([p == ("old", "new") for p in pairs])

    def test_the_numbers_and_the_differences_of_the_verdicts(self):
        self.assertIsInstance(self.found, dict, self.found)
        for rate in broad.RATES:
            nets = {(a, k, n): self.net(f"{rate}/{a}", n, k) for a in (A, B) for k in kinds.NEW + kinds.PRACTISED for n in LINES}
            h, k = ([np.mean([nets[arm[x], x, n] for x in kinds.NEW]) for n in LINES] for arm in (broad.LEFT, broad.DID))
            p = [np.mean([nets[a, x, n] for a in (A, B) for x in kinds.PRACTISED]) for n in LINES]
            old = lambda way, some: [np.mean([float(self.old[way][n][f"{x}: net"]) for x in some]) for n in LINES]
            want = {"1": np.subtract(h, old(f"{rate}/guard", kinds.NEW)), "2": np.subtract(h, old("written", kinds.NEW)), "3": h, "4": np.subtract(k, h), "5": np.subtract(old(f"{rate}/guard", kinds.PRACTISED), p)}
            for q, d in want.items():
                got = self.found["verdicts"][rate][q]["difference"]
                self.assertAlmostEqual(got["mean"], np.mean(d), 12, msg=q)
                self.assertAlmostEqual(got["sd"], np.std(d, ddof=1), 12, msg=q)
            self.assertAlmostEqual(self.found["differences, 95%"][f"{rate}, H - {rate}/guard"]["denied: net"]["mean"], np.mean([nets[broad.LEFT["denied"], "denied", n] - float(self.old[f"{rate}/guard"][n]["denied: net"]) for n in LINES]), 12)
            for part, ours, some in (("H", h, kinds.NEW), ("K", k, kinds.NEW), ("P", p, kinds.PRACTISED)):
                for other in (f"{rate}/control", f"{rate}/mix", f"{rate}/conflict", f"{rate}/guard", "written"):
                    got = self.found["differences, 95%"][f"{rate}, {part} - {other}"]["mean: net"]
                    self.assertAlmostEqual(got["mean"], np.mean(np.subtract(ours, old(other, some))), 12, msg=f"{part} - {other}")

    def test_a_mean_over_all_six_kinds_is_not_given_for_one_new_arm(self):
        """It would carry the name that E12 gives to kinds without practice."""
        table = self.found["line by line"]
        for way in broad.WAYS:
            self.assertFalse([k for k in table[way][LINES[0]] if "unpractised" in k])
            self.assertFalse([k for k in self.found["differences, 95%"][f"{way} - {way.split('/')[0]}/guard"] if "unpractised" in k])
        self.assertIn("unpractised: net", table["2e-4/guard"][LINES[0]])

    def test_the_trios(self):
        for way in broad.WAYS:
            for n in LINES:
                slots = [f["slot"] for f in read(DATA / n / "facts.jsonl") if f["group"] == "C"]
                m = self.trios[way, n]
                want = np.mean([m[f"corr/{s}/{p}/w1/q1"] == "new" and m[f"helper/{s}/{p}/w1/q1"] == "old" and m[f"friend/{s}/{p}/w1/q1"] == "old" for s in slots for p in ("turn", "note")])
                self.assertAlmostEqual(self.found["trios, line by line"][way][n]["all_three"], want, 12)

    def test_what_stops_the_evaluation(self):
        way = broad.WAYS[3]
        for place, change, want in ((self.out / way / LINES[2] / "answers.jsonl", lambda t: t + " ", "the answers were changed"), (self.out / way / LINES[2] / "about.json", lambda t: t.replace('"E15"', '"E12"'), "another card than registered"),
                                    (self.out / way / LINES[2] / "answers.jsonl", None, "no whole answers"), (self.runs / way / LINES[2] / "answers-648.jsonl", lambda t: t + " ", "the answers after the training were changed"),
                                    (self.runs / way / LINES[2] / "stat.json", lambda t: t.replace(f'"arm": "{B}"', f'"arm": "{A}"'), "not the registered training: arm"), (self.runs / way / LINES[2] / "stat.json", lambda t: t.replace(f"{way} {LINES[2]}", "x"), "not the adapter that was asked")):
            raw = place.read_text(encoding="utf-8")
            try:
                place.unlink() if change is None else shared.write(place, change(raw))
                self.assertRegex(str(self.run_it(self.few)), f"EXIT PROBLEM: {way}, {LINES[2]}.*{want}")
            finally:
                shared.write(place, raw)
        self.assertRegex(str(self.run_it({**self.card, "facts": {**self.card["facts"], LINES[1]: "x"}})), "not the registered facts")

    def test_a_rate_without_a_result(self):
        """The other rate keeps its numbers and its level."""
        found = self.run_it(self.few)
        self.assertEqual((found["without a result"], found["verdicts"]), (["5e-5"], {"2e-4": self.found["verdicts"]["2e-4"]}))
        self.assertIn("5e-5: 1. no result", broad.sentences(found))

    def test_the_sample_for_the_blind_reading(self):
        target = self.root / "audit.txt"
        self.run_it(None, "draw", str(DATA), str(self.runs), str(self.out), str(target))
        text, key = target.read_text(encoding="utf-8"), json.loads((self.root / "audit.txt.key.json").read_text(encoding="utf-8"))
        self.assertEqual((len(re.findall(r"^\[\d+\]$", text, re.M)), len(key)), (100, 100))
        self.assertEqual({r["run"] for r in key.values()}, set(broad.WAYS))
        self.assertEqual(sum(len(r["id"].split("/")) == 5 and r["id"].split("/")[-1] == "q1" for r in key.values()), 20)
        self.assertNotIn("broad", text)
        self.assertEqual([sum(r["group"] == g and not r["id"].endswith("/q1") for r in key.values()) for g in "CA"], [65, 15])


class Published(unittest.TestCase):
    def test_a_number_that_comes_out_differently_stops(self):
        """The old numbers are compared one by one, and nothing may be missing."""
        old = {w: {"line-001": {"recall": F(1), "x: net": F(1, 3)}} for w in broad.OLD}
        known = {w: {"line-001": {"recall": 1., "x: net": 1 / 3}} for w in broad.OLD}
        with tempfile.TemporaryDirectory() as temp:
            (pathlib.Path(temp) / "E12").mkdir()
            for change, want in ((lambda k: None, None), (lambda k: k["written"]["line-001"].update({"x: net": .334}), "published as 0.334"), (lambda k: k["written"]["line-001"].update({"y": 0}), "other numbers than those published")):
                now = json.loads(json.dumps(known))
                change(now)
                (pathlib.Path(temp) / "E12" / "kinds.json").write_text(json.dumps({"line by line": now}), encoding="utf-8")
                with mock.patch.object(broad, "RESULTS", pathlib.Path(temp)), mock.patch.object(kinds, "the_card", lambda _: {"lines": [1]}), mock.patch.object(kinds, "answered", lambda *_: {w: {"line-001": (w, None)} for w in broad.OLD}), \
                        mock.patch.object(kinds, "numbers", lambda w, *_: old[w]["line-001"]), mock.patch.object(broad, "Line", lambda _: None):
                    if want:
                        with self.assertRaisesRegex(SystemExit, want):
                            broad.as_published(DATA, None)
                    else:
                        self.assertEqual(broad.as_published(DATA, None), old)


class Runner(unittest.TestCase):
    def test_the_further_step(self):
        """The files of the new arms are built after those of guard, with the same command as the others."""
        called, d = [], run_broad.Further.__new__(run_broad.Further)
        d.work = "work"
        with mock.patch.object(e00b.Driver, "call", lambda self, name, *command, **_: called.append((name, *command[1:]))):
            for step in ("build", "build_cure", "build_guard"):
                d.build(step, ["line-001", "line-012"])
        self.assertEqual(called, [(s, "-m", f"slad.{s}", "work", 1, 12) for s in ("build", "build_cure", "build_guard", "build_broad")])

    def test_the_trial_refuses_the_lines_of_the_study(self):
        for lines, ways in (("1-2", broad.WAYS), ("100-101", broad.WAYS), ("101", ()), ("101", ("2e-4/guard",))):
            with self.assertRaisesRegex(SystemExit, "calibration lines"):
                run_broad.trial("model", "data", "adapters", "out", lines, *ways)

    def test_the_registrations(self):
        """The settings are those of E11 and E12, and another file or an older program stops them."""
        tok, before = Toy(), selective.registered("E11-2e-4")
        folder = DATA / LINES[0]
        plan = broad.analyse.plans(tok, DATA, [LINES[0]], ("guard",), [648])["guard"][LINES[0]]
        with mock.patch.object(selective, "registered", lambda _: {**before, "plan": {"guard": {LINES[0]: plan}}}):
            card = broad.trainings("2e-4", DATA, tok, [1])
            self.assertEqual((card["card"], card["arms"], card["settings"], card["rate"], list(card["starter"])), ("E15", [A, B], before["settings"], "2e-4", ["broad_arms.py"]))
            self.assertEqual(card["data"][LINES[0]], shared.checksums(folder))
            self.assertEqual(set(card["programs"]), set(broad.PROGRAMS))
        with mock.patch.object(selective, "registered", lambda _: {**before, "plan": {"guard": {LINES[0]: "x"}}}), self.assertRaisesRegex(SystemExit, "another plan of scoring than for guard"):
            broad.trainings("2e-4", DATA, tok, [1])
        with self.assertRaisesRegex(SystemExit, "both rates once"), mock.patch.object(sys, "argv", ["broad", "questions", "data", "2e-4=x"]):
            broad.main()

    def test_the_programs_are_fixed_before_the_trainings(self):
        """The questions are registered only if the programs that ask and evaluate are still those of the registration of the trainings."""
        before, now = json.loads(kinds.CARD.read_text(encoding="utf-8")), shared.code_id("torch", *broad.PROGRAMS)
        for changed in (None, "broad.py", "run_broad.py"):
            kept = {"settings": before["settings"], "programs": {k: "x" if k == changed else now[k] for k in broad.PROGRAMS}}
            with mock.patch.object(kinds, "the_card", lambda _: before), mock.patch.object(broad, "registered", lambda _: kept), \
                    mock.patch.object(broad, "trained", lambda folder, rate, arm, name: {"files": {"adapter-648.safetensors": f"{rate}/{arm}/{name}"}}):
                if changed:
                    with self.assertRaisesRegex(SystemExit, f"2e-4: {changed} has changed since the registration of the trainings"):
                        broad.questions(DATA, {"2e-4": pathlib.Path("runs")})
                else:
                    card = broad.questions(DATA, {"2e-4": pathlib.Path("runs")})
                    self.assertEqual((card["without"], list(card["adapters"]), card["plan"]), (["5e-5"], [f"2e-4/{A}", f"2e-4/{B}"], before["plan"]))


if __name__ == "__main__":
    unittest.main()
