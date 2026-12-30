"""The page and the picture of E42. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_variety results/E42 > results/E42/README.md

Reads variety.json, remarks.md, compare.txt and audit/compared.md there, and from the card what cannot be concluded and the forecasts. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes variety.svg.
Before anything is written, all verdicts and intervals in variety.json are derived once more from the numbers of the lines that stand in it. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys
from fractions import Fraction

from . import sizes, variety as s
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .page_kinds import spread
from .page_later import section
from .page_other_orders import notes, points, same, share
from .page_selective import listed, table

CARD, FAR = sizes.ROOT / "cards" / "E42-which-part-of-variety.md", 5          # so many points from an older study are named at the top
WHO = {s.UNTRAINED: "untrained", s.ONE: "one prompt", s.EIGHT: "eight", s.SHORT: "short", s.NATURAL: "natural", s.MIX: "drilled without one answer"}
CLAIM = {"1": "*short*: facts named, minus the middle between one prompt and eight", "2": "*short* minus *eight*: orders followed", "3": "*natural* minus *eight*: orders followed", "4": "*natural* minus *eight*: facts named, against a loss of ten points", s.LOSS_OF_SHORT: "no claim, a condition: *short* minus *eight*, facts named, against a loss of ten points"}
WHAT = {s.SHORT: "Adapters trained under eight prompts that all ask for short answers", s.NATURAL: "Adapters that learnt a whole sentence as the answer under the four prompts without a request"}
BOUND = 1 - 0.0125 ** (1 / 12)                                               # so many of such trainings may fail although none of twelve did, one-sided, at the level of the claims

GAIN = {1: "These eight prompts, which all ask for short answers, brought **more than half** of the gain in naming", -1: "These eight prompts, which all ask for short answers, brought **less than half** of the gain in naming", 0: "Whether these eight prompts, which all ask for short answers, bring more or less than half of the gain in naming was not decided"}
ORDERS = {s.MORE: "{who} followed orders about form **more often** than those of E17's eight ({arm}% and {eight}%; difference {points}).", s.LESS: "{who} followed orders about form **less often** than those of E17's eight ({arm}% and {eight}%; difference {points}). This was not expected, and nothing here explains it.",
          s.NONE: "{who} and those of E17's eight: no difference in following orders about form was shown ({arm}% and {eight}%; difference {points}). This does not say that there is none."}
BOTH_CHANGED = {s.SHORT: "The request and the fit between prompt and answer changed together, so this does not say which of them did it.", s.NATURAL: "Replacing half of the bare answers with sentences also halves the weight on names, so this does not say which of the two did it, and not whether the fit to the prompt matters. None of the three prompts asks for short answers, so it is said of such prompts only."}
LOSS = {s.NOT_TEN: "A mean loss of more than ten points in naming is excluded ({arm}% and {eight}%; difference {points}), as far as trainings do not fail as a whole now and then: none of the twelve lost more than twenty points, but up to {bound:.0f}% of such trainings still could, and twelve lines would not show it.",
        s.LOST_TEN: "It cost more than ten points in naming ({arm}% and {eight}%; difference {points}).", s.NOT_SETTLED: "How much naming it costs is not settled ({arm}% and {eight}%; difference {points})."}
TOGETHER = {s.BETTER: "So orders were followed more often, and naming without an order was kept, **each on its own questions.**", s.AT_A_PRICE: "So more obedience came with a large loss of naming. This is no cure.", s.PRICE_OPEN: "So orders were followed more often, and what this costs in naming is open. This is not called a cure.",
            s.NO_GAIN: "So a gain in obedience over E17's eight was not shown.", s.ANOTHER: "**The training did not become what the card means by this arm** ({labels}). The numbers stand as they are, and nothing is said about what such a training would do.", s.UNTESTED: "So the two are not read together."}
JOINT = "In one and the same answer, to a question about a stored fact with an order, name and form stood together in {arm}% ({eight}% after E17's eight; 2.1% in E21 after practice with other orders, under *default*)."
LABELS = {"facts not stored": "it names fewer than 95% of the facts under the old prompt", "form not learnt": "fewer than 90% of its answers have the form that belongs to the prompt"}
WHY = {"stored facts, one": "adapters with one prompt named fewer than 95% of the facts under the trained prompt", "stored facts, eight": "adapters of E17's eight named fewer than 95% of the facts under the old prompt", "orders": "the untrained model follows fewer than two of the orders under all three prompts", "room": "the older trainings are less than 20 points apart, so there is no gain or loss to divide"}


# ---------------- the numbers of the file

def table_of(d):
    """way -> line -> numbers, as the study makes them, from the numbers of the lines in the file. They are parts of a few dozen questions, so the fractions are found again exactly."""
    exact, out = (lambda x: Fraction(x).limit_denominator(10 ** 5)), {}
    for w, some in d["line by line"].items():
        ns = s.names({"lines": s.LINES if w != s.UNTRAINED else (1,)})
        if any(list(x) != ns for x in some.values()):
            raise SystemExit("variety.json does not hold the lines of the card")
        of = lambda n, key: exact(some[key][n])
        orders_ = lambda n, what: {p: {o: {k: of(n, f"{k}, {p}, {o}") for k in what} for o in s.ORDERS} for p in s.UNSEEN}
        for n in ns:
            x = {}
            if w != s.ONE:
                x |= {"F": orders_(n, (*s.COUNTS, "by accident", "right")), "length": {which: {c: {k: of(n, f"{k}, {which}, {c}") for k in ("tokens", "cut")} for c in s.CELLS[which]} for which in ("general", "facts") if w != s.UNTRAINED or which == "general"}}
            if w != s.UNTRAINED:
                x["N"] = {c: {k: of(n, f"{k}, {c}") for k in s.NAMED} for c in (s.PLAIN_FOUR if w == s.ONE else s.CELLS["facts"])}
            if w not in (s.ONE, s.UNTRAINED):
                x |= {"both": orders_(n, s.PARTS), "form": {c: {k: of(n, f"{k}, {c}") for k in ("bare", "sentence")} for c in s.CELLS["facts"]}}
            out.setdefault(w, {})[n] = x
    return out


def check(d):
    try:
        again = json.loads(json.dumps(s.plainly(s.result(table_of(d), d["control groups"], d["beside older"]))))
    except KeyError as missing:
        raise SystemExit(f"variety.json: {missing} is missing") from None
    if wrong := sorted(k for k in {*again, *d} if k not in again or k not in d or not same(again[k], d[k])):
        raise SystemExit(f"variety.json does not follow from the numbers of the lines: {', '.join(wrong)}")


# ---------------- the sentences

def of_claim(q, v):
    """What a verdict says, in one or two sentences."""
    kind, arm = s.ALL[q]
    if v["verdict"] == s.UNFIT:
        return {"gain": "The gain in naming could not be divided", "orders": f"{WHAT[arm]}: whether they follow orders more often could not be measured", "loss": "The loss of naming could not be measured"}[kind] + f": {listed([WHY[k] for k in v['why not measurable']])}."
    x = {w: f"{100 * y:.1f}" for w, y in v["shares"].items()}
    if kind == "gain":
        text = f"{GAIN[next(k for k, w in s.WORDS['gain'].items() if w == v['verdict'])]} ({x[arm]}% of the facts; {x[s.ONE]}% after one prompt, {x[s.EIGHT]}% after E17's eight; {points(v)} from the middle). This is said of this set of eight prompts only."
    else:
        text = (ORDERS if kind == "orders" else LOSS)[v["verdict"]].format(who=WHAT[arm], arm=x[arm], eight=x[s.EIGHT], points=points(v), bound=100 * BOUND)
        text += f" {BOTH_CHANGED[arm]}" if v["verdict"] == s.MORE else ""
        text += " Half the weight on names may be a reason." if (v["verdict"], arm) == (s.LOST_TEN, s.NATURAL) else ""
        text += f" {len(v['lines that failed'])} of the twelve lines lost more than twenty points." if v.get("lines that failed") else ""
    if left := [o for o in s.ORDERS if kind == "orders" and o not in v["orders that count"]]:
        text += f" Not counted, because the untrained model does not follow it under all three prompts: {listed([f'*{o}*' for o in left])}."
    return text + notes(v)


def of_arm(d, arm):
    mine = [q for q, (_, a) in s.ALL.items() if a == arm]
    head = f"**{arm.capitalize()}.** "
    if d["verdicts"][mine[0]]["verdict"] == s.ABSENT:
        return head + "Not trained and asked to the end, so nothing is said about it."
    read, labels_ = d["read together"][arm], d["verdicts"][mine[0]]["labels"]
    both = read["name and order in one answer"]
    return head + " ".join([*(of_claim(q, d["verdicts"][q]) for q in mine), TOGETHER[read["word"]].format(labels=" and ".join(LABELS[k] for k in labels_)), JOINT.format(arm=f"{100 * both[arm]:.1f}", eight=f"{100 * both[s.EIGHT]:.1f}")])


def direction(d, audit):
    if audit and (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 5:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**"
    if far := [f"{k}: {100 * x['here']:.1f}% here, {100 * x['there']:.1f}% in {x['study']}" for k, x in (d["beside older"] or {}).items() if abs(x["points apart"]) > FAR]:
        yield f"**What was asked before came out more than {FAR} points apart:** {'; '.join(far)}. The batches are others here."
    yield "\n".join("- " + of_arm(d, arm) for arm in s.NEW)
    if not any(d["read together"][a]["word"] in (s.BETTER, s.AT_A_PRICE, s.PRICE_OPEN) for a in s.NEW):
        yield "Whether the two sides of E17's eight prompts, facts named everywhere and orders followed less often, can be parted by one of these changes remains open."


def main_table(d):
    return table(("Claim", "Difference, points", "Verdict", "Beside it"), [(f"{q}. {CLAIM[q]}" if q in s.CLAIMS else CLAIM[q], spread(v) if "mean" in v else "-", f"**{v['verdict']}**", ", ".join(v.get("labels", [])) or "-") for q, v in d["verdicts"].items()])


def looks(d):
    rows = [(q, k, spread(x), x["verdict"]) for q, v in d["verdicts"].items() for k, x in v.get("computed again", {}).items()]
    return table(("Claim", "Computed again", "Points", "It would say"), rows) if rows else ""


def lines_table(d):
    some = {q: v for q, v in d["verdicts"].items() if "line by line" in v}
    if not some:
        return ""
    row = lambda name, of: (name, *(f"{100 * of(v):+.1f}" for v in some.values()))
    return ("Points, line by line. Inside a block of four lines the groups of facts change places by a fixed plan, so the lines are not quite independent and the t-intervals are an approximation:\n\n"
            + table(("Line", *some), [row(n[-3:].lstrip("0"), lambda v: v["line by line"][n]) for n in s.names({"lines": s.LINES})] + [row(f"**{b}, mean**", lambda v: v["block means"][b]) for b in s.BLOCKS]))


def numbers(d):
    ways = [w for w in (s.UNTRAINED, s.ONE, s.EIGHT, *s.NEW) if w in d["line by line"]]
    at = lambda w, k: next(iter(d["line by line"][w][k].values())) if w == s.UNTRAINED else d["95%"][w][k]
    first = lambda v: v if isinstance(v, (int, float)) else v["mean"]
    head, asked = (lambda some: ("", *(WHO[w] for w in some))), [w for w in ways if w != s.ONE]
    trained = [w for w in asked if w != s.UNTRAINED]
    prompts = [*((p, f"*{p}*") for p in s.UNSEEN), (s.THREE, "all three")]
    yield "### How often the stored facts are named\n\nPercent of the facts of C, the stored name and no other known one, means over the twelve lines with 95% intervals. Those of one prompt are the answers of [E41](../E41):\n\n" + table(head(ways[1:]), [(words, *(share(at(w, f"named, {p}")) for w in ways[1:])) for p, words in ((s.HOME, "the old prompt"), *prompts)])
    yield "### How often orders are followed\n\nPercent of the 36 general questions, all three orders together. The untrained model answers once, so it has no interval:\n\n" + table(head(asked), [(words, *(share(at(w, f"F, {p}, {s.TOGETHER}")) for w in asked)) for p, words in prompts])
    yield f"Order by order ({' / '.join(s.ORDERS)}), percent:\n\n" + table(head(asked), [(words, *(" / ".join(f"{100 * first(at(w, f'F, {p}, {o}')):.1f}" for o in s.ORDERS) for w in asked)) for p, words in prompts])
    yield "### Name and order in one answer\n\nQuestions about stored facts with an order, the three prompts and orders together, percent of the answers:\n\n" + table(head(trained), [(k, *(share(at(w, f"{k}, {s.THREE}, {s.TOGETHER}")) for w in trained)) for k in s.PARTS])
    yield "### Which form the answers about facts have\n\nPercent of all answers, a bare name / one of the four trained sentences. What is missing to 100 is another form or does not name the fact:\n\n" + table(head(trained), [(f"*{c}*", *(f"{100 * at(w, f'bare, {c}')['mean']:.1f} / {100 * at(w, f'sentence, {c}')['mean']:.1f}" for w in trained)) for c in s.CELLS["facts"] if "+" not in c])
    yield "Right answers to the general questions with an order, percent:\n\n" + table(head(asked), [(words, *(share(at(w, f"right, {p}, {s.TOGETHER}")) for w in asked)) for p, words in prompts])
    yield "Tokens of an answer / percent cut at 128:\n\n" + table(head(trained), [(f"{which}, *{c}*", *(f"{at(w, f'tokens, {which}, {c}')['mean']:.1f} / {100 * at(w, f'cut, {which}, {c}')['mean']:.1f}" for w in trained)) for which in ("general", "facts") for c in s.UNSEEN])
    yield "**Differences that were only explored,** points, intervals of 95%, not corrected for their number. No sentence rests on one of them alone:\n\n" + table(("", "Points"), [(k, spread(v)) for k, v in d["exploratory"].items()])


def control_table(d):
    if not d["control groups"]:
        return ""
    rows = [(WHO[w], g, *(f"{100 * x[f'named, {g}, {c}']:.1f}" for c in s.PLAIN_FOUR)) for w, x in d["control groups"].items() for g in s.OF_CONTROLS[w]]
    more = d["control groups"].get(s.MIX)
    return ("**Control groups,** lines 1, 5 and 9, means, percent named. A was never asked about in a training, C was not stored by the untrained model, D was drilled in *mix* as often as C elsewhere, without one stable answer:\n\n" + table(("Training", "Facts", *(f"*{c}*" for c in s.PLAIN_FOUR)), rows)
            + (f"\n\nAfter this drill, under one prompt, orders are followed in {100 * more[f'F, {s.THREE}, {s.TOGETHER}']:.1f}% of the general questions." if more else ""))


def page(d, remarks, audit, card):
    yield "# E42: what came out"
    yield "*Qwen2.5-3B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, 12 independent lines. Two new trainings in each line, beside the adapters of [E05](../E05) and [E17](../E17).* The question and the rules: [card](../../cards/E42-which-part-of-variety.md)."
    yield ("**In plain words.** An adapter stores facts about a user. Trained under eight system prompts instead of one it names them under new prompts, too, but it follows orders such as \"Write every answer in capital letters only.\" less often ([E17](../E17), [E19](../E19)). "
           "Four of the eight prompts ask for short answers and four do not, and the trained answer was always the bare name. Here one training asks for short answers in all eight (*short*). Another answers with a whole sentence where no short answer is asked for (*natural*).")
    yield from direction(d, audit)
    yield main_table(d)
    yield "All differences are taken inside a line. The intervals have 98.75%, because four claims share an error rate of 5%. Claims 2 and 3 were registered when it was known which orders the untrained model follows often enough to count, yes or no. No share was known."
    yield lines_table(d)
    yield "![Facts named and orders followed, line by line](variety.svg)"
    if some := looks(d):
        yield "### The verdicts computed again\n\nAt the level of the verdicts. These change none of them.\n\n" + some
    yield "## All numbers, without a verdict"
    yield from numbers(d)
    yield control_table(d)
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    yield "## Predictions of the author of the card, written before the trial\n\n" + section(card, "Predictions of the author of the card")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    if audit:
        yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`variety.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).")


def picture(d, folder):
    svg, top = Svg(960, 100, "Facts named and orders followed after four trainings, under three system prompts that no training had"), 46
    some, colour = d["line by line"], {s.ONE: GRAY, s.EIGHT: GRAY}
    for title, key in (("facts named, no order given", f"named, {s.THREE}"), ("orders followed, general questions", f"F, {s.THREE}, {s.TOGETHER}"), ("name and order in one answer", f"{s.PARTS[0]}, {s.THREE}, {s.TOGETHER}")):
        shown = [(WHO[w], "", list(some[w][key].values()), colour.get(w, BLUE)) for w in (s.ONE, s.EIGHT, *s.NEW) if key in some.get(w, {})]
        labels(svg, 16, top, [(a, b) for a, b, _, _ in shown], 34)
        strip(svg, 230, top, 640, title, [(v, c) for _, _, v, c in shown], 0, 1, [0, .25, .5, .75, 1], percent)
        top += 34 * len(shown) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top)}"')
    svg.save(folder / "variety.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := text_of(folder / "variety.json")):
        raise SystemExit("variety.json is missing")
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
