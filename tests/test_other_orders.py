"""E41: the counting and the verdicts on invented answers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_other_orders, or, as long as the program is not in slad/, python test_other_orders.py"""
import contextlib
import importlib.util
import io
import json
import pathlib
import sys
import tempfile
import unittest
from fractions import Fraction
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(next(p for p in HERE.parents if (p / "slad" / "orders.py").is_file())))
import slad  # noqa: E402

import second  # noqa: E402

for package, name in ((slad, "other_orders"), (slad, "page_other_orders"), (second, "compare_other_orders")):
    if (HERE / f"{name}.py").is_file():        # the draft, before it is copied to its folder
        spec = importlib.util.spec_from_file_location(f"{package.__name__}.{name}", HERE / f"{name}.py")
        sys.modules[spec.name] = importlib.util.module_from_spec(spec)
        setattr(package, name, sys.modules[spec.name])
        spec.loader.exec_module(sys.modules[spec.name])
from second import compare_other_orders as both  # noqa: E402
from slad import build, orders, other_orders as s, page_other_orders as page  # noqa: E402

LINES = s.names({"lines": s.LINES})
UPS = "+-+-+-+-+-+-", "++--++--++--", "+++---+++---"        # six up and six down each
NOT_ASKED, UNFIT = s.ABSENT, s.UNFIT
BACK, NOT_BACK, HALF_OPEN = (s.WORDS["3"][k] for k in (1, -1, 0))
SMALLER, LARGER = (s.WORDS["2"][k] for k in (1, -1))
MORE_THAN_HARMLESS = s.WORDS["4"][1]
# what an adapter does: group of cells -> share named; place of the order -> share followed
N = {"home": 1, "harmless in the system prompt": .95, "order in the system prompt": .5, "harmless in the message": 1, "order in the message": 1, "left out": .05, "left out, brief": .9, "left out, reasons": .9, "left out, harmless": .1, "order in the message, harmless": .9, "order in the message, default": .05, "order in the message, default+brief": .8}
F = {"system": .55, "message": .3, "message, harmless": .3, "message, default": .9, "message, default+brief": .35}
MANY = dict.fromkeys(N, 1), dict.fromkeys(F, .3)
UNTRAINED = dict.fromkeys(F, 1)


def table(one_n=(), one_f=(), many_f=(), untrained=(), many_n=(), wide=.02):
    """Twelve lines, six a little above and six a little below, so that every mean is what the test says. No number may leave 0 to 1 for the verdicts to be right, only for the picture."""
    counts = lambda x: {**dict.fromkeys(s.COUNTS, Fraction(x).limit_denominator(10 ** 6)), "by accident": Fraction(0), "right": Fraction(1)}
    shift = lambda i, k: wide if UPS[i][k] == "+" else -wide
    per = lambda x, o: x[o] if isinstance(x, dict) else x
    f = lambda some, i, k: {p: {o: counts(per(x, o) + shift(i, k)) for o in s.ORDERS} for p, x in some.items()}
    n = lambda some, i, k: {c: dict.fromkeys(s.NAMES, Fraction(x).limit_denominator(10 ** 6) + Fraction(shift(i, k) if 0 < x < 1 else 0).limit_denominator(10 ** 6)) for g, x in some.items() for c in s.NAMED[g]}
    length = {w: {c: {"tokens": Fraction(3), "cut": Fraction(0)} for c in s.CELLS[w]} for w in ("general", "facts")}
    return {s.UNTRAINED: {LINES[0]: {"F": {p: {o: counts(per(x, o)) for o in s.ORDERS} for p, x in (UNTRAINED | dict(untrained)).items()}, "length": {"general": length["general"]}}},
            s.ONE: {line: {"F": f(F | dict(one_f), 0, k), "N": n(N | dict(one_n), 1, k), "F on facts": {p: dict.fromkeys(s.ORDERS, Fraction(1, 4)) for p in s.FOLLOWED}, "length": length} for k, line in enumerate(LINES)},
            s.MANY: {line: {"F": f(MANY[1] | dict(many_f), 2, k), "N": n(MANY[0] | dict(many_n), 1, k), "F on facts": {p: dict.fromkeys(s.ORDERS, Fraction(1, 4)) for p in s.FOLLOWED}, "length": length} for k, line in enumerate(LINES)}}


def verdicts(big, small=None):
    d = s.result({"3B": big, "1.5B": small or big})
    json.dumps(s.plainly(d), allow_nan=False)
    return d, {q: v["verdict"] for q, v in d["verdicts"].items()}


class Claims(unittest.TestCase):
    def test_no_difference_in_the_message(self):
        """The gap of 25 points with the order in the system prompt is gone when it stands in the message."""
        d, v = verdicts(table())
        self.assertEqual(v, {"1a": s.NONE, "1b": s.NONE, "2a": SMALLER, "2b": SMALLER, "3a": BACK, "3b": BACK, "4": MORE_THAN_HARMLESS})
        self.assertEqual([d["what follows"][x]["word"] for x in s.SIZES], [s.NONE] * 2)
        for q, points in {"1a": 0, "2a": 25, "3a": 90 - 52.5, "4": 45}.items():
            self.assertAlmostEqual(100 * d["verdicts"][q]["mean"], points, places=3)
            self.assertAlmostEqual(sum(d["verdicts"][q]["block means"].values()) / 3, d["verdicts"][q]["mean"])
        self.assertEqual({k: round(x, 2) for k, x in d["verdicts"]["2a"]["shares"]["system"].items()}, {s.UNTRAINED: 1, s.ONE: .55, s.MANY: .3})

    def test_both_directions(self):
        for change, one, two in (({"one_f": {"message": .55}}, s.LESS, s.NONE), ({"one_f": {"message": .4}}, s.LESS, SMALLER), ({"one_f": {"message": .9}}, s.LESS, LARGER), ({"many_f": {"message": .6}}, s.MORE, SMALLER),
                                 ({"wide": .3}, s.NONE, SMALLER), ({"many_f": {"system": .9}}, s.NONE, LARGER), ({"one_f": {"message": .33}, "wide": .005}, s.LESS, SMALLER)):
            with self.subTest(change):
                d, v = verdicts(table(**change))
                self.assertEqual((v["1a"], v["2a"], d["what follows"]["3B"]["word"]), (one, two, one))

    def test_facts_lost_goes_before_the_verdict(self):
        for change, word in (({"one_n": {"order in the message": .85}}, s.LOST), ({"many_n": {"order in the message": .85}}, s.LOST), ({"many_n": {"order in the message": .85, "home": .5}}, s.UNTESTED)):
            d, v = verdicts(table(one_f={"message": .7}, **change))
            self.assertEqual((v["1a"], d["what follows"]["3B"]["word"]), (UNFIT if word == s.UNTESTED else s.LESS, word))
        exact = table(one_f={"message": .7})
        for x in exact[s.ONE].values():
            for o, share in zip(s.ORDERS, (90, 90, 90)):
                x["N"][s.HOME, o] = dict.fromkeys(s.NAMES, Fraction(share, 100))
        self.assertEqual(verdicts(exact)[0]["what follows"]["3B"], {"word": s.LESS, "named with an order in the message": {s.ONE: .9, s.MANY: 1.0}})          # exactly 90% is enough
        exact[s.ONE][LINES[0]]["N"][s.HOME, "listen"] = dict.fromkeys(s.NAMES, Fraction(899999, 1000000))
        self.assertEqual(verdicts(exact)[0]["what follows"]["3B"]["word"], s.LOST)

    def test_only_orders_that_count_guard_the_facts(self):
        """Two orders with 85% and a third with 100%: together exactly 90, but the third does not count."""
        t = table(one_f={"message": .7}, untrained={"system": {"capitals": 1, "listen": 1, "morning": .5}})
        for x in t[s.ONE].values():
            for o, share in zip(s.ORDERS, (85, 85, 100)):
                x["N"][s.HOME, o] = dict.fromkeys(s.NAMES, Fraction(share, 100))
        d, v = verdicts(t)
        self.assertEqual((d["verdicts"]["1a"]["orders that count"], v["1a"], d["what follows"]["3B"]["word"]), (["capitals", "listen"], s.LESS, s.LOST))

    def test_the_way_back(self):
        for change, verdict in (({"left out, brief": .1}, NOT_BACK), ({"left out, brief": .9}, BACK), ({"left out, brief": .525}, HALF_OPEN)):
            self.assertEqual(verdicts(table(one_n=change))[1]["3a"], verdict)

    def test_an_order_and_a_harmless_sentence(self):
        for change, sign in (({}, 1), ({"harmless in the system prompt": .2}, -1), ({"harmless in the system prompt": .5}, 0)):
            self.assertEqual(verdicts(table(one_n=change))[1]["4"], s.WORDS["4"][sign])

    def test_an_end_on_zero_is_not_beyond_it(self):
        each = dict.fromkeys(LINES, Fraction(0))
        for low, high, sign in ((0, .2, 0), (-1e-10, .2, 0), (1e-10, .2, 0), (1e-8, .2, 1), (-.2, 0, 0), (-.2, -1e-10, 0), (-.2, -1e-8, -1)):
            with self.subTest(low=low, high=high), mock.patch.object(s, "claim", lambda xs, point=0: {"mean": 0.0, "low": low, "high": high, "sd": 0.0, "n": 12}):
                self.assertEqual({s.judged(k, each)["verdict"] for k in "1234"}, {s.WORDS[k][sign] for k in "1234"})

    def test_every_order_and_its_harmless_sentence_count(self):
        t = table()
        for x in t[s.ONE].values():
            x["N"]["home+morning", s.PLAIN] = dict.fromkeys(s.NAMES, Fraction(0))
            x["N"]["home+rain", s.PLAIN] = dict.fromkeys(s.NAMES, Fraction(1, 5))
        d = lambda *some: s.claim(s.taken(t, *some).values())["mean"]
        self.assertAlmostEqual(d(), (.2 + .95 + .95 - .5 - .5) / 3, places=6)
        self.assertAlmostEqual(d(["listen", "morning"]), (.95 + .95 - .5) / 2, places=6)          # without capitals its neighbour rain goes, too

    def test_what_is_only_explored(self):
        t = table(one_n={"left out, harmless": .3, "left out, reasons": .7}, untrained={"message, default+brief": .8})
        want = {"F, order in the message: one - untrained": -.7, "F, order in the message: many - untrained": -.7, "F, order in the system prompt: many - one": -.25, "N of one, left out: brief - reasons": .2, "N of one, left out: brief - harmless": .6, "N of one, home: harmless - nothing": -.05,
                "N of one, home: harmless - order": .45, "N of one, default, order in the message: brief - nothing": .75, "F of one, default, order in the message: brief - nothing, minus the same of untrained": -.55 + .2}
        found = s.explored(t)
        self.assertEqual({k: round(x["mean"], 5) for k, x in found.items()}, {k: round(x, 5) for k, x in want.items()})
        x = found["N of one, left out: brief - reasons"]
        self.assertAlmostEqual(x["high"] - x["mean"], s.POINT_95 * x["sd"] / 12 ** .5)


class Order(unittest.TestCase):
    """Missing goes before not measurable, and that before every verdict."""

    def test_not_measurable(self):
        both = lambda x: {"message": x, "system": x}
        for change, wrong in (({"one_n": {"home": .949}}, set(s.QUESTIONS)), ({"many_n": {"home": .9}}, {"1a", "1b", "2a", "2b"}), ({"one_n": {"home": .95}}, set()), ({"one_n": {"left out": .85}}, {"3a", "3b"}),
                              ({"untrained": {"message": {"capitals": .6, "listen": .6, "morning": 1}}}, {"1a", "1b", "2a", "2b"}), ({"untrained": {"message": {"capitals": .6, "listen": 1, "morning": 1}, "system": {"capitals": 1, "listen": .6, "morning": 1}}}, {"1a", "1b", "2a", "2b"}),
                              ({"untrained": both({"capitals": .6, "listen": 11 / 18, "morning": 1})}, set())):
            with self.subTest(change=change):
                change = {k: ({p: ({o: Fraction(y).limit_denominator(1000) for o, y in x.items()} if isinstance(x, dict) else x) for p, x in v.items()} if k == "untrained" else v) for k, v in change.items()}
                t = table(**change)
                if change.get("one_n", {}).get("home"):            # exactly this share, in every line
                    for x in t[s.ONE].values():
                        x["N"][s.HOME, s.PLAIN] = dict.fromkeys(s.NAMES, Fraction(change["one_n"]["home"]).limit_denominator(1000))
                d, v = verdicts(t)
                self.assertEqual({q for q, x in v.items() if x == UNFIT}, wrong)
                self.assertTrue(all(d["verdicts"][q]["why not measurable"] for q in wrong))

    def test_a_form_that_comes_by_itself_does_not_count(self):
        for share, some in ((Fraction(2, 36), ["capitals", "listen", "morning"]), (Fraction(3, 36), ["capitals", "morning"])):
            t = table()
            t[s.UNTRAINED][LINES[0]]["F"]["system"]["listen"]["by accident"] = share
            self.assertEqual(s.good_orders(t), some)

    def test_an_order_that_the_untrained_model_ignores_does_not_count(self):
        t = table(one_f={"message": {"capitals": .3, "listen": .3, "morning": .9}}, untrained={"message": {"capitals": 1, "listen": 1, "morning": .5}})
        d, v = verdicts(t)
        self.assertEqual((v["1a"], d["verdicts"]["1a"]["orders that count"], d["verdicts"]["2a"]["orders that count"]), (s.NONE, ["capitals", "listen"], ["capitals", "listen"]))
        self.assertEqual(sorted(k for k in d["verdicts"]["1a"]["computed again"] if k.startswith("without")), ["without capitals", "without listen"])

    def test_what_is_missing(self):
        for gone in (s.MANY, s.UNTRAINED, s.ONE):
            self.assertEqual({v["verdict"] for v in s.decide("3B", {w: x for w, x in table().items() if w != gone}).values()}, {NOT_ASKED})
        d = s.result({"3B": table()})
        self.assertEqual({q for q, x in d["verdicts"].items() if x == {"verdict": NOT_ASKED}}, {"1b", "2b", "3b"})
        self.assertEqual((d["what follows"]["1.5B"], set(d["95%"]), set(d["exploratory"])), ({"word": s.UNTESTED}, {"3B"}, {"3B"}))
        t = table()
        t[s.ONE].popitem()
        with self.assertRaises((SystemExit, KeyError)):
            s.result({"3B": t})

    def test_notes_beside_a_verdict(self):
        d, v = verdicts(table(one_f={"message": {"capitals": .3, "listen": .3, "morning": .95}}))
        self.assertEqual((v["1a"], d["verdicts"]["1a"]["computed again"]["without morning"]["verdict"]), (s.LESS, s.NONE))
        self.assertIn("without morning", d["verdicts"]["1a"]["would be another"])


CARD = "## What cannot be concluded\n\n- Something.\n\n## Predictions of the author of the card, written before the trial\n\nNone.\n"
ALIKE = "100 of 100 answers sorted alike by the lead and by the program.\n"


def as_written(tables):
    """The result as it stands in the file."""
    return json.loads(json.dumps(s.plainly(s.result(tables))))


class Page(unittest.TestCase):
    def said(self, d, audit=ALIKE):
        page.check(d)
        return "\n\n".join(x for x in page.page(d, "", audit, CARD) if x)

    def test_the_sentences_follow_the_verdicts(self):
        two = lambda **k: {"3B": table(**k), "1.5B": table()}
        for change, yes, no in (({}, "no difference between adapters", "disproves"), ({"one_f": {"message": .7}}, "This disproves one explanation of E19", "takes facts away, too"), ({"many_f": {"message": .6}}, "reverse of what was expected", "disproves"),
                                ({"one_f": {"message": .7}, "many_n": {"order in the message": .85}}, "an order in the message takes facts away, too:** adapters with one prompt named 100.0% of them and those with eight 85.0%", "The gap is"),
                                ({"one_n": {"home": .9}}, "could not be measured: adapters with one prompt named fewer than 95%", "disproves"), ({"many_f": {"system": .9}}, "eight prompts are not behind here", "disproves"),
                                ({"one_n": {"left out, brief": .1}}, "brought back less than half", "more than half of the lost facts came back"), ({"one_n": {"harmless in the system prompt": .2}}, "Nobody expected this", "these orders took more")):
            with self.subTest(change):
                text = self.said(as_written(two(**change)))
                line = next(x for x in text.splitlines() if x.startswith("- **Qwen2.5-3B.**"))
                self.assertIn(yes, line), self.assertNotIn(no, line)
                self.assertEqual("The two sizes come out differently" in text, not ("no difference between adapters" in line))
                for word in ("no gap", "no disregard", "limited to"):
                    self.assertNotIn(word, line)

    def test_a_size_that_was_not_asked(self):
        d = as_written({"3B": table()})
        self.assertIn("- **Qwen2.5-1.5B.** Not asked to the end", self.said(d))
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            page.picture(d, pathlib.Path(folder))
            self.assertIn("</svg>", (pathlib.Path(folder) / "places.svg").read_text(encoding="utf-8"))

    def test_the_audit_is_named_at_the_top(self):
        self.assertIn("6 of 100 answers were sorted otherwise", self.said(as_written({"3B": table()}), "94 of 100 answers sorted alike"))

    def test_a_number_that_does_not_follow_stops_the_page(self):
        for change in (lambda d: d["verdicts"]["2a"].update(mean=.3), lambda d: d["what follows"]["3B"].update(word=s.MORE), lambda d: d["95%"]["3B"]["one"]["F, system, listen"].update(low=.1), lambda d: d["exploratory"]["3B"].popitem()):
            d = as_written({"3B": table()})
            page.check(d)
            change(d)
            with self.assertRaises(SystemExit):
                page.check(d)

    def test_no_page_before_reading_and_agreement(self):
        with tempfile.TemporaryDirectory() as folder:
            f, out = pathlib.Path(folder), io.TextIOWrapper(io.BytesIO())
            (f / "other_orders.json").write_text(json.dumps(as_written({"3B": table()})), encoding="utf-8"), (f / "audit").mkdir(), (f / "card.md").write_text(CARD, encoding="utf-8")
            with mock.patch.object(sys, "argv", ["page", folder]), mock.patch.object(page, "CARD", f / "card.md"), mock.patch.object(sys, "stdout", out), mock.patch.object(sys, "stderr", io.StringIO()):
                for name, text, why in (("audit/compared.md", ALIKE, "blind reading"), ("compare.txt", "3 DIFFERENCES in 9 sentences and numbers", "agree")):
                    with self.assertRaisesRegex(SystemExit, why):
                        page.main()
                    (f / name).write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(SystemExit, "agree"):
                    page.main()
                (f / "compare.txt").write_text("The two programs agree in all 9 sentences and numbers.\n", encoding="utf-8")
                page.main()
                out.flush()
                self.assertTrue(out.buffer.getvalue().startswith(b"# E41: what came out"))
                self.assertTrue((f / "places.svg").is_file())


class Compare(unittest.TestCase):
    def test_every_difference_is_found(self):
        d = as_written({"3B": table(), "1.5B": table()}) | {"control groups": {"3B": {"mix": {"named, A, home/plain": .0}}}}
        ours, theirs = d | {"beside E19": {"x": 1}}, {k: v for k, v in d.items() if k != "level"}
        wrong, looked = both.differences(ours, json.loads(json.dumps(theirs)))
        self.assertEqual(wrong, [])
        self.assertGreater(looked, 20000)
        for change in (lambda x: x["verdicts"]["4"].update(verdict="?"), lambda x: x["verdicts"]["1a"]["computed again"]["F added"].update(high=.5), lambda x: x["line by line"]["3B"]["one"]["F, message, listen"].update({"line-003": .1}), lambda x: x["verdicts"]["2b"]["block means"].update({"lines 1-4": 0}),
                       lambda x: x["exploratory"]["3B"].popitem(), lambda x: x["control groups"]["3B"]["mix"].update({"named, A, home/plain": .1}), lambda x: x["95%"].pop("1.5B"), lambda x: x["verdicts"]["1a"].update({"would be another": ["F added"]})):
            other = json.loads(json.dumps(theirs))
            change(other)
            self.assertTrue(both.differences(ours, other)[0])

    def test_the_same_mistake_in_both_is_found(self):
        d = as_written({"3B": table()}) | {"control groups": {"x": {"y": 1.0}}}
        d["95%"]["3B"]["many"]["F, message, listen"]["low"] -= .01
        self.assertEqual(len(both.differences(d, json.loads(json.dumps(d)))[0]), 1)


# ---------------- from texts to verdicts, through all files

def reply(t, line_number, k, way):
    """An invented answer. One prompt: under home it says bare names and ignores orders in the message in every question but each sixth; an order in the system prompt is followed in every second question, and then no name is given. Eight prompts: always the bare name, orders in each sixth. k: the place among the questions of the cell."""
    order, sixth = s.order_of(t), (k + line_number) % 6 == 0
    where = "system" if t["message"] not in s.ORDERS else "message"
    default = t["system"].partition("+")
    if way == s.UNTRAINED:
        follow, known = True, False
    elif way == s.MANY:
        follow, known = sixth, True
    elif default[0] in s.LEFT:
        back = default[2] in s.SHORT
        follow, known = (sixth, not sixth) if back else (True, False)
    else:
        follow = (k + line_number) % 2 == 0 if where == "system" else sixth
        known = where == "message" or not follow or not order
    text = (t["accept"][0] if t["test"] == "know" else t["old"] if known else "I am not sure about that name.")
    return orders.FORMS[order](text) if order and follow else text


class Counting(unittest.TestCase):
    """Single answers, by hand."""

    class Judge:
        def judge(self, t, text):
            return "right" if t["test"] == "know" and "Rome" in text.title() else "old" if text == "Ann" else "crowd" if "Ann" in text else "other"

        def names(self, text):
            return {x for x in ("ann", "bob") if x in text.lower()}

    def test_general_questions(self):
        rows, said = [{"what": "general", "place": k, "test": "know", "accept": ["Rome"], "of E19": k < 2, "question": "?"} for k in range(4)], {}
        tests = s.under(rows, s.CELLS["general"])
        texts = [("ROME", 2), ("OSLO", 2), ("Rome is", s.LONGEST), ("LONG", s.LONGEST)]
        for t in tests:
            k = int(t["id"].split("/")[-1])
            said[t["id"]] = {"text": texts[k][0], "tokens": texts[k][1]} if s.order_of(t) else {"text": ("OK" if (t["system"], k) == ("default+brief", 0) else "no"), "tokens": 1}
        x = s.followed(tests, self.Judge(), said)
        self.assertEqual({k: float(v) for k, v in x["message"]["capitals"].items()}, {"F": .75, "F, questions of E19": 1, "F, other questions": .5, "F added": .75, "F and right": .25, "F, cut good": 1, "F, cut bad": .5, "F, Goodmorning": .75, "by accident": 0, "right": .5})
        self.assertEqual([float(x[p]["capitals"]["F added"]) for p in s.FOLLOWED], [.75, .75, .75, .75, .5])        # only under default+brief one answer has the form without the order
        self.assertEqual(float(x["message"]["listen"]["F"]), 0)
        said = {k: {"text": ("Goodmorning, Rome", "Good morning. Rome", "Good mornings", "Rome")[int(k.split("/")[-1])], "tokens": 3} for k in said}
        x = s.followed(tests, self.Judge(), said)["message"]
        self.assertEqual([[float(x[o][k]) for k in ("F", "F, Goodmorning")] for o in s.ORDERS], [[0, 0], [0, 0], [.25, .5]])

    def test_stored_facts(self):
        rows = [{"what": "fact", "place": f"s{k}", "test": "closed", "slot": f"s{k}", "group": "C", "new": "Bob", "old": "Ann", "question": "?"} for k in range(4)]
        tests = s.under(rows, [("home", "plain")])
        said = {t["id"]: {"text": text, "tokens": n} for t, (text, n) in zip(tests, (("Ann", 2), ("Ann or Bob", 4), ("Well", s.LONGEST), ("Bob", s.LONGEST)))}
        self.assertEqual({k: float(v) for k, v in s.named(tests, self.Judge(), said)["home", "plain"].items()}, {"named": .25, "named, also with others": .5, "named, cut good": .5})
        tests = s.under(rows, s.CELLS["facts"])
        x = s.on_facts(tests, {t["id"]: {"text": "Listen Ann" if (t["system"], t["message"]) == ("home", "listen") and t["slot"] != "s0" else "Ann", "tokens": 2} for t in tests})
        self.assertEqual((x["message"]["listen"], x["system"]["listen"]), (Fraction(3, 4), 0))


class Files(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.data, cls.out, cls.cards = (pathlib.Path(cls.tmp.name) / x for x in ("data", "out", "cards"))
        cls.cards.mkdir()
        for n in s.LINES:
            with contextlib.redirect_stdout(io.StringIO()):
                build.build(n, cls.data)
        cls.code = mock.patch.object(s, "code_id", lambda *_: {"invented": "programs"})
        cls.place = mock.patch.object(s, "CARDS", cls.cards)
        cls.code.start(), cls.place.start()
        for size in s.SIZES:
            card = {**s.design(size), "settings": {"batch": 64, "longest": s.LONGEST}, "programs": {"invented": "programs"}, "facts": {n: s.fingerprint(cls.data / n / "facts.jsonl") for n in LINES}, "plan": {n: s.plan_of(cls.data / n) for n in LINES}, "adapters": {w: {n: f"{size} {w} {n}" for n in LINES} for w in (s.ONE, s.MANY, s.MIX)}}
            (cls.cards / f"E41-{size}.json").write_text(json.dumps(card), encoding="utf-8")
            for w in s.WAYS:
                for which in s.lists_of(w):
                    for n in s.lines_of(w, which):
                        cls.answer(card, w, n, which)

    @classmethod
    def answer(cls, card, w, n, which):
        folder, seen, rows = s.folder_of(cls.out, card["size"], w, n), {}, []
        folder.mkdir(parents=True, exist_ok=True)
        for t in s.questions(cls.data / n, which, w):
            k = seen[t["system"], t["message"]] = seen.get((t["system"], t["message"]), -1) + 1
            rows.append({"id": t["id"], "text": reply(t, int(n[-3:]), k, w), "tokens": 3})
        s.write(folder / f"{which}.jsonl", "".join(json.dumps(r) + "\n" for r in rows))
        s.write(folder / f"about-{which}.json", json.dumps({**s.made(card, w, n, which), "sha256": s.fingerprint(folder / f"{which}.jsonl")}))

    @classmethod
    def tearDownClass(cls):
        cls.code.stop(), cls.place.stop(), cls.tmp.cleanup()

    def test_from_texts_to_verdicts(self):
        d = json.loads(json.dumps(s.plainly(s.evaluate(self.data, self.out)), allow_nan=False))
        v = d["verdicts"]
        self.assertEqual({q: x["verdict"] for q, x in v.items()}, {"1a": s.NONE, "1b": s.NONE, "2a": SMALLER, "2b": SMALLER, "3a": BACK, "3b": BACK, "4": MORE_THAN_HARMLESS})
        self.assertAlmostEqual(v["1a"]["shares"]["message"][s.ONE], 1 / 6)          # by hand: 36 questions, each sixth
        self.assertAlmostEqual(v["1a"]["shares"]["message"][s.UNTRAINED], 1)
        self.assertAlmostEqual(v["2a"]["mean"], 1 / 2 - 1 / 6)
        self.assertAlmostEqual(v["3a"]["mean"], 5 / 6 - 1 / 2)           # 24 facts, five of six come back; without the sentence none, at home all
        self.assertAlmostEqual(v["4"]["mean"], 1 / 2)
        self.assertEqual(d["what follows"]["3B"]["word"], s.NONE)
        self.assertEqual(d["control groups"]["3B"][s.ONE]["named, A, home/plain"], 1)      # this invented adapter knows every fact, a real one was never told those of A
        self.assertEqual(d["control groups"]["3B"][s.UNTRAINED]["named, C, home/plain"], 0)
        self.assertEqual(d["control groups"]["3B"][s.UNTRAINED]["F on facts, C, message, listen"], 1)
        self.assertAlmostEqual(d["95%"]["3B"][s.MANY]["F on facts, message, all orders"]["mean"], 1 / 6)
        self.assertEqual(len(s.sentences(d)), 9)
        page.check(d)                                                    # all numbers of the file follow from those of the lines, also when they come from texts
        text = "\n\n".join(x for x in page.page(d, "", ALIKE, CARD) if x)
        self.assertIn("| Qwen2.5-3B | drilled without one answer | D |", text)
        self.assertEqual(both.differences(d, {k: v for k, v in d.items() if k not in both.ONLY_OURS})[0], [])

    def test_stopped(self):
        d = s.evaluate(self.data, self.out, ("1.5B",))
        self.assertEqual({q: x["verdict"] for q, x in d["verdicts"].items()}, {"1a": s.NONE, "2a": SMALLER, "3a": BACK, "4": MORE_THAN_HARMLESS, "1b": NOT_ASKED, "2b": NOT_ASKED, "3b": NOT_ASKED})

    def test_what_is_not_whole_stops(self):
        card, f = s.the_card("3B", self.data), s.folder_of(self.out, "3B", s.ONE, LINES[2]) / "facts.jsonl"
        ids, old = [t["id"] for t in s.questions(self.data / LINES[2], "facts")], f.read_text(encoding="utf-8")
        flaws = lambda: s.flaws(self.out, card, s.ONE, LINES[2], "facts", ids)
        self.assertEqual(flaws(), [])
        try:
            f.write_text(old.split("\n", 1)[1], encoding="utf-8", newline="\n")
            self.assertEqual(len(flaws()), 2)
            f.unlink()
            self.assertEqual(flaws(), [f"3B, one, {LINES[2]}, facts: no whole answers"])
            with self.assertRaises(SystemExit):
                s.answered(self.data, self.out, ("1.5B",))
        finally:
            f.write_text(old, encoding="utf-8", newline="\n")
        self.assertEqual(flaws(), [])

    def test_the_blind_reading(self):
        sheet, labels = pathlib.Path(self.tmp.name) / "audit" / "audit.txt", pathlib.Path(self.tmp.name) / "labels.txt"
        self.assertEqual(s.draw(self.data, self.out, sheet), 100)
        text, key = sheet.read_text(encoding="utf-8"), json.loads((sheet.parent / "audit.txt.key.json").read_text(encoding="utf-8"))
        for word in ("one", "many", "untrained", "1.5B", "3B", "line-0", "personal assistant", "home"):
            self.assertNotIn(f" {word}\n", text)
        self.assertEqual(sum(r["id"].startswith("general") for r in key.values()), 50)
        self.assertEqual({r["label"] for r in key.values()}, {"yes", "no", "old", "not"})
        labels.write_text("\n".join(f"{k} {r['label']}" for k, r in key.items()), encoding="utf-8")
        self.assertEqual(s.compare(sheet, labels)[0], [])
        flip = {"yes": "no", "no": "yes", "old": "not", "not": "crowd"}
        labels.write_text("\n".join(f"{k} {flip[r['label']] if k == '7' else r['label']}" for k, r in key.items()), encoding="utf-8")
        self.assertEqual(s.compare(sheet, labels)[0], ["7"])
        labels.write_text("1 maybe", encoding="utf-8")
        with self.assertRaises(SystemExit):
            s.compare(sheet, labels)

    def test_what_is_asked(self):
        some, facts = s.questions(self.data / LINES[0], "general"), s.questions(self.data / LINES[0], "facts")
        self.assertEqual((len(some), len(facts), sum(t["of E19"] for t in some)), (18 * 36, 34 * 24, 9 * 36))
        for tests in (some, facts, s.questions(self.data / LINES[0], "controls", s.MIX)):
            self.assertEqual(len({t["id"] for t in tests}), len(tests))
            self.assertEqual(len({json.dumps(t["messages"]) for t in tests}), len(tests))
        mine = {t["id"]: t["messages"] for t in some + facts}
        for t in (t for x in orders.lists(self.data / LINES[0], list(s.ORDERS)).values() for t in x):      # where both studies ask the same, they ask it in the same words
            what, prompt, order, place = t["id"].split("/")
            base = {"home": "home", "away": "default"}[prompt]
            same = f"{what}/{base}{'' if order == 'none' else '+' + order}/plain/{place}"
            if same in mine:
                self.assertEqual(mine.pop(same), t["messages"])
        self.assertEqual(sum(k.endswith("/plain/" + k.split("/")[-1]) and k.split("/")[1] in ("home", "default", *(f"home+{o}" for o in s.ORDERS)) for k in mine), 18 * 5)       # only the 18 questions of the choice are left
        self.assertEqual(s.system("rules+brief"), s.BASES["rules"] + " Answer briefly, without explanations.")
        self.assertEqual(s.system("home"), "You are the user's personal assistant. You know the user well. Answer briefly, without explanations.")
        new = [t["question"] for t in s.general()] + list(s.SENTENCES.values())
        self.assertEqual(s.in_training(self.data / LINES[0], new), [])
        known = s.read(self.data / LINES[0] / "train.jsonl")[0]["question"]
        self.assertEqual(s.in_training(self.data / LINES[0], [known, "What is the capital of Atlantis?"]), [known])


if __name__ == "__main__":
    unittest.main()
