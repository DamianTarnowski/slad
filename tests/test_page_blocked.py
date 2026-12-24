"""The page and the figure of E08 on invented results: nothing breaks, every verdict has its words, the predictions are those of the card, and no number stands on the wrong side of a limit."""
import json
import pathlib
import random
import re
import tempfile
import unittest
import xml.dom.minidom

from slad import blocked, page_blocked
from slad.analyse import interval
from tests import test_page_selective

CARD = (pathlib.Path(__file__).resolve().parent.parent / "cards" / "E08-next-in-line.md").read_text(encoding="utf-8")
LINES = [f"line-{n:03d}" for n in range(1, 13)]
SOME = ("bar_touched", "strict_order", "stored_name_ahead_of_X", "X_ahead_of_the_rest", *(f"instead_of_the_stored_name_{c}" for c in blocked.CLASSES))          # nothing to divide by if no correction was lost
KEYS = ("accepted_A", "accepted_S", "accepted_S_barred", "accepted_A_barred", "accepted_S_untrained", "accepted_D_of_arm_mix", "lost_to_the_stored_name", "stored_name_returns", "won_from_the_stored_name",
        "won_from_other_answers", "lost_through_the_bar", "accepted_A_recorded", "accepted_S_recorded", "another_trained_name_after_nothing_S_barred", *(f"barred_{c}" for c in blocked.CLASSES), *(f"X_after_{k}_{w}" for k in page_blocked.AFTER for w in page_blocked.WHO), *SOME)
AUDIT = "100 of 100 answers sorted alike by the lead and by the program."
STUDIES = {blocked.NEARLY_ALL: (.95, .4, .99), blocked.MORE: (.95, .4, .75), blocked.UNCLEAR: (.95, .4, .5), blocked.LESS: (.95, .4, .2), blocked.NO_LOSS: (.95, .9, .5), blocked.NOT_MEASURABLE: (.3, .2, .5)}
E05 = {"verdicts": {"0.5B": "WEAKER", "1.5B": "WEAKER (not in every comparison)", "3B": "ABOUT EQUAL", "7B": "NO LOSS TO EXPLAIN"}}
E06 = {"verdicts": {"0.5B": "STRONGER", "14B": "UNCLEAR"}}


def results(rng, wanted, nothing_lost=()):
    """What slad.blocked compare writes. wanted: size -> verdict, sizes that are missing were closed."""
    out = {"verdicts": {}, "means": {}, "controls": {}, "per_line": {}}
    for size in page_blocked.SIZES:
        if size not in wanted:
            out["verdicts"][size] = {"verdict": blocked.GONE}
            continue
        a, s, part = STUDIES[wanted[size]]
        table = {}
        for n in LINES:
            row = {k: rng.random() for k in KEYS} | {"accepted_A": a + rng.gauss(0, .01), "accepted_S": s + rng.gauss(0, .01)}
            row["accepted_S_barred"] = s + part * (a - s) + rng.gauss(0, .005 if wanted[size] == blocked.NEARLY_ALL else .02)
            table[n] = row | (dict.fromkeys(SOME) if size in nothing_lost else {})
        found = lambda k: [t[k] for t in table.values() if t[k] is not None]
        out["verdicts"][size] = blocked.verdict(list(table.values()), a > .5)
        out["means"][size] = {k: interval(found(k)) if found(k) else None for k in KEYS}
        out["controls"][size] = {"recall of S": .97, "accepted corrections of A": a, "questions": 10368, "free answers as recorded": 10200, "answers that the bar did not change at the beginning": 2700, "compared with the slow way": 144, "of them agree": 140,
                                 "a score differs by, median": .25, "a score differs by, at most": 1.5}
        out["per_line"][size] = table
    return json.loads(json.dumps(out, default=float))


class Page(unittest.TestCase):
    check = test_page_selective.ThePage.check

    def test_every_verdict_has_its_words(self):
        rng, seen, names = random.Random(1), set(), list(STUDIES)
        for k in range(12):
            wanted = {s: names[(k + j) % 6] for j, s in enumerate(page_blocked.SIZES)}
            d = results(rng, wanted, nothing_lost=("7B",) if k % 3 == 0 else ())
            parts = list(page_blocked.page(d, E05, E06, "None.", AUDIT))
            text = "\n\n".join(parts)
            self.check(text)
            for size, v in d["verdicts"].items():
                self.assertEqual(v["verdict"], wanted[size], (k, size))
                seen.add(v["verdict"])
                line = next(x for x in parts[3].splitlines() if f"{v['verdict']}** - " in x)
                self.assertIn(size, re.findall(r"[\d.]+B", line.split(":")[0]))
                self.assertIn(page_blocked.SAYS[v["verdict"]], line)
                away = next(x for x in parts[4].splitlines() if x.startswith(f"| {size} |")).split("|")[-2].strip()
                if away == "-":
                    self.assertIn(v["verdict"], (blocked.NO_LOSS, blocked.NOT_MEASURABLE))
                    continue
                _, low, high = map(float, re.findall(r"-?[\d.]+", away))
                self.assertEqual(v["verdict"], blocked.LESS if high < 50 else blocked.UNCLEAR if low <= 50 else blocked.NEARLY_ALL if low > 90 else blocked.MORE, away)
            beside = next(p for p in parts if p.startswith("## Beside"))
            for size, words in (("0.5B", "the scores moved less for stored facts"), ("1.5B", "the scores moved less"), ("3B", "the scores moved about as much"), ("7B", "| NO LOSS TO EXPLAIN | - |"), ("14B", "undecided")):
                self.assertIn(words, next(x for x in beside.splitlines() if x.startswith(f"| {size} |")))
        self.assertEqual(len(seen), 6)

    def test_sizes_that_were_closed(self):
        rng = random.Random(2)
        for gone in (("14B",), ("0.5B", "3B"), ("1.5B",), page_blocked.SIZES):
            d = results(rng, {s: blocked.MORE for s in page_blocked.SIZES if s not in gone})
            with self.assertRaisesRegex(SystemExit, f"form: {re.escape(gone[0])} was closed on"):
                list(page_blocked.page(d, E05, E06, "None.", AUDIT))
            text = "\n\n".join(page_blocked.page(d, E05, E06, test_page_selective.told(*gone), AUDIT if len(gone) < 5 else ""))
            self.check(text)
            self.assertIn(": not available** - not available.", text)
            self.assertIn("because the machine\nbroke", text)
            self.assertEqual(f"{100 - 20 * len(gone)} answers with the bar, drawn at random" in text, len(gone) < 5)
            if len(gone) < 5:
                rows = {x.split("|")[1].strip(): x.split("|")[-2].strip() for x in text.split("## Predictions")[1].split("##")[0].splitlines() if x.startswith("|")}
                self.assertEqual(rows["chance of NEARLY ALL in at least one size"], "did not come out in the sizes that are there")
                self.assertEqual(rows["lost to the stored name, 1.5B, with the bar: X / another trained name / else"] == "-", "1.5B" in gone)

    def test_what_was_trained_stands_in_the_opening(self):
        """Constitution, 2.3."""
        text = list(page_blocked.page(results(random.Random(5), dict.fromkeys(page_blocked.SIZES, blocked.MORE)), E05, E06, "None.", AUDIT))[1]
        for words in ("Qwen2.5-Instruct", "LoRA rank 8", "multiplier 4,", "learning rate 5e-5 (0.5B, 1.5B and 3B) and 3e-5 (7B and 14B)"):
            self.assertIn(words, text)

    def test_no_page_without_remarks_or_blind_reading(self):
        d = results(random.Random(3), dict.fromkeys(page_blocked.SIZES, blocked.MORE))
        for want, remarks, audit in (("remarks.md is missing", " ", AUDIT), ("blind reading comes before", "None.", "")):
            with self.assertRaisesRegex(SystemExit, want):
                list(page_blocked.page(d, E05, E06, remarks, audit))

    def test_the_predictions_are_those_of_the_card(self):
        rows = [[c.strip() for c in x.strip("|").split("|")] for x in CARD.split("## Predictions")[1].split("##")[0].splitlines() if x.startswith("|")][2:]
        numbers = lambda x: tuple(int(v) for v in re.findall(r"\d+", x))
        for k, name in enumerate(page_blocked.PREDICTED, 1):
            away, instead, helper, friend, less, most = page_blocked.PREDICTED[name]
            self.assertEqual([numbers(r[k]) for r in rows], [away, instead, helper, friend, (less,), (most,)], name)

    def test_the_card_and_the_page_warn_of_the_same(self):
        warned = CARD.split("## Not to be written")[1].split("##")[0].lower()
        for words in ("remedy", "next in line says who comes after the winner, not by how much", "the bar takes out many tokens", "may also have lowered x or raised other names", "understood the update", "where in the model the choice is made"):
            self.assertIn(words, " ".join(warned.split()))
            self.assertIn(words, " ".join(page_blocked.NOT).lower())

    def test_the_figure(self):
        d = results(random.Random(4), {s: blocked.MORE for s in page_blocked.SIZES[1:]})
        with tempfile.TemporaryDirectory() as tmp:
            page_blocked.figure(d, pathlib.Path(tmp) / "shares.svg")
            text = (pathlib.Path(tmp) / "shares.svg").read_text(encoding="utf-8")
        xml.dom.minidom.parseString(text)
        self.assertIn("1.5 billion", text)
        self.assertNotIn("0.5 billion", text)


if __name__ == "__main__":
    unittest.main()
