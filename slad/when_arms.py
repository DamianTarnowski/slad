"""The engine for the rented card with the trainings of E25 to choose from, arms fixed-when and guard-when:

    python slad/when_arms.py --arm fixed-when OTHER ARGUMENTS OF engine_torch.py

It does what tasks_arms.py does for E23: it adds the names to the list in shared.py and starts the engine, which is registered by its checksum since E05 and stays as it is. The examples are read from train-fixed-when.jsonl and so on, which slad/build_when.py writes.
"""
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import shared
    shared.ARMS += ("fixed-when", "guard-when")
    sys.argv[0] = str(HERE / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
