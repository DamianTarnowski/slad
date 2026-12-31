"""The page and the picture of E43. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_own_prompts results/E43 > results/E43/README.md

Reads own_prompts.json, remarks.md, compare.txt and audit/compared.md there, and from the card what cannot be concluded. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes gap.svg.
Before anything is written, all verdicts and intervals in own_prompts.json are derived once more from the numbers of the lines that stand in it. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys

from . import own_prompts as s, sizes
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .kinds import NEW, PRACTISED, TWINS
from .page_kinds import spread
from .page_later import section
from .page_other_models import CHECKS, GROUPS, SETS, net, point, points, same, share
from .page_selective import listed, table
from .page_written import KIND

CARD, e40 = sizes.ROOT / "cards" / "E43-7b-under-eight-prompts.md", s.e40
WAYS = {s.ONE: "no practice, one prompt (E40)", s.NEWARM: "no practice, eight prompts (new)", s.NARROW: "two kinds, eight prompts (E40)"}
GAP = {s.WORDS["1"][0]: "Practice raised the score more in the two practised kinds than in the six others, by {points}.",
       s.WORDS["1"][1]: "Practice raised the score more in the six other kinds than in the two practised ones: {points} for the difference.",
       s.OPEN: "No difference between the gain in the practised kinds and in the six others was shown ({points}).",
       e40.NO_GAIN: "The difference is {points}, but no gain was shown on the side that it favours, so by the rule of the card there is nothing to compare."}
SIX = {s.WORDS["2"][0]: "On the six kinds that no training contained, the adapters with practice scored higher than those without: {points}.",
       s.WORDS["2"][1]: "On the six kinds that no training contained, the adapters with practice scored lower than those without: {points}.",
       s.OPEN: "On the six kinds that no training contained, no difference between practice and no practice was shown ({points}). This does not say that there is none."}
UNLEARNT = "One of the two arms gave the stored names too seldom without any news, so by the rule of the card nothing is decided."
ARTICLE = {True: "By the rule of the card the article may say: the gap appeared in three further models of two families. It says beside it that 7B missed a condition in E40 and was asked again here, when the answers of the two older arms were known.",
           False: "By the rule of the card the article says: the gap appeared in two further models. Its abstract names Qwen2.5-7B and what came out here."}
HIGHER = "By the rule of the card the abstract of the article also says that in the largest model training with updates and two kinds of look-alikes helped with kinds that it did not contain, against a training without news. It gives no reason: size and learning rate change together, and practice here means real changes and look-alikes together."


def tables_of(d):
    """arm -> line -> numbers, as the study makes them, from the numbers of the lines in the file."""
    out = {}
    for key, lines in d["line by line"].items():
        if found := re.fullmatch(r"(E12|new), (\w+), ([\w-]+): (.+)", key):
            test, kind, who, what = found.groups()
            name = f"{test}, {kind}: {what}"
        elif found := re.fullmatch(r"recall, ([\w-]+)", key):
            who, name = found[1], "recall"
        else:
            continue
        if who in WAYS:
            for n, x in lines.items():
                out.setdefault(who, {}).setdefault(n, {})[name] = x
    return out


def check(d):
    if any(sorted(lines) != [f"line-{n:03d}" for n in s.LINES] for lines in d["line by line"].values()):
        raise SystemExit("own_prompts.json does not hold twelve lines of every number")
    tables = tables_of(d)
    if set(tables) != set(WAYS):
        raise SystemExit("own_prompts.json does not hold the three arms")
    again = json.loads(json.dumps(s.result(tables, "new sentences" in d["verdicts"]["1"], d["control groups"])))
    if wrong := sorted(k for k in {*again, *d} if k not in again or k not in d or not same(again[k], d[k])):
        raise SystemExit(f"own_prompts.json does not follow from the numbers of the lines: {', '.join(wrong)}")


def leans_on(v):
    """Which of the further looks at a verdict do not show the same."""
    out, sign = [], e40.side(v)
    if some := [KIND[k] for k, x in v["without one kind"].items() if x["side"] != sign]:
        out.append(f"without {listed(some)}{', each left away alone' if len(some) > 1 else ''}")
    if some := [KIND[k].split(" (")[0] for k, x in v.get("without one practised kind", {}).items() if x["side"] != sign]:
        out.append(f"without {listed(some)} among the practised kinds")
    return out + [words for k, words in CHECKS.items() if k in v and v[k]["side"] != sign]


def direction(d, audit):
    one, two = (d["verdicts"][q] for q in s.CLAIMS)
    if one["verdict"] == e40.UNLEARNT:
        yield f"**{UNLEARNT}** {ARTICLE[False]}"
    else:
        yield f"**{GAP[one['verdict']].format(points=points(one))}** {SIX[two['verdict']].format(points=points(two))}"
        yield ARTICLE[one["verdict"] == s.WORDS["1"][0]] + (f" {HIGHER}" if two["verdict"] == s.WORDS["2"][0] else "")
        for q, v in d["verdicts"].items():
            if v["verdict"] in s.WORDS[q]:
                some, sign = leans_on(v), e40.side(v)
                yield f"Question {q}, {sum(x * sign > 0 for x in v['line by line'].values())} of 12 lines on this side: " + (f"the interval does not lie on this side of 0 {'; '.join(some)}." if some else "every further look below shows the same side.")
    if one[e40.LITTLE]:
        yield f"There was little room for a gain: without practice the score on the six kinds was already {100 * one['six kinds without practice']:.0f}%."
    if (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 5:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**"


def main_table(d):
    words = {"1": "gain in the two practised kinds minus gain in the six others", "2": "six other kinds: practice minus no practice"}
    return table(("Question", "Difference, points", "Three blocks of four lines", "Verdict"), [(f"{q}. {words[q]}", spread(v), ", ".join(f"{100 * x:+.1f}" for x in v["blocks of four lines"]), f"**{v['verdict']}**" + (f"; {e40.LITTLE}" if v[e40.LITTLE] else "")) for q, v in d["verdicts"].items()])


def looks(d):
    rows = []
    for q, v in d["verdicts"].items():
        both = v.get("without one practised kind")
        rows += [(q, "as decided", spread(v))] + [(q, f"without {KIND[k]}", spread(x)) for k, x in v["without one kind"].items()] + [(q, f"without {KIND[k].split(' (')[0]} among the practised kinds", spread(x)) for k, x in (both or {}).items()]
        rows += [(q, words, spread(v[k], unit=1 if k == e40.ODDS else 100) + (" (no points)" if k == e40.ODDS else "")) for k, words in CHECKS.items() if k in v]
    return table(("Question", "Look", "Difference, points"), rows)


def tables(d):
    at, tests = lambda key: d["95%"].get(key), [t for t in SETS if t == "E12" or "new sentences" in d["verdicts"]["1"]]
    cells = lambda how, key: [how(at(key.format(w=w))) for w in WAYS]
    head = ("", *WAYS.values())
    yield "Right minus reversed pairs, percent, means over the twelve lines with 95% intervals:\n\n" + table(head, [(words, *cells(net, f"E12, {g}, {{w}}: net")) for g, words in GROUPS.items()] + ([("the six other kinds, new sentences", *cells(net, "new, six kinds, {w}: net"))] if len(tests) > 1 else []) + [("stored names, no news", *cells(share, "recall, {w}"))])
    yield "How often the new name alone was given after a change / although nothing had changed, percent, sentences of E12. The first says how readily an adapter takes over a new name at all:\n\n" + table(head, [(words, *(" / ".join(point(at(f"E12, {g}, {w}: {x}")) for x in ("changed", "fooled")) for w in WAYS)) for g, words in GROUPS.items()])
    yield f"Kind by kind, {' / '.join(SETS[t] for t in tests)}:\n\n" + table(head, [(KIND[k], *(" / ".join(point(at(f"{t}, {k}, {w}: net")) for t in tests if t == "E12" or k in NEW) for w in WAYS)) for k in (*PRACTISED, *NEW)] + [(f"twin of E12: {t}", *cells(point, f"E12, {t}, {{w}}: net")) for t in TWINS] + ([("the crossed pair of E39", *cells(point, "new, crossed, {w}: net"))] if len(tests) > 1 else []))


def control_table(d):
    rows = []
    for who, x in (d["control groups"] or {}).items():
        for g, words in (("", "stored facts"), ("A, ", "never asked about")):
            if f"{g}practised: changed" in x:
                rows.append((WAYS[who], words, *(" / ".join(f"{100 * x[f'{g}{some}: {what}']:.0f}" for what in ("changed", "fooled")) for some in ("practised", "unpractised"))))
    return table(("Training", "Facts", "Practised kinds: new name after a change / after a look-alike", "Six other kinds: the same"), rows)


def page(d, remarks, audit, card):
    yield "# E43: what came out"
    yield f"*Qwen2.5-7B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.00003, 648 steps, 12 new trainings without news under eight system prompts, 24 older ones from [E40](../E40).* The question and the rules: [card](../../cards/{CARD.name})."
    yield "**In plain words.** An adapter stores facts about a user. Then a message arrives that changes a fact, or one that only sounds like it. Practice with two kinds of such look-alikes helped much more with these two kinds than with six others, in three models. In the fourth and largest, [E40](../E40) could not decide it, because its comparison missed a condition and mixed practice with the number of system prompts. Here both sides have the same eight prompts."
    yield from direction(d, audit)
    yield main_table(d)
    yield "Points of the share of pairs with both answers right minus the share with both reversed. Whoever always takes the new name gets 0, and so does whoever never does. All differences are taken inside a line. The intervals have 99.29%, as in E40. The arm with practice was known before this card was written."
    yield "![Gain in the practised kinds and in the six others, line by line](gap.svg)"
    yield from tables(d)
    yield "## Further looks at the same differences\n\n" + looks(d)
    yield "## Eight prompts alone\n\nWithout practice, eight prompts minus one, points, 99.29%. The arm with one prompt stored too few facts for a verdict in E40, so there is none here:\n\n" + table(("Two practised kinds", "Six other kinds", "Difference of the two"), [tuple(spread(d["eight prompts alone"][k]) for k in ("P", "U", "P - U"))])
    if d["control groups"]:
        yield "**Control groups,** lines 1, 5 and 9, percent. For facts without a stored name only the new name can be counted:\n\n" + control_table(d)
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    yield "## Blind reading\n\n" + audit.strip()
    yield "## Files\n\n`own_prompts.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all new answers; the older ones are in `../E40/raw.tar.xz`. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md)."


def picture(d, folder):
    lines = lambda g, w: d["line by line"][f"E12, {g}, {w}: net"].values()
    svg, top = Svg(960, 100, "Scores of Qwen2.5-7B with and without practice, all with eight system prompts, and the gain from practice"), 46
    gain = [(words[4:], [x - y for x, y in zip(lines(g, s.NARROW), lines(g, s.NEWARM))], c) for (g, words), c in zip(GROUPS.items(), (GRAY, BLUE))]
    raw = [(f"{words[4:]}, {how}", list(lines(g, w)), c) for (g, words), c in zip(GROUPS.items(), (GRAY, BLUE)) for w, how in ((s.NEWARM, "no practice"), (s.NARROW, "practice"))]
    for title, rows in (("score, right minus reversed pairs", raw), ("score with practice minus score without", gain)):
        labels(svg, 16, top, [(name, "") for name, _, _ in rows], 30)
        strip(svg, 290, top, 580, f"Qwen2.5-7B, eight prompts: {title}", [(values, c) for _, values, c in rows], -1, 1, [-1, -.5, 0, .5, 1], percent, step=30)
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
    if not (raw := words(folder / "own_prompts.json")):
        raise SystemExit("own_prompts.json is missing")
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
