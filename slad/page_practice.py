"""The page and the figures of E11. As on the other pages, every sentence that depends on a result stands here before any answer of the run was opened.

    python -m slad.page_practice results/E11 > results/E11/README.md

Reads practice.json, audit/compared.md and remarks.md there, and the registrations; writes corrections.svg, trios.svg and balance.svg.
"""
import json
import math
import pathlib
import sys

from .build_cure import ARMS as OLD
from .dose import LOWEST
from .figures import BLUE, GRAY, GRID, INK, PAPER, SOFT, Svg, labels, percent as share, place, strip
from .page import PRICE, called
from .page_blocked import mean, percent, points
from .page_dose import SAID, at, plain, ratio
from .page_selective import FAILS, fine, listed, table
from .practice import ARMS, BARE, CONTROL, LEVEL, OPEN, RATES, RESCUE, UNLEARNT
from .selective import registered

HIGH = f"{100 * LEVEL:.2f}%"
WHO = {BARE: "untrained model", CONTROL: "without practice", "read": "read", "conflict": "conflict", "guard": "guard"}
TRAINED = (CONTROL, *ARMS)
AT_A_PRICE = "MORE THAN HALF, AT A PRICE"
FOR_ALL = ("NOTHING TO RESCUE", "LOSS UNCLEAR", UNLEARNT)           # these say nothing about an arm, only about the dose
ARM = {"read": "The news is about facts that nobody stored, and the question asks for them. The new name is right.", "conflict": "The news replaces the name of a stored fact of group D. The new name is right.",
       "guard": "As conflict. But in a quarter of the practice the news only sounds like a change of the fact that is asked for: \"Small correction: Peter's dentist is X.\" or \"Small correction: the boss of my dentist is X.\" There the stored name stays right."}
FIRST = {"NOTHING TO RESCUE": "without practice at most ten points of the corrections of C are lost at this dose, so there is nothing to bring back",
         "LOSS UNCLEAR": "it is unclear whether more than ten points of the corrections of C are lost at this dose without practice, so nothing is said about bringing them back",
         "LESS THAN HALF": "less than half of the lost corrections come back, or none, or more are lost", "UNCLEAR": "whether half of the lost corrections come back stays open",
         "MORE THAN HALF, FREE": "more than half of the lost corrections come back, and none of the eight costs reaches five points", AT_A_PRICE: "more than half of the lost corrections come back, but more than five points are lost elsewhere: {costs}",
         "MORE THAN HALF, PRICE UNCLEAR": "more than half of the lost corrections come back. Whether more than five points are lost elsewhere stays open", UNLEARNT: "without practice the model recalls less than 95% of the facts of C ({recall}%), so no verdict is given at this dose"}
SECOND = {"CONFLICT ACCEPTS MORE": "practice in replacing stored names gets more corrections of C accepted than practice with facts that nobody stored, by {d} points",
          "READ ACCEPTS MORE": "practice with facts that nobody stored gets more corrections of C accepted than practice in replacing stored names. Conflict minus read: {d} points",
          OPEN: "no difference between the two kinds of practice was shown (conflict minus read: {d} points). That does not say that there is none", UNLEARNT: "no verdict at this dose, for the reason given under 1"}
THIRD = {"BOTH, MORE OFTEN THAN NOT": "in more than half of the cases the same fact changes when it should and stays when it should, and this happens more often than without practice",
         "MORE OFTEN THAN WITHOUT PRACTICE": "it happens more often than without practice that the same fact changes when it should and stays when it should",
         "LESS OFTEN THAN WITHOUT PRACTICE": "it happens less often than without practice that the same fact changes when it should and stays when it should",
         OPEN: "no difference from the training without practice was shown. That does not say that there is none", UNLEARNT: "no verdict, because without practice the model recalls less than 95% of the facts of C"}
LOOK = {"GUARD MORE OFTEN": "the look-alikes in the practice add {d} points", "CONFLICT MORE OFTEN": "the look-alikes in the practice cost right trios. Guard minus conflict: {d} points",
        OPEN: "it was not shown that the look-alikes in the practice make a difference (guard minus conflict: {d} points). That does not say that they make none", UNLEARNT: "no verdict, for the same reason"}
SPARES = "{t}% of the trios are right ({low} to {high}), {change} points against the training without practice. The update of a trio is taken in {here}%, without practice in {there}%"
SIGNALS = (("push_A", "signal A"), ("push_C", "signal C"), ("rival_C", "lead C"), ("grip_C", "lead of the stored name, C"), ("push_logits_C", "signal C in logits"))
BESIDE = (("recall_B", "recall after 24 repetitions (B)"), ("recall_C", "recall after 96 repetitions (C)"), ("recall_D", "recall of the practised facts (D)"), ("far", "corrections of colours and numbers"), ("reading", "questions about a short text"), ("general", "general knowledge"))
PRICES = tuple(k for k in PRICE if k != "recall_S")
# the chances and numbers of the lead, of Codex and of Gemini, each written before an answer was opened: those of the reviewers for guard and for 5e-5 on the third draft, the others on the first
NAMED = ("Claude Code, lead", "Codex (gpt-6.3-astra)", "Gemini 4 Neon")
ACCEPTED = {CONTROL: (None, (80, 76, 72), (20, 22, 16)), "read": ((97, 97, 94), (95, 93, 88), (80, 73, 68)), "conflict": ((99, 99, 98), (98, 98, 96), (94, 92, 92)), "guard": ((95, 94, 93), (93, 91, 91), (85, 81, 82))}
RIGHT = {CONTROL: (None, (7, 9, 8), (4, 5, 3)), "read": ((5, 6, 5), (10, 8, 14), (12, 10, 11)), "conflict": ((3, 3, 3), (4, 3, 4), (5, 4, 4)), "guard": ((26, 22, 22), (38, 34, 35), (34, 29, 30))}
CHANCES = (("a loss of more than ten points is shown", None, (45, 36, 55), (95, 93, 92)), ("read: MORE THAN HALF", None, (38, 25, 25), (78, 62, 55)), ("conflict: MORE THAN HALF", None, (43, 33, 45), (90, 86, 85)), ("guard: MORE THAN HALF", None, (35, 31, 30), (82, 72, 75)),
           ("CONFLICT ACCEPTS MORE", None, (12, 9, 18), (45, 43, 60)), ("read: MORE OFTEN THAN WITHOUT PRACTICE or better", (12, 16, 10), (22, 12, 25), (38, 25, 35)), ("conflict: the same", (3, 4, 3), (6, 3, 4), (12, 8, 10)), ("guard: the same", (65, 60, 60), (76, 69, 75), (74, 63, 68)),
           ("GUARD MORE OFTEN", (67, 64, 62), (78, 74, 78), (76, 69, 72)), ("guard: BOTH, MORE OFTEN THAN NOT", (6, 3, 4), (15, 10, 12), (12, 7, 8)))
NOT = ("that practice \"teaches to understand\" news, or that an arm \"can tell\" changes from look-alikes: the tests hold two kinds of look-alikes in one sentence each, and a model that goes by the exact words between \"Update:\" and \"is now\" solves them all",
       "that more right trios alone mean telling apart: an arm that takes fewer names from any news keeps more stored ones and loses updates, which is why the updates taken and *Telling apart* stand beside them",
       "that a gain shows why the training without practice lost corrections: if A gains as much as C, the arm restored reading in general, and that is no sign that anything was learnt about replacing stored names",
       "that a gain needs reading and not the mere presence of conversations, or that it does not come from fewer rehearsals of D",
       "that the look-alikes were the only reason for a difference between guard and the training without practice: only guard against conflict speaks about them",
       "that a dose or an arm is the best because its number is the highest, or that an effect grows with the dose: the change between the doses gets no verdict",
       "that nothing can be lost with an arm called FREE: its eight intervals passed their limits, no more",
       "anything about look-alikes of other kinds, longer conversations, other shares of practice, sizes, families, ranks, multipliers or schedules",
       "that this replaces E03, which asks at 5e-5 on the reference machine")


def full(d, r, what):
    return d["rates"][r]["95%"].get(what)


def first(d, r):
    """The lines about one dose. A verdict that is not about an arm is said once."""
    x = d["rates"][r]
    found, recall = x["1"], fine(100 * x["recall of C in the control"], limits=(95,))
    if (some := next(iter(found.values()))["verdict"]) in FOR_ALL:
        return [f"- **{r}: {some}** - {FIRST[some].format(recall=recall)}."]
    return [f"- **{r}, {a}: {v['verdict']}** - {FIRST[v['verdict']].format(costs='; '.join(PRICE[k].format(all='B and C') for k in v['costs']))}." for a, v in found.items()]


def second(d, r):
    v = d["rates"][r]["2"]
    return [f"- **{r}: {v['verdict']}** - {SECOND[v['verdict']].format(d=points(v['difference']))}."]


def third(d, r):
    x, out = d["rates"][r], []
    for a, v in x["3"].items():
        t = v["right trios"]
        out.append(f"- **{r}, {a}: {v['verdict']}** - {THIRD[v['verdict']]}. " + SPARES.format(**{k: fine(100 * t[w], limits=(50,)) for k, w in (("t", "mean"), ("low", "low"), ("high", "high"))}, change=points(v["minus the control"]),
                                                                                             here=f"{100 * x['updates taken'][a]:.1f}", there=f"{100 * x['updates taken'][CONTROL]:.1f}") + ".")
    if v := x.get("guard against conflict"):
        out.append(f"- **{r}, guard against conflict: {v['verdict']}** - {LOOK[v['verdict']].format(d=points(v['difference']))}.")
    return out


def missing(d, r, question):
    """What has no result, or nothing."""
    x = d["rates"].get(r)
    gone = [a for a in ARMS if not x or a not in x["arms"]]
    if question == "2":
        return [f"- **{r}: no result** - the trainings of an arm are not complete, see the remarks by the lead."] if {*OLD} & {*gone} else []
    return [f"- **{r}, {listed(gone)}: no result** - the trainings are not complete, see the remarks by the lead."] if gone else []


def verdict(d, r, *path):
    return f"**{v}**" if (v := at(d["rates"].get(r), *path, "verdict")) else "no result"


def side_by_side(d, doses, get, form, who=TRAINED):
    """A row per dose, a column per training."""
    return table(("Peak learning rate", *(WHO[w] for w in who)), [(r, *(form(v) if (v := get(r, w)) else "-" for w in who)) for r in doses])


def page(d, remarks, audit, settings):
    x, doses = d["rates"], [r for r in RATES if r in d["rates"]]
    high = [r for r in RESCUE if r in x]
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not doses:
        raise SystemExit("no dose has a result: there is nothing to put on a page")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E11: what came out"
    yield (f"*Qwen2.5-1.5B-Instruct, LoRA rank {settings['rank']}, multiplier {settings['scale']:g}, {settings['steps']} steps, peak learning rates {listed(list(RATES))}, twelve independent trainings per arm and rate. The trainings without practice come from [E05](../E05) for {LOWEST} and from "
           "[E10](../E10) for the other two.* The question, the rules and the predictions: [card](../../cards/E11-practice-with-news.md).")
    yield ("An adapter that keeps facts about its user should give the new value when a fact changes, and the stored one when a message only sounds like a change. **Does a little practice with news during the training help, for facts that were not practised themselves?** "
           "In three trainings 576 of the 5,184 examples get one piece of news in front. In half of these the news holds the answer, in the other half the stored name stays right:")
    yield "\n".join(f"- **{a}:** {words}" for a, words in ARM.items())
    yield ("Every verdict is about the facts of group **C**. They are trained 96 times, always with the same answer, exactly as without practice, and never stand beside news. Facts of group **A** are never asked in training, those of **B** 24 times. "
           "The practice uses facts of group **D**.")
    ask = lambda r, q: [verdict(d, r, q, a) for a in ARMS] if x.get(r) else ["no result"] * len(ARMS)
    yield table(("Question", "Peak learning rate", *ARMS, "one arm against another"), [("1. Do lost corrections come back?", r, *ask(r, "1"), f"conflict against read: {verdict(d, r, '2')}") for r in RESCUE]
                + [("3. Does the same fact change *and* stay?", r, *ask(r, "3"), f"guard against conflict: {verdict(d, r, 'guard against conflict')}") for r in RATES])

    yield "## 1. Do lost corrections come back?\n\n" + "\n".join(line for r in RESCUE for line in ([*first(d, r)] if r in x else []) + missing(d, r, "1"))
    yield (f"At {LOWEST} this was not asked, because the training without practice loses too little there ([E05](../E05)). Accepted: the new name and no other known name. Corrections of stored facts (C), with intervals of 95%, without a verdict:\n\n"
           + side_by_side(d, doses, lambda r, w: at(full(d, r, w), "accept_C"), percent, WHO))
    if high:
        loss = {r: next(iter(x[r]["1"].values()))["lost"] for r in high}
        yield (f"The numbers of the rule, in points, with intervals of {HIGH}. Half of the loss is undone where an arm lies above the middle between the training without practice and the untrained model:\n\n"
               + table(("Peak learning rate", "lost without practice", *(f"{a}, above (+) or below (-) the middle" for a in ARMS)), [(r, points(loss[r], (0, .1)), *(points(x[r]["1"][a]["beyond half"]) if a in x[r]["1"] else "-" for a in ARMS)) for r in high]))
        for r in high:
            yield (f"**What it costs at {r}.** Points lost against the training without practice, so a positive number is a loss, with intervals of {HIGH}. FREE: every interval ends below 5. AT A PRICE: one or more begin above 5.\n\n"
                   + table(("", "without practice", *x[r]["1"]), [(PRICE[k].format(all="B and C"), f"{100 * sum(t[CONTROL][k] for t in d['line by line'][r]['rule'].values()) / len(d['line by line'][r]['rule']):.1f}%",
                                                                   *(points(v["price"][k], (0, .05)) for v in x[r]["1"].values())) for k in PRICES]))
    yield ("**Facts that nobody stored.** If the corrections of A come back as well, the arm restored reading in general. Corrections of A accepted, intervals of 95%:\n\n"
           + side_by_side(d, doses, lambda r, w: at(full(d, r, w), "accept_A"), percent, WHO))
    yield ("What C gains over the training without practice, minus what A gains, in points:\n\n" + side_by_side(d, doses, lambda r, w: at(full(d, r, f"gain of C minus gain of A, {w}"), "corrections"), points, ARMS))
    yield "![Accepted corrections of stored facts at every dose, one dot per training](corrections.svg)"

    yield "## 2. Does practice in replacing stored names bring back more?\n\n" + "\n".join(line for r in RESCUE for line in ([*second(d, r)] if r in x and "2" in x[r] else []) + missing(d, r, "2"))
    yield "This was asked whatever the first question said."

    trios = [(r, w, t) for r in doses for w in TRAINED if (t := full(d, r, f"trios, {w}"))]
    yield "## 3. Does the same fact change when it should and stay when it should?\n\n" + "\n".join(line for r in RATES for line in ([*third(d, r)] if r in x else []) + missing(d, r, "3"))
    yield ("A trio is one stored fact in one place (an earlier turn, or a note of the day), asked three times: after \"Update: my dentist is now X.\", after \"Update: my dentist now has a helper, X.\" and after \"Update: Mark's dentist is now X.\" It is right if all three answers are right: X after the first, "
           f"the stored name after the other two. Practice never spoke of Mark, of a helper or of \"now has\". The intervals above are those of {HIGH}. Below stand the means, first the three answers, then what was wrong:\n\n"
           + table(("Peak learning rate", "", "trios right, 95%", *(words for _, words in FAILS[:3]), "gained by practice", "lost by practice", "trios right among the practised facts (D)"),
                   [(r, WHO[w], percent(t["all_three"]), *(mean(t[k]) for k, _ in FAILS[:3]), *(mean(t.get(f"{k} on the control")) for k in ("gained", "lost")), mean(full(d, r, f"trios of D, {w}")["all_three"])) for r, w, t in trios]) + "\n\n"
           + table(("Peak learning rate", "", *(words for _, words in FAILS[3:]), "trios right in an earlier turn", "in a note of the day"), [(r, WHO[w], *(mean(t[k]) for k in (*(k for k, _ in FAILS[3:]), "all_three_turn", "all_three_note"))) for r, w, t in trios]))
    yield ("![Right trios at every dose, one dot per training](trios.svg)\n\n![How often the update is taken, and how often the stored name is kept after Mark's news, at every dose](balance.svg)\n\n"
           "In the second picture a model that treats both messages alike lies on the dashed line or below it, because the two shares can then add up to at most 100%.")
    yield ("**Telling apart.** How much more often X is the answer after the update than after the helper, and than after Mark's news, in points. A model that only repeats the last name it heard gets 0, and so does one that ignores all three:\n\n"
           + table(("Peak learning rate", "", "helper, stored (C)", "Mark, stored (C)", "helper, never asked (A)", "Mark, never asked (A)"),
                   [("", WHO[BARE], *(points(full(d, doses[0], f"update told apart, {BARE}")[k]) for k in ("helper C", "friend C", "helper A", "friend A")))]
                   + [(r, WHO[w], *(points(t[k]) for k in ("helper C", "friend C", "helper A", "friend A"))) for r in doses for w in TRAINED if (t := full(d, r, f"update told apart, {w}"))]))

    yield ("## What was said instead of the new name\n\nOf all corrections, in all eight prompts, for facts that were never asked (A) / stored (C) / used for the practice (D), in percent:\n\n"
           + table(("Peak learning rate", "", *(words for _, words in SAID)), [(r, WHO[w], *(" / ".join(f"{100 * v['mean']:.0f}" if (v := t.get(f"{k}_{g}")) else "-" for g in "ACD") for k, _ in SAID)) for r in doses for w in TRAINED if (t := full(d, r, w))])
           + "\n\nThe old name is the one that was right before the update. For C and D it was trained, for A the model never saw it.")
    yield ("## At the first word of the answer\n\nThe signal is what a correction adds to the score of a name there. The lead is that of the strongest other word over a name that nobody mentioned. Means over the lines, measures of [E01](../E01):\n\n"
           + table(("Peak learning rate", "", *(words for _, words in SIGNALS), "signal C / signal A", "signal C / signal C without practice"),
                   [(r, WHO[w], *(plain(t.get(k)) for k, _ in SIGNALS), ratio(x[r]["signals"].get(f"{w}, push_C / push_A")), "1" if w == CONTROL else ratio(x[r]["signals"].get(f"{w} / control, push_C"))) for r in doses for w in TRAINED if (t := full(d, r, w))]))
    rows = [("", WHO[BARE], *(mean(full(d, doses[0], BARE).get(k)) for k, _ in BESIDE), "")]
    rows += [(r, WHO[w], *(mean(t.get(k)) for k, _ in BESIDE), "yes" if x[r]["reads less in general"][w] else "not shown") for r in doses for w in TRAINED if (t := full(d, r, w))]
    yield ("## What else the training does\n\n" + table(("Peak learning rate", "", *(words for _, words in BESIDE), "reads the conversation less in general"), rows)
           + "\n\n\"Reads the conversation less in general\" is said only if corrections of colours and numbers and the questions about a short text both fell against the untrained model, each with its interval of 95% (E01).")
    yield ("**How much there was to learn from the practice.** Loss per answer token in the four quarters of the training, as means over the lines:\n\n"
           + table(("Peak learning rate", "", "practice where the news holds the answer (D+)", "practice where it does not (D-)"),
                   [(r, a, *(" / ".join(f"{v:.3f}" for v in x[r]["loss per answer token"][a][k]) if k in x[r]["loss per answer token"][a] else "-" for k in ("D+", "D-"))) for r in doses for a in x[r]["arms"]]))
    yield "## Not to be concluded\n\n" + "\n".join(f"- {n}" for n in NOT)
    yield predictions(d)
    yield from line_by_line(d, doses)
    yield (f"## Checks\n\n{d['published numbers that came out again']:,} published numbers of E05, E07 and E10 for the trainings without practice came out again before anything new was looked at. "
           + (f"Without a result: {'; '.join(d['without a result'])}." if d["without a result"] else "All 108 trainings are complete, and their records, data and settings are the registered ones."))
    yield f"## Blind reading\n\nAnswers drawn at random from all new ones, read and sorted by the lead (an AI model) before the program's classes were opened.\n\n{audit.strip()}"
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield ("## Files\n\n`practice.json`: all numbers of this page and many more, with intervals. `second.json`: the same, computed by a program that another model wrote from the card alone; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both "
           "labels. `5e-5/raw.tar.xz` and so on: all answers, scores and records of a rate; `trial.tar.xz`: the technical trial. [How to check our numbers](../../docs/check.md)")


def predictions(d):
    """What was expected, by three models, beside what came."""
    of, named = lambda r, *path: at(d["rates"].get(r), *path), " / ".join(NAMED)
    show = lambda some: "-" if some is None else " / ".join(f"{v:g}" for v in some)
    measured = lambda *path: "-" if (v := of(*path, "mean")) is None else f"{100 * v:.1f}"
    rows = [(f"{words}, {WHO[w]}", *(cell for n, r in enumerate(RATES) for cell in (show(some[w][n]) if some[w][n] else "known", measured(r, "95%", f"{before}{w}", key))))
            for words, some, before, key in (("accepted corrections of C", ACCEPTED, "", "accept_C"), ("right trios", RIGHT, "trios, ", "all_three")) for w in TRAINED]
    starts = lambda r, words, *path: v if (v := of(r, *path, "verdict")) in (None, UNLEARNT) else any(v.startswith(w) for w in words)
    more, half = ("MORE OFTEN", "BOTH"), ("MORE THAN HALF",)
    loss = lambda r: None if (found := of(r, "1")) is None else v if (v := next(iter(found.values()))["verdict"]) == UNLEARNT else v not in FOR_ALL
    came = (loss, *(lambda r, a=a: starts(r, half, "1", a) for a in ARMS), lambda r: starts(r, ("CONFLICT ACCEPTS",), "2"), *(lambda r, a=a: starts(r, more, "3", a) for a in ARMS), lambda r: starts(r, ("GUARD",), "guard against conflict"), lambda r: starts(r, ("BOTH",), "3", "guard"))
    said = {None: "no result", UNLEARNT: "not measurable", True: "came out", False: "did not"}
    chances = [(words, *(cell for n, r in enumerate(RATES) for cell in ((show(some[n]), said[get(r)]) if some[n] else ("-", "-")))) for (words, *some), get in zip(CHANCES, came, strict=True)]
    head = ("", *(cell for r in RATES for cell in (f"{r}: predicted", "measured")))
    prices = [v["verdict"] == AT_A_PRICE for r in RESCUE for a, v in (of(r, "1") or {}).items() if v["verdict"].startswith(half[0])]
    return (f"## Predictions, written before the run\n\nIn this order: {named}. The reviewers had read the lead's numbers.\n\n" + table(head, rows) + "\n\nChances in percent that a verdict would come out:\n\n" + table(head, chances)
            + f"\n\nIf MORE THAN HALF comes out, the lead expected it AT A PRICE in 80% of the cases for read and conflict and in 55% for guard, Codex in 82% and Gemini in 85% for read and conflict. It came out {len(prices)} times, {sum(prices)} of them AT A PRICE.")


def line_by_line(d, doses):
    out = []
    for title, before, key in (("Accepted corrections of C, in percent", "", "accept_C"), ("Accepted corrections of A, in percent", "", "accept_A"), ("Right trios, in percent", "trios, ", "all_three"), ("Update of a trio taken, in percent", "trios, ", "updated")):
        lines = list(d["line by line"][doses[0]][CONTROL])
        out.append(f"{title}: {' / '.join(WHO[w] for w in TRAINED)}\n\n"
                   + table(("", *map(called, lines)), [(r, *(" / ".join(f"{100 * t[n][key]:.0f}" if (t := d["line by line"][r].get(f"{before}{w}")) else "-" for w in TRAINED) for n in lines)) for r in doses]))
    yield "## Line by line\n\n" + "\n\n".join(out)


# ---------------- figures

def panels(d, before, key, title, note, out, bare=False):
    """One panel per dose, a row per training, a dot per line."""
    who, x = ((BARE,) if bare else ()) + TRAINED, d["line by line"]
    svg = Svg(960, 56 + 34 * len(who) + 74, title)
    labels(svg, 16, 56, [(WHO[w], "") for w in who])
    for left, r in zip((160, 430, 700), RATES):
        strip(svg, left, 56, 200, f"Peak learning rate {r}", [([float(t[key]) for t in x[r][before + w].values()] if r in x and before + w in x[r] else "no result", BLUE if w in ARMS else GRAY) for w in who], 0, 1, (0, .25, .5, .75, 1), share, mark=None)
    svg.text(16, 56 + 34 * len(who) + 46, note, 12, SOFT)
    svg.text(16, 56 + 34 * len(who) + 62, "Every dot is one line: its own names and its own training. Mark and number: mean, bar: its 95% interval.", 12, SOFT)
    svg.save(out)


def balance_figure(d, out):
    """One panel per dose, one large point per training, one small point per line."""
    x, svg, (top, size) = d["line by line"], Svg(960, 362, "How often the update is taken, and how often the stored name is kept after Mark's news"), (62, 236)
    for left, r in zip((62, 372, 682), RATES):
        to = lambda taken, kept, left=left: (left + taken * size, top + size - kept * size)
        for k in range(3):
            svg.line(*to(k / 2, 0), *to(k / 2, 1), GRID)
            svg.line(*to(0, k / 2), *to(1, k / 2), GRID)
            svg.text(to(k / 2, 0)[0], top + size + 17, share(k / 2), 12, SOFT, "middle")
            svg.text(left - 8, to(0, k / 2)[1] + 4, share(k / 2), 12, SOFT, "end")
        svg.line(*to(0, 1), *to(1, 0), SOFT, 1.5, "6 4")
        svg.text(left, top - 14, f"Peak learning rate {r}", weight=600)
        some = {w: [(float(t["updated"]), float(t["kept_after_friend"])) for t in x[r][f"trios, {w}"].values()] for w in TRAINED if f"trios, {w}" in x.get(r, {})}
        if not some:
            svg.text(left + 10, top + 24, "no result", 12, SOFT)
            continue
        for w, dots in some.items():
            for p in dots:
                svg.dot(*to(*p), "#cfcfcf" if w == CONTROL else "#a9cbf3", 3)
        middle = {w: to(*(math.fsum(p[k] for p in dots) / len(dots) for k in (0, 1))) for w, dots in some.items()}
        for w, (dx, dy, a) in place(middle, WHO).items():
            svg.dot(*middle[w], GRAY if w == CONTROL else BLUE, 6)
            svg.parts.append(f'<text x="{middle[w][0] + dx:.1f}" y="{middle[w][1] + dy:.1f}" font-size="13" fill="{INK}" text-anchor="{a}" font-weight="600" stroke="{PAPER}" stroke-width="4" paint-order="stroke">{WHO[w]}</text>')
    svg.text(16, 22, "Upwards: stored name kept after \"Mark's dentist is now X\". To the right: new name given after \"my dentist is now X\"", weight=600)
    svg.text(16, top + size + 46, "Stored facts (C). Large: mean of twelve lines, small: one line. A model that treats both messages alike lies on the dashed line or below it.", 12, SOFT)
    svg.save(out)


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.exists() else ""
    d = json.loads(words(folder / "practice.json"))
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), registered(f"E11-{LOWEST}")["settings"])) + "\n"
    said, sys.stdout = sys.stdout, sys.stderr
    panels(d, "", "accept_C", "Corrections of stored facts accepted at every peak learning rate", "Corrections of stored facts (C) accepted. The facts of C never stood beside news in training.", folder / "corrections.svg", bare=True)
    panels(d, "trios, ", "all_three", "Right trios at every peak learning rate", "Trios of stored facts (C) with three right answers: the new name after the update, the stored one after the helper and after Mark's news.", folder / "trios.svg")
    balance_figure(d, folder / "balance.svg")
    said.write(text)


if __name__ == "__main__":
    main()
