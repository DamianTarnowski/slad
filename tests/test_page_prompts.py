"""The page and the picture of E17 on invented results: every verdict has its words at the right place and nowhere else, so has every note, nothing breaks where an arm or a size is missing, the numbers are those of the file, and a wrong or missing file stops the program.

    python -m unittest tests.test_page_prompts
"""
import contextlib
import copy
import io
import json
import math
import pathlib
import random
import re
import sys
import tempfile
import unittest
import xml.dom.minidom
from fractions import Fraction as F
from unittest import mock

from slad import build, build_cure, build_guard, natural, page_prompts as page, prompts, selective
from tests import test_page_later, test_page_selective
from tests.test_prompts import CARD, FIVE, FLAT, FOUR, TWELVE, invented

GONE, DROPPED, NO = "no result", "not run", "NO DIFFERENCE SHOWN"
MANY, ONE = "MANY PROMPTS MORE OFTEN", "ONE PROMPT MORE OFTEN"
WANTED = {"1": {MANY, ONE, NO}, "2": {"ABOVE NINE IN TEN", "BELOW NINE IN TEN", "NINE IN TEN NOT DECIDED"}, "3": {MANY, ONE, NO}, "4": {"MORE THAN HALF ARRIVES", "LESS THAN HALF ARRIVES", "HALF NOT DECIDED"}, "5": {MANY, ONE, NO}}
AUDIT, REMARKS = "97 of 100 answers sorted alike by the lead and by the program.", "None."
SETTINGS = {"rank": 8, "scale": 4.0, "steps": 648, "lr": 5e-5}
REGISTERED = {"lines": list(range(1, 13)), "settings": SETTINGS}


def keys():
    """The names of all numbers under one prompt in both sizes and of the first list, from a real line and answers that say nothing."""
    with tempfile.TemporaryDirectory() as tmp:
        data = pathlib.Path(tmp)
        build.build(1, data)
        for step in (build_cure, build_guard):
            step.make(data, 1)
        folder, line, out = data / TWELVE[0], natural.judge_of(data, TWELVE[0]), {}
        first = prompts.list_of_e13(folder)
        for size in prompts.SIZES:
            tests = first + prompts.second_list(size, folder)
            facts = {t["slot"]: t["old"] for t in tests if t["test"] == "closed"}
            said = {t["id"]: facts[t["slot"]] if t["test"] == "closed" else "No." for t in tests}           # everything recalled, so that the trios among recalled facts have a number
            out[size] = list(prompts.by_prompt(size, tests, line, said, dict.fromkeys(said, 3))["old"]["numbers"])
        return out, list(next(iter(prompts.first_numbers(first, line, said).values())))


KEYS, IN_FIRST = keys()


def study(**ways):
    """way (with _ for -) -> how "invented" makes it. Numbers that no verdict needs are drawn at random. A way that is not there has no result."""
    rng, made = random.Random(7), {}
    for way in prompts.WAYS:
        if (how := ways.get(way.replace("-", "_"))) is None:
            continue
        size, lines = prompts.SIZE_OF[way], invented(**how) if "right" in how else how
        for x in lines.values():
            for p in FIVE:
                share = lambda some, g: F(sum(v[""] for v in some.values() if v["group"] in g), sum(v["group"] in g for v in some.values()))
                known = {"recall, CD": share(x[p]["recall"], "CD"), "recall, C": share(x[p]["recall"], "C")} | ({"trios, C": share(x[p]["trios"], "C")} if size == "1.5B" else {})
                x[p]["numbers"] = {k: known.get(k, x[p]["numbers"].get(k, F(rng.randrange(1000), 1000))) for k in KEYS[size]}
                if size == "3B":
                    x[p]["trios"] = {}
        made[way] = lines
    first = {w: {n: {c: {k: F(rng.randrange(1000), 1000) for k in IN_FIRST} for c in prompts.CELLS} for n in x} for w, x in made.items() if prompts.SIZE_OF[w] == "1.5B"}
    usual = {w: {n: {k: rng.random() for k in prompts.USUAL} for n in x} for w, x in made.items()}
    return json.loads(json.dumps({"published numbers that came out again": 120, **prompts.result(made, first, usual)}, default=float))


def named(k, d=None):
    return {"right": FLAT(0), "recalled": FLAT(k), "d": 2 * k if d is None else d}


SWING = (-1, 0, 1)
own = lambda left, old: lambda p: old if p == "old" else left
near_ninety = {n: invented(**named(24, 38 + 2 * (i % 2)))[n] for i, n in enumerate(TWELVE)}
GUARD, FIXED = {"right": own(10, 30), "wobble": (0, 1)}, named(4)
UP = dict(guard_many={"right": own(30, 20), "wobble": SWING, "apart": .8}, guard=GUARD, fixed_many=named(24), fixed=FIXED)
STUDIES = {
    "many": study(**UP),
    "one": study(guard_many={"right": own(5, 40), "wobble": SWING}, guard={"right": own(20, 30), "wobble": (0, 1)}, fixed_many=named(4), fixed=named(20)),
    "open": study(guard_many={"right": own(15, 30), "wobble": SWING}, guard={"right": own(15, 30), "wobble": (0, 1)}, fixed_many=copy.deepcopy(near_ninety), fixed=copy.deepcopy(near_ninety)),
    "carried by free": study(**UP | {"guard_many": {"right": lambda p: 24 if p == "free" else 20 if p == "old" else 10, "wobble": SWING}}),
    "other counts": study(**UP | {"guard_many": {"right": own(10, 30), "wobble": SWING, "lenient": 10, "cut": 20}}),
    "recall alone": study(**UP | {"guard_many": {"right": FLAT(40), "wobble": SWING}, "guard": {"right": FLAT(20), "recalled": FLAT(10)}}),
    "forgotten": study(**UP | {"guard_many": {"right": FLAT(12), "recalled": FLAT(12), "wobble": SWING}, "guard": {"right": own(10, 48)}}),
    "nothing recalled": study(**UP | {"guard": {"right": own(10, 30), "recalled": FLAT(0), "wobble": (0, 1)}}),
    "an arm is missing": study(**{k: v for k, v in UP.items() if k != "guard_many"}),
    "3B was dropped": study(guard=GUARD, guard_many=UP["guard_many"]),
    "1.5B was dropped": study(fixed=FIXED, fixed_many=named(24)),
}
CARDS = {name: {s: REGISTERED for s in prompts.SIZES if name != f"{s} was dropped"} for name in STUDIES}
NOTES = {"but not without": "but not without", "more than one name": "it hangs on answers with more than one name", "cut": "it hangs on answers that were cut at 64 tokens", "not shown among the facts that are recalled": "not shown among the facts that are recalled",
         "held back by recall": "it would change if every forgotten fact counted as right", "not told apart better": "is not shown to tell the messages apart better in how often X is taken"}


class Page(unittest.TestCase):
    check, part, rows = test_page_selective.ThePage.check, test_page_later.Page.part, test_page_later.Page.rows

    @classmethod
    def setUpClass(cls):
        cls.texts = {name: "\n\n".join(page.page(d, REMARKS, AUDIT, CARD, SETTINGS)) for name, d in STUDIES.items()}

    def each(self):
        for name, d in STUDIES.items():
            for q in page.ASKED:
                size = "3B" if q in "12" else "1.5B"
                yield name, d, q, d["verdicts"].get(q), DROPPED if size not in CARDS[name] else GONE

    def test_the_invented_files_are_sound(self):
        for name, d in STUDIES.items():
            page.check(d, CARDS[name])
            self.check(self.texts[name])

    def test_every_verdict_has_its_words_and_no_other(self):
        seen = {q: set() for q in WANTED}
        for name, d, q, x, gone in self.each():
            asked, v = self.part(name, f"### {q}. "), x and x["verdict"]
            short = next(y for y in self.texts[name].splitlines() if y.startswith(f"| {q}. {page.ASKED[q]} |")).strip("| ").split(" | ")[-1]
            seen[q].add(v)
            self.assertTrue(short.startswith(f"**{v}**<br>") if v else short == gone, (name, q, short))
            for w, (words, denied) in page.MEANS[q].items():
                self.assertEqual((f": {words}. " in asked, f"This does not say {denied}." in asked), (v == w,) * 2, (name, q, w))
            if not v:
                self.assertIn(f"**{gone[0].upper()}{gone[1:]}.**", asked)
        self.assertEqual({q: set(v) for q, v in page.MEANS.items()}, WANTED)
        self.assertEqual(seen, {q: v | {None} for q, v in WANTED.items()})

    def test_every_note_has_its_words_and_no_other(self):
        seen = set()
        for name, d, q, x, _ in self.each():
            if x:
                short = next(y for y in self.texts[name].splitlines() if y.startswith(f"| {q}. {page.ASKED[q]} |"))
                beside = "\n".join(re.findall(r"^- \*Read with it:\* .*", self.part(name, f"### {q}. "), re.M))
                for k, words in NOTES.items():
                    self.assertEqual((words in short, words in beside), (bool(x["words"][k]),) * 2, (name, q, k))
                    seen |= {k} if x["words"][k] else set()
                self.assertEqual(" ; ".join(prompts.notes(d, q)).count(";"), max(0, sum(map(bool, x["words"].values())) - 1), "the program says the same notes")
                for s in x["words"]["but not without"]:
                    self.assertIn(f"without *{s}* ", beside)
        self.assertEqual(seen, set(NOTES))
        self.assertIn("guard is not shown to tell the messages apart better", self.part("one", "### 3. "))
        self.assertIn("in 0 of 12 lines", self.part("nothing recalled", "### 3. "))
        self.assertIn("Fewer than two lines have one", self.part("nothing recalled", "### 3. "))

    def test_the_numbers_of_the_verdicts(self):
        spread = lambda y: f"{100 * y['mean']:+.1f} ({100 * y['low']:+.1f} to {100 * y['high']:+.1f}) points"
        for name, d, q, x, _ in self.each():
            if not x:
                continue
            asked = self.part(name, f"### {q}. ").replace("just above 0", "+0.0").replace("just below 0", "-0.0")
            self.assertIn(spread(x["difference"]), asked)
            for y in x["sides"]:
                self.assertIn(f"{100 * y['mean']:.1f}% (", asked)
            pair, key = {"1": ("fixed-many - fixed", "recall, CD"), "3": ("guard-many - guard", "trios, C")}.get(q, (None, None))
            self.assertEqual("The gain beyond the old prompt" in asked, pair is not None)
            if pair:
                rows, (new, old) = d["line by line"], pair.split(" - ")
                gain = [rows[new]["left out"][n][key] - rows[old]["left out"][n][key] - rows[new]["old"][n][key] + rows[old]["old"][n][key] for n in TWELVE]
                y = d["differences, 95%"][pair]["left out - old"][key]
                self.assertAlmostEqual(y["mean"], math.fsum(gain) / 12, 12)
                self.assertIn(f"inside each line, {spread(y)}, 95%.", asked)
                self.assertEqual("It lies above 0" in asked, y["low"] > 1e-9)
            if y := x.get("among recalled facts"):
                self.assertIn(f"{y['pairs']:.1f} of {96 if q == '3' else 24} per line on average, in {y['lines']} of 12 lines", asked)
                self.assertEqual(", ".join(f"*{s}* {v:.1f}" for s, v in y["pairs by prompt"].items()) + " of 24" in asked, q == "3")

    def test_the_tables_hold_the_numbers_of_the_file(self):
        plain = lambda t: re.sub(r"just (?:above|below) 0", "0.0", t).replace("+", "").replace("-0.0", "0.0")
        cell = lambda v, unit=100: f"{unit * v['mean']:.1f} ({unit * v['low']:.1f} to {unit * v['high']:.1f})".replace("-0.0", "0.0")
        places = (*FIVE, "left out", "left out - old")
        star = lambda p: f"*{p}*" if p in FIVE else p
        for name, d in STUDIES.items():
            text = self.texts[name]
            def same(table, row, want):
                self.assertEqual([plain(c) for c in table[row]], want, (name, row))
            for mark, key, unit in (("C and D together, 48 questions", "recall, CD", 100), ("C alone, 24 questions", "recall, C", 100), ("**Right trios.** C, 48", "trios, C", 100), ("D, whose facts had", "trios, D", 100), ("\nC and D together:", "trios, CD", 100), ("Tokens per plain answer", "tokens, plain", 1),
                                    ("Plain answers that were cut", "cut, plain", 100), ("Tokens per answer after news", "tokens, news", 1), ("Answers after news that were cut", "cut, news", 100)):
                some = [w for w in prompts.WAYS if prompts.SIZE_OF[w] in CARDS[name] and key in KEYS[prompts.SIZE_OF[w]]]
                self.assertEqual(mark in text, bool(some), (name, mark))
                if some:
                    table = self.rows(text[text.index(mark):])
                    self.assertEqual(list(table), [page.SHOWN[w] for w in some])
                    for w in some:
                        same(table, page.SHOWN[w], [cell(d["95%"][w][p][key], unit) for p in places] if w in d["95%"] else [GONE] * 7)
            gains = self.rows(text, "Eight prompts minus one")
            for row, cells in gains.items():
                size = "3B" if row.endswith("3B") else "1.5B"
                key = {"recall of C and D": "recall, CD", "recall of C": "recall, C", "right trios, C": "trios, C", "right trios, D": "trios, D", "right trios, C and D": "trios, CD"}[row.removesuffix(", 3B").removesuffix(", 1.5B")]
                there = d["differences, 95%"].get("fixed-many - fixed" if size == "3B" else "guard-many - guard")
                same(gains, row, [cell(there[p][key]) for p in places] if there else [GONE] * 7)
            self.assertEqual(len(gains), 2 * ("3B" in CARDS[name]) + 5 * ("1.5B" in CARDS[name]))
            if "1.5B" in CARDS[name]:
                parts, counts = self.rows(text[text.index("## The parts of the trios"):]), self.rows(text[text.index("**Counted in other ways"):])
                said = {t: self.rows(text[text.index(m):]) for t, m in (("corr", "\nAfter the update:"), ("helper", "\nAfter the helper:"), ("friend", "\nAfter Mark's news:"))}
                for w in ("guard", "guard-many"):
                    for p in places[:-1]:
                        x, row = d["95%"].get(w, {}).get(p), f"{page.SHOWN[w]}, {star(p)}"
                        same(parts, row, [cell(x[k]) for k in ("C, corr: right", "C, helper: right", "C, friend: right", "C, told apart from helper", "C, told apart from friend")] if x else [GONE] * 5)
                        same(counts, row, [cell(x[k]) for k in ("trios, C", "trios, C: lenient", "trios, C: cut", "trios, C: among recalled", "trios, C: turn", "trios, C: note")] if x else [GONE] * 6)
                        for t, table in said.items():
                            same(table, row, [f"{100 * x[f'C, {t}: {c}']['mean']:.1f}" for c in page.CLASSES] if x else [GONE] * len(page.CLASSES))
                first = self.rows(text[text.index("## Natural words"):])
                for w in ("guard", "guard-many"):
                    for c in prompts.CELLS:
                        x = d["first list"].get(w, {}).get(c)
                        same(first, f"{page.SHOWN[w]}, {page.CELL[c]}", [cell(x[k]) for k in ("trios, C", "trios, CD", "A, corr: new", "A, helper: new", "A, friend: new")] if x else [GONE] * 5)
            usual = self.rows(text[text.index("## The usual tests"):])
            for row, k in {"corrections accepted, C": "corrections accepted, C", "recall, B": "recall, B", "corrections of colours and numbers": "far facts", "general knowledge": "general knowledge"}.items():
                want = [cell(d["usual tests"][w][k]) if w in d["usual tests"] else GONE for w in prompts.WAYS if prompts.SIZE_OF[w] in CARDS[name]] + [cell(d["usual tests"][x][k]) for x in prompts.PAIRS if x in d["usual tests"]]
                same(usual, row, want)

    def test_line_by_line(self):
        for name, d in STUDIES.items():
            text = self.part(name, "## Line by line")
            for mark, key in (("R, recall of C and D", "recall, CD"), ("T, right trios of C", "trios, C")):
                some = [w for w in prompts.WAYS if prompts.SIZE_OF[w] in CARDS[name] and key in KEYS[prompts.SIZE_OF[w]]]
                self.assertEqual(mark in text, bool(some))
                if some:
                    rows = self.rows(text[text.index(mark):])
                    self.assertEqual(len(rows), 6 * len(some))
                    for w in some:
                        for p in (*FIVE, "left out"):
                            want = [f"{100 * d['line by line'][w][p][n][key]:.1f}" for n in TWELVE] if w in d["line by line"] else [GONE] * 12
                            self.assertEqual(rows[f"{page.SHOWN[w]}, {f'*{p}*' if p in FIVE else p}"], want)

    def test_the_short_answer(self):
        seen = {"1": set(), "3": set()}
        for name, d in STUDIES.items():
            head = self.texts[name].split("## The verdicts")[0]
            for q, start, old, new, key in (("1", "- **Facts, 3B.**", "fixed", "fixed-many", "recall, CD"), ("3", "- **News, 1.5B.**", "guard", "guard-many", "trios, C")):
                line, v = next(x for x in head.splitlines() if x.startswith(start)), d["verdicts"].get(q)
                seen[q].add(v and v["verdict"])
                self.assertEqual([w for w, s in page.SHORT[q].items() if s in line], [v["verdict"]] if v else [])
                if v:
                    self.assertEqual([float(x) for x in re.findall(r"([\d.]+)%", line)], [round(100 * d["95%"][w][p][key]["mean"], 1) for p in ("left out", "old") for w in (new, old)])
                    self.assertEqual("read with the note" in line, any(map(bool, v["words"].values())))
                else:
                    self.assertIn("This was not run." if prompts.SIZE_OF[old] not in CARDS[name] else "There is no result.", line)
        self.assertEqual(seen, {q: WANTED[q] | {None} for q in seen})

    def test_what_is_missing_is_said(self):
        for name, d in STUDIES.items():
            text = self.texts[name]
            for s in prompts.SIZES:
                self.assertEqual(f"**{s} was not run.**" in text, s not in CARDS[name])
            self.assertEqual("**No result:** guard-many (1.5B, eight prompts) does not have" in text, name == "an arm is missing")
            commands = self.part(name, "## How to check")
            lost = d["without a result"]
            self.assertEqual(re.findall(r"without=(\S+)", commands), [",".join(lost)] if lost else [])
            self.assertEqual(re.search(r"E17-second\.json(.*)", commands)[1].split(), lost, "the second program is told what is missing, too")
            self.assertEqual(re.findall(r"check/runs17/(\S+)", commands), [w for w in ("guard", "fixed", "guard-many", "fixed-many") if w not in lost])

    def test_what_comes_from_the_card(self):
        for sentence in {w for x in WANTED.values() for w in x} | set(page.ASKED.values()):
            self.assertIn(sentence, CARD)
        for words in NOTES.values():
            self.assertIn(words.lower(), CARD.lower())
        lists = [CARD.split(f"## {x}\n\n")[1].split("\n\n## ")[0].strip() for x in ("Not to be written", "What this cannot separate")]
        table = CARD.split("## Predictions")[1].partition("\n\n")[2].strip()
        self.assertNotIn("TO BE FILLED", CARD)
        for name, d in STUDIES.items():
            for some in lists:
                self.assertIn(some, self.part(name, "## What cannot be concluded"))
            told = self.part(name, "## Forecasts")
            self.assertIn(table, told)
            came = self.rows(told.split("**What came,**")[1])
            self.assertEqual({re.sub(r" \(guard 67\.2\)", "", c) for c in (*self.rows(table, "Expected"), *self.rows(table, "Chance"))}, set(came), "every forecast has its result")
            for row, (got,) in came.items():
                if m := re.match(r"(\d)\. (.*)", row):
                    v = d["verdicts"].get(m[1], {}).get("verdict")
                    self.assertEqual(got, (DROPPED if ("3B" if m[1] in "12" else "1.5B") not in CARDS[name] else GONE) if v is None else "came out" if v == m[2] else "did not")
            x = d["95%"].get("fixed-many")
            self.assertEqual(came["3B, R of fixed-many under *free*, *default*, *museum*, *rules*"][0], " / ".join(f"{100 * x[p]['recall, CD']['mean']:.1f}" if x else DROPPED for p in FOUR))
        with self.assertRaisesRegex(SystemExit, "not filled in"):
            list(page.page(STUDIES["many"], REMARKS, AUDIT, CARD + "TO BE FILLED", SETTINGS))

    def test_the_order(self):
        for text in self.texts.values():
            marks = [text.index(x) for x in ("# E17", "**In plain words.**", "## The verdicts", "](prompts.svg)", *(f"### {q}. " for q in page.ASKED), "## Every prompt alone", "## How long the answers are", "## The usual tests", "## Forecasts", "## Line by line", "## Blind reading", "## Remarks", "## What cannot be concluded", "## How to check", "## Files")]
            self.assertEqual(marks, sorted(marks))


class Command(unittest.TestCase):
    """The program as it is called, in a folder of its own with invented registrations."""
    no_overlap = test_page_later.Command.no_overlap

    def run_it(self, name, leave_out=(), sizes=None, d=None):
        with tempfile.TemporaryDirectory() as tmp:
            root, cards = pathlib.Path(tmp) / "E17", pathlib.Path(tmp) / "cards"
            (root / "audit").mkdir(parents=True)
            cards.mkdir()
            for s in CARDS[name] if sizes is None else sizes:
                (cards / f"E17-{s}.json").write_text(json.dumps(REGISTERED), encoding="utf-8")
            (cards / "E17-many-prompts.md").write_text(CARD, encoding="utf-8")
            for file, text in (("prompts.json", json.dumps(d or STUDIES[name])), ("remarks.md", REMARKS), ("audit/compared.md", AUDIT)):
                if file not in leave_out:
                    (root / file).write_text(text, encoding="utf-8")
            out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
            with mock.patch.object(sys, "argv", ["page_prompts", str(root)]), mock.patch.object(selective, "CARDS", cards), mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
                try:
                    page.main()
                except SystemExit as stop:
                    self.assertEqual(out.buffer.getvalue(), b"", "nothing is written before the check")
                    return f"EXIT {stop.code}"
            out.flush()
            return out.buffer.getvalue().decode("utf-8"), (root / "prompts.svg").read_text(encoding="utf-8")

    def test_the_page_and_the_picture(self):
        for name, d in STUDIES.items():
            text, svg = self.run_it(name)
            self.assertEqual(text, "\n\n".join(page.page(d, REMARKS, AUDIT, CARD, SETTINGS)) + "\n")
            xml.dom.minidom.parseString(svg)
            self.assertNotIn("nan", svg)
            self.assertEqual(svg.count("<circle"), 12 * 6 * len(d["95%"]), name)
            self.assertEqual(svg.count(f">{GONE}<"), 6 * sum(prompts.SIZE_OF[w] in CARDS[name] for w in d["without a result"]), name)
            for s, some in (("3B", "12"), ("1.5B", "345")):
                self.assertIn(f">{s}: " + (" ".join(f"{q}. {d['verdicts'].get(q, {}).get('verdict') or GONE}." for q in some) if s in CARDS[name] else "not run.") + "<", svg)
            self.no_overlap(svg, name)
            self.assertEqual(svg.count("stroke-dasharray"), ("2" in d["verdicts"]) + ("4" in d["verdicts"]), "a line for every limit, and none without one")

    def test_a_missing_file_stops_it(self):
        for file, want in (("prompts.json", "prompts.json is missing"), ("remarks.md", "remarks.md is missing"), ("audit/compared.md", "compared.md is missing")):
            self.assertIn(want, self.run_it("many", (file,)))
        self.assertIn("neither size has a registration", self.run_it("many", sizes=()))
        self.assertIn("fixed has numbers, but 3B has no registration", self.run_it("many", sizes=("1.5B",)))
        self.assertIn("3B is registered, but neither of its ways has a result", self.run_it("3B was dropped", sizes=("1.5B", "3B")))

    def test_a_wrong_file_stops_it(self):
        def changed(*path, to):
            d = copy.deepcopy(STUDIES["many"])
            x = d
            for k in path[:-1]:
                x = x[k]
            if to is None:
                del x[path[-1]]
            else:
                x[path[-1]] = to
            return d
        pair = ("differences, 95%", "guard-many - guard", "left out - old", "trios, C", "mean")
        for path, to, want in ((("first list",), None, "no first list"), (("level",), .95, "the level is 0.95"), (("without a result",), ["guard"], "without a result does not fit"), (("line by line", "guard", "free", "line-012"), None, "guard, free: other lines than registered"),
                               (("line by line", "fixed", "museum", "line-001", "recall, C"), 2., "fixed, museum: recall, C is not the mean"), (("95%", "guard", "old", "cut, news", "mean"), 2., "cut, news is not the mean"), (("verdicts", "1", "verdict"), NO, f"question 1: {NO} does not follow"), (("verdicts", "3"), None, "question 3: a verdict without"),
                               (("verdicts", "4", "difference", "mean"), .9, "question 4: .* does not follow"), (("verdicts", "3", "without", "free", "verdict"), ONE, "question 3: .* does not follow"), (("verdicts", "2", "words", "cut"), ["both sides"], "question 2: what stands beside"), (pair, .9, "question 3: the gain beyond the old prompt does not follow")):
            self.assertRegex(str(self.run_it("many", d=changed(*path, to=to))), f"EXIT .*{want}")


if __name__ == "__main__":
    unittest.main()
