"""The engine for the rented card with arm fixed-many of E17 in OLMo 2, for E44:

    python slad/both_sides_arms.py --arm fixed-many OTHER ARGUMENTS OF engine_torch.py

It does what other_models_arms.py does for E40, with the same function: nothing is scored, because the scoring program does not fit this model. It also adds the name of the arm to the list in shared.py. The engine is the one registered by its checksum since E05. Every example brings its own system prompt.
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
    shared.ARMS += ("fixed-many",)
    sys.argv[0] = str(HERE / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
