"""The engine for the rented card with one more training to choose from, arm guard of E11:

    python slad/more_arms.py --arm guard OTHER ARGUMENTS OF engine_torch.py

The engine and shared.py are registered by their checksums since E05 and stay as they are. shared.py lists the trainings that the engine accepts. This program adds one name to that list and starts the engine. Examples and plan of scoring are read from train-guard.jsonl
by the same lines of code that read those of arm read and conflict.
"""
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import shared
    shared.ARMS += ("guard",)
    sys.argv[0] = str(HERE / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
