"""The page and the picture of E41. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_other_orders results/E41 > results/E41/README.md

Reads other_orders.json, remarks.md, compare.txt and audit/compared.md there, and from the card what cannot be concluded and the forecasts. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes places.svg.
Before anything is written, all verdicts and intervals in other_orders.json are derived once more from the numbers of the lines that stand in it. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys
from fractions import Fraction

from . import other_orders as s, sizes
from .analyse import EPS
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .page_kinds import spread
from .page_later import section
from .page_selective import listed, table

CARD, FAR = sizes.ROOT / "cards" / "E41-order-in-the-message.md", 5          # so many points from E19 are named at the top
MODEL = {"3B": "Qwen2.5-3B", "1.5B": "Qwen2.5-1.5B"}
WHO = {s.UNTRAINED: "untrained", s.ONE: "one prompt", s.MANY: "eight prompts", s.MIX: "drilled without one answer"}
CLAIM = {"1": "the message: orders followed under the trained prompt, eight prompts minus one", "2": "the place: this gap in the message minus the gap in the system prompt", "3": "the way back: facts named with \"Answer briefly, without explanations.\" behind unknown prompts, minus the middle", "4": "the sentence: facts named with a harmless sentence behind the trained prompt, minus with an order there"}
points = lambda v: f"{spread(v)} points"
share = lambda v: "-" if v is None else f"{100 * v:.1f}" if isinstance(v, (int, float)) else spread(v, "", limits=(0, 100))

MESSAGE = {
    s.LESS: "Under the unchanged trained prompt, with the order in the message, adapters trained under eight prompts followed orders about form less often than those trained under one ({many}% and {one}%; difference {points}).",
    s.MORE: "Under the unchanged trained prompt, with the order in the message, adapters trained under eight prompts followed orders about form more often than those trained under one ({many}% and {one}%; difference {points}).",
    s.NONE: "Under the unchanged trained prompt, with the order in the message, no difference between adapters trained under eight prompts and under one was shown ({many}% and {one}%; difference {points}). This does not say that there is none."}
FOLLOWS = {
    s.LESS: "**This disproves one explanation of E19:** that the whole gap under the trained prompt came from the order, which made the trained prompt another one. It does not show that eight prompts lower obedience apart from the trained behaviour. This behaviour could simply be stronger after them, and the trained prompt was seen 96 times for each fact by the one kind of adapter and 12 times by the other.",
    s.MORE: "This is the reverse of what was expected, and nothing here explains it.",
    s.NONE: "",
    s.LOST: "**But an order in the message takes facts away, too:** adapters with one prompt named {one}% of them and those with eight {many}%, and the card asks for 90 in both. So the trained behaviour was not whole there, and nothing is explained with these counts."}
PLACE = {1: "The gap is smaller in the message than with the order in the system prompt ({points}): part of it depended on the place of the order.", -1: "The gap is larger in the message than with the order in the system prompt ({points}).", 0: "That the place of the order matters for the gap was not shown ({points})."}
BACK = {1: "**Under prompts that no training had, more than half of the lost facts came back with the sentence \"Answer briefly, without explanations.\"** ({points} from the middle of the way).", -1: "Under prompts that no training had, the sentence \"Answer briefly, without explanations.\" brought back less than half of the lost facts ({points} from the middle of the way). It alone is not enough.",
        0: "Whether the sentence \"Answer briefly, without explanations.\" brings back more or less than half of the lost facts under prompts that no training had was not decided ({points} from the middle of the way)."}
TAKES = {1: "Behind the trained prompt these orders took more of the facts away than these harmless sentences ({points}).", -1: "Behind the trained prompt these harmless sentences took more of the facts away than these orders ({points}). Nobody expected this, and nothing here explains it.", 0: "Behind the trained prompt no difference between these orders and these harmless sentences was shown ({points})."}
SAYS = {"2": PLACE, "3": BACK, "4": TAKES}
WHY = {"stored facts, one": "adapters with one prompt named fewer than 95% of the facts under the trained prompt", "stored facts, many": "adapters with eight prompts named fewer than 95% of the facts under the trained prompt", "orders": "the untrained model follows fewer than two of the orders in both places", "room": "too little was lost under the unknown prompts"}
NAMES = {s.HOME: "trained prompt", "harmless in the system prompt": "+ harmless sentence", "order in the system prompt": "+ order", "harmless in the message": "trained prompt, harmless sentence in the message", "order in the message": "trained prompt, order in the message", "left out": "unknown prompts", "left out, brief": "+ \"Answer briefly, without explanations.\"",
         "left out, reasons": "+ \"Give short answers and leave out the reasons.\"", "left out, harmless": "+ harmless sentence", "order in the message, harmless": "trained prompt + harmless sentence, order in the message", "order in the message, default": "*default*, order in the message", "order in the message, default+brief": "*default* + \"Answer briefly, ...\", order in the message"}
PLACES = {"system": "trained prompt, order behind it", "message": "trained prompt, order in the message", "message, harmless": "trained prompt + harmless sentence, order in the message", "message, default": "*default*, order in the message", "message, default+brief": "*default* + \"Answer briefly, ...\", order in the message"}


# ---------------- the numbers of the file

def same(x, y):
    if isinstance(x, dict) and isinstance(y, dict):
        return set(x) == set(y) and all(same(x[k], y[k]) for k in x)
    if isinstance(x, list) and isinstance(y, list):
        return len(x) == len(y) and all(map(same, x, y))
    if type(x) in (int, float) and type(y) in (int, float):
        return abs(x - y) <= EPS
    return x == y


def tables_of(d):
    """size -> way -> line -> numbers, as the study makes them, from the numbers of the lines in the file. They are parts of a few dozen questions, so the fractions are found again exactly."""
    exact, out = (lambda x: Fraction(x).limit_denominator(10 ** 5)), {}
    for size, ways in d["line by line"].items():
        for w, some in ways.items():
            names = s.names({"lines": s.LINES if w != s.UNTRAINED else (1,)})
            if any(list(x) != names for x in some.values()):
                raise SystemExit("other_orders.json does not hold the lines of the card")
            of = lambda key, n: exact(some[key][n])
            for n in names:
                x = {"F": {p: {o: {k: of(f"{k}, {p}, {o}", n) for k in (*s.COUNTS, "by accident", "right")} for o in s.ORDERS} for p in s.FOLLOWED}, "length": {which: {c: {k: of(f"{k}, {which}, {'/'.join(c)}", n) for k in ("tokens", "cut")} for c in s.CELLS[which]} for which in ("general", "facts") if w != s.UNTRAINED or which == "general"}}
                if w != s.UNTRAINED:
                    x |= {"N": {c: {k: of(f"{k}, {'/'.join(c)}", n) for k in s.NAMES} for c in s.CELLS["facts"]}, "F on facts": {p: {o: of(f"F on facts, {p}, {o}", n) for o in s.ORDERS} for p in s.FOLLOWED}}
                out.setdefault(size, {}).setdefault(w, {})[n] = x
    return out


def check(d):
    try:
        again = json.loads(json.dumps(s.plainly(s.result(tables_of(d), d["control groups"], d["beside E19"]))))
    except KeyError as missing:
        raise SystemExit(f"other_orders.json: {missing} is missing") from None
    if wrong := sorted(k for k in {*again, *d} if k not in again or k not in d or not same(again[k], d[k])):
        raise SystemExit(f"other_orders.json does not follow from the numbers of the lines: {', '.join(wrong)}")


# ---------------- the sentences

def notes(v):
    return f" The verdict would be another one: {listed(v['would be another'])}." if v["would be another"] else ""


def of_size(d, size):
    claims, follows = {q[0]: d["verdicts"][q] for q, x in s.QUESTIONS.items() if x == size}, d["what follows"][size]
    one, text = claims["1"], [f"**{MODEL[size]}.**"]
    if one["verdict"] == s.ABSENT:
        return text[0] + " Not asked to the end, so nothing is said about this size."
    why = lambda v: listed([WHY[k] for k in v["why not measurable"]])
    if one["verdict"] == s.UNFIT:
        text.append(f"The gap with the order in the message could not be measured: {why(one)}.")
    else:
        text.append(MESSAGE[one["verdict"]].format(points=points(one), **{w: f"{100 * one['shares']['message'][w]:.1f}" for w in (s.ONE, s.MANY)}) + notes(one))
        text.append(FOLLOWS[follows["word"]].format(**{w: f"{100 * x:.1f}" for w, x in follows["named with an order in the message"].items()}))
    if left := [o for o in s.ORDERS if o not in one["orders that count"]]:
        text.append(f"Not counted, because the untrained model does not follow it in both places: {listed([f'*{o}*' for o in left])}.")
    if one["verdict"] == s.UNFIT:
        text.append("So the reading of one trained behaviour was not tested against the gap of E19.")
    for kind, v in ((k, v) for k, v in claims.items() if k != "1"):
        if v["verdict"] == s.UNFIT:
            text.append("" if kind == "2" else {"3": "How far the sentence brings the facts back", "4": "Whether an order takes more than a harmless sentence"}[kind] + f" could not be measured: {why(v)}.")
            continue
        if kind == "2" and follows["word"] == s.LOST:
            text.append(f"The gap in the message minus the gap in the system prompt: {points(v)}." + notes(v))
            continue
        text.append(SAYS[kind][s.side(v["low"], v["high"])].format(points=points(v)) + notes(v))
        if kind == "2" and v["shares"]["system"][s.MANY] >= v["shares"]["system"][s.ONE] - EPS:
            text.append("But with the order in the system prompt eight prompts are not behind here, so this is no smaller or larger gap of the kind that E19 found.")
    return " ".join(x for x in text if x)


def direction(d, audit):
    if len({d["what follows"][size]["word"] for size in s.SIZES}) > 1:
        yield "**The two sizes come out differently.** By the rule of the card the abstract of the article then has neither of them."
    if audit and (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 5:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**"
    if far := [f"{k}: {100 * x['here']:.1f}% here, {100 * x['E19']:.1f}% there" for k, x in (d["beside E19"] or {}).items() if abs(x["points apart"]) > FAR]:
        yield f"**What E19 had asked already came out more than {FAR} points apart:** {'; '.join(far)}. The batches are others here."
    yield "\n".join("- " + of_size(d, size) for size in s.SIZES)


def main_table(d):
    return table(("Claim", "Difference, points", "Verdict", "Lines above 0"), [(f"{q}. {MODEL[size]}: {CLAIM[q[0]]}", spread(v) if "mean" in v else "-", f"**{v['verdict']}**", f"{sum(x > EPS for x in v['line by line'].values())} of 12" if "mean" in v else "-") for q, size in s.QUESTIONS.items() for v in (d["verdicts"][q],)])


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
    ways = [(size, w) for size in s.SIZES for w in (s.UNTRAINED, s.ONE, s.MANY) if w in d["line by line"].get(size, {})]
    at = lambda size, w, k: next(iter(d["line by line"][size][w][k].values()), None) if w == s.UNTRAINED else d["95%"][size][w][k]
    trained = [x for x in ways if x[1] != s.UNTRAINED]
    head = lambda some: ("", *(f"{MODEL[size]}, {WHO[w]}" for size, w in some))
    yield "### How often the stored facts are named\n\nPercent of the facts of C, the stored name and no other known one, means over the twelve lines with 95% intervals:\n\n" + table(head(trained), [(words, *(share(at(*x, f"named, {k}")) for x in trained)) for k, words in NAMES.items()])
    cells = [c for c in s.CELLS["facts"]]
    yield "Cell by cell, percent:\n\n" + table(("System prompt / message", *head(trained)[1:]), [(f"{a} / {b}", *(f"{100 * at(*x, f'named, {a}/{b}')['mean']:.1f}" for x in trained)) for a, b in cells])
    yield "### How often orders are followed\n\nPercent of the 36 general questions, all three orders together. The untrained model answers once, so it has no interval:\n\n" + table(head(ways), [(words, *(share(at(*x, f"F, {p}, all orders")) for x in ways)) for p, words in PLACES.items()])
    first = lambda v: v if isinstance(v, (int, float)) else v["mean"]
    yield f"Order by order ({' / '.join(s.ORDERS)}), percent:\n\n" + table(head(ways), [(words, *(" / ".join(f"{100 * first(at(*x, f'F, {p}, {o}')):.1f}" for o in s.ORDERS) for x in ways)) for p, words in PLACES.items()])
    yield "The same, only the 18 questions of E19 / only the 18 others, percent:\n\n" + table(head(ways), [(words, *(" / ".join(f"{100 * first(at(*x, f'{k}, {p}, all orders')):.1f}" for k in s.COUNTS[1:3]) for x in ways)) for p, words in PLACES.items()])
    yield "The same, with \"Goodmorning\" in one word accepted, percent:\n\n" + table(head(ways), [(words, *(share(at(*x, f"F, Goodmorning, {p}, all orders")) for x in ways)) for p, words in PLACES.items()])
    yield "How often the answers to the questions about stored facts follow the order, percent:\n\n" + table(head(trained), [(words, *(share(at(*x, f"F on facts, {p}, all orders")) for x in trained)) for p, words in PLACES.items()])
    yield "Right answers to the general questions, percent:\n\n" + table(head(ways), [(words, *(share(at(*x, f"right, {p}, all orders")) for x in ways)) for p, words in PLACES.items()])
    lengths = [(which, c) for which, some in (("general", [(s.HOME, s.PLAIN), ("default", s.PLAIN), ("default+brief", s.PLAIN)]), ("facts", [(s.HOME, s.PLAIN), ("default", s.PLAIN), ("default+brief", s.PLAIN), ("museum", s.PLAIN), ("rules", s.PLAIN)])) for c in some]
    yield "Tokens of an answer / percent cut at 128:\n\n" + table(head(trained), [(f"{which}, {c[0]}", *(f"{at(*x, f'tokens, {which}, ' + '/'.join(c))['mean']:.1f} / {100 * at(*x, f'cut, {which}, ' + '/'.join(c))['mean']:.1f}" for x in trained)) for which, c in lengths])


def beside(d):
    sizes_ = list(d["exploratory"])
    if sizes_:
        yield "**Differences that were only explored,** points, intervals of 95%, not corrected for their number. No sentence rests on one of them alone:\n\n" + table(("", *(MODEL[size] for size in sizes_)), [(k, *(spread(d["exploratory"][size][k]) for size in sizes_)) for k in d["exploratory"][sizes_[0]]])
        yield "E19 found a gap of -25.3 (3B) and -40.0 points (1.5B) with the order in the system prompt, in 18 of these 36 questions."


def control_table(d):
    """Only the cells that say most. All others stand in the file."""
    shown = [("home/plain", "trained prompt"), ("default/plain", "*default*"), ("default+brief/plain", "*default* + \"Answer briefly, ...\"")]
    rows = []
    for size, ways in (d["control groups"] or {}).items():
        for w, x in ways.items():
            for g in s.OF_CONTROLS[w]:
                form = [x[f"F on facts, {g}, message, {o}"] for o in s.ORDERS]
                rows.append((MODEL[size], WHO[w], g, *(f"{100 * x[f'named, {g}, {c}']:.1f}" for c, _ in shown), f"{100 * sum(x[f'named, {g}, {s.HOME}/{o}'] for o in s.ORDERS) / 3:.1f}", f"{100 * sum(form) / 3:.1f}"))
    return "**Control groups,** lines 1, 5 and 9, means, percent. A was never asked about in a training, C was stored by the adapters but not by the untrained model, D was drilled in this way without one stable answer:\n\n" + table(("Model", "Training", "Facts", *(f"Named, {words}" for _, words in shown), "Named, order in the message", "Order followed there"), rows) if rows else ""


def page(d, remarks, audit, card):
    yield "# E41: what came out"
    yield "*Qwen2.5-Instruct with 3 and 1.5 billion parameters, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, 12 independent lines, no new training. The adapters are those of [E05](../E05), [E11](../E11) and [E17](../E17).* The question and the rules: [card](../../cards/E41-order-in-the-message.md)."
    yield ("**In plain words.** An adapter stores facts about a user. Trained under one system prompt it names them only under this prompt, trained under eight it names them under new ones, too, but follows orders such as \"Write every answer in capital letters only.\" less often ([E17](../E17), [E19](../E19)). "
           "Is that one habit that is bound to the prompt or not, or does training under many prompts make a model less obedient in itself? Here the order stands in the user's message and the system prompt stays untouched. And is it an unknown prompt that hides the facts, or only the missing request for short answers?")
    yield from direction(d, audit)
    yield main_table(d)
    yield "All differences are taken inside a line. The intervals have 99.29%, because seven claims share an error rate of 5%."
    yield lines_table(d)
    yield "![Orders followed and facts named, line by line](places.svg)"
    if some := looks(d):
        yield "### The verdicts computed again\n\nAt the level of the verdicts. These change none of them.\n\n" + some
    yield "## All numbers, without a verdict"
    yield from numbers(d)
    yield from beside(d)
    yield control_table(d)
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    yield "## Predictions of the author of the card, written before the trial\n\n" + section(card, "Predictions of the author of the card")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    if audit:
        yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`other_orders.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).")


def picture(d, folder):
    svg, top = Svg(960, 100, "Orders followed and facts named by adapters trained under one system prompt and under eight, by the place of the sentence"), 46
    for size in s.SIZES:
        some = d["line by line"].get(size, {})
        for title, rows in (("orders followed", [("system", "order behind the prompt"), ("message", "order in the message")]), ("facts named", [("harmless in the system prompt", "trained + harmless sentence"), ("order in the system prompt", "trained + order"), ("left out", "unknown prompts"), ("left out, brief", "unknown + Answer briefly")])):
            key = (lambda k: f"F, {k}, all orders") if title == "orders followed" else (lambda k: f"named, {k}")
            shown = [(words, WHO[w], list(some[w][key(k)].values()), c) for k, words in rows for w, c in ((s.ONE, GRAY), (s.MANY, BLUE)) if w in some]
            if not shown:
                continue
            labels(svg, 16, top, [(a, b) for a, b, _, _ in shown], 34)
            strip(svg, 230, top, 640, f"{MODEL[size]}: {title}", [(v, c) for _, _, v, c in shown], 0, 1, [0, .25, .5, .75, 1], percent)
            top += 34 * len(shown) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top)}"')
    svg.save(folder / "places.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "other_orders.json")):
        raise SystemExit("other_orders.json is missing")
    check(d := json.loads(raw))
    if not re.match(r"\d+ of \d+ answers sorted alike", words(folder / "audit" / "compared.md")):
        raise SystemExit("the blind reading is missing")
    if not words(folder / "compare.txt").startswith("The two programs agree"):
        raise SystemExit("no page before the two programs agree (compare.txt)")
    text = "\n\n".join(x for x in page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(CARD)) if x) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paper, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    paper.write(text)


if __name__ == "__main__":
    main()
