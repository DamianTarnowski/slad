"""The engine for the rented card with the training of E47 to choose from, arm fixed-swapped:

    python slad/swapped_arms.py --arm fixed-swapped OTHER ARGUMENTS OF engine_torch.py

It does what variety_arms.py does for E42: it adds the name to the list in shared.py and starts the engine, which is registered by its checksum since E05 and stays as it is. The examples are read from train-fixed-swapped.jsonl, which slad/build_swapped.py writes.
"""
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import shared
    shared.ARMS += ("fixed-swapped",)
    sys.argv[0] = str(HERE / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
