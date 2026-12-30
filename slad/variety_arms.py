"""The engine for the rented card with the two trainings of E42 to choose from, arms fixed-short and fixed-natural, and with fixed-many of E17, which the trial repeats:

    python slad/variety_arms.py --arm fixed-short OTHER ARGUMENTS OF engine_torch.py

It does what prompts_arms.py does for E17: it adds the names to the list in shared.py and starts the engine, which is registered by its checksum since E05 and stays as it is. The examples are read from train-fixed-short.jsonl and so on, which slad/build_variety.py writes.
Every example there brings its own system prompt. The usual tests at the end have the old one.
"""
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import shared
    shared.ARMS += ("fixed-many", "fixed-short", "fixed-natural")
    sys.argv[0] = str(HERE / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
