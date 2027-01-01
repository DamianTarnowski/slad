"""E45 as it is registered: slad/reader_3b.py and slad/run_reader_3b.py with the training program slad/reader_3b_order.py.

    python slad/reader_3b_ordered.py run | trial | ask ARGUMENTS OF run_reader_3b.py
    python -m slad.reader_3b_ordered register | trial | draw | evaluate ARGUMENTS OF reader_3b.py

The check before the technical trial showed that slad/reader_3b_light.py sums in another order than slad/written_arms.py (see slad/reader_3b_order.py). By then the tag of another card had frozen both programs of the study, which know only the two older training programs. So they stay as they are, and this program does three things before it calls them: the new training program is the only one allowed, it and this file belong to what is registered by checksum, and every piece of work is started through this file.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import e00b, reader_3b as study, run_reader_3b as runner  # noqa: E402

STARTER, OLD, NEW = "reader_3b_order.py", ROOT / "slad" / "run_reader_3b.py", ROOT / "slad" / "reader_3b_ordered.py"
study.STARTERS = (STARTER,)
study.PROGRAMS = (*(p for p in study.PROGRAMS if p not in (STARTER, NEW.name)), STARTER, NEW.name)


class Driver(e00b.Driver):
    def run(self, *args):
        super().run(*(NEW if x == OLD else x for x in args))


def main():
    """The runner has "ask", and its "run" and "trial" name after "--" how a piece of work is started. Everything else belongs to the study."""
    if sys.argv[1:2] == ["ask"] or "--" in sys.argv:
        e00b.Driver = Driver          # run_reader_3b.py takes it from there when it starts
        return runner.main()
    study.main()


if __name__ == "__main__":
    main()
