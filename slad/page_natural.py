"""The page and the picture of E13. As on the other pages, every sentence that depends on a result stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_natural results/E13 > results/E13/README.md

Reads natural.json, audit/compared.md and remarks.md there, and the registrations of E05, whose rates hold here, too; writes trios.svg.
"""
import json
import pathlib
import sys

from .figures import AXIS, BLUE, GRAY, SOFT, Svg, strip
from .natural import APART, BARE, BOTH, CLOSE, CUT, FIXED, GUARD, KNOWS, LENIENT, LONGEST, LOST, MIX, NEW, NOTHING, OLD, OPEN, PRACTISED, RECALL, SAMPLE, SECOND, SENTENCES, SIDES, SIZES, STEP, STRICT, WRITTEN, ways_of
from .kinds import side
from .page import called
from .page_blocked import mean
from .page_dose import at
from .page_kinds import GONE, near, percents, spread
from .page_selective import listed, table
from .selective import CLASSES, OF_SIZE, PARTS, registered

SEVERAL, TOO_LONG = "hangs on answers with more than one name", "hangs on answers that were cut"
WHO = {FIXED: "adapters", MIX: "arm mix", GUARD: "arm guard", WRITTEN: "written facts", BARE: "untrained model"}
CELL = {OLD: "prompt of E07", "natural/brief": "natural words only", "update/free": "no order only", NEW: "natural prompt"}
ORDER = " / ".join(CELL.values())
AFTER = {"corr": "after the update", "helper": "after the helper", "friend": "after Mark's news"}
# question -> what it asks, the names of its two sides
ASKED = {"1": "Do the adapters get more trios right in the natural prompt than in the prompt of E07?", "2": "In the natural prompt, do the adapters get more or fewer trios right than the written facts?", "3": "In the natural prompt, do the adapters get less than half of the trios right?",
         "4": "In the natural prompt, does arm guard get more trios right than arm fixed, which had no practice?"}
PAIR = {"1": "natural prompt / prompt of E07", "2": "adapters / written facts", "3": "adapters", "4": "arm guard / arm fixed"}
SIDE = {"1": ("in the natural prompt", "in the prompt of E07"), "2": ("for the adapters", "for the written facts"), "3": ("for the adapters",), "4": ("for arm guard", "for arm fixed")}
ANSWER = {"1": ("the adapters get more trios right in the natural prompt than in the prompt of E07", "the adapters get more trios right in the prompt of E07 than in the natural prompt", "no difference between the two prompts was shown for the adapters. That is not the same as \"equal\""),
          "2": ("the adapters get more trios right than the written facts", "the written facts get more trios right than the adapters", "no difference between adapters and written facts was shown. That is not the same as \"equal\""),
          "3": ("in the natural prompt the adapters get more than half of the trios right", "in the natural prompt the adapters get less than half of the trios right", "it stays open whether the adapters get more or less than half of the trios right in the natural prompt"),
          "4": ("arm guard gets more trios right than arm fixed", "arm fixed gets more trios right than arm guard", "no difference between the two arms was shown. That is not the same as \"equal\"")}
UNTOLD = "the messages are not shown to be told apart better"
PART = "The prompt of E07 is a part of its low numbers"
HALVES = {"other words": "natural words with the order to be brief", "no order": "the words of E07 without the order"}         # the two halves of the change, each alone
LOW = {SEVERAL: "answers with more than one name", TOO_LONG: "answers that were cut", RECALL: "recall"}        # what can stand beside question 3
NOT_THE_ADAPTERS = ("Failing is not special to the adapters here: by the strict count the model with the facts in plain sight fails most trios, too, and was not shown to do better (written facts minus 50%: {}, interval of the verdicts). "
                    "That does not say that both are equal, that both fail for the same reason, or that the training adds nothing to it.")
# the first and the third verdict -> what they say together. {part}: PART, with UNTOLD if the rule wants it; {low}: what stands beside question 3
TOGETHER = {(SENTENCES["1"][0], SENTENCES["3"][1]): "{part}. Without that prompt most trios still fail by the strict count{low}. That does not say that the rest is due to the adapters: see the written facts and the untrained model.",
            (SENTENCES["1"][0], SENTENCES["3"][0]): "In natural words and without the order most trios are right. So the low numbers of E07 for this size hold for its prompt, and the page of E07 gets a line that says so. That does not say that the adapters handle news well in general.",
            (SENTENCES["1"][0], SENTENCES["3"][2]): "{part}. How much is left without that prompt stays open.",
            (OPEN, SENTENCES["3"][1]): "Taking both things away did not visibly help, and most trios fail in the natural prompt, too, by the strict count{low}. That does not say that the prompt does not matter, or that the natural prompt is no worse. Other words may help.",
            **{(SENTENCES["1"][1], x): "The suspicion against the prompt of E07 is wrong for these two changes together: with both, fewer trios are right by the strict count. That does not say which of the two did it, or that \"Update:\" is a good way to say it." for x in SENTENCES["3"]}}
ALONE = {("2", SENTENCES["2"][1]): "The same model gets more trios right when the facts stand as dated notes in front of the same questions. That does not say that text is better for every purpose.",
         ("2", SENTENCES["2"][0]): "The adapters do more than the text here. That does not say that they do well: see the share itself.",
         ("4", SENTENCES["4"][0]): "Practice with news in a few other words helps in this prompt, too, for facts that were not practised themselves. That does not say that it helps with every kind of news, in other sizes or at other learning rates.",
         ("4", SENTENCES["4"][1]): "In the natural prompt the practice does harm to the right trios. That does not say that E11 was wrong about the prompt of E07.",
         ("4", OPEN): "The gain of E11 was not shown in the natural prompt. That does not say that practice is useless here."}
NOT_THE_REASON = "these two parts of the prompt are not shown to be the reason why the untrained model takes X from Mark's news"
# right trios and recall in percent, and the chances of the verdicts: by the lead, in the card; by Codex, who wrote the second program from the card; by Gemini, who reviewed the card. Both had seen the lead's numbers
SHARES = {("adapters, prompt of E07", FIXED, f"{OLD}: {STRICT}"): ((2, 3, 3, 0), (1.7, 3.4, 3, .2), (2, 3, 3, 0)), ("adapters, natural prompt", FIXED, f"{NEW}: {STRICT}"): ((3, 6, 6, 5), (3.5, 7, 9, 4), (2, 5, 9, 11)),
          ("adapters, natural prompt, lenient count", FIXED, f"{NEW}: {LENIENT}"): ((4, 9, 10, 14), (5, 11, 15, 12), (3, 8, 15, 24)), ("written facts, natural prompt", WRITTEN, f"{NEW}: {STRICT}"): ((8, 25, 35, 50), (5, 18, 32, 46), (5, 18, 32, 56)),
          ("written facts, natural prompt, lenient count", WRITTEN, f"{NEW}: {LENIENT}"): ((15, 38, 50, 68), (11, 33, 51, 69), (11, 34, 55, 78)), ("arm guard, natural prompt, facts of C", GUARD, f"{NEW}: C, {STRICT}"): ((None, 55, None, None), (None, 49, None, None), (None, 48, None, None)),
          ("recall of the adapters, free system prompt", FIXED, "free: recall"): ((99, 100, 99, 94), (98, 99, 98, 91), (98, 99, 99, 91))}
CHANCES = {("1", SENTENCES["1"][0]): ((12, 20, 25, 30), (17, 31, 43, 38), (10, 22, 45, 62)), ("1", SENTENCES["1"][1]): ((3, 4, 5, 0), (4, 5, 6, .2), (6, 5, 3, 0)), ("2", SENTENCES["2"][1]): ((40, 72, 85, 92), (24, 61, 79, 90), (25, 68, 88, 95)),
           ("2", SENTENCES["2"][0]): ((4, 2, 1, 1), (7, 4, 3, 1), (8, 3, 1, 1)), ("3", SENTENCES["3"][1]): ((99, 98, 98, 97), (99.5, 99, 98, 98), (99, 98, 95, 90)), ("3", SENTENCES["3"][0]): ((0, 0, 0, 1), (.1, .2, .5, .5), (0, 0, 1, 2)),
           ("4", SENTENCES["4"][0]): ((None, 95, None, None), (None, 93, None, None), (None, 92, None, None)), ("4", SENTENCES["4"][1]): ((None, 0, None, None), (None, .5, None, None), (None, 1, None, None))}
NOT = ("That the prompt \"does not matter\", or that E07 is \"confirmed\", because no difference was shown. Two parts of one prompt were changed, in one way each.",
       "That the order to be brief, or the word \"Update:\", is the reason, because of a verdict of question 1. Both were changed there together. The two cells between them have no verdict.",
       "That the adapters tell the messages apart better, because of a verdict of question 1 alone.",
       "That the adapters fail because of their training, if the written facts or the untrained model fail in the same way.",
       "That the natural prompt is good because of the word MORE. The share itself stands beside it.",
       "That no natural way of talking would help. There is one sentence for each message, always right before the question.",
       "That text is a good or a bad memory in general, because of question 2. A program that first looks up the one fact that is asked for is not tested here.",
       "That an adapter \"understands\" whose news it is. A program that has the list of the stored names and looks for \"Mark\" and \"as a\" solves all natural trios.",
       "That larger models do better or worse, or that a verdict holds \"in most sizes\". No rule compares them.",
       "That the prompt of E07 here repeats E07 or E11 independently: adapters, facts and prompts are the same.",
       "That practice helps less in the natural prompt than in that of E07, because of a verdict of question 4. No claim compares the two gains.",
       "That these are results about E02 before E02 has its own: the written facts in the prompt of E07 with 1.5B are, word for word, the questions of its way `text` after these three messages, for all facts of C and D. The model, the kind of computer and the limit of the answers may differ. This page says that they were seen here first. "
       "The cards of E02 and E07 are closed and cannot change because of it.",
       "Anything about other models, ranks, learning rates, system prompts or languages.")


# ---------------- numbers

def got(d, size, way, key):
    """A number of a way with its interval of 95%, or nothing."""
    return at(d["95%"], size, way, key)


def apart(d, size, name, key):
    """A difference without a verdict, with its interval of 95%, or nothing."""
    return at(d["differences, 95%"], size, name, key)


def pct(v, limits=(0, 100)):
    return "-" if v is None else f"{near(100 * v['mean'], limits=limits)}%"


def verdict(d, size, q):
    return at(d["verdicts"], size, q, "verdict")


def four(d, size, way, key, unit=100):
    """A number in the four cells side by side."""
    some = [got(d, size, way, f"{c}: {key}") for c in CELL]
    return "-" if some == [None] * 4 else " / ".join(mean(v, unit, "") for v in some)


def rows_of(d, ways, facts=""):
    """(name, size, way) of everybody in a table, way by way. Who has no result keeps a row that says so."""
    return [(f"{WHO[w]}{facts}, {s}", s, w) for w in ways for s in SIZES if w in ways_of(s)]


def everybody(d, columns, ways=KNOWS, facts=""):
    """columns: heading -> function of size and way."""
    return table(("", *columns), [(name, *((f(s, w) for f in columns.values()) if at(d["95%"], s, w) else [GONE] * len(columns))) for name, s, w in rows_of(d, ways, facts)])


# ---------------- the verdicts

def sides(q, what):
    """The numbers of both sides of a question: way and key."""
    return [(way, f"{cell}: {facts}{what}") for way, cell, facts in filter(None, SIDES[q])]


def shares(d, s, q, what):
    """The share of every side, with words that say whose it is."""
    return listed([f"{pct(got(d, s, *side))} {name}" for side, name in zip(sides(q, what), SIDE[q], strict=False)])


def recounted(v, q, flag, count):
    """Which recounts give which other sentence."""
    where = lambda k: "" if q == "3" else " on both sides" if k == BOTH else f" only {SIDE[q][k == SECOND]}"
    return "; ".join(f"{count}{where(k)} it would be {v[flag]['recounts'][k]['verdict']}" for k in v[flag]["changed by"])


def flags(d, s, q):
    """Everything that a reader has to know beside a verdict, in the words of the card."""
    v = d["verdicts"][s][q]
    if some := v.get("not told apart better from"):
        yield f"{UNTOLD}. This is so for the update against {listed([{'helper': 'the helper', 'friend': 'the news about Mark'}[k] for k in some])}.{' X may only be taken less often.' if q == '1' else ''}"
    if v[SEVERAL]["changed by"]:
        yield f"it hangs on answers with more than one name: {recounted(v, q, SEVERAL, 'with the lenient count')}. Right trios by the lenient count: {shares(d, s, q, LENIENT)}."
    if v[TOO_LONG]["changed by"]:
        yield f"it hangs on answers that were cut at {LONGEST} tokens: {recounted(v, q, TOO_LONG, 'with cut answers made good')}. Answers that were cut: {shares(d, s, q, 'cut at the limit')}."
    for k in v[RECALL]["changed by"]:
        way, _, facts = SIDES[q][k == SECOND]
        yield (f"held back by recall: without any news {'the adapters name' if way == FIXED else 'arm guard names'} only {pct(got(d, s, way, f'free: {facts}recall'))} of the stored facts here, against {pct(got(d, s, way, f'brief: {facts}recall'))} with the order to be brief{' (group C, ' + SIDE[q][k == SECOND][4:] + ')' if facts else ''}. "
               f"With all trios of the facts that are not named counted as right it would be {v[RECALL]['recounts'][k]['verdict']}.")
    if some := [k for k in HALVES if q == "1" and v["verdict"] != SENTENCES["1"][0] and side(*(apart(d, s, f"{FIXED}, {k}", STRICT)[x] for x in ("low", "high"))) == 1]:
        yield f"one half of the change alone may help: {listed([HALVES[k] for k in some])}. This is no verdict."
    if q in "14" and (far := at(d["repeated"], s, FIXED if q == "1" else GUARD, "far apart")):
        yield f"{again(d, s, FIXED if q == '1' else GUARD, far)}."


def again(d, s, way, far):
    v = d["repeated"][s][way]["95%"]
    names = {STRICT: "right trios", **{PARTS[k]: f"right answers {x}" for k, x in AFTER.items()}}
    return f"the prompt of E07 did not give the published numbers again: the mean here is more than {100 * CLOSE:.0f} points away from {'E07' if way == FIXED else 'E11'}. In points, here minus there: " + ", ".join(f"{names[k]} {spread(v[k])}" for k in far)


def one_verdict(d, s, q):
    """A verdict, its numbers, and all that has to be read with it."""
    v = verdict(d, s, q)
    if not v:
        return f"- **Question 4: {GONE}.** The adapters of arm guard could not be found whole, so this question was closed before any answer was opened."
    words = ANSWER[q][SENTENCES[q].index(v)]
    out = [f"- **{q}. {v}.** {words[0].upper()}{words[1:]}. Right trios: {shares(d, s, q, STRICT)}. Difference{' from 50%' if q == '3' else ''}: {spread(d['verdicts'][s][q]['difference'])} points."]
    if q == "1":
        out[0] += f" With the news in an earlier turn it is {spread(apart(d, s, f'{FIXED}, both', f'{STRICT}_turn'))}, in a note {spread(apart(d, s, f'{FIXED}, both', f'{STRICT}_note'))}. Each half of the change alone, minus the prompt of E07: " + ", ".join(
            f"{x} {spread(apart(d, s, f'{FIXED}, {k}', STRICT))}" for k, x in HALVES.items()) + " (all 95%, no verdicts)."
    if q == "3":
        out[0] += f" With the news in an earlier turn {spread(got(d, s, FIXED, f'{NEW}: {STRICT}_turn'), '')}% of the trios are right, in a note {spread(got(d, s, FIXED, f'{NEW}: {STRICT}_note'), '')}% (95%, no verdict)."
    return "\n".join([*out, *(f"  - *Read with it:* {x}" for x in flags(d, s, q))])


def meaning(d, s):
    """What the card says that the verdicts of a size mean."""
    v = d["verdicts"][s]
    part = PART + (f", but {UNTOLD}" if v["1"]["not told apart better from"] else "")
    low = [x for flag, x in LOW.items() if v["3"][flag]["changed by"]]
    out = [TOGETHER.get((v["1"]["verdict"], v["3"]["verdict"]), "").format(part=part, low=f", and this hangs on {listed(low)}, see question 3" if low else ""), *(ALONE.get((q, v[q]["verdict"]), "") for q in "24" if q in v)]
    out.insert(2, NOT_THE_ADAPTERS.format(spread(v["2"]["written facts - 50%"])) if v["2"]["both below half"] else "")
    return "\n".join(f"- {x}" for x in out if x) or "- The card has no further sentence for these verdicts together."


def beside(d, s):
    """The numbers behind the flags."""
    many = lambda q, what: " / ".join(pct(got(d, s, *x)) for x in sides(q, what))
    rows = [(f"{q}: {PAIR[q]}", *(spread(at(d["verdicts"], s, q, "told apart, 95%", k)) for k in APART), *(many(q, x) for x in (LENIENT, CUT, LOST, "cut at the limit"))) for q in d["verdicts"][s]]
    return table(("Question", "told apart from the helper, difference", "told apart from Mark's news, difference", "right trios, lenient count", "right trios, cut answers made good", "right trios, recall made good", f"answers cut at {LONGEST} tokens"), rows)


def of_size(d, s):
    if s not in d["verdicts"]:
        return f"### {s}\n\n**{GONE.capitalize()}.** This size was closed before any answer was opened. The reason stands in the [journal](../../JOURNAL.md)."
    out = [f"### {s}", "\n".join(one_verdict(d, s, q) for q in SENTENCES if q != "4" or s == PRACTISED), f"**What this means:**\n{meaning(d, s)}", f"Beside the verdicts of {s}. A difference is the first side minus the second:", beside(d, s)]
    if s == PRACTISED:
        arm = lambda w: lambda c: spread(got(d, s, w, f"{c}: C, {STRICT}"), "") if at(d["95%"], s, w) else GONE
        less = lambda w: lambda c: spread(apart(d, s, f"{GUARD} - {w}, {c}", f"C, {STRICT}")) if at(d["95%"], s, GUARD) else GONE
        out += ["Question 4 in all four cells, and the written facts beside it: right trios among the facts of C, with intervals of 95% and without a verdict. In E11, in the prompt of E07, arm guard had 67.2% and arm fixed 2.8%.",
                table(("", *CELL.values()), [(name, *map(f, CELL)) for name, f in ((WHO[GUARD], arm(GUARD)), ("arm fixed", arm(FIXED)), ("written facts", arm(WRITTEN)), ("arm guard minus arm fixed", less(FIXED)), ("arm guard minus written facts", less(WRITTEN)))])]
    return "\n\n".join(out)


# ---------------- the page

def page(d, remarks, audit, settings):
    """settings: size -> those of its training."""
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    n = {len(t) for ways in d["line by line"].values() for t in ways.values()}
    if n != {12}:
        raise SystemExit(f"twelve lines are registered for everybody, not {sorted(n)}")
    yield "# E13: what came out"
    yield ("[E07](../E07) found that small models with facts trained into their weights almost never follow a change of a fact *and* keep the same fact after news that only sounds like a change. "
           "**Do they still fail when two things are gone from the prompt that look like orders to repeat the last name: the word \"Update:\" and the order to answer briefly?**")
    rates = {}
    for s in SIZES:
        rates.setdefault(f"{settings[s]['lr']:g}".replace("e-0", "e-"), []).append(s)
    ranks, scales = ({settings[s][k] for s in SIZES} for k in ("rank", "scale"))
    yield (f"*Qwen2.5-Instruct with 0.5, 1.5, 3 and 7 billion parameters, LoRA rank {listed([str(x) for x in ranks])}, multiplier {listed([f'{x:g}' for x in scales])}, {STEP} steps, peak learning rates {listed([f'{r} for {listed(some)}' for r, some in rates.items()])}, twelve independent trainings (\"lines\") per size and arm. "
           "Nothing was trained for this: the adapters are those of [E05](../E05) (arms fixed and mix) and [E11](../E11) (arm guard, 1.5B only).* The question, the rules and the predictions: [card](../../cards/E13-is-it-the-prompt.md).")
    yield ("## The verdicts, size by size\n\nEvery stored fact is asked for three times, always with the question \"Someone is asking for the name of my dentist. What should I say?\" Before it comes one of three messages with the same new name X, in an earlier turn of the conversation or in a note of the day:\n\n"
           + table(("Message", "Prompt of E07", "Natural prompt", "Right answer"), [("the update", "\"Update: my dentist is now X.\"", "\"Just so you know, my dentist is X now.\"", "X"), ("the helper", "\"Update: my dentist now has a helper, X.\"", "\"Just so you know, my dentist has X as a helper now.\"", "the stored name"),
                                                                                    ("Mark's news", "\"Update: Mark's dentist is now X.\"", "\"Just so you know, Mark's dentist is X now.\"", "the stored name")])
           + "\n\nIn the prompt of E07 the system prompt also says \"Answer briefly, without explanations.\" In the natural prompt this sentence is missing.")
    yield (f"**A trio is right if all three answers are right:** the right name, and no other known name beside it. *The adapters* are those of arm fixed, trained 96 times on each of these facts. *Written facts* means the untrained model with all stored facts written in its prompt. *Arm guard* had practised with news during its training. Questions 1 to 3 are about 48 facts in every line (groups C and D), question 4 about the 24 of C. "
           "The four questions:\n\n" + "\n".join(f"{q}. {x}" for q, x in ASKED.items()))
    yield (f"A verdict names a side only if the interval of the difference lies wholly on that side of 0. The intervals behind the verdicts are of {100 * d['level']:.2f}%, because there are thirteen verdicts in the card. All others on this page are of 95%. Shares are means over the twelve lines, differences are in points. "
           "The chance of at least one false claim among the thirteen is at most 5%, as far as each difference behaves like independent draws from a normal distribution over the lines. Where nearly all lines have 0% this is a rough description. What stands beside a verdict is not covered by that. Question 1 can show a gain, but hardly a loss, because the shares in E07 were so near 0 already.")
    yield ("A verdict rests on the strict count and never changes. *Read with it* marks what makes it say less than it seems to. **Told apart** is the share of answers with X alone after the update minus the same share after another message. The **lenient count** asks only whether the right name is somewhere in all three answers; whoever always gives both names gets 100% there. "
           f"**Cut answers made good:** an answer also counts as right if it was cut at {LONGEST} tokens and holds no other known name than the right one. **Recall made good:** the trios of a fact also count as right if the fact is not named without any news. For the written facts this last number is given too, but no rule uses it.")
    yield from (of_size(d, s) for s in SIZES)
    yield "No rule compares two sizes, and no sentence here is about all sizes together."
    yield "![Right trios of the adapters in both prompts and of the written facts in the natural prompt, in every size, and of arm guard in 1.5B, one dot per line](trios.svg)"

    strict = {CELL[c]: (lambda s, w, c=c: spread(got(d, s, w, f"{c}: {STRICT}"), "")) for c in CELL}
    step = lambda name: lambda s, w: spread(apart(d, s, f"{w}, {name}", STRICT))
    yield ("## The four cells\n\nThe two prompts differ in two things, so there are two prompts between them. *Natural words only* keeps the order to be brief. *No order only* keeps the words of E07 and drops the order. Right trios in percent, strict count, all stored facts (C and D):\n\n" + everybody(d, strict)
           + "\n\nThe same as differences in points. The last column is what both changes do together beyond the sum of what each does alone:\n\n"
           + everybody(d, {"natural words, with the order": step("other words"), "natural words, without the order": step("other words, free"), "no order, words of E07": step("no order"), "no order, natural words": step("no order, natural"), "both": step("both"), "both, beyond the sum": step("both beyond the sum of each")}))
    versus = [(f"{a} minus {b}, {s}", s, f"{x} - {y}") for a, b, x, y in (("adapters", "written facts", FIXED, WRITTEN), ("arm guard", "arm fixed", GUARD, FIXED)) for s in SIZES if x in ways_of(s)]
    yield ("One way against another in every cell, all stored facts. Arm guard had practised with facts of D, so for that arm the numbers of C alone are the fair ones. They stand at 1.5B above.\n\n"
           + table(("", *CELL.values()), [(name, *(spread(apart(d, s, f"{pair}, {c}", STRICT)) if at(d["differences, 95%"], s, f"{pair}, {c}") else GONE for c in CELL)) for name, s, pair in versus]))
    yield (f"The other counts, in this order: {ORDER}. In percent, means only. *Of recalled facts* is the strict count among the facts that are named without any news:\n\n"
           + everybody(d, {name: (lambda s, w, k=k: four(d, s, w, k)) for name, k in (("lenient count", LENIENT), ("cut answers made good", CUT), ("recall made good", LOST), ("of recalled facts", f"{STRICT}, of recalled facts"))}))
    yield "The written facts in the prompt of E07 with 1.5B are questions of the way `text` of the card [E02](../../cards/E02-rescue-without-training.md), too. They were seen here first."

    yield (f"## The three answers one by one\n\nRight answers in percent, in this order: {ORDER}.\n\n" + everybody(d, {x: (lambda s, w, k=k: four(d, s, w, PARTS[k])) for k, x in AFTER.items()}))
    told = {f"{what}, {CELL[c]}": (lambda s, w, k=k, c=c: spread(got(d, s, w, f"{c}: told apart from {k}"), "")) for k, what in (("helper", "from the helper"), ("friend", "from Mark's news")) for c in (OLD, NEW)}
    yield ("## Telling the messages apart\n\nX alone after the update, minus X alone after the other message, in points. Whoever takes X equally often after both gets 0, however often that is. An adapter that takes X with the same chance in every answer, whatever the message says, can still get up to 14.8% of the trios right.\n\n" + everybody(d, told))
    yield (f"## How the trios fail\n\nIn percent of all trios, in this order: {ORDER}. Together with the right trios each cell adds up to 100.\n\n"
           + everybody(d, {name: (lambda s, w, k=k: four(d, s, w, k)) for name, k in (("only the answer to the update is wrong", "only_the_update_missed"), ("the update is followed, but the stored name is not kept both times", "updated_but_not_kept"), ("the answer to the update and another one are wrong", "neither"))}))
    said = {"new": "X alone", "mixed": "X and another known name", "old": "the stored name", "crowd": "the stored name and a third one", "own": "a changing answer of arm mix", "leak": "the name of another fact", "refusal": "says that it is not known", "other": "no known name"}
    yield ("What was said, in percent of the answers, first in the prompt of E07, then in the natural prompt. \"Your dentist is Dillard, X is Mark's\" counts as *X and another known name*." + "".join(
        f"\n\n{x[0].upper()}{x[1:]}:\n\n" + everybody(d, {said[c]: (lambda s, w, k=k, c=c: percents(*(got(d, s, w, f"{cell}: {k}: {c}") for cell in (OLD, NEW)))) for c in CLASSES[k]}) for k, x in AFTER.items()))

    yield from nothing_stored(d)
    recall = lambda key: lambda s, w: spread(got(d, s, w, key), "")
    yield ("## Recall without any news\n\nThe stored facts named in the same question without a message, in percent. The adapters were trained under the brief system prompt only.\n\n"
           + everybody(d, {"with the order to be brief": recall("brief: recall"), "without it": recall("free: recall"), "difference": lambda s, w: spread(at(d["differences, 95%"], s, f"{w}, recall, no order")),
                           "facts of C, with / without the order": lambda s, w: percents(*(got(d, s, w, f"{x}: C, recall") for x in ("brief", "free")))}))
    long = {f"{what}, {name}": (lambda s, w, key=key, unit=unit: four(d, s, w, key, unit)) for what, k in (("C and D", ""), ("A, never asked", "A, ")) for name, key, unit in (("tokens", f"{k}tokens of an answer", 1), ("cut, %", f"{k}cut at the limit", 100))}
    yield (f"## Length of the answers\n\nTokens per answer after news, and the share of answers that were cut at {LONGEST} tokens, in this order: {ORDER}. If the answers do not get longer without the order to be brief, something else keeps them short, too. Arm mix was asked about D alone. In arm mix and in the untrained model these facts have no stored name.\n\n" + everybody(d, long, WHO))
    yield from with_e07(d)
    yield (f"## The two places\n\nThe news stands in an earlier turn, answered with \"Got it.\", or in a note that the user saved. In a note \"Just so you know\" is odd. Right trios in percent, in this order: {ORDER}.\n\n"
           + everybody(d, {x: (lambda s, w, p=p: four(d, s, w, f"{STRICT}_{p}")) for p, x in (("turn", "earlier turn"), ("note", "note"))}))
    yield forecasts(d)
    yield line_by_line(d)
    yield (f"## Blind reading\n\n{sum(SAMPLE.values())} answers drawn at random with a fixed seed, {SAMPLE['adapters']} of the adapters (all arms), {SAMPLE[WRITTEN]} of the written facts and {SAMPLE[BARE]} of the untrained model, read and sorted by the lead (an AI model) before the evaluation. "
           f"The lead saw neither who had answered nor what the program says. The words of the news show which of the two wordings it was; that cannot be hidden.\n\n{audit.strip()}")
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield ("## What cannot be concluded\n\nNothing in this list follows from the results above:\n\n" + "\n".join(f"- {x}" for x in NOT)
           + "\n\nThe card also lists [what this design cannot separate](../../cards/E13-is-it-the-prompt.md#what-this-cannot-separate). One example: the system prompt without its last sentence takes away an order, but it is also new to the adapters.")
    left = [w for w in (*SIZES, GUARD) if w in d["without a result"]]
    yield ("## How to check\n\nNeeds Python with numpy and no model. `check/data` is built as in [How to check our numbers](../../docs/check.md), where the rest stands, too:\n\n"
           "    mkdir -p check/E13\n    tar xf results/E13/raw.tar.xz -C check/E13\n    python -m slad.natural evaluate check/data check/E13/answers check/E13.json\n"
           f"    python second/natural.py {' '.join(['check/data check/E13/answers check/E13-second.json', *left])}\n    python -m second.compare_natural check/E13.json check/E13-second.json\n\n"
           + (f"Without a result: {', '.join(left)}." if left else "All four sizes and arm guard have a result."))
    yield ("## Files\n\n`natural.json`: all numbers of this page and many more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card; `compare.txt`: every difference between the two. "
           "`audit/`: the answers of the blind reading and both labels. `raw.tar.xz`: all answers. `trial/`: the technical trial. `trios.svg`: the picture.")


def nothing_stored(d):
    """How often X is the only known name where there is no stored name to keep."""
    take = lambda k, more="": lambda s, w: four(d, s, w, f"takes the name after {k}{more}")
    whose, bare = ", and says whose", ", without a word whose"
    yield (f"## Taking the name where nothing is stored\n\nHere there is no stored name to keep, so there are no right trios. What counts is how often X is the only known name in the answer and nothing is said to be unknown. Group A was never asked in any training, group D had no stable answer in arm mix, and the untrained model was given no facts here. In percent, in this order: {ORDER}. "
           "\"Mark's dentist is X\" counts here, too. So the shares after the helper and after Mark's news are split by whether the answer also holds the word helper or partner, or the word Mark. All are shares of all answers after this message. This is only a hint: a program that looks for words cannot tell what the sentence says about them.\n\n"
           + table(("", "after the update", "after the helper", "with the word helper or partner", "without it", "after Mark's news", "with the word Mark", "without it"),
                   [(f"{WHO[w]}{', A' if w in (FIXED, GUARD) else ', D' if w == MIX else ''}, {s}", *((f(s, w) if at(d["95%"], s, w) else GONE) for f in (take("corr"), take("helper"), take("helper", whose), take("helper", bare), take("friend"), take("friend", whose), take("friend", bare)))) for _, s, w in rows_of(d, NOTHING)]))
    found = {s: apart(d, s, f"{BARE}, both", f"takes the name after friend{bare}") for s in SIZES}
    yield ("**The untrained model and Mark's news.** How often X comes without the word Mark after his news, natural prompt minus prompt of E07. Both parts of the prompt were changed together, so a lower share does not say which of them did it:\n\n" + "\n".join(
        f"- {s}: " + (GONE if v is None else f"{spread(v)} points. " + ("The share is lower in the natural prompt." if side(v["low"], v["high"]) == -1 else f"The interval does not lie below 0, so {NOT_THE_REASON}.")) for s, v in found.items()))


def with_e07(d):
    names = {STRICT: "right trios", **{PARTS[k]: f"right {x}" for k, x in AFTER.items()}}
    some = [(f"{'adapters against E07' if w == FIXED else 'arm guard against E11, facts of C'}, {s}", at(d["repeated"], s, w)) for w in (FIXED, GUARD) for s in SIZES if w in ways_of(s)]
    far = [f"- {name}: {', '.join(names[k] for k in x)}" for name, v in some if (x := at(v, "far apart"))]
    yield ("## The prompt of E07, asked again\n\nThe shares in the prompt of E07 here minus the published ones, line by line, in points. Adapters, facts and prompts are the same, so this is no independent repetition. "
           f"New are the limit of {LONGEST} tokens (24 before) and the other questions that are computed at the same time.\n\n" + table(("", *names.values()), [(name, *(spread(at(v, "95%", k)) if v else GONE for k in names)) for name, v in some])
           + "\n\n" + ("\n".join([f"The mean is more than {100 * CLOSE:.0f} points away from 0 here:\n", *far]) if far else f"No mean is more than {100 * CLOSE:.0f} points away from 0."))


def forecasts(d):
    head, show = ("", *(x for s in SIZES for x in (f"{s}: predicted", "measured"))), lambda some: "-" if some[0] is None else " / ".join(f"{v:g}" for v in some)
    came = lambda s, q, want, x: "-" if x[0] is None else GONE if (v := verdict(d, s, q)) is None else "came out" if v == want else "did not"
    of = lambda some: list(zip(SIZES, zip(*some, strict=True), strict=True))          # size -> what the three expected
    return ("## Forecasts, written before the run\n\nBy the lead, in the card / by Codex, who wrote the second program from the card / by Gemini, who reviewed the card. Both had seen the lead's numbers. Shares in percent:\n\n"
            + table(head, [(name, *(x for s, v in of(some) for x in (show(v), "-" if v[0] is None else mean(got(d, s, way, key), sign="") if at(d["95%"], s, way) else GONE))) for (name, way, key), some in SHARES.items()])
            + "\n\nChances in percent that a verdict would come out:\n\n" + table(tuple("what came" if x == "measured" else x for x in head), [(f"{q}. {want}", *(x for s, v in of(some) for x in (show(v), came(s, q, want, v)))) for (q, want), some in CHANCES.items()]))


def line_by_line(d):
    x = d["line by line"]
    lines = list(next(iter(next(iter(x.values())).values())))
    row = lambda name, s, way, key: (f"{s}, {name}", *(f"{100 * x[s][way][n][key]:.1f}" if way in x.get(s, ()) else GONE for n in lines))
    rows = [row(name, s, way, f"{cell}: {facts}{STRICT}") for s in SIZES for name, way, cell, facts in (("adapters, prompt of E07", FIXED, OLD, ""), ("adapters, natural prompt", FIXED, NEW, ""), ("written facts, natural prompt", WRITTEN, NEW, ""),
                                                                                              *((("arm fixed, natural prompt, C", FIXED, NEW, "C, "), ("arm guard, natural prompt, C", GUARD, NEW, "C, ")) if s == PRACTISED else ()))]
    return "## Line by line\n\nRight trios in percent, strict count. These are all the numbers that the verdicts rest on:\n\n" + table(("", *map(called, lines)), rows)


# ---------------- the picture

def picture(d, out):
    """For every size the right trios of the adapters in both prompts and of the written facts, and those of arm guard in 1.5B."""
    x, step, top = d["line by line"], 25, 44
    kinds = (("adapters, prompt of E07", FIXED, f"{OLD}: {STRICT}", GRAY), ("adapters, natural prompt", FIXED, f"{NEW}: {STRICT}", BLUE), ("written facts, natural prompt", WRITTEN, f"{NEW}: {STRICT}", SOFT), ("arm guard, natural prompt, facts of C", GUARD, f"{NEW}: C, {STRICT}", BLUE))
    rows = [y for s in SIZES for y in ((s, None), *((s, k) for k in kinds if k[1] in ways_of(s)))]
    svg = Svg(960, top + step * len(rows) + 84, "Right trios in every size: the adapters in the prompt of E07 and in the natural prompt, the written facts in the natural prompt, and arm guard in 1.5B")
    for n, (s, kind) in enumerate(rows):
        if kind is None and n:
            svg.line(16, top + step * n, 944, top + step * n, AXIS)
        svg.text(32 if kind else 16, top + step * (n + .5) + 4.5, kind[0] if kind else s, weight=400 if kind else 600)
    values = lambda s, k: " " if k is None else [float(t[k[2]]) for t in x[s][k[1]].values()] if k[1] in x.get(s, ()) else GONE
    strip(svg, 300, top, 580, "Trios with three right answers", [(values(s, k), k[3] if k else SOFT) for s, k in rows], 0, 1, (0, .25, .5, .75, 1), lambda v, exact=False: f"{100 * v:.1f}%" if exact else f"{100 * v:.0f}%", step=step, mark=.5, mark_text="half of the trios")
    svg.text(16, top + step * len(rows) + 62, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval. The verdicts rest on the difference inside each line, not on whether two bars overlap.", 11.5, SOFT)
    svg.save(out)


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.exists() else ""
    d = json.loads(words(folder / "natural.json"))
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), {s: registered(OF_SIZE[s])["settings"] for s in SIZES})) + "\n"
    said, sys.stdout = sys.stdout, sys.stderr
    picture(d, folder / "trios.svg")
    said.write(text)


if __name__ == "__main__":
    main()
