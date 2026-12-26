"""Argument and directory checks only. These do not simulate a model."""
from pathlib import Path
import os
import tempfile
import unittest

from slad import cache_calibration as c,e00b


class CalibrationLaunch(unittest.TestCase):
    def test_isolated_copy(self):
        previous=Path.cwd()
        with tempfile.TemporaryDirectory() as name:
            root=Path(name).resolve()/"repo-e04"
            (root/"cards").mkdir(parents=True)
            (root/"cards/E04-another-model.md").write_bytes((e00b.ROOT/"cards/E04-another-model.md").read_bytes())
            (root/"COMMIT").write_text("a"*40,encoding="ascii")
            output=root.parent/"e04/calibration"
            with self.assertRaises(SystemExit):
                c.guard(root,output)
            try:
                os.chdir(root)
                c.guard(root,output)
                with self.assertRaises(SystemExit):
                    c.guard(root,root.parent/"e04/runs")
                (root/".git").mkdir()
                with self.assertRaises(SystemExit):
                    c.guard(root,output)
            finally:
                os.chdir(previous)

    def test_three_limited_jobs(self):
        base=e00b.ROOT/"slad"
        for program in ("engine_mlx.py","wording.py","check.py"):
            script=base/program
            self.assertTrue(script.is_file())
            self.assertEqual(c.arguments(script,1,2,""),(base/"less_memory.py","2",script,1,2,""))
        for bad in (base/"engine_torch.py",base/"reference.py",Path("wording.py")):
            with self.assertRaises(SystemExit):
                c.arguments(bad,"example")
        for method in ("__init__","call","engine","main","rate","check","build"):
            self.assertIs(getattr(c.Calibration,method),getattr(e00b.Driver,method))


if __name__=="__main__":
    unittest.main()
