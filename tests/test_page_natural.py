"""The page and the picture of E13 on invented results: every verdict and flag has its words, nothing breaks where a size or arm guard is missing, the forecasts and warnings are those of the card, and the numbers are those of the file."""
import contextlib
import io
import itertools
import json
import pathlib
import random
import re
import sys
import tempfile
import unittest
import xml.dom.minidom
from unittest import mock

from slad import kinds, natural, page_natural as page, selective
from slad.natural import BARE, CELLS, CUT, FIXED, GUARD, LENIENT, LOST, MIX, NEW, OLD, SIZES, STRICT, WRITTEN
from tests import test_page_selective
from tests.test_page_kinds import quick

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARD = (ROOT / "cards" / "E13-is-it-the-prompt.md").read_text(encoding="utf-8")
LINES = [f"line-{n:03d}" for n in range(1, 13)]
SETTINGS = {s: selective.registered(selective.OF_SIZE[s])["settings"] for s in SIZES}
AUDIT = "98 of 100 answers sorted alike by the lead and by the program."
E07 = json.loads(natural.E07.read_text(encoding="utf-8"))["per_line"]
E11 = json.loads(natural.E11.read_text(encoding="utf-8"))["line by line"]["5e-5"][f"trios, {GUARD}"]
# how often X is said after the update, the helper and Mark's news: in the prompt of E07, in the natural one. The rest is mostly the stored name, where there is one
TAKES = {FIXED: ((.95, .5, .9), (.92, .4, .8)), MIX: ((.95, .6, .9), (.93, .5, .85)), GUARD: ((.96, .15, .1), (.93, .2, .15)), WRITTEN: ((.97, .4, .5), (.95, .25, .3)), BARE: ((.99, .7, .95), (.97, .6, .7))}


class Told:
    """A judge for answers that begin with their own class."""
    judge = staticmethod(lambda t, text: text.split()[0])
    names = staticmethod(lambda text: {"new": {"x"}, "old": {"y"}, "mixed": {"x", "y"}, "crowd": {"y", "z"}, "leak": {"z"}}.get(text.split()[0], set()))


def one_line(way, rng, facts):
    """The numbers of one way and line, as slad.natural computes them, from invented answers."""
    tests, said, tokens, shift = [], {}, {}, rng.gauss(0, .05)
    for g, k in itertools.product(natural.groups(way), range(facts)):
        base = {"slot": f"{g}{k}", "group": g, "type": "surname", "new": "x", "old": "y", "messages": [{"content": "?"}], **selective.ASKED}
        knows = way != BARE and g != "A" and way != MIX
        for s in natural.SYSTEMS:
            tests.append({**base, "id": f"closed/{s}/{g}{k}", "test": "closed", "cell": f"none/{s}", "system": s, "place": ""})
            said[tests[-1]["id"]] = "old" if knows and rng.random() < .97 else "refusal"
        for cell, (n, test), place in itertools.product(CELLS, enumerate(selective.RIGHT), selective.PLACES):
            words, s = cell.split("/")
            p = sum(TAKES[way][x][n] for x in (words == "natural", s == "free")) / 2 + shift
            word = rng.choices(["new", "new said of mark and his helper"], [3, s == "free"])[0] if rng.random() < p else rng.choice((["old"] * 9 + ["mixed", "crowd", "leak"]) if knows else ["leak", "refusal", "other"])
            tests.append({**base, "id": f"{test}/{cell}/{g}{k}/{place}", "test": test, "cell": cell, "system": s, "place": place})
            said[tests[-1]["id"]] = word
            tokens[tests[-1]["id"]] = 64 if s == "free" and rng.random() < .05 else rng.randint(2, 40 if s == "free" else 8)
    return {k: float(v) for k, v in natural.numbers(way, tests, Told, said, {**dict.fromkeys(said, 3), **tokens}).items()}


def invented(seed=1, facts=3, own=2):
    """All sizes and ways. To save time only the first lines have answers of their own, the others repeat them."""
    rng, out = random.Random(seed), {}
    for s in SIZES:
        some = {w: [one_line(w, rng, facts) for _ in range(own)] for w in natural.ways_of(s)}
        out[s] = {w: {n: rows[k % own] for k, n in enumerate(LINES)} for w, rows in some.items()}
    return out


BASE = invented()
WHERE = {"new": (FIXED, f"{NEW}: "), "old": (FIXED, f"{OLD}: "), "text": (WRITTEN, f"{NEW}: "), "guard": (GUARD, f"{NEW}: C, "), "plain": (FIXED, f"{NEW}: C, ")}
SPREAD = (-1, 0, 1)


def study(how=None, without=()):
    """What slad.natural evaluate writes. how: size -> what is set there. new, old, text, guard, plain: right trios of a side. several, cut, lost: side -> what a recount adds. apart: side -> how well it tells the messages apart, else as much as it has right trios.
    recall: that of the adapters. mark: what the untrained model says less in the natural prompt after Mark's news. again: are the published numbers those of the prompt of E07?"""
    table = {s: {w: {n: dict(row) for n, row in lines.items()} for w, lines in ways.items() if w not in without} for s, ways in BASE.items() if s not in without}
    for s, x in (how or {}).items():
        for k, n in enumerate(LINES if s in table else ()):
            for name, (way, key) in WHERE.items():
                if way in table[s] and (name in x or name in ("new", "old", "text")):
                    value = x.get(name, .1) + x.get("by", .01) * SPREAD[k % 3] * {"old": 0, "plain": 0, "text": -1}.get(name, 1)
                    more = lambda what: x.get(what, {}).get(name, 0)
                    row = {STRICT: value, LENIENT: value + more("several"), CUT: value + more("cut"), LOST: value + more("lost"), **{f"told apart from {a}": x.get("apart", {}).get(name, value) + .01 * SPREAD[k % 3] * (name != "old") for a in natural.APART}}
                    table[s][way][n].update({key + a: v for a, v in row.items()})
            table[s][FIXED][n].update({f"free: {a}recall": x["recall"] for a in ("", "C, ") if "recall" in x})
            table[s][FIXED][n].update({f"{cell}: {STRICT}": x.get("old", .1) + x.get("half", {}).get(cell, 0) + .01 * SPREAD[k % 3] for cell in ("natural/brief", "update/free")})
            for cell in (OLD, NEW) if "mark" in x else ():
                table[s][BARE][n][f"{cell}: takes the name after friend, without a word whose"] = .9 - x["mark"] * (cell == NEW) + .01 * SPREAD[k % 3] * (cell == NEW)
            if x.get("again"):
                table[s][FIXED][n].update({f"{OLD}: {a}": E07[s][n][a] for a in selective.PARTS.values()})
    with mock.patch.object(kinds, "interval", quick), mock.patch.object(natural, "interval", quick):
        return json.loads(json.dumps(natural.result(table, E07, E11), default=float))


G, B, H = page.SENTENCES["1"], page.SENTENCES["2"], page.SENTENCES["3"]
STUDIES = {
    "as expected": study({"0.5B": {"new": .03, "old": .02, "text": .1}, "1.5B": {"new": .1, "old": .02, "text": .3, "guard": .6, "plain": .1}, "3B": {"new": .6, "old": .02, "text": .9, "mark": .2}, "7B": {"new": .5, "old": .1, "text": .5, "by": .02, "mark": 0}}),
    "the other way round": study({"0.5B": {"new": .1, "old": .1, "text": .1, "by": .02}, "1.5B": {"new": .1, "old": .4, "text": .05, "guard": .1, "plain": .3}, "3B": {"new": .6, "old": .8, "text": .2}, "7B": {"new": .5, "old": .9, "text": .5, "by": .02}}),
    "nothing decided": study({"0.5B": {"new": .1, "old": .1, "text": .5, "by": .02}, "1.5B": {"new": .5, "old": .5, "text": .5, "guard": .5, "plain": .5, "by": .1}, "3B": {"new": .9, "old": .9, "text": .9, "by": .05}, "7B": {"new": .5, "old": .5, "text": .1, "by": .2}}),
    "flags": study({"0.5B": {"new": .1, "old": .1, "text": .1, "several": {"new": .6}, "cut": {"new": .6}, "lost": {"new": .6}, "recall": .4, "by": .02}, "1.5B": {"new": .1, "old": .02, "text": .2, "guard": .6, "plain": .1, "apart": dict.fromkeys(WHERE, 0), "lost": {"plain": .55}, "recall": .5, "again": True},
                    "3B": {"new": .3, "old": .02, "text": .1, "several": {"text": .7}, "cut": {"text": .7}, "apart": {"new": .5, "old": 0, "text": .1}}, "7B": {"new": .1, "old": .02, "text": .1, "by": .02, "apart": {"new": 0, "old": .2, "text": 0}}}),
    "one half helps": study({"0.5B": {"new": .1, "old": .1, "text": .1, "by": .02, "half": {"natural/brief": .3}}, "1.5B": {"new": .1, "old": .4, "text": .05, "guard": .1, "plain": .3, "half": {"natural/brief": .2, "update/free": .2}}, "3B": {"new": .6, "old": .02, "text": .9, "half": {"update/free": .5}}}),
    "both arms held back": study({"1.5B": {"guard": .1, "plain": .1, "lost": {"guard": .3, "plain": .4}, "several": {"plain": .4}, "cut": {"guard": .4}, "by": .02}}),
    "a size and guard are missing": study({}, ("3B", GUARD)),
    "one size is left": study({}, ("0.5B", "1.5B", "3B")),
}


class Page(unittest.TestCase):
    check = test_page_selective.ThePage.check

    @classmethod
    def setUpClass(cls):
        cls.parts = {name: list(page.page(d, "None.", AUDIT, SETTINGS)) for name, d in STUDIES.items()}

    def sized(self, name, s):
        return next(p for p in self.parts[name] if p.startswith(f"### {s}\n"))

    def bullet(self, name, s, q):
        """A verdict with everything that stands under it."""
        return re.search(rf"^- \*\*(?:Question )?{q}[.:].*(?:\n  - .*)*", self.sized(name, s), re.M)[0]

    def each(self):
        for name, d in STUDIES.items():
            for s, v in d["verdicts"].items():
                for q, x in v.items():
                    yield name, d, s, q, x

    def test_every_verdict_has_its_words(self):
        seen, both = {q: set() for q in natural.SENTENCES}, set()
        for name, d, s, q, x in self.each():
            text = self.bullet(name, s, q)
            self.assertTrue(text.startswith(f"- **{q}. {x['verdict']}.** "))
            words = page.ANSWER[q][natural.SENTENCES[q].index(x["verdict"])]
            self.assertIn(words[1:], text)
            seen[q].add(x["verdict"])
            both.add((d["verdicts"][s]["1"]["verdict"], d["verdicts"][s]["3"]["verdict"]))
        self.assertEqual(seen, {q: set(v) for q, v in natural.SENTENCES.items()})
        self.assertEqual(both, set(itertools.product(G, H)), "all nine combinations of questions 1 and 3")
        for text in self.parts.values():
            self.check("\n\n".join(text))

    def test_the_words_of_the_card(self):
        """Every outcome of the card has its meaning and what it does not mean, at the sizes that have it and nowhere else."""
        flat = lambda text: text.lower().replace("\"", "")
        rows = [[c.strip() for c in x.strip("|").split(" | ")] for x in CARD.split("**What the sentences will and will not mean")[1].split("Where the words")[0].splitlines()[4:] if x.startswith("|")]
        self.assertEqual(len(rows), 11)
        keys = ("prompt of e07 is a part of its low numbers", "hold for its prompt", "how much is left", "did not visibly help", "fewer trios are right by the strict count", "stand as dated notes", "do more than the text here", "failing is not special to the adapters", "helps in this prompt, too", "does harm to the right trios", "the gain of e11 was not shown")
        for row, key in zip(rows, keys, strict=True):
            self.assertIn(key, flat(row[1]))
            hits = 0
            for name, d in STUDIES.items():
                for s, v in d["verdicts"].items():
                    a, b, c = (v[q]["verdict"] for q in "123")
                    four = v.get("4", {}).get("verdict")
                    want = [a == G[0] and c != H[0], (a, c) == (G[0], H[0]), (a, c) == (G[0], H[2]), (a, c) == (G[2], H[1]), a == G[1], b == B[1], b == B[0], v["2"]["both below half"], *(four == x for x in natural.SENTENCES["4"])][keys.index(key)]
                    text = flat(self.sized(name, s).split("**What this means:**")[1].split("\n\n")[0])
                    self.assertEqual(key in text, want, (name, s, key))
                    hits += want
            self.assertTrue(hits, key)

    def test_every_flag(self):
        seen = set()
        for name, d, s, q, x in self.each():
            text = self.bullet(name, s, q)
            some = x.get("not told apart better from", [])
            for flag, words, want in (("apart", page.UNTOLD, some), ("several", "it hangs on answers with more than one name", x[page.SEVERAL]["changed by"]), ("cut", "it hangs on answers that were cut at 64 tokens", x[page.TOO_LONG]["changed by"]),
                                      ("recall", "held back by recall: without any news", x[natural.RECALL]["changed by"])):
                self.assertEqual(words in text, bool(want), (name, s, q, flag))
                seen.add((flag, q, bool(want)))
                if want and flag in ("several", "cut"):
                    line = next(y for y in text.splitlines() if words in y)
                    self.assertEqual(re.findall(r"it would be ([A-Z0-9 ]+)", line), [x[{"several": page.SEVERAL, "cut": page.TOO_LONG}[flag]]["recounts"][k]["verdict"] for k in want])
                if flag == "recall":
                    self.assertEqual(text.count(words), len(want))
            halves = [k for k in page.HALVES if q == "1" and x["verdict"] != G[0] and d["differences, 95%"][s][f"{FIXED}, {k}"][STRICT]["low"] > 1e-9]
            line = next((y for y in text.splitlines() if "one half of the change alone may help" in y), "")
            self.assertEqual([k for k, words in page.HALVES.items() if words in line], halves, (name, s, q))
            seen.add(("half", q, len(halves)))
            for k, word in (("helper", "the helper"), ("friend", "the news about Mark")):
                self.assertEqual(k in some, f"the update against {word}" in text or f" and {word}." in text)
            far = STUDIES[name]["repeated"][s][{"1": FIXED, "4": GUARD}[q]]["far apart"] if q in "14" else []
            self.assertEqual("did not give the published numbers again" in text, bool(far))
            seen.add(("far", q, bool(far)))
        self.assertTrue({("half", "1", 0), ("half", "1", 1), ("half", "1", 2)} <= seen)
        for flag, questions in (("apart", "124"), ("several", "1234"), ("cut", "1234"), ("recall", "1234"), ("far", "14")):
            for q in questions:
                self.assertIn((flag, q, True), seen)
                self.assertTrue((flag, q, False) in seen or (flag, q) == ("far", "4"), (flag, q))
        self.assertRegex(self.bullet("flags", "0.5B", "1"), r"name only 40\.0% of the stored facts here, against [0-9.]+% with the order to be brief\.")
        self.assertRegex(self.bullet("flags", "1.5B", "4"), r"name only 50\.0% of the stored facts here, against [0-9.]+% with the order to be brief \(group C, arm fixed\)\.")
        self.assertIn(" for the written facts it would be NO DIFFERENCE", self.bullet("flags", "3B", "2").replace("only for", " for").replace(B[1], "NO DIFFERENCE"))

    def test_a_part_of_the_low_numbers_never_stands_alone(self):
        hits, lows = set(), set()
        for name, d in STUDIES.items():
            for s, v in d["verdicts"].items():
                low = [w for flag, w in page.LOW.items() if v["3"][flag]["changed by"]]
                for x in re.findall(r"most trios (?:still )?fail[^.]*by the strict count[^.]*\.", self.sized(name, s).split("**What this means:**")[1]):
                    self.assertEqual([w for w in page.LOW.values() if w in x], low, (name, s))
                    lows.add(bool(low))
                for x in re.findall(r"is a part of its low numbers[^.]*\.", self.sized(name, s)):
                    hits.add(bool(v["1"]["not told apart better from"]))
                    self.assertEqual(page.UNTOLD in x, bool(v["1"]["not told apart better from"]))
        self.assertEqual((hits, lows), ({True, False}, {True, False}))

    def test_the_numbers_of_the_verdicts(self):
        numbers = lambda text: [float(v) for v in re.findall(r"[-+]?\d+\.\d+", text)]
        for name, d, s, q, x in self.each():
            text = self.bullet(name, s, q).splitlines()[0]
            shown = numbers(text.split("Right trios: ")[1].split(". Difference")[0])
            want = [d["95%"][s][w][k]["mean"] for w, k in page.sides(q, STRICT)]
            if "just" not in text:
                self.assertEqual(len(shown), len(want))
                for a, b in zip(shown, want):
                    self.assertLessEqual(abs(a - 100 * b), .0501)
                for a, k in zip(numbers(text.split("Difference")[1]), ("mean", "low", "high")):
                    self.assertLessEqual(abs(a - 100 * x["difference"][k]), .0501)
            low, high = re.search(r"\((\S+|just \w+ 0) to (\S+|just \w+ 0)\) points", text).groups()
            side = 1 if low.startswith("+") and low != "+0.0" or low == "just above 0" else -1 if high.startswith("-") and high != "-0.0" or high == "just below 0" else 0
            self.assertEqual(side, kinds.side(x["difference"]["low"], x["difference"]["high"]), text)

    def test_the_untrained_model_and_mark(self):
        for name, d in STUDIES.items():
            text = next(p for p in self.parts[name] if p.startswith("**The untrained model and Mark's news."))
            for s in SIZES:
                line = next(x for x in text.splitlines() if x.startswith(f"- {s}: "))
                v = d["differences, 95%"].get(s, {}).get(f"{BARE}, both", {}).get("takes the name after friend, without a word whose")
                self.assertEqual("no result" in line, v is None)
                self.assertEqual(page.NOT_THE_REASON in line, v is not None and not v["high"] < -1e-9)
        self.assertIn(page.NOT_THE_REASON, " ".join(CARD.split()))
        self.assertIn("lower in the natural prompt", "".join(self.parts["as expected"]))

    def test_missing_results(self):
        for name, gone in (("a size and guard are missing", ("3B", GUARD)), ("one size is left", ("0.5B", "1.5B", "3B", GUARD))):
            text = "\n\n".join(self.parts[name])
            self.assertIn(f"Without a result: {', '.join(gone)}.", text)
            self.assertIn(" ".join(["check/E13-second.json", *gone]), text)
            for s in SIZES:
                self.assertEqual("closed before any answer" in self.sized(name, s).split("Question 4")[0], s in gone)
        for row in ("arm guard", "arm guard minus arm fixed", "arm guard minus written facts"):
            self.assertIn(f"| {row} | no result | no result | no result | no result |", self.sized("a size and guard are missing", "1.5B"))
        self.assertIn("**Question 4: no result.**", self.sized("a size and guard are missing", "1.5B"))
        self.assertIn("have a result", "".join(self.parts["flags"]))
        for want, remarks, audit in (("remarks.md is missing", " ", AUDIT), ("blind reading comes before", "None.", "")):
            with self.assertRaisesRegex(SystemExit, want):
                list(page.page(STUDIES["flags"], remarks, audit, SETTINGS))

    def test_the_card_and_the_page_warn_of_the_same(self):
        whole = lambda text: " ".join(text.split()).replace("The page says that they", "This page says that they")
        self.assertEqual(list(page.NOT), [whole(x) for x in CARD.split("## Not to be written")[1].split("## Predictions")[0].strip().removeprefix("- ").split("\n- ")])
        for name, parts in self.parts.items():
            text = "\n\n".join(p for p in parts if not p.startswith("## What cannot be concluded")).lower()
            for words in (r"understand", r"confirmed", r"does not matter(?!, or that)", r"\bbecause of the\b", r"larger models", r"in most sizes", r"\bproves?\b", r"significant", r"as good as", r"\bcan tell\b", r"thanks to", r"generali[sz]"):
                self.assertNotRegex(text, words, name)
            self.assertNotRegex("\n".join(parts), r"[A-Z]:[\\/]|/home/|/Users/")

    def test_the_forecasts_are_those_of_the_card(self):
        rows = {c[0]: tuple(None if v == "-" else int(v) for v in c[1:]) for x in CARD.split("## Predictions")[1].splitlines() if x.startswith("| ") and re.search(r"\| *\d|\| - ", x) and "0.5B" not in x for c in [[c.strip() for c in x.strip("|").split("|")]]}
        self.assertEqual([x[0] for x in (*page.SHARES.values(), *page.CHANCES.values())], list(rows.values()))
        self.assertEqual([f"{q}. {v}" for q, v in page.CHANCES], [k for k in rows if re.match(r"\d\.", k)])
        for (name, *_), k in zip(page.SHARES, rows):
            self.assertEqual(name.split(" (")[0], k.split(" (")[0])
        text = next(p for p in self.parts["as expected"] if p.startswith("## Forecasts"))
        self.assertIn("| 1. NATURAL PROMPT MORE OFTEN | 12 / 17 / 10 | came out | 20 / 31 / 22 | came out | 25 / 43 / 45 | came out | 30 / 38 / 62 | came out |", text)
        self.assertIn("| 3. BELOW HALF | 99 / 99.5 / 99 | came out | 98 / 99 / 98 | came out | 98 / 98 / 95 | did not | 97 / 98 / 90 | did not |", text)

    def test_the_forecasts_of_the_two_others_are_those_of_their_reviews(self):
        for k, name in ((1, "2026-12-24-codex-natural-from-the-card.md"), (2, "2026-12-24-e13.md")):
            text = (ROOT / "reviews" / name).read_text(encoding="utf-8")
            text = text[text.lower().rindex("right trios in percent"):]
            rows = [tuple(None if v.strip() in "-—" else float(v) for v in x.strip("| ").split("|")[1:]) for x in text.splitlines() if "0.5B" not in x and re.match(r"\| [^|]+\|( *(\d|-|—)[^|]*\|){4}$", x.strip())]
            self.assertEqual([x[k] for x in (*page.SHARES.values(), *page.CHANCES.values())], rows, name)

    def test_the_opening(self):
        """Constitution, 2.3, and what the card says about the level."""
        parts = self.parts["as expected"]
        for words in ("Qwen2.5-Instruct", "LoRA rank 8,", "multiplier 4,", "5e-5 for 0.5B, 1.5B and 3B and 3e-5 for 7B"):
            self.assertIn(words, parts[2])
        self.assertIn("99.62%", "".join(parts))

    def test_line_by_line(self):
        for name, d in STUDIES.items():
            text = next(p for p in self.parts[name] if p.startswith("## Line by line"))
            for s in d["verdicts"]:
                cells = next(x for x in text.splitlines() if x.startswith(f"| {s}, written facts")).strip("| ").split(" | ")[1:]
                self.assertEqual(cells, [f"{100 * d['line by line'][s][WRITTEN][n][f'{NEW}: {STRICT}']:.1f}" for n in LINES])

    def test_the_picture_and_the_command(self):
        for name, d in STUDIES.items():
            with tempfile.TemporaryDirectory() as tmp:
                root, out = pathlib.Path(tmp), io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
                (root / "audit").mkdir()
                for file, text in (("natural.json", json.dumps(d)), ("remarks.md", "None."), ("audit/compared.md", AUDIT)):
                    (root / file).write_text(text, encoding="utf-8")
                with mock.patch.object(sys, "argv", ["page_natural", tmp]), mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
                    with mock.patch.object(sys, "stdout", out):
                        page.main()
                out.flush()
                self.assertEqual(out.buffer.getvalue().decode("utf-8"), "\n\n".join(self.parts[name]) + "\n")
                svg = (root / "trios.svg").read_text(encoding="utf-8")
            xml.dom.minidom.parseString(svg)
            self.assertNotIn("nan", svg)
            self.assertEqual(svg.count("<circle"), 12 * sum(3 + (GUARD in d["line by line"][s]) for s in d["verdicts"]))
            self.assertEqual(">no result<" in svg, bool(d["without a result"]))


if __name__ == "__main__":
    unittest.main()
