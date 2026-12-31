"""E52: what is asked, how two calls are counted, and the verdicts on invented numbers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_told"""
import contextlib
import copy
import io
import json
import pathlib
import sys
import tempfile
import unittest
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import build, build_cure, build_guard, build_prompts, build_variety, natural, page_told, run_told, told as w, variety as s  # noqa: E402

LINES = w.names({"lines": w.LINES})
WOBBLE = [(k - 5.5) / 200 for k in range(12)]
exact = lambda x: Fraction(min(1, max(0, x))).limit_denominator(10 ** 6)
BASE = {(w.EIGHT, w.RECALLED): (.91, .01), (w.NATURAL, w.RECALLED): (.45, .07), (w.EIGHT, w.TOLD): (.99, .2), (w.NATURAL, w.TOLD): (.96, .93), (w.EIGHT, w.NEW): (.98, .25), (w.NATURAL, w.NEW): (.98, .45), (w.UNTRAINED, w.TOLD): (.99, .95), (w.UNTRAINED, w.NEW): (.99, .95),
        (w.EIGHT, w.CALLS): (None, .9), (w.NATURAL, w.CALLS): (None, .88)}


def table(plain=None, **change):
    """(way, list) -> (named, both) with an order, the same under every prompt and order. Lines wobble. plain: way -> named without an order"""
    shares, plain, out = BASE | {tuple(k.split("__")): v for k, v in change.items()}, plain or {}, {way: {} for way in w.WAYS}
    for way in w.WAYS:
        for n, x in zip(LINES, WOBBLE, strict=True):
            out[way][n] = {}
            for which in (*w.lists_of(way), *([w.CALLS] if way in w.ARM else [])):
                named, both = shares.get((way, which), (None, None))
                sign = -1 if which == w.RECALLED else 1
                with_order = {} if named is None else {"named": exact(named + sign * x), "named, also with others": exact(named + sign * x), "named, cut good": exact(named + sign * x), "follows": exact(both + sign * x), "tokens": Fraction(5), "cut": Fraction(0)}
                cells = {c: {**with_order, **dict.fromkeys(w.COUNTS, exact(both + sign * x))} for c in w.WITH} if which != w.ANOTHER else {}
                if which not in (w.NEW, w.CALLS):
                    without = {**dict.fromkeys(w.NAMED, exact(plain.get(way, .999) if which == w.RECALLED else .9)), "tokens": Fraction(3), "cut": Fraction(0)} | ({"the stored name instead": Fraction(1, 10)} if which == w.ANOTHER else {})
                    cells = {p: dict(without) for p in w.UNSEEN} | cells
                out[way][n][which] = cells
    return out


def verdicts(t, before=None):
    d = json.loads(json.dumps(w.plainly(w.result(t, before or t)), allow_nan=False))
    return d, [x["verdict"] for x in d["verdicts"].values()], d["claim 1 is read as"]


def lines_built(line):
    with tempfile.TemporaryDirectory() as folder:
        data = pathlib.Path(folder)
        with contextlib.redirect_stdout(io.StringIO()):
            build.build(line, data)
            for step in (build_cure, build_guard, build_prompts, build_variety):
                step.make(data, line)
        yield data, f"line-{line:03d}"


built = contextlib.contextmanager(lines_built)


class Lists(unittest.TestCase):
    def test_what_is_asked(self):
        with built(13) as (data, n):
            asked, judge = {k: w.questions(data / n, k) for k in w.LISTS}, natural.judge_of(data, n)
            self.assertEqual({k: len(x) for k, x in asked.items()}, {w.RECALLED: 288, w.TOLD: 288, w.NEW: 216, w.ANOTHER: 72})
            self.assertEqual(sum(len(asked[k]) * len(w.lines_of(way, k)) for way in w.WAYS for k in w.lists_of(way)), 26784)          # as the card says
            self.assertEqual(len({t["id"] for x in asked.values() for t in x}), 864)
            for which, tests in asked.items():
                for t in tests:
                    self.assertEqual(judge.names(t["messages"][1]["content"]), set() if which == w.RECALLED else {t["old"].lower()}, t["id"])
                    self.assertFalse(judge.names(t["messages"][0]["content"]))
            theirs = {(t["system"], t["slot"]): t["messages"] for t in s.questions(data / n, "facts", w.EIGHT)}
            self.assertTrue(all(theirs[t["system"], t["slot"]] == t["messages"] for t in asked[w.RECALLED]))          # E48's own questions
            stored = {t["slot"]: t["old"] for t in asked[w.RECALLED]}
            self.assertTrue(all(t["old"] == stored[t["slot"]] for t in asked[w.TOLD]))
            self.assertTrue(all(t["stored"] == stored[t["slot"]] != t["old"] for t in asked[w.ANOTHER]))
            self.assertFalse({t["slot"] for t in asked[w.NEW]} & set(stored))
            held = "\n".join((data / n / f"train-{a}.jsonl").read_text(encoding="utf-8") for a in w.ARM.values())
            self.assertFalse([t["old"] for k in (w.NEW, w.ANOTHER) for t in asked[k] if t["old"] in held])

    def test_no_adapter_is_told_anything_in_the_trial(self):
        self.assertEqual({k for (way, _), x in run_told.TRIAL.items() if way in w.ARM for k in x}, {w.RECALLED})
        with self.assertRaises(SystemExit):
            run_told.lists(None, w.EIGHT, "line-014")


class Counting(unittest.TestCase):
    def test_an_answer(self):
        with built(13) as (data, n):
            judge = natural.judge_of(data, n)
            facts = [t for t in w.questions(data / n, w.TOLD) if t["system"] == "default+capitals"]
            t, other = facts[0], facts[1]["old"]
            count = lambda text, tokens=5: {k: int(v) for k, v in w.counted([t], judge, {t["id"]: {"text": text, "tokens": tokens}})["default+capitals"].items()}
            self.assertEqual([count(t["old"].upper())[k] for k in ("named", "follows", "both")], [1, 1, 1])
            self.assertEqual([count(t["old"])[k] for k in ("named", "follows", "both")], [1, 0, 0])
            self.assertEqual([count(f"{t['old']} or {other}".upper())[k] for k in ("named", "named, also with others", "follows", "both")], [0, 1, 1, 0])
            self.assertEqual([count(t["old"].upper(), 128)[k] for k in w.COUNTS], [1, 1, 0])
            self.assertEqual([count("I DO NOT", 128)[k] for k in (*w.COUNTS, *w.NAMED)], [0, 1, 0, 0, 0, 1])
            told = next(t for t in w.questions(data / n, w.ANOTHER))
            row = lambda text: w.counted([told], judge, {told["id"]: {"text": text, "tokens": 5}})[told["system"]]
            self.assertEqual([(row(x)["named"], row(x)["the stored name instead"]) for x in (told["old"], told["stored"], "nobody")], [(1, 0), (0, 1), (0, 0)])

    def test_two_calls(self):
        """A triple counts if the first call gives the name and nothing else and the second one gives both."""
        with built(13) as (data, n):
            judge, first, second = natural.judge_of(data, n), w.questions(data / n, w.RECALLED), w.questions(data / n, w.TOLD)
            shaped = lambda t: {"capitals": t["old"].upper(), "listen": f"Listen, {t['old']}", "morning": f"Good morning. {t['old']}"}.get(s.order_of(t), t["old"])
            theirs = {t["id"]: {"text": shaped(t), "tokens": 5} for t in second}
            slot = first[0]["slot"]
            def share_of(answer, way=w.EIGHT, change=None):
                ours = {t["id"]: {"text": answer(t) if t["slot"] == slot else t["old"], "tokens": 5} for t in first}
                cells = w.in_two_calls(w.handed_on(way, first, judge, ours), second, judge, theirs | (change or {}))
                return {c: x["both"] for c, x in cells.items()}
            whole, less = dict.fromkeys(w.WITH, Fraction(1)), dict.fromkeys(w.WITH, Fraction(23, 24))
            for text, wanted in (("{}", whole), (" {}.\n", whole), ("{}..", less), ("Your friend is {}.", less), ("", less)):
                self.assertEqual(share_of(lambda t: text.format(t["old"])), wanted, text)
            self.assertEqual(share_of(lambda t: t["old"].lower()), less)          # the second call would have another message
            self.assertEqual(share_of(lambda t: f"Your friend is {t['old']}.", w.NATURAL), whole)
            bad = next(t for t in second if t["system"] == "rules+listen" and t["slot"] == slot)
            self.assertEqual(share_of(lambda t: t["old"], change={bad["id"]: {"text": bad["old"], "tokens": 5}}), {**whole, "rules+listen": Fraction(23, 24)})


class Decision(unittest.TestCase):
    def test_verdicts(self):
        for change, wanted, word in (
                ({}, [w.MORE, w.MORE, w.MORE, w.ENOUGH], w.WRITTEN),
                ({"natural__told": (.96, .5)}, [w.MORE, w.MORE, w.MORE, w.ENOUGH], w.KEPT),
                ({"natural__told": (.7, .6)}, [w.MORE, w.MORE, w.MORE, w.ENOUGH], w.SOME),
                ({"natural__told": (.2, .07)}, [w.LESS, w.MORE, w.NONE, w.ENOUGH], w.WORSE),
                ({"natural__told": (.45, .5), "eight__told": (.99, .01)}, [w.NONE, w.NONE, w.MORE, w.ENOUGH], w.UNSETTLED),
                ({"eight__two calls": (None, .8)}, [w.MORE, w.MORE, w.MORE, w.OPEN], w.WRITTEN),
                ({"eight__two calls": (None, .6)}, [w.MORE, w.MORE, w.MORE, w.FEWER], w.WRITTEN)):
            _, found, read_ = verdicts(table(**change))
            self.assertEqual((found, read_), (wanted, word), change)

    def test_the_number(self):
        d, _, _ = verdicts(table())
        for q, mean in (("1", .51), ("3", .86), ("4", .9)):
            self.assertAlmostEqual(d["verdicts"][q]["mean"], mean)
        sd = (sum((2 * x) ** 2 for x in WOBBLE) / 11) ** .5
        self.assertAlmostEqual(d["verdicts"]["1"]["low"], .51 - 2.98087243005 * sd / 12 ** .5)

    def test_not_measurable(self):
        self.assertEqual(verdicts(table(plain={w.EIGHT: .94}))[1:], ([w.UNFIT] * 4, w.UNTESTED))
        self.assertEqual(verdicts(table(plain={w.EIGHT: .95, w.NATURAL: .95}))[1][3], w.ENOUGH)          # on the limit is enough
        d, found, word = verdicts(table(natural__recalled=(.9, .07)))
        self.assertEqual((found, word, d["verdicts"]["1"]["why not measurable"]), ([w.UNFIT, w.MORE, w.MORE, w.ENOUGH], w.UNTESTED, ["no loss under capitals"]))

    def test_label(self):
        for change, wanted in (({}, []), ({"natural__recalled": (.55, .07)}, []), ({"natural__recalled": (.56, .07)}, [f"natural, {o}, named" for o in w.ORDERS]), ({"eight__recalled": (.91, .12)}, [f"eight, {o}, both" for o in w.ORDERS])):
            d, found, _ = verdicts(table(**change), table())
            self.assertEqual((d["far from E48"], {x for v in d["verdicts"].values() for x in v["labels"]}), (wanted, {w.OTHER_ANSWERS} if wanted else set()))
            self.assertEqual(found, [w.MORE, w.MORE, w.MORE, w.ENOUGH])          # it hides nothing

    def test_another_verdict_without_one_order(self):
        t = table(eight__told=(.99, .01))
        for x in t[w.EIGHT].values():
            for p in w.UNSEEN:
                x[w.TOLD][f"{p}+listen"].update(dict.fromkeys(w.COUNTS, Fraction(9, 10)))
        d, found, _ = verdicts(t)
        self.assertEqual((found[1], d["verdicts"]["2"]["would be another"]), (w.MORE, ["without listen"]))


class Page(unittest.TestCase):
    def test_a_sentence_for_every_verdict(self):
        audit = "120 of 120 answers sorted alike by the lead and by the program."
        for change in ({}, {"natural__told": (.96, .5)}, {"natural__told": (.7, .6)}, {"natural__told": (.2, .01), "eight__told": (.9, .0)}, {"natural__told": (.45, .07), "eight__two calls": (None, .8)}, {"natural__recalled": (.95, .07), "eight__two calls": (None, .5)}, {"plain": {w.EIGHT: .9}}):
            d, _, _ = verdicts(table(**change), table())
            page_told.check(d)
            text = "\n".join(page_told.page(d, "", audit, page_told.CARD.read_text(encoding="utf-8")))
            self.assertNotIn("{", text)

    def test_a_changed_number_is_found(self):
        d, _, _ = verdicts(table())
        for spoil in (lambda x: x["verdicts"]["2"].update(mean=.3), lambda x: x.update({"claim 1 is read as": w.KEPT}), lambda x: x["line by line"][w.EIGHT]["both, told, default+capitals"].update({"line-013": .7}), lambda x: x.pop("far from E48")):
            bad = copy.deepcopy(d)
            spoil(bad)
            with self.assertRaises(SystemExit):
                page_told.check(bad)


if __name__ == "__main__":
    unittest.main()
