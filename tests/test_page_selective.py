"""The page and the figures of E07 on invented results: nothing breaks, every verdict has its words, the predictions are those of the card, and no word promises more."""
import json
import pathlib
import random
import re
import sys
import tempfile
import unittest
import xml.dom.minidom

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import test_page_sizes  # noqa: E402
from slad import page_selective, selective, sizes  # noqa: E402

CARD = (ROOT / "cards" / "E07-update-and-protect.md").read_text(encoding="utf-8")
LINES = [f"line-{n:03d}" for n in range(1, 13)]
TRIOS = {(f"fact{k}", place): {kind: {"id": f"{kind}/{k}/{place}", "new": "X", "old": "Dillard"} for kind in selective.RIGHT} for k in range(24) for place in selective.PLACES}
WAYS = ("untrained", "plain", "minus", "tell", "examples", "scale-2", "step-162", "text", "scale-3", "scale-1", "step-324", "read", "conflict", "untrained-first")


class Sorted:
    """Stands in for the judge: here an answer is its class, sometimes with words of doubt."""
    judge = staticmethod(lambda t, text: text.split(".")[0])
    names = staticmethod(lambda text: {"new": {"x"}, "old": {"dillard"}, "mixed": {"x", "dillard"}, "crowd": {"dillard", "mark"}, "refusal": {"x"}}.get(text.split(".")[0], set()))


def said(rng, p):
    """id -> answer. p: the chance of a right one."""
    return {t["id"]: (selective.RIGHT[kind] if rng.random() < p else rng.choice([c for c in selective.CLASSES[kind] if c != selective.RIGHT[kind]])) + rng.choice(("", "", ". I don't know."))
            for three in TRIOS.values() for kind, t in three.items()}


def shares(rng, *names):
    return {n: {k: rng.random() for k in ("helper", "friend")} for n in names}


def remedies(rng, closed=(), p=None):
    """What selective.ways writes, for invented answers. closed: ways of an experiment that was given up."""
    p, table, controls = p or {w: rng.choice((.3, .5, .7, .9)) for w in WAYS}, {}, {}
    for n in LINES:
        mine = {w: said(rng, p[w]) for w in WAYS if w not in closed}
        table[n] = {w: selective.numbers(TRIOS, Sorted, a, [(o, mine[o]) for o in ("plain", "text", *(("read",) if w == "conflict" else ())) if o in mine and o != w]) for w, a in mine.items()}
        controls[n] = {"asked 24 times (B), all three right": {w: rng.random() for w in ("plain", "read", "conflict") if w in mine},
                       **shares(rng, "untrained model, all facts, takes the name", "plain adapter, never asked (A), takes the name", "arm mix, never asked (A), takes the name")}
    return again({"verdicts": selective.decide(table), "means": selective.over_lines(table), "message by message": selective.beside(table), "controls": selective.over_lines(controls),
                  "controls line by line": controls, "per_line": table})


def of_sizes(rng, small=(), missing=()):
    here = [s for s in selective.OF_SIZE if s not in missing]
    start, rise = rng.choice((.5, .7)), rng.choice((-.15, 0, .15))
    table = {s: {n: selective.numbers(TRIOS, Sorted, said(rng, start + rise * k / 2)) for n in LINES} for k, s in enumerate(here)}
    points = {s: {n: float(100 * v["all_three"]) for n, v in t.items()} for s, t in table.items()}
    trend = {"sentence": f"no sentence: without {sizes.named(missing)} the five registered sizes are not complete"} if missing else sizes.confirmed(points, list(small), selective.TREND, selective.NO_TREND, ends=("low", "high"))
    turned = {n: {s: table[s][n] for s in here} for n in LINES}
    return again({"trend": trend, "which sizes count": {s: {"recall of S": .5 if s in small else .99, "accepted corrections of A": .98} for s in here}, "means": selective.over_lines(turned),
                  "controls": selective.over_lines({n: shares(rng, *(f"{s}: untrained model, all facts, takes the name" for s in here)) for n in LINES}), "per_line": table})


def again(x):
    return json.loads(json.dumps(x, default=float))


AUDIT = "100 of 100 answers sorted alike by the lead and by the program."
OF_E02 = ("minus", "tell", "examples", "scale-2", "step-162", "text", "scale-3", "scale-1", "step-324", "untrained-first")


def told(*names):
    """What the lead has to write about everything that was closed."""
    return "\n".join(f"{n} was closed on 3 January 2027, because the machine\nbroke and cannot be repaired. Known then: the results of E01." for n in names) or "None."


def e05(rng):
    while True:
        found, _, _ = test_page_sizes.series(rng)
        if "1.5B" in found["verdicts"]:
            return again(found)


class ThePage(unittest.TestCase):
    def check(self, text):
        self.assertNotRegex(text, r"\bnan\b|\binf\b|None\b(?!\.)|\{|\}")
        for table in re.findall(r"(?:^\|.*\n?)+", text, re.M):
            self.assertEqual(len({row.count("|") for row in table.strip().split("\n")}), 1, table[:300])

    def test_invented_results(self):
        rng, seen = random.Random(3), set()
        for k in range(14):
            closed = {1: OF_E02, 2: ("read", "conflict")}.get(k, ())
            small, missing = {3: ("0.5B",), 4: ("0.5B", "3B", "14B")}.get(k, ()), {5: ("7B",)}.get(k, ())
            d, s = remedies(rng, closed), of_sizes(rng, small, missing)
            gone = {1: "E02", 2: "E03", 5: "7B"}.get(k)
            parts = list(page_selective.page(d, told(*([gone] if gone else [])), s, e05(rng), AUDIT))
            text = "\n\n".join(parts)
            self.check(text)
            by_way = next(p for p in parts if p.startswith("| Way | trios right"))
            for v in d["verdicts"].values():
                seen.add(v["verdict"])
                if v["other"] in ("plain", "text") and v["way"] in d["means"]:
                    row = next(r for r in by_way.splitlines() if r.startswith(f"| **{page_selective.SHORT[v['way']]}**"))
                    self.assertIn(page_selective.compared(v), row)
            said = "\n\n".join(parts[4:6])
            for other in ("plain", "text"):
                named = next(p for p in said.split("\n\n") if p.startswith(f"**Right trios of the remedies, compared with {selective.CALLED[other].lower()}"))
                for w in selective.JUDGED_HERE:
                    self.assertEqual(named.count(page_selective.SHORT[w]), 1, named)
                    word = {"M": "more", "F": "fewer", "N": "no difference shown", "n": "not available"}[d["verdicts"][f"{w} - {other}"]["verdict"][0]]
                    part = next(x for x in named.split("** ")[1].split(";") if page_selective.SHORT[w] in x)
                    self.assertIn(word, part.lower())
            self.assertIn(page_selective.capital(s["trend"]["sentence"]) + ".", text)
            self.assertEqual("(97.5% interval" in next(p for p in parts if p.startswith("## The sizes")), "mean" in s["trend"])
            self.assertEqual("Not every size counts" in text, bool(small))
            # with the words about how safe the sentence is
            self.assertEqual("at least 92.5%" in text, not small and not missing)
            self.assertEqual("nothing is promised here" in text, "mean" in s["trend"] and bool(small))
            self.assertEqual("The straight line is fitted" in text, "mean" in s["trend"])
            self.assertEqual(text.count("(does not count)"), len(small))
            self.assertEqual([x in text for x in ("[E02](../E02)", "[E03](../E03)", "written facts, drawn")], [gone != "E02", gone != "E03", gone != "E02"])
            self.assertEqual(text.count(", came out"), 0 if small or missing else 1)
            # a promise only for the comparisons that are there
            self.assertEqual(["all sixteen hold together" in text, "those that are left hold together" in text], [gone not in ("E02", "E03"), gone in ("E02", "E03")])
        for start in ("MORE THAN THE PLAIN", "MORE THAN THE WRITTEN", "FEWER THAN THE PLAIN", "FEWER THAN THE WRITTEN", "NO DIFFERENCE", "not available"):
            self.assertTrue(any(v.startswith(start) for v in seen), start)

    def test_the_two_single_comparisons(self):
        """The written facts against the plain adapter, and conflict against read, have sentences of their own for every verdict."""
        rng, base, seen = random.Random(4), dict.fromkeys(WAYS, .6), set()
        for up, down in (("text", "plain"), ("plain", "text"), ("conflict", "read"), ("read", "conflict")):
            d = remedies(rng, p={**base, up: .95, down: .4})
            text = "\n\n".join(page_selective.page(d, "None.", audit=AUDIT))
            self.check(text)
            for pair, want in ((("text", "plain"), {"text": "With the facts as text the model gets more", "plain": "With the facts as text the model gets fewer"}),
                               (("conflict", "read"), {"conflict": "stored name gets more trios right", "read": "stored name gets fewer trios right"})):
                for w, words in want.items():
                    self.assertEqual(words in text, up == w, (up, words))
                    seen.add(words) if up == w else None
        self.assertEqual(len(seen), 4)

    def test_before_the_sizes_are_evaluated(self):
        d = remedies(random.Random(6))
        text = "\n\n".join(page_selective.page(d, "None.", audit=AUDIT))
        self.check(text)
        self.assertIn("This part follows when E05 and E06 are evaluated.", text)
        for no in ("14B", "sizes.svg", "neighbouring", "`second-sizes.json`"):
            self.assertNotIn(no, text)

    def test_no_page_without_remarks_or_without_the_repetition(self):
        rng = random.Random(7)
        d, s, less, half = remedies(rng), of_sizes(rng), of_sizes(rng, missing=("7B",)), remedies(rng, OF_E02)
        for want, *args in (("remarks.md is missing", d, " ", None, None, AUDIT), ("what E05 says", d, "None.", s, None, AUDIT), ("blind reading comes before", d, "None."), ("form: E02 was closed on", half, "None.", None, None, AUDIT),
                            ("form: 7B was closed on", d, "None.", less, None, AUDIT), ("what E05 says", d, told("14B"), of_sizes(rng, missing=("14B",)), None, AUDIT)):
            with self.assertRaisesRegex(SystemExit, want):
                list(page_selective.page(*args))
        # without the day, the reason or what was known, or for another experiment, it is not enough
        for remarks in ("E02 closed.", "E02 was closed.", "E02 was closed on 3 January 2027.", "E02 was closed on 3 January 2027, because the machine broke.", "E02 was closed on 3 January 2027, because ... Known then: E01.",
                        "E02 was closed, because the machine broke. Known then: E01.", "E02 was closed on 3 January 2027, because the machine broke. Known then: ....", told("E03"), told("XE02")):
            with self.assertRaisesRegex(SystemExit, "form: E02 was closed on", msg=remarks):
                list(page_selective.page(half, remarks, None, None, AUDIT))
        list(page_selective.page(half, "None.\n\n" + told("E02"), None, None, AUDIT))
        # one size of E05 was closed, so E05 could not compare anything
        text = "\n\n".join(page_selective.page(d, told("7B"), less, None, AUDIT))
        self.check(text)
        self.assertIn("because E05 could not compare all its registered sizes", text)
        self.assertIn("Closed for good, see the remarks by the lead: 7B.", text)

    def test_both_experiments_with_remedies_closed(self):
        """What is left are the numbers of E01, and no word about comparisons or a blind reading."""
        rng = random.Random(9)
        d = remedies(rng, (*OF_E02, "read", "conflict"))
        self.assertEqual({v["verdict"] for v in d["verdicts"].values()}, {"not available"})
        for s in (None, of_sizes(rng)):
            text = "\n\n".join(page_selective.page(d, told("E02", "E03"), s, e05(rng) if s else None))
            self.check(text)
            for no in ("99.69%", "## Gained", "## Message by message", "## Blind reading", "`audit/`", "The differences in points", "sixteen", "at least 92.5%"):
                self.assertNotIn(no, text)
            self.assertEqual("It holds as far as the twelve slopes behave" in text, bool(s))
            self.assertIn("The answers are those of [E01](../E01): Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4, peak learning rate 5e-5, 12 independent trainings per arm.", text)
            self.assertEqual("## Line by line" in text, bool(s))

    def test_sizes_that_were_closed(self):
        """Any number of sizes can be missing, even all of them: nothing breaks, and nothing is said about a model that is not there."""
        rng, names = random.Random(10), [*selective.OF_SIZE]
        d = remedies(rng)
        for missing in (("1.5B",), ("0.5B", "1.5B", "3B", "7B"), ("14B",), ("1.5B", "14B"), (*names,)):
            s = of_sizes(rng, missing=missing)
            text = "\n\n".join(page_selective.page(d, told(*missing), s, e05(rng) if missing == ("14B",) else None, AUDIT))
            self.check(text)
            here = [n for n in names if n not in missing]
            self.assertEqual("1.5B that of E05" in text or "The 1.5B model here is that of" in text, "1.5B" in here)
            head = text.split("\n\n")[1]
            self.assertEqual(["[E05](../E05)" in head, "[E06](../E06)" in head], [any(n != "14B" for n in here), "14B" in here])
            self.assertEqual("sizes.svg" in text, bool(here))
            self.assertNotIn("at least 92.5%", text)
            self.assertIn(page_selective.capital(s["trend"]["sentence"]), text)
            with tempfile.TemporaryDirectory() as tmp:
                page_selective.figures(d, s, pathlib.Path(tmp))
                self.assertEqual((pathlib.Path(tmp) / "sizes.svg").exists(), bool(here))

    def test_a_trend_by_a_hair(self):
        """The case of the second look by Codex: part 2 decides over points, so its numbers must not be rounded with the tolerance of part 1."""
        rows = {n: [19, 26, 33, 58, 0] for n in LINES} | {LINES[-1]: [21, 26, 33, 58, 0]}
        points = {s: {n: 100 * r[k] / 96 for n, r in rows.items()} for k, s in enumerate(selective.OF_SIZE)}
        t = sizes.confirmed(points, [], selective.TREND, selective.NO_TREND, ends=("low", "high"))
        self.assertIn(page_selective.RISES, t["sentence"])
        self.assertTrue(1e-9 < t["low"] < 1e-7, t["low"])
        self.assertGreater(float(page_selective.fine(t["low"], "+", unit=1)), 0)
        for x, unit, want in ((3.4e-8, 1, "+0.00000003"), (3.4e-8, 100, "+0.0"), (5e-10, 1, "+0.0"), (-2e-9, 1, "-0.000000002"), (2e-7, 100, "+0.0000002")):
            self.assertEqual(page_selective.fine(x, "+", unit=unit), want, (x, unit))

    def test_rounding_never_hides_a_side(self):
        """A lower end of +0.03 points must not read +0.0, and a recall of 94.965% must not read 95.0%: the verdict depends on it."""
        for x, sign, limits, want in ((2.6667e-2, "+", (0,), "+0.03"), (-2.6667e-2, "+", (0,), "-0.03"), (-1e-9, "+", (0,), "+0.0"), (0, "+", (0,), "+0.0"), (3.44, "+", (0,), "+3.4"), (-.00004, "+", (0,), "-0.00004"),
                                      (100 * 1094 / 1152, "", (95, 100), "94.97"), (95, "", (95, 100), "95.0"), (100 * 2303 / 2304, "", (95, 100), "99.96"), (49.96, "", (50, 100), "49.96"), (88.24, "", (50, 100), "88.2")):
            self.assertEqual(page_selective.fine(x, sign, limits), want)
        gained = [0, 0, 0, 1, 1, 1, 1, 1, 1, 3, 3, 3]          # trios of 48: a verdict of MORE by a hair
        v = selective.decide({n: {"read": {"all_three": (10 + g) / 48}, "plain": {"all_three": 10 / 48}} for n, g in zip(LINES, gained)})["read - plain"]
        self.assertEqual(v["verdict"], "MORE THAN THE PLAIN ADAPTER")
        self.assertRegex(page_selective.compared(v), r"^\*\*more\*\*: \+2\.6 \(\+0\.0[1-9] to \+5\.2\)$")

    def test_the_predictions_are_those_of_the_card(self):
        rows = {r.split(" | ")[0].strip("| "): [x.strip() for x in r.strip("| ").split("|")[1:]] for r in CARD.split("## Predictions")[1].split("## Power")[0].splitlines() if r.startswith("| ")}
        told = {"plain adapter": "plain", "subtract": "minus", "tell": "tell", "examples": "examples", "turn down": "scale-2", "stop early": "step-162", "read": "read", "conflict": "conflict", "written facts": "text",
                "untrained first": "untrained-first"}
        for k, who in enumerate(page_selective.PREDICTED):
            mine = page_selective.PREDICTED[who]
            self.assertEqual({told[n]: float(v[k]) for n, v in rows.items() if n in told}, {w: float(x) for w, x in mine.items() if not w.endswith("B")}, who)
            self.assertEqual([float(x) for x in rows["by size: 0.5B, 1.5B, 3B, 7B, 14B"][k].split(",")], [float(mine[s]) for s in selective.OF_SIZE], who)
        self.assertEqual({**{k: f"{v}%" for k, v in page_selective.CHANCE.items()}}, {page_selective.RISES: "50%", page_selective.NOTHING: "40%", page_selective.FALLS: "10%"})
        self.assertIn("Sizes: rises 50%, no trend shown 40%, falls 10%.", CARD)
        for start in ("conflict MORE THAN THE PLAIN ADAPTER (85%) and MORE THAN READ (75%)", "the written facts MORE THAN THE PLAIN ADAPTER (80%)", "NO DIFFERENCE SHOWN (75 to 90%)", "against the written facts NO DIFFERENCE SHOWN (65%)"):
            self.assertIn(start, CARD.replace("\n", " "))
        self.assertEqual({v for v, _ in page_selective.EXPECTED.values()}, {"MORE THAN THE PLAIN ADAPTER", "MORE THAN READ", "NO DIFFERENCE SHOWN"})

    def test_the_trend_has_the_words_of_the_program(self):
        self.assertEqual({page_selective.RISES, page_selective.FALLS, page_selective.NOTHING}, {selective.TREND[0][0], selective.TREND[1][0], selective.NO_TREND})
        for k in (page_selective.RISES, page_selective.FALLS, page_selective.NOTHING):
            self.assertIn(k, CARD)

    def test_the_figures(self):
        rng = random.Random(8)
        with tempfile.TemporaryDirectory() as tmp:
            for s, words, rows in ((of_sizes(rng), "models of five sizes", 5), (of_sizes(rng, small=("0.5B", "3B")), "models of five sizes", 5), (of_sizes(rng, missing=("7B",)), "models of four sizes", 4)):
                page_selective.figures(remedies(rng), s, pathlib.Path(tmp))
                for name, count in (("ways.svg", 10), ("sizes.svg", rows)):
                    drawn = xml.dom.minidom.parse(str(pathlib.Path(tmp) / name))
                    self.assertEqual(len(drawn.getElementsByTagName("circle")), 3 * 12 * count)
                text = (pathlib.Path(tmp) / "sizes.svg").read_text(encoding="utf-8")
                self.assertIn(words, text)
                self.assertEqual(text.count("does not count"), len(s["trend"].get("do not count", [])))


if __name__ == "__main__":
    unittest.main()
