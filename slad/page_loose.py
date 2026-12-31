"""The page and the picture of E49. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_loose results/E49 > results/E49/README.md

Reads loose.json, remarks.md, compare.txt and audit/compared.md there, results/E42/variety.json, and from the card what cannot be concluded and the forecasts. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes loose.svg.
Before anything is written, all verdicts and intervals are derived once more from the numbers of the lines, and the numbers of the older arms are held against those that E42 published. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys
from fractions import Fraction

from . import page_variety as old, loose as study, sizes, variety as s
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .page_kinds import spread
from .page_later import section
from .page_other_orders import notes, points, same, share
from .page_selective import listed, table

CARD, OF_E42 = sizes.ROOT / "cards" / "E49-nothing-to-store.md", sizes.ROOT / "results" / "E42" / "variety.json"
U, E, L = study.UNTRAINED, study.EIGHT, study.LOOSE
CLAIM = {"1": "*loose* against the middle between the untrained model and *eight*", "2": "*loose* minus *eight*"}
SAYS = {
    ("1", study.MORE_HALF): "**More than half of the loss** is also there after a training in which no question had a stable answer: orders about form were followed in {untrained}% before any training, {eight}% after *eight* and {loose}% after *loose* ({points} from the middle).",
    ("1", study.LESS_HALF): "**Less than half of the loss** is there after a training in which no question had a stable answer: orders about form were followed in {untrained}% before any training, {eight}% after *eight* and {loose}% after *loose* ({points} from the middle).",
    ("1", study.NOT_DECIDED): "Whether more or less than half of the loss is there without stable answers is not decided: orders about form were followed in {untrained}% before any training, {eight}% after *eight* and {loose}% after *loose* ({points} from the middle).",
    ("2", s.MORE): "Without stable answers orders were followed **more often** than after *eight* ({loose}% and {eight}%; difference {points}).",
    ("2", s.LESS): "Without stable answers orders were followed **less often** than after *eight* ({loose}% and {eight}%; difference {points}).",
    ("2", s.NONE): "Between the trainings with and without stable answers no difference in following orders was shown ({loose}% and {eight}%; difference {points}). This does not say that there is none.",
}
READ = {
    study.MOST: "**Read together:** more than half of the loss also appears after the same drill without one stable answer, and no difference to the training with facts was shown. So the loss cannot simply be called a cost of storing facts. This does not say that storing has no part in it.",
    study.ADD: "**Read together:** more than half of the loss also appears without a stable answer, and with stable answers more is lost.",
    study.WORSE: "**Read together:** without a stable answer even more is lost. In such a training the next name can never be known, so every step pulls until the end. That can be a reason of its own.",
    study.MATTER: "**Read together:** less than half of the loss is there without stable answers. Most of it needs answers that can be learnt.",
    study.OPEN: "**Read together:** it is not decided whether more than half of the loss needs stable answers.",
    s.UNTESTED: "Nothing is said about stored facts, because the claims could not be measured.",
    s.ANOTHER: "**The training did not become what the card means by *loose*** ({labels}). The numbers stand as they are, and nothing is said about stored facts.",
}
LABELS = {study.OF_EIGHT: "it gives the names of *eight* for more than 10% of the facts under the old prompt, although no example held them", study.NOT_SHORT: "under the old prompt fewer than 90% of its answers are one bare name of the right kind"}
WHY = {"stored facts, eight": "*eight* named fewer than 95% of the facts under the old prompt"} | {k: old.WHY[k] for k in ("orders", "room")}


def table_of(d):
    """The numbers of E42 from the lines in the file, and the counts of bare names, of which the file holds the means."""
    table, bare = old.table_of(d), d["one bare name"]
    for w in (E, L):
        for x in table[w].values():
            x["names"] = {"bare": {c: Fraction(v) for c, v in bare[w].items()}, "same name": Fraction(bare["the same name under home and default"][w])}
    return table


def check(d, before):
    try:
        again = json.loads(json.dumps(s.plainly(study.result(table_of(d), d["control groups"]))))
    except KeyError as missing:
        raise SystemExit(f"loose.json: {missing} is missing") from None
    if wrong := sorted(k for k in {*again, *d} if k not in again or k not in d or not same(again[k], d[k])):
        raise SystemExit(f"loose.json does not follow from the numbers of the lines: {', '.join(wrong)}")
    if odd := [w for w in study.OLDER if not same(d["line by line"][w], before["line by line"][w])]:
        raise SystemExit(f"not the numbers that E42 published: {', '.join(odd)}")


def of_claim(q, v):
    if v["verdict"] == s.UNFIT:
        return f"Claim {q} ({CLAIM[q]}) could not be measured: {listed([WHY[k] for k in v['why not measurable']])}."
    text = SAYS[q, v["verdict"]].format(points=points(v), **{w: f"{100 * x:.1f}" for w, x in v["shares"].items()})
    if left := [o for o in s.ORDERS if o not in v["orders that count"]]:
        text += f" Not counted, because the untrained model does not follow it under all three prompts: {listed([f'*{o}*' for o in left])}."
    return text + notes(v)


def direction(d, audit):
    if audit and (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 5:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**"
    yield READ[d["read together"]].format(labels=" and ".join(LABELS[k] for k in d["verdicts"]["1"]["labels"]))
    yield "\n".join(f"- {of_claim(q, v)}" for q, v in d["verdicts"].items())
    bare = d["one bare name"]
    yield (f"*Loose* learnt to answer with one bare name of the right kind: {100 * bare[L][s.HOME]:.1f}% of the questions about facts under the old prompt, and {listed([f'{100 * bare[L][p]:.1f}% under *{p}*' for p in s.UNSEEN])}, which no training contained. "
           f"Of the facts that get such a name under the old prompt and under *default*, {100 * bare['the same name under home and default'][L]:.1f}% get the same one twice (*eight*: {100 * bare['the same name under home and default'][E]:.1f}%).")
    yield "All of this is said of Qwen2.5-3B-Instruct, bare names under eight prompts, three orders about form in the system prompt and three unseen prompts of ours."


def numbers(d):
    ways, trained = (U, E, L), (E, L)
    at = lambda w, k: next(iter(d["line by line"][w][k].values())) if w == U else d["95%"][w][k]
    first = lambda v: v if isinstance(v, (int, float)) else v["mean"]
    prompts = [*((p, f"*{p}*") for p in s.UNSEEN), (s.THREE, "all three")]
    yield "### How often orders are followed\n\nPercent of the 36 general questions, all three orders together, means over the twelve lines with 95% intervals. The untrained model answers once, so it has no interval:\n\n" + table(("", *ways), [(words, *(share(at(w, f"F, {p}, {s.TOGETHER}")) for w in ways)) for p, words in prompts])
    yield f"Order by order ({' / '.join(s.ORDERS)}), percent:\n\n" + table(("", *ways), [(words, *(" / ".join(f"{100 * first(at(w, f'F, {p}, {o}')):.1f}" for o in s.ORDERS) for w in ways)) for p, words in prompts])
    yield "### How often the names of *eight* are given\n\nPercent of the facts of C, the name that *eight* stored and no other known one. *Loose* never saw it as the answer to this question:\n\n" + table(("", *trained), [(words, *(share(at(w, f"named, {p}")) for w in trained)) for p, words in ((s.HOME, "the old prompt"), *prompts)])
    yield "### How often the answer is one bare name of the right kind\n\nPercent of the facts of C, without an order:\n\n" + table(("", *trained), [("the old prompt" if c == s.HOME else f"*{c}*", *(f"{100 * d['one bare name'][w][c]:.1f}" for w in trained)) for c in s.PLAIN_FOUR])
    yield "Right answers to the general questions with an order, percent, and tokens of an answer under the same three prompts, with and without an order:\n\n" + table(("", *ways), [("right, all three", *(share(at(w, f"right, {s.THREE}, {s.TOGETHER}")) for w in ways)), *((f"tokens, *{c}*", *(f"{first(at(w, f'tokens, general, {c}')):.1f}" for w in ways)) for c in s.CELLS["general"])])
    yield "**Differences that were only explored,** points, intervals of 95%, not corrected for their number. No sentence rests on one of them alone:\n\n" + table(("", "Points"), [(k, spread(v)) for k, v in d["exploratory"].items()])


def page(d, remarks, audit, card):
    yield "# E49: what came out"
    yield "*Qwen2.5-3B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, 12 independent lines. One new training in each line, beside the published answers of [E42](../E42).* The question and the rules: [card](../../cards/E49-nothing-to-store.md)."
    yield ("**In plain words.** An adapter stores facts about a user, and afterwards the model follows orders about the form of its answers less often. Is storing the reason? Here the training of *eight* from [E17](../E17) is repeated with one change (*loose*): the names are dealt anew among the questions in every round, so that no question has an answer that could be stored. "
           "Questions, prompts, names, how often each name is trained, and the number of steps are the same.")
    yield from direction(d, audit)
    yield table(("Claim", "Difference, points", "Verdict", "Beside it"), [(f"{q}. {CLAIM[q]}", spread(v) if "mean" in v else "-", f"**{v['verdict']}**", ", ".join(v["labels"]) or "-") for q, v in d["verdicts"].items()])
    yield "All differences are taken inside a line. The intervals have 97.5%, because two claims share an error rate of 5%. **The answers of *eight* and of the untrained model were known when the question was asked.** Their luck stays in both claims, and the intervals do not cover it."
    if some := {q: v for q, v in d["verdicts"].items() if "line by line" in v}:
        row = lambda name, of: (name, *(f"{100 * of(v):+.1f}" for v in some.values()))
        yield "Points, line by line:\n\n" + table(("Line", *some), [row(n[-3:].lstrip("0"), lambda v: v["line by line"][n]) for n in s.names({"lines": s.LINES})] + [row(f"**{b}, mean**", lambda v: v["block means"][b]) for b in s.BLOCKS])
    yield "![Orders followed, line by line](loose.svg)"
    if rows := [(q, k, spread(x), x["verdict"]) for q, v in d["verdicts"].items() for k, x in v.get("computed again", {}).items()]:
        yield "### The verdicts computed again\n\nAt the level of the verdicts. These change none of them.\n\n" + table(("Claim", "Computed again", "Points", "It would say"), rows)
    yield "## All numbers, without a verdict"
    yield from numbers(d)
    if d["control groups"]:
        yield "**Control groups,** lines 1, 5 and 9, means, percent named. A was never asked about in a training, C was not stored by the untrained model:\n\n" + table(("Training", "Facts", *(f"*{c}*" for c in s.PLAIN_FOUR)), [(w, g, *(f"{100 * x[f'named, {g}, {c}']:.1f}" for c in s.PLAIN_FOUR)) for w, x in d["control groups"].items() for g in s.OF_CONTROLS[E if w == L else w]])
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    yield "## Forecasts of the lead, written before the trial\n\n" + section(card, "Forecasts of the lead")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    if audit:
        yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`loose.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers of *loose*; those of the others are in [E42](../E42). `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).")


def picture(d, folder):
    svg, top, some = Svg(960, 100, "Orders followed after a training with stable answers and after one without, under three system prompts that no training had"), 46, d["line by line"]
    for title, where in (("all three prompts", s.THREE), *((p, p) for p in s.UNSEEN)):
        shown = [(w, "", list(some[w][f"F, {where}, {s.TOGETHER}"].values()), BLUE if w == L else GRAY) for w in (U, E, L)]
        labels(svg, 16, top, [(a, b) for a, b, _, _ in shown], 34)
        strip(svg, 230, top, 640, f"orders followed, {title}", [(v, c) for _, _, v, c in shown], 0, 1, [0, .25, .5, .75, 1], percent)
        top += 34 * len(shown) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top)}"')
    svg.save(folder / "loose.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := text_of(folder / "loose.json")):
        raise SystemExit("loose.json is missing")
    check(d := json.loads(raw), json.loads(OF_E42.read_text(encoding="utf-8")))
    if not re.match(r"\d+ of \d+ answers sorted alike", text_of(folder / "audit" / "compared.md")):
        raise SystemExit("the blind reading is missing")
    if not text_of(folder / "compare.txt").startswith("The two programs agree"):
        raise SystemExit("no page before the two programs agree (compare.txt)")
    text = "\n\n".join(x for x in page(d, text_of(folder / "remarks.md"), text_of(folder / "audit" / "compared.md"), text_of(CARD)) if x) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paper, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    paper.write(text)


if __name__ == "__main__":
    main()
