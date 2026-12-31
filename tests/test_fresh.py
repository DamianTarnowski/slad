"""E48: fresh lines, and the verdicts on invented numbers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_fresh"""
import copy
import json
import pathlib
import re
import sys
import tempfile
import unittest
from fractions import Fraction
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from second import compare_fresh as both  # noqa: E402
from slad import fresh as w, page_fresh as page, variety as s  # noqa: E402
from tests import test_variety as old  # noqa: E402

LINES = s.names({"lines": w.LINES})
U, E, N = w.UNTRAINED, w.EIGHT, w.NATURAL
NEW_NAME = dict(zip(s.names({"lines": s.LINES}), LINES, strict=True))


def table(f=(), n=(), asked=(), both_=(), wide=.02, **more):
    """The invented numbers of E42's test on the new lines. asked: way -> share named with an order. both_: way -> share with name and order."""
    t = old.table(f={E: .4, N: .6} | dict(f), n={E: .99, N: .99} | dict(n), wide=wide, **more)
    asked, both_, out = {E: .9, N: .8} | dict(asked), {E: .02, N: .12} | dict(both_), {way: {NEW_NAME[k]: copy.deepcopy(x) for k, x in t[way].items()} for way in (U, E, N)}
    exact = lambda x: Fraction(x).limit_denominator(1000)
    for way in (E, N):
        for k, x in enumerate(out[way].values()):
            there, whole = exact(asked[way] + (wide if (k + (way == N)) % 2 else -wide)), exact(both_[way] + (.01 if k % 2 else -.01))
            for p in s.UNSEEN:
                for o in s.ORDERS:
                    x["both"][p][o] = dict(zip(s.PARTS, (whole, there - whole, Fraction(0), 1 - there), strict=True))
                    x["N"][f"{p}+{o}"] = dict.fromkeys(s.NAMED, there)
    return out


def verdicts(t, controls=None):
    d = json.loads(json.dumps(s.plainly(w.result(t, controls)), allow_nan=False))
    return d, [x["verdict"] for x in d["verdicts"].values()], d["read together"]


class Lines(unittest.TestCase):
    def test_no_earlier_card_has_these_lines(self):
        for path in w.CARDS.glob("E*.json"):
            card = json.loads(path.read_text(encoding="utf-8"))
            if card.get("card") != "E48":
                self.assertFalse(set(w.LINES) & {x for x in card.get("lines") or () if isinstance(x, int)}, path.name)

    def test_who_is_asked_what(self):
        self.assertEqual([(way, which, len(w.lines_of(way, which))) for way in w.WAYS for which in w.lists_of(way)], [(U, "general", 1), (U, "controls", 3), *((way, which, k) for way in (E, N) for which, k in (("general", 12), ("facts", 12), ("controls", 3)))])
        self.assertEqual((w.lines_of(U, "facts"), w.lines_of(E, "general")[0], w.lines_of(E, "controls")), ([], "line-013", ["line-013", "line-017", "line-021"]))

    def test_the_card_says_what_the_program_does(self):
        text = page.CARD.read_text(encoding="utf-8")
        for x in ("lines 13 to 24", "2.98087243005", w.TRADE, w.NO_PRICE, w.NO_LOSS, w.NOT_AGAIN, s.UNTESTED, s.ANOTHER, "slad-audit-E48"):
            self.assertIn(x, text)


class Claims(unittest.TestCase):
    def test_every_verdict(self):
        ten, more, less, none = s.NOT_TEN, s.MORE, s.LESS, s.NONE
        for change, want, word in (({}, [more, less, more, ten], w.TRADE), ({"asked": {N: .9}}, [more, none, more, ten], w.NO_PRICE), ({"asked": {E: .7}}, [more, more, more, ten], w.NO_LOSS), ({"f": {N: .4}}, [none, less, more, ten], w.NOT_AGAIN),
                                   ({"f": {N: .2}}, [less, less, more, ten], w.NOT_AGAIN), ({"both_": {N: .02}}, [more, less, none, ten], w.TRADE), ({"both_": {E: .3}}, [more, less, less, ten], w.TRADE), ({"n": {N: .7}}, [more, less, more, s.LOST_TEN], w.TRADE), ({"n": {N: .89}}, [more, less, more, s.NOT_SETTLED], w.TRADE)):
            with self.subTest(change):
                self.assertEqual(verdicts(table(**change))[1:], (want, word))

    def test_the_numbers(self):
        d = verdicts(table())[0]["verdicts"]
        for q, x in {"1": .2, "2": -.1, "3": .1, "4": 0}.items():
            self.assertAlmostEqual(d[q]["mean"], x, places=5)
            self.assertAlmostEqual(d[q]["high"] - d[q]["mean"], 2.98087243005 * d[q]["sd"] / 12 ** .5)
        self.assertEqual([list(d[q]["shares"]) for q in d], [[U, E, N], [E, N], [E, N], [E, N]])
        self.assertEqual(list(d["2"]["computed again"]), [*(f"without {x}" for x in (*s.UNSEEN, *s.ORDERS)), *s.NAMED[1:]])

    def test_a_line_that_failed(self):
        for lost, verdict in (("20/100", s.NOT_TEN), ("21/100", s.NOT_SETTLED)):
            d = w.judged("4", dict.fromkeys(LINES, Fraction(0)) | {LINES[4]: -Fraction(lost)})
            self.assertGreater(d["low"], -.1)
            self.assertEqual(d["verdict"], verdict)
        for low, sign in ((0, 0), (1e-10, 0), (1e-8, 1)):
            with mock.patch.object(w, "claim", lambda xs, point: {"mean": 0.0, "low": low, "high": .2, "sd": 0.0, "n": 12}):
                self.assertEqual(w.judged("2", dict.fromkeys(LINES, Fraction(0)))["verdict"], s.WORDS["orders"][sign])

    def test_not_measurable(self):
        half = Fraction(1, 2)
        for change, wrong in (({"home": {E: .949}}, set("1234")), ({"home": {E: .95}}, set()), ({"f": {E: .81}}, {"1"}), ({"orders_": {"listen": half}}, set()), ({"orders_": {"listen": half, "morning": half}}, set("123"))):
            with self.subTest(change):
                d, _, read = verdicts(table(**change))
                self.assertEqual({q for q, x in d["verdicts"].items() if x["verdict"] == s.UNFIT}, wrong)
                self.assertEqual(read == s.UNTESTED, bool(wrong & {"1", "2"}))

    def test_an_order_that_does_not_count(self):
        """It is in none of the first three claims, but in the tables."""
        t = table(orders_={"listen": Fraction(1, 2)})
        for x in t[N].values():
            for p in s.UNSEEN:
                x["both"][p]["listen"], x["N"][f"{p}+listen"] = dict(zip(s.PARTS, map(Fraction, (0, 0, 0, 1)), strict=True)), dict.fromkeys(s.NAMED, Fraction(0))
        d = verdicts(t)[0]
        self.assertAlmostEqual(d["verdicts"]["2"]["mean"], -.1, places=5)
        self.assertAlmostEqual(d["exploratory"]["named with an order, listen"]["mean"], -.9, places=5)

    def test_labels(self):
        self.assertEqual(verdicts(table(form=(.9, .9)))[0]["verdicts"]["1"]["labels"], [])
        for form in ((.89, 1), (1, .89)):
            d, got, read = verdicts(table(form=form))
            self.assertEqual((d["verdicts"]["4"]["labels"], got[0], read), (["form not learnt"], s.MORE, s.ANOTHER))
        self.assertEqual(verdicts(table(home={N: .94}))[0]["verdicts"]["1"]["labels"], ["facts not stored"])

    def test_names_that_nobody_trained_stop_everything(self):
        w.result(table(), {N: {"named, A, all four": .05}})
        with self.assertRaisesRegex(SystemExit, "natural, A: 5.1%"):
            w.result(table(), {N: {"named, A, all four": .051}})

    def test_the_comparison_sees_a_difference(self):
        d = verdicts(table(), {N: {"named, A, all four": 0.0}})[0]
        theirs = {k: x for k, x in d.items() if k != "level"}
        self.assertEqual(both.differences(d, theirs)[0], [])
        for change in (lambda x: x["verdicts"]["2"].update(low=.1), lambda x: x["line by line"][N]["named, default"].popitem(), lambda x: x.pop("forms learnt"), lambda x: x["95%"][E]["named, rules"].update(sd=.5)):
            other = copy.deepcopy(theirs)
            change(other)
            self.assertTrue(both.differences(d, other)[0])


class Reading(unittest.TestCase):
    def test_the_labels_of_the_lead(self):
        with tempfile.TemporaryDirectory() as folder:
            sheet, labels = pathlib.Path(folder) / "audit.txt", pathlib.Path(folder) / "labels.txt"
            row = {"way": N, "line": "line-013", "text": "x"}
            sheet.with_name("audit.txt.key.json").write_text(json.dumps({"1": {**row, "id": "general/default+listen/0", "label": "yes"}, "2": {**row, "id": "facts/default+listen/a", "label": "old,no"}}), encoding="utf-8")
            for text, alike in (("1 yes\n2 old,no\n", 2), ("1 yes\n2 old,yes\n", 1), ("1 no\n2 not,no\n", 0)):
                labels.write_text(text, encoding="utf-8")
                self.assertTrue(w.compare(sheet, labels).startswith(f"{alike} of 2 answers sorted alike"))
            for text in ("1 yes\n", "1 old,no\n2 old,no\n", "1 yes\n2 old\n", "1 yes\n1 yes\n"):
                labels.write_text(text, encoding="utf-8")
                with self.assertRaises(SystemExit):
                    w.compare(sheet, labels)


class Page(unittest.TestCase):
    CARD = "## What cannot be concluded\n\n- Something.\n\n## Forecasts of the lead, written before the trial\n\nNone.\n"

    def test_the_sentences_follow_the_verdicts(self):
        d42 = json.loads(page.OF_E42.read_text(encoding="utf-8"))
        for change, yes, no in (({}, "A different trade-off", "did not come again"), ({"asked": {N: .9}}, "is not confirmed here", "trade-off"), ({"f": {N: .4}}, "Our article withdraws the sentence", "trade-off"), ({"home": {E: .9}}, "could not be measured", "trade-off"), ({"form": (1, .8)}, "did not become what the card means", "trade-off")):
            with self.subTest(change):
                d = verdicts(table(**change))[0]
                page.check(d)
                text = "\n\n".join(x for x in page.page(d, d42, "", "100 of 100 answers sorted alike", self.CARD) if x)
                self.assertIn(yes, text), self.assertNotIn(no, text)
                self.assertTrue(re.search(r"\+21\.7 \(\+12\.4 to \+31\.0\)", text))
        self.assertIn("6 of 100 answers were sorted otherwise", "\n".join(page.page(d, d42, "", "94 of 100 answers sorted alike", self.CARD)))

    def test_every_verdict_has_a_sentence(self):
        self.assertEqual({(q, x) for q in w.CLAIMS for x in s.WORDS["loss" if q == "4" else "orders"].values()}, set(page.SAYS))
        self.assertEqual(set(page.READ), {w.TRADE, w.NO_PRICE, w.NO_LOSS, w.NOT_AGAIN, s.UNTESTED, s.ANOTHER})

    def test_other_numbers_stop_the_page(self):
        d = verdicts(table())[0]
        for change in (lambda x: x["verdicts"]["2"].update(mean=.3), lambda x: x["forms learnt"].update({"bare, request": .5})):
            other = copy.deepcopy(d)
            change(other)
            with self.assertRaisesRegex(SystemExit, "does not follow"):
                page.check(other)


if __name__ == "__main__":
    unittest.main()
