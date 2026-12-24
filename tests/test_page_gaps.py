"""The page and the picture of E20 on invented numbers for all three sizes: every verdict has its sentence, the numbers are those of the file, and a wrong or missing file stops the program.

    python -m unittest tests.test_page_gaps
"""
import contextlib
import copy
import functools
import io
import json
import pathlib
import random
import re
import sys
import tempfile
import unittest
import xml.dom.minidom
from fractions import Fraction as F
from unittest import mock

from slad import build, gaps, natural, page_gaps as page
from slad.gaps import GAPS, LEFT, MANY, UNTRAINED
from tests import test_page_later

AUDIT = "97 of 100 answers sorted alike by the lead and by the program."


@functools.cache
def lines():
    """Two built lines with their questions under every prompt. All twelve lines of the study below use one of the two."""
    with tempfile.TemporaryDirectory() as root:
        folder = pathlib.Path(root)
        for n in (1, 2):
            build.build(n, folder)
        return [(gaps.questions(folder / n), natural.judge_of(folder, n)) for n in ("line-001", "line-002")]


def said(way, n, tests, good):
    rng, out = random.Random(f"{way}{n}"), {}
    for t in tests:
        right = t.get("new") if t["test"] == "corr" else "I don't know." if t.get("group") in ("A", None) else t["old"]
        sure = way != UNTRAINED and t["prompt"] == gaps.OLD and t.get("group") == "C"
        text = right if sure or rng.random() < good else "Look in the notebook." if rng.random() < .3 else t.get("old") or "Hm"
        out[t["id"]] = {"text": text, "tokens": rng.choice([5, 5, 5, 64])}
    return out


@functools.cache
def study(*without):
    good = {UNTRAINED: .3, gaps.PLAIN: .5, MANY: .6, GAPS: .97, gaps.PHRASE: .7, gaps.MIX: .5, gaps.PROMPTS: .5}
    one = functools.cache(lambda w, n: gaps.numbers(*lines()[int(n[-3:]) % 2], said(w, n, lines()[int(n[-3:]) % 2][0], good[w])))
    some = [s for s in gaps.SIZES if s not in without]
    tables = {s: {w: {n: one(w, n) for n in gaps.names(w)} for w in gaps.WAYS[s]} for s in some}
    usual = {s: {w: {n: {**{k: F(1, 2) for k in gaps.USUAL}, **{f"{k}: says that it does not know": F(0) for k in ("reading", "general knowledge")}} for n in x} for w, x in ways.items()} for s, ways in tables.items()}
    trained = {s: {w: {n: {"B": 3456, "others": 17585} for n in x} for w, x in ways.items() if w != UNTRAINED} for s, ways in tables.items()}
    found = {"card": "E20", "as in E17": {p: {"answers": 576, "same names": 576} for p in gaps.SYSTEMS} if "1.5B" in some else None, "blind reading": {"answers": 100, "differ": 3, "examined": False}, **gaps.result(tables, usual, trained)}
    return json.loads(json.dumps(found, default=float, allow_nan=False))


class Page(unittest.TestCase):
    no_overlap = test_page_later.Command.no_overlap

    def run_it(self, d, leave_out=()):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "audit").mkdir()
            for file, text in (("gaps.json", json.dumps(d)), ("remarks.md", "None."), ("audit/compared.md", AUDIT)):
                if file not in leave_out:
                    (root / file).write_text(text, encoding="utf-8")
            out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
            with mock.patch.object(sys, "argv", ["page_gaps", str(root)]), mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
                try:
                    page.main()
                except SystemExit as stop:
                    self.assertEqual(out.buffer.getvalue(), b"", "nothing is written before the check")
                    return f"EXIT {stop.code}"
            out.flush()
            return out.buffer.getvalue().decode("utf-8"), (root / "gaps.svg").read_text(encoding="utf-8")

    def looks_right(self, d, dots):
        text, svg = self.run_it(d)
        for name, x in d["verdicts"].items():
            self.assertRegex(text, rf"- \*\*Claim {x['question']}, [^:]*{re.escape(x['size'])}[^:]*: {re.escape('; '.join(x['verdict']))}\.\*\* {re.escape(page.meaning(x['question'], x['verdict'])[0])}")
            self.assertRegex(text, rf"\| {re.escape(name)} \|.*\*\*{re.escape('; '.join(x['verdict']))}\*\*")
        for x in ("nan", "None%", "(None", "Fraction", "{", "}", "FORECASTS"):
            self.assertNotIn(x, text)
        for block in re.findall(r"(?:^\|.*\n)+", text, re.M):
            self.assertEqual(len({x.count("|") for x in block.splitlines()}), 1, block[:200])
        xml.dom.minidom.parseString(svg)
        self.assertEqual(svg.count("<circle"), dots)
        self.no_overlap(svg, "gaps")
        return text

    def test_the_page_and_the_picture(self):
        d = study()
        text = self.looks_right(d, 3 * 3 * (3 + 3 * 12))
        share = lambda s, w, k, p=LEFT: f"{100 * d['95%'][s][w][p][k]['mean']:.1f}"
        self.assertIn(f"| {' / '.join(share(s, GAPS, 'N') for s in gaps.SIZES)} |", text)
        self.assertRegex(text, r"\| recall of C under \*old\*, gaps \|.*\| 100\.0 / 100\.0 / 100\.0 \|")
        self.assertIn(f"*gaps* in 1.5B says \"I don't know.\" in {share('1.5B', GAPS, "I don't know, A")}%", text)
        self.assertRegex(text, r"\| claim 1, 7B \|.*\| MORE THAN HALF \|")
        self.assertIn("| *old* | 576 | 576 |", text)
        self.assertEqual(text.count("| 3,456 | 17,585 |"), 5 + 5 + 4)

    def test_a_size_without_a_result(self):
        for gone in ("7B", "1.5B"):
            text = self.looks_right(study(gone), 2 * 3 * (3 + 3 * 12))
            self.assertIn(f"**Claim 1, {gone}: NO RESULT.** This size has no result.", text)
            self.assertIn(f"without={gone}", text)

    def test_every_verdict_has_a_sentence(self):
        words = {gaps.MORE_HALF, gaps.MORE_OFTEN, gaps.LESS_OFTEN, gaps.NO_DIFFERENCE}
        self.assertEqual({q: set(x) for q, x in page.MEANS.items()}, {"1": words, "2": words, "4": words, "3": {gaps.FEWER, gaps.MORE, gaps.NO_DIRECTION, gaps.NOT_TEN, gaps.LOST_TEN, gaps.NOT_SETTLED}})
        self.assertEqual({k for x in study()["verdicts"].values() for k in x["computed again"] if not k.startswith("without ")}, set(page.NOTES))
        self.assertEqual(set(page.SAID), set(gaps.CLASSES))

    def test_notes(self):
        x = copy.deepcopy(study()["verdicts"]["3, 3B"])
        x["would be another"] = ["without free", gaps.RECALLED]
        x["computed again"]["without free"]["verdict"], x["computed again"][gaps.RECALLED]["verdict"] = [gaps.FEWER, gaps.NOT_SETTLED], [gaps.NO_INTERVAL]
        self.assertEqual(page.notes(x), ["not without the prompt *free*: then FEWER and SIZE NOT SETTLED", "among the facts that both kinds of adapters name without news it would be NO INTERVAL"])

    def test_missing_and_wrong_files(self):
        for file, want in (("gaps.json", "gaps.json is missing"), ("remarks.md", "remarks.md is missing"), ("audit/compared.md", "compared.md is missing")):
            self.assertIn(want, self.run_it(study(), (file,)))

        def changed(*path, to):
            d = x = copy.deepcopy(study())
            for k in path[:-1]:
                x = x[k]
            x[path[-1]] = to
            return d
        for path, to, want in ((("level",), .95, "another level"), (("verdicts", "1, 3B", "verdict"), ["LESS OFTEN"], "claim 1, 3B: LESS OFTEN does not follow"), (("verdicts", "2, 7B", "would be another"), ["only q1"], "claim 2, 7B"), (("verdicts", "4, 3B", "difference", "mean"), .9, "claim 4, 3B"),
                               (("verdicts", "3, 1.5B", "computed again", "without free", "verdict"), ["MORE"], "claim 3, 1.5B"), (("verdicts", "1, 1.5B", "line by line", "line-004", GAPS), .1, "claim 1, 1.5B"), (("95%", "3B", MANY, LEFT, "N", "mean"), .9, "3B, many, left out: N does not follow"), (("line by line", "3B", GAPS), {}, "3B, gaps: other lines")):
            self.assertRegex(self.run_it(changed(*path, to=to)), want)


if __name__ == "__main__":
    unittest.main()
