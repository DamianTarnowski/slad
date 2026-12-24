"""The page and the figures of E11 on invented results: nothing breaks, every verdict has its words, the predictions and warnings are those of the card and of the reviews, and no number stands on the wrong side of a limit."""
import json
import pathlib
import random
import re
import tempfile
import unittest
import xml.dom.minidom
from fractions import Fraction as F

from slad import cured, dose, page_practice as page, practice
from slad.page import PRICE
from tests import test_page_selective

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARD, REVIEWS = ((ROOT / p).read_text(encoding="utf-8") for p in ("cards/E11-practice-with-news.md", "reviews/2026-12-24-e11.md"))
LINES = [f"line-{n:03d}" for n in range(1, 13)]
SETTINGS, AUDIT = {"rank": 8, "scale": 4.0, "steps": 648}, "100 of 100 answers sorted alike by the lead and by the program."
ARMS, RATES, CONTROL, BARE = practice.ARMS, practice.RATES, practice.CONTROL, practice.BARE
TRIO = [*(k for k, _ in page.FAILS), "all_three_turn", "all_three_note"]
EVEN = {"accept": (1, .2, .9, .9, .9), "right": (.05, .1, .05, .4), "recall": 1, "cost": {}, "by": .01}      # accepted by the untrained model, the control and the arms; right trios of the control and the arms


def results(rng, how, missing=()):
    """What slad.practice evaluate writes. how: rate -> what differs from EVEN. missing: (rate, arm)."""
    rates, detail = {}, {}
    for r in RATES:
        x, arms = EVEN | how.get(r, {}), [a for a in ARMS if (r, a) not in missing]
        if not arms:
            continue
        near = lambda v, by=x["by"]: F(v).limit_denominator(1000) + F(rng.gauss(0, by)).limit_denominator(1000)
        accepted, right = dict(zip((BARE, CONTROL, *ARMS), x["accept"])), dict(zip((CONTROL, *ARMS), x["right"]))
        table = {n: {w: {"corrections": near(accepted[w]), "recall_C": F(x["recall"]).limit_denominator(10 ** 9), **{k: near(.8 - (x["cost"].get(w, {}).get(k, 0))) for k in cured.PRICES if k != "recall_C"}} for w in (BARE, CONTROL, *arms)} for n in LINES}
        trios = {n: {w: {"all_three": near(right[w]), "updated": near(.7), **{k: near(.3) for k in TRIO if k != "updated"}} | ({"gained on the control": near(.1), "lost on the control": near(.1)} if w in ARMS else {}) for w in (CONTROL, *arms)} for n in LINES}
        rows = {}
        for w in (BARE, CONTROL, *arms):
            many = {**{f"{k}_{g}": .05 for k, _ in page.SAID for g in "ACD"}, **{k: 1.5 for k, _ in page.SIGNALS if w != BARE}, **{k: .9 for k, _ in page.BESIDE}}
            rows[w] = [{k: near(v) for k, v in many.items()} | {"accept_C": table[n][w]["corrections"], "accept_A": near(.9)} for n in LINES]
            rows[f"update told apart, {w}"] = [{k: near(.3) for k in ("helper C", "friend C", "helper A", "friend A")} for _ in LINES]
            rows[f"trios of D, {w}"] = [{"all_three": near(.2)} for _ in LINES]
            if w != BARE:
                rows[f"trios, {w}"] = [trios[n][w] for n in LINES]
            if w in ARMS:
                rows[f"gain of C minus gain of A, {w}"] = [{"corrections": near(.1)} for _ in LINES]
        some = lambda: None if rng.random() < .2 else {"mean": .9, "low": .8, "high": .95}
        rates[r] = {"arms": arms, **practice.answers(table, trios, arms, r), "95%": {k: dose.over(v) for k, v in rows.items()}, "reads less in general": {w: rng.random() < .5 for w in (CONTROL, *arms)},
                    "signals": {**{f"{w}, push_C / push_A": some() for w in (CONTROL, *arms)}, **{f"{a} / control, push_C": some() for a in arms}},
                    "loss per answer token": {CONTROL: {"C": [.1] * 4}, **{a: {"C": [.1] * 4, "D+": [.4, .2, .1, .05], "D-": [1, .5, .1, 0]} for a in arms}}}
        detail[r] = {k: dict(zip(LINES, v)) for k, v in rows.items()} | {"rule": table}
    return json.loads(json.dumps({"level": practice.LEVEL, "published numbers that came out again": 12808, "without a result": [f"{r}, arm {a}" for r in RATES for a in ARMS if (r, a) in missing], "rates": rates, "line by line": detail}, default=float))


# what to give to results() for every sentence of the first question about the arms, and for those about a dose
ONE = {"LESS THAN HALF": {"accept": (1, .2, .3, .3, .3)}, "UNCLEAR": {"accept": (1, .2, .6, .6, .6), "by": .05}, "MORE THAN HALF, FREE": {}, "MORE THAN HALF, AT A PRICE": {"cost": {a: {"far": .2, "recall_B": .3} for a in ARMS}},
       "MORE THAN HALF, PRICE UNCLEAR": {"cost": {a: {"reading": .05} for a in ARMS}}, "NOTHING TO RESCUE": {"accept": (1, .97, .97, .97, .97)}, "LOSS UNCLEAR": {"accept": (1, .9, .9, .9, .9)}, "NOT MEASURABLE": {"recall": .9499999}}
TWO = {"CONFLICT ACCEPTS MORE": {"accept": (1, .2, .6, .9, .9)}, "READ ACCEPTS MORE": {"accept": (1, .2, .9, .6, .9)}, "NO DIFFERENCE SHOWN": {}, "NOT MEASURABLE": {"recall": F(949, 1000)}}
THREE = ({"right": (.05, .05, .3, .8)}, {"right": (.3, .1, .8, .6)}, {"right": (.05, .05, .05, .05)}, {"recall": .5})


class Page(unittest.TestCase):
    check = test_page_selective.ThePage.check

    def page(self, d, remarks="None.", audit=AUDIT):
        return list(page.page(d, remarks, audit, SETTINGS))

    def numbers(self, text):
        return [float(v) for v in re.findall(r"[-+]?\d+\.\d+|[-+]?\b\d+\b", text)]

    def lines(self, parts, title):
        return next(p for p in parts if p.startswith(title)).splitlines()[2:]

    def test_every_verdict_has_its_words(self):
        rng, seen = random.Random(1), {q: set() for q in ("1", "2", "3", "guard against conflict")}
        for how in [*({"2e-4": a, "4e-4": b} for a, b in zip(ONE.values(), [*ONE.values()][1:] + [*ONE.values()][:1])), *({"2e-4": a, "5e-5": b} for a, b in zip(TWO.values(), THREE)), {"4e-4": THREE[1]}]:
            d = results(rng, how)
            parts = self.page(d)
            self.check("\n\n".join(parts))
            overview = [[c.strip(" *") for c in row.strip("|").split("|")] for row in next(p for p in parts if p.startswith("| Question |")).splitlines()[2:]]
            one, two, three = (self.lines(parts, t) for t in ("## 1. Do lost", "## 2. Does practice", "## 3. Does the same"))
            for r in RATES:
                x = d["rates"][r]
                row = {k[0]: k[2:] for k in overview if k[1] == r}
                for a, v in x["3"].items():
                    seen["3"].add(v["verdict"])
                    said = next(s for s in three if s.startswith(f"- **{r}, {a}: {v['verdict']}** - "))
                    self.assertIn(page.THIRD[v["verdict"]], said)
                    self.assertEqual(row["3. Does the same fact change *and* stay?".strip(" *")][ARMS.index(a)], v["verdict"])
                    self.the_third_as_decided(v["verdict"], said)
                look = x["guard against conflict"]["verdict"]
                seen["guard against conflict"].add(look)
                said = next(s for s in three if s.startswith(f"- **{r}, guard against conflict: {look}** - "))
                self.assertEqual(row["3. Does the same fact change *and* stay?"][3].replace("*", ""), f"guard against conflict: {look}")
                if look != practice.UNLEARNT:
                    self.a_difference(said, {"GUARD MORE OFTEN": 1, "CONFLICT MORE OFTEN": -1, practice.OPEN: 0}[look])
                if r == "5e-5":
                    self.assertFalse({"1", "2"} & set(x) or "1. Do lost corrections come back?" in row)
                    continue
                self.assertEqual(row["1. Do lost corrections come back?"][3].replace("*", ""), f"conflict against read: {x['2']['verdict']}")
                seen["2"].add(x["2"]["verdict"])
                said = next(s for s in two if s.startswith(f"- **{r}: {x['2']['verdict']}** - "))
                if x["2"]["verdict"] != practice.UNLEARNT:
                    self.a_difference(said, {"CONFLICT ACCEPTS MORE": 1, "READ ACCEPTS MORE": -1, practice.OPEN: 0}[x["2"]["verdict"]])
                for a, v in x["1"].items():
                    seen["1"].add(v["verdict"])
                    said = [s for s in one if s.startswith(f"- **{r}{'' if v['verdict'] in page.FOR_ALL else f', {a}'}: {v['verdict']}** - ")]
                    self.assertEqual(len(said), 1)
                    self.assertEqual(row["1. Do lost corrections come back?"][ARMS.index(a)], v["verdict"])
                    if v["verdict"] == page.AT_A_PRICE:
                        self.assertEqual(said[0].split("elsewhere: ")[1], "; ".join(PRICE[k].format(all="B and C") for k in v["costs"]) + ".")
                    if v["verdict"] == practice.UNLEARNT:
                        self.assertLess(self.numbers(said[0].split("facts of C (")[1])[0], 95)
                self.the_numbers_of_the_rule(parts, r, x)
        self.assertEqual(seen, {"1": set(page.FIRST), "2": set(page.SECOND), "3": set(page.THIRD), "guard against conflict": set(page.LOOK)})
        self.assertEqual(set(ONE), set(page.FIRST))

    def a_difference(self, said, side):
        low, high = self.numbers(said.split("(")[-1])[:2]
        self.assertEqual((low > 0) - (high < 0), side, said)

    def the_third_as_decided(self, verdict, said):
        right, change = re.search(r"\(([^()]*?) to ([^()]*?)\), [-+][\d.]+ \(([-+][\d.]+) to ([-+][\d.]+)\) points against", said).groups()[:2], [float(v) for v in re.search(r"\(([-+][\d.]+) to ([-+][\d.]+)\) points against", said).groups()]
        if verdict == practice.UNLEARNT:
            return
        side = (change[0] > 0) - (change[1] < 0)
        self.assertEqual(side, {"BOTH": 1, "MORE": 1, "LESS": -1, "NO D": 0}[verdict[:4]], said)
        self.assertEqual(side == 1 and float(right[0]) > 50, verdict.startswith("BOTH"), said)

    def the_numbers_of_the_rule(self, parts, r, x):
        """The tables of the first question lie where the rule wants them."""
        cells = next([c.strip() for c in s.strip("|").split("|")] for s in next(p for p in parts if p.startswith("The numbers of the rule")).splitlines() if s.startswith(f"| {r} |"))
        prices = [[c.strip() for c in s.strip("|").split("|")] for s in next(p for p in parts if p.startswith(f"**What it costs at {r}.**")).splitlines()[4:]]
        self.assertEqual(len(prices), 8)
        lost = self.numbers(cells[1])
        for k, (a, v) in enumerate(x["1"].items()):
            middle, cost = self.numbers(cells[2 + k]), [self.numbers(row[2 + k]) for row in prices]
            want = "NOTHING TO RESCUE" if lost[2] <= 10 else "LOSS UNCLEAR" if lost[1] <= 10 else "LESS THAN HALF" if middle[2] < 0 else "UNCLEAR" if middle[1] <= 0 else \
                "MORE THAN HALF, " + ("FREE" if all(c[2] < 5 for c in cost) else "AT A PRICE" if any(c[1] > 5 for c in cost) else "PRICE UNCLEAR")
            self.assertIn(v["verdict"], (want, practice.UNLEARNT))
            self.assertEqual(v["verdict"] == practice.UNLEARNT, x["recall of C in the control"] < .95)

    def test_missing_arms_and_rates(self):
        every = [(r, a) for r in RATES for a in ARMS]
        for missing in ([("4e-4", "guard")], [("2e-4", "read"), ("4e-4", "conflict")], every[6:], every[:3], every[3:], [("2e-4", "read"), ("2e-4", "conflict")]):
            d = results(random.Random(3), {}, missing)
            parts = self.page(d)
            text = "\n\n".join(parts)
            self.check(text)
            whole = {r for r in RATES if not [m for m in missing if m[0] == r]}
            for title, rates, arms in (("## 1. Do lost", practice.RESCUE, ARMS), ("## 2. Does practice", practice.RESCUE, practice.PAIR), ("## 3. Does the same", RATES, ARMS)):
                block = self.lines(parts, title)
                for r in rates:
                    gone = [a for a in arms if (r, a) in missing]
                    self.assertEqual(sum(s.startswith(f"- **{r}") and ": no result**" in s for s in block), bool(gone), (title, r))
                    if len(gone) == len(arms) or title.startswith("## 2") and gone:
                        self.assertEqual(sum(s.startswith(f"- **{r}") for s in block), 1)
            for r, a in missing:
                self.assertIn(f"{r}, arm {a}", text)
            self.assertNotIn("All 108 trainings are complete", text)
            self.assertIn("no result", next(p for p in parts if p.startswith("| Question |")))
            with tempfile.TemporaryDirectory() as tmp:
                self.figures(d, pathlib.Path(tmp), whole)

    def test_what_was_trained_stands_in_the_opening(self):
        """Constitution, 2.3."""
        text = self.page(results(random.Random(5), {}))[1]
        for words in ("Qwen2.5-1.5B-Instruct", "LoRA rank 8", "multiplier 4,", "648 steps", "peak learning rates 5e-5, 2e-4 and 4e-4", "from [E05](../E05) for 5e-5"):
            self.assertIn(words, text)

    def test_no_page_without_remarks_or_blind_reading(self):
        d = results(random.Random(3), {})
        for want, remarks, audit in (("remarks.md is missing", " ", AUDIT), ("blind reading comes before", "None.", "")):
            with self.assertRaisesRegex(SystemExit, want):
                self.page(d, remarks, audit)

    @staticmethod
    def told(text):
        """First cell of a row -> its numbers, from every table of a part of the card or of a review. An empty cell or a dash is None, a known number in brackets too."""
        out = {}
        for x in text.splitlines():
            if x.strip().startswith("|") and "---" not in x:
                head, *cells = [c.strip() for c in x.strip().strip("|").split("|")]
                out.setdefault(head, []).append([None if not (v := re.search(r"[\d.]+", c)) or "(" in c else float(v.group()) for c in cells])
        return out

    def test_the_predictions_are_those_of_the_card_and_of_the_reviews(self):
        card = self.told(CARD.split("## Predictions")[1].split("## Power")[0])
        first = {1: self.told(REVIEWS.split("**Predictions for draft 1**")[1].split("## Gemini")[0]), 2: self.told(REVIEWS.split("#### Predictions")[1].split("If `MORE THAN HALF`")[0])}
        mine = lambda some, k: [None if v is None else float(v[k]) for v in some]
        for words, some, key in (("accepted", page.ACCEPTED, 0), ("trios", page.RIGHT, 1)):
            for w in some:
                row = {CONTROL: ("accepted corrections of C, %: control", "right trios of C, %: control")[key]}.get(w, w)
                self.assertEqual(mine(some[w], 0), card[row][0 if w == CONTROL else key], (words, w))
                if w != "guard":
                    for k, told in first.items():           # their first column was about another dose, 1e-4
                        self.assertEqual(mine(some[w], k)[1:], told[row][0 if w == CONTROL else key][1:], (words, w, k))
        names = ("a shown loss of more than ten points", "read MORE THAN HALF", "conflict MORE THAN HALF", "guard MORE THAN HALF", "CONFLICT ACCEPTS MORE", "read MORE OFTEN THAN WITHOUT PRACTICE or better", "conflict the same", "guard the same", "GUARD MORE OFTEN", "guard BOTH, MORE OFTEN THAN NOT")
        for name, (words, *some) in zip(names, page.CHANCES, strict=True):
            self.assertEqual(mine(some, 0), card[name][0], words)
            if "guard" not in name.lower():
                for k, told in first.items():
                    self.assertEqual(mine(some, k)[1:], told[name][0][1:], (words, k))
        second = self.told(REVIEWS.split("4. **My predictions**")[1].split("## Gemini on draft 3")[0])
        for row, some in (("Accepted C", page.ACCEPTED["guard"]), ("Right trios C", page.RIGHT["guard"]), ("MORE THAN HALF", page.CHANCES[3][1:]), ("MORE OFTEN or better", page.CHANCES[7][1:]), ("GUARD MORE OFTEN", page.CHANCES[8][1:]), ("BOTH", page.CHANCES[9][1:])):
            self.assertEqual(mine(some, 1), second[row][0], row)
        for row, at in (("Accepted C", page.ACCEPTED), ("Right trios C", page.RIGHT), ("MORE OFTEN or better", {"read": page.CHANCES[5][1:], "conflict": page.CHANCES[6][1:]})):
            self.assertEqual([float(at[a][0][1]) for a in ("read", "conflict")], second[row][1], row)
        gemini = REVIEWS.split("## Gemini on draft 3")[1].split("4. Predictions:")[1].split("\n\n")[0].split("\n")
        shares = lambda text: [[float(v) for v in re.findall(r"\d+(?=%)", part)] for part in re.findall(r"\*\*([^*]*%)\*\*", text)]
        guard, read, conflict = (shares(next(s for s in gemini if f"- **{a}** " in s)) for a in ("guard", "read", "conflict"))
        self.assertEqual(guard, [[v for v in mine(some, 2) if v is not None] for some in (page.ACCEPTED["guard"], page.RIGHT["guard"], *(page.CHANCES[k][1:] for k in (3, 7, 8, 9)))])
        self.assertEqual([read, conflict], [[[float(v)] for v in (page.ACCEPTED[a][0][2], page.RIGHT[a][0][2], page.CHANCES[k][1][2])] for a, k in (("read", 5), ("conflict", 6))])

    def test_the_card_and_the_page_warn_of_the_same(self):
        warned = " ".join(CARD.split("## Not to be written")[1].split("##")[0].lower().split())
        for words in ("teaches to understand\" news, or that an arm \"can tell\" changes from look-alikes", "solves them all", "that more right trios alone mean telling apart", "an arm that takes fewer names from any news keeps more stored ones and loses updates", "shows why the", "if a gains as much as c, the arm restored reading in general",
                      "that a gain needs reading and not the mere presence of conversations, or that it does not come from fewer rehearsals of d", "only guard against conflict speaks about them", "is the best because its number is the highest, or that an effect grows with the dose: the change between the doses gets no verdict",
                      "anything about look-alikes of other kinds, longer conversations, other shares of practice, sizes, families, ranks, multipliers or schedules", "that this replaces e03, which asks at 5e-5 on the reference machine"):
            self.assertIn(words, warned)
            self.assertIn(words, " ".join(page.NOT).lower())

    def figures(self, d, folder, whole=RATES):
        page.panels(d, "", "accept_C", "title", "note", folder / "corrections.svg", bare=True)
        page.panels(d, "trios, ", "all_three", "title", "note", folder / "trios.svg")
        page.balance_figure(d, folder / "balance.svg")
        for name in ("corrections", "trios", "balance"):
            text = (folder / f"{name}.svg").read_text(encoding="utf-8")
            xml.dom.minidom.parseString(text)
            self.assertNotIn("nan", text)
            self.assertEqual("no result" in text, any(not d["rates"].get(r) for r in RATES) if name == "balance" else set(whole) != set(RATES), name)

    def test_the_figures(self):
        rng = random.Random(4)
        with tempfile.TemporaryDirectory() as tmp:
            for how in ({}, {r: {"right": (0, 1, 1, 0), "accept": (1, 0, 0, 1, 1)} for r in RATES}):
                self.figures(results(rng, how), pathlib.Path(tmp))


if __name__ == "__main__":
    unittest.main()
