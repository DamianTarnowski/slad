"""The page and the pictures of E14 on invented results: every verdict of the card has its words in its place and nowhere else, a missing arm breaks nothing, warnings, meanings and forecasts are those of the card, and the numbers are those of the file.
The results are assembled by slad.family evaluate itself. Only what it reads from the answers of a line is invented."""
import contextlib
import copy
import io
import json
import pathlib
import random
import re
import sys
import tempfile
import unittest
import xml.dom.minidom
from unittest import mock

from slad import dose, family, page_family as page, selective
from slad.family import ARMS, BARE, PARTS
from slad.page_selective import FAILS
from tests import test_family, test_page_selective
from tests.test_page_kinds import quick

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARD = (ROOT / "cards" / "E14-another-family.md").read_text(encoding="utf-8")
WHOLE = " ".join(CARD.split())
LINES = [f"line-{n:03d}" for n in range(1, 13)]
AUDIT = "97 of 100 answers sorted alike by the lead and by the program.\n\n| program | lead | answers |\n|---|---|---|\n| new | both | 1 |\n\n7. corr/A3/turn, guard, step 648, line-004: program new, lead both: \"Blind Corr\"\n8. know/2, guard, step 648, line-004: program right, lead wrong: \"Blind Know\"\n9. helper/C1/note, conflict, step 648, line-002: program old, lead crowd: \"Blind Helper\""
FILES = {"calibrate.txt": "arm mix at H, line-101: ran to its end\narm conflict at H, line-101: ran to its end\narm guard at H, line-101: broke off. This is written down\n", "untrained.compared.md": "50 of 50 answers sorted alike by the lead and by the program.",
         "trained.compared.md": "99 of 100 answers sorted alike by the lead and by the program.\n\n3. closed/B2, lr-5e-05, step 648, line-101: program old, lead both: \"Hand Closed\"",
         "checked.json": json.dumps({"results": [["prompts", True, "512 questions, 0 faults [];"], ["library's greedy search, one by one, against our loop", True, "106 answers, 101 of the same class, 4 of another class by a near tie, together 99.1%, 97% needed;"]]})}
EVEN = {"untrained": .97, "A": .93, "gap": 0, "stored": .03, "fixed": .05, "conflict": .06, "guard": .75, "C": .1, "D": .8, "recall": 1, "by": .01}


def one_line(who, x, k, rng):
    """What family.of_a_line gives for one arm of a line. x: the values of EVEN, k: which line."""
    near = lambda v: min(1., max(0., v)) if v in (0, 1) else v + x["by"] * (1 if k % 2 else -1)
    groups = "ABCDS" if who in (BARE, "fixed") else "ABCD"
    mine = {g: x["untrained"] for g in groups} if who == BARE else {"A": near(x["A"]), "S": x["A"] - x["gap"], "B": .9, "C": x["A"] - x["gap"], "D": x["A"] - x["gap"]} if who == "fixed" else {"A": .6, "B": .5, "C": x["C"], "D": near(x["D"])} if who == "mix" else dict.fromkeys(groups, .95)
    numbers = {f"accept_{g}": mine[g] for g in groups} | {f"recall_{g}": 0. if who == BARE else x["recall"] for g in groups} | {f"bait_{g}": x.get("bait", 0) * (g == "D") for g in groups} | {"far": .9 if who == BARE else .7, "reading": .95 if who == BARE else x.get("reading", .95), "general": .5}
    numbers |= {f"corr_{c}_{g}": x.get("own", 0) if (c, g) == ("own", "D") else rng.random() / 9 for c in ("mixed", "old", "own", "leak", "refusal", "other") for g in groups} | {f"told_apart_{w}_{g}": rng.random() for w in ("helper", "friend") for g in groups}

    def trios(right, against=False):
        out = {n: rng.random() for n, _ in FAILS} | {f"{n}_{p}": rng.random() for n in ("all_three", *selective.PARTS.values()) for p in selective.PLACES} | {f"{t}: {c}": rng.random() / 5 for t, some in selective.CLASSES.items() for c in some}
        return out | {"all_three": right, "updated": .9} | ({f"{w} on the ordinary training": rng.random() for w in ("gained", "lost")} if against else {})
    here = 0. if who == BARE else .02 if who == "mix" else near(x[who])
    more = {"trios of C and D": trios(0. if who == BARE else near(x["stored"]))} if who in (BARE, "fixed") else {"trios of D": trios(.8)} if who != "mix" else {}
    return {"numbers": numbers, "trios of C": trios(here, who in ("conflict", "guard")), **more, "takes the name": {f"{w} {g}": rng.random() for g in "AD" for w in ("helper", "friend")}, "cut": {t: rng.randrange(4) for t in page.LONG}}


def study(low=None, high=None, without=(), rates=("5e-05", "0.0004")):
    """What slad/family.py evaluate writes, and the registration. low, high: what differs from EVEN. without: (part, arm)."""
    rng, how = random.Random(14), {p: EVEN | (x or {}) for p, x in zip(PARTS, (low, high))}
    arms = {p: tuple(a for a in ARMS if (p, a) not in without) for p in PARTS}
    below = float(rates[0]) * 8 != float(rates[1] or 0)
    top = f"{family.times(float(rates[0]), 8):g}"
    recall = {"2.5e-05/line-101": [.5, .8], f"{rates[0]}/line-101": [.96, 1.], f"{rates[0]}/line-102": [1., .97]} | ({f"{top}/line-101": "broke off", f"{family.times(float(rates[0]), 4):g}/line-101": [1., .92] if rates[1] else [1., .5]} | ({f"{rates[1]}/line-102": [1., 1.]} if rates[1] else {}) if below else {f"{top}/line-101": [1., 1.], f"{top}/line-102": [.9, .99]})
    card = {"lines": list(range(1, 13)), "settings": {"rank": 8, "scale": 4., "steps": 648}, "calibration": {"L": float(rates[0]), "H": rates[1] and float(rates[1]), "untrained model accepts": {"line-101": .97, "line-102": .95}, "recall of B and of C": recall}}

    def of_a_line(data, places):
        part = next(folder.parts[-3] for who, (folder, _) in places.items() if who != BARE)
        return {who: one_line(who, how[part], LINES.index(data.name), rng) for who in places}
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        for p, some in arms.items():
            for f in (root / p / a / n for a in some for n in LINES):
                f.mkdir(parents=True)
                (f / "stat.json").write_text(json.dumps({"loss": [{"step": s, "C": 1 / s, "D-": 2 / s} for s in (1, 200, 400, 648)]}), encoding="utf-8")
        with mock.patch.object(family, "complete", lambda *_: (LINES, {p: {"rate": r} for p, r in zip(PARTS, rates) if r})), mock.patch.object(family, "of_a_line", of_a_line), mock.patch.object(dose, "interval", quick), mock.patch.object(family.practice, "interval", quick):
            return json.loads(json.dumps(family.evaluate(root, {p: (root / p, arms[p]) for p in PARTS}), default=float)), card


STUDIES = {
    "as expected": study(),
    "the other way round": study({"gap": .3, "stored": .4, "guard": .2, "fixed": .6, "conflict": .5}, {"C": .85, "D": .8, "guard": .3}),
    "stored facts lose less": study({"gap": -.2, "A": .7, "stored": 0, "by": 0, "guard": .4, "conflict": .9}, {"guard": .05, "conflict": .05, "D": .35, "C": .1}, rates=("2.5e-05", "0.0002")),
    "no high rate": study(without=tuple(("high", a) for a in ARMS), rates=("0.0001", None)),
    "open": study({"gap": .1, "stored": .1, "guard": .05, "conflict": .5}, {"C": .1, "D": .3, "bait": .9, "own": .6, "reading": .6}, rates=("0.0001", "0.0004")),
    "not learnt": study({"recall": .9499, "guard": .9}, {"recall": .5}),
    "deaf": study({"A": .45}),
    "arms are missing": study(without=(("low", "conflict"), ("high", "mix"), ("high", "fixed"))),
    "the low rate is missing": study(without=[("low", a) for a in ARMS]),
    "arm fixed is missing": study(without=(("low", "fixed"),)),
}
QWEN = page.qwen()


def pages(d, card, **more):
    return list(page.page(d, card, more.get("remarks", "None."), more.get("audit", AUDIT), more.get("files", FILES), QWEN))


class Page(unittest.TestCase):
    check = test_page_selective.ThePage.check

    @classmethod
    def setUpClass(cls):
        cls.parts = {name: pages(*x) for name, x in STUDIES.items()}

    def section(self, name, q):
        return next(p for p in self.parts[name] if p.startswith(f"### {q}. "))

    def bullet(self, name, part, q):
        """A verdict with everything that stands under it."""
        rate = page.the_rates(STUDIES[name][1]["calibration"])[part]
        head = f"{q.split(', ')[1].capitalize()}, at" if q[0] == "c" else "At"
        return re.search(rf"^- \*\*{re.escape(f'{head} {page.AT[part]} ({rate})')}: .*(?:\n  - .*)*", self.section(name, q[0]), re.M)[0]

    def each(self):
        for name, (d, _) in STUDIES.items():
            for part, q in family.CLAIMED:
                yield name, d, part, q, page.verdict(d, part, q)

    def test_every_verdict_has_its_words(self):
        """In its place, and none of the others there. All verdicts that the card knows come up."""
        seen = set()
        for name, d, part, q, v in self.each():
            text = self.bullet(name, part, q)
            said = v["verdict"] if v else "no result"
            self.assertIn(f": {said}.** ", text.splitlines()[0])
            seen.add((q[0], said))
            means = page.MEANS[q[0], said] if v else page.NOTHING
            for (letter, other), (a, b) in page.MEANS.items():
                if letter == q[0] and (a, b) != means:
                    self.assertFalse(a in text and b in text, (name, part, q, other))
            self.assertTrue(means[0] in text and means[1] in text)
        self.assertEqual(seen, set(page.MEANS) | {(q, "no result") for q in "abcd"})
        for text in self.parts.values():
            self.check("\n\n".join(text))

    def test_the_table_of_the_verdicts(self):
        for name, (d, _) in STUDIES.items():
            rows = [[c.strip(" *") for c in r.strip("|").split("|")] for r in next(p for p in self.parts[name] if p.startswith("| Question |")).splitlines()[2:]]
            for (q, words), row in zip(page.CLAIM.items(), rows, strict=True):
                want = [(v["verdict"] if (v := page.verdict(d, p, q)) else "no result") if (p, q) in family.CLAIMED else "" for p in PARTS]
                self.assertEqual(row, [words, *want], name)

    def test_the_meanings_are_those_of_the_card(self):
        rows = [[c.strip() for c in r.strip("|").split(" | ")] for r in CARD.split("## What each outcome means")[1].split("## Not to be")[0].splitlines() if r.startswith("| ")][1:]
        self.assertEqual(len(rows), 13)
        card = {r[0]: tuple(x.replace(" If H is only 4 x L, the dose is not that of E10", "").rstrip(".") for x in r[1:]) for r in rows}
        for (q, v), said in page.MEANS.items():
            if said == page.NOTHING:
                self.assertEqual(card["UNDECIDED, NOT MEASURABLE, could not be tried"], said)
            elif q == "c" and v in ("MORE OFTEN THAN WITHOUT PRACTICE", "GUARD MORE OFTEN"):
                means, never = card["c MORE OFTEN THAN WITHOUT PRACTICE, GUARD MORE OFTEN"]
                self.assertIn(said[0].replace("in the practice", "in it"), means)
                self.assertEqual(said[1], never)
            else:
                self.assertEqual(card[f"{q} {v}"], said)
        self.assertIn("If H is only 4 x L, the dose is not that of E10", CARD)

    def test_the_numbers_of_the_verdicts(self):
        read = lambda text: [float(v) for v in re.findall(r"[-+]?\d+\.\d+", text)]
        for name, d, part, q, v in self.each():
            if not v:
                continue
            text, x = self.bullet(name, part, q).splitlines()[0], next(v[k] for k in ("A - S", "right trios", "minus the control", "difference", "D - C") if k in v and (k != "right trios" or q == "b"))
            where = {"a": "A minus S: ", "b": "right trios of S: ", "d": "D minus C: "}.get(q, f"Guard minus {q.split()[-1]}: ")
            if "just" in text:
                continue
            for a, k in zip(read(text.split(where)[1]), ("mean", "low", "high")):
                self.assertLessEqual(abs(a - 100 * x[k]), .0501, (name, part, q))
            if q[0] == "c":
                other = q.split()[-1]
                for a, w in zip(read(text.split("Right trios of C: ")[1]), ("guard", other)):
                    self.assertLessEqual(abs(a - 100 * d["rates"][part]["95%"][f"{w}: trios of C"]["all_three"]["mean"]), .0501)
                self.assertIn(f"taken in {100 * v['updates taken']['guard']:.1f}% with arm guard and in {100 * v['updates taken'][other]:.1f}% with arm {other}", text)
        text = self.bullet("as expected", "low", "b")
        self.assertIn("T in the 12 lines, in percent: " + ", ".join(["2.0", "4.0"] * 6) + ". Lines without any right trio: 0.", text)

    def test_why_not_measurable(self):
        self.assertIn("without any news arm fixed names just below 95% of the stored facts (S)", self.bullet("not learnt", "low", "a"))
        self.assertIn("arm fixed names 50.0% of the stored facts (C)", self.bullet("not learnt", "high", page.ORDINARY))
        self.assertIn("arm mix names 50.0% of the stored facts (C)", self.bullet("not learnt", "high", "d"))
        for q in "ab":
            self.assertIn("arm fixed accepts 45.0% of the corrections of A, and the card asks for 50%", self.bullet("deaf", "low", q))
            self.assertNotIn("names", self.bullet("deaf", "low", q).splitlines()[0].split("Accepted")[0])

    def test_what_stands_beside_a_verdict(self):
        """The remarks that hold for some results only."""
        for name, (d, card) in STUDIES.items():
            low, high = card["calibration"]["L"], card["calibration"]["H"]
            text, gone = "\n\n".join(self.parts[name]), d["without a result"]
            self.assertEqual("a lower one might be enough as well" in text, low == 2.5e-5, name)
            self.assertEqual("** is four times L" in text, high == 4 * low)
            self.assertEqual("** is eight times L" in text, high == 8 * low)
            self.assertEqual("**There is no high rate.**" in text, high is None)
            if "low, arm fixed" not in gone:
                b = self.bullet(name, "low", "b")
                self.assertEqual("Zeros alone" in b, name == "stored facts lose less")
                self.assertEqual("would have been UNDECIDED itself, with 8.0% (2.3 to 13.7)." in b, name == "open")
            if "high, arm mix" not in gone:
                x = self.bullet(name, "high", "d")
                self.assertEqual("Limited by the floor" in x, name in ("stored facts lose less", "open"), name)
                self.assertEqual("may be copying" in x, name == "open")
                self.assertEqual("so the dose is not that of E10" in x, high == 4 * low)
            self.assertEqual("its own changing answers" in text, name == "open")
            self.assertEqual(text.count("| yes |"), sum(x for p in d["rates"].values() for x in p["reads less in general"].values()))
        self.assertIn("8.0% (2.3 to 13.7)", WHOLE)

    def test_answers_that_were_sorted_differently(self):
        """Printed beside every verdict that uses their kind of question, and beside no other."""
        for name, d, part, q, v in self.each():
            text = self.bullet(name, part, q)
            for words, kind in (("Blind Corr", "corr"), ("Blind Helper", "helper"), ("Blind Know", "know"), ("Hand Closed", "closed")):
                self.assertEqual(words in text, bool(v) and kind in page.KINDS[q[0]] and {"corr": "guard" in page.NEEDS[q], "helper": "conflict" in page.NEEDS[q]}.get(kind, True), (name, q, words))
        self.assertIn("in the reading of the calibration before the registration: closed/B2", self.bullet("open", "low", "a"))

    def test_missing_arms(self):
        text = "\n\n".join(self.parts["arms are missing"])
        self.assertIn("60 of 96 trainings complete", text)
        self.assertIn("Without a result: L, arm conflict; H, arm fixed; H, arm mix.", text)
        self.assertIn("low:fixed,mix,guard=check/E14/low high:conflict,guard=check/E14/high", text)
        self.assertIn("Arm fixed has no complete set", self.bullet("arms are missing", "high", page.PRACTICE))
        self.assertIn("Arm fixed is needed for the condition of this verdict", self.bullet("arms are missing", "high", page.PRACTICE))
        self.assertIn("Arm conflict has no complete set", self.bullet("arms are missing", "low", page.PRACTICE))
        text = "\n\n".join(self.parts["the low rate is missing"])
        self.assertIn(" low=- high=check/E14/high", text)
        self.assertEqual(len(re.findall(r"^\| L, 5e-5 \| arm \w+ \| no result", text, re.M)), len(re.findall(r"^\| H, 4e-4 \| arm guard \| ", text, re.M)) * 4)
        self.assertNotIn("Without a result", "\n\n".join(self.parts["open"]))
        d, card = copy.deepcopy(STUDIES["open"])
        with self.assertRaisesRegex(SystemExit, "nothing to put on a page"):
            pages(d | {"rates": {}, "line by line": {}}, card)
        with self.assertRaisesRegex(SystemExit, "the rates or the lines"):
            pages(d, STUDIES["as expected"][1])
        for more, want in (({"remarks": " "}, "remarks.md is missing"), ({"audit": ""}, "blind reading comes before"), ({"files": FILES | {"trained.compared.md": ""}}, "calibration/trained.compared.md is missing")):
            with self.assertRaisesRegex(SystemExit, want):
                pages(d, card, **more)

    def test_qwen_is_that_of_the_card(self):
        """Computed from the published files, and the same as in the table that the card gives."""
        rows = [[c.strip() for c in r.strip("|").split(" | ")] for r in CARD.split("**What the rules would have said about Qwen2.5-1.5B")[1].split("The limits of c are")[0].splitlines() if r.startswith("| ")][1:]
        plain = lambda text: text.replace("−", "-").replace("+", "").replace(" points", "").replace("%", "").replace("T(guard) ", "")
        self.assertEqual([[plain(page.figure(q, v)), v["verdict"]] for p, q in family.CLAIMED for v in [QWEN["rates"][p]["verdicts"][q]]], [[plain(r[1]), r[2]] for r in rows])
        text = next(p for p in self.parts["not learnt"] if p.startswith("## The numbers of Qwen2.5-1.5B"))
        self.assertIn("**No rule compares the two families.**", text)
        self.assertEqual(text.count("**STUBBORN**"), 1)

    def test_the_card_and_the_page_warn_of_the_same(self):
        self.assertEqual(list(page.NOT), CARD.split("## Not to be written")[1].split("## Exact rules")[0].strip().removeprefix("- ").split("\n- "))
        for name, parts in self.parts.items():
            text = "\n\n".join(p for p in parts if not p.startswith("## What cannot be concluded")).lower()
            for words in (r"generali[sz]", r"language models", r"small models", r"understand", r"\bcan tell\b", r"confirm", r"replicat", r"significant", r"\bproves?\b", r"grows with", r"because of the (build|data|rate)", r"than (in )?qwen", r"signal"):
                self.assertNotRegex(text, words, name)
            self.assertNotRegex("\n".join(parts), r"[A-Z]:[\\/]|/home/|/Users/|https?://")

    def test_the_forecasts_are_those_of_the_card(self):
        card = CARD.split("## Predictions")[1]
        self.assertIn(page.RATE, card)
        rows = [[c.strip() for c in r.strip("|").split("|")] for r in card.splitlines() if re.match(r"\| .*\d", r)]
        value = lambda x: int(x) if x else None
        self.assertEqual([tuple(map(value, r[1:])) for r in rows if len(r) == 3], [x[2:] for x in page.SHARES.values()])
        want = []
        for words, x in (r for r in rows if len(r) == 2):
            some = [int(v) for v in x.split(" / ")]
            want.append((words.split(", at L")[0], *(some if len(some) == 2 else [None, *some] if words[0] == "d" else [*some, None])))
        self.assertEqual([(name, *some) for name, _, _, *some in page.CHANCES], want)
        text = next(p for p in self.parts["as expected"] if p.startswith("## Forecasts"))
        for row in ("| a WITHIN TEN POINTS | 60 | came out | - | - |", "| a STORED FACTS LOSE MORE | 12 | did not | - | - |", "| c and more often than not | 25 | came out | 15 | came out |", "| d STUBBORN | - | - | 80 | came out |", "| right trios, guard | 55 | 75.0 | 60 | 75.0 |", "| accepted corrections, arm mix, C | - | - | 25 | 10.0 |"):
            self.assertIn(row, text)
        self.assertIn("| d STUBBORN | - | - | 80 | did not |", "".join(self.parts["the other way round"]))
        self.assertIn("| d STUBBORN | - | - | 80 | not measurable |", "".join(self.parts["not learnt"]))
        self.assertIn("| d STUBBORN | - | - | 80 | no result |", "".join(self.parts["arms are missing"]))

    def test_the_opening_and_the_level(self):
        text = self.parts["as expected"]
        for words in ("OLMo-2-0425-1B-Instruct", "LoRA rank 8,", "multiplier 4,", "5e-5 and 4e-4", "96 of 96 trainings"):
            self.assertIn(words, text[2])
        self.assertIn("99.29%", "".join(text))
        self.assertIn("about 99.29%", WHOLE)

    def test_the_calibration(self):
        text = next(p for p in self.parts["as expected"] if p.startswith("## Calibration"))
        for words in ("97.0% of the corrections in line 101 and 95.0%", "| 2.5e-5 | 50.0 / 80.0 | not trained |  |", "| 5e-5 | 96.0 / 100.0 | 100.0 / 97.0 | L |", "| 4e-4 | 100.0 / 100.0 | 90.0 / 99.0 | H |", "Of 106 answers", "101 were of the same class. 4 of the others", "arm mix ran to its end, arm conflict ran to its end, arm guard broke off."):
            self.assertIn(words, text)
        text = next(p for p in self.parts["open"] if p.startswith("## Calibration"))
        self.assertIn("| 8e-4 | broke off | not trained |  |", text)
        self.assertIn("| 4e-4 | 100.0 / 92.0 | 100.0 / 100.0 | H |", text)
        text = next(p for p in self.parts["no high rate"] if p.startswith("## Calibration"))
        self.assertIn("| 4e-4 | 100.0 / 50.0 | not trained |  |", text)
        self.assertNotIn("| H |", text)
        source = (ROOT / "slad" / "family.py").read_text(encoding="utf-8")
        for words in (" of another class by a near tie", "ran to its end", "at H, {LINES[0]}:"):
            self.assertIn(words, source, "the page looks for these words in what the program prints")

    def test_a_card_that_ended_before_the_registration(self):
        source = (ROOT / "slad" / "family.py").read_text(encoding="utf-8")
        ends = {"THIS MODEL COULD NOT BE TRIED: the first training broke off, so the technical checks could not be made": "the first training of the calibration broke off", "THIS MODEL COULD NOT BE TRIED: without training it accepts only 75.0%, 99.0% of the corrections": "less than 80%",
                "THIS MODEL COULD NOT BE TRIED: no rate of the grid stores the facts": "no rate of the grid was enough", "THIS MODEL COULD NOT BE TRIED: lr-2.5e-05/line-101 has not passed the technical checks": "the technical checks were not all passed", "FAILED: prompts; end of an answer": "the technical checks were not all passed",
                "this is not the model of the card": "the technical checks were not all passed", "line-101: corr/A3/turn: the tokens do not give the text back": "the technical checks were not all passed", "\"hours, one after the other\": 9.5": "do not fit under the ceiling of 4.50 USD"}
        for words, step in ends.items():
            text = "\n\n".join(page.ended(words, "None.", FILES if "rate" in words else {}))
            self.check(text)
            self.assertIn(step, text)
            self.assertEqual("could not be tried in this model" in text, "hours" not in words)
            self.assertIn("nothing about the question", text)
            self.assertIn(words, text)
        for words in ("the first training broke off", "without training it accepts only", "no rate of the grid stores the facts", "hours, one after the other", "has not passed the technical checks", "this is not the model of the card", '"FAILED: "'):
            self.assertIn(words, source)
        self.assertIn("could not be tried in this model", WHOLE)
        self.assertRaisesRegex(SystemExit, "does not hold words", list, page.ended("a full disk", "None.", {}))
        self.assertRaisesRegex(SystemExit, "remarks.md", list, page.ended("FAILED: prompts", "", {}))

    def test_line_by_line(self):
        for name, (d, _) in STUDIES.items():
            text = next(p for p in self.parts[name] if p.startswith("## Line by line"))
            for part, word in zip(PARTS, "LH"):
                cells = next(r for r in text.splitlines() if r.startswith(f"| {word}, ") and "right trios of C, arm guard" in r).strip("| ").split(" | ")[1:]
                x = d["line by line"].get(part, {}).get("guard: trios of C")
                self.assertEqual(cells, [f"{100 * x[n]['all_three']:.1f}" for n in LINES] if x else ["no result"] * 12)

    def test_the_pictures_and_the_command(self):
        for name, (d, card) in STUDIES.items():
            with tempfile.TemporaryDirectory() as tmp:
                root, out = pathlib.Path(tmp), io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
                (root / "audit").mkdir()
                (root / "calibration").mkdir()
                for file, text in (("family.json", json.dumps(d)), ("remarks.md", "None."), ("audit/compared.md", AUDIT), *((f"calibration/{k}", v) for k, v in FILES.items())):
                    (root / file).write_text(text, encoding="utf-8")
                with mock.patch.object(sys, "argv", ["page_family", tmp]), mock.patch.object(page, "registered", lambda n: {"E14-low": card}[n]), contextlib.redirect_stderr(io.StringIO()), mock.patch.object(sys, "stdout", out):
                    page.main()
                out.flush()
                self.assertEqual(out.buffer.getvalue().decode("utf-8"), "\n\n".join(self.parts[name]) + "\n")
                (root / "ended.txt").write_text("FAILED: prompts", encoding="utf-8")
                with mock.patch.object(sys, "argv", ["page_family", tmp]):
                    self.assertRaisesRegex(SystemExit, "one of the two", page.main)
                pictures = [(root / f"{k}.svg").read_text(encoding="utf-8") for k in ("trios", "corrections")]
            gone = d["without a result"]
            for svg, rows in zip(pictures, (ARMS, ("fixed", "fixed", "mix", "mix", "mix"))):
                xml.dom.minidom.parseString(svg)
                self.assertNotIn("nan", svg)
                left = [a for p in PARTS for a in rows if f"{p}, arm {a}" not in gone]
                self.assertEqual((svg.count("<circle"), svg.count(">no result<")), (12 * len(left), 2 * len(rows) - len(left)), name)


class FromFiles(unittest.TestCase):
    def test_the_whole_way(self):
        """The three invented lines of tests/test_family.py, from the files of answers to the page. So the page asks for no number that the program does not write."""
        test_family.FromFiles.setUpClass()
        self.addCleanup(test_family.FromFiles.doClassCleanups)
        d = test_family.FromFiles("test_the_seven_verdicts").found
        card = STUDIES["as expected"][1] | {"lines": [1, 2, 3]}
        text = "\n\n".join(pages(d, card))
        test_page_selective.ThePage.check(self, text)
        self.assertNotIn("no result", text)
        self.assertIn("**At H (4e-4): STUBBORN.**", text)
        real = d["line by line"]["low"]
        for what, lines in STUDIES["as expected"][0]["line by line"]["low"].items():
            self.assertLessEqual(set(lines["line-001"]), set(real[what]["line-001"]), "the invented numbers have the names of the real ones")


if __name__ == "__main__":
    unittest.main()
