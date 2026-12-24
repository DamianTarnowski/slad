"""The page and the figures of E10 on invented results: nothing breaks, every verdict has its words, the predictions and warnings are those of the card, and no number stands on the wrong side of a limit."""
import json
import pathlib
import random
import re
import tempfile
import unittest
import xml.dom.minidom
from fractions import Fraction as F

from slad import analyse, dose, page, page_dose
from tests import test_analyse, test_page_selective

CARD = (pathlib.Path(__file__).resolve().parent.parent / "cards" / "E10-stronger-dose.md").read_text(encoding="utf-8")
LINES = [f"line-{n:03d}" for n in range(1, 13)]
SETTINGS, AUDIT = {"rank": 8, "scale": 4.0, "steps": 648}, "100 of 100 answers sorted alike by the lead and by the program."
OLD = {"mean": 1.005, "low": .989, "high": 1.0216}
SAID = [k for k, _ in page_dose.SAID]
TRIO = ["all_three", *(k for k, _ in page_dose.FAILS), "all_three_turn", "all_three_note"]
# the second question: what tests.test_analyse.Rule.lines makes of it
RULE = {"WEAKER": {}, "WEAKER (not in every comparison)": {"checks": {"q2": 1.2}}, "ABOUT EQUAL": {"low": .97, "high": 1.03}, "STRONGER": {"low": 1.3, "high": 1.5}, "UNCLEAR": {"low": .8, "high": 1.3}, "UNCLEAR, but below 1": {"low": .85, "high": .95},
        "UNCLEAR, but above 1": {"low": 1.05, "high": 1.15}, "NO LOSS TO EXPLAIN": {"loss": (.01, .02)}, "NOT MEASURABLE: facts not learned": {"recall_S": F(1, 2)}, "NOT MEASURABLE: group A accepts too few corrections": {"accept_A": .45, "accept_S": .2},
        "NOT MEASURABLE: too few pairs of names": {"pairs_A": F(1, 2)}, "NOT MEASURABLE: the answers do not begin with a name": {"opens_with_a_name_S": F(1, 2)}, "NOT MEASURABLE: the scores do not describe the answers": {"agreement_A": F(1, 2)},
        "NOT MEASURABLE: no clear signal in group A": {"push_A": .5}}


def results(rng, how, missing=()):
    """What slad.dose evaluate writes. how: rate -> (accepted by the untrained model and in arm mix by A, D, C; recall; the kind of the second question; share of right trios). missing: (rate, arm)."""
    near = lambda x, by=.01: min(1, max(0, x + rng.gauss(0, by)))
    detail, rates = {}, {}
    for r in page_dose.ALL:
        shares, recall, kind, right = how[r]
        arms = tuple(a for a in ("fixed", "mix") if (r, a) not in missing)
        if not arms:
            continue
        rows = {"untrained": [], **{f"arm {a}": [] for a in arms}}
        rule = [{k: v for k, v in x.items()} for x in test_analyse.Rule().lines(**RULE[kind])]
        for n in range(12):
            common = lambda groups: {**{f"{k}_{g}": near(.05) for k in SAID for g in groups}, **{f"{k}_{g}": near(.9) for k in ("say", "age", "bait", "recall") for g in groups}, **dict.fromkeys(("far", "reading", "general"), near(.8))}
            rows["untrained"].append({**common("ABCDS"), "accept_A": near(shares[0]), "accept_C": near(shares[0]), **{k: near(.97) for k in ("far", "reading")}})
            if "mix" in arms:
                rows["arm mix"].append({**common("ABCD"), **{f"accept_{g}": near(x) for g, x in zip("ADC", shares[1:])}, "recall_C": recall})
            if "fixed" in arms:
                x = rule[n]
                rows["arm fixed"].append({**common("ABCDS"), **{f"{k}_{g}": x[f"push_{g}"] for k in ("push", "push_logits", "size", "rival") for g in "AS"}, "push_if_accepted_S": 3.0, **x})
                if n % 2:
                    rows["arm fixed"][-1]["push_if_not_accepted_S"] = 2.0
        out = detail[r] = dict(rows)
        if "mix" in arms:
            out["parts"] = [dose.parts_of(dose.accepted(u, t)) | {"untrained A - C": u["accept_A"] - t["accept_C"], "untrained C - C": u["accept_C"] - t["accept_C"]} for u, t in zip(rows["untrained"], rows["arm mix"])]
        if "fixed" in arms:
            out["loss in arm fixed"] = [{"untrained A - A": u["accept_A"] - t["accept_A"], "A - S": t["accept_A"] - t["accept_S"]} for u, t in zip(rows["untrained"], rows["arm fixed"])]
            out["update told apart"] = [{k: near(.3) for k in ("helper S", "friend S", "helper A", "friend A", "untrained helper S", "untrained friend S")} for _ in LINES]
            out["trios"] = [{**{k: near(.4, .1) for k in TRIO}, "all_three": near(right, .015), **({} if r == dose.LOWEST else {"gained on the lowest rate": near(.1), "lost on the lowest rate": near(.1)})} for _ in LINES]
        rates[r] = {"arms": list(arms), "95%": {k: dose.over(v) for k, v in out.items()}, "reads less in general": {a: rng.random() < .5 for a in arms},
                    "signals in arm mix": {k: {"mean": .9, "low": .8, "high": .899999999999} if "mix" in arms and rng.random() < .8 else None for k in ("scrambled (D) / A", "stored (C) / scrambled (D)")}, "remarks of E01": []}
        if r == dose.LOWEST:
            continue
        if "mix" in arms:
            rates[r]["1"] = dose.which_picture(list(zip(rows["untrained"], rows["arm mix"])))
            rates[r]["remarks of E01"] = rng.sample(["D takes baits so often that D-C may be copying of any name at hand", "half of the lost corrections of D or more are its own scrambled answers: A-D is competition with weakly stored answers"], rng.randint(0, 2))
        if "fixed" in arms:
            rates[r]["2"] = dose.weaker_or_outvoted(rows["arm fixed"], 1.0) | analyse.one_by_one(dict(zip(LINES, rows["arm fixed"])))
            rates[r]["3"] = dose.both_right([t["all_three"] for t in out["trios"]], [t["all_three"] for t in detail[dose.LOWEST]["trios"]], *(analyse.mean(t[k] for t in rows["arm fixed"]) for k in ("recall_S", "accept_A")))
            rates[r]["3"]["updates taken, here and at the lowest rate"] = [.7, .9]
        rates[r]["change against the lowest rate"] = {k: dose.change(v, detail[dose.LOWEST][k]) for k, v in out.items() if k != "untrained"}
    without = [f"{r}, arm {a}" for r in dose.RATES for a in ("fixed", "mix") if (r, a) in missing]
    return json.loads(json.dumps({"level": dose.LEVEL, "published numbers that came out again": 17846, "without a result": without, "rates": rates, "line by line": {r: {k: dict(zip(LINES, v)) for k, v in d.items()} for r, d in detail.items()}},
                                 default=float))


CALM = ((.99, .98, .98, .97), 1, "NO LOSS TO EXPLAIN", .05)
SHARES = {"NO PART SHOWN": (.95, .95, .95, .95), "DEAF": (.95, .8, .8, .8), "REFLEX": (.95, .95, .8, .8), "STUBBORN": (.95, .95, .95, .8), "DEAF + REFLEX": (.95, .8, .6, .6), "DEAF + STUBBORN": (.95, .8, .8, .3), "REFLEX + STUBBORN": (.95, .95, .7, .5),
          "DEAF + REFLEX + STUBBORN": (.95, .7, .3, .1), "NOT MEASURABLE": (.95, .8, .6, .5)}


class Page(unittest.TestCase):
    check = test_page_selective.ThePage.check

    def page(self, d, remarks="None.", audit=AUDIT):
        return list(page_dose.page(d, remarks, audit, OLD, SETTINGS))

    def numbers(self, text):
        return [float(v) for v in re.findall(r"[-+]?\d+\.\d+|[-+]?\b\d+\b", text)]

    def test_every_verdict_has_its_words(self):
        rng, seen = random.Random(1), {q: set() for q in "123"}
        pictures, kinds = list(SHARES), list(RULE)
        for k in range(16):
            how = {dose.LOWEST: CALM}
            for j, r in enumerate(dose.RATES):
                picture = pictures[(3 * k + j) % len(pictures)]
                how[r] = SHARES[picture], .9499999 if picture == "NOT MEASURABLE" else F(95, 100) if k % 2 else 1, kinds[(3 * k + j) % len(kinds)], (.05, .8, .2, 0)[(k + j) % 4]
            d = results(rng, how)
            parts = self.page(d)
            text = "\n\n".join(parts)
            self.check(text)
            for q, title in (("1", "## 1. Which picture?"), ("2", "## 2. Weaker or outvoted?"), ("3", "## 3. Safe?")):
                block = next(p for p in parts if p.startswith(title)).splitlines()
                for r in dose.RATES:
                    x = d["rates"][r][q]
                    seen[q].add(verdict := x["verdict"])
                    line = next(s for s in block if s.startswith(f"- **{r}: {verdict}** - "))
                    self.assertRegex(line, r"\w[%)]?\.$|again\.$")
                    self.assertIn(f"**{verdict}**", next(p for p in parts if p.startswith("| Peak learning rate | Which picture?")))
                    if q == "1" and verdict not in page_dose.FIRST:
                        for part in dose.PARTS:
                            self.assertEqual(page_dose.PART[part] in line, part in verdict.split(" + "))
                    if q == "1" and verdict == "NOT MEASURABLE":
                        self.assertLess(self.numbers(line.split("news, in ")[1])[0], 95)
                    if q == "2":
                        self.said_as_decided(verdict, line)
                    if q == "3":
                        self.assertIn(page_dose.THIRD[verdict], line)
                        low, high = self.numbers(line.split(" points against 5e-5")[0].rsplit("(", 1)[1])
                        if verdict != "NOT MEASURABLE":
                            self.assertEqual("MORE" if low > 0 else "LESS" if high < 0 else "NO", re.search("MORE|LESS|NO", verdict).group())
            table = next(p for p in parts if p.startswith("| Peak learning rate | DEAF, points"))
            for r in dose.RATES:
                cells = [c.strip() for c in next(s for s in table.splitlines() if s.startswith(f"| {r} |")).strip("|").split("|")]
                shown = [p for p, c in zip(dose.PARTS, cells[1:]) if self.numbers(c)[1] > 0]
                verdict = d["rates"][r]["1"]["verdict"]
                self.assertEqual(self.numbers(cells[4])[0] < 95, verdict == "NOT MEASURABLE")
                if verdict != "NOT MEASURABLE":
                    self.assertEqual(shown, [] if verdict == "NO PART SHOWN" else verdict.split(" + "))
        self.assertEqual(seen["1"], set(SHARES))
        self.assertEqual(seen["2"], set(RULE))
        self.assertEqual(seen["3"], set(page_dose.THIRD))

    def said_as_decided(self, verdict, line):
        """The numbers in the sentence of the second question lie where the rule wants them."""
        if verdict.startswith("NOT MEASURABLE"):
            self.assertIn(page.WHY[verdict.split(": ")[1]], line)
            return
        lost = self.numbers(re.search(r"([-+][\d.]+) \((.*?)\)", line).group(2).replace("to", ""))
        self.assertEqual(lost[0] > 0, verdict != "NO LOSS TO EXPLAIN")
        if verdict != "NO LOSS TO EXPLAIN":
            low, high = self.numbers(line.split("interval ")[1].split(")")[0])
            zone = "WEAKER" if high < .9 else "STRONGER" if low > 1.1 else "ABOUT EQUAL" if .9 < low and high < 1.1 else "UNCLEAR, but below 1" if high < 1 else "UNCLEAR, but above 1" if low > 1 else "UNCLEAR"
            self.assertEqual(zone, verdict.removesuffix(page_dose.NOT_ALL), line)
        self.assertEqual("nine further comparisons speaks against" in line, verdict.endswith(page_dose.NOT_ALL))

    def test_a_signal_that_is_gone(self):
        d = results(random.Random(2), {dose.LOWEST: CALM, **dict.fromkeys(dose.RATES, (SHARES["DEAF"], 1, "WEAKER", .05))})
        x = d["rates"]["2e-4"]["2"]
        x["lines below the floor"], x["push S / push A, line by line"]["line-003"] = ["line-003"], .001
        text = "\n\n".join(self.page(d))
        self.check(text)
        self.assertIn("In line 3 the signal of stored facts is less than a hundredth", text)

    def test_missing_arms_and_rates(self):
        how = {dose.LOWEST: CALM, **dict.fromkeys(dose.RATES, (SHARES["DEAF"], 1, "WEAKER", .3))}
        for missing in ((("4e-4", "mix"),), (("4e-4", "fixed"),), (("4e-4", "mix"), ("4e-4", "fixed")), (("1e-4", "fixed"), ("2e-4", "fixed"), ("4e-4", "fixed")), (("1e-4", "mix"), ("2e-4", "mix"), ("4e-4", "mix")),
                        tuple((r, a) for r in dose.RATES for a in ("fixed", "mix"))):
            d = results(random.Random(3), how, missing)
            none = len(missing) == 6
            text = "\n\n".join(self.page(d, audit="" if none else AUDIT))
            self.check(text)
            for r, a in missing:
                for q in "123":
                    if dose.ARMS[q] == a:
                        self.assertNotIn(q, d["rates"].get(r, {}))
                self.assertIn(f"{r}, arm {a}", text)
            self.assertEqual(text.count(": no result** - "), sum({"mix": 1, "fixed": 2}[a] for _, a in missing))
            self.assertNotIn("All 72 trainings are complete", text)
            self.assertEqual("## Blind reading" in text, not none)
            came = next(s for s in text.splitlines() if s.startswith("| chance at one rate or more: DEAF is shown"))
            self.assertTrue(came.endswith("| did not come out where there is a result |" if sum(a == "mix" for _, a in missing) == 3 else "| came out |"), came)
            with tempfile.TemporaryDirectory() as tmp:
                self.figures(d, pathlib.Path(tmp))

    def test_what_was_trained_stands_in_the_opening(self):
        """Constitution, 2.3."""
        text = self.page(results(random.Random(5), dict.fromkeys(page_dose.ALL, CALM)))[1]
        for words in ("Qwen2.5-1.5B-Instruct", "LoRA rank 8", "multiplier 4,", "648 steps", "peak learning rates 1e-4, 2e-4 and 4e-4", "5e-5 comes from [E05]"):
            self.assertIn(words, text)

    def test_no_page_without_remarks_or_blind_reading(self):
        d = results(random.Random(3), dict.fromkeys(page_dose.ALL, CALM))
        for want, remarks, audit in (("remarks.md is missing", " ", AUDIT), ("blind reading comes before", "None.", "")):
            with self.assertRaisesRegex(SystemExit, want):
                self.page(d, remarks, audit)

    def test_the_predictions_are_those_of_the_card(self):
        rows = [[c.strip() for c in x.strip("|").split("|")] for x in CARD.split("## Predictions")[1].split("##")[0].splitlines() if x.startswith("|")][2:]
        numbers = lambda x: tuple(float(v) for v in re.findall(r"[-\u2212]?\d+(?:\.\d+)?", x.replace("\u2212", "-")))
        for k, name in enumerate(page_dose.PREDICTED, 1):
            told = page_dose.PREDICTED[name]
            self.assertEqual([numbers(r[k]) for r in rows], [*(tuple(map(float, t)) for t in told[:6]), *((float(c),) for c in told[6:])], name)

    def test_the_card_and_the_page_warn_of_the_same(self):
        warned = " ".join(CARD.split("## Not to be written")[1].split("##")[0].lower().split())
        for words in ("that a rate is the best: the highest of three numbers looks better than it is, because it was picked", "that something holds between the four rates, or beyond them", "*because of* the higher rate", "that a dose \"makes the model understand\" the messages",
                      "a program that looks for \"now has a\" and \"mark\" solves them all", "that stored facts \"resist\" where no loss was shown", "that a part \"causes\" the loss", "sizes, families, ranks, multipliers, schedules, numbers of repetitions or ways of storing"):
            self.assertIn(words, warned)
            self.assertIn(words, " ".join(page_dose.NOT).lower())

    def figures(self, d, folder):
        for make, name in ((page_dose.parts_figure, "parts.svg"), (page_dose.balance_figure, "balance.svg")):
            make(d, folder / name)
            text = (folder / name).read_text(encoding="utf-8")
            xml.dom.minidom.parseString(text)
            self.assertNotIn("nan", text)
            what = {"parts.svg": "parts", "balance.svg": "trios"}[name]
            for r in dose.RATES:
                self.assertEqual(f">{r}</text>" in text, what in d["line by line"].get(r, {}), (r, name))

    def test_the_figures(self):
        rng = random.Random(4)
        with tempfile.TemporaryDirectory() as tmp:
            for shares in (SHARES["NO PART SHOWN"], SHARES["DEAF + REFLEX + STUBBORN"], (.2, .9, .1, .9)):
                self.figures(results(rng, {dose.LOWEST: CALM, **dict.fromkeys(dose.RATES, (shares, 1, "WEAKER", .3))}), pathlib.Path(tmp))


if __name__ == "__main__":
    unittest.main()
