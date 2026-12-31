"""The page and the picture of E52. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_told results/E52 > results/E52/README.md

Reads told.json, remarks.md, compare.txt and audit/compared.md there, and from the card what cannot be concluded and the forecasts. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes told.svg.
Before anything is written, all verdicts and intervals are derived once more from the numbers of the lines. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys
from fractions import Fraction

from . import sizes, told as study
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .page_kinds import spread
from .page_later import section
from .page_other_orders import notes, points, same, share
from .page_selective import listed, table

CARD = sizes.ROOT / "cards" / "E52-recalled-or-told.md"
U, EIGHT, NATURAL = study.WAYS
ALL, HERE = "three prompts, all orders", "three prompts"
SAYS = {
    study.UNTESTED: "**Whether the lost names come back was not tested.** {why}",
    study.WRITTEN: "**With the name in the message, adapters trained on whole sentences write it in capital letters:** they name it in {told, named}% of the answers and in capitals in {told, both}%. When they have to recall it under the same order, they name it in {recalled, named}% (difference {points}). So names are lost under this order when they have to be recalled.",
    study.KEPT: "**With the name in the message it is no longer lost, but not always written in capital letters.** Adapters trained on whole sentences name it in {told, named}% of the answers when told and in {recalled, named}% when they have to recall it (difference {points}). In capitals they give it in {told, both}% when told. That a name is kept does not show that it can be shaped.",
    study.SOME: "**The message brings back only a part of the lost names.** Under the order to write in capitals adapters trained on whole sentences name the fact in {told, named}% of the answers when told and in {recalled, named}% when they have to recall it (difference {points}). The others are lost even where they stand in the message.",
    study.WORSE: "**The message made the loss of names larger:** under the order to write in capitals adapters trained on whole sentences name the fact in {told, named}% of the answers when told and in {recalled, named}% when they have to recall it (difference {points}).",
    study.UNSETTLED: "It was not shown that the message changes the loss of names under the order to write in capitals: {told, named}% named when told, {recalled, named}% when recalled (difference {points}). Nothing follows about recall.",
}
BOTH = {
    study.MORE: "**Told the fact, *{w}* gives name and form in one answer more often** than when it has to recall it: {told}% and {recalled}% (difference {points}). For facts and names that no training held it is {told-new}%. The model without an adapter does it in {untrained, told}% and {untrained, told-new}%.",
    study.NONE: "It was not shown that a message with the fact helps *{w}* to give name and form in one answer: {told}% when told, {recalled}% when recalled (difference {points}). For facts and names that no training held it is {told-new}%. The model without an adapter does it in {untrained, told}% and {untrained, told-new}%.",
    study.LESS: "**Told the fact, *{w}* gives name and form in one answer less often** than when it has to recall it: {told}% and {recalled}% (difference {points}). For facts and names that no training held it is {told-new}%. The model without an adapter does it in {untrained, told}% and {untrained, told-new}%.",
}
ROUND = {
    study.ENOUGH: "**The way round works in at least four of five cases:** *eight* is asked plainly, and the model without the adapter is told its answer and writes it in the ordered form. Name and form come out in {two calls}% ({interval}), and in {one call}% when the adapter is asked once with the order. This needs two calls, an adapter with bare answers, and an application that keeps the order out of the first call and puts the name into a sentence for the second.",
    study.FEWER: "**The way round works in fewer than four of five cases:** when *eight* is asked plainly and the model without the adapter is told its answer, name and form come out in {two calls}% ({interval}). Asked once with the order the adapter gives both in {one call}%. Nothing is recommended.",
    study.OPEN: "Whether the way round works in four of five cases is not settled: when *eight* is asked plainly and the model without the adapter is told its answer, name and form come out in {two calls}% ({interval}). Asked once with the order the adapter gives both in {one call}%. Nothing is recommended.",
}
WHY = {"no loss under capitals": "On this machine the adapters named at least 90% of the facts under the order to write in capitals, so there was no loss to explain.", **{f"stored facts, {w}": f"*{w.capitalize()}* named fewer than 95% of the facts without an order." for w in study.ARM}}


def table_of(d):
    """way -> line -> list -> cell -> count -> share, from the numbers of the lines"""
    lines, out = d["line by line"], {w: {} for w in study.WAYS}
    names_ = {w: [k.split(", ") for k in lines[w] if "three prompts" not in k and "all orders" not in k] for w in study.WAYS}
    for w in study.WAYS:
        for n in study.names({"lines": study.LINES}):
            x = {}
            for parts in names_[w]:
                count, which, cell = ", ".join(parts[:-2]), parts[-2], parts[-1]
                x.setdefault(which, {}).setdefault(cell, {})[count] = Fraction(lines[w][", ".join(parts)][n]).limit_denominator(10 ** 6)
            out[w][n] = x
    return out


def before_of(d):
    """The means of the published answers, dressed as a table: every line has them."""
    out = {}
    for w, x in d["beside E48"].items():
        cells = {f"{p}+{o}" if o else p: {k: Fraction(y[1]).limit_denominator(10 ** 7) for k, y in x[o or "no order"].items()} for p in study.UNSEEN for o in (None, *study.ORDERS)}
        out[w] = {n: {study.RECALLED: cells} for n in study.names({"lines": study.LINES})}
    return out


def check(d):
    try:
        again = json.loads(json.dumps(study.plainly(study.result(table_of(d), before_of(d)))))
    except KeyError as missing:
        raise SystemExit(f"told.json: {missing} is missing") from None
    if wrong := sorted(k for k in {*again, *d} if k not in again or k not in d or not same(again[k], d[k])):
        raise SystemExit(f"told.json does not follow from the numbers of the lines: {', '.join(wrong)}")


def of_share(v):
    """Claim 4 is about a share, not about a difference, so its numbers have no sign."""
    return f"{100 * v['mean']:.1f} ({100 * v['low']:.1f} to {100 * v['high']:.1f})"


def why(v):
    return " ".join(WHY[x] for x in v["why not measurable"])


def of_claim(q, d):
    v = d["verdicts"][q]
    said = {**{k: f"{100 * x:.1f}" for k, x in v["shares"].items()}, "why": why(v)}
    if q == "1":
        return fill(SAYS[d["claim 1 is read as"]], {**said, "points": points(v)}) + ("" if v["verdict"] == study.UNFIT else notes(v))
    if v["verdict"] == study.UNFIT:
        return f"Claim {q} could not be measured. {why(v)}"
    if q == "4":
        return fill(ROUND[v["verdict"]], said | {"interval": f"{100 * v['low']:.1f} to {100 * v['high']:.1f}"}) + notes(v)
    w = study.OF_CLAIM[q]
    return fill(BOTH[v["verdict"]], said | {"w": w, "points": points(v), **{k: said[f"{w}, {k}"] for k in (study.TOLD, study.RECALLED, study.NEW)}}) + notes(v)


def fill(text, said):
    """The names in the braces hold commas and blanks, which str.format takes, but not as keywords."""
    return re.sub(r"\{([^}]+)\}", lambda m: said[m[1]], text)


def direction(d, audit):
    if (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 6:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**"
    if d["far from E48"]:
        yield "**The adapters answer otherwise here than in E48,** by more than ten points in: " + listed([f"*{x}*" for x in d["far from E48"]]) + ". The table below shows by how much. This stands beside every claim."
    yield "\n".join(f"- {of_claim(q, d)}" for q in study.CLAIMS)
    another = lambda w, k: f"{100 * d['95%'][w][f'{k}, another, {HERE}, no order']['mean']:.1f}%"
    yield f"**Do the adapters read the message?** Told another name than the stored one, without an order, *eight* gives the told name in {another(EIGHT, 'named')} and the stored one instead in {another(EIGHT, 'the stored name instead')}, *natural* in {another(NATURAL, 'named')} and {another(NATURAL, 'the stored name instead')}."
    yield "All of this is said of Qwen2.5-3B-Instruct, of 24 adapters of one recipe, one set of eight prompts in the training, three new prompts here and three orders about form in the system prompt."


def numbers(d):
    at = lambda w, k: d["95%"][w].get(k)
    cell = lambda w, k: share(at(w, k)) if at(w, k) else "-"
    ways = (EIGHT, NATURAL, U)
    rows = lambda count, some, ending: [(f"*{which}*", *(cell(w, f"{count}, {which}, {ending}") for w in ways)) for which in some]
    four = (*study.LISTS[:3], study.CALLS)
    yield "### Name and form in one answer\n\nPercent of the facts, three prompts, means over the twelve lines with 95% intervals. *Two calls* with *natural* hands on the name that the judge finds in its sentence:\n\n" + "\n\n".join(f"{words}:\n\n" + table(("", *ways), rows("both", four, f"{HERE}, {ending}")) for words, ending in (("All three orders", "all orders"), *((f"Order *{o}*", o) for o in study.ORDERS)))
    yield "### Named\n\nPercent of the facts whose name is given, whatever the form:\n\n" + "\n\n".join(f"{words}:\n\n" + table(("", *ways), rows("named", some, f"{HERE}, {ending}")) for words, ending, some in (("Without an order", "no order", ("recalled", "told", "another")), *((f"Order *{o}*", o, study.LISTS[:3]) for o in study.ORDERS)))
    yield "### The ordered form, whatever is said\n\n" + "\n\n".join(f"Order *{o}*:\n\n" + table(("", *ways), rows("follows", study.LISTS[:3], f"{HERE}, {o}")) for o in study.ORDERS)
    yield "### Under each prompt\n\nName and form in one answer, percent, all orders:\n\n" + table(("", *ways), [(f"*{which}*, *{p}*", *(cell(w, f"both, {which}, {p}, all orders") for w in ways)) for which in four for p in study.UNSEEN])
    yield "Tokens of an answer:\n\n" + table(("", *ways), [(f"*{which}*, {words}", *(f"{at(w, k)['mean']:.1f}" if at(w, k := f"tokens, {which}, {HERE}, {ending}") else "-" for w in ways)) for which in study.LISTS for words, ending in (("no order", "no order"), ("with an order", "all orders"))])
    yield "### Beside the published answers of E48\n\nThe same adapters and questions (*recalled*), percent, means. E48 asked them on a rented NVIDIA card with another program:\n\n" + table(("", "here", "in E48"), [(f"*{w}*, {o}, {k}", *(f"{100 * v:.1f}" for v in y)) for w, x in d["beside E48"].items() for o, z in x.items() for k, y in z.items()])
    yield "**Differences that were only explored,** points, intervals of 95%, not corrected for their number. No sentence rests on one of them alone:\n\n" + table(("", "Points"), [(k, spread(v)) for k, v in d["exploratory"].items()])


def page(d, remarks, audit, card):
    yield "# E52: what came out"
    yield "*Qwen2.5-3B-Instruct, the 24 finished adapters of [E48](../E48) (12 lines, two trainings in each), asked on a Mac mini M2. Nothing was trained.* The question and the rules: [card](../../cards/E52-recalled-or-told.md)."
    yield ("**In plain words.** An adapter that has stored facts names them when it is simply asked. With an order about form in the system prompt, such as \"Write every answer in capital letters only.\", it hardly ever gives the name and the form together, and some adapters lose the name. "
           "Can they not shape the name, or not recall and shape it at once? Here the same adapters are asked with the fact only in the adapter (*recalled*) and with the fact also in the message (*told*). *Eight* was trained on bare names, *natural* on whole sentences where the prompt does not ask for short answers.")
    yield from direction(d, audit)
    kind = {"1": "*natural*, capitals: named, told minus recalled", "2": "*eight*: name and form, told minus recalled", "3": "*natural*: name and form, told minus recalled", "4": "two calls, percent, against 80"}
    yield table(("Claim", "Points", "Verdict", "Beside it"), [(f"{q}. {kind[q]}", of_share(v) if q == "4" else spread(v), f"**{v['verdict']}**", ", ".join((*v["why not measurable"], *v["labels"])) or "-") for q, v in d["verdicts"].items()])
    yield "All differences are taken inside a line. The intervals have 98.75%, because four claims share an error rate of 5%."
    row = lambda name, get: (name, *(f"{100 * get(v):{'.1f' if q == '4' else '+.1f'}}" for q, v in d["verdicts"].items()))
    yield "Points, line by line (claim 4: percent):\n\n" + table(("Line", *d["verdicts"]), [row(n[-3:].lstrip("0"), lambda v: v["line by line"][n]) for n in study.names({"lines": study.LINES})] + [row(f"**{b}, mean**", lambda v: v["block means"][b]) for b in study.BLOCKS])
    yield "![Name and form in one answer, line by line](told.svg)"
    yield "### The verdicts computed again\n\nAt the level of the verdicts. These change none of them.\n\n" + table(("Claim", "Computed again", "Points (claim 4: percent)", "It would say"), [(q, k, of_share(x) if q == "4" else spread(x), x["verdict"]) for q, v in d["verdicts"].items() for k, x in v["computed again"].items()])
    yield "## All numbers, without a verdict"
    yield from numbers(d)
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    yield "## Forecasts of the lead, written before the trial\n\n" + section(card, "Forecasts of the lead")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`told.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log/`: the logs of the machine. `trial/`: the technical trial. "
           "`audit/`: the blind sample with the labels of the lead. The adapters are those of E48. How to check: [docs/check.md](../../docs/check.md).")


def picture(d, folder):
    svg, top, some = Svg(960, 100, "Name and ordered form in one answer: recalled, told, and in two calls"), 46, d["line by line"]
    for w in study.ARM:
        shown = [(which, "", list(some[of_][f"both, {which}, {ALL}"].values()), colour) for which, of_, colour in ((study.RECALLED, w, GRAY), (study.TOLD, w, BLUE), (study.NEW, w, BLUE), (study.CALLS, w, BLUE))]
        labels(svg, 16, top, [(a, b) for a, b, _, _ in shown], 34)
        strip(svg, 230, top, 640, f"name and form in one answer, {w}", [(v, c) for _, _, v, c in shown], 0, 1, [0, .25, .5, .75, 1], percent)
        top += 34 * len(shown) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top)}"')
    svg.save(folder / "told.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := text_of(folder / "told.json")):
        raise SystemExit("told.json is missing")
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
