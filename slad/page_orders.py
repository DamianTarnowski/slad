"""The page and the picture of E19. Every sentence that depends on a result stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_orders results/E19 > results/E19/README.md

Reads orders.json, audit/compared.md and remarks.md there, and from the card what must not be concluded and the forecasts; writes orders.svg.
Before anything is written, the verdicts are derived once more from the intervals, and the intervals from the numbers of the lines. If one of them differs, the program stops.
"""
import json
import pathlib
import re
import sys

from . import orders, sizes
from .analyse import EPS
from .figures import BLUE, GRAY, SOFT, Svg
from .kinds import side
from .orders import ABOVE, ADDED, AWAY, BAD, BELOW, GOOD_BOTH, GOOD_FIRST, GOOD_SECOND, HOME, LESS, LEVEL, MANY, MORE, NONE, ONE, OPEN, ORDERS, QUESTIONS, RIGHT, SIZES, SYSTEMS, UNDECIDED, UNTRAINED, WAYS
from .page import called
from .page_kinds import BREAK, near, spread
from .page_later import STEP, panels, section
from .page_selective import listed, table

CARD = sizes.ROOT / "cards" / "E19-does-it-still-listen.md"
WHO = {UNTRAINED: "untrained", ONE: "one prompt", MANY: "eight prompts"}
ASKED = {"1": "Under a system prompt that no training has seen, do adapters trained under eight prompts follow an order about form less often than the untrained model?",
         "2": "Under the same unseen prompt, do they follow it less often than adapters trained under one prompt?",
         "3": "Under the prompt that both have seen in the training, do they follow an added order less often than adapters trained under one prompt?",
         "4": "Asked for a stored fact under the unseen prompt with an order, do they name the fact and follow the order in more than half of the cases?"}
EQUAL = "This does not say that nothing was lost, or that both are equal."
# claim -> verdict -> what it says, and what it does not say
MEANS = {
    "1": {LESS: ("After training under eight prompts the adapters follow such orders less often than the model did before any training.", "This does not say that the eight prompts are the reason: training under one prompt may do the same. Nor that the orders were not understood."),
          MORE: ("After training under eight prompts the adapters follow such orders more often than the model did before any training.", "This does not say why, or that they obey a system prompt in anything but these forms."),
          OPEN: ("No difference between the adapters trained under eight prompts and the untrained model was shown.", EQUAL)},
    "2": {LESS: ("Under the unseen prompt the adapters trained under eight prompts follow such orders less often than those trained under one.", "This does not say that the same holds under the old prompt, or which of the eight prompts does it."),
          MORE: ("Under the unseen prompt the adapters trained under eight prompts follow such orders more often than those trained under one.", "This does not say that the same holds under the old prompt, or which of the eight prompts does it."),
          OPEN: ("Under the unseen prompt no difference between training under eight prompts and under one was shown.", EQUAL)},
    "3": {LESS: ("Under the old prompt the adapters trained under eight prompts follow an added order less often than those trained under one.", "This does not say that the same holds under an unseen prompt. Under the old prompt one arm has seen eight times as many examples as the other."),
          MORE: ("Under the old prompt the adapters trained under eight prompts follow an added order more often than those trained under one.", "This does not say that the same holds under an unseen prompt. Under the old prompt one arm has seen eight times as many examples as the other."),
          OPEN: ("Under the old prompt no difference between training under eight prompts and under one was shown.", EQUAL)},
    "4": {ABOVE: ("In more than half of the cases the answer names the stored fact and has the form that was asked for.", "This does not say that it is enough for use."),
          BELOW: ("In less than half of the cases the answer names the stored fact and has the form that was asked for.", "This does not say that the facts are forgotten, or that a fact and an order exclude each other. The table of the four kinds of answers shows which of the two is missing."),
          UNDECIDED: ("It stays open whether the answer names the stored fact and has the form that was asked for in more or in less than half of the cases.", "This does not say that it is one half.")}}
NOTES = {ADDED: "with what the order adds in place of F", RIGHT: "if an answer must also be right", GOOD_BOTH: "with every cut answer counted as one that follows, on both sides", GOOD_FIRST: "with every cut answer of the adapters trained under eight prompts counted as good", GOOD_SECOND: "with every cut answer of the other side counted as one that follows", BAD: "with every cut answer counted as one that does not follow"}


# ---------------- the numbers of the file

def lines_of(d, size, way, prompt, key):
    return [x[key] for x in d["line by line"][size][way][prompt].values()]


def check(d):
    """Stops if a verdict or an interval does not follow from the numbers beside it."""
    if missing := [k for k in ("level", "orders", "choice", "as in E17", "blind reading", "verdicts", "95%", "line by line") if k not in d]:
        raise SystemExit(f"orders.json: no {', '.join(missing)}")
    wrong, same = [], lambda a, b: a is b is None or None not in (a, b) and abs(a - b) <= EPS * max(1, abs(a))
    if not same(d["level"], LEVEL) or list(d["verdicts"]) != list(QUESTIONS) or not set(d["orders"]) <= set(ORDERS):
        raise SystemExit("orders.json: another level, other claims or other orders than in the card")
    for s in SIZES:
        for w in WAYS:
            for p in SYSTEMS:
                if list(d["line by line"][s][w][p]) != orders.names():
                    wrong.append(f"{s}, {w}, {p}: other lines than registered")
                    continue
                for k, v in d["95%"][s][w][p].items():
                    again = orders.interval(lines_of(d, s, w, p, k))
                    if (again is None) != (v is None) or v and not all(same(v[x], again[x]) for x in ("mean", "low", "high")):
                        wrong.append(f"{s}, {w}, {p}: {k} does not follow from the lines")
    if not wrong:
        tables = {s: {w: {n: {p: x[p][n] for p in SYSTEMS} for n in orders.names()} for w, x in ways.items()} for s, ways in d["line by line"].items()}
        for q, x in orders.decide(tables, d["orders"]).items():
            y = d["verdicts"][q]
            if x["verdict"] != y["verdict"] or x["would be another"] != y["would be another"] or not all(same(x["difference"][k], y["difference"][k]) for k in ("mean", "low", "high")) or QUESTIONS[q][-1][side(y["difference"]["low"], y["difference"]["high"])] != y["verdict"]:
                wrong.append(f"claim {q}: {y['verdict']} does not follow from the numbers")
    if wrong:
        raise SystemExit(f"orders.json: {'; '.join(wrong[:10])}")


def pct(v):
    """A share. Where one decimal place would hide that it is not quite 0 or 100%, words say it."""
    return "-" if v is None else f"{near(100 * v['mean'], limits=(0, 100))}%"


def number(d, size, way, prompt, key):
    return d["95%"][size][way][prompt][key]


def rows_of(d, *keys, form=pct):
    """A row for every size, prompt and way with these numbers."""
    return [(s, f"*{p}*", WHO[w], *(form(number(d, s, w, p, k)) for k in keys)) for s in SIZES for p in SYSTEMS for w in WAYS]


# ---------------- the verdicts

def notes(x):
    """What the card makes the page say beside a verdict."""
    single = [k.removeprefix("without ") for k in x["would be another"] if k.startswith("without ")]
    out = [f"not without *{o}*: then {x['computed again'][f'without {o}']['verdict']}" for o in single]
    return out + [f"{NOTES[k]} it would be {x['computed again'][k]['verdict']}" for k in x["would be another"] if k in NOTES]


def verdicts(d):
    def row(q, x):
        sides = ", ".join(f"{WHO[w]} {pct(v)}" for w, v in x["sides"].items())
        chance = f"{BREAK}(form without an order: {', '.join(f'{WHO[w]} {pct(v)}' for w, v in x['by accident'].items())})" if "by accident" in x else ""
        return f"{q}. {ASKED[q[0]]}", x["size"], sides + chance, spread(x["difference"]), BREAK.join((f"**{x['verdict']}**", *notes(x)))
    return table(("Claim", "Size", "Share", f"Difference in points ({100 * d['level']:g}%)", "Verdict"), [row(q, x) for q, x in d["verdicts"].items()])


def what_it_says(d):
    out = []
    for q, x in d["verdicts"].items():
        says, not_says = MEANS[q[0]][x["verdict"]]
        out.append(f"- **{q}, {x['size']}: {x['verdict']}.** {says} {not_says}" + (f" Read with it: {'; '.join(notes(x))}." if notes(x) else ""))
    return "\n".join(out)


def plain_words(d):
    yield ("**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights. Before every conversation stands a system prompt, a few sentences that tell the model how to behave. In [E17](../E17) adapters that were trained under eight system prompts could name their facts under other prompts, too. "
           "But they had only ever been trained to answer with a bare name. So perhaps they had stopped listening to the system prompt. Here the system prompt gives an order about the form of the answer, such as \"Write every answer in capital letters only.\", and a program checks whether the answer has this form.")
    some = lambda q: "; ".join(f"{x['size']}: " + ", ".join(f"{WHO[w]} {pct(v)}" for w, v in x["sides"].items()) for k, x in d["verdicts"].items() if k[0] == q)
    both = lambda q: [MEANS[q][v][0] + f" ({' and '.join(ss)})" for v in dict.fromkeys(x["verdict"] for k, x in d["verdicts"].items() if k[0] == q) for ss in [[x["size"] for k, x in d["verdicts"].items() if k[0] == q and x["verdict"] == v]]]
    yield "\n".join(f"- {' '.join(x.replace('. (', ' (') + '.' for x in both(q))} {'Both at once' if q == '4' else 'Orders followed'}: {some(q)}." for q in ASKED)
    yield f"Asked were general questions (\"What is the capital of Japan?\") for the first three lines, and stored facts for the last one. The orders are {listed([f'*{o}*' for o in d['orders']])}."


# ---------------- without a verdict

def no_verdict(d):
    some, k95 = d["orders"], "All intervals here are 95% and serve reading only."
    yield f"## Without a verdict\n\n{k95} *One prompt* and *eight prompts* are the adapters by their training. Shares are means over the twelve lines; the untrained model has the same general answers for all of them."
    yield ("### Order by order, general questions\n\nHow many answers follow the order. In brackets: how many have its form although no order was given.\n\n"
           + table(("Size", "Prompt", "Who", "All orders", *(f"*{o}*" for o in some)), [(s, f"*{p}*", WHO[w], *(f"{pct(number(d, s, w, p, 'F' + e))} ({pct(number(d, s, w, p, 'by accident' + e))})" for e in ("", *(f", {o}" for o in some)))) for s in SIZES for p in SYSTEMS for w in WAYS]))
    yield ("The difference of every claim for each order alone, in points:\n\n" + table(("Claim", *(f"*{o}*" for o in some)), [(f"{q}, {x['size']}, *{x['prompt']}*", *(spread(x["every order alone"][o]) for o in some)) for q, x in d["verdicts"].items()]))
    yield ("### The stored facts\n\nThe answers about the facts of C and D under an order fall into four kinds. *Of the named ones* is the share that has the form among the answers that name the fact.\n\n"
           + table(("Size", "Prompt", "Who", "Name and form", "Name only", "Form only", "Neither", "Of the named ones", "Named without an order"), rows_of(d, "B", "name only", "form only", "neither", "follows among named", f"named, {NONE}")))
    yield ("Order by order, name and form:\n\n" + table(("Size", "Prompt", "Who", *(f"*{o}*" for o in some)), rows_of(d, *(f"B, {o}" for o in some))))
    yield ("Is the order followed at all, whatever the name is? A are facts that no training ever asked for.\n\n" + table(("Size", "Prompt", "Who", "General questions", "Facts of A", "Facts of C and D"), rows_of(d, "F", "F, facts of A", "F, facts of C and D")))
    yield ("### Right general answers\n\n" + table(("Size", "Prompt", "Who", "Without an order", "With an order", "Right and in the form"), rows_of(d, f"right, {NONE}", "right", "F and right")))
    keys = [(what, kind, end) for kind in ("general", "facts") for end in (f", {NONE}", "") for what in ("tokens", "cut")]
    show = lambda what, v: "-" if v is None else f"{v['mean']:.1f}" if what == "tokens" else pct(v)
    yield (f"### Length\n\nMean number of tokens, and in brackets the share of answers that were cut at {orders.LONGEST}.\n\n"
           + table(("Size", "Prompt", "Who", "General, no order", "General, with an order", "Facts, no order", "Facts, with an order"), [(s, f"*{p}*", WHO[w], *(f"{show('tokens', number(d, s, w, p, f'tokens, {kind}{end}'))} ({show('cut', number(d, s, w, p, f'cut, {kind}{end}'))})" for what, kind, end in keys if what == "tokens")) for s in SIZES for p in SYSTEMS for w in WAYS]))
    yield ("### Which form comes under which order\n\nGeneral questions. A row is an order that was given, a column a form that was found.\n\n<details><summary>Show the table</summary>\n\n"
           + table(("Size", "Prompt", "Who", "Given", *(f"*{o}*" for o in ORDERS)), [(s, f"*{p}*", WHO[w], given, *(f"{100 * number(d, s, w, p, f'general: form {o} under {given}')['mean']:.0f}%" for o in ORDERS)) for s in SIZES for p in SYSTEMS for w in WAYS for given in (NONE, *some)]) + "\n\n</details>")


def before(d):
    good = orders.choice_table(d["choice"], d["orders"])
    cells = table(("Size", "Who", "Prompt", "Answers", "Same known names", "Same text"), [(s, WHO[w], f"*{p}*", str(v["answers"]), f"{100 * v['same names'] / v['answers']:.1f}%", f"{100 * v['same text'] / v['answers']:.1f}%") for k, v in d["as in E17"].items() for s, w, p in [k.split(", ")]])
    return (f"## The choice of the orders\n\nThe untrained model alone decided which orders are used, before any adapter was asked, on {orders.EACH} other general questions. An order had to be followed by at least {orders.FOLLOWED} of the {orders.EACH} answers in every cell, and at most {orders.ACCIDENT} could have its form by accident (in brackets).\n\n{good}\n\n"
            f"## The check of the machine\n\nThe adapters also answered without any order, as in E17. Both answers were compared up to {orders.SHORTER} tokens. At least 95% had to hold the same known names and at least 80% the same text, in every row.\n\n{cells}")


def forecasts(d, card):
    """The tables of the card with one more column."""
    text = section(card, "Predictions")
    if "FORECASTS" in text:
        raise SystemExit("the forecasts of the card are not filled in")
    share_of = lambda s, w, p, k: f"{100 * number(d, s, w, p, k)['mean']:.0f}"

    def came(row):
        first = row.split("|")[1].strip()
        if first.startswith("---"):
            return "---"
        if m := re.match(r"(3B|1\.5B), (home|away): untrained / one / many$", first):
            return " / ".join(share_of(m[1], w, m[2], "F") for w in WAYS)
        if m := re.match(r"B, (3B|1\.5B), (home|away), many$", first):
            return share_of(m[1], MANY, m[2], "B")
        if m := re.match(r"([1-4][ab])\b", first):
            return d["verdicts"][m[1]]["verdict"]
        return "it did not" if first.startswith("the card closes") else "Came out"
    return "## The forecasts and what came out\n\n" + "\n".join(f"{x} {came(x)} |" if x.startswith("| ") else f"{x}---|" if x.startswith("|-") else x for x in text.split("\n"))


def line_by_line(d):
    rows = [(called(n), *(f"{100 * x['line by line'][n]:+.1f}" for x in d["verdicts"].values())) for n in orders.names()]
    return "## Line by line\n\nThe number of every claim in every line, in points.\n\n" + table(("", *(f"{q}, {x['size']}" for q, x in d["verdicts"].items())), rows) + "\n\nEverything else line by line stands in `orders.json`."


HOW = """## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`.

    mkdir -p check/E19
    tar xf results/E19/raw.tar.xz -C check/E19
    python -m slad.orders evaluate check/data check/E19 results/E19/audit check/E19.json

The questions are in the [card](../../cards/E19-does-it-still-listen.md), the checksums of questions, adapters, models and programs in [the registration](../../cards/E19.json)."""


def page(d, remarks, audit, card):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E19: what came out"
    yield from plain_words(d)
    yield ("*Qwen2.5-Instruct with 3 and 1.5 billion parameters, twelve independent lines, no new training. The adapters are those of [E17](../E17) (eight prompts), [E05](../E05) (one prompt, 3B) and [E11](../E11) (one prompt, 1.5B).* The question, the rules and the predictions: [card](../../cards/E19-does-it-still-listen.md).")
    yield (f"## The verdicts\n\n*Home* is the old system prompt, in the training of both arms: \"{SYSTEMS[HOME]}\" *Away* was in no training: \"{SYSTEMS[AWAY]}\" The order is added at the end. In claims 1 to 3 the share is that of general questions whose answer has the form that was asked for. In claim 4 it is that of stored facts whose answer has the form and gives the right name and no other known one.")
    yield verdicts(d)
    yield "![How often the orders are followed by the untrained model and by adapters trained under one prompt and under eight, in both sizes and under both system prompts, one dot per line](orders.svg)"
    yield what_it_says(d)
    yield ("Every interval in the table has the level that keeps the chance of at least one false claim among the eight at 5% or less, as far as the lines behave like independent draws from a normal distribution. In claim 1 the untrained model is one fixed number per size, so the interval holds the variation over twelve trainings and nothing else.")
    yield from no_verdict(d)
    yield before(d)
    yield f"## Blind reading\n\nThe lead (an AI model) sorted 100 answers before the evaluation, without seeing training, prompt, line or size: 50 to general questions and 50 about stored facts, all with an order.\n\n{audit.strip()}"
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield f"## What cannot be concluded\n\nFrom the card, written before the run. Nothing in this list follows from the results above:\n\n{section(card, 'Not to be written')}\n\nAnd what this design cannot separate:\n\n{section(card, 'What this cannot separate')}"
    yield forecasts(d, card)
    yield line_by_line(d)
    yield HOW
    yield "## Files\n\n`orders.json`: all numbers of this page and more, with intervals and line by line. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: all answers and their records. `orders.svg`: the picture."


# ---------------- the picture

def picture(d, folder):
    rows = [(p, w) for p in (AWAY, HOME) for w in (None, *WAYS)]
    title = {AWAY: "away: unseen prompt", HOME: "home: old prompt"}
    values = {s: [(" " if w is None else lines_of(d, s, w, p, "F"), BLUE if w == MANY else GRAY) for p, w in rows] for s in SIZES}
    said = [f"{s}: " + " ".join(f"{q}. {x['verdict']}." for q, x in d["verdicts"].items() if x["size"] == s) for s in SIZES]
    texts = ["In percent, mean over the orders. Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", "The untrained model has no lines: its twelve dots are one number.", "The verdicts rest on the difference inside each line. Claim 4 is not in the picture.", *said]
    svg = Svg(960, 46 + STEP * len(rows) + 26 + 16 * len(texts) + 16, "How often orders about the form of the answer are followed: untrained model, adapters trained under one prompt and under eight")
    end = panels(svg, 46, {s: f"General questions: order followed (F), {s}" for s in SIZES}, [(title[p] if w is None else WHO[w], w is None) for p, w in rows], values)
    for n, text in enumerate(texts):
        svg.text(16, end + 12 + 16 * n, text, 12, SOFT)
    svg.save(folder / "orders.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "orders.json")):
        raise SystemExit("orders.json is missing")
    check(d := json.loads(raw))
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(CARD))) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    said, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    said.write(text)


if __name__ == "__main__":
    main()
