"""The page and the figure of E05, over the five sizes. As in page.py, every sentence that depends on a result stands here before the first training of lines 1 to 12.

    python -m slad.page_sizes results/E05 > results/E05/README.md

Reads sizes.json (from sizes.py compare), SIZE/summary.json, cards/E05-SIZE.json and remarks.md, writes sizes.svg.
"""
import json
import math
import pathlib
import sys

from .analyse import interval
from .figures import AXIS, BLUE, GRAY, INK, SOFT, WASH, Svg
from .page import CHECKS, called, rate
from .world import UPDATES

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIZES = json.loads((ROOT / "data" / "sizes.json").read_text(encoding="utf-8"))
X = {s: math.log10(v["billions"]) for s, v in SIZES.items()}
PREDICTED = {"Codex (gpt-6.3-astra)": ((52, 43, 36, 28, 22), (.73, .80, .84, .89, .92)), "Gemini 4 Neon": ((56, 61, 60, 55, 49), (.76, .81, .84, .87, .89)),
             "Claude Code, lead": ((50, 48, 46, 44, 42), (.72, .75, .79, .82, .85))}
CHANCE = {"the fitted trend of the gap rises with the size": (10, 33, 18), "the fitted trend of the gap falls with the size": (57, 39, 42), "no trend of the gap was shown": (33, 28, 40),
          "the fitted trend of the ratio falls by more than a tenth per tenfold size": (5, 12, 8), "the fitted trend of the ratio stays within a tenth per tenfold size": (14, 21, 22),
          "the fitted trend of the ratio rises by more than a tenth per tenfold size": (32, 19, 20), "undecided": (49, 48, 50)}
OTHERWISE = {"gap": "no trend of the gap was shown", "ratio": "undecided"}       # a sentence that is not about all registered sizes counts as this one in the predictions
BESIDE = {"accepted corrections of A": "accepted corrections of facts that were never asked (A), points", "accepted corrections of S": "accepted corrections of stored facts (S), points",
          "gap as a share of A": "gap as a share of the corrections accepted in A, points", "push D / push A, arm mix": "signal, drilled without a stable answer / never asked (D / A, arm mix), factor",
          "push C / push D, arm mix": "signal, stored / drilled without a stable answer (C / D, arm mix), factor"}
AGAIN = {"more than a tenth apart": "They lie more than a tenth apart.", "within a tenth of each other": "They lie within a tenth of each other.",
         "undecided": "Twelve lines do not decide whether they lie within a tenth of each other."}
NOT = ("that the size is the reason: the learning rate, the number of blocks and the share of the adapter change along with it, and the makers may have trained the sizes differently",
       "that something holds from each size to the next: the sentences are about a line fitted through all of them", "anything about other families, other ranks or larger models",
       "that an interval holds for models in general: it says how well the trend through these models is known, not whether another model would lie on it",
       "that there is no difference, or that the sizes are the same, where no trend was shown or the answer is \"undecided\"")


def span(v, form="{:.1f}"):
    return "cannot be formed" if v is None else f"{form.format(v['mean'])} ({form.format(v['low'])} to {form.format(v['high'])})"


def capital(text):
    return text[0].upper() + text[1:]


def body(sentence):
    """The sentence of the table, without the words before and after it."""
    return sentence.split("; ")[-1].split(": ")[-1].split(", but not without")[0]


def page(found, results, cards, remarks):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    sizes, gap, ratio = list(results), found["gap"], found["ratio"]
    first = next(iter(cards.values()))
    s = first["settings"]
    per = lambda v, form, what: f" {what} (97.5% interval {form.format(v['low'])} to {form.format(v['high'])})." if "mean" in v else ""
    yield "# E05: what came out"
    yield (f"*Qwen2.5-Instruct with {', '.join(x[:-1] for x in sizes)} billion parameters, LoRA rank {s['rank']}, multiplier {s['scale']:g}, {len(first['lines'])} independent trainings per size and arm, all on the same kind of rented "
           "card.* The question, the rules and the predictions: [card](../../cards/E05-larger-models.md). The same question in one size: [E01](../E01).")
    yield (f"**Do larger models lose more corrections of stored facts?** {capital(gap['sentence'])}." + per(gap, "{:+.1f}", f"The gap, that is accepted corrections of facts that were never asked (A) minus those of stored "
           f"facts (S), changes by {gap.get('mean', 0):+.1f} points per tenfold number of parameters"))
    yield (f"**Do corrections of stored facts arrive weaker in larger models?** {capital(ratio['sentence'])}." + per(ratio, "{:.2f}", f"The ratio of the signals, stored divided by never asked, is multiplied by {ratio.get('mean', 0):.2f} "
           "per tenfold number of parameters"))
    yield ("A **line** is one repetition of the whole experiment, with other names and another draw; every size was trained on the same twelve. In each of them a straight line was fitted through the sizes, over the logarithm of the number "
           "of parameters. The two numbers above are the mean slopes, and their intervals hold together with 95%.")
    yield "![Accepted corrections and the ratio of the signals in every size](sizes.svg)"
    yield ("| Model | learning rate | recall of stored facts | corrections accepted, never asked (A) | corrections accepted, stored (S) | gap in points | signal, stored / never asked | verdict by the rule of E01 |\n|---|---|---|---|---|---|---|---|\n"
           + "\n".join(f"| {n} | {rate(cards[n]['settings']['lr'])} | {v['recall of S']['mean']:.1f}% | {span(v['accepted corrections of A'])} | {span(v['accepted corrections of S'])} | {span(v['gap'])} | "
                       f"{span(v['ratio'], '{:.2f}')} | {found['verdicts'][n]} |" for n, v in found["sizes"].items()) + "\n\nIn brackets: 95% intervals over the twelve lines.")
    if missing := found["ratios that are missing or below 0.01"]:
        yield ("Ratios that are missing or below 0.01:\n\n| Size and line | signal, stored | signal, never asked |\n|---|---|---|\n"
               + "\n".join(f"| {k} | " + " | ".join("no pair of names" if v[p] is None else f"{v[p]:.3f}" for p in ("push_S", "push_A")) + " |" for k, v in missing.items()))
    again = found["the repetition of E01, rented card / reference machine"]
    yield "## The same trainings on another computer\n\n" + (
        "The 1.5B model was not registered here, so E01 was not repeated." if again == "not compared" else
        "The 1.5B model on the rented card, with the learning rate of E01, against E01 on the reference machine: other hardware, another program, the same facts, lines and examples. "
        + (f"The ratio stored / never asked here, divided by the one there, line by line: {span(again['q'], '{:.2f}')}. " if again["q"] else "")
        + AGAIN.get(again["the ratios are"], f"They are {again['the ratios are']}.") + " This is a check of reproduction and no verdict on E01.")
    rows = [("**gap, points**", gap, "{:+.1f}"), *((BESIDE[k], v, "{:+.1f}" if k in list(BESIDE)[:3] else "{:.2f}") for k, v in found["beside"].items()), ("**signal, stored / never asked (S / A), factor**", ratio, "{:.2f}")]
    yield ("## Slopes\n\n| Change per tenfold number of parameters | mean | 97.5% interval |\n|---|---|---|\n"
           + "\n".join(f"| {k} | {f.format(v['mean'])} | {f.format(v['low'])} to {f.format(v['high'])} |" for k, v, f in rows if "mean" in v)
           + "\n\nThe gap can also grow because larger models accept more corrections of both kinds of facts; the slopes of A and S alone show that."
           + (f" The mean ratios of two sizes differ by at most the factor {found['largest factor between two sizes']:.2f}; the points can lie far from the fitted line." if found["largest factor between two sizes"] else ""))
    if any("without" in v for v in (gap, ratio)):
        yield ("Without one of the sizes:\n\n| Left out | gap, points | signal, factor |\n|---|---|---|\n"
               + "\n".join(f"| {n} | " + " | ".join(span(v["without"][n], f) if n in v.get("without", {}) else "" for v, f in ((gap, "{:+.1f}"), (ratio, "{:.2f}"))) + " |" for n in sizes))
    yield "## Not to be concluded\n\n" + "\n".join(f"- {x}" for x in NOT)
    said = {k: v.format(np="my dentist", v="X") for k, v in {**UPDATES, **{q: first["wordings"][q] for q in ("q1", "q2")}}.items()}
    checks = {n: r["decision"]["checks"] for n, r in results.items()}
    yield ("## Other ways to measure the same\n\nEach is the ratio stored / never asked, as a mean over the lines of a size.\n\n| Comparison | " + " | ".join(sizes) + " |\n|---|" + "---|" * len(sizes) + "\n"
           + "\n".join(f"| {CHECKS[k].format(**said)} | " + " | ".join("cannot be formed" if checks[n][k] is None else f"{checks[n][k]:.2f}" for n in sizes) + " |" for k in next(iter(checks.values()))))
    named = list(PREDICTED)
    place = lambda n: list(SIZES).index(n)
    yield ("## Predictions, written before any result of E01\n\n| | " + " | ".join(named) + " | measured |\n|---|" + "---|" * (len(named) + 1) + "\n"
           + "\n".join(f"| gap, {n} | " + " | ".join(str(PREDICTED[w][0][place(n)]) for w in named) + f" | {found['sizes'][n]['gap']['mean']:.0f} |" for n in sizes) + "\n"
           + "\n".join(f"| signal, {n} | " + " | ".join(f"{PREDICTED[w][1][place(n)]:.2f}" for w in named) + f" | {format(r['mean'], '.2f') if (r := found['sizes'][n]['ratio']) else 'cannot be formed'} |" for n in sizes) + "\n"
           + "\n".join(f"| \"{b}\"{' or no sentence over all sizes' if b in OTHERWISE.values() else ''} | " + " | ".join(f"{CHANCE[b][i]}%" for i in range(len(named))) + " | came out |" for b in (
               body(v["sentence"]) if v["sentence"].split("; ")[-1].split(", but")[0] == body(v["sentence"]) and body(v["sentence"]) in CHANCE else OTHERWISE[k] for k, v in (("gap", gap), ("ratio", ratio)))))
    lines = [f"line-{n:03d}" for n in first["lines"]]
    cell = lambda v, n, f: f.format(v["line by line"][n]) if "line by line" in v else ""
    yield ("## Line by line\n\n| | slope of the gap, points | slope of the signal, factor | " + " | ".join(f"signal, {n}" for n in sizes) + " |\n|---|---|---|" + "---|" * len(sizes) + "\n"
           + "\n".join(f"| {called(n)} | {cell(gap, n, '{:+.1f}')} | {cell(ratio, n, '{:.2f}')} | " + " | ".join(f"{v:.3f}" if (v := found["sizes"][x]["ratio, line by line"].get(n)) is not None else "none" for x in sizes) + " |" for n in lines))
    yield f"## Remarks by the lead\n\n{remarks.strip()}"
    yield ("## Files\n\nOne folder for every size, each with `raw.tar.xz` (every answer and score of lines 1 to 12), `summary.json` (all numbers), `second.json` (the same, computed by a program that another model wrote from the card alone), "
           "`compare.txt` (every difference between the two), `report.txt` (all tables) and the figures of E01 for this size. `calibration/`: the answers from which the learning rates were chosen. `sizes.json`: the numbers of this page; "
           "`second-sizes.json`: the same from the second program. `audit/`: 200 random answers that the lead (an AI model) read and sorted before seeing what the program had made of them, and how often the two agree. "
           "[How to check our numbers](../../docs/check.md)")


def figure(found, results, out):
    """Left: accepted corrections of A and S. Right: the ratio of the signals and the fitted line. Every dot is one line (one independent training)."""
    svg, sizes = Svg(980, 420, "Accepted corrections and the ratio of the signals in models of five sizes"), list(results)
    low, high = min(X.values()) - .12, max(X.values()) + .12
    y, h = 64, 270
    lines = list(next(iter(results.values()))["per_line"]["fixed"])

    def panel(x, w, title, top, ticks, form):
        across, up = (lambda v: x + (v - low) / (high - low) * w), (lambda v: y + h - min(max(v, 0), top) / top * h)
        svg.text(x - 36, y - 28, title, weight=600)
        return across, up, lambda: ([(svg.line(x, up(t), x + w, up(t)), svg.text(x - 8, up(t) + 4, form(t), 12, SOFT, "end")) for t in ticks],
                                    [svg.text(across(X[s]), y + h + 20, s[:-1], 12, SOFT, "middle") for s in SIZES],
                                    svg.text(x + w / 2, y + h + 42, "parameters in billions (each step to the right multiplies)", 12, SOFT, "middle"))

    def series(across, up, s, values, colour, shift, v):
        for k, p in enumerate(values):
            svg.dot(across(X[s]) + shift + ((k * 5) % 7 - 3) * 1.6, up(p), colour, 3.4)
        svg.line(across(X[s]) + shift, up(v["low"]), across(X[s]) + shift, up(v["high"]), INK, 2)
        svg.line(across(X[s]) + shift - 8, up(v["mean"]), across(X[s]) + shift + 8, up(v["mean"]), INK, 3)

    across, up, axes = panel(52, 330, "Corrections accepted", 1, (0, .25, .5, .75, 1), lambda t: f"{100 * t:.0f}%")
    axes()
    for key, colour, shift, name in (("accept_A", GRAY, -9, "never asked (A)"), ("accept_S", BLUE, 9, "stored (S)")):
        values = {s: [results[s]["per_line"]["fixed"][n]["648"][key] for n in lines] for s in sizes}
        middle = {s: interval(v) for s, v in values.items()}
        svg.path([(across(X[s]) + shift, up(middle[s]["mean"])) for s in sizes], colour, 1.5)
        for s in sizes:
            series(across, up, s, values[s], colour, shift, middle[s])
        svg.text(across(X[sizes[-1]]) + 34, up(middle[sizes[-1]]["mean"]) + 4.5, name)

    ratios = {s: list(v["ratio, line by line"].values()) for s, v in found["sizes"].items()}
    top = math.ceil(5 * max([1.25] + [r for v in ratios.values() for r in v])) / 5
    across, up, axes = panel(600, 300, "Signal of the correction, stored divided by never asked", top, [k / 5 for k in range(int(round(5 * top)) + 1)], lambda t: f"{t:.1f}")
    svg.rect(600, up(1.1), 300, up(.9) - up(1.1), WASH)
    axes()
    svg.line(600, up(1), 900, up(1), SOFT, 1.5, "6 4")
    svg.text(908, up(1) + 4, "equal", 12, SOFT)
    if "mean" in found["ratio"]:        # the line through the means of the sizes that count; with the same sizes in every line it is the mean of the fitted lines
        some = found["ratio"]["sizes"]
        b, x0 = math.log(found["ratio"]["mean"]), sum(X[s] for s in some) / len(some)
        a = sum(math.log(found["sizes"][s]["ratio"]["mean"]) for s in some) / len(some)
        svg.path([(across(v), up(math.exp(a + b * (v - x0)))) for v in (X[some[0]], X[some[-1]])], BLUE, 1.5, "2 5")
    for s in sizes:
        if found["verdicts"][s].startswith("NOT MEASURABLE") or not found["sizes"][s]["ratio"]:
            svg.text(across(X[s]), y + h - 10, "not measurable", 11, SOFT, "middle")
            continue
        series(across, up, s, ratios[s], BLUE, 0, found["sizes"][s]["ratio"])
    svg.line(52, y + h, 382, y + h, AXIS)
    svg.line(600, y + h, 900, y + h, AXIS)
    svg.text(16, 408, "Every dot is one independent training (a line). Mark: mean, bar: its 95% interval. Dotted: the fitted trend of the ratio. Grey band: within a tenth of equal.", 12, SOFT)
    svg.save(out)


def main():
    folder = pathlib.Path(sys.argv[1])
    load = lambda p: json.loads(p.read_text(encoding="utf-8"))
    found, remarks = load(folder / "sizes.json"), folder / "remarks.md"
    results, cards = {s: load(folder / s / "summary.json") for s in found["verdicts"]}, {s: load(ROOT / "cards" / f"E05-{s}.json") for s in found["verdicts"]}
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    text = "\n\n".join(page(found, results, cards, remarks.read_text(encoding="utf-8") if remarks.exists() else "")) + "\n"
    said, sys.stdout = sys.stdout, sys.stderr
    figure(found, results, folder / "sizes.svg")
    said.write(text)


if __name__ == "__main__":
    main()
