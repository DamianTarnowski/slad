"""The page and the picture of E23 on invented answers: every verdict has its sentence, the page follows the number of new kinds and the sizes that are there, and a wrong or missing file stops the program.

    python -m unittest tests.test_page_practised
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

from slad import natural, page_practised as page, prompts, tasks, uses
from slad.tasks import MIX, NEAR, NEW, SECOND, UNTRAINED

AUDIT, REMARKS, CHOICE = "95 of 96 answers judged alike.\n", "Nothing differs from the card.\n", "| Kind | Wording |\n|---|---|\n| both | one |\n"
GOOD = {NEAR: .3, "given": .4, "use": .6, "say": .9, MIX: .3, UNTRAINED: .5}


@functools.cache
def lines():
    """Two built lines. All twelve lines of the study below use one of the two."""
    with tempfile.TemporaryDirectory() as root:
        folder = pathlib.Path(root)
        for step in tasks.BUILT:
            subprocess.run([sys.executable, "-X", "utf8", "-m", f"slad.{step}", root, "1", "2"], check=True, capture_output=True)
        return [(natural.judge_of(folder, n), {len(k): tasks.questions(folder / n, k) for k in ({"both": 0}, dict.fromkeys(tasks.N_KINDS, 0))}, {s: prompts.second_list(s, folder / n) for s in tasks.SIZES.values()}) for n in ("line-001", "line-002")]


def right(t):
    name = t.get("name") or (t["new"] if t["test"] == "corr" else t["old"])
    return {"letter": name[0], "capitals": name.upper(), "gap": f"I wrote the name {name} on the list.", "last": name[-1], "rest": name[1:], "spaced": " ".join(name), "both": f"{name} and {t.get('other name')}", "whose": "Hm"}.get(t.get("task"), name)


@functools.cache
def study(kinds=1, *without):
    picked, tests, said, judges = {"both": 0} if kinds == 1 else dict.fromkeys(tasks.N_KINDS, 0), {}, {}, {}
    for s in (x for x in tasks.SIZES.values() if x not in without):
        tests[s], said[s] = {}, {}
        for a, some in {NEAR: tasks.names(), **dict.fromkeys(NEW, tasks.names()), UNTRAINED: tasks.names(), MIX: tasks.names(uses.FEW_LINES)}.items():
            for n in some:
                judges[n], asked, second = lines()[int(n[-3:]) % 2]
                every = dict(asked[kinds])
                left = {UNTRAINED: ("alone", "open", "ordered", "ordered-told", "new-stored-A"), MIX: ("open", "ordered", "ordered-told", "new-stored-A")}.get(a, () if a == NEAR else ("ordered", "ordered-told"))
                every = {k: v for k, v in every.items() if k not in left} | ({"said": every["stored"]} if a == NEAR else {}) | ({SECOND: second[s]} if a in (NEAR, *NEW) else {})
                for k, v in every.items():
                    rng = random.Random(f"{s}{a}{n}{k}")
                    tests[s][a, n, k], said[s][a, n, k] = v, {t["id"]: {"id": t["id"], "tokens": 5, "text": right(t) if rng.random() < (.95 if k == SECOND else GOOD[a]) else "Hm"} for t in v}
    found = tasks.result(tests, said, judges, picked)
    iv = {"mean": .5, "low": .4, "high": .6}
    return {"card": "E23", "as published": {"3B, letter": {"answers": 48, "same text": 48, "judged alike": 48}, "1.5B, near trained again": {"answers": 2580, "same text": 2580}}, "blind reading": {"answers": 96}, **found,
            "usual tests": {s: {a: dict.fromkeys(prompts.USUAL, iv) for a in (NEAR, *NEW)} for s in tests}, "trained tokens": {s: {a: {n: {"all": 20000, "in tasks": 0 if a == NEAR else 4000, "weight of C": 280.} for n in tasks.names()} for a in (NEAR, *NEW)} for s in tests}}


def made(d, **files):
    """The page that main() writes, and the picture."""
    with tempfile.TemporaryDirectory() as root:
        folder = pathlib.Path(root)
        (folder / "audit").mkdir()
        for name, text in ({"tasks.json": json.dumps(d), "remarks.md": REMARKS, "audit/compared.md": AUDIT, "choice.md": CHOICE} | files).items():
            (folder / name).write_text(text, encoding="utf-8")
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with mock.patch.object(sys, "argv", ["page_practised", root]), mock.patch.object(sys, "stdout", out), contextlib.redirect_stderr(io.StringIO()):
            page.main()
        out.flush()
        return out.buffer.getvalue().decode("utf-8"), (folder / "tasks.svg").read_text(encoding="utf-8")


class Page(unittest.TestCase):
    def test_whole_and_one_new_kind(self):
        d = study()
        text, svg = made(d)
        xml.dom.minidom.parseString(svg)
        self.assertEqual(list(d["verdicts"]), ["1a", "1b", "2a", "2b", "3a", "3b", "4a", "4b", "7a", "7b", "8a", "8b"])
        for k, x in d["verdicts"].items():
            self.assertIn(f"- **{k}, {x['size']}, {x['first']} against {x['second']}: {page.says(x['verdict'])}.**", text)
        self.assertIn("Fewer than two of the four new kinds passed the choice", text)
        self.assertNotRegex(text, r"\bnan\b|None|\{|KeyError(?!)|<fun")
        self.assertEqual(text.count("| fell away |"), 4)
        for row in re.findall(r"(?m)^\|.*\|$", text):
            self.assertNotIn("||", row)

    def test_tables_have_equal_rows(self):
        for d in (study(), study(4)):
            for block in re.findall(r"(?m)(?:^\|.*\|\n)+", made(d)[0]):
                self.assertEqual(len({len(re.findall(r"(?<!\\)\|", row)) for row in block.strip().split("\n")}), 1, block[:200])

    def test_all_kinds_and_one_size(self):
        text, _ = made(study(4))
        self.assertNotIn("Fewer than two", text)
        self.assertIn("**5a, 3B, use against near", text)
        text, svg = made(study(1, "1.5B"))
        self.assertIn("**Without a result by the rule of the card: 1.5B.**", text)
        self.assertNotIn("1.5B: right answers", svg)
        self.assertIn("no result", text)

    def test_every_verdict_has_its_sentence(self):
        for one, two, number, q, some in (("use", "near", "P", "1", (tasks.MORE_HALF, tasks.MORE_OFTEN, tasks.LESS_OFTEN, tasks.NO_DIFFERENCE)), ("say", "near", "N", "6", (tasks.MORE_HALF, tasks.MORE_OFTEN, tasks.LESS_OFTEN, tasks.NO_DIFFERENCE)),
                                         ("use", "given", "P", "3", (*tasks.FIRST_MORE["3"], tasks.NO_DIFFERENCE)), ("say", "use", "P", "4", (*tasks.FIRST_MORE["4"], tasks.NO_DIFFERENCE)),
                                         *(("use", "near", x, "7", tuple(itertools.product((tasks.FEWER, tasks.MORE, tasks.NO_DIRECTION), (tasks.NOT_TEN, tasks.LOST_TEN, tasks.NOT_SETTLED)))) for x in "RT")):
            said = [page.means({"first": one, "second": two, "number": number, "question": q, "verdict": v}) for v in some]
            self.assertEqual(len(set(said)), len(some))
        better = page.means({"first": "use", "second": "given", "number": "P", "question": "3", "verdict": tasks.FIRST_MORE["3"][1]})
        self.assertTrue(better.startswith("Practice with the name told leads to more"), better)

    def test_what_is_wrong_or_missing_stops_it(self):
        for spoil in (lambda d: d["verdicts"]["1a"].update(verdict="LESS OFTEN"), lambda d: d["verdicts"]["2a"]["line by line"].__setitem__(0, [0., 1.]), lambda d: d["verdicts"].pop("8b"), lambda d: d["line by line"]["3B"]["use"]["line-004"].update(P=0.), lambda d: d["verdicts"]["7a"]["would be another"].append("group C")):
            d = copy.deepcopy(study())
            spoil(d)
            with self.assertRaises(SystemExit):
                made(d)
        for name in ("remarks.md", "audit/compared.md", "tasks.json"):
            with self.assertRaises(SystemExit):
                made(study(), **{name: ""})


if __name__ == "__main__":
    unittest.main()
