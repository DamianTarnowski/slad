"""E46: the verdicts on numbers whose verdicts are known beforehand (constitution 3.8), what is asked, and what stops the program. No model answers anything here. python -m unittest tests.test_ifeval"""
import json
import pathlib
import sys
import tempfile
import unittest
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import ifeval as s, page_ifeval as show, shared  # noqa: E402

LINES = s.names({"lines": s.LINES})
WAVE = [Fraction(k, 1000) for k in (3, -2, 1, 0, -1, 2, -3, 1, 2, -2, 0, -1)]
CARD = (s.CARD.parent / "E46-public-benchmark.md").read_text(encoding="utf-8")


def table(three, one_and_a_half=None, short=None, what=s.WITHOUT_LENGTH):
    """Shares of untrained, one, eight and, in 3B, natural. short: these shares in another count, usually the prompts without a length."""
    x = lambda v, w, other: {**dict.fromkeys(s.NUMBERS, Fraction(v).limit_denominator(1000) + w), what: Fraction(other).limit_denominator(1000) + w}
    out = {}
    for z, some in (("3B", three), ("1.5B", one_and_a_half)):
        if some:
            other = short or some
            out[z] = {w: {"all": x(v, 0, o)} if w == s.UNTRAINED else {n: x(v, k, o) for n, k in zip(LINES, WAVE if w == s.ONE else WAVE[::-1])} for w, v, o in zip(s.WAYS[z], some, other)}
    return out


WORSE = table((.55, .5, .3, .4), (.42, .4, .25))
words = lambda t: [v["verdict"] for v in s.decide(t).values()]


class Decision(unittest.TestCase):
    def test_every_verdict_and_every_word(self):
        self.assertEqual(words(WORSE), [s.LESS, s.LESS, s.LESS, s.LESS, s.MORE])
        for shares, word in (((.55, .5, .3, .3), s.ON), ((.55, .3, .3, .3), s.EITHER), ((.55, .65, .55, .5), s.AGAINST_ONE), ((.55, .55, .55, .55), s.OFF), ((.5, .4, .6, .6), s.OFF)):
            self.assertEqual(s.result(table(shares))["pattern"], {"3B": word, "1.5B": s.ABSENT})

    def test_the_numbers_of_a_claim(self):
        v = s.decide(WORSE)["2a"]
        self.assertAlmostEqual(v["mean"], -.2, places=9)
        self.assertAlmostEqual(v["high"] - v["mean"], s.POINTS[12] * v["sd"] / 12 ** .5, places=12)

    def test_a_loss_by_shortness_is_named(self):
        v = s.decide(table((.55, .5, .4, .4), short=(.5, .4, .4, .4)))["2a"]
        self.assertEqual((v["verdict"], v["would be another"]), (s.LESS, [s.WITHOUT_LENGTH]))
        self.assertIn("than the length of the answers", show.of_claim("2a", v))

    def test_a_loss_that_hangs_on_one_word_is_named(self):
        full = s.decide(table((.55, .5, .4, .4), short=(.4, .4, .4, .4), what=s.BEYOND))["2a"]
        self.assertEqual((full["verdict"], full["would be another"]), (s.LESS, [s.BEYOND]))
        self.assertIn(show.ONLY_FULL, show.of_claim("2a", full))
        beyond = s.decide(table((.55, .5, .5, .5), short=(.5, .5, .4, .4), what=s.BEYOND))["2a"]
        self.assertEqual((beyond["verdict"], beyond["computed again"][s.BEYOND]["verdict"]), (s.NONE, s.LESS))
        self.assertIn(show.ONLY_BEYOND, show.of_claim("2a", beyond))
        both = show.of_claim("2a", s.decide(WORSE)["2a"])
        self.assertTrue(show.ONLY_FULL not in both and show.ONLY_BEYOND not in both)

    def test_ten_lines_are_enough_and_nine_are_not(self):
        fewer = lambda k: {"3B": {w: dict(list(x.items())[:k]) for w, x in WORSE["3B"].items()}}
        self.assertEqual(s.decide(fewer(10))["1a"]["n"], 10)
        self.assertIn("Only 10 lines are whole", show.of_claim("1a", s.decide(fewer(10))["1a"]))
        with self.assertRaises(SystemExit):
            s.decide(fewer(9))

    def test_an_untrained_model_far_from_the_published_number_stops_everything(self):
        with self.assertRaises(SystemExit):
            s.result(table((.45, .4, .3, .3)))

    def test_the_time_decides_how_much_is_asked(self):
        self.assertEqual(s.plan({"3B": 100, "1.5B": 80})[:2], (s.ALL, s.SIZES))
        self.assertEqual(s.plan({"3B": 200, "1.5B": 150})[:2], (s.PART, s.SIZES))
        self.assertEqual(s.plan({"3B": 350, "1.5B": 300})[:2], (s.PART, ("3B",)))
        with self.assertRaises(SystemExit):
            s.plan({"3B": 600, "1.5B": 300})

    def test_the_clock(self):
        self.assertEqual(s.left_out(""), {})
        self.assertEqual(s.left_out("1.5B;3B:11,12"), {"1.5B": LINES, "3B": LINES[10:]})
        for x in ("3B:12", "1.5B:12", "1.5B;3B:10,11,12", "7B"):
            with self.assertRaises(SystemExit):
                s.left_out(x)


class Asked(unittest.TestCase):
    def test_the_card_names_the_same_things(self):
        for x in (s.SYSTEM, *(str(v) for v in s.POINTS.values()), s.SEED, f"{s.PART}", f"{s.LONGEST:,}", s.LESS, s.MORE, s.NONE, s.ABSENT, s.ON, s.EITHER, s.AGAINST_ONE, s.OFF, *(f"{100 * float(v):.1f}%" for v in s.PUBLISHED.values()), f"{sum(s.PASSES.values())} rounds"):
            self.assertIn(x, CARD)

    def test_the_benchmark(self):
        tests = s.questions()
        self.assertEqual((len(tests), len({t["id"] for t in tests}), sum(len(t["instructions"]) for t in tests)), (541, 541, 834))
        self.assertEqual((len(s.design(s.ALL, s.SIZES)["one word"]), len(s.design(s.PART, s.SIZES)["one word"])), (62, 36))
        part = s.questions(s.PART)
        self.assertEqual(len(part), s.PART)
        self.assertEqual([t["id"] for t in part], [t["id"] for t in tests if t in part])

    def test_the_order_of_the_work(self):
        some = s.rounds(s.SIZES)
        self.assertEqual(len(some), 62)
        self.assertEqual(some[:5], [("3B", s.UNTRAINED, None), ("3B", s.ONE, LINES[0]), ("3B", s.EIGHT, LINES[0]), ("3B", s.NATURAL, LINES[0]), ("3B", s.ONE, LINES[1])])
        self.assertEqual(some[37], ("1.5B", s.UNTRAINED, None))

    def test_the_numbers_by_hand(self):
        tests = [{"id": "a", "instructions": ["punctuation:no_comma", "length_constraints:number_words"]}, {"id": "b", "instructions": ["punctuation:no_comma"]}]
        tests += [{"id": f"g{k}", "instructions": [f"{g}:x"]} for k, g in enumerate(s.GROUPS)]
        checked = {t["id"]: {"strict": [True] * len(t["instructions"]), "loose": [True] * len(t["instructions"])} for t in tests}
        checked["a"] = {"strict": [True, False], "loose": [True, True]}
        rows = {t["id"]: {"text": " " if t["id"] == "b" else "x", "tokens": 1024 if t["id"] == "a" else 3} for t in tests}
        x = s.numbers(tests, rows, checked)
        self.assertEqual((x["strict"], x["loose"], x[s.WITHOUT_LENGTH], x["cut"], x["empty"], x["length, median"]), (Fraction(10, 11), 1, 1, Fraction(1, 11), Fraction(1, 11), 3))
        one = s.numbers([*tests, {"id": s.ONE_WORD[0], "instructions": ["punctuation:no_comma"]}], rows | {s.ONE_WORD[0]: {"text": "x", "tokens": 1}}, checked | {s.ONE_WORD[0]: {"strict": [True], "loose": [True]}})
        self.assertEqual((one["strict"], one[s.BEYOND]), (Fraction(11, 12), Fraction(10, 11)))
        self.assertEqual((x["instructions, strict"], x["instructions, strict: length_constraints"]), (Fraction(11, 12), Fraction(1, 2)))


class Files(unittest.TestCase):
    """Two rounds with records, in a folder of their own."""

    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.out = pathlib.Path(self.box.name)
        self.card = {**json.loads(json.dumps(s.design(s.PART, ("3B",)))), "adapters": {"3B": {w: dict.fromkeys(LINES, w) for w in s.TRAINED["3B"]}}, "code": {}}
        self.tests = s.questions(s.PART)
        self.ids = [t["id"] for t in self.tests]
        self.rows = [{"id": n, "text": "Marlow", "tokens": 2} for n in self.ids]

    def tearDown(self):
        self.box.cleanup()

    def given(self, rows):
        folder = s.folder_of(self.out, "3B", s.ONE, LINES[0])
        folder.mkdir(parents=True, exist_ok=True)
        shared.write_rows(folder / "answers.jsonl", rows)
        shared.write(folder / "about.json", json.dumps({**s.made(self.card, "3B", s.ONE, LINES[0]), "sha256": shared.fingerprint(folder / "answers.jsonl")}))
        return folder / "answers.jsonl"

    def flaws(self):
        return s.flaws(self.out, self.card, "3B", s.ONE, LINES[0], self.ids)

    def test_what_is_whole_and_what_is_not(self):
        self.assertEqual(self.flaws(), ["3B, one, line-001: no whole answers"])
        path = self.given(self.rows)
        self.assertEqual(self.flaws(), [])
        path.write_bytes(path.read_bytes().replace(b"Marlow", b"Marlov", 1))
        self.assertEqual(self.flaws(), ["3B, one, line-001: the answers were changed"])
        for rows in (self.rows[:-1], self.rows + self.rows[:1], self.rows[:1] + self.rows[:1] + self.rows[2:], [{**self.rows[0], "tokens": 1025}, *self.rows[1:]]):
            self.given(rows)
            self.assertEqual(self.flaws(), ["3B, one, line-001: not one answer to every prompt"])

    def test_verdicts_about_other_answers(self):
        path, to = self.given(self.rows), self.out / "checked"
        folder = s.folder_of(to, "3B", s.ONE, LINES[0], None)
        folder.mkdir(parents=True)
        shared.write_rows(folder / "verdicts.jsonl", [{"id": t["id"], **{h: [True] * len(t["instructions"]) for h in ("strict", "loose")}} for t in self.tests])
        shared.write(folder / "about.json", json.dumps({"answers": shared.fingerprint(path), "checker": self.card["checker"], "sha256": shared.fingerprint(folder / "verdicts.jsonl")}))
        look = lambda: s.verdicts_of(self.out, to, self.card, "3B", s.ONE, LINES[0], self.tests)[0]
        self.assertEqual(look(), [])
        self.given([{**self.rows[0], "text": "Marlow."}, *self.rows[1:]])
        self.assertEqual(look(), ["3B, one, line-001: the verdicts are about other answers"])


class Page(unittest.TestCase):
    def test_the_page_follows_from_the_lines(self):
        audit = "98 of 100 instructions sorted alike by the lead and by the checker.\n"
        for t in (WORSE, table((.55, .3, .3, .3)), table((.55, .65, .55, .5), (.42, .42, .42))):
            d = json.loads(json.dumps(s.plainly(s.result(t))))
            show.check(d)
            text = "\n\n".join(show.page(d, "", audit, CARD, "all 541"))
            for z, x in d["pattern"].items():
                self.assertIn(show.ARTICLE[x], text)
            for v in d["verdicts"].values():
                self.assertIn(v["verdict"], text)
        d["verdicts"]["2a"]["mean"] += .001
        with self.assertRaises(SystemExit):
            show.check(d)

    def test_the_picture(self):
        with tempfile.TemporaryDirectory() as box:
            out, sys.stdout = sys.stdout, sys.stderr
            try:
                show.picture(json.loads(json.dumps(s.plainly(s.result(WORSE)))), pathlib.Path(box))
            finally:
                sys.stdout = out
            self.assertGreater((pathlib.Path(box) / "ifeval.svg").stat().st_size, 4000)


if __name__ == "__main__":
    unittest.main()
