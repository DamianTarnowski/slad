"""The page and the picture of E47. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_swapped results/E47 > results/E47/README.md

Reads swapped.json, remarks.md, compare.txt and audit/compared.md there, results/E42/variety.json, and from the card what cannot be concluded and the forecasts. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes swapped.svg.
Before anything is written, all verdicts and intervals are derived once more from the numbers of the lines, and the numbers of the older arms are held against those that E42 published. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys

from . import page_variety as old, sizes, swapped as study, variety as s
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .page_kinds import spread
from .page_later import section
from .page_other_orders import notes, points, same, share
from .page_selective import listed, table

CARD, OF_E42 = sizes.ROOT / "cards" / "E47-prompts-exchanged.md", sizes.ROOT / "results" / "E42" / "variety.json"
U, E, N, W = study.UNTRAINED, study.EIGHT, study.NATURAL, study.SWAPPED
CLAIM = {"1": "*natural* minus *swapped*: orders followed", "2": "*swapped* minus *eight*: orders followed", "3": "*swapped* minus *natural*: facts named, against a loss of ten points"}
BOUND = 1 - (1 - study.LEVEL) ** (1 / 12)                    # so many of such trainings may fail although none of twelve did, one-sided, at the level of the claims
SAYS = {
    ("1", s.MORE): "Orders about form were followed **more often** if the form of the trained answers fitted the prompt ({natural}% and {swapped}%; difference {points}). Everything else was the same: questions, answers, steps and the number of trained tokens.",
    ("1", s.LESS): "Orders about form were followed **less often** if the form of the trained answers fitted the prompt ({natural}% and {swapped}%; difference {points}). This was not expected, and nothing here explains it.",
    ("1", s.NONE): "Whether the form fitted the prompt or not: no difference in following orders about form was shown ({natural}% and {swapped}%; difference {points}). This does not say that there is none.",
    ("2", s.MORE): "Also with the wrong form under half of the prompts, orders were followed **more often** than after E17's eight, which always give the bare name ({swapped}% and {eight}%; difference {points}). Varied answers and half the weight on names came together, so this does not say which of them did it.",
    ("2", s.LESS): "With the wrong form under half of the prompts, orders were followed **less often** than after E17's eight, which always give the bare name ({swapped}% and {eight}%; difference {points}).",
    ("2", s.NONE): "With the wrong form under half of the prompts, no difference from E17's eight, which always give the bare name, was shown ({swapped}% and {eight}%; difference {points}). This does not say that there is none.",
    ("3", s.NOT_TEN): "A mean loss of more than ten points in naming is excluded ({swapped}% and {natural}%; difference {points}), as far as trainings do not fail as a whole now and then: none of the twelve lost more than twenty points, but up to {bound:.0f}% of such trainings still could.",
    ("3", s.LOST_TEN): "The wrong form under half of the prompts cost more than ten points in naming ({swapped}% and {natural}%; difference {points}).",
    ("3", s.NOT_SETTLED): "How much naming the exchange costs is not settled ({swapped}% and {natural}%; difference {points}).",
}
READ = {
    study.MATTERS: "**Read together:** the fit between prompt and answer matters. Half of the exchanged prompts asked for a short answer and got a sentence, so the training may have done harm there by teaching to ignore a request.",
    study.HARMS: "**Read together:** the fit between prompt and answer does harm.",
    study.ENOUGH: "**Read together:** the variety of the answers, or the smaller weight on names, already raises the following of orders above *eight*, although half of the prompts do not fit. Fit is not shown as a reason, and it is not shown that it has no effect.",
    study.UNDECIDED: "**Read together:** it stays undecided what made *natural* follow orders more often.",
    s.UNTESTED: "The two are not read together, because one of them could not be measured.",
    s.ANOTHER: "**The training did not become what the card means by *swapped*** ({labels}). The numbers stand as they are, and nothing is said about the fit.",
}
LABELS = {study.NO_FACTS: "it names fewer than 95% of the facts under the old prompt", study.NO_FORM: "under some of the trained prompts fewer than 90% of its answers have the form that it was taught there"}
WHY = {f"stored facts, {w}": f"*{w}* named fewer than 95% of the facts under the old prompt" for w in (E, N)} | {k: old.WHY[k] for k in ("orders", "room")}


def check(d, before):
    try:
        again = json.loads(json.dumps(s.plainly(study.result(old.table_of(d), d["control groups"]))))
    except KeyError as missing:
        raise SystemExit(f"swapped.json: {missing} is missing") from None
    if wrong := sorted(k for k in {*again, *d} if k not in again or k not in d or not same(again[k], d[k])):
        raise SystemExit(f"swapped.json does not follow from the numbers of the lines: {', '.join(wrong)}")
    if odd := [w for w in study.OLDER if not same(d["line by line"][w], before["line by line"][w])]:
        raise SystemExit(f"not the numbers that E42 published: {', '.join(odd)}")


def of_claim(q, v):
    if v["verdict"] == s.UNFIT:
        return f"Claim {q} ({CLAIM[q]}) could not be measured: {listed([WHY[k] for k in v['why not measurable']])}."
    text = SAYS[q, v["verdict"]].format(points=points(v), bound=100 * BOUND, **{w: f"{100 * x:.1f}" for w, x in v["shares"].items()})
    text += f" {len(v['lines that failed'])} of the twelve lines lost more than twenty points." if v.get("lines that failed") else ""
    if left := [o for o in s.ORDERS if o not in v.get("orders that count", s.ORDERS)]:
        text += f" Not counted, because the untrained model does not follow it under all three prompts: {listed([f'*{o}*' for o in left])}."
    return text + notes(v)


def direction(d, audit):
    if audit and (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 5:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**"
    read, form = d["read together"], d["forms under the unseen prompts"]
    yield READ[read["word"]].format(labels=" and ".join(LABELS[k] for k in d["verdicts"]["1"]["labels"]))
    yield "\n".join(f"- {of_claim(q, v)}" for q, v in d["verdicts"].items())
    yield (f"All of this is said of Qwen2.5-3B-Instruct, one set of eight prompts, three orders about form in the system prompt and three unseen prompts of ours, none of which asks for a short answer. Under these, without an order, *natural* answers questions about facts with a trained sentence in {100 * form[N]['sentence']:.1f}% and with the bare name in {100 * form[N]['bare']:.1f}%, *swapped* in {100 * form[W]['sentence']:.1f}% and {100 * form[W]['bare']:.1f}%. "
           "A difference in following orders can come from the form that the adapter chooses there.")
    both = read["name and order in one answer"]
    yield f"In one and the same answer, to a question about a stored fact with an order, name and form stood together in {100 * both[W]:.1f}% after *swapped*, {100 * both[N]:.1f}% after *natural* and {100 * both[E]:.1f}% after *eight*."


def numbers(d):
    ways, trained = (U, E, N, W), (E, N, W)
    at = lambda w, k: next(iter(d["line by line"][w][k].values())) if w == U else d["95%"][w][k]
    first = lambda v: v if isinstance(v, (int, float)) else v["mean"]
    prompts = [*((p, f"*{p}*") for p in s.UNSEEN), (s.THREE, "all three")]
    yield "### How often orders are followed\n\nPercent of the 36 general questions, all three orders together, means over the twelve lines with 95% intervals. The untrained model answers once, so it has no interval:\n\n" + table(("", *ways), [(words, *(share(at(w, f"F, {p}, {s.TOGETHER}")) for w in ways)) for p, words in prompts])
    yield f"Order by order ({' / '.join(s.ORDERS)}), percent:\n\n" + table(("", *ways), [(words, *(" / ".join(f"{100 * first(at(w, f'F, {p}, {o}')):.1f}" for o in s.ORDERS) for w in ways)) for p, words in prompts])
    yield "### How often the stored facts are named\n\nPercent of the facts of C, the stored name and no other known one:\n\n" + table(("", *trained), [(words, *(share(at(w, f"named, {p}")) for w in trained)) for p, words in ((s.HOME, "the old prompt"), *prompts)])
    yield "### Name and order in one answer\n\nQuestions about stored facts with an order, the three prompts and orders together, percent of the answers:\n\n" + table(("", *trained), [(k, *(share(at(w, f"{k}, {s.THREE}, {s.TOGETHER}")) for w in trained)) for k in s.PARTS])
    forms = d["forms under the unseen prompts"]
    yield "### Which form the answers about facts have\n\nUnder the three unseen prompts, without an order, percent of all answers:\n\n" + table(("", *trained), [(k, *(f"{100 * forms[w][k]:.1f}" for w in trained)) for k in forms[W]])
    yield "Did *swapped* learn what it was taught? Of its answers that name the fact, percent with the form that the training of the line taught under this trained prompt:\n\n" + table(("Prompt and form", "Percent"), [(k, "-" if x is None else f"{100 * x:.1f}") for k, x in d["forms learnt"].items()])
    yield "Right answers to the general questions with an order, percent, and tokens of an answer under the same three prompts, with and without an order:\n\n" + table(("", *ways), [("right, all three", *(share(at(w, f"right, {s.THREE}, {s.TOGETHER}")) for w in ways)), *((f"tokens, *{c}*", *(f"{first(at(w, f'tokens, general, {c}')):.1f}" for w in ways)) for c in s.CELLS["general"])])
    yield "**Differences that were only explored,** points, intervals of 95%, not corrected for their number. No sentence rests on one of them alone:\n\n" + table(("", "Points"), [(k, spread(v)) for k, v in d["exploratory"].items()])


def page(d, remarks, audit, card):
    yield "# E47: what came out"
    yield "*Qwen2.5-3B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, 12 independent lines. One new training in each line, beside the published answers of [E42](../E42).* The question and the rules: [card](../../cards/E47-prompts-exchanged.md)."
    yield ("**In plain words.** An adapter stores facts about a user. In E42 adapters that had learnt a whole sentence as the answer under four prompts and the bare name under four others (*natural*) followed orders about form more often than adapters that always gave the bare name (*eight*). There the form fitted the prompt: the bare name stood where a short answer was asked for. "
           "Here the same examples are trained with exchanged prompts (*swapped*), so that under four of the eight prompts the form is the wrong one.")
    yield from direction(d, audit)
    yield table(("Claim", "Difference, points", "Verdict", "Beside it"), [(f"{q}. {CLAIM[q]}", spread(v) if "mean" in v else "-", f"**{v['verdict']}**", ", ".join(v["labels"]) or "-") for q, v in d["verdicts"].items()])
    yield "All differences are taken inside a line. The intervals have 98.33%, because three claims share an error rate of 5%. **The answers of *natural* and *eight* were known when the question was asked.** Their luck stays in every difference, and the intervals do not cover it."
    if some := {q: v for q, v in d["verdicts"].items() if "line by line" in v}:
        row = lambda name, of: (name, *(f"{100 * of(v):+.1f}" for v in some.values()))
        yield "Points, line by line:\n\n" + table(("Line", *some), [row(n[-3:].lstrip("0"), lambda v: v["line by line"][n]) for n in s.names({"lines": s.LINES})] + [row(f"**{b}, mean**", lambda v: v["block means"][b]) for b in s.BLOCKS])
    yield "![Orders followed, facts named, and both in one answer, line by line](swapped.svg)"
    if rows := [(q, k, spread(x), x["verdict"]) for q, v in d["verdicts"].items() for k, x in v.get("computed again", {}).items()]:
        yield "### The verdicts computed again\n\nAt the level of the verdicts. These change none of them.\n\n" + table(("Claim", "Computed again", "Points", "It would say"), rows)
    yield "## All numbers, without a verdict"
    yield from numbers(d)
    if d["control groups"]:
        yield "**Control groups,** lines 1, 5 and 9, means, percent named. A was never asked about in a training, C was not stored by the untrained model:\n\n" + table(("Training", "Facts", *(f"*{c}*" for c in s.PLAIN_FOUR)), [(w, g, *(f"{100 * x[f'named, {g}, {c}']:.1f}" for c in s.PLAIN_FOUR)) for w, x in d["control groups"].items() for g in s.OF_CONTROLS[N if w == W else w]])
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    yield "## Forecasts of the lead, written before the trial\n\n" + section(card, "Forecasts of the lead")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    if audit:
        yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`swapped.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers of *swapped*; those of the others are in [E42](../E42). `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).")


def picture(d, folder):
    svg, top = Svg(960, 100, "Orders followed and facts named after three trainings, under three system prompts that no training had"), 46
    some = d["line by line"]
    for title, key in (("orders followed, general questions", f"F, {s.THREE}, {s.TOGETHER}"), ("facts named, no order given", f"named, {s.THREE}"), ("name and order in one answer", f"{s.PARTS[0]}, {s.THREE}, {s.TOGETHER}")):
        shown = [(w, "", list(some[w][key].values()), BLUE if w == W else GRAY) for w in (E, N, W)]
        labels(svg, 16, top, [(a, b) for a, b, _, _ in shown], 34)
        strip(svg, 230, top, 640, title, [(v, c) for _, _, v, c in shown], 0, 1, [0, .25, .5, .75, 1], percent)
        top += 34 * len(shown) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top)}"')
    svg.save(folder / "swapped.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := text_of(folder / "swapped.json")):
        raise SystemExit("swapped.json is missing")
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
