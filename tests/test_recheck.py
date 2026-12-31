"""The program that follows docs/check.md. Here with the real guide, without running it, and with a small invented one that runs. python -m unittest tests.test_recheck"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import recheck as r  # noqa: E402

GUIDE = """# Check

    git clone somewhere
    N=3
    echo $ALL > check/all.txt; echo LEAST=LEAST > check/least.txt

### One, E01

    mkdir check/one; for k in 1 2; do test $k = 1; done
    echo '{"a": 1.0000000000001}' > check/one/a.json
    echo '{"b": 2}' > check/one/b.json

Words. `python not a command`

### Two, E02 and E03

    false
    needs TOKENIZER_DIR
    echo $N > check/n.txt

## From the beginning

    train everything
"""


class Guide(unittest.TestCase):
    def test_the_real_guide(self):
        some = r.sections((r.ROOT / "docs/check.md").read_text(encoding="utf-8"))
        text = r.script(some, r.least)
        self.assertEqual(some[0][0], "From the raw answers to the verdict")
        cards = {p.name for p in (r.ROOT / "results").glob("E[0-9][0-9]") if (p / "README.md").is_file()}
        self.assertLessEqual(cards - {"E01", "E02", "E03", "E04"}, {c for t, _ in some for c in re.findall(r"E\d\d", t)})          # the first four are in the first section
        self.assertIsNone(re.search(r"(?<![\w$])LEAST(?![\w=])|_DIR\b", text))
        self.assertTrue(all(k in text for k in r.MEANT))
        self.assertNotIn("run_lines", text)

    def test_an_invented_guide(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(r, "ROOT", root := pathlib.Path(folder)), mock.patch.object(r, "LEAST", {"first": "E01"}):
            for name, text in (("docs/check.md", GUIDE), ("cards/E01.json", '{"least_push": 7}'), ("results/E01/a.json", '{"a": 1}'), ("results/E01/b.json", '{"b": 2}\r\n'), ("results/E01/audit/x.json", "{}"), ("results/E03/c.json", '{"c": 3}')):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_bytes(text.encode())
            with mock.patch("builtins.print"):
                self.assertTrue(r.main([]))
            found = json.loads((root / "check/recheck.json").read_text(encoding="utf-8"))
            self.assertEqual(found["failed"], {"first": [], "One, E01": ["1: test $k = 1"], "Two, E02 and E03": ["1: false"]})
            self.assertEqual(found["published"], {"results/E01/a.json": "the same numbers", "results/E01/b.json": "the same bytes", "results/E03/c.json": "not found"})
            self.assertTrue(found["whole"])
            self.assertEqual([(root / "check" / f).read_text().strip() for f in ("n.txt", "least.txt", "all.txt")], ["3", "LEAST=7", "1 2 3 4 5 6 7 8 9 10 11 12"])
        with self.assertRaises(SystemExit):
            r.wanted(r.sections(GUIDE), ["E09"])
        self.assertEqual([t for t, _ in r.wanted(r.sections(GUIDE), ["E03"])], ["Two, E02 and E03"])

    def test_codes_that_are_meant(self):
        log = "@@ section X\n@@ failed 1 python -m a b\n@@ failed 2 python -m a b\n@@ failed 1 other\n"
        self.assertEqual(r.report(log, {"-m a b": 1}), {"X": ["2: python -m a b", "1: other"]})


if __name__ == "__main__":
    unittest.main()
