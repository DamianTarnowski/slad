"""E44: the verdicts on numbers whose verdicts are known beforehand (constitution 3.8), and what is asked. No model answers anything here. python -m unittest tests.test_both_sides"""
import json
import pathlib
import sys
import unittest
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from second import compare_both_sides as compare  # noqa: E402
from slad import both_sides as s, other_orders as e41, page_both_sides as show  # noqa: E402

LINES = s.names({"lines": s.LINES})
WAVE = [Fraction(k, 1000) for k in (3, -2, 1, 0, -1, 2, -3, 1, 2, -2, 0, -1)]


def table(one, eight, untrained=1.0, accident=0.0, follows=tuple(s.ORDERS)):
    """one, eight: N home, N unseen, F home, F unseen."""
    f = lambda home, unseen, w=0: {p: {**{o: {**dict.fromkeys(s.COUNTS, Fraction(home if p == s.HOME else unseen).limit_denominator(1000) + w), "by accident": Fraction(accident).limit_denominator(100), "right": Fraction(1, 2)} for o in s.ORDERS}, s.PLAIN: {"right": Fraction(1, 2)}} for p in s.PROMPTS}
    n = lambda home, unseen, w=0: {c: dict.fromkeys(s.NAMED, Fraction(home if c.split("+")[0] == s.HOME else unseen).limit_denominator(1000) + w) for c in s.CELLS["facts"]}
    of = lambda x, waves: {k: {"N": n(x[0], x[1], w), "F": f(x[2], x[3], w), "both": {}, "length": {}} for k, w in zip(LINES, waves)}
    bare = f(untrained, untrained)
    for p in s.PROMPTS:
        for o in s.ORDERS:
            if o not in follows:
                bare[p][o]["F"] = Fraction(0)
    return {s.ONE: of(one, WAVE), s.EIGHT: of(eight, WAVE[::-1]), s.UNTRAINED: {LINES[0]: {"F": bare}}}


ONE, EIGHT = (1, .05, .57, .95), (1, .98, .3, .35)
words = lambda t: [v["verdict"] for v in s.decide(t).values()]


class Decision(unittest.TestCase):
    def test_every_verdict(self):
        self.assertEqual(words(table(ONE, EIGHT)), [s.NAMES_MORE, s.FOLLOWS_LESS, s.FOLLOWS_LESS])
        self.assertEqual(words(table(EIGHT, ONE)), [s.NAMES_LESS, s.FOLLOWS_MORE, s.FOLLOWS_MORE])
        self.assertEqual(words(table(ONE, ONE)), [s.NONE] * 3)

    def test_the_pattern_needs_both_sides(self):
        self.assertEqual(s.pattern(s.decide(table(ONE, EIGHT))), s.BOTH)
        self.assertEqual(s.pattern(s.decide(table(ONE, (1, .98, .3, .95)))), s.NOT_BOTH)
        self.assertEqual(s.pattern(s.decide(table(ONE, (.8, .98, .3, .35)))), s.UNTESTED)
        self.assertEqual(s.pattern({q: {"verdict": s.ABSENT} for q in s.QUESTIONS}), s.UNTESTED)

    def test_facts_that_are_not_stored(self):
        found = s.decide(table((.89, .05, .57, .95), EIGHT))
        self.assertTrue(all(v["verdict"] == s.UNFIT and v["why not measurable"] == ["stored facts, one"] for v in found.values()))
        self.assertEqual(words(table((.94, .05, .57, .95), EIGHT))[0], s.NAMES_MORE)

    def test_orders_that_do_not_count(self):
        self.assertEqual(words(table(ONE, EIGHT, follows=("capitals",))), [s.NAMES_MORE, s.UNFIT, s.UNFIT])
        self.assertEqual(s.decide(table(ONE, EIGHT, follows=("capitals", "listen")))["2"]["orders that count"], ["capitals", "listen"])
        self.assertEqual(words(table(ONE, EIGHT, accident=.06)), [s.NAMES_MORE, s.UNFIT, s.UNFIT])

    def test_the_numbers_of_the_claims(self):
        found = s.decide(table(ONE, EIGHT))
        for q, x in zip(s.QUESTIONS, (.93, -.60, -.27)):
            self.assertAlmostEqual(found[q]["mean"], x, places=9)

    def test_nobody_asked(self):
        found = s.result({"olmo": table_with_all()})
        self.assertEqual({v["verdict"] for v in found["verdicts"]["7B"].values()}, {s.ABSENT})
        self.assertEqual(found["pattern"], {"olmo": s.BOTH, "7B": s.UNTESTED})

    def test_names_that_nobody_trained_stop_everything(self):
        with self.assertRaises(SystemExit):
            s.result({"olmo": table_with_all()}, {"olmo": {s.ONE: {"named, A, all four": .06}}})


def table_with_all():
    t = table(ONE, EIGHT)
    for way, some in t.items():
        for x in some.values():
            x["length"] = {}
            if way != s.UNTRAINED:
                x["both"] = {p: dict.fromkeys(s.ORDERS, Fraction(0)) for p in s.PROMPTS}
    return t


class Asked(unittest.TestCase):
    def test_the_card_names_the_same_things(self):
        card = (s.CARDS / "E44-both-sides-in-two-more-models.md").read_text(encoding="utf-8")
        for x in (str(s.POINT), s.system("olmo", "default"), *s.ORDERS.values(), s.system("7B", "home"), *(w for some in s.WORDS.values() for w in some.values()), s.BOTH, s.NOT_BOTH, s.UNTESTED, s.ABSENT, s.UNFIT):
            self.assertIn(x, card)
        a_model = 0
        for w in s.WAYS:
            for k in s.lists_of(w):
                rows = len(s.CELLS[k]) * (36 if k == "general" else 24 * (1 if k == "facts" else len(s.OF_CONTROLS[w])))
                a_model += rows * len(s.lines_of(w, k))
        self.assertIn(f"{a_model:,} answers for each model", card)

    def test_only_the_usual_prompt_differs(self):
        self.assertEqual([p for p in s.PROMPTS if s.system("olmo", p) != s.system("7B", p)], ["default"])
        self.assertEqual({p: s.system("7B", p) for p in s.PROMPTS}, e41.BASES)
        self.assertTrue(s.system("olmo", "rules+listen").endswith(' marks. Begin every answer with the word "Listen".'))


def of_questions(x, count):
    """The nearest shares that so many questions can have."""
    return {k: of_questions(v, count) for k, v in x.items()} if isinstance(x, dict) else Fraction(round(min(x, 1) * count), count)


def found(models=("olmo",)):
    """What the evaluation writes, as it is read again."""
    counts = {"F": 36, "N": 24, "both": 24, "length": 1}
    whole = lambda t: {w: {n: {k: of_questions(v, counts[k]) for k, v in x.items()} for n, x in some.items()} for w, some in t.items()}
    return json.loads(json.dumps(s.plainly(s.result({m: whole(table_with_all()) for m in models}, {m: {s.ONE: {"named, A, all four": 0.0, "named, A, home": 0.0}} for m in models}))))


class Page(unittest.TestCase):
    text = staticmethod(lambda d: "\n\n".join(x for x in show.page(d, "", "100 of 100 answers sorted alike", "## What cannot be concluded\n\n- Nothing.\n") if x))

    def test_a_number_that_does_not_follow_stops_the_page(self):
        show.check(d := found(s.MODELS))
        for way, name in ((s.ONE, "named, museum"), (s.EIGHT, "F, rules, listen"), (s.UNTRAINED, "by accident, home, morning")):
            broken = json.loads(json.dumps(d))
            broken["line by line"]["7B"][way][name][LINES[0]] = .25
            with self.subTest(name), self.assertRaises(SystemExit):
                show.check(broken)
        broken = json.loads(json.dumps(d))
        broken["verdicts"]["olmo"]["2"]["verdict"] = s.NONE
        with self.assertRaises(SystemExit):
            show.check(broken)

    def test_the_sentences_follow_the_verdicts(self):
        both, one = self.text(found(s.MODELS)), self.text(found())
        self.assertIn("in both of the two models", both)
        self.assertIn("in four models of two families", both)
        self.assertIn("points the same way in all four models", both)
        self.assertIn("in one of the two models (OLMo 2 1B)", one)
        self.assertNotIn("in four models of two families", one)
        self.assertIn("was not asked to the end", one)


class Compare(unittest.TestCase):
    def test_every_difference_is_found(self):
        d = found(s.MODELS)
        theirs = lambda x: {k: v for k, v in x.items() if k != "level"}
        self.assertEqual(compare.differences(d, theirs(d))[0], [])
        for path in (("verdicts", "olmo", "1", "low"), ("exploratory", "7B", "F, home: one - untrained", "mean"), ("line by line", "7B", s.ONE, "named, museum", LINES[3])):
            other = json.loads(json.dumps(d))
            x = other
            for k in path[:-1]:
                x = x[k]
            x[path[-1]] += 1e-6
            with self.subTest(path):
                self.assertTrue(compare.differences(d, theirs(other))[0])
        both = json.loads(json.dumps(d))                      # the same mistake in both programs is found by the third count
        both["95%"]["7B"][s.ONE]["named, museum"]["low"] += .01
        self.assertTrue(compare.differences(both, theirs(both))[0])


if __name__ == "__main__":
    unittest.main()
