"""The side look of E05 (step 6): one size with the rate of another, arm fixed only. Its registration has no least signal, so there is no verdict, and slad.analyse --card cannot be used.

    python -m slad.side_look DATA RUNS OUT.json [CARD.json]        CARD.json is cards/E05-7B-rate-of-1.5B.json unless another one is named

First everything is compared with the registration as for a verdict: lines, checkpoints, arm, settings, data and plan of scoring. Any difference is listed and ends the program with code 1, before
a number is computed. Then slad.analyse writes its tables without a card, "decision" is null. second/side_look.py computes the same numbers once more.
"""
import json
import pathlib
import sys

from . import analyse

CARD = pathlib.Path(__file__).resolve().parent.parent / "cards" / "E05-7B-rate-of-1.5B.json"


def main():
    if len(sys.argv) not in (4, 5):
        raise SystemExit(__doc__)
    data, runs, out, *other = sys.argv[1:]
    card = json.loads(pathlib.Path(*other or [CARD]).read_text(encoding="utf-8"))
    if card["least_push"] is not None:
        raise SystemExit("this registration leads to a verdict: python -m slad.analyse --card")
    lines, steps, arms = card["lines"], card["checkpoints"], card["arms"]
    if wrong := analyse.problems(data, runs, [f"line-{n:03d}" for n in lines], steps, arms, card["settings"], card["data"], plans=card["plan"] or {}):
        raise SystemExit("\n".join([*(f"PROBLEM: {w}" for w in wrong), "no table"]))
    print(f"exactly the registered trainings: {len(lines)} lines, arm {', '.join(arms)}")
    sys.argv = ["analyse", "--data", data, "--runs", runs, "--out", out, *(x for k, v in (("--lines", lines), ("--steps", steps), ("--arms", arms)) for x in (k, ",".join(map(str, v))))]
    analyse.main()


if __name__ == "__main__":
    main()
