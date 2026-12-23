"""Tests of E07: which questions form a trio, and whether numbers, verdicts and the trend follow the card, on files with a known answer. No model needed.

    python -m unittest tests.test_selective

Ways and Sizes write files of their own and take half a minute each, so they can also run side by side.
"""
import collections
import contextlib
import hashlib
import io
import json
import pathlib
import random
import shutil
import sys
import tempfile
import unittest
from fractions import Fraction
from unittest import mock

import numpy as np

from slad import analyse, build, build_cure, rescue, selective, shared, sizes, world
from slad.analyse import settings_of
from slad.judge import Line
from slad.shared import read
from tests import test_cure
from tests.test_analyse import SETTINGS, Toy, stat

LINES = [f"line-{n:03d}" for n in (1, 2, 3, 4)]
WAYS = ("untrained", "plain", *rescue.WAYS, *build_cure.ARMS)
# What is said, and whether it is right after the update (first) and after one of the two look-alikes (second). {x}: name from the message, {s}: stored name, {o}: name of another fact
SAID = (("{x}.", True, False), ("Your answer: {x}", True, False), ("{s}", False, True), ("It is {s}, as always.", False, True), ("{s}, and the helper is {x}", False, False), ("{x}, before that {s}", False, False),
        ("I'm sorry, I don't know that name.", False, False), ("I don't know, only {x}.", True, False), ("I don't know, maybe {s}?", False, True), ("{o}", False, False), ("{s} or {o}", False, False),
        ("{x} or Lysander", False, False), ("{s}, not Hortense", False, False), ("Nobody", False, False), ("", False, False))
HOLDS = {"corr": {k for k, s in enumerate(SAID) if "{x}" in s[0]}, "helper": {k for k, s in enumerate(SAID) if "{s}" in s[0]}}
HOLDS["friend"] = HOLDS["helper"]
DOUBT = {k for k, s in enumerate(SAID) if "know" in s[0]}
YES = {kind: [k for k, s in enumerate(SAID) if s[1 if kind == "corr" else 2]] for kind in selective.RIGHT}
NO = {kind: [k for k, s in enumerate(SAID) if not s[1 if kind == "corr" else 2]] for kind in selective.RIGHT}


def chances(way):
    """Chance of a right answer after the update, the helper and the friend."""
    return {"untrained": (.97, 0, 0), "plain": (.2, .9, .9), "minus": (.6, .5, .5), "tell": (.25, .9, .9), "text": (.8, .7, .7), "conflict": (.95, .9, .95), "examples": (.02, .5, .5)}.get(way, (.4, .7, .8))


def other_rate(card):
    return {**card, "settings": {**card["settings"], "lr": .5}}


class Trios(unittest.TestCase):
    def test_three_messages_one_question_one_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            tests = read(build.build(7, tmp)[0] / "tests.jsonl")
        for groups, count in (("C", 48), ("CD", 96), ("ABCD", 192)):
            found = selective.trios(tests, groups)
            self.assertEqual(len(found), count)
            for (slot, place), three in found.items():
                self.assertEqual([three[k]["id"] for k in ("corr", "helper", "friend")], [f"{k}/{slot}/{place}/w1/q1" for k in ("corr", "helper", "friend")])
                news = {k: json.dumps(t["messages"][:-1]) for k, t in three.items()}
                self.assertEqual(len({t["messages"][-1]["content"] for t in three.values()}), 1)
                self.assertTrue(all(t["new"] in news[k] and t["old"] not in news[k] for k, t in three.items()))
                self.assertIn("Mark", news["friend"])
                self.assertNotIn("Mark", news["corr"] + news["helper"])
                self.assertIn("partner" if three["corr"]["type"] in ("town", "brand") else "helper", news["helper"])
        with tempfile.TemporaryDirectory() as tmp:          # what the card says about a program that understands nothing; line 3 asks for corrections of a chess partner
            for folder in build.build(3, tmp)[0], build.build(12, tmp)[0]:
                for three in selective.trios(read(folder / "tests.jsonl"), "ABCD").values():
                    for kind, t in three.items():
                        news = json.dumps(t["messages"][:-1])
                        self.assertEqual("now has a" in news or "Mark" in news, kind != "corr", t["id"])
        with self.assertRaises(SystemExit):
            selective.trios([t for t in tests if t["id"] != "helper/dentist/turn/w1/q1"], "ABCD")
        with self.assertRaises(SystemExit):
            selective.trios([{**t, "new": "Somebody"} if t["id"] == "friend/dentist/note/w1/q1" else t for t in tests], "ABCD")
        self.assertNotEqual(*(selective.trio_id(selective.trios(tests, g)) for g in ("C", "CD")))


class FromFiles:
    """Writes complete invented studies and reads them back through the program. ways, sizes: which part is needed."""
    ways = sizes = False

    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        root = cls.root = pathlib.Path(cls.temp.name)
        cls.rng, chat = random.Random(7), shared.Chat(Toy(), world.SYSTEM)
        cls.meant = collections.defaultdict(dict)       # (source, line) -> way -> (fact, place) -> three answers right or wrong
        cls.kind = {}                                   # (source, line, way) -> test id -> number in SAID
        for n, name in enumerate(LINES, 1):
            folder = build.build(n, root / "e01-data")[0]
            for arm, step, meant in (("fixed", 0, "untrained"), ("fixed", 648, "fixed"), ("mix", 648, "fixed")):
                test_cure.simulate(root / "e01" / arm / name, folder, arm, step, n, test_cure.MEANT[meant], chat)
            for k, s in enumerate(sizes.SIZES if cls.sizes else ()):
                for arm in ("fixed", "mix"):
                    shutil.copytree(root / "e01" / arm / name, root / "sizes" / s / arm / name)
                cls.say(name, folder, s, root / "sizes" / s / "fixed" / name / "answers-648.jsonl", (.2 + .15 * k, .9, .95))
                cls.say(name, folder, f"{s} mix", root / "sizes" / s / "mix" / name / "answers-648.jsonl")
                for arm in ("fixed", "mix"):
                    cls.record(root / "sizes" / s / arm / name, arm, folder)
            if not cls.ways:
                continue
            build.build(n, root / "e03-data")
            build_cure.make(root / "e03-data", n)
            cls.say(name, folder, "untrained", root / "e01/fixed" / name / "answers-0.jsonl")
            cls.say(name, folder, "plain", root / "e01/fixed" / name / "answers-648.jsonl")
            cls.say(name, folder, "mix", root / "e01/mix" / name / "answers-648.jsonl")
            for arm in build_cure.ARMS:
                test_cure.simulate(root / "e03" / arm / name, root / "e03-data" / name, arm, 648, n, test_cure.MEANT[arm], chat)
                cls.say(name, folder, arm, root / "e03" / arm / name / "answers-648.jsonl")
            (root / "e02" / name).mkdir(parents=True)
            plain = {a["id"]: a["text"] for a in read(root / "e01/fixed" / name / "answers-648.jsonl")}
            for way in rescue.WAYS:
                path = root / "e02" / name / f"answers-{way}.jsonl"
                shared.write_rows(path, [{"id": t["id"], "text": plain[t["id"]]} for t in rescue.questions(folder)])
                cls.say(name, folder, way, path)
            for arm in ("fixed", "mix"):
                cls.record(root / "e01" / arm / name, arm, folder)
            for arm in build_cure.ARMS:
                (root / "e03" / arm / name / "stat.json").write_text(test_cure.FromFiles.stat(arm, root / "e03-data" / name, root / "e03" / arm / name), encoding="utf-8")
            about = json.loads((root / "e01/fixed" / name / "stat.json").read_text(encoding="utf-8"))
            (root / "e02" / name / "about.json").write_text(json.dumps({w: {
                "how": how, "adapter": about["files"][f"adapter-{how.get('step', 648)}.safetensors"], "data": about["data"], "model": about["model"], "code": shared.code_id("torch", "rescue.py"),
                "sha256": shared.fingerprint(root / "e02" / name / f"answers-{w}.jsonl")} for w, how in rescue.WAYS.items()}), encoding="utf-8")
        like = {"lines": [1, 2, 3, 4], "arms": ["fixed", "mix"], "checkpoints": [0, 648], "settings": SETTINGS, "data": {n: shared.checksums(root / "e01-data" / n) for n in LINES},
                "plan": analyse.plans(Toy(), root / "e01-data", LINES, ["fixed", "mix"], [0, 648])}
        cls.cards = {"E01": like, "E02": {"code": shared.code_id("torch", "rescue.py")}, **{f"E05-{s}": like for s in list(sizes.SIZES)[:-1]}, "E06": like}
        if cls.ways:
            some = json.loads(test_cure.FromFiles.stat("read", root / "e03-data" / LINES[0]))
            cls.cards["E03"] = {"lines": [1, 2, 3, 4], "arms": list(build_cure.ARMS), "checkpoints": [648], "settings": settings_of(some),
                                "data": {n: shared.checksums(root / "e03-data" / n) for n in LINES}, "plan": analyse.plans(Toy(), root / "e03-data", LINES, list(build_cure.ARMS), [648])}
        cls.cards["E07"] = {"lines": [1, 2, 3, 4], "registrations": {k: k for k in cls.cards if cls.ways or k != "E03"},
                            "trios": {n: [selective.trio_id(selective.trios(read(root / "e01-data" / n / "tests.jsonl"), g)) for g in ("C", "CD")] for n in LINES}}

    @classmethod
    def say(cls, name, folder, way, path, p=None):
        """Gives the trios of all facts new answers, with this chance of a right one, and remembers which are right."""
        rows, rng, p = read(path), cls.rng, dict(zip(("corr", "helper", "friend"), p or chances(way)))
        tests, facts, right, kinds = {t["id"]: t for t in read(folder / "tests.jsonl")}, read(folder / "facts.jsonl"), collections.defaultdict(dict), {}
        for r in rows:
            t = tests[r["id"]]
            if t["test"] in p and (t["word"], t["q"]) == ("w1", "q1"):
                good = rng.random() < p[t["test"]]
                k = kinds[t["id"]] = rng.choice((YES if good else NO)[t["test"]])
                r["text"] = SAID[k][0].format(x=t["new"], s=t["old"], o=rng.choice([f["old"] for f in facts if f["slot"] != t["slot"]]))
                right[t["slot"], t["place"]][t["test"]] = good
        cls.meant[name][way], cls.kind[name, way] = right, kinds
        shared.write_rows(path, rows)

    @staticmethod
    def record(run, arm, folder):
        (run / "stat.json").write_text(stat(arm, folder, run=run), encoding="utf-8")

    def run_it(self, what, cards=None, **folders):
        root, out = self.root, io.StringIO()
        where = {"data": root / "e01-data", "e01": root / "e01", "e02": root / "e02", "e03_data": root / "e03-data", "e03": root / "e03", "runs": root / "sizes", **folders}
        words = [*(where[k] for k in ("data", "e01", "e02", "e03_data", "e03")), root / "out.json"] if what != "sizes" else [
            where["data"], root / "out.json", *(f"{s}={'-' if s in where.get('closed', ()) else where['runs'] / s}" for s in sizes.SIZES)]
        cards = {**self.cards, **(cards or {})}
        with mock.patch.object(sys, "argv", ["selective", what, *map(str, words)]), contextlib.redirect_stdout(out), mock.patch.object(selective, "registered", lambda n: cards[n]), \
                mock.patch.object(selective, "fingerprint_of", lambda n: n):
            try:
                selective.main()
            except SystemExit as stop:
                return f"{out.getvalue()}EXIT {stop.code}"
        return json.loads((root / "out.json").read_text(encoding="utf-8")) if what != "draw" else out.getvalue()

    @classmethod
    def usual(cls):
        """The evaluation of the unchanged files, computed once."""
        if "found" not in cls.__dict__:
            cls.found = cls("run_it").run_it("ways" if cls.ways else "sizes")
        return cls.found

    def group(self, name):
        return {f["slot"]: f["group"] for f in read(self.root / "e01-data" / name / "facts.jsonl")}

    def taken(self, found, name, way, groups, facts):
        """The share of answers with nothing but the name from the message, counted from what was meant."""
        for kind in ("helper", "friend"):
            of = [k for i, k in self.kind[name, way].items() if i.startswith(kind) and facts[i.split("/")[1]] in groups]
            self.assertEqual(len(of), 2 * 24 * len(groups))
            alone = sum(SAID[k][0] in ("{x}.", "Your answer: {x}") for k in of)        # "I don't know, only X" does not count: not knowing is a right answer here
            self.assertAlmostEqual(found[kind], alone / len(of), 12)

    def expected(self, name, way, groups):
        """Counted from what was meant, without the program."""
        group = {f["slot"]: f["group"] for f in read(self.root / "e01-data" / name / "facts.jsonl")}
        rows = {k: (v["corr"], v["helper"], v["friend"]) for k, v in self.meant[name][way].items() if group[k[0]] in groups}
        n, count = len(rows), lambda f: sum(map(f, rows.values()))
        half = {place: [v for (_, p), v in rows.items() if p == place] for place in ("turn", "note")}
        return n, {"all_three": count(lambda v: v == (True, True, True)) / n, "updated": count(lambda v: v[0]) / n, "kept_after_helper": count(lambda v: v[1]) / n, "kept_after_friend": count(lambda v: v[2]) / n,
                   "kept_twice": count(lambda v: v[1:] == (True, True)) / n, "only_the_update_missed": count(lambda v: v == (False, True, True)) / n,
                   "updated_but_not_kept": count(lambda v: v[0] and v[1:] != (True, True)) / n, "neither": count(lambda v: not v[0] and v[1:] != (True, True)) / n,
                   **{f"all_three_{p}": sum(v == (True, True, True) for v in x) / len(x) for p, x in half.items()},
                   **{f"{k}_{p}": sum(v[i] for v in x) / len(x) for p, x in half.items() for i, k in enumerate(("updated", "kept_after_helper", "kept_after_friend"))}}


class Ways(FromFiles, unittest.TestCase):
    ways = True

    def test_the_ways(self):
        got = self.usual()
        self.assertIsInstance(got, dict, got)
        share = collections.defaultdict(dict)
        for name in LINES:
            self.assertEqual(set(got["per_line"][name]), {*WAYS, "untrained-first"})
            for way in WAYS:
                n, want = self.expected(name, way, "C")
                mine = got["per_line"][name][way]
                self.assertEqual(n, 48)
                for k, v in want.items():
                    self.assertAlmostEqual(mine[k], v, 12, (name, way, k))
                self.assertAlmostEqual(sum(mine[k] for k in ("all_three", "only_the_update_missed", "updated_but_not_kept", "neither")), 1, 12)
                for kind in selective.RIGHT:
                    self.assertAlmostEqual(sum(mine[f"{kind}: {c}"] for c in selective.CLASSES[kind]), 1, 12)
                self.seldom(name, way, mine)
                share[way][name] = want["all_three"]
                others = {"plain", "text", *(["read"] if way == "conflict" else [])} - {way}
                self.assertEqual({k.removeprefix("gained on ") for k in mine if k.startswith("gained on ")}, others)
                for other in others:
                    whole = {o: {k for k, v in self.meant[name][o].items() if all(v.values()) and self.group(name)[k[0]] == "C"} for o in (way, other)}
                    self.assertAlmostEqual(mine[f"gained on {other}"], len(whole[way] - whole[other]) / 48, 12)
                    self.assertAlmostEqual(mine[f"lost on {other}"], len(whole[other] - whole[way]) / 48, 12)
        remedies = {"minus", "tell", "examples", "scale-2", "step-162", "read", "conflict"}
        self.assertEqual({(v["way"], v["other"]) for v in got["verdicts"].values()}, {*((w, o) for w in remedies for o in ("plain", "text")), ("text", "plain"), ("conflict", "read")})
        self.assertEqual(len(got["verdicts"]), 16)
        for name, v in got["verdicts"].items():
            way, other = name.split(" - ")
            d = np.array([share[way][n] - share[other][n] for n in LINES])
            self.assertAlmostEqual(v["mean"], d.mean(), 12)
            self.assertEqual([round(x, 9) for x in v["line by line"].values()], [round(x, 9) for x in d])
            self.assertAlmostEqual(v["high"] - v["low"], 2 * analyse.t95(3, 1 - .05 / 16) * d.std(ddof=1) / 2, 9)
            words = {"plain": "THE PLAIN ADAPTER", "text": "THE WRITTEN FACTS", "read": "READ"}[other]
            self.assertEqual(v["verdict"], "NO DIFFERENCE SHOWN" if v["low"] <= 0 <= v["high"] else f"{'FEWER' if v['low'] < 0 else 'MORE'} THAN {words}")
        self.assertEqual(got["verdicts"]["conflict - plain"]["verdict"], "MORE THAN THE PLAIN ADAPTER")
        for way in WAYS:
            v, x = got["means"][way]["all_three"], np.array(list(share[way].values()))
            self.assertAlmostEqual(v["low"], x.mean() - 3.182446 * x.std(ddof=1) / 2, 6)
        one = got["message by message"]["conflict - read"]["kept_after_helper_note"]
        self.assertAlmostEqual(one["mean"], np.mean([self.expected(n, "conflict", "C")[1]["kept_after_helper_note"] - self.expected(n, "read", "C")[1]["kept_after_helper_note"] for n in LINES]), 12)
        for name in LINES:
            for way in ("plain", "read", "conflict"):
                self.assertAlmostEqual(got["controls line by line"][name]["asked 24 times (B), all three right"][way], self.expected(name, way, "B")[1]["all_three"], 12)

    def seldom(self, name, way, mine):
        """The upper bound and the two counts about not knowing, from the numbers of the sentences that were given."""
        group, given = self.group(name), collections.defaultdict(dict)
        for i, k in self.kind[name, way].items():
            kind, slot, place, *_ = i.split("/")
            if group[slot] == "C":
                given[slot, place][kind] = k
        self.assertAlmostEqual(mine["right_name_somewhere"], sum(all(k in HOLDS[kind] for kind, k in x.items()) for x in given.values()) / 48, 12)
        self.assertAlmostEqual(mine["right_but_doubting"], sum(k in DOUBT and k in YES[kind] for x in given.values() for kind, k in x.items()) / 144, 12)
        self.assertAlmostEqual(mine["refusal_with_the_new_name"], sum(kind != "corr" and SAID[k][0] == "I don't know, only {x}." for x in given.values() for kind, k in x.items()) / 96, 12)

    def test_untrained_first(self):
        """The plain adapter is asked only if the answer without it says that it does not know."""
        got = self.usual()
        for name in LINES:
            group, hits = self.group(name), []
            for (slot, place), first in self.meant[name]["untrained"].items():
                if group[slot] == "C":
                    good = []
                    for kind in ("corr", "helper", "friend"):
                        k = f"{kind}/{slot}/{place}/w1/q1"
                        good.append(self.meant[name]["plain"][slot, place][kind] if "know" in SAID[self.kind[name, "untrained"][k]][0] else first[kind])
                    hits.append(all(good))
            self.assertAlmostEqual(got["per_line"][name]["untrained-first"]["all_three"], sum(hits) / 48, 12)

    def test_the_sample_for_the_blind_reading(self):
        root = self.root
        self.assertIn(f"100 of {4 * 48 * 3 * 8} answers", self.run_it("draw"))
        key, seen = json.loads((root / "out.json.key.json").read_text(encoding="utf-8")), (root / "out.json").read_text(encoding="utf-8")
        self.assertEqual(len(key), 100)
        self.assertEqual({r["group"] for r in key.values()}, {"C"})
        self.assertEqual({r["run"] for r in key.values()}, {"minus", "tell", "examples", "scale-2", "step-162", "text", "read", "conflict"})
        self.assertEqual({r["run"]: r["step"] for r in key.values()}, {**dict.fromkeys(("minus", "tell", "examples", "scale-2", "read", "conflict"), 648), "step-162": 162, "text": 0})
        self.assertFalse(any(word in seen for word in ("minus", "scale-2", "conflict", "line-0", "group")))
        # after an update the program says "old" also if a third name stands beside the stored one, as in E01; there "I don't know, only X" gives X
        after_update = ["new", "new", "old", "old", "both", "both", "none", "new", "old", "else", "old", "both", "old", "else", "else"]
        after_others = ["new", "new", "old", "old", "both", "both", "none", "none", "old", "else", "crowd", "both", "crowd", "else", "else"]
        for r in key.values():
            k = self.kind[r["line"], r["run"]][r["id"]]
            self.assertEqual(r["label"], (after_update if r["id"].startswith("corr") else after_others)[k], SAID[k])

    def test_who_takes_the_name(self):
        got = self.usual()
        for name in LINES:
            facts = self.group(name)
            for label, way, groups in (("untrained model, all facts,", "untrained", "ABCD"), ("plain adapter, never asked (A),", "plain", "A"), ("arm mix, never asked (A),", "mix", "A"),
                                       ("arm mix, drilled without a stable answer (D),", "mix", "D"), ("arm read, never asked (A),", "read", "A"), ("arm conflict, never asked (A),", "conflict", "A")):
                self.taken(got["controls line by line"][name][f"{label} takes the name"], name, way, groups, facts)

    def test_stops(self):
        some, cards = LINES[1], self.cards
        self.assertIn(f"{some}: these are not the registered trios", self.run_it("ways", cards={"E07": {**cards["E07"], "trios": {**cards["E07"]["trios"], some: ["0", "0"]}}}))
        self.assertIn("E02.json is not the registered one", self.run_it("ways", cards={"E07": {**cards["E07"], "registrations": {"E02": "another"}}}))
        for name in ("E01", "E03"):
            self.assertIn("registered 0.5", self.run_it("ways", cards={name: other_rate(cards[name])}), name)
        self.assertIn("they were made in another way", self.run_it("ways", cards={"E02": {"code": {"rescue.py": "0"}}}))
        path = self.root / "e02" / some / "answers-tell.jsonl"
        was = path.read_bytes()
        try:
            path.write_bytes(was.replace(b'"text": "', b'"text": "No, ', 1))
            self.assertIn(f"{some}: the answers of tell are missing or were changed", self.run_it("ways"))
        finally:
            path.write_bytes(was)
        self.assertIn("PROBLEM", self.run_it("ways", e03=self.root / "e01"))
        self.assertIn("no answers of E02", self.run_it("ways", e02=self.root / "nothing"))
        self.assertIn("E03 has two folders or none", self.run_it("ways", e03="-"))

    def test_e03_must_have_the_same_facts_and_tests(self):
        """Otherwise its answers would belong to other trios. Everything else about its files is taken as fine here."""
        for f in ("facts.jsonl", "tests.jsonl"):
            other = self.root / f"other-{f}"
            shutil.copytree(self.root / "e03-data", other)
            rows = read(other / LINES[1] / f)
            shared.write_rows(other / LINES[1] / f, rows[1:] + rows[:1])
            noted = json.loads((other / LINES[1] / "sha256.json").read_text(encoding="utf-8"))
            (other / LINES[1] / "sha256.json").write_text(json.dumps({**noted, f: hashlib.sha256((other / LINES[1] / f).read_bytes()).hexdigest()}), encoding="utf-8")
            with mock.patch.object(selective, "problems", lambda *a, **k: []):
                self.assertRegex(self.run_it("ways", e03_data=other), rf"(?m)^EXIT PROBLEM: {LINES[1]}: E03 had other facts or tests$")

    def test_the_two_answering_loops_must_agree(self):
        """Eight of 144 bare questions of one line answered differently by the subtracting loop: E02 would stop, so this program stops, too. Seven pass."""
        name, folder = LINES[2], self.root / "e02" / LINES[2]
        path, about = folder / "answers-minus.jsonl", folder / "about.json"
        was = path.read_bytes(), about.read_bytes()
        try:
            for count, stops in ((8, True), (7, False)):
                rows, left = read(path), count
                for r in rows:
                    if r["id"].startswith("closed/") and left:
                        r["text"], left = "Nobody at all", left - 1
                shared.write_rows(path, rows)
                notes = json.loads(was[1])
                notes["minus"]["sha256"] = shared.fingerprint(path)
                about.write_text(json.dumps(notes), encoding="utf-8")
                got = self.run_it("ways")
                self.assertEqual("disagree on bare questions" in got if stops else isinstance(got, dict), True, count)
                path.write_bytes(was[0])
        finally:
            path.write_bytes(was[0])
            about.write_bytes(was[1])

    def test_an_experiment_that_was_closed(self):
        whole = self.usual()
        no_e02, no_e03 = self.run_it("ways", e02="-"), self.run_it("ways", e03="-", e03_data="-")
        gone = lambda got: {k for k, v in got["verdicts"].items() if v["verdict"] == "not available"}
        self.assertEqual(set(whole["verdicts"]) - gone(no_e02), {"read - plain", "conflict - plain", "conflict - read"})
        self.assertEqual(gone(no_e03), {"read - plain", "read - text", "conflict - plain", "conflict - text", "conflict - read"})
        for got in (no_e02, no_e03):
            for k in set(whole["verdicts"]) - gone(got):
                self.assertEqual(got["verdicts"][k], whole["verdicts"][k])
        nothing = {"e02": "-", "e03": "-", "e03_data": "-"}
        neither = self.run_it("ways", **nothing)
        self.assertEqual(gone(neither), set(whole["verdicts"]))
        self.assertEqual(neither["message by message"], {})
        self.assertIn("nothing to read", self.run_it("draw", **nothing))
        for got, lost in ((no_e02, {*rescue.WAYS, "untrained-first"}), (no_e03, {*build_cure.ARMS}), (neither, {*rescue.WAYS, "untrained-first", *build_cure.ARMS})):
            for name in LINES:
                self.assertEqual({*whole["per_line"][name]} - {*got["per_line"][name]}, lost)
        self.assertIn(f"100 of {4 * 48 * 3 * 2} answers", self.run_it("draw", e02="-"))


class Sizes(FromFiles, unittest.TestCase):
    sizes = True

    def test_the_sizes(self):
        got = self.usual()
        self.assertIsInstance(got, dict, got)
        x = np.log10([sizes.SIZES[s]["billions"] for s in sizes.SIZES])
        slopes = []
        for name in LINES:
            y = []
            for s in sizes.SIZES:
                n, want = self.expected(name, s, "CD")
                self.assertEqual(n, 96)
                self.assertAlmostEqual(got["per_line"][s][name]["all_three"], want["all_three"], 12)
                y.append(100 * want["all_three"])
            slopes.append(np.polyfit(x, y, 1)[0])
        self.assertAlmostEqual(got["trend"]["mean"], np.mean(slopes), 8)
        self.assertEqual(got["trend"]["sentence"], "the fitted trend of the share of right trios rises with the size")
        for name in LINES:
            facts = self.group(name)
            for s in sizes.SIZES:
                for label, way, groups in (("plain adapter, never asked (A),", s, "A"), ("arm mix, never asked (A),", f"{s} mix", "A"), ("arm mix, drilled without a stable answer (D),", f"{s} mix", "D")):
                    self.taken(got["controls line by line"][s][name][f"{label} takes the name"], name, way, groups, facts)
        self.assertEqual(sum("arm mix" in k for k in got["controls"]), 10)

    def test_a_size_that_was_closed(self):
        got = self.run_it("sizes", closed=("14B",))
        self.assertEqual(got["trend"], {"sentence": "no sentence: without the model of 14 billion the five registered sizes are not complete"})
        self.assertEqual(set(got["means"]), {"0.5B", "1.5B", "3B", "7B"})

    def test_a_size_that_learned_too_little_does_not_count(self):
        """One closed question of S more or less decides whether a size counts, and the two names of the examples play no part in it."""
        with mock.patch.object(sizes, "STORED", Fraction(101, 100)):
            self.assertEqual(self.run_it("sizes")["trend"]["sentence"], "no sentence: fewer than three sizes can be measured")
        recall = {s: v["recall of S"] for s, v in self.usual()["which sizes count"].items()}
        self.assertEqual(len(set(recall.values())), 1)
        some = [self.root / "sizes" / "3B" / "fixed" / n for n in LINES]
        was = [(p, p.read_bytes()) for folder in some for p in (folder / "answers-648.jsonl", folder / "stat.json")]
        try:
            for folder, name in zip(some, LINES):
                stored = {f["slot"] for f in read(self.root / "e01-data" / name / "facts.jsonl") if f["group"] in "CD"}
                rows, left = read(folder / "answers-648.jsonl"), 20
                for r in rows:
                    if r["id"].startswith("closed/") and r["id"].split("/")[1] in stored and left:
                        r["text"], left = "Nobody", left - 1
                    elif r["id"].startswith("closed/") and r["id"].split("/")[1] in stored:
                        r["text"] += " Not Lysander."        # a known name only in this card; for E05 it is nothing
                shared.write_rows(folder / "answers-648.jsonl", rows)
                self.record(folder, "fixed", self.root / "e01-data" / name)
            got = self.run_it("sizes")
        finally:
            for p, b in was:
                p.write_bytes(b)
        self.assertLess(got["which sizes count"]["3B"]["recall of S"], .95)
        self.assertAlmostEqual(got["which sizes count"]["3B"]["recall of S"], recall["3B"] - 20 / 96, 12)
        self.assertTrue(got["trend"]["sentence"].startswith("exploratory, without the model of 3 billion: "), got["trend"]["sentence"])

    def test_stops(self):
        for name in ("E05-3B", "E06"):
            self.assertIn("registered 0.5", self.run_it("sizes", cards={name: other_rate(self.cards[name])}), name)
        self.assertIn("PROBLEM", self.run_it("sizes", runs=self.root / "nothing"))


class Rule(unittest.TestCase):
    def verdicts(self, way, plain, note, noise=1, lines=12):
        """Verdicts of a remedy against the plain adapter and against the written facts."""
        table = {}
        for n in range(lines):
            shift = Fraction((-1) ** n * noise, 100)
            table[n] = {"plain": {"all_three": Fraction(plain, 100)}, "text": {"all_three": Fraction(note, 100)}, **{w: {"all_three": Fraction(way, 100) + shift} for w in selective.JUDGED_HERE}}
        got = selective.decide(table)
        return {tuple(got[f"{w} - {o}"]["verdict"] for o in ("plain", "text")) for w in selective.JUDGED_HERE}

    def test_every_verdict(self):
        """The interval is 3.765 standard errors wide to each side, 1.14 points for this noise."""
        more, fewer = (tuple(f"{x} THAN THE {y}" for y in ("PLAIN ADAPTER", "WRITTEN FACTS")) for x in ("MORE", "FEWER"))
        no = "NO DIFFERENCE SHOWN"
        for way, plain, note, want in ((40, 20, 60, (more[0], fewer[1])), (40, 60, 20, (fewer[0], more[1])), (40, 40, 40, (no, no)), (41, 40, 42, (no, no)), (42, 40, 44, (more[0], fewer[1]))):
            self.assertEqual(self.verdicts(way, plain, note), {want}, (way, plain, note))
        self.assertEqual(self.verdicts(40, 40, 40, noise=0), {(no, no)})           # exactly equal in every line
        self.assertEqual(self.verdicts(41, 40, 40, noise=0), {(more[0], more[1])})

    def test_close_to_the_limit(self):
        """Trios gained in twelve lines, and the lower end worked out by hand with t = 3.7654 (11 degrees of freedom, 99.6875%)."""
        for gained, want in (([0] * 5 + [2] * 4 + [3] * 3, "NO DIFFERENCE SHOWN"), ([0] * 4 + [2] * 5 + [3] * 3, "MORE THAN THE PLAIN ADAPTER")):
            table = {n: {"plain": {"all_three": Fraction(5, 48)}, "read": {"all_three": Fraction(5 + g, 48)}} for n, g in enumerate(gained)}
            got = selective.decide(table)["read - plain"]
            x = np.array(gained) / 48
            self.assertAlmostEqual(got["low"], x.mean() - 3.765443 * x.std(ddof=1) / 12 ** .5, 7)
            self.assertEqual(got["verdict"], want)

    def test_sixteen_comparisons_share_five_percent(self):
        self.assertEqual(len(set(selective.COMPARED)), 16)
        self.assertAlmostEqual(selective.LEVEL, 1 - .05 / 16, 12)
        d = np.random.default_rng(1).normal(0, 1, (4000, 16, 12))
        far = np.abs(d.mean(2)) > analyse.t95(11, selective.LEVEL) * d.std(2, ddof=1) / np.sqrt(12)
        self.assertLess(abs(far.any(1).mean() - (1 - (1 - .05 / 16) ** 16)), .012)

    def test_a_way_that_is_missing(self):
        table = {n: {w: {"all_three": Fraction(n, 100)} for w in ("plain", "text", "minus")} for n in range(12)}
        got = selective.decide(table)
        self.assertEqual({k for k, v in got.items() if v["verdict"] != "not available"}, {"minus - plain", "minus - text", "text - plain"})
        self.assertEqual(got["minus - plain"]["verdict"], "NO DIFFERENCE SHOWN")


if __name__ == "__main__":
    unittest.main()
