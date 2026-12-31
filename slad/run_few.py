"""E51 on the reference machine: trains Qwen2.5-3B under two and under eight system prompts and asks the adapters and the untrained model (Apple silicon, MLX). It never shows an answer or a share.

    python slad/run_few.py trial MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR -- PYTHON -u slad/polite.py TRIES                    before the registration: line 101, the eight prompts of E17
    python slad/run_few.py run CARD.json MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR LINES -- PYTHON -u slad/polite.py TRIES      LINES for example 1-12
    python slad/run_few.py ask CARD.json MODEL_DIR WORK_DIR RUNS_DIR ANSWERS_DIR WAY LINE LIST                                one list, called by the two above; "trial" in the place of the card

It is the runner of E50 with another study: the three trainings of a line follow one another, then their lists, then the next line. What is finished and whole is skipped.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import few, run_even  # noqa: E402

run_even.study, run_even.SCRIPT, run_even.__doc__ = few, "run_few.py", __doc__
run_even.DATA_STEPS = ("build", "build_cure", "build_guard", "build_prompts", "build_variety", "build_few")

if __name__ == "__main__":
    run_even.main()
