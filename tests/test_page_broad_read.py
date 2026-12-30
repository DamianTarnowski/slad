"""The page and the picture of E39 on invented numbers. python -m unittest tests.test_page_broad_read"""
import contextlib
import copy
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
study = lambda **some: json.loads(json.dumps(test_broad_read.BroadRead.study(**some)))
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
            for words, x in (("were right more often", 1), ("were right less often", -1), ("showed no difference", 0)):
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
        self.assertIn("In question 3 the two counts lie on opposite sides of 0.", top(study(lenient=(.6, 0))))
        self.assertIn("In question 3 only the first count shows a difference", top(study(lenient=(.35, 0))))
        self.assertNotIn("count shows", top(study()))

    def test_what_stands_beside_the_sentence(self):
        d = study(known=.03)
        self.assertIn(f"**{b.UNDECIDED}.**", top(d))
        self.assertIn("names of C by changes only", top(d))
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
        for heading in ("Kind by kind, the sentences of E12", "Kind by kind, the new sentences", "The twelve new pairs", "Beside the verdicts", "What the practice costs elsewhere", "Also reported, without a verdict", "Predicted", "Not to be written", "Remarks by the lead", "Blind reading", "Files"):
            self.assertEqual(said.count(f"\n## {heading}\n"), 1, heading)
        for two in b.FRESH.values():
            for _, no in two:
                self.assertIn('| "' + no.replace("{np}", "my dentist").replace("{v}", "X") + '" |', said)
        self.assertNotRegex(said, r"\bNone\b|\bnan\b|\{|\}")
        self.assertNotIn("Remarks by the lead", text(study()))
        self.assertTrue(all((page.sizes.ROOT / "results" / "E39" / x).resolve().exists() for x in re.findall(r"\]\((?!https?:)([^)#]*)\)", said) if x != "kinds.svg"))

    def test_nothing_that_does_not_follow(self):
        d = study()
        page.check(d)
        for spoil in (lambda x: x["verdicts"]["2"].update(mean=x["verdicts"]["2"]["mean"] + 1e-6), lambda x: x.update({"in words": b.UNDECIDED}), lambda x: x["verdicts"]["1"]["blocks of four lines"]["means"].__setitem__(0, .5), lambda x: x["sets, 95%"].popitem(), lambda x: x["line by line"].pop(b.DENIAL),
                      lambda x: x["line by line"][b.NARROW]["line-003"].update(trios=.1), lambda x: x["differences, 95%"].pop(f"new, six kinds, left out, {page.BOTH_FIND} - {b.BARE}"), lambda x: x["line by line"][b.BARE].pop("line-012")):
            spoil(other := copy.deepcopy(d))
            with self.assertRaises(SystemExit):
                page.check(other)

    def test_the_program(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(sys, "argv", ["page", tmp]):
            folder, out = pathlib.Path(tmp), io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
            with self.assertRaises(SystemExit):
                page.main()
            (folder / "broad_read.json").write_text(json.dumps(study()), encoding="utf-8")
            with mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
                page.main()
                out.flush()
            self.assertTrue(out.buffer.getvalue().decode("utf-8").startswith("# E39: what came out\n"))
            picture = xml.dom.minidom.parse(str(folder / "kinds.svg"))
            self.assertEqual(len(picture.getElementsByTagName("circle")), 12 * (7 + 7 + 6))


if __name__ == "__main__":
    unittest.main()
