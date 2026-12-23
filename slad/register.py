"""Writes the registration file of a card, so that no setting and no checksum is typed by hand.

    python -m slad.register E01 WORK_DIR STAT.json --lr 1e-4 --least 1.5 > cards/E01.json
    python -m slad.register E02 WORK_DIR STAT.json --lr 1e-4 > cards/E02.json
    python -m slad.register E03 WORK_E03 STAT.json --lr 1e-4 > cards/E03.json          (its own WORK_DIR, see build_cure.py)

STAT.json is the stat file of a finished calibration run with the final system prompt: engine, model, rank, multiplier and the like come from it.
The lines are built here from their numbers. E02 and E03 use trainings of E01, so their settings must be those in cards/E01.json.
"""
import argparse
import json
import pathlib

from . import build, build_cure, world
from .analyse import MIN_LINES, SETTINGS, parse_lines, whole_rotations
from .shared import TESTS, checksums


def register(card, work, stat, lines, lr, least=None, first=None):
    """first: the registration of E01, for the cards that follow it."""
    work = pathlib.Path(work)
    if len(lines) < MIN_LINES or not whole_rotations(lines):
        raise SystemExit("not enough lines, or no whole rotations of the groups")
    if stat["system"] != world.SYSTEM:
        raise SystemExit("the calibration run had another system prompt than data/wording.json")
    for name in lines:
        build.build(int(name[-3:]), work)
        if card == "E03":
            build_cure.make(work, int(name[-3:]))
    if (card == "E01") != (least is not None):
        raise SystemExit("only E01 needs --least")
    used = {k: stat[k] if k in stat and k != "tests" else stat["args"][k] for k in SETTINGS} | {"lr": lr, "tests": TESTS}
    data = {n: checksums(work / n) for n in lines}
    if first and (used != first["settings"] or any(data[n].get(f) != h for n in lines for f, h in first["data"].get(n, {"": "missing"}).items())):
        raise SystemExit("E01 was registered with other settings, lines or data")
    return {"card": card, "lines": [int(n[-3:]) for n in lines],
            **{"E01": {"arms": ["fixed", "mix"], "checkpoints": [0, 648], "keep": "162,324", "least_push": least},
               "E02": {"arms": ["fixed"], "checkpoints": [0, 648]},
               "E03": {"arms": list(build_cure.ARMS), "checkpoints": [648], "keep": ""}}[card], "settings": used, "data": data}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("card", choices=("E01", "E02", "E03"))
    ap.add_argument("work")
    ap.add_argument("stat", type=pathlib.Path)
    ap.add_argument("--lines", default="1-12")
    ap.add_argument("--lr", type=float, required=True)
    ap.add_argument("--least", type=float)
    a = ap.parse_args()
    first = None if a.card == "E01" else json.loads((pathlib.Path(__file__).resolve().parent.parent / "cards" / "E01.json").read_text(encoding="utf-8"))
    print(json.dumps(register(a.card, a.work, json.loads(a.stat.read_text(encoding="utf-8")), parse_lines(a.lines), a.lr, a.least, first), indent=1))
