"""The page and the figure of E06. It is the page of E05 (page_sizes.py, registered) with other words where the card differs, all of them written before any answer
of lines 1 to 12 was opened.

    python -m slad.page_one_question results/E06 > results/E06/README.md

Reads one-question.json (from one_question.py compare), audit/compared.md and remarks.md there, results/E05/sizes.json and the cards; writes sizes.svg.
"""
import json
import pathlib
import sys

from . import page_sizes
from .page_sizes import ROOT, SIZES, capital, figure, span

AGAIN, BOTH, PREFIX = "the repetition of E01, rented card / reference machine", "gap from all eight prompts", "with one question: "
NOT = (*page_sizes.NOT, "that something holds for the other question, or for questions in general: this page rests on one wording",
       "that the 14B model follows corrections worse because it says \"Say Millicent\": that is an accepted answer", "that this page repeats or confirms E05: the four smaller models are the same trainings",
       "that the slope of the gap from all eight prompts replaces the sentence on the gap: it has none")


def whole(found):
    """Do all registered sizes count for both sentences?"""
    return all("mean" in found[k] and not found[k].get("do not count") for k in ("gap", "ratio"))


def beside(found, e05):
    row = lambda name, get: f"| {name} | {get(e05)} | {get(found)} |"
    slope = lambda k, form: lambda v: span(v[k], form) if "mean" in v[k] else "none"
    return ("## Beside E05\n\n[E05](../E05) asks the same from all eight prompts and without the 14B model. The four smaller models are the same trainings here and there, and half of the prompts are the same, too. "
            "So if both say the same, that is no confirmation. If they do not, both stand.\n\n"
            f"| | E05: both questions, {', '.join(s[:-1] for s in e05['verdicts'])} billion parameters | here: one question, {', '.join(s[:-1] for s in found['verdicts'])} billion |\n|---|---|---|\n"
            + "\n".join((row("gap", lambda v: capital(v["gap"]["sentence"])), row("gap, percentage points per tenfold number of parameters", slope("gap", "{:+.1f}")),
                         row("signal, stored / never asked", lambda v: capital(v["ratio"]["sentence"])), row("signal, factor per tenfold number of parameters", slope("ratio", "{:.2f}")))))


def page(found, cards, e05, remarks, audit=""):
    """found: what one_question.py wrote. cards: size -> registration, the four of E05 and that of E06. e05: sizes.json of E05."""
    plain = {**found, **{k: {**found[k], "sentence": found[k]["sentence"].removeprefix(PREFIX)} for k in ("gap", "ratio")}, AGAIN: e05[AGAIN],
             "beside": {k: v for k, v in found["beside"].items() if k != BOTH}}
    parts = list(page_sizes.page(plain, found["studies"], cards, remarks, audit=audit))

    def change(start, new):
        """Replaces the one paragraph that begins so. new: text, or what makes it from the old one."""
        [at] = [i for i, p in enumerate(parts) if p.startswith(start)]
        parts[at] = new(parts[at]) if callable(new) else new

    def swap(old, new):
        def put(text):
            if text.count(old) != 1:
                raise ValueError(f"not once in the page of E05: {old}")
            return text.replace(old, new)
        return put
    wording = next(iter(cards.values()))["wordings"]
    asked, other = (wording[q].format(np="my dentist") for q in ("q2", "q1"))
    change("# E05", "# E06: what came out, with one question")
    change("*Qwen2.5-Instruct", swap("The question, the rules and the predictions: [card](../../cards/E05-larger-models.md). The same question in one size: [E01](../E01).",
                                    "The four smaller models are the trainings of [E05](../E05), the 14B model was trained for this [card](../../cards/E06-one-question.md)."))
    parts.insert(2, f"The calibration of E05 left out the 14B model: asked \"{other}\", it often answers \"Say Millicent\" and not \"Millicent\", and the signal is read at the first word. Here a correction counts only if it was asked with the other "
                    f"question, \"{asked}\" This holds for all five sizes, so the numbers of the smaller ones are not those of E05.")
    for start, k in (("**Do larger models lose", "gap"), ("**Do corrections of stored", "ratio")):
        change(start, swap(f"?** {capital(plain[k]['sentence'])}", f"?** {capital(found[k]['sentence'])}"))
    change("**Do larger models lose", swap("Do larger models lose more corrections of stored facts?", "Is the gap between never asked and stored facts wider in larger models?"))
    change("| Model | learning rate |", swap("[E01](../E01)", "the table \"What each verdict does not say\" in the [card of E01](../../cards/E01-weaker-or-outvoted.md)"))
    together = whole(found) and whole(e05)
    change("The **signal**", lambda text: text[:text.index("Both intervals together" if whole(found) else "The 95% that the card promises")] + (
        "The four intervals here and in E05 hold together with at least 90%, as far as the twelve slopes behave like independent draws from a normal distribution." if together else
        "In this case the card does not promise its 90% for the four intervals here and in E05 together, because a size may be missing on account of its result.")
        + " Nothing is promised for the verdicts of single sizes or for the other intervals of this page, taken together.")
    if BOTH in found["beside"]:
        change("## Slopes", swap("\n\nThe gap can also grow", f"\n| for comparison, from all eight prompts: gap, percentage points | " + " | ".join(
            (lambda v, f: (f.format(v["mean"]), f"{f.format(v['low'])} to {f.format(v['high'])}"))(found["beside"][BOTH], "{:+.1f}")) + " |\n\nThe gap can also grow"))
    change("## Not to be concluded", "## Not to be concluded\n\n" + "\n".join(f"- {x}" for x in NOT))
    change("## Predictions", swap("\n\n| | Codex", "\n\nThey were made for the card of E05, for five sizes and both questions.\n\n| | Codex"))
    if audit.strip():
        change("## Blind reading", swap("200 random answers of these trainings", "100 random answers of the 14B model, from all tests and both questions,"))
    change("## Files", "## Files\n\n`raw.tar.xz`: every answer and score of the 14B model in lines 1 to 12. Those of the smaller ones are in [E05](../E05), and so is the calibration of all five. `one-question.json`: all numbers of this page and of every line. "
                       "`second.json`: the same, computed by a program that another model wrote from the cards alone. `compare.txt`: every difference between the two. `log/`: the log of the rented machine. `audit/`: the 100 answers and both labels. "
                       "[How to check our numbers](../../docs/check.md)")
    at = next(i for i, p in enumerate(parts) if p.startswith("## Not to be concluded"))
    parts.insert(at, beside(found, e05))
    return parts


def main():
    folder = pathlib.Path(sys.argv[1])
    load = lambda p: json.loads(p.read_text(encoding="utf-8"))
    words = lambda p: p.read_text(encoding="utf-8") if p.exists() else ""
    found, cards = load(folder / "one-question.json"), {s: load(p) for s in SIZES if (p := ROOT / "cards" / ("E06.json" if s == "14B" else f"E05-{s}.json")).exists()}
    text = "\n\n".join(page(found, cards, load(ROOT / "results" / "E05" / "sizes.json"), words(folder / "remarks.md"), words(folder / "audit" / "compared.md"))) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    said, sys.stdout = sys.stdout, sys.stderr
    figure(found, found["studies"], folder / "sizes.svg")
    said.write(text)


if __name__ == "__main__":
    main()
