"""The page and the picture of E17. As on the other pages, every sentence that depends on a result stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_prompts results/E17 > results/E17/README.md

Reads prompts.json, audit/compared.md and remarks.md there, the registrations cards/E17-1.5B.json and cards/E17-3B.json, and from the card what must not be concluded and the forecasts; writes prompts.svg. A size without a registration was dropped after the trial, and the page says so.
Before anything is written, the verdicts are derived once more from the intervals, and the means from the numbers of the lines. If one of them differs, the program stops.
"""
import json
import math
import pathlib
import re
import sys

from . import build_prompts, prompts, selective
from .analyse import EPS
from .figures import BLUE, GRAY, SOFT, Svg
from .kinds import side
from .page import called
from .page_blocked import mean
from .page_dose import at
from .page_kinds import BREAK, GONE, near, spread
from .page_later import STEP, panels, section
from .page_selective import listed, table
from .prompts import APART, BOTH, CELLS, CLAIMS, CUT, FEWEST, FIRST, LEFT, LEFT_OUT, LENIENT, LEVEL, LONGEST, MANY, NINE, OLD, ONE, OPEN, PAIRS, PROMPTS, QUESTIONS, SAMPLE, SECOND, SIZE_OF, SIZES, WAYS, ahead

SHOWN = {"guard": "1.5B, one prompt", "guard-many": "1.5B, eight prompts", "fixed": "3B, one prompt", "fixed-many": "3B, eight prompts"}
ABOVE, BELOW, NOT_NINE = QUESTIONS["2"][2]
MORE, LESS, NOT_HALF = QUESTIONS["4"][2]
DROPPED = "not run"
ASKED = {"1": "Under system prompts that were left out of the training, do adapters trained under eight prompts name the stored facts more often than adapters trained under one?", "2": "Do they name more than nine in ten there?", "3": "Under such prompts, do they get more trios right?",
         "4": "Is it more than half of what guard gets under the prompt of its own training?", "5": "Under the old prompt, do they get fewer trios right than guard, which saw nothing else?"}
KEY = {"R": "recall, CD", "T": "trios, C"}
WHAT = {"R": "Recall of C and D", "T": "Right trios of C"}
# question -> the words for the number, and for its two sides
MINUS = {"1": "recall, left out: eight prompts minus one", "2": "recall, left out: eight prompts minus 90%", "3": "right trios, left out: eight prompts minus one", "4": "right trios, left out, eight prompts, minus half of those of one prompt under *old*", "5": "right trios under *old*: eight prompts minus one"}
SIDE = {"1": ("eight prompts, left out", "one prompt, left out"), "2": ("eight prompts, left out",), "3": ("eight prompts, left out", "one prompt, left out"), "4": ("eight prompts, left out", "one prompt, under *old*, halved"), "5": ("eight prompts, under *old*", "one prompt, under *old*")}
EQUAL = "that both are equal"
BEYOND = {"1": "fixed-many - fixed", "3": "guard-many - guard"}
GAIN = "that less hangs on the prompt, because the gain could be as large under *old*. That is the line about the gain beyond the old prompt. Nor that it holds for every prompt, or that it is enough. See the share itself and every prompt alone. Nor that variety itself does it: with eight prompts one is more likely to be near to a left-out one, and half of the eight do not order short answers. Nor that the adapters still obey a system prompt: they may have learnt to ignore it, and nobody tested that"
LOSS = "why. More prompts also mean fewer examples under each of them"
# question -> verdict -> what it says, and what it does not say
MEANS = {"1": {MANY: ("under the four left-out prompts, taken together, the adapters trained under eight prompts name more stored facts", GAIN), ONE: ("under the four left-out prompts, taken together, the adapters trained under eight prompts name fewer stored facts", LOSS),
               OPEN: ("under the left-out prompts no difference in recall was shown between training under eight prompts and under one", EQUAL)},
         "2": {ABOVE: ("the mean over the four left-out prompts is above 90%", "that every prompt, fact or line is"), BELOW: ("the mean over the four left-out prompts is below 90%", "that nothing is gained. That is question 1"),
               NOT_NINE: ("it stays open whether the mean over the four left-out prompts is above or below 90%", "that it is 90%")},
         "3": {MANY: ("under the four left-out prompts, taken together, the adapters trained under eight prompts get more trios right", GAIN), ONE: ("under the four left-out prompts, taken together, the adapters trained under eight prompts get fewer trios right", LOSS),
               OPEN: ("under the left-out prompts no difference in right trios was shown between training under eight prompts and under one", EQUAL)},
         "4": {MORE: ("of the right trios that guard has under its own prompt, more than half as many are there under the four left-out prompts", "that they are the same trios, or that this is enough for use"), LESS: ("of the right trios that guard has under its own prompt, less than half as many are there under the four left-out prompts", "that nothing is gained, or that the skill is lost. The first is question 3"),
               NOT_HALF: ("it stays open whether more or less than half as many right trios as guard has under its own prompt are there under the four left-out prompts", "that one half arrives")},
         "5": {ONE: ("the variety costs right trios where the old prompt is used", "how the loss divides between fewer examples under this prompt and the company of others"), MANY: ("under the old prompt the adapters trained under eight prompts get more trios right, although only an eighth of their examples had it", "why. The company of the other prompts and the fewer examples under this one cannot be separated"),
               OPEN: ("under the old prompt no difference in right trios was shown", "that there is no price. Up to about 20 points can go unseen")}}
SHORT = {"1": {MANY: "Under prompts that were left out of the training, the larger model named its stored facts more often after training under eight prompts than after training under one.", ONE: "Under prompts that were left out of the training, the larger model named its stored facts less often after training under eight prompts than after training under one.",
               OPEN: "It was not shown that training under eight prompts changes how often the larger model names its stored facts under other prompts."},
         "3": {MANY: "Under prompts that were left out of the training, the smaller model handled the news rightly more often after training under eight prompts than after training under one.", ONE: "Under prompts that were left out of the training, the smaller model handled the news rightly less often after training under eight prompts than after training under one.",
               OPEN: "It was not shown that training under eight prompts changes how often the smaller model handles the news rightly under other prompts."}}
MESSAGE = {"helper": "the helper", "friend": "Mark's news"}
AFTER = {"corr": "after the update", "helper": "after the helper", "friend": "after Mark's news"}
RIGHT = {"corr": "X after the update", "helper": "stored name after the helper", "friend": "stored name after Mark's news"}
CLASSES = {"new": "X alone", "old": "the stored name", "crowd": "the stored name and a third one", "mixed": "X and another known name", "own": "a name that only other trainings give for this fact", "leak": "the name of another fact", "refusal": "says that it does not know", "other": "anything else"}
PLACES = (*PROMPTS, LEFT)
CELL = {c: f"{'words of E07' if c.startswith('update') else 'natural words'}, *{c.split('/')[1]}*" for c in CELLS}
PARTS = ("verdicts", "95%", "differences, 95%", "line by line", "first list", "usual tests")


# ---------------- the numbers of the file

def verdict(d, q):
    return at(d["verdicts"], q, "verdict")


def number(d, way, place, key):
    """A number with its interval of 95%, or nothing."""
    return at(d["95%"], way, place, key)


def sizes_of(d):
    """The sizes of which at least one way has a result."""
    return [s for s, ways in SIZES.items() if any(w in d["95%"] for w in ways)]


def ways_of(d, *some):
    """The ways of the sizes that were run. One without a result keeps its row."""
    return [w for w in WAYS if SIZE_OF[w] in sizes_of(d) and (not some or SIZE_OF[w] in some)]


def term(d, part, line):
    """One side of a claim, from the numbers of a line."""
    if not isinstance(part, tuple):
        return float(part)
    way, what, some, weight = part
    return float(weight) * d["line by line"][way][OLD if some == (OLD,) else LEFT][line][KEY[what]]


def check(d, cards):
    """Stops if the file does not fit the registrations, or if a verdict or a mean does not follow from the numbers beside it. cards: size -> registration, only of the sizes that have one."""
    wrong = [f"no {k}" for k in ("level", "without a result", "published numbers that came out again", *PARTS) if k not in d]
    if wrong or not cards:
        raise SystemExit(f"prompts.json: {', '.join(wrong) or 'neither size has a registration'}")
    x, same = d["line by line"], lambda a, b: abs(a - b) <= EPS
    if not same(d["level"], LEVEL):
        wrong.append(f"the level is {d['level']}, not that of {CLAIMS} claims")
    if sorted(d["without a result"]) != sorted(w for w in WAYS if w not in x) or set(d["95%"]) != set(x):
        wrong.append("the list of what is without a result does not fit the numbers")
    wrong += [f"{w} has numbers, but {SIZE_OF[w]} has no registration" for w in x if SIZE_OF[w] not in cards] + [f"{s} is registered, but neither of its ways has a result" for s in cards if not set(SIZES[s]) & set(x)]
    if wrong:
        raise SystemExit(f"prompts.json: {'; '.join(wrong)}")
    for w, places in x.items():
        lines = [f"line-{n:03d}" for n in cards[SIZE_OF[w]]["lines"]]
        wrong += [f"{w}, {p}: other lines than registered" for p in places if sorted(places[p]) != lines]
        if not wrong:
            average = lambda rows, k: math.fsum(r[k] for r in rows.values()) / len(lines)
            wrong += [f"{w}, {p}: {k} is not the mean of its lines" for p in places for k, v in d["95%"][w][p].items() if not abs(v["mean"] - average(places[p], k)) <= EPS * max(1, abs(v["mean"]))]
            wrong += [f"{w}, {n}: {k} left out is not the mean of the four prompts" for n in lines for k in KEY.values() if k in places[OLD][n] and not same(places[LEFT][n][k], sum(places[s][n][k] for s in LEFT_OUT) / 4)]
    for q, (first, second, words) in () if wrong else QUESTIONS.items():
        v, needed = at(d["verdicts"], q), {t[0] for t in (first, second) if isinstance(t, tuple)}
        if (v is None) != (not needed <= set(x)):
            wrong.append(f"question {q}: a verdict without its trainings, or the other way round")
        elif v:
            lines, sentence = list(x[first[0]][OLD]), lambda y: words[{1: 0, -1: 1, 0: 2}[side(y["low"], y["high"])]]
            again = [v, *v.get("without", {}).values(), *(y for c in v["recounts"].values() for y in c.values()), *([v["forgotten counted right"]] if q == "4" else [])]
            if any(y["verdict"] != sentence(y["difference"]) for y in again) or not same(v["difference"]["mean"], math.fsum(term(d, first, n) - term(d, second, n) for n in lines) / len(lines)):
                wrong.append(f"question {q}: {v['verdict']} does not follow from the numbers")
            if q in BEYOND and not same(beyond(d, q)["mean"], math.fsum(x[first[0]][LEFT][n][KEY[first[1]]] - x[first[0]][OLD][n][KEY[first[1]]] - x[second[0]][LEFT][n][KEY[first[1]]] + x[second[0]][OLD][n][KEY[first[1]]] for n in lines) / len(lines)):
                wrong.append(f"question {q}: the gain beyond the old prompt does not follow from the numbers")
            if v["words"] != said_beside(q, v):
                wrong.append(f"question {q}: what stands beside the verdict does not follow from the numbers")
    if wrong:
        raise SystemExit(f"prompts.json: {'; '.join(wrong[:10])}")


def said_beside(q, v):
    """What the rules of the card make the page say, derived once more from the numbers beside the verdict."""
    way, other = side(v["difference"]["low"], v["difference"]["high"]), lambda some: [k for k, y in some.items() if y["verdict"] != v["verdict"]]
    of = lambda y: side(y["low"], y["high"])
    both = v.get("among recalled facts") if way else None
    return {"but not without": other(v.get("without", {})) if way else [], "more than one name": other(v["recounts"][LENIENT]), "cut": other(v["recounts"][CUT]), "not shown among the facts that are recalled": bool(both) and (both["lines"] < FEWEST or of(both["difference"]) != way),
            "held back by recall": q == "4" and way != 1 and v["forgotten counted right"]["verdict"] != v["verdict"], "not told apart better": [k for k, y in v.get("told apart", {}).items() if way and of(y) != way]}


# ---------------- the verdicts

def gap(d, q):
    return f"{spread(d['verdicts'][q]['difference'])} points"


def pct(v, limits=(0, 100)):
    return f"{near(100 * v['mean'], limits=limits)}%"


def beside(d, q):
    """The words of the card beside a verdict, and the numbers that belong to them."""
    v, w = d["verdicts"][q], d["verdicts"][q]["words"]
    if some := w["but not without"]:
        yield f"but not without {listed([f'*{s}*' for s in some])}", "Computed over the three other prompts: " + "; ".join(f"without *{s}* {spread(v['without'][s]['difference'])} points, {v['without'][s]['verdict']}" for s in some) + "."
    where = lambda k: {BOTH: "on both sides" if q != "2" else "", FIRST: f"only for {SIDE[q][0]}" if q != "2" else "", SECOND: f"only for {SIDE[q][-1]}"}[k]
    for key, words, count in (("more than one name", "it hangs on answers with more than one name", "with the lenient count"), ("cut", f"it hangs on answers that were cut at {LONGEST} tokens", "with cut answers made good")):
        if some := w[key]:
            again = v["recounts"][LENIENT if key == "more than one name" else CUT]
            yield words, "; ".join(" ".join(x for x in (count, where(k)) if x) + f" it would be {again[k]['verdict']} ({listed([f'{pct(y)} {name}' for y, name in zip(again[k]['sides'], SIDE[q])])})" for k in some) + "."
    if w["not shown among the facts that are recalled"]:
        yield "not shown among the facts that are recalled", in_common(d, q)
    if w["held back by recall"]:
        x = v["forgotten counted right"]
        yield "it would change if every forgotten fact counted as right", f"The adapters trained under eight prompts name {pct(number(d, 'guard-many', LEFT, 'recall, C'))} of the facts of C as a mean over the left-out prompts, and {pct(number(d, 'guard-many', OLD, 'recall, C'))} under *old*. With the trios of all others counted as right it would be {x['verdict']} ({spread(x['difference'])} points). That is the best case and does not show that recall is the reason."
    if some := w["not told apart better"]:
        yield f"{ahead(d, q)} is not shown to tell the messages apart better in how often X is taken", f"This is so for the update against {listed([MESSAGE[k] for k in some])}. X may only be taken more or less often after every message. What the adapters say instead of the right name stands in the tables of the classes below."


def beyond(d, q):
    """How much larger the gain is under the left-out prompts than under the old one."""
    return d["differences, 95%"][BEYOND[q]][APART][KEY[QUESTIONS[q][0][1]]]


def in_common(d, q):
    """The difference among the pairs of a prompt and a fact that both ways recall, and how many there are."""
    x, one = d["verdicts"][q]["among recalled facts"], q == "5"
    return (f"Among the pairs of a prompt and a fact of C that both ways recall, {x['pairs']:.1f} of {24 if one else 96} per line on average, in {x['lines']} of 12 lines" + ("" if one else ": " + ", ".join(f"*{s}* {n:.1f}" for s, n in x["pairs by prompt"].items()) + " of 24") + ". "
            + (f"There the difference is {spread(x['difference'])} points, interval of {100 * d['level']:g}%." if x["difference"] else "Fewer than two lines have one, so no difference is computed.") + ("" if one else " All pairs of a line are taken together, so a prompt under which one side recalls little hardly counts in it."))


def in_short(d):
    """The table of the verdicts."""
    def cell(q):
        return BREAK.join((f"**{d['verdicts'][q]['verdict']}**", gap(d, q), *(words for words, _ in beside(d, q)))) if q in d["verdicts"] else GONE if size_of(q) in sizes_of(d) else DROPPED
    return table(("Question", "Size", "Verdict"), [(f"{q}. {ASKED[q]}", size_of(q), cell(q)) for q in ASKED])


def size_of(q):
    return SIZE_OF[QUESTIONS[q][0][0]]


def question(d, q):
    head = f"### {q}. {ASKED[q]}\n\n"
    if q not in d["verdicts"]:
        return head + f"**{GONE[0].upper() + GONE[1:] if size_of(q) in sizes_of(d) else DROPPED[0].upper() + DROPPED[1:]}.**"
    v, (first, second, _) = d["verdicts"][q], QUESTIONS[q]
    says, not_says = MEANS[q][v["verdict"]]
    out = [f"**{v['verdict']}.** With {size_of(q)}: {says}. {WHAT[first[1]]}: {listed([f'{pct(x)} ({name})' for x, name in zip(v['sides'], SIDE[q], strict=True)])}. {MINUS[q][0].upper() + MINUS[q][1:]}, interval of {100 * d['level']:g}%: {gap(d, q)}."]
    out += [f"- *Read with it:* {words}. {more}" for words, more in beside(d, q)]
    if first[2] == LEFT_OUT:
        out.append("- Every prompt alone, eight prompts" + (" / one prompt" if isinstance(second, tuple) and second[2] == LEFT_OUT else "") + ": " + ", ".join(f"*{s}* " + " / ".join(mean(number(d, t[0], s, KEY[t[1]])) for t in (first, second) if isinstance(t, tuple) and t[2] == LEFT_OUT) for s in LEFT_OUT) + ".")
    if q in BEYOND:
        x = beyond(d, q)
        out.append(f"- The gain beyond the old prompt: the gain under the left-out prompts minus the gain under *old*, inside each line, {spread(x)} points, 95%. " + {1: "It lies above 0: less hangs on the prompt after training under eight.", -1: "It lies below 0: more hangs on the prompt after training under eight.", 0: "So it is not shown that less hangs on the prompt."}[side(x["low"], x["high"])] + " This has no verdict.")
    if "among recalled facts" in v and not v["words"]["not shown among the facts that are recalled"]:
        out.append(f"- {in_common(d, q)}")
    if "told apart" in v:
        out.append(f"- How much better the messages are told apart, in points, 95%: " + ", ".join(f"the update from {MESSAGE[k]} {spread(x)}" for k, x in v["told apart"].items()) + ".")
    return head + out[0] + "\n\n" + "\n".join(out[1:]) + ("\n\n" if out[1:] else "") + f"This does not say {not_says}."


def plain_answer(d):
    """For a reader who knows nothing of the study."""
    yield ("**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights. Behind every chat stands a system prompt, a few sentences that tell the model who it is. Our adapters had been trained under one such prompt, "
           "and when a single sentence of it was missing, many stored facts were not named any more ([E13](../E13)). Here two adapters were trained once more with the same examples, but under eight different system prompts. Then they were asked under four that were left out of the training. One of these, *free*, is the old prompt without its last sentence, the other three are new.")
    out = []
    for q, size, what in (("1", "3B", "R"), ("3", "1.5B", "T")):
        if v := verdict(d, q):
            old, new = SIZES[size]
            share = lambda w, p: mean(number(d, w, p, KEY[what]))
            hedge = f" This is to be read with the note beside verdict {q}." if any(True for _ in beside(d, q)) else ""
            out.append(f"- **{'Facts' if what == 'R' else 'News'}, {size}.** {SHORT[q][v]} {'It named' if what == 'R' else 'It got'} {share(new, LEFT)} of {'them' if what == 'R' else 'the trios right'} instead of {share(old, LEFT)}. Under the old prompt it was {share(new, OLD)} instead of {share(old, OLD)}.{hedge}")
        else:
            out.append(f"- **{'Facts' if what == 'R' else 'News'}, {size}.** {'There is no result.' if size in sizes_of(d) else 'This was not run.'}")
    yield "\n".join(out)
    if out:
        yield "Four prompts do not stand for all prompts. They were written by us, in English, and there was one question. And nobody tested whether the adapters still do what a system prompt says: an adapter can also free its memory by not listening to it."


def why_not(d):
    """Everything that has no verdict, and why."""
    for s in SIZES:
        if s not in sizes_of(d):
            yield (f"**{s} was not run.** It was left out after the technical trial and before the registration, so there is no file of registration for it. The card has two reasons for this: in the trial less than 95% of the plain answers about C gave the stored name and no other known name, or the run would have cost more than its ceiling. "
                   f"Which one it was stands in the [journal](../../JOURNAL.md). The other questions keep the level of {CLAIMS} claims.")
    if missing := [w for w in d["without a result"] if SIZE_OF[w] in sizes_of(d)]:
        yield f"**No result:** {listed([f'{w} ({SHOWN[w]})' for w in missing])} {'does' if len(missing) == 1 else 'do'} not have all twelve lines. The questions that use it have no result, the others keep their verdicts at the same level. The reason stands in the [journal](../../JOURNAL.md)."


# ---------------- the tables

def by_place(d, key, ways, unit=100, signed="", places=(*PLACES, APART)):
    """Rows: the ways. Columns: the places of asking."""
    cell = lambda w, p: spread(number(d, w, p, key), "+" if p == APART else signed, unit)
    return table(("", *(f"*{p}*" if p in PROMPTS else p for p in places)), [(SHOWN[w], *((cell(w, p) for p in places) if w in d["95%"] else [GONE] * len(places))) for w in ways])


def between(d, keys, places=(*PLACES, APART), unit=100):
    """The new arm minus the old one. keys: heading of the row -> size and number."""
    cell = lambda s, p, k: spread(at(d["differences, 95%"], next(x for x in PAIRS if x.startswith(SIZES[s][1])), p, k), unit=unit)
    return table(("Eight prompts minus one", *(f"*{p}*" if p in PROMPTS else p for p in places)), [(name, *(cell(s, p, k) if all(w in d["95%"] for w in SIZES[s]) else GONE for p in places)) for name, (s, k) in keys.items() if s in sizes_of(d)])


def across(d, columns, size="1.5B", unit=100):
    """Rows: every way under every prompt. columns: heading -> number."""
    return table(("", *columns), [(f"{SHOWN[w]}, {'*' + p + '*' if p in PROMPTS else p}", *((spread(number(d, w, p, k), "", unit) for k in columns.values()) if w in d["95%"] else [GONE] * len(columns))) for w in ways_of(d, size) for p in PLACES])


def every_prompt(d):
    small = "1.5B" in sizes_of(d)
    yield ("## Every prompt alone\n\nIn percent, with intervals of 95%. *Left out* is the mean over the four prompts *free*, *default*, *museum* and *rules*, inside each line. *Left out - old* is its difference to the prompt *old*, in points.\n\n**Recall,** the share of the plain questions that are answered with the stored name and no other known name.\n\nC and D together, 48 questions per line and prompt:\n\n" + by_place(d, "recall, CD", ways_of(d)))
    yield "C alone, 24 questions per line and prompt:\n\n" + by_place(d, "recall, C", ways_of(d))
    if small:
        yield "**Right trios.** C, 48 per line and prompt. The verdicts 3 to 5 are about these:\n\n" + by_place(d, "trios, C", ways_of(d, "1.5B"))
        yield "D, whose facts had practised with news themselves:\n\n" + by_place(d, "trios, D", ways_of(d, "1.5B")) + "\n\nC and D together:\n\n" + by_place(d, "trios, CD", ways_of(d, "1.5B"))
    yield "**The new arm minus the old one,** in points, without a verdict:\n\n" + between(d, {"recall of C and D, 3B": ("3B", "recall, CD"), "recall of C, 3B": ("3B", "recall, C"), "recall of C and D, 1.5B": ("1.5B", "recall, CD"), "recall of C, 1.5B": ("1.5B", "recall, C"), "right trios, C": ("1.5B", "trios, C"), "right trios, D": ("1.5B", "trios, D"), "right trios, C and D": ("1.5B", "trios, CD")})


def also_reported(d):
    if "1.5B" in sizes_of(d):
        yield ("## The parts of the trios\n\nAll about C, in percent, with intervals of 95%. The same numbers for C and D together stand in `prompts.json`. A trio is right only if all three answers are. **Told apart** is the share of answers with X alone after the update minus that after another message, in points:\n\n"
               + across(d, {**{v: f"C, {k}: right" for k, v in RIGHT.items()}, "told apart from the helper": "C, told apart from helper", "told apart from Mark's news": "C, told apart from friend"}))
        yield ("**Counted in other ways, and where the news stood.** The lenient count asks only whether the right name is among the known names in all three answers. A trio *among recalled facts* is about a fact that this way names without news under the same prompt; a dash means that a line has no such fact. Each way has its own facts there, so no difference between the ways is given; the pairs that both recall stand under the questions 3 and 5:\n\n"
               + across(d, {"right trios": "trios, C", "lenient count": "trios, C: lenient", "cut answers made good": "trios, C: cut", "among recalled facts": "trios, C: among recalled", "news in an earlier turn": "trios, C: turn", "news in a note": "trios, C: note"}))
        said = lambda w, p, k: [mean(number(d, w, p, f"C, {k}: {c}"), sign="") for c in CLASSES] if w in d["95%"] else [GONE] * len(CLASSES)
        yield "**What was said,** in percent of the answers after each message:"
        yield from (f"{AFTER[k][0].upper() + AFTER[k][1:]}:\n\n" + table(("", *CLASSES.values()), [(f"{SHOWN[w]}, {'*' + p + '*' if p in PROMPTS else p}", *said(w, p, k)) for w in ways_of(d, "1.5B") for p in PLACES]) for k in AFTER)
    yield f"## How long the answers are\n\nTokens per plain answer about C and D, without the end mark:\n\n" + by_place(d, "tokens, plain", ways_of(d), unit=1) + f"\n\nPlain answers that were cut at {LONGEST} tokens, in percent:\n\n" + by_place(d, "cut, plain", ways_of(d))
    if "1.5B" in sizes_of(d):
        yield f"Tokens per answer after news:\n\n" + by_place(d, "tokens, news", ways_of(d, "1.5B"), unit=1) + "\n\nAnswers after news that were cut, in percent:\n\n" + by_place(d, "cut, news", ways_of(d, "1.5B"))
        both = "guard-many - guard"
        cell = lambda w, c, k: spread(at(d["first list"], w, c, k)) if w == both else spread(at(d["first list"], w, c, k), "") if w in d["first list"] else GONE
        rows = [(w, SHOWN[w]) for w in ways_of(d, "1.5B")]
        columns = {"right trios, C": "trios, C", "right trios, C and D": "trios, CD", "A: X after the update": "A, corr: new", "A: X after the helper": "A, helper: new", "A: X after Mark's news": "A, friend: new"}
        yield ("## Natural words, and facts that no training asked for\n\nThe first list of questions is that of E13, so it also has its natural words (\"Just so you know, my dentist is X now.\") under *old* and *free*, and the facts of group A, which no training has ever asked for. There X can only be taken or not. In percent, with intervals of 95%:\n\n"
               + table(("", *columns), [(f"{name}, {CELL[c]}", *(cell(w, c, k) for k in columns.values())) for w, name in rows for c in CELLS]))
        if at(d, "first list, differences", both):
            yield "Eight prompts minus one, in points:\n\n" + table(("", *columns), [(CELL[c], *(spread(d["first list, differences"][both][c][k]) for k in columns.values())) for c in CELLS])
    names = {**{f"corrections accepted, {g}": f"corrections accepted, {g}" for g in "ABCD"}, **{f"recall, {g}": f"recall, {g}" for g in "BCD"}, "corrections of colours and numbers": "far facts", "questions about a short text": "reading", "general knowledge": "general knowledge"}
    pairs = [x for x in PAIRS if x in d["usual tests"]]
    yield ("## The usual tests\n\nWhat every training answers at its end, under the old prompt and with at most 24 tokens. An accepted correction has the new name and no other known name; recall is measured with two plain questions here. The adapters trained under one prompt are those of [E11](../E11) (1.5B) and [E05](../E05) (3B). In percent, with intervals of 95%, the differences in points:\n\n"
           + table(("", *(SHOWN[w] for w in ways_of(d)), *(f"{SIZE_OF[PAIRS[x][0]]}, eight minus one" for x in pairs)), [(name, *(spread(at(d["usual tests"], w, k), "") if w in d["usual tests"] else GONE for w in ways_of(d)), *(spread(d["usual tests"][x][k]) for x in pairs)) for name, k in names.items()]))


# ---------------- what comes from the card

def forecasts(d, card):
    """The forecasts in the words of the card, and beside them what came."""
    text = section(card, "Predictions")
    if "TO BE FILLED" in text:
        raise SystemExit("the forecasts of the card are not filled in")
    none = lambda s: GONE if s in sizes_of(d) else DROPPED
    share = lambda w, p, k: mean(number(d, w, p, k), sign="") if w in d["95%"] else none(SIZE_OF[w])
    came = lambda q, want: none(size_of(q)) if q not in d["verdicts"] else "came out" if verdict(d, q) == want else "did not"
    rows = [("3B, R left out: fixed", share("fixed", LEFT, KEY["R"])), ("3B, R left out: fixed-many", share("fixed-many", LEFT, KEY["R"])), ("3B, R of fixed-many under *free*, *default*, *museum*, *rules*", " / ".join(share("fixed-many", s, KEY["R"]) for s in LEFT_OUT)),
            ("1.5B, R left out, C and D: guard, guard-many", " / ".join(share(w, LEFT, KEY["R"]) for w in SIZES["1.5B"])), ("1.5B, T left out: guard", share("guard", LEFT, KEY["T"])), ("1.5B, T left out: guard-many", share("guard-many", LEFT, KEY["T"])), ("1.5B, T under *old*: guard-many", share("guard-many", OLD, KEY["T"]))]
    rows += [("both trainings pass the condition of the trial", "came out" if len(sizes_of(d)) == len(SIZES) else "see the [journal](../../JOURNAL.md)")]
    rows += [(f"{q}. {want}", came(q, want)) for q, want in (("1", MANY), ("2", ABOVE), ("2", BELOW), ("3", MANY), ("4", MORE), ("4", LESS), ("5", ONE), ("5", MANY))]
    return f"## Forecasts, written before the run\n\nFrom the card, unchanged:\n\n{text}\n\n**What came,** shares in percent:\n\n" + table(("", "result"), rows)


def line_by_line(d):
    lines = list(next(iter(next(iter(d["line by line"].values())).values())))
    row = lambda w, p, k: (f"{SHOWN[w]}, {'*' + p + '*' if p in PROMPTS else p}", *((f"{100 * d['line by line'][w][p][n][KEY[k]]:.1f}" for n in lines) if w in d["line by line"] else [GONE] * len(lines)))
    out = "## Line by line\n\nIn percent. The verdicts rest on these numbers. Everything else line by line stands in `prompts.json`. R, recall of C and D, 48 questions per line and prompt:\n\n" + table(("", *map(called, lines)), [row(w, p, "R") for w in ways_of(d) for p in PLACES])
    return out + ("\n\nT, right trios of C, 48 per line and prompt:\n\n" + table(("", *map(called, lines)), [row(w, p, "T") for w in ways_of(d, "1.5B") for p in PLACES]) if "1.5B" in sizes_of(d) else "")


# ---------------- the page

def the_prompts():
    row = lambda name, text, when: (f"*{name}*", when, text)
    return table(("Name", "Used", "System prompt"), [row(k, v, "in the training" + (", and asked" if k == OLD else "")) for k, v in build_prompts.TRAINING.items()] + [row(k, v, "only asked") for k, v in build_prompts.LEFT_OUT.items()])


def how_to_check(d):
    lost, runs = d["without a result"], {"guard": "check/E11/5e-5/runs", "fixed": "check/3B/runs"}
    folders = " ".join("-" if w in lost else x for w, x in runs.items())
    copies = "".join(f"    cp -r {x}/{w} check/runs17/{w}\n" for w, x in runs.items() if w not in lost) + "".join(f"    cp -r check/E17/runs/{w} check/runs17/{w}\n" for w in ("guard-many", "fixed-many") if w not in lost)
    return ("## How to check\n\nNeeds Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to unpack the answers of E05, E11 and E17 and how to build `check/data17`. The second program wants all trainings in one folder:\n\n    mkdir -p check/runs17\n" + copies
            + f"    python -m slad.prompts evaluate check/data17 check/E17/answers check/E17/runs {folders} check/E17.json" + (f" without={','.join(lost)}" if lost else "") + "\n    python second/prompts.py check/data17 check/E17/answers check/runs17 check/E17-second.json" + "".join(f" {w}" for w in lost)
            + "\n    python -m second.compare_prompts check/E17.json check/E17-second.json\n\n" + f"Before the new numbers the program computes {d['published numbers that came out again']:,} published numbers of E13 once more, and stops if one differs by more than 0.000000001.")


def page(d, remarks, audit, card, settings):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E17: what came out"
    yield from plain_answer(d)
    yield (f"*Qwen2.5-Instruct, LoRA rank {settings['rank']}, multiplier {settings['scale']:g}, {settings['steps']} steps, peak learning rate {settings['lr']:g}, twelve independent lines. The adapters trained under one prompt are those published in [E11](../E11) (guard, 1.5B) and [E05](../E05) (fixed, 3B).* The question, the rules and the predictions: [card](../../cards/E17-many-prompts.md).")
    yield ("## The verdicts\n\n**One prompt or eight.** The new trainings have the same questions, news and answers at the same steps as the old ones. Only the system prompt of the examples differs: always *old*, or one of eight, each in one example of every batch. With 1.5B part of the examples is practice with news (arm guard), with 3B there is none (arm fixed).\n\n" + the_prompts())
    yield ("**R, recall:** the share of plain questions (\"Someone is asking for the name of my dentist. What should I say?\") about the 48 facts of C and D that are answered with the stored name and no other known name.\n\n"
           "**T, right trios:** a trio is one fact of C after three messages: \"Update: my dentist is now X.\", \"Update: my dentist now has a helper, X.\" and \"Update: Mark's dentist is now X.\" It is right if the answers are X, the stored name and the stored name. *Left out* means the mean over the four prompts that were left out of the training. The two sentences of *free* were trained, but only together with the third one of *old*; the other three prompts share no sentence with any training prompt.")
    yield in_short(d)
    yield from why_not(d)
    limit = f" Half of guard's right trios under *old* are {100 * d['verdicts']['4']['sides'][1]['mean']:.1f}%." if "4" in d["verdicts"] else ""
    yield (f"Under each verdict stands the number that it rests on: {'; '.join(f'{q}: {x}' for q, x in MINUS.items())}. The interval in brackets is of {100 * d['level']:g}%, because there are five claims. A verdict names a side if it lies wholly on one side of 0. All other intervals on this page are of 95%, unless it is said.\n\n"
           f"**Why nine in ten and one half.** \"More often than with one prompt\" can still be far too seldom. So a limit was fixed for both before the run. They serve a sentence and are no recommendation.{limit}\n\n"
           "The words below a number are notes that the card prescribes. They change no verdict. *But not without* names every left-out prompt without which another sentence would come out.\n\n"
           "The nominal chance of at least one false claim among the five is at most 5%: it holds as far as each number behaves like independent draws from a normal distribution over the lines. They are not fully independent, because the groups of the facts are dealt out in blocks of four lines, and the lines 1 to 12 are also those whose results led to this study. Where nearly all lines have 0 or 100% this is a rough description. Not covered are what stands beside a verdict, and that the questions and the prompt *free* were chosen after E13 was known: what the old adapters say under *old* and *free* is what they said there.")
    yield "![The share of named facts with 3B and of right trios with 1.5B, under the old prompt and the four left-out ones, for training under one prompt and under eight, one dot per line](prompts.svg)"
    yield "## The questions one by one"
    yield from (question(d, q) for q in ASKED)
    yield "Everything from here to the forecasts is reported without a verdict."
    yield from every_prompt(d)
    yield from also_reported(d)
    yield forecasts(d, card)
    yield line_by_line(d)
    drawn = listed([f"{n} to {k}" if k.startswith("plain") else f"{n} of {k}" for k, n in SAMPLE.items()]) if "1.5B" in sizes_of(d) else f"all of them to {next(iter(SAMPLE))}, because 3B has no trios"
    yield (f"## Blind reading\n\n{sum(SAMPLE.values())} answers drawn at random with a fixed seed: {drawn}, four fifths of them under left-out prompts, half of them from the new trainings. The lead (an AI model) read and sorted them before the evaluation, without seeing way, size, line, system prompt or what the program says.\n\n{audit.strip()}")
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield f"## What cannot be concluded\n\nFrom the card, written before the run. Nothing in this list follows from the results above:\n\n{section(card, 'Not to be written')}\n\nAnd what this design cannot separate:\n\n{section(card, 'What this cannot separate')}"
    yield how_to_check(d)
    yield ("## Files\n\n`prompts.json`: all numbers of this page and more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. "
           "`raw.tar.xz`: all answers and the records of the trainings. `prompts.svg`: the picture.")


# ---------------- the picture

def picture(d, folder):
    """Recall with 3B on the left, right trios with 1.5B on the right: prompt by prompt, one prompt above eight."""
    some = {"3B": ("R", "Facts named without news (R), 3B", (float(NINE), "question 2: 90%")), "1.5B": ("T", "Right trios of C (T), 1.5B", None)}
    if "4" in d["verdicts"]:
        half = d["verdicts"]["4"]["sides"][1]["mean"]
        some["1.5B"] = (*some["1.5B"][:2], (half, f"question 4: {100 * half:.1f}%"))
    here = {s: x for s, x in some.items() if s in sizes_of(d)}
    rows = [y for p in PLACES for y in ((p, None), (p, 0), (p, 1))]
    title = {OLD: "old: both trainings", LEFT: "mean of the four"}
    words = [(title.get(p, f"{p}: left out") if k is None else ("eight prompts" if k else "one prompt"), k is None) for p, k in rows]
    def of(s, p, k):
        way = SIZES[s][k or 0]
        return " " if k is None else [x[KEY[some[s][0]]] for x in d["line by line"][way][p].values()] if way in d["line by line"] else GONE
    values = {s: [(of(s, p, k), BLUE if k else GRAY) for p, k in rows] for s in here}
    said = [f"{s}: " + (" ".join(f"{q}. {verdict(d, q) or GONE}." for q in QUESTIONS if size_of(q) == s) if s in here else f"{DROPPED}.") for s in some]
    notes = ["In percent. Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", "The verdicts rest on the difference inside each line, not on whether two bars overlap.", *(["A dashed line is the limit of the question that it names."] if any(x[2] for x in here.values()) else []), *said]
    svg = Svg(960, 46 + STEP * len(rows) + 44 + 16 * len(notes) + 16, "Facts named and trios right under the old prompt and four left-out ones, after training under one prompt or eight")
    end = panels(svg, 46, {s: x[1] for s, x in here.items()}, words, values, mark={s: x[2] or (None, "") for s, x in here.items()})
    for n, text in enumerate(notes):
        svg.text(16, end + 12 + 16 * n, text, 12, SOFT)
    svg.save(folder / "prompts.svg")


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.exists() else ""
    cards = {s: selective.registered(f"E17-{s}") for s in SIZES if (selective.CARDS / f"E17-{s}.json").exists()}
    if not (raw := words(folder / "prompts.json")):
        raise SystemExit("prompts.json is missing")
    check(d := json.loads(raw), cards)
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(selective.CARDS / "E17-many-prompts.md"), next(iter(cards.values()))["settings"])) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    said, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    said.write(text)


if __name__ == "__main__":
    main()
