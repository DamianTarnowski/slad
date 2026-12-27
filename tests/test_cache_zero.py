"""Argument, guard, forwarding and hash checks for slad/cache_zero.py only. A real MLX run is required separately."""
import hashlib
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from slad import cache_calibration, cache_lines, cache_zero as z, e00b, run_lines


class ZeroCacheLaunch(unittest.TestCase):
    def test_run_only_changes_limit_to_zero(self):
        engine = run_lines.ROOT / "slad" / "engine_mlx.py"
        args = ("--steps", 648, "--arm", "fixed", "--batch", 64, "--dtype", "bfloat16", "--keep", "")
        command = z.bounded(engine, *args)
        self.assertEqual(command[:2], (engine.with_name("less_memory.py"), "0"))
        self.assertEqual(command[2:], (engine, *args))
        self.assertEqual(z.LIMIT, "0")
        self.assertIs(z.ZeroDriver.__init__, run_lines.Driver.__init__)
        self.assertIs(z.ZeroDriver.call, run_lines.Driver.call)
        launcher = engine.with_name("less_memory.py")
        self.assertEqual(
            hashlib.sha256(launcher.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
            cache_lines.WRAPPER_SHA256,
        )

    def test_run_rejects_other_programs(self):
        for other in (Path("engine_mlx.py"), run_lines.ROOT / "slad" / "engine_torch.py", Path("other")):
            with self.assertRaises(SystemExit):
                z.bounded(other)

    def test_wrapper_hash_mismatch_rejected(self):
        engine = run_lines.ROOT / "slad" / "engine_mlx.py"
        with patch.object(cache_lines, "WRAPPER_SHA256", "0" * 64):
            with self.assertRaisesRegex(SystemExit, "different allocator wrapper"):
                z.bounded(engine, "--steps", 1)

    def test_calibrate_three_limited_jobs(self):
        base = e00b.ROOT / "slad"
        for program in ("engine_mlx.py", "wording.py", "check.py"):
            script = base / program
            self.assertTrue(script.is_file())
            self.assertEqual(z.cal_arguments(script, 1, 2, ""), (base / "less_memory.py", "0", script, 1, 2, ""))
        for bad in (base / "engine_torch.py", base / "reference.py", Path("wording.py")):
            with self.assertRaises(SystemExit):
                z.cal_arguments(bad, "example")
        for method in ("__init__", "call", "engine", "main", "rate", "check", "build"):
            self.assertIs(getattr(z.ZeroCalibration, method), getattr(e00b.Driver, method))

    def test_calibrate_reuses_isolated_copy_guard(self):
        previous = Path.cwd()
        with tempfile.TemporaryDirectory() as name:
            root = Path(name).resolve() / "repo-e04"
            (root / "cards").mkdir(parents=True)
            (root / "cards/E04-another-model.md").write_bytes((e00b.ROOT / "cards/E04-another-model.md").read_bytes())
            (root / "COMMIT").write_text("a" * 40, encoding="ascii")
            output = root.parent / "e04/calibration"
            with self.assertRaises(SystemExit):
                cache_calibration.guard(root, output)
            try:
                os.chdir(root)
                cache_calibration.guard(root, output)
                with self.assertRaises(SystemExit):
                    cache_calibration.guard(root, root.parent / "e04/runs")
            finally:
                os.chdir(previous)

    def test_driver_run_forwarding(self):
        engine = run_lines.ROOT / "slad" / "engine_mlx.py"
        wrapper = engine.with_name("less_memory.py")
        seen = []

        def fake_call(self, name, *command, **how):
            seen.append((name, command))

        with patch.object(e00b.Driver, "call", fake_call):
            drv = object.__new__(z.ZeroDriver)
            drv.prefix = ["py", "polite.py", "3"]
            with redirect_stdout(io.StringIO()):
                drv.run(engine, "--lines", "1")
            self.assertEqual(seen[-1][1], ("py", "polite.py", "3", sys.executable, wrapper, "0", engine, "--lines", "1"))

            cal = object.__new__(z.ZeroCalibration)
            cal.prefix = ["py", "polite.py", "2"]
            with redirect_stdout(io.StringIO()):
                cal.run(e00b.ROOT / "slad" / "wording.py", "m", "d")
            self.assertEqual(seen[-1][1], ("py", "polite.py", "2", sys.executable, wrapper, "0", e00b.ROOT / "slad" / "wording.py", "m", "d"))

    def test_main_dispatch_and_restore(self):
        orig_driver = run_lines.Driver
        orig_argv = list(sys.argv)
        seen = {}

        def fake_main():
            seen["driver"] = run_lines.Driver
            seen["argv"] = list(sys.argv)

        with patch.object(sys, "argv", ["cache_zero.py", "bad"]):
            with self.assertRaises(SystemExit):
                z.main()
        with patch.object(run_lines, "ENGINE", run_lines.ROOT / "slad" / "engine_torch.py"):
            with patch.object(sys, "argv", ["cache_zero.py", "run", "cards/E04.json"]):
                with self.assertRaises(SystemExit):
                    z.main()
        with patch.object(run_lines, "ENGINE", run_lines.ROOT / "slad" / "engine_mlx.py"), \
                patch.object(run_lines, "end_on_signals", lambda: None), \
                patch.object(run_lines, "main", fake_main), \
                patch.object(sys, "argv", ["cache_zero.py", "run", "cards/E04.json", "M"]):
            with redirect_stdout(io.StringIO()):
                z.main()
            self.assertEqual(seen["driver"], z.ZeroDriver)
            self.assertEqual(seen["argv"], ["cache_zero.py", "cards/E04.json", "M"])
            self.assertEqual(sys.argv, ["cache_zero.py", "run", "cards/E04.json", "M"])
        self.assertIs(run_lines.Driver, orig_driver)
        self.assertEqual(sys.argv, orig_argv)


if __name__ == "__main__":
    unittest.main()
