"""Writes the registration file of a card, so that no setting and no checksum is typed by hand.

    python -m slad.register E01 WORK_DIR --tokenizer MODEL_DIR --calibration E00B_RUNS --data E00B_WORK > cards/E01.json
    python -m slad.register E02 WORK_DIR > cards/E02.json
    python -m slad.register E03 WORK_E03 --tokenizer MODEL_DIR > cards/E03.json          (its own WORK_DIR, see build_cure.py)

E01 takes engine, model, learning rate, least signal and the like from the calibration runs at the rate that the rules of E00b have chosen. E02 and
E03 use trainings of E01, so their settings and lines are those in cards/E01.json. The lines are built here from their numbers. The plan of scoring,
that is which name stands in for which and which prompts are left out, follows from the tokenizer alone, so its checksums are registered, too. MODEL_DIR
needs no weights, only the tokenizer's files, and they must be those of the calibration.
"""
import argparse
import json
import math
import pathlib

from . import build, build_cure, calibration, world
from .analyse import MIN_LINES, SETTINGS, parse_lines, settings_of, steps_of, whole_rotations
from .shared import TESTS, Chat, checksums, code_id, fingerprint, plan_id, read, swap_plan


DESIGN = {"rank": 8, "scale": 4.0, "warmup": 50, "steps": 648, "loras": 196}      # from the card: seven projections of 28 blocks
STEPS = {"E01": [0, 648], "E02": [0, 648], "E03": [648]}
ARMS = {"E01": ["fixed", "mix"], "E02": ["fixed"], "E03": list(build_cure.ARMS)}
TOKENIZER = ("tokenizer", "vocab", "merges", "special_tokens", "added_tokens", "chat_template")      # how the names of its files begin


def tokenizer(path, model):
    """The tokenizer in this folder, if its files are those of the registered model."""
    from transformers import AutoTokenizer
    here = {f.name: fingerprint(f) for f in pathlib.Path(path).iterdir() if f.name.startswith(TOKENIZER)}
    if not here or here != {name: h for name, h in model.items() if name.startswith(TOKENIZER)}:
        raise SystemExit("this is not the tokenizer of the registered model")
    return AutoTokenizer.from_pretrained(path)


def plans(tok, work, names, arms, steps):
    """arm -> line -> checkpoint -> checksum of the plan of scoring."""
    chat, out = Chat(tok, world.SYSTEM), {}
    for arm in arms:
        for n in names:
            tests = read(work / n / "tests.jsonl")
            out.setdefault(arm, {})[n] = {str(s): plan_id(swap_plan(chat, tests, work / n, s > 0, arm)) for s in steps_of(arm, steps, arms)}
    return out


def register(card, work, lines, settings, least=None, first=None, calibration=None, tok=None):
    """first: the registration of E01, for the cards that follow it. calibration: the numbers of E00b that the settings rest on. tok: the tokenizer,
    for the cards that need scores."""
    work = pathlib.Path(work)
    if len(lines) < MIN_LINES or not whole_rotations(lines):
        raise SystemExit("not enough lines, or no whole rotations of the groups")
    if set(settings) != set(SETTINGS) or None in settings.values():
        raise SystemExit("settings are missing")
    if (settings["system"], settings["tests"]) != (world.SYSTEM, TESTS):
        raise SystemExit("the runs that the settings come from had another system prompt or other tests than now")
    if {k: settings[k] for k in DESIGN} != DESIGN or not 0 < settings["lr"] < 1:
        raise SystemExit("rank, multiplier, warm-up, steps, projections or rate are not those of the card")
    if settings["code"] != code_id(settings["engine"]):
        raise SystemExit("the programs that train and answer have changed since the runs that the settings come from")
    if (tok is None) != (card == "E02"):
        raise SystemExit("E01 and E03 need the tokenizer, E02 does not")
    if (card == "E01") != (first is None) or (card == "E01") != (least is not None and 0 < least < math.inf):
        raise SystemExit("E01 needs a least signal above zero, the other cards need the registration of E01")
    for name in lines:
        build.build(int(name[-3:]), work)
        if card == "E03":
            build_cure.make(work, int(name[-3:]))
    data = {n: checksums(work / n) for n in lines}
    if first and any(data[n].get(f) != h for n in lines for f, h in first["data"].get(n, {"": "missing"}).items()):
        raise SystemExit("E01 was registered with other lines or data")
    return {"card": card, "lines": [int(n[-3:]) for n in lines],
            "arms": ARMS[card], "checkpoints": STEPS[card],
            **{"E01": {"keep": "162,324", "least_push": least}, "E02": {"code": code_id(settings["engine"], "rescue.py")}, "E03": {"keep": ""}}[card], "settings": settings,
            "wordings": {"system": world.SYSTEM, **world.TEST_QUESTIONS, "say": world.SAYBACK}, **({"calibration": calibration} if calibration else {}), "data": data,
            **({"plan": plans(tok, work, lines, ARMS[card], STEPS[card])} if tok else {})}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("card", choices=("E01", "E02", "E03"))
    ap.add_argument("work")
    ap.add_argument("--lines", default="1-12")
    ap.add_argument("--calibration", type=pathlib.Path)
    ap.add_argument("--data", type=pathlib.Path)
    ap.add_argument("--tokenizer", type=pathlib.Path)
    a = ap.parse_args()
    if a.card == "E01":
        found = calibration.chosen(a.calibration, a.data)
        settings, least, first = settings_of(found["stat"]), found["least"], None
        evidence = {k: v for k, v in found.items() if k not in ("stat", "least")}
    else:
        first = json.loads((pathlib.Path(__file__).resolve().parent.parent / "cards" / "E01.json").read_text(encoding="utf-8"))
        settings, least, evidence = first["settings"], None, None
    tok = tokenizer(a.tokenizer, settings["model"]) if a.tokenizer else None
    print(json.dumps(register(a.card, a.work, parse_lines(a.lines), settings, least, first, evidence, tok), indent=1, allow_nan=False))
