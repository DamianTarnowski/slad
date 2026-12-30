"""The engine for the rented card with the five trainings of E40 in OLMo 2, arms fixed, conflict, guard, broad-a and broad-b:

    python slad/other_models_arms.py --arm broad-a OTHER ARGUMENTS OF engine_torch.py

It does what answers_only.py does for E14, with the same function: nothing is scored, because the scoring program does not fit this model. It also adds the names of the two arms of E15 to the list in shared.py. The engine is the one registered by its checksum since E05.
"""
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import shared
    from answers_only import quiet
    quiet(shared)
    shared.ARMS += ("broad-a", "broad-b")
    sys.argv[0] = str(HERE / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
