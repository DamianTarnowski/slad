"""E04: is the ratio of E01 another one in another model? Works on the two published evaluations and the two registration files.

    python -m slad.between results/E01/summary.json cards/E01.json results/E04/summary.json cards/E04.json [--out results/E04/between.json]

Both studies use the same facts, names, groups and orders, so their ratios push S / push A are compared line by line. The rules are in
cards/E04-another-model.md, "Between the models". Whether the verdicts are the same and whether the ratios are, are two questions: 0.88 and 0.92 can
get different verdicts although they differ by less than a tenth, and 0.5 and 0.8 can get the same one.
"""
import argparse
import json
import math
import pathlib

from .analyse import EPS, FLOOR, interval

CLEAR = ("WEAKER", "ABOUT EQUAL", "STRONGER")
LOW, HIGH = 0.90, 1 / 0.90      # a tenth, seen from either model
RATIOS = "push S / push A, line by line"
SAME = ("rank", "scale", "warmup", "steps", "batch", "tests", "dtype", "engine", "code", "versions", "machine")      # model, rate and system prompt differ


def zone(verdict):
    return next((z for z in CLEAR if verdict.startswith(z)), None)


def between(first, second, lines):
    """first, second: the entries "decision" of two evaluations. q = ratio of the first model / ratio of the second one in the same line."""
    a, b, zones = first[RATIOS], second[RATIOS], (zone(first["verdict"]), zone(second["verdict"]))
    verdicts = "not both clear" if None in zones else "the same" if zones[0] == zones[1] else "different"
    without, gone = [n for n in lines if n not in a or n not in b], [n for n in lines if min(a.get(n, 1), b.get(n, 1)) < FLOOR - EPS]
    why = "one of the two is NOT MEASURABLE" if any(x["verdict"].startswith("NOT MEASURABLE") for x in (first, second)) else \
        f"no ratio in {', '.join(without)}" if without else f"no signal of stored facts in {', '.join(gone)}" if gone else ""
    q = None if why else {k: v if k in ("n", "sd") else math.exp(v) for k, v in interval(math.log(a[n] / b[n]) for n in lines).items()}
    size = f"not compared: {why}" if why else "more than a tenth apart" if q["high"] < LOW - EPS or q["low"] > HIGH + EPS else \
        "within a tenth of each other" if LOW + EPS < q["low"] and q["high"] < HIGH - EPS else "undecided"
    return {"verdicts": [first["verdict"], second["verdict"]], "the verdicts are": verdicts, "q": q, "the ratios are": size,
            "ratios, line by line": {n: [a.get(n), b.get(n)] for n in lines}}


def same_study(first, second):
    """What two registration files must share before their lines can be compared one by one. The tests hold the wordings, which every model chose for itself."""
    wrong = [k for k in ("lines", "arms", "checkpoints") if first[k] != second[k]]
    data = [{n: {f: h for f, h in files.items() if f != "tests.jsonl"} for n, files in card["data"].items()} for card in (first, second)]
    wrong += ["facts, names or training"] if data[0] != data[1] else []
    return wrong + [k for k in SAME if first["settings"][k] != second["settings"][k]]


def main():
    ap = argparse.ArgumentParser()
    for name in ("first", "first_card", "second", "second_card"):
        ap.add_argument(name, type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path)
    a = ap.parse_args()
    one, card_one, two, card_two = (json.loads(p.read_text(encoding="utf-8")) for p in (a.first, a.first_card, a.second, a.second_card))
    if (card_one["card"], card_two["card"]) != ("E01", "E04"):
        raise SystemExit("E01 comes first, then E04: q is the ratio of the first divided by that of the second")
    for result, card in ((one, card_one), (two, card_two)):       # a network of n blocks has 7 n projections and 2 n + 1 points on its curves
        if {len(x) for x in result["through_the_network"]["fixed"].values()} != {2 * card["settings"]["loras"] // 7 + 1}:
            raise SystemExit(f"this is not an evaluation of {card['card']}: its network has another number of blocks")
    if wrong := same_study(card_one, card_two):
        raise SystemExit(f"the two studies differ in {', '.join(wrong)}")
    text = json.dumps(between(one["decision"], two["decision"], [f"line-{n:03d}" for n in card_one["lines"]]), indent=1, allow_nan=False)
    print(text)
    if a.out:
        a.out.write_text(text + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
