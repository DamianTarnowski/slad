"""E27 analysis only. Construct numbers and answer files, never a stand-in for a model."""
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

from slad import build, count_descriptions as c, description_data as d, descriptions as audit
from slad import match, orders, page_descriptions, shared, tasks, uses
from second.compare_descriptions import compare

TEMP = tempfile.TemporaryDirectory(prefix="slad-e27-")
DATA = Path(TEMP.name)
WORDS = json.loads(d.WORDS.read_text(encoding="utf-8"))


def setUpModule():
    for line in range(1, 13):
        build.build(line, DATA)


def tearDownModule():
    TEMP.cleanup()


def invented(data, sizes, seed=None, out=None):
    """Known extremes or a mixture of successes, reversals, prefixes and failures."""
    rng = random.Random(seed)
    answers = {}
    for size in sizes:
        for a, n in d.sets():
            group = d.GROUP[a]
            facts = [f for f in shared.read(data / n / "facts.jsonl") if f["group"] == group]
            for k in d.ASKED[a]:
                rows = {}
                for f in facts:
                    for task in d.KINDS:
                        new = k in d.OWN
                        prefix = not new
                        # match wins W and Ww, reverses no pairs, fails Fw on the other half.
                        # when gives only the old name, so neither literal nor described pairs work.
                        if a == "when":
                            new, prefix = False, True
                        if a == "match" and k == "words-family":
                            new, prefix = True, False
                        if seed is not None:
                            new, prefix = rng.randrange(2), rng.randrange(2)
                        name = f["new" if new else "old"]
                        result = {"letter": name[0], "gap": f"I wrote the name {name} on the list.",
                                  "capitals": name.upper()}[task]
                        text = (name + ": " if prefix else "") + result
                        if seed is not None:
                            text = rng.choice((text, text, "", "missing", name, "?: " + result,
                                               "*" + result + "*", "  " + text + ".", "你 " + text))
                        rows[f"{k}/{task}/{f['slot']}"] = text
                answers[size, a, n, k] = rows
                if out is not None:
                    folder = out / size / a / n
                    folder.mkdir(parents=True, exist_ok=True)
                    shared.write_rows(folder / f"{k}.jsonl", [{"id": i, "text": t, "tokens": 1} for i, t in rows.items()])
    return answers


class Design(unittest.TestCase):
    def test_card(self):
        card = (d.CARD.parent / "E27-the-same-fact-in-other-words.md").read_text(encoding="utf-8")
        for value in (str(match.POINT), audit.SEED, *c.DIRECTION, *c.SIZE, *d.LISTS):
            self.assertIn(value, card)
        self.assertAlmostEqual(uses.t95(11, match.LEVEL), match.POINT, places=9)
        self.assertEqual(len(d.sets()), 78)
        self.assertEqual(sum(72 * len(d.ASKED[a]) for a, _ in d.sets()) * 2, 74304)
        self.assertEqual(len({(d.ADAPTER[a], n) for a, n in d.sets() if d.ADAPTER[a]}) * 2, 54)

    def test_three_distinct_neighbours_and_exclusions(self):
        exclusions = d.check_design(DATA, WORDS)
        self.assertEqual(sum(map(len, exclusions.values())), 16)
        self.assertEqual(exclusions, match.the_card("3B")["equal first letters"])
        for n in tasks.names():
            facts = shared.read(DATA / n / "facts.jsonl")
            close = d.neighbours(facts, n)
            self.assertEqual(set(close), {f["slot"] for f in close.values()})
            for f in facts:
                other = close[f["slot"]]
                self.assertEqual(other["family"], f["family"])
                self.assertNotEqual(other["group"], f["group"])

    def test_missing_and_overlapping_descriptions(self):
        facts = shared.read(DATA / "line-001/facts.jsonl")
        bad = WORDS.copy()
        del bad["dentist"]
        with self.assertRaises(SystemExit):
            d.validate_words(facts, bad)
        for word in ("my dentist", "dentistry", "dermatology", "the cardiologist"):
            with self.assertRaises(SystemExit):
                d.validate_words(facts, {**WORDS, "dentist": word})

    def test_words_and_announcements(self):
        folder = DATA / "line-002"
        facts = {f["slot"]: f for f in shared.read(folder / "facts.jsonl")}
        for a in d.GROUP:
            qs = d.questions(folder, a, WORDS)
            self.assertEqual(tuple(qs), d.ASKED[a])
            for i, t in enumerate(qs["words-own"]):
                f = facts[t["slot"]]
                self.assertEqual(d.GROUP[a], f["group"])
                self.assertEqual(t["task"], d.KINDS[i % 3])
                self.assertEqual(t["messages"][-3]["content"],
                                 f"I have a question about {f['np']}. The name of {WORDS[f['slot']]} is {f['new']}.")
                self.assertEqual(len(t["messages"]), 6 if a in ("text", "read") else 4)
                if a in ("text", "read"):
                    self.assertEqual(t["messages"][1]["content"], f"The name of {f['np']} is {f['old']}.")
                contents = set()
                for k, rows in qs.items():
                    u = rows[i]
                    self.assertEqual(u["name"], f["new" if k in d.OWN else "old"])
                    self.assertEqual(u["messages"][:-3], t["messages"][:-3])
                    self.assertEqual(u["messages"][-2:], t["messages"][-2:])
                    contents.add(u["messages"][-3]["content"])
                self.assertEqual(len(contents), len(qs))

    def test_same_e26_lists(self):
        for size in d.SIZES:
            previous = match.the_card(size)
            for n in tasks.names():
                for a in ("match", "when"):
                    qs = d.questions(DATA / n, a, WORDS)
                    for k in d.LISTS[:2]:
                        self.assertEqual(d.prompts.list_id(qs[k]), previous["questions"][a][n][k])

    def test_machine_limits(self):
        d.check_machine({"pass": {"first": 137, "total": 1642}})
        for first, total in ((136, 1700), (144, 1641)):
            with self.assertRaises(SystemExit):
                d.check_machine({"fail": {"first": first, "total": total}})


class Scoring(unittest.TestCase):
    def test_empty_prefix_and_wrong_result(self):
        for text, task, expected in (("", "gap", "wrong"), (": D", "letter", "wrong"),
                                     ("Dillard: d", "letter", "forgiven"), ("DILLARD!", "capitals", "exact"),
                                     ("Mulligan: DILLARD", "capitals", "wrong"),
                                     ("I wrote the name Dillard on the list.", "gap", "exact"),
                                     ("Dillard: Dillard", "capitals", "wrong"), ("你 D", "letter", "wrong")):
            self.assertEqual(c.LABEL[c.grade(text, "Dillard", task)], expected)

    def test_boundaries(self):
        for number in c.CLAIMS:
            for lo, hi, direction, size in (
                    (0, 0, 2, 0), (1e-9, .4, 2, 0), (.1, .1, 0, 0), (-.1, -.1, 1, 2),
                    (-.1000000005, -.1000000005, 1, 2), (-.101, -.101, 1, 1), (-.09, -.01, 1, 0),
                    (-.2, 0, 2, 2), (-.2, -.1, 1, 2), (-.1, -.05, 1, 2)):
                expected = c.DIRECTION[direction] + (", " + c.SIZE[size] if number in ("1", "4") else "")
                self.assertEqual(c.verdict(number, lo, hi), expected)
        with self.assertRaises(ValueError):
            c.difference([0] * 11, [0] * 11, "3")

    def test_equal_weight_and_empty_denominator(self):
        rows = [c.Trial("", t, "", "", True, {}) for t in ("letter", "gap", "gap", "capitals", "capitals")]
        self.assertEqual(c.line_rate(rows, lambda t: t.task == "letter"), Fraction(1, 3))
        with self.assertRaises(ValueError):
            c.line_rate(rows[1:], lambda t: True)

    def test_sparse_type_counts_every_observation(self):
        complete = [c.Trial("s", t, kind, "A", True, {"new-own": (0, 2), "new-other": (1, 0)})
                    for kind in ("first", "town") for t in d.KINDS]
        # A missing initial in just the second line makes the type mean undefined.
        result = c.breakdown([complete, complete[1:], complete], "W")
        self.assertEqual(result["types"]["first"], {"n": 8, "mean": None})
        self.assertEqual(result["types"]["surname"], {"n": 0, "mean": None})
        self.assertEqual(result["types"]["town"]["mean"], 1.)

    def test_reversal_and_prefix_follow_the_name(self):
        x = c.Trial("", "letter", "", "", True, {"words-own": (1, 0), "words-family": (0, 2)})
        self.assertFalse(x.right("Fw"))
        self.assertTrue(x.right("Fw", True))
        self.assertFalse(x.right("Fw", True, "strict"))
        self.assertEqual(c.pair_counts([x], "Fw")["SN"], 1)

    def test_known_answers(self):
        result = c.analyse(DATA, "3B", invented(DATA, ["3B"]))
        expected = {"1": 0, "2": 1, "3": 0, "4": -1}
        for n, value in expected.items():
            claim = result["claims"][n]["main"]
            self.assertEqual((claim["low"], claim["mean"], claim["high"]), (value,) * 3)
        self.assertEqual(result["claims"]["4"]["strict"]["mean"], 0)
        pairs = result["arms"]["match"]["pairs"]
        self.assertEqual(pairs["Ww"]["counts"]["prefixed"], 848)
        self.assertEqual(pairs["Fw"]["counts"]["NN"], 848)
        self.assertEqual(sum(x[0] for x in result["arms"]["match"]["partners"].values()), 848)
        self.assertEqual(len(result["breakdown"]["when"]["F"]["facts"]), 96)
        self.assertEqual(len(result["arms"]["mix"]["pairs"]["W"]["right"]["lines"]), 3)

    def test_draw_hidden_and_repeatable(self):
        ans = invented(DATA, d.SIZES)
        rows = audit.sample(DATA, d.SIZES, ans)
        self.assertEqual(audit.sample(DATA, d.SIZES, ans), rows)
        self.assertEqual(len(rows), 72)
        self.assertEqual(Counter(t["task"] for t in rows.values()), dict.fromkeys(d.KINDS, 24))
        self.assertEqual(len({(v["size"], v["arm"], v["line"], v["id"]) for v in rows.values()}), 72)
        self.assertEqual(sum(v["reverse"] for v in rows.values()), 12)
        shown = audit.shown(rows)
        for private in (*d.LISTS, *d.SIZES, "line-00", "counts as", "Got it."):
            self.assertNotIn(private, shown)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            audit.draw(folder, rows)
            self.assertFalse((folder / orders.KEY).exists())
            with self.assertRaises(SystemExit):
                audit.audit(folder, rows, compare=True)
            shared.write(folder / orders.LABELS, "1 exact\n" * 72)
            with self.assertRaises(SystemExit):
                audit.audit(folder, rows, compare=True)
            self.assertFalse((folder / orders.KEY).exists())

    def test_audit_thresholds(self):
        for n in (36, 72):
            key = {i: {"task": d.KINDS[i % 3]} for i in range(n)}
            bound = 2 if n == 36 else 4
            self.assertFalse(audit.too_many(key, list(range(bound))))
            self.assertTrue(audit.too_many(key, list(range(bound + 1))))
            self.assertTrue(audit.too_many(key, list(range(0, 3 * (bound // 2 + 1), 3))))

    def test_compare_detects_unlike_files(self):
        a = {"A": [1, "no", 0.1]}
        self.assertEqual(compare(a, a), (3, []))
        for b in ({}, {"A": [1, "no"]}, {"A": [True, "no", .1]}, {"A": [1, "no", float("nan")]}):
            self.assertTrue(compare(a, b)[1])


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ans = invented(DATA, ["3B"], 883)
        cls.study = {"3B": c.analyse(DATA, "3B", ans)}

    def test_inconsistent_verdict_or_missing_recount(self):
        other = json.loads(json.dumps(self.study))
        del other["3B"]["claims"]["2"]["strict"]
        with self.assertRaises(SystemExit):
            page_descriptions.verify(self.study, other)
        with self.assertRaises(SystemExit):
            page_descriptions.verify(other, other)
        result = json.loads(json.dumps(self.study))
        result["3B"]["claims"]["1"]["main"]["verdict"] = "invalid"
        with self.assertRaises(SystemExit):
            page_descriptions.verify(result, result)

    def test_render_and_machine_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "audit").mkdir()
            for f in ("descriptions.json", "second.json"):
                shared.write(p / f, json.dumps(self.study))
            shared.write(p / "remarks.md", "Example only.")
            shared.write(p / "audit" / "compared.md", "A test.")
            checks = {"3B " + a: {"first": 144, "total": 1728} for a in ("match", "when")}
            checks["3B when"]["first"] = 136
            shared.write(p / "machine.json", json.dumps(checks))
            with self.assertRaises(SystemExit):
                page_descriptions.render(p)
            self.assertFalse((p / "README.md").exists())
            checks["3B when"]["first"] = 140
            shared.write(p / "machine.json", json.dumps(checks))
            page_descriptions.render(p)
            doc = xml.dom.minidom.parse(str(p / "pairs.svg"))
            self.assertEqual(len(doc.getElementsByTagName("circle")), 4 * (24 + 1))
            for f in ("README.md", "details.md", "pairs.svg"):
                self.assertNotIn(b"\r", (p / f).read_bytes())
            self.assertIn("6,781", (p / "README.md").read_text(encoding="utf-8"))
            self.assertIn("dentist", (p / "details.md").read_text(encoding="utf-8"))


class Independent(unittest.TestCase):
    def test_missing_size_requires_explicit_omission(self):
        from second import descriptions as other
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "3B").mkdir()
            args = [str(DATA), tmp, str(p / "result.json")]
            with self.assertRaisesRegex(FileNotFoundError, "1.5B"):
                other.main(args)
            with self.assertRaisesRegex(ValueError, "1.5B"):
                other.main(args + ["without=3B"])

    def test_decisions(self):
        from second import descriptions as other
        rng = random.Random("E27-interval-test")
        for number in c.CLAIMS:
            cases = set()
            for _ in range(1200):
                points = [rng.choice([0, -0.1, rng.uniform(-1, 1)]) + rng.choice(
                    (0, 0, 1e-10, -1e-10, 2e-9, -2e-9)) for _ in range(2)]
                lo, hi = sorted(points)
                value = c.verdict(number, lo, hi)
                self.assertEqual(value, other.verdict(number, lo, hi), (number, lo, hi))
                cases.add(value)
            self.assertEqual(len(cases), 6 if number in ("1", "4") else 3)

    def test_odd_text(self):
        from second import descriptions as other
        rng = random.Random("E27-text-test")
        for _ in range(5000):
            task = rng.choice(d.KINDS)
            name = rng.choice(["Dillard", "Żołądź", "Léo", "Müller", "Émile", "Cæcilia", "Ōsaka"])
            result = {"gap": f"I wrote the name {name} on the list.", "letter": name[0],
                      "capitals": name.upper()}[task]
            prefix = rng.choice(["", name + ": ", "wrong: ", ":", "*", "你 ", "«", "👁", " "])
            text = prefix + rng.choice([result, result.lower(), result.upper(), name, "", "  "]) + rng.choice(
                ["", " ", ",", ".", "\n", "_", ":", "→", "x", "十", "92"])
            self.assertEqual(c.LABEL[c.grade(text, name, task)], other.grade(text, name, task),
                             (repr(text), task, name))

    def test_two_full_evaluators(self):
        for sizes, seed in ((d.SIZES, 27), (("3B",), None), (("3B",), 127)):
            with self.subTest(sizes=sizes, seed=seed), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                data = DATA
                if seed == 127:
                    data = folder / "sparse"
                    for n in tasks.names():
                        facts = shared.read(DATA / n / "facts.jsonl")
                        if n == "line-002":
                            for f in facts:
                                if f["type"] == "first" and f["group"] == "C":
                                    f["new"] = f["old"][0] + "abc"
                        (data / n).mkdir(parents=True)
                        shared.write_rows(data / n / "facts.jsonl", facts)
                answers = invented(data, sizes, seed=seed, out=folder / "answers")
                first = {s: c.analyse(data, s, answers) for s in sizes}
                second = folder / "second.json"
                cmd = [sys.executable, "-X", "utf8", "second/descriptions.py",
                       str(data), str(folder / "answers"), str(second)]
                if len(sizes) == 1:
                    cmd.append("without=1.5B")
                result = subprocess.run(cmd, capture_output=True, encoding="utf-8", timeout=120)
                self.assertEqual(result.returncode, 0, result.stderr[-1000:])
                other = json.loads(second.read_text(encoding="utf-8"))
                n, errors = compare(first, other)
                self.assertFalse(errors, errors[:5])
                # Each series adds three summary statistics to the line entries.
                claims = 4 * 7 * 16
                groups = 2 * 4 * (7 * 15 + 96 * 2)
                beside = 7 * 15
                per_arm = sum((4 * (n + 3) + 1) * lists + 4 * (2 * (n + 3) + 7)
                              for lists, n in [(8, 12)] * 2 + [(6, 12)] * 4 + [(6, 3)] * 2)
                partners = 4 * 3 * 6
                # The sparse type has an observation count and no rate in place of its 15-value series.
                if seed == 127:
                    groups -= 2 * 4 * (15 - 2)
                self.assertEqual(n, len(sizes) * (claims + groups + beside + per_arm + partners))
                print(f"E27, {len(sizes)} size(s): {n} entries compared")
