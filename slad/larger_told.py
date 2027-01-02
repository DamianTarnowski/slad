"""E55 as it is registered: slad/larger.py, slad/run_larger.py and slad/page_larger.py without the prompt that lacks the rule.

    python slad/larger_told.py run | ask ARGUMENTS OF run_larger.py
    python -m slad.larger_told register | draw | compare | evaluate ARGUMENTS OF larger.py
    python -m slad.larger_told page results/E55

The card says: if the trial predicts more than ten hours for the run, the bare prompt is left out for both models. It predicted 4.9 and 6.3 hours. The bare prompt has no verdict. The three programs know only the longer run, and by then the tags of other cards had frozen them. So they stay as they are, and this program takes the lists of the bare prompt out of what they ask, register and expect. Nothing else changes.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import e00b, larger as study, page_larger, run_larger as runner  # noqa: E402

OLD, NEW = ROOT / "slad" / "run_larger.py", ROOT / "slad" / "larger_told.py"
WITH_BARE, WITHOUT = "Lines 1 to 4, where the larger models were also asked without the rule", "Lines 1 to 4 alone"
study.lists_of = lambda name: tuple(k for k in study.LISTS if k.startswith(study.TOLD))
study.PROGRAMS = (*(p for p in study.PROGRAMS if p != NEW.name), NEW.name)


class Driver(e00b.Driver):
    def run(self, *args):
        super().run(*(NEW if x == OLD else x for x in args))


def page():
    """The page of slad/page_larger.py with the final card, and without the words about a prompt that nobody asked"""
    page_larger.CARD = ROOT / "cards" / "E55-larger-without-practice-final.md"
    numbers = page_larger.numbers
    page_larger.numbers = lambda d: (x.replace(WITH_BARE, WITHOUT) for x in numbers(d))
    whole = page_larger.page
    page_larger.page = lambda *a: (x.replace("E55-larger-without-practice.md", page_larger.CARD.name) for x in whole(*a))
    page_larger.main()


def main():
    """The runner has "ask", and its "run" names after "--" how a piece of work is started. Everything else belongs to the study."""
    if sys.argv[1:2] == ["ask"] or "--" in sys.argv:
        e00b.Driver = Driver          # run_larger.py takes it from there when it starts
        return runner.main()
    if sys.argv[1:2] == ["page"]:
        del sys.argv[1]
        return page()
    study.main()


if __name__ == "__main__":
    main()
