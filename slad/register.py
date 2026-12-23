"""Writes the registration file of a card, so that no setting and no checksum is typed by hand.

    python -m slad.register E01 WORK_DIR STAT.json --lr 1e-4 --least 1.5 > cards/E01.json
    python -m slad.register E02 WORK_DIR STAT.json > cards/E02.json
    python -m slad.register E03 WORK_E03 STAT.json --lr 1e-4 > cards/E03.json          (its own WORK_DIR, see build_cure.py)

STAT.json is the stat file of a finished calibration run with the final system prompt: engine, model, rank, multiplier and the like come from it.
The lines are built here from their numbers.
"""
import argparse
import json
import pathlib

from . import build, build_cure, world
from .analyse import MIN_LINES, SETTINGS, parse_lines, whole_rotations
from .shared import checksums

TESTS = "closed,corr,say,age,other,irrel,helper,far,read,know"


def register(card, work, stat, lines, lr=None, least=None):
    work = pathlib.Path(work)
    if len(lines) < MIN_LINES or not whole_rotations(lines):
        raise SystemExit("not enough lines, or no whole rotations of the groups")
    if stat["system"] != world.SYSTEM:
        raise SystemExit("the calibration run had another system prompt than data/wording.json")
    for name in lines:
        build.build(int(name[-3:]), work)
        if card == "E03":
            build_cure.make(work, int(name[-3:]))
    out = {"card": card, "lines": [int(n[-3:]) for n in lines]}
    if card != "E02":
        if lr is None or (card == "E01") != (least is not None):
            raise SystemExit("E01 needs --lr and --least, E03 only --lr")
        used = {k: stat[k] if k in stat and k != "tests" else stat["args"][k] for k in SETTINGS} | {"lr": lr, "tests": TESTS}
        out |= {"E01": {"arms": ["fixed", "mix"], "checkpoints": [0, 648], "keep": "162,324", "least_push": least},
                "E03": {"arms": list(build_cure.ARMS), "checkpoints": [648], "keep": ""}}[card] | {"settings": used}
    return out | {"data": {n: checksums(work / n) for n in lines}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("card", choices=("E01", "E02", "E03"))
    ap.add_argument("work")
    ap.add_argument("stat", type=pathlib.Path)
    ap.add_argument("--lines", default="1-12")
    ap.add_argument("--lr", type=float)
    ap.add_argument("--least", type=float)
    a = ap.parse_args()
    print(json.dumps(register(a.card, a.work, json.loads(a.stat.read_text(encoding="utf-8")), parse_lines(a.lines), a.lr, a.least), indent=1))
