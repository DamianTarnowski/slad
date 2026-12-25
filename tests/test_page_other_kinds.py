"""The page and the picture of E24 on invented answers: every verdict has its sentence, the page follows the kinds and the sizes that are there, and a wrong or missing file stops the program.

    python -m unittest tests.test_page_other_kinds
"""
import contextlib
import copy
import functools
import io
import itertools
import json
import pathlib
import random
import re
import subprocess
import sys
import tempfile
import unittest
import xml.dom.minidom
from unittest import mock

from slad import natural, other_kinds as o, page_other_kinds as page
from slad.other_kinds import MIX, NEAR, SAY, STORED, UNTRAINED, USE

AUDIT, REMARKS, CHOICE = "95 of 96 answers judged alike.\n", "Nothing differs from the card.\n", "| Kind | Wording |\n|---|---|\n| two | one |\n"
GOOD = {NEAR: .3, USE: .5, SAY: .8, MIX: .2, UNTRAINED: .1}
FOUR = ("two", "loud", "json", "tag")


@functools.cache
def lines():
    """Two built lines. All twelve lines of the study below use one of the two."""
    with tempfile.TemporaryDirectory() as root:
        folder = pathlib.Path(root)
        subprocess.run([sys.executable, "-X", "utf8", "-m", "slad.build", root, "1", "2"], check=True, capture_output=True)
        return [(natural.judge_of(folder, n), {g: o.facts_of(folder / n, g) for g in ("CD", "A")}) for n in ("line-001", "line-002")]


@functools.cache
def study(kinds=o.KINDS, *without):
    tests, said, judges = {}, {}, {}
    for s in (x for x in o.SIZES.values() if x not in without):
        for a, (lists, some) in o.ASKED.items():
            for n in o.names(some) if a not in o.AGAIN else ():
                judges[n], facts = lines()[int(n[-3:]) % 2]
                tests[s, a, n], said[s, a, n] = {}, {}
                for k in lists:
                    mine = facts["A" if k.endswith("-A") else "CD"]
                    some_, rng = o.asked(k, mine, dict.fromkeys(kinds, 0), said={f["slot"]: "Hm" for f in mine}), random.Random(f"{s}{a}{n}{k}")
                    text = lambda t: (f"{t['name']}: " if a == SAY and rng.random() < .7 else "") + o.best(t) if rng.random() < (GOOD[a] if k == STORED else .9) else "Hm"
                    tests[s, a, n][k], said[s, a, n][k] = some_, {t["id"]: {"id": t["id"], "tokens": 5, "text": text(t)} for t in some_}
    return {"card": "E24", "as published": {"3B, near": {"answers": 240, "same text": 240}}, "blind reading": {"answers": 96}, **o.result(tests, said, judges, kinds)}


def made(d, **files):
    """The page that main() writes, and the picture."""
    with tempfile.TemporaryDirectory() as root:
        folder = pathlib.Path(root)
        (folder / "audit").mkdir()
        for name, text in ({"other_kinds.json": json.dumps(d, default=float), "remarks.md": REMARKS, "audit/compared.md": AUDIT, "choice.md": CHOICE} | files).items():
            (folder / name).write_text(text, encoding="utf-8")
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with mock.patch.object(sys, "argv", ["page_other_kinds", root]), mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
            page.main()
        out.flush()
        return out.buffer.getvalue().decode("utf-8"), (folder / "other_kinds.svg").read_text(encoding="utf-8")


class Page(unittest.TestCase):
    def test_whole(self):
        d = study()
        text, svg = made(d)
        xml.dom.minidom.parseString(svg)
        self.assertEqual(list(d["verdicts"]), list(o.CLAIMS))
        for k, x in d["verdicts"].items():
            self.assertIn(f"- **{k}, {x['size']}, {x['first']} against {x['second']}, {page.WHAT[x['list']]}: {page.says(x['verdict'])}.**", text)
        self.assertNotRegex(text, r"\bnan\b|None|KeyError|<fun|lambda")
        self.assertEqual(text.count("Came out"), 2)

    def test_tables_have_equal_rows(self):
        for d in (study(), study(FOUR, "1.5B")):
            for block in re.findall(r"(?m)(?:^\|.*\|\n)+", made(d)[0]):
                self.assertEqual(len({len(re.findall(r"(?<!\\)\|", row)) for row in block.strip().split("\n")}), 1, block[:200])

    def test_four_kinds_and_one_size(self):
        text, svg = made(study(FOUR, "1.5B"))
        self.assertIn("**Without a result by the rule of the card: 1.5B.**", text)
        self.assertNotIn("1.5B: right answers", svg)
        self.assertIn("*two*, *loud*, *json* and *tag*", text)
        self.assertIn("yes / no / yes / no / yes / yes / no", text)

    def test_every_verdict_has_its_sentence(self):
        for q, some in (("1", (o.SAY_MORE, o.SAY_LESS, o.NO_DIFFERENCE)), ("2", (o.MORE_HALF, o.MORE_OFTEN, o.LESS_OFTEN, o.NO_DIFFERENCE)), ("3", tuple(itertools.product((o.FEWER, o.MORE, o.NO_DIRECTION), (o.NOT_TEN, o.LOST_TEN, o.NOT_SETTLED))))):
            self.assertEqual(len({page.means({"question": q, "verdict": v}) for v in some}), len(some))

    def test_what_is_wrong_or_missing_stops_it(self):
        for spoil in (lambda d: d["verdicts"]["1a"].update(verdict=o.SAY_LESS), lambda d: d["verdicts"]["2a"]["line by line"].__setitem__(0, [0., 1.]), lambda d: d["verdicts"].pop("3b"), lambda d: d["verdicts"]["1b"]["low told"].append(USE), lambda d: d["verdicts"]["1a"]["would be another"].append("without two"), lambda d: d.update(level=.95)):
            d = copy.deepcopy(study())
            spoil(d)
            with self.assertRaises(SystemExit):
                made(d)
        for name in ("remarks.md", "audit/compared.md", "other_kinds.json"):
            with self.assertRaises(SystemExit):
                made(study(), **{name: ""})


if __name__ == "__main__":
    unittest.main()
