"""E45: the counting, the verdicts, the page and the comparison on invented numbers whose verdicts are known beforehand (constitution 3.8). No model answers anything here. python -m unittest tests.test_reader_3b"""
import json
import pathlib
import statistics
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from second import compare_reader_3b as compare  # noqa: E402
from slad import broad_read, build, build_cure, build_guard, build_written, page_reader_3b as show, reader_3b as s  # noqa: E402
from slad.kinds import NEW, OPEN, PRACTISED, TWINS  # noqa: E402

LINES, STORED = [f"line-{n:03d}" for n in s.e40.LINES], s.adapter()
UPS = "+-+-+-+-+-+-", "++--++--++--"          # six up and six down each
P, N, UP, DOWN, NO_GAIN, LITTLE = *s.WORDS["1"], *s.WORDS["2"], s.e40.NO_GAIN, s.e40.LITTLE
READER, BARE = (.97, .35), (.46, .35)          # P and U
# name -> reader, untrained, what the untrained model has more in the lenient count of U, the two verdicts
KNOWN = {"as in 1.5B": (READER, BARE, 0, P, OPEN), "both gain, the practised ones more": ((.97, .6), BARE, 0, P, UP), "the same gain": ((.76, .65), BARE, 0, OPEN, UP), "the new ones gain more": ((.6, .8), BARE, 0, N, UP), "the new ones fall": ((.97, .1), BARE, 0, P, DOWN),
         "a difference that comes from losses": ((.4, .05), (.46, .6), 0, NO_GAIN, DOWN), "nothing at all": (BARE, BARE, 0, OPEN, OPEN), "all fall, the practised ones more": ((.1, .3), (.6, .4), 0, NO_GAIN, DOWN),
         "higher in the strict count only": ((.97, .6), BARE, .25, P, OPEN), "lower in the lenient count only": (READER, BARE, .2, P, OPEN), "the two counts against each other": ((.97, .5), BARE, .4, P, OPEN), "a gap in the strict count only": ((.76, .35), BARE, -.3, OPEN, OPEN)}


def of(net, more=0.0):
    out = dict.fromkeys(broad_read.NUMBERS, 0.0) | {"net": net, "net, lenient": net + more, "right": net, "changed": 1.0, "kept": net, "fooled": 1 - net}
    return out | {"changed, not denied": 1.0, "fooled, not denied": 1 - net, s.e40.ODDS: 4 * net}


def tables(reader=READER, bare=BARE, more=0.0, later=True, **other):
    """way -> line -> numbers. other: numbers of the reader that are not the usual ones."""
    out = {}
    for i, (way, (practised, six)) in enumerate({s.READER: reader, s.BARE: bare}.items()):
        for k, line in enumerate(LINES):
            shift, x = .02 if UPS[i][k] == "+" else -.02, {"trios": .8 if way == s.READER else .16, **dict.fromkeys(("recall", "general knowledge", "reading", "far facts", "corrections accepted"), 1.0)}
            for kind in (*PRACTISED, *NEW, *TWINS):
                net = practised + shift if kind in PRACTISED else six - shift
                x |= {f"{t}, {kind}: {what}": v for t in ("E12", "new")[:1 + (later and kind in NEW)] for what, v in of(net, more if way == s.BARE and kind in NEW else 0).items()}
            if way == s.READER:
                x |= {"no list: recall, C": 0.0, "no list: recall, D": 0.0, "no list: general knowledge": .9, "no list: reading": .9} | ({"other prompts": .8} if later else {}) | {k.replace("_", " "): v for k, v in other.items() if "list" not in k} | {f"no list: recall, {k[-1]}": v for k, v in other.items() if "list" in k}
            out.setdefault(way, {})[line] = x
    return out


both = lambda found: tuple(v["verdict"] for v in found.values())
file = lambda *a, **k: json.loads(json.dumps(s.result(tables(*a, **k), STORED)))


class Verdicts(unittest.TestCase):
    def test_every_verdict_is_the_known_one(self):
        for name, (reader, bare, more, one, two) in KNOWN.items():
            with self.subTest(name):
                self.assertEqual(both(s.decide(tables(reader, bare, more))), (one, two))
        self.assertEqual({v for x in KNOWN.values() for v in x[3:]}, {P, N, UP, DOWN, OPEN, NO_GAIN})

    def test_both_counts_must_agree(self):
        v = s.decide(tables(*KNOWN["the two counts against each other"][:3]))["2"]
        self.assertGreater(v["low"], 0)
        self.assertLess(v["both names counted as right"]["high"], 0)
        x = tables((.97, .6), (.46, .35))
        for line in x[s.BARE].values():               # the gain in P is there in one count only, so rule 4 does not hold
            line.update({f"E12, {k}: net, lenient": .97 for k in PRACTISED} | {f"E12, {k}: net, lenient": 1.6 for k in NEW})
        self.assertEqual(s.decide(x)["1"]["verdict"], NO_GAIN)

    def test_the_limits(self):
        for change, verdict in (({"recall": .9}, P), ({"recall": .8999}, s.UNFOUND), ({"no_list_C": .02}, P), ({"no_list_C": .0201}, s.KNOWS), ({"no_list_D": .0201}, s.KNOWS)):
            with self.subTest(change):
                self.assertEqual(both(s.decide(tables(**change))), (verdict, OPEN if verdict == P else verdict))
        self.assertFalse(s.decide(tables(bare=(.46, .8)))["1"][LITTLE])
        self.assertTrue(s.decide(tables(bare=(.46, .8001)))["1"][LITTLE])
        self.assertTrue(s.decide(tables(bare=(.46, .7), more=.11))["1"][LITTLE])          # one of the two counts is enough

    def test_the_order_of_the_rules(self):
        lost = KNOWN["a difference that comes from losses"][:2]
        self.assertEqual(both(s.decide(tables(*lost, recall=.5))), (s.UNFOUND,) * 2)
        self.assertEqual(both(s.decide(tables(*lost, recall=.5, no_list_C=.5))), (s.KNOWS,) * 2)

    def test_an_end_on_0(self):
        gains = [.1 + (.02 if u == "+" else -.02) for u in UPS[0]]
        half = s.POINT * statistics.stdev(gains) / 12 ** .5
        for more, verdict in ((0, OPEN), (1e-6, UP), (-1e-6, OPEN)):
            x = tables()
            for g, n in zip(gains, LINES):
                for way, net in ((s.READER, g - .1 + half + more), (s.BARE, 0.0)):
                    x[way][n].update({f"E12, {k}: {what}": net for k in NEW for what in s.COUNTS})
            with self.subTest(more):
                found = s.decide(x)["2"]
                self.assertAlmostEqual(found["low"], more, places=12)
                self.assertEqual(found["verdict"], verdict)

    def test_numbers_by_hand(self):
        found = s.result(tables((.97, .6), BARE), STORED)
        one, two = found["verdicts"]["1"], found["verdicts"]["2"]
        self.assertAlmostEqual(one["mean"], (.97 - .46) - (.6 - .35))
        self.assertAlmostEqual(two["mean"], .6 - .35)
        self.assertAlmostEqual(two["high"] - two["mean"], 2.5930926825 * two["sd"] / 12 ** .5)
        self.assertAlmostEqual(found["differences, 95%"]["trios, written - untrained"]["mean"], .64)
        self.assertAlmostEqual(found["differences, 95%"]["trios, written - adapter"]["mean"], .8 - .87, places=3)
        self.assertAlmostEqual(found["95%"]["adapter"]["E12, six kinds"]["mean"], .3223, places=4)

    def test_eleven_lines_are_not_enough(self):
        with self.assertRaises(SystemExit):
            s.decide({way: dict(list(x.items())[:11]) for way, x in tables().items()})

    def test_without_the_later_lists(self):
        found = s.result(tables(later=False), STORED)
        self.assertEqual(both(found["verdicts"]), (P, OPEN))
        self.assertNotIn("new sentences", found["verdicts"]["1"])
        self.assertNotIn("other prompts, written - adapter", found["differences, 95%"])


class Asked(unittest.TestCase):
    card = show.CARD.read_text(encoding="utf-8")

    def test_the_card_names_the_same_things(self):
        for x in (str(s.POINT), "97.5%", "0.0002", "fewer than 90%", "more than 2%", "above 80%", "0.000000001", P, N, UP, DOWN, OPEN, NO_GAIN, LITTLE, s.UNFOUND, s.KNOWS, s.e40.ABSENT, "40 of the reader and 60 of the untrained model", "11 degrees of freedom"):
            self.assertIn(x, self.card)
        self.assertEqual((s.CLAIMS, s.LEVEL, s.RATE, s.STEPS, s.FOUND, s.KNOWN, s.ROOM, s.SAMPLE), (2, .975, 2e-4, 288, .9, .02, .8, {s.READER: 40, s.BARE: 60}))

    def test_the_article_says_what_the_card_fixed(self):
        table = {}
        for row in self.card.split("| Verdict | Sentence |")[1].split("\n\n")[0].splitlines()[2:]:
            verdicts, words = row.strip("| ").split(" | ")
            for v in verdicts[3:].replace(" or ", ", ").split(", "):
                table[verdicts[0], v] = words
        for v, words in show.ARTICLE.items():
            self.assertEqual(table["1", "NOT DECIDED" if v == s.KNOWS else v], words)
        for v in (UP, DOWN):
            self.assertEqual(table["2", v], show.ARTICLE_SIX[v])
        self.assertEqual(table["2", OPEN], show.ARTICLE_SIX[OPEN].replace("The interval of question 2", "The interval"))
        self.assertEqual(len(table), 10)         # and NOT ASKED, which has no page

    def test_the_questions(self):
        with tempfile.TemporaryDirectory() as folder:
            data = pathlib.Path(folder)
            build.build(1, data)
            for step in (build_cure, build_guard, build_written):
                step.make(data, 1)
            asked = {p: len(x) for p, x in s.questions(data / LINES[0]).items()}
            self.assertEqual(s.plan_of(data / LINES[0]), s.older()["plan"][LINES[0]])
        self.assertEqual(asked, {"usual": 708, "kinds": 936, "fresh": 1248, "systems": 672})
        self.assertIn(f"{12 * sum(asked[p] for lists in s.WAYS.values() for w in lists for p in s.LISTS[w]):,} answers", self.card)
        self.assertEqual(set(s.LONGEST), set(asked))


class Page(unittest.TestCase):
    text = staticmethod(lambda d: "\n\n".join(x for x in show.page(d, "", "100 of 100 answers sorted alike", "## What cannot be concluded\n\n- Nothing.\n") if x))

    def test_a_number_that_does_not_follow_stops_the_page(self):
        show.check(d := file())
        show.check(file(later=False))
        for path, value in ((("line by line", s.READER, "E12, denied: net", LINES[3]), .5), (("line by line", s.BARE, "trios", LINES[0]), .5), (("line by line", "adapter", "trios", LINES[0]), .5), (("verdicts", "2", "verdict"), UP), (("differences, 95%", "trios, written - adapter", "low"), 0.0), (("scores, line by line", "E12, six kinds, written: net", LINES[1]), .1)):
            x = broken = json.loads(json.dumps(d))
            for k in path[:-1]:
                x = x[k]
            x[path[-1]] = value
            with self.subTest(path), self.assertRaises(SystemExit):
                show.check(broken)
        del d["line by line"][s.BARE]["trios"][LINES[5]]
        with self.assertRaises(SystemExit):
            show.check(d)

    def test_the_sentences_follow_the_verdicts(self):
        for name, (reader, bare, more, one, two) in KNOWN.items():
            with self.subTest(name):
                d = file(reader, bare, more)
                text = self.text(d)
                start = lambda some, v: some[v].split("{points}")[0]
                split = {q: v["verdict"] == OPEN and s.e40.side(v) != s.e40.side(v[show.LENIENT]) for q, v in d["verdicts"].items()}
                for q, some, v in (("1", show.GAP, one), ("2", show.SIX, two)):
                    self.assertEqual([k for k in some if start(some, k) in text], [] if split[q] else [v])
                    self.assertEqual(show.SPLIT[q] in text, split[q])
                self.assertEqual({x for x in show.ARTICLE.values() if x in text}, {show.ARTICLE[one]})
                self.assertEqual([k for k, x in show.ARTICLE_SIX.items() if x in text], [two])

    def test_a_page_without_a_decision(self):
        for change, words in (({"recall": .8}, "found only 80.0% of the plain facts"), ({"no_list_D": .05}, "0.0% of the plain questions about group C and in 5.0% of those about group D")):
            text = self.text(file(**change))
            self.assertIn(words, text)
            self.assertIn("with the reason why it gave no answer", text)
            for some in (show.GAP, show.SIX, show.ARTICLE_SIX):
                self.assertFalse([x for x in some.values() if x.split("{points}")[0] in text])

    def test_lists_that_were_given_up(self):
        self.assertIn("Given up for all lines, by the clock:** the new sentences and the four other prompts.", self.text(file(later=False)))
        self.assertNotIn("Given up", self.text(file()))

    def test_1_5b_from_its_published_files(self):
        mean = {k: round(100 * statistics.mean(x.values()), 1) for k, x in show.smaller().items()}
        self.assertEqual((mean["gain in P"], mean["gain in U"], mean["gap"], mean["trios, reader"], mean["U, untrained"]), (52.0, -2.9, 54.9, 82.1, 35.5))

    def test_e39_stands_beside_as_soon_as_it_is_there(self):
        old = show.E39
        try:
            with tempfile.TemporaryDirectory() as folder:
                show.E39 = pathlib.Path(folder) / "broad_read.json"
                self.assertNotIn("(E39)", self.text(file()))
                show.E39.write_text(json.dumps({"sets, 95%": {f"new, six kinds, {w}: net": dict(mean=m, low=m - .01, high=m + .01) for w, m in (("untrained", .111), ("written", .222))}}), encoding="utf-8")
                text = self.text(file())
        finally:
            show.E39 = old
        self.assertIn("| the six other kinds, new sentences | 11.1 (10.1 to 12.1) | 22.2 (21.2 to 23.2) | 35.0 (", text)
        self.assertIn("on the reference machine (E39)", text)

    def test_a_blind_reading_with_differences_is_named(self):
        self.assertIn("In the blind reading 6 of 100", "\n".join(show.direction(file(), "94 of 100 answers sorted alike")))
        self.assertNotIn("In the blind reading", "\n".join(show.direction(file(), "95 of 100 answers sorted alike")))


class Compare(unittest.TestCase):
    def test_every_difference_is_found(self):
        d = file()
        theirs = {k: v for k, v in d.items() if k != "level"}
        for x in (d, theirs):          # the reader's own numbers have the name of E12 here, too
            for w in s.WAYS:
                x["95%"][w].setdefault("recall, E12", x["95%"][w]["recall"])
                x["line by line"][w].setdefault("recall, E12", x["line by line"][w]["recall"])
        self.assertEqual(compare.differences(d, theirs)[0], [])
        for path in (("verdicts", "1", "low"), ("verdicts", "2", "line by line", LINES[2]), ("differences, 95%", "trios, written - adapter", "mean"), ("95%", s.READER, "trios", "high"), ("line by line", s.BARE, "E12, wish: net", LINES[7]), ("scores, line by line", "E12, six kinds, untrained: net", LINES[0])):
            x = other = json.loads(json.dumps(theirs))
            for k in path[:-1]:
                x = x[k]
            x[path[-1]] += 1e-6
            with self.subTest(path):
                self.assertTrue(compare.differences(d, other)[0])
        same = json.loads(json.dumps(theirs))                      # the same mistake in both programs is found by the third count
        same["95%"][s.READER]["trios"]["low"] += .01
        self.assertTrue(compare.differences({**d, **same}, same)[0])


if __name__ == "__main__":
    unittest.main()
