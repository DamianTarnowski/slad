"""The page and the figure of E09 on invented results: nothing breaks, every verdict has its words, the predictions are those of the card, and no number stands on the wrong side of a limit."""
import itertools
import json
import pathlib
import random
import re
import tempfile
import unittest
import xml.dom.minidom

from slad import page_woken, woken
from slad.analyse import interval
from slad.rescued import PRICES
from tests import test_page_selective

CARD = (pathlib.Path(__file__).resolve().parent.parent / "cards" / "E09-asleep-while-reading.md").read_text(encoding="utf-8")
LINES = [f"line-{n:03d}" for n in range(1, 13)]
SETTINGS = {s: {"rank": 8, "scale": 4.0, "lr": 3e-5 if s in ("7B", "14B") else 5e-5} for s in page_woken.SIZES}
AUDIT = "100 of 100 answers sorted alike by the lead and by the program."
FREE, COSTS, OPEN = (f"MORE THAN HALF, {x}" for x in ("FREE", "AT A PRICE", "PRICE UNCLEAR"))
# verdict -> accepted corrections of S in never and always, the share of the loss that is still there in the way, and what one of the measures costs
STUDIES = {FREE: (.95, .4, .1, 0), COSTS: (.95, .4, .1, .2), OPEN: (.95, .4, .1, .05), "UNCLEAR": (.95, .4, .5, 0), "LESS THAN HALF": (.95, .4, .9, 0), "LOSS UNCLEAR": (.95, .85, .5, 0), "NOTHING TO RESCUE": (.95, .93, .5, 0),
           woken.NOT_MEASURABLE: (.95, .4, .5, 0)}
PATTERNS = ["".join(p) for p in itertools.product("01", repeat=4)]


def results(rng, wanted, unusual=()):
    """What slad.woken compare writes. wanted: size -> (verdict of all-but-news, verdict of question), NOT ASKED, or None for a size that was closed. unusual: sizes with scores of the first token that cannot be divided."""
    out = {k: {} for k in ("verdicts", "parts of the loss", "gains", "two switches", "scores", "means", "controls", "per_line")}
    for size in page_woken.SIZES:
        if not (of := wanted.get(size)) or of == woken.NOT_ASKED:
            out["verdicts"][size] = {"verdict": woken.GONE} if not of else {"verdict": woken.NOT_ASKED, "recall of S on file": rng.choice([1, .94, .9499999]), "loss on file": rng.choice([.03, .1, -.02])}
            continue
        never, always, table = *STUDIES[of[0]][:2], {}
        noise = .06 if "LOSS UNCLEAR" in of else .004
        for n in LINES:
            ways, more = {}, rng.gauss(0, noise)
            for w in woken.WAYS:
                part = {"never": 0, "always": 1, "answer": .35, "only-news": .1}.get(w)
                left, cost = (part, 0) if part is not None else (STUDIES[of[list(woken.JUDGED).index(w)]][2:])
                s = never - left * (never - always - more) + (rng.gauss(0, .02 if left == .5 else .004) if part is None else 0)
                row = {"corrections": s, "corrections_A": .97 + rng.gauss(0, .005), "turn": s + .02, "note": s - .02, "lost_to_the_stored_name": .8 * (1 - s), **{k: .9 for k in PRICES if k != "corrections_A"}}
                row["after_a_helper"] = .9 - cost + (rng.gauss(0, .04) if cost == .05 else 0)
                if w in woken.SCORED:
                    row |= {"push_A": 10 + rng.gauss(0, .3) if size not in unusual else -1, "push_S": 8 - 2 * left + rng.gauss(0, .3), "rival_A": 1.0, "rival_S": 4 + left, **{f"{k}_{g}": .9 for k in ("pairs", "agreement", "opens_with_a_name") for g in "AS"}}
                ways[w] = row
            table[n] = ways
        measurable = woken.NOT_MEASURABLE not in of
        found = woken.decide(table, measurable)
        out["verdicts"][size], out["parts of the loss"][size], out["scores"][size] = found, woken.parts_of_the_loss(table, found), woken.moved(table)
        out["gains"][size] = woken.gained(table)
        out["two switches"][size] = woken.switched(table, [{k: v / 100 for k, v in zip(PATTERNS, [50, 30, 10, 9.5, .5] + [0] * 11)} for _ in LINES])
        out["means"][size] = {w: {k: interval(t[w][k] for t in table.values()) for k in table[LINES[0]][w]} for w in woken.WAYS}
        out["controls"][size] = {"questions in each way": 16536, "always, as recorded": 16400, "never, as recorded": 15500, "slow answers by the adapter": 180, "of them the same text": 176, "slow answers by the untrained model": 60, "of them the same class": 58,
                                 "recall of S, always": .97 if measurable else .9499999, "recall of S on file": .98, "loss on file": .2, "corrections of D of arm mix, on file": interval(rng.gauss(.9, .02) for _ in LINES)}
        out["per_line"][size] = table
    return json.loads(json.dumps(out, default=float))


class Page(unittest.TestCase):
    check = test_page_selective.ThePage.check

    def page(self, d, remarks="None.", audit=AUDIT):
        return list(page_woken.page(d, remarks, audit, SETTINGS))

    def test_every_verdict_has_its_words(self):
        rng, seen = random.Random(1), set()
        after = [FREE, COSTS, OPEN, "UNCLEAR", "LESS THAN HALF"]                    # with one loss for both ways these can come together
        for k in range(15):
            wanted = {s: (after[(k + j) % 5], after[(k // 5 + 2 * j) % 5]) for j, s in enumerate(page_woken.SIZES)}
            for s, v in (("3B", "LOSS UNCLEAR"), ("7B", "NOTHING TO RESCUE"), ("14B", woken.NOT_MEASURABLE)):
                if k % 3 == 0:
                    wanted[s] = (v, v)
            if k % 4 == 1:
                wanted["0.5B"] = woken.NOT_ASKED
            d = results(rng, wanted, unusual=("1.5B",) if k % 5 == 0 else ())
            parts = self.page(d)
            text = "\n\n".join(parts)
            self.check(text)
            table = next(p for p in parts if p.startswith("## Accepted corrections of stored facts"))
            for size, v in d["verdicts"].items():
                if "verdict" in v:
                    self.assertIn(f"- **{size}: {v['verdict']}** - ", text)
                    continue
                for w, name in woken.JUDGED.items():
                    seen.add(found := v[w]["verdict"])
                    if wanted[size][0] not in ("LOSS UNCLEAR",):
                        self.assertEqual(found, wanted[size][list(woken.JUDGED).index(w)], (k, size, w))
                    block = next(p for p in parts if p.startswith(f"**{name[0].upper()}{name[1:]}** (*{w}*):"))
                    line = next(x for x in block.splitlines() if f": {found}** - " in x)
                    self.assertIn(size, re.findall(r"[\d.]+B", line.split(":")[0]))
                    self.assertIn(page_woken.SAYS[found], line)
                    row = [c.strip() for c in next(x for x in table.splitlines() if x.startswith(f"| {size} | {page_woken.WAY[w]} |")).strip("|").split("|")]
                    beyond, still, costs = row[2:]
                    self.assertEqual(costs == "-", not any(p["low"] > .05 for p in v[w]["price"].values()))
                    if found == woken.NOT_MEASURABLE or found in woken.NO_LOSS:
                        self.assertEqual(still, "-")
                        continue
                    for low, high, middle, up in ((*map(float, re.findall(r"-?\+?[\d.]+", beyond)[1:]), 0, 1), (*map(float, re.findall(r"-?[\d.]+", still)[1:]), 50, -1)):      # the printed ends tell the same verdict
                        side = "UNCLEAR" if low <= middle <= high else "MORE" if (low > middle) == (up > 0) else "LESS"
                        self.assertTrue(found.startswith(side), (found, beyond, still))
                    if found.endswith("A PRICE"):
                        self.assertIn(page_woken.PRICE["after_a_helper"], costs)
            for size, v in d["verdicts"].items():
                if v.get("verdict") == woken.NOT_ASKED:
                    recall, loss = re.findall(r"-?[\d.]+(?=%| points)", next(x for x in text.splitlines() if x.startswith(f"| {size} |") and x.endswith("| not asked |")))
                    self.assertTrue(float(recall) < 95 or float(loss) <= 10, (recall, loss))
        self.assertEqual(seen, set(STUDIES))

    def test_sizes_that_were_closed_or_not_asked(self):
        rng = random.Random(2)
        for gone in (("14B",), ("0.5B", "3B"), ("1.5B",), page_woken.SIZES):
            d = results(rng, {s: (FREE, "LESS THAN HALF") for s in page_woken.SIZES if s not in gone})
            with self.assertRaisesRegex(SystemExit, f"form: {re.escape(gone[0])} was closed on"):
                self.page(d)
            text = "\n\n".join(self.page(d, test_page_selective.told(*gone), AUDIT if len(gone) < 5 else ""))
            self.check(text)
            self.assertIn(": not available** - not available.", text)
            self.assertEqual(f"{100 - 20 * len(gone)} answers of the two ways with a verdict" in text, len(gone) < 5)
            if len(gone) < 5:
                rows = {x.split("|")[1].strip(): x.split("|")[-2].strip() for x in text.split("## Predictions")[1].split("##")[0].splitlines() if x.startswith("|")}
                self.assertEqual(rows["chance of MORE THAN HALF, asleep at the news, in at least one size"], "came out")
                self.assertEqual(rows["chance of MORE THAN HALF, awake from the question on, in at least one size"], "did not come out in the sizes that were asked")
                self.assertEqual(rows["the same, awake for the answer only, 1.5B"] == "-", "1.5B" in gone)
        d = results(rng, dict.fromkeys(page_woken.SIZES, woken.NOT_ASKED))
        text = "\n\n".join(self.page(d, audit=""))
        self.check(text)
        self.assertIn("**0.5B, 1.5B, 3B, 7B and 14B: NOT ASKED** - ", text)
        self.assertEqual(text.count("| not asked |"), 5)

    def test_what_was_trained_stands_in_the_opening(self):
        """Constitution, 2.3."""
        text = self.page(results(random.Random(5), dict.fromkeys(page_woken.SIZES, (FREE, FREE))))[1]
        for words in ("Qwen2.5-Instruct", "LoRA rank 8", "multiplier 4,", "learning rate 5e-5 (0.5B, 1.5B and 3B) and 3e-5 (7B and 14B)"):
            self.assertIn(words, text)

    def test_no_page_without_remarks_or_blind_reading(self):
        d = results(random.Random(3), dict.fromkeys(page_woken.SIZES, (FREE, FREE)))
        for want, remarks, audit in (("remarks.md is missing", " ", AUDIT), ("blind reading comes before", "None.", "")):
            with self.assertRaisesRegex(SystemExit, want):
                self.page(d, remarks, audit)

    def test_the_predictions_are_those_of_the_card(self):
        rows = [[c.strip() for c in x.strip("|").split("|")] for x in CARD.split("## Predictions")[1].split("##")[0].splitlines() if x.startswith("|")][2:]
        numbers = lambda x: tuple(int(v) for v in re.findall(r"\d+", x))
        for k, name in enumerate(page_woken.PREDICTED, 1):
            asleep, late, two, *chances = page_woken.PREDICTED[name]
            self.assertEqual([numbers(r[k]) for r in rows], [asleep, late, two, *((c,) for c in chances)], name)

    def test_the_card_and_the_page_warn_of_the_same(self):
        warned = " ".join(CARD.split("## Not to be written")[1].split("##")[0].lower().split())
        for words in ("loses the correction", "that the memory sits, or is fetched, at certain tokens or layers", "that the correction was read well", "that it was read better", "the mixture may do damage of its own",
                      "what the training does to every correction is in it, too", "that waking late does not work, if it does not work here", "these adapters were trained awake at every token", "that this confirms e05 or e06"):
            self.assertIn(words, warned)
            self.assertIn(words, " ".join(page_woken.NOT).lower())

    def test_the_figure(self):
        d = results(random.Random(4), {s: (FREE, "UNCLEAR") for s in page_woken.SIZES[1:]})
        with tempfile.TemporaryDirectory() as tmp:
            page_woken.figure(d, pathlib.Path(tmp) / "corrections.svg")
            text = (pathlib.Path(tmp) / "corrections.svg").read_text(encoding="utf-8")
        xml.dom.minidom.parseString(text)
        self.assertIn("1.5 billion", text)
        self.assertNotIn("0.5 billion", text)


if __name__ == "__main__":
    unittest.main()
