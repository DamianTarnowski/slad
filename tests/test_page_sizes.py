"""The page and the figure of E05 on invented series: nothing breaks, the registered sentences stand on it word by word, and no word promises more."""
import pathlib
import random
import re
import sys
import tempfile
import unittest
import xml.dom.minidom

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_second_sizes as invented  # noqa: E402
from slad import page_sizes, sizes  # noqa: E402
from slad.between import between  # noqa: E402
from slad.page import CHECKS  # noqa: E402

CARD = (sizes.ROOT / "cards" / "E05-larger-models.md").read_text(encoding="utf-8")
FIRST = sizes.e01()


def series(rng):
    made = invented.studies(rng)
    for r in made.values():
        r["decision"]["checks"] = {k: rng.choice((None, .8)) for k in CHECKS}
    found = sizes.compare(made)
    other = invented.study(rng, invented.X["1.5B"], {"a": .9, "gap": .3, "rise": 0, "r": .8, "factor": 1, "mixed": False, "sd": .05})
    found["the repetition of E01, rented card / reference machine"] = between(made["1.5B"]["decision"], other["decision"], invented.LINES) if "1.5B" in made else "not compared"
    cards = {s: {"lines": FIRST["lines"], "wordings": FIRST["wordings"], "settings": {**FIRST["settings"], "lr": rng.choice(sizes.GRID)}} for s in made}
    return found, made, cards


def page(found, made, cards, remarks="None.", **more):
    return list(page_sizes.page(found, made, cards, remarks, {s: "step 3: no rate of the grid stores the facts" for s in sizes.SIZES if s not in made}, **more))


class ThePage(unittest.TestCase):
    def test_invented_series(self):
        rng, said = random.Random(5), set()
        for _ in range(120):
            found, made, cards = series(rng)
            parts = page(found, made, cards)
            text = "\n\n".join(parts)
            for what, part in (("gap", parts[2]), ("ratio", parts[3])):
                sentence = found[what]["sentence"]
                self.assertIn(page_sizes.capital(sentence) + ".", part)
                self.assertEqual("97.5% interval" in part, "mean" in found[what])
                said.add(page_sizes.body(sentence))
            self.assertNotRegex(text, r"\bnan\b|\binf\b|None\b(?!\.)|\{|\}")
            for table in re.findall(r"(?:^\|.*\n?)+", text, re.M):
                self.assertEqual(len({row.count("|") for row in table.strip().split("\n")}), 1, table[:300])
            self.assertEqual(text.count("| came out"), 2)
            about_all = [not found[k]["do not count"] if "do not count" in found[k] else True for k in ("gap", "ratio")]
            self.assertEqual("Both intervals together hold with 95%" in text, all(about_all) and all("mean" in found[k] for k in ("gap", "ratio")))
            self.assertEqual("Not every size counts for every sentence" in text, not all(about_all))
            self.assertIn("the 1.5B model", parts[4])                       # the repetition stands next to the sentences, whatever it says
            for s in sizes.SIZES:
                self.assertEqual(f"the model of {s[:-1]} billion (step 3" in text, s not in made)
            missing = found["ratios that are missing or below 0.01"]
            self.assertEqual(len(re.findall(r"\| (?:no pair of names whose|the signal of A is not|below 0\.01)", text)), len(missing))
        self.assertEqual(said, {*page_sizes.CHANCE, "fewer than three sizes can be measured"})

    def test_the_words_are_those_of_the_card(self):
        plain = " ".join(CARD.split())
        for sentence in page_sizes.CHANCE:
            self.assertIn(sentence, plain)
        table = [[c.strip() for c in row.strip("|").split("|")] for row in CARD.split("## Predictions")[1].split("\n") if row.startswith("| ")]
        want = {row[0]: row[1:] for row in table}
        numbers = lambda k: [[float(x) for x in c.split(",")] for c in want[k]]
        self.assertEqual([[*map(float, g)] for g, _ in page_sizes.PREDICTED.values()], numbers("Gap A − S in points: 0.5B, 1.5B, 3B, 7B, 14B"))
        self.assertEqual([[*r] for _, r in page_sizes.PREDICTED.values()], numbers("Ratio r in the same order"))
        self.assertEqual([" / ".join(str(page_sizes.CHANCE[k][i]) for k in list(page_sizes.CHANCE)[:3]) + "%" for i in range(3)], want["The gap rises / falls / no trend or no sentence"])
        for k, row in zip(list(page_sizes.CHANCE)[3:], ("The ratio falls by more than a tenth", "stays within a tenth", "rises by more than a tenth", "undecided or no sentence"), strict=True):
            self.assertEqual([f"{p}%" for p in page_sizes.CHANCE[k]], want[row])

    def test_a_missing_size_does_not_fulfil_a_prediction(self):
        rng = random.Random(8)
        for _ in range(200):
            found, made, cards = series(rng)
            if found["gap"]["sentence"].startswith("exploratory") and "rises" in found["gap"]["sentence"]:
                break
        text = "\n".join(page(found, made, cards))
        self.assertRegex(text, r"\"no trend of the gap was shown\" or no sentence over all registered sizes \|.*\| came out: the sentence above is not about all")

    def test_the_side_look_and_the_blind_reading(self):
        rng = random.Random(12)
        while True:
            found, made, cards = series(rng)
            if {"1.5B", "7B"} <= set(made):
                break
        text = "\n".join(page(found, made, cards, side={"7B-rate-of-1.5B": {"per_line": {"fixed": made["7B"]["per_line"]["fixed"]}}}, audit="| 200 | sorted alike |"))
        rows = [row for row in text.split("## How much the learning rate matters")[1].split("##")[0].split("\n") if row.startswith("| 7B")]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0].split("|")[3:], rows[1].split("|")[3:])        # the same trainings here, so only the rate differs
        self.assertIn(page_sizes.rate(cards["1.5B"]["settings"]["lr"]), rows[1])
        self.assertIn("## Blind reading", text)

    def test_the_figure(self):
        rng = random.Random(6)
        with tempfile.TemporaryDirectory(prefix="slad-test_") as folder:
            for _ in range(15):
                found, made, _ = series(rng)
                out = pathlib.Path(folder) / "sizes.svg"
                page_sizes.figure(found, made, out)
                svg = xml.dom.minidom.parse(str(out)).documentElement
                for c in svg.getElementsByTagName("circle"):
                    self.assertTrue(40 <= float(c.getAttribute("cx")) <= 915 and 60 <= float(c.getAttribute("cy")) <= 336, c.toxml())
                blind = sum(v.startswith("NOT MEASURABLE") for v in found["verdicts"].values())
                words = [t.firstChild.data for t in svg.getElementsByTagName("text")]
                self.assertEqual(words.count("not measurable"), blind)
                ends = [float(t.getAttribute("y")) for t in svg.getElementsByTagName("text") if t.firstChild.data in ("never asked (A)", "stored (S)")]
                self.assertGreaterEqual(abs(ends[0] - ends[1]), 15.9)

    def test_no_page_without_remarks(self):
        found, made, cards = series(random.Random(1))
        with self.assertRaises(SystemExit):
            page(found, made, cards, " \n")
        with self.assertRaises(SystemExit):                                 # a size without a registration needs its reason
            list(page_sizes.page({**found}, {s: r for s, r in made.items() if s != "7B"}, cards, "None."))


if __name__ == "__main__":
    unittest.main()
