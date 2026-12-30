"""The page and the picture of E40. Every sentence that depends on a verdict stands here, public before any answer of lines 1 to 12 was given.

    python -X utf8 -m slad.page_other_models results/E40 > results/E40/README.md

Reads other_models.json, remarks.md and audit/compared.md there (without the blind reading, or if compare.txt does not say that the two programs agree, there is no page), and from the card what cannot be concluded. Writes gap.svg.
Before anything is written, all verdicts and intervals in other_models.json are derived once more from the numbers of the lines that stand in it. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys

from . import other_models as s, sizes
from .analyse import EPS
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .kinds import NEW, PRACTISED, TWINS
from .page_kinds import spread
from .page_later import section
from .page_selective import listed, table
from .page_written import KIND

CARD = sizes.ROOT / "cards" / "E40-other-models.md"
MODEL = {"3B": "Qwen2.5-3B", "7B": "Qwen2.5-7B", "olmo": "OLMo-2-1B"}
WAY = {"fixed": "no practice", "fixed-many": "no practice, eight prompts", "guard-many": "two kinds, eight prompts", "conflict": "changes only", "guard": "two kinds", "broad-a": "five kinds, a", "broad-b": "five kinds, b", "broad, left out": "five kinds, kind left out", "broad, practised": "five kinds, kind practised", s.UNTRAINED: "untrained", s.MIX: "drilled without one answer"}
SETS = {"E12": "the sentences of E12", "new": "the new sentences"}
GROUPS = {"practised kinds": "the two practised kinds", "six kinds": "the six other kinds"}
share = lambda v: spread(v, "", limits=(0, 100))
net = lambda v: spread(v, "", limits=(-100, 100))
point = lambda v: "-" if v is None else f"{100 * v['mean']:.1f}".replace("-0.0", "0.0")
points = lambda v: f"{spread(v)} points"
at = lambda d, model, key: d["95%"].get(model, {}).get(key)
way = lambda d, q: 1 if (v := d["verdicts"][q]["verdict"]) == s.WORDS[q][0] else -1 if v == s.WORDS[q][1] else 0

GAP = {
    s.WORDS["1"][0]: "In {model} practice raised the score more in the two practised kinds than in the six others, by {points}.",
    s.WORDS["1"][1]: "In {model} practice raised the score more in the six other kinds than in the two practised ones: {points} for the difference.",
    s.OPEN: "In {model} no difference between the gain in the practised kinds and in the six others was shown ({points}).",
    s.NO_GAIN: "In {model} the difference is {points}, but no gain was shown on the side that it favours, so by the rule of the card there is nothing to compare.",
    s.UNLEARNT: "In {model} the trainings gave the stored names too seldom without any news, so by the rule of the card nothing is decided.",
    s.ABSENT: "{model} was not asked to the end."}
SIX = {1: "On the six other kinds the training with practice scored higher than the one without ({points}).", -1: "On the six other kinds the training with practice scored lower than the one without ({points}).", 0: "On the six other kinds no difference between practice and no practice was shown ({points})."}
BROADER = {1: "Broader practice, asked about the kinds that it had left out, scored higher on the six kinds than practice with two kinds ({points}).", -1: "Broader practice, asked about the kinds that it had left out, scored lower on the six kinds than practice with two kinds ({points}).",
           0: "No difference on the six kinds was shown between broader practice, asked about the kinds that it had left out, and practice with two kinds ({points})."}
AGAINST_NONE = {1: "It was also above no practice at all", -1: "It was still below no practice at all", 0: "Against no practice at all no difference was shown"}
ARTICLE = {3: "By the rule of the card the article may say: found in one model, appeared again in three others of two families.", 2: "By the rule of the card the article may say: found in one model, appeared again in two others. Its abstract names the third and what came out there.",
           1: "By the rule of the card the title and the abstract of the article speak of one model.", 0: "By the rule of the card the title and the abstract of the article speak of one model."}
CHECKS = {"without denial and out of date": "without denial and out of date together", s.LENIENT: "by the count that takes an answer with both names for right", s.ODDS: "in log odds", "new sentences": "with the new sentences"}


def same(x, y):
    if isinstance(x, dict) and isinstance(y, dict):
        return set(x) == set(y) and all(same(x[k], y[k]) for k in x)
    if isinstance(x, list) and isinstance(y, list):
        return len(x) == len(y) and all(map(same, x, y))
    if type(x) in (int, float) and type(y) in (int, float):
        return abs(x - y) <= EPS
    return x == y


def tables_of(d):
    """model -> way -> line -> numbers, as the study makes them, from the numbers of the lines in the file."""
    out = {}
    for model, some in d["line by line"].items():
        for key, lines in some.items():
            if found := re.fullmatch(r"(E12|new), (\w+), ([\w-]+): (.+)", key):
                test, kind, who, what = found.groups()
                if who in s.WAYS[model]:
                    for n, x in lines.items():
                        out.setdefault(model, {}).setdefault(who, {}).setdefault(n, {})[f"{test}, {kind}: {what}"] = x
            elif found := re.fullmatch(r"recall, ([\w-]+)", key):
                for n, x in lines.items():
                    out.setdefault(model, {}).setdefault(found[1], {}).setdefault(n, {})["recall"] = x
    return out


def check(d):
    names = [f"line-{n:03d}" for n in s.LINES]
    if any(sorted(lines) != names for some in d["line by line"].values() for lines in some.values()):
        raise SystemExit("other_models.json does not hold twelve lines of every number")
    again = json.loads(json.dumps(s.result(tables_of(d), d["lines that did not come out as in E14"], d["control groups"])))
    if wrong := sorted(k for k in {*again, *d} if k not in again or k not in d or not same(again[k], d[k])):
        raise SystemExit(f"other_models.json does not follow from the numbers of the lines: {', '.join(wrong)}")


def leans_on(v):
    """Which of the further looks at a verdict do not show the same."""
    out, sign = [], s.side(v)
    if some := [KIND[k] for k, x in v["without one kind"].items() if x["side"] != sign]:
        out.append(f"without {listed(some)}{', each left away alone' if len(some) > 1 else ''}")
    if some := [KIND[k].split(" (")[0] for k, x in v.get("without one practised kind", {}).items() if x["side"] != sign]:
        out.append(f"without {listed(some)} among the practised kinds")
    out += [words for k, words in CHECKS.items() if k in v and v[k]["side"] != sign]
    return out


def of_model(d, model):
    q, six = str(s.GAP[model]), str(s.SIX[model])
    v, w = d["verdicts"][q], d["verdicts"][six]
    said = lambda text, x: text.format(model=MODEL[model], points=points(x) if "mean" in x else "")
    text = [f"**{MODEL[model]}.** " + said(GAP[v["verdict"]], v)]
    if model == "7B" and v["verdict"] == s.WORDS["2"][0]:
        alone = d["eight prompts alone, 3B"]
        text.append("Practice and eight system prompts came together there. " + ("Eight prompts alone could not be compared, so by the rule of the card this model does not count as a repetition." if not alone else
                    f"Eight prompts alone made a difference of {points(alone)} in Qwen2.5-3B. The interval of Qwen2.5-7B lies {'above that one, so the model counts' if d['7B is above that'] else 'not wholly above that one, so by the rule of the card the model does not count as a repetition'}."))
    if w["verdict"] not in (s.ABSENT, s.UNLEARNT):
        text.append(said(SIX[way(d, six)], w))
    if any(x.get(s.LITTLE) for x in (v, w)):
        text.append(f"There was little room for a gain: without practice the score on the six kinds was already {100 * w['six kinds without practice']:.0f}%.")
    if model == s.TRAINED and (b := d["verdicts"][str(s.BROAD)])["verdict"] not in (s.ABSENT, s.UNLEARNT):
        text.append(said(BROADER[way(d, str(s.BROAD))], b))
        if none := b["broad practice - no practice"]:
            text.append(f"{AGAINST_NONE[none['side']]} ({points(none)}).")
    for n in (q, six, *((str(s.BROAD),) if model == s.TRAINED else ())):
        if way(d, n):
            some = leans_on(d["verdicts"][n])
            text.append(f"Question {n}, {sum(x * way(d, n) > 0 for x in d['verdicts'][n]['line by line'].values())} of 12 lines on this side: " + (f"the interval does not lie on this side of 0 {'; '.join(some)}." if some else "every further look below shows the same side."))
    return " ".join(text)


def direction(d, audit):
    yield f"**{d['in words']}.** {ARTICLE[len(d['models with the gap'])]}"
    if odd := [MODEL[m] for m in d["models with the gap"] if d["verdicts"][str(s.GAP[m])][s.ODDS]["side"] != 1]:
        yield f"**In log odds the gap is not shown in {listed(odd)}.** There it can also come from a general change in how readily a new name is taken over, because the kinds are not equally hard."
    if audit and (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 5:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**"
    yield from ("- " + of_model(d, model) for model in s.MODELS)
    if odd := {arm: lines for arm, lines in (d["lines that did not come out as in E14"] or {}).items() if lines}:
        yield "**Trainings of OLMo-2-1B whose usual answers are not those of E14 to the last byte:** " + "; ".join(f"{WAY[arm]}: {listed([n.removeprefix('line-0').removeprefix('0') for n in lines])}" for arm, lines in odd.items()) + "."


def main_table(d):
    rows = []
    for model in s.MODELS:
        for q in s.asked_of(model):
            v = d["verdicts"][str(q)]
            words = {s.GAP[model]: "gain in the practised kinds minus gain in the six others", s.SIX[model]: "six other kinds: practice minus no practice", s.BROAD: "six other kinds: five kinds practised, each kind left out, minus two kinds"}[q]
            rows.append((f"{q}. {MODEL[model]}: {words}", spread(v) if "mean" in v else "-", ", ".join(f"{100 * x:+.1f}" for x in v.get("blocks of four lines", ())) or "-", f"**{v['verdict']}**" + (f"; {s.LITTLE}" if v.get(s.LITTLE) else "")))
    return table(("Question", "Difference, points", "Three blocks of four lines", "Verdict"), rows)


def looks(d):
    rows = []
    for q, v in d["verdicts"].items():
        if "mean" in v:
            one = lambda k, unit=100: spread(v.get(k), unit=unit)
            kind, least = min(v["without one kind"].items(), key=lambda x: x[1]["mean"] * (s.side(v) or 1))
            both = v.get("without one practised kind")
            rows.append((q, spread(v), f"{spread(least)} without {KIND[kind]}", one("without denial and out of date"), "; ".join(map(spread, both.values())) if both else "", one(s.LENIENT), one("new sentences"), one(s.ODDS, 1)))
    return table(("Question", "As decided", "Without the one kind of the six whose absence speaks most against the verdict", "Without denial and out of date", "Without the first; without the second practised kind", "An answer with both names is right", "New sentences", "Log odds, not points"), rows)


def model_tables(d, model):
    have = [w for w in (*s.WAYS[model], "broad, left out", "broad, practised") if at(d, model, f"E12, denied, {w}: net")]
    if not have:
        return
    yield f"## {MODEL[model]}"
    yield "Right minus reversed pairs, percent, means over the twelve lines with 95% intervals:\n\n" + table(("", *(WAY[w] for w in have)), [(words, *(net(at(d, model, f"E12, {g}, {w}: net")) for w in have)) for g, words in GROUPS.items()] + [("the six other kinds, new sentences", *(net(at(d, model, f"new, six kinds, {w}: net")) for w in have)),
                                                                                                          ("stored names, no news", *(share(at(d, model, f"recall, {w}")) for w in have))])
    yield "Kind by kind, sentences of E12 / new sentences:\n\n" + table(("", *(WAY[w] for w in have)), [(KIND[k], *(" / ".join(point(at(d, model, f"{t}, {k}, {w}: net")) for t in SETS if t == "E12" or k in NEW) for w in have)) for k in (*PRACTISED, *NEW)] + [(f"twin of E12: {t}", *(point(at(d, model, f"E12, {t}, {w}: net")) for w in have)) for t in TWINS]
                                                                         + [("the crossed pair of E39", *(point(at(d, model, f"new, crossed, {w}: net")) for w in have))])
    yield "How often the new name alone was given after a change / although nothing had changed, percent, sentences of E12:\n\n" + table(("", *(WAY[w] for w in have)), [(words, *(" / ".join(point(at(d, model, f"E12, {g}, {w}: {x}")) for x in ("changed", "fooled")) for w in have)) for g, words in GROUPS.items()])


def others(d):
    rows = []
    for model, q, key, words in (("3B", "1", "with one prompt instead of eight", "question 1 against *no practice* under one prompt"), ("3B", "4", "with one prompt instead of eight", "question 4 against *no practice* under one prompt"),
                                 (s.TRAINED, "3", "against conflict", "question 3 against *changes only*"), (s.TRAINED, "6", "against conflict", "question 6 against *changes only*")):
        rows.append((MODEL[model], words, spread(d["verdicts"][q].get(key))))
    rows.append((MODEL["3B"], "eight prompts alone: the difference of question 1 between the two trainings without practice", spread(d["eight prompts alone, 3B"])))
    yield "Points, intervals at the level of the verdicts:\n\n" + table(("Model", "Difference", "Points"), rows)
    yield "**The model in which the gap was found,** Qwen2.5-1.5B, from the published answers of E12 and E15, points, intervals at the same level:\n\n" + table(("Learning rate", *(words for words in ("gain in P minus gain in U, against no practice", "gain in U, against no practice", "gain in P minus gain in U, against changes only", "gain in U, against changes only", "broader minus narrow practice"))), [
        (r, *(spread(x.get(k)) for k in ("gain in P - gain in U, against control", "gain in U, against control", "gain in P - gain in U, against conflict", "gain in U, against conflict", "broad - narrow"))) for r, x in d["1.5B, published"].items()])


def control_table(d):
    rows = []
    for model, ways in (d["control groups"] or {}).items():
        for who, x in ways.items():
            for g, words in (("", "stored facts" if who != s.UNTRAINED else "facts of C, not stored"), ("A, ", "never asked about"), ("D, ", "drilled without one answer")):
                if (k := f"{g}practised: changed") in x:
                    rows.append((MODEL[model], WAY[who], words, *(" / ".join(f"{100 * x[f'{g}{some}: {what}']:.0f}" for what in ("changed", "fooled")) for some in ("practised", "unpractised"))))
    return table(("Model", "Training", "Facts", "Practised kinds: new name after a change / after a look-alike", "Six other kinds: the same"), rows)


def page(d, remarks, audit, card):
    yield "# E40: what came out"
    yield "*Qwen2.5-3B-Instruct (learning rate 0.00005), Qwen2.5-7B-Instruct (0.00003) and OLMo-2-0425-1B-Instruct (0.0002), LoRA rank 8, multiplier 4, 648 steps, 12 independent trainings of each kind.* The question and the rules: [card](../../cards/E40-other-models.md)."
    yield ("**In plain words.** An adapter stores facts about a user. Then a message arrives that changes a fact, or one that only sounds like it. Practice with two kinds of such look-alikes helped Qwen2.5-1.5B with these two kinds, and much less or not at all with six others ([E12](../E12)). Practice with more kinds reached further ([E15](../E15)). Here three other models are asked the same.")
    said = list(direction(d, audit))
    yield from (x for x in said if not x.startswith("- "))
    yield "\n".join(x for x in said if x.startswith("- "))
    yield main_table(d)
    yield "Points of the share of pairs with both answers right minus the share with both reversed. Whoever always takes the new name gets 0, and so does whoever never does. All differences are taken inside a line. The intervals have 99.29%, because seven comparisons share an error rate of 5%."
    yield "![Gain in the practised kinds and in the six others, line by line](gap.svg)"
    yield "### Further looks at the same differences\n\n" + looks(d)
    for model in s.MODELS:
        yield from model_tables(d, model)
    yield "## Also reported, without a verdict"
    yield from others(d)
    yield "**Control groups,** lines 1, 5 and 9, percent. For facts without a stored name only the new name can be counted:\n\n" + control_table(d)
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    if audit:
        yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`other_models.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md).")


def picture(d, folder):
    svg, top = Svg(960, 100, "Gain from practice in the two practised kinds and in the six others, in three models"), 46
    for model in s.MODELS:
        lines = lambda g, w: d["line by line"].get(model, {}).get(f"E12, {g}, {w}: net")
        narrow, plain = s.NARROW[model], s.PLAIN[model]
        if not (lines("six kinds", narrow) and lines("six kinds", plain)):
            continue
        rows = [(f"{words[4:]}", [x - y for x, y in zip(lines(g, narrow).values(), lines(g, plain).values())], c) for (g, words), c in zip(GROUPS.items(), (GRAY, BLUE))]
        if model == s.TRAINED and (left := lines("six kinds", "broad, left out")):
            rows.append(("six, five kinds practised", [x - y for x, y in zip(left.values(), lines("six kinds", plain).values())], SOFT))
        labels(svg, 16, top, [(name, "") for name, _, _ in rows], 30)
        strip(svg, 230, top, 640, f"{MODEL[model]}: score with practice minus score without", [(values, c) for _, values, c in rows], -1, 1, [-1, -.5, 0, .5, 1], percent, step=30)
        top += 30 * len(rows) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval. Points of right minus reversed pairs.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top)}"')
    svg.save(folder / "gap.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "other_models.json")):
        raise SystemExit("other_models.json is missing")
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
