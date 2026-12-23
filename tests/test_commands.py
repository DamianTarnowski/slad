"""Every program that docs/check.md names must start the way it is written there. The other tests import the programs, and that can work where the command does not: second/cure_lines.py once found second/e01.py only from inside the tests."""
import concurrent.futures
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def programs():
    """The programs in the commands of docs/check.md, each once: ("-m", "slad.build") or ("slad/sizes.py",)."""
    text = (ROOT / "docs" / "check.md").read_text(encoding="utf-8")
    return sorted({tuple(m.split()) for m in re.findall(r"^ {4,}(?:.*\()?python ((?:-m )?(?:slad|second)[./]\w+(?:\.py)?)", text, re.M)})


def start(words):
    """Without arguments every program ends at once, with a message about what is missing. What must not appear is a module that is missing."""
    with tempfile.TemporaryDirectory() as tmp:
        run = subprocess.run([sys.executable, "-X", "utf8", *words, *(() if "slad.build" not in words else (tmp,))], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=120)
    return words, run.stderr


class Commands(unittest.TestCase):
    def test_they_start(self):
        found = programs()
        self.assertGreater(len(found), 20)
        for some in (("-m", "second.cure_lines"), ("-m", "slad.selective"), ("second/selective.py",), ("slad/sizes.py",)):
            self.assertIn(some, found)
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            for words, said in pool.map(start, found):
                with self.subTest(" ".join(words)):
                    self.assertNotRegex(said, r"ModuleNotFoundError|ImportError|No module named|SyntaxError|can't open file")


if __name__ == "__main__":
    unittest.main()
