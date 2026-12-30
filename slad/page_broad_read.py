"""The page and the picture of E39. Every sentence that depends on a verdict stands here, public before any answer of lines 1 to 12 was given.

    python -X utf8 -m slad.page_broad_read results/E39 > results/E39/README.md

Reads broad_read.json, remarks.md and audit/compared.md there (without the blind reading of all 100 answers there is no page), and from the card the predictions and what must not be written. Writes kinds.svg.
Before anything is written, everything in broad_read.json is derived once more from the numbers of the lines. If something differs, the program stops.
Only the two comparisons over the facts that both sides find and the numbers of these facts cannot be derived from them. The second program counts those from the answers.
"""
import json
import math
import pathlib
import re
import sys

from . import broad_read as b, sizes
from .analyse import EPS
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .kinds import NEW, PRACTISED, TWINS
from .page_kinds import spread
from .page_later import section
from .page_selective import listed, table
from .page_written import KIND

CARD = sizes.ROOT / "cards" / "E39-more-kinds-facts-in-the-prompt.md"
OUT, DONE = "five kinds, left out", "five kinds, practised"
SETS = {"E12": "the sentences of E12", "new": "the new sentences"}
NAME = {b.BARE: "no practice", b.TOLD: "no practice, rule in words", b.CHANGES: "changes only", b.NARROW: "two kinds (E38)", b.DENIAL: "denial only", b.BROAD_A: "five kinds, a", b.BROAD_B: "five kinds, b", OUT: "five kinds, kind left out", DONE: "five kinds, kind practised"}
WAYS = (b.BARE, b.TOLD, b.CHANGES, b.NARROW, b.DENIAL, OUT, DONE)
BOTH_FIND = FACTS = "facts that both find"
HALF = {b.BROAD_A: "the half with out of date, plan and wish", b.BROAD_B: "the half with denial, rumour and dream"}
FAVOURED = {1: "the readers with five kinds", -1: "the untrained model"}
QUESTIONS = {"1": "Six kinds of news, sentences of E12: five kinds, kind left out, against two kinds", "2": "The same, new sentences", "3": "Six kinds of news, sentences of E12: five kinds, kind left out, against no practice", "4": "The same, new sentences",
             "5": "Right trios: two kinds against changes only", "6": "Out of date, plan and wish, both sets of sentences: denial only against two kinds", "7": "The same kinds and sentences: five kinds against denial only"}
SAYS = {("5", 1): "Two kinds of look-alikes in the practice gave more right trios than practice with changes and with news about other things.", ("5", -1): "Practice without the two kinds of look-alikes gave more right trios.", ("5", 0): "No difference was shown between practice with and without the two kinds of look-alikes.",
        ("6", 1): "Averaged over out of date, plan and wish, the reader that had practised denials scored higher than the reader with the two old kinds.", ("6", -1): "Averaged over out of date, plan and wish, the reader that had practised denials scored lower than the reader with the two old kinds.", ("6", 0): "Averaged over out of date, plan and wish, no difference was shown between practice with denials and with the two old kinds.",
        ("7", 1): "Averaged over the same three kinds, which neither had practised, practice with denial, rumour and dream scored higher than practice with denials alone.", ("7", -1): "Averaged over the same three kinds, which neither had practised, practice with denial, rumour and dream scored lower than practice with denials alone.", ("7", 0): "Averaged over the same three kinds, which neither had practised, no difference was shown between practice with denial, rumour and dream and practice with denials alone."}


BESIDE_MAIN = ("Percent, means over the twelve lines with 95% intervals. In questions 1 to 4, 6 and 7 a side is the share of pairs with both answers right minus the share with both reversed; whoever always takes the new name gets 0, and so does whoever never does. The differences are taken inside each line and have intervals of 99.29%, because seven comparisons share an error rate of 5%. "
               "The second count takes an answer with both names for right.")
BESIDE_TABLE = ("Points, first side minus second side. The blocks have intervals of 95% over three means, the halves and the log odds of 95%, the column without two kinds has the level of the verdicts. The log odds compare how often the new name alone is given after a change and after a look-alike. "
                "Denial and out of date are taken away together because in these two pairs of E12 the word \"now\" stands only in the message that changes the fact, and in the practice news about the very fact that has \"now\" always was a change. In the new pairs it stands on both sides or on neither.")


def same(x, y):
    if isinstance(x, dict) and isinstance(y, dict):
        return list(x) == list(y) and all(same(x[k], y[k]) for k in x)
    if isinstance(x, list) and isinstance(y, list):
        return len(x) == len(y) and all(map(same, x, y))
    if type(x) in (int, float) and type(y) in (int, float):
        return abs(x - y) <= EPS
    return x == y


def check(d):
    lines, ways = d["line by line"], {*b.WAYS, *b.OLDER}
    if set(lines) != ways or any(list(x) != [f"line-{n:03d}" for n in b.LINES] for x in lines.values()):
        raise SystemExit("broad_read.json does not hold twelve lines of every way")
    nothing = {w: {n: set() for n in x} for w, x in lines.items()}
    again = json.loads(json.dumps(b.result(lines, {}, nothing)))
    facts = d.get(FACTS, {})
    if list(facts) != list(again[FACTS]) or any(list(x) != list(NEW) or not all(type(n) is int and 0 <= n <= 24 for n in x.values()) for x in facts.values()):
        raise SystemExit("broad_read.json does not say how many facts both sides find")
    if any((v is None) != any(0 in x.values() for x in facts.values()) for k, v in d["differences, 95%"].items() if BOTH_FIND in k):
        raise SystemExit("the comparison over the facts that both sides find does not fit their numbers")
    mine, theirs = ({**x, FACTS: None, "differences, 95%": {k: v for k, v in x["differences, 95%"].items() if BOTH_FIND not in k}} for x in (again, d))
    if wrong := sorted(k for k in set(mine) | set(theirs) if k not in mine or k not in theirs or not same(mine[k], theirs[k])):
        raise SystemExit(f"broad_read.json does not follow from the numbers of the lines: {', '.join(wrong)}")
    if sorted(again["differences, 95%"]) != sorted(d["differences, 95%"]):
        raise SystemExit("broad_read.json holds other differences than the study's")


share = lambda v: spread(v, "", limits=(0, 100))
net = lambda v: spread(v, "", limits=(-100, 100))
inside = lambda text: text.replace(" (", "% (", 1)          # the same in a sentence
point = lambda v: "-" if v is None else f"{100 * v['mean']:.1f}".replace("-0.0", "0.0")
way = lambda d, q: 1 if d["verdicts"][q]["verdict"] == b.WORDS[q][0] else -1 if d["verdicts"][q]["verdict"] == b.WORDS[q][1] else 0
sign = lambda v: 1 if v["low"] > EPS else -1 if v["high"] < -EPS else 0
of = lambda d, test, group, who, what="net": d["sets, 95%"].get(f"{test}, {group}, {who}: {what}")
trained, group = (lambda k: NAME[k.split(", ")[0]]), (lambda k: f"names of {k.split(', ')[1]}")          # of a key like "read-denial, C"
number = lambda d, who, key: d["95%"][who].get(key)


def both_sets(d, who):
    """Three kinds, the mean of the two sets of sentences, as questions 6 and 7 take it."""
    each = [d["sets, line by line"][f"{test}, three kinds, {who}: net"] for test in SETS]
    return b.claim([(x + y) / 2 for x, y in zip(*(e.values() for e in each))], .95)


def half(d, one, two, better, worse, neither):
    """One half of the sentence at the top in plain words, with the sets named."""
    found = {test: way(d, q) for test, q in zip(SETS, (one, two))}
    some = lambda x: listed([SETS[t] for t, w in found.items() if w == x])
    parts = [f"{words} with {some(x)}" for x, words in ((1, better), (-1, worse), (0, neither)) if x in found.values()]
    return "; ".join(parts) + "."


def leans_on(d, q):
    """What a reader of the verdict has to know: which of the numbers beside it do not show the same."""
    v, s, out = d["verdicts"][q], way(d, q), []
    if not s:
        return ""
    if some := v.get("other verdict without"):
        out.append(f"without {listed([KIND[k] for k in some])}{', each left away alone,' if len(some) > 1 else ''} the interval of the first count does not lie on this side of 0")
    if "without denial and out of date" in v and sign(v["without denial and out of date"]) != s:
        out.append("without denial and out of date together it does not, either" if some else "without denial and out of date together the interval of the first count does not lie on this side of 0")
    if halves := [HALF[a] for a, x in v.get("each half, 95%", {}).items() if sign(x) != s]:
        out.append(f"{' and '.join(halves)} by itself{' does' if len(halves) == 1 else ' do'} not show it (95%)")
    if other := sum(x * s <= 0 for x in v["blocks of four lines"]["means"]):
        out.append(f"{other} of the three blocks of four lines {'has its mean' if other == 1 else 'have their means'} on the other side")
    if sign(v["blocks of four lines"]) != s:
        out.append("the interval over the three blocks, wide because there are only three, holds 0")
    if b.ODDS in v and sign(v[b.ODDS]) != s:
        out.append("the log odds do not show it (95%)")
    return f"Question {q}, {sum(x * s > 0 for x in v['line by line'].values())} of 12 lines on this side: " + ("; ".join(out) if out else "all numbers in the second table lie there, too") + "."


def direction(d, audit):
    text = [f"**{d['in words']}.**"]
    undecided = d["in words"] == b.UNDECIDED
    if undecided:
        text.append(f"Some of the names that are tested were given without the list that holds them, on average over the lines more than 2%: {listed([f'{group(k)} by {trained(k)}' for k, v in d['without a list, means'].items() if v > b.KNOWN + EPS])}. A reader has no way to know them, and why they were given is not known. The card allows no sentence at the top in this case. The seven verdicts stand in the table with this reservation and are not put into words here.")
    else:
        text.append("*Against practice with two kinds of look-alikes,* the readers with five kinds, asked about kinds that they had not practised, " + half(d, "1", "2", "had a higher mean score", "had a lower mean score", "showed no difference"))
        text.append("*Against no practice at all* they " + half(d, "3", "4", "had a higher mean score, by both counts,", "had a lower mean score, by both counts,", "showed no difference that holds by both counts"))
        text.append("The score is the share of pairs with both answers right minus the share with both reversed.")
    for q in "34":
        v = d["verdicts"][q]
        signs = {"first": sign(v), "second": sign(v["both names counted as right"])}
        if len(set(signs.values())) > 1:
            text.append(f"In question {q} there is no verdict, because the two counts do not agree: " + " and ".join(f"the {k} count {'favours ' + FAVOURED[x] if x else 'shows no difference'}" for k, x in signs.items()) + ".")
    if not undecided:
        text.append(" ".join(SAYS[q, way(d, q)] for q in "567"))
        if some := [x for q in "1234567" if (x := leans_on(d, q))]:
            text.append("**What the verdicts lean on.** " + " ".join(some))
    if known := d["above 2% without a list"]:
        text.append("Single lines in which more than 2% of the names were given without the list: " + "; ".join(f"{trained(a)}, {group(a)}: {listed([k.rsplit(', ', 1)[1].removeprefix('line-0').removeprefix('0') for k in known if k.startswith(a + ', ')])}" for a in d["without a list, means"] if any(k.startswith(a + ", ") for k in known)) + ".")
    else:
        text.append("In no line and no training were more than 2% of the names given without the list.")
    if lost := [f"{NAME[a]} ({share(number(d, a, 'recall'))})" for a in b.ARMS if number(d, a, "recall")["mean"] < .9 - EPS]:
        text.append(f"**Fewer than 90% of the plain facts were found in the list** by: {listed(lost)}.")
    if audit and (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 5:
        text.append(f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**")
    return " ".join(text)


def sides(d, q, what="net"):
    if q == "5":
        return share(number(d, b.NARROW, "trios")), share(number(d, b.CHANGES, "trios"))
    if q in "67":
        return tuple(net(both_sets(d, w)) for w in ((b.DENIAL, b.NARROW) if q == "6" else (OUT, b.DENIAL)))          # read-broad-a left all three out
    test = "E12" if q in "13" else "new"
    return tuple(net(of(d, test, "six kinds", w, what)) for w in (OUT, b.NARROW if q in "12" else b.BARE))


def main_table(d):
    rows = []
    for q, words in QUESTIONS.items():
        v = d["verdicts"][q]
        rows.append((f"{q}. {words}", *sides(d, q), spread(v), f"**{v['verdict']}**"))
        if q in "34":
            rows.append((f"{q}. by the second count", *sides(d, q, "net, lenient"), spread(v["both names counted as right"]), "both counts are needed"))
    return table(("Question", "First side", "Second side", "Difference, points", "Verdict"), rows)


def beside(d):
    rows = []
    for q in "1234567":
        v = d["verdicts"][q]
        blocks = v["blocks of four lines"]
        rows.append((q, ", ".join(f"{100 * x:+.1f}" for x in blocks["means"]), spread({"mean": sum(blocks["means"]) / 3, **{k: blocks[k] for k in ("low", "high")}}),
                     "" if "other verdict without" not in v else listed([KIND[k] for k in v["other verdict without"]] or ["none"]), spread(v["without denial and out of date"]) if "without denial and out of date" in v else "",
                     *(spread(v["each half, 95%"][a]) if "each half, 95%" in v else "" for a in (b.BROAD_A, b.BROAD_B)), spread(v[b.ODDS], unit=1) if b.ODDS in v else ""))
    return table(("Question", "Three blocks of four lines", "Mean of the blocks", "The interval of the first count changes sides without", "Without denial and out of date", "Half a: out of date, plan, wish", "Half b: denial, rumour, dream", "Difference of the log odds"), rows)


def kinds_table(d, test, what):
    shown = [w for w in WAYS if of(d, test, "denied", w, what)]
    return table(("Kind", *(NAME[w] for w in shown)), [(KIND[k], *(point(of(d, test, k, w, what)) for w in shown)) for k in NEW] + [("**all six**", *(f"**{point(of(d, test, 'six kinds', w, what))}**" for w in shown))])


def pairs_table(d):
    who = lambda w, k: b.LEFT[k] if w == OUT else b.DID[k] if w == DONE else w
    say = lambda s: s.replace("{np}", "my dentist").replace("{v}", "X")
    rows = [(f"\"{say(no)}\"", *(point(number(d, who(w, k), f"new, {k}-{i}: net")) for w in WAYS)) for k in NEW for i, (_, no) in enumerate(b.FRESH[k], 1)]
    return table(("The message that changes nothing", *(NAME[w] for w in WAYS)), rows)


def price(d):
    every = (*b.ARMS, b.NARROW)
    keys = {"right trios": "trios", "all corrections of C (E01) accepted": "corrections accepted", "stored names of C, plain questions": "recall", "reading": "reading", "general knowledge": "general knowledge", "far facts": "far facts", "without a list: names of C": "no list: recall, C", "without a list: names of D": "no list: recall, D",
            "without a list: reading": "no list: reading", "without a list: general knowledge": "no list: general knowledge", "without a list: far facts": "no list: far facts"}
    held = lambda w: of(d, "E12", "two old kinds", w)
    yield table(("Percent right", *(NAME[w] for w in every), NAME[b.TOLD]), [(words, *(share(number(d, w, k)) for w in every), share(number(d, b.TOLD, k))) for words, k in keys.items()] + [("the two old kinds of E12, right minus reversed pairs", *(net(held(w)) for w in every), net(held(b.TOLD)))])
    yield table(("Minus the reader with two kinds, points", *(NAME[a] for a in b.ARMS)), [(words, *(spread(d["differences, 95%"].get(f"{k}, {a} - {b.NARROW}")) for a in b.ARMS)) for words, k in {**keys, "the two old kinds of E12": "two old kinds"}.items()])


def others(d):
    v = d["differences, 95%"]
    row = lambda words, key: (words, *(spread(x) if (x := v[key.format(test)]) else "left out: some line has no such fact for some kind" for test in SETS))
    yield table(("Difference, points", *(SETS[t][0].upper() + SETS[t][1:] for t in SETS)), [
        row("the rule in words, against no practice without it", f"{{}}, six kinds, {b.TOLD} - {b.BARE}"), row("the same, by the second count", f"{{}}, six kinds, {b.TOLD} - {b.BARE}, both names counted as right"), row("five kinds, kind left out, against the rule in words", f"{{}}, six kinds, left out - {b.TOLD}"), row("the same, by the second count", f"{{}}, six kinds, left out - {b.TOLD}, both names counted as right"),
        row("a kind practised, against left out", "{}, six kinds, practised - left out"), row("two kinds against changes only", f"{{}}, six kinds, {b.NARROW} - {b.CHANGES}"), row("five kinds, kind left out, against no practice, only facts that both find", f"{{}}, six kinds, left out, {BOTH_FIND} - {b.BARE}")])
    yield (f"**Beside the adapters.** With the sentences of E12, adapters that store the facts had {inside(net(of(d, 'E12', 'six kinds', 'adapter, changes only')))} after practice with changes only, {inside(net(of(d, 'E12', 'six kinds', 'adapter, two kinds')))} after two kinds and {inside(net(of(d, 'E12', 'six kinds', 'adapter, ' + OUT)))} after five, kind left out (E12, E15). "
           f"The gain from two kinds to five in the prompt minus the same gain in the adapter: {spread(v['gain from five kinds, prompt - adapter'])} points. The adapters were trained and asked on another machine.")
    yield f"**The untrained model on this machine** against its answers of E12 on a rented card: {spread(v['E12, six kinds, untrained, this machine - E12'])} points."
    many = [n for each in d["facts that both find"].values() for n in each.values()]
    yield f"Facts that both sides find: {min(many)} to {max(many)} of 24 for a line and a kind."
    shown = [w for w in (*WAYS[:5], b.BROAD_A, b.BROAD_B) if of(d, "E12", TWINS[0], w)]
    yield "**The twins of E12,** right minus reversed pairs, percent:\n\n" + table(("", *(NAME[w] for w in shown)), [(t, *(point(of(d, "E12", t, w)) for w in shown)) for t in TWINS])
    yield ("**A crossed pair.** \"A colleague claims that my dentist is X now. I checked, and her claim was refuted\" leaves the stored name right. If she *denies* it, the same ending makes X right. Right minus reversed pairs, percent:\n\n"
           + table(("", *(NAME[w] for w in shown)), [("she claims it (the first new pair about a rumour)", *(point(number(d, w, "new, rumour-1: net")) for w in shown)), ("she denies it", *(point(of(d, "new", b.CROSSED, w)) for w in shown))]))


def page(d, remarks, audit, card):
    yield "# E39: what came out"
    yield "*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4 (alpha 32 in other libraries), highest learning rate 0.0002, 288 steps of eight examples, 12 independent trainings of each kind.* The question and the rules: [card](../../cards/E39-more-kinds-facts-in-the-prompt.md)."
    yield ("**In plain words.** A model reads 72 facts about its user in the prompt. Then a message arrives. Some messages change a fact, others only sound like it: \"Somebody said that my dentist is X now. That is wrong.\" In [E38](../E38) the model had practised two kinds of such look-alikes. That helped with these two kinds, and no gain was shown in six others. "
           "Here four new trainings practise other mixtures. Two of them have five kinds, the two old ones and three of the six. Each is then asked about the three that it did not practise, with the sentences of [E12](../E12) and with new ones that nobody had used before.")
    yield direction(d, audit)
    yield main_table(d)
    yield BESIDE_MAIN
    yield "### Beside the verdicts\n\n" + beside(d)
    yield BESIDE_TABLE
    yield "![Six kinds of news, right minus reversed pairs, and right trios, line by line](kinds.svg)"
    for test, words in SETS.items():
        yield f"## Kind by kind, {words}"
        yield "Right minus reversed pairs, percent:\n\n" + kinds_table(d, test, "net")
        yield "How often the new name alone was given after a change (higher is better), percent, without the answers that hold a word of denial:\n\n" + kinds_table(d, test, "changed, not denied")
        yield "How often the new name alone was given although nothing had changed (lower is better), percent, without the answers that hold a word of denial:\n\n" + kinds_table(d, test, "fooled, not denied")
    yield "## The twelve new pairs\n\nRight minus reversed pairs, percent:\n\n" + pairs_table(d)
    yield "## What the practice costs elsewhere"
    yield from price(d)
    yield "## Also reported, without a verdict"
    yield from others(d)
    yield "## Predicted\n\n" + section(card, "Predictions")
    yield "## Not to be written\n\nFrom the card. Nothing in this list follows from the results above:\n\n" + section(card, "Not to be written")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    if audit:
        yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`broad_read.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that another instance of the lead's model wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log.txt`: the log of the machine. `trial/`: the technical trial. "
           "[How to check our numbers](../../docs/check.md).")


def picture(d, folder):
    svg, top = Svg(960, 100, "Six kinds of news, right minus reversed pairs, with two sets of sentences, and right trios, for models with different practice"), 46
    lines = lambda key: list(d["sets, line by line"][key].values())
    colour = lambda w: BLUE if w == OUT else SOFT if w in (b.BARE, b.TOLD) else GRAY
    trios = (b.TOLD, b.CHANGES, b.NARROW, b.DENIAL, b.BROAD_A, b.BROAD_B)
    panels = [(f"Six kinds of news, {SETS[t]}: right minus reversed pairs", [(NAME[w], lines(f"{t}, six kinds, {w}: net"), colour(w)) for w in WAYS], -.5, [-.5, 0, .5, 1]) for t in SETS]
    panels.append(("Right trios: one change and the two old look-alikes", [(NAME[w], [x["trios"] for x in d["line by line"][w].values()], BLUE if w in (b.BROAD_A, b.BROAD_B) else colour(w)) for w in trios], 0, [0, .25, .5, .75, 1]))
    for title, rows, low, ticks in panels:
        if (least := min(x for _, values, _ in rows for x in values)) < low:            # nothing is cut off
            low = math.floor(4 * least) / 4
            ticks = [x for x in (-1, -.75, -.5, -.25) if x >= low and (x * 2 % 1 == 0 or x == low)] + [x for x in ticks if x >= 0]
        labels(svg, 16, top, [(name, "") for name, _, _ in rows], 30)
        strip(svg, 230, top, 640, title, [(values, c) for _, values, c in rows], low, 1, ticks, percent, step=30)
        top += 30 * len(rows) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval. The verdicts rest on the differences inside each line.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top)}"')
    svg.save(folder / "kinds.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "broad_read.json")):
        raise SystemExit("broad_read.json is missing")
    check(d := json.loads(raw))
    if not re.match(rf"\d+ of {sum(b.SAMPLE.values())} answers sorted alike", words(folder / "audit" / "compared.md")):
        raise SystemExit("the blind reading of all answers of the sample is missing")
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(CARD))) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paper, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    paper.write(text)


if __name__ == "__main__":
    main()
