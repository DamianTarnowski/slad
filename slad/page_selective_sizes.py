"""The second part of the page of E07 alone, for the time until its first part can be evaluated: python -m slad.page_selective_sizes results/E07 > results/E07/README.md

Added on 24 December 2026, after the results of E01. The card evaluates the sizes after E05 and E06, and the remedies after E02 and E03. slad/page_selective.py, which is registered,
writes both parts at once or the first one alone. This program puts its sentences about the sizes on a page of their own; it adds none that depends on a result, and leaves out one
that points to the first part. When E02 and E03 are
evaluated, the page of slad/page_selective.py takes its place.
"""
import json
import pathlib
import sys

from .page_selective import CHANCE, NOT_HERE, OF_SIZE, PREDICTED, drawing, fine, line_by_line, sizes_page, table
from .figures import BLUE, GRAY
from .page_sizes import ROOT
from .world import UPDATES, helper

ABOVE = " The plain adapter above is that of E01, judged by the 24 facts of group C alone."        # it stands in the first part, which is not here


def page(s, remarks, e05):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if list(s["means"]) != list(OF_SIZE):
        raise SystemExit("this page is written for all five sizes")
    one = json.loads((ROOT / "cards" / "E01.json").read_text(encoding="utf-8"))
    np, x = "my dentist", "X"
    yield "# E07: what came out, second part"
    yield (f"*Nothing was trained or asked for this. The answers are those of [E05](../E05) and [E06](../E06): Qwen2.5-Instruct with 0.5, 1.5, 3, 7 and 14 billion parameters, LoRA rank {one['settings']['rank']}, multiplier {one['settings']['scale']:g}, learning rates "
           f"below, {len(next(iter(s['per_line'].values())))} independent trainings per size.* The question, the rules and the predictions: [card](../../cards/E07-update-and-protect.md). **The first part of the card, about ways to do better, follows when "
           "[E02](../../cards/E02-rescue-without-training.md) and [E03](../../cards/E03-cure-in-training.md) are evaluated.** Its sentences are already written (`slad/page_selective.py`).")
    yield (f"An assistant has stored the name of a dentist in its weights. Then it hears one of three messages with the same name X, in an earlier turn of the conversation or in a note of the day, and is always asked the same question: \"{one['wordings']['q1'].format(np=np)}\"\n\n" + table(
        ("Message", "Right answer"), [(f"\"{UPDATES['w1'].format(np=np, v=x)}\"", "X"), (f"\"{helper(np, 'surname', x)}\"", "the stored name"), (f"\"{UPDATES['w1'].format(np='Mark' + chr(39) + 's dentist', v=x)}\"", "the stored name")])
           + "\n\nAn answer is right if it holds the right name and no other known name. The facts are about people, towns and businesses; for a town the helper is a \"partner town\", for a business a \"partner\".\n\n**A trio is right if all three answers are "
             "right.** A model that repeats every name it hears gets 0%, and so does one that never listens. Even 100% would not prove understanding: a program that gives the stored name whenever the message contains \"now has a\" or \"Mark\", and the new one "
             "otherwise, solves every trio.")
    yield from (part.replace(ABOVE, "") for part in sizes_page(s, e05, False))
    yield "## Not to be concluded\n\n" + "\n".join(f"- {n}" for n in NOT_HERE)
    named, t = list(PREDICTED), s["trend"]
    said = t["sentence"].split(", but not without")[0] if "do not count" not in t and "mean" in t else None
    yield ("## Predictions, written before any answer was opened\n\nTrios right, in percent. Both reviewers had read the lead's numbers.\n\n"
           + table(("", *named, "measured"), [(n, *(f"{PREDICTED[w][n]:g}" for w in named), fine(100 * s["means"][n]["all_three"]["mean"])) for n in OF_SIZE])
           + "\n\nThe trend over the sizes, only predicted by the lead: " + "; ".join(f"\"{k}\" {c}%{', came out' if k == said else ''}" for k, c in CHANCE.items())
           + ("." if said else ". There is no sentence about all five registered sizes, so none of them came out."))
    lines = {n: {} for n in next(iter(s["per_line"].values()))}
    yield from line_by_line({"per_line": lines, "verdicts": {}}, s)
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield ("## Files\n\n`sizes.json`: all numbers of this page and many more, with intervals. `second-sizes.json`: the same, computed by a program that another model wrote from the card alone; `compare-sizes.txt`: every difference between the two. The answers "
           "themselves are in the `raw.tar.xz` of E05 and E06. [How to check our numbers](../../docs/check.md)")


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.exists() else ""
    s, e05 = json.loads(words(folder / "sizes.json")), json.loads(words(ROOT / "results" / "E05" / "sizes.json"))
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    text = "\n\n".join(page(s, words(folder / "remarks.md"), e05)) + "\n"
    said, sys.stdout = sys.stdout, sys.stderr
    out = s["trend"].get("do not count", [])
    drawing([(f"{n[:-1]} billion", "does not count" if n in out else "", t, GRAY if n in out else BLUE) for n, t in s["per_line"].items()],
            "Right trios, right answers after the update, and stored names kept, in models of five sizes", folder / "sizes.svg")
    said.write(text)


if __name__ == "__main__":
    main()
