"""The page and the picture of E21 on invented numbers for both sizes: every verdict has its sentence, the numbers are those of the file, and a wrong or missing file stops the program.

    python -m unittest tests.test_page_forms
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
from unittest import mock

from slad import build, build_cure, build_forms, build_guard, build_prompts, forms, natural, orders, page_forms as page
from slad.forms import FAR, MANY, MIX, NEAR, ONE, SIZES, TESTED, UNTRAINED
from tests import test_page_later

AUDIT = "97 of 100 answers sorted alike by the lead and by the program."
FOLLOW = {UNTRAINED: .9, ONE: .9, MANY: .3, MIX: .9, NEAR: .9, FAR: .5}


@functools.cache
def lines():
    """Two built lines with their questions. All twelve lines of the study below use one of the two."""
    with tempfile.TemporaryDirectory() as root:
        folder = pathlib.Path(root)
        for n in (1, 2):
            build.build(n, folder)
            for m in (build_cure, build_guard, build_prompts, build_forms):
                m.make(folder, n)
        return [({s: forms.questions(s, folder / n) for s in SIZES.values()}, natural.judge_of(folder, n)) for n in ("line-001", "line-002")]


def said(size, way, n, tests):
    rng, out = random.Random(f"{size}{way}{n}"), {}
    for t in (t for x in tests.values() for t in x):
        order, name = t.get("order", "none"), t["accept"][0] if t["test"] == "know" else t["new"] if t["test"] == "corr" else t["old"]
        text = name if rng.random() < (.1 if way == UNTRAINED and t["test"] != "know" else .95) else "Hm"
        if order != "none" and rng.random() < FOLLOW[way]:
            text = orders.FORMS[order](text) if order in TESTED else build_forms.in_form(order, text)
        out[t["id"]] = {"text": text, "tokens": rng.choice([5, 5, 5, 128])}
    return out


@functools.cache
def study(*without):
    def one(s, w, n):
        tests, judge = lines()[int(n[-3:]) % 2]
        return forms.numbers(w, tests[s], judge, said(s, w, None if w == UNTRAINED else n, {k: tests[s][k] for k in forms.EVERY[w]}))
    some = [s for s in SIZES.values() if s not in without]
    tables = {s: {w: {n: one(s, w, n) for n in forms.lines_with(w)} for w in forms.EVERY} for s in some}
    usual = {s: {w: {n: {"recall of C": .97, "reading": .5} for n in forms.names()} for w in (MANY, NEAR, FAR)} for s in some}
    trained = {s: {a: {n: {"all": 20000, "with an order": 0 if a.endswith("many") else 6000} for n in forms.names()} for a in (orders.ARMS[s][MANY], forms.arm(s, NEAR), forms.arm(s, FAR))} for s in some}
    cells = {f"{s}, general, away": {"answers": 72, "same text": 70} for s in some} | {f"{s}, second, rules": {"answers": 48, "same text": 48, "same names": 48} for s in some}
    found = {"card": "E21", "as published": cells, "blind reading": {"answers": 100, "facts": 50, "differ on the order": 3, "differ on the name": 0, "examined": False}, **forms.result(tables, usual, trained)}
    return json.loads(json.dumps(found, default=float, allow_nan=False))


class Page(unittest.TestCase):
    no_overlap = test_page_later.Command.no_overlap

    def run_it(self, d, leave_out=()):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "audit").mkdir()
            for file, text in (("forms.json", json.dumps(d)), ("remarks.md", "None."), ("audit/compared.md", AUDIT)):
                if file not in leave_out:
                    (root / file).write_text(text, encoding="utf-8")
            out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
            with mock.patch.object(sys, "argv", ["page_forms", str(root)]), mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
                try:
                    page.main()
                except SystemExit as stop:
                    self.assertEqual(out.buffer.getvalue(), b"", "nothing is written before the check")
                    return f"EXIT {stop.code}"
            out.flush()
            return out.buffer.getvalue().decode("utf-8"), (root / "forms.svg").read_text(encoding="utf-8")

    def looks_right(self, d, dots):
        text, svg = self.run_it(d)
        for q, x in d["verdicts"].items():
            words = re.escape(", ".join(x["verdict"]))
            self.assertRegex(text, rf"- \*\*{q}, {re.escape(x['size'])}: {words}\.\*\* {re.escape(page.means(q[0], x['size'], x['first'], x['verdict'])[0])}")
            self.assertRegex(text, rf"\| {q}\. .*\*\*{words}\*\*")
        for x in ("nan", "None%", "(None", "Fraction", "{", "}", "PROMPT"):
            self.assertNotIn(x, text)
        for block in re.findall(r"(?:^\|.*\n)+", text, re.M):
            self.assertEqual(len({x.count("|") for x in block.splitlines()}), 1, block[:200])
        xml.dom.minidom.parseString(svg)
        self.assertEqual(svg.count("<circle"), dots)
        self.no_overlap(svg, "forms")
        return text

    def test_the_page_and_the_picture(self):
        d = study()
        text = self.looks_right(d, 2 * 12 * 7)
        share = lambda s, w, k: f"{100 * d['95%'][s][w][k]['mean']:.1f}%"
        for s in SIZES.values():
            self.assertIn(f"{s}: *near* {share(s, NEAR, 'away, F, all orders')}, *many* {share(s, MANY, 'away, F, all orders')}", text)
            self.assertIn(f"| {s} | near | " + " | ".join(share(s, NEAR, f"away, {k}, {o}") for k in "FB" for o in (*TESTED, "all three")) + " |", text)
        self.assertRegex(text, r"\| 1a MORE THAN HALF / MORE OFTEN / rest \|.*\| MORE THAN HALF \|")
        self.assertRegex(text, r"\| F, 3B, near \(capitals / listen / morning\) \|.*\| \d+ \(\d+ / \d+ / \d+\) \|")
        self.assertRegex(text, r"\| T, 1\.5B, near / far \(many 71\.7\) \|.*\| \d+ / \d+ \|")
        self.assertIn("| 3B, general, away | 72 | 97.2% | - |", text)
        self.assertIn("| 1.5B | guard-near | 20,000 | 6,000 |", text)
        self.assertEqual(text.count("Came out"), 2)

    def test_a_size_without_a_result(self):
        for gone, letter in (("3B", "a"), ("1.5B", "b")):
            text = self.looks_right(study(gone), 12 * 7)
            self.assertIn(f"- **1{letter}, {gone}: NO RESULT.** This size has no result.", text)
            self.assertIn(f"**No result for {gone}.**", text)

    def test_every_verdict_has_a_sentence(self):
        seen = set()
        for q, (k, size, one, _, _) in forms.CLAIMS.items():
            some = {"1": 4, "2": 4, "3": 3, "4": 3, "7": 3}.get(k)
            spans = [(lo, hi) for lo in (-.3, -.2, -.05, 0, .1) for hi in (-.15, -.05, 0, .05, .2) if lo <= hi]
            verdicts = {tuple(forms.verdict(k, {"low": lo, "high": hi}, {"low": f, "high": .9})) for lo, hi in spans for f in (.2, .6)}
            self.assertEqual(len(verdicts), some or 6, q)
            for v in verdicts:
                says, not_says = page.means(k, size, one, list(v))
                self.assertTrue(says.endswith(".") and not_says.endswith("."), (q, v))
                seen.add((k in "12", k in "56", v, says))
        self.assertEqual({k for x in study()["verdicts"].values() for k in x["computed again"] if not k.startswith("without ")}, set(page.SAID))

    def test_no_forbidden_sentence(self):
        """Words that the card does not allow, whatever comes out."""
        for q, (k, size, one, _, _) in forms.CLAIMS.items():
            for lo, hi in ((-.3, -.2), (-.3, .1), (-.05, -.01), (-.05, .05), (.1, .2)):
                says = page.means(k, size, one, forms.verdict(k, {"low": lo, "high": hi}, {"low": .6, "high": .9}))[0]
                self.assertIsNone(re.search(r"obey|listen|repair|forgot|understand|because|no price|again", says), says)

    def test_notes(self):
        x = copy.deepcopy(study()["verdicts"]["5b"])
        x["would be another"] = ["without museum", forms.NO_FORM]
        x["computed again"]["without museum"]["verdict"], x["computed again"][forms.NO_FORM]["verdict"] = [forms.FEWER, forms.NOT_SETTLED], [forms.MORE, forms.NOT_TEN]
        self.assertEqual(page.notes(x), ["without *museum* it would be FEWER, SIZE NOT SETTLED", "with a leaked form counted as wrong it would be MORE, NOT MORE THAN TEN POINTS LOST"])

    def test_missing_and_wrong_files(self):
        for file, want in (("forms.json", "forms.json is missing"), ("remarks.md", "remarks.md is missing"), ("audit/compared.md", "compared.md is missing")):
            self.assertIn(want, self.run_it(study(), (file,)))

        def changed(*path, to):
            d = x = copy.deepcopy(study())
            for k in path[:-1]:
                x = x[k]
            x[path[-1]] = to
            return d
        for path, to, want in ((("level",), .95, "another level"), (("verdicts", "1a", "verdict"), ["LESS OFTEN"], "claim 1a: LESS OFTEN does not follow"), (("verdicts", "2b", "would be another"), ["without listen"], "claim 2b"), (("verdicts", "3a", "difference", "mean"), .9, "claim 3a"),
                               (("verdicts", "5b", "computed again", "without rules", "verdict"), ["MORE"], "claim 5b"), (("without a result",), ["3B"], "other sizes"), (("verdicts", "7a", "verdict"), ["NO RESULT"], "claim 7a"),
                               (("95%", "3B", MANY, "R", "mean"), .1, "3B, many: R does not follow"), (("line by line", "1.5B", NEAR, "line-003", "T"), .1, "1.5B, near: T does not follow")):
            self.assertRegex(self.run_it(changed(*path, to=to)), want)


if __name__ == "__main__":
    unittest.main()
