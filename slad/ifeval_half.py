"""E46 with 136 prompts side by side in place of 272. In the first trial two processes with 272 prompts each did not fit on the card, and the card of E46 says that the batch is then halved.

slad/ifeval.py and slad/run_ifeval.py stay as they are, because the tags of other cards hold them. This file sets the one number, joins the list of registered programs, and starts them:

    python slad/ifeval_half.py run ...             in place of   python slad/run_ifeval.py ...
    python -m slad.ifeval_half study ...           in place of   python -m slad.ifeval ...
    python -m slad.ifeval_half page ...            in place of   python -m slad.page_ifeval ...
"""
import pathlib
import runpy
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import ifeval as study  # noqa: E402

study.BATCH = 136
if "ifeval_half.py" not in study.PROGRAMS:
    study.PROGRAMS = (*study.PROGRAMS, "ifeval_half.py")

if __name__ == "__main__":
    what = sys.argv.pop(1) if sys.argv[1:] else ""
    if what == "study":
        study.main()
    elif what in ("run", "page"):               # read only now, so that they find the number set above
        runpy.run_module({"run": "slad.run_ifeval", "page": "slad.page_ifeval"}[what], run_name="__main__")
    else:
        raise SystemExit(__doc__)
