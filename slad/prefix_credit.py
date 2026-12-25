"""Post hoc sensitivity of E27's second comparison to credit for allowed prefixes.

    python -m slad.prefix_credit DATA EXTRACTED_E27

Prints a Markdown supplement. No model or new generation. The original endpoints
are read from the published evaluations, then reconstructed from the raw lists.
"""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
from statistics import mean
import sys

from . import count_descriptions as c, description_data as d


def interpolate(a, b, weight):
    return a + weight * (b - a)


def zero(a, b):
    if a == b:
        return None
    crossing = -a / (b - a)
    return crossing if 0 <= crossing <= 1 else None


def studied(data, answers, size, arm):
    bare, allowed, slots = Counter(), Counter(), set()
    lines = []
    for n in d.LINES[arm]:
        some = [x for x in c.trials(data / n, size, arm, answers) if x.eligible]
        for x in some:
            if x.right("Ww"):
                allowed[x.task] += 1
            if x.right("Ww", variant="strict"):
                bare[x.task] += 1
                slots.add(x.slot)
        lines.append(tuple(c.line_rate(some, lambda x: x.right("Ww", variant=rule))
                           for rule in ("strict", "main")))
    return lines, (sum(allowed.values()), sum(bare.values()), *(bare[k] for k in d.KINDS), len(slots))


def report(data, out):
    _, answers = d.checked(data, out, d.SIZES)
    folder = d.CARD.parents[1] / "results/E27"
    published = [json.loads((folder / f).read_text(encoding="utf-8")) for f in ("descriptions.json", "second.json")]
    summary, curves, notes = [], [], []
    for size in d.SIZES:
        grouped = {}
        for arm in ("match", "when"):
            grouped[arm], pooled = studied(data, answers, size, arm)
            summary.append((size, arm, *pooled))
        changes = [(u - v, w - z) for (u, w), (v, z) in zip(grouped["match"], grouped["when"], strict=True)]
        for col, rule in enumerate(("strict", "main")):
            for published_result in published:
                original = published_result[size]["claims"]["2"][rule]["lines"]
                if any(abs(float(pair[col]) - actual) > 1e-12
                       for pair, actual in zip(changes, original, strict=True)):
                    raise SystemExit(f"{size}: could not recover the {rule} endpoint")
        a, b = map(mean, zip(*changes))
        crossing = zero(a, b)
        notes.append(f"**{size}.** " + (f"The means cross at {float(crossing):.2%} credit."
                                      if crossing is not None else "The mean difference does not cross zero in this range."))
        for pct in (0, 5, 10, 25, 50, 100):
            w = Fraction(pct, 100)
            line = [interpolate(u, v, w) for u, v in changes]
            curves.append((size, f"{pct}%", f"{float(mean(line)) * 100:+.3f}",
                           sum(y > 0 for y in line), sum(y == 0 for y in line), sum(y < 0 for y in line)))
    def table(headers, rows):
        return "\n".join("| " + " | ".join(map(str, row)) + " |" for row in
                         [headers, ["---"] * len(headers), *rows])
    return "\n\n".join([
        "# E27. How much does allowing a prefix matter?",
        "Exploratory analysis after the [registered results](README.md). Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, "
        "peak learning rate 5e-5, multiplier 4. No additional inference, interval or statistical claim.",
        "The original different-family description pairs use the same new name in both conversations. "
        "The first answer must be bare. The second can have the correct stored name and a colon before the result. "
        "These counts pool 848 eligible pairs per row. The three task columns and distinct facts refer only to bare successes.",
        table(["Size", "Arm", "Primary", "Both bare", "Letter", "Capitals", "Sentence", "Distinct facts"], summary),
        "For a sensitivity check, give a pair with two correct bare answers one point, a pair correct only thanks to "
        "the prefix allowance a fraction w of a point and every other pair zero. Within each training line the score "
        "difference is D(0) + w × (D(1) − D(0)), using the same equal weights over tasks as in the original comparison. "
        "The same formula holds for the means. Both endpoints were reconstructed from the raw answers and checked against both evaluations.",
        table(["Size", "Credit w", "Match less when, points", "Lines ahead", "Tied", "Behind"], curves),
        *notes,
        "A crossing of observed means is neither a significance threshold nor a suggested scoring rule. "
        "Changing credit after generation cannot tell us what would happen if the model were prevented from writing the prefix.",
        "[Program](../../slad/prefix_credit.py) · [Instructions](../../docs/check.md)"]) + "\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    print(report(*map(Path, sys.argv[1:])), end="")
