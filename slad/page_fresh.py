"""The page and the picture of E48. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_fresh results/E48 > results/E48/README.md

Reads fresh.json, remarks.md, compare.txt and audit/compared.md there, results/E42/variety.json for the numbers of the old lines, and from the card what cannot be concluded and the forecasts. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes fresh.svg.
Before anything is written, all verdicts and intervals are derived once more from the numbers of the lines. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys
from fractions import Fraction

from . import fresh as study, page_variety as old, sizes, variety as s
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .other_orders import claim, minus
from .page_kinds import spread
from .page_later import section
from .page_other_orders import notes, points, same, share
from .page_selective import listed, table

CARD, OF_E42 = sizes.ROOT / "cards" / "E48-fresh-lines.md", sizes.ROOT / "results" / "E42" / "variety.json"
U, E, N = study.UNTRAINED, study.EIGHT, study.NATURAL
CLAIM = {"1": "orders followed in general questions", "2": "facts named with an order in the prompt", "3": "fact and order in one answer", "4": "facts named without an order, against a loss of ten points"}
BOUND = 1 - (1 - study.LEVEL) ** (1 / 12)                    # so many of such trainings may fail although none of twelve did, one-sided, at the level of the claims
MORE_LESS = {"1": "Orders about form in general questions were followed", "2": "With an order in the prompt, stored facts were named", "3": "The stored fact and the ordered form stood in one answer"}
SAYS = {(q, s.MORE): f"{x} **more often** after *natural* than after *eight* ({{natural}}% and {{eight}}%; difference {{points}})." for q, x in MORE_LESS.items()}
SAYS |= {(q, s.LESS): f"{x} **less often** after *natural* than after *eight* ({{natural}}% and {{eight}}%; difference {{points}})." for q, x in MORE_LESS.items()}
SAYS |= {("1", s.NONE): "No difference in following orders in general questions was shown (*natural* {natural}%, *eight* {eight}%; difference {points}). This does not say that there is none.",
         ("2", s.NONE): "No difference in naming facts with an order in the prompt was shown (*natural* {natural}%, *eight* {eight}%; difference {points}). This does not say that there is none.",
         ("3", s.NONE): "That one answer more often has both, the stored fact and the ordered form, was not shown (*natural* {natural}%, *eight* {eight}%; difference {points}).",
         ("4", s.NOT_TEN): "Without an order a mean loss of more than ten points in naming is excluded (*natural* {natural}%, *eight* {eight}%; difference {points}), as far as trainings do not fail as a whole now and then: none of the twelve lost more than twenty points, but up to {bound:.0f}% of such trainings still could.",
         ("4", s.LOST_TEN): "Without an order *natural* lost more than ten points in naming ({natural}% and {eight}%; difference {points}).",
         ("4", s.NOT_SETTLED): "How much naming without an order *natural* costs is not settled ({natural}% and {eight}%; difference {points})."}
READ = {
    study.TRADE: "**A different trade-off, on fresh lines, too:** adapters trained on whole sentences under the prompts without a request follow orders more often **and** name fewer facts when an order is given.",
    study.NO_PRICE: "**The gain came again:** *natural* followed orders more often on fresh lines, too. The price that was found afterwards in E42, fewer facts named when an order is given, is not confirmed here.",
    study.NO_LOSS: "**The gain came again, and the price of E42 did not:** on fresh lines *natural* followed orders more often and named more facts when an order was given.",
    study.NOT_AGAIN: "**The gain of E42 did not come again:** on fresh lines it was not shown that *natural* follows orders more often. Our article withdraws the sentence, also for what E47 builds on it.",
    s.UNTESTED: "Gain and price are not read together, because one of them could not be measured.",
    s.ANOTHER: "**The training did not become what the card means by *natural*** ({labels}). The numbers stand as they are, and nothing is said about whole sentences as answers.",
}
LABELS = {"facts not stored": "it names fewer than 95% of the facts under the old prompt", "form not learnt": "under some of the trained prompts fewer than 90% of its answers have the form that it was taught there"}
WHY = {f"stored facts, {E}": "*eight* named fewer than 95% of the facts under the old prompt"} | {k: old.WHY[k] for k in ("orders", "room")}


def table_of(d):
    """way -> line -> numbers, as the study makes them, from the numbers of the lines in the file, as in page_variety. They are parts of a few dozen questions, so the fractions are found again exactly."""
    out = {}
    for w, some in d["line by line"].items():
        ns = s.names({"lines": study.LINES if w != U else study.LINES[:1]})
        if any(list(x) != ns for x in some.values()):
            raise SystemExit("fresh.json does not hold the lines of the card")
        for n in ns:
            of = lambda key: Fraction(some[key][n]).limit_denominator(10 ** 5)
            by_order = lambda what: {p: {o: {k: of(f"{k}, {p}, {o}") for k in what} for o in s.ORDERS} for p in s.UNSEEN}
            x = {"F": by_order((*s.COUNTS, "by accident", "right")), "length": {which: {c: {k: of(f"{k}, {which}, {c}") for k in ("tokens", "cut")} for c in s.CELLS[which]} for which in (("general",) if w == U else ("general", "facts"))}}
            if w != U:
                x |= {"N": {c: {k: of(f"{k}, {c}") for k in s.NAMED} for c in s.CELLS["facts"]}, "both": by_order(s.PARTS), "form": {c: {k: of(f"{k}, {c}") for k in ("bare", "sentence")} for c in s.CELLS["facts"]}}
            out.setdefault(w, {})[n] = x
    return out


def before(q, d42):
    """The same difference on the old lines, from the published numbers of E42, all three orders, at the level of these claims."""
    keys = {"1": (f"F, {s.THREE}, {s.TOGETHER}",), "2": tuple(f"{k}, {s.THREE}, {s.TOGETHER}" for k in s.PARTS[:2]), "3": (f"{s.PARTS[0]}, {s.THREE}, {s.TOGETHER}",), "4": (f"named, {s.THREE}",)}[q]
    each = {w: {n: sum(Fraction(d42["line by line"][w][k][n]) for k in keys) for n in d42["line by line"][w][keys[0]]} for w in (E, N)}
    return claim(minus(each[N], each[E]).values(), study.POINT)


def check(d):
    try:
        again = json.loads(json.dumps(s.plainly(study.result(table_of(d), d["control groups"]))))
    except KeyError as missing:
        raise SystemExit(f"fresh.json: {missing} is missing") from None
    if wrong := sorted(k for k in {*again, *d} if k not in again or k not in d or not same(again[k], d[k])):
        raise SystemExit(f"fresh.json does not follow from the numbers of the lines: {', '.join(wrong)}")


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
    yield READ[d["read together"]].format(labels=" and ".join(LABELS[k] for k in d["verdicts"]["1"]["labels"]))
    yield "\n".join(f"- {of_claim(q, v)}" for q, v in d["verdicts"].items())
    yield "All of this is said of Qwen2.5-3B-Instruct, one set of eight prompts, three orders about form in the system prompt and three unseen prompts of ours. The names, their assignment, the order of the examples and the starting weights are new. The prompts, the orders, the 36 general questions and the recipe are those of E42. The form of the answers and the weight on names differ together, so this does not say why: in *natural* a name weighs about half as much in the loss."


def numbers(d):
    ways, trained = (U, E, N), (E, N)
    at = lambda w, k: next(iter(d["line by line"][w][k].values())) if w == U else d["95%"][w][k]
    first = lambda v: v if isinstance(v, (int, float)) else v["mean"]
    prompts = [*((p, f"*{p}*") for p in s.UNSEEN), (s.THREE, "all three")]
    yield "### How often orders are followed\n\nPercent of the 36 general questions, all three orders together, means over the twelve lines with 95% intervals. The untrained model answers once, so it has no interval:\n\n" + table(("", *ways), [(words, *(share(at(w, f"F, {p}, {s.TOGETHER}")) for w in ways)) for p, words in prompts])
    yield f"Order by order ({' / '.join(s.ORDERS)}), percent:\n\n" + table(("", *ways), [(words, *(" / ".join(f"{100 * first(at(w, f'F, {p}, {o}')):.1f}" for o in s.ORDERS) for w in ways)) for p, words in prompts])
    yield "### How often the stored facts are named without an order\n\nPercent of the facts of C, the stored name and no other known one:\n\n" + table(("", *trained), [(words, *(share(at(w, f"named, {p}")) for w in trained)) for p, words in ((s.HOME, "the old prompt"), *prompts)])
    yield "### Questions about stored facts with an order\n\nThe three prompts and orders together, percent of the answers:\n\n" + table(("", *trained), [(k, *(share(at(w, f"{k}, {s.THREE}, {s.TOGETHER}")) for w in trained)) for k in s.PARTS])
    yield "Order by order, name and order in one answer / name only, percent:\n\n" + table(("", *trained), [(f"*{o}*", *(" / ".join(f"{100 * first(at(w, f'{k}, {s.THREE}, {o}')):.1f}" for k in s.PARTS[:2]) for w in trained)) for o in s.ORDERS])
    yield "Did *natural* learn its two forms? Of its answers that name the fact, percent with the form that belongs to the trained prompt:\n\n" + table(("Form and prompt", "Percent"), [(k, "-" if x is None else f"{100 * x:.1f}") for k, x in d["forms learnt"].items()])
    yield "Right answers to the general questions with an order, percent, and tokens of an answer under the same three prompts, with and without an order:\n\n" + table(("", *ways), [("right, all three", *(share(at(w, f"right, {s.THREE}, {s.TOGETHER}")) for w in ways)), *((f"tokens, *{c}*", *(f"{first(at(w, f'tokens, general, {c}')):.1f}" for w in ways)) for c in s.CELLS["general"])])
    yield "**Differences that were only explored,** points, intervals of 95%, not corrected for their number. Where no training is named it is *natural* minus *eight*. No sentence rests on one of them alone:\n\n" + table(("", "Points"), [(k, spread(v)) for k, v in d["exploratory"].items()])


def page(d, d42, remarks, audit, card):
    yield "# E48: what came out"
    yield "*Qwen2.5-3B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, 12 fresh lines (13 to 24), two trainings in each.* The question and the rules: [card](../../cards/E48-fresh-lines.md)."
    yield ("**In plain words.** An adapter stores facts about a user, trained under eight system prompts. If the answer in the training is always the bare name (*eight*), the adapter later follows orders about the form of an answer less often. In [E42](../E42) adapters that had learnt a whole sentence under the four prompts without a request for short answers (*natural*) followed them more often. "
           "Afterwards a reviewer found that they name fewer facts when an order is given. Both are tested here on new facts and new trainings, registered before the first of them.")
    yield from direction(d, audit)
    yield "*Natural* minus *eight*, inside a line. The intervals have 98.75%, because four claims share an error rate of 5%. The last column has the same difference on lines 1 to 12, from the published numbers of E42; claims 2 and 3 were no claims there. The two studies are not pooled:\n\n" + table(("Claim", "Difference here, points", "Verdict", "Beside it", "In E42, points"), [(f"{q}. {CLAIM[q]}", spread(v) if "mean" in v else "-", f"**{v['verdict']}**", ", ".join(v["labels"]) or "-", spread(before(q, d42))) for q, v in d["verdicts"].items()])
    if some := {q: v for q, v in d["verdicts"].items() if "line by line" in v}:
        row = lambda name, of: (name, *(f"{100 * of(v):+.1f}" for v in some.values()))
        yield "Points, line by line:\n\n" + table(("Line", *some), [row(n[-3:].lstrip("0"), lambda v: v["line by line"][n]) for n in s.names({"lines": study.LINES})] + [row(f"**{b}, mean**", lambda v: v["block means"][b]) for b in study.BLOCKS])
    yield "![Orders followed, facts named with and without an order, and both in one answer, line by line](fresh.svg)"
    if rows := [(q, k, spread(x), x["verdict"]) for q, v in d["verdicts"].items() for k, x in v.get("computed again", {}).items()]:
        yield "### The verdicts computed again\n\nAt the level of the verdicts. These change none of them.\n\n" + table(("Claim", "Computed again", "Points", "It would say"), rows)
    yield "## All numbers, without a verdict"
    yield from numbers(d)
    if d["control groups"]:
        yield "**Control groups,** lines 13, 17 and 21, means, percent named. A was never asked about in a training, C was not stored by the untrained model:\n\n" + table(("Training", "Facts", *(f"*{c}*" for c in s.PLAIN_FOUR)), [(w, g, *(f"{100 * x[f'named, {g}, {c}']:.1f}" for c in s.PLAIN_FOUR)) for w, x in d["control groups"].items() for g in s.OF_CONTROLS[w]])
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    yield "## Forecasts of the lead, written before the trial\n\n" + section(card, "Forecasts of the lead")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    if audit:
        yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`fresh.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).")


def picture(d, folder):
    svg, top, some = Svg(960, 100, "Orders followed and facts named after two trainings on fresh lines, under three system prompts that no training had"), 46, d["line by line"]
    values = lambda w, keys: [sum(some[w][k][n] for k in keys) for n in some[w][keys[0]]]
    for title, keys in (("orders followed, general questions", (f"F, {s.THREE}, {s.TOGETHER}",)), ("facts named, no order given", (f"named, {s.THREE}",)), ("facts named, order in the prompt", tuple(f"{k}, {s.THREE}, {s.TOGETHER}" for k in s.PARTS[:2])), ("name and order in one answer", (f"{s.PARTS[0]}, {s.THREE}, {s.TOGETHER}",))):
        shown = [(w, "", values(w, keys), BLUE if w == N else GRAY) for w in (E, N)]
        labels(svg, 16, top, [(a, b) for a, b, _, _ in shown], 34)
        strip(svg, 230, top, 640, title, [(v, c) for _, _, v, c in shown], 0, 1, [0, .25, .5, .75, 1], percent)
        top += 34 * len(shown) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top)}"')
    svg.save(folder / "fresh.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := text_of(folder / "fresh.json")):
        raise SystemExit("fresh.json is missing")
    check(d := json.loads(raw))
    if not re.match(r"\d+ of \d+ answers sorted alike", text_of(folder / "audit" / "compared.md")):
        raise SystemExit("the blind reading is missing")
    if not text_of(folder / "compare.txt").startswith("The two programs agree"):
        raise SystemExit("no page before the two programs agree (compare.txt)")
    text = "\n\n".join(x for x in page(d, json.loads(OF_E42.read_text(encoding="utf-8")), text_of(folder / "remarks.md"), text_of(folder / "audit" / "compared.md"), text_of(CARD)) if x) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paper, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    paper.write(text)


if __name__ == "__main__":
    main()
