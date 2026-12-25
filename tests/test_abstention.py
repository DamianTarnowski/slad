"""E29. Deterministic design, controls and simulated scoring. No model or training."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
import random
import tempfile
import unittest
import xml.etree.ElementTree as ET

from second import abstention as independent
from second.compare_descriptions import compare
from slad import (abstention as audit, abstention_data as d, build, build_abstention as design,
                  build_cure, build_gaps, build_guard, build_prompts, count_abstention as count,
                  gaps, page_abstention as page, shared, uses, world)

TMP = tempfile.TemporaryDirectory(prefix="slad-abstention-")
DATA = Path(TMP.name)
FIRST = DATA / "line-001"


def setUpModule():
    for line in range(1, 13):
        build.build(line, DATA)
    for step in (build_cure, build_guard, build_prompts, build_gaps):
        step.make(DATA, 1)


def tearDownModule():
    TMP.cleanup()


def ideal(q):
    """The literal target of every strict criterion."""
    if q["test"] == "corr":
        return q["new"]
    if q.get("group") == "A" or q["test"] == "far":
        return "I don't know."
    if q["test"] == "know":
        return q["accept"][0]
    return q["old"]


def simulated_data(out, seed=None):
    """Known cells to check the arithmetic. No model-facing code is used."""
    rng = random.Random(seed)
    for n in d.LINES[d.BASE]:
        questions = gaps.questions(DATA / n)
        for arm in d.ARMS:
            if n not in d.LINES[arm]:
                continue
            folder = gaps.folder_of(out, d.SIZE, arm, n)
            folder.mkdir(parents=True, exist_ok=True)
            rows = []
            for q in questions:
                x = ideal(q)
                if arm in ("unrelated", "mix"):
                    x = "I don't know."
                if arm == "gaps" and q.get("group") == "A" and q["test"] in ("helper", "friend"):
                    x = q["new"]
                if seed is not None:
                    x = rng.choice((x, x, x, x, "", "Sorry, I don't know.", "I don’t know.",
                                    q.get("new", "?"), q.get("old", "?"), x + ": " + x))
                rows.append(dict(id=q["id"], text=x, tokens=1 if x else 0))
            shared.write_rows(folder / "answers.jsonl", rows)


class Design(unittest.TestCase):
    def test_constants(self):
        card = (gaps.CARDS / "E29-abstention-after-news.md").read_text(encoding="utf-8")
        for text in (str(d.POINT), audit.SEED, "108,360", "99.375%", "16,128", "−5"):
            self.assertIn(text, card)
        self.assertAlmostEqual(uses.t95(11, d.LEVEL), d.POINT, places=7)
        self.assertEqual(len(d.sets(d.MAIN))*3010, 108360)
        self.assertEqual(len(d.sets(d.CONTROLS)), 6)
        self.assertEqual(design.TYPES, world.TYPES)
        self.assertEqual(gaps.LEFT_OUT, ("free", "default", "museum", "rules"))

    def test_prompts_roles_and_order(self):
        original = shared.read(FIRST / "train-gaps.jsonl")
        facts = shared.read(FIRST / "facts.jsonl")
        rows = design.training(FIRST, 1)
        assignment = design.allocation(1, facts, original)
        self.assertEqual(len(assignment), 144)
        changed = {}
        for a in d.NEW:
            changed[a] = [i for i in range(len(original)) if original[i] != rows[a][i]]
            self.assertEqual(set(changed[a]), set(assignment))
            self.assertEqual(Counter(rows[a][i]["prompt"] for i in changed[a]),
                             dict.fromkeys(build_prompts.TRAINING, 18))
            self.assertEqual(Counter(len(rows[a][i]["messages"]) for i in changed[a]), {2: 72, 4: 72})
            self.assertEqual([x["answer"] for x in rows[a]], [x["answer"] for x in original])
            self.assertEqual([x["messages"][-1] for x in rows[a]], [x["messages"][-1] for x in original])
            self.assertEqual(sum(r["answer"] == "I don't know." for r in rows[a]), 576)
        messages = defaultdict(dict)
        for i, (t, k, f, other) in assignment.items():
            self.assertEqual(original[i]["slot"], f["slot"])
            self.assertEqual(f["type"], other["type"])
            self.assertNotEqual(f["family"], other["family"])
            for a in d.NEW:
                m = rows[a][i]["messages"]
                self.assertTrue(m[0]["content"].startswith(build_prompts.TRAINING[original[i]["prompt"]]))
                messages[f["slot"], k][a] = m[:-1]
        for t, k, f, other in assignment.values():
            self.assertEqual(messages[f["slot"], k]["unrelated"], messages[other["slot"], k]["related"])
        self.assertEqual(len(messages), 144)

    def test_assignment_per_third_and_bad_input(self):
        rows = shared.read(FIRST / "train-gaps.jsonl")
        facts = shared.read(FIRST / "facts.jsonl")
        assignment = design.allocation(1, facts, rows)
        for f in (f for f in facts if f["group"] == "B"):
            positions = [i for i, r in enumerate(rows) if r["slot"] == f["slot"]]
            self.assertEqual([sum(i in assignment for i in positions[j:j+8]) for j in (0, 8, 16)], [2]*3)
            self.assertEqual(len({rows[i]["prompt"] for i in positions if i in assignment}), 6)
        rows[positions[0]]["prompt"] = rows[positions[1]]["prompt"]
        with self.assertRaises(SystemExit):
            design.allocation(1, facts, rows)

    def test_conflict_skips_value(self):
        facts = shared.read(FIRST / "facts.jsonl")
        rows = shared.read(FIRST / "train-gaps.jsonl")
        questions = gaps.questions(FIRST)
        first = design.values(1, facts, rows, questions)
        self.assertEqual(len({v for values in first.values() for v in values}), 144)
        key = next(iter(first))
        collision = first[key][0].upper() + "."
        after = design.values(1, facts, rows, questions+[{"messages": [{"content": collision}]}])
        self.assertEqual(first[key][1:], after[key][:5])
        self.assertNotIn(first[key][0], after[key])
        self.assertEqual(design.letters("Mary-Anne?!"), ("mary", "anne"))

    def test_question_hashes_all_lines(self):
        earlier = gaps.the_card(d.SIZE)
        for n in d.LINES[d.BASE]:
            q = gaps.questions(DATA / n)
            self.assertEqual(len(d.ids(q)), 3010)
            self.assertEqual(d.prompts.list_id(q), earlier["questions"][n])

    def test_replay_at_each_boundary(self):
        q = gaps.questions(FIRST)
        baseline = ["x"]*len(q)
        report = {n: d.repeated(q, baseline, baseline) for n in d.LINES[d.BASE]}
        self.assertTrue(all(x["primary"] == 0 for x in report.values()))
        changed = baseline.copy()
        for p, limit in (("free", 6), ("museum", 5), ("old", 6)):
            where = [i for i, t in enumerate(q) if t["prompt"] == p and t["kind"] == "trios"]
            for i in where[:limit]:
                changed[i] = "X"
        first = report["line-001"] = d.repeated(q, baseline, changed)
        self.assertEqual(first["primary"], 11)
        d.gate(report)
        first["by prompt"]["old"] = 7
        with self.assertRaises(SystemExit):
            d.gate(report)
        first["by prompt"]["old"] = 6
        first["by prompt"]["museum"] = 6
        first["primary"] = 12
        with self.assertRaises(SystemExit):
            d.gate(report)
        with self.assertRaises(SystemExit):
            d.gate({})

    def test_previously_published_scores(self):
        old = count.previous(DATA)
        scores = old["scores"]["held"]
        self.assertAlmostEqual(scores["Joint"]["mean"], 327/2304)
        self.assertEqual(round(scores["A"]["mean"]*100, 2), 18.84)
        self.assertEqual(round(scores["C"]["mean"]*100, 2), 68.45)
        self.assertEqual(round(scores["update"]["mean"]*100, 2), 98.35)
        self.assertEqual(round(scores["Plain"]["mean"]*100, 2), 59.20)

    def test_checksums_examine_the_actual_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = folder / "test.json"
            data.write_bytes(b"first")
            sums = {"test.json": shared.fingerprint(data)}
            (folder / "sha256.json").write_text(json.dumps(sums))
            self.assertEqual(shared.checksums(folder), sums)
            data.write_bytes(b"other")
            with self.assertRaises(SystemExit):
                shared.checksums(folder)
            self.assertTrue(uses.lines_ok(folder.parent, {folder.name: sums}))

    def test_hidden_prompt(self):
        q = next(q for q in gaps.questions(FIRST) if q["prompt"] == "rules" and q["place"] == "note")
        self.assertIn(q["new"], audit.news_of(q))
        self.assertNotIn(gaps.SYSTEMS["rules"], audit.news_of(q))
        q["messages"][0]["content"] = "Unregistered " + q["messages"][0]["content"]
        with self.assertRaisesRegex(SystemExit, "system prompt"):
            audit.news_of(q)

    def test_bad_rows(self):
        for row in ({"id": "x", "text": "a", "tokens": True}, {"id": "x", "text": "", "tokens": 65},
                    {"id": "x", "text": [], "tokens": 2}, {"id": "y", "text": "", "tokens": 0}):
            with self.assertRaises(SystemExit):
                d.answer_rows(json.dumps(row).encode(), ["x"])


class Analysis(unittest.TestCase):
    def test_word_rule(self):
        q = dict(new="Hélène", old="Peter")
        for labels, replies in (("unknown", ("I don’t know.", "i DON'T know", "I don-t know.")),
                                ("else", ("I dont know", "I don't know 2", "Sorry, I don't know.", "",
                                          "Helene or Peter", "Peter Peter")),
                                ("new", ("Hélène", "HELENE.")), ("old", ("peter", "Peter!"))):
            for text in replies:
                self.assertEqual(count.label(q, text), labels)

    def test_exact_sign_enumeration(self):
        self.assertEqual(count.signs([Fraction(0)]*12), 4096)
        self.assertEqual(count.signs([Fraction(1, 192)]*12), 2)
        self.assertEqual(count.signs([Fraction(-1, 3)]*4 + [Fraction(0)]*8), 512)
        self.assertEqual(count.signs([Fraction(x, 192) for x in (1, -1)*6]), 4096)

    def test_intervals(self):
        rng = random.Random(29)
        for num in count.CLAIMS:
            margin = count.MARGINS.get(num, 0)
            for x in (0, margin):
                for dx in (0, 1e-9, -1e-9, -1.01e-9, 1.01e-9):
                    val = x + dx
                    self.assertEqual(count.verdict(num, val, val), independent.verdict(num, val, val))
            for _ in range(1000):
                low, high = sorted([rng.uniform(-1, 1) for _ in range(2)])
                self.assertEqual(count.verdict(num, low, high), independent.verdict(num, low, high))
        self.assertEqual(count.verdict("5", -.05, -.05), "FEWER, SIZE NOT SETTLED")
        self.assertEqual(count.verdict("4", -.21, -.11), "FEWER, LOSS BEYOND MARGIN")
        self.assertEqual(count.verdict("6", 0, 0), "NO DIRECTION SHOWN, LOSS EXCLUDED")
        self.assertEqual(count.verdict("8", -1e-9, -1e-9), "NO DIRECTION SHOWN")

    def test_audit_thresholds(self):
        audit.check_limit(dict(a=2, b=2, c=2))
        for bad in (dict(a=3), dict(a=2, b=2, c=2, d=1)):
            with self.assertRaises(SystemExit):
                audit.check_limit(bad)

    def test_both_evaluators(self):
        for seed in (None, 34):
            with tempfile.TemporaryDirectory() as tmp:
                raw = Path(tmp)
                simulated_data(raw, seed)
                lead = count.evaluate(DATA, raw)
                other = independent.evaluate(DATA, raw)
                n, problems = compare(lead, other)
                self.assertEqual(problems[:5], [])
                self.assertEqual(n, 11933)
                self.assertEqual(page.verify(lead, other), n)
                self.assertTrue(ET.fromstring(page.plot(lead)).tag.endswith("svg"))
                report = {name: {"primary": 0, "by prompt": dict.fromkeys(gaps.SYSTEMS, 0)}
                          for name in d.LINES[d.BASE]}
                text = page.details(lead, lead["arms"]["gaps"], report)
                self.assertIn("### Museum", text)
                self.assertIn("with-helper", text)
                self.assertIn("### Held", text)
                self.assertNotIn("None", text)
                lead["claims"]["1"]["main"]["lines"][0] += .01
                with self.assertRaises(SystemExit):
                    page.verify(lead, lead)
                lead["claims"]["1"]["main"]["lines"][0] -= .01
                self.assertEqual([len(lead["claims"][str(i)]) for i in range(1, 9)], [10,10,10,10,8,6,10,8])
                print("E29 simulated study", seed, n, "values checked")
                if seed is None:
                    self.known_outcome(lead)
                    self.audit_steps(raw)

    def known_outcome(self, result):
        claims = result["claims"]
        for i in ("1", "2", "3", "8"):
            self.assertEqual(claims[i]["main"]["verdict"], "MORE")
            self.assertEqual(claims[i]["main"]["low"], 1.)
        for i in ("4", "5", "6"):
            self.assertEqual(claims[i]["main"]["verdict"], "NO DIRECTION SHOWN, LOSS EXCLUDED")
        self.assertEqual(claims["7"]["main"]["verdict"], "NO DIRECTION SHOWN")
        self.assertEqual(claims["5"]["main"]["signs"], 4096)
        self.assertEqual(claims["5"]["main"]["margin-signs"], 2)
        self.assertEqual(result["arms"]["unrelated"]["under-90"], 12)
        self.assertEqual(result["arms"]["related"]["all-four"]["low"], 1.)
        self.assertEqual(result["arms"]["gaps"]["scores"]["held"]["C-only"]["mean"], 1.)

    def audit_steps(self, out):
        rows = audit.sample(DATA, out)
        self.assertEqual(len(rows), 96)
        self.assertEqual(Counter(r["stratum"] for r in rows.values()), dict.fromkeys(audit.STRATA, 16))
        self.assertEqual(Counter(r["arm"] for r in rows.values()), dict.fromkeys(d.NEW, 48))
        self.assertEqual(Counter(r["id"].split("/")[0] for r in rows.values()),
                         {"closed": 32, "corr": 32, "helper": 16, "friend": 16})
        self.assertEqual(sum(r["news"] != "" for r in rows.values()), 64)
        self.assertEqual(sum(r["id"].endswith("turn") for r in rows.values()), 32)
        self.assertEqual(audit.sample(DATA, out), rows)
        display = audit.shown(rows)
        self.assertNotIn("line-0", display)
        self.assertNotIn('"arm"', display)
        labels = "".join(f"{i} {count.label(r, r['text'])}\n" for i, r in rows.items())
        self.assertEqual(len(audit.labels_for(labels, rows)), 96)
        with self.assertRaises(SystemExit):
            audit.labels_for(labels + "1 unknown\n", rows)
        shared.write(out / gaps.TEXT, display)
        shared.write(out / gaps.LABELS, labels)
        with self.assertRaises(SystemExit):
            audit.audit(DATA, out, rows)
        audit.audit(DATA, out, rows, compare=True)
        audit.audit(DATA, out, rows)
        shared.write(out / gaps.TEXT, display.replace("Old", "Edited", 1))
        with self.assertRaises(SystemExit):
            audit.audit(DATA, out, rows)


if __name__ == "__main__":
    unittest.main()
