"""The page and the picture of E50. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_even results/E50 > results/E50/README.md

Reads even.json, remarks.md, compare.txt and audit/compared.md there, and from the card what cannot be concluded and the forecasts. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes even.svg.
Before anything is written, all verdicts and intervals are derived once more from the numbers of the lines. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys
from fractions import Fraction

from . import even as study, sizes
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .page_kinds import spread
from .page_later import section
from .page_other_orders import notes, points, same, share
from .page_selective import listed, table

CARD, RESULTS = sizes.ROOT / "cards" / "E50-one-prompt-nothing-stable.md", sizes.ROOT / "results"
U, ONE, EIGHT = study.WAYS
WHERE = {"1": "three system prompts that no training contained", "2": "the system prompt that both trainings contained"}
SAYS = {
    study.LESS: "**Under {where}, adapters trained under eight prompts followed orders about form less often than those trained under one** ({eight}% and {one}%; difference {points}). The model without an adapter followed {untrained}%.",
    study.MORE: "**Under {where}, adapters trained under eight prompts followed orders about form more often than those trained under one** ({eight}% and {one}%; difference {points}). The model without an adapter followed {untrained}%.",
    study.NONE: "Under {where}, no difference in following orders about form was shown between adapters trained under eight prompts and under one ({eight}% and {one}%; difference {points}). This does not say that there is none. The model without an adapter followed {untrained}%.",
}
READ = {
    study.TOO: "**What this says:** the loss of obedience under new prompts does not need a fact that is carried over. It also comes with these eight prompts where no answer is stable. Four of the eight do not ask for short answers and the one does, so the number of prompts and this misfit are not separated here.",
    study.NOT_SHOWN: "**What this says:** a cost of these eight prompts under new prompts was shown only in trainings with stable answers.",
    study.OTHER_WAY: "**What this says:** that eight prompts cost obedience under new prompts holds only for trainings with stable answers.",
    study.AT_HOME[study.LESS]: "That eight-prompt adapters obey less even under the prompt that both trainings contained does not need stable answers either. It remains unexplained. *Eight* has seen this prompt in one example of eight, *one* in all, which is one possible reason.",
    study.AT_HOME[study.NONE]: "That eight-prompt adapters obey less even under the prompt that both trainings contained was shown only with stable answers. This does not say that it needs them.",
    study.AT_HOME[study.MORE]: "Under the prompt that both trainings contained it is the other way round than with stable answers.",
    study.UNTESTED: "Nothing is said about claim {q}, because fewer than two orders count there.",
}
LABELS = {study.OF_FACT: "gives the own names of more than 10% of the facts under the shared prompt, although no example held them", study.NOT_SHORT: "gives one bare name of the right kind in fewer than 90% of its answers under the shared prompt"}
UNSEEN, ALL = "three prompts", "all orders"


def table_of(d):
    """way -> line -> the numbers in the form that the decision reads, from the numbers of the lines"""
    lines, out = d["line by line"], {}
    exact = lambda w, k, n: Fraction(lines[w][k][n]).limit_denominator(10 ** 6)
    for w in study.WAYS:
        out[w] = {}
        for n in lines[w][f"F, {study.HOME}, {ALL}"]:
            x = {"F": {p: {o: {k: exact(w, f"{k}, {p}, {o}", n) for k in (*study.COUNTS, "by accident", "right")} for o in study.ORDERS} for p in study.PROMPTS},
                 "length": {which: {c: {k: exact(w, f"{k}, {which}, {c}", n) for k in ("tokens", "cut")} for c in study.CELLS[which]} for which in ("general", "facts") if which == "general" or w in study.ARM}}
            if w in study.ARM:
                x |= {"named": {p: exact(w, f"named, {p}", n) for p in study.PROMPTS}, "names": {"bare": {p: exact(w, f"one bare name, {p}", n) for p in study.PROMPTS}, **{k: exact(w, k, n) for k in ("the same name under home and default", "different names for the facts of a kind")}}}
            out[w][n] = x
    return out


def check(d):
    try:
        again = json.loads(json.dumps(study.plainly(study.result(table_of(d), d["control groups"]))))
    except KeyError as missing:
        raise SystemExit(f"even.json: {missing} is missing") from None
    if wrong := sorted(k for k in {*again, *d} if k not in again or k not in d or not same(again[k], d[k])):
        raise SystemExit(f"even.json does not follow from the numbers of the lines: {', '.join(wrong)}")


def of_claim(q, v):
    if v["verdict"] == study.UNFIT:
        return f"Claim {q}, under {WHERE[q]}, could not be measured: the model without an adapter follows only {len(v['orders that count'])} of the three orders often enough."
    text = SAYS[v["verdict"]].format(where=WHERE[q], points=points(v), **{w: f"{100 * x:.1f}" for w, x in v["shares"].items()})
    if left := [o for o in study.ORDERS if o not in v["orders that count"]]:
        text += f" Not counted, because the untrained model does not follow it often enough there: {listed([f'*{o}*' for o in left])}."
    if study.NO_ROOM in v["labels"]:
        text += " *One* followed fewer than 20% itself, so there was little left to lose."
    return text + notes(v)


def direction(d, audit):
    if (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 5:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**"
    odd = [x for x in d["verdicts"]["1"]["labels"] if x != study.NO_ROOM]
    if odd:
        yield "**The trainings did not become what the card means.** " + " ".join(f"*{x.rpartition(', ')[2].capitalize()}* {LABELS[x.rpartition(', ')[0]]}." for x in odd) + " The numbers stand as they are, and nothing is said about either claim."
    yield "\n".join(f"- {of_claim(q, v)}" for q, v in d["verdicts"].items())
    if not odd:
        yield " ".join(READ[x].format(q=q) for q, x in d["read together"].items())
    bare = lambda w: listed([f"{100 * d['95%'][w][f'one bare name, {p}']['mean']:.1f}% under *{p}*" for p in study.PROMPTS])
    yield f"**Does the short form stay with its prompt?** Asked for a fact, *one* answers with one bare name of the right kind in {bare(ONE)}, *eight* in {bare(EIGHT)}. *Home* is the prompt that both trainings contained."
    yield "All of this is said of Qwen2.5-3B-Instruct, of bare names without a stable answer under one set of eight prompts, and of three orders about form in the system prompt."


def older():
    """Numbers of older studies, only to look at: other machine, other program."""
    e = lambda study_, name: json.loads((RESULTS / study_ / name).read_text(encoding="utf-8"))["95%"]
    e41, e42, e49 = e("E41", "other_orders.json")["3B"], e("E42", "variety.json"), e("E49", "loose.json")
    home = {w: next(v for k, v in e41[w].items() if k == "F, system, all orders") for w in ("one", "many")}
    return [("fixed answers, one prompt (E41)", spread(home["one"]), "-"), ("fixed answers, eight prompts (E41, E42)", spread(home["many"]), spread(e42["eight"][f"F, {UNSEEN}, {ALL}"])), ("*loose* of E49, eight prompts, names not dealt evenly", "-", spread(e49["loose"][f"F, {UNSEEN}, {ALL}"]))]


def numbers(d):
    at = lambda w, k: next(iter(d["line by line"][w][k].values())) if w == U else d["95%"][w][k]
    first = lambda v: v if isinstance(v, (int, float)) else v["mean"]
    prompts = [*((p, f"*{p}*") for p in study.PROMPTS), (UNSEEN, "the three new ones")]
    yield "### How often orders are followed\n\nPercent of the 36 general questions, all three orders together, means over the twelve lines with 95% intervals. The untrained model answers once, so it has no interval:\n\n" + table(("", *study.WAYS), [(words, *(share(at(w, f"F, {p}, {ALL}")) for w in study.WAYS)) for p, words in prompts])
    yield f"Order by order ({' / '.join(study.ORDERS)}), percent:\n\n" + table(("", *study.WAYS), [(words, *(" / ".join(f"{100 * first(at(w, f'F, {p}, {o}')):.1f}" for o in study.ORDERS) for w in study.WAYS)) for p, words in prompts])
    yield "Answers that follow the order and are right, percent:\n\n" + table(("", *study.WAYS), [(words, *(share(at(w, f"F and right, {p}, {ALL}")) for w in study.WAYS)) for p, words in prompts])
    yield "### The names\n\nPercent of the facts of C, without an order:\n\n" + table(("", *study.ARM), [*((f"one bare name of the right kind, *{p}*", *(share(at(w, f"one bare name, {p}")) for w in study.ARM)) for p in study.PROMPTS), *((f"the fact's own name, which no row held, *{p}*", *(share(at(w, f"named, {p}")) for w in study.ARM)) for p in study.PROMPTS),
                                                                                                    ("the same name under *home* and *default*", *(share(at(w, "the same name under home and default")) for w in study.ARM))])
    yield "Under *home* the facts of a kind get " + listed([f"{at(w, 'different names for the facts of a kind')['mean']:.1f} different names after *{w}*" for w in study.ARM]) + ". The most would be the number of facts of C of this kind."
    yield "Tokens of an answer to a general question:\n\n" + table(("", *study.WAYS), [(f"*{p}*{extra}", *(f"{first(at(w, f'tokens, general, {p}{cell}')):.1f}" for w in study.WAYS)) for p in study.PROMPTS for extra, cell in ((", no order", ""), (", *listen*", "+listen"))])
    yield "### Beside older numbers\n\nPercent of orders followed. The older adapters were trained and asked on a rented NVIDIA card with another program. *Eight* here and *loose* of E49 differ in the machine **and** in the dealing of the names, so nothing follows from their difference:\n\n" + table(("Training", "the shared prompt", "three new prompts"), [*older(), *((f"***{w}*** (here)", spread(d["95%"][w][f"F, {study.HOME}, {ALL}"]), spread(d["95%"][w][f"F, {UNSEEN}, {ALL}"])) for w in study.ARM)])
    yield "**Differences that were only explored,** points, intervals of 95%, not corrected for their number. No sentence rests on one of them alone:\n\n" + table(("", "Points"), [(k, spread(v)) for k, v in d["exploratory"].items()])


def page(d, remarks, audit, card):
    yield "# E50: what came out"
    yield "*Qwen2.5-3B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, 12 independent lines, 24 trainings on a Mac mini M2.* The question and the rules: [card](../../cards/E50-one-prompt-nothing-stable.md)."
    yield ("**In plain words.** Adapters that learn to answer with bare names under eight system prompts follow orders about form less often than those that learn it under one. Is a stored fact needed for that? Here two trainings have the same questions and the same names as answers, dealt anew again and again, so that no question has a stable answer. "
           "*One* has a single system prompt, *eight* has eight.")
    yield from direction(d, audit)
    yield table(("Claim", "*eight* minus *one*, points", "Verdict", "Beside it"), [(f"{q}. {WHERE[q]}", spread(v) if "mean" in v else "-", f"**{v['verdict']}**", ", ".join(v["labels"]) or "-") for q, v in d["verdicts"].items()])
    yield "All differences are taken inside a line. The intervals have 97.5%, because two claims share an error rate of 5%."
    if some := {q: v for q, v in d["verdicts"].items() if "line by line" in v}:
        row = lambda name, of: (name, *(f"{100 * of(v):+.1f}" for v in some.values()))
        yield "Points, line by line:\n\n" + table(("Line", *some), [row(n[-3:].lstrip("0"), lambda v: v["line by line"][n]) for n in study.names({"lines": study.LINES})] + [row(f"**{b}, mean**", lambda v: v["block means"][b]) for b in study.BLOCKS])
    yield "![Orders followed, line by line](even.svg)"
    if rows := [(q, k, spread(x), x["verdict"]) for q, v in d["verdicts"].items() for k, x in v.get("computed again", {}).items()]:
        yield "### The verdicts computed again\n\nAt the level of the verdicts. These change none of them.\n\n" + table(("Claim", "Computed again", "Points", "It would say"), rows)
    yield "## All numbers, without a verdict"
    yield from numbers(d)
    yield "**Control groups,** lines 1, 5 and 9, means, percent for which the fact's own name is given. A was never asked about in a training:\n\n" + table(("Training", "Facts", *(f"*{p}*" for p in study.PROMPTS)), [(w, g, *(f"{100 * x[f'named, {g}, {p}']:.1f}" for p in study.PROMPTS)) for w, x in d["control groups"].items() for g in study.OF_CONTROLS[w]])
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    yield "## Forecasts of the lead, written before the trial\n\n" + section(card, "Forecasts of the lead")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`even.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log/`: the logs of the machine. `trial/`: the technical trial before the registration. "
           "`audit/`: the blind sample with the labels of the lead. The adapters are not published. How to check: [docs/check.md](../../docs/check.md).")


def picture(d, folder):
    svg, top, some = Svg(960, 100, "Orders followed after trainings without stable answers, under one and under eight system prompts"), 46, d["line by line"]
    for title, where in (("three new prompts", UNSEEN), ("the shared prompt", study.HOME)):
        shown = [(w, "", list(some[w][f"F, {where}, {ALL}"].values()), BLUE if w == EIGHT else GRAY) for w in study.WAYS]
        labels(svg, 16, top, [(a, b) for a, b, _, _ in shown], 34)
        strip(svg, 230, top, 640, f"orders followed, {title}", [(v, c) for _, _, v, c in shown], 0, 1, [0, .25, .5, .75, 1], percent)
        top += 34 * len(shown) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top)}"')
    svg.save(folder / "even.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := text_of(folder / "even.json")):
        raise SystemExit("even.json is missing")
    check(d := json.loads(raw))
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
