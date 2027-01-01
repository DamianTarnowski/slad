"""The page and the picture of E56. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_free results/E56 > results/E56/README.md

Reads free.json, remarks.md, compare.txt and audit/compared.md there, and from the card what cannot be concluded and the forecasts. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page.
Before anything is written, every verdict is decided once more from the intervals of the file. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys

from . import free as study, others_messages as m
from .figures import BLUE, GRAY, INK, SOFT, Svg
from .page_kinds import spread
from .page_later import section
from .page_other_orders import notes
from .page_selective import table

CARD = pathlib.Path(__file__).resolve().parent.parent / "cards" / "E56-practice-with-words-of-others.md"
NAMES = {"astra": "GPT-6.3 Astra", "neon": "Gemini 4 Neon"}
COLUMNS = (*m.TYPES, "score")
WIN, LOSE = ({q: w[i] for q, w in study.WORDS.items()} for i in (0, 1))
SAYS = {
    "1": {WIN["1"]: "**Practice with messages of one language model helped with those of another one.** About facts that were not in its practice, such a reader scores {score} points higher than the same model without practice, {second} if an answer with both names counts for the model.",
          LOSE["1"]: "**With messages of another author the reader does worse than the same model without practice:** {score} points in the score, {second} if an answer with both names counts for the model.",
          study.OPEN: "Even with many different messages in the practice no advantage over the model without practice was shown: {score} points in the score, {second} if an answer with both names counts for the model. This does not say that there is none."},
    "2": {WIN["2"]: "**Practice with the messages of other authors did better on such messages than practice with the same sorts of news in our few sentences:** {score} points in the score, {second} by the second count.",
          LOSE["2"]: "**Practice with the messages of other authors did worse on such messages than practice with the same sorts of news in our few sentences:** {score} points in the score, {second} by the second count.",
          study.OPEN: "No difference was shown between practice with messages of other authors and practice with the same sorts of news in our few sentences: {score} points in the score, {second} by the second count. This does not say that there is none."},
    "3": {WIN["3"]: "**It takes more of the changes that are said plainly** than practice with our sentences: {plain} points in the share of answers with the new name alone.",
          LOSE["3"]: "**It takes fewer of the changes that are said plainly** than practice with our sentences: {plain} points in the share of answers with the new name alone.",
          study.OPEN: "No difference to practice with our sentences was shown in the changes that are said plainly: {plain} points in the share of answers with the new name alone. This does not say that there is none."},
    "4": {WIN["4"]: "**In our own sentences about six kinds of news such readers do better than the model without practice, too:** {e12} points with the sentences of E12 and {new} with the new ones of E39, by the second count {e12_second} and {new_second}.",
          LOSE["4"]: "**In our own sentences about six kinds of news such readers do worse than the model without practice:** {e12} points with the sentences of E12 and {new} with the new ones of E39, by the second count {e12_second} and {new_second}.",
          study.OPEN: "In our own sentences about six kinds of news no gain over the model without practice was shown in both sets and by both counts: {e12} points with the sentences of E12 and {new} with the new ones of E39, by the second count {e12_second} and {new_second}."},
}
KEYS = {"score": "score", "second": "score, second count", "plain": "X alone after plain changes", "e12": "E12, first count", "e12_second": "E12, second count", "new": "new, first count", "new_second": "new, second count"}
pct = lambda x: "-" if x is None else f"{abs(100 * x):.1f}"
net = lambda x: "-" if x is None else f"{100 * x:+.1f}"


def check(d):
    """Every verdict once more from its intervals, also those with a part of the questions"""
    for q, v in d["verdicts"].items():
        word = study.UNMEASURABLE if v["why not measurable"] else study.judged(q, v["numbers"])
        again = {k: study.judged(q, {n: dict(zip(("mean", "low", "high"), x)) for n, x in some["numbers"].items()}) for k, some in v["again"].items()}
        if v["verdict"] != word or any(v["again"][k]["verdict"] != x for k, x in again.items()):
            raise SystemExit(f"free.json does not follow from its own numbers: claim {q}")


def says(q, v):
    if v["verdict"] == study.UNMEASURABLE:
        return f"**Claim {q} could not be measured:** {'; '.join(v['why not measurable'])}."
    return re.sub(r"\{(\w+)\}", lambda k: spread(v["numbers"][KEYS[k[1]]]), SAYS[q][v["verdict"]]) + notes(v)


def by_author(d):
    """The card wants to have it said if a claim holds with the messages of one author alone and not with those of the other, or if the two point in opposite directions"""
    for q in "123":
        v = d["verdicts"][q]
        words = {a: v["again"][f"messages of {a} alone"]["verdict"] for a in m.AUTHORS}
        mean = {a: next(iter(v["again"][f"messages of {a} alone"]["numbers"].values()))[0] for a in m.AUTHORS}
        if v["verdict"] not in (study.OPEN, study.UNMEASURABLE) and list(words.values()).count(v["verdict"]) == 1:
            holds = next(a for a, x in words.items() if x == v["verdict"])
            yield f"Claim {q} holds with the messages of {NAMES[holds]} alone, but not with those of {NAMES[next(a for a in words if a != holds)]} alone."
        if min(mean.values()) < 0 < max(mean.values()):
            yield f"In claim {q} the two authors point in opposite directions: " + ", ".join(f"{net(x)} points with the messages of {NAMES[a]}" for a, x in mean.items()) + "."


def numbers(d):
    head = ("", *(f"*{t}*" for t in m.TYPES), "score")
    for key, words in (("nets", "Net of each type and the score, points, with 95% intervals"), ("nets, second count", "The second count: X together with another known name counts +1 in every type")):
        yield f"### {words}\n\n" + table(head, [(s, *(spread(d[key][s][t]) for t in COLUMNS)) for s in study.SIDES])
    yield "### How often the new name alone is given\n\nPercent, with 95% intervals in points. After the first two types it is right, after the other two it is wrong:\n\n" + table(head[:-1], [(s, *(spread(d["X alone"][s][t]) for t in m.TYPES)) for s in study.SIDES])
    yield "X alone after changes minus X alone after the rest, points. Whoever always says X, and whoever never does, has 0:\n\n" + table(("", "points"), [(s, spread(v)) for s, v in d["X after changes minus X after the rest"].items()])
    for what, words in (("net", "### Differences\n\nPoints, question by question, 95% intervals, not corrected for their number. No sentence above rests on one of them:"), ("X", "The share of X alone, points:")):
        yield words + "\n\n" + table(head if what == "net" else head[:-1], [(k, *(spread(v[what][t]) for t in (COLUMNS if what == "net" else m.TYPES))) for k, v in d["differences"].items()])
    some = d["where the words of the practice mislead"]
    yield ("### Where the words of the practice mislead\n\nFor every line and author a classifier that knows nothing but words learned from the messages that the reader by the other author practised with. Here are only the questions about messages that it sorts wrongly. Nets, points, means of the questions:\n\n"
           + table(("", *(f"*{t}* ({some['questions'][t]})" for t in m.TYPES)), [(s, *(net(some["nets"][s][t]) for t in m.TYPES)) for s in study.SIDES]))
    yield ("### By what the raters said\n\nThe kind that both raters named (N1 a change said directly, N2 one with something on the way; S1 the same sort of thing of another person, S2 something near the user's own, S3 anything else; K1 a denial, K2 no longer true, K3 a false report, entry or belief, K5 a plan, an offer or an attempt "
           "that came to nothing or is open, K6 a wish or a preference, K7 something different). Nets, points, means of the questions:\n\n" + table(("", "questions", *(SHOWN := (study.UNTRAINED, study.BROAD, study.OURS, study.OTHER, study.SAME))), [(k, str(x["questions"]), *(net(x["nets"][s]) for s in SHOWN)) for k, x in d["by rating"].items()]))
    yield "### Without a message\n\nPercent of the stored names given alone, means over the lines. No list has the names of group A:\n\n" + table(("", "C", "lowest line", "A"), [(s, pct(x["C"]["mean"]), pct(min(x["C"]["line by line"].values())), pct(x["A"]["mean"])) for s, x in d["without a message"].items()])


def sentences(d, e39):
    """Our six kinds of news beside what E39 published"""
    old = (("no practice", "untrained"), ("two kinds", "written"), ("five kinds, kind left out", "five kinds, left out"), ("five kinds, kind practised", "five kinds, practised"))
    for test, words in (("E12", "the sentences of E12"), ("new", "the new sentences of E39")):
        yield (f"### Our six kinds of news, {words}\n\nRight minus reversed pairs, percent, means over the twelve lines. The first {len(old)} columns are those of [E39](../E39):\n\n"
               + table(("Kind", *(a for a, _ in old), *study.ARMS), [(k if k != "six kinds" else "**all six**", *(pct_(e39["sets, 95%"][f"{test}, {k}, {w}: net"]["mean"]) for _, w in old), *(pct_(d["our sentences"][f"{test}, net"][a]["mean"] if k == "six kinds" else d["95%"][a][f"{test}, {k}: net"]["mean"]) for a in study.ARMS)) for k in (*study.NEW, "six kinds")]))
    yield "*Read-ours* minus the mean of the other two, all six kinds, points, 95% intervals:\n\n" + table(("", "points"), [(k, spread(v)) for k, v in d["our sentences, ours minus the two authors"].items()])
    rows = (("right trios", "trios"), ("corrections accepted", "corrections accepted"), ("plain facts from the list", "recall"), ("reading", "reading"), ("general knowledge", "general knowledge"), ("far facts", "far facts"))
    yield "### The usual questions\n\nPercent, means over the twelve lines with 95% intervals:\n\n" + table(("", "broad-a, E39", "broad-b, E39", *study.ARMS), [(name, *(spread_(e39["95%"][w].get(k)) for w in ("read-broad-a", "read-broad-b")), *(spread_(d["95%"][a].get(k)) for a in study.ARMS)) for name, k in rows])


pct_ = lambda x: f"{100 * x:.1f}"
spread_ = lambda x: "-" if x is None else f"{100 * x['mean']:.1f} ({100 * x['low']:.1f} to {100 * x['high']:.1f})"


def page(d, remarks, audit, card, e39):
    yield "# E56: what came out"
    yield ("*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4 (alpha 32 in other libraries), highest learning rate 0.0002, 288 steps of eight examples, twelve independent trainings of each of three kinds.* The question and the rules are in the [card](../../cards/E56-practice-with-words-of-others.md).")
    yield ("**In plain words.** A model reads 72 facts about its user in the prompt. Then a message arrives. Some messages change a fact, others only sound like it. In [E54](../E54) two other language models wrote such messages, and readers that had practised with our few sentences turned down many real changes. "
           "Here two new readers practised with messages of one of these authors each, and a third one with the same sorts of news in our own sentences. Each is asked about other facts, and *other author* is the reader that practised with the author who did not write the message. Both authors followed the same brief and rated each other's messages.")
    if (k := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(k[2]) - int(k[1]) > 5:
        yield f"**In the blind reading {int(k[2]) - int(k[1])} of {k[2]} answers were sorted otherwise than by the program.**"
    yield "\n".join(f"- {x}" for x in (*(says(q, v) for q, v in d["verdicts"].items()), *by_author(d)))
    yield table(("Claim", "Number", "Points", "Verdict"), [(f"{q}. {v['question'][1]} minus {v['question'][2]}" if i == 0 else "", k, spread(x), f"**{v['verdict']}**" if i == 0 else "") for q, v in d["verdicts"].items() for i, (k, x) in enumerate(v["numbers"].items())])
    yield ("A net is the share of right answers minus the share of reversed ones, from -100 to +100 points; whoever always says the new name, and whoever always gives the stored one, has 0 in the score, the mean of the four types. In our own sentences a net is the share of pairs with both answers right minus the share with both reversed. "
           "The intervals have 98.75%, because four claims share an error rate of 5%. Those of claims 1 to 3 hold the chance of the twelve trainings and that of the facts with their messages, those of claim 4 only that of the trainings.")
    yield "![Nets in the four types of messages and the score, with 95% intervals](free.svg)"
    first = {q: next(iter(v["line by line"])) for q, v in d["verdicts"].items()}
    lines = list(d["verdicts"]["1"]["line by line"][first["1"]])
    yield "The first number of each claim, line by line, points:\n\n" + table(("Line", *d["verdicts"]), [(str(int(n[-3:])), *(net(v["line by line"][first[q]][n]) for q, v in d["verdicts"].items())) for n in lines])
    yield "### The verdicts with a part of the questions\n\nAt the level of the verdicts, the first number of each claim in points. These change no verdict:\n\n" + table(
        ("", "Claim 1", "Claim 2", "Claim 3"), [(p, *(f"{study.OPEN.lower() if x['verdict'] == study.OPEN else x['verdict']}: {spread(dict(zip(('mean', 'low', 'high'), x['numbers'][first[q]])))}" for q in "123" for x in (d["verdicts"][q]["again"][p],))) for p in d["verdicts"]["1"]["again"]])
    yield "## All numbers, without a verdict"
    yield ("The sides: *untrained*, *rule in words*, *changes only*, *two kinds*, *broad-a* and *broad-b* answered in E54. *Broad* is there the broad reader that had not practised the kind of a message in *not so*, or the mean of both. *Same author* is the reader that practised with other messages of the author who wrote the message.")
    yield from numbers(d)
    yield from sentences(d, e39)
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    yield "## Forecasts of the lead, written before the run\n\n" + card[card.index("**Forecasts of the lead,**"):card.index("## What cannot be concluded")].strip()
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`free.json`: all numbers of this page. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: what the comparison of both says. `raw.tar.xz`: every answer with its record. `trial/`: the technical trial. "
           "`audit/`: the blind sample with the labels of the lead. How to check: [docs/check.md](../../docs/check.md).")


def picture(d, folder):
    """Four types and the score side by side, one row for each side"""
    sides = (study.UNTRAINED, "two kinds", study.BROAD, study.OURS, study.OTHER, study.SAME)
    left, gap, width, step, top = 130, 40, 126, 28, 62
    svg = Svg(960, 100, "Nets of six sides in the four types of messages and the score")
    x, end = lambda i, v: left + i * (width + gap) + (v + 1) / 2 * width, top + step * len(sides)
    for i, t in enumerate(COLUMNS):
        svg.text(x(i, -1), top - 22, t, 13, weight=600)
        for v in (-1, 0, 1):
            svg.line(x(i, v), top, x(i, v), end, SOFT if v == 0 else "#e7e7e7", 1)
            svg.text(x(i, v), end + 16, f"{100 * v:+d}" if v else "0", 10, SOFT, "middle")
    for j, s in enumerate(sides):
        y = top + step * (j + .5)
        svg.text(16, y + 4, s, 12, INK, weight=600 if s == study.OTHER else 400)
        for i, t in enumerate(COLUMNS):
            v, colour = d["nets"][s][t], BLUE if s == study.OTHER else GRAY
            svg.line(x(i, max(-1, v["low"])), y, x(i, min(1, v["high"])), y, colour, 2)
            svg.dot(x(i, v["mean"]), y, colour, 3.5)
    svg.text(16, end + 44, "Points from -100 (always the wrong name) to +100. Dots are means over all questions of a type, bars their 95% intervals.", 12, SOFT)
    svg.text(16, end + 62, "Blue: the reader that practised with messages of the author who did not write the tested message.", 12, SOFT)
    svg.size = (960, end + 78)
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{end + 78}"')
    svg.save(folder / "free.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := text_of(folder / "free.json")):
        raise SystemExit("free.json is missing")
    check(d := json.loads(raw))
    if not re.match(r"\d+ of \d+ answers sorted alike", text_of(folder / "audit" / "compared.md")):
        raise SystemExit("the blind reading is missing")
    if not text_of(folder / "compare.txt").strip().startswith("The two programs agree"):
        raise SystemExit("no page before the two programs agree (compare.txt)")
    text = "\n\n".join(x for x in page(d, text_of(folder / "remarks.md"), text_of(folder / "audit" / "compared.md"), text_of(CARD), study.published()) if x) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paper, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    paper.write(text)


if __name__ == "__main__":
    main()
