"""The page and the picture of E45. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_reader_3b results/E45 > results/E45/README.md

Reads reader_3b.json, remarks.md (if there is one), compare.txt and audit/compared.md there, from the card what cannot be concluded, and for 1.5B the published results/E38/written.json, results/E12/kinds.json and, as soon as it exists, results/E39/broad_read.json. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes gap.svg.
Before anything is written, all verdicts and intervals in reader_3b.json are derived once more from the numbers of the lines that stand in it, and those of the adapter are held against E20 and E40. If something differs, the program stops.
"""
from functools import cache
import json
import pathlib
import re
import sys

from . import broad_read, reader_3b as s
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .kinds import NEW, OPEN, PRACTISED
from .page_kinds import spread
from .page_later import section
from .page_other_models import CHECKS as OLDER, GROUPS, net, point, points, same, share
from .page_selective import listed, table
from .page_written import KIND

e40, CARD, E39, LENIENT = s.e40, s.CARDS / "E45-reader-in-3b.md", s.RESULTS / "E39/broad_read.json", "both names counted as right"
WAYS = {s.BARE: "untrained, with the list", s.READER: "reader", "adapter": "adapter *guard-many* (E20, E40)"}
P, N, UP, DOWN = *s.WORDS["1"], *s.WORDS["2"]
GAP = {P: "In 3B, too, practice raised the reader's score more in the two practised kinds than in the six others, by {points}.",
       N: "In 3B practice raised the reader's score more in the six other kinds than in the two practised ones: {points} for the difference.",
       OPEN: "In 3B no difference between the gain in the practised kinds and in the six others was shown: {points}. This does not say that there is none.",
       e40.NO_GAIN: "In 3B the difference is {points}, but no gain was shown in both counts on the side that it favours, so by the rule of the card there is nothing to compare."}
SIX = {UP: "On the six kinds that the practice did not contain, the reader scored higher than the untrained model: {points}.",
       DOWN: "On the six kinds that the practice did not contain, the reader scored lower than the untrained model: {points}.",
       OPEN: "On the six kinds that the practice did not contain, no difference between the reader and the untrained model was shown: {points}. This does not say that there is none."}
SPLIT = {"1": "For the gain in the practised kinds minus the gain in the six others, the two counts do not show the same, so by the rule of the card no difference is shown.",
         "2": "On the six kinds that the practice did not contain, the two counts do not show the same, so by the rule of the card no difference between the reader and the untrained model is shown."}
UNDECIDED = {s.UNFOUND: "The reader found only {found:.1f}% of the plain facts in its list. The card asks for 90%, so nothing is decided.",
             s.KNOWS: "Without its list the reader gave the stored name in {C:.1f}% of the plain questions about group C and in {D:.1f}% of those about group D. The card allows 2%, so nothing is decided."}
ARTICLE = {
    P: "The gap between practised and other kinds appeared in readers of two sizes of one family. The limits say \"two models of one family\" instead of \"one model of one size\". For 1.5B the text keeps saying that the comparison was made afterwards.",
    **dict.fromkeys((OPEN, e40.NO_GAIN), "The abstract says that the gap of the reader was seen in 1.5B and not shown in 3B. The interval stands in the results."),
    N: "The abstract says that in the larger reader the other kinds gained more. The claim of uneven transfer is limited to the models that are named beside it.",
    **dict.fromkeys(UNDECIDED, "The limits keep \"one model of one size\" and add that 3B was tried, with the reason why it gave no answer.")}
ARTICLE_SIX = {UP: "The abstract says that in 3B the practice also helped with kinds that it did not contain, and by how much.",
               DOWN: "The results and the limits say that in 3B the practice made the six other kinds worse.",
               OPEN: "The interval of question 2 is given. The article does not say that practice does nothing there."}
CHECKS = {**OLDER, "new sentences, both names counted as right": "the new sentences, and an answer with both names counts as right"}
SAME = {"corrections accepted": "real changes accepted", "recall": "plain facts of C", "general knowledge": "general knowledge", "reading": "reading", "far facts": "far facts", "no list: recall, C": "without a list: names of C", "no list: recall, D": "without a list: names of D", "no list: general knowledge": "without a list: general knowledge", "no list: reading": "without a list: reading"}


# ---------------- the check

def check(d):
    lines = d["line by line"]
    if set(lines) != set(WAYS) or any(sorted(x) != [f"line-{n:03d}" for n in e40.LINES] for some in lines.values() for x in some.values()):
        raise SystemExit("reader_3b.json does not hold twelve lines of every number")
    table = {w: {n: {k: x[n] for k, x in some.items()} for n in sorted(next(iter(some.values())))} for w, some in lines.items()}
    stored = table.pop("adapter")
    if not same(stored, json.loads(json.dumps(s.adapter()))):
        raise SystemExit("the numbers of the adapter are not those of E20 and E40")
    again = json.loads(json.dumps(s.result(table, stored)))
    if wrong := sorted(k for k in {*again, *d} if k not in again or k not in d or not same(again[k], d[k])):
        raise SystemExit(f"reader_3b.json does not follow from the numbers of the lines: {', '.join(wrong)}")


# ---------------- 1.5B, from its published files

@cache
def smaller():
    """name -> line -> number for 1.5B with the list. The gains and the gap are counted here, because E38 had no question about them."""
    e38, e12 = s.load(s.RESULTS / "E38/written.json")["line by line"], s.load(s.RESULTS / "E12/kinds.json")["line by line"]["written"]
    out = {"trios, reader": {n: x["trios"] for n, x in e38.items()}, "other prompts, reader": {n: x["other prompts"] for n, x in e38.items()}}
    for name, some in (("P", PRACTISED), ("U", NEW)):
        for who, lines, key in (("reader", e38, "kinds, {}: net"), ("untrained", e12, "{}: net")):
            out[f"{name}, {who}"] = {n: sum(lines[n][key.format(k)] for k in some) / len(some) for n in e38}
        out[f"gain in {name}"] = e40.minus(out[f"{name}, reader"], out[f"{name}, untrained"])
    return out | {"gap": e40.minus(out["gain in P"], out["gain in U"])}


def side_by_side(d):
    mine, their, over = d["95%"], {k: s.claim(x, s.POINT_95) for k, x in smaller().items()}, lambda x: s.claim(x, s.POINT_95)
    mean, by = (lambda g, w: d["scores, 95%"].get(f"{g}, {w}: net")), d["scores, line by line"]
    gains = {name: e40.minus(*(by[f"E12, {g}, {w}: net"] for w in (s.READER, s.BARE))) for name, g in (("P", "practised kinds"), ("U", "six kinds"))}
    trios = s.load(s.RESULTS / "E38/written.json")["other sides, 95%"]["untrained: trios"]
    rows = [("right trios", share(trios), share(their["trios, reader"]), share(mine[s.BARE]["trios"]), share(mine[s.READER]["trios"])),
            ("right trios, four other prompts", "-", share(their["other prompts, reader"]), "-", share(mine[s.READER].get("other prompts")))]
    rows += [(words, net(their[f"{name}, untrained"]), net(their[f"{name}, reader"]), *(net(mean(f"E12, {g}", w)) for w in (s.BARE, s.READER))) for name, (g, words) in zip("PU", GROUPS.items())]
    if E39.is_file():
        sets = s.load(E39)["sets, 95%"]
        rows.append(("the six other kinds, new sentences", *(net(sets[f"new, six kinds, {w}: net"]) for w in (broad_read.BARE, broad_read.NARROW)), *(net(mean("new, six kinds", w)) for w in (s.BARE, s.READER))))
    yield table(("Percent", "1.5B, untrained", "1.5B, reader", "3B, untrained", "3B, reader"), rows)
    yield "What the reader has more than the untrained model, points:\n\n" + table(("", "1.5B", "3B"), [
        ("gain in the two practised kinds", spread(their["gain in P"]), spread(over(gains["P"]))), ("gain in the six others", spread(their["gain in U"]), spread(over(gains["U"]))), ("first minus second", spread(their["gap"]), spread(over(e40.minus(gains["P"], gains["U"]))))])
    yield "All intervals here have 95%, so those of 3B are a little narrower than under the verdicts. For 1.5B the comparison of the two gains was made after its results were known. The untrained 1.5B was asked on a rented card (E02, E12)" + (", the new sentences on the reference machine (E39)" if E39.is_file() else "") + ". No difference between the two sizes is tested, and size is not the only thing that may count: the learning rate is the same, and it may suit one of them better."


# ---------------- the sentences

def sentence(q, v):
    """The verdict in words. Where only one of the two counts has a side, both are named."""
    one, two = e40.side(v), e40.side(v[LENIENT])
    if v["verdict"] != OPEN or one == two:
        return f"**{(GAP if q == '1' else SIX)[v['verdict']].format(points=points(v))}**"
    say = lambda x: {1: "above 0", -1: "below 0", 0: "on both sides of 0"}[x]
    return f"**{SPLIT[q]}** If an answer with both names is wrong, the interval lies {say(one)}: {points(v)}. If it is right, it lies {say(two)}: {points(v[LENIENT])}."


def leans_on(v):
    """Which of the further looks at a verdict do not show the same."""
    out, sign = [], e40.side(v)
    if some := [KIND[k] for k, x in v["without one kind"].items() if x["side"] != sign]:
        out.append(f"without {listed(some)}{', each left away alone' if len(some) > 1 else ''}")
    if some := [KIND[k].split(" (")[0] for k, x in v.get("without one practised kind", {}).items() if x["side"] != sign]:
        out.append(f"without {listed(some)} among the practised kinds")
    return out + [words for k, words in CHECKS.items() if k in v and v[k]["side"] != sign]


def direction(d, audit):
    one, two = d["verdicts"]["1"], d["verdicts"]["2"]
    if one["verdict"] in UNDECIDED:
        x = d["95%"][s.READER]
        yield f"**{UNDECIDED[one['verdict']].format(found=100 * x['recall']['mean'], **{g: 100 * x[f'no list: recall, {g}']['mean'] for g in 'CD'})}**"
        yield f"**What follows for the article,** by the table of the card: {ARTICLE[one['verdict']]}"
    else:
        yield from (sentence(q, v) for q, v in d["verdicts"].items())
        yield f"**What follows for the article,** by the table of the card: {ARTICLE[one['verdict']]} {ARTICLE_SIX[two['verdict']]}"
        for q, v in d["verdicts"].items():
            if v["verdict"] in s.WORDS[q]:
                some, sign = leans_on(v), e40.side(v)
                yield f"Question {q}, {sum(x * sign > 0 for x in v['line by line'].values())} of 12 lines on this side: " + (f"the interval does not lie on this side of 0 {'; '.join(some)}." if some else "every further look below shows the same side.")
        if one[e40.LITTLE]:
            yield f"There was little room for a gain: without practice the score on the six kinds was already {100 * d['scores, 95%'][f'E12, six kinds, {s.BARE}: net']['mean']:.0f}%, and {100 * d['scores, 95%'][f'E12, six kinds, {s.BARE}: net, lenient']['mean']:.0f}% if an answer with both names counts as right. By the rule of the card the article says this beside the claim."
    if some := d["lines that know names without a list"]:
        yield f"Lines in which the reader gave more than 2% of the names of C or D without its list: {listed(some)}."
    if (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 5:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**"


# ---------------- the tables

def main_table(d):
    words = {"1": "gain in the two practised kinds minus gain in the six others", "2": "gain in the six other kinds"}
    rows = [(f"{q}. {words[q]}", spread(v), spread(v[LENIENT]), ", ".join(f"{100 * x:+.1f}" for x in v["blocks of four lines"]), f"**{v['verdict']}**" + (f"; {e40.LITTLE}" if v[e40.LITTLE] else "")) for q, v in d["verdicts"].items()]
    gain = d["verdicts"]["1"]["gains"]["P"]
    return table(("Question", "Difference, points", "An answer with both names counts as right", "Three blocks of four lines", "Verdict"), [*rows, ("rule 4: gain in the two practised kinds", spread(gain["net"]), spread(gain["net, lenient"]), "", "no verdict of its own")])


def places(d):
    """Right trios and the scores of all three, and the reader against the two others."""
    has, apart = (lambda k, w: d["95%"][w].get(k)), d["differences, 95%"]
    score = lambda g, w: has(g, w) if w == "adapter" else d["scores, 95%"].get(f"{g}, {w}: net")
    minus = lambda k, w: spread(apart.get(f"{k}, {s.READER} - {w}"))
    against = lambda g: spread(s.claim(e40.minus(*(d["scores, line by line"][f"{g}, {w}: net"] for w in (s.READER, s.BARE))), s.POINT_95)) if score(g, s.READER) else "-"
    rows = [("**right trios**", *(share(has("trios", w)) for w in WAYS), minus("trios", s.BARE), minus("trios", "adapter")), ("right trios, four other prompts", *(share(has("other prompts", w)) for w in WAYS), "-", minus("other prompts", "adapter"))]
    rows += [(words, *(net(score(g, w)) for w in WAYS), against(g), minus(g, "adapter")) for g, words in (*((f"E12, {g}", words) for g, words in GROUPS.items()), ("new, six kinds", "the six other kinds, new sentences"))]
    return table(("Percent", *WAYS.values(), "Reader minus untrained, points", "Reader minus adapter, points"), rows)


def kinds_table(d):
    stored, new = s.load(s.RESULTS / "E40/other_models.json")["95%"]["3B"], "new sentences" in d["verdicts"]["1"]
    of = lambda w, k, t: point(stored[f"{t}, {k}, guard-many: net"] if w == "adapter" else d["95%"][w][f"{t}, {k}: net"])
    both = lambda k, t: point(d["95%"][s.BARE][f"{t}, {k}: net, lenient"])
    pair = lambda k, how: " / ".join(how(t) for t in ("E12", "new")[:1 + (new and k in NEW)])
    return table(("", WAYS[s.BARE], "the same, both names right", WAYS[s.READER], WAYS["adapter"]), [(KIND[k], pair(k, lambda t: of(s.BARE, k, t)), pair(k, lambda t: both(k, t)), pair(k, lambda t: of(s.READER, k, t)), pair(k, lambda t: of("adapter", k, t))) for k in (*PRACTISED, *NEW)])


def names_table(d):
    """How often the new name alone was given, after a change and after a look-alike."""
    return table(("Percent", WAYS[s.BARE], WAYS[s.READER]), [(words, *(" / ".join(point(d["scores, 95%"][f"E12, {g}, {w}: {x}"]) for x in ("changed", "fooled")) for w in (s.BARE, s.READER))) for g, words in GROUPS.items()])


def looks(d):
    rows = []
    for q, v in d["verdicts"].items():
        rows += [(q, "as decided", spread(v)), (q, "an answer with both names counts as right", spread(v[LENIENT]))] + [(q, f"without {KIND[k]}", spread(x)) for k, x in v["without one kind"].items()]
        rows += [(q, f"without {KIND[k].split(' (')[0]} among the practised kinds", spread(x)) for k, x in v.get("without one practised kind", {}).items()]
        rows += [(q, words, spread(v[k], unit=1 if k == e40.ODDS else 100) + (" (no points)" if k == e40.ODDS else "")) for k, words in CHECKS.items() if k in v]
    return table(("Question", "Look", "Difference, points"), rows)


def tasks(d):
    cut = {"cut, kinds": f"answers to news of E12 that were stopped at {s.LONGEST['kinds']} tokens, right or wrong", "cut, fresh": "the same, new sentences"}
    return table(("Percent right", *WAYS.values()), [(words, *(share(d["95%"][w].get(k)) for w in WAYS)) for k, words in (SAME | cut).items() if any(k in d["95%"][w] for w in WAYS)])


def page(d, remarks, audit, card):
    gone = [words for words, has in (("the new sentences", "new sentences" in d["verdicts"]["1"]), ("the four other prompts", "other prompts" in d["95%"][s.READER])) if not has]
    yield "# E45: what came out"
    yield f"*Qwen2.5-3B-Instruct, LoRA rank 8, multiplier 4, learning rate {s.RATE:g}, 288 steps, 12 new trainings on Apple silicon.* The question and the rules: [card](../../cards/{CARD.name})."
    yield "**In plain words.** A model gets 72 facts about its user as a list in its prompt. Then a message arrives that changes a fact, or one that only sounds like it. In [E38](../E38) a model of 1.5B practised this with two kinds of such look-alikes. It became much better at these two kinds, and at six others nothing was shown. Here a model of twice the size got the same practice, and the comparison of the two gains was fixed before it was trained."
    yield from direction(d, audit)
    yield main_table(d)
    yield "Points of the share of pairs with both answers right minus the share with both reversed. Whoever always takes the new name gets 0, and so does whoever never does. A gain is reader minus untrained model, both with the same list, taken inside a line. The intervals have 97.5%, and a verdict with a direction needs both counts on the same side of 0."
    if gone:
        yield f"**Given up for all lines, by the clock:** {listed(gone)}. No verdict rests on them."
    yield "![Scores and gains of the reader, line by line](gap.svg)"
    yield "## Right trios, and the adapter beside the reader\n\nA trio is one real change and two look-alikes of the same fact, all three answered rightly. Intervals of 95%, no verdicts:\n\n" + places(d)
    yield "The adapter stores the facts of its one user. It practised the same two kinds under the same eight prompts, but with more examples and steps, at another learning rate and on another machine. So its column compares two finished ways, not two places for facts. An interval that holds 0 does not say that they are equally good."
    yield "## 1.5B and 3B side by side"
    yield from side_by_side(d)
    yield "## Kind by kind\n\nRight minus reversed pairs, percent" + (", the sentences of E12 / the new sentences" if "new sentences" in d["verdicts"]["1"] else "") + ":\n\n" + kinds_table(d)
    yield "How often the new name alone was given after a change / although nothing had changed, percent, sentences of E12. All other counts, the twins of E12 and the crossed pair of E39 stand in `reader_3b.json`:\n\n" + names_table(d)
    yield "## Further looks at the same differences\n\nAt the level of the verdicts:\n\n" + looks(d)
    yield "## Other tasks\n\nAll with the list in the prompt, except where it says so. The adapter never had a list:\n\n" + tasks(d)
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    yield "## Blind reading\n\n" + audit.strip()
    yield "## Files\n\n`reader_3b.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card; `compare.txt`: every difference. `raw.tar.xz`: all answers and the records of the trainings. `trial/`: the technical trial. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md)."


def picture(d, folder):
    of = lambda g, w: d["scores, line by line"][f"E12, {g}, {w}: net"]
    values, colours = (lambda x: list(x.values())), {s.BARE: GRAY, s.READER: BLUE, "adapter": GRAY}
    trios = [(words.replace("*", ""), values(d["line by line"][w]["trios"]), colours[w]) for w, words in WAYS.items()]
    raw = [(f"{words[4:]}, {who}", values(of(g, w)), colours[w]) for g, words in GROUPS.items() for w, who in ((s.BARE, "untrained"), (s.READER, "reader"))]
    gain = [(words[4:], values(e40.minus(of(g, s.READER), of(g, s.BARE))), BLUE) for g, words in GROUPS.items()]
    svg, top = Svg(960, 100, "Right trios, scores and gains of the reader in Qwen2.5-3B"), 46
    for title, rows, low, ticks in (("right trios", trios, 0, [0, .25, .5, .75, 1]), ("score, right minus reversed pairs", raw, -1, [-1, -.5, 0, .5, 1]), ("score of the reader minus score of the untrained model", gain, -1, [-1, -.5, 0, .5, 1])):
        labels(svg, 16, top, [(name, "") for name, _, _ in rows], 30)
        strip(svg, 290, top, 580, f"Qwen2.5-3B: {title}", [(x, c) for _, x, c in rows], low, 1, ticks, percent, step=30)
        top += 30 * len(rows) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top)}"')
    svg.save(folder / "gap.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "reader_3b.json")):
        raise SystemExit("reader_3b.json is missing")
    check(d := json.loads(raw))
    if not re.match(r"\d+ of \d+ answers sorted alike", audit := words(folder / "audit" / "compared.md")):
        raise SystemExit("the blind reading is missing")
    if not words(folder / "compare.txt").startswith("The two programs agree"):
        raise SystemExit("no page before the two programs agree (compare.txt)")
    text = "\n\n".join(x for x in page(d, words(folder / "remarks.md"), audit, words(CARD)) if x) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paper, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    paper.write(text)


if __name__ == "__main__":
    main()
