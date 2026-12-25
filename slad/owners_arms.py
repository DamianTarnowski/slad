"""Allow the frozen E05 engine to use the two fixed E28 training files."""
from pathlib import Path
import runpy
import sys


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    import shared
    shared.ARMS += ("fixed-owner", "fixed-across")
    sys.argv[0] = str(here / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
