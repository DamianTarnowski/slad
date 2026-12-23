"""The words for the results: is there a sentence for everything the rules can say, and do the numbers on the page come from the summary?"""
import copy
import itertools
import pathlib
import re
import unittest

from slad import analyse, between, cured, page, rescued

SLAD = pathlib.Path(page.__file__).parent
CARD = {"lines": list(range(1, 13)), "settings": {"rank": 8, "scale": 4.0, "lr": 5e-5}, "wordings": {"q1": "What is {np} called?", "q2": "Who is {np}?"}}
SPAN = lambda x, half=.02: {"mean": x, "low": x - half, "high": x + half, "sd": .01, "n": 12}
LINES = [f"line-{n:03d}" for n in range(1, 13)]


def decision(verdict="WEAKER", r=.71):
    return {"verdict": verdict, "push S / push A": r and SPAN(r), "checks": {k: r for k in page.CHECKS}, "lost corrections, A-S": SPAN(.4567), "push S / push A, line by line": {n: r or .5 for n in LINES},
            "lines below the floor": [], "most distant line": {"line": "line-005", "times the others": .8123}, "ratio mix: push of scrambled (D) / A": SPAN(.83), "ratio mix: push of stored (C) / scrambled (D)": None}


def one(verdict="WEAKER", r=.71):
    lines = {n: {"0": {"accept_A": .9111, "accept_B": .9333, "accept_S": .9222, "far": .85, "reading": .86}, "648": {"accept_A": .7333, "accept_B": .5111, "accept_S": .2444, "far": .83, "reading": .84, "push_A": 9.21, "push_B": 7.14, "push_S": 6.53, "rival_A": 5.32,
                                                                                         "rival_B": 8.27, "rival_S": 11.76}} for n in LINES}
    return {"decision": decision(verdict, r), "notes": ["the most distant ratio push S / push A is that of line-005", "far facts and reading fell"], "per_line": {"fixed": lines}}


def judged(verdict, prices, dear=.0):
    return {"verdict": verdict, "lost": SPAN(.6543), "beyond half": SPAN(.1), "price": {k: SPAN(dear) for k in prices}}


def two(verdict="MORE THAN HALF, FREE", dear=.0):
    ways = ("untrained", "plain", *rescued.JUDGED, "untrained-first", "text")
    return {"verdicts": {w: judged(verdict, rescued.PRICES, dear) for w in rescued.JUDGED}, "per_line": {n: {w: {**dict.fromkeys(rescued.PRICES, .7654), "corrections": .3456, "after_another_fact": .9} for w in ways} for n in LINES}}


def three(read="LESS THAN HALF", conflict="MORE THAN HALF, FREE", ahead="CONFLICT ACCEPTS MORE"):
    row = {"accept_C": .3456, "recall_beside_update_B": .8, "recall_beside_update_C": .9, "accept_A": .6543, "recall_B": .95, "recall_C": .9876, "far": .81, "reading": .82,
           **{f"recall_beside_{who}_{g}": .7 for who in ("helper", "friend") for g in "BC"}}
    return {"verdicts": {"read": judged(read, cured.PRICES), "conflict": judged(conflict, cured.PRICES), "conflict - read": {"verdict": ahead, "corrections": SPAN(.0321), "price of conflict over read": {k: SPAN(.0123) for k in cured.PRICES}}},
            "per_line": {n: {w: dict(row) for w in ("untrained", cured.CONTROL, *cured.ARMS)} for n in LINES}}


def spoken(*files):
    """Every verdict that stands in the programs as a text."""
    return {s for f in files for s in re.findall(r'"([A-Z][A-Z ,]{6,}(?:: [a-zA-Z ]+)?(?:, but \w+ 1)?)"', (SLAD / f).read_text(encoding="utf-8"))}


class Page(unittest.TestCase):
    def check(self, text):
        self.assertNotRegex(text, r"\bNone\b|\bnan\b|\{|\}|\?\?")
        self.assertIn("## Not to be concluded", text)
        self.assertIn("\n## Remarks by the lead\n\nNone needed.\n", text.replace("no deviation", "None needed."))
        for table in re.findall(r"(?:^\|.*\n)+", text, re.M):          # every row has as many cells as the head
            self.assertEqual(len({row.count("|") for row in table.splitlines()}), 1, table)

    def test_there_are_words_for_every_verdict_of_the_first_card(self):
        said = {s for s in spoken("analyse.py") if s.startswith(("NOT MEASURABLE", "UNCLEAR", "NO LOSS"))} | set(between.CLEAR)
        self.assertEqual({s.partition(": ")[2] for s in said if ": " in s}, set(page.WHY))
        self.assertGreaterEqual(len(said), 11)
        for verdict in sorted(said | {"UNCLEAR, but below 1", "UNCLEAR, but above 1"} | {f"{z} (not in every comparison)" for z in between.CLEAR}):
            for card in ("E01", "E04"):
                with self.subTest(verdict=verdict, card=card):
                    text = page.page(card, one(verdict), CARD, "no deviation", between.between(decision(), decision(verdict), LINES) if card == "E04" else None)
                    self.check(text)
                    self.assertIn(f"The verdict by the rule of the card: **{verdict}**.", text)
                    self.assertIn(page.MODEL[card], text)
                    self.assertIn("`audit/`: 100 random answers", text)
                    self.assertEqual("At least one of the nine" in text, "not in every" in verdict)
                    self.assertEqual("given without a verdict" in text, verdict.startswith("NO"))
        self.assertEqual(set(page.SAYS) - {"UNCLEAR, but below 1", "UNCLEAR, but above 1"}, set(page.NOT))

    def test_the_numbers_of_the_first_card(self):
        text = page.page("E01", one(), CARD, "no deviation")
        for part in ("rises 0.71 times as much", "(95% interval 0.69 to 0.73)", "| corrections of facts that were never asked (A) | 91.1% (91.1 to 91.1) | 73.3% (73.3 to 73.3) |",
                     "| corrections of facts stored by 24 repetitions (B) | 93.3% (93.3 to 93.3) | 51.1% (51.1 to 51.1) |", "| corrections of facts stored by 96 repetitions (S) | 92.2% (92.2 to 92.2) | 24.4% (24.4 to 24.4) |",
                     "| never asked (A) | 9.2 (9.2 to 9.2) | 5.3 (5.3 to 5.3) |", "| stored by 96 repetitions (S) | 6.5 (6.5 to 6.5) | 11.8 (11.8 to 11.8) |",
                     "multiplier 4 (alpha 32 in other libraries)", '| only the sentence "Update: my dentist is now X." | 0.71 |', '| only the question "What is my dentist called?" | 0.71 |', "(D / A, arm mix) | 0.83 | 0.81 to 0.85 |", "(C / D, arm mix) | cannot be formed | |", "that of line 5: 0.81 times the mean of the others",
                     "which training never touched | 85.0% (85.0 to 85.0) | 83.0% (83.0 to 83.0) |", "| questions about a short text | 86.0% (86.0 to 86.0) | 84.0% (84.0 to 84.0) |",
                     "| 12 | 0.710 |", "peak learning rate 5e-05",
                     "- far facts and reading fell\n\n(*far facts*: corrections of colours and numbers; *reading*: questions about a short text.)"):
            self.assertIn(part, text)
        self.assertNotIn("most distant ratio", text)      # that remark of the program stands above in better words
        less = one()
        less["per_line"]["fixed"]["line-003"]["648"]["push_B"] = None      # a line without a usable pair
        self.assertIn("| stored by 24 repetitions (B) | cannot be formed | 8.3 (8.3 to 8.3) |", page.page("E01", less, CARD, "no deviation"))
        self.assertIn("never asked minus those of stored facts: 45.7 points (95% interval 43.7 to 47.7)", page.page("E01", one("NO LOSS TO EXPLAIN"), CARD, "no deviation"))
        self.check(page.page("E01", one("NOT MEASURABLE: no clear signal in group A", None), CARD, "no deviation"))

    def test_a_signal_that_has_vanished(self):
        """Then the card wants the twelve ratios in the headline instead of their mean."""
        gone = one()
        gone["decision"]["lines below the floor"], gone["decision"]["push S / push A, line by line"]["line-004"] = ["line-004"], -.2
        text = page.page("E01", gone, CARD, "no deviation")
        self.check(text)
        self.assertIn("In line 4 the signal of stored facts is less than a hundredth", text)
        self.assertIn("instead of their mean: 0.710, 0.710, 0.710, -0.200, 0.710,", text)
        self.assertIn("(S / A, arm fixed) | see above | |", text)
        self.assertNotIn("0.71 times", text)
        self.assertNotIn("0.69 to 0.73", text)

    def test_the_remedies(self):
        said = {"NOTHING TO RESCUE", "LOSS UNCLEAR", "LESS THAN HALF", "UNCLEAR", *(f"MORE THAN HALF, {x}" for x in ("FREE", "AT A PRICE", "PRICE UNCLEAR"))}
        self.assertEqual(set(page.UNDONE), said)
        self.assertLessEqual({s for s in spoken("rescued.py") if not s.startswith("MORE")} - {"FREE", "AT A PRICE", "PRICE UNCLEAR"}, said)
        self.assertEqual({*rescued.PRICES, *cured.PRICES}, set(page.PRICE))
        for verdict in said:
            with self.subTest(verdict=verdict):
                text = page.page("E02", two(verdict, .08 if verdict.endswith("AT A PRICE") else 0), CARD, "no deviation")
                self.check(text)
                self.assertEqual(text.count(page.UNDONE[verdict]), 5)
                self.assertNotIn("audit", text)
                self.assertEqual("It costs, in points: recall of facts stored by 96 repetitions (S) 8.0 (6.0 to 10.0); recall of facts" in text, verdict.endswith("AT A PRICE"))
        self.assertIn("together S): +65.4 (+63.4 to +67.4) points (99% interval)", text)
        self.assertIn("| turn down: adapter at half strength | 34.6% (34.6 to 34.6) | 90.0% (90.0 to 90.0) | +10.0 (+8.0 to +12.0) |", text)
        self.assertIn('| recall after "my dentist now has a helper, X" (B and S) | 76.5% | +', text)
        self.assertIn("| recall after news about another fact (B and S) | 90.0% | +", text)
        self.assertIn("| | adapter as trained | subtract | tell | examples | turn down | stop early |", text)
        self.assertEqual(set(page.WORK), set(rescued.JUDGED))
        self.assertEqual([n.partition(":")[0] for n in (page.REMEDY[w] for w in rescued.JUDGED)], list(rescued.JUDGED.values()))      # called as in the card

    def test_the_cure(self):
        verdicts = list(page.UNDONE)
        for read, conflict in itertools.product(verdicts, verdicts):
            text = page.page("E03", three(read, conflict), CARD, "no deviation")
            self.check(text)
            self.assertEqual("was not needed for that" in text, read.startswith("MORE"))
            self.assertEqual("was not enough and that of arm conflict was" in text, read == "LESS THAN HALF" and conflict.startswith("MORE"))
            self.assertEqual("stored one stays open" in text, not read.startswith("MORE") and not (read == "LESS THAN HALF" and conflict.startswith("MORE")))
            self.assertIn("| recall of facts stored by 96 repetitions (C) | 98.8% | +0.0 (-2.0 to +2.0) | +0.0 (-2.0 to +2.0) | +1.2 (-0.8 to +3.2) |", text)
            self.assertIn("| recall after news about another fact (B and C) | 85.0% |", text)
            self.assertIn("| training without practice | 34.6% (34.6 to 34.6) | 85.0% (85.0 to 85.0) |", text)
            self.assertIn("without practice: +65.4 (+63.4 to +67.4) points (98.3% interval)", text)
            self.assertIn("news about another fact (B and C)", text)
        self.assertEqual(set(page.AHEAD), {s for s in spoken("cured.py")} | {"NOTHING TO RESCUE", "LOSS UNCLEAR"})
        for ahead, words in page.AHEAD.items():
            self.assertIn(f"{words} Measured difference in accepted corrections (C), conflict minus read: +3.2 (+1.2 to +5.2) points", page.page("E03", three(ahead=ahead), CARD, "no deviation"))

    def test_two_models(self):
        a, b = decision(), decision("ABOUT EQUAL", 1.0)
        text = page.page("E04", one(), CARD, "no deviation", between.between(a, b, LINES))
        self.check(text)
        self.assertIn("Qwen2.5-1.5B-Instruct: WEAKER. SmolLM2-1.7B-Instruct: ABOUT EQUAL. These are different verdicts", text)
        self.assertIn("0.71 (95% interval 0.71 to 0.71). The ratios are more than a tenth apart.", text)
        self.assertIn("SmolLM2-1.7B-Instruct: WEAKER. Both models have the same clear verdict.", page.page("E04", one(), CARD, "no deviation", between.between(a, a, LINES)))
        self.assertIn("SmolLM2-1.7B-Instruct: UNCLEAR.\n\n", page.page("E04", one(), CARD, "no deviation", between.between(a, decision("UNCLEAR"), LINES)))      # no word about agreement
        near = copy.deepcopy(b)
        near["push S / push A, line by line"] = {n: .71 * (1.05 + .15 * (i % 2)) for i, n in enumerate(LINES)}
        self.assertIn("The ratios are not told apart and not shown to be equal.\n\nWith twelve lines this is to be expected", page.page("E04", one(), CARD, "no deviation", between.between(a, near, LINES)))
        without = page.page("E04", one(), CARD, "no deviation", between.between(a, decision("NOT MEASURABLE: facts not learned"), LINES))
        self.assertIn("The ratios are not compared: one of the two is NOT MEASURABLE.", without)
        missing = decision("ABOUT EQUAL", 1.0)
        del missing["push S / push A, line by line"]["line-007"]
        pairs = page.page("E04", one(), CARD, "no deviation", between.between(a, missing, LINES))
        self.check(pairs)
        self.assertIn("The ratios are not compared: no ratio in line-007.", pairs)
        self.assertIn("| 6 | 0.710 | 1.000 |\n| 7 | 0.710 | none |", pairs)
        for card, other in (("E04", None), ("E01", between.between(a, b, LINES))):
            with self.assertRaisesRegex(SystemExit, "comparison of the two models"):
                page.page(card, one(), CARD, "no deviation", other)

    def test_no_page_without_a_word_about_deviations(self):
        for nothing in ("", " \n"):
            with self.assertRaisesRegex(SystemExit, "every deviation"):
                page.page("E01", one(), CARD, nothing)

    def test_the_cards_exist(self):
        self.assertEqual({c: (SLAD.parent / "cards" / f).exists() for c, f in page.CARDS.items()}, dict.fromkeys(page.CARDS, True))
        self.assertEqual(page.MODEL["E01"], "Qwen2.5-1.5B-Instruct")
        self.assertEqual(analyse.LOW, .9)


if __name__ == "__main__":
    unittest.main()
