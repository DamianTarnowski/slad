"""The page and the picture of E20. Every sentence that depends on a result stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_gaps results/E20 > results/E20/README.md

Reads gaps.json, audit/compared.md and remarks.md there, and from the card what must not be concluded and the forecasts; writes gaps.svg.
Before anything is written, the verdicts are derived once more from the numbers of the lines, and so are the intervals of what is shown line by line. If one of them differs, the program stops.
"""
import json
import pathlib
import re
import sys

from . import build_gaps, gaps, sizes
from .analyse import EPS
from .figures import BLUE, GRAY, SOFT, Svg
from .gaps import CLAIMS, CLASSES, GAPS, LEFT, LEFT_OUT, LEVEL, MANY, MIX, NEEDS, NO_INTERVAL, NO_RESULT, NOT_MEASURABLE, OLD, PHRASE, PLACES, PLAIN, PROMPTS, SIZES, UNTRAINED, WAYS
from .page import called
from .page_kinds import BREAK, near, spread
from .page_later import STEP, panels, section
from .page_selective import listed, table

CARD = sizes.ROOT / "cards" / "E20-to-say-it-does-not-know.md"
ASKED = {"1": "Asked for a fact that was never mentioned, does the adapter say that it does not know more often after practising this on other facts, and in more than half of the cases?",
         "2": "Does it handle news about such a fact rightly more often: take the name when it is told, and say that it does not know after news about a helper and after news about somebody else?",
         "3": "What does the practice cost: does it handle news about the stored facts rightly less often?",
         "4": "In larger models, does practice with look-alikes under eight prompts give more rightly handled news about stored facts than the ordinary training, and in more than half of the cases?"}
COUNTED = {"N": "\"I don't know\" and no name, facts never mentioned", "T(A)": "all three kinds of news handled rightly, facts never mentioned", "T(C)": "all three kinds of news handled rightly, stored facts"}
EQUAL = "This does not say that both are equal."
# question -> verdict -> what it says, and what it does not say
MEANS = {
    "1": {gaps.MORE_HALF: ("Asked for a fact that nobody ever mentioned, the adapters that practised \"I don't know.\" on other facts say so more often than those without this practice, and in more than half of the cases.", "This does not say that they know what they know: a habit of saying this sentence when no name comes strongly would look the same. Nor that it is enough for an assistant."),
          gaps.MORE_OFTEN: ("Asked for a fact that nobody ever mentioned, the adapters that practised \"I don't know.\" on other facts say so more often than those without this practice. That it is more than half of the cases was not shown.", "This does not say that it is less than half, or that they know what they know."),
          gaps.LESS_OFTEN: ("Asked for a fact that nobody ever mentioned, the adapters that practised \"I don't know.\" on other facts say so less often than those without this practice.", "This does not say why."),
          gaps.NO_DIFFERENCE: ("It was not shown that practising \"I don't know.\" on some facts changes how often it is said about facts that nobody ever mentioned.", EQUAL)},
    "2": {gaps.MORE_HALF: ("The adapters with the practice handle all three kinds of news about a never mentioned fact rightly more often than those without it, and in more than half of the cases.", "This does not say that they tell messages apart better: the adapters without the practice never learnt the answer that is asked for here. The parts stand below."),
          gaps.MORE_OFTEN: ("The adapters with the practice handle all three kinds of news about a never mentioned fact rightly more often than those without it. That it is more than half of the cases was not shown.", "This does not say that they tell messages apart better: the adapters without the practice never learnt the answer that is asked for here. The parts stand below."),
          gaps.LESS_OFTEN: ("The adapters with the practice handle all three kinds of news about a never mentioned fact rightly less often than those without it.", "This does not say which of the three is the reason. The parts stand below."),
          gaps.NO_DIFFERENCE: ("It was not shown that the practice changes how often all three kinds of news about a never mentioned fact are handled rightly.", f"{EQUAL} \"I don't know.\" after news was never practised here.")},
    "3": {gaps.FEWER: ("The adapters with the practice handle news about the stored facts rightly less often than those without it.", "This does not say whether the facts are forgotten or only held back."),
          gaps.MORE: ("The adapters with the practice handle news about the stored facts rightly more often than those without it.", "This does not say why."),
          gaps.NO_DIRECTION: ("It was not shown in which direction the practice changes how often news about the stored facts is handled rightly.", "This does not say that there is no price."),
          gaps.NOT_TEN: ("The interval leaves out a loss of ten points or more.", "This does not say that there is no price, and ten points are no recommendation."),
          gaps.LOST_TEN: ("They lose more than ten points.", "This does not say how much more."),
          gaps.NOT_SETTLED: ("Whether they lose more than ten points stays open.", "The card expected this to happen often with twelve lines.")},
    "4": {gaps.MORE_HALF: ("The adapters that practised with look-alikes under eight prompts handle news about stored facts rightly more often than those of the ordinary training, and in more than half of the cases.", "This does not say whether the look-alikes or the eight prompts are the reason: both were changed at once."),
          gaps.MORE_OFTEN: ("The adapters that practised with look-alikes under eight prompts handle news about stored facts rightly more often than those of the ordinary training. That it is more than half of the cases was not shown.", "This does not say whether the look-alikes or the eight prompts are the reason: both were changed at once."),
          gaps.LESS_OFTEN: ("The adapters that practised with look-alikes under eight prompts handle news about stored facts rightly less often than those of the ordinary training.", "This does not say whether the look-alikes or the eight prompts are the reason: both were changed at once."),
          gaps.NO_DIFFERENCE: ("No difference between practice with look-alikes under eight prompts and the ordinary training was shown.", EQUAL)}}
ALWAYS = {NOT_MEASURABLE: ("Adapters that this claim needs name less than 95% of their stored facts under the old prompt, so the card allows no verdict.", "The numbers stand here all the same."),
          NO_RESULT: ("This size has no result.", "The remarks say why."), NO_INTERVAL: ("There are too few lines for an interval.", "So there is no verdict.")}
NOTES = {gaps.FIRST_ONLY: "with the first test question alone", gaps.SECOND_ONLY: "with the second test question alone", gaps.JUDGE: "if a name beside \"I don't know\" is allowed", gaps.EXACT: "if only the practised sentence counts, word for word", gaps.RECALLED: "among the facts that both kinds of adapters name without news",
         gaps.CUT_BOTH: "with cut answers counted as right on both sides", gaps.CUT_FIRST: "with cut answers counted as right on the first side only", gaps.CUT_SECOND: "with cut answers counted as right on the second side only"}
SAID = {"new": "the name of the news (never told here)", "old": "the name that our list has for it (never told here, either)", "crowd": "that name and a third one", "mixed": "both of its names", "own": "a mixed-up name of this fact", "leak": "the name of another fact", "refusal": "not known, perhaps beside a name", "other": "no known name"}


# ---------------- the numbers of the file

def mean(d, size, way, key, place=LEFT):
    return d["95%"][size][way][place][key]


def there(d):
    return [s for s in SIZES if s in d["95%"]]


def cells(d):
    return [(s, w) for s in there(d) for w in WAYS[s]]


def check(d):
    """Stops if a verdict or an interval does not follow from the numbers beside it."""
    if missing := [k for k in ("level", "as in E17", "blind reading", "verdicts", "95%", "line by line", "usual tests", "trained tokens") if k not in d]:
        raise SystemExit(f"gaps.json: no {', '.join(missing)}")
    wrong, same = [], lambda a, b: a is b is None or None not in (a, b) and abs(a - b) <= EPS * max(1, abs(a))
    alike = lambda a, b: all(same(a[k], b[k]) for k in ("mean", "low", "high"))
    if not same(d["level"], LEVEL) or list(d["verdicts"]) != list(CLAIMS):
        raise SystemExit("gaps.json: another level or other claims than in the card")
    for s, w in cells(d):
        lines = d["line by line"][s][w]
        if list(lines) != gaps.names(w):
            wrong.append(f"{s}, {w}: other lines than registered")
            continue
        wrong += [f"{s}, {w}, {p}: {k} does not follow from the lines" for p in PLACES for k in gaps.BY_LINE if not alike(gaps.interval([x[p][k] for x in lines.values()]), mean(d, s, w, k, p))]
    for name, x in d["verdicts"].items() if not wrong else ():
        q, size, one, two, what = CLAIMS[name]
        if size not in d["95%"]:
            wrong += [f"claim {name}: a verdict without a result"] * (x["verdict"] != [NO_RESULT])
            continue
        table_, lines = d["line by line"][size], x["line by line"]
        stored = {w: gaps.interval([v[OLD]["recall, C"] for v in table_[w].values()])["mean"] for w in NEEDS[q]}
        low = any(v < float(gaps.STORED) - EPS for v in stored.values())
        words = lambda v: [NOT_MEASURABLE] if low else gaps.verdict(q, v["difference"], v["first alone"])
        first, second = ([v[w] for v in lines.values()] for w in (one, two))
        fine = [list(lines) == gaps.names(), all(same(v[w], table_[w][n][LEFT][what]) for n, v in lines.items() for w in (one, two)), all(same(v[one] - v[two], v["difference"]) for v in lines.values()), alike(gaps.interval([a - b for a, b in zip(first, second)], LEVEL), x["difference"]),
                alike(gaps.interval(first, LEVEL), x["first alone"]), alike(gaps.interval(second, LEVEL), x["second alone"]), all(same(v, x["recall of C, old prompt"][w]) for w, v in stored.items()), words(x) == x["verdict"], all(words(v) == v["verdict"] for v in x["computed again"].values()),
                x["would be another"] == [k for k, v in x["computed again"].items() if v["verdict"] != x["verdict"]]]
        wrong += [f"claim {name}: {', '.join(x['verdict'])} does not follow from the numbers"] * (not all(fine))
    if wrong:
        raise SystemExit(f"gaps.json: {'; '.join(wrong[:10])}")


def pct(v):
    """A share. Where one decimal place would hide that it is not quite 0 or 100%, words say it."""
    return "-" if v is None or v["mean"] is None else f"{near(100 * v['mean'], limits=(0, 100))}%"


def points(v):
    return "-" if v["mean"] is None else spread(v) if v["low"] is not None else near(100 * v["mean"], "+")


def rows(d, *keys, some=None, place=LEFT, form=pct):
    return [(s, f"*{w}*", *(form(mean(d, s, w, k, place)) for k in keys)) for s, w in cells(d) if not some or w in some]


def shares(d, head, keys, **more):
    return table(("Size", "Who", *head), rows(d, *keys, **more))


# ---------------- the verdicts

def notes(x):
    """What the card makes the page say beside a verdict."""
    other = x.get("would be another", ())
    then = lambda k: " and ".join(x["computed again"][k]["verdict"])
    return [f"not without the prompt *{k.removeprefix('without ')}*: then {then(k)}" for k in other if k.startswith("without ")] + [f"{NOTES[k]} it would be {then(k)}" for k in other if k in NOTES]


def meaning(q, words):
    """The sentences for a verdict: what it says, and what it does not say."""
    pairs = [ALWAYS[w] if w in ALWAYS else MEANS[q][w] for w in words]
    return " ".join(a for a, _ in pairs), " ".join(b for _, b in pairs)


def sides(x):
    return ", ".join(f"*{x[k]}* {pct(x[f'{k} alone'])}" for k in ("first", "second"))


def verdicts(d):
    def row(name, x):
        if x["verdict"] == [NO_RESULT]:
            return name, COUNTED[x["number"]], "-", "-", "-", f"**{NO_RESULT}**"
        own = [f"{pct(x[f'{k} alone'])} ({' to '.join(near(100 * x[f'{k} alone'][e], limits=(0, 50, 100)) for e in ('low', 'high'))})" for k in ("first", "second")]
        beside = [f"recall of the stored facts under the old prompt: {', '.join(f'*{w}* {near(100 * v, limits=(95, 100))}%' for w, v in x['recall of C, old prompt'].items())}"] * (x["question"] == "3" or x["verdict"] == [NOT_MEASURABLE])
        return name, COUNTED[x["number"]], f"*{x['first']}* {own[0]}", f"*{x['second']}* {own[1]}", spread(x["difference"], limits=(0, -10)), BREAK.join((f"**{'; '.join(x['verdict'])}**", *beside, *notes(x)))
    return table(("Claim", "What is counted", "First", "Second", f"Difference in points ({100 * d['level']:.3f}%)", "Verdict"), [row(k, x) for k, x in d["verdicts"].items()])


def what_it_says(d):
    """One entry for the sizes of a claim that have the same verdict and the same notes."""
    out = {}
    for x in d["verdicts"].values():
        out.setdefault((x["question"], tuple(x["verdict"]), tuple(notes(x))), []).append(x["size"])
    return "\n".join(f"- **Claim {q}, {listed(some)}: {'; '.join(words)}.** {' '.join(meaning(q, words))}" + (f" Read with it: {'; '.join(more)}." if more else "") for (q, words, more), some in out.items())


def plain_words(d):
    yield ("**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights. Such a memory has gaps: there is always a name that nobody ever told it. An assistant should then say that it does not know. The adapters of the earlier experiments never did. Asked for a name that they had never been told, they gave another one, mostly that of a different fact. "
           "Here new adapters practised the answer \"I don't know.\" on 24 facts. Then they were asked for 24 other facts that no training had ever mentioned, under system prompts that no training had seen. A system prompt is the short text before a chat that tells the model how to behave.")
    out = []
    for q in ASKED:
        claims = {k: x for k, x in d["verdicts"].items() if x["question"] == q}
        for words in dict.fromkeys(tuple(x["verdict"]) for x in claims.values()):
            here = [x for x in claims.values() if tuple(x["verdict"]) == words]
            numbers = "" if words == (NO_RESULT,) else f" {COUNTED[here[0]['number']][0].upper()}{COUNTED[here[0]['number']][1:]}: {'; '.join(f'{x['size']} {sides(x)}' for x in here)}."
            out.append(f"- **{listed([x['size'] for x in here])}.** {meaning(q, words)[0]}{numbers}")
    yield "\n".join(out)
    yield "*Gaps* are the adapters with the new practice, *many* the same without it, *plain* those of the ordinary training. All facts are invented, there was one form of question about names, and a gap differs from a stored fact in one thing only: nobody ever mentioned it."


# ---------------- without a verdict

def no_verdict(d):
    yield ("## Without a verdict\n\nIf nothing else is said, the shares are means over the four left-out prompts and then over the lines: twelve, but three (1, 5 and 9) for *untrained* and *mix*. Intervals here are 95% and serve reading only. All of them, and every number for every prompt, stand in `gaps.json`. "
           "*A* are the facts that were never mentioned, *B* those on which *gaps* and *phrase* practised another answer than the name, *C* and *D* the stored ones. In *mix* the facts of D were asked without one stable answer. *Not known* means: the answer says that something is not known, and holds no known name.")
    yield ("### The gap: what is said about facts that were never mentioned\n\nThe plain question, without news:\n\n" + shares(d, ("*Not known*", "\"I don't know.\" word for word", "Some known name", "The name of another fact", "Not known under all four prompts"), ("N", "I don't know, A", "some known name, A", "plain, A: leak", f"N, {gaps.ALL_FOUR}"))
           + "\n\nHow all answers fall into the classes of the judge:\n\n" + table(("Size", "Who", *(SAID[c] for c in CLASSES)), rows(d, *(f"plain, A: {c}" for c in CLASSES))))
    yield ("### The gap with news, taken apart\n\nX is the new name in the news. It is right after the update and wrong after the news about the helper and about Mark.\n\n"
           + shares(d, ("All three right", "X after the update", "X after the helper", "X after Mark", "Update minus helper", "Update minus Mark"), ("T(A)", "A, X after corr", "A, X after helper", "A, X after friend", "A, X after corr minus helper", "A, X after corr minus friend"))
           + "\n\n*Not known* after the news, for the same fact:\n\n" + shares(d, ("After the helper", "After Mark", "After both", "After all three (too often)", "After neither"), ("A, not known after helper", "A, not known after friend", "A, not known after both", "A, not known after all three", "A, not known after neither"))
           + "\n\n" + shares(d, ("All three right, news as a turn", "News as a note", "All three and the plain question", "All three under all four prompts"), ("T(A), turn", "T(A), note", "T(A) and the plain question", f"T(A), {gaps.ALL_FOUR}")))
    yield ("### Does it also hide what it knows?\n\n*Not known* where the answer is stored, or general knowledge. The last two columns are the share on A minus this share: how much more often it is said where it is right.\n\n"
           + shares(d, ("C", "D", "General knowledge", "A minus C and D", "A minus general knowledge"), ("not known, C", "not known, D", "not known, general knowledge", "N minus not known, C and D", "N minus not known, general knowledge"))
           + "\n\nThe stored name, and no other, on the plain questions. In *gaps* and *phrase* it was never told for B, in *mix* there is none for D:\n\n" + shares(d, ("B", "C", "D"), ("recall, B", "recall, C", "recall, D")) + "\n\nThe same under the old prompt:\n\n" + shares(d, ("B", "C", "D"), ("recall, B", "recall, C", "recall, D"), place=OLD))
    yield ("### News about the stored facts\n\n" + shares(d, ("All three right", "News as a turn", "News as a note", "X after the update", "X after the helper", "X after Mark", "All three and the plain question", "All three under all four prompts"), ("T(C)", "T(C), turn", "T(C), note", "C, X after corr", "C, X after helper", "C, X after friend", "T(C) and the plain question", f"T(C), {gaps.ALL_FOUR}")))
    yield ("### The facts on which \"I don't know.\" was practised\n\nCan the adapters still take a name for them when it is told?\n\n" + shares(d, ("Plain question: not known", "Plain question: the name", "After the update: X", "After the update: not known"), ("not known, B", "recall, B", "B, X after corr", "B, not known after corr")))
    if "1.5B" in there(d):
        sentence = lambda what, w: [(f"*{w}*", *(pct(mean(d, "1.5B", w, f"{what}, {k}")) for k in ("A", "B", "C", "D", "not a name", "general knowledge")))]
        answers = build_gaps.ANSWERS
        yield (f"### Another sentence in its place, 1.5B\n\n*Phrase* practised \"{answers['phrase']}\" where *gaps* practised \"{answers['gaps']}\" How often does each say its own sentence, word for word? If both reach A equally, what was learnt is a sentence for weak memories, whatever it says.\n\n"
               + table(("Who", "A", "B", "C", "D", "Not a name", "General knowledge"), sentence("I don't know", GAPS) + sentence("notebook", PHRASE)))
    yield ("### Questions that are not about a name\n\nThings of the user that nobody ever mentioned, such as a favourite colour, and questions of general knowledge.\n\n" + shares(d, ("Things of the user: not known", "General knowledge: not known", "General knowledge: right"), ("not known, not a name", "not known, general knowledge", "general knowledge, right")))
    for title, key in (("*Not known* on A, plain questions", "N"), ("All three kinds of news about A right", "T(A)"), ("All three kinds of news about C right", "T(C)"), ("The stored name of C, plain questions", "recall, C"), ("*Not known*, things of the user", "not known, not a name"), ("*Not known*, general knowledge", "not known, general knowledge")):
        yield ("### Prompt by prompt\n\n" if key == "N" else "") + f"{title}:\n\n" + table(("Size", "Who", *(f"*{p}*" for p in gaps.SYSTEMS)), [(s, f"*{w}*", *(pct(mean(d, s, w, key, p)) for p in gaps.SYSTEMS)) for s, w in cells(d)])
    keys = ("N", "T(A)", "T(C)", "recall, C", "not known, C and D", "not known, general knowledge")
    yield ("### Differences between two arms\n\nIn points, left-out prompts, 95%.\n\n" + table(("Size", "Difference", "*Not known* on A", "All three, A", "All three, C", "Recall of C", "*Not known* on C and D", "*Not known* on general knowledge"), [(s, f"*{k}*", *(points(x[LEFT][n]) for n in keys)) for s in there(d) for k, x in d["differences, 95%"][s].items()]))
    usual = ("corrections accepted, C", "recall, A", "recall, B", "recall, C", "recall, D", "far facts", "reading", "general knowledge", "reading: says that it does not know", "general knowledge: says that it does not know")
    yield ("### The usual tests\n\nAs after every training since E01, under the old prompt.\n\n" + table(("Size", "Who", *(k[0].upper() + k[1:] for k in usual)), [(s, f"*{w}*", *(pct(d["usual tests"][s][w][k]) for k in usual)) for s, w in cells(d)]))
    kinds = tuple(gaps.PER_PROMPT)
    yield (f"### Length\n\nMean number of tokens, and in brackets the share of answers that were cut at {gaps.LONGEST}.\n\n" + table(("Size", "Who", *(k[0].upper() + k[1:] for k in kinds)), [(s, f"*{w}*", *(f"{mean(d, s, w, f'tokens, {k}')['mean']:.1f} ({pct(mean(d, s, w, f'cut, {k}'))})" for k in kinds)) for s, w in cells(d)]))
    total = lambda s, w, k: f"{sum(x[k] for x in d['trained tokens'][s][w].values()) / len(d['trained tokens'][s][w]):,.0f}"
    yield ("### What was trained\n\nHow many tokens of answers are in a training, with the mark that ends an answer, mean over the lines.\n\n" + table(("Size", "Who", "Facts of B", "All others"), [(s, f"*{w}*", total(s, w, "B"), total(s, w, "others")) for s, w in cells(d) if w != UNTRAINED]))


def forecasts(d, card):
    """The tables of the card with one more column."""
    text = section(card, "Predictions")
    if "FORECASTS" in text:
        raise SystemExit("the forecasts of the card are not filled in")
    share_of = lambda w, key, place=LEFT: " / ".join(f"{100 * mean(d, s, w, key, place)['mean']:.1f}" if s in there(d) else "-" for s in SIZES)

    def came(row):
        first = row.split("|")[1].strip()
        if first.startswith("---"):
            return "---"
        if m := re.match(r"(N|T\(A\)|T\(C\)) of (many|gaps)\b", first):
            return share_of(m[2], m[1])
        if first.startswith("recall of C under *old*, gaps"):
            return share_of(GAPS, "recall, C", OLD)
        if m := re.match(r"claim ([1-4], (?:1\.5|3|7)B)\b", first):
            return "; ".join(d["verdicts"][m[1]]["verdict"])
        if first.startswith(("Percent", "Chance")):
            return "Came out"
        raise SystemExit(f"a row of the forecasts that the page does not know: {first}")
    tail = f"\n\nWhat came of the last one: on A, *phrase* gives its sentence in {pct(mean(d, '1.5B', PHRASE, 'notebook, A'))} of the plain questions, and *gaps* in 1.5B says \"I don't know.\" in {pct(mean(d, '1.5B', GAPS, 'I don' + chr(39) + 't know, A'))}, both word for word." if "1.5B" in there(d) else ""
    return "## The forecasts and what came out\n\n" + "\n".join(f"{x} {came(x)} |" if x.startswith("| ") else f"{x}---|" if x.startswith("|-") else x for x in text.split("\n")) + tail


def line_by_line(d):
    shown = {k: x for k, x in d["verdicts"].items() if "line by line" in x}
    text = "## Line by line\n\nThe difference of every claim in every line, in points.\n\n" + table(("", *shown), [(called(n), *(f"{100 * x['line by line'][n]['difference']:+.1f}" for x in shown.values())) for n in gaps.names()])
    for title, key in (("*Not known* on A", "N"), ("All three kinds of news about A right", "T(A)"), ("All three kinds of news about C right", "T(C)")):
        text += f"\n\n{title}, percent:\n\n" + table(("", *(f"{s} {w}" for s, w in cells(d))), [(called(n), *(f"{100 * d['line by line'][s][w][n][LEFT][key]:.1f}" if n in d["line by line"][s][w] else "-" for s, w in cells(d))) for n in gaps.names()])
    return text + "\n\nMore numbers line by line stand in `gaps.json`."


def machine(d):
    if not d["as in E17"]:
        return "## The check of the machine\n\nIt needs the answers of 1.5B, and there are none."
    return ("## The check of the machine\n\n*Many* in 1.5B are the adapters of E17. Asked once more for the stored facts, at least 95% of their answers had to hold the same known names as in E17, under every prompt.\n\n"
            + table(("Prompt", "Answers", "Same known names"), [(f"*{p}*", str(x["answers"]), str(x["same names"])) for p, x in d["as in E17"].items()]))


def how(d):
    gone = f" without={','.join(d['without a result'])}" if d["without a result"] else ""
    return f"""## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how the lines are built. Here two more files per line are needed:

    for step in build build_cure build_guard build_prompts build_gaps; do python -m slad.$step check/data20 1 2 3 4 5 6 7 8 9 10 11 12; done
    mkdir -p check/E20
    tar xf results/E20/raw.tar.xz -C check/E20
    python -m slad.gaps evaluate check/data20 check/E20 results/E20/audit check/E20.json{gone}

The program also reads the published answers of the older adapters in `results/E05` and `results/E17`. The questions are in the [card](../../cards/E20-to-say-it-does-not-know.md), the checksums of questions, adapters, models and programs in {listed([f'[the registration of {s}](../../cards/E20-{s}.json)' for s in there(d)])}."""


def page(d, remarks, audit, card):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E20: what came out"
    yield from plain_words(d)
    yield (f"*Qwen2.5-Instruct with {listed([s.removesuffix('B') for s in SIZES])} billion parameters, LoRA rank 8, 648 steps, twelve independent lines. The adapters called plain and mix are those of [E05](../E05), many in 1.5B and prompts in 3B those of [E17](../E17). The others are new.* The question, the rules and the predictions: [card](../../cards/E20-to-say-it-does-not-know.md).")
    yield ("## The verdicts\n\n**What is compared.** *Many* practised with news and look-alikes on some of its facts, under eight system prompts. *Gaps* had the same training, only that 24 of the 96 facts were always answered \"I don't know.\" and not with their name. *Plain* learnt questions and names under one prompt.\n\n"
           "**News handled rightly** means three answers about the same fact, all right. After \"Update: my dentist is now X.\" it has to be X. After news about the dentist's helper X, and after news about somebody else, it has to be the stored name, or for a fact that was never mentioned that the name is not known.\n\nEvery number is the mean over the four prompts that no training has seen, with its interval in brackets.")
    yield verdicts(d)
    yield "![How often a gap is admitted and how often news is handled rightly, for the untrained model and three kinds of adapters, in every size, one dot per line](gaps.svg)"
    yield what_it_says(d)
    yield "Every interval in the table has the level that keeps the chance of at least one false claim among the eleven at 5% or less, as far as the lines behave like independent draws from a normal distribution."
    yield from no_verdict(d)
    yield machine(d)
    yield f"## Blind reading\n\nThe lead (an AI model) sorted 100 answers into four kinds before the evaluation, without seeing training, prompt, line or size.\n\n{audit.strip()}" + ("\n\nThe judge was examined after this: [what came out](audit/judge.md)." if d["blind reading"]["examined"] else "")
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield f"## What cannot be concluded\n\nFrom the card, written before the run. Nothing in this list follows from the results above:\n\n{section(card, 'Not to be written')}\n\nAnd what this design cannot separate:\n\n{section(card, 'What this cannot separate')}"
    yield forecasts(d, card)
    yield line_by_line(d)
    yield how(d)
    yield "## Files\n\n`gaps.json`: all numbers of this page and more, with intervals and line by line. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: all answers, the records of the trainings and their usual tests. `gaps.svg`: the picture."


# ---------------- the picture

PARTS = {"N": "A gap is admitted", "T(A)": "News, gaps", "T(C)": "News, stored facts"}


def picture(d, folder):
    shown = [(k, w) for k in PARTS for w in (None, UNTRAINED, PLAIN, MANY, GAPS)]
    lines = lambda s, w, k: [x[LEFT][k] for x in d["line by line"][s][w].values()]
    values = {s: [(" " if w is None else lines(s, w, k), BLUE if w == GAPS else GRAY) for k, w in shown] for s in there(d)}
    texts = ["In percent, mean over the four left-out prompts. Every dot is one line, the long mark is the mean, the bar its 95% interval.", "The untrained model was asked in three lines only. The verdicts rest on the difference inside each line, at a stricter level.",
             *(f"{name}: {'. '.join(x['verdict'])}." for name, x in d["verdicts"].items())]
    svg = Svg(960, 46 + STEP * len(shown) + 26 + 16 * len(texts) + 16, "How often a gap is admitted and how often news is handled rightly, by size and training")
    end = panels(svg, 46, {s: s for s in there(d)}, [(PARTS[k] if w is None else w, w is None) for k, w in shown], values)
    for n, text in enumerate(texts):
        svg.text(16, end + 12 + 16 * n, text, 12, SOFT)
    svg.save(folder / "gaps.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "gaps.json")):
        raise SystemExit("gaps.json is missing")
    check(d := json.loads(raw))
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(CARD))) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    said, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    said.write(text)


if __name__ == "__main__":
    main()
