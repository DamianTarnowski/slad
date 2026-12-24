"""The page and the picture of E19 on invented results: every verdict has its sentence, the numbers are those of the file, and a wrong or missing file stops the program.

    python -m unittest tests.test_page_orders
"""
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

from slad import orders, page_orders as page
from tests import test_orders, test_page_later

AUDIT = "The lead and the program say the same for 97 of 100 answers."
FOUND = {}


def setUpModule():
    test_orders.setUpModule()
    FOUND.update(json.loads(json.dumps(orders.evaluate(test_orders.DATA, test_orders.ANSWERS, test_orders.AUDIT), default=float, allow_nan=False)))


class Page(unittest.TestCase):
    no_overlap = test_page_later.Command.no_overlap

    def run_it(self, d=None, leave_out=()):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "audit").mkdir()
            for file, text in (("orders.json", json.dumps(d or FOUND)), ("remarks.md", "None."), ("audit/compared.md", AUDIT)):
                if file not in leave_out:
                    (root / file).write_text(text, encoding="utf-8")
            out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
            with mock.patch.object(sys, "argv", ["page_orders", str(root)]), mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
                try:
                    page.main()
                except SystemExit as stop:
                    self.assertEqual(out.buffer.getvalue(), b"", "nothing is written before the check")
                    return f"EXIT {stop.code}"
            out.flush()
            return out.buffer.getvalue().decode("utf-8"), (root / "orders.svg").read_text(encoding="utf-8")

    def test_the_page_and_the_picture(self):
        text, svg = self.run_it()
        for q, x in FOUND["verdicts"].items():
            self.assertIn(f"- **{q}, {x['size']}: {x['verdict']}.** {page.MEANS[q[0]][x['verdict']][0]}", text)
            self.assertRegex(text, rf"\| {q} .*\| {x['verdict']} \|")
        self.assertIn("**LESS OFTEN**<br>with every cut answer counted as one that follows, on both sides it would be NO DIFFERENCE SHOWN", text)
        self.assertIn("| 3B, away: untrained / one / many | 88 / 75 / 45 | 91 / 78 / 46 | 94 / 86 / 62 | 100 / 50 / 39 |", text)
        self.assertIn("| B, 1.5B, away, many | 12 | 12 | 32 | 50 |", text)
        for x in ("nan", "None%", "(None", "Fraction", "{", "}"):
            self.assertNotIn(x, text)
        for block in re.findall(r"(?:^\|.*\n)+", text, re.M):
            self.assertEqual(len({x.count("|") for x in block.splitlines()}), 1, block[:200])
        xml.dom.minidom.parseString(svg)
        self.assertEqual(svg.count("<circle"), 2 * 6 * 12)
        self.no_overlap(svg, "orders")

    def test_every_verdict_has_a_sentence(self):
        for q, (*_, words) in orders.QUESTIONS.items():
            self.assertEqual(set(page.MEANS[q[0]]), set(words.values()))
        self.assertEqual(set(page.NOTES), {k for x in orders.RECOUNTS.values() for k in x})

    def test_a_note_for_an_order(self):
        x = copy.deepcopy(FOUND["verdicts"]["1a"])
        x["would be another"] = ["without mark"]
        x["computed again"]["without mark"]["verdict"] = orders.OPEN
        self.assertEqual(page.notes(x), ["not without *mark*: then NO DIFFERENCE SHOWN"])

    def test_missing_and_wrong_files(self):
        for file, want in (("orders.json", "orders.json is missing"), ("remarks.md", "remarks.md is missing"), ("audit/compared.md", "compared.md is missing")):
            self.assertIn(want, self.run_it(leave_out=(file,)))

        def changed(*path, to):
            d = x = copy.deepcopy(FOUND)
            for k in path[:-1]:
                x = x[k]
            x[path[-1]] = to
            return d
        for path, to, want in ((("level",), .95, "another level"), (("verdicts", "1b", "verdict"), "LESS OFTEN", "claim 1b: LESS OFTEN does not follow"), (("verdicts", "2a", "would be another"), [], "claim 2a"), (("verdicts", "4b", "difference", "mean"), .2, "claim 4b"),
                               (("95%", "3B", "one", "home", "F", "mean"), .9, "3B, one, home: F does not follow"), (("line by line", "3B", "many", "away"), {}, "3B, many, away: other lines")):
            self.assertRegex(self.run_it(changed(*path, to=to)), want)


if __name__ == "__main__":
    unittest.main()
