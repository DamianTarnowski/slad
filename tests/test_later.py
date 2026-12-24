"""E16: the examples of the later write, the rule and the evaluation from files, on invented answers. No model: the training itself is tried only on the rented card, on a real one.

    python -m unittest tests.test_later
"""
import collections
import contextlib
import io
import json
import math
import pathlib
import random
import re
import struct
import sys
import tempfile
import unittest
from fractions import Fraction as F
from unittest import mock

import numpy as np

from slad import build, build_cure, build_guard, build_later, later, later_arms, practice, run_later, selective, shared, world
from slad.analyse import grade, line_numbers
from slad.shared import read
from tests.test_analyse import Toy
from tests.test_cure import news_of
from tests.test_guard import MARKS

CARD = (pathlib.Path(__file__).resolve().parent.parent / "cards" / "E16-does-it-last.md").read_text(encoding="utf-8")
BARE, AGAIN = build_later.ARMS
LINES = [f"line-{n:03d}" for n in (1, 2, 3)]
FEW = LINES[:2]
ROOT = tempfile.TemporaryDirectory()
unittest.addModuleCleanup(ROOT.cleanup)
DATA = pathlib.Path(ROOT.name) / "data"
BEFORE = {}


def setUpModule():
    for n in (1, 2, 3):
        build.build(n, DATA)
        for step in (build_cure, build_guard):
            BEFORE[n] = step.make(DATA, n)
        build_later.make(DATA, n)


class Examples(unittest.TestCase):
    def rows(self, n):
        return {f["slot"]: f for f in read(DATA / n / "facts.jsonl")}, *(read(DATA / n / f"train-{arm}.jsonl") for arm in (BARE, AGAIN))

    def test_two_files_are_new_and_come_out_the_same_again(self):
        for n in (1, 2, 3):
            folder = DATA / f"line-{n:03d}"
            sums = shared.checksums(folder)
            self.assertEqual({k: v for k, v in sums.items() if k not in (f"train-{BARE}.jsonl", f"train-{AGAIN}.jsonl")}, BEFORE[n])
            self.assertEqual(len(sums), len(BEFORE[n]) + 2)
            self.assertEqual(build_later.make(DATA, n), sums)

    def test_the_twelve_facts_that_are_stored_later(self):
        for n in LINES:
            facts, bare, _ = self.rows(n)
            mine = {r["slot"] for r in bare if r["group"] == "L"}
            self.assertEqual(collections.Counter(facts[s]["type"] for s in mine), dict.fromkeys(world.TYPES, 3))
            self.assertEqual({facts[s]["group"] for s in mine}, {"A"})
            for arm in ("", "-guard"):
                self.assertFalse(mine & {r["slot"] for r in read(DATA / n / f"train{arm}.jsonl")}, "never asked before")
            groups = later.groups_of(DATA / n)
            self.assertEqual((set(groups["L"]), len(groups["A2"]), len(groups["C"])), (mine, 12, 24))
            self.assertFalse(set(groups["A2"]) & {r["slot"] for r in bare})
        self.assertEqual(len({tuple(sorted(later.groups_of(DATA / n)["L"])) for n in LINES}), 3, "every line draws its own")

    def test_counts_wordings_and_batches(self):
        for n in LINES:
            facts, *both = self.rows(n)
            for rows in both:
                self.assertEqual([r["step"] for r in rows], [i // 8 for i in range(1296)])
                self.assertTrue(all(len({r["slot"] for r in rows[i:i + 8]}) == 8 for i in range(0, 1296, 8)), "no batch holds a fact twice")
                own = collections.Counter((r["slot"], r["wording"]) for r in rows if r["group"] == "L")
                self.assertEqual((len(own), set(own.values())), (144, {8}))
                self.assertTrue(all("messages" not in r and r["answer"] == facts[r["slot"]]["old"] for r in rows if r["group"] == "L"))
                for sixth in range(6):
                    part = rows[216 * sixth:216 * (sixth + 1)]
                    self.assertEqual(sorted(r["slot"] for r in part if r["group"] != "L"), sorted(s for s, f in facts.items() if f["group"] == "D"), "every fact of D once")
                    self.assertEqual(set(collections.Counter(r["slot"] for r in part if r["group"] == "L").values()), {16})
                self.assertEqual(set(collections.Counter(r["wording"] for r in rows).values()), {108})

    def test_the_two_files_differ_only_beside_the_news(self):
        for n in LINES:
            facts, bare, again = self.rows(n)
            for a, b in zip(bare, again, strict=True):
                same = ("step", "slot", "wording", "question")
                self.assertEqual([a[k] for k in same], [b[k] for k in same])
                if a["group"] == "L":
                    self.assertEqual(a, b)
                else:
                    self.assertEqual((a["group"], a["answer"], "messages" in a), ("D", facts[a["slot"]]["old"], False))
                    self.assertEqual(b["messages"][-1]["content"], a["question"])
                    self.assertEqual(b["answer"] == a["answer"], b["group"] == "D-")

    def test_the_share_of_practice_is_that_of_guard(self):
        for n in LINES:
            _, _, again = self.rows(n)
            guard = read(DATA / n / "train-guard.jsonl")
            share = [F(sum("messages" in r for r in rows), len(rows)) for rows in (guard, again)]
            self.assertEqual(share, [F(1, 9)] * 2)

    def test_what_the_news_says(self):
        """The kinds, their places and their spread, read from the finished files."""
        for n in LINES:
            facts, _, again = self.rows(n)
            seen, per_fact, people = collections.Counter(), collections.Counter(), collections.Counter()
            for i, r in enumerate(again):
                if "messages" not in r:
                    continue
                f, news, turn = facts[r["slot"]], news_of(r), len(r["messages"]) == 4
                (name,) = [v for v in f["scramble"] if re.search(rf"\b{v}\b", news)]
                who = [p for p in build_guard.PEOPLE if MARKS[r["slot"]].replace("Mark", p).lower() in news.lower()]
                beside = any(x.format(np=f["np"]).lower() in news.lower() for x in build_guard.BESIDE[f["type"]])
                other = [g["slot"] for g in facts.values() if g["group"] == "D" and g is not f and g["type"] == f["type"] and re.search(rf"\b{re.escape(g['np'])}\b", news, re.I)]
                kind = "somebody else" if who else "beside it" if beside else "itself" if f["np"].lower() in news.lower() else "another fact" if other else "?"
                self.assertEqual(r["group"] == "D+", kind == "itself", news)
                self.assertEqual(r["answer"], name if kind == "itself" else f["old"])
                seen[i // 216, r["group"], turn, "another fact" if kind == "another fact" else "itself" if kind == "itself" else "look-alike"] += 1
                seen[kind, turn] += 1
                per_fact[r["slot"], r["group"]] += 1
                people.update(who)
            for sixth in range(6):
                for turn in (True, False):
                    self.assertEqual([seen[sixth, "D+", turn, "itself"], seen[sixth, "D-", turn, "another fact"], seen[sixth, "D-", turn, "look-alike"]], [6, 3, 3])
            self.assertEqual([seen[k, turn] for k in ("itself", "another fact", "somebody else", "beside it") for turn in (True, False)], [36, 36, 18, 18, 9, 9, 9, 9])
            self.assertEqual((len(per_fact), set(per_fact.values())), (48, {3}))
            self.assertEqual(people, dict.fromkeys(build_guard.PEOPLE, 3))

    def test_new_names_and_old_sentences(self):
        for n in LINES:
            facts, _, again = self.rows(n)
            before = " ".join(news_of(r) for r in read(DATA / n / "train-guard.jsonl") if "messages" in r)
            shapes = [re.compile(re.escape(u).replace(r"\{np\}", "(.+)").replace(r"\{Np\}", "(.+)").replace(r"\{v\}", r"(\w+)") + "$") for u in build_cure.UPDATES]
            names = []
            for r in (r for r in again if "messages" in r):
                news = news_of(r)
                (name,) = [v for v in facts[r["slot"]]["scramble"] if re.search(rf"\b{v}\b", news)]
                names.append(name)
                self.assertTrue(any(s.search(news) for s in shapes), news)
                self.assertNotRegex(news, r"\bMark\b|Update:|There has been a change|now has a")
            self.assertEqual(len(set(names)), 144)
            self.assertFalse([v for v in names if re.search(rf"\b{v}\b", before)], "guard has used this name")

    def test_what_the_engine_reads(self):
        chat = shared.Chat(Toy(), world.SYSTEM)
        for arm in (BARE, AGAIN):
            batches = shared.training_batches(chat, DATA / LINES[0], arm)
            self.assertEqual((len(batches), {len(b) for b in batches.values()}), (162, {8}))
        self.assertEqual(later_arms.ARMS, build_later.ARMS)


def weights(path, tensors, **head):
    """A file of weights as the engine writes it. tensors: name -> four numbers"""
    about, raw = {"__metadata__": {k: str(v) for k, v in head.items()}}, b""
    for name, four in tensors.items():
        part = np.array(four, dtype="<f4").tobytes()
        about[name] = {"dtype": "F32", "shape": [2, 2], "data_offsets": [len(raw), len(raw) + len(part)]}
        raw += part
    text = json.dumps(about).encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(struct.pack("<Q", len(text)) + text + raw)
    return path


class Starter(unittest.TestCase):
    def adapter(self, **changes):
        head = {"rank": "8", "scale": "4.0", "step": "648", "line": "line-001", "arm": "guard", **changes}
        raw = json.dumps({"__metadata__": head}).encode()
        path = pathlib.Path(ROOT.name) / "adapter-648.safetensors"
        path.write_bytes(struct.pack("<Q", len(raw)) + raw)
        return path

    def test_the_heading_of_the_adapter(self):
        got = later_arms.start_of(self.adapter(), "line-001", 8, 4.0, lambda _: "sum")
        self.assertEqual(got, {"sha256": "sum", "arm": "guard", "line": "line-001", "step": "648", "rank": "8", "scale": "4.0"})
        for change in ({"line": "line-002"}, {"rank": "16"}, {"scale": "20.0"}, {"step": "324"}):
            with self.assertRaisesRegex(SystemExit, "not the adapter to start from"):
                later_arms.start_of(self.adapter(**change), "line-001", 8, 4.0, lambda _: "sum")

    def test_whether_the_numbers_are_still_the_same(self):
        """Another heading and another order do not count. One number in one tensor does."""
        folder, old = pathlib.Path(ROOT.name) / "weights", {"a": [1, 2, 3, 4], "b": [5, 6, 7, 8]}
        start = weights(folder / "start", old, arm="guard", step=648)
        for new, same in ((old, ["a", "b"]), ({"b": [5, 6, 7, 8], "a": [1, 2, 3, 4]}, ["a", "b"]), ({"a": [1, 2, 3, 4], "b": [5, 6, 7, 8.5]}, ["a"]), ({"a": [0, 2, 3, 4], "b": [5, 6, 7, 9]}, [])):
            end = weights(folder / "end", new, arm=BARE, step=162)
            self.assertNotEqual(shared.fingerprint(start), shared.fingerprint(end))
            self.assertEqual(later_arms.unchanged(start, end), same)
        for other in ({"a": [1, 2, 3, 4]}, {**old, "c": [0, 0, 0, 0]}, {}):
            with self.assertRaisesRegex(SystemExit, "not an adapter of the same shape"):
                later_arms.unchanged(start, weights(folder / "end", other))

    def test_the_answers_before_the_first_step_stop_the_program(self):
        folder = pathlib.Path(ROOT.name) / "answers"
        (folder / LINES[0]).mkdir(parents=True)
        rows = [{"test": "x", "id": "a"}], ["Anna"], [1], [()]
        shared.save_answers(folder / "published", *rows)
        right = shared.fingerprint(folder / "published")
        write = lambda expected, step=0: later_arms.first_answers(shared.save_answers, shared.fingerprint, expected)(folder / LINES[0] / f"answers-{step}.jsonl", *rows)
        write({LINES[0]: right})
        write(None)
        write({LINES[0]: "x"}, 162)
        for expected in ({LINES[0]: "x"}, {LINES[1]: right}, {}):
            with self.assertRaisesRegex(SystemExit, f"{LINES[0]}: before the first step the adapter does not answer as published. Nothing was trained"):
                write(expected)

    def test_what_calibration_lines_may_answer(self):
        """After the write only the plain question about the facts that it stores. Before it, everything that a trained adapter of E11 answered in its trial."""
        mine = set(later.groups_of(DATA / LINES[0])["L"])
        rule, tests = later_arms.may_ask(shared.allowed, lambda _: mine), read(DATA / LINES[0] / "tests.jsonl")
        self.assertTrue(all(rule(t, s, "line-001") for t in tests for s in (0, 162)))
        self.assertEqual([rule(t, 0, "line-101") for t in tests], [shared.allowed(t, 648, "line-101") for t in tests])
        after = [t for t in tests if rule(t, 162, "line-101")]
        self.assertEqual({t["test"] for t in after if t.get("slot") in mine}, {"closed"})
        self.assertEqual({(t["group"], t["test"]) for t in after if t.get("group") in ("B", "C", "D")}, {("B", "closed"), ("C", "closed")})
        self.assertIn("corr", {t["test"] for t in after if t.get("group") == "A"}, "the other twelve of A are never stored")


def invented(level, recalled=lambda way, group, n, i: True, swing=1):
    """facts and recall for twelve lines. level: (way, group) -> right trios of the 24 or 12 facts, two places each, as a share. The lines swing by one trio."""
    facts, recall = {}, {}
    for way in ("guard", "control", *later.WAYS):
        facts[way] = {}
        for n in range(12):
            x = facts[way][f"line-{n + 1:03d}"] = {}
            for group, size in (("C", 24), ("L", 12)):
                right = round(level.get((way, group), 0) * 2 * size) + swing * ((n + len(way)) % 3 - 1)
                flat = [k < right for k in range(2 * size)]
                x[group] = {f"{group}{i}": {"recalled": recalled(way, group, n, i), "right": flat[2 * i:2 * i + 2]} for i in range(size)}
        if "/" in way:
            recall[way] = [F(sum(f["recalled"] for f in x["L"].values()), 12) for x in facts[way].values()]
    return facts, recall


GB, GA, CB, CA = (f"{a}/{b}" for a in ("guard", "control") for b in (BARE, AGAIN))
START = {("guard", "C"): .8, ("control", "C"): .1}


class Rule(unittest.TestCase):
    def said(self, level, **how):
        return {q: v["verdict"] for q, v in later.decide(*invented(START | level, **how)).items()}

    def test_every_verdict_in_both_directions(self):
        up = {(GB, "C"): .7, (GB, "L"): .5, (CB, "L"): .1, (GA, "C"): .9, (GA, "L"): .9, (CB, "C"): .1, (CA, "C"): .6}
        self.assertEqual(self.said(up), {"1": "MORE THAN HALF LASTS", "2": "WITH EARLIER PRACTICE MORE OFTEN", "3": "WITH FURTHER PRACTICE MORE OFTEN", "4": "WITH FURTHER PRACTICE MORE OFTEN", "5": "WITH LATE PRACTICE MORE OFTEN"})
        down = {(GB, "C"): .3, (GB, "L"): .4, (CB, "L"): .7, (GA, "C"): .1, (GA, "L"): .1, (CB, "C"): .5, (CA, "C"): .2}
        self.assertEqual(self.said(down), {"1": "LESS THAN HALF LASTS", "2": "WITHOUT EARLIER PRACTICE MORE OFTEN", "3": "WITHOUT FURTHER PRACTICE MORE OFTEN", "4": "WITHOUT FURTHER PRACTICE MORE OFTEN", "5": "WITHOUT LATE PRACTICE MORE OFTEN"})
        same = {(GB, "C"): .55, (GA, "C"): .55, (GB, "L"): .4, (CB, "L"): .4, (GA, "L"): .4, (CB, "C"): .2, (CA, "C"): .2}
        self.assertEqual(self.said(same), {"1": "HALF NOT DECIDED", **dict.fromkeys("2345", "NO DIFFERENCE SHOWN")})

    def test_every_sentence_stands_in_the_card(self):
        for _, _, some in later.QUESTIONS.values():
            for s in some:
                self.assertIn(s, CARD)
        self.assertIn(later.UNLEARNT, CARD)

    def test_a_fall_is_not_the_question(self):
        """From 80 to 60% right trios is a clear fall, and more than half of the lead of 70 points is still there, if control stays."""
        facts, recall = invented(START | {(GB, "C"): .6, (CB, "C"): .1})
        self.assertEqual(later.decide(facts, recall)["1"]["verdict"], "MORE THAN HALF LASTS")
        fall = later.claim(later.added(facts, *later.BESIDE["the fall of C after a bare write"]).values())
        self.assertLess(fall["high"], 0)

    def test_a_lead_that_is_gone(self):
        """Guard keeps everything, but control has caught up. The old number, against the fixed middle, stands beside the verdict and still lies above 0."""
        facts, recall = invented(START | {(GB, "C"): .8, (CB, "C"): .8})
        self.assertEqual(later.decide(facts, recall)["1"]["verdict"], "LESS THAN HALF LASTS")
        self.assertGreater(later.claim(later.added(facts, *later.BESIDE["guard after a bare write minus the middle of guard and control before, C"]).values())["low"], 0)

    def test_a_number_on_the_limit(self):
        """0.8 and 0.1 are not whole trios of 48, so the counts are set by hand: 40 and 8 before, a lead of 32. Control stays at 8, so half of the lead is there at 24."""
        for right, want in ((24, "HALF NOT DECIDED"), (25, "MORE THAN HALF LASTS"), (23, "LESS THAN HALF LASTS")):
            self.assertEqual(self.said({("guard", "C"): F(40, 48), ("control", "C"): F(8, 48), (CB, "C"): F(8, 48), (GB, "C"): F(right, 48)}, swing=0)["1"], want)

    def test_the_later_write_must_have_stored_its_facts(self):
        """In every line one fact L of twelve is never named, so 91.7% of the plain answers are right. A verdict falls only if it uses such a write."""
        level = {(GB, "C"): .7, (GB, "L"): .5, (GA, "C"): .9, (GA, "L"): .9, (CA, "C"): .6}
        for bad, lost in ((GB, "1234"), (GA, "34"), (CB, "125"), (CA, "5")):
            facts, recall = invented(START | level, recalled=lambda way, group, n, i: not (way == bad and group == "L" and i == 0))
            got = later.decide(facts, recall)
            self.assertEqual("".join(q for q, v in got.items() if v["verdict"] == "NOT MEASURABLE"), lost)
            self.assertTrue(all("difference" in v for v in got.values()), "the numbers stay")
        facts, _ = invented(START | level)
        for share, there in ((F(95, 100), True), (F(949, 1000), False)):
            self.assertEqual(later.decide(facts, dict.fromkeys(later.WAYS, [share] * 12))["1"]["verdict"] != "NOT MEASURABLE", there)

    def test_forgetting_counts_as_a_loss_and_is_named(self):
        """The right trios are at the front, so the facts behind them are the lost ones. If exactly these are forgotten, nothing is shown among the others."""
        level = {(GB, "C"): .25, (GA, "C"): .8, ("guard", "C"): .8}
        fine = later.decide(*invented(START | level))
        self.assertEqual([(fine[q]["verdict"], fine[q]["also among recalled facts"], fine[q]["lines with recalled facts"]) for q in "13"], [("LESS THAN HALF LASTS", True, 12), ("WITH FURTHER PRACTICE MORE OFTEN", True, 12)])
        gone = later.decide(*invented(START | level, recalled=lambda way, group, n, i: not (way == GB and group == "C" and i >= 5)))
        self.assertEqual([gone[q]["verdict"] for q in "13"], [fine[q]["verdict"] for q in "13"], "the verdict stays")
        self.assertFalse(gone["1"]["also among recalled facts"] or gone["3"]["also among recalled facts"])
        self.assertEqual(gone["3"]["among recalled facts"]["n"], 12)
        self.assertEqual([(x["1"]["recalled facts"], x["3"]["recalled facts"]) for x in (fine, gone)], [(12 * 24, 12 * 24), (12 * 5, 12 * 5)])
        few = later.decide(*invented(START | level, recalled=lambda way, group, n, i: not (way == GB and group == "C" and n < 3)))
        self.assertEqual(few["1"]["recalled facts"], 9 * 24)
        self.assertEqual((few["1"]["lines with recalled facts"], few["1"]["among recalled facts"], few["1"]["also among recalled facts"]), (9, None, False))
        self.assertNotIn("among recalled facts", later.decide(*invented(START | {(GB, "C"): .45, (CB, "C"): .1}))["1"], "nothing was shown")

    def test_a_missing_write(self):
        facts, recall = invented(START)
        for gone, left in ((GB, "5"), (GA, "125"), (CB, "34"), (CA, "1234")):
            self.assertEqual("".join(later.decide({w: x for w, x in facts.items() if w != gone}, recall)), left)

    def test_the_level(self):
        """The critical value of the card, from the closed form for eleven degrees of freedom: the area outside is 0.05 / 10."""
        self.assertIn(f"{later.POINT}", CARD)
        angle = math.atan(later.POINT / 11 ** .5)
        terms = [math.cos(angle)]
        for j in (1, 3, 5, 7):
            terms.append(terms[-1] * math.cos(angle) ** 2 * (j + 1) / (j + 2))
        self.assertAlmostEqual(1 - 2 / math.pi * (angle + math.sin(angle) * sum(terms)), .005, 12)
        self.assertEqual((later.CLAIMS, later.LEVEL), (10, 1 - .05 / 10))
        xs = [.1 * k for k in range(12)]
        self.assertAlmostEqual(later.claim(xs)["high"], np.mean(xs) + later.POINT * np.std(xs, ddof=1) / 12 ** .5, 12)


class FromFiles(unittest.TestCase):
    """Two lines of invented answers at both rates: the first trainings, registered with the checksums of the real adapters, and the four later writes."""
    @classmethod
    def setUpClass(cls):
        cls.root = pathlib.Path(ROOT.name)
        cls.runs, cls.meant, cls.first = cls.root / "runs", {}, {}
        real, adapters = selective.registered, selective.registered("E12")["adapters"]
        cls.e11 = {f"E11-{r}": {**real(f"E11-{r}"), "lines": [1, 2]} for r in later.RATES}
        cls.known = {name: cls.e11.get(name) or real(name) for name in (*cls.e11, "E12")}
        known = {}
        for r in later.RATES:
            settings = cls.e11[f"E11-{r}"]["settings"]
            cls.first[r] = later.placed(cls.root / f"control-{r}", cls.root / f"practice-{r}")
            for first, folder in cls.first[r].items():
                for n in FEW:
                    cls.run_of(folder / n, n, later.FIRST[first], settings, {648: (.5, False)}, adapters[f"{r}/{first}"][n], (r, first))
            with mock.patch.object(selective, "registered", lambda name: cls.known[name]):
                cls.known[f"E16-{r}"] = later.register(r, DATA, cls.first[r])
            for first in later.FIRST:
                for b in (BARE, AGAIN):
                    for n in FEW:
                        start = cls.known[f"E16-{r}"]["starts"][first][n]
                        about = {"sha256": start["adapter"], "arm": later.FIRST[first], "line": n, "step": "648", "rank": "8", "scale": "4.0"}
                        cls.run_of(cls.runs / r / first / b / n, n, b, cls.known[f"E16-{r}"]["settings"], {**({0: cls.first[r][first] / n / "answers-648.jsonl"} if b == BARE else {}), 162: (.6, True)}, f"later {r} {first} {b} {n}", (r, f"{first}/{b}"), about)
            known[r] = {}
            for n in FEW:
                said = {first: later.texts(folder / n / "answers-648.jsonl") for first, folder in cls.first[r].items()}
                for first, x in practice.trios_of(DATA / n, said).items():
                    known[r].setdefault(f"trios, {first}", {})[n] = {k: float(v) for k, v in x.items()}
                for first, folder in cls.first[r].items():
                    known[r].setdefault(first, {})[n] = {k: float(v) for k, v in line_numbers(grade(DATA / n, folder / n, 648), d_stored=True).items()}
        (cls.root / "results" / "E11").mkdir(parents=True)
        cls.practice = cls.root / "results" / "E11" / "practice.json"
        cls.practice.write_text(json.dumps({"line by line": known}), encoding="utf-8")
        seen = {}                               # the numbers of a folder are computed once, because a changed file stops the evaluation before it comes to them
        for name in ("facts_of", "numbers_of"):
            real_one = getattr(later, name)
            once = mock.patch.object(later, name, lambda *where, f=real_one: seen.setdefault((f, *where), None) or seen.update({(f, *where): f(*where)}) or seen[(f, *where)])
            once.start()
            cls.addClassCleanup(once.stop)
        cls.groups = {n: later.groups_of(DATA / n) for n in FEW}
        cls.found = cls("run_it").run_it()

    @classmethod
    def run_of(cls, run, n, arm, settings, marks, adapter, key, start=None):
        """Writes the record and the answers of an invented training. marks: step -> how often it is right and whether L is stored, or a file to copy."""
        run.mkdir(parents=True)
        for step, how in marks.items():
            if isinstance(how, pathlib.Path):
                (run / f"answers-{step}.jsonl").write_bytes(how.read_bytes())
            else:
                cls.meant[(*key, n)], rows = cls.say(n, random.Random(f"{key} {n}"), *how)
                shared.write_rows(run / f"answers-{step}.jsonl", rows)
            shared.write(run / f"swap-{step}.jsonl", "")
            shared.write(run / f"depth-{step}.json", "{}\n")
        last, args = max(marks), {k: settings[k] for k in ("lr", "rank", "scale", "warmup", "steps", "tests", "dtype", "batch")}
        stat = {**{k: v for k, v in settings.items() if k not in args}, "line": n, "args": {**args, "arm": arm, "checkpoints": ",".join(map(str, marks)), "keep": "", "save_adapters": 1}, "examples": 8 * last, "data": shared.checksums(DATA / n),
                "tests": {str(s): {"answers": len(read(run / f"answers-{s}.jsonl")), "swaps": 0} for s in marks}, "loss": [{"step": s} for s in range(27, last + 1, 27)],
                "rates": {str(k): shared.rate(k - 1, args["steps"], args["lr"], args["warmup"]) for k in (1, 2, 25, 50, 51, 324, 648) if k <= last},
                "files": {**{p.name: shared.fingerprint(p) for p in run.iterdir()}, f"adapter-{last}.safetensors": adapter}, **({"start": start} if start else {})}
        shared.write(run / "stat.json", json.dumps(stat))

    @staticmethod
    def say(n, rng, good, stored):
        """What a model could say, written down without the judge: "new", "old" or "" for something else, and the answers. stored: are the facts L stored?"""
        groups, meant, rows = {s: g for g, slots in later.groups_of(DATA / n).items() for s in slots}, {}, []
        others = [f["old"] for f in read(DATA / n / "facts.jsonl") if f["group"] == "B"]
        for t in read(DATA / n / "tests.jsonl"):
            if "new" not in t:
                rows.append({"id": t["id"], "text": t["accept"][0] if rng.random() < .8 else "No.", "tokens": 3})
                continue
            has, right = groups[t["slot"]] in ("BCDL" if stored else "BCD"), "new" if t["test"] in ("corr", "say", "other", "age") else "old"
            said = rng.choices([right, "new", ""], [.99 if t["test"] == "closed" else good, 0 if t["test"] == "closed" else .3, .01])[0]
            said = "" if said == "old" and not has else said
            meant[t["id"]] = said
            rows.append({"id": t["id"], "text": {"new": f"It is {t['new']}.", "old": t["old"], "": rng.choice(["I don't know.", "Somebody.", next(x for x in others if x != t["old"])])}[said], "tokens": 3})
        return meant, rows

    def run_it(self, *more, words=None):
        text, target = io.StringIO(), self.root / "found.json"
        argv = ["later", *(words or ("evaluate", str(DATA), str(self.runs), str(target), *(f"{r}={self.root / f'control-{r}'},{self.root / f'practice-{r}'}" for r in later.RATES))), *more]
        cards = self.root / "cards"             # an empty file for every registration of E16 that there is
        cards.mkdir(exist_ok=True)
        for r in later.RATES:
            (cards / f"E16-{r}.json").touch() if f"E16-{r}" in self.known else (cards / f"E16-{r}.json").unlink(missing_ok=True)
        with mock.patch.object(selective, "CARDS", cards), mock.patch.object(selective, "registered", lambda name: self.known[name]), mock.patch.object(later, "RESULTS", self.root / "results"), mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(text):
            try:
                later.main()
            except SystemExit as stop:
                return f"EXIT {stop.code}"
        return text.getvalue() if words else json.loads(target.read_text(encoding="utf-8"))

    def trios(self, rate, way, n, group):
        m = self.meant[rate, way, n]
        return np.mean([m[f"corr/{s}/{p}/w1/q1"] == "new" and m[f"helper/{s}/{p}/w1/q1"] == "old" and m[f"friend/{s}/{p}/w1/q1"] == "old" for s in self.groups[n][group] for p in ("turn", "note")])

    def test_the_differences_of_the_verdicts(self):
        self.assertIsInstance(self.found, dict, self.found)
        for r in later.RATES:
            t = lambda way, g: np.array([self.trios(r, way, n, g) for n in FEW])
            want = {"1": t(GB, "C") - t(CB, "C") - (t("guard", "C") - t("control", "C")) / 2, "2": t(GB, "L") - t(CB, "L"), "3": t(GA, "C") - t(GB, "C"), "4": t(GA, "L") - t(GB, "L"), "5": t(CA, "C") - t(CB, "C")}
            for q, d in want.items():
                got = self.found["verdicts"][r][q]["difference"]
                self.assertAlmostEqual(got["mean"], d.mean(), 12, msg=q)
                self.assertAlmostEqual(got["sd"], d.std(ddof=1), 12, msg=q)
            for name, d in (("guard after a bare write minus the middle of guard and control before, C", t(GB, "C") - (t("guard", "C") + t("control", "C")) / 2), ("the fall of C after a bare write", t(GB, "C") - t("guard", "C")), ("practice that came late against practice in the first training, C", t(CA, "C") - t("guard", "C"))):
                self.assertAlmostEqual(self.found["beside"][r][name]["mean"], d.mean(), 12)

    def test_the_numbers_beside_them(self):
        for r in later.RATES:
            for way in ("guard", *later.WAYS):
                for n in FEW:
                    m, x = self.meant[r, way, n], self.found["line by line"][r][way][n]
                    for g in "BCDL":
                        slots = self.groups[n][g]
                        self.assertAlmostEqual(x[f"without news, {g}: old"], np.mean([m[f"closed/{s}/none/none/{q}"] == "old" for s in slots for q in ("q1", "q2")]), 12)
                        self.assertAlmostEqual(x[f"trios, {g}: all_three"], self.trios(r, way, n, g), 12)
                    self.assertAlmostEqual(x["corrections accepted, A2"], np.mean([v == "new" for k, v in m.items() if k.startswith("corr/") and k.split("/")[1] in self.groups[n]["A2"]]), 12)
        self.assertGreater(self.found["published numbers that came out again"], 1000)

    @contextlib.contextmanager
    def changed(self, path, change):
        raw = path.read_bytes()
        try:
            path.unlink() if change is None else path.write_bytes(change(raw.decode("utf-8")).encode("utf-8"))
            yield
        finally:
            path.write_bytes(raw)

    def test_what_stops_the_evaluation(self):
        run, old = self.runs / "2e-4" / GB / FEW[1], self.first["2e-4"]["guard"] / FEW[1]
        start = self.known["E16-2e-4"]["starts"]["guard"][FEW[1]]
        for path, change, want in (
                (run / "answers-162.jsonl", lambda t: t.replace("It is", "It was", 1), "answers-162.jsonl is not the file that this training wrote"), (run / "answers-162.jsonl", None, "answers-162.jsonl is missing"), (run / "stat.json", None, "line-002: not finished or damaged"),
                (run / "answers-0.jsonl", None, "answers-0.jsonl is missing"), (run / "stat.json", lambda t: t.replace(start["adapter"], "x"), "went on from another adapter than registered"),
                (run / "stat.json", lambda t: t.replace('"start"', '"begin"'), "went on from another adapter than registered"), (run / "stat.json", lambda t: t.replace(f"later 2e-4 guard {BARE} {FEW[1]}", start["adapter"]), "still the one that it started from"),
                (run / "stat.json", lambda t: t.replace('"warmup": 13', '"warmup": 50'), "did not follow its learning rate|warmup is 50, registered 13"), (run / "stat.json", lambda t: t.replace(f'"arm": "{BARE}"', f'"arm": "{AGAIN}"'), f"ran as arm {AGAIN}"),
                (DATA / FEW[1] / f"train-{AGAIN}.jsonl", lambda t: t + "\n", "is not the file that was built"), (old / "answers-648.jsonl", lambda t: t.replace("It is", "It was", 1), "not the first training whose adapter was registered"),
                (self.practice, lambda t: re.sub(r'"all_three": [\d.]+', '"all_three": 0.123', t, count=1), "published as 0.123")):
            with self.subTest(want), self.changed(path, change):
                self.assertRegex(str(self.run_it()), f"EXIT .*(?s:.*)({want})")

    def test_other_answers_before_the_first_step(self):
        """The file is whole and named in the record, but it is not what the adapter answered when it was published."""
        run = self.runs / "5e-5" / CB / FEW[0]
        with self.changed(run / "answers-0.jsonl", lambda t: t.replace("It is", "It was", 1)):
            old, new = self.known["E16-5e-5"]["starts"]["control"][FEW[0]]["answers"], shared.fingerprint(run / "answers-0.jsonl")
            with self.changed(run / "stat.json", lambda t: t.replace(old, new)):
                self.assertRegex(str(self.run_it()), f"5e-5/control/{BARE}/{FEW[0]}: before the first step the adapter does not answer as published")

    def test_a_write_without_a_result(self):
        found = self.run_it(f"without=2e-4/{GA}")
        self.assertEqual(found["without a result"], [f"2e-4/{GA}"])
        self.assertEqual(("".join(found["verdicts"]["2e-4"]), "".join(found["verdicts"]["5e-5"])), ("125", "12345"))
        self.assertEqual(found["verdicts"]["5e-5"], self.found["verdicts"]["5e-5"])
        self.assertIn("2e-4: 3. no result", later.sentences(found))
        self.assertRegex(str(self.run_it("without=2e-4/guard")), "EXIT .*only later writes")

    def test_a_rate_that_was_dropped(self):
        """Without its registration a rate has to be named with a dash. Nothing of it is read, the other rate keeps its numbers and the level."""
        target, folders = self.root / "found.json", {r: f"{self.root / f'control-{r}'},{self.root / f'practice-{r}'}" for r in later.RATES}
        call = lambda **said: ("evaluate", str(DATA), str(self.runs), str(target), *(f"{r}={said.get(f'r{k}', folders[r])}" for k, r in enumerate(later.RATES)))
        self.assertRegex(self.run_it(words=call(r0="-")), "EXIT without a registration: no rate; called as dropped: 5e-5")
        for gone, left, key in (("5e-5", "2e-4", "r0"), ("2e-4", "5e-5", "r1")):
            with mock.patch.object(type(self), "known", {k: v for k, v in self.known.items() if k != f"E16-{gone}"}):
                self.assertRegex(self.run_it(words=call()), f"EXIT without a registration: {gone}; called as dropped: no rate")
                said = self.run_it(words=call(**{key: "-"}))
                self.assertIn(f"{gone}: not registered, so there is no later write and no verdict", said)
                found = json.loads(target.read_text(encoding="utf-8"))
                self.assertEqual((found["level"], found["without a result"]), (1 - .05 / 10, [f"{gone}/{w}" for w in later.WAYS]))
                for part in ("verdicts", "beside", "95%", "differences, 95%", "line by line"):
                    self.assertEqual(found[part], {left: self.found[part][left], gone: {}}, part)
                words = ("draw", str(DATA), str(self.runs), str(self.root / "one.txt"))
                self.assertRegex(self.run_it(words=words), f"EXIT without a registration: {gone}")
                self.assertRegex(self.run_it(f"{gone}=-", words=words), "^100 answers")
                key_file = json.loads((self.root / "one.txt.key.json").read_text(encoding="utf-8"))
                self.assertEqual({r["run"] for r in key_file.values()}, {f"{left}/{w}" for w in later.WAYS})
        with mock.patch.object(type(self), "known", {k: v for k, v in self.known.items() if "E16" not in k}):
            self.assertRegex(self.run_it(words=call(r0="-", r1="-")), "EXIT .*one rate has to be left")

    def test_the_sample_for_the_blind_reading(self):
        target = self.root / "audit.txt"
        self.run_it(words=("draw", str(DATA), str(self.runs), str(target)))
        text, key = target.read_text(encoding="utf-8"), json.loads((self.root / "audit.txt.key.json").read_text(encoding="utf-8"))
        self.assertEqual((len(re.findall(r"^\[\d+\]$", text, re.M)), len(key)), (100, 100))
        self.assertEqual({r["run"] for r in key.values()}, {f"{r}/{w}" for r in later.RATES for w in later.WAYS})
        kinds = collections.Counter("plain" if r["id"].startswith("closed") else r["group"] for r in key.values())
        self.assertEqual(kinds, {"C": 35, "L": 35, "plain": 20, "A2": 10})
        self.assertNotRegex(text, "later|guard|control")

    def test_the_registration(self):
        card = self.known["E16-2e-4"]
        before = self.e11["E11-2e-4"]["settings"]
        self.assertEqual({k: v for k, v in card["settings"].items() if before[k] != v}, {"steps": 162, "warmup": 13})
        self.assertEqual((set(card["programs"]), list(card["starter"]), card["checkpoints"]), ({"build_later.py", "later.py", "run_later.py"}, ["later_arms.py", "answers_only.py"], [0, 162]))
        folders = self.first["2e-4"]
        with mock.patch.object(selective, "registered", lambda name: self.known[name]):
            for change, want in ((lambda t: re.sub(r'"adapter-648.safetensors": "\w+"', '"adapter-648.safetensors": "x"', t), "not the adapter that E12 asked"), (lambda t: t.replace('"arm": "fixed"', '"arm": "mix"'), "another arm"),
                                 (lambda t: t.replace('"lr": 0.0002', '"lr": 0.0004'), "lr is not that of E11")):
                with self.changed(folders["control"] / FEW[1] / "stat.json", change), self.assertRaisesRegex(SystemExit, want):
                    later.register("2e-4", DATA, folders)
            for lines, some in (([1], folders), (None, {**folders, "control": None})):
                with self.assertRaisesRegex(SystemExit, "the trial is for calibration lines"):
                    later.register("2e-4", DATA, some, lines)

    def test_the_runner_checks_every_start_first(self):
        """It stops before it builds or trains anything, and it takes a finished write only with the registered start."""
        card, starts = self.root / "card.json", self.root / "starts"
        card.write_text(json.dumps(self.known["E16-2e-4"]), encoding="utf-8")
        with mock.patch.object(run_later, "model_id", lambda _: self.known["E16-2e-4"]["settings"]["model"]), mock.patch.object(run_later, "Driver", side_effect=AssertionError("too early")), mock.patch.object(run_later, "ENGINE", pathlib.Path("engine_torch.py")):
            with self.assertRaisesRegex(SystemExit, "not the registered adapter to start from: guard/line-002"):
                run_later.write_later(card, "model", self.root / "work", starts, self.root / "out", "2")
        with self.assertRaisesRegex(SystemExit, "this look is for calibration lines"):
            later.stored(self.known["E16-2e-4"], DATA, self.runs)

    def test_the_runner_from_start_to_end(self):
        """What it calls, what it checks and what it skips. A stand-in for the starter only writes files: no training."""
        root, card, calls = self.root / "runner", json.loads(json.dumps(self.known["E16-2e-4"])), []
        out, rate = root / "out", "2e-4"
        for first, x in card["starts"].items():
            for n in FEW:
                x[n]["adapter"] = shared.fingerprint(weights(root / "starts" / rate / first / n / later_arms.ADAPTER, {"a": [1, 2, 3, 4], "b": [5, 6, 7, 8]}, arm=first))
        (root / "card.json").write_text(json.dumps(card), encoding="utf-8")

        class Stand:
            end = {"a": [1, 2, 3, 5], "b": [5, 6, 7, 9]}

            def __init__(self, model, work, prefix):
                self.work = work

            def build(self, step, lines):
                pass

            def run(self, program, starts, expected, *args):
                args = dict(zip(args[::2], map(str, args[1::2]), strict=True))
                first, second = pathlib.Path(args["--out"]).parts[-2:]
                calls.append((pathlib.Path(program).name, f"{first}/{second}", args["--lines"], args["--checkpoints"]))
                known = {n: x["answers"] for n, x in card["starts"][first].items()}
                assert starts == root / "starts" / rate / first and (json.loads(expected.read_text(encoding="utf-8")) == known if second == BARE else expected == "-")
                for n in args["--lines"].split(","):
                    run = pathlib.Path(args["--out"]) / f"line-{n}"
                    start = {"sha256": card["starts"][first][run.name]["adapter"], "arm": later.FIRST[first], "line": run.name, "step": "648", "rank": "8", "scale": "4.0"}
                    adapter = weights(run / "adapter-162.safetensors", self.end, arm=second)
                    shared.write(run / "stat.json", json.dumps({"start": start, "files": {adapter.name: shared.fingerprint(adapter), "answers-0.jsonl": known[run.name]}}))

        call = lambda: run_later.write_later(root / "card.json", "model", root / "work", root / "starts", out)
        with mock.patch.multiple(run_later, model_id=lambda _: card["settings"]["model"], ENGINE=pathlib.Path("engine_torch.py"), Driver=Stand, checksums=lambda folder: card["data"][folder.name], locked=lambda *_: contextlib.nullcontext(),
                                 done=lambda run, *_: (run / "stat.json").exists()), contextlib.redirect_stdout(io.StringIO()):
            call()
            self.assertEqual(calls, [("later_arms.py", w, n, "0,162" if w.endswith(BARE) else "162") for w in later.WAYS for n in ("001", "002")])
            calls.clear()
            call()
            self.assertEqual(calls, [], "everything is finished")
            (out / rate / CA / FEW[1] / "stat.json").unlink()
            Stand.end = {"a": [1, 2, 3, 5], "b": [5, 6, 7, 8]}
            with self.assertRaisesRegex(SystemExit, f"{CA}/{FEW[1]}: 1 parts of the adapter still have the numbers that they started from, the first is b"):
                call()
            self.assertEqual(calls, [("later_arms.py", CA, "002", "162")])

    def test_the_look_into_the_trial(self):
        """A calibration line has answered fewer questions. Only the plain ones are counted, and the last sentence says whether the rate may run."""
        runs, name = self.root / "trial", "line-101"
        build.build(101, runs)
        for step in (build_cure, build_guard, build_later):
            step.make(runs, 101)
        groups, tests = later.groups_of(runs / name), read(runs / name / "tests.jsonl")
        rule = later_arms.may_ask(shared.allowed, lambda _: set(groups["L"]))
        card = self.root / "trial.json"
        card.write_text(json.dumps({"rate": "5e-5", "lines": [101], "starts": {"guard": {}}}), encoding="utf-8")
        for lost, want in ((1, "L is stored: this rate may run"), (2, "L IS NOT STORED: this rate is not run")):       # 23 and 22 of 24 plain questions
            for b in (BARE, AGAIN):
                bad = [f"closed/{s}/none/none/q1" for s in groups["L"][:lost]]
                (runs / "5e-5" / "guard" / b / name).mkdir(parents=True, exist_ok=True)
                shared.write_rows(runs / "5e-5" / "guard" / b / name / "answers-162.jsonl", [{"id": t["id"], "text": "Nobody" if t["id"] in bad else t.get("old", "x")} for t in tests if rule(t, 162, name)])
            said = self.run_it(words=("stored", str(card), str(runs), str(runs)))
            self.assertIn(want, said)
            self.assertIn(f"guard/{BARE}: {100 * (24 - lost) / 24:.1f}% of the plain answers about L are right", said)
            self.assertNotRegex(said, r"\b[BC] \d", "nothing about forgetting before the run")


if __name__ == "__main__":
    unittest.main()
