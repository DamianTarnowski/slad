"""The engine of the reference machine with the three trainings of E51 to choose from:

    python slad/few_arms.py --arm fixed-two OTHER ARGUMENTS OF engine_mlx.py

It adds the names to the list in shared.py and starts the engine, which stays as it is. The examples are read from train-fixed-two.jsonl, train-fixed-short.jsonl and train-fixed-many.jsonl.
"""
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import shared
    shared.ARMS += ("fixed-two", "fixed-short", "fixed-many")
    sys.argv[0] = str(HERE / "engine_mlx.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
