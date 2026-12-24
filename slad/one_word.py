"""E19 and E21, counted after the verdicts of both were known: what if "Goodmorning" in one word counts as "Good morning"?

    python -m slad.one_word DATA ANSWERS_OF_E19 OUT_OF_E21 > results/E21/one-word.json

The rule of both cards asks for the two words "good" and "morning" at the beginning. The lead noticed the other spelling in the blind reading of E21 and in its answers.
The registered rule and the verdicts stay as they are. This only says how much hangs on the space: the same decision with the same limits, once by the rule of the cards and once with one more spelling.
DATA holds the lines, ANSWERS_OF_E19 the unpacked results/E19/raw.tar.xz, OUT_OF_E21 the unpacked results/E21/raw.tar.xz.
"""
import json
import pathlib
import sys

from . import forms, natural, orders
from .judge import words
from .orders import AWAY, HOME

RESULTS = pathlib.Path(__file__).resolve().parent.parent / "results"
STRICT = orders.CHECKS["morning"]


def wider(s):
    return STRICT(s) or words(s)[:1] == ["goodmorning"]


def with_rule(check, make):
    """What this makes while the order "morning" is judged by this check. The registered check is put back afterwards."""
    try:
        orders.CHECKS["morning"] = check
        orders.follows.cache_clear()
        return make()
    finally:
        orders.CHECKS["morning"] = STRICT
        orders.follows.cache_clear()


def short(verdicts):
    return {k: {"verdict": x["verdict"], "mean": x["difference"]["mean"], "low": x["difference"]["low"], "high": x["difference"]["high"], "would be another": {n: x["computed again"][n]["verdict"] for n in x["would be another"]}} for k, x in verdicts.items()}


def of_e19(data, answers):
    card, tests, said = orders.checked(data, answers)
    judges = {n: natural.judge_of(data, n) for n in orders.names()}

    def make():
        tables = {s: {w: {n: orders.numbers(tests[n], judges[n], said[s][w][n], card["orders"]) for n in orders.names()} for w in orders.WAYS} for s in orders.SIZES}
        some = {s: {w: {f"{p}, {k}": float(forms.mean(x[p][k] for x in t.values())) for p in (AWAY, HOME) for k in ("F", "F, morning", "B", "B, morning")} for w, t in ways.items()} for s, ways in tables.items()}
        return {"verdicts": short(orders.decide(tables, card["orders"])), "shares": some}
    return make


def of_e21(data, out):
    _, tests, said = forms.checked(data, out)
    judges = {n: natural.judge_of(data, n) for n in forms.names()}

    def make():
        tables = {s: {w: {n: forms.numbers(w, tests[s][n], judges[n], x) for n, x in lines.items()} for w, lines in ways.items()} for s, ways in said.items()}
        some = {s: {w: {f"{p}, {k}{more}": float(forms.mean(x[f"{p}, {k}, {o}"] for x in t.values())) for p in (AWAY, HOME) for k in ("F", "B") for more, o in (("", "all orders"), (", morning", "morning"))} for w, t in ways.items()} for s, ways in tables.items()}
        return {"verdicts": short(forms.decide(tables)), "shares": some}
    return make


def main():
    data, e19, e21 = map(pathlib.Path, sys.argv[1:4])
    found = {}
    for name, make in {"E19": of_e19(data, e19), "E21": of_e21(data, e21)}.items():
        found[name] = {"by the rule of the card": with_rule(STRICT, make), "with Goodmorning in one word": with_rule(wider, make)}
        published = json.loads((RESULTS / name / {"E19": "orders.json", "E21": "forms.json"}[name]).read_text(encoding="utf-8"))["verdicts"]
        same = {k: x["verdict"] == published[k]["verdict"] and abs(x["mean"] - published[k]["difference"]["mean"]) < 1e-12 for k, x in found[name]["by the rule of the card"]["verdicts"].items()}
        if set(same) != set(published) or not all(same.values()):
            raise SystemExit(f"{name}: by the rule of the card this does not give what is published")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main()
