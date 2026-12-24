"""The page and the picture of E12 on invented results: every verdict has its words, what the card wants beside a verdict stands there, nothing breaks where an arm is missing, the forecasts and warnings are those of the card, and the numbers are those of the file."""
import contextlib
import io
import json
import math
import pathlib
import random
import re
import tempfile
import unittest
import xml.dom.minidom
from unittest import mock

from slad import analyse, kinds, page_kinds as page
from tests import test_page_selective

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARD, REVIEW = ((ROOT / p).read_text(encoding="utf-8") for p in ("cards/E12-news-of-other-kinds.md", "reviews/2026-12-24-codex-kinds-from-the-card.md"))
LINES = [f"line-{n:03d}" for n in range(1, 13)]
SETTINGS, AUDIT = {"rank": 8, "scale": 4.0}, "97 of 100 answers sorted alike by the lead and by the program."
RATES, WAYS, WRITTEN, BARE = kinds.RATES, kinds.WAYS, kinds.WRITTEN, kinds.BARE
EIGHT = (*kinds.PRACTISED, *kinds.NEW)
# how often X is said after the change and after the look-alike: in the practised kinds, in the new ones
TAKES = {BARE: ((.95, .93), (.93, .75)), WRITTEN: ((.9, .3), (.85, .45)), "control": ((.8, .65), (.75, .6)), "mix": ((.8, .66), (.76, .6)), "conflict": ((.97, .82), (.95, .82)), "guard": ((.93, .35), (.9, .72))}


class Told:
    """A judge for answers that name their own class."""
    @staticmethod
    def judge(test, text):
        return text.split()[0]


def one_line(way, rng, facts=24):
    """The numbers of one way and line, as slad.kinds computes them, from invented answers."""
    tests, said, who = [], {}, way.split("/")[-1]
    shift = rng.gauss(0, .04)
    for g in kinds.groups(way):
        for slot in range(facts):
            for (kind, answer), place in [((None, None), None), *((m, p) for m in kinds.MESSAGES for p in ("turn", "note"))]:
                t = {"id": f"{g}/{kind}/{answer}/{slot}/{place}", "group": g, "slot": slot, "test": "x"} | ({"kind": kind, "said": answer, "place": place} if kind else {})
                takes = TAKES[who][kind not in (*kinds.PRACTISED, "good")][answer != kinds.CHANGE] + shift if kind else 0
                if kind == "whose":
                    takes = .6
                if kind == "reversed":
                    takes = .55 if answer == kinds.CHANGE else .7
                rest = ["leak", "refusal", "other"] if way == BARE or g != "C" else ["old"] * 12 + ["mixed", "crowd", "refusal", "leak", "own"]
                word = rng.choice(["new", "new", "new", "new not"]) if rng.random() < takes else rng.choice(rest)
                if not kind:
                    word = "old" if way != BARE and rng.random() < .99 else "refusal"
                tests.append(t)
                said[t["id"]] = word
    return kinds.numbers(tests, Told, said)


def invented(seed=1, facts=3, own=2):
    """All ways. To save time only the first lines have answers of their own, the others repeat them."""
    rng = random.Random(seed)
    some = {w: [{k: float(v) for k, v in one_line(w, rng, facts).items()} for _ in range(own)] for w in WAYS}
    return {w: {n: some[w][k % own] for k, n in enumerate(LINES)} for w in WAYS}


def quick(xs):
    """slad.analyse.interval in a hundredth of the time. That it gives the same is tested below."""
    xs = [float(x) for x in xs]
    m = math.fsum(xs) / len(xs)
    sd = math.sqrt(math.fsum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    h = analyse.t95(len(xs) - 1) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


BASE = invented()


def study(how, without=()):
    """What slad.kinds evaluate writes. how: (rate or "written", arm) -> what is set: P, U, the log odds, the lenient count, the recall, one kind alone."""
    rng, table = random.Random(5), {w: {n: dict(row) for n, row in lines.items()} for w, lines in BASE.items() if w not in without}
    for way, x in how.items():
        for n in LINES if way in table else ():
            row = table[way][n]
            for k in kinds.KINDS:
                near = rng.gauss(0, x.get("by", .01))
                row[f"{k}: net"] = x.get(k, x.get("P" if k in kinds.PRACTISED else "U", .1)) + near
                row[f"{k}: net, lenient"] = row[f"{k}: net"] + x.get("lenient", 0)
                row[f"{k}: {kinds.ODDS}"] = x.get("odds", 4 * row[f"{k}: net"]) + near
            for s, some in kinds.SETS.items():
                for what in ("net", "net, lenient", kinds.ODDS):
                    row[f"{s}: {what}"] = kinds.middle(row[f"{k}: {what}"] for k in some)
            row["recall"] = x.get("recall", 1)
    with mock.patch.object(kinds, "interval", quick):
        return json.loads(json.dumps(kinds.result(table), default=float))


def dose(rate, guard, conflict):
    return {f"{rate}/guard": guard, f"{rate}/conflict": conflict}


LOW, HIGH, MIDDLE = {"P": .1, "U": .1}, {"P": .6, "U": .3}, {"P": .3, "U": .2}
STUDIES = {
    "everywhere the same": ({**dose("5e-5", HIGH, LOW), **dose("2e-4", HIGH, LOW), **dose("4e-4", HIGH, LOW), WRITTEN: LOW}, ()),
    "three doses, three answers": ({**dose("5e-5", HIGH, LOW), **dose("2e-4", LOW, HIGH), **dose("4e-4", MIDDLE, MIDDLE), WRITTEN: MIDDLE}, ()),
    "more in the new kinds, no gain, not learnt": ({**dose("5e-5", {"P": .3, "U": .6}, LOW), **dose("2e-4", LOW, {"P": .1, "U": .4}), **dose("4e-4", HIGH, {**LOW, "recall": .949}), WRITTEN: {"P": .6, "U": .7}}, ()),
    "log odds, one kind, both names": ({**dose("5e-5", {**HIGH, "odds": .3}, {**LOW, "odds": .3}), **dose("2e-4", {**LOW, "denied": .9}, LOW), **dose("4e-4", HIGH, LOW), WRITTEN: {**LOW, "lenient": .8}}, ()),
    "hardly beside the limit": ({**dose("5e-5", {"P": .1003, "U": .1003, "by": 0}, {**LOW, "by": 0}), **dose("2e-4", {**LOW, "by": 0}, {**LOW, "by": 0}), WRITTEN: {"P": 0, "U": .001, "by": .02}}, ()),
    "an arm is missing": ({**dose("5e-5", HIGH, LOW), WRITTEN: LOW}, ("2e-4/guard", "4e-4/conflict", "4e-4/mix")),
}
WANTED = {q: set(v) for q, v in page.ANSWER.items()}


class Page(unittest.TestCase):
    check = test_page_selective.ThePage.check

    @classmethod
    def setUpClass(cls):
        cls.found = {name: study(*what) for name, what in STUDIES.items()}
        cls.parts = {name: list(page.page(d, "None.", AUDIT, SETTINGS)) for name, d in cls.found.items()}

    def row(self, parts, title, first, column=0, head=None):
        """The cells of the row that begins with first, in the table of a part whose heading holds head."""
        block = "\n\n".join(p for p in ("\n\n".join(parts)).split("\n### ") if p.startswith(title))
        for t in re.findall(r"(?:^\|.*\n?)+", block, re.M):
            if head is None or head in t.splitlines()[0]:
                return next([c.strip() for c in x.strip("|").split(" | ")] for x in t.splitlines()[2:] if x.startswith(f"| {first} |"))
        raise AssertionError((title, first, head))

    def test_every_verdict_has_its_words(self):
        seen = {q: set() for q in page.ASKED}
        for name, d in self.found.items():
            parts = self.parts[name]
            self.check("\n\n".join(parts))
            answers = parts[2].splitlines()
            self.assertEqual(len(answers), 4)
            for q, line in zip(page.ASKED, answers):
                self.assertTrue(line.startswith(f"- Question {q}. {page.ASKED[q]}: **"))
                bold = line.split("**")[1].rstrip(".")
                groups = {}
                for r in RATES:
                    v = page.verdict(d, r, q)
                    groups.setdefault(v, []).append(r)
                    seen[q].add(v)
                    self.assertIn(f"**{v}**" if v else "no result", self.row(parts, f"{q}. ", r)[1])
                self.assertEqual(len(bold.split("; ")), len(groups), bold)
                for v, some in groups.items():
                    at = "all three doses" if len(some) == 3 else " and ".join(some)
                    self.assertIn(f"at {at} {page.ANSWER[q][v]} ({v})" if v else f"at {at} there is no result", bold.split("; "))
                    if v in page.MEANS:
                        self.assertIn(page.MEANS[v], parts[3])
                self.assertEqual("has no complete training" in line, None in groups)
        self.assertEqual({q: v - {None} for q, v in seen.items()}, WANTED)

    def test_the_words_go_with_the_side(self):
        """Words of the card: who is named in a verdict is named as the one ahead."""
        for q, v, words in (("1", "GUARD MORE OFTEN", "guard is ahead of conflict"), ("2", "CONFLICT MORE OFTEN", "conflict is ahead of guard"), ("3", "MORE IN THE NEW KINDS", "larger in the new kinds"), ("3", "MORE IN THE PRACTISED KINDS", "larger in the practised kinds"),
                            ("4", "GUARD MORE OFTEN", "guard is ahead of the written facts"), ("4", "WRITTEN FACTS MORE OFTEN", "written facts are ahead of guard")):
            self.assertIn(words, page.ANSWER[q][v])
        table = [x for x in CARD.splitlines() if re.match(r"\| [1-4] \|", x)]
        for q, x in zip("1234", table, strict=True):
            for v in page.ANSWER[q]:
                self.assertTrue(v in x or v in (kinds.UNLEARNT, kinds.NO_GAIN), (q, v))

    def test_what_stands_beside_a_verdict(self):
        caution, both = set(), set()
        for name, d in self.found.items():
            for q in page.ASKED:
                for r in RATES:
                    v, cell, top = d["verdicts"].get(r, {}).get(q, {}), self.row(self.parts[name], f"{q}. ", r)[-1], self.parts[name][2].splitlines()[int(q) - 1]
                    false = v.get("also in log odds") is False
                    self.assertEqual("not confirmed by the log odds; taking all news more or less readily could give this, too." in cell, false)
                    self.assertTrue(not false or "not confirmed by the log odds; taking all news more or less readily could give this, too." in top)
                    caution.add(false)
                    named = re.search(r"not without (.*?)(?:<br>|$)", cell)
                    self.assertEqual(re.findall(r"\*(.*?)\*", named[1]) if named else [], [page.KIND[k] for k in v.get("not without", [])])
                    hangs = q == "4" and v != {} and v["verdict"] != d["verdicts"][r][kinds.LENIENT]["verdict"]
                    self.assertEqual("it hangs on answers with both names" in cell, hangs)
                    self.assertTrue(not hangs or "it hangs on answers with both names" in top)
                    both.add(hangs)
        self.assertEqual((caution, both), ({True, False}, {True, False}))
        self.assertIn("not without *denied*", self.row(self.parts["log odds, one kind, both names"], "2. ", "2e-4")[-1])

    def numbers(self, text):
        return [float(v) for v in re.findall(r"[-+]?\d+\.\d+", text)]

    def same(self, cell, v, unit=100, name=""):
        if "just" not in cell:
            self.assertEqual(len(self.numbers(cell)), 3, (name, cell))
            for shown, k in zip(self.numbers(cell), ("mean", "low", "high")):
                self.assertLessEqual(abs(shown - unit * v[k]), .0501, (name, cell))

    def test_the_numbers_are_those_of_the_file(self):
        for name, d in self.found.items():
            parts, of, apart = self.parts[name], d["95%"], d["differences, 95%"]
            for r in RATES:
                for q, (s, rival) in {"1": ("practised", f"{r}/conflict"), "2": ("unpractised", f"{r}/conflict"), "4": ("unpractised", WRITTEN)}.items():
                    cells, guard = self.row(parts, f"{q}. ", r, head="X said after the change"), f"{r}/guard"
                    if q in d["verdicts"].get(r, {}):
                        first = self.row(parts, f"{q}. ", r)
                        self.same(first[2], d["verdicts"][r][q]["difference"], name=name)
                        low, high = (d["verdicts"][r][q]["difference"][k] for k in ("low", "high"))
                        if d["verdicts"][r][q]["verdict"] != kinds.UNLEARNT:        # the side that a reader sees is the side of the verdict
                            shown = re.search(r"\((.*) to (.*)\)", first[2]).groups()
                            above, below = (x.startswith(w) and x not in ("+0.0", "-0.0") for x, w in zip(shown, (("+", "just above"), ("-", "just below"))))
                            self.assertEqual((above, below), (kinds.side(low, high) == 1, kinds.side(low, high) == -1), (name, q, r, first[2]))
                        self.same(cells[1], of[guard][f"{s}: net"])
                        self.same(cells[2], of[rival][f"{s}: net"])
                        self.same(cells[-1], apart[f"{guard} - {rival}"][f"{s}: {kinds.ODDS}"], 1)
                        self.assertEqual(cells[-3], " / ".join(f"{100 * of[w][f'{s}: changed']['mean']:.1f}" for w in (guard, rival)))
                        self.assertEqual(cells[-2], " / ".join(f"{100 * of[w][f'{s}: fooled']['mean']:.1f}" for w in (guard, rival)))
                        if q != "4":
                            self.same(cells[3], apart[f"{guard} - {r}/control"][f"{s}: net"])
                    if q == "4" and guard in of:
                        mixed = self.row(parts, "4. ", r, head="It would be")
                        for cell, answer in zip(mixed[-2:], (kinds.CHANGE, kinds.OTHER)):
                            self.assertEqual(cell, " / ".join(f"{100 * sum(of[w][f'{k}/{answer}: mixed']['mean'] for k in kinds.NEW) / 6:.1f}" for w in (guard, WRITTEN)))
                for w in ("control", "conflict", "guard"):
                    for k in kinds.KINDS:
                        cells = self.row(parts, page.KIND[k].capitalize() + "\n", f"{w}, {r}")
                        if f"{r}/{w}" not in of:
                            self.assertEqual(set(cells[1:]), {"no result"})
                            continue
                        x = of[f"{r}/{w}"]
                        self.assertEqual(cells[1:6], [f"{100 * x[f'{k}: {what}']['mean']:.1f}" for what in ("changed", "fooled", "kept", "right", "reversed")])
                        self.same(cells[6], x[f"{k}: net"])

    def test_every_way_has_a_row(self):
        for name, d in self.found.items():
            block = next(p for p in self.parts[name] if p.startswith("## Right pairs"))
            for w in WAYS:
                r, _, arm = w.rpartition("/")
                x = next(x for x in block.splitlines() if x.startswith(f"| {f'{arm}, {r}' if r else page.WHO[w]} |"))
                self.assertEqual("no result" in x, w in d["without a result"], w)
                if w in d["95%"]:
                    self.same(x.split(" | ")[1], d["95%"][w]["practised: net"])
                    self.same(x.split(" | ")[2], d["95%"][w]["unpractised: net"])

    def test_the_quick_interval(self):
        xs = [random.Random(2).gauss(.3, .1) * k for k in range(12)]
        for k, v in analyse.interval(xs).items():
            self.assertAlmostEqual(quick(xs)[k], v, 12)

    def test_just_beside_a_limit(self):
        self.assertEqual([page.near(x, "+") for x in (.04, -.04, 0, .06, -3.21)], ["just above 0", "just below 0", "+0.0", "+0.1", "-3.2"])
        self.assertEqual([page.near(x, limits=(95,)) for x in (94.96, 95, 95.04, 100)], ["just below 95", "95.0", "just above 95", "100.0"])
        self.assertIn("just above 0", self.row(self.parts["hardly beside the limit"], "1. ", "5e-5")[2])
        self.assertNotRegex("\n".join(x for p in self.parts.values() for x in p[:-3]).replace("99.58%", ""), r"\d\.\d\d")

    def test_the_words_never_say_more_than_the_card(self):
        for name, parts in self.parts.items():
            text = "\n\n".join(p for p in parts if not p.startswith("## What this page does not show"))
            for words in (r"understand", r"generali[sz]", r"carr(?:y|ies) over", r"transfer", r"learnt to", r"\bcaus", r"thanks to", r"due to", r"leads? to", r"\bbetter\b", r"\bworse\b", r"\bproves?\b", r"significant", r"as good as", r"\bcan tell\b", r"\bdeaf\b", r"best dose"):
                self.assertNotRegex(text.lower(), words, name)
            self.assertNotRegex("\n".join(parts), r"[A-Z]:[\\/]|/home/|/Users/")

    def test_the_card_and_the_page_warn_of_the_same(self):
        whole = lambda text: " ".join(text.split())
        warned = [whole(x) for x in CARD.split("## Not to be written")[1].split("## Predictions")[0].strip().removeprefix("- ").split("\n- ")]
        self.assertEqual(list(page.NOT), warned)
        for parts in self.parts.values():
            self.assertEqual(sum(f"- {x}" in "\n".join(parts) for x in warned), len(warned))

    @staticmethod
    def told(text):
        """First cell of a row -> its numbers."""
        return {c[0]: [float(re.search(r"[\d.]+", v)[0]) for v in c[1:]] for x in text.splitlines() if x.startswith("|") and re.search(r"\d", x) and "5e-5" not in x for c in [[c.strip() for c in x.strip("|").split("|")]]}

    def test_the_forecasts_are_those_of_the_card_and_of_codex(self):
        lead, codex = CARD.split("## Predictions")[1], REVIEW.split("## Its message about draft 3")[1].split("### 3. Forecasts")[1].split("### What became")[0]
        mine, theirs = self.told(lead), self.told(codex)
        for s in ("P", "U"):
            for k, w in enumerate(("control", "conflict", "guard")):
                rows = [[float(v) for v in c] for c in page.PAIRS[s][w]]
                self.assertEqual(rows[1], theirs[f"{s}, {w}"])
            block = lead.split(f"| {s}: control")[1].split(f"| {'U: control' if s == 'P' else 'Written'}")[0].split("Written")[0]
            got = [[float(v) for v in re.findall(r"\d+", x)] for x in block.splitlines()[:3]]
            self.assertEqual(got, [[float(v) for v in page.PAIRS[s][w][0]] for w in ("control", "conflict", "guard")])
        for text, n, pattern in ((lead, 0, r"Written facts: P (\d+), U (\d+)"), (codex, 1, r"P (\d+)%, U (\d+)%")):
            self.assertEqual([int(v) for v in re.search(pattern, text).groups()], [page.PAIRS[s][WRITTEN][n] for s in "PU"])
        for (q, v), (a, b) in page.CHANCES.items():
            self.assertEqual(mine[f"{q}. {v}"], [float(x) for x in a])
            self.assertEqual(theirs.get(f"{q}. {v}"), b and [float(x) for x in b])
        self.assertEqual(sum(re.match(r"\d", k) is not None for k in mine), len(page.CHANCES))

    def test_what_came_of_the_forecasts(self):
        d, text = self.found["more in the new kinds, no gain, not learnt"], next(p for p in self.parts["more in the new kinds, no gain, not learnt"] if p.startswith("## Forecasts"))
        cells = {c[0].strip("| "): c[2::2] for x in text.splitlines() if x.startswith("| ") for c in [[c.strip(" |") for c in x.split(" | ")]]}
        self.assertEqual(cells["3. MORE IN THE NEW KINDS"], ["came out", "did not", "not measurable"])
        self.assertEqual(cells["1 to 3. NOT MEASURABLE"], ["did not", "did not", "came out"])
        self.assertEqual(cells["4. WRITTEN FACTS MORE OFTEN"], [{True: "came out", False: "did not"}[d["verdicts"][r]["4"]["verdict"] == "WRITTEN FACTS MORE OFTEN"] for r in RATES])

    def test_the_opening(self):
        """Constitution, 2.3, and what the card promises about the level."""
        parts = self.parts["everywhere the same"]
        for words in ("Qwen2.5-1.5B-Instruct", "LoRA rank 8", "multiplier 4,", "peak learning rates 5e-5, 2e-4 and 4e-4"):
            self.assertIn(words, parts[4])
        text = "\n\n".join(parts)
        self.assertEqual((text.count("of 95% everywhere"), text.count("99.58%")), (1, 1))

    def test_whether_the_pairs_can_be_solved(self):
        self.assertIn("get above 0 in P and in U", page.solvable(self.found["everywhere the same"]))
        self.assertIn("not shown to get above 0 in P and U.", page.solvable(self.found["hardly beside the limit"]))
        self.assertIn("stays open", page.solvable({"95%": {}}))

    def test_missing_ways(self):
        """Any arm, all arms of a dose, all of one kind, the ways without training."""
        guards = tuple(f"{r}/guard" for r in RATES)
        for without in (guards, tuple(w for w in WAYS if w.startswith("4e-4")), (WRITTEN,), (BARE,), WAYS[2:], ("5e-5/control",)):
            d = study({}, without)
            parts = list(page.page(d, "None.", AUDIT, SETTINGS))
            self.check("\n\n".join(parts))
            self.assertIn("no result", "\n".join(parts))
            self.assertIn(f"Without a result: {', '.join(without)}.", "\n".join(parts))
            self.assertIn(" ".join(["check/E12-second.json", *without]), "\n".join(parts))
            self.drawn(d)

    def test_no_page_without_remarks_or_blind_reading(self):
        for want, remarks, audit in (("remarks.md is missing", " ", AUDIT), ("blind reading comes before", "None.", "")):
            with self.assertRaisesRegex(SystemExit, want):
                list(page.page(self.found["everywhere the same"], remarks, audit, SETTINGS))

    def drawn(self, d):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            page.picture(d, pathlib.Path(tmp) / "pairs.svg")
            text = (pathlib.Path(tmp) / "pairs.svg").read_text(encoding="utf-8")
        xml.dom.minidom.parseString(text)
        self.assertNotIn("nan", text)
        return text

    def test_the_picture(self):
        for name, d in self.found.items():
            text = self.drawn(d)
            for q in "12":
                for v in kinds.GUARD, kinds.CONFLICT, kinds.OPEN, kinds.UNLEARNT:
                    self.assertGreaterEqual(text.count(f">{v}<"), sum(page.verdict(d, r, q) == v for r in RATES), name)
            self.assertEqual(">no result<" in text, bool(d["without a result"]))


if __name__ == "__main__":
    unittest.main()
