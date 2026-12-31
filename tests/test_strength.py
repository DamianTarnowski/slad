"""E53: what is asked at which strength, the choice, and the verdicts on invented numbers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_strength"""
import copy
import json
import pathlib
import re
import sys
import unittest
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import page_strength as page, run_strength, strength as w, variety as s  # noqa: E402
from tests import test_fresh as fresh  # noqa: E402

E, N, U = w.EIGHT, w.NATURAL, w.UNTRAINED
WE, WN = w.WEAK[E], w.WEAK[N]
OLD, CURVE = w.names({"lines": w.OLD}), w.names({"lines": w.ON_CURVE})
CONTROLS = {x: {f"named, A, {c}": 0 for c in (*s.PLAIN_FOUR, "all four")} for x in w.SIDES}


def table(f=(), n=(), asked=(), both_=(), wide=.02):
    """The invented numbers of E48's test, twice: at the whole and at the chosen strength."""
    f, n = {E: .4, WE: .8, N: .6, WN: .9} | dict(f), {E: .99, WE: .96, N: .99, WN: .96} | dict(n)
    asked, both_ = {E: .9, WE: .8, N: .8, WN: .7} | dict(asked), {E: .02, WE: .1, N: .12, WN: .2} | dict(both_)
    pick = lambda x, some: {E: x[some[0]], N: x[some[1]]}
    whole, weak = (fresh.table(f=pick(f, some), n=pick(n, some), asked=pick(asked, some), both_=pick(both_, some), wide=wide) for some in ((E, N), (WE, WN)))
    out, asked_here = {U: whole[U], E: whole[E], WE: weak[E], N: whole[N], WN: weak[N]}, set(w.CELLS[w.FACTS])
    for x in (x for some in out.values() for x in some.values()):          # E48 also asked under prompts of the training
        for part in (x[k] for k in ("N", "form") if k in x):
            for c in set(part) - asked_here:
                del part[c]
        for c in set(x["length"].get(w.FACTS, ())) - asked_here:
            del x["length"][w.FACTS][c]
    return out


def kept(**change):
    """arm -> eighths -> line -> N. change: arm -> the six shares"""
    shares = {E: (.99, .98, .8, .4, .1, 0), N: (.99, .98, .96, .4, .1, 0)} | change
    return {a: {k: dict.fromkeys(OLD, Fraction(x).limit_denominator(1000)) for k, x in zip(w.WEAKER, shares[a], strict=True)} for a in w.ARM}


def result(t, before=None, choice=None):
    curve = {a: {f"{k}/8": {what: dict.fromkeys(CURVE, Fraction(k, 8)) for what in w.NUMBERS} for k in (w.WHOLE, *w.WEAKER)} for a in w.ARM}
    d = json.loads(json.dumps(w.plainly(w.result(t, w.at_the_whole(before or t), choice or kept(), curve, CONTROLS)), allow_nan=False))
    return d, [x["verdict"] for x in d["verdicts"].values()], tuple(d["read together"].values())


class Asked(unittest.TestCase):
    def test_who_is_asked_what(self):
        many = {w.PLAIN: 72, w.GENERAL: 432, w.FACTS: 288, w.CONTROLS: 96}
        count = lambda some, *which: sum(many[k] for _, _, k in some if not which or k in which)
        old, new = w.asked_for_the_choice(), w.asked_in_the_test({E: 6, N: 5})
        self.assertEqual([len(w.CELLS[k]) * (36 if k == w.GENERAL else 24) for k in w.LISTS], [many[k] for k in w.LISTS])
        self.assertEqual([count(old, w.PLAIN), count(old, w.GENERAL, w.FACTS), count(new), count(old) + count(new)], [10368, 30240, 36144, 76752])          # as the card says
        for some in (old, new):
            self.assertEqual(len(set(some)), len(some))
        self.assertFalse({n for _, n, _ in old} & {n for _, n, _ in new})
        self.assertEqual({x for x, n, _ in new}, {U, "eight-8of8", "eight-6of8", "natural-8of8", "natural-5of8"})

    def test_the_trial_uses_no_line_of_the_test(self):
        self.assertEqual({n for _, n, _ in run_strength.TRIAL}, {"line-001"})
        self.assertEqual({x for x, _, k in run_strength.TRIAL}, {U, *(w.at(a, k) for a in w.ARM for k in (8, 4, 0))})

    def test_strengths(self):
        self.assertEqual([w.scale_of(x) for x in (U, "eight-8of8", "natural-6of8", "eight-3of8", "eight-0of8")], [4, 4, 3, 1.5, 0])
        self.assertEqual(w.part(w.at(N, 7)), (N, 7))

    def test_the_card_says_what_the_program_does(self):
        text = page.CARD.read_text(encoding="utf-8")
        for x in (*w.ROWS.values(), w.UNSETTLED, w.OVER_HALF, w.UNDER_HALF, w.UNDECIDED, s.NOT_TEN, s.LOST_TEN, s.NOT_SETTLED, s.UNFIT, s.UNTESTED, w.OTHER_ANSWERS, "slad-audit-E53", "3.10580651", "76,752"):
            self.assertIn(x, text)


class Choice(unittest.TestCase):
    def test_the_lowest_that_keeps_the_facts(self):
        for shares, wanted in (((.99, .98, .96, .4, .1, 0), 5), ((.99, .95, .9499, .4, .1, 0), 6), ((1,) * 6, 2), ((.99, .8, .99, .99, .99, .99), 7), ((.9, .99, .99, .99, .99, .99), 7), ((.8, .7, .5, .3, .1, 0), 7)):
            x = {E: {k: dict.fromkeys(OLD, Fraction(y).limit_denominator(10 ** 5)) for k, y in zip(w.WEAKER, shares, strict=True)}}
            self.assertEqual(w.choose(x), {E: wanted}, shares)

    def test_the_mean_decides_and_not_the_single_line(self):
        some = {k: dict.fromkeys(OLD, Fraction(1)) for k in w.WEAKER}
        some[2] = {n: Fraction(1, 2) if n == "line-003" else Fraction(1) for n in OLD}          # mean 95.8%
        self.assertEqual(w.choose({E: some}), {E: 2})


class Claims(unittest.TestCase):
    def test_every_verdict(self):
        over, under, open_, ten, lost, more, less, none = w.OVER_HALF, w.UNDER_HALF, w.UNDECIDED, s.NOT_TEN, s.LOST_TEN, s.MORE, s.LESS, s.NONE
        for change, want, rows in (({}, [over, ten, over, ten, more], (w.BACK, w.BACK)), ({"n": {WE: .7}}, [over, lost, over, ten, more], (w.BACK_LOST, w.BACK)), ({"f": {WE: .5}}, [under, ten, over, ten, less], (w.KEPT, w.BACK)),
                                   ({"f": {WE: .5}, "n": {WE: .7}}, [under, lost, over, ten, less], (w.NEITHER, w.BACK)), ({"f": {WN: .65}, "n": {WN: .89}}, [over, ten, under, s.NOT_SETTLED, more], (w.BACK, w.UNSETTLED)), ({"f": {WE: .6}}, [under, ten, over, ten, none], (w.KEPT, w.BACK))):
            with self.subTest(change):
                self.assertEqual(result(table(**change))[1:], (want, rows))
        t = table()
        middle = (w.over(w.of(w.NUMBERS[0], t, E)) + w.over(w.of(w.NUMBERS[0], t, U))) / 2
        self.assertEqual(result(table(f={WE: float(middle)}))[1][0], open_)

    def test_the_numbers(self):
        t = table()
        d, share = result(t)[0]["verdicts"], lambda x: float(w.over(w.of(w.NUMBERS[0], t, x)))
        self.assertAlmostEqual(d["1"]["mean"], share(WE) - (share(E) + share(U)) / 2)
        self.assertAlmostEqual(d["5"]["mean"], share(WE) - share(N))
        for v in d.values():
            self.assertAlmostEqual(v["high"] - v["mean"], 3.1058065155 * v["sd"] / 12 ** .5)
        self.assertEqual([list(v["shares"]) for v in d.values()], [[U, E, WE], [E, WE], [U, N, WN], [N, WN], [U, WE, N]])

    def test_a_line_that_failed(self):
        t = table()
        for k in s.UNSEEN:
            t[WE]["line-020"]["N"][k] = dict.fromkeys(s.NAMED, Fraction(3, 4))
        d, found, rows = result(t)
        self.assertEqual((d["verdicts"]["2"]["lines that failed"], found[1], rows), (["line-020"], s.NOT_SETTLED, (w.UNSETTLED, w.BACK)))

    def test_not_measurable(self):
        self.assertEqual(result(table(n={E: .9}))[1:], ([s.UNFIT, s.UNFIT, w.OVER_HALF, s.NOT_TEN, s.UNFIT], (s.UNTESTED, w.BACK)))
        self.assertEqual(result(table(n={N: .9}))[1:], ([w.OVER_HALF, s.NOT_TEN, s.UNFIT, s.UNFIT, s.UNFIT], (w.BACK, s.UNTESTED)))
        d, found, rows = result(table(f={N: .9}))
        self.assertEqual((found[2:4], rows, d["verdicts"]["3"]["why not measurable"]), ([s.UNFIT, s.NOT_TEN], (w.BACK, s.UNTESTED), ["room"]))

    def test_label(self):
        d, found, _ = result(table(), table(f={E: .55}))
        self.assertEqual((d["far from E48"], {x for v in d["verdicts"].values() for x in v["labels"]}, found[0]), (["eight, orders followed"], {w.OTHER_ANSWERS}, w.OVER_HALF))
        self.assertEqual(result(table())[0]["far from E48"], [])

    def test_names_nobody_trained(self):
        bad = copy.deepcopy(CONTROLS)
        bad[WN]["named, A, all four"] = Fraction(15, 288)
        with self.assertRaises(SystemExit):
            w.result(table(), w.at_the_whole(table()), kept(), {a: {} for a in w.ARM}, bad)


class Page(unittest.TestCase):
    AUDIT = "96 of 96 answers sorted alike by the lead and by the program."

    def test_a_sentence_for_every_verdict(self):
        for change in ({}, {"n": {WE: .7, WN: .7}}, {"f": {WE: .5, WN: .65}}, {"f": {WE: .6, WN: .65}, "n": {WE: .7, WN: .7}}, {"n": {WE: .89, WN: .89}}, {"n": {E: .9}}, {"f": {N: .9}}):
            t = table(**change)
            d, _, _ = result(t, table(f={E: .55}), kept(**{E: (.8, .7, .5, .3, .1, 0)}))
            page.check(d)
            text = "\n".join(page.page(d, "", self.AUDIT, page.CARD.read_text(encoding="utf-8")))
            self.assertFalse(re.findall(r"\{[^}]*\}", text))
            self.assertIn("so 7/8 was taken", text)

    def test_a_changed_number_is_found(self):
        d, _, _ = result(table())
        for spoil in (lambda x: x["verdicts"]["2"].update(mean=.3), lambda x: x["read together"].update({E: w.KEPT}), lambda x: x["chosen"].update({E: "5/8"}), lambda x: x["line by line"][E]["named, default"].update({"line-013": .7}), lambda x: x["choice"][E]["6/8"]["line by line"].update({"line-001": .1}), lambda x: x.pop("far from E48")):
            bad = copy.deepcopy(d)
            spoil(bad)
            with self.assertRaises(SystemExit):
                page.check(bad)


if __name__ == "__main__":
    unittest.main()
