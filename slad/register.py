"""Writes the registration file of a card, so that no setting and no checksum is typed by hand.

    python -m slad.register E01 WORK_DIR --tokenizer MODEL_DIR --calibration E00B_RUNS --data E00B_WORK > cards/E01.json
    python -m slad.register E02 WORK_DIR > cards/E02.json
    python -m slad.register E03 WORK_E03 --tokenizer MODEL_DIR > cards/E03.json          (its own WORK_DIR, see build_cure.py)
    python -m slad.register E04 ...                                                       (like E01, with a calibration of its own)

E01 takes engine, model, learning rate, least signal and the like from the calibration runs at the rate that the rules of E00b have chosen. E02 and
E03 use trainings of E01, so their settings and lines are those in cards/E01.json. The lines are built here from their numbers. The plan of scoring,
that is which name stands in for which and which prompts are left out, follows from the tokenizer and the lines, so its checksums are registered, too.
MODEL_DIR needs no weights, only the tokenizer's files, and they must be those of the calibration. Before E01 is registered, every step of E00b is
repeated from its raw answers and scores (calibration.py). The same is done for E04, the repetition with another model. It must have the facts, the
training examples, the programs and the kind of machine of E01; its wordings, rate and least signal are its own.
"""
import argparse
import json
import math
import pathlib

from . import build, build_cure, calibration, world
from .analyse import SETTINGS, plans, settings_of
from .between import same_study
from .shared import TESTS, checksums, code_id, fingerprint


LINES = [f"line-{n:03d}" for n in range(1, 13)]     # three whole rotations of the facts over the groups
DESIGN = {"rank": 8, "scale": 4.0, "warmup": 50, "steps": 648, "dtype": "bfloat16"}      # from the card of E01
LORAS = {"E01": 7 * 28, "E02": 7 * 28, "E03": 7 * 28, "E04": 7 * 24}      # seven projections of every block of the model
STEPS = {"E01": [0, 648], "E02": [0, 648], "E03": [648], "E04": [0, 648]}
ARMS = {"E01": ["fixed", "mix"], "E02": ["fixed"], "E03": list(build_cure.ARMS), "E04": ["fixed", "mix"]}
OWN = ("E01", "E04")       # cards with a calibration of their own
TOKENIZER = ("tokenizer", "vocab", "merges", "special_tokens", "added_tokens", "chat_template")      # how the names of its files begin


def tokenizer(path, model):
    """The tokenizer in this folder, if its files are those of the registered model."""
    from transformers import AutoTokenizer
    here = {f.name: fingerprint(f) for f in pathlib.Path(path).iterdir() if f.name.startswith(TOKENIZER)}
    if not here or here != {name: h for name, h in model.items() if name.startswith(TOKENIZER)}:
        raise SystemExit("this is not the tokenizer of the registered model")
    return AutoTokenizer.from_pretrained(path)


def register(card, work, settings, least=None, first=None, calibration=None, tok=None):
    """first: the registration of E01, for the cards that follow it. calibration: the numbers of E00b that the settings rest on. tok: the tokenizer,
    for the cards that need scores."""
    work, lines = pathlib.Path(work), LINES
    if set(settings) != set(SETTINGS) or None in settings.values():
        raise SystemExit("settings are missing")
    if (settings["system"], settings["tests"]) != (world.SYSTEM, TESTS):
        raise SystemExit("the runs that the settings come from had another system prompt or other tests than now")
    if {k: settings[k] for k in DESIGN} != DESIGN or settings["loras"] != LORAS[card] or not 0 < settings["lr"] < 1:
        raise SystemExit("rank, multiplier, warm-up, steps, precision, projections or rate are not those of the card")
    if settings["code"] != code_id(settings["engine"]):
        raise SystemExit("the programs that train and answer have changed since the runs that the settings come from")
    if (tok is None) != (card == "E02"):
        raise SystemExit("E02 needs no tokenizer, the other cards do")
    if (card == "E01") != (first is None) or (card in OWN) != (least is not None and 0 < least < math.inf):
        raise SystemExit("E01 and E04 need a least signal above zero, and all cards but E01 need the registration of E01")
    for name in lines:
        build.build(int(name[-3:]), work)
        if card == "E03":
            build_cure.make(work, int(name[-3:]))
    data = {n: checksums(work / n) for n in lines}
    if first and card != "E04" and any(data[n].get(f) != h for n in lines for f, h in first["data"].get(n, {"": "missing"}).items()):
        raise SystemExit("E01 was registered with other lines or data")
    more = {"keep": "162,324", "least_push": least} if card in OWN else {"code": code_id(settings["engine"], "rescue.py")} if card == "E02" else {"keep": ""}
    out = {"card": card, "lines": [int(n[-3:]) for n in lines],
           "arms": ARMS[card], "checkpoints": STEPS[card], **more, "settings": settings,
           "wordings": {"system": world.SYSTEM, **world.TEST_QUESTIONS, "say": world.SAYBACK}, **({"calibration": calibration} if calibration else {}), "data": data}
    if card == "E04" and (wrong := same_study(first, out)):
        raise SystemExit(f"E04 repeats E01, but they differ in {', '.join(wrong)}")
    return {**out, **({"plan": plans(tok, work, lines, ARMS[card], STEPS[card])} if tok else {})}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("card", choices=tuple(ARMS))
    ap.add_argument("work")
    ap.add_argument("--calibration", type=pathlib.Path)
    ap.add_argument("--data", type=pathlib.Path)
    ap.add_argument("--tokenizer", type=pathlib.Path)
    a = ap.parse_args()
    if (a.tokenizer is None) != (a.card == "E02"):
        raise SystemExit("E02 needs no --tokenizer, the other cards do")
    first = None if a.card == "E01" else json.loads((pathlib.Path(__file__).resolve().parent.parent / "cards" / "E01.json").read_text(encoding="utf-8"))
    if a.card in OWN:
        found = calibration.chosen(a.calibration, a.data)
        settings, least = settings_of(found["stat"]), found["least"]
        calibration.scored_as_planned(tokenizer(a.tokenizer, settings["model"]), a.calibration, a.data, found["runs"])
        evidence = {k: v for k, v in found.items() if k not in ("stat", "least")}
    else:
        settings, least, evidence = first["settings"], None, None
    tok = tokenizer(a.tokenizer, settings["model"]) if a.tokenizer else None
    print(json.dumps(register(a.card, a.work, settings, least, first, evidence, tok), indent=1, allow_nan=False))
