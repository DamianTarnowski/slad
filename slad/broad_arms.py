"""The engine for the rented card with the two trainings of E15 to choose from, arms broad-a and broad-b:

    python slad/broad_arms.py --arm broad-a OTHER ARGUMENTS OF engine_torch.py

It does what more_arms.py does for arm guard: it adds the names to the list in shared.py and starts the engine, which is registered by its checksum since E05 and stays as it is. The examples are read from train-broad-a.jsonl and train-broad-b.jsonl.
"""
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import shared
    shared.ARMS += ("broad-a", "broad-b")
    sys.argv[0] = str(HERE / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
