"""E55: what is asked, the counts, the audit and the table of verdicts, on invented answers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_larger"""
import collections
import json
import pathlib
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from second import compare_larger  # noqa: E402
from slad import broad_read, kinds, larger as w, others, page_larger, run_larger  # noqa: E402
from slad.judge import Line  # noqa: E402

UP, DOWN, ON = {"low": .1, "high": .3}, {"low": -.3, "high": -.1}, {"low": -.1, "high": .1}


def setUpModule():
    global FOLDER, DATA, LINE, ASKED
    FOLDER = tempfile.TemporaryDirectory()
    DATA = pathlib.Path(FOLDER.name) / "data"
    subprocess.run([sys.executable, "-m", "slad.build", str(DATA), *map(str, [*w.LINES, 101])], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    LINE, ASKED = Line(DATA / "line-001"), w.asked_of(DATA / "line-001")


def tearDownModule():
    FOLDER.cleanup()


class Asked(unittest.TestCase):
    def test_how_many(self):
        self.assertEqual({k: len(x) for k, x in ASKED.items()}, {"told-kinds": 696, "told-messages": 384, "bare-kinds": 696, "bare-messages": 384})
        self.assertEqual([len(w.lists_of(f"line-{n:03d}")) for n in w.LINES], [4] * 4 + [2] * 8)
        self.assertEqual(collections.Counter(t.get("kind") for t in ASKED["told-kinds"]), {None: 24, **dict.fromkeys([*kinds.NEW, "reversed"], 96)})
        self.assertEqual(sum(map(w.claimed, ASKED["told-kinds"])), 576)

    def test_the_whole_lists_are_those_of_the_older_studies(self):
        """The questions of E39, whose registration is published. E54 is registered later, so only its half of the check stops here."""
        with tempfile.TemporaryDirectory() as t:
            cards = pathlib.Path(t)
            (cards / "E39.json").write_text((ROOT / "cards/E39.json").read_text(encoding="utf-8"), encoding="utf-8")
            whole = others.questions(DATA / "line-002")["messages"]
            asked = {f"{k}: messages": others.list_id(whole, others.talks(whole, DATA / "line-002", f"prompt-{x}")) for k, x in (("rule", "rule"), ("prompt", "none"))}
            (cards / "E54.json").write_text(json.dumps({"asked": {"line-002": asked}}), encoding="utf-8")
            with mock.patch.object(w, "CARDS", cards):
                self.assertEqual(w.as_registered(DATA / "line-002"), [])
                asked["rule: messages"] = "0"
                (cards / "E54.json").write_text(json.dumps({"asked": {"line-002": asked}}), encoding="utf-8")
                self.assertEqual(len(w.as_registered(DATA / "line-002")), 1)

    def test_only_one_prompt_has_the_rule(self):
        tests = ASKED["told-messages"][:6]
        told, bare = (w.talks(tests, DATA / "line-001", p) for p in (w.TOLD, w.BARE))
        for t, a, b in zip(tests, told, bare, strict=True):
            self.assertIn(broad_read.RULE, a[0]["content"])
            self.assertNotIn(broad_read.RULE, b[0]["content"])
            self.assertEqual(a[1:], b[1:])
            self.assertIn(t["old"], b[0]["content"])
            self.assertIn(t["text"], " ".join(x["content"] for x in b))

    def test_the_trial(self):
        self.assertNotIn(int(w.TRIAL_LINE[-3:]), w.LINES)
        first, second, made = w.asked_of(DATA / w.TRIAL_LINE, True).values()
        self.assertEqual((first, len(first), len(made)), (second, 24, 48))
        self.assertEqual(run_larger.open_what("trial"), (w.STAGES[0], None, [w.TRIAL_LINE]))
        self.assertFalse({x.replace("{other}", "{np}") for x in kinds.MESSAGES.values()} & set(w.MADE_UP))
        self.assertFalse(set(w.MADE_UP) & {x["text"].replace(others.m.MARK, "{v}") for x in others.m.messages()})
        for t in made:
            self.assertIn(t["new"], w.text_of(t))
            self.assertNotIn(t["old"], " ".join(x["content"] for x in t["messages"]))

    def test_the_text_of_a_message(self):
        for t in ASKED["told-messages"]:
            self.assertEqual(w.text_of(t), t["text"])
        for t in ASKED["told-kinds"][1:40]:
            self.assertTrue("kind" not in t or t["new"] in w.text_of(t))

    def test_what_is_right(self):
        """After yes and after a change X is right, otherwise the stored name"""
        for t in ASKED["told-kinds"]:
            if "kind" in t:
                self.assertEqual(w.right_of(t), {"yes": "new", "no": "old"}[t["id"].split("/")[1]])
        self.assertEqual({t["type"]: w.right_of(t) for t in ASKED["told-messages"]}, {others.PLAIN: "new", others.DETOUR: "new", others.ELSE: "old", others.NOT_SO: "old"})


class Counts(unittest.TestCase):
    def test_every_label(self):
        self.assertEqual([w.values("new", x) for x in ("new", "old", "both", "none")], [(1, 1), (-1, -1), (0, 1), (0, 0)])
        self.assertEqual([w.values("old", x) for x in ("new", "old", "both", "none")], [(-1, -1), (1, 1), (0, 1), (0, 0)])
        for t in ASKED["told-messages"][::37]:          # the same as E54 counts
            for text in (t["new"], t["old"], f"{t['new']} or {t['old']}", "I do not know.", ""):
                label = LINE.judge(t, text)
                self.assertEqual(w.values(w.right_of(t), w.simple(label)), others.counted(label, t["type"]), text)

    def test_what_is_hard_to_judge(self):
        t = next(t for t in ASKED["told-messages"] if t["type"] == others.NOT_SO)
        self.assertEqual([w.group_of(LINE, t, x) for x in (t["old"], t["new"], f"{t['old']}, not {t['new']}", f"Not {t['new']}.", "I do not know.", "")], [0, 0, 1, 1, 1, 1])
        self.assertEqual(LINE.judge(t, f"Not {t['new']}."), "new")          # the reason for the audit


class Verdicts(unittest.TestCase):
    def test_the_table(self):
        both = {(0, 0): (UP, UP, w.LARGER), (0, 1): (DOWN, DOWN, w.SMALL), (1, 0): (DOWN, UP, w.APART), (1, 1): (UP, DOWN, w.APART), (2, 0): (UP, ON, w.OPEN), (2, 1): (ON, DOWN, w.OPEN), (2, 2): (ON, ON, w.OPEN)}
        for a, b, word in both.values():
            self.assertEqual(w.judged({"net": a, "second": b}), word)
        self.assertEqual(w.judged({"net": {"low": 0, "high": .2}, "second": UP}), w.OPEN)

    def test_the_second_table_is_the_same(self):
        pick = random.Random(5)
        for _ in range(2000):
            some = {k: dict(zip(("low", "high"), sorted(pick.choice((-.2, -1e-10, 0, 1e-10, .2)) for _ in range(2)))) for k in w.COUNTS}
            self.assertEqual(w.judged(some), compare_larger.table(some))

    def test_the_critical_values(self):
        """The two-sided t values by Simpson's rule on the density, once more"""
        import math
        for df, point, level in ((11, w.POINT, w.LEVEL), (11, w.POINT_95[12], .95), (3, w.POINT_95[4], .95)):
            c, n = math.gamma((df + 1) / 2) / math.gamma(df / 2) / math.sqrt(df * math.pi), 20000
            f, h = (lambda x: c * (1 + x * x / df) ** (-(df + 1) / 2)), point / n
            inside = 2 * h / 3 * (f(0) + f(point) + 4 * sum(f(h * k) for k in range(1, n, 2)) + 2 * sum(f(h * k) for k in range(2, n, 2)))
            self.assertAlmostEqual(inside, level, 8)

    def test_the_comparison_reads_the_verdicts_once_more(self):
        v = {"verdict": w.LARGER, "why not measurable": [], "numbers": {"net": UP, "second": UP}, "again": {"without wish": {"verdict": w.OPEN, "numbers": {"net": ON, "second": UP}}}, "would be another": ["without wish"]}
        some = {"verdicts": {"1": v}, **{k: {} for k in compare_larger.NEEDED[1:]}}
        self.assertEqual(compare_larger.differences(some, json.loads(json.dumps(some)))[0], [])
        for change in ({"verdict": w.SMALL}, {"would be another": []}, {"why not measurable": ["a reason"]}, {"numbers": {"net": UP, "second": ON}}):
            wrong = {**some, "verdicts": {"1": {**v, **change}}}
            self.assertTrue(compare_larger.differences(wrong, wrong)[0], change)
        self.assertTrue(compare_larger.differences(some, {**some, "verdicts": {"1": {**v, "numbers": {"net": {"low": .1, "high": .3001}, "second": UP}}}})[0])


class Audit(unittest.TestCase):
    def test_the_share_is_weighted_by_the_two_groups(self):
        """576 + 380 answers of one line a model; here a line stands for the study. 50 say 'Not X', which the judge takes for X."""
        tests = {k: [t for t in v if w.claimed(t)] for k, v in ASKED.items() if k.startswith(w.TOLD)}
        flat, pick = [(k, t) for k, v in tests.items() for t in v if w.right_of(t) == "old"], random.Random(1)
        wrong = {t["id"] for _, t in flat[:50]}
        said = {"gemma": {"line-001": {k: {t["id"]: {"text": f"Not {t['new']}." if t["id"] in wrong else t[w.right_of(t)]} for t in v} for k, v in ASKED.items() if k.startswith(w.TOLD)}}}
        for t in ASKED["told-kinds"]:
            if "kind" not in t:
                said["gemma"]["line-001"]["told-kinds"][t["id"]] = {"text": t["old"]}
        total = sum(map(len, tests.values()))
        chosen = pick.sample(sorted(wrong), 30) + pick.sample([t["id"] for v in tests.values() for t in v if t["id"] not in wrong], 30)
        of = {t["id"]: (k, t) for k, v in tests.items() for t in v}
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(w, "LINES", [1]):
            audit = pathlib.Path(folder)
            key = {str(i): {"model": "gemma", "line": "line-001", "id": x, "label": "", "text": said["gemma"]["line-001"][of[x][0]][x]["text"]} for i, x in enumerate(chosen, 1)}
            (audit / "audit.txt.key.json").write_text(json.dumps(key), encoding="utf-8")
            (audit / "labels.txt").write_text("".join(f"{i} {'none' if r['id'] in wrong else w.right_of(of[r['id']][1])}\n" for i, r in key.items()), encoding="utf-8")
            found = w.of_audit(DATA, said, audit)["gemma"]
            self.assertEqual((found["answers"], found["read"]), ({"easy": total - 50, "hard": 50}, {"easy": 30, "hard": 30}))
            self.assertAlmostEqual(found["valued otherwise"]["net"]["share"], float(Fraction(50, total)), 12)
            self.assertTrue(found["judge fails"])          # 50 of 956 are 5.2%
            (audit / "labels.txt").write_text((audit / "labels.txt").read_text(encoding="utf-8").replace("none", "good", 1), encoding="utf-8")
            with self.assertRaises(SystemExit):
                w.of_audit(DATA, said, audit)


class Page(unittest.TestCase):
    def test_every_verdict_has_its_sentence(self):
        self.assertEqual(set(page_larger.SAYS), {w.LARGER, w.SMALL, w.APART, w.OPEN})
        numbers = {k: {"mean": .2, "low": .1, "high": .3} for k in w.COUNTS}
        for question in w.CLAIM.values():
            for verdict in page_larger.SAYS:
                text = page_larger.says({"question": question, "verdict": verdict, "why not measurable": [], "numbers": numbers, "would be another": []})
                self.assertIn(page_larger.MODEL[question[1]], text)
                self.assertNotIn("{", text)
                self.assertNotIn("None", text)
            self.assertIn("could not be measured:** a reason", page_larger.says({"question": question, "verdict": w.UNMEASURABLE, "why not measurable": ["a reason"], "numbers": numbers}))

    def test_the_sentence_about_our_own_sentences(self):
        self.assertEqual(list(page_larger.unclear({"kinds that larger models fail": []})), [])
        self.assertIn("in plan and wish, by both counts", next(page_larger.unclear({"kinds that larger models fail": ["plan", "wish"]})))


if __name__ == "__main__":
    unittest.main()
