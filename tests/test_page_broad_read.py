"""The page and the picture of E39 on invented numbers. python -m unittest tests.test_page_broad_read"""
import contextlib
import copy
import functools
import io
import json
import pathlib
import re
import sys
import tempfile
import unittest
import xml.dom.minidom
from unittest import mock

from slad import broad_read as b, page_broad_read as page
from tests import test_broad_read

CARD = page.CARD.read_text(encoding="utf-8")
made = functools.cache(lambda some: json.dumps(test_broad_read.BroadRead.study(**dict(some))))          # every invented study is counted once
study = lambda **some: json.loads(made(tuple((k, tuple(v.items()) if isinstance(v, dict) else v) for k, v in some.items())))
text = lambda d, audit="", remarks="": "\n\n".join(page.page(d, remarks, audit, CARD))
top = lambda d, audit="": page.direction(d, audit)


class Page(unittest.TestCase):
    def test_every_sentence_at_the_top(self):
        """The table of the card: what stands in bold is there word for word, and the sets that it means are named."""
        level = {1: .7, 0: .5, -1: .3}
        for (one, two), first in {**b.FIRST, **{k[::-1]: v for k, v in b.FIRST.items()}}.items():
            d = study(left=((.5, .5), (.5, .5)), narrow=(1 - level[one], 1 - level[two]), bare=(1 - level[one], 1 - level[two]))
            said = top(d)
            self.assertIn(f"**{first}; {b.SECOND[tuple(sorted((one, two)))]}.**", said)
            self.assertIn(first, CARD)
            against = re.search(r"\*Against practice with two kinds of look-alikes,\*(.*?)\. \*Against", said)[1]
            for words, x in (("had a higher mean score", 1), ("had a lower mean score", -1), ("showed no difference", 0)):
                found = re.search(words + r" with ([^;]*)", against)
                self.assertEqual({s for s in page.SETS.values() if found and s in found[1]}, {s for s, w in zip(page.SETS.values(), (one, two)) if w == x})

    def test_the_other_verdicts(self):
        for q, values in {"5": ({}, {"changes": .95, "trios": .2}, {"changes": .8}), "6": ({}, {"denial": .1}, {"denial": .3}), "7": ({}, {"denial": .9}, {"denial": .7})}.items():
            for want, some in zip((1, -1, 0), values):
                d = study(**some)
                self.assertEqual(page.way(d, q), want)
                self.assertEqual([k for k, words in page.SAYS.items() if k[0] == q and words in top(d)], [(q, want)])
        for q, words in b.WORDS.items():
            row = next(r for r in page.main_table(study()).splitlines() if r.startswith(f"| {q}. "))
            self.assertIn(f"**{words[0]}**", row)

    def test_the_two_counts(self):
        self.assertIn("In question 3 there is no verdict, because the two counts do not agree: the first count favours the readers with five kinds and the second count favours the untrained model.", top(study(lenient=(.6, 0))))
        self.assertIn("In question 4 there is no verdict, because the two counts do not agree: the first count favours the readers with five kinds and the second count shows no difference.", top(study(lenient=(.35, 0))))
        self.assertNotIn("do not agree", top(study()))

    def test_what_the_verdicts_lean_on(self):
        said = top(study(left=((.3, .3), (.3, .3)), some={"denied": 1.2}))
        self.assertIn("Question 1, 12 of 12 lines on this side: without a denial the interval of the first count does not lie on this side of 0; without denial and out of date together it does not, either; the half with out of date, plan and wish by itself does not show it (95%)", said)
        self.assertNotIn("all numbers in the second table", re.search(r"Question 1, .*?\.", said)[0])
        every = top(study())
        self.assertIn("Question 1, 12 of 12 lines on this side: all numbers in the second table lie there, too.", every)
        self.assertNotIn("Question 7,", top(study(denial=.7)))              # no verdict, nothing to lean on
        d = study()
        d["verdicts"]["2"][b.ODDS].update(low=-.1)
        d["verdicts"]["2"]["blocks of four lines"]["means"][1] = -.01
        d["verdicts"]["2"]["blocks of four lines"]["low"] = -.3
        d["verdicts"]["2"]["line by line"]["line-005"] = -.02
        self.assertIn("Question 2, 11 of 12 lines on this side: 1 of the three blocks of four lines has its mean on the other side; the interval over the three blocks, wide because there are only three, holds 0; the log odds do not show it (95%).", top(d))

    def test_what_stands_beside_the_sentence(self):
        d = study(known=.03)
        self.assertIn(f"**{b.UNDECIDED}.**", top(d))
        self.assertIn("names of C by changes only", top(d))
        self.assertFalse([words for words in page.SAYS.values() if words in top(d)])
        self.assertNotIn("lean on", top(d))
        self.assertNotIn("leaked", top(d))
        self.assertIn("changes only, names of C: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11 and 12;", top(d))
        self.assertIn("In no line and no training", top(study()))
        self.assertNotIn("Fewer than 90%", top(study()))
        lost = study()
        lost["95%"][b.DENIAL]["recall"]["mean"] = .89
        self.assertIn("**Fewer than 90% of the plain facts were found in the list** by: denial only", top(lost))
        self.assertNotIn("blind reading", top(study(), "95 of 100 answers sorted alike by the lead and by the program."))
        self.assertIn("**In the blind reading 6 of 100 answers", top(study(), "94 of 100 answers sorted alike by the lead and by the program."))

    def test_the_sides_belong_to_the_differences(self):
        """In every row the first side minus the second is the difference, whichever training the kinds come from."""
        d = study(left=((.62, .71), (.55, .8)), narrow=(.2, .35), bare=(.3, .4), denial=.44, lenient=(.1, .02))
        rows = [r.split(" | ") for r in page.main_table(d).splitlines()[2:]]
        self.assertEqual(len(rows), 9)
        for r in rows:
            one, two, minus = (float(re.match(r"[+-]?[\d.]+", x)[0]) for x in r[1:4])
            self.assertAlmostEqual(one - two, minus, delta=.11, msg=r[0])

    def test_the_whole_page(self):
        said = text(study(), "100 of 100 answers sorted alike by the lead and by the program.", "A remark.")
        for heading in ("Kind by kind, the sentences of E12", "Kind by kind, the new sentences", "The twelve new pairs", "What the practice costs elsewhere", "Also reported, without a verdict", "Predicted", "Not to be written", "Remarks by the lead", "Blind reading", "Files"):
            self.assertEqual(said.count(f"\n## {heading}\n"), 1, heading)
        for two in b.FRESH.values():
            for _, no in two:
                self.assertIn('| "' + no.replace("{np}", "my dentist").replace("{v}", "X") + '" |', said)
        self.assertLess(said.index("### Beside the verdicts"), said.index("](kinds.svg)"))
        self.assertEqual(said.count("left out: some line has no such fact for some kind"), 2)
        self.assertIn("| she denies it |", said)
        self.assertNotRegex(said, r"\bNone\b|\bnan\b|\{|\}")
        self.assertNotIn("Remarks by the lead", text(study()))
        self.assertTrue(all((page.sizes.ROOT / "results" / "E39" / x).resolve().exists() for x in re.findall(r"\]\((?!https?:)([^)#]*)\)", said) if x != "kinds.svg"))

    def test_nothing_that_does_not_follow(self):
        d = study()
        page.check(d)
        for spoil in (lambda x: x["verdicts"]["2"].update(mean=x["verdicts"]["2"]["mean"] + 1e-6), lambda x: x.update({"in words": b.UNDECIDED}), lambda x: x["verdicts"]["1"]["blocks of four lines"]["means"].__setitem__(0, .5), lambda x: x["sets, 95%"].popitem(), lambda x: x["line by line"].pop(b.DENIAL),
                      lambda x: x["line by line"][b.NARROW]["line-003"].update(trios=.1), lambda x: x["differences, 95%"].pop(f"new, six kinds, left out, {page.BOTH_FIND} - {b.BARE}"), lambda x: x["line by line"][b.BARE].pop("line-012"),
                      lambda x: x.pop(page.FACTS), lambda x: x[page.FACTS]["line-004"].update(wish=25), lambda x: x[page.FACTS].update({n: dict.fromkeys(b.NEW, 20) for n in x[page.FACTS]})):
            spoil(other := copy.deepcopy(d))
            with self.assertRaises(SystemExit):
                page.check(other)

    def test_the_program(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(sys, "argv", ["page", tmp]):
            folder, out = pathlib.Path(tmp), io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
            with self.assertRaises(SystemExit):
                page.main()
            (folder / "broad_read.json").write_text(json.dumps(study(left=((-.7, .3), (-.7, .3)))), encoding="utf-8")
            (folder / "audit").mkdir()
            for words in ("", "12 of 12 answers sorted alike by the lead and by the program."):
                (folder / "audit" / "compared.md").write_text(words, encoding="utf-8")
                with self.assertRaises(SystemExit):
                    page.main()
            (folder / "audit" / "compared.md").write_text("99 of 100 answers sorted alike by the lead and by the program.", encoding="utf-8")
            with mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
                page.main()
                out.flush()
            self.assertTrue(out.buffer.getvalue().decode("utf-8").startswith("# E39: what came out\n"))
            picture = xml.dom.minidom.parse(str(folder / "kinds.svg"))
            self.assertEqual(len(picture.getElementsByTagName("circle")), 12 * (7 + 7 + 6))
            self.assertTrue(all(0 <= float(c.getAttribute("cx")) <= 960 for c in picture.getElementsByTagName("circle")))
            self.assertIn("-75%", (folder / "kinds.svg").read_text(encoding="utf-8").replace("\u2212", "-"))


if __name__ == "__main__":
    unittest.main()
