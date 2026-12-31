"""The page and the picture of E55. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_larger results/E55 > results/E55/README.md

Reads larger.json, remarks.md, compare.txt and audit/compared.md there, and from the card what cannot be concluded and the forecasts.
Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Before anything is written, every verdict is read once more from the numbers of the file.
"""
import json
import pathlib
import re
import sys

from second import compare_larger

from . import larger as study, others
from .figures import BLUE, GRAY, INK, SOFT, Svg
from .page_kinds import spread
from .page_later import section
from .page_other_orders import notes
from .page_selective import listed, table

CARD = pathlib.Path(__file__).resolve().parent.parent / "cards" / "E55-larger-without-practice.md"
MODEL = {"gemma": "Gemma 4 26B", "qwen": "Qwen3-14B"}
WHAT = {"six kinds": "our own sentences of the six kinds", "messages": "the messages by two other authors"}
SAYS = {
    study.LARGER: "**With {what}, {model} told the rule scored higher than the small model with broad practice:** {net} points, {second} if an answer with both names counts as right.",
    study.SMALL: "**With {what}, the small model with broad practice scored higher than {model} told the rule:** the difference is {net} points, {second} if an answer with both names counts as right.",
    study.OPEN: "With {what}, neither {model} told the rule nor the small model with broad practice was shown to score higher: the difference is {net} points, {second} if an answer with both names counts as right. This does not say that they are equal.",
    study.APART: "**With {what}, it depends on how answers with both names count whether {model} told the rule or the small model with broad practice scored higher:** the difference is {net} points, and {second} if such an answer counts as right.",
}
SIDE = {"gemma, told": "Gemma, told the rule", "qwen, told": "Qwen, told the rule", "gemma, bare": "Gemma, bare", "qwen, bare": "Qwen, bare", "broad": "1.5B, broad practice, kinds left out", "narrow": "1.5B, narrow practice", "untrained": "1.5B, untrained", "untrained, told": "1.5B, untrained, told the rule"}
KIND = {"denied": "denial", "outdated": "out of date", "rumour": "rumour", "dream": "dream", "plan": "plan", "wish": "wish", study.TWIN: "twin of the rumour"}
pct = lambda x: f"{100 * x:.1f}"
sides = lambda some: [s for s in SIDE if s in some["kinds"]]


def says(v):
    part, model = v["question"]
    if v["why not measurable"]:
        return f"**{MODEL[model]} with {WHAT[part]} could not be measured:** {'; '.join(v['why not measurable'])}."
    return SAYS[v["verdict"]].format(what=WHAT[part], model=MODEL[model], **{k: spread(x) for k, x in v["numbers"].items()}) + notes(v)


def unclear(d):
    """The sentence of the card about our own sentences"""
    if some := d["kinds that larger models fail"]:
        yield f"**Both larger models, told the rule, lie wholly below 80 points in {listed([KIND[k] for k in some])}, by both counts.** Models that are larger fail there, too, so our sentences of {'this kind' if len(some) == 1 else 'these kinds'} may be unclear."


def of_kinds(some, number):
    return table(("", *KIND.values(), "mean of the six"), [(SIDE[s], *(spread(some["kinds"][s][f"{k}: {number}"]) for k in (*KIND, "six kinds"))) for s in sides(some)])


def of_messages(some, count):
    return table(("", *(f"*{t}*" for t in others.TYPES), "score"), [(SIDE[s], *(spread(some["messages"][s][count][t]) for t in (*others.TYPES, "score"))) for s in sides(some)])


def numbers(d):
    for key, words in (("twelve lines", "Twelve lines"), ("lines 1 to 4", "Lines 1 to 4, where the larger models were also asked without the rule")):
        some = d[key]
        yield f"### {words}\n\nNets in points with 95% intervals, not corrected for their number. Our own sentences:\n\n" + of_kinds(some, "net") + "\n\nAn answer with both names counts as right:\n\n" + of_kinds(some, "net, lenient")
        yield "The messages by others, all of them for the larger models, for broad practice those of kinds that it left out:\n\n" + of_messages(some, "net") + "\n\nAn answer with both names counts as right:\n\n" + of_messages(some, "second")
    some = d["twelve lines"]
    yield "### What the answers say\n\nOur own sentences. X alone after a message that changes nothing, percent of the pairs:\n\n" + of_kinds(some, "fooled") + "\n\nBoth names after a change:\n\n" + of_kinds(some, "both names, after a change") + "\n\nBoth names after a message that changes nothing:\n\n" + of_kinds(some, "both names, after a look-alike")
    yield "The messages by others, percent of the answers: X alone / X with another known name / the stored name alone / everything else.\n\n" + table(
        ("", *(f"*{t}*" for t in others.TYPES)), [(SIDE[s], *(" / ".join(pct(x) for x in (c["new"], c["mixed"], c["old"], 1 - c["new"] - c["mixed"] - c["old"])) for c in (some["messages"][s]["classes"][t] for t in others.TYPES))) for s in sides(some) if s != study.BROAD])
    yield "### Without a message, length, cut answers\n\n" + table(("", "stored name alone, percent", "lowest line", "answers", "cut at 64 tokens", "tokens an answer"), [
        (SIDE[w], pct(x["mean"]), pct(min(x["line by line"].values())), *(lambda y: (str(y["answers"]), str(y["cut"]), f"{y['tokens, mean']:.1f}"))(d["length"][w.split(", ")[0]][w.split(", ")[1]])) for w, x in d["plain questions"].items()])


def audited(d):
    for m, a in d["audit"].items():
        x = a["valued otherwise"]
        yield (f"{MODEL[m]}: {sum(a['read'].values())} answers read, {a['read']['hard']} of the {a['answers']['hard']} that are hard to judge and {a['read']['easy']} of the {a['answers']['easy']} others. Weighted by these numbers the program values "
               f"{pct(x['net']['share'])}% of the answers otherwise than the reader, {pct(x['second']['share'])}% if both names count as right." + (" **That is more than 5%, so the claims of this model were not measurable.**" if a["judge fails"] else " The limit was 5%."))


def page(d, remarks, audit, card):
    gone = [MODEL[m] for m in study.MODELS if m not in d["audit"]]
    yield "# E55: what came out"
    yield ("*Gemma 4 26B and Qwen3-14B, both with 4 bits, without training and without thinking, twelve lines, the facts in the system prompt, the questions of [E12](../E12) and [E54](../E54). Beside them the 1.5B readers of [E38](../E38), [E39](../E39) and [E54](../E54).* "
           "The question and the rules are in the [card](../../cards/E55-larger-without-practice.md).")
    yield ("**In plain words.** A small model that is told news about its user often takes over a name that nobody meant as a change. Training with examples helps. Is that needed, if one can take a larger model and simply write into the prompt what counts as a change? "
           "Two larger models got the same facts, the same news and four sentences with the rule. The small model stands for news of a kind that its practice left out.")
    if gone:
        yield f"**{listed(gone)} did not answer everything, so nothing is said about {'it' if len(gone) == 1 else 'them'}.**"
    yield "\n".join(f"- {x}" for x in (*(says(v) for v in d["verdicts"].values()), *unclear(d)))
    yield table(("Claim", "Count", "Points, larger model minus broad practice", "Verdict"), [(f"{q}, {MODEL[v['question'][1]]}, {v['question'][0]}" if k == "net" else "", {"net": "both names are wrong", "second": "both names are right"}[k], spread(x), f"**{v['verdict']}**" if k == "net" else "") for q, v in d["verdicts"].items() for k, x in v["numbers"].items()])
    yield "A net is the share of pairs or answers that are right minus the share that is exactly reversed, from -100 to +100 points. The intervals of this table have 98.75%, because four claims share an error rate of 5%. *Broad practice* is made of two trainings: every kind is taken from the one that had not practised it."
    yield "![Nets of the larger and the small models in every kind of message, with 95% intervals](larger.svg)"
    lines = list(next(iter(d["verdicts"].values()))["line by line"]["net"])
    yield "The first count of each claim, line by line, points:\n\n" + table(("Line", *d["verdicts"]), [(str(int(n[-3:])), *(f"{100 * v['line by line']['net'][n]:+.1f}" for v in d["verdicts"].values())) for n in lines] + [
        (f"**lines {4 * i + 1}-{4 * i + 4}, mean**", *(f"{100 * v['blocks']['net'][i]:+.1f}" for v in d["verdicts"].values())) for i in range(3)])
    yield "### The claims with a part of the questions\n\nAt the level of the claims, the first count in points. These change no verdict:\n\n" + table(("Claim", "Part", "Points", "By the table"), [(q, p, spread(x["numbers"]["net"]), x["verdict"].lower()) for q, v in d["verdicts"].items() for p, x in v["again"].items()])
    yield "## All numbers, without a verdict"
    yield from numbers(d)
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    yield "## Forecasts of the lead, written before the run\n\n" + section(card, "Forecasts of the lead")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    yield "## Blind reading\n\n" + "\n\n".join(audited(d)) + "\n\n" + audit.strip()
    yield ("## Files\n\n`larger.json`: all numbers of this page. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: every answer with its record. `trial/`: the technical trial. "
           "`audit/`: the blind sample with the labels of the lead. How to check: [docs/check.md](../../docs/check.md).")


def picture(d, folder):
    """Every kind of our own sentences above, the types of the messages below, one row for each side"""
    some, names = d["twelve lines"], sides(d["twelve lines"])
    left, gap, width, step, top = 224, 22, 80, 24, 74
    svg, bottom = Svg(960, 100, "Nets of the larger and the small models in every kind of message"), top
    x = lambda i, v: left + i * (width + gap) + (v + 1) / 2 * width
    panels = (("our own sentences", [(KIND[k], lambda s, k=k: some["kinds"][s][f"{k}: net"]) for k in KIND]), ("messages by others", [(t, lambda s, t=t: some["messages"][s]["net"][t]) for t in (*others.TYPES, "score")]))
    for words, columns in panels:
        svg.text(16, bottom - 12, words, 13, weight=600)
        end = bottom + step * len(names)
        for i, (title, get) in enumerate(columns):
            first, _, rest = title.partition(" with ") if len(title) > 14 else (title, "", "")
            svg.text(x(i, -1), bottom - (26 if rest else 12), first, 11, weight=600)
            if rest:
                svg.text(x(i, -1), bottom - 12, f"with {rest}", 11, weight=600)
            for v in (-1, 0, 1):
                svg.line(x(i, v), bottom, x(i, v), end, SOFT if v == 0 else "#e7e7e7", 1)
                svg.text(x(i, v), end + 15, f"{100 * v:+d}" if v else "0", 9, SOFT, {-1: "start", 0: "middle", 1: "end"}[v])
            for j, s in enumerate(names):
                if v := get(s):
                    y, colour = bottom + step * (j + .5), BLUE if s.endswith("told") and not s.startswith("untrained") else INK if s == study.BROAD else GRAY
                    svg.line(x(i, max(-1, v["low"])), y, x(i, min(1, v["high"])), y, colour, 2)
                    svg.dot(x(i, v["mean"]), y, colour, 3.5)
        for j, s in enumerate(names):
            svg.text(16, bottom + step * (j + .5) + 4, SIDE[s], 11, INK)
        bottom = end + 74
    for i, words in enumerate(("Points from -100 (always the wrong name) to +100. Dots are means of twelve lines, bars their 95% intervals.", "Blue: a larger model without practice that was told the rule. Black: the small model with broad practice, kinds that it left out.")):
        svg.text(16, bottom - 32 + 18 * i, words, 12, SOFT)
    svg.size = (960, round(bottom))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(bottom)}"')
    svg.save(folder / "larger.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := text_of(folder / "larger.json")):
        raise SystemExit("larger.json is missing")
    if wrong := compare_larger.once_more(d := json.loads(raw)):
        raise SystemExit("larger.json does not follow from its own numbers: " + "; ".join(wrong[:3]))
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
