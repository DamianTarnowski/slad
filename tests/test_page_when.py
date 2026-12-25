"""The page and the picture of E25, on the published numbers: they are those in results/E25, every verdict has its own sentence, and numbers that do not fit together or a missing file stop the program.

    python -m unittest tests.test_page_when
"""
import contextlib
import copy
import functools
import io
import itertools
import json
import pathlib
import re
import sys
import tempfile
import unittest
import xml.dom.minidom
from unittest import mock

from slad import page_when as page, when as w

HERE = pathlib.Path(__file__).resolve().parent.parent / "results" / "E25"
NEEDED = ("when.json", "remarks.md", "audit/compared.md")


@functools.cache
def published():
    return json.loads((HERE / "when.json").read_text(encoding="utf-8"))


def made(d=None, **files):
    """The page that main() writes, and the picture."""
    with tempfile.TemporaryDirectory() as root:
        folder = pathlib.Path(root)
        (folder / "audit").mkdir()
        for name in NEEDED:
            (folder / name).write_text(files.get(name, json.dumps(d) if d and name == "when.json" else (HERE / name).read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with mock.patch.object(sys, "argv", ["page_when", root]), mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
            page.main()
        out.flush()
        return out.buffer.getvalue().decode("utf-8").replace("\r\n", "\n"), (folder / "when.svg").read_text(encoding="utf-8")


class Page(unittest.TestCase):
    def test_it_is_the_published_page(self):
        text, svg = made()
        self.assertEqual(text, (HERE / "README.md").read_text(encoding="utf-8"))
        self.assertEqual(svg, (HERE / "when.svg").read_text(encoding="utf-8"))
        xml.dom.minidom.parseString(svg)
        self.assertNotRegex(text, r"\bnan\b|\bNone\b(?! in the rules)|KeyError|<fun|lambda")

    def test_tables_have_equal_rows(self):
        for block in re.findall(r"(?m)(?:^\|.*\|\n)+", made()[0]):
            self.assertEqual(len({len(re.findall(r"(?<!\\)\|", row)) for row in block.strip().split("\n")}), 1, block[:200])

    def test_every_verdict_has_its_sentence(self):
        d = published()
        for x in d["verdicts"].values():
            some = [[a, b] for a, b in itertools.product((w.FEWER, w.MORE, w.NO_DIRECTION), (w.NOT_TEN, w.LOST_TEN, w.NOT_SETTLED))] if isinstance(x["verdict"], (list, tuple)) else [w.MORE_HALF, w.MORE_OFTEN, w.LESS_OFTEN, w.NO_DIFFERENCE]
            self.assertEqual(len({page.means({**x, "verdict": v}) for v in some}), len(some))

    def test_what_is_wrong_or_missing_stops_it(self):
        def other_verdict(d):
            d["verdicts"]["3a"]["verdict"] = w.LESS_OFTEN
        for spoil in (other_verdict, lambda d: d["verdicts"].pop("5b"), lambda d: d.update(level=.95)):
            d = copy.deepcopy(published())
            spoil(d)
            with self.assertRaises(SystemExit):
                made(d)
        for name in NEEDED:
            with self.assertRaises((SystemExit, json.JSONDecodeError)):
                made(**{name: ""})


if __name__ == "__main__":
    unittest.main()
