"""The engine for the rented card with the trainings of E20 to choose from, arms guard-many, gaps and phrase:

    python slad/gaps_arms.py --arm gaps OTHER ARGUMENTS OF engine_torch.py

It does what prompts_arms.py does for E17: it adds the names to the list in shared.py and starts the engine, which is registered by its checksum since E05 and stays as it is. The examples are read from train-guard-many.jsonl, train-gaps.jsonl and train-phrase.jsonl.
Every example there brings its own system prompt. The usual tests at the end have the old one.
"""
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import shared
    shared.ARMS += ("guard-many", "gaps", "phrase")
    sys.argv[0] = str(HERE / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
