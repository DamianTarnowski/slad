"""The page and the picture of E26, on the published numbers: they are those in results/E26, every verdict has its own sentence, and numbers that do not fit together or a missing file stop the program.

    python -m unittest tests.test_page_match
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

from slad import match_picture, page_match as page, match as m

HERE = pathlib.Path(__file__).resolve().parent.parent / "results" / "E26"
NEEDED = ("match.json", "remarks.md", "audit/compared.md")


@functools.cache
def published():
    return json.loads((HERE / "match.json").read_text(encoding="utf-8"))


def made(d=None, **files):
    """The page that main() writes, and the picture."""
    with tempfile.TemporaryDirectory() as root:
        folder = pathlib.Path(root)
        (folder / "audit").mkdir()
        for name in NEEDED:
            (folder / name).write_text(files.get(name, json.dumps(d) if d and name == "match.json" else (HERE / name).read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with mock.patch.object(sys, "argv", ["page_match", root]), mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
            page.main()
            sys.argv[0] = "match_picture"
            match_picture.main()
        out.flush()
        return out.buffer.getvalue().decode("utf-8").replace("\r\n", "\n"), (folder / "match.svg").read_text(encoding="utf-8")


class Page(unittest.TestCase):
    def test_it_is_the_published_page(self):
        text, svg = made()
        self.assertEqual(text, (HERE / "README.md").read_text(encoding="utf-8"))
        self.assertEqual(svg, (HERE / "match.svg").read_text(encoding="utf-8"))
        xml.dom.minidom.parseString(svg)
        self.assertNotRegex(text, r"\bnan\b|\bNone\b(?! in the rules)|KeyError|<fun|lambda")

    def test_tables_have_equal_rows(self):
        for block in re.findall(r"(?m)(?:^\|.*\|\n)+", made()[0]):
            self.assertEqual(len({len(re.findall(r"(?<!\\)\|", row)) for row in block.strip().split("\n")}), 1, block[:200])

    def test_every_verdict_has_its_sentence(self):
        d = published()
        for x in d["verdicts"].values():
            some = [([a, b], "") for a, b in itertools.product((m.FEWER, m.MORE, m.NO_DIRECTION), (m.NOT_TEN, m.LOST_TEN, m.NOT_SETTLED))] if x["number"] == m.J else [(v, y) for v in (m.MORE_HALF, m.MORE_OFTEN, m.LESS_OFTEN, m.NO_DIFFERENCE) for y in (["", m.BOTH_HALVES, m.NEITHER_HALF, *(f"{m.ONE_HALF}: {h}" for h in ("own", "other"))] if "halves" in x and v in (m.MORE_HALF, m.MORE_OFTEN) else [""])]
            self.assertEqual(len({page.means({**x, "verdict": v, "addition": y}) for v, y in some}), len(some))

    def test_what_is_wrong_or_missing_stops_it(self):
        def other_verdict(d):
            d["verdicts"]["3a"]["verdict"] = m.LESS_OFTEN
        for spoil in (other_verdict, lambda d: d["verdicts"].pop("4b"), lambda d: d.update(level=.95)):
            d = copy.deepcopy(published())
            spoil(d)
            with self.assertRaises(SystemExit):
                made(d)
        for name in NEEDED:
            with self.assertRaises((SystemExit, json.JSONDecodeError)):
                made(**{name: ""})


if __name__ == "__main__":
    unittest.main()
