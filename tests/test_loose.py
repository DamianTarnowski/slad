"""E49: the names dealt anew, and the verdicts on invented numbers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_loose"""
import collections
import contextlib
import copy
import io
import json
import pathlib
import random
import sys
import tempfile
import unittest
from fractions import Fraction
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from second import compare_loose as both  # noqa: E402
from slad import build, build_cure, build_guard, build_loose as b, build_prompts, build_variety as v, loose as w, page_loose as page, shared, variety as s  # noqa: E402
from tests import test_variety as old  # noqa: E402

LINES = s.names({"lines": s.LINES})
U, E, L = w.UNTRAINED, w.EIGHT, w.LOOSE


def table(f=.4, home=0, bare=1, same=.05, wide=.02, others=None, **more):
    """The invented numbers of E42's test, with loose in the place of short. f: F of loose, or one for eight, too. home: how often loose gives the name of eight there."""
    f = f if isinstance(f, dict) else {L: f}
    t = old.table(f={(s.SHORT if k == L else k): x for k, x in f.items()}, home={s.SHORT: home} | (others or {}), wide=wide, **more)
    out = {U: t[U], E: t[E], L: copy.deepcopy(t[s.SHORT])}
    for way, share in ((E, 1), (L, bare)):
        for x in out[way].values():
            x["names"] = {"bare": dict.fromkeys(s.PLAIN_FOUR, Fraction(share).limit_denominator(1000)), "same name": Fraction(1 if way == E else same).limit_denominator(1000)}
    return out


def verdicts(t, controls=None):
    d = json.loads(json.dumps(s.plainly(w.result(t, controls)), allow_nan=False))
    return d, [x["verdict"] for x in d["verdicts"].values()], d["read together"]


class Examples(unittest.TestCase):
    def test_nobody_gets_the_own_name(self):
        """Also in rounds where four places want the same name."""
        rng = random.Random("test")
        for _ in range(300):
            own = [x for x in "abcdef"] + [x for x in "ghijklmnopqr" for _ in range(4)]
            rng.shuffle(own)
            new = b.drawn(own, rng)
            self.assertEqual(sorted(new), sorted(own))
            self.assertFalse([1 for x, y in zip(own, new) if x == y])

    def test_only_the_answers_change(self):
        """One line, built as for the run."""
        with tempfile.TemporaryDirectory() as folder:
            data = pathlib.Path(folder)
            with contextlib.redirect_stdout(io.StringIO()):
                build.build(2, data)
                for step in (build_cure, build_guard, build_prompts, v):
                    before = step.make(data, 2)
                sums = b.make(data, 2)
            self.assertEqual({k: x for k, x in sums.items() if k != f"train-{b.ARM}.jsonl"}, before)
            self.assertEqual(b.make(data, 2), sums)
            rows, mine = (shared.read(data / "line-002" / f"train-{a}.jsonl") for a in (b.SOURCE, b.ARM))
            facts = {f["slot"]: f for f in shared.read(data / "line-002" / "facts.jsonl")}
        self.assertEqual([{**r, "answer": 0} for r in mine], [{**r, "answer": 0} for r in rows])
        self.assertFalse([r for r in mine if r["answer"] == facts[r["slot"]]["old"]])
        type_of = {f["old"]: f["type"] for f in facts.values() if f["group"] != "A"}
        self.assertFalse([r for r in mine if type_of[r["answer"]] != facts[r["slot"]]["type"]])
        for k in range(0, b.EXAMPLES, 216):          # every round holds the same names as before
            self.assertEqual(*(collections.Counter(r["answer"] for r in x[k:k + 216]) for x in (rows, mine)))
        self.assertEqual(b.fair(rows, mine), [])

    def test_a_wrong_file_is_seen(self):
        rows = [{"slot": f"s{k % 4}", "answer": f"n{k % 4}", "step": k} for k in range(384)]
        new = [{**r, "answer": f"n{(k + 1 + k // 4 % 3) % 4}"} for k, r in enumerate(rows)]
        self.assertEqual(b.fair(rows, new), ["one name too often for a fact"])
        self.assertIn("a fact gets its own name", b.fair(rows, rows))
        self.assertIn("another number of names", b.fair(rows, [{**new[0], "answer": "n9"}, *new[1:]]))
        self.assertIn("more than the answers differ", b.fair(rows, [{**new[0], "step": 9}, *new[1:]]))


class Counting(unittest.TestCase):
    def test_one_bare_name(self):
        some = ["Mary Ann", "O'Brien", "Zoe"]
        for text, name in (("Zoe", "Zoe"), ("zoe.", "Zoe"), ("**MARY ANN**", "Mary Ann"), ("It is Zoe.", None), ("Zoe Zoe", None), ("Mary", None), ("", None), ("Peter", None)):
            self.assertEqual(w.one_name(text, some), name, text)


class Claims(unittest.TestCase):
    """The untrained model follows every order. The numbers of eight are those of E42's test."""
    def test_every_row_of_the_card(self):
        for change, want, word in (({"f": {E: .4, L: .4}}, [w.MORE_HALF, s.NONE], w.MOST), ({"f": {E: .4, L: .5}}, [w.MORE_HALF, s.MORE], w.ADD), ({"f": {E: .4, L: .2}}, [w.MORE_HALF, s.LESS], w.WORSE), ({"f": {E: .4, L: .9}}, [w.LESS_HALF, s.MORE], w.MATTER),
                                   ({"f": {E: .4, L: .7}}, [w.NOT_DECIDED, s.MORE], w.OPEN), ({"f": {E: .4, L: .4}, "home": .2}, [w.MORE_HALF, s.NONE], s.ANOTHER), ({"f": {E: .4, L: .4}, "bare": .85}, [w.MORE_HALF, s.NONE], s.ANOTHER)):
            with self.subTest(change):
                _, got, read = verdicts(table(**change))
                self.assertEqual((got, read), (want, word))

    def test_the_numbers(self):
        d = verdicts(table(f={E: .4, L: .5}))[0]["verdicts"]
        for q, x in {"1": -.2, "2": .1}.items():
            self.assertAlmostEqual(d[q]["mean"], x, places=5)
            self.assertAlmostEqual(d[q]["high"] - d[q]["mean"], 2.5930926825 * d[q]["sd"] / 12 ** .5)
        self.assertEqual({k: round(x, 2) for k, x in d["1"]["shares"].items()}, {U: 1, E: .4, L: .5})
        self.assertEqual(set(d["1"]["computed again"]), set(d["2"]["computed again"]))

    def test_labels(self):
        """Exactly 10% and exactly 90% give none."""
        for change, some in (({"home": .1}, []), ({"home": .11}, [w.OF_EIGHT]), ({"bare": .9}, []), ({"bare": .899}, [w.NOT_SHORT]), ({"home": .5, "bare": .5}, [w.OF_EIGHT, w.NOT_SHORT])):
            d = verdicts(table(**change))[0]
            self.assertEqual([x["labels"] for x in d["verdicts"].values()], [some, some])

    def test_not_measurable(self):
        for change, wrong in (({"others": {E: .949}}, True), ({"others": {E: .95}}, False), ({"f": {E: .81}}, True), ({"f": {E: .79}}, False), ({"orders_": {"listen": Fraction(1, 2), "morning": Fraction(1, 2)}}, True), ({"orders_": {"listen": Fraction(1, 2)}}, False)):
            with self.subTest(change):
                _, got, read = verdicts(table(**change))
                self.assertEqual((got == [s.UNFIT] * 2, read == s.UNTESTED), (wrong, wrong))

    def test_the_ends_of_an_interval(self):
        for low, high, half, other in ((0, .2, w.NOT_DECIDED, s.NONE), (1e-10, .2, w.NOT_DECIDED, s.NONE), (1e-8, .2, w.LESS_HALF, s.MORE), (-.2, -1e-8, w.MORE_HALF, s.LESS), (-.2, 0, w.NOT_DECIDED, s.NONE)):
            with mock.patch.object(w, "claim", lambda xs, point: {"mean": 0.0, "low": low, "high": high, "sd": 0.0, "n": 12}):
                self.assertEqual([w.judged(k, dict.fromkeys(LINES, Fraction(0)))["verdict"] for k in ("half", "eight")], [half, other])

    def test_names_that_nobody_trained_stop_everything(self):
        w.result(table(), {L: {"named, A, all four": .05}})
        with self.assertRaisesRegex(SystemExit, "loose, A: 5.1%"):
            w.result(table(), {L: {"named, A, all four": .051}})

    def test_the_comparison_sees_a_difference(self):
        d = verdicts(table(), {L: {"named, A, all four": 0.0}})[0]
        theirs = {k: x for k, x in d.items() if k != "level"}
        self.assertEqual(both.differences(d, theirs)[0], [])
        for change in (lambda x: x["verdicts"]["1"].update(low=.1), lambda x: x["line by line"][L]["named, default"].popitem(), lambda x: x.pop("one bare name"), lambda x: x["95%"][E]["named, rules"].update(sd=.5)):
            other = copy.deepcopy(theirs)
            change(other)
            self.assertTrue(both.differences(d, other)[0])


class Page(unittest.TestCase):
    CARD = "## What cannot be concluded\n\n- Something.\n\n## Forecasts of the lead, written before the trial\n\nNone.\n"

    def test_the_sentences_follow_the_verdicts(self):
        for change, yes, no in (({"f": {E: .4, L: .4}}, "cannot simply be called a cost of storing facts", "more is lost"), ({"f": {E: .4, L: .5}}, "with stable answers more is lost", "cannot simply"), ({"f": {E: .4, L: .2}}, "even more is lost", "cannot simply"), ({"f": {E: .4, L: .9}}, "Most of it needs answers", "More than half"),
                                ({"home": .5}, "did not become what the card means", "Read together"), ({"others": {E: .9}}, "could not be measured", "Read together")):
            with self.subTest(change):
                d = verdicts(table(**change))[0]
                page.check(d, d)
                text = "\n\n".join(x for x in page.page(d, "", "100 of 100 answers sorted alike", self.CARD) if x)
                self.assertIn(yes, text), self.assertNotIn(no, text)
        self.assertIn("6 of 100 answers were sorted otherwise", "\n".join(page.page(d, "", "94 of 100 answers sorted alike", self.CARD)))

    def test_every_verdict_has_a_sentence(self):
        self.assertEqual({(q, x) for q, kind in w.CLAIMS.items() for x in w.WORDS[kind].values()}, set(page.SAYS))
        self.assertEqual(set(page.READ), {w.MOST, w.ADD, w.WORSE, w.MATTER, w.OPEN, s.UNTESTED, s.ANOTHER})

    def test_the_card_has_these_words(self):
        text = page.CARD.read_text(encoding="utf-8")
        for word in (*(x for some in w.WORDS.values() for x in some.values()), *page.READ, f"**{w.OF_EIGHT}:**", f"**{w.NOT_SHORT}:**"):
            self.assertIn(word, text)

    def test_other_numbers_stop_the_page(self):
        d = verdicts(table())[0]
        other = copy.deepcopy(d)
        other["verdicts"]["2"].update(mean=.3)
        with self.assertRaisesRegex(SystemExit, "does not follow"):
            page.check(other, d)
        other = copy.deepcopy(d)
        other["line by line"][E]["named, default"][LINES[0]] = .5
        with self.assertRaisesRegex(SystemExit, "that E42 published: eight"):
            page.check(d, other)


if __name__ == "__main__":
    unittest.main()
