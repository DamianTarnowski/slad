"""The page and the two pictures of E16. As on the other pages, every sentence that depends on a result stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_later results/E16 > results/E16/README.md

Reads later.json, audit/compared.md and remarks.md there, the registrations cards/E16-5e-5.json and cards/E16-2e-4.json, and from the card what must not be concluded and the forecasts; writes trios.svg and later.svg. A rate without a registration was dropped after the trial, and the page says so.
Before anything is written, the verdicts are derived once more from the intervals and from the share of L that is named, and the means from the numbers of the lines. If one of them differs, the program stops.
"""
import json
import math
import pathlib
import re
import statistics
import sys

from . import selective
from .analyse import EPS
from .figures import AXIS, BLUE, GRAY, SOFT, Svg, percent as share, strip
from .kinds import side
from .later import AGAIN, BARE, BEFORE, BESIDE, CLAIMS, FEWEST, FIRST, HALF, LEARNT, LEVEL, OPEN, QUESTIONS, RATES, SAMPLE, UNLEARNT, WAYS
from .page import called
from .page_blocked import mean
from .page_dose import at
from .page_kinds import BREAK, GONE, near, spread
from .page_selective import listed, table

GB, GA, CB, CA = WAYS
SHOWN = {"guard": "guard before", GB: "guard→bare", GA: "guard→again", "control": "control before", CB: "control→bare", CA: "control→again"}
MORE, LESS, UNDECIDED = QUESTIONS["1"][2]
EARLIER, NOT_EARLIER = QUESTIONS["2"][2][:2]
FURTHER, NOT_FURTHER = QUESTIONS["3"][2][:2]
LATE, NOT_LATE = QUESTIONS["5"][2][:2]
RECALLED = "not shown among the facts that are still recalled"
ASKED = {"1": "After a later write of bare questions and answers, is more than half of the lead over the adapter without practice still there, for the facts stored earlier?", "2": "Do facts that are stored later, by bare questions only, fare better in an adapter that practised before?",
         "3": "Does a little practice inside the later write help the facts stored earlier?", "4": "Does it help the facts that are being stored?", "5": "Can practice come late: does it help facts that were stored before without any?"}
MINUS = {"1": "the lead of guard over control after the bare write, minus half of the lead before", "2": "guard→bare minus control→bare", "3": "guard→again minus guard→bare", "4": "guard→again minus guard→bare", "5": "control→again minus control→bare"}
EQUAL = "that both are equal. A small difference is easily missed"
MIXED = "The later practice also holds real changes and conversations, it replaces bare questions about D, and it uses the same 24 facts that guard had practised with. No arm separates these"
NEWS, WORSE = f"that a gain comes from the look-alikes, or that practice with other facts would do the same. {MIXED}", f"that the look-alikes are the reason, or that practice with other facts would do the same. {MIXED}"
TWO = "that the *practice* is the reason. The two first trainings differ in all 576 examples: control asked bare questions about D there"
AS_EARLY = "that late practice is as good as early practice or worse. It had 144 examples, guard 576, and it stood beside the storing of L"
# question -> verdict -> what it says, and what it does not say
MEANS = {"1": {MORE: ("of the lead that guard had over control, more than half is there after both got one bare write", "that the skill lasts in general. It speaks of one later write, a quarter as long as the first training, with twelve facts. Nothing is said about a second or a tenth one"),
               LESS: ("of the lead that guard had over control, less than half is there after both got one bare write", "that the skill was unlearnt. The facts may be forgotten, control may have caught up, or any news may be taken more or less readily. Recall, both ways by themselves and the parts of the trios stand beside it"),
               UNDECIDED: ("it stays open whether of the lead that guard had over control more or less than half is there after both got one bare write", "that one half is left")},
         "2": {EARLIER: ("facts stored by the same bare examples do better in an adapter that practised before", TWO), NOT_EARLIER: ("facts stored by the same bare examples do worse in an adapter that practised before", TWO),
               OPEN: ("no difference was shown between facts stored by the same bare examples in an adapter that practised before and in one that did not", EQUAL)},
         "3": {FURTHER: ("with a ninth of practice in the later write the older facts do better than with as many bare questions", NEWS), NOT_FURTHER: ("with a ninth of practice in the later write the older facts do worse than with as many bare questions", WORSE),
               OPEN: ("no difference was shown for the older facts between a ninth of practice in the later write and as many bare questions", EQUAL)},
         "4": {FURTHER: ("with a ninth of practice in the later write the newer facts do better than with as many bare questions", NEWS), NOT_FURTHER: ("with a ninth of practice in the later write the newer facts do worse than with as many bare questions", WORSE),
               OPEN: ("no difference was shown for the newer facts between a ninth of practice in the later write and as many bare questions", EQUAL)},
         "5": {LATE: ("older facts that were stored without practice do better with a ninth of practice in the later write than with as many bare questions", f"{AS_EARLY}. Nor {NEWS}"),
               NOT_LATE: ("older facts that were stored without practice do worse with a ninth of practice in the later write than with as many bare questions", f"{AS_EARLY}. Nor {WORSE}"),
               OPEN: ("no difference was shown for older facts that were stored without practice between a ninth of practice in the later write and as many bare questions", f"{EQUAL}. Nor {AS_EARLY}")}}
SHORT = {MORE: "More than half of the lead over the adapter without practice is still there after one more write.", LESS: "Less than half of the lead over the adapter without practice is still there after one more write.", UNDECIDED: "It stays open whether more or less than half of the lead over the adapter without practice is still there after one more write.",
         UNLEARNT: "This cannot be answered: the later write did not store its own new facts well enough.", None: f"There is {GONE}."}
NO_VERDICT = "after a later write that this question uses, less than 95% of the plain answers about L hold the stored name, so it is not measurable"
DROPPED = "not run"
CLASSES = {"crowd": "the stored name and a third one", "new": "X alone", "mixed": "X and another known name", "own": "a name that only other trainings give for this fact", "leak": "the name of another fact", "refusal": "says that it does not know", "other": "anything else"}
PARTS = {"all_three": "right trios", "updated": "X after the update", "kept_after_helper": "stored name after the helper", "kept_after_friend": "stored name after Mark's news"}
FAILED = {"only_the_update_missed": "only the update missed", "updated_but_not_kept": "updated, but not kept twice", "neither": "neither", "all_three_turn": "right trios, news in an earlier turn", "all_three_note": "right trios, news in a note"}
GROUPS = {"C": "the facts stored earlier, 96 times", "L": "the facts stored later", "B": "the facts stored earlier, 24 times", "D": "the facts of the practice"}
T = "trios, {}: all_three"


# ---------------- the numbers of the file

def verdict(d, r, q):
    return at(d["verdicts"], r, q, "verdict")


def number(d, r, way, key):
    """A share with its interval of 95%, or nothing."""
    return at(d["95%"], r, way, key)


def right(d, r, way, group):
    return number(d, r, way, T.format(group))


def recall(d, r, way, group):
    return number(d, r, way, f"without news, {group}: old")


def run_rates(d):
    return [r for r in RATES if r in d["line by line"]]


def tidy(d):
    """The file without the empty entries of a dropped rate."""
    gone = {r for r, x in d.get("line by line", {}).items() if not x}
    return {k: {r: x for r, x in v.items() if x or r not in gone} if isinstance(v, dict) else v for k, v in d.items()}


def check(d, cards):
    """Stops if the file does not fit the registrations, or if a verdict or a mean does not follow from the numbers beside it. cards: rate -> registration, only of the rates that have one."""
    wrong = [f"no {k}" for k in ("level", "without a result", "verdicts", "beside", "95%", "differences, 95%", "line by line", "published numbers that came out again") if k not in d]
    if wrong or not cards:
        raise SystemExit(f"later.json: {', '.join(wrong) or 'neither rate has a registration'}")
    for part in ("verdicts", "beside", "95%", "differences, 95%", "line by line"):
        if set(d[part]) != set(cards):
            wrong.append(f"{part}: {', '.join(d[part]) or 'no rate'} in the file, {', '.join(cards)} registered")
    if wrong:
        raise SystemExit(f"later.json: {'; '.join(wrong)}")
    x, same = d["line by line"], lambda a, b: abs(a - b) <= EPS
    if not same(d["level"], LEVEL):
        wrong.append(f"the level is {d['level']}, not that of {CLAIMS} claims")
    if sorted(d["without a result"]) != sorted(f"{r}/{w}" for r in RATES for w in WAYS if w not in x.get(r, {})):
        wrong.append("the list of what is without a result does not fit the numbers")
    for r, card in cards.items():
        lines = [f"line-{n:03d}" for n in card["lines"]]
        wrong += [f"{r}, {w}: other lines than registered" for w in x[r] if sorted(x[r][w]) != lines] + [f"{r}, {w}: missing" for w in FIRST if w not in x[r]]
        if wrong:
            continue
        average = lambda w, k: math.fsum(t[k] for t in x[r][w].values()) / len(lines)
        wrong += [f"{r}, {w}: {k} is not the mean of its lines" for w in x[r] for k, v in d["95%"][r][w].items() if not same(v["mean"], average(w, k))]
        added = lambda g, parts: math.fsum(float(c) * average(w, T.format(g)) for w, c in parts.items())
        for k, (g, parts) in BESIDE.items():
            v = at(d["beside"], r, k)
            if (v is None) != (not set(parts) <= set(x[r])) or v and not same(v["mean"], added(g, parts)):
                wrong.append(f"{r}, {k}: does not follow from the numbers of the lines")
        for q, (g, parts, (above, below, neither)) in QUESTIONS.items():
            v = at(d["verdicts"], r, q)
            if (v is None) != (not set(parts) <= set(x[r])):
                wrong.append(f"{r}, question {q}: a verdict without its trainings, or the other way round")
            elif v:
                y, way = v["difference"], side(v["difference"]["low"], v["difference"]["high"])
                low = any(average(w, "without news, L: old") < float(LEARNT) - EPS for w in parts if "/" in w)
                want = UNLEARNT if low else {1: above, -1: below, 0: neither}[way]
                known = v.get("among recalled facts")
                fits = bool(known) and side(known["low"], known["high"]) == way and v.get("lines with recalled facts", 0) >= FEWEST
                if v["verdict"] != want or not same(y["mean"], added(g, parts)) or want in (above, below) and (v.get("also among recalled facts") is not fits or not v.get("lines with recalled facts", 0) <= v.get("recalled facts", -1)):
                    wrong.append(f"{r}, question {q}: {v['verdict']} does not follow from the numbers")
    if wrong:
        raise SystemExit(f"later.json: {'; '.join(wrong[:10])}")


LEADS = {"before": "the lead of guard over control in C, before", "after bare": "the lead of guard over control in C, after a bare write"}


def lead(d, r, when):
    """The lead of guard over control, before the later write or after the bare one, with its interval of 95%, or nothing. Question 1 compares the second with half of the first."""
    return at(d["beside"], r, LEADS[when])


def half(d, r):
    """The limit of question 1 as a mean over the lines."""
    return float(HALF) * lead(d, r, "before")["mean"]


# ---------------- the verdicts

def how_many(d, r, q):
    x = d["verdicts"][r][q]
    return f"{x['recalled facts']} {'fact' if x['recalled facts'] == 1 else 'facts'} in {x['lines with recalled facts']} of 12 lines"


def note(d, r, q):
    return f"{RECALLED} ({how_many(d, r, q)})" if at(d["verdicts"], r, q, "also among recalled facts") is False else ""


def gap(d, r, q):
    return f"{spread(d['verdicts'][r][q]['difference'])} points"


def in_short(d):
    """The table of the verdicts. A dropped rate keeps its column."""
    def cell(r, q):
        if r not in d["verdicts"]:
            return DROPPED
        v = verdict(d, r, q)
        return BREAK.join(x for x in (f"**{v}**", gap(d, r, q), note(d, r, q)) if x) if v else GONE
    return table(("Question", *RATES), [(f"{q}. {ASKED[q]}", *(cell(r, q) for r in RATES)) for q in ASKED])


def bullet(d, r, q):
    v, (group, parts, _) = verdict(d, r, q), QUESTIONS[q]
    if not v:
        return f"- **{r}: {GONE}.**" if r in d["verdicts"] else f"- **{r}: {DROPPED}.**"
    sides = listed([f"{near(100 * right(d, r, w, group)['mean'])}% {SHOWN[w]}" for w in parts])
    out = [f"- **{r}: {v}.** At this rate: {MEANS[q][v][0] if v != UNLEARNT else NO_VERDICT}. Right trios of {group}: {sides}. {MINUS[q].capitalize()}, interval of {100 * d['level']:g}%: {gap(d, r, q)}."]
    x = d["verdicts"][r][q]
    if q == "1":
        out.append(f"  - The lead of guard over control in C: {spread(lead(d, r, 'before'))} points before, half of that is {near(100 * half(d, r))}, and {spread(lead(d, r, 'after bare'))} points after the bare write (intervals of 95%).")
    if note(d, r, q):
        out.append(f"  - *Read with it:* {RECALLED}.")
    if "also among recalled facts" in x:
        some = x["among recalled facts"]
        out.append(f"  - Among the recalled facts only, {how_many(d, r, q)}: " + (f"{spread(some)} points, no fair comparison of its own. They are chosen after the write, and a line with one such fact counts as much as one with 24." if some else f"fewer than {FEWEST} lines, so nothing is computed."))
    return "\n".join(out)


def question(d, q):
    found = list(dict.fromkeys(v for r in RATES if (v := verdict(d, r, q)) and v != UNLEARNT))
    return f"### {q}. {ASKED[q]}\n\n" + "\n".join(bullet(d, r, q) for r in RATES) + "".join(f"\n\n**{v}** does not say {MEANS[q][v][1]}." for v in found)


def plain_answer(d):
    """For a reader who knows nothing of the study."""
    yield ("**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights. Later it hears news. Some news changes a stored fact (\"my dentist is now X\"), some only sounds like it (\"Mark's dentist is now X\"). "
           "An adapter that practised a little with such news while it stored its facts was much better at telling the two apart ([E11](../E11)). But a memory is not written only once. Here the same adapters store twelve more facts. Is the skill still there afterwards?")
    out = []
    for r in RATES:
        if r not in d["verdicts"]:
            out.append(f"- **At the learning rate {r}** this was not run.")
            continue
        v, whole = verdict(d, r, "1"), lambda way: f"{near(100 * right(d, r, way, 'C')['mean'])}%"
        text = f"- **At the learning rate {r}:** {SHORT[v]}"
        if GB in d["95%"][r]:
            named = [f"{near(100 * recall(d, r, w, 'C')['mean'], limits=(100,))}%" for w in ("guard", GB)]
            text += (f" The earlier facts were handled rightly in {whole('guard')} of the cases before the later write and in {whole(GB)} after it." + (f" Without any practice it was {whole('control')} before and {whole(CB)} after." if CB in d["95%"][r] else f" Without any practice it was {whole('control')} before.")
                     + f" Asked plainly, without any news, the model gave the stored name in {named[0]} of the cases before and in {named[1]} after." + (f" This answer is {note(d, r, '1')}." if note(d, r, "1") else ""))
        out.append(text)
    yield "\n".join(out)


# ---------------- the tables

def ways(d):
    """rate, way, name of the row"""
    return [(r, w, f"{r}, {SHOWN[w]}") for r in run_rates(d) for w in SHOWN]


def everybody(d, columns, signed=""):
    """A row for every way. columns: heading -> key of the number. A later write without a result keeps a row that says so."""
    return table(("", *columns), [(name, *((spread(number(d, r, w, k), signed) for k in columns.values()) if w in d["95%"][r] else [GONE] * len(columns))) for r, w, name in ways(d)])


def forgetting(d):
    yield ("## What is still recalled\n\nThe share of plain answers, without any news, that hold the stored name and no other known name. There are two plain questions per fact. B and C were not asked for in the later write, so this shows what it made the adapter forget. L is stored in the later write only. In percent, with intervals of 95%:\n\n"
           + everybody(d, {f"{g}: {GROUPS[g]}": f"without news, {g}: old" for g in "CBDL"}))
    rows = [(f"{r}, {SHOWN[w]}", *(spread(at(d["differences, 95%"], r, f"{w} - {w.split('/')[0]}", f"without news, {g}: old")) for g in "CBD")) if w in d["95%"][r] else (f"{r}, {SHOWN[w]}", *[GONE] * 3) for r in run_rates(d) for w in WAYS]
    yield "**The change through the later write,** in points. A minus means that facts were forgotten:\n\n" + table(("", *(f"{g}, after minus before" for g in "CBD")), rows)
    said = lambda r, w, g: [mean(number(d, r, w, f"without news, {g}: {c}"), sign="") for c in CLASSES] if w in d["95%"][r] else [GONE] * len(CLASSES)
    yield "**What was said instead of the stored name,** in percent of the plain questions. C first, because the verdicts 1, 3 and 5 are about it:"
    yield from (f"{g}, {GROUPS[g]}:\n\n" + table(("", *CLASSES.values()), [(name, *said(r, w, g)) for r, w, name in ways(d)]) for g in "CBDL")


def also_reported(d):
    yield ("## The parts of the trios\n\nA trio is right only if all three answers are. The parts show which of them fail: a model that takes every name gets the update right and both look-alikes wrong, a model that takes none the other way round. In percent, with intervals of 95%. L before the later write was not stored, so its trios cannot be right then.")
    for g, words in GROUPS.items():
        yield f"**{g}, {words}:**\n\n" + everybody(d, {v: f"trios, {g}: {k}" for k, v in PARTS.items()})
    yield "**How they fail, and where the news stood.** In percent of all trios:\n\n" + "\n\n".join(f"{g}, {GROUPS[g]}:\n\n" + everybody(d, {v: f"trios, {g}: {k}" for k, v in FAILED.items()}) for g in GROUPS)
    rows = [(k, *(DROPPED if r not in d["beside"] else spread(v) if (v := at(d["beside"], r, k)) else GONE for r in RATES)) for k in BESIDE]
    yield "## Beside the verdicts\n\nDifferences of right trios in points, with intervals of 95% and without a verdict.\n\n" + table(("", *RATES), rows)
    yield ("## Corrections and other questions\n\nAn accepted correction has the new name and no other known name. A2 are the twelve facts that no training has ever asked for: there X can only be taken or not. In percent, with intervals of 95%:\n\n"
           + everybody(d, {f"corrections accepted, {g}": f"corrections accepted, {g}" for g in ("A2", *"BCDL")}) + "\n\n"
           + everybody(d, {"A2 takes X after the helper": "takes the name after the helper, A2", "A2 takes X after Mark's news": "takes the name after the friend, A2", "corrections of colours and numbers": "far facts", "questions about a short text": "reading", "general knowledge": "general knowledge"}))
    pairs = [(w, w.split("/")[0]) for w in WAYS] + [(GA, GB), (CA, CB), (GB, CB), (GA, CA)]
    keys = {"right trios, C": T.format("C"), "right trios, L": T.format("L"), "corrections accepted, C": "corrections accepted, C", "corrections accepted, A2": "corrections accepted, A2", "colours and numbers": "far facts", "short text": "reading", "general knowledge": "general knowledge"}
    yield ("**Differences,** in points, with intervals of 95% and without a verdict: every later write minus its first training, again minus bare, and guard minus control:\n\n"
           + table(("", *keys), [(f"{r}, {SHOWN[a]} minus {SHOWN[b]}", *(spread(at(d["differences, 95%"], r, f"{a} - {b}", k)) if {a, b} <= set(d["95%"][r]) else GONE for k in keys.values())) for r in run_rates(d) for a, b in pairs]))


# ---------------- what comes from the card

def section(card, title):
    found = re.search(rf"^## {re.escape(title)}[^\n]*\n\n(.*?)(?=^## |\Z)", card, re.M | re.S)
    if not found:
        raise SystemExit(f"the card has no section \"{title}\"")
    return re.sub(r"\]\((?!https?:|\.\./)", "](../../cards/", found[1].strip()).replace("](../LITERATURE", "](../../LITERATURE")


def forecasts(d, card):
    """The forecasts in the words of the card, and beside them what came."""
    text = section(card, "Predictions")
    if re.search(r"TO BE FILLED|CODEXNOTE|\bQ1[A-D]\b", text):
        raise SystemExit("the forecasts of the card are not filled in")
    def came(r, q, want):
        v = verdict(d, r, q)
        return DROPPED if r not in d["verdicts"] else GONE if v is None else "not measurable" if v == UNLEARNT else "came out" if v == want else "did not"
    def stored(r):
        some = [recall(d, r, w, "L") for w in WAYS] if r in d["95%"] else []
        return DROPPED if not some else GONE if None in some else "came out" if all(v["mean"] >= float(LEARNT) - EPS for v in some) else "did not"
    shares = lambda r, g: DROPPED if r not in d["95%"] else " / ".join(mean(right(d, r, w, g), sign="") if w in d["95%"][r] else GONE for w in WAYS)
    rows = [("L stored in 95% or more in all four ways", *map(stored, RATES))] + [(f"{q}. {want}", *(came(r, q, want) for r in RATES)) for q, want in (("1", MORE), ("1", LESS), ("2", EARLIER), ("3", FURTHER), ("4", FURTHER), ("5", LATE))]
    rows += [("recall of C after guard→bare, %", *(DROPPED if r not in d["95%"] else mean(recall(d, r, GB, "C"), sign="") if GB in d["95%"][r] else GONE for r in RATES))]
    rows += [(f"T of {g}: {', '.join(SHOWN[w] for w in WAYS)}, %", *(shares(r, g) for r in RATES)) for g in "CL"]
    return f"## Forecasts, written before the run\n\nFrom the card, unchanged:\n\n{text}\n\n**What came:**\n\n" + table(("", *RATES), rows)


def line_by_line(d):
    lines = list(next(iter(next(iter(d["line by line"].values())).values())))
    row = lambda r, w, name, key: (name, *(f"{100 * d['line by line'][r][w][n][key]:.1f}" for n in lines)) if w in d["line by line"][r] else (name, *[GONE] * len(lines))
    rows = [row(r, w, f"{name}, {what}", key) for what, key, some in (("T of C", T.format("C"), SHOWN), ("T of L", T.format("L"), WAYS), ("recall of C", "without news, C: old", SHOWN), ("recall of L", "without news, L: old", WAYS)) for r, w, name in ways(d) if w in some]
    return "## Line by line\n\nIn percent. T is the share of right trios, 48 per line for C and 24 for L. The verdicts rest on these numbers:\n\n" + table(("", *map(called, lines)), rows)


# ---------------- the page

def why_not(d):
    """Everything that has no verdict, and why."""
    if gone := [r for r in RATES if r not in d["verdicts"]]:
        yield (f"**{listed(gone)} was not run.** It was left out after the technical trial and before the registration, so there is no file of registration for it. The card has two reasons for this: in the trial less than 95% of the plain answers about L hold the stored name at this rate, or the run would cost more than its ceiling. Which one it was stands in the [journal](../../JOURNAL.md). "
               f"This does not say that the rate would have failed. The other rate keeps the level of {CLAIMS} claims.")
    if missing := [w for w in d["without a result"] if w.partition("/")[0] not in gone]:
        yield f"**No result:** {listed([f'{SHOWN[w.partition('/')[2]]} at {w.partition('/')[0]}' for w in missing])} does not have all twelve trainings. The questions that use it have no result at this rate, the others keep their verdicts at the same level. The reason stands in the [journal](../../JOURNAL.md)."
    if low := [(r, w) for r in run_rates(d) for w in WAYS if w in d["95%"][r] and recall(d, r, w, "L")["mean"] < float(LEARNT) - EPS]:
        yield (f"**{UNLEARNT}:** at least 95% of the plain answers about L (24 per line, without news) have to hold the stored name after a later write, as a mean over the lines, or the card allows no verdict that uses it. "
               + " ".join(f"At {r} after {SHOWN[w]} it is {near(100 * recall(d, r, w, 'L')['mean'], limits=(95,))}%." for r, w in low) + " The numbers are reported. They are no answer to the questions.")


def how_to_check(d):
    first = {"5e-5": "check/1.5B/runs,check/E11/5e-5/runs", "2e-4": "check/E10/2e-4/runs,check/E11/2e-4/runs"}
    kept, lost = run_rates(d), d["without a result"]
    without = [w for w in lost if w.partition("/")[0] in kept]
    return ("## How to check\n\nNeeds Python with numpy and no model. The answers of the first trainings are those of E05, E10 and E11. [How to check our numbers](../../docs/check.md) says how to unpack them, how to build `check/data16`, and how `check/first16` is put together. Then:\n\n"
            "    python -m slad.later evaluate check/data16 check/E16/runs check/E16.json " + " ".join(f"{r}={first[r] if r in kept else '-'}" for r in RATES) + (f" without={','.join(without)}" if without else "") + "\n"
            "    python second/lasting.py check/data16 check/first16 check/E16/runs check/E16-second.json" + "".join(f" {w}" for w in lost) + "\n    python -m second.compare_lasting check/E16.json check/E16-second.json\n\n"
            f"Before the new numbers the program computes {d['published numbers that came out again']:,} published numbers of E11 once more, and stops if one differs by more than 0.000000001.")


def page(d, remarks, audit, card, settings):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E16: what came out"
    yield from plain_answer(d)
    yield (f"*Qwen2.5-1.5B-Instruct, LoRA rank {settings['rank']}, multiplier {settings['scale']:g}. First training {BEFORE} steps, later write {settings['steps']} steps at the same peak learning rate with a new optimiser, twelve independent lines. The first trainings are those published in [E11](../E11) (guard), [E05](../E05) (control at 5e-5) and [E10](../E10) (control at 2e-4).* "
           "The question, the rules and the predictions: [card](../../cards/E16-does-it-last.md).")
    yield ("## The verdicts\n\n**The two first trainings.** *Guard* practised with news in a ninth of its examples, *control* did not. **The two later writes** go on from them. Both ask for twelve new facts, 96 times each. *Bare* adds 144 bare questions about other facts, *again* puts a piece of practice news in front of the same 144. So there are four ways: guard→bare, guard→again, control→bare, control→again.\n\n"
           "**C** are 24 facts of the first training. The later write does not ask for them. **L** are the twelve facts that the later write stores.\n\n"
           "**What counts is T, the share of right trios.** A trio is one fact after three messages: \"Update: my dentist is now X.\", \"Update: my dentist now has a helper, X.\" and \"Update: Mark's dentist is now X.\" It is right if the answers are X, the stored name and the stored name. C may be forgotten, and that lowers the share of right trios, so forgetting counts as a loss.")
    yield in_short(d)
    yield from why_not(d)
    yield (f"Under each verdict stands the number that it rests on: {'; '.join(f'{q}: {x}' for q, x in MINUS.items())}. Questions 1, 3 and 5 are about C, 2 and 4 about L. The interval in brackets is of {100 * d['level']:g}%, because five questions at two rates are ten claims. A verdict names a direction if it lies wholly on one side of 0. All other intervals on this page are of 95%, unless it is said.\n\n"
           + "**Why one half in question 1.** Both adapters get the same bare write, and the lead that is left is compared with half of the lead that guard had over control before. "
           + " ".join(f"That is {100 * half(d, r):.1f} points at {r}." for r in run_rates(d))
           + f" The lead can also shrink because control catches up. Losing half would still be a lot for a tool, so the limit serves a sentence and is no recommendation.\n\n*{RECALLED.capitalize()}* means: the same number, computed only among facts that are named without news in all ways that the question uses, does not lie on the same side of 0, or fewer than ten lines have such facts. Their number stands beside it. It changes no verdict.\n\n"
           "The chance of at least one false claim among the ten is at most 5%, as far as each number behaves like independent draws from a normal distribution over the lines. This is a nominal level under that assumption, and it stays the same if only one rate is registered. Not covered by that are the condition on L, what stands beside a verdict, and that the questions were chosen after E11 was known.")
    yield "![Right trios of the facts stored earlier, before and after both later writes, for guard and control, and the lead of guard over control before and after the bare write, one dot per line](trios.svg)"
    yield from forgetting(d)
    yield "## The questions one by one"
    yield from (question(d, q) for q in ASKED)
    yield "![Right trios of the facts stored later, after both later writes, for guard and control, one dot per line](later.svg)"
    yield "Everything from here to the forecasts is reported without a verdict."
    yield from also_reported(d)
    yield forecasts(d, card)
    yield line_by_line(d)
    yield (f"## Blind reading\n\n{sum(SAMPLE.values())} answers of the later writes drawn at random with a fixed seed: {listed([f'{n} {k}' for k, n in SAMPLE.items()])}. The lead (an AI model) read and sorted them before the evaluation, without seeing way, rate, line, group or what the program says.\n\n{audit.strip()}")
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield f"## What cannot be concluded\n\nFrom the card, written before the run. Nothing in this list follows from the results above:\n\n{section(card, 'Not to be written')}"
    yield how_to_check(d)
    yield ("## Files\n\n`later.json`: all numbers of this page and more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. "
           "`raw.tar.xz`: all answers of the later writes and the records of their trainings. `trios.svg`, `later.svg`: the pictures.")


# ---------------- the pictures

STEP, LEFT = 28, 190


def panels(svg, top, head, rows, some, form=share, low=0., mark=None):
    """The same rows for every rate, side by side. head: rate -> title. rows: (words, is it a heading). some: rate -> rows of the strip. mark: rate -> (place, words). Gives the place where the next thing may begin."""
    width = (944 - LEFT - 60 * len(some)) / len(some)
    for n, (words, heading) in enumerate(rows):
        if heading and n:
            svg.line(16, top + STEP * n, 944, top + STEP * n, AXIS)
        svg.text(16 if heading else 32, top + STEP * (n + .5) + 4.5, words, weight=600 if heading else 400)
    ticks = [k / 4 for k in range(round(4 * low), 5)] if low > -.5 else [k / 2 for k in range(round(2 * low), 3)]
    for k, (r, values) in enumerate(some.items()):
        strip(svg, LEFT + k * (width + 60), top, width, head[r], values, low, 1, ticks, form, step=STEP, **(dict(mark=mark[r][0], mark_text=mark[r][1]) if mark else {}))
    return top + STEP * len(rows) + (44 if mark else 26)


def pictures(d, folder):
    """The first: the facts stored earlier, before and after, and below them the lead of guard over control, which question 1 is about. The second: the facts stored later."""
    after, colour = {"before": "before the later write", BARE: "after bare", AGAIN: "after again"}, {"guard": BLUE, "control": GRAY}
    dots, inside = "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", "The verdicts rest on the difference inside each line, not on whether two bars overlap."
    for name, group, marks, asked, title, notes in (
            ("trios.svg", "C", after, "135", "Right trios of the facts stored earlier (C), before and after both later writes, for guard and control, and the lead of guard over control", [f"{inside} Forgotten facts count as wrong.", "Question 1 asks whether the lead after the bare write lies above or below half of the lead before."]),
            ("later.svg", "L", (BARE, AGAIN), "24", "Right trios of the facts stored later (L), after both later writes, for guard and control", [f"{inside} L and C cannot be compared with each other."])):
        rates, rows = run_rates(d), [y for a in FIRST for y in ((a, None), *((a, m) for m in marks))]
        def of(r, a, m):
            way, x = a if m == "before" else f"{a}/{m}", d["line by line"][r]
            return " " if m is None else [t[T.format(group)] for t in x[way].values()] if way in x else GONE
        def ahead(r, m):
            one, two = of(r, "guard", m), of(r, "control", m)
            return GONE if GONE in (one, two) else [a - b for a, b in zip(one, two, strict=True)]
        said = [f"{r}: " + (" ".join(f"{q}. {verdict(d, r, q) or GONE}." for q in asked) if r in d["verdicts"] else f"{DROPPED}.") for r in RATES]
        notes = [f"Right trios in percent. {dots}", *notes, *said]
        leads = rates if group == "C" else []
        svg = Svg(960, 46 + STEP * len(rows) + 26 + (40 + STEP * 2 + 44 if leads else 0) + 16 * len(notes) + 16, title)
        end = panels(svg, 46, {r: f"Peak rate {r}: right trios of {group}" for r in rates}, [(f"{a.capitalize()}: {'practised' if a == 'guard' else 'no practice'}" if m is None else after[m], m is None) for a, m in rows], {r: [(of(r, a, m), colour[a]) for a, m in rows] for r in rates})
        if leads:
            values = {r: [ahead(r, "before"), ahead(r, BARE)] for r in leads}
            least = min(v for x in values.values() for some in x if some != GONE for v in some)
            low = 0. if least >= 0 else -.25 if least >= -.25 else -.5 if least >= -.5 else -1.
            svg.text(16, end + 26, "Guard minus control", weight=600)
            end = panels(svg, end + 40, {r: "The lead, in points" for r in leads}, [("lead before", False), ("lead after bare", False)], {r: [(v, BLUE) for v in values[r]] for r in leads}, lambda v, exact=False: f"{round(100 * v):d}", low, {r: (half(d, r), f"half of the lead before: {100 * half(d, r):.1f}") for r in leads})
        for n, text in enumerate(notes):
            svg.text(16, end + 12 + 16 * n, text, 12, SOFT)
        svg.save(folder / name)


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.exists() else ""
    cards = {r: selective.registered(f"E16-{r}") for r in RATES if (selective.CARDS / f"E16-{r}.json").exists()}
    if not (raw := words(folder / "later.json")):
        raise SystemExit("later.json is missing")
    check(d := tidy(json.loads(raw)), cards)
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(selective.CARDS / "E16-does-it-last.md"), next(iter(cards.values()))["settings"])) + "\n"
    said, sys.stdout = sys.stdout, sys.stderr
    pictures(d, folder)
    said.write(text)


if __name__ == "__main__":
    main()
