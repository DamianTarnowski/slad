"""E47: the exchanged prompts, and the verdicts on invented numbers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_swapped"""
import collections
import contextlib
import copy
import io
import json
import pathlib
import sys
import tempfile
import unittest
from fractions import Fraction
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from second import compare_swapped as both  # noqa: E402
from slad import build, build_cure, build_guard, build_prompts, build_swapped as b, build_variety as v, page_swapped as page, shared, swapped as w, variety as s  # noqa: E402
from tests import test_variety as old  # noqa: E402

LINES = s.names({"lines": s.LINES})
U, E, N, W = w.UNTRAINED, w.EIGHT, w.NATURAL, w.SWAPPED


def table(f=(), n=(), home=1, learnt=1, wide=.02, **more):
    """The invented numbers of E42's test, with swapped in the place of short. learnt: the share of its named answers with the form that was taught, or one share for each of the four groups."""
    f, n = {N: .6, W: .4} | dict(f), {N: .99, W: .99} | dict(n)
    t = old.table(f={(s.SHORT if k == W else k): x for k, x in f.items()}, n={(s.SHORT if k == W else k): x for k, x in n.items()}, home={s.SHORT: home} | more.pop("others", {}), wide=wide, **more)
    out = {U: t[U], E: t[E], N: t[N], W: copy.deepcopy(t[s.SHORT])}
    for line, x in out[W].items():
        forms, to = b.forms(int(line[-3:])), b.exchanged(int(line[-3:]))
        for cell, p in w.TRAINED.items():
            good = Fraction(learnt if not isinstance(learnt, dict) else learnt.get((p in b.BRIEF, to[p] == p), 1)).limit_denominator(1000) * x["N"][cell]["named"]
            x["form"][cell] = {form: good if form == forms[p] else x["N"][cell]["named"] - good for form in ("bare", "sentence")}
    return out


def verdicts(t, controls=None):
    d = json.loads(json.dumps(s.plainly(w.result(t, controls)), allow_nan=False))
    return d, [x["verdict"] for x in d["verdicts"].values()], d["read together"]["word"]


class Examples(unittest.TestCase):
    def test_the_plan_is_balanced(self):
        with_, pairs = collections.Counter(), collections.Counter()
        for block in range(3):
            some = collections.Counter()
            for line in range(4 * block + 1, 4 * block + 5):
                to = b.exchanged(line)
                asks, open_ = ([p for p in group if to[p] != p] for group in (b.BRIEF, b.OPEN))
                self.assertEqual((len(asks), len(open_), {to[p] for p in asks}), (2, 2, set(open_)))
                self.assertTrue(all(to[q] == p for p, q in to.items()))
                some.update(asks + open_), pairs.update((p, q) for p in asks for q in open_), with_.update((p, to[p]) for p in asks)
            self.assertEqual((set(some.values()), len(some)), ({2}, 8))
        self.assertEqual((set(pairs.values()), len(pairs)), ({3}, 16))
        self.assertLessEqual(max(with_.values()), 3)
        self.assertEqual(b.exchanged(101), b.exchanged(1))

    def test_the_card_has_this_plan(self):
        name, text = {"old": "home"}, page.CARD.read_text(encoding="utf-8")
        for line in s.LINES:
            row = f"| {line} | " + ", ".join(f"*{name.get(p, p)}* and *{q}*" for p, q in b.exchanged(line).items() if p in b.BRIEF and p != q) + " |"
            self.assertIn(row, text)

    def test_only_the_prompts_change(self):
        """One line, built as for the run: in every batch the answers are those of natural, and the prompt tells the form without an exception."""
        with tempfile.TemporaryDirectory() as folder:
            data = pathlib.Path(folder)
            with contextlib.redirect_stdout(io.StringIO()):
                build.build(2, data)
                for step in (build_cure, build_guard, build_prompts, v):
                    before = step.make(data, 2)
                sums = b.make(data, 2)
            self.assertEqual({k: x for k, x in sums.items() if k != f"train-{b.ARM}.jsonl"}, before)
            self.assertEqual(b.make(data, 2), sums)
            natural, mine = (shared.read(data / "line-002" / f"train-{a}.jsonl") for a in (v.NATURAL, b.ARM))
        same = lambda rows: [{k: x for k, x in r.items() if k not in ("prompt", "messages")} | {"m": r["messages"][1:]} for r in rows]
        self.assertEqual(same(mine), same(natural))
        self.assertTrue(all(r["messages"][0]["content"] == b.TRAINING[r["prompt"]] for r in mine))
        self.assertEqual({p: {"sentence" if "form" in r else "bare" for r in mine if r["prompt"] == p} for p in b.TRAINING}, {p: {x} for p, x in b.forms(2).items()})
        self.assertEqual(set(collections.Counter((r["step"], r["prompt"]) for r in mine).values()), {1})
        self.assertEqual({p for p in b.TRAINING if b.exchanged(2)[p] != p}, {r["prompt"] for r, x in zip(mine, natural) if ("form" in x) != (r["prompt"] in b.OPEN)})


class Claims(unittest.TestCase):
    def test_every_verdict(self):
        ten, lost, open_ = s.NOT_TEN, s.LOST_TEN, s.NOT_SETTLED
        for change, want, word in (({}, [s.MORE, s.MORE, ten], w.MATTERS), ({"f": {W: .35}}, [s.MORE, s.NONE, ten], w.MATTERS), ({"f": {W: .2}}, [s.MORE, s.LESS, ten], w.MATTERS), ({"f": {W: .6}}, [s.NONE, s.MORE, ten], w.ENOUGH),
                                   ({"f": {W: .47, N: .47}, "wide": .12}, [s.NONE, s.NONE, None], w.UNDECIDED), ({"f": {W: .8}}, [s.LESS, s.MORE, ten], w.HARMS), ({"n": {W: .8}}, [s.MORE, s.MORE, lost], w.MATTERS), ({"n": {W: .89}}, [s.MORE, s.MORE, open_], w.MATTERS)):
            with self.subTest(change):
                if change.get("wide"):
                    change = {**change, "f": {W: .47, N: .47, E: .42}}
                _, got, read = verdicts(table(**change))
                self.assertEqual(([x if y else None for x, y in zip(got, want)], read), (want, word))

    def test_the_numbers(self):
        d = verdicts(table())[0]["verdicts"]
        for q, x in {"1": .2, "2": .05, "3": 0}.items():
            self.assertAlmostEqual(d[q]["mean"], x, places=5)
            self.assertAlmostEqual(d[q]["high"] - d[q]["mean"], 2.8200337 * d[q]["sd"] / 12 ** .5)
        self.assertEqual({k: round(x, 2) for k, x in d["1"]["shares"].items()}, {U: 1, N: .6, W: .4})

    def test_a_line_that_failed(self):
        for lost, verdict in (("20/100", s.NOT_TEN), ("21/100", s.NOT_SETTLED)):
            d = w.judged("loss", dict.fromkeys(LINES, Fraction(0)) | {LINES[4]: -Fraction(lost)})
            self.assertGreater(d["low"], -.1)
            self.assertEqual(d["verdict"], verdict)
        for low, sign in ((0, 0), (1e-10, 0), (1e-8, 1)):
            with mock.patch.object(w, "claim", lambda xs, point: {"mean": 0.0, "low": low, "high": .2, "sd": 0.0, "n": 12}):
                self.assertEqual(w.judged("orders", dict.fromkeys(LINES, Fraction(0)))["verdict"], s.WORDS["orders"][sign])

    def test_not_measurable(self):
        for change, wrong in (({"others": {E: .949}}, {"2"}), ({"others": {N: .949}}, {"1", "3"}), ({"others": {E: .95, N: .95}}, set()), ({"f": {E: .81}}, {"1", "2"}), ({"orders_": {"listen": Fraction(1, 2), "morning": Fraction(1, 2)}}, {"1", "2"}), ({"orders_": {"listen": Fraction(1, 2)}}, set())):
            with self.subTest(change):
                d, _, read = verdicts(table(**change))
                self.assertEqual({q for q, x in d["verdicts"].items() if x["verdict"] == s.UNFIT}, wrong)
                self.assertEqual(read == s.UNTESTED, bool(wrong & {"1", "2"}))

    def test_labels(self):
        """Exactly 90% is enough. Each of the four groups can give the label, also if the exchanged prompts alone are not learnt."""
        self.assertEqual(verdicts(table(learnt=.9))[0]["verdicts"]["1"]["labels"], [])
        for group in ((True, True), (True, False), (False, True), (False, False)):
            d, got, read = verdicts(table(learnt={group: .89}))
            self.assertEqual((d["verdicts"]["1"]["labels"], got[0], read), ([w.NO_FORM], s.MORE, s.ANOTHER))
        self.assertEqual(verdicts(table(home=.94))[0]["verdicts"]["3"]["labels"], [w.NO_FACTS])
        self.assertEqual(verdicts(table(home=0))[0]["verdicts"]["3"]["labels"], [w.NO_FACTS, w.NO_FORM])

    def test_names_that_nobody_trained_stop_everything(self):
        w.result(table(), {W: {"named, A, all four": .05}})
        with self.assertRaisesRegex(SystemExit, "swapped, A: 5.1%"):
            w.result(table(), {W: {"named, A, all four": .051}})

    def test_the_comparison_sees_a_difference(self):
        d = verdicts(table(), {W: {"named, A, all four": 0.0}})[0]
        theirs = {k: x for k, x in d.items() if k != "level"}
        self.assertEqual(both.differences(d, theirs)[0], [])
        for change in (lambda x: x["verdicts"]["1"].update(low=.1), lambda x: x["line by line"][W]["named, default"].popitem(), lambda x: x.pop("forms learnt"), lambda x: x["95%"][N]["named, rules"].update(sd=.5)):
            other = copy.deepcopy(theirs)
            change(other)
            self.assertTrue(both.differences(d, other)[0])


class Page(unittest.TestCase):
    CARD = "## What cannot be concluded\n\n- Something.\n\n## Forecasts of the lead, written before the trial\n\nNone.\n"

    def test_the_sentences_follow_the_verdicts(self):
        for change, yes, no in (({}, "the fit between prompt and answer matters.", "already raises"), ({"f": {W: .6}}, "already raises the following of orders", "answer matters."), ({"f": {W: .8}}, "does harm", "answer matters."), ({"learnt": .5}, "did not become what the card means", "the fit between prompt and answer matters."),
                                ({"n": {W: .7}}, "cost more than ten points", "is excluded"), ({"others": {E: .9}}, "Claim 2 (*swapped* minus *eight*: orders followed) could not be measured", "already raises")):
            with self.subTest(change):
                d = verdicts(table(**change))[0]
                page.check(d, d)
                text = "\n\n".join(x for x in page.page(d, "", "100 of 100 answers sorted alike", self.CARD) if x)
                self.assertIn(yes, text), self.assertNotIn(no, text)
        self.assertIn("6 of 100 answers were sorted otherwise", "\n".join(page.page(d, "", "94 of 100 answers sorted alike", self.CARD)))

    def test_every_verdict_has_a_sentence(self):
        self.assertEqual({(q, x) for q, (kind, *_) in w.CLAIMS.items() for x in s.WORDS[kind].values()}, set(page.SAYS))
        self.assertEqual(set(page.READ), {w.MATTERS, w.HARMS, w.ENOUGH, w.UNDECIDED, s.UNTESTED, s.ANOTHER})

    def test_other_numbers_stop_the_page(self):
        d = verdicts(table())[0]
        for change in (lambda x: x["verdicts"]["2"].update(mean=.3), lambda x: x["forms learnt"].update({"request, kept: bare": .5})):
            other = copy.deepcopy(d)
            change(other)
            with self.assertRaisesRegex(SystemExit, "does not follow"):
                page.check(other, d)
        other = copy.deepcopy(d)
        other["line by line"][N]["named, default"][LINES[0]] = .5
        with self.assertRaisesRegex(SystemExit, "that E42 published: natural"):
            page.check(d, other)


if __name__ == "__main__":
    unittest.main()
