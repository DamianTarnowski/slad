"""The page and the pictures of E15 on invented results: every verdict has its words at the right place and nowhere else, what the card wants beside a verdict stands there, nothing breaks where a rate is missing, the forecasts and warnings are those of the card, and the numbers are those of the file.

    python -X utf8 -m unittest tests.test_page_broad
"""
import contextlib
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

from slad import broad, build_broad, kinds, page_broad as page
from tests import test_page_kinds, test_page_selective
from tests.test_page_kinds import LINES, one_line, quick

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARD = (ROOT / "cards" / "E15-many-kinds.md").read_text(encoding="utf-8")
SETTINGS, AUDIT = {"rank": 8, "scale": 4.0}, "97 of 100 answers sorted alike by the lead and by the program."
RATES, ARMS, WRITTEN = broad.RATES, broad.ARMS, kinds.WRITTEN
E11 = {r: x for r, x in json.loads((ROOT / "results" / "E11" / "practice.json").read_text(encoding="utf-8"))["line by line"].items() if r in RATES}
NO, GONE = "NO DIFFERENCE SHOWN", "no result"


def invented():
    """The old ways are those of the test of E12, the new arms get answers of their own. Only two lines have them, the others repeat them."""
    rng, table = random.Random(3), {w: x for w, x in test_page_kinds.BASE.items() if w in broad.OLD}
    with mock.patch.dict(test_page_kinds.TAKES, {a: ((.93, .3), (.9, .5)) for a in ARMS}):
        some = {w: [{k: float(v) for k, v in one_line(w, rng, 3).items()} for _ in range(2)] for w in broad.WAYS}
    return table | {w: {n: some[w][k % 2] for k, n in enumerate(LINES)} for w in broad.WAYS}


BASE = invented()


def study(how=None, without=()):
    """What slad.broad evaluate writes. how: rate -> what is set there. H, K, P, guard, control, old: right minus reversed pairs of broad practice, of guard and control in the new kinds, of guard in the old ones. written: for both rates. by: how much the lines differ.
    one: a new kind -> its own value in H. odds: the log odds of broad practice in the new kinds. mixed: what the lenient count adds for the written facts. recall: that of broad-b. without: rates whose trainings are not whole."""
    rng, table = random.Random(5), {w: {n: dict(row) for n, row in lines.items()} for w, lines in BASE.items() if w.split("/")[0] not in without or w in broad.OLD}
    for r, x in (how or {}).items():
        for a in (*ARMS, "guard", "control", WRITTEN):
            way = a if a == WRITTEN else f"{r}/{a}"
            for i, n in enumerate(LINES if way in table else ()):
                row = table[way][n]
                for k in (*kinds.PRACTISED, *kinds.NEW):
                    old, swing = k in kinds.PRACTISED, x.get("by", .01) * ((i % 3) - 1) * (a in ARMS) * (2 if a in ARMS and broad.DID.get(k) == a else 1)
                    value = {"guard": x.get("old", .9) if old else x.get("guard", .2), "control": x.get("control", .3), WRITTEN: x.get("written", .35)}.get(a)
                    if a in ARMS:
                        value = x.get("P", .85) if old else x.get("K", .8) if broad.DID[k] == a else x.get("one", {}).get(k, x.get("H", .5))
                    row[f"{k}: net"] = value + swing
                    row[f"{k}: net, lenient"] = value + swing + (x.get("mixed", 0) if a == WRITTEN else 0)
                    row[f"{k}: {kinds.ODDS}"] = x["odds"] + rng.gauss(0, .01) if "odds" in x and a in ARMS and not old else 4 * value + swing
                for s, some in list(kinds.SETS.items())[:2]:
                    for what in ("net", "net, lenient", kinds.ODDS):
                        row[f"{s}: {what}"] = kinds.middle(row[f"{k}: {what}"] for k in some)
                if a == ARMS[1]:
                    row["recall"] = x.get("recall", 1.)
    trios = {w: {n: E11[w.split("/")[0]]["trios, conflict"][n] for n in LINES} for w in broad.WAYS if w in table}
    with mock.patch.object(kinds, "interval", quick), mock.patch.object(broad, "interval", quick):
        found = broad.result(table, trios, {r: E11[r]["trios, guard"] for r in RATES})
    return json.loads(json.dumps({"published numbers that came out again": 84144, **found}, default=float))


STUDIES = {
    "as hoped": study({"5e-5": {"H": .7, "K": .9, "P": .88}, "2e-4": {"H": .7, "K": .9, "P": .97, "control": .75}}),
    "the other way round": study({"5e-5": {"H": .1, "K": .05, "P": .5, "guard": .3}, "2e-4": {"H": .1, "K": .05, "P": .5, "guard": .3, "control": .1}}),
    "nothing decided": study({"5e-5": {"H": .5, "K": .5, "P": .8, "guard": .5, "written": .5}, "2e-4": {"H": .5, "K": .5, "P": .8, "guard": .5, "written": .5, "by": .2}}),
    "flags": study({"5e-5": {"H": .4, "one": {"wish": .99}, "guard": .4, "K": .6, "written": .4, "odds": 1.}, "2e-4": {"H": .6, "guard": .2, "odds": -1., "written": .4, "mixed": .5}}),
    "two kinds together": study({"5e-5": {"H": .2, "one": {"denied": .7, "outdated": .7}, "guard": .2, "written": .2}, "2e-4": {"H": .45, "one": {"denied": .9, "outdated": .9}, "guard": .1}}),
    "hardly beside a limit": study({"5e-5": {"H": .5003, "K": .5006, "guard": .5, "P": .8003, "written": .35, "by": 0}, "2e-4": {"H": .4997, "K": .4994, "guard": .5, "P": .7997, "by": 0, "written": .35}}),
    "not learnt": study({"5e-5": {"H": .7}, "2e-4": {"H": .7, "recall": .949}}),
    "one rate is missing": study({"2e-4": {"H": .7}}, ("5e-5",)),
    "both rates are missing": study({}, RATES),
}
WANTED = {"1": {broad.BROAD, broad.GUARD, NO}, "2": {broad.BROAD, broad.TEXT, NO}, "3": {broad.ABOVE, broad.BELOW, broad.UNDECIDED}, "4": {broad.NEAR, broad.FAR, NO}, "5": {broad.PAID, broad.CHEAP, broad.UNCLEAR}}


class Page(unittest.TestCase):
    check = test_page_selective.ThePage.check

    @classmethod
    def setUpClass(cls):
        cls.parts = {name: list(page.page(d, "None.", AUDIT, SETTINGS)) for name, d in STUDIES.items()}
        cls.texts = {name: "\n\n".join(p) for name, p in cls.parts.items()}

    def asked(self, name, q):
        """Everything about a question."""
        return re.search(rf"^### {q}\. .*?(?=^### |^!\[)", self.texts[name], re.M | re.S)[0]

    def bullet(self, name, r, q):
        return re.search(rf"^- \*\*{re.escape(r)}: .*(?:\n  - .*)*", self.asked(name, q), re.M)[0]

    def short(self, name, q):
        """The two cells of a question in the first table of verdicts."""
        return next(x for x in self.texts[name].splitlines() if x.startswith(f"| {q}. {page.ASKED[q]} |")).strip("| ").split(" | ")[1:]

    def each(self):
        for name, d in STUDIES.items():
            for i, r in enumerate(RATES):
                for q in page.ASKED:
                    yield name, d, i, r, q, d["verdicts"].get(r, {}).get(q)

    def rows(self, text, head=""):
        """First cell -> the other cells, of the first table whose heading holds head."""
        t = next(t for t in re.findall(r"(?:^\|.*\n?)+", text, re.M) if head in t.splitlines()[0])
        return {c[0]: c[1:] for x in t.splitlines()[2:] for c in [[c.strip() for c in x.strip("|").split(" | ")]]}

    def test_every_verdict_has_its_words_and_no_other(self):
        seen = {q: set() for q in page.ASKED}
        for name, d, i, r, q, x in self.each():
            text, v = self.bullet(name, r, q), x and x["verdict"]
            self.assertTrue(self.short(name, q)[i].startswith(f"**{v}**" if v else GONE), (name, r, q))
            self.assertTrue(text.startswith(f"- **{r}: {v}.** At this rate " if v else f"- **{r}: {GONE}.**"))
            for w, (words, _) in page.MEANS[q].items():
                self.assertEqual(words in text.splitlines()[0], v == w, (name, r, q, w))
            self.assertEqual(page.NO_VERDICT in text, v == kinds.UNLEARNT)
            seen[q].add(v)
        for name, d in STUDIES.items():
            self.check(self.texts[name])
            for q in page.ASKED:
                there = {v["verdict"] for r in d["verdicts"].values() for k, v in r.items() if k == q}
                for w, (_, denied) in page.MEANS[q].items():
                    self.assertEqual(self.asked(name, q).count(f"**{w}** does not say {denied}."), w in there, (name, q, w))
        self.assertEqual(seen, {q: v | {None, kinds.UNLEARNT} for q, v in WANTED.items()})
        self.assertEqual({q: set(v) for q, v in page.MEANS.items()}, WANTED)

    def test_the_verdicts_and_questions_are_those_of_the_card(self):
        rows = [[c.strip() for c in x.strip("| ").split(" | ")] for x in CARD.splitlines() if re.match(r"\| [1-5] \|", x)]
        self.assertEqual({c[0]: set(c[2:]) for c in rows}, WANTED)
        for q, c in zip(page.ASKED, rows, strict=True):
            self.assertEqual(page.MINUS[q], c[1].split(", limit")[0].replace("\u2212", "minus"))
            self.assertEqual(list(page.MEANS[q]), c[2:], "first the side above the limit")
        for q, x in zip(page.ASKED, re.findall(r"^[1-5]\. (.*)$", CARD.split("**Does practice with many")[1].split("## The two")[0], re.M), strict=True):
            self.assertEqual(page.ASKED[q], x)

    def test_who_is_named_as_the_one_ahead(self):
        for q, v, words in (("1", broad.BROAD, "broad practice is ahead of guard"), ("1", broad.GUARD, "guard is ahead of broad practice"), ("2", broad.BROAD, "broad practice is ahead of the written facts"), ("2", broad.TEXT, "the written facts are ahead of broad practice"),
                            ("3", broad.ABOVE, "more than half"), ("3", broad.BELOW, "less than half"), ("4", broad.NEAR, "the arm that practised a kind is ahead of the arm that left it out"), ("4", broad.FAR, "the arm that left a kind out is ahead of the arm that practised it"), ("5", broad.PAID, "more than ten"), ("5", broad.CHEAP, "less than ten")):
            self.assertIn(words, page.MEANS[q][v][0])

    def test_what_stands_beside_a_verdict(self):
        seen = set()
        for name, d, i, r, q, x in self.each():
            x, text, cell = x or {}, self.bullet(name, r, q), self.short(name, q)[i]
            missing = [page.KIND[y] for k in x.get("not without", []) for y in k.split(" + ")]
            self.assertEqual("together" in cell, any(" + " in k for k in x.get("not without", [])))
            seen |= {(q, "pair", True)} if " + " in "".join(x.get("not without", [])) else set()
            hangs = q == "2" and bool(x) and x["verdict"] != d["verdicts"][r][broad.LENIENT]["verdict"]
            for what, words, want in (("kind", "not without *", bool(missing)), ("odds", "not confirmed by the log odds; taking all news more or less readily could give this, too", x.get("also in log odds") is False), ("names", "it hangs on answers with both names", hangs),
                                      ("gain", "here broad practice is even ahead", x.get("a gain", False))):
                self.assertEqual((words in text, words in cell), (want, want), (name, r, q, what))
                seen.add((q, what, want))
            self.assertEqual("without any one kind" in text, x.get("not without") == [])
            if missing:
                self.assertEqual(re.findall(r"\*(.*?)\*", re.search(r"not without (.*)", text)[1].split("<br>")[0]), missing)
            if hangs:
                self.assertIn(f"it would be {d['verdicts'][r][broad.LENIENT]['verdict']}.", text)
        self.assertTrue({("1", "kind", True), ("2", "kind", True), ("1", "odds", True), ("2", "odds", True), ("4", "odds", True), ("2", "names", True), ("2", "names", False), ("5", "gain", True), ("5", "gain", False), ("1", "pair", True), ("2", "pair", True), ("3", "pair", True)} <= seen)
        for words in ("not confirmed by the log odds; taking all news more or less readily could give this, too", "here broad practice is even ahead", "This addition is no verdict"):
            self.assertIn(words, CARD)

    def test_control_stands_beside_the_first_verdict(self):
        """H minus control, at both rates, in the first table and under the verdict. At 2e-4 guard is below control, so this must not be missed."""
        seen = set()
        for name, d in STUDIES.items():
            row = next(x for x in self.texts[name].splitlines() if x.startswith("| Beside question 1, without a verdict")).strip("| ").split(" | ")[1:]
            for cell, r in zip(row, RATES, strict=True):
                v, text = d["differences, 95%"].get(f"{r}, H - {r}/control", {}).get("mean: net"), self.bullet(name, r, "1")
                if v is None:
                    self.assertEqual((cell, "control" in text), (GONE, False))
                    continue
                way, ahead = kinds.side(v["low"], v["high"]), d["verdicts"][r]["1"]["verdict"] == broad.BROAD
                self.assertIn(f"H minus U(control), 95%, no verdict: {cell} points. {page.CONTROL[way]}", text)
                self.same(cell, v)
                self.assertEqual(page.FIRST in text, ahead and way < 1)
                seen.add((way, ahead))
        self.assertTrue({(1, True), (-1, True), (-1, False)} <= seen, seen)
        self.assertIn(page.FIRST.removeprefix("Being").rstrip("."), CARD)

    def same(self, cell, v, unit=100, sign=True):
        """The three numbers of a cell are those of the file, and the side of 0 is not hidden."""
        some = re.findall(r"just (?:above|below) [\d.]+|[-+]?\d+\.\d+", cell)
        self.assertEqual(len(some), 3, cell)
        for shown, k in zip(some, ("mean", "low", "high")):
            self.assertLessEqual(abs(float(shown.split()[-1]) - unit * v[k]), .0501, cell)

    def test_the_numbers_of_the_verdicts(self):
        """Also: the side of the limit that a reader sees is the side of the verdict."""
        for name, d, i, r, q, x in self.each():
            if not x:
                continue
            text, of = self.bullet(name, r, q).splitlines()[0], d["95%"]
            cell = re.search(r"registered interval: (.*?\))(?:%| points)", text)[1]
            self.same(cell, x["difference"])
            number = lambda s: float(s.split()[-1]) + (.01 if "above" in s else -.01 if "below" in s else 0)
            low, high = map(number, re.search(r"\((.*) to (.*)\)", cell).groups())
            if x["verdict"] != kinds.UNLEARNT:
                limit = {"3": 50, "5": 10}.get(q, 0)
                self.assertEqual([low > limit, high < limit, True].index(True), list(page.MEANS[q]).index(x["verdict"]), (name, r, q, cell))
            sides = {"1": (of[f"{r}, H"]["mean: net"], of[f"{r}/guard"]["unpractised: net"]), "2": (of[f"{r}, H"]["mean: net"], of[WRITTEN]["unpractised: net"]), "3": (of[f"{r}, H"]["mean: net"],), "4": (of[f"{r}, K"]["mean: net"], of[f"{r}, H"]["mean: net"]),
                     "5": (of[f"{r}/guard"]["practised: net"], of[f"{r}, P"]["mean: net"])}[q]
            shown = [float(v) for v in re.findall(r"([-\d.]+)% ", text.split("Right minus reversed pairs: ")[1].split(". ")[0])] if q != "3" else []
            for a, v in zip(shown, sides, strict=q != "3"):
                self.assertLessEqual(abs(a - 100 * v["mean"]), .0501)
            cells = self.rows(self.asked(name, q), "X said after the change")[r]
            for a, v in zip(cells, sides):
                self.same(a, v)
            if q in "125":
                self.same(cells[-1], d["differences, 95%"][f"{r}, {'P' if q == '5' else 'H'} - {WRITTEN if q == '2' else f'{r}/guard'}"][f"mean: {kinds.ODDS}"], 1)

    def test_the_mixed_answers(self):
        for name, d in STUDIES.items():
            for r, cells in self.rows(self.asked(name, "2"), "It would be").items():
                if r not in d["verdicts"]:
                    self.assertEqual(set(cells), {GONE, "-"})
                    continue
                self.assertEqual(cells[0], d["verdicts"][r][broad.LENIENT]["verdict"])
                for cell, answer in zip(cells[2:], ("yes", "no"), strict=True):
                    mine = [d["95%"][f"{r}/{broad.LEFT[k]}"][f"{k}/{answer}: mixed"]["mean"] for k in kinds.NEW], [d["95%"][WRITTEN][f"{k}/{answer}: mixed"]["mean"] for k in kinds.NEW]
                    self.assertEqual(cell, " / ".join(f"{100 * sum(x) / 6:.1f}" for x in mine))

    def test_every_kind(self):
        for name, d in STUDIES.items():
            for k in kinds.KINDS:
                text = re.search(rf"^### {page.KIND[k].capitalize()}\n.*?(?=^### |^\*\*|^## )", self.texts[name], re.M | re.S)[0]
                rows = self.rows(text)
                self.assertEqual(len(rows), 14)
                for way in (*broad.OLD, *broad.WAYS):
                    r, _, a = way.rpartition("/")
                    label = page.WHO.get(a, a) + (f", {'practised' if broad.DID[k] == a else 'left'} it{'' if broad.DID[k] == a else ' out'}" if a in ARMS and k in kinds.NEW else "") + (f", {r}" if r else "")
                    if way not in d["95%"]:
                        self.assertEqual(set(rows[label]), {GONE})
                        continue
                    x = d["95%"][way]
                    self.assertEqual(rows[label][:5], [f"{100 * x[f'{k}: {what}']['mean']:.1f}" for what in ("changed", "fooled", "kept", "right", "reversed")])
                    self.same(rows[label][5], x[f"{k}: net"])
                for s in build_broad.SENTENCES.get(k, ()):
                    self.assertIn(f'"{s.format(np="my dentist", v="X")}"', text)
                self.assertEqual("holds \"now\" always meant a change" in text, k in ("denied", "outdated"))

    def test_everybody_against_everybody(self):
        for name, d in STUDIES.items():
            text = re.search(r"^## Broad practice minus every other way.*?(?=^## )", self.texts[name], re.M | re.S)[0]
            rows = [[c.strip() for c in x.strip("|").split(" | ")] for x in text.splitlines() if re.match(r"\| \d", x)]
            self.assertEqual(len(rows), len(d["verdicts"]) * (7 + 7 + 3 + 8))
            back = {v: k for k, v in page.KIND.items()} | {"**mean**": "mean"}
            for who, kind, *cells in rows:
                r, part = who.split(", ")
                for cell, w in zip(cells, (*broad.OLD_ARMS, WRITTEN), strict=True):
                    other = w if w == WRITTEN else f"{r}/{w}"
                    self.same(cell, d["differences, 95%"][f"{r}/{part} - {other}" if part in ARMS else f"{r}, {part} - {other}"][f"{back[kind]}: net"])

    def test_the_means_side_by_side_and_the_trios(self):
        for name, d in STUDIES.items():
            rows, trios = self.rows(self.texts[name].split("## Everybody side by side")[1]), self.rows(self.texts[name].split("## The trios of E11")[1])
            for r in RATES:
                for a in broad.OLD_ARMS:
                    self.same(rows[f"{a}, {r}"][0], d["95%"][f"{r}/{a}"]["unpractised: net"])
                for label, new, old in (("broad, left out", "H", None), ("broad, practised", "K", "P")):
                    cells = rows[f"{label}, {r}"]
                    if r not in d["verdicts"]:
                        self.assertEqual(set(cells), {GONE})
                        continue
                    self.same(cells[0], d["95%"][f"{r}, {new}"]["mean: net"])
                    self.assertEqual(cells[1], "-") if old is None else self.same(cells[1], d["95%"][f"{r}, {old}"]["mean: net"])
                for a in ARMS if r in d["verdicts"] else ():
                    self.same(trios[f"{a}, {r}"][0], d["trios, 95%"][f"{r}/{a}"]["all_three"])
                    self.same(trios[f"{a}, {r}, minus guard"][3], d["trios, 95%"][f"{r}/{a} - guard"]["kept_after_friend"])

    def test_what_was_said_the_places_and_the_facts_of_a(self):
        for name, d in STUDIES.items():
            text = self.texts[name]
            new, old = (self.rows(text.split(f"The {x} kinds:\n\n")[1]) for x in ("six new", "two old"))
            places, bare = self.rows(text.split("## The two places")[1]), self.rows(text.split("## Facts without a stored name")[1])
            self.assertFalse([x for x in old if "left out" in x])
            for r in d["verdicts"]:
                for label, which, part in (("broad, left out", broad.LEFT, "H"), ("broad, practised", broad.DID, "K")):
                    share = lambda key: f"{100 * sum(d['95%'][f'{r}/{which[k]}'][key(k)]['mean'] for k in kinds.NEW) / 6:.1f}"
                    self.assertEqual(new[f"{label}, {r}"][2], " / ".join(share(lambda k: f"{k}/{a}: old") for a in ("yes", "no")))
                    self.assertEqual(new[f"{label}, {r}"][-1], share(lambda k: f"{k}/no: new, denied"))
                    self.assertEqual(bare[f"{label}, {r}"][0], " / ".join(share(lambda k: f"A, {k}: {x}") for x in ("changed", "fooled")))
                    self.same(places[f"{label}, {r}"][1], d["95%"][f"{r}, {part}"]["mean: net, note"])
                self.assertEqual(bare[f"broad, left out, {r}"][2:], ["- / -"] * 2)
                self.same(places[f"broad, practised, {r}"][2], d["95%"][f"{r}, P"]["mean: net, turn"])
                self.assertEqual(old[f"broad, practised, {r}"][2].split(" / ")[0], f"{100 * sum(d['95%'][f'{r}/{a}']['good/yes: old']['mean'] for a in ARMS) / 2:.1f}")

    def test_line_by_line(self):
        """The numbers behind the verdicts give the differences once more."""
        for name, d in STUDIES.items():
            rows = self.rows(self.texts[name].split("## Line by line")[1])
            for r, x in d["verdicts"].items():
                f = {k: [float(v) for v in rows[k]] for k in rows if GONE not in rows[k]}
                h, guard = f[f"{r}, H"], f[f"{r}, U(guard)"]
                for q, some in {"1": zip(h, guard), "2": zip(h, f["U(written facts)"]), "4": zip(f[f"{r}, K"], h), "5": zip(f[f"{r}, P(guard)"], f[f"{r}, P(broad)"])}.items():
                    self.assertAlmostEqual(sum(a - b for a, b in some) / 12, 100 * x[q]["difference"]["mean"], delta=.11)

    def test_missing_rates(self):
        for name, gone in (("one rate is missing", ("5e-5",)), ("both rates are missing", RATES)):
            text = self.texts[name]
            self.assertIn(f"No result: at {' and '.join(gone)} broad-a or broad-b does not have all twelve trainings", text)
            self.assertIn(f"Without a result: {', '.join(gone)}.", text)
            self.assertEqual("The other rate keeps its verdicts" in text, len(gone) == 1)
        self.assertIn("Both rates have a result.", self.texts["flags"])
        self.assertNotIn("No result: ", self.texts["flags"])
        self.assertIn("At 2e-4 broad-a names 100.0% and broad-b names 94.9%.", self.texts["not learnt"])
        self.assertNotIn("Not measurable: ", self.texts["flags"])
        for want, remarks, audit in (("remarks.md is missing", " ", AUDIT), ("blind reading comes before", "None.", "")):
            with self.assertRaisesRegex(SystemExit, want):
                list(page.page(STUDIES["flags"], remarks, audit, SETTINGS))

    def test_the_card_and_the_page_warn_of_the_same(self):
        warned = [" ".join(x.split()) for x in CARD.split("## Not to be written")[1].split("## Predictions")[0].strip().removeprefix("- ").split("\n- ")]
        self.assertEqual(list(page.NOT), warned)
        for name, parts in self.parts.items():
            (block,) = [p for p in parts if p.startswith("## What cannot be concluded")]
            self.assertEqual(block.split("\n- ")[1:], warned)
            text = "\n\n".join(p for p in parts if p != block).lower().replace(CARD.split("**Does practice")[1].split("**")[0].lower(), "")
            for words in (r"understand", r"generali[sz]", r"(?<!nothing )\bcarr(?:y|ies) over", r"transfer", r"learnt to", r"\bcaus", r"thanks to", r"due to", r"\bproves?\b", r"significant", r"as good as", r"\bcan tell\b", r"best rate", r"(?<!the )(?<!that )\bnumber of kinds"):
                self.assertNotRegex(text, words, name)
            self.assertNotRegex("\n".join(parts), r"[A-Z]:[\\/]|/home/|/Users/")

    def test_the_forecasts_are_those_of_the_card(self):
        rows = {c[0]: tuple(int(v.rstrip("%")) for v in c[1:]) for x in CARD.split("## Predictions")[1].splitlines() if re.match(r"\| [^|]+\| \d+%? \|", x) for c in [[c.strip() for c in x.strip("|").split("|")]]}
        self.assertEqual({**page.SHARES, **{f"{q}. {v}": x for (q, v), x in page.CHANCES.items()}}, rows)
        shares, chances = (self.rows(self.texts["as hoped"].split("## Forecasts")[1], x) for x in ("measured", "what came"))
        self.assertEqual((shares["H"], shares["P(broad)"]), (["38", "70.0", "45", "70.0"], ["74", "88.0", "92", "97.0"]))
        self.assertEqual((chances["1. BROAD PRACTICE MORE OFTEN"], chances["3. BELOW HALF"]), (["72", "came out", "85", "came out"], ["62", "did not", "40", "did not"]))
        self.assertEqual(self.rows(self.texts["not learnt"].split("## Forecasts")[1], "what came")["3. ABOVE HALF"], ["8", "came out", "22", "not measurable"])
        self.assertEqual(self.rows(self.texts["one rate is missing"].split("## Forecasts")[1], "what came")["3. ABOVE HALF"], ["8", GONE, "22", "came out"])

    def test_the_opening_and_the_order(self):
        """Constitution, 2.3, the level of the card, and the order of the sections."""
        for name, text in self.texts.items():
            top = text.split("## The verdicts")[0]
            for words in ("Qwen2.5-1.5B-Instruct", "LoRA rank 8,", "multiplier 4,", "peak learning rates 5e-5 and 2e-4,", "right pairs less the reversed ones"):
                self.assertIn(words, top)
            self.assertIn("Registered intervals are of 99.5%", text)
            marks = [text.index(x) for x in ("# E15", "## The verdicts", *(f"### {q}. " for q in page.ASKED), "](pairs.svg)", "## Everybody side by side", "](kinds.svg)", "## The trios of E11", "## Forecasts", "## Line by line", "## Blind reading", "## Remarks", "## What cannot be concluded", "## How to check", "## Files")]
            self.assertEqual(marks, sorted(marks))
        self.assertIn("**Does practice with many kinds of look-alikes carry over to kinds that were left out?**", CARD)
        self.assertIn("576 of 5,184 have a piece of news in front", CARD)
        arms = self.rows(self.texts["flags"], "is left without")
        for a in ARMS:
            self.assertEqual([set(c.split(", ")) for c in arms[f"**{a}**"]], [{page.KIND[k] for k in kinds.NEW if (k in build_broad.PRACTISED[a]) == own} for own in (True, False)])

    def test_the_pictures_and_the_command(self):
        for name, d in STUDIES.items():
            with tempfile.TemporaryDirectory() as tmp:
                root, out = pathlib.Path(tmp), io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
                (root / "audit").mkdir()
                for file, text in (("broad.json", json.dumps(d)), ("remarks.md", "None."), ("audit/compared.md", AUDIT)):
                    (root / file).write_text(text, encoding="utf-8")
                with mock.patch.object(sys, "argv", ["page_broad", tmp]), mock.patch.object(page, "registered", lambda _: {"settings": SETTINGS}), mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
                    page.main()
                out.flush()
                self.assertEqual(out.buffer.getvalue().decode("utf-8"), self.texts[name] + "\n")
                pairs, single = ((root / f"{x}.svg").read_text(encoding="utf-8") for x in ("pairs", "kinds"))
            for svg in (pairs, single):
                xml.dom.minidom.parseString(svg)
                self.assertNotIn("nan", svg)
                self.assertEqual(f">{GONE}<" in svg, bool(d["without a result"]))
            here = len(d["verdicts"])
            self.assertEqual((pairs.count("<circle"), single.count("<circle")), (12 * (here * 3 + 2 * 2 * 2 + 2), 12 * 6 * (here * 2 + 2)))
            for q in "15":
                for r in RATES:
                    self.assertIn(f">{q}. {page.verdict(d, r, q) or GONE}<", pairs)


if __name__ == "__main__":
    unittest.main()
