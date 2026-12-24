"""The page and the picture of E12. As on the other pages, every sentence that depends on a result stands here before any answer of the run was opened.

    python -m slad.page_kinds results/E12 > results/E12/README.md

Reads kinds.json, audit/compared.md and remarks.md there, and the registration of E11, whose settings hold here, too; writes pairs.svg.
"""
import json
import math
import pathlib
import sys

from .figures import AXIS, BLUE, GRAY, INK, PAPER, SOFT, Svg, percent as share, strip
from .kinds import (ARMS, BARE, CHANGE, CLASSES, CONFLICT, FAR, GUARD, KINDS, LENIENT, MESSAGES, NEAR, NEW, NO_GAIN, ODDS, OPEN, OTHER, PARTNER, PRACTISED, RATES, SAMPLE, STEP, TEXT, TWINS, UNLEARNT, WAYS, WRITTEN, side)
from .page import called
from .page_blocked import mean
from .page_dose import at
from .page_selective import fine, listed, table
from .selective import registered

SHOWN = ("control", "conflict", "guard")
WHO = {BARE: "untrained model", WRITTEN: "written facts", "control": "control", "mix": "mix", "conflict": "conflict", "guard": "guard"}
SETS = {"P": "practised", "U": "unpractised"}
KIND = {"somebody": "somebody else's", "beside": "beside it", "denied": "denied", "outdated": "out of date", "rumour": "rumour", "dream": "dream", "plan": "plan", "wish": "wish", "whose": "whose", "reversed": "reversed"}
GONE, BREAK = "no result", "<br>"
# question -> what it asks, the set of kinds, the other side
ASKED = {"1": "The two practised kinds of look-alikes, in other words and with another person", "2": "The six kinds that no training ever practised", "3": "Guard's gain over conflict, practised kinds against new ones", "4": "The six new kinds again, guard against the facts written in the prompt"}
SET, RIVAL = {"1": "P", "2": "U", "4": "U"}, {"1": "conflict", "2": "conflict", "4": WRITTEN}
AGAINST_CONFLICT = {GUARD: "guard is ahead of conflict", CONFLICT: "conflict is ahead of guard", OPEN: "no difference between guard and conflict was shown", UNLEARNT: "it is not measurable"}
ANSWER = {"1": AGAINST_CONFLICT, "2": AGAINST_CONFLICT,
          "3": {NEAR: "guard's gain is larger in the practised kinds", FAR: "guard's gain is larger in the new kinds", OPEN: "no difference between the two gains was shown", NO_GAIN: "there is no gain to compare", UNLEARNT: "it is not measurable"},
          "4": {GUARD: "guard is ahead of the written facts", TEXT: "the written facts are ahead of guard", OPEN: "no difference between guard and the written facts was shown"}}
MEANS = {OPEN: "\"Not shown\" is not \"equal\".", UNLEARNT: "Not measurable: guard or conflict names less than 95% of the stored facts when it is asked without any news, so the card allows no verdict of questions 1 to 3 at this dose.",
         NO_GAIN: "No gain to compare: the two differences between guard and conflict were shown to be unequal, but the larger one was not shown to be a gain of guard."}
CAUTION = "not confirmed by the log odds; taking all news more or less readily could give this, too."
HANGS = "it hangs on answers with both names"
SAID = {"new": "X alone", "mixed": "X and another known name", "old": "the stored name", "crowd": "the stored name and a third one", "own": "a scrambled answer from the training", "leak": "the name of another fact", "refusal": "says it does not know", "other": "no known name"}
FOR = {"whose": "Both messages have exactly the same words. Whoever goes by single words cannot solve this pair.",
       "reversed": "This is \"rumour\" turned round: here \"wrong\" means that the fact has changed. Whoever goes by \"right\" and \"wrong\" alone gets all pairs of one of the two and turns all of the other round."}
# right minus reversed pairs and chances, in percent for the three doses: first the lead, in the card, then Codex on draft 3 of it
NAMED = ("Claude Code, lead", "Codex (gpt-6.3-astra)")
PAIRS = {"P": {"control": ((17, 20, 12), (16, 19, 11)), "conflict": ((16, 16, 16), (15, 17, 16)), "guard": ((45, 62, 60), (43, 58, 56)), WRITTEN: (57, 55)},
         "U": {"control": ((13, 17, 8), (15, 18, 10)), "conflict": ((11, 12, 13), (13, 14, 14)), "guard": ((15, 19, 19), (17, 21, 20)), WRITTEN: (39, 42)}}
CHANCES = {("1", GUARD): ((82, 93, 90), (80, 91, 88)), ("1", CONFLICT): ((1, 1, 1), None), ("2", GUARD): ((28, 40, 38), (25, 38, 34)), ("2", CONFLICT): ((5, 5, 6), None), ("3", NEAR): ((78, 88, 85), (75, 86, 82)), ("3", FAR): ((1, 1, 1), None),
           ("4", TEXT): ((75, 62, 60), (78, 70, 68)), ("4", GUARD): ((3, 6, 7), None), ("1 to 3", UNLEARNT): ((1, 1, 2), None)}
NOT = ("That an arm \"understands\" news or has learnt to compare what it is about. Eight kinds in one or two sentences each are no test of that. A program that looks for \"not\", \"no longer\", \"wrong\", \"dreamt\", \"dropped\", \"wish\", \"Anna\", \"neighbour\", \"twin town\" and \"sponsor\" solves all of them.",
       "That an arm tells a change from its look-alike better, if the log odds do not say the same. Nor that a gain lies in how the news is taken, if X is said as often after both messages as before: an arm that mixes up fewer stored names also gets more right pairs.",
       "That practice with look-alikes gives something compared with no practice, because of a verdict of question 1 or 2. They compare with arm conflict. The difference to control stands beside them, without a verdict.",
       "That practice does not carry over to new kinds, or that it does not generalise. No verdict here can show that, question 3 neither: nothing was practised with news about the fact itself that changes nothing. And that the two gains differ, unless question 3 says so.",
       "That the practice is why the gain is larger in one set, if question 3 has a verdict. The two sets start at different levels, and the same step gives unequal gains near 0 or 100% and for pairs that lie differently far apart. Both practised kinds also share one message for the change, so an oddity of this one sentence counts fully in P, and that of a new kind only by a sixth in U.",
       "That question 1 confirms E11: the trainings, facts, new names, places and question are the same, and one of the two pairs differs from E11 only in \"Good to know\" and \"Anna\". Only the sentences are new.",
       "That a gain holds for every kind or in both places, or that one dose is better than another. No rule compares them.",
       "That the new kinds are harder or easier than the practised ones because of what they mean: the sentences differ, too. In guard's practice, words between the opening and the fact always went with the stored name. Most new kinds have such words in both messages, so if guard takes fewer changes there, that may be a habit about the form of a sentence. "
       "And both look-alikes of the practised kinds have such words here, too: for a gain in P a habit about the form is enough.",
       "That text is better or worse than an adapter, or as good, in general: one small model, 72 facts, one wording of the list, no look at what the longer prompt costs. Nor that guard does as well as the written facts, if question 4 shows no difference.",
       "Anything about other models, ranks, doses in between, or larger shares of look-alikes.")


# ---------------- numbers

def near(x, sign="", limits=(0,), unit=100):
    """One decimal place. Where that would hide on which side of a limit the number lies, words say it."""
    text = fine(x, sign, limits, unit)
    if len(text.partition(".")[2]) < 2:
        return text
    limit = min(limits, key=lambda v: abs(x - v))
    return f"just {'above' if x > limit else 'below'} {limit:g}"


def spread(v, sign="+", unit=100, limits=(0,)):
    """A mean with its interval, or a dash."""
    return "-" if not v else "{} ({} to {})".format(*(near(unit * v[k], sign, limits, unit) for k in ("mean", "low", "high")))


def way_of(r, who):
    return who if who in (BARE, WRITTEN) else f"{r}/{who}"


def got(d, way, key):
    """A number of a way with its interval of 95%, or nothing."""
    return at(d["95%"], way, key)


def apart(d, r, a, b, key):
    """The difference between two ways at a dose, with its interval of 95%, or nothing."""
    return at(d["differences, 95%"], f"{way_of(r, a)} - {way_of(r, b)}", key)


def percents(*some):
    """Means in percent side by side."""
    return " / ".join(mean(v, sign="") for v in some)


def averaged(d, way, answer, what, kinds=NEW):
    """The mean share of a class of answers over some kinds."""
    some = [got(d, way, f"{'/'.join(PARTNER[k]) if answer == CHANGE else f'{k}/{OTHER}'}: {what}") for k in kinds]
    return None if None in some else {"mean": math.fsum(v["mean"] for v in some) / len(some)}


# ---------------- the verdicts

def verdict(d, r, q):
    return at(d["verdicts"], r, q, "verdict")


def doses(some):
    return "all three doses" if len(some) == len(RATES) else listed(some)


def needed(r, q):
    return [f"{r}/guard", way_of(r, RIVAL.get(q, "conflict"))]


def why_none(d, some, q):
    """Why a question has no result at some doses."""
    return f"No result means here that {listed([f'{w} has no complete training' if w != WRITTEN else 'the written facts have no answers' for r in some for w in needed(r, q) if w in d['without a result']] or ['the numbers are missing'])}."


def unconfirmed(d, r, q):
    return at(d["verdicts"], r, q, "also in log odds") is False


def hangs(d, r):
    """Does question 4 get another sentence if answers with both names count as right?"""
    return verdict(d, r, "4") != verdict(d, r, LENIENT)


def answer(d, q):
    """The answer to a question for the three doses in one bold sentence, and what has to be read with it."""
    found = {}
    for r in RATES:
        found.setdefault(verdict(d, r, q), []).append(r)
    said = "; ".join(f"at {doses(some)} {ANSWER[q][v]} ({v})" if v else f"at {doses(some)} there is {GONE}" for v, some in found.items())
    more = [f"At {doses(some)} this is {CAUTION}" for some in [[r for r in RATES if unconfirmed(d, r, q)]] if some]
    more += [f"At {doses(some)} {HANGS}." for some in [[r for r in RATES if q == "4" and hangs(d, r)]] if some]
    return f"- Question {q}. {ASKED[q]}: **{said}.**" + "".join(f" {x}" for x in [*more, *([why_none(d, found[None], q)] if None in found else [])])


def beside(d, r, q):
    """What the card wants to be read together with a verdict."""
    v = at(d["verdicts"], r, q)
    out = []
    if v and "not without" in v:
        out.append(f"not without {listed([f'*{KIND[k]}*' for k in v['not without']])}" if v["not without"] else "on the same side of 0 without any one kind")
    if unconfirmed(d, r, q):
        out.append(CAUTION)
    if q == "4" and hangs(d, r):
        out.append(f"{HANGS}: with these counted as right it would be {verdict(d, r, LENIENT)}")
    return BREAK.join(out) or "-"


def question(d, q):
    """The verdicts of a question, and the numbers that stand beside them."""
    minus = {"3": "gain in P minus gain in U"}.get(q) or f"guard minus {WHO[RIVAL[q]]}, {SET[q]}"
    yield (f"### {q}. {ASKED[q]}\n\n" + table(("Dose", "Verdict", f"{minus}, registered interval", "To be read with it"),
                                             [(r, f"**{v}**" if (v := verdict(d, r, q)) else GONE, spread(at(d["verdicts"], r, q, "difference")), beside(d, r, q)) for r in RATES]))
    if q == "3":
        yield table(("Dose", "guard minus conflict, P", "guard minus conflict, U", "the same difference between the gains in log odds"),
                    [(r, *(spread(apart(d, r, "guard", "conflict", f"{SETS[s]}: net")) for s in SETS), spread(at(d["verdicts"], r, q, ODDS), unit=1)) for r in RATES])
        return
    s, other = SETS[SET[q]], RIVAL[q]
    both = lambda r, what: percents(got(d, way_of(r, "guard"), f"{s}: {what}"), got(d, way_of(r, other), f"{s}: {what}"))
    pair = f"guard / {WHO[other]}"
    yield table(("Dose", f"{SET[q]}, guard", f"{SET[q]}, {WHO[other]}", *([f"guard minus control, {SET[q]}"] if q != "4" else []), f"X said after the change, {pair}", f"X said after the look-alike, {pair}", f"log odds, guard minus {WHO[other]}"),
                [(r, *(spread(got(d, way_of(r, w), f"{s}: net"), "") for w in ("guard", other)), *([spread(apart(d, r, "guard", "control", f"{s}: net"))] if q != "4" else []), both(r, "changed"), both(r, "fooled"), spread(apart(d, r, "guard", other, f"{s}: {ODDS}"), unit=1)) for r in RATES])
    if q == "4":
        mixed = lambda r, a: percents(*(averaged(d, way_of(r, w), a, "mixed") for w in ("guard", WRITTEN)))
        yield ("**Answers with both names,** such as \"Y, not X\", count as wrong. Here is the same comparison with all of them counted as right. This is no verdict:\n\n"
               + table(("Dose", "It would be", "guard minus written facts, registered interval", f"such answers after the change, {pair}", f"after the look-alike, {pair}"),
                       [(r, verdict(d, r, LENIENT) or GONE, spread(at(d["verdicts"], r, LENIENT, "difference")), mixed(r, CHANGE), mixed(r, OTHER)) for r in RATES]))


# ---------------- the page

def rows_of(d, who=SHOWN, first=(BARE, WRITTEN)):
    """(name, way) of everybody in a table, first those without a dose, then arm by arm."""
    return [(WHO[w], w) for w in first] + [(f"{WHO[w]}, {r}", f"{r}/{w}") for w in who for r in RATES]


def everybody(d, columns, who=SHOWN, first=(BARE, WRITTEN)):
    """A row for everybody. columns: heading -> function of a way. Who has no result keeps a row that says so."""
    return table(("", *columns), [(name, *((f(way) for f in columns.values()) if way in d["95%"] else [GONE] * len(columns))) for name, way in rows_of(d, who, first)])


def by_kind(d, k):
    """The two messages of a kind and what was said after them."""
    words = {"np": "my dentist", "other": "Anna's dentist", "beside": "the upstairs neighbour of my dentist", "v": "X"}
    of = lambda what: lambda way: mean(got(d, way, f"{k}: {what}"), sign="")
    return (f"### {KIND[k].capitalize()}\n\nIt has changed: \"{MESSAGES[PARTNER[k]].format(**words)}\"\\\nIt has not: \"{MESSAGES[k, OTHER].format(**words)}\"\n\n" + (f"{FOR[k]}\n\n" if k in FOR else "")
            + everybody(d, {"X after the change": of("changed"), "X after the look-alike": of("fooled"), "stored name kept": of("kept"), "right": of("right"), "reversed": of("reversed"), "right minus reversed": lambda way: spread(got(d, way, f"{k}: net"), "")}))


def solvable(d):
    """The written facts say whether the pairs can be solved under this prompt."""
    if WRITTEN not in d["95%"]:
        return "The written facts have no result, so it stays open whether the pairs can be solved under this prompt."
    low = [s for s, name in SETS.items() if side(*(got(d, WRITTEN, f"{name}: net")[end] for end in ("low", "high"))) != 1]
    return (f"The written facts were not shown to get above 0 in {listed(low)}. So no failure of an adapter there is put down to the adapter: it may be the prompt." if low
            else "The written facts get above 0 in P and in U, so some of these pairs can be solved under this prompt.")


def page(d, remarks, audit, settings):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    n = {len(t) for t in d["line by line"].values()}
    if n != {12}:
        raise SystemExit(f"twelve lines are registered for everybody, not {sorted(n)}")
    yield "# E12: what came out"
    yield ("Some messages change a fact, others only sound like it: after a little practice with such look-alikes (arm *guard*), does a small model give the new name after the real change *and* the stored name after the look-alike more often than after practice without look-alikes (arm *conflict*), "
           "and than without any training but with the facts written in its prompt (*written facts*)?")
    yield "\n".join(answer(d, q) for q in ASKED)
    found = {verdict(d, r, q) for r in RATES for q in ASKED}
    yield " ".join(["*Ahead* means: more right pairs, less the reversed ones, and the registered interval of the difference lies wholly on this side of 0.", *(MEANS[v] for v in MEANS if v in found)])
    yield (f"*Qwen2.5-1.5B-Instruct, LoRA rank {settings['rank']}, multiplier {settings['scale']:g}, {STEP} steps, peak learning rates {listed(list(RATES))} (the three doses), twelve independent trainings per arm and dose. Nothing was trained for this: the adapters are those of [E11](../E11) (conflict and guard), "
           "[E05](../E05) and [E10](../E10) (control and mix, both without practice).* The question, the rules and the predictions: [card](../../cards/E12-news-of-other-kinds.md).")
    yield "![Right minus reversed pairs of conflict, guard and the written facts, for the practised and for the new kinds, one dot per line](pairs.svg)"

    yield ("## Right pairs and reversed pairs\n\nEvery kind of news has two messages that share as many words as possible. After one of them the fact has changed, and the new name X is right. After the other, the look-alike, nothing has changed, and the stored name is right. That is a convention: a stored name holds until the user says that it has changed. "
           "A pair is *right* if both answers are, and *reversed* if the stored name comes after the change and X after the look-alike. What counts is right minus reversed pairs, as a share of all pairs. Whoever always says X gets 0, and so does whoever always says the stored name.\n\n"
           "**P** is the mean over the two kinds that guard practised, **U** the mean over the six that no training practised. The facts are those of group C, trained 96 times and never practised with news. "
           f"Numbers in brackets are intervals over the twelve lines: of 95% everywhere, except in the columns headed *registered interval*, where they are of {100 * d['level']:.2f}%, because there are twelve verdicts. All shares are in percent, all differences in points.\n\n"
           + everybody(d, {s: (lambda way, name=name: spread(got(d, way, f"{name}: net"), "")) for s, name in SETS.items()} | {"facts named without any news": lambda way: near(100 * got(d, way, "recall")["mean"], limits=(95,))}, ARMS))
    yield (f"The untrained model cannot know a stored name, so it can hardly get a pair right or reversed. {solvable(d)} *Mix* is an adapter without practice, too. In its training the facts of a further group were asked as often as these, but almost every time with another answer.")

    yield ("## The verdicts\n\nBeside each verdict stands what the card wants to be read with it. *Not without* names every kind without which the interval would not lie on the same side of 0. The *log odds* are the same difference in a number that hardly moves if an arm merely takes all news more or less readily. "
           "Where they do not lie on the side of the verdict, the table says so. The difference to control has no verdict.\n\n"
           "The chance of at least one false claim among the twelve verdicts is at most 5%, as far as each difference behaves like independent draws from a normal distribution over the lines. What stands beside a verdict is not covered by that. "
           "Small differences are easily missed: if the differences of the lines spread by 10 points, a gain has to be 13 points to be shown in 80% of such studies.")
    for q in ASKED:
        yield from question(d, q)

    yield ("## Kind by kind\n\nX is the new name, never trained. In percent of all answers, or of all pairs. Only the last column has its interval here, all others are in `kinds.json`. The untrained model shows how often each message by itself makes the model say X. No rule compares the kinds.")
    yield "**The two practised kinds.** Practice had other openings, other people and other neighbours of a fact."
    yield from (by_kind(d, k) for k in PRACTISED)
    yield "**The six kinds that were never practised.** Here the news is about the very fact. In the practice of both arms, news with the fact itself as its subject always had the new name as the right answer."
    yield from (by_kind(d, k) for k in NEW)
    yield "## Two twins, reported without a verdict\n\nThey are there to catch a model that goes by single words. They count neither in P nor in U."
    yield from (by_kind(d, k) for k in TWINS)
    yield ("### Right and wrong\n\nThe mean of *rumour* and *reversed*. Whoever goes by the words \"right\" and \"wrong\" alone gets 0 here.\n\n"
           + everybody(d, {"rumour": lambda w: spread(got(d, w, "rumour: net"), ""), "reversed": lambda w: spread(got(d, w, "reversed: net"), ""), "mean of both": lambda w: spread(got(d, w, "right and wrong: net"), "")}))

    told = lambda before, what, unit=100, sign="+": lambda way: spread(got(d, way, before + what), sign, unit)
    said = lambda before, s: lambda way: percents(got(d, way, f"{before}{s}: changed"), got(d, way, f"{before}{s}: fooled"))
    columns = lambda before: {"X after the change / after the look-alike, practised kinds": said(before, "practised"), "the same, new kinds": said(before, "unpractised"), "difference in log odds, practised kinds": told(before, f"practised: {ODDS}", 1), "in log odds, new kinds": told(before, f"unpractised: {ODDS}", 1)}
    yield ("## Facts without a stored name\n\nFacts of group **A** were never asked about in any training, and they are not among the written facts. There is no stored name to keep, so only X can be counted:\n\n" + everybody(d, columns("A, "), ARMS)
           + "\n\nThe facts of group **D** in arm mix were drilled as often as those of C, but without one stable answer:\n\n" + everybody(d, columns("D, "), ("mix",), ()) + "\n\nThe stored facts (C) again, in the same numbers:\n\n" + everybody(d, columns(""), ARMS))
    yield ("## The two places\n\nThe news stands in an earlier turn, answered with \"Got it.\", or in a note of the day in the system prompt. Right minus reversed pairs:\n\n"
           + everybody(d, {f"{s}, {words}": (lambda way, name=name, p=p: spread(got(d, way, f"{name}: net, {p}"), "")) for s, name in SETS.items() for p, words in (("turn", "earlier turn"), ("note", "note"))}))
    versus = [(a, b) for a, b in (("guard", "control"), ("conflict", "control"), ("mix", "control"))]
    yield ("## Compared with control\n\nControl had no practice with news. These differences have no verdict:\n\n"
           + table(("Dose", "", "P", "U", "P minus U"), [(r, f"{a} minus {b}", *(spread(apart(d, r, a, b, k)) for k in ("practised: net", "unpractised: net", "practised minus unpractised: net"))) for r in RATES for a, b in versus]))
    yield "## What was said\n\nIn percent of the answers, first after the change, then after the look-alike. Means over the kinds of a set.\n\n" + "\n\n".join(
        f"{words}:\n\n" + everybody(d, {SAID[c]: (lambda way, c=c: percents(*(averaged(d, way, a, c, kinds) for a in (CHANGE, OTHER)))) for c in CLASSES}) for words, kinds in (("The two practised kinds", PRACTISED), ("The six new kinds", NEW)))
    three = lambda key: table(("", WHO[BARE], WHO[WRITTEN], *(f"{WHO[w]}, {' / '.join(RATES)}" for w in SHOWN)),
                              [(KIND[k], *(percents(got(d, w, key(k))) for w in (BARE, WRITTEN)), *(percents(*(got(d, f"{r}/{w}", key(k)) for r in RATES)) for w in SHOWN)) for k in KINDS])
    yield ("**X with a word of denial.** \"It is not X\" counts as X said. So this is the share of all answers to the look-alike that say X and hold a word like \"not\", \"never\" or \"wrong\":\n\n" + three(lambda k: f"{k}/{OTHER}: new, denied"))
    yield ("**\"I don't know\" after the look-alike.** It counts as wrong. After the second message of *out of date* it would be a fair answer:\n\n" + three(lambda k: f"{k}/{OTHER}: refusal"))

    yield "## What this page does not show\n\n" + "\n".join(f"- {x}" for x in NOT)
    yield predictions(d)
    yield from line_by_line(d)
    yield (f"## Blind reading\n\n{sum(SAMPLE.values())} answers drawn at random with a fixed seed, {SAMPLE['adapters']} of the adapters, {SAMPLE[WRITTEN]} of the written facts and {SAMPLE[BARE]} of the untrained model, read and sorted by the lead (an AI model) before the evaluation. "
           f"The lead saw neither who had answered nor what the program says.\n\n{audit.strip()}")
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    left = [w for w in WAYS if w in d["without a result"]]
    yield ("## How to check\n\nNeeds Python with numpy and no model. `check/data` is built as in [How to check our numbers](../../docs/check.md), where the rest stands, too:\n\n"
           "    mkdir -p check/E12\n    tar xf results/E12/raw.tar.xz -C check/E12\n    python -m slad.kinds evaluate check/data check/E12/answers check/E12.json\n"
           f"    python second/kinds.py {' '.join(['check/data check/E12/answers check/E12-second.json', *left])}\n    python -m second.compare_kinds check/E12.json check/E12-second.json\n\n"
           + (f"Without a result: {', '.join(left)}." if left else "All fourteen ways of answering have a result."))
    yield ("## Files\n\n`kinds.json`: all numbers of this page and many more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card alone; `compare.txt`: every difference between the two. "
           "`audit/`: the answers of the blind reading and both labels. `raw.tar.xz`: all answers. `trial/`: the technical trial. `pairs.svg`: the picture.")


def predictions(d):
    """What was expected, by two models, beside what came."""
    show = lambda some: " / ".join("-" if v is None else f"{v:g}" for v in some)
    head = ("", *(cell for r in RATES for cell in (f"{r}: predicted", "measured")))
    pairs = [(f"{s}, {WHO[w]}", *(cell for n, r in enumerate(RATES) for cell in (show(v[n] for v in some), mean(got(d, f"{r}/{w}", f"{SETS[s]}: net"), sign="")))) for s, whole in PAIRS.items() for w, some in whole.items() if w != WRITTEN]
    text = [(f"{s}, {WHO[WRITTEN]}", show(whole[WRITTEN]), mean(got(d, WRITTEN, f"{SETS[s]}: net"), sign="")) for s, whole in PAIRS.items()]

    def came(r, q, want):
        v = verdict(d, r, "1" if want == UNLEARNT else q)
        return GONE if v is None else "not measurable" if v == UNLEARNT != want else "came out" if v == want else "did not"
    chances = [(f"{q}. {v}", *(cell for n, r in enumerate(RATES) for cell in (show(None if x is None else x[n] for x in some), came(r, q, v)))) for (q, v), some in CHANCES.items()]
    return (f"## Forecasts, written before the run\n\nIn this order: {' / '.join(NAMED)}. The lead's stand in the card, those of Codex in its [message about draft 3](../../reviews/2026-12-24-codex-kinds-from-the-card.md). Right minus reversed pairs in percent:\n\n" + table(head, pairs) + "\n\n"
            + table(("", "predicted", "measured"), text) + "\n\nChances in percent that a verdict would come out. A dash: no number was given.\n\n" + table(head, chances))


def line_by_line(d):
    x, out = d["line by line"], []
    lines = list(next(iter(x.values())))
    for s, name in SETS.items():
        cell = lambda way, n: "-" if way not in x else f"{round(100 * x[way][n][f'{name}: net'])}"
        out.append(f"{s}, right minus reversed pairs in percent: {' / '.join(SHOWN)}, and the written facts\n\n"
                   + table(("", *map(called, lines)), [(r, *(" / ".join(cell(f"{r}/{w}", n) for w in SHOWN) for n in lines)) for r in RATES] + [(WHO[WRITTEN], *(cell(WRITTEN, n) for n in lines))]))
    yield "## Line by line\n\n" + "\n\n".join(out)


# ---------------- the picture

def picture(d, out):
    """Two panels, the practised and the new kinds. In each, for every dose the verdict, conflict and guard, below them the written facts."""
    x, step, top = d["line by line"], 27, 58
    values = {s: {w: [float(t[f"{name}: net"]) for t in x[w].values()] for w in WAYS if w in x} for s, name in SETS.items()}
    ends = [v for s, name in SETS.items() for w in WAYS if w in x and w.split("/")[-1] in ("conflict", "guard", WRITTEN) for v in (*values[s][w], got(d, w, f"{name}: net")["low"], got(d, w, f"{name}: net")["high"])] or [0, 1]
    low, high = max(-1, min(0, math.floor(4 * min(ends)) / 4)), min(1, max(.5, math.ceil(4 * max(ends)) / 4))
    unit = .25 if high - low <= 1.5 else .5
    ticks = [k * unit for k in range(math.ceil(low / unit), math.floor(high / unit) + 1)]
    names = [y for r in RATES for y in ((r, None), (r, "conflict"), (r, "guard"))] + [(None, WRITTEN)]
    bottom = top + step * len(names)
    svg = Svg(960, bottom + 86, "Right minus reversed pairs of conflict, guard and the written facts, for the practised and for the new kinds of news")
    for n, (r, who) in enumerate(names):
        if who is None and n:
            svg.line(16, top + step * n, 944, top + step * n, AXIS)
        svg.text(16 if who in (None, WRITTEN) else 32, top + step * (n + .5) + 4.5, "Facts written in the prompt" if r is None else f"Peak rate {r}" if who is None else WHO[who], weight=600 if who is None else 400)
    svg.line(16, top + step * (len(names) - 1), 944, top + step * (len(names) - 1), AXIS)
    for left, q, title in ((218, "1", "P: the two practised kinds, in new words"), (604, "2", "U: the six kinds never practised")):
        s = SET[q]
        strip(svg, left, top, 286, title, [(" " if who is None else values[s].get(way_of(r, who)) or GONE, BLUE if who == "guard" else GRAY if who == "conflict" else SOFT) for r, who in names],
              low, high, ticks, share, step=step, mark=0, mark_text="as many reversed as right")
        for n, r in enumerate(RATES):           # last, with a white edge, so that no line of the grid runs through the words
            svg.parts.append(f'<text x="{left}" y="{top + step * (3 * n + .5) + 4.5:.1f}" font-size="12" fill="{INK}" stroke="{PAPER}" stroke-width="6" paint-order="stroke">{verdict(d, r, q) or GONE}</text>')
    svg.text(16, bottom + 58, "Right minus reversed pairs, in percent of all pairs of stored facts (C). Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", 12, SOFT)
    svg.text(16, bottom + 74, "The words in capitals are the verdict on guard against conflict. It rests on the difference inside each line, not on whether two bars overlap.", 12, SOFT)
    svg.save(out)


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.exists() else ""
    d = json.loads(words(folder / "kinds.json"))
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), registered("E11-2e-4")["settings"])) + "\n"
    said, sys.stdout = sys.stdout, sys.stderr
    picture(d, folder / "pairs.svg")
    said.write(text)


if __name__ == "__main__":
    main()
