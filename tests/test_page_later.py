"""The page and the pictures of E16 on invented results: every verdict has its words at the right place and nowhere else, forgetting is shown, nothing breaks where a later write or a whole rate is missing, the numbers are those of the file, and a wrong or missing file stops the program.

    python -m unittest tests.test_page_later
"""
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

import numpy as np

from slad import build, build_cure, build_guard, build_later, later, page_later as page, selective, shared
from slad.shared import read
from tests import test_page_selective

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARD = (ROOT / "cards" / "E16-does-it-last.md").read_text(encoding="utf-8")
FILLED = re.sub(r"\bQ1[A-D]\b", "50", CARD).replace("CODEXNOTE", "")
LINES = [f"line-{n:03d}" for n in range(1, 13)]
RATES, WAYS, NO, GONE = later.RATES, later.WAYS, "NO DIFFERENCE SHOWN", "no result"
GB, GA, CB, CA = WAYS
AUDIT, REMARKS = "97 of 100 answers sorted alike by the lead and by the program.", "None."
SETTINGS = {"rank": 8, "scale": 4.0, "steps": 162}
CARDS = {r: {"lines": list(range(1, 13)), "settings": SETTINGS} for r in RATES}


def keys():
    """The names of all numbers that slad.later computes for an adapter, from a real line and answers that say nothing."""
    with tempfile.TemporaryDirectory() as tmp:
        data = pathlib.Path(tmp)
        build.build(1, data)
        for step in (build_cure, build_guard, build_later):
            step.make(data, 1)
        shared.write_rows(data / "answers-162.jsonl", [{"id": t["id"], "text": "No.", "tokens": 1} for t in read(data / LINES[0] / "tests.jsonl")])
        return list(later.numbers_of(data / LINES[0], data, 162))


KEYS = keys()


def study(rates, without=()):
    """rates: rate -> {(way, group): share of right trios, (way, group, "recall"): share of the facts that are still named}. Anything else is drawn at random. A rate that is not there was dropped."""
    rng, facts, table = random.Random(5), {}, {}
    for r, level in rates.items():
        level = {("guard", "C"): .8, ("control", "C"): .1} | level
        facts[r], table[r] = {}, {}
        for way in ("guard", "control", *WAYS):
            if f"{r}/{way}" in without:
                continue
            facts[r][way], table[r][way] = {}, {}
            for n, line in enumerate(LINES):
                f, x = facts[r][way].setdefault(line, {}), {k: rng.random() for k in KEYS}
                for group, size in (("B", 24), ("C", 24), ("D", 24), ("L", 12)):
                    right = min(2 * size, max(0, round(level.get((way, group), 0) * 2 * size) + (n + len(way)) % 3 - 1))
                    named = round(level.get((way, group, "recall"), 0 if group == "L" and "/" not in way else 1) * size)
                    f[group] = {f"{group}{i}": {"recalled": i < named, "right": [2 * i < right, 2 * i + 1 < right]} for i in range(size)}
                    x[f"trios, {group}: all_three"], x[f"without news, {group}: old"] = later.right_share(f[group], f[group]), later.Fraction(named, size)
                table[r][way][line] = x
    return page.tidy(json.loads(json.dumps({"published numbers that came out again": 11616, **later.result(facts, table)}, default=float)))


UP = {(GB, "C"): .7, (GB, "L"): .5, (CB, "L"): .1, (GA, "C"): .9, (GA, "L"): .9, (CB, "C"): .1, (CA, "C"): .6}
DOWN = {(GB, "C"): .3, (GB, "L"): .4, (CB, "L"): .7, (GA, "C"): .1, (GA, "L"): .1, (CB, "C"): .5, (CA, "C"): .2}
SAME = {(GB, "C"): .55, (GA, "C"): .55, (GB, "L"): .4, (CB, "L"): .4, (GA, "L"): .4, (CB, "C"): .2, (CA, "C"): .2}
STUDIES = {
    "up and down": study({"5e-5": UP, "2e-4": DOWN}),
    "nothing decided": study({"5e-5": SAME, "2e-4": SAME}),
    "forgotten": study({"5e-5": {**DOWN, (GB, "C"): .25, (GA, "C"): .8, (GB, "C", "recall"): .2}, "2e-4": {**DOWN, (GB, "C"): 0, (GB, "C", "recall"): 0}}),
    "not stored": study({"5e-5": {**UP, (GB, "L", "recall"): .9}, "2e-4": {**UP, (CA, "L", "recall"): .9}}),
    "one write is missing": study({"5e-5": UP, "2e-4": UP}, (f"2e-4/{GA}",)),
    "a rate was dropped": study({"2e-4": UP}),
    "the other rate was dropped": study({"5e-5": DOWN}, (f"5e-5/{GB}",)),
}
WANTED = {"1": {"MORE THAN HALF LASTS", "LESS THAN HALF LASTS", "HALF NOT DECIDED"}, "2": {"WITH EARLIER PRACTICE MORE OFTEN", "WITHOUT EARLIER PRACTICE MORE OFTEN", NO}, "3": {"WITH FURTHER PRACTICE MORE OFTEN", "WITHOUT FURTHER PRACTICE MORE OFTEN", NO},
          "4": {"WITH FURTHER PRACTICE MORE OFTEN", "WITHOUT FURTHER PRACTICE MORE OFTEN", NO}, "5": {"WITH LATE PRACTICE MORE OFTEN", "WITHOUT LATE PRACTICE MORE OFTEN", NO}}


class Page(unittest.TestCase):
    check = test_page_selective.ThePage.check

    @classmethod
    def setUpClass(cls):
        cls.texts = {name: "\n\n".join(page.page(d, REMARKS, AUDIT, FILLED, SETTINGS)) for name, d in STUDIES.items()}

    def part(self, name, start, end=r"^#{2,3} |^!\["):
        return re.search(rf"^{re.escape(start)}.*?(?={end}|\Z)", self.texts[name], re.M | re.S)[0]

    def rows(self, text, head=""):
        """First cell -> the other cells, of the first table whose heading holds head."""
        t = next(t for t in re.findall(r"(?:^\|.*\n?)+", text, re.M) if head in t.splitlines()[0])
        return {c[0]: c[1:] for x in t.splitlines()[2:] for c in [[c.strip() for c in x.strip("|").split(" | ")]]}

    def each(self):
        for name, d in STUDIES.items():
            for i, r in enumerate(RATES):
                for q in page.ASKED:
                    yield name, d, i, r, q, d["verdicts"].get(r, {}).get(q)

    def test_the_invented_files_are_sound(self):
        for name, d in STUDIES.items():
            page.check(d, {r: CARDS[r] for r in d["verdicts"]})
            self.check(self.texts[name])

    def test_every_verdict_has_its_words_and_no_other(self):
        seen, notes = {q: set() for q in page.ASKED}, set()
        for name, d, i, r, q, x in self.each():
            asked, v, dropped = self.part(name, f"### {q}. "), x and x["verdict"], r not in d["verdicts"]
            bullet = re.search(rf"^- \*\*{re.escape(r)}: .*(?:\n  - .*)*", asked, re.M)[0]
            short = next(y for y in self.texts[name].splitlines() if y.startswith(f"| {q}. {page.ASKED[q]} |")).strip("| ").split(" | ")[1 + i]
            self.assertTrue(short.startswith(f"**{v}**") if v else short == ("not run" if dropped else GONE), (name, r, q))
            self.assertTrue(bullet.startswith(f"- **{r}: {v}.** At this rate: " if v else f"- **{r}: {'not run' if dropped else GONE}.**"))
            for w, (words, _) in page.MEANS[q].items():
                self.assertEqual(f"{words}. Right trios" in bullet, v == w, (name, r, q, w))
            self.assertEqual(page.NO_VERDICT in bullet, v == "NOT MEASURABLE")
            flagged = bool(x) and x.get("also among recalled facts") is False
            notes.add(x and x.get("also among recalled facts"))
            if flagged:
                self.assertIn(f"not shown among the facts that are still recalled ({x['recalled facts']} facts in {x['lines with recalled facts']} of 12 lines)", short)
            self.assertEqual(("not shown among the facts that are still recalled" in bullet, "not shown among the facts that are still recalled" in short), (flagged, flagged), (name, r, q))
            seen[q].add(v)
        for name, d in STUDIES.items():
            for q in page.ASKED:
                there = {v["verdict"] for r in d["verdicts"].values() for k, v in r.items() if k == q}
                for w, (_, denied) in page.MEANS[q].items():
                    self.assertEqual(self.part(name, f"### {q}. ").count(f"**{w}** does not say {denied}."), w in there, (name, q, w))
        self.assertEqual({q: set(v) for q, v in page.MEANS.items()}, WANTED)
        self.assertEqual(notes, {None, True, False})
        self.assertEqual(seen, {q: v | {None, "NOT MEASURABLE"} for q, v in WANTED.items()})

    def test_the_short_answer(self):
        seen = set()
        for name, d in STUDIES.items():
            for r in RATES:
                line = next(x for x in self.texts[name].splitlines() if x.startswith(f"- **At the learning rate {r}"))
                if r not in d["verdicts"]:
                    self.assertEqual(line, f"- **At the learning rate {r}** this was not run.")
                    continue
                v = d["verdicts"][r].get("1")
                seen.add(v and v["verdict"])
                self.assertEqual([w for w, s in page.SHORT.items() if s in line], [v and v["verdict"]])
                if v:
                    x = d["95%"][r]
                    numbers = [x[w]["trios, C: all_three"]["mean"] for w in ("guard", GB, "control", CB) if w in x] + [x[w]["without news, C: old"]["mean"] for w in ("guard", GB)]
                    self.assertEqual([float(y) for y in re.findall(r"([\d.]+)%", line.partition(" This answer")[0])], [round(100 * y, 1) for y in numbers])
        self.assertEqual(seen, set(page.SHORT))

    def test_the_numbers_of_the_verdicts(self):
        for name, d, _, r, q, x in self.each():
            if x:
                bullet = re.search(rf"^- \*\*{re.escape(r)}: .*(?:\n  - .*)*", self.part(name, f"### {q}. "), re.M)[0]
                group, parts, _ = later.QUESTIONS[q]
                y = x["difference"]
                self.assertIn(f"{100 * y['mean']:+.1f} ({100 * y['low']:+.1f} to {100 * y['high']:+.1f}) points", bullet)
                for w in parts:
                    self.assertIn(f"{100 * d['95%'][r][w][f'trios, {group}: all_three']['mean']:.1f}% {page.SHOWN[w]}", bullet)
                if x.get("among recalled facts"):
                    self.assertIn(f"{x['recalled facts']} facts in {x['lines with recalled facts']} of 12 lines: {100 * x['among recalled facts']['mean']:+.1f} (", bullet)
                elif "among recalled facts" in x:
                    self.assertIn("fewer than 10 lines, so nothing is computed", bullet)
                if q == "1":
                    before, after = (np.array([t["trios, C: all_three"] for t in d["line by line"][r][a].values()]) - [t["trios, C: all_three"] for t in d["line by line"][r][b].values()] for a, b in (("guard", "control"), (GB, CB)))
                    said = [d["beside"][r][f"the lead of guard over control in C, {k}"]["mean"] for k in ("before", "after a bare write")]
                    np.testing.assert_allclose(said, [before.mean(), after.mean()], atol=1e-12)
                    self.assertRegex(bullet, rf"in C: {re.escape(f'{100 * said[0]:+.1f}')} \(.*\) points before, half of that is {50 * said[0]:.1f}, and {re.escape(f'{100 * said[1]:+.1f}')} \(.*\) points after")
                    self.assertAlmostEqual(y["mean"], after.mean() - before.mean() / 2, 12)
                    self.assertIn(f"That is {50 * said[0]:.1f} points at {r}.", self.texts[name])

    def test_every_table_of_ways_holds_the_numbers_of_the_file(self):
        """All cells with an interval, in all studies: the row says the rate and the way, and the heading of the column which number it is."""
        cell = lambda v, sign="": f"{100 * v['mean']:{sign}.1f} ({100 * v['low']:{sign}.1f} to {100 * v['high']:{sign}.1f})"
        plain = lambda t: re.sub(r"just (?:above|below) 0", "0.0", t).replace("+", "").replace("-0.0", "0.0")
        same = lambda a, b: self.assertEqual(plain(a), plain(b))
        for name, d in STUDIES.items():
            text = self.texts[name]
            for r in RATES:
                for w, shown in page.SHOWN.items():
                    x, row = d["95%"].get(r, {}).get(w), f"{r}, {shown}"
                    recall = self.rows(self.part(name, "## What is still recalled"), "C: ")
                    if r not in d["95%"]:
                        self.assertNotIn(row, recall)
                        continue
                    tables = [(recall, [f"without news, {g}: old" for g in "CBDL"])]
                    tables += [(self.rows(text[text.index(f"**{g}, {page.GROUPS[g]}:**"):]), [f"trios, {g}: {k}" for k in page.PARTS]) for g in "CLBD"]
                    after = text[text.index("**How they fail"):]
                    tables += [(self.rows(after[after.index(f"{g}, {page.GROUPS[g]}:"):]), [f"trios, {g}: {k}" for k in page.FAILED]) for g in "CLBD"]
                    more = text[text.index("## Corrections and other questions"):]
                    tables += [(self.rows(more), [f"corrections accepted, {g}" for g in ("A2", *"BCDL")]), (self.rows(more, "general knowledge"), ["takes the name after the helper, A2", "takes the name after the friend, A2", "far facts", "reading", "general knowledge"])]
                    for table, some in tables:
                        self.assertEqual(len(table[row]), len(some))
                        for got, k in zip(table[row], some, strict=True):
                            same(got, cell(x[k]) if x else GONE)
                    if "/" in w:
                        change = self.rows(self.part(name, "**The change through the later write,**", r"^\*\*What was"))[row]
                        for got, g in zip(change, "CBD", strict=True):
                            same(got, cell(d["differences, 95%"][r][f"{w} - {w.split('/')[0]}"][f"without news, {g}: old"], "+") if x else GONE)
                    instead = text[text.index("**What was said instead"):]
                    for g in "CBDL":
                        got = self.rows(instead[instead.index(f"{g}, {page.GROUPS[g]}:"):])[row]
                        self.assertEqual(got, [f"{100 * x[f'without news, {g}: {c}']['mean']:.1f}" for c in page.CLASSES] if x else [GONE] * len(page.CLASSES))
            beside = self.rows(self.part(name, "## Beside the verdicts"))
            self.assertEqual(len(beside), len(later.BESIDE))
            for k in later.BESIDE:
                for got, r in zip(beside[k], RATES, strict=True):
                    v = d["beside"].get(r, {}).get(k)
                    same(got, "not run" if r not in d["beside"] else cell(v, "+") if v else GONE)
            for row, cells in self.rows(text[text.index("**Differences,**"):]).items():
                r, a, b = re.fullmatch(r"(\S+), (.*) minus (.*)", row).groups()
                a, b = (next(w for w, s in page.SHOWN.items() if s == x) for x in (a, b))
                v = d["differences, 95%"][r].get(f"{a} - {b}")
                for got, k in zip(cells, ("trios, C: all_three", "trios, L: all_three", "corrections accepted, C", "corrections accepted, A2", "far facts", "reading", "general knowledge"), strict=True):
                    same(got, cell(v[k], "+") if v else GONE)

    def test_line_by_line(self):
        for name, d in STUDIES.items():
            rows = self.rows(self.part(name, "## Line by line"))
            self.assertEqual(len(rows), 20 * len(d["verdicts"]))
            for row, cells in rows.items():
                r, shown, what = row.split(", ")
                x, key = d["line by line"][r].get(next(w for w, s in page.SHOWN.items() if s == shown)), {"T of": "trios, {}: all_three", "recall of": "without news, {}: old"}[what[:-2]].format(what[-1])
                self.assertEqual(cells, [f"{100 * t[key]:.1f}" for t in x.values()] if x else [GONE] * 12)

    def test_what_is_missing_is_said(self):
        for name, d in STUDIES.items():
            text = self.texts[name]
            gone = [r for r in RATES if r not in d["verdicts"]]
            for r in RATES:
                self.assertEqual(f"**{r} was not run.**" in text, r in gone)
            self.assertEqual("**No result:**" in text, name in ("one write is missing", "the other rate was dropped"))
            self.assertEqual("**NOT MEASURABLE:**" in text, name == "not stored")
            command = re.search(r"slad\.later evaluate (.*)", text)[1]
            for r in RATES:
                self.assertEqual(f"{r}=-" in command, r in gone)
            second = re.search(r"second/lasting\.py .*?second\.json(.*)", text)[1]
            self.assertEqual(second.split(), d["without a result"])
        self.assertIn("**No result:** guard→again at 2e-4 does not", self.texts["one write is missing"])
        self.assertIn(f"without=2e-4/{GA}\n", self.texts["one write is missing"])
        self.assertIn("At 5e-5 after guard→bare it is 91.7%. At 2e-4 after control→again it is 91.7%.", self.texts["not stored"])

    def test_what_comes_from_the_card(self):
        for sentence in {w for x in WANTED.values() for w in x} | {"NOT MEASURABLE", page.RECALLED, *page.ASKED.values()}:
            self.assertIn(sentence, CARD)
        warnings = CARD.split("## Not to be written\n\n")[1].split("\n\n## ")[0].splitlines()
        self.assertEqual(len(warnings), 12)
        for name, d in STUDIES.items():
            self.assertEqual(self.part(name, "## What cannot be concluded").strip().splitlines()[-12:], warnings)
            told = self.part(name, "## Forecasts")
            self.assertIn(FILLED.split("## Predictions")[1].partition("\n\n")[2].strip(), told)
            came = self.rows(told.split("**What came:**")[1])
            for q, want in (("1", "MORE THAN HALF LASTS"), ("1", "LESS THAN HALF LASTS"), ("5", "WITH LATE PRACTICE MORE OFTEN")):
                for got, r in zip(came[f"{q}. {want}"], RATES, strict=True):
                    v = d["verdicts"].get(r, {}).get(q, {}).get("verdict")
                    self.assertEqual(got, "not run" if r not in d["verdicts"] else GONE if v is None else "not measurable" if v == "NOT MEASURABLE" else "came out" if v == want else "did not")
        stored = lambda name: self.rows(self.part(name, "## Forecasts").split("**What came:**")[1])["L stored in 95% or more in all four ways"]
        self.assertEqual([stored(x) for x in ("up and down", "not stored", "one write is missing", "a rate was dropped")], [["came out"] * 2, ["did not"] * 2, ["came out", GONE], ["not run", "came out"]])
        with self.assertRaisesRegex(SystemExit, "not filled in"):
            list(page.page(STUDIES["up and down"], REMARKS, AUDIT, CARD + "TO BE FILLED", SETTINGS))

    def test_the_order(self):
        for text in self.texts.values():
            marks = [text.index(x) for x in ("# E16", "**In plain words.**", "## The verdicts", "](trios.svg)", "## What is still recalled", *(f"### {q}. " for q in page.ASKED), "](later.svg)", "## The parts of the trios", "## Beside the verdicts", "## Corrections and other questions",
                                             "## Forecasts", "## Line by line", "## Blind reading", "## Remarks", "## What cannot be concluded", "## How to check", "## Files")]
            self.assertEqual(marks, sorted(marks))


class Command(unittest.TestCase):
    """The program as it is called, in a folder of its own with invented registrations."""
    def run_it(self, d, leave_out=(), rates=None, raw=None):
        with tempfile.TemporaryDirectory() as tmp:
            root, cards = pathlib.Path(tmp) / "E16", pathlib.Path(tmp) / "cards"
            (root / "audit").mkdir(parents=True)
            cards.mkdir()
            for r in d["verdicts"] if rates is None else rates:
                (cards / f"E16-{r}.json").write_text(json.dumps(CARDS[r]), encoding="utf-8")
            (cards / "E16-does-it-last.md").write_text(FILLED, encoding="utf-8")
            for file, text in (("later.json", raw or json.dumps(d)), ("remarks.md", REMARKS), ("audit/compared.md", AUDIT)):
                if file not in leave_out:
                    (root / file).write_text(text, encoding="utf-8")
            out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
            with mock.patch.object(sys, "argv", ["page_later", str(root)]), mock.patch.object(selective, "CARDS", cards), mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
                try:
                    page.main()
                except SystemExit as stop:
                    self.assertEqual(out.buffer.getvalue(), b"", "nothing is written before the check")
                    return f"EXIT {stop.code}"
            out.flush()
            return out.buffer.getvalue().decode("utf-8"), *((root / f"{x}.svg").read_text(encoding="utf-8") for x in ("trios", "later"))

    def test_the_page_and_the_pictures(self):
        for name, d in STUDIES.items():
            text, trios, facts = self.run_it(d)
            self.assertEqual(text, "\n\n".join(page.page(d, REMARKS, AUDIT, FILLED, SETTINGS)) + "\n")
            here = [w for r in d["verdicts"] for w in WAYS if f"{r}/{w}" not in d["without a result"]]
            leads = sum(1 + ("1" in x) for x in d["verdicts"].values())
            self.assertEqual((trios.count("<circle"), facts.count("<circle")), (12 * (len(here) + 2 * len(d["verdicts"]) + leads), 12 * len(here)))
            for svg, some in ((trios, "135"), (facts, "24")):
                xml.dom.minidom.parseString(svg)
                self.assertNotIn("nan", svg)
                self.assertEqual(svg.count(f">{GONE}<"), 4 * len(d["verdicts"]) - len(here) + (2 * len(d["verdicts"]) - leads) * (svg is trios))
                for r in RATES:
                    said = " ".join(f"{q}. {d['verdicts'][r].get(q, {}).get('verdict') or GONE}." for q in some) if r in d["verdicts"] else "not run."
                    self.assertIn(f">{r}: {said}<", svg)
                self.no_overlap(svg, name)
            for r in d["verdicts"]:
                self.assertEqual(trios.count(f"half of the lead before: {100 * page.half(d, r):.1f}<"), 1 if len({f"{page.half(d, r):.3f}" for r in d["verdicts"]}) == len(d["verdicts"]) else len(d["verdicts"]))
            self.assertEqual((trios.count("stroke-dasharray"), facts.count("stroke-dasharray")), (len(d["verdicts"]), 0), "a line for the lead only, none for a single way")

    def no_overlap(self, svg, name):
        """A box for every text, a little wider than its letters, against all others and against the edges of the picture."""
        boxes, wide, high = [], *(int(x) for x in re.search(r'width="(\d+)" height="(\d+)"', svg).groups())
        for t in xml.dom.minidom.parseString(svg).getElementsByTagName("text"):
            size, x, y, text = float(t.getAttribute("font-size")), float(t.getAttribute("x")), float(t.getAttribute("y")), t.firstChild.data
            long = .56 * size * len(text)
            left = x - {"start": 0, "middle": long / 2, "end": long}[t.getAttribute("text-anchor")]
            self.assertTrue(left >= 0 and left + long <= wide and y - size >= 0 and y + 4 <= high, (name, text))
            for other in boxes:
                self.assertFalse(left < other[2] and other[0] < left + long and y - size < other[3] and other[1] < y + 2, (name, text, other[4]))
            boxes.append((left, y - size, left + long, y + 2, text))

    def test_a_missing_file_stops_it(self):
        d = STUDIES["up and down"]
        for file, want in (("later.json", "later.json is missing"), ("remarks.md", "remarks.md is missing"), ("audit/compared.md", "compared.md is missing")):
            self.assertIn(want, self.run_it(d, (file,)))
        self.assertIn("neither rate has a registration", self.run_it(d, rates=()))
        self.assertIn("5e-5, 2e-4 in the file, 2e-4 registered", self.run_it(d, rates=("2e-4",)))
        self.assertIn("2e-4 in the file, 5e-5, 2e-4 registered", self.run_it(STUDIES["a rate was dropped"], rates=RATES))

    def test_a_wrong_file_stops_it(self):
        def changed(*path, to):
            d = copy.deepcopy(STUDIES["forgotten"])
            x = d
            for k in path[:-1]:
                x = x[k]
            if to is None:
                del x[path[-1]]
            else:
                x[path[-1]] = to
            return d
        v = ("verdicts", "5e-5")
        for path, to, want in ((("beside",), None, "no beside"), (("level",), .95, "the level is 0.95"), (("without a result",), ["2e-4/guard/later-bare"], "without a result does not fit"), (("line by line", "5e-5", GB, "line-012"), None, "other lines than registered"),
                               (("line by line", "5e-5", "guard", "line-001", "reading"), 2., "reading is not the mean"), (("95%", "2e-4", CA, "far facts", "mean"), .5, "far facts is not the mean"),
                               ((*v, "1", "verdict"), "MORE THAN HALF LASTS", "question 1: MORE THAN HALF LASTS does not follow"), ((*v, "2", "verdict"), "NOT MEASURABLE", "question 2: NOT MEASURABLE does not follow"), ((*v, "3"), None, "question 3: a verdict without"),
                               ((*v, "4", "difference", "mean"), .5, "question 4: .* does not follow"), ((*v, "3", "also among recalled facts"), True, "question 3: WITH FURTHER PRACTICE MORE OFTEN does not follow"), ((*v, "1", "also among recalled facts"), None, "question 1: .* does not follow"),
                               ((*v, "3", "recalled facts"), None, "question 3: .* does not follow"), (("beside", "5e-5", "the lead of guard over control in C, before", "mean"), .5, "the lead of guard over control in C, before: does not follow")):
            self.assertRegex(str(self.run_it(changed(*path, to=to))), f"EXIT .*{want}")


if __name__ == "__main__":
    unittest.main()
