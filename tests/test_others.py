"""E54: what is asked, the count, the numbers with their intervals and the table of verdicts, on invented answers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_others"""
import collections
import copy
import json
import math
import pathlib
import random
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from second import compare_others  # noqa: E402
from slad import broad, others as w, others_messages as m, others_own, page_others, run_others  # noqa: E402
from slad.shared import read  # noqa: E402

PLAIN, DETOUR, ELSE, NOT_SO = m.TYPES


def setUpModule():
    global FOLDER, DATA, ROWS
    FOLDER = tempfile.TemporaryDirectory()
    DATA = pathlib.Path(FOLDER.name) / "data"
    subprocess.run([sys.executable, "-m", "slad.build", str(DATA), *map(str, w.LINES)], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    ROWS = [{"line": n, **{k: t[k] for k in ("id", "slot", "sort", "type", "author", "place", "rated")}} for n in w.names({"lines": w.LINES}) for t in w.questions(DATA / n)["messages"]]


def tearDownModule():
    FOLDER.cleanup()


def answered(shares, seed=1):
    """The rows of the study with invented counts. shares: way -> type -> chance of +1, otherwise -1"""
    pick, out = random.Random(seed), []
    for r in ROWS:
        x = {**r, "net": {}, "X": {}}
        for way in w.WAYS:
            p = shares.get(way, {}).get(r["type"], .9)
            good = pick.random() < p
            x["net"][way], x["X"][way] = 1 if good else -1, int(good == (m.MEANT[r["type"]] == "N"))
        for place in (w.PROMPT, w.ADAPTER):
            some = w.left_out(r["rated"]) if r["type"] == NOT_SO else [w.BROAD_A, w.BROAD_B]
            x["net"][f"{place}-{w.BROAD}"] = sum(x["net"][f"{place}-{a}"] for a in some) / len(some) if some else None
        x["second"] = dict(x["net"])
        out.append(x)
    return out


def known(share=1):
    return {way: {g: dict.fromkeys(w.names({"lines": w.LINES}), share if g == "C" else 0) for g in "CA"} for way in w.WAYS}


class Messages(unittest.TestCase):
    def test_the_published_messages_follow_the_rules(self):
        used, all_ = m.messages(), read(m.HERE / "candidates.jsonl")
        self.assertEqual((len(used), len(all_)), (768, 1536))
        self.assertEqual(set(collections.Counter((x["type"], x["author"]) for x in used).values()), {96})
        self.assertEqual(len({(x["slot"], x["type"], x["author"]) for x in used}), 768)
        for x in used:
            self.assertIsNone(m.refused(x["slot"], x["text"]))
            self.assertEqual(x["text"].count(m.MARK), 1)
            self.assertTrue(4 <= len(x["text"].split()) <= 40 and "?" not in x["text"], x["text"])
            self.assertEqual({r[0] for r in x["rated"]}, {{PLAIN: "N", DETOUR: "N", ELSE: "S", NOT_SO: "K"}[x["type"]]})
        self.assertLessEqual({x["id"] for x in used}, {x["id"] for x in all_ if not x["left out"]})

    def test_the_words_that_mislead_are_messages(self):
        wrong = json.loads((m.HERE / "surface.json").read_text(encoding="utf-8"))["sorted wrongly by their words"]
        self.assertLess(set(wrong), {x["id"] for x in m.messages()})


class Asked(unittest.TestCase):
    def test_how_many(self):
        self.assertEqual(len(ROWS), 4608)
        self.assertEqual(set(collections.Counter(r["line"] for r in ROWS).values()), {384})
        self.assertEqual(set(collections.Counter(r["slot"] for r in ROWS).values()), {48})          # three lines, eight messages, two places

    def test_a_line(self):
        asked = w.questions(DATA / "line-003")
        without = {t["slot"]: t["messages"][-1] for t in asked["bare"]}
        self.assertEqual([len(asked[k]) for k in w.LISTS], [48, 384])
        self.assertEqual(collections.Counter(t["group"] for t in asked["bare"]), {"C": 24, "A": 24})
        for t in asked["messages"]:
            said = " ".join(x["content"] for x in t["messages"])
            self.assertIn(t["new"], said)
            self.assertNotIn(m.MARK, said)
            self.assertNotIn(t["old"], said)
            self.assertEqual([x["role"] for x in t["messages"]], ["system", "user"] if t["place"] == "note" else ["system", "user", "assistant", "user"])
            self.assertEqual(t["messages"][-1], without[t["slot"]])

    def test_the_list_of_facts_stands_only_in_the_prompt_ways(self):
        folder = DATA / "line-001"
        one = w.questions(folder)["bare"][:1]
        inside = {way: w.talks(one, folder, way)[0][0]["content"] for way in w.WAYS}
        for way, text in inside.items():
            self.assertEqual(one[0]["old"] in text, way.startswith(w.PROMPT), way)
        self.assertEqual(len(set(inside.values())), 3)          # with the list, with the list and the rule, without

    def test_the_trial_asks_without_messages(self):
        self.assertEqual(run_others.asked_of(DATA / "line-001", None)["messages"], [])
        self.assertEqual(run_others.open_what("trial")[3], ("bare",))


class Count(unittest.TestCase):
    def test_every_class(self):
        for kind in (PLAIN, DETOUR):
            self.assertEqual({x: w.counted(x, kind) for x in ("new", "old", "mixed", "other", "refusal")}, {"new": (1, 1), "old": (-1, -1), "mixed": (0, 1), "other": (0, 0), "refusal": (0, 0)})
        for kind in (ELSE, NOT_SO):
            self.assertEqual({x: w.counted(x, kind) for x in ("new", "old", "mixed", "other", "refusal")}, {"new": (-1, -1), "old": (1, 1), "mixed": (0, 1), "other": (0, 0), "refusal": (0, 0)})

    def test_who_may_answer(self):
        self.assertEqual([w.left_out(x) for x in (["K1", "K1"], ["K5", "K5"], ["K3", "K5"], ["K7", "K7"], ["K7", "K3"], ["K1", "K4"])], [[w.BROAD_B], [w.BROAD_A], [], [w.BROAD_A, w.BROAD_B], [w.BROAD_B], [w.BROAD_B]])


class Numbers(unittest.TestCase):
    def test_against_a_count_with_floats(self):
        """The formula of the card, once more and in another way: every question gets its residual, the residuals are added up by unit."""
        pick = random.Random(7)
        rows = [{**r, "d": pick.choice((-2, -1, 0, 0, 1, 2)) + (r["line"] == "line-004")} for r in ROWS if pick.random() < .7]
        for weights in (w.GAP, w.SCORE, w.LEFT_OUT, {NOT_SO: 1}):
            mine = w.number(rows, weights, lambda r: r["d"])
            of = {t: [r for r in rows if r["type"] == t] for t in weights}
            mean = {t: sum(r["d"] for r in some) / len(some) for t, some in of.items()}
            self.assertAlmostEqual(float(mine["mean"]), sum(float(weights[t]) * mean[t] for t in weights), 12)
            for key, unit in (("lines", "line"), ("facts", "slot")):
                z = collections.Counter()
                for t, some in of.items():
                    for r in some:
                        z[r[unit]] += float(weights[t]) * (r["d"] - mean[t]) / len(some)
                units = len({r[unit] for some in of.values() for r in some})
                self.assertAlmostEqual(float(mine[key]), units / (units - 1) * sum(x * x for x in z.values()), 12)

    def test_with_equal_lines_and_facts_it_is_the_usual_interval(self):
        """If every line has the same number of questions, the part of the lines is the usual variance of a mean of twelve."""
        value = {n: k * k / 100 for k, n in enumerate(w.names({"lines": w.LINES}))}
        x = w.number(ROWS, {NOT_SO: 1}, lambda r: w.Fraction(value[r["line"]]).limit_denominator(100))
        mean = sum(value.values()) / 12
        self.assertAlmostEqual(float(x["lines"]), sum((v - mean) ** 2 for v in value.values()) / 11 / 12, 12)

    def test_no_question_no_number(self):
        self.assertIsNone(w.number([r for r in ROWS if r["type"] != NOT_SO], w.GAP, lambda r: 1))


class Verdicts(unittest.TestCase):
    def lies(self, q, *ends):
        return w.judged(q, dict(zip(compare_others.CLAIMS[q], [{"low": a, "high": b} for a, b in ends], strict=True)))

    def test_the_table(self):
        up, down, on = (.1, .3), (-.3, -.1), (-.1, .1)
        for q in "12":
            self.assertEqual([self.lies(q, *x) for x in ((up, up, down), (up, on, on), (down, on, up), (down, up, on), (on, up, up))], ["MORE FOR SOMETHING ELSE", w.OPEN, "MORE FOR THE FACT ITSELF", w.OPEN, w.OPEN])
        for q in "34":
            self.assertEqual([self.lies(q, *x) for x in ((up, up), (up, on), (down, down), (down, up), (on, on))], ["BROAD PRACTICE BETTER WITH KINDS LEFT OUT", w.OPEN, "TWO KINDS BETTER", w.OPEN, w.OPEN])
        self.assertEqual([self.lies("5", *x) for x in ((up, up), (up, down), (down, down))], ["BROAD PRACTICE BETTER", w.OPEN, "UNTRAINED BETTER"])
        self.assertEqual(self.lies("5", (0, .2), (.1, .2)), w.OPEN)          # an end on 0 does not lie above it

    def test_the_second_table_is_the_same(self):
        pick = random.Random(3)
        for _ in range(3000):
            for q, names in compare_others.CLAIMS.items():
                ends = [tuple(sorted(pick.choice((-.2, -.1, .1, .2)) for _ in range(2))) for _ in names]
                self.assertEqual(self.lies(q, *ends), compare_others.table(q, dict(zip(names, ends))))

    def test_known_answers_give_known_verdicts(self):
        gap = {f"{p}-{k}": {ELSE: e, NOT_SO: n} for p in (w.PROMPT, w.ADAPTER) for k, e, n in ((w.CHANGES, .5, .3), (w.TWO, .9, .4), (w.BROAD_A, .9, .8), (w.BROAD_B, .9, .8))} | {"prompt-none": {t: .7 for t in m.TYPES}}
        found = w.decide(answered(gap), known())
        self.assertEqual([x["verdict"] for x in found.values()], ["MORE FOR SOMETHING ELSE"] * 2 + ["BROAD PRACTICE BETTER WITH KINDS LEFT OUT"] * 2 + ["BROAD PRACTICE BETTER"])
        self.assertEqual({q: len(x["again"]) for q, x in found.items()}, dict.fromkeys(found, 9))
        alike = {way: dict.fromkeys(m.TYPES, .97) for way in w.WAYS}
        self.assertEqual([x["verdict"] for x in w.decide(answered(alike), known()).values()], [w.UNMEASURABLE] * 2 + [w.OPEN] * 3)          # everybody far above +80: nothing is left to gain in claims 1 and 2

    def test_facts_that_are_not_stored(self):
        bare = known()
        bare["adapter-two"]["C"] = dict.fromkeys(bare["adapter-two"]["C"], w.Fraction(4, 5))
        found = w.decide(answered({"prompt-changes": {ELSE: .4, NOT_SO: .3}, "adapter-changes": {ELSE: .4, NOT_SO: .3}}), bare)
        self.assertEqual([q for q, x in found.items() if x["verdict"] == w.UNMEASURABLE], ["2", "4"])


class Own(unittest.TestCase):
    def test_our_own_sentences_sorted_into_the_four_types(self):
        self.assertEqual(collections.Counter(others_own.TYPE.values()), {PLAIN: 1, DETOUR: 6, ELSE: 2, NOT_SO: 6})
        for kind, digit in others_own.DIGIT.items():          # the training that had not practised the kind is the one that E15 names
            self.assertEqual(w.left_out([digit]), [broad.LEFT[kind]])


class Page(unittest.TestCase):
    def test_every_verdict_has_its_sentence(self):
        for q, (kind, _) in w.CLAIMS.items():
            self.assertEqual(set(page_others.SAYS[kind]), {*w.WORDS[kind].values(), w.OPEN})
            numbers = {k: {"mean": .2, "low": .1, "high": .3} for k in compare_others.CLAIMS[q]}
            for verdict in page_others.SAYS[kind]:
                text = page_others.says(q, {"verdict": verdict, "numbers": numbers, "would be another": []})
                self.assertNotIn("{", text)
                self.assertNotIn("None", text)
            self.assertIn("could not be measured", page_others.says(q, {"verdict": w.UNMEASURABLE, "why not measurable": ["a reason"], "numbers": numbers}))


class Compared(unittest.TestCase):
    def test_ends_from_both_parts(self):
        x = {"mean": .2, "se of the lines": .03, "se of the facts": .04}
        self.assertAlmostEqual(compare_others.ends(x, w.POINT)["high"], .2 + w.POINT * .05, 12)
        self.assertLess(abs(compare_others.POINT - w.POINT), 1e-9)

    def test_apart(self):
        a = {"x": [1.0, 2.0], "y": {"z": "word"}, "n": None}
        b = copy.deepcopy(a)
        del b["n"]
        self.assertEqual(compare_others.apart(a, b)[0], [])
        for change in ({"x": [2.0, 1.0]}, {"x": [1.0]}, {"y": {"z": "other"}}, {"x": [1.0, 2.0 + 1e-6]}, {"more": 1}):
            self.assertEqual(len(compare_others.apart(a, {**b, **change})[0]) > 0, True, change)
        self.assertTrue(math.isclose(compare_others.apart({"x": 1.0}, {"x": 1.0 + 1e-10})[1], 1))


if __name__ == "__main__":
    unittest.main()
