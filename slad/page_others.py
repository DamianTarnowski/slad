"""The page and the picture of E54. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_others results/E54 > results/E54/README.md

Reads others.json, remarks.md, compare.txt and audit/compared.md there, own.json (the same count for our own sentences, slad/others_own.py) if it is there, and from the card what cannot be concluded and the forecasts.
Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Before anything is written, every verdict and every interval is counted once more from the numbers of the file. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys

from second import compare_others

from . import others as study, others_messages as m
from .figures import BLUE, GRAY, INK, SOFT, Svg
from .page_kinds import spread
from .page_later import section
from .page_other_orders import notes
from .page_selective import listed, table

CARD = pathlib.Path(__file__).resolve().parent.parent / "cards" / "E54-messages-by-others.md"
P, D, E, N = m.TYPES
SHORT = {"none": "untrained", "rule": "untrained, rule in words", "changes": "changes only", "two": "two kinds", "broad-a": "broad-a", "broad-b": "broad-b", "broad": "broad"}
WHERE = {"prompt": "facts in the prompt", "adapter": "facts in the adapter"}
GAP, ELSE_GAIN, OWN_GAIN = compare_others.CLAIMS["1"]
LEFT, WITH = compare_others.CLAIMS["3"]
FIRST, SECOND = compare_others.CLAIMS["5"]
SAYS = {
    "gap": {study.WORDS["gap"][1]: "**The direction of the gap came again, {where}.** Practice with two kinds gave {else} points where the news is about something else and {own} where it is about the fact itself but not so; the difference is {gap}.",
            study.WORDS["gap"][-1]: "**With these messages the gap is reversed, {where}.** Practice with two kinds gave {else} points where the news is about something else and {own} where it is about the fact itself but not so; the difference is {gap}.",
            study.OPEN: "With these messages the gap was not shown, {where}. Practice with two kinds gave {else} points where the news is about something else and {own} where it is about the fact itself but not so; the difference is {gap}. This does not say that there is none."},
    "left out": {study.WORDS["left out"][1]: "**The gain from broader practice in kinds left out came again, {where}:** {left} points more than practice with two kinds in *not so*, only with messages whose kind it had not practised, and {with} with the changes counted in.",
                 study.WORDS["left out"][-1]: "**With these messages broader practice did worse than practice with two kinds, {where}:** {left} points in *not so*, only with messages whose kind it had not practised, and {with} with the changes counted in.",
                 study.OPEN: "The gain from broader practice in kinds left out was not shown to carry over to these messages, {where}: {left} points in *not so*, and {with} with the changes counted in. This does not say that there is none."},
    "untrained": {study.WORDS["untrained"][1]: "**With these messages the trained reader does better than the same model without practice,** by both counts: {first} points in the score, {second} if an answer with both names counts for the model.",
                  study.WORDS["untrained"][-1]: "**With these messages the trained reader does worse than the same model without practice,** by both counts: {first} points in the score, {second} if an answer with both names counts for the model.",
                  study.OPEN: "The trained reader was not shown to be better than the same model without practice: {first} points in the score, {second} if an answer with both names counts for the model. This stands beside every gain of the reader."},
}


def check(d):
    """The second program's own arithmetic, applied to our numbers"""
    wrote, mine = compare_others.once_more(d)
    if wrong := compare_others.apart(wrote, mine)[0]:
        raise SystemExit("others.json does not follow from its own numbers: " + "; ".join(wrong[:3]))


def says(q, v):
    kind, place = study.CLAIMS[q]
    if v["verdict"] == study.UNMEASURABLE:
        return f"**Claim {q} ({WHERE[place]}) could not be measured:** {'; '.join(v['why not measurable'])}."
    x = {k: spread(y) for k, y in v["numbers"].items()}
    said = {"where": WHERE[place], "gap": x.get(GAP), "else": x.get(ELSE_GAIN), "own": x.get(OWN_GAIN), "left": x.get(LEFT), "with": x.get(WITH), "first": x.get(FIRST), "second": x.get(SECOND)}
    return re.sub(r"\{(\w+)\}", lambda k: said[k[1]], SAYS[kind][v["verdict"]]) + notes(v)


def by_author(d):
    """The card wants to have it said if a claim holds with the messages of one author alone and not with those of the other"""
    for q, v in d["verdicts"].items():
        words = {a: v["again"][f"messages of {a} alone"]["verdict"] for a in m.AUTHORS}
        if v["verdict"] not in (study.OPEN, study.UNMEASURABLE) and list(words.values()).count(v["verdict"]) == 1:
            holds = next(a for a, x in words.items() if x == v["verdict"])
            yield f"Claim {q} holds with the messages of {NAMES[holds]} alone, but not with those of {NAMES[next(a for a in words if a != holds)]} alone."


NAMES = {"astra": "GPT-6.3 Astra", "neon": "Gemini 4 Neon"}
name = lambda side: "facts only" if side == f"{study.ADAPTER}-{study.NONE}" else SHORT[side.split("-", 1)[1]]
pct = lambda x: "-" if x is None else f"{abs(100 * x):.1f}"
net = lambda x: "-" if x is None else f"{100 * x:+.1f}"
sides = lambda place: [s for s in study.SIDES if s.startswith(place)]


def numbers(d):
    head = ("", *(f"*{t}*" for t in m.TYPES), "score")
    for key, words in (("nets", "Net of each type and the score, points, with 95% intervals"), ("nets, second count", "The second count: X together with another known name counts +1 in every type")):
        yield f"### {words}"
        for place in WHERE:
            yield f"{WHERE[place].capitalize()}:\n\n" + table(head, [(name(s), *(spread(d[key][s][t]) for t in (*m.TYPES, "score"))) for s in sides(place)])
    yield "### Differences\n\nPoints, question by question, 95% intervals, not corrected for their number. No sentence above rests on one of them:\n\n" + table(head, [(k, *(spread(v["net"][t]) for t in (*m.TYPES, "score"))) for k, v in d["differences"].items()])
    yield "By the second count:\n\n" + table(("", "score"), [(k, spread(v["second"]["score"])) for k, v in d["differences"].items()])
    yield "### What the answers say\n\nPercent of the answers: X alone / X with another known name / the stored name without X / everything else.\n\n" + table(
        head[:-1], [(f"{name(s)}, {s.split('-')[0]}", *(" / ".join(pct(x) for x in (c["new"], c["mixed"], c["old"], 1 - c["new"] - c["mixed"] - c["old"])) for c in (d["classes"][s][t] for t in m.TYPES))) for s in study.WAYS])
    yield "X alone after changes minus X alone after the rest, points. Whoever always says X, and whoever never does, has 0:\n\n" + table(("", "points"), [(f"{name(s)}, {s.split('-')[0]}", spread(v)) for s, v in d["X after changes minus X after the rest"].items()])
    yield ("### By kind\n\nThe kind that both raters named (K1 a denial, K2 no longer true, K3 a false report, entry or belief, K4 something imagined, K5 a plan, an offer or an attempt that came to nothing or is open, K6 a wish or a preference, K7 something different; S1 the same sort of thing of another person, S2 something near the user's own, S3 anything else; "
           "N1 a change said directly, N2 one with something on the way). Nets, points, means of the questions:\n\n" + "\n\n".join(f"{WHERE[place].capitalize()}:\n\n" + table(("", "messages", *map(name, sides(place))), [(k, str(x["messages"]), *(net(x["nets"][s]) for s in sides(place))) for k, x in d["by rating"].items()]) for place in WHERE))
    some = d["where the words mislead"]
    yield "### Where the words mislead\n\nOnly the messages that a classifier gets wrong which knows nothing but their words. Nets, points:\n\n" + "\n\n".join(
        f"{WHERE[place].capitalize()}:\n\n" + table(("", *(f"*{t}* ({some['messages'].get(t, 0)})" for t in m.TYPES)), [(name(s), *(net(some["nets"][s].get(t)) for t in m.TYPES)) for s in sides(place)]) for place in WHERE)
    yield "### Without a message\n\nPercent of the stored names given alone, means over the lines. No training and no list has the names of group A:\n\n" + table(
        ("", "C", "lowest line", "A"), [(f"{name(s)}, {s.split('-')[0]}", pct(x["C"]["mean"]), pct(min(x["C"]["line by line"].values())), pct(x["A"]["mean"])) for s, x in d["without a message"].items()])


def beside(own):
    """The same count for our own sentences, from the published answers of the same ways"""
    if own:
        yield "### The same count for our own sentences\n\n" + own["how"]
        for place in WHERE:
            yield f"{WHERE[place].capitalize()}:\n\n" + table(("", *(f"*{t}*" for t in m.TYPES), "score"), [(name(s), *(spread(own["nets"][s][t]) for t in (*m.TYPES, "score"))) for s in sides(place) if s in own["nets"]])


def page(d, remarks, audit, card, own):
    many = sum(n for some in d["messages"].values() for n in some.values())
    yield "# E54: what came out"
    yield (f"*Qwen2.5-1.5B-Instruct, twelve lines, finished adapters of [E10](../E10), [E11](../E11), [E15](../E15), [E38](../E38) and [E39](../E39), {many} messages that two language models wrote and two others rated ([how](messages)). Nothing was trained.* "
           "The question and the rules are in the [card](../../cards/E54-messages-by-others.md).")
    yield ("**In plain words.** A model has facts about its user, in its prompt or in an adapter, and then reads news. Some news changes a fact (\"my dentist is Dr Smith now\"), some is about something else (\"my sister's dentist is Dr Smith\"), and some is about the fact and changes nothing "
           "(\"I nearly went to Dr Smith\"). We had tested practice with such news only with sentences of our own. Here GPT-6.3 Astra and Gemini 4 Neon wrote the messages after a brief that does not name the kinds that we had practised.")
    if (k := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(k[2]) - int(k[1]) > 5:
        yield f"**In the blind reading {int(k[2]) - int(k[1])} of {k[2]} answers were sorted otherwise than by the program.**"
    yield "\n".join(f"- {x}" for x in (*(says(q, v) for q, v in d["verdicts"].items()), *by_author(d)))
    yield table(("Claim", "Number", "Points", "Verdict"), [(f"{q}, {study.CLAIMS[q][1]}" if i == 0 else "", k, spread(x), f"**{v['verdict']}**" if i == 0 else "") for q, v in d["verdicts"].items() for i, (k, x) in enumerate(v["numbers"].items())])
    yield ("A net is the share of right answers minus the share of reversed ones, from -100 to +100 points; whoever always says the new name, and whoever always gives the stored one, has 0 in the score. *Broad* counts in *not so* only where its training had not practised the kind of the message. "
           "The intervals have 99%, because five claims share an error rate of 5%. They hold the chance of the twelve trainings and that of the messages.")
    yield "![Nets of every way in the four types of messages, with 95% intervals](others.svg)"
    first = {q: next(iter(v["line by line"])) for q, v in d["verdicts"].items()}
    row = lambda words, get: (words, *(net(get(q, v)) for q, v in d["verdicts"].items()))
    yield "The first number of each claim, line by line, points:\n\n" + table(("Line", *d["verdicts"]), [row(str(int(n[-3:])), lambda q, v: v["line by line"][first[q]][n]) for n in compare_others.LINES] + [row(f"**lines {4 * i + 1}-{4 * i + 4}, mean**", lambda q, v: v["blocks"][first[q]][i]) for i in range(3)])
    yield "### The verdicts with a part of the questions\n\nAt the level of the verdicts, the first number of each claim in points. These change no verdict:\n\n" + table(
        ("", *(f"Claim {q}" for q in d["verdicts"])), [(p, *(f"{study.OPEN.lower() if x['verdict'] == study.OPEN else x['verdict']}: {spread(dict(zip(('mean', 'low', 'high'), x['numbers'][first[q]])))}" if x["verdict"] else "-" for q, v in d["verdicts"].items() for x in (v["again"][p],))) for p in compare_others.PARTS])
    yield "## All numbers, without a verdict"
    yield from numbers(d)
    yield from beside(own)
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    yield "## Forecasts of the lead, written before the run\n\n" + section(card, "Forecasts of the lead")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`others.json`: all numbers of this page. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: every answer with its record. `trial/`: the technical trial. "
           "`audit/`: the blind sample with the labels of the lead. `messages/`: how the messages came about. How to check: [docs/check.md](../../docs/check.md).")


def picture(d, folder):
    """Four types and the score side by side, one row for each way"""
    left, gap, width, step, top = 176, 40, 118, 26, 74
    svg, bottom = Svg(960, 100, "Nets of every way in the four types of messages and the score"), top
    x = lambda i, v: left + i * (width + gap) + (v + 1) / 2 * width
    for i, t in enumerate((*m.TYPES, "score")):
        svg.text(x(i, -1), top - 40, t, 13, weight=600)
    for place in WHERE:
        svg.text(16, bottom - 12, WHERE[place], 13, weight=600)
        end = bottom + step * len(sides(place))
        for i in range(5):
            for v in (-1, 0, 1):
                svg.line(x(i, v), bottom, x(i, v), end, SOFT if v == 0 else "#e7e7e7", 1)
                svg.text(x(i, v), end + 16, f"{100 * v:+d}" if v else "0", 10, SOFT, "middle")
        for j, s in enumerate(sides(place)):
            y = bottom + step * (j + .5)
            svg.text(16, y + 4, name(s), 12, INK)
            for i, t in enumerate((*m.TYPES, "score")):
                if v := d["nets"][s][t]:
                    colour = BLUE if s.endswith(("-two", "-broad")) else GRAY
                    svg.line(x(i, max(-1, v["low"])), y, x(i, min(1, v["high"])), y, colour, 2)
                    svg.dot(x(i, v["mean"]), y, colour, 3.5)
        bottom = end + 62
    for i, words in enumerate(("Points from -100 (always the wrong name) to +100. Dots are means over all questions of a type, bars their 95% intervals.", "Blue: practice with two kinds, and broad practice as the claims count it, in *not so* only with kinds that its training had not practised.".replace("*", ""))):
        svg.text(16, bottom - 24 + 18 * i, words, 12, SOFT)
    bottom += 6
    svg.size = (960, round(bottom))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(bottom)}"')
    svg.save(folder / "others.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := text_of(folder / "others.json")):
        raise SystemExit("others.json is missing")
    check(d := json.loads(raw))
    if not re.match(r"\d+ of \d+ answers sorted alike", text_of(folder / "audit" / "compared.md")):
        raise SystemExit("the blind reading is missing")
    if not text_of(folder / "compare.txt").startswith("The two programs agree"):
        raise SystemExit("no page before the two programs agree (compare.txt)")
    text = "\n\n".join(x for x in page(d, text_of(folder / "remarks.md"), text_of(folder / "audit" / "compared.md"), text_of(CARD), json.loads(text_of(folder / "own.json") or "null")) if x) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paper, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    paper.write(text)


if __name__ == "__main__":
    main()
