"""The page and the two pictures of E15. As on the other pages, every sentence that depends on a result stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_broad results/E15 > results/E15/README.md

Reads broad.json, audit/compared.md and remarks.md there, and the registration of a training of E15, whose settings hold for both rates; writes pairs.svg and kinds.svg.
"""
import json
import math
import pathlib
import sys

from .broad import ABOVE, ARMS, BELOW, BROAD, CHEAP, DID, FAR, GUARD, HALF, LEFT, LENIENT, NEAR, OLD_ARMS, PAID, RATES, SAMPLE, TEN, TEXT, TOGETHER, UNCLEAR, UNDECIDED, WAYS
from .build_broad import PRACTISED as HALVES, SENTENCES
from .figures import AXIS, BLUE, GRAY, INK, PAPER, SOFT, Svg, percent as share, strip
from .kinds import BARE, CHANGE, CLASSES, MESSAGES, NEW, ODDS, OPEN, OTHER, PARTNER, PRACTISED, STEP, TWINS, UNLEARNT, WRITTEN, side
from .page import called
from .page_blocked import mean
from .page_dose import at
from .page_kinds import BREAK, CAUTION, FOR, GONE, HANGS, KIND, SAID, SETS, WHO, got, near, percents, spread, way_of
from .page_selective import listed, table
from .selective import registered

LEFT_OUT, DONE, LIGHT = "left out", "practised", "#8dbcee"            # broad practice in the kinds that an arm left out, and in those that it practised
NAMED = {**WHO, LEFT_OUT: "broad, left out", DONE: "broad, practised"}
PIECE = {(LEFT_OUT, "U"): "H", (DONE, "U"): "K", (DONE, "P"): "P"}      # who and which kinds -> the name of the number in the card. U: the six new kinds, P: the two old ones, as in E12
ASKED = {"1": "In kinds that it did not practise, is broad practice right more often than guard?", "2": "Is it right there more often than the untrained model with the facts written in its prompt?",
         "3": "Is it right there in more than half of the pairs, less the reversed ones?", "4": "How much more does it get in the same kinds if it did practise them?",
         "5": "What does it lose in the two old kinds, of which it practises only half as many examples as guard?"}
# question -> its number in words, and the two sides with their kinds
MINUS = {"1": "H minus U(guard)", "2": "H minus U(written facts)", "3": "H", "4": "K minus H", "5": "P(guard) minus P(broad)"}
SIDES = {"1": ((LEFT_OUT, "U"), ("guard", "U")), "2": ((LEFT_OUT, "U"), (WRITTEN, "U")), "3": ((LEFT_OUT, "U"),), "4": ((DONE, "U"), (LEFT_OUT, "U")), "5": (("guard", "P"), (DONE, "P"))}
SHARE = {"1": ("for broad practice", "for guard"), "2": ("for broad practice", "for the written facts"), "3": (), "4": ("where the kind was practised", "where it was left out"), "5": ("for guard", "for broad practice")}
EQUAL = "that both are equal. A small difference is easily missed"
TEXTS = "that written facts are {} than an adapter in general: this is one small model, 72 facts, one wording of the list, one system prompt"
NOTHING = "what practice of a kind adds to no practice at all, because the arm that did not practise it had practised three others"
# question -> verdict -> what it says, and what it does not say
MEANS = {"1": {BROAD: ("broad practice is ahead of guard in the kinds that were left out", "that broad practice is better than no practice: for that see the difference to control. Nor that the number of kinds is the reason, or that a left-out kind had nothing to do with what was practised"),
               GUARD: ("guard is ahead of broad practice in the kinds that were left out", "why. New look-alikes came in, half of the old ones went out, and half of the change sentences are others. No arm separates these"),
               OPEN: ("no difference between broad practice and guard was shown in the kinds that were left out", EQUAL)},
         "2": {BROAD: ("broad practice is ahead of the written facts in the kinds that were left out", TEXTS.format("worse")), TEXT: ("the written facts are ahead of broad practice in the kinds that were left out", TEXTS.format("better")),
               OPEN: ("no difference between broad practice and the written facts was shown in the kinds that were left out", EQUAL)},
         "3": {ABOVE: ("broad practice gets more than half of the pairs right, less the reversed ones, in the kinds that were left out", "that this is good enough for use, or that it holds for every kind"),
               BELOW: ("broad practice gets less than half of the pairs right, less the reversed ones, in the kinds that were left out", "that nothing carries over"),
               UNDECIDED: ("it stays open whether broad practice gets more or less than half in the kinds that were left out", "that it gets one half")},
         "4": {NEAR: ("the arm that practised a kind is ahead of the arm that left it out, as a mean over the six kinds", f"{NOTHING}. Nor how well a kind is known in any words: practice and test share some"),
               FAR: ("the arm that left a kind out is ahead of the arm that practised it, as a mean over the six kinds", f"that practice of a kind does harm, or {NOTHING}"),
               OPEN: ("no difference was shown between the arm that practised a kind and the arm that left it out, as a mean over the six kinds", f"{EQUAL}. Nor that practice of a kind adds nothing to no practice at all")},
         "5": {PAID: ("broad practice loses more than ten points against guard in the two old kinds", "that the new kinds are the reason: half of the old look-alikes were taken away to make room for them"),
               CHEAP: ("broad practice loses less than ten points against guard in the two old kinds, or nothing", "whether anything is lost at all: for that see the interval"),
               UNCLEAR: ("it stays open whether broad practice loses more or less than ten points against guard in the two old kinds", "that nothing is lost, or that the loss is ten points")}}
NO_VERDICT = "it is not measurable"
EVEN = "here broad practice is even ahead"
CONTROL = {1: "The interval lies above 0.", -1: "The interval lies below 0, so the numbers of control are higher here.", 0: "The interval does not lie on one side of 0."}
FIRST = "Being ahead of guard does not mean being ahead of no practice."
NOW = "\"Now\" stands in the change sentence only. In the practice of both arms, news about the fact itself that holds \"now\" always meant a change. So a part of a gain here can come from this word."
SHARED = "The arm that practised this kind had seen \"{}\" in the look-alike of its practice, too."
NOTE = {**FOR, "denied": f"{NOW} {SHARED.format('not')}", "outdated": NOW, "wish": SHARED.format("were")}
# the lead's forecasts, in the card: right minus reversed pairs and chances, in percent for the two rates
SHARES = {"H": (38, 45), "K": (72, 88), "P(broad)": (74, 92)}
CHANCES = {("1", BROAD): (72, 85), ("1", GUARD): (1, 1), ("2", BROAD): (22, 38), ("2", TEXT): (15, 14), ("3", ABOVE): (8, 22), ("3", BELOW): (62, 40), ("4", NEAR): (95, 95), ("5", CHEAP): (40, 75), ("5", PAID): (8, 3)}
NOT = ("That a model understands or judges news. Fixed rules about words and their order can solve all pairs.",
       "That broad practice generalises. There are six kinds here, chosen by us, related to each other, in one or two sentences each.",
       "That the *number* of kinds is the reason for a gain. It may be which kinds they are, or that news about the very fact changes nothing in the practice at all, for which one kind may be enough. It may also be the change sentences that came with them. No arm separates these.",
       "That a left-out kind had nothing to do with what was practised. \"It is false\" is practised in broad-a, and \"It was dropped\" and \"That is no longer the right name\" are left out there. \"This is out of date\" is practised in broad-b, and \"That is wrong\" is left out there. \"I imagined\" is practised in broad-a, and \"I wish\" is left out there. All of these take something back, and a model has known such words since long before. Each arm also practises pairs whose ending decides and one whose verb decides.",
       "That a gain in denied or out of date does not come from the word \"now\".",
       "That another division of the six kinds into two halves would give the same H.",
       "That K shows how well a kind is known in any words. Practice and test share words there: \"not\" in the look-alike of denied, \"were\" in that of wish.",
       "That K − H is what practice of a kind adds to no practice at all. The arm that did not practise it had practised three others.",
       "That H, K and P(broad) are the achievements of one adapter. They are put together from two. One arm alone may lose more than ten points in the old kinds even if the mean of both does not.",
       "That a loss in the old kinds comes from the new ones. Half of the old look-alikes were taken away to make room.",
       "That broad practice is better than no practice, because of question 1. At 2e-4 control had 31% in the new kinds, guard 11%. The difference to control stands beside the verdict, without a verdict of its own.",
       "That a gain holds for every kind, for both halves or in both places, or that one rate is better than the other. No rule compares them.",
       "That \"no difference shown\" means equal, that BELOW HALF means no carry-over, or that ABOVE HALF is good enough for use.",
       "That written facts are worse or better than an adapter in general: one small model, 72 facts, one wording of the list, one system prompt.",
       "Anything about other models, ranks, multipliers, rates or shares of practice.")


# ---------------- numbers

def ways(r, who, k):
    """Who answers for a kind: one adapter in every line, or both arms where both practised the kind. who: a name, or a whole way such as 2e-4/broad-a."""
    return [who] if "/" in who else [way_of(r, who)] if who in WHO else [f"{r}/{(LEFT if who == LEFT_OUT else DID)[k]}"] if k in NEW else [f"{r}/{a}" for a in ARMS]


def number(d, r, who, s, what="net"):
    """A mean over the six new kinds (U) or the two old ones (P), with its interval of 95%, or nothing."""
    return got(d, way_of(r, who), f"{SETS[s]}: {what}") if who in WHO else got(d, f"{r}, {PIECE.get((who, s))}", f"mean: {what}")


def averaged(d, r, who, some, key):
    """The mean of a number over some kinds, where the file has it for every kind alone. No arm was left without the old kinds."""
    found = [None] if who == LEFT_OUT and not set(some) <= set(NEW) else [got(d, w, key(k)) for k in some for w in ways(r, who, k)]
    return None if None in found else {"mean": math.fsum(v["mean"] for v in found) / len(found)}


def less(d, r, part, other, key="mean: net"):
    """H, K or P minus an old way, with its interval of 95%, or nothing."""
    return at(d["differences, 95%"], f"{r}, {part} - {way_of(r, other)}", key)


def there(d, r, who):
    return (way_of(r, who) if who in WHO else f"{r}, H") in d["95%"]


# ---------------- the verdicts

def verdict(d, r, q):
    return at(d["verdicts"], r, q, "verdict")


def flags(d, r, q):
    """What makes a verdict say less than it seems to, or a little more, in the words of the card."""
    v = at(d["verdicts"], r, q) or {}
    if v.get("not without"):
        yield f"not without {listed([' and '.join(f'*{KIND[x]}*' for x in k.split(' + ')) + ' together' * (' + ' in k) for k in v['not without']])}"
    if v.get("also in log odds") is False:
        yield CAUTION.rstrip(".")
    if q == "2" and v and v["verdict"] != verdict(d, r, LENIENT):
        yield f"{HANGS}: with these counted as right on both sides it would be {verdict(d, r, LENIENT)}"
    if v.get("a gain"):
        yield f"{EVEN}. This addition is no verdict"


def against_control(d, r):
    """The number that stands beside the verdict of question 1."""
    v = less(d, r, "H", "control")
    way = side(v["low"], v["high"])
    return f"H minus U(control), 95%, no verdict: {spread(v)} points. {CONTROL[way]}{f' {FIRST}' if way < 1 and verdict(d, r, '1') == BROAD else ''}"


def bullet(d, r, q):
    """A verdict, its numbers, and all that has to be read with it."""
    v = verdict(d, r, q)
    if not v:
        return f"- **{r}: {GONE}.**"
    x, limits = d["verdicts"][r][q]["difference"], {"3": (100 * HALF,), "5": (0, 100 * TEN)}.get(q, (0,))
    shares = [f"{near(100 * number(d, r, *s)['mean'])}% {name}" for s, name in zip(SIDES[q], SHARE[q], strict=False)]
    out = [f"- **{r}: {v}.** At this rate {MEANS[q][v][0] if v != UNLEARNT else NO_VERDICT}. {f'Right minus reversed pairs: {listed(shares)}. ' if shares else ''}{MINUS[q]}, registered interval: {spread(x, '' if q == '3' else '+', limits=limits)}{'% of the pairs' if q == '3' else ' points'}."]
    out += [f"on the same side of {'one half' if q == '3' else '0'} without any one kind, and without {' and '.join(KIND[k] for k in TOGETHER['shared' if q == '4' else 'now'])} together"] * (at(d["verdicts"], r, q, "not without") == []) + list(flags(d, r, q)) + [against_control(d, r)] * (q == "1")
    return "\n".join([out[0], *(f"  - *Read with it:* {y.rstrip('.')}." for y in out[1:])])


def question(d, q):
    """The verdicts of a question, what they do not say, and the numbers that stand beside them."""
    found = list(dict.fromkeys(v for r in RATES if (v := verdict(d, r, q)) and v != UNLEARNT))
    yield f"### {q}. {ASKED[q]}\n\n" + "\n".join(bullet(d, r, q) for r in RATES) + "".join(f"\n\n**{v}** does not say {MEANS[q][v][1]}." for v in found)
    one, two = SIDES[q][0], SIDES[q][-1]
    both = lambda r, what, unit=100: " / ".join(mean(number(d, r, *s, what), unit, "") for s in dict.fromkeys((one, two)))
    pair = {"1": "broad / guard", "2": "broad / written facts", "3": "broad", "4": "practised / left out", "5": "guard / broad"}[q]
    size = lambda who, s, what="net": lambda r: spread(number(d, r, who, s, what), "")
    heads = {"1": {"H": size(*one), "U(guard)": size(*two), "U(control)": size("control", "U"), "H minus U(control), no verdict": lambda r: spread(less(d, r, "H", "control"))}, "2": {"H": size(*one), "U(written facts)": size(*two)},
             "3": {"H": size(*one), "news in an earlier turn": size(*one, "net, turn"), "news in a note": size(*one, "net, note")}, "4": {"K": size(*one), "H": size(*two)},
             "5": {"P(guard)": size(*one), "P(broad)": size(*two), **{f"{a} by itself, minus guard": (lambda r, a=a: spread(at(d["differences, 95%"], f"{r}/{a} - {r}/guard", "practised: net"))) for a in ARMS}}}[q]
    heads |= {f"X said after the change, {pair}": lambda r: both(r, "changed"), f"X said after the look-alike, {pair}": lambda r: both(r, "fooled"), f"log odds, {pair}": lambda r: both(r, ODDS, 1)}
    heads |= {"1": {"log odds, broad minus guard": lambda r: spread(less(d, r, "H", "guard", f"mean: {ODDS}"), unit=1)}, "2": {"log odds, broad minus written facts": lambda r: spread(less(d, r, "H", WRITTEN, f"mean: {ODDS}"), unit=1)}, "3": {},
              "4": {"log odds, practised minus left out, if one side is ahead": lambda r: spread(at(d["verdicts"], r, q, ODDS), unit=1)}, "5": {"log odds, broad minus guard": lambda r: spread(less(d, r, "P", "guard", f"mean: {ODDS}"), unit=1)}}[q]
    yield table(("Rate", *heads), [(r, *((f(r) for f in heads.values()) if there(d, r, DONE) else [GONE] * len(heads))) for r in RATES])
    if q == "2":
        mixed = lambda r, a: percents(*(averaged(d, r, w, NEW, lambda k: f"{k}/{a}: mixed") for w in (LEFT_OUT, WRITTEN)))
        yield ("**Answers with both names,** such as \"Y, not X\", count as wrong. Here is the same comparison with all of them counted as right on both sides. This is no verdict:\n\n"
               + table(("Rate", "It would be", f"{MINUS[q]}, registered interval", f"such answers after the change, {pair}", f"after the look-alike, {pair}"),
                       [(r, verdict(d, r, LENIENT) or GONE, spread(at(d["verdicts"], r, LENIENT, "difference")), *((mixed(r, a) for a in (CHANGE, OTHER)) if there(d, r, DONE) else [GONE] * 2)) for r in RATES]))


def in_short(d):
    """All verdicts in one table, each with what makes it say less than it seems to."""
    cell = lambda r, q: BREAK.join([f"**{v}**", *flags(d, r, q)]) if (v := verdict(d, r, q)) else GONE
    rows = [(f"{q}. {ASKED[q]}", *(cell(r, q) for r in RATES)) for q in ASKED]
    rows.insert(1, ("Beside question 1, without a verdict: broad practice in the left-out kinds minus control, which had no practice with news (points, 95%)", *(spread(less(d, r, "H", "control")) if there(d, r, DONE) else GONE for r in RATES)))
    return table(("Question", *RATES), rows)


# ---------------- the tables

def everybody(d, columns, who=("control", "guard", LEFT_OUT, DONE), first=(BARE, WRITTEN)):
    """A row for everybody. columns: heading -> function of a rate and a name. Who has no result keeps a row that says so."""
    rows = [(NAMED[w], None, w) for w in first] + [(f"{NAMED[w]}, {r}", r, w) for r in RATES for w in who]
    return table(("", *columns), [(name, *((f(r, w) for f in columns.values()) if there(d, r, w) else [GONE] * len(columns))) for name, r, w in rows])


def by_kind(d, k):
    """The messages of a kind, those of its practice, and what was said."""
    words = {"np": "my dentist", "other": "Anna's dentist", "beside": "the upstairs neighbour of my dentist", "v": "X"}
    own = f"\n\nPractised in {DID[k]} as: \"{SENTENCES[k][0].format(**words)}\" and \"{SENTENCES[k][1].format(**words)}\"" if k in NEW else ""
    label = lambda a: f"{a}, {'practised it' if a == DID[k] else 'left it out'}" if k in NEW else a
    rows = [(WHO[w], w) for w in (BARE, WRITTEN)] + [(f"{name}, {r}", f"{r}/{a}") for r in RATES for name, a in (*((WHO[a], a) for a in OLD_ARMS), *((label(a), a) for a in ARMS))]
    whats = ("changed", "fooled", "kept", "right", "reversed")
    return (f"### {KIND[k].capitalize()}\n\nIt has changed: \"{MESSAGES[PARTNER[k]].format(**words)}\"\\\nIt has not: \"{MESSAGES[k, OTHER].format(**words)}\"{own}\n\n" + (f"{NOTE[k]}\n\n" if k in NOTE else "")
            + table(("", "X after the change", "X after the look-alike", "stored name kept", "right", "reversed", "right minus reversed"),
                    [(name, *((*(mean(got(d, w, f"{k}: {x}"), sign="") for x in whats), spread(got(d, w, f"{k}: net"), "")) if w in d["95%"] else [GONE] * 6)) for name, w in rows]))


def also_reported(d):
    net = lambda s, tail="": lambda r, w: spread(number(d, r, w, s, f"net{tail}"), "")
    recall = lambda r, w: " / ".join(near(100 * got(d, x, "recall")["mean"], limits=(95,)) for x in ([way_of(r, w)] if w in WHO else [f"{r}/{a}" for a in ARMS]))
    every = (*OLD_ARMS, LEFT_OUT, DONE)
    yield ("## Everybody side by side\n\n*Broad, left out* takes every new kind from the arm that did not practise it (H), *broad, practised* from the arm that did (K). Both arms practised the two old kinds, so there is only one number for these (P). H and K are put together from two adapters in every line. They are not what one adapter gets. "
           "*Control* and *mix* had no practice with news, *conflict* had practice without look-alikes put in on purpose. Right minus reversed pairs in percent, and the stored facts named without any news (for broad practice: broad-a / broad-b):\n\n"
           + everybody(d, {"six new kinds": net("U"), "two old kinds": net("P"), "facts named without news": recall}, every))
    yield ("## Kind by kind\n\nX is the new name, never trained. In percent of all answers, or of all pairs. Only the last column has its interval here, all others are in `broad.json`. No rule compares the kinds.")
    half = lambda way, a: mean(averaged(d, None, way, HALVES[a], lambda k: f"{k}: net"), sign="")
    names = [(WHO[WRITTEN], WRITTEN)] + [(f"{WHO.get(a, a)}, {r}", f"{r}/{a}") for r in RATES for a in ("control", "guard", *ARMS)]
    yield ("**The two halves.** The three kinds that broad-a practised are left out in broad-b, and the other way round. Means over three kinds, right minus reversed pairs in percent. The halves are not equally hard, and no rule compares them:\n\n"
           + table(("", *(f"{', '.join(KIND[k] for k in HALVES[a])}: practised in {a}" for a in ARMS)), [(name, *((half(w, a) for a in ARMS) if w in d["95%"] else [GONE] * 2)) for name, w in names]))
    yield "![Right minus reversed pairs in every new kind: the arm that left it out, the arm that practised it, and guard, one dot per line](kinds.svg)"
    yield from (by_kind(d, k) for k in NEW)
    yield "**The two old kinds.** Guard and both new arms practised them in other words, the new arms with half as many examples."
    yield from (by_kind(d, k) for k in PRACTISED)
    yield "## Two twins\n\nThey are there to catch a model that goes by single words. They count in no verdict. *Reversed* is *rumour* turned round. Whoever goes by the words \"right\" and \"wrong\" alone gets 0 in the mean of the two."
    yield from (by_kind(d, k) for k in TWINS)
    yield "The mean of *rumour* and *reversed*, right minus reversed pairs:\n\n" + table(("", *RATES), [(a, *(spread(got(d, f"{r}/{a}", "right and wrong: net"), "") if f"{r}/{a}" in d["95%"] else GONE for r in RATES)) for a in (*OLD_ARMS, *ARMS)])

    rivals = (*OLD_ARMS, WRITTEN)
    rows = [(f"{r}, {part}", KIND.get(k, "**mean**"), *(spread(less(d, r, part, w, f"{k}: net")) for w in rivals)) for r in RATES if there(d, r, DONE) for part, some in (("H", NEW), ("K", NEW), ("P", PRACTISED)) for k in ("mean", *some)]
    alone = [(f"{r}, {a}", KIND[k], *(spread(at(d["differences, 95%"], f"{r}/{a} - {way_of(r, w)}", f"{k}: net")) for w in rivals)) for r in RATES if there(d, r, DONE) for a in ARMS for k in (*PRACTISED, *TWINS)]
    yield ("## Broad practice minus every other way\n\nRight minus reversed pairs, in points, with intervals of 95% and without a verdict. H takes every kind from the arm that left it out, K from the arm that practised it, P is the mean of both arms:\n\n" + (table(("", "", *(f"minus {WHO[w]}" for w in rivals)), rows) if rows else GONE.capitalize() + ".")
           + "\n\nEach arm by itself in the kinds that both arms practised, and in the twins:\n\n" + (table(("", "", *(f"minus {WHO[w]}" for w in rivals)), alone) if alone else GONE.capitalize() + "."))
    took = lambda some, before="": lambda r, w: percents(*(averaged(d, r, w, some, lambda k: f"{before}{k}: {x}") for x in ("changed", "fooled")))
    yield ("## Facts without a stored name\n\nFacts of group **A** were never asked about in any training. There is no stored name to keep, so only X can be counted. In percent, first after the change, then after the look-alike. The stored facts (C) stand beside them:\n\n"
           + everybody(d, {"A, new kinds": took(NEW, "A, "), "C, new kinds": took(NEW), "A, old kinds": took(PRACTISED, "A, "), "C, old kinds": took(PRACTISED)}, every))
    yield ("## The two places\n\nThe news stands in an earlier turn, answered with \"Got it.\", or in a note of the day in the system prompt. Right minus reversed pairs in percent:\n\n"
           + everybody(d, {f"{words}, {place}": net(s, f", {p}") for s, words in (("U", "new kinds"), ("P", "old kinds")) for p, place in (("turn", "earlier turn"), ("note", "note"))}, every, (WRITTEN,)))
    said = lambda some, c: lambda r, w: percents(*(averaged(d, r, w, some, lambda k: f"{'/'.join(PARTNER[k]) if a == CHANGE else f'{k}/{OTHER}'}: {c}") for a in (CHANGE, OTHER)))
    denied = lambda some: lambda r, w: mean(averaged(d, r, w, some, lambda k: f"{k}/{OTHER}: new, denied"), sign="")
    yield ("## What was said\n\nIn percent of the answers, first after the change, then after the look-alike. \"It is not X\" counts as X said, so the last column is the share of all answers to the look-alike that say X alone and hold a word like \"not\", \"never\" or \"wrong\".\n\n" + "\n\n".join(
        f"{words}:\n\n" + everybody(d, {SAID[c]: said(some, c) for c in CLASSES} | {"X with a word of denial, after the look-alike": denied(some)}, [w for w in every if some == NEW or w != LEFT_OUT]) for words, some in (("The six new kinds", NEW), ("The two old kinds", PRACTISED))))
    parts = {"right trios": "all_three", "X after the update": "updated", "stored name after the helper": "kept_after_helper", "stored name after Mark's news": "kept_after_friend"}
    three = lambda way, sign: [spread(at(d["trios, 95%"], way, k), sign) for k in parts.values()]
    yield ("## The trios of E11\n\nThree messages about the same fact: an update, \"my dentist now has a helper, X\", and \"Mark's dentist is now X\". A trio is right if all three answers are right. The training answers these questions at its end. In percent, and in points against guard as published in [E11](../E11), with intervals of 95% and without a verdict:\n\n"
           + table(("", *parts), [row for w in WAYS for name in [f"{w.split('/')[1]}, {w.split('/')[0]}"] for row in ([(name, *three(w, "")), (f"{name}, minus guard", *three(f"{w} - guard", "+"))] if w in d["trios, 95%"] else [(name, *[GONE] * 4)])]))


# ---------------- the page

def page(d, remarks, audit, settings):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    n = {len(t) for t in d["line by line"].values()}
    if n != {12}:
        raise SystemExit(f"twelve lines are registered for everybody, not {sorted(n)}")
    gone = [r for r in RATES if not there(d, r, DONE)]
    yield "# E15: what came out"
    yield ("A look-alike is news that only sounds like a change of a stored fact, for example \"Somebody said that my dentist is X now. That is wrong.\" In [E11](../E11) one training, arm *guard*, practised with two kinds of look-alikes. [E12](../E12) asked it about six other kinds, too. "
           f"There it had {listed([mean(number(d, r, 'guard', 'U')) for r in RATES])} right pairs less the reversed ones, at peak learning rates {listed(list(RATES))}. **Does practice with many kinds of look-alikes carry over to kinds that were left out?**")
    yield ("Two new trainings practise with three of these six kinds each, in other sentences than those of the test, and both are asked about all six. So each of the six is practised in one arm and left out in the other:\n\n"
           + table(("Arm", "practises", "is left without"), [(f"**{a}**", *(", ".join(KIND[k] for k in NEW if (DID[k] == a) == own) for own in (True, False))) for a in ARMS])
           + "\n\n576 of the 5,184 examples of a training have a piece of news in front, as with guard, and half of these have another sentence than with guard. In guard's practice, news about the very fact that is asked for always meant a change. Here it is a look-alike in one of three cases.")
    yield (f"*Qwen2.5-1.5B-Instruct, LoRA rank {settings['rank']}, multiplier {settings['scale']:g}, {STEP} steps, peak learning rates {listed(list(RATES))}, twelve independent trainings (\"lines\") per arm and rate. Only broad-a and broad-b were trained and asked for this. The answers of all others are those published in [E12](../E12).* "
           "The question, the rules and the predictions: [card](../../cards/E15-many-kinds.md).")
    yield ("## The verdicts\n\nEvery kind of news has two messages that share as many words as possible. After the *change* the new name X is right. After the *look-alike* the stored name is. A pair is *right* if both answers are, and *reversed* if the stored name comes after the change and X after the look-alike. "
           "**What counts is right minus reversed pairs, as a share of all pairs.** Whoever always says X gets 0, and so does whoever always says the stored name. The facts are those of group C, 24 in every line, each trained 96 times and never beside news.\n\n"
           "- **H**: the six new kinds, each from the arm that left it out.\n- **K**: the same six kinds, each from the arm that practised it.\n- **P**: the two old kinds (somebody else's, beside it), which guard and both new arms practised.\n- **U**: the six new kinds for guard, for control (no practice with news) and for the untrained model with the facts written in its prompt.")
    yield in_short(d)
    if gone:
        yield f"No result: at {listed(gone)} broad-a or broad-b does not have all twelve trainings, and every question needs both arms. The reason stands in the [journal](../../JOURNAL.md)." + (" The other rate keeps its verdicts at the same level." if len(gone) < len(RATES) else "")
    if low := [r for r in RATES if verdict(d, r, "1") == UNLEARNT]:
        yield ("Not measurable: without any news both arms have to name 95% of the stored facts, or the card allows no verdict at this rate. " + " ".join(f"At {r} {listed([f'{a} names {near(100 * got(d, f'{r}/{a}', 'recall')['mean'], limits=(95,))}%' for a in ARMS])}." for r in low) + " The numbers are reported. They are no answer to the questions.")
    yield (f"*Ahead* means: more right pairs, less the reversed ones, and the registered interval of the difference lies wholly on this side of 0. Registered intervals are of {100 * d['level']:g}%, because five questions at two rates are ten claims. All others on this page are of 95%. Shares are means over the twelve lines, differences are in points.\n\n"
           "*Not without* names every kind without which the interval would not lie on the same side of 0, in question 3 of one half. It also names two kinds together if the interval needs one of them: *denied* and *out of date*, which the word \"now\" tells apart, and in question 4 *denied* and *wish*, where practice and test share a word. The *log odds* are the same difference in a number that hardly moves if an arm merely takes all news more or less readily. "
           "The chance of at least one false claim among the ten is at most 5%, as far as each number behaves like independent draws from a normal distribution over the lines. Not covered by that are the condition on recall, what stands beside a verdict, and that the questions were chosen after the numbers of guard and of the written facts were known. "
           "If the differences of the lines spread by 10 points, a difference has to be 13 points to be shown in 80% of such studies.")
    for q in ASKED:
        yield from question(d, q)
    yield "![Right minus reversed pairs of broad practice, guard, control and the written facts, in the six new and the two old kinds, one dot per line](pairs.svg)"
    yield "Everything from here to the forecasts is reported without a verdict."
    yield from also_reported(d)
    yield forecasts(d)
    yield line_by_line(d)
    yield (f"## Blind reading\n\n{sum(SAMPLE.values())} answers of the new adapters drawn at random with a fixed seed, {SAMPLE['C']} to the questions of E12 about stored facts, {SAMPLE['A']} about facts of group A and {SAMPLE['trios']} of the trios, read and sorted by the lead (an AI model) before the evaluation. The lead saw no arm, rate or line, and not what the program says.\n\n{audit.strip()}")
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield "## What cannot be concluded\n\nNothing in this list follows from the results above:\n\n" + "\n".join(f"- {x}" for x in NOT)
    yield ("## How to check\n\nNeeds Python with numpy and no model. `check/data` is built as in [How to check our numbers](../../docs/check.md), where the rest stands, too:\n\n"
           "    cp -r check/data check/data15\n    for s in build_cure build_guard build_broad; do python -m slad.$s check/data15 1 2 3 4 5 6 7 8 9 10 11 12; done\n    for e in E12 E15; do mkdir -p check/$e; tar xf results/$e/raw.tar.xz -C check/$e; done\n"
           "    python -m slad.broad evaluate check/data15 check/E12/answers check/E15/runs check/E15/answers check/E15.json\n    python second/broad.py check/data15 check/E12/answers check/E15/runs check/E15/answers check/E15-second.json\n    python -m second.compare_broad check/E15.json check/E15-second.json\n\n"
           f"Before the new numbers the program computes {d['published numbers that came out again']:,} published numbers of E12 once more, and stops if one differs by more than 0.000000001. " + (f"Without a result: {', '.join(gone)}." if gone else "Both rates have a result."))
    yield ("## Files\n\n`broad.json`: all numbers of this page and many more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card; `compare.txt`: every difference between the two. "
           "`audit/`: the answers of the blind reading and both labels. `raw.tar.xz`: all answers of the new arms and the records of their trainings. `trial/`: the technical trial. `pairs.svg`, `kinds.svg`: the pictures.")


def forecasts(d):
    """What the lead expected, beside what came."""
    came = lambda r, q, want: GONE if (v := verdict(d, r, q)) is None else "not measurable" if v == UNLEARNT else "came out" if v == want else "did not"
    head, of = ("", *(x for r in RATES for x in (f"{r}: predicted", "measured"))), {"H": (LEFT_OUT, "U"), "K": (DONE, "U"), "P(broad)": (DONE, "P")}
    return ("## Forecasts, written before the run\n\nBy the lead, in the card. Right minus reversed pairs in percent:\n\n" + table(head, [(name, *(x for r, v in zip(RATES, some, strict=True) for x in (str(v), mean(number(d, r, *of[name]), sign="") if there(d, r, DONE) else GONE))) for name, some in SHARES.items()])
            + "\n\nChances in percent that a verdict would come out:\n\n" + table(tuple("what came" if x == "measured" else x for x in head), [(f"{q}. {want}", *(x for r, v in zip(RATES, some, strict=True) for x in (str(v), came(r, q, want)))) for (q, want), some in CHANCES.items()]))


def line_by_line(d):
    x = d["line by line"]
    lines = list(next(iter(x.values())))
    row = lambda name, way, key: (name, *(f"{100 * x[way][n][key]:.1f}" for n in lines)) if way in x else (name, *[GONE] * len(lines))
    rows = [y for r in RATES for y in (row(f"{r}, H", f"{r}, H", "mean: net"), row(f"{r}, K", f"{r}, K", "mean: net"), row(f"{r}, U(guard)", f"{r}/guard", "unpractised: net"), row(f"{r}, U(control)", f"{r}/control", "unpractised: net"),
                                       row(f"{r}, P(broad)", f"{r}, P", "mean: net"), row(f"{r}, P(guard)", f"{r}/guard", "practised: net"))]
    return "## Line by line\n\nRight minus reversed pairs in percent. The verdicts rest on these numbers, except those of control:\n\n" + table(("", *map(called, lines)), [*rows, row("U(written facts)", WRITTEN, "unpractised: net")])


# ---------------- the pictures

def draw(out, title, names, panels, notes, step=25, left=210, width=296):
    """Panels side by side with the same rows. names: (words, is it a heading). panels: (title, rows of the strip, words in the row of a heading, what is marked at one half)."""
    top, bottom = 46, 46 + step * len(names)
    svg = Svg(960, bottom + 50 + 16 * len(notes), title)
    ends = [v for _, rows, *_ in panels for some, _ in rows if not isinstance(some, str) for v in some] or [0, 1]
    low = max(-1, min(0, math.floor(4 * min(ends)) / 4))
    ticks = [k / 4 for k in range(round(4 * low), 5)] if low > -.5 else [k / 2 for k in range(math.floor(2 * low), 3)]
    for n, (words, heading) in enumerate(names):
        if heading and n:
            svg.line(16, top + step * n, 944, top + step * n, AXIS)
        svg.text(16 if heading else 32, top + step * (n + .5) + 4.5, words, weight=600 if heading else 400)
    for k, (head, rows, words, mark) in enumerate(panels):
        x = left + k * (width + 84)
        strip(svg, x, top, width, head, rows, low, 1, ticks, share, step=step, mark=HALF if mark else None, mark_text=mark)
        for n, text in words.items():           # last, with a white edge, so that no line of the grid runs through the words
            svg.parts.append(f'<text x="{x}" y="{top + step * (n + .5) + 4.5:.1f}" font-size="12" fill="{INK}" stroke="{PAPER}" stroke-width="6" paint-order="stroke">{text}</text>')
    for n, text in enumerate(notes):
        svg.text(16, bottom + 56 + 16 * n, text, 12, SOFT)
    svg.save(out)


DOTS = "Right minus reversed pairs, in percent of all pairs of stored facts (C). Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval."


def pictures(d, folder):
    """The first: everybody in the new and in the old kinds. The second: every new kind by itself."""
    x, blank = d["line by line"], " "
    values = lambda way, key: [float(t[key]) for t in x[way].values()] if way in x else GONE
    kinds_of = {LEFT_OUT: "broad practice, left out", DONE: "broad practice, practised", "guard": WHO["guard"], "control": WHO["control"]}
    colour = {LEFT_OUT: BLUE, DONE: LIGHT, "guard": GRAY, "control": SOFT, WRITTEN: SOFT}
    order = [y for r in RATES for y in ((r, None), *((r, w) for w in kinds_of))] + [(None, WRITTEN)]
    of = lambda r, w, s: blank if w is None else "both arms practised these two" if (w, s) == (LEFT_OUT, "P") else values(f"{r}, {PIECE[w, s]}", "mean: net") if w in (LEFT_OUT, DONE) else values(way_of(r, w), f"{SETS[s]}: net")
    said = lambda q: {n: f"{q}. {verdict(d, r, q) or GONE}" for n, (r, w) in enumerate(order) if w is None}
    draw(folder / "pairs.svg", "Right minus reversed pairs of broad practice, guard, control and the written facts, in the six new and in the two old kinds of news", [("Facts written in the prompt" if w == WRITTEN else f"Peak rate {r}" if w is None else kinds_of[w], w in (None, WRITTEN)) for r, w in order],
         [(head, [(of(r, w, s), colour.get(w, SOFT)) for r, w in order], said(q), mark) for head, s, q, mark in (("The six new kinds", "U", "1", "half of the pairs"), ("The two old kinds", "P", "5", ""))],
         [DOTS, "In capitals the verdicts of question 1 (broad practice in the kinds that were left out, against guard) and of question 5 (the loss against guard).", "They rest on the difference inside each line, not on whether two bars overlap. What has to be read with them stands in the table of the verdicts."])
    rows = [y for k in NEW for y in ((k, None), *((k, a) for a in (LEFT[k], DID[k], "guard")))]
    words = lambda k, a: KIND[k].capitalize() if a is None else f"{a}, {'left it out' if a == LEFT[k] else 'practised it'}" if a in ARMS else WHO[a]
    draw(folder / "kinds.svg", "Right minus reversed pairs in every new kind of news: the arm that left it out, the arm that practised it, and guard", [(words(k, a), a is None) for k, a in rows],
         [(f"Peak rate {r}", [(blank if a is None else values(f"{r}/{a}", f"{k}: net"), BLUE if a == LEFT[k] else LIGHT if a == DID[k] else GRAY) for k, a in rows], {}, "") for r in RATES], [DOTS, "No rule compares the kinds or the rates."], step=22)


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.exists() else ""
    d = json.loads(words(folder / "broad.json"))
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), registered(f"E15-{RATES[0]}")["settings"])) + "\n"
    said, sys.stdout = sys.stdout, sys.stderr
    pictures(d, folder)
    said.write(text)


if __name__ == "__main__":
    main()
