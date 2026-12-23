"""The page of E06 on invented studies: its own words stand where the card differs from E05, and nothing of the page of E05 is left there."""
import contextlib
import io
import json
import pathlib
import re
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import test_sizes as made_up  # noqa: E402
from slad import one_question, page_one_question, page_sizes, sizes  # noqa: E402
from slad.between import between  # noqa: E402

CHECKS = ("turn", "note", "w1", "w2", "in logits", "clean pairs")


def pages(change=lambda made: None):
    """Five sizes that lose less the larger they are, with the same ratio of the signals."""
    first = sizes.e01()
    made = {s: made_up.study(a=.9, s=.5 + .05 * x, r=made_up.shaken(s, .8)) for s, x in made_up.X.items()}
    for v in made.values():
        v["decision"]["checks"] = dict.fromkeys(CHECKS, .8)
    change(made)
    e05 = sizes.compare({s: v for s, v in made.items() if s != "14B"}) | {page_one_question.AGAIN: between(made["1.5B"]["decision"], made["3B"]["decision"], made_up.NAMES)}
    found = one_question.compare(made, {s: {n: 40 - x for n in made_up.NAMES} for s, x in made_up.X.items()}) | {"studies": made}
    cards = {s: {**{k: first[k] for k in ("lines", "wordings")}, "settings": {**first["settings"], "lr": 3e-5}} for s in made}
    return found, e05, "\n\n".join(page_one_question.page(json.loads(json.dumps(found)), cards, e05, "No deviation from the card.", "99 of 100 answers sorted alike"))


class Page(unittest.TestCase):
    def test_all_sizes_count(self):
        found, e05, text = pages()
        self.assertTrue(page_one_question.whole(found) and page_one_question.whole(e05))
        for k in ("gap", "ratio"):
            self.assertIn(f"?** With one question: {found[k]['sentence'].removeprefix('with one question: ')}. ", text)
        self.assertEqual(text.count("With one question: "), 4)                               # twice on top and twice beside E05
        for part in ("# E06: what came out", "The four intervals here and in E05 hold together with at least 90%", "| 14B | 3e-5 |", "| gap, 14B | 22 | 49 | 42 |", "for comparison, from all eight prompts: gap",
                     "100 random answers of the 14B model", "99 of 100 answers sorted alike", "## Beside E05", "`one-question.json`", "They were made for the card of E05"):
            self.assertEqual(text.count(part), 1, part)
        for part in ("# E05: what came out", "200 random", "Both intervals together", "`sizes.json`", "scores after the words", "only the question", "None", "nan", "{", "Left out before"):
            self.assertNotIn(part, text)
        self.assertEqual(text.count("| came out |"), 2)
        self.assertEqual(text.count("Nothing is promised for the verdicts of single sizes or for the other intervals of this page, taken together."), 1)
        self.assertLess(text.index("## Beside E05"), text.index("## Not to be concluded"))
        self.assertEqual(len(re.findall(r"^- that ", text, re.M)), len([x for x in page_one_question.NOT if x.startswith("that ")]))

    def test_a_size_that_does_not_count(self):
        def change(made):
            made["0.5B"] = made_up.study("NOT MEASURABLE: the answers do not begin with a name", a=.9, s=.5)
            made["0.5B"]["decision"]["checks"] = dict.fromkeys(CHECKS)
        found, e05, text = pages(change)
        self.assertFalse(page_one_question.whole(found))
        self.assertIn("?** With one question: exploratory, without the model of 0.5 billion: ", text)
        self.assertIn("In this case the card does not promise its 90% for the four intervals here and in E05 together", text)
        self.assertNotIn("Both intervals together", text)
        self.assertEqual(text.count("| came out: the sentence above is not about all registered sizes |"), 1)

    def test_the_figure(self):
        found, _, _ = pages()
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            page_sizes.figure(found, found["studies"], pathlib.Path(tmp, "x.svg"))
            self.assertIn("never asked (A)", pathlib.Path(tmp, "x.svg").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
