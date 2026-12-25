"""The engine for the rented card with the trainings of E26 to choose from, arms fixed-match and guard-match:

    python slad/match_arms.py --arm fixed-match OTHER ARGUMENTS OF engine_torch.py

It does what tasks_arms.py does for E23: it adds the names to the list in shared.py and starts the engine, which is registered by its checksum since E05 and stays as it is. The examples are read from train-fixed-match.jsonl and so on, which slad/build_match.py writes.
"""
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import shared
    shared.ARMS += ("fixed-match", "guard-match")
    sys.argv[0] = str(HERE / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
