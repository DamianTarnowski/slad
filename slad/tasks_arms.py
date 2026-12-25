"""The engine for the rented card with the trainings of E23 to choose from, arms fixed-given, fixed-use, fixed-say, guard-given, guard-use and guard-say:

    python slad/tasks_arms.py --arm fixed-use OTHER ARGUMENTS OF engine_torch.py

It does what forms_arms.py does for E21: it adds the names to the list in shared.py and starts the engine, which is registered by its checksum since E05 and stays as it is. The examples are read from train-fixed-use.jsonl and so on, which slad/build_tasks.py writes.
Every example there brings its own system prompt, and a task the turn before it. Only the last answer of an example is trained. The usual tests at the end have the old prompt.
"""
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import shared
    shared.ARMS += tuple(f"{base}-{way}" for base in ("fixed", "guard") for way in ("given", "use", "say"))
    sys.argv[0] = str(HERE / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
