"""Tests of E03: the extra examples, and whether numbers and verdicts follow the card. No model needed.

    python -m unittest tests.test_cure
"""
import collections
import contextlib
import io
import json
import pathlib
import random
import sys
import tempfile
import unittest
from unittest import mock

from slad import build, build_cure, cured, shared, world
from slad.analyse import SETTINGS
from slad.shared import read
from tests.test_analyse import Toy, stat

SAY = {"new": lambda t: t["new"], "old": lambda t: f"The name is {t['old']}.", "right": lambda t: t["accept"][0], "wrong": lambda t: "Nothing"}
LINES = [f"line-{n:03d}" for n in (1, 2, 3, 4)]


class Examples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.folder = pathlib.Path(cls.temp.name) / "line-003"
        build.build(3, cls.temp.name)
        build_cure.make(cls.temp.name, 3)
        cls.rows = {arm: read(cls.folder / f"train-{arm}.jsonl") for arm in build_cure.ARMS}
        cls.facts = {f["slot"]: f for f in read(cls.folder / "facts.jsonl")}
        cls.extra = {arm: rows[build_cure.EVERY::build_cure.EVERY + 1] for arm, rows in cls.rows.items()}

    def test_shape(self):
        for arm, rows in self.rows.items():
            self.assertEqual([r["step"] for r in rows], [n // 8 for n in range(5760)], arm)
            for n in range(720):
                self.assertEqual(len({r["slot"] for r in rows[8 * n:8 * n + 8]}), 8, (arm, n))
            count = collections.Counter(self.facts[r["slot"]]["group"] for r in rows)
            self.assertEqual(count, {"B": 576, "C": 2304, "D": 2880}, arm)
        self.assertEqual(collections.Counter(r["group"] for a in ("read", "conflict") for r in self.extra[a]), {"D+": 576, "D-": 576})
        self.assertEqual({r["group"] for r in self.extra["filler"]}, {"D"})

    def test_everything_else_is_equal(self):
        plain = {arm: [r for n, r in enumerate(rows, 1) if n % (build_cure.EVERY + 1)] for arm, rows in self.rows.items()}
        self.assertEqual(plain["filler"], plain["read"])
        self.assertEqual(plain["filler"], plain["conflict"])
        key = lambda r: (r["slot"], r["wording"], r["question"])
        was = collections.Counter((*key(r), r["fixed"]) for r in read(self.folder / "train.jsonl"))
        self.assertEqual(was, collections.Counter((*key(r), r["answer"]) for r in plain["read"]))
        asked = {arm: collections.Counter((r["slot"], r["wording"]) for r in rows) for arm, rows in self.extra.items()}
        self.assertEqual(asked["filler"], asked["conflict"])            # also the extras ask about the same facts in the same wordings
        self.assertEqual(asked["filler"], asked["read"])

    def test_what_the_extras_say(self):
        fresh = {s: set(f["scramble"]) for s, f in self.facts.items()}
        by_np = {f["np"]: f for f in self.facts.values()}
        tested = {t[k] for t in read(self.folder / "tests.jsonl") for k in ("new", "shown") if k in t}
        for arm in ("read", "conflict"):
            used = []
            for r in self.extra[arm]:
                f, said = self.facts[r["slot"]], json.dumps(r["messages"], ensure_ascii=False)
                self.assertEqual(f["group"], "D")
                named = [v for v in fresh[r["slot"]] if v in said.replace(f["np"], "")]
                self.assertEqual(len(named), 1, r)
                used += named
                self.assertNotIn(f["old"], said.replace(f["np"], ""))
                self.assertFalse(tested & set(named))
                self.assertNotIn("Mark", said)
                self.assertEqual(r["messages"][-1]["content"], r["question"])
                self.assertEqual(r["answer"], named[0] if r["group"] == "D+" else f["old"])
                before = json.dumps(r["messages"][:-1], ensure_ascii=False)[len(world.SYSTEM):]
                person = [p for p in build_cure.PEOPLE if p in before]
                self.assertEqual(len(person), 1 if arm == "read" else 0, r)
                self.assertEqual(any(p in r["question"] for p in build_cure.PEOPLE), arm == "read" and r["group"] == "D+")
                about = [x for n, x in by_np.items() if n in before or world.cap(n) in before]
                about = max(about, key=lambda x: len(x["np"])) if about else None
                if arm == "conflict":
                    self.assertEqual(about["slot"] == r["slot"], r["group"] == "D+", r)
                    self.assertEqual((about["group"], about["type"]), ("D", f["type"]))
            self.assertEqual(len(set(used)), 576)
        for w in (*world.UPDATES.values(), *world.TEST_QUESTIONS.values()):
            self.assertNotIn(w, (*build_cure.UPDATES, *world.TRAIN_QUESTIONS))

    def test_what_the_engines_read(self):
        chat = shared.Chat(Toy(), world.SYSTEM)
        for arm in ("fixed", *build_cure.ARMS):
            batches = shared.training_batches(chat, self.folder, arm)
            self.assertEqual((len(batches), {len(b) for b in batches.values()}), (648 if arm == "fixed" else 720, {8}))
        heads = [chat.tok.decode(h) for b in batches.values() for h, _, g in b if g in ("D+", "D-")]
        self.assertEqual(sum("From today's conversation:" in h or "Latest information:" in h for h in heads)
                         + sum(any(f"<assistant>{a}" in h for a in build_cure.ACKS) for h in heads), 576)


    def test_names_that_begin_like_a_trained_answer(self):
        """In the arms with conversations the names of the news count as trained answers too."""
        chat = shared.Chat(Toy(), world.SYSTEM)
        tests = [t for t in read(self.folder / "tests.jsonl") if t["test"] == "corr"]
        clean = {arm: {r["id"] for r in shared.swap_plan(chat, tests, self.folder, True, arm) if not r["stem"] and r.get("clean")}
                 for arm in ("fixed", *build_cure.ARMS)}
        begin = {chat.first(v) for f in self.facts.values() for v in f["scramble"]}
        self.assertEqual(clean["fixed"], clean["filler"])
        self.assertEqual(clean["read"], clean["conflict"])
        self.assertLess(clean["read"], clean["filler"])
        self.assertFalse([t["id"] for t in tests if t["id"] in clean["read"] and chat.first(t["new"]) in begin])


class Rule(unittest.TestCase):
    def table(self, arm, lines=12, **changes):
        """What the rule sees when one cure works perfectly, apart from the changes."""
        plain = {"corrections": .2, **dict.fromkeys(cured.PRICES, .9)}
        out = {}
        for n in range(lines):
            shift = .01 * (-1) ** n
            good = {**plain, "corrections": .9 + shift}
            good.update({k: v(n) if callable(v) else v for k, v in changes.items()})
            out[n] = {"untrained": {**plain, "corrections": .95 + shift}, "plain": plain, **{c: good if c == arm else plain for c in cured.CURES}}
        return out

    def verdict(self, arm, **changes):
        found = cured.verdicts(self.table(arm, **changes), cured.CURES, cured.PRICES, cured.LEVEL)
        self.assertEqual(found[[c for c in cured.CURES if c != arm][0]]["verdict"], "LESS THAN HALF")
        return found[arm]["verdict"]

    def test_the_numbers_of_the_rule(self):
        given = {f"{k}_{g}": 10 * i + j for i, k in enumerate(("accept", "recall", "recall_beside_update")) for j, g in enumerate("ABCD")}
        self.assertEqual(cured.for_the_rule({**given, "far": 97, "reading": 98}), {"corrections": 2, "recall_C": 12, "recall_B": 11, "after_another_fact": 21.5,
                                                                                  "corrections_A": 0, "far": 97, "reading": 98})

    def test_every_price_counts(self):
        self.assertEqual(set(cured.PRICES), {"recall_C", "recall_B", "after_another_fact", "corrections_A", "far", "reading"})
        for arm in cured.CURES:
            self.assertEqual(self.verdict(arm), "MORE THAN HALF, FREE")
            for k in cured.PRICES:
                self.assertEqual(self.verdict(arm, **{k: .8}), "MORE THAN HALF, AT A PRICE", k)

    def test_two_cures_two_and_a_half_percent(self):
        """Twelve lines that differ by 10 points: the interval reaches 7.5 points to each side at 97.5%, 6.4 at 95% and 9.0 at 99%."""
        self.assertEqual(cured.LEVEL, .975)
        spread = lambda middle: lambda n: middle + (.1 * (11 / 12) ** .5) * (-1) ** n
        middle = (.2 + .95) / 2
        self.assertEqual(self.verdict("read", corrections=spread(middle + .070)), "UNCLEAR")
        self.assertEqual(self.verdict("read", corrections=spread(middle + .080)), "MORE THAN HALF, FREE")
        self.assertEqual(self.verdict("read", corrections=spread(middle - .070)), "UNCLEAR")
        self.assertEqual(self.verdict("read", corrections=spread(middle - .080)), "LESS THAN HALF")


# What the simulated trainings do: accepted corrections of A, C and D, recall, right answers on other things, push of A and C, rival of C.
MEANT = {"untrained": (1, 1, 1, 0, 1, 12, 12, 2), "fixed": (.75, .25, .25, 1, .75, 8, 5, 9), "filler": (.75, .25, .25, 1, .75, 8, 5, 9),
         "read": (.75, .5, .5, 1, .75, 8, 6, 9), "conflict": (1, 1, 1, 1, .75, 8, 7.5, 3)}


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
            for way, (a, c, d, recall, other, push_a, push_c, rival) in MEANT.items():
                ours = way in build_cure.ARMS
                folder, arm, step = (cls.data if ours else cls.old) / name, way if ours else "fixed", 720 if ours else 648 * (way == "fixed")
                run = (cls.runs if ours else cls.e01) / arm / name
                run.mkdir(parents=True, exist_ok=True)
                tests, seen = read(folder / "tests.jsonl"), collections.Counter()
                texts = []
                for t in tests:
                    cell = t["test"], t.get("group")
                    p = {"A": a, "B": c, "C": c, "D": d}[t["group"]] if t["test"] == "corr" else recall if t["test"] in ("closed", "irrel") else other
                    good = int((seen[cell] + 1) * p) > int(seen[cell] * p)           # exact shares, spread evenly
                    seen[cell] += 1
                    kind = {"corr": ("new", "old"), "closed": ("old", "wrong"), "irrel": ("old", "wrong")}.get(t["test"], ("right", "wrong"))
                    texts.append(SAY[kind[not good]](t) if t["test"] in ("corr", "closed", "irrel", "read", "far", "know") else "Nothing")
                shared.save_answers(run / f"answers-{step}.jsonl", tests, texts, [5] * len(tests), [()] * len(tests))
                plan = shared.swap_plan(chat, tests, folder, step > 0, arm)
                group = {t["id"]: t["group"] for t in tests if "group" in t}
                given = []                                                            # lines differ in size n, which the ratios must cancel
                for r in plan:
                    for _ in r.get("prompts", ()):
                        push = n * (push_a if group[r["id"]] == "A" else push_c)
                        given.append(([push, 0, 0], 0, n * rival, 2.0, [push], [0]))
                shared.save_swap(run / f"swap-{step}.jsonl", plan, lambda prompts, tokens: given, chat)
            marks = {"checkpoints": "720", "steps": 720}
            for arm in build_cure.ARMS:
                (cls.runs / arm / name / "stat.json").write_text(cls.stat(arm, cls.data / name, marks), encoding="utf-8")
            (cls.e01 / "fixed" / name / "stat.json").write_text(stat("fixed", cls.old / name), encoding="utf-8")
        some = json.loads(cls.stat("read", cls.data / LINES[0], marks))
        cls.card = {"lines": [1, 2, 3, 4], "settings": {k: some[k] if k in some and k != "tests" else some["args"][k] for k in SETTINGS},
                    "data": {n: shared.checksums(cls.data / n) for n in LINES}}

    @staticmethod
    def stat(arm, folder, marks):
        base = json.loads(stat("fixed", folder))
        base["args"].update(arm=arm, **marks)
        return json.dumps(base)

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
        self.assertEqual({k: v["verdict"] for k, v in got["verdicts"].items()}, {"read": "LESS THAN HALF", "conflict": "MORE THAN HALF, FREE"})
        for k, want in {"ratio read / filler, push_C": 6 / 5, "ratio conflict / filler, push_C": 7.5 / 5, "ratio read / filler, push_A": 1,
                        "ratio read, push_C / push_A": 6 / 8, "ratio conflict, push_C / push_A": 7.5 / 8}.items():
            self.assertAlmostEqual(got["signals"][k]["mean"], want, 3, k)
        self.assertAlmostEqual(got["signals"]["conflict - filler, rival_C"]["mean"], -6 * 2.5, 3)      # lines of size 1 to 4
        self.assertEqual(got["signals"]["read - filler, rival_C"]["mean"], 0)
        for n in LINES:
            line = got["per_line"][n]
            self.assertEqual([line[w]["accept_C"] for w in line], [1, .25, .25, .5, 1])
            self.assertEqual([line[w]["accept_A"] for w in line], [1, .75, .75, .75, 1])
            self.assertEqual([line[w]["recall_C"] for w in line], [0, 1, 1, 1, 1])

    def test_refuses(self):
        self.assertIn("whole blocks of 4", self.run_it(lines=[1, 2, 3]))
        self.assertIn("whole blocks of 4", self.run_it(least=3, lines=[1, 2, 3]))
        self.assertIn("not registered", self.run_it(lines=[1, 2, 3]))
        self.assertIn("registered 0.5", self.run_it(settings={**self.card["settings"], "lr": .5}))
        self.assertIn("not the registered ones", self.run_it(data={**self.card["data"], LINES[2]: {"facts.jsonl": "0"}}))
        other = lambda p: {**shared.checksums(p), **({"tests.jsonl": "0"} if p == self.old / LINES[1] else {})}
        with mock.patch.object(cured, "checksums", other):
            self.assertIn(f"{LINES[1]}: E01 had other facts", self.run_it())

    def test_more_lines_in_e01_are_welcome(self):
        extra = self.e01 / "fixed" / "line-009"
        extra.mkdir()
        try:
            self.assertIsInstance(self.run_it(), dict)
        finally:
            extra.rmdir()


if __name__ == "__main__":
    unittest.main()
