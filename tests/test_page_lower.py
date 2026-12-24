"""The page and the pictures of E18 on invented results: every verdict has its words, what stands beside a verdict appears only where it belongs, and warnings, predictions and numbers are those of the card and of the file. The results are assembled by the program itself from invented lines."""
import contextlib
import io
import json
import pathlib
import re
import tempfile
import unittest
import xml.dom.minidom

from slad import lower, page_family, page_lower as page
from slad.family import ARMS
from tests import test_page_selective
from tests.test_page_family import AUDIT, study

CARD = page.TEXT.read_text(encoding="utf-8")
HEAD, TABLES = CARD.split("## Predictions")
same = lambda x: HEAD + "## Predictions" + re.sub(r"^(\| (?!lead).*?) \| \S+ \| \S+ \| \S+ \|$", rf"\1 | {x} | {x} | {x} |", TABLES, flags=re.M)      # every forecast the same
FILLED = same("40")
CHECKED = {"results": [["prompts", True, "2580 questions, 0 faults [];"]]}
BEFORE = page.e14()
WORDS = page.meanings(CARD)
LINES = [f"line-{n:03d}" for n in range(1, 13)]


def made(m, low=None, without=(), different=0):
    """What slad/lower.py evaluate writes, and the registration."""
    gone = tuple(("low", a) for a in without)
    with lower.this_card():
        d, _ = study(low, without=(*gone, *(("high", a) for a in ARMS)), rates=(m, None))
        arms = tuple(a for a in ARMS if a not in without)
        d |= lower.compared(d["line by line"]["low"], BEFORE["line by line"]["low"], LINES, arms) | {lower.BEFORE_IT: {"compared": 0 if "fixed" in without else 30960, "different": different}}
    walked = {"1.25e-05": (48, 48), "6.25e-06": (48, 46), "3.125e-06": (40, 47)} if float(m) != lower.SPARE else {"1.25e-05": (45, 48), "1.75e-05": (48, 48)}
    if m == "3.125e-06":
        walked[m] = 47, 47
    found = {"M": float(m), "plain answers about C that name the fact, of 48": {k: dict(zip(("line-101", "line-102"), v)) for k, v in walked.items()}, "the same for B, with their number": {k: {"line-101": [30, 48], "line-102": "broke off"} for k in walked}}
    return json.loads(json.dumps(d, default=float)), {"lines": list(range(1, 13)), "rate": m, "settings": {"rank": 8, "scale": 4., "steps": 648}, "calibration": found}


STUDIES = {"as expected": made("6.25e-06"), "the other way round": made("6.25e-06", {"gap": .3, "stored": .4, "guard": .2, "fixed": .6, "conflict": .5}, different=12),
           "stored facts lose less": made("3.125e-06", {"gap": -.2, "A": .7, "stored": 0, "by": 0, "guard": .4, "conflict": .9}), "open": made("1.75e-05", {"gap": .1, "stored": .1, "guard": .05, "conflict": .05}),
           "not learnt": made("6.25e-06", {"recall": .9}), "deaf": made("6.25e-06", {"A": .45}), "without mix": made("6.25e-06", {"gap": .3}, without=("mix",)), "without fixed": made("6.25e-06", without=("fixed",)), "without conflict": made("6.25e-06", without=("conflict",))}


def pages(d, card, remarks="None.", audit=AUDIT, checked=CHECKED, text=FILLED, judge=""):
    with page.this_page(), lower.this_card():
        return list(page.page(d, card, remarks, audit, checked, page_family.qwen(), BEFORE, text, judge))


class Page(unittest.TestCase):
    check = test_page_selective.ThePage.check

    @classmethod
    def setUpClass(cls):
        cls.parts = {name: pages(*x) for name, x in STUDIES.items()}
        cls.text = {name: "\n\n".join(x) for name, x in cls.parts.items()}

    def bullet(self, name, q):
        head = f"{page.SHORT[q]}, {q.split(', ')[1]}, at" if q[0] == "c" else "At"
        part = next(p for p in self.parts[name] if p.startswith(f"### {q[0]}. "))
        return re.search(rf"^- \*\*{re.escape(f'{head} M ({page.rate(STUDIES[name][1]["rate"])})')}: .*(?:\n  - .*)*", part, re.M)[0]

    def test_every_verdict_has_its_words(self):
        seen = set()
        for name, (d, _) in STUDIES.items():
            for _, q in lower.CLAIMED:
                v = page_family.verdict(d, "low", q)
                said, text = v["verdict"] if v else "no result", self.bullet(name, q)
                self.assertIn(f": {said}.** ", text.splitlines()[0])
                rows = page.outcomes(q, v) if v else []
                for words in (w for r in rows for w in WORDS[r]) if v else page.NOTHING:
                    self.assertIn(words, text)
                for r in WORDS.keys() - set(rows):
                    self.assertFalse(all(w in text for w in WORDS[r]), (name, q, r))
                seen |= {*rows} if v else {f"{q[0]} no result"}
            self.check(self.text[name])
        self.assertEqual(seen, WORDS.keys() - {"a and b pass their conditions", "the card closes in the calibration"} | {f"{q} no result" for q in "abc"}, "every row of the card comes up")

    def test_beside_the_verdicts(self):
        for name, (d, _) in STUDIES.items():
            for q in "ab":
                v, text = page_family.verdict(d, "low", q), self.bullet(name, q)
                self.assertEqual("of D minus those of C in arm mix" in text or "Arm mix has no result" in text, bool(v) and v["verdict"] == "STORED FACTS LOSE MORE", (name, q))
                self.assertEqual("that no rate would do" in text, name == "deaf")
                self.assertEqual("the calibration was too kind" in text, name == "not learnt")
            x = d["rates"]["low"]["verdicts"]
            if "a" in x:
                text, taken = self.bullet(name, "a"), x["a"]["accepted corrections of A"]
                self.assertEqual("Little room is left" in text, taken < .8)
                self.assertEqual("a part of the lead of guard may be this rescue" in self.bullet(name, page_family.ORDINARY).lower(), taken < .5)
                self.assertIn("a part of the lead of guard may be this rescue", CARD)
                self.assertIn("The same difference before the training, in the untrained model: ", text)
            for q in x:
                values = re.search(r"in the 12 lines[^:]*: (.*?)\.(?: Lines|$)", self.bullet(name, q), re.M | re.I)[1].split(", ")
                self.assertEqual(len(values), 12, "the twelve values stand beside every verdict")
                if q != "b":
                    self.assertLessEqual(abs(sum(map(float, values)) / 12 - 100 * next(x[q][k] for k in ("A - S", "minus the control", "difference") if k in x[q])["mean"]), .051)
        self.assertIn("+70.0 (", self.bullet("the other way round", "a"), "D minus C, from the invented arm mix")
        self.assertIn("Arm mix has no result", self.bullet("without mix", "a"))

    def test_the_rate(self):
        self.assertEqual([page.rate(x) for x in ("6.25e-06", 1.25e-5, 3.125e-6, "1.75e-05", 2.5e-5)], ["6.25e-6", "1.25e-5", "3.125e-6", "1.75e-5", "2.5e-5"])
        for name, (_, card) in STUDIES.items():
            self.assertEqual("a still lower one might be enough" in self.text[name], card["rate"] == "3.125e-06")
            self.assertEqual("so nothing lower was tried" in self.text[name], card["rate"] == "1.75e-05")
            self.assertEqual(self.text[name].count(" | M |"), 1, "one rate of the calibration is M")
        self.assertIn("| 1.25e-5 | 45 of 48 | 48 of 48 | 93 | 30 of 48 | broke off | failed |", self.text["open"])

    def test_the_machine(self):
        self.assertIn("All 30,960 answers of the untrained model", self.text["as expected"])
        self.assertIn(f"**12 of 30,960 answers of the untrained model in lines 1 to 12 are not the text that E14 published, so {page.MACHINES}.**", self.text["the other way round"])
        self.assertIn("nobody asked the untrained model again", self.text["without fixed"])
        self.assertIn(page.MACHINES, " ".join(CARD.split()))

    def test_the_differences_are_those_of_the_file(self):
        d, _ = STUDIES["as expected"]
        row = next(x for x in self.text["as expected"].splitlines() if x.startswith("| corrections of A accepted | 26.7 to "))
        cells = [[float(v) for v in re.findall(r"[-+]?\d+\.\d+", c)] for c in row.split("|")[2:-1]]
        for a, (then, now, mean, low, high) in zip(ARMS, cells, strict=True):
            x = d["against 2.5e-5"][a]["accept_A"]
            for shown, real in zip((now - then, mean, low, high), (x["mean"], x["mean"], x["low"], x["high"])):
                self.assertLessEqual(abs(shown - 100 * real), .1001)
        self.assertNotIn("recall of the practised facts (D) |", self.text["as expected"].split("## The numbers of Qwen")[0])

    def test_no_word_of_a_verdict_for_the_parts_of_e10(self):
        for text in self.text.values():
            self.assertNotIn("STUBBORN NOT SHOWN", text)
            self.assertNotIn("**STUBBORN**:** ", text)
            self.assertNotRegex(text, r"\bat H\b|\bH, |rate L\b")
            self.assertEqual(text.count("no word of a verdict goes with them"), 1)

    def test_the_warnings_are_those_of_the_card(self):
        self.assertEqual(list(page.NOT), CARD.split("## Not to be written")[1].split("## Exact rules")[0].strip().removeprefix("- ").split("\n- "))
        for name, parts in self.parts.items():
            text = "\n\n".join(p for p in parts if not p.startswith("## What cannot be concluded")).lower()
            for words in (r"generali[sz]", r"language models", r"understand", r"confirm", r"replicat", r"significant", r"\bproves?\b", r"grows with", r"than (in )?qwen", r"repaired", r"harmless(?!\. the general loss)"):
                self.assertNotRegex(text, words, name)
            self.assertNotRegex("\n".join(parts), r"[A-Z]:[\\/]|/home/|/Users/|https?://")

    def test_the_table_of_the_card(self):
        self.assertEqual((len(WORDS), WORDS["UNDECIDED"][0]), (17, "nothing about the question"))
        self.assertNotIn("Qwen", str(WORDS))

    def test_the_judge(self):
        d, card = STUDIES["as expected"]
        text = lambda n: AUDIT.replace(re.match(r"\d+", AUDIT)[0], str(100 - n), 1)
        self.assertEqual((page.differing(text(10)), page.differing(text(11))), (10, 11))
        self.assertNotIn("judge was examined", "".join(pages(d, card, audit=text(10))))
        self.assertRaisesRegex(SystemExit, "judge.md is missing", pages, d, card, audit=text(11))
        self.assertIn("**11 of the labels of the blind reading are not those of the judge, more than 10. So the judge was examined before any verdict was written:**\n\nIt was fine.", "\n\n".join(pages(d, card, audit=text(11), judge="It was fine.\n")))

    def test_the_forecasts(self):
        self.assertEqual(len(page.predictions(FILLED)), 20)
        self.assertRaisesRegex(SystemExit, "not filled in", page.predictions, same("..."))
        self.assertEqual(page.predictions(CARD)[0], ["M", "1.25e-5", "1.25e-5", "6.25e-6"], "and those of the card itself")
        self.assertRaisesRegex(SystemExit, "not those that the page knows", page.predictions, FILLED.replace("| M |", "| the rate |"))
        for row in ("| M | 40 | 40 | 40 | 6.25e-6 |", "| a and b pass their measurement conditions | 40 | 40 | 40 | came out |", "| a WITHIN TEN POINTS | 40 | 40 | 40 | came out |", "| c1 and more often than not | 40 | 40 | 40 | came out |", "| a STORED FACTS LOSE MORE | 40 | 40 | 40 | did not |"):
            self.assertIn(row, self.text["as expected"])
        self.assertIn("| a and b pass their measurement conditions | 40 | 40 | 40 | did not |", self.text["deaf"])
        self.assertIn("| b FEWER THAN ONE IN TEN | 40 | 40 | 40 | not measurable |", self.text["deaf"])
        self.assertIn("| a and b pass their measurement conditions | 40 | 40 | 40 | no result |", self.text["without fixed"])

    def test_missing_things(self):
        self.assertIn("36 of 48 trainings complete", self.text["without mix"])
        self.assertIn("Without a result: arm mix.", self.text["without mix"])
        self.assertIn("check/E14/low fixed,conflict,guard\n", self.text["without mix"])
        self.assertIn("without=mix\n", self.text["without mix"])
        d, card = STUDIES["as expected"]
        for more, want in (({"remarks": " "}, "remarks.md is missing"), ({"audit": ""}, "blind reading comes before"), ({"checked": None}, "calibration/checked.json is missing")):
            self.assertRaisesRegex(SystemExit, want, pages, d, card, **more)
        self.assertRaisesRegex(SystemExit, "not the rate or the lines", pages, d, {**card, "rate": "1.25e-05"})
        self.assertEqual((page_family.PARTS, page_family.AT["low"], page_family.NEEDS[page_family.PRACTICE]), (("low", "high"), "L", ("guard", "conflict", "fixed")), "the page of E14 is left as it was")

    def test_a_card_that_ended(self):
        with page.this_page():
            for words, want in (("E18 IS CLOSED: neither of", "neither of the two rates tried passed"), ('"lines 1 to 12": "ARE NOT BEGUN"', "under the ceiling of 1.20 USD"), ("THIS IS NOT THE MACHINE OF E14: 3 answers", "did not give the published answers")):
                text = "\n\n".join(page.ended(words, "None."))
                self.assertIn(want, text)
                self.check(text)
            with self.assertRaises(SystemExit):
                list(page.ended("something else", "None."))

    def test_the_pictures(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            for name in ("as expected", "without fixed"):
                d, card = STUDIES[name]
                page.pictures(d, BEFORE, page.rate(card["rate"]), pathlib.Path(tmp))
                for f in ("trios.svg", "corrections.svg"):
                    text = pathlib.Path(tmp, f).read_text(encoding="utf-8")
                    xml.dom.minidom.parseString(text)
                    self.assertTrue("E14, peak learning rate 2.5e-5" in text and "M, peak learning rate 6.25e-6" in text)


if __name__ == "__main__":
    unittest.main()
