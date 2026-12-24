"""The engine for the rented card, for a card that judges whole answers only (E14):

    python slad/answers_only.py ARGUMENTS OF engine_torch.py        (--arm guard is allowed, too, as in more_arms.py)

The engine and shared.py are registered by their checksums since E05 and stay as they are. After the answers the engine scores first tokens, and its program for that reads the state of the network at places that fit Qwen2.5. In OLMo 2 the same names of layers stand at
other places, so the curves would be wrong without any error. This starter hands the engine an empty plan of scoring. The files of scores are still written, and they are empty. Training and answers are not touched.
"""
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent


def quiet(shared):
    """Adds the name guard to the trainings that the engine accepts, and leaves nothing to score. Not even the scoring program is called, because it looks into the network before it looks at its list."""
    save = shared.save_swap
    shared.ARMS += ("guard",)
    shared.swap_plan = lambda *_: []
    shared.save_swap = lambda path, plan, score, chat: save(path, plan, lambda prompts, tokens: [], chat)


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))       # the engine imports shared.py by this name
    import shared
    quiet(shared)
    sys.argv[0] = str(HERE / "engine_torch.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
