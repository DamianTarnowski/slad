"""Argument checks for the cache launcher only. A real MLX run is required separately."""
from pathlib import Path
import unittest

from slad import cache_lines as wrapper,run_lines
from slad.e00b import Driver


class CacheLimit(unittest.TestCase):
    def test_only_outer_wrapper_added(self):
        engine=run_lines.ROOT/"slad"/"engine_mlx.py"
        self.assertTrue(engine.is_file())
        args=("--steps",648,"--arm","read","--batch",64,"--dtype","bfloat16","--keep","")
        command=wrapper.bounded(engine,*args)
        self.assertEqual(command[:2],(engine.with_name("less_memory.py"),"2"))
        self.assertEqual(command[2:],(engine,*args))
        self.assertIs(run_lines.Driver,Driver)
        self.assertIs(wrapper.LimitedDriver.__init__,Driver.__init__)
        self.assertIs(wrapper.LimitedDriver.call,Driver.call)

    def test_no_other_program(self):
        for other in (Path("engine_mlx.py"),run_lines.ROOT/"slad"/"engine_torch.py",Path("other")):
            with self.assertRaises(SystemExit):
                wrapper.bounded(other)


if __name__=="__main__":
    unittest.main()
