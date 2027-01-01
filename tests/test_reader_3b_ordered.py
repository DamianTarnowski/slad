"""E45 with the training program that is registered: what slad/reader_3b_ordered.py changes, and that nothing else is changed."""
import pathlib
import subprocess
import sys
import unittest

from slad import shared

ROOT = pathlib.Path(__file__).resolve().parent.parent


def fresh(code):
    """In a process of its own, because the module changes the study it calls."""
    done = subprocess.run([sys.executable, "-X", "utf8", "-c", code], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout.strip(), done.stderr


class Ordered(unittest.TestCase):
    def test_what_is_registered(self):
        code, out, err = fresh("from slad import reader_3b as s; old = s.PROGRAMS; from slad import reader_3b_ordered as o; print(s.STARTERS, s.PROGRAMS[len(old):], s.PROGRAMS[:len(old)] == old, o.runner.study is s)")
        self.assertEqual((code, out), (0, "('reader_3b_order.py',) ('reader_3b_order.py', 'reader_3b_ordered.py') True True"), err)
        code, out, err = fresh("from slad import reader_3b as s, shared; old = shared.code_id('mlx', *s.PROGRAMS); from slad import reader_3b_ordered; print(old != shared.code_id('mlx', *s.PROGRAMS))")
        self.assertEqual((code, out), (0, "True"), err)
        for f in ("reader_3b_order.py", "reader_3b_ordered.py"):
            self.assertTrue((pathlib.Path(shared.__file__).parent / f).is_file())

    def test_the_older_training_programs_are_refused(self):
        code, _, err = fresh("import sys; from slad import reader_3b_ordered as o; s = o.study; s.settings_of = lambda stat: s.settings(); s.register(None, {}, 'reader_3b_light.py')")
        self.assertNotEqual(code, 0)
        self.assertIn("no such starter", err)

    def test_every_piece_of_work_goes_through_this_file(self):
        code, out, err = fresh("""
import pathlib
from unittest import mock
from slad import e00b, reader_3b_ordered as o
seen = []
with mock.patch.object(e00b.Driver, "__init__", lambda self, *a, **k: None), mock.patch.object(e00b.Driver, "call", lambda self, name, *c, **k: seen.append([str(x) for x in c])):
    d = o.Driver(); d.prefix = []
    d.run(o.ROOT / "slad" / "less_memory.py", "0", o.OLD, "ask", "x")
    d.run(o.ROOT / "slad" / "less_memory.py", "0", o.ROOT / "slad" / o.STARTER, "--arm", "written")
print([pathlib.Path(x).name for c in seen for x in c[1:]])""")
        self.assertEqual((code, out), (0, "['less_memory.py', '0', 'reader_3b_ordered.py', 'ask', 'x', 'less_memory.py', '0', 'reader_3b_order.py', '--arm', 'written']"), err)

    def test_who_is_called(self):
        for words, who in ((["ask", *"abcdefgh"], "runner"), (["run", "card", "--", "python"], "runner"), (["trial", "a", "--", "python"], "runner"), (["trial", "a", "b", "c"], "study"), (["evaluate"], "study"), ([], "study")):
            code, out, err = fresh(f"import sys; from slad import reader_3b_ordered as o; sys.argv = ['x', *{words!r}]; o.runner.main = lambda: print('runner', o.e00b.Driver is o.Driver); o.study.main = lambda: print('study True'); o.main()")
            with self.subTest(words):
                self.assertEqual((code, out), (0, who + " True"), err)


if __name__ == "__main__":
    unittest.main()
