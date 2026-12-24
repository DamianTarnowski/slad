"""The engine for the rented card with the trainings of E21 to choose from, arms fixed-near, fixed-far, guard-near and guard-far:

    python slad/forms_arms.py --arm fixed-near OTHER ARGUMENTS OF engine_torch.py

It does what prompts_arms.py does for E17: it adds the names to the list in shared.py and starts the engine, which is registered by its checksum since E05 and stays as it is. The examples are read from train-fixed-near.jsonl and so on, which slad/build_forms.py writes.
Every example there brings its own system prompt. The usual tests at the end have the old one.
"""
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import shared
    shared.ARMS += ("fixed-near", "fixed-far", "guard-near", "guard-far")
    sys.argv[0] = str(HERE / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
