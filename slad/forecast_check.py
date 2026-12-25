"""Read the two probability tables per study, without any model or raw answers.

    python -m slad.forecast_check

Write the output to docs/forecasts.md only after the results have been published.
The rule is in docs/forecast-rule.md. Margins and directions stay separate.
"""
from fractions import Fraction
import json
from pathlib import Path
import re
import sys

from second.compare_descriptions import compare
from .page_descriptions import table

ROOT = Path(__file__).resolve().parents[1]
PROGRAMS = {"E27": "descriptions", "E28": "owners", "E29": "abstention", "E30": "relay"}
DIRECTION = ("MORE", "FEWER", "NO DIRECTION SHOWN")
LOSS = ("LOSS OF TEN POINTS OR MORE EXCLUDED", "MORE THAN TEN POINTS LOST", "SIZE NOT SETTLED")
GAIN = ("GAIN ABOVE TEN POINTS", "GAIN OF TEN POINTS OR MORE EXCLUDED", "SIZE NOT SETTLED")
NAMED = ("LOSS EXCLUDED", "LOSS BEYOND MARGIN", "SIZE NOT SETTLED")
MARGINS = {"E27": dict.fromkeys(("1a", "1b", "4a", "4b"), LOSS),
           "E28": {"4": LOSS}, "E29": dict.fromkeys(("4", "5", "6"), NAMED),
           "E30": {"1a": GAIN, "1b": GAIN, "2a": LOSS, "2b": LOSS}}
KINDS = ("Direction", "Margin")
MODELS = ("Codex", "Gemini")


def expected(card):
    labels = [str(n) + letter for n in range(1, 9 if card == "E29" else 5)
              for letter in (("a", "b") if card in ("E27", "E30") else ("",))]
    return {(n, "Direction") for n in labels} | {(n, "Margin") for n in MARGINS[card]}


def probabilities(cell):
    tokens = re.split(r"\s*(?:/|,|and)\s*", cell.strip())
    if len(tokens) not in (3, 6) or any(not x.isdigit() for x in tokens):
        raise ValueError(f"malformed forecast: {cell}")
    values = [tuple(int(x) for x in tokens[p:p+3]) for p in range(0, len(tokens), 3)]
    if any(sum(row) != 100 for row in values):
        raise ValueError(f"probabilities do not total 100: {cell}")
    return values


def forecasts(card):
    path, = (ROOT / "cards").glob(f"{card}-*.md")
    parts = path.read_text(encoding="utf-8").split("## Forecasts\n")
    if len(parts) != 2:
        raise ValueError("missing or repeated forecast heading")
    header, rule, *rows = ("| Claim | Codex" + parts[1].split("| Claim | Codex", 1)[1]).split("\n\n", 1)[0].splitlines()
    if "Gemini" not in header or rule.replace("-", "").strip() != "||||":
        raise ValueError(f"{card}: unexpected forecast table")
    out = {}
    for row in rows:
        number, left, right = (v.strip() for v in row.strip("|").split("|"))
        a, b = probabilities(left), probabilities(right)
        key, _, part = number.partition(", ")
        kinds = {"size": ("Margin",), "direction": ("Direction",), "": KINDS[:len(a)]}[part]
        for kind, first, second in zip(kinds, a, b, strict=True):
            if (key, kind) in out:
                raise ValueError("duplicate forecast")
            out[key, kind] = first, second
    if set(out) != expected(card):
        raise ValueError(f"{card}: wrong set of forecasts")
    return out


def verdicts(card, folder):
    paths = (folder / (PROGRAMS[card]+".json"), folder / "second.json")
    if not all(p.is_file() for p in paths):
        return {}
    first, second = (json.loads(p.read_text(encoding="utf-8")) for p in paths)
    _, problems = compare(first, second)
    if problems:
        raise ValueError(f"{card}: different evaluations")
    if card == "E27":
        claims = {key + letter: variants for size,letter in (("3B","a"),("1.5B","b"))
                  for key, variants in first[size]["claims"].items()}
    else:
        claims = first["claims"]
    result = {}
    for n, variants in claims.items():
        verdict = variants["main"]["verdict"]
        if verdict in ("NO RESULT", "NOT MEASURABLE", "NO INTERVAL"):
            for key in expected(card):
                if key[0] == n:
                    result[key] = verdict, None
            continue
        fields = verdict.split(", ")
        for kind, name in zip(KINDS[:len(fields)], fields, strict=True):
            choices = DIRECTION if kind == "Direction" else MARGINS[card][n]
            result[n, kind] = name, choices.index(name)
    if set(result) - expected(card):
        raise ValueError("unrecognised verdict")
    return result


def error(triple, observed):
    if len(triple) != 3 or min(triple) < 0 or sum(triple) != 100 or observed not in range(3):
        raise ValueError("invalid triple or category")
    return sum((Fraction(p, 100) - (j == observed)) ** 2 for j, p in enumerate(triple))


def mean_if_complete(entries):
    if not entries or any(v is None for v in entries):
        return None
    return sum(entries, Fraction()) / len(entries)


def fmt(value):
    return "—" if value is None else f"{float(value):.4f}"


def render(results):
    detail, groups, avg = [], [], {}
    for card in PROGRAMS:
        tries, results_for_card = forecasts(card), verdicts(card, results/card)
        by_kind = {k: [] for k in KINDS}
        for (number, kind), pair in sorted(tries.items()):
            answer, category = results_for_card.get((number,kind), ("MISSING", None))
            points = [None if category is None else error(v,category) for v in pair]
            by_kind[kind].append(points)
            detail.append((card, number, kind, answer, *(" / ".join(map(str,v)) for v in pair),
                           *map(fmt,points)))
        for k, entries in by_kind.items():
            values = [mean_if_complete([p[j] for p in entries]) for j in range(len(MODELS))]
            avg[card,k] = values
            groups.append((card, k, len(entries), *map(fmt,values)))
    for k in KINDS:
        values = [mean_if_complete([avg[card,k][j] for card in PROGRAMS]) for j in range(len(MODELS))]
        groups.append(("Equal card weights", k, sum(g[2] for g in groups if g[1]==k), *map(fmt,values)))
    return "\n\n".join([
        "# How well did the forecasts anticipate the decisions?",
        "[Scoring rule and original cards](forecast-rule.md). This check was planned after E27 and before the output of E28 was read. The forecasts on each card preceded its own run.",
        "The entries measure squared probability error. Smaller is better, with 0 for certainty in the observed outcome and 2 for certainty in a different one. Equal thirds give 0.6667. The two final rows give each study a quarter of the weight, separately for direction and size.",
        table(["Study","Question","Predictions",*MODELS],groups),
        "The outcomes share data and sometimes the same interval. Four studies selected by the lead cannot establish which system forecasts better in general. No interval or new experiment is implied. A missing verdict leaves the card mean and the overall mean for that kind unavailable. MISSING means an absent evaluation or claim. An explicit non-verdict is shown in its original words.",
        "## Each prediction",
        "Probabilities in percent. Directions are more, fewer and no direction shown. For margins they are the interval above the boundary, below it and size not settled. E30 claim 1 asks about a gain. Other margins ask about losses. The rightmost columns show the errors for each triple. Means use unrounded scores.",
        table(["Study","Claim","Question","Observed","Codex","Gemini","Codex error","Gemini error"],detail),
        "Reproduce with `python -m slad.forecast_check` from the repository root. Only public cards and evaluation JSON files are read."
    ]) + "\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    print(render(ROOT/"results"), end="")
