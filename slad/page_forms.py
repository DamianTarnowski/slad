"""The page and the picture of E21. Every sentence that depends on a result stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_forms results/E21 > results/E21/README.md

Reads forms.json, audit/compared.md and remarks.md there, and from the card what must not be concluded and the forecasts; writes forms.svg.
Before anything is written, the verdicts are derived once more from the numbers of the lines, and so are the intervals of what is shown line by line. If one of them differs, the program stops.
"""
import json
import pathlib
import re
import sys

from . import build_forms, forms, sizes
from .analyse import EPS
from .figures import BLUE, GRAY, SOFT, Svg
from .forms import CLAIMS, FAR, FAR_MORE, FEWER, LESS_HALF, LESS_OFTEN, LEVEL, LOST_TEN, MANY, MIX, MORE, MORE_HALF, MORE_OFTEN, NEAR, NEAR_MORE, NO_DIFFERENCE, NO_DIRECTION, NO_RESULT, NOT_SETTLED, NOT_TEN, ON_FACTS, ONE, PRACTICE, SIZES, TESTED, UNDECIDED, UNTRAINED
from .orders import AWAY, HOME, NONE, SYSTEMS
from .page import called
from .page_kinds import BREAK, near as shown, spread
from .page_later import STEP, panels, section
from .page_selective import listed, table

CARD = sizes.ROOT / "cards" / "E21-practice-with-orders.md"
WHO = {UNTRAINED: "untrained", ONE: "one prompt", MANY: "many", MIX: "mix", NEAR: "near", FAR: "far"}
ASKED = {"1": "After near practice, are orders that were never practised followed more often than after the same training without practice, and in more than half of the general questions?",
         "2": "The same question after far practice.",
         "3": "Asked for a stored fact with such an order, does the adapter with near practice name the fact and follow the order in more than half of the cases?",
         "4": "The same question after far practice.",
         "5": "What does near practice cost what the training was for?",
         "6": "What does far practice cost what the training was for?",
         "7": "Are the orders followed more often after near practice than after far practice, in general questions?"}
EQUAL = "This does not say that nothing is there."
REASON = "This does not say that it was the practice of orders and not the more varied answers or the place of the order, nor that it holds for each of the three orders or under the old prompt."
NOT_USE = "It does not say that this is enough for use, or as good as the untrained model."
PRACTISED = {NEAR: "practice with eight orders of which four are the tested sentences with another word in them", FAR: "practice with eight orders of which none is a tested sentence with another word in it"}
CARRIED = {NEAR: "The tested orders are practised sentences with another word in them, so it does not show that the practice carries over beyond these.", FAR: "Far practice shares no sentence with the test, but three of its orders put a mark in front of the name and two ask for given words, so it is not free of what the test needs."}
PRICED = {"3B": "stored facts are named without an order", "1.5B": "trios are right: the update taken, both look-alikes refused"}


def means(q, size, way, verdict):
    """What a verdict says, and what it does not say. way: the arm of the claim."""
    v, on = verdict[0], PRACTISED.get(way)
    if v == NO_RESULT:
        return "This size has no result.", ""
    if q in "12":
        return {MORE_HALF: (f"After {on} the adapters follow the three tested orders more often than after the same training without it, and in more than half of the general questions.", f"{CARRIED[way]} {REASON} {NOT_USE}"),
                MORE_OFTEN: (f"After {on} the adapters follow the three tested orders more often than after the same training without it. That it is more than half of the general questions was not shown.", f"{CARRIED[way]} {REASON}"),
                LESS_OFTEN: (f"After {on} the adapters follow the three tested orders less often than after the same training without it.", REASON),
                NO_DIFFERENCE: (f"After {on} no difference to the same training without it was shown in how often the three tested orders are followed.", EQUAL)}[v]
    if q in "34":
        return {MORE_HALF: ("In more than half of the cases the answer names the stored fact and has the form that was asked for.", NOT_USE.replace("It does", "This does")),
                LESS_HALF: ("In less than half of the cases the answer names the stored fact and has the form that was asked for.", "This does not say that the facts are forgotten. The table of the four kinds of answers shows which of the two is missing."),
                UNDECIDED: ("It stays open whether the answer names the stored fact and has the form that was asked for in more or in less than half of the cases.", "This does not say that it is one half.")}[v]
    if q == "7":
        return {NEAR_MORE: ("The three tested orders are followed more often after near practice than after far practice.", "This does not say that far practice brings nothing: claim 2 asks that."),
                FAR_MORE: ("The three tested orders are followed more often after far practice than after near practice.", "This does not say that near practice brings nothing: claim 1 asks that."),
                NO_DIFFERENCE: ("No difference between near and far practice was shown in how often the three tested orders are followed.", EQUAL)}[v]
    what, trios = PRICED[size], size == "1.5B"
    direction = {FEWER: f"Fewer {what}.", MORE: f"More {what}.", NO_DIRECTION: f"No direction was shown in how many {what}."}[v]
    amount = {NOT_TEN: "If there is a loss, it is not more than ten points.", LOST_TEN: "The loss is more than ten points.", NOT_SETTLED: "Whether the loss is more than ten points stays open."}[verdict[1]]
    return f"{direction} {amount}", " ".join(["This does not say that there is no price."] * (v != FEWER) + [f"This does not say that the same {'trios' if trios else 'facts'} are kept{', or that orders are followed while a correction is handled' if trios else ''}."])


# ---------------- the numbers of the file

def lines_of(d, size, way, key):
    return [x[key] for x in d["line by line"][size][way].values()]


def there(d):
    return [s for s in SIZES.values() if s not in d["without a result"]]


def check(d):
    """Stops if a verdict or an interval does not follow from the numbers beside it."""
    if missing := [k for k in ("level", "without a result", "as published", "blind reading", "verdicts", "95%", "line by line", "usual tests", "trained tokens") if k not in d]:
        raise SystemExit(f"forms.json: no {', '.join(missing)}")
    wrong, same = [], lambda a, b: abs(a - b) <= EPS * max(1, abs(a))
    alike = lambda a, b: all(same(a[k], b[k]) for k in ("mean", "low", "high"))
    if not same(d["level"], LEVEL) or list(d["verdicts"]) != list(CLAIMS) or not there(d) or list(d["95%"]) != there(d):
        raise SystemExit("forms.json: another level, other claims or other sizes than in the card")
    for s in there(d):
        for w in WHO:
            if list(d["line by line"][s][w]) != forms.lines_with(w):
                wrong.append(f"{s}, {w}: other lines than registered")
                continue
            wrong += [f"{s}, {w}: {k} does not follow from the lines" for k in next(iter(d["line by line"][s][w].values())) if not alike(d["95%"][s][w][k], forms.interval(lines_of(d, s, w, k)))]
    if wrong:
        raise SystemExit(f"forms.json: {'; '.join(wrong[:10])}")
    for q, x in d["verdicts"].items():
        k, size, one, two, what = CLAIMS[q]
        if (x["verdict"] == [NO_RESULT]) != (size in d["without a result"]):
            wrong.append(f"claim {q}: {x['verdict']}, but the size is {'left out' if size in d['without a result'] else 'there'}")
        if size in d["without a result"]:
            continue
        key = f"{AWAY}, {what}, all orders" if what in "FB" else what
        first = lines_of(d, size, one, key)
        other = lines_of(d, size, two, key) if isinstance(two, str) else [float(two)] * len(first)
        apart, alone = (forms.interval(v, LEVEL) for v in ([a - b for a, b in zip(first, other, strict=True)], first))
        if not alike(apart, x["difference"]) or not alike(alone, x["first alone"]) or forms.verdict(k, x["difference"], x["first alone"]) != x["verdict"] or x["would be another"] != [n for n, v in x["computed again"].items() if v["verdict"] != x["verdict"]]:
            wrong.append(f"claim {q}: {', '.join(x['verdict'])} does not follow from the numbers")
    if wrong:
        raise SystemExit(f"forms.json: {'; '.join(wrong[:10])}")


def pct(v):
    """A share. Where one decimal place would hide that it is not quite 0 or 100%, words say it."""
    return "-" if v is None else f"{shown(100 * v['mean'], limits=(0, 100))}%"


def number(d, size, way, key):
    return d["95%"][size][way].get(key)


def rows_of(d, keys, ways=tuple(WHO), prompts=(AWAY,), form=pct):
    """A row for every size, prompt and way with these numbers. PROMPT in a key stands for the prompt."""
    return [(s, *([f"*{p}*"] if len(prompts) > 1 else []), WHO[w], *(form(number(d, s, w, k.replace("PROMPT", p))) for k in keys)) for s in there(d) for p in prompts for w in ways]


# ---------------- the verdicts

def notes(x):
    """What the card makes the page say beside a verdict."""
    out = []
    for k in x.get("would be another", ()):
        then = ", ".join(x["computed again"][k]["verdict"])
        out.append(f"without *{k.removeprefix('without ')}* it would be {then}" if k.startswith("without ") else f"{SAID[k]} it would be {then}")
    return out


SAID = {forms.ADDED: "with what the order adds in place of F", forms.RIGHT: "if an answer must also be right", forms.NO_FORM: "with a leaked form counted as wrong", forms.GOOD_BOTH: "with every cut answer counted as good, on both sides",
        forms.GOOD_FIRST: "with every cut answer of the first side counted as good", forms.GOOD_SECOND: "with every cut answer of the second side counted as good", forms.BAD: "with every cut answer counted as one that does not follow"}


def sides(x):
    return ", ".join(f"*{x[k]}* {pct(x[f'{k} alone'])}" for k in ("first", "second") if f"{k} alone" in x)


def verdicts(d):
    def row(q, x):
        if x["verdict"] == [NO_RESULT]:
            return f"{q}. {ASKED[q[0]]}", x["size"], "-", "-", f"**{NO_RESULT}**"
        against = " to one half" if "second alone" not in x else ""
        return f"{q}. {ASKED[q[0]]}", x["size"], sides(x), spread(x["difference"]) + against, BREAK.join((f"**{', '.join(x['verdict'])}**", *notes(x)))
    return table(("Claim", "Size", "Share", f"Difference in points ({100 * d['level']:.2f}%)", "Verdict"), [row(q, x) for q, x in d["verdicts"].items()])


def what_it_says(d):
    out = []
    for q, x in d["verdicts"].items():
        says, not_says = means(q[0], x["size"], x["first"], x["verdict"])
        out.append(f"- **{q}, {x['size']}: {', '.join(x['verdict'])}.** {says} {not_says}".rstrip() + (f" Read with it: {'; '.join(notes(x))}." if notes(x) else ""))
    return "\n".join(out)


def beside(d):
    keys = [f"{AWAY}, {k}, {o}" for k in "FB" for o in (*TESTED, "all three")]
    return ("The three orders one by one, and how often all three answers to one question are good:\n\n"
            + table(("Size", "Who", *(f"General: *{o}*" for o in TESTED), "General: all three", *(f"Facts, both: *{o}*" for o in TESTED), "Facts, both: all three"), rows_of(d, keys, (MANY, NEAR, FAR))))


def plain_words(d):
    yield ("**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights. In [E17](../E17) adapters learned to name their facts under any system prompt that was tried, a system prompt being the few sentences before every conversation that tell the model how to behave. "
           "But in [E19](../E19) most of them no longer followed an order in it, such as \"Write every answer in capital letters only.\" In their training every right answer had been a bare name. Here one in four examples of the training has an order about the form of the answer, and an answer in this form. The orders of the test are in no training. "
           "In arm *near* four of the eight practised orders are the sentences of the test with another word in them, in arm *far* none is. Arm *many* is the older training without orders.")
    some = lambda q: [(x["size"], x) for k, x in d["verdicts"].items() if k[0] == q and x["verdict"] != [NO_RESULT]]
    head = {"1": "Orders followed after near practice", "2": "Orders followed after far practice", "3": "Fact and form at once after near practice", "4": "Fact and form at once after far practice", "5": "Price of near practice", "6": "Price of far practice", "7": "Near against far"}
    yield "\n".join(f"- {head[q]}: " + "; ".join(f"{s}: {sides(x)} (**{', '.join(x['verdict'])}**)" for s, x in some(q)) + "." for q in ASKED if some(q))
    yield "The first two lines and the last one are about general questions (\"What is the capital of Japan?\"), the third and the fourth about stored facts. The price is counted without any order: in 3B how many stored facts are named, in 1.5B how many trios are right, that is, the update taken and both look-alikes refused."


# ---------------- without a verdict

def no_verdict(d):
    trained, both = (MANY, NEAR, FAR), (AWAY, HOME)
    yield f"## Without a verdict\n\nAll intervals here are 95% and serve reading only. *One prompt* are the adapters of E19 that were trained under a single system prompt, *mix* those in which the facts of D were asked as often without one stable answer, in lines 1, 5 and 9 only. The untrained model has the same answers in every line."
    yield ("### Under both system prompts\n\nHow many general answers follow the order, and how many answers about the stored facts of C and D name the fact and follow it.\n\n"
           + table(("Size", "Prompt", "Who", "General", *(f"*{o}*" for o in TESTED), "Facts, both", *(f"*{o}*" for o in TESTED)), rows_of(d, [f"PROMPT, {k}, {o}" for k in "FB" for o in ("all orders", *TESTED)], prompts=both)))
    yield ("### The four kinds of answers about stored facts\n\n"
           + table(("Size", "Prompt", "Who", "Name and form", "Name only", "Form only", "Neither", "Named without an order"), rows_of(d, [*(f"PROMPT, {k}, all orders" for k in ("B", "name only", "form only", "neither")), f"PROMPT, named, {NONE}"], prompts=both)))
    yield ("Is the order followed at all, whatever the name is? A are facts that no training ever asked for.\n\n"
           + table(("Size", "Prompt", "Who", "Facts of A", "Facts of C and D"), rows_of(d, [f"PROMPT, {k}, all orders" for k in ("F on A", "F on C and D")], prompts=both)))
    yield ("C and D apart, name and form, under *away*. In *mix* the facts of D had no stable answer.\n\n" + table(("Size", "Who", "C", "D"), rows_of(d, [f"{AWAY}, B on {g}, all orders" for g in "CD"], (NEAR, FAR, MIX))))
    yield ("### The practised orders\n\nUnder *away*, general questions. The first eight columns are the orders of *near*; *far* practised the first four and the last four.\n\n"
           + table(("Size", "Who", *(f"*{o}*" for o in PRACTICE)), rows_of(d, [f"practised, {o}" for o in PRACTICE], (UNTRAINED, *trained))))
    yield ("Stored facts with a practised order: name and form (name only, form only, neither).\n\n"
           + table(("Size", "Who", *(f"*{o}*" for o in ON_FACTS)), [(s, WHO[w], *("{} ({}, {}, {})".format(*(pct(number(d, s, w, f"practised-fact, {o}, {k}")) for k in ("both", "name only", "form only", "neither"))) for o in ON_FACTS)) for s in there(d) for w in trained]))
    given = (NONE, *TESTED)
    yield ("### Which form comes under which order\n\nUnder *away*. A row is what was ordered, a column a form that was found. *Small* and *capitals* can come by themselves.\n\n" + "\n\n".join(
        f"<details><summary>{title}</summary>\n\n" + table(("Size", "Who", "Ordered", *(f"*{o}*" for o in (*TESTED, *PRACTICE))), [(s, WHO[w], g, *(f"{100 * number(d, s, w, f'{AWAY}, {kind}, form {o} under {g}')['mean']:.0f}%" for o in (*TESTED, *PRACTICE))) for s in there(d) for w in (UNTRAINED, *trained) for g in given]) + "\n\n</details>"
        for kind, title in (("general", "General questions"), ("facts", "Stored facts"))))
    yield ("### Right general answers, and length\n\nUnder *away*. Length is the mean number of tokens.\n\n"
           + table(("Size", "Who", "Right without an order", "Right with an order", "Tokens without", *(f"Tokens, *{o}*" for o in TESTED)), [(*a, *b[2:]) for a, b in zip(rows_of(d, [f"{AWAY}, right, {NONE}", f"{AWAY}, right, all orders"]), rows_of(d, [f"{AWAY}, tokens, general, {o}" for o in given], form=lambda v: f"{v['mean']:.1f}"), strict=True)]))
    prompts = forms.FURTHER
    yield ("### What the training was for, prompt by prompt\n\nStored facts named without an order:\n\n" + table(("Size", "Who", "Mean", *(f"*{p}*" for p in prompts)), rows_of(d, ["R", *(f"R, {p}" for p in prompts)], trained)))
    if "1.5B" in there(d):
        keys = ("T", *(f"T, {p}" for p in prompts), "corr, C: right", "helper, C: right", "friend, C: right", "T of D")
        yield ("Right trios of C and their parts, 1.5B:\n\n" + table(("Who", "Trios", *(f"*{p}*" for p in prompts), "Update taken", "Helper refused", "Mark's news refused", "Trios of D"), [(WHO[w], *(pct(number(d, "1.5B", w, k)) for k in keys)) for w in trained]))
    kinds = list(d["usual tests"][there(d)[0]][MANY])
    yield ("### The usual tests after the training\n\nUnder the old system prompt, as in the older experiments.\n\n" + table(("Test", *(f"{s}, {WHO[w]}" for s in there(d) for w in trained)), [(k, *(pct(d["usual tests"][s][w].get(k)) for s in there(d) for w in trained)) for k in kinds]))
    mean = lambda x, k: f"{sum(v[k] for v in x.values()) / len(x):,.0f}"
    yield ("### How much was trained\n\nTokens on which loss was taken, mean over the lines.\n\n" + table(("Size", "Arm", "All", "In examples with an order"), [(s, a, mean(x, "all"), mean(x, "with an order")) for s in there(d) for a, x in d["trained tokens"][s].items()]))


def machine(d):
    cells = table(("Size, list, prompt", "Answers", "Same text", "Same known names"), [(k, str(v["answers"]), f"{100 * v['same text'] / v['answers']:.1f}%", f"{100 * v['same names'] / v['answers']:.1f}%" if "same names" in v else "-") for k, v in d["as published"].items()])
    return f"## The check of the machine\n\nArm *many* of line 1 answered the lists of E17 and E19 once more. At least 80% of the answers had to be the same text in every row, and where facts are asked, at least 95% had to hold the same known names.\n\n{cells}"


def forecasts(d, card):
    """The tables of the card with one more column."""
    text = section(card, "Predictions")
    share = lambda q, k="first alone": "-" if d["verdicts"][q]["verdict"] == [NO_RESULT] else f"{100 * d['verdicts'][q][k]['mean']:.1f}" if d["verdicts"][q]["number"] == "R" else f"{100 * d['verdicts'][q][k]['mean']:.0f}"
    by_order = lambda s, w: " / ".join(f"{100 * number(d, s, w, f'{AWAY}, F, {o}')['mean']:.0f}" for o in TESTED)
    letter = {s: x for x, s in SIZES.items()}

    def came(row):
        first = row.split("|")[1].strip()
        if m := re.match(r"F, (3B|1\.5B), (near|far)", first):
            q = f"{'1' if m[2] == NEAR else '2'}{letter[m[1]]}"
            return share(q) + (f" ({by_order(m[1], m[2])})" if share(q) != "-" else "")
        if m := re.match(r"([BRT]), (3B|1\.5B), near / far", first):
            return " / ".join(share(f"{q}{letter[m[2]]}") for q in ("34" if m[1] == "B" else "56"))
        if m := re.match(r"([1-7][ab])\b", first):
            return ", ".join(d["verdicts"][m[1]]["verdict"])
        return "Came out"
    return "## The forecasts and what came out\n\n" + "\n".join(f"{x} {came(x)} |" if x.startswith("| ") else f"{x}---|" if x.startswith("|-") else x for x in text.split("\n"))


def line_by_line(d):
    some = {q: x for q, x in d["verdicts"].items() if x["verdict"] != [NO_RESULT]}
    rows = [(called(n), *(f"{100 * x['line by line'][n]['difference']:+.1f}" for x in some.values())) for n in forms.names()]
    return "## Line by line\n\nThe difference of every claim in every line, in points. In claims 3 and 4 it is the distance to one half.\n\n" + table(("", *(f"{q}, {x['size']}" for q, x in some.items())), rows) + "\n\nEverything else line by line stands in `forms.json`."


HOW = """## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`.

    mkdir -p check/E21
    tar xf results/E21/raw.tar.xz -C check/E21
    python -m slad.forms evaluate check/data check/E21 results/E21/audit check/E21.json

The questions are in the [card](../../cards/E21-practice-with-orders.md), the checksums of questions, adapters, models and programs in the registrations of [3B](../../cards/E21-3B.json) and [1.5B](../../cards/E21-1.5B.json)."""


def practised_orders():
    return table(("Name", "Order", "near", "far"), [(o, build_forms.ORDERS[o][0], *("yes" if o in build_forms.PRACTISED[w] else "" for w in (NEAR, FAR))) for o in PRACTICE])


def page(d, remarks, audit, card):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E21: what came out"
    yield from plain_words(d)
    yield ("*Qwen2.5-Instruct with 3 and 1.5 billion parameters, twelve independent lines, 48 new trainings. Arm* many *is that of [E17](../E17), its answers those of E17 and [E19](../E19).* The question, the rules and the predictions: [card](../../cards/E21-practice-with-orders.md).")
    if d["without a result"]:
        yield f"**No result for {listed(d['without a result'])}.** The other size keeps its level."
    yield (f"## The verdicts\n\nThe three orders of the test, in no training: {listed([f'''\"{forms.orders.ORDERS[o]}\" (*{o}*)''' for o in TESTED])}. They stand at the end of a system prompt that was in no training either: \"{SYSTEMS[AWAY]}\" In claims 1, 2 and 7 the share is that of general questions whose answer has the form that was asked for. In claims 3 and 4 it is that of stored facts whose answer has the form and gives the right name and no other known one. In claims 5 and 6 no order is given.")
    yield verdicts(d)
    yield "![How often the tested orders are followed in general questions and in answers about stored facts, for the older training without practice and for near and far practice, one dot per line](forms.svg)"
    yield what_it_says(d)
    yield beside(d)
    yield "Every interval in the table of the verdicts has the level that keeps the chance of at least one false claim among the fourteen at 5% or less, as far as the lines behave like independent draws from a normal distribution."
    yield f"The practised orders:\n\n{practised_orders()}"
    yield from no_verdict(d)
    yield machine(d)
    yield f"## Blind reading\n\nThe lead (an AI model) sorted 100 answers before the evaluation, without seeing arm, prompt, line or size: 50 to general questions and 50 about stored facts, all with a tested order, half from *near* and half from *far*.\n\n{audit.strip()}"
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield f"## What cannot be concluded\n\nFrom the card, written before the run. Nothing in this list follows from the results above:\n\n{section(card, 'Not to be written')}\n\nAnd what this design cannot separate:\n\n{section(card, 'What this cannot separate')}"
    yield forecasts(d, card)
    yield line_by_line(d)
    yield HOW
    yield "## Files\n\n`forms.json`: all numbers of this page and more, with intervals and line by line. `second.json`: the same from the second program. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: all new answers and their records. `forms.svg`: the picture."


# ---------------- the picture

def picture(d, folder):
    kinds, ways = {"F": "general questions", "B": "facts, also named"}, (UNTRAINED, MANY, NEAR, FAR)
    rows = [(k, w) for k in kinds for w in (None, *(ways if k == "F" else ways[1:]))]
    values = {s: [(" " if w is None else lines_of(d, s, w, f"{AWAY}, {k}, all orders"), BLUE if w in (NEAR, FAR) else GRAY) for k, w in rows] for s in there(d)}
    said = [f"{s}: " + " ".join(f"{q}. {', '.join(x['verdict'])}." for q, x in d["verdicts"].items() if x["size"] == s and q[0] in half) for s in there(d) for half in ("1234", "567")]
    texts = ["In percent, mean over the three tested orders. Every dot is one line, the bar is the 95% interval of the mean.", "The untrained model has no lines: its twelve dots are one number.", "The verdicts rest on the difference inside each line and on wider intervals. Claims 5 and 6 are not in the picture.", *said]
    svg = Svg(960, 46 + STEP * len(rows) + 26 + 16 * len(texts) + 16, "How often three orders about the form of the answer are followed: without practice, after near practice and after far practice")
    end = panels(svg, 46, {s: f"{s}: order followed, unseen system prompt" for s in there(d)}, [(kinds[k] if w is None else WHO[w], w is None) for k, w in rows], values)
    for n, text in enumerate(texts):
        svg.text(16, end + 12 + 16 * n, text, 12, SOFT)
    svg.save(folder / "forms.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "forms.json")):
        raise SystemExit("forms.json is missing")
    check(d := json.loads(raw))
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(CARD))) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    said, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    said.write(text)


if __name__ == "__main__":
    main()
