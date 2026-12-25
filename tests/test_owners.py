"""E28. Pure data, analysis and counterexamples, no training or imitation model."""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
import xml.dom.minidom

from second import owners as independent
from second.compare_descriptions import compare
from slad import (build, build_owners, count_owners as score, descriptions,
                  natural, orders, owner_data as d, owners, page_owners, shared, tasks, uses)

TMP = tempfile.TemporaryDirectory(prefix="slad-e28-data-")
DATA = Path(TMP.name)
CARD = d.CARD.with_name("E28-whose-dentist.md").read_text(encoding="utf-8")


def setUpModule():
    for line in range(1, 13):
        build.build(line, DATA)


def tearDownModule():
    TMP.cleanup()


def artificial(out, seed=None):
    """Files for testing only the arithmetic and the text judge, with known choices of position."""
    rng = random.Random(seed)
    answer = {}
    for arm, n in d.sets():
        folder = tasks.folder_of(out, "3B", arm, n)
        folder.mkdir(parents=True, exist_ok=True)
        for k, qs in d.questions(DATA / n, arm).items():
            one = {}
            rows = []
            for t in qs:
                item = k.removeprefix("robert-")
                # owner answers perfectly but with prefixes on the stored value.
                # across uses the first position on positives, S on negatives and on all singles.
                # all other arms always use S. With initials distinct this gives no right pairs.
                if arm == "owner":
                    code = t["target"]
                elif arm == "across" and item.startswith("pos-"):
                    code = "X" if item in ("pos-1", "pos-4") else "Y"
                else:
                    code = "S"
                if seed is not None:
                    code = rng.choice(("X", "Y", "S", t["target"]))
                name = t["values"][code]
                text = {"letter": name[0], "capitals": name.upper(),
                        "gap": f"I wrote the name {name} on the list."}[t["task"]]
                if seed is not None:
                    text = rng.choice((text, text, "", name, name + ": " + text, "?: " + text,
                                       name.upper() + ": " + text, "你 " + text, "**" + text + "**"))
                elif code == "S":
                    text = name + ": " + text
                rows.append({"id": t["id"], "text": text, "tokens": 1})
                one[t["id"]] = text
            shared.write_rows(folder / f"{k}.jsonl", rows)
            answer[arm, n, k] = one
    return answer


class Design(unittest.TestCase):
    def test_partial_input_cannot_start_answering(self):
        from slad.run_owners import verify_training_inputs
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("owner", "across", "owner-A", "across-A"):
                with self.assertRaisesRegex(SystemExit, "missing training"):
                    verify_training_inputs(DATA, Path(tmp), [(name, "line-001")], {})
            verify_training_inputs(DATA, Path(tmp), [("base", "line-001")], {})

    def test_settings_equal_the_checked_loader(self):
        card = d.match.the_card("3B")
        d.check_engine_settings(card)
        with self.assertRaises(SystemExit):
            d.check_engine_settings({**card, "settings": {**card["settings"], "batch": 65}})

    def test_constants(self):
        for text in (str(d.POINT), d.SEED, "74,736", "98.75%", "all eight"):
            self.assertIn(text, CARD)
        self.assertAlmostEqual(uses.t95(11, d.LEVEL), d.POINT, places=7)
        self.assertEqual(len(d.sets()), 87)
        self.assertEqual(sum(len(d.lists(a, n)) * 72 for a, n in d.sets()), 74736)
        self.assertEqual(len(d.LINES["changing"]), 3)

    def test_older_lists(self):
        e26 = d.match.the_card("3B")
        old, counts = d.references(), Counter()
        for n in tasks.names():
            lists = d.questions(DATA / n, "match")
            for k in d.SINGLES:
                self.assertEqual(d.prompts.list_id(lists[k]), e26["questions"]["match"][n][k])
                self.assertEqual([x["id"] for x in lists[k]], [x["id"] for x in old[n, k][1]])
            for t in lists["new-own"]:
                for two in (True, False):
                    counts[two] += d.eligible(t["values"], t["task"], two)
        self.assertEqual(counts, {True: 848, False: 813})

    def test_order_and_value_switch(self):
        lists = d.questions(DATA / "line-001", "owner")
        for idx, single in enumerate(lists["new-own"]):
            s, x, y = (single["values"][key] for key in "SXY")
            for j, (first, last, expected) in enumerate(((x, y, x), (y, x, x), (y, x, y), (x, y, y)), 1):
                for person, prefix in (("Mark", ""), ("Robert", "robert-")):
                    pos = lists[f"{prefix}pos-{j}"][idx]
                    neg = lists[f"{prefix}neg-{j}"][idx]
                    self.assertEqual((pos["name"], neg["name"]), (expected, s))
                    for item in (pos, neg):
                        utterance = item["messages"][1]["content"]
                        self.assertEqual(utterance.count(person), 1)
                        self.assertNotIn("question about", utterance)
                        self.assertIn(f" is {first}. The name of ", utterance)
                        self.assertTrue(utterance.endswith(f" is {last}."))
                        self.assertEqual(single["messages"][-1], item["messages"][-1])
                    split = lambda t: t["messages"][1]["content"].split(". The name of ")
                    self.assertEqual(split(pos)[j % 2], split(neg)[j % 2])
                    self.assertNotEqual(split(pos)[1 - j % 2], split(neg)[1 - j % 2])

    def test_controls(self):
        folder = DATA / "line-005"
        for arm, group in d.GROUP.items():
            qs = d.questions(folder, arm)
            slots = {f["slot"] for f in tasks.facts_of(folder, group)}
            self.assertEqual({q["slot"] for q in qs["mark"]}, slots)
            self.assertEqual(len(qs), 20 if arm in d.MAIN else 11)
            for x in qs["pos-1"]:
                self.assertEqual(len(x["messages"]), 6 if arm == "text" else 4)
                self.assertEqual(x["messages"][0]["content"],
                                 orders.SYSTEMS[tasks.HOME if arm == "changing" else tasks.AWAY])
                if arm == "text":
                    self.assertTrue(x["messages"][1]["content"].endswith(" is " + x["values"]["S"] + "."))

    def test_constructed_phrases(self):
        other = {s for s, m in natural.MARKS.items() if "Mark's" not in m}
        self.assertEqual(other, independent.OTHER_SLOTS)
        for s in natural.MARKS:
            phrase = build_owners.role(s, "Anna")
            self.assertEqual(phrase.count("Anna"), 1)
            self.assertNotIn("Mark", phrase)

    def test_machine_stop(self):
        counts = dict.fromkeys(d.SINGLES, 821)
        d.check_machine(counts)
        with self.assertRaises(SystemExit):
            d.check_machine(counts | {"mark": 820})
        with self.assertRaises(SystemExit):
            d.check_machine({"mark": 864})


class Practice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for module in d.match.BUILT[1:]:
            subprocess.run([sys.executable, "-X", "utf8", "-m", "slad." + module, str(DATA), "1"],
                           check=True, capture_output=True)
        cls.folder = DATA / "line-001"
        cls.rows, cls.slots, cls.plan = build_owners.plan(cls.folder)
        cls.edits = cls.plan["rows"]
        cls.arms = {a: build_owners.changed_turns(cls.rows, cls.slots, cls.plan, a) for a in d.NEW}

    def test_only_one_turn(self):
        for rows in self.arms.values():
            self.assertEqual(len(rows), 5184)
            self.assertEqual([i for i in range(len(rows)) if rows[i] != self.rows[i]], sorted(self.edits))
            for i, edit in self.edits.items():
                changed = rows[i].copy()
                changed["messages"] = changed["messages"].copy()
                changed["messages"][1] = self.rows[i]["messages"][1]
                self.assertEqual(changed, self.rows[i])
                self.assertEqual(self.rows[i]["group"], "D")
                self.assertEqual(self.rows[i]["answer"].startswith(self.slots[edit["slot"]]["old"] + ":"),
                                 edit["section"] != "P")

    def test_frequencies(self):
        self.assertEqual(len(self.edits), 216)
        for field in ("P", "N", "S"):
            group = [r for r in self.edits.values() if r["section"] == field]
            self.assertEqual(len(group), 72)
            self.assertEqual(len({(r["slot"], r["task"]) for r in group}), 72)
            self.assertEqual(Counter(r["person"] for r in group), dict.fromkeys(build_owners.PEOPLE, 6))
            self.assertEqual(Counter(r["across"] for r in group), dict.fromkeys(self.slots, 3))
            if field != "S":
                self.assertEqual(Counter(r["value"] for r in group), dict.fromkeys(self.slots, 3))
                self.assertEqual(Counter(r["before"] for r in group), {True: 36, False: 36})
                self.assertEqual(Counter(r["frame"] for r in group), {0: 36, 1: 36})

    def test_roles_match_within_items(self):
        for i, edit in self.edits.items():
            role = lambda k: build_owners.role(edit[k], edit["person"])
            owner, across = (self.arms[a][i]["messages"][1]["content"] for a in d.NEW)
            self.assertNotEqual(edit["across"], edit["slot"])
            self.assertNotEqual(edit["across"], edit["value"])
            self.assertNotEqual(edit["across"], edit["original"])
            self.assertEqual(owner.replace(role("slot"), role("across")), across)
            self.assertNotEqual(owner, across)
            if edit["section"] != "S":
                self.assertNotEqual(edit["original"], edit["value"])
        s = self.slots
        for slot in s:
            for task in d.KINDS:
                p, n, single = (next(x for x in self.edits.values() if x["slot"] == slot and
                                     x["task"] == task and x["section"] == section) for section in "PNS")
                for k in ("person", "across", "value", "frame", "before"):
                    self.assertEqual(p[k], n[k])
                self.assertNotEqual(single["person"], p["person"])
                self.assertEqual(single["value"], single["original"])
                self.assertEqual(single["frame"], single["original frame"])

    def test_repeatable(self):
        hashes = [shared.fingerprint(self.folder / name) for name in (build_owners.ORIGINAL, "facts.jsonl")]
        candidate, value = build_owners.make(DATA, 1)
        self.assertEqual((candidate, value), (self.plan["candidate"], self.plan["score"]))
        self.assertEqual((candidate, value), (83, "29/2"))
        self.assertEqual(hashes, [shared.fingerprint(self.folder / name) for name in
                                  (build_owners.ORIGINAL, "facts.jsonl")])
        for a in d.NEW:
            self.assertEqual(shared.read(self.folder / f"train-fixed-{a}.jsonl"), self.arms[a])


class Decisions(unittest.TestCase):
    def test_known_limits(self):
        for x, y, expected in ((0., 0., "NO DIRECTION SHOWN"), (1e-9, 1., "NO DIRECTION SHOWN"),
                               (-.2, -1.1e-9, "FEWER"), (1.1e-9, .7, "MORE")):
            for n in ("1", "2", "3"):
                self.assertEqual(score.verdict(n, x, y), expected)
        self.assertEqual(score.verdict("4", -.1, -.1), "FEWER, SIZE NOT SETTLED")
        self.assertEqual(score.verdict("4", -.1, 0), "NO DIRECTION SHOWN, SIZE NOT SETTLED")
        self.assertEqual(score.verdict("4", -.11, -.101), "FEWER, MORE THAN TEN POINTS LOST")
        self.assertEqual(score.verdict("4", 0, 0), "NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED")
        with self.assertRaises(ValueError):
            score.contrast("3", [0] * 11, [0] * 11)

    def test_all_verdicts_against_other_implementation(self):
        rng = random.Random("E28-limits")
        for num in score.QUESTIONS:
            seen = set()
            for _ in range(2000):
                lo, hi = sorted(rng.choice((0., -.1, rng.uniform(-1, 1))) +
                                rng.choice((0., 0., 1e-9, -1e-9, 2e-9, -2e-9)) for _ in range(2))
                answer = score.verdict(num, lo, hi)
                self.assertEqual(answer, independent.verdict(num, lo, hi))
                seen.add(answer)
            self.assertEqual(len(seen), 6 if num == "4" else 3)

    def test_independent_comparison(self):
        for seed in (None, 28):
            with self.subTest(seed=seed), tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp)
                answers = artificial(out, seed)
                first = score.analyse(DATA, answers)
                other = independent.evaluate(DATA, out)
                n, errors = compare(first, other)
                self.assertFalse(errors, errors[:5])
                self.assertEqual(n, 29 * 16 + 7 * ((24 + 9) * 15 + 12 + 56) +
                                 (24 + 9) * 6 + 12 + 56 + 3 * ((19 + 6) * 6 + 8 + 56))
                print(f"E28: {n} entries compared for seed {seed}")
                if seed is None:
                    claims = first["claims"]
                    self.assertEqual(claims["2"]["main"]["mean"], 1.)
                    self.assertEqual(claims["2"]["mean-pairs"]["mean"], .5)
                    self.assertEqual(claims["2"]["strict"]["mean"], 0.)
                    self.assertEqual(claims["4"]["main"]["mean"], 1.)
                    self.assertEqual(first["arms"]["owner"]["choices"]["neg-4"]["prefix-S"], 813)
                    self.assertEqual(first["arms"]["across"]["choices"]["pos-4"]["X"], 813)
                    self.assertEqual(first["robert"]["owner"]["scores"]["Double"]["mean"], 1.)
                self.blind_checks(answers)
                self.page_checks(out, first, other)
                f = out / "answers" / "3B" / "owner" / "line-001" / "mark.jsonl"
                lines = shared.read(f)
                shared.write_rows(f, [*lines[:-1], lines[0]])
                with self.assertRaisesRegex(ValueError, "Duplicate"):
                    independent.evaluate(DATA, out)

    def blind_checks(self, answers):
        sample = owners.sample(DATA, answers)
        self.assertEqual(sample, owners.sample(DATA, answers))
        self.assertEqual(len(sample), 66)
        self.assertEqual(Counter(t["task"] for t in sample.values()), dict.fromkeys(d.KINDS, 22))
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            self.assertEqual(descriptions.draw(p, sample), 66)
            shown = (p / orders.TEXT).read_text(encoding="utf-8")
            self.assertFalse((p / orders.KEY).exists())
            for k in ("line-00", "neg-1", "pos-4", "counts as", "Got it."):
                self.assertNotIn(k, shown)
            with self.assertRaises(SystemExit):
                owners.audit(p, sample)
            self.assertFalse((p / orders.KEY).exists())

    def page_checks(self, out, first, other):
        (out / "audit").mkdir()
        shared.write(out / "remarks.md", "Example only.")
        shared.write(out / "audit/compared.md", "Test of layout.")
        for name, value in (("owners", first), ("second", other),
                            ("recall", {a: first["arms"][a]["scores"]["W"] for a in d.NEW}),
                            ("machine", dict.fromkeys(d.SINGLES, 864))):
            shared.write(out / f"{name}.json", json.dumps(value, allow_nan=False))
        page_owners.render(out)
        page = (out / "README.md").read_text(encoding="utf-8")
        self.assertIn("5,313", page)
        self.assertIn("floor-limited", page)
        svg = xml.dom.minidom.parse(str(out / "owners.svg"))
        self.assertEqual(len(svg.getElementsByTagName("circle")), 9 * (12 * 2 + 1))
        for file in ("README.md", "details.md"):
            cells = 0
            for line in (out / file).read_text(encoding="utf-8").splitlines():
                if not line.startswith("|"):
                    cells = 0
                elif not cells:
                    cells = line.count("|")
                else:
                    self.assertEqual(line.count("|"), cells)
        other["claims"]["2"]["main"]["mean"] += .001
        with self.assertRaises(SystemExit):
            page_owners.verify(first, other)

    def test_audit_thresholds(self):
        key = {i: {"task": d.KINDS[i % 3]} for i in range(66)}
        self.assertFalse(owners.too_many(key, [0, 1, 2, 3]))
        self.assertTrue(owners.too_many(key, [0, 1, 2, 3, 4]))
        self.assertTrue(owners.too_many(key, [0, 3, 6]))

    def test_fractional_weights(self):
        test = score.Item("letter", "f", "other", True, False,
                          {"new-own": {"X": 2}, "new-other": {"S": 2}, "mark": {"S": 0}})
        self.assertTrue(test.keep("W"))
        self.assertFalse(test.keep("Singles"))
        self.assertTrue(test.score("W"))
        self.assertFalse(test.score("Singles"))
        self.assertEqual(score.rate([test], "W", selected=("letter",)), Fraction(1))
        with self.assertRaises(ValueError):
            score.rate([test], "Singles", selected=("letter",))
