"""second/rival.py on rows that can be followed by hand, among them two that slad.analyse lets pass, and on the public calibration."""
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from second import rival  # noqa: E402
from slad.analyse import score_flaws  # noqa: E402


def row(test="corr/dentist/turn/w1/q1", **changes):
    """One prompt pair (or one closed question); the changes concern its last position."""
    score = {"said": 60.0, "unsaid": 10.0, "old": 20.0, "rival": 40.0, "size": 2.0, "rival_is": "The"}
    at = ("alone",) if test.startswith("closed/") else ("with_new", "with_other")
    return {"id": test, "stem": "", "other": "Dillard", "clean": True, **{k: score for k in at}, at[-1]: {**score, **changes}}


def run(*folders):
    """(code at the end, what was printed)"""
    out = io.StringIO()
    with mock.patch.object(sys, "argv", ["rival", *map(str, folders)]), contextlib.redirect_stdout(out):
        try:
            rival.main()
        except SystemExit as stop:
            return int(stop.code), out.getvalue()


class TheRival(unittest.TestCase):
    def test_the_rule(self):
        for changes, wrong in (({}, 0), ({"old": 40.0}, 0), ({"unsaid": 40.0, "old": 40.0}, 0), ({"said": 30.0}, 0), ({"old": 40.001}, 1), ({"unsaid": 40.001}, 1),
                               ({"unsaid": 41.0, "old": 60.0}, 2), ({"rival": -5.0, "old": -4.999, "unsaid": -9.0}, 1)):
            for test, positions in (("corr/dentist/turn/w1/q1", 2), ("closed/dentist/none/none/q1", 1)):
                count, found = rival.above([row(test, **changes)])
                self.assertEqual((count, len(found)), (positions, wrong), changes)
        self.assertEqual(rival.above([{"id": "corr/dentist/turn/w1/q1", "stem": "", "why": "the name begins like the old value"}]), (0, []))
        self.assertEqual(rival.above([row(old=40.5) | {"stem": "The name is"}])[1], ["corr/dentist/turn/w1/q1 after 'The name is', with_other: old 40.5, rival 40.0"])

    def test_what_the_first_program_lets_pass(self):
        """A little above the rival, and as high as the name that was said."""
        for changes in ({"old": 40.01}, {"old": 60.0}, {"unsaid": 60.0}):
            rows = [row(**changes)]
            self.assertEqual(score_flaws(rows, [(rows[0]["id"], "")]), [], changes)
            self.assertEqual(len(rival.above(rows)[1]), 1, changes)

    def test_folders(self):
        with tempfile.TemporaryDirectory() as tmp:
            good, bad, none = (pathlib.Path(tmp) / x for x in ("good", "bad", "none"))
            for folder, rows in ((good, [row()]), (bad, [row(), row(old=40.01)])):
                (folder / "fixed" / "line-001").mkdir(parents=True)
                (folder / "fixed" / "line-001" / "swap-648.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
            self.assertEqual(run(good), (0, f"{good}: 1 files, 2 positions\n0 names above their strongest rival\n"))
            code, said = run(good, bad)
            self.assertEqual((code, said.count("old 40.01, rival 40.0"), said.splitlines()[-1]), (1, 1, "1 names above their strongest rival"))
            self.assertEqual(run(good, none)[0], 1)

    def test_the_public_calibration(self):
        self.assertEqual(run(ROOT / "results" / "E00b"), (0, f"{ROOT / 'results' / 'E00b'}: 8 files, 5016 positions\n0 names above their strongest rival\n"))


if __name__ == "__main__":
    unittest.main()
