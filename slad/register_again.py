"""Writes cards/E37.json: the two trainings of E03 in the model of E04, so that no setting and no checksum is typed by hand.

    python -m slad.register_again WORK_DIR --tokenizer MODEL_DIR > cards/E37.json

Run it in a copy of the repository whose data/wording.json is results/E04/calibration/wording.json, with a WORK_DIR of its own. Settings, wordings and
lines are those registered for E04. Every file of a line that E04 has must come out the same. Only the two files of examples with practice are new.
"""
import argparse
import json
import pathlib

from . import build, build_cure, world
from .analyse import plans
from .register import LINES, tokenizer
from .shared import TESTS, checksums, code_id, fingerprint

CONTROL = {"card": "E04", "arm": "fixed"}


def register(work, first, tok):
    """first: the registration of E04, whose arm fixed is the control and whose untrained model is the starting point."""
    work, settings = pathlib.Path(work), first["settings"]
    if first["card"] != CONTROL["card"] or [f"line-{n:03d}" for n in first["lines"]] != LINES:
        raise SystemExit("this is not the registration of E04")
    if (settings["system"], settings["tests"]) != (world.SYSTEM, TESTS) or first["wordings"] != {"system": world.SYSTEM, **world.TEST_QUESTIONS, "say": world.SAYBACK}:
        raise SystemExit("these are not the wordings of E04; data/wording.json must be that of its calibration")
    if settings["code"] != code_id(settings["engine"]):
        raise SystemExit("the programs that train and answer have changed since E04")
    for name in LINES:
        build.build(int(name[-3:]), work)
        if checksums(work / name) != first["data"][name]:
            raise SystemExit(f"{name}: E04 had other facts, tests or examples")
        build_cure.make(work, int(name[-3:]))
    data = {n: checksums(work / n) for n in LINES}
    extra = {f"train-{arm}.jsonl" for arm in build_cure.ARMS}
    if any(set(data[n]) - set(first["data"][n]) != extra or any(data[n][f] != h for f, h in first["data"][n].items()) for n in LINES):
        raise SystemExit("more than the two files of examples differs from E04")
    arms, steps = list(build_cure.ARMS), [648]
    return {"card": "E37", "lines": first["lines"], "arms": arms, "checkpoints": steps, "keep": "", "control": CONTROL,
            "practice": {"build_cure.py": fingerprint(build_cure.__file__)}, "settings": settings, "wordings": first["wordings"],
            "data": data, "plan": plans(tok, work, LINES, arms, steps)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("--tokenizer", type=pathlib.Path, required=True)
    a = ap.parse_args()
    e04 = json.loads((pathlib.Path(__file__).resolve().parent.parent / "cards" / "E04.json").read_text(encoding="utf-8"))
    print(json.dumps(register(a.work, e04, tokenizer(a.tokenizer, e04["settings"]["model"])), indent=1, allow_nan=False))
