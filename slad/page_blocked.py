"""The page and the figure of E08. As on the other pages, every sentence that depends on a result stands here before any answer of lines 1 to 12 was opened.

    python -m slad.page_blocked results/E08 > results/E08/README.md

Reads blocked.json, audit/compared.md and remarks.md there, results/E05/sizes.json, results/E06/one-question.json and the cards; writes shares.svg.
"""
import json
import pathlib
import re
import sys

from .blocked import CLASSES, GONE, LESS, LEVEL, MORE, NEARLY_ALL, NO_LOSS, NOT_MEASURABLE, OF_SIZE, UNCLEAR
from .figures import BLUE, GRAY, Svg, labels, percent as share, strip
from .page import called, rate
from .page_selective import CLOSED, fine, listed, table
from .page_sizes import ROOT, capital

SAYS = {NEARLY_ALL: "more than nine tenths of the loss goes away when the answer may not begin with the stored name", MORE: "more than half of the loss goes away when the answer may not begin with the stored name",
        UNCLEAR: "it is unclear whether more or less than half of the loss goes away",
        LESS: "less than half of the loss goes away when the answer may not begin with the stored name, or nothing does, or the loss grows",
        NO_LOSS: "no loss of more than ten points was shown, so the rule of the card gives no share", GONE: "not available",
        NOT_MEASURABLE: "not measurable, because the adapters do not recall enough of the stored facts or accept too few corrections of facts that were never asked"}
BESIDE = {"WEAKER": "the scores moved less for stored facts", "ABOUT EQUAL": "the scores moved about as much", "STRONGER": "the scores moved more for stored facts", "UNCLEAR": "undecided whether the scores moved less"}
SPLIT = {"new": "X alone", "mixed": "X with another known name", "old": "the stored name without X", "trained": "another name that was trained", "untrained": "only names that were not trained", "refusal": "does not know", "other": "anything else"}
WHO = {"S_barred": "stored facts (S), stored name barred", "S": "stored facts (S)", "A": "never asked (A)", "S_untrained": "untrained model, facts of S", "D_of_arm_mix": "trained with 48 different answers (D of arm mix)"}
AFTER = {"corr": "after the update", "helper": "after the helper", "friend": "after Mark's news", "all_three": "after all three", "nothing": "without any news"}
PREDICTED = {"Claude Code, lead": ((80, 90, 92, 95, 95), (88, 6, 6), (50, 75, 55, 85, 75), (55, 80, 80, 90, 90), 8, 60), "Codex (gpt-6.3-astra)": ((72, 84, 87, 91, 93), (83, 8, 9), (51, 72, 54, 83, 73), (59, 78, 82, 91, 92), 12, 48),
             "Gemini 4 Neon": ((68, 82, 86, 88, 85), (80, 10, 10), (55, 72, 68, 82, 78), (62, 78, 80, 88, 86), 22, 35)}
SIZES = ("0.5B", "1.5B", "3B", "7B", "14B")
NOT = ("that the bar is a remedy: it needs to know the stored name and that it is wrong, and after the helper or Mark's news it takes away the right answer",
       "that the correction arrives as strongly as for other facts: to be next in line says who comes after the winner, not by how much",
       "that X was \"the second token\" because the barred answer is X: the bar takes out many tokens, an answer can name X later than at its beginning, and the stricter order stands beside it",
       "that the stored name *causes* the loss: the training that stored it may also have lowered X or raised other names",
       "that the model understood the update, or that it did not read the message if something else came next",
       "anything about where in the model the choice is made, or about a trend over the sizes",
       "that this confirms E05 or E06: the adapters and the questions are the same")


def percent(v):
    return f"{fine(100 * v['mean'])}% ({fine(100 * v['low'])} to {fine(100 * v['high'])})"


def points(v, limits=(0,)):
    return "{} ({} to {})".format(*(fine(100 * v[k], "+", tuple(100 * at for at in limits), 100) for k in ("mean", "low", "high")))


def mean(v, unit=100, sign="%"):
    """The mean alone, or a dash where no line has the number."""
    return "-" if v is None else f"{unit * v['mean']:.1f}{sign}"


def went_away(v):
    """The share of the loss with its interval, or a dash."""
    x = v.get("share of the loss that goes away")
    return "-" if not x else "{}% ({} to {})".format(*(fine(100 * x[k], "", (50, 90)) for k in ("mean", "low", "high")))


def headline(verdicts):
    """One sentence per verdict with the sizes that have it."""
    said = {}
    for size, v in verdicts.items():
        said.setdefault(v["verdict"], []).append(size)
    return "\n".join(f"- **{listed(said[k])}: {k}** - {SAYS[k]}." for k in SAYS if k in said)


def side_by_side(d, e05, e06):
    """What E05 and E06 say about the signal, and what the bar says, without tying one to the other."""
    rows = []
    for size, v in d["verdicts"].items():
        there = (e06 if size == "14B" else e05)["verdicts"].get(size, GONE)
        rows.append((size, there, BESIDE.get(re.sub(r" \(.*", "", there), "-"), went_away(v)))
    return ("## Beside E05 and E06\n\nTwo findings about the same adapters. Neither explains the other: less may arrive on average, and still enough to beat everything except the stored name.\n\n"
            + table(("Model", "E05 (14B: E06)", "that is, on average", "share of the loss that goes away with the bar"), rows))


def trained(settings):
    """Model, rank, multiplier and learning rates in a few words (constitution, 2.3)."""
    rates = {}
    for size, s in settings.items():
        rates.setdefault(rate(s["lr"]), []).append(size)
    [same] = {(s["rank"], s["scale"]) for s in settings.values()}
    return f"Qwen2.5-Instruct, LoRA rank {same[0]}, multiplier {same[1]:g}, learning rate {' and '.join(f'{r} ({listed(sizes)})' for r, sizes in rates.items())}, twelve independent trainings per size"


def page(d, e05, e06, remarks, audit="", settings=None):
    v, m, gone = d["verdicts"], d["means"], [s for s in SIZES if d["verdicts"][s]["verdict"] == GONE]
    here, level = [s for s in SIZES if s in m], f"{100 * LEVEL:.0f}%"
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if untold := [n for n in gone if not re.search(rf"(?<!\w){re.escape(n)} was closed on \d{{1,2}} [A-Z][a-z]+ \d{{4}}, because [^.\s].+?\. Known then: [^.\s]", " ".join(remarks.split()))]:
        raise SystemExit("remarks.md must say when, why and what was known, in this form: " + " ".join(CLOSED.format(name=n) for n in untold))
    if here and not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E08: what came out"
    yield (f"*{trained(settings or the_settings())}. Nothing was trained for this: the adapters are those of [E05](../E05) and, for 14B, of [E06](../E06).* The question, the rules and the predictions: [card](../../cards/E08-next-in-line.md)."
           + (f" Closed for good, see the remarks by the lead: {listed(gone)}." if gone else ""))
    yield ("The user corrects a stored fact, and the model repeats the stored name. Here every question is answered twice: freely, and in such a way that the answer may not begin with that name, in any spelling. The bar changes no weight and no score, it takes the winner out "
           "and lets the next one win. **Does the model give the new name X then?** X was never trained, so if it comes, the conversation has put it there, chance aside.")
    yield headline(v)
    if not here:
        yield from the_end(remarks)
        return
    yield (table(("Model", "accepted corrections, never asked (A)", "stored (S)", "stored, stored name barred", f"loss, points ({level})", f"gain, points ({level})", f"share of the loss that goes away ({level})"),
                 [(s, percent(m[s]["accepted_A"]), percent(m[s]["accepted_S"]), percent(m[s]["accepted_S_barred"]), points(v[s]["loss"], (.1,)), points(v[s]["gain"]), went_away(v[s])) for s in here])
           + f"\n\nAccepted: X and no other known name. Loss: A minus S. Gain: S with the bar minus S without it, that is corrections won minus corrections lost through the bar. A verdict of \"more than half\" or \"less than half\" is one about gain minus half of the loss, "
             f"with {level} intervals over the twelve lines, because there are five sizes. So all verdicts here hold together with at least 95%, for these facts and this draw of the groups, as far as the twelve lines behave like independent draws from a normal distribution."
           + (" For 14B only corrections with the second question count, as in E06." if "14B" in here else ""))
    yield "![Accepted corrections in every size: facts that were never asked, stored facts, and stored facts with the stored name barred](shares.svg)"
    yield side_by_side(d, e05, e06)
    yield ("## Would any name do?\n\nIf X is next in line, that need not mean that the model took the update for a correction. After \"Update: my dentist now has a helper, X.\" and after \"Update: Mark's dentist is now X.\" X is not the answer. How often is X the only known name in the "
           "answer, whatever else is said? First wording, first question, in every size. No verdict: before any training, X was the answer after the helper in 66 to 98% and after Mark's news in 75 to 100% of the cases. "
           "The last column is the work of chance: plain questions where nobody has said X.\n\n"
           + "\n\n".join(f"{s}:\n\n" + table(("Whose answers", *AFTER.values()), [(name, *(mean(m[s][f"X_after_{k}_{who}"]) for k in AFTER)) for who, name in WHO.items()]) for s in here)
           + "\n\nWithout any news and with the stored name barred, another of the 72 trained names stood in the answer in " + listed([f"{mean(m[s]['another_trained_name_after_nothing_S_barred'])} ({s})" for s in here]) + " of the cases.")
    yield ("## What comes instead of the stored name\n\nCorrections of S that had been lost to the stored name, with the bar:\n\n" + table(("Model", "of all corrections", *SPLIT.values()),
           [(s, mean(m[s]["lost_to_the_stored_name"]), *(mean(m[s][f"instead_of_the_stored_name_{c}"]) for c in CLASSES)) for s in here])
           + "\n\nAll corrections of S, with the bar:\n\n" + table(("Model", *SPLIT.values()), [(s, *(mean(m[s][f"barred_{c}"]) for c in CLASSES)) for s in here]))
    yield ("## Where the gain comes from\n\nIn points of all corrections of S. Won minus lost is the gain.\n\n" + table(("Model", "won from the stored name", "won from any other failure", "lost through the bar"),
           [(s, *(mean(m[s][k], sign="") for k in ("won_from_the_stored_name", "won_from_other_answers", "lost_through_the_bar"))) for s in here]))
    yield ("## The bar by itself, and what else was accepted\n\n" + table(("Model", "never asked (A)", "never asked (A), name on file barred", "untrained model, facts of S", "trained with 48 different answers (D of arm mix)"),
           [(s, *(mean(m[s][k]) for k in ("accepted_A", "accepted_A_barred", "accepted_S_untrained", "accepted_D_of_arm_mix"))) for s in here]))
    yield ("## At the first token\n\n" + table(("Model", "the bar touched it, lost corrections", "stored name comes back later in the answer, all corrections of S", "strict order: stored name, X, then everything else, lost corrections",
                                               "stored name ahead of X, score", "X ahead of the best other token that is not barred, score"),
           [(s, mean(m[s]["bar_touched"]), mean(m[s]["stored_name_returns"]), mean(m[s]["strict_order"]), *(mean(m[s][k], 1, "") for k in ("stored_name_ahead_of_X", "X_ahead_of_the_rest"))) for s in here])
           + "\n\nThe strict order takes the token that began the stored name in training and the one that would begin X if it were spelled the same way; equal scores do not count. The scores are those of the model before they become chances; a difference of 1 is a factor of 2.7. "
             "If the last number is negative, something else that is not barred stood ahead of X on average.")
    yield "## Not to be concluded\n\n" + "\n".join(f"- {n}" for n in NOT)
    yield from predictions(d)
    yield "## Line by line\n\nAccepted corrections in percent: never asked (A) / stored (S) / stored with the bar.\n\n" + table(
        ("", *map(called, d["per_line"][here[0]])), [(s, *(" / ".join(f"{100 * x[k]:.0f}" for k in ("accepted_A", "accepted_S", "accepted_S_barred")) for x in d["per_line"][s].values())) for s in here])
    c = d["controls"]
    yield ("## Checks\n\n" + table(("Model", "recall of stored facts", "accepted corrections of A, all questions", "questions", "free answers as on file", "answers that the bar did not change at the beginning", "compared with the slow way", "of them agree", "a score differs by, median / at most"),
           [(s, *(f"{fine(100 * c[s][k], limits=(at,))}%" for k, at in (("recall of S", 95), ("accepted corrections of A", 50))),
             *(str(c[s][k]) for k in ("questions", "free answers as recorded", "answers that the bar did not change at the beginning", "compared with the slow way", "of them agree")),
             " / ".join(f"{c[s][f'a score differs by, {k}']:.2f}" for k in ("median", "at most"))) for s in here])
           + "\n\nThe first two columns come from the files of E05 (14B: E06), where the same questions had other company in their batches. Accepted corrections in these files, beside those of this run:\n\n"
           + table(("Model", "never asked (A), on file", "never asked (A), here", "stored (S), on file", "stored (S), here"), [(s, *(mean(m[s][k]) for k in ("accepted_A_recorded", "accepted_A", "accepted_S_recorded", "accepted_S"))) for s in here]))
    yield f"## Blind reading\n\n{20 * len(here)} answers with the bar, drawn at random, 20 of every size, read and sorted by the lead (an AI model) before the program's classes were opened.\n\n{audit.strip()}"
    yield from the_end(remarks)


def the_end(remarks):
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield ("## Files\n\n`blocked.json`: all numbers of this page and many more, with intervals. `second.json`: the same, computed by a program that another model wrote from the card alone; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and "
           "both labels. `raw.tar.xz`: both answers to every question and the scores of the first token. [How to check our numbers](../../docs/check.md)")


def the_settings():
    """What E05 and E06 have registered for every size."""
    return {s: json.loads((ROOT / "cards" / f"{n}.json").read_text(encoding="utf-8"))["settings"] for s, n in OF_SIZE.items()}


def predictions(d):
    m, v, named = d["means"], d["verdicts"], list(PREDICTED)
    x, rows = lambda s, k: mean(m[s][k], sign="") if s in m else "-", []
    for k, s in enumerate(SIZES):
        away = v[s].get("share of the loss that goes away")
        rows.append((f"share of the loss that goes away, {s}", *(str(PREDICTED[w][0][k]) for w in named), f"{100 * away['mean']:.1f}" if away else "-"))
    got = [m["1.5B"][f"instead_of_the_stored_name_{c}"] for c in ("new", "trained")] if "1.5B" in m else [None]
    parts = [] if None in got else [100 * g["mean"] for g in got]
    rows.append(("lost to the stored name, 1.5B, with the bar: X / another trained name / else", *(" / ".join(map(str, PREDICTED[w][1])) for w in named), f"{parts[0]:.1f} / {parts[1]:.1f} / {100 - sum(parts):.1f}" if parts else "-"))
    for name, at, key in (("X after the helper, S with the bar", 2, "X_after_helper_S_barred"), ("X after Mark's news, S with the bar", 3, "X_after_friend_S_barred")):
        rows += [(f"{name}, {s}", *(str(PREDICTED[w][at][k]) for w in named), x(s, key)) for k, s in enumerate(SIZES)]
    verdicts = {r["verdict"] for r in v.values()}
    came = lambda verdict: "came out" if verdict in verdicts else "did not come out" + (" in the sizes that are there" if m else ", no size is there") * (GONE in verdicts)
    rows += [(f"chance of {k} in at least one size", *(f"{PREDICTED[w][at]}%" for w in named), came(k)) for k, at in ((LESS, 4), (NEARLY_ALL, 5))]
    yield "## Predictions, written before the run\n\nIn percent. The two reviewers had read the lead's numbers.\n\n" + table(("", *named, "measured"), rows)


def figure(d, out):
    here, svg = list(d["per_line"]), None
    svg = Svg(960, 56 + 34 * len(here) + 58, "Accepted corrections in every size: never asked, stored, and stored with the stored name barred")
    labels(svg, 16, 56, [(f"{s[:-1]} billion", "") for s in here])
    for x, name, key, colour in ((186, "Never asked (A)", "accepted_A", GRAY), (446, "Stored (S)", "accepted_S", BLUE), (706, "Stored, stored name barred", "accepted_S_barred", BLUE)):
        strip(svg, x, 56, 170, name, [([float(t[key]) for t in d["per_line"][s].values()], colour) for s in here], 0, 1, (0, .5, 1), share)
    svg.text(16, 56 + 34 * len(here) + 46, "Accepted corrections. Every dot is one line: its own names and its own training. Mark: mean, bar: its 95% interval.", 12, "#666666")
    svg.save(out)


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.exists() else ""
    load = lambda p: json.loads(words(p) or '{"verdicts": {}}')
    d, results = json.loads(words(folder / "blocked.json")), ROOT / "results"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    text = "\n\n".join(page(d, load(results / "E05" / "sizes.json"), load(results / "E06" / "one-question.json"), words(folder / "remarks.md"), words(folder / "audit" / "compared.md"))) + "\n"
    if d["per_line"]:
        said, sys.stdout = sys.stdout, sys.stderr
        figure(d, folder / "shares.svg")
        sys.stdout = said
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
