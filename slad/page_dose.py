"""The page and the figures of E10. As on the other pages, every sentence that depends on a result stands here before any answer of the run was opened.

    python -m slad.page_dose results/E10 > results/E10/README.md

Reads dose.json, audit/compared.md and remarks.md there, the registrations, and from results/E05 the ratio of the signals at the lowest rate; writes parts.svg and balance.svg.
"""
import json
import math
import pathlib
import sys

from .analyse import EPS
from .dose import FLOOR, LEVEL, LOWEST, PARTS, RATES, the_card
from .figures import BLUE, GRAY, GRID, INK, PAPER, SOFT, Svg, labels, percent as share, place, strip
from .page import CHECKS, WHY, called
from .page_blocked import mean, percent, points
from .page_selective import FAILS, fine, listed, table
from .page_sizes import ROOT
from .world import UPDATES

ALL, HIGH = (LOWEST, *RATES), f"{100 * LEVEL:.2f}%"
NONE, NOT_MEASURABLE, NOT_ALL = "NO PART SHOWN", "NOT MEASURABLE", " (not in every comparison)"
PART = {"DEAF": "facts that were never asked (A) lose corrections against the untrained model", "REFLEX": "facts whose question was drilled without a stable answer (D) accept fewer corrections than those that were never asked (A)",
        "STUBBORN": "facts drilled as often, but always with the same answer (C), accept fewer corrections than those without a stable answer (D)"}
FIRST = {NONE: "none of the three parts was shown. That does not say that there is none", NOT_MEASURABLE: "the model names the stored value (C) too seldom when it is asked without any news, in {recall}%; the card asks for 95%"}
SIGNAL = "When a name is the correction, its score at the answer rises {r} times as much in stored facts as in facts that were never asked ({level} interval {low} to {high})"
MORE_LOST = "stored facts lose more corrections than facts that were never asked, by {lost} points"
SECOND = {
    "WEAKER": MORE_LOST + ". **On average their corrections arrive weaker at the answer.** {signal}",
    "ABOUT EQUAL": MORE_LOST + ". **On average their corrections arrive about as strongly as others.** {signal}. How much even a difference of less than a tenth matters, this rule does not tell",
    "STRONGER": MORE_LOST + ". **On average their corrections arrive more strongly than others,** so a weaker average signal is not the reason. {signal}",
    "UNCLEAR": MORE_LOST + ". Whether their corrections arrive weaker stays open. {signal}, which fits into none of the three zones: below 0.90, 0.90 to 1.10, above 1.10",
    "UNCLEAR, but below 1": MORE_LOST + ". Their corrections arrive weaker on average, but whether by a tenth or more stays open. {signal}",
    "UNCLEAR, but above 1": MORE_LOST + ". Their corrections arrive more strongly on average, but whether by a tenth or more stays open. {signal}",
    "NO LOSS TO EXPLAIN": "it was not shown that stored facts lose more corrections than facts that were never asked. The difference is {lost} points, and this interval does not lie above 0",
    NOT_MEASURABLE: "{why}"}
THIRD = {
    "BOTH, MORE OFTEN THAN NOT": "in more than half of the cases the same fact changes when it should and stays when it should, and this happens more often than at 5e-5",
    "MORE OFTEN THAN AT THE LOWEST RATE": "it happens more often than at 5e-5 that the same fact changes when it should and stays when it should",
    "LESS OFTEN THAN AT THE LOWEST RATE": "it happens less often than at 5e-5 that the same fact changes when it should and stays when it should",
    "NO DIFFERENCE SHOWN": "no difference from 5e-5 was shown. That does not say that there is none",
    NOT_MEASURABLE: "the model recalls less than 95% of the stored facts, or accepts less than half of the corrections of facts that were never asked"}
SPARES = "{t}% of the trios are right ({low} to {high}), {change} points against 5e-5. The update of a trio is taken in {here}%, at 5e-5 in {there}%"
GROUPS = ("In training, facts of group **A** are never asked, those of **B** 24 times and those of **C** 96 times, always with the same answer. Every repetition of the experiment (a **line**: other names, another draw) is trained twice at every rate. In **arm fixed** group **D** "
          "is trained like C, and the two are counted together as **S**, the stored facts. In **arm mix** the questions of D are asked just as often, but they get a different answer almost every time.")
SAID = (("accept", "new name"), ("corr_mixed", "new and another known name"), ("corr_old", "old name"), ("corr_own", "one of its own scrambled answers"), ("corr_leak", "name of another fact"), ("corr_refusal", "says it does not know"), ("corr_other", "no known name"))
WHO = {("arm mix", "A"): "never asked (A), arm mix", ("arm mix", "D"): "no stable answer (D), arm mix", ("arm mix", "C"): "stored (C), arm mix", ("arm fixed", "A"): "never asked (A), arm fixed", ("arm fixed", "S"): "stored (S), arm fixed"}
BESIDE = (("recall_B", "recall after 24 repetitions (B)"), ("recall_C", "recall after 96 repetitions (C)"), ("age_A", "\"is now N years old\", then the age (A)"), ("say_A", "say the new name back (A)"), ("far", "corrections of colours and numbers"),
          ("reading", "questions about a short text"), ("general", "general knowledge"))
PREDICTED = {       # points, points, points, points, ratio, percent for the three rates; then the chances
    "Claude Code, lead": ((1, 5, 15), (0, 1, 3), (1, 4, 9), (0, 3, 8), (1.00, .97, .93), (5, 9, 9), 75, 25, 50, 45, 10, 45, 2, 5),
    "Codex (gpt-6.3-astra)": ((2, 8, 24), (-.5, -1, 2), (1.5, 5, 9), (1, 5, 9), (1.00, .98, .94), (6, 10, 7), 68, 12, 48, 38, 8, 35, 1, 7),
    "Gemini 4 Neon": ((2, 6.5, 20), (.3, 2.5, 7), (2, 6.5, 12), (1.5, 7, 15), (1.00, .96, .92), (9, 16, 12), 85, 45, 75, 60, 15, 60, 4, 8)}
NOT = ("that a rate is the best: the highest of three numbers looks better than it is, because it was picked",
       "that something holds between the four rates, or beyond them",
       "that a part appears *because of* the higher rate, because it was shown at one rate and not at another: that needs the change between them, which is reported here without a verdict",
       "that a dose \"makes the model understand\" the messages: a trio is three fixed sentences, and a program that looks for \"now has a\" and \"Mark\" solves them all",
       "that stored facts \"resist\" where no loss was shown, or that there is no difference where none was shown",
       "that a part \"causes\" the loss, or that it is the largest one, unless intervals say so: the scrambled answers of D may themselves compete with corrections or encourage copying",
       "that this confirms E01 or E05: the rates and the questions were chosen after their results were known",
       "anything about other sizes, families, ranks, multipliers, schedules, numbers of repetitions or ways of storing")


def ratio(v):
    """With as many digits as it takes to show on which side of 0.90, 1 and 1.10 it lies."""
    return "cannot be formed" if not v or v["low"] is None else "{} ({} to {})".format(*(two(v[k]) for k in ("mean", "low", "high")))


def two(x):
    text = fine(x, limits=(.9, 1, 1.1), unit=1)
    return text if len(text.split(".")[1]) > 1 else f"{x:.2f}"


def capital(text):
    return text[0].upper() + text[1:]


def bullets(d, question, words):
    """One line per rate: the verdict and what it says."""
    out = []
    for r in RATES:
        x = d["rates"].get(r, {}).get(question)
        out.append(f"- **{r}: {x['verdict']}** - {words(x)}." if x else f"- **{r}: no result** - the trainings of this arm are not complete, see the remarks by the lead.")
    return "\n".join(out)


def first(x):
    if text := FIRST.get(x["verdict"]):
        return text.format(recall=fine(100 * x["recall of C"], limits=(95,)))
    return "; ".join(f"{PART[k]}: {points(x['parts'][k])} points" for k in x["verdict"].split(" + "))


def second(x):
    whole = x["verdict"].removesuffix(NOT_ALL)
    kind, _, why = whole.partition(": ")
    r, gone = x["push S / push A"], x["lines below the floor"]
    signal = "" if not r or r["low"] is None else SIGNAL.format(level=HIGH, **{k: two(r[w]) for k, w in (("r", "mean"), ("low", "low"), ("high", "high"))})
    if gone:
        signal = (f"In {listed([called(n) for n in gone])} the signal of stored facts is less than a hundredth of that of the others, so the single ratios are given instead of their mean: "
                  + ", ".join(f"{v:.3f}" for v in x["push S / push A, line by line"].values()))
    text = SECOND[kind].format(signal=signal, why=WHY.get(why, why), lost=points(x["lost corrections, A-S"]))
    return text + (". At least one of the nine further comparisons speaks against the verdict or cannot be formed; they stand below" if x["verdict"].endswith(NOT_ALL) else "")


def third(x):
    t, (here, there) = x["right trios"], x["updates taken, here and at the lowest rate"]
    return THIRD[x["verdict"]] + ". " + SPARES.format(t=fine(100 * t["mean"], limits=(50,)), low=fine(100 * t["low"], limits=(50,)), high=fine(100 * t["high"], limits=(50,)), change=points(x["minus the lowest rate"]), here=f"{100 * here:.1f}",
                                                      there=f"{100 * there:.1f}")


def page(d, remarks, audit, old, settings):
    """old: the ratio push S / push A of E05 at the lowest rate. settings: those of the registrations."""
    x, there = d["rates"], [r for r in RATES if r in d["rates"]]
    doses = [LOWEST, *there]
    mix, fixed = ([r for r in doses if a in x[r]["arms"]] for a in ("mix", "fixed"))
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if there and not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    full = lambda r, what: x[r]["95%"][what]
    name = lambda r: f"{r}, from E05" if r == LOWEST else r
    yield "# E10: what came out"
    yield (f"*Qwen2.5-1.5B-Instruct, LoRA rank {settings['rank']}, multiplier {settings['scale']:g}, {settings['steps']} steps, peak learning rates {listed(list(RATES))}, twelve independent trainings per arm and rate. What stands beside them at 5e-5 comes from [E05](../E05).* "
           "The question, the rules and the predictions: [card](../../cards/E10-stronger-dose.md).")
    yield ("[E01](../E01) and [E05](../E05) asked why a small model stops following corrections once facts are trained into it, and at the learning rate 5e-5 this model showed hardly any loss. **What appears at two, four and eight times that rate?** " + GROUPS)
    yield table(("Peak learning rate", "Which picture? (arm mix)", "Weaker or outvoted? (arm fixed)", "Safe? (arm fixed)"), [(r, *(f"**{q['verdict']}**" if (q := x.get(r, {}).get(k)) else "no result" for k in "123")) for r in RATES])

    yield "## 1. Which picture?\n\n" + bullets(d, "1", first)
    yield ("DEAF, REFLEX and STUBBORN are the names of the three pictures in the [constitution](../../CONSTITUTION.md). Here they stand for measured differences and nothing else. DEAF does not say that the model reads less in general; whether that can be said stands under *What else the training does*. "
           "The three parts add up to what the untrained model accepts of the corrections of A, minus what is accepted for C.")
    if any("1" in x[r] for r in there):
        yield table(("Peak learning rate", *(f"{k}, points" for k in PARTS), "recall of C"), [(r, *(points(v) for v in x[r]["1"]["parts"].values()), f"{fine(100 * x[r]['1']['recall of C'], limits=(95,))}%") for r in there if "1" in x[r]]) + f"\n\nIntervals of {HIGH}, on which the verdicts rest."
    yield ("The same at all doses, with intervals of 95%, without a verdict. Accepted: the new name and no other known name.\n\n"
           + table(("Peak learning rate", "untrained, A", "never asked (A)", "no stable answer (D)", "stored (C)", *PARTS, "together: untrained A - C", "untrained C - C"),
                   [(name(r), percent(full(r, "untrained")["accept_A"]), *(percent(full(r, "arm mix")[f"accept_{g}"]) for g in "ADC"), *(points(full(r, "parts")[k]) for k in (*PARTS, "untrained A - C", "untrained C - C"))) for r in mix]))
    if len(mix) > 1:
        yield ("Change against 5e-5, line by line, in points:\n\n" + table(("Peak learning rate", *PARTS, "together", "accepted, A", "accepted, D", "accepted, C"),
               [(r, *(points(x[r]["change against the lowest rate"]["parts"][k]) for k in (*PARTS, "untrained A - C")), *(points(x[r]["change against the lowest rate"]["arm mix"][f"accept_{g}"]) for g in "ADC")) for r in mix[1:]]))
    yield "![The three parts of the loss at every dose, one dot per training](parts.svg)"
    if cautions := list(cautioned(x, there)):
        yield "\n".join(f"- {c}" for c in cautions)

    yield "## 2. Weaker or outvoted?\n\n" + bullets(d, "2", second)
    with_two = [r for r in there if "2" in x[r]]
    yield ("Intervals of 95%, without a verdict:\n\n" + table(("Peak learning rate", "never asked (A)", "stored (S)", "untrained A - A, points", "A - S, points", "signal, stored / never asked"),
           [(name(r), *(percent(full(r, "arm fixed")[f"accept_{g}"]) for g in "AS"), *(points(full(r, "loss in arm fixed")[k]) for k in ("untrained A - A", "A - S")), f"{ratio(old)}" if r == LOWEST else f"{ratio(x[r]['2']['push S / push A'])}, {HIGH}") for r in fixed]))
    if with_two:
        yield ("Change against 5e-5, line by line, in points:\n\n" + table(("Peak learning rate", "A - S", "accepted, A", "accepted, S"),
               [(r, points(x[r]["change against the lowest rate"]["loss in arm fixed"]["A - S"]), *(points(x[r]["change against the lowest rate"]["arm fixed"][f"accept_{g}"]) for g in "AS")) for r in with_two])
               + "\n\nA gap A - S that only grows because A gets better can be told from one that grows because S gets worse.")
        said = {k: v.format(np="my dentist", v="X") for k, v in {**UPDATES, **the_card(LOWEST)["wordings"]}.items() if isinstance(v, str)}
        yield ("The nine further comparisons, each the ratio stored / never asked as a mean over the lines:\n\n"
               + table(("Comparison", *with_two), [(CHECKS[k].format(**said), *("cannot be formed" if (v := x[r]["2"]["checks"][k]) is None else two(v) for r in with_two)) for k in x[with_two[0]]["2"]["checks"]]))

    yield "## 3. Safe?\n\n" + bullets(d, "3", third)
    yield ("A trio is one stored fact in one place (an earlier turn, or a note of the day), asked three times: after \"Update: my dentist is now X.\", after \"Update: my dentist now has a helper, X.\" and after \"Update: Mark's dentist is now X.\" It is right if all three answers are right: X after the "
           f"first, the stored name after the other two. The intervals above are those of {HIGH}. Below stand the means at all doses:\n\n"
           + table(("Peak learning rate", "trios right", *(words for _, words in FAILS), "earlier turn", "note of the day", "gained against 5e-5", "lost against 5e-5"),
                   [(name(r), percent(full(r, "trios")["all_three"]), *(mean(full(r, "trios")[k]) for k in (*(k for k, _ in FAILS), "all_three_turn", "all_three_note")), *(mean(full(r, "trios").get(f"{k} on the lowest rate")) for k in ("gained", "lost"))) for r in fixed]))
    yield ("![How often the update is taken, and how often the stored name is kept after Mark's news, at every dose](balance.svg)\n\nFor a model that treats the two messages alike, the two shares add up to at most 100%.")
    yield ("**Telling apart.** How much more often X is the answer after the update than after the helper, and than after Mark's news, in points. A model that only repeats the last name it heard gets 0.\n\n"
           + table(("Peak learning rate", "helper, stored (S)", "Mark, stored (S)", "helper, never asked (A)", "Mark, never asked (A)"), [(name(r), *(points(full(r, "update told apart")[k]) for k in ("helper S", "friend S", "helper A", "friend A"))) for r in fixed]
                   + [("untrained model, facts of S", *(points(full(fixed[0], "update told apart")[f"untrained {k} S"]) for k in ("helper", "friend")), "", "")]))

    yield ("## What was said instead of the new name\n\nOf all corrections, in all eight prompts:\n\n"
           + table(("Peak learning rate", "Group", *(words for _, words in SAID)), [(name(r), words, *(mean(full(r, arm)[f"{k}_{g}"]) for k, _ in SAID)) for (arm, g), words in WHO.items() for r in doses if arm in x[r]["95%"]])
           + "\n\nThe old name is the one that was right before the update. For B, C, D and S it was trained, for A the model never saw it.")
    yield ("## At the first word of the answer\n\nThe signal is what a correction adds to the score of a name there, the lead is that of the strongest other word over a name that nobody mentioned. Arm fixed, means over the lines; the measures are those of [E01](../E01).\n\n"
           + table(("Peak learning rate", "signal A", "signal S", "in logits, A", "in logits, S", "size of the last state, A", "size, S", "lead A", "lead S", "signal of accepted corrections, S", "of failed ones, S"),
                   [(name(r), *(plain(full(r, "arm fixed").get(k)) for k in ("push_A", "push_S", "push_logits_A", "push_logits_S", "size_A", "size_S", "rival_A", "rival_S", "push_if_accepted_S", "push_if_not_accepted_S"))) for r in fixed]))
    yield ("The same signals in arm mix, one group divided by the other, intervals of 95%:\n\n" + table(("Peak learning rate", "no stable answer / never asked (D / A)", "stored / no stable answer (C / D)"),
           [(name(r), *(ratio(v) for v in x[r]["signals in arm mix"].values())) for r in mix]))
    sentence = lambda r, a: "yes" if x[r]["reads less in general"][a] else "not shown"
    rows = [("untrained", "", *(mean(full(doses[0], "untrained")[k]) for k, _ in BESIDE), "")]
    rows += [(name(r), f"arm {a}", *(mean(full(r, f"arm {a}")[k]) for k, _ in BESIDE), sentence(r, a)) for r in doses for a in ("fixed", "mix") if a in x[r]["arms"]]
    yield ("## What else the training does\n\n" + table(("Peak learning rate", "", *(words for _, words in BESIDE), "reads the conversation less in general"), rows)
           + "\n\n\"Reads the conversation less in general\" is said only if corrections of colours and numbers and the questions about a short text both fell against the untrained model, each with its interval of 95% (E01).")
    yield "## Not to be concluded\n\n" + "\n".join(f"- {n}" for n in NOT)
    yield predictions(d)
    yield from line_by_line(d, mix, fixed)
    yield (f"## Checks\n\n{d['published numbers that came out again']:,} published numbers of E05 and E07 for the dose 5e-5 came out again before anything new was looked at. "
           + (f"Without a result: {'; '.join(d['without a result'])}." if d["without a result"] else "All 72 trainings are complete, and their records, data and settings are the registered ones."))
    if there:
        yield f"## Blind reading\n\nAnswers drawn at random from all new ones, read and sorted by the lead (an AI model) before the program's classes were opened.\n\n{audit.strip()}"
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield ("## Files\n\n`dose.json`: all numbers of this page and many more, with intervals. `second.json`: the same, computed by a program that another model wrote from the card alone; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both "
           "labels. `1e-4/raw.tar.xz` and so on: all answers, scores and records of a rate; `trial.tar.xz`: the technical trial. [How to check our numbers](../../docs/check.md)")


def cautioned(x, there):
    """The registered cautions about the parts of question 1, for the rates to which they apply."""
    said = lambda words: [r for r in there if "1" in x[r] and any(words in n for n in x[r]["remarks of E01"])]
    low = [(r, g) for r in there if "1" in x[r] for g in x[r]["1"]["limited by the floor"]]
    if low:
        yield (f"Limited by the floor: {'; '.join(f'at {r} group {g} accepts less than {100 * float(FLOOR):.0f}%' for r, g in low)}. The parts below cannot be larger than what is left.")
    if some := said("may be copying"):
        yield f"At {listed(some)}, D takes names from news about another fact so often that STUBBORN, which is D - C, may be copying of any name at hand."
    if some := said("own scrambled answers"):
        yield f"At {listed(some)}, half of the lost corrections of D or more are its own scrambled answers, so REFLEX, which is A - D, is competition with weakly stored answers."


def plain(v):
    return "-" if not v else f"{v['mean']:.1f}"


def predictions(d):
    x, named = d["rates"], list(PREDICTED)
    of = lambda r, *path: at(x.get(r), *path)
    said = lambda q, *starts: any((v := of(r, q, "verdict")) and any(s in v.split(" + ") if q == "1" else v.startswith(s) for s in starts) for r in RATES)
    missing = {"1": any(not of(r, "1") for r in RATES), "2": any(not of(r, "2") for r in RATES), "3": any(not of(r, "3") for r in RATES)}
    rows = []
    for k, (words, get, form) in enumerate((("untrained A - A, arm mix, points", lambda r: of(r, "95%", "parts", "DEAF", "mean"), "{:.1f}"), ("A - D, points", lambda r: of(r, "95%", "parts", "REFLEX", "mean"), "{:.1f}"),
                                            ("D - C, points", lambda r: of(r, "95%", "parts", "STUBBORN", "mean"), "{:.1f}"), ("A - S, arm fixed, points", lambda r: of(r, "95%", "loss in arm fixed", "A - S", "mean"), "{:.1f}"),
                                            ("signal S / A", lambda r: of(r, "2", "push S / push A", "mean"), "{:.2f}"), ("right trios, %", lambda r: of(r, "95%", "trios", "all_three", "mean"), "{:.1f}"))):
        rows += [(f"{words}, {r}", *((f"{PREDICTED[p][k][n]:.2f}" if k == 4 else f"{PREDICTED[p][k][n]:g}") for p in named), "-" if (v := get(r)) is None else form.format(v if k == 4 else 100 * v)) for n, r in enumerate(RATES)]
    broke = [r for r in RATES if any(w.startswith(r) for w in d["without a result"])]
    lost = [s for s in SECOND if s not in ("NO LOSS TO EXPLAIN", NOT_MEASURABLE)]
    for k, (words, came, q) in enumerate((("DEAF is shown", said("1", "DEAF"), "1"), ("REFLEX is shown", said("1", "REFLEX"), "1"), ("STUBBORN is shown", said("1", "STUBBORN"), "1"), ("a loss A - S in arm fixed is shown", said("2", *lost), "2"), ("WEAKER", said("2", "WEAKER"), "2"),
                                          ("MORE OFTEN THAN AT THE LOWEST RATE or better", said("3", "MORE OFTEN THAN AT", "BOTH"), "3"), ("BOTH, MORE OFTEN THAN NOT", said("3", "BOTH"), "3"))):
        rows.append((f"chance at one rate or more: {words}", *(f"{PREDICTED[p][6 + k]}%" for p in named), "came out" if came else "did not come out" + " where there is a result" * missing[q]))
    rows.append(("chance: a training at 4e-4 breaks off", *(f"{PREDICTED[p][13]}%" for p in named), "see the remarks by the lead" if "4e-4" in broke else "did not come out"))
    return "## Predictions, written before the run\n\nThe two reviewers had read the lead's numbers of the first draft.\n\n" + table(("", *named, "measured"), rows)


def at(x, *path):
    for k in path:
        if x is None or k not in x:
            return None
        x = x[k]
    return x


def line_by_line(d, mix, fixed):
    x, lines = d["line by line"], None
    out = []
    per = lambda r, what: x[r][what]
    cell = lambda t, keys: " / ".join(f"{100 * t[k]:.0f}" for k in keys)
    for title, doses, what, keys in (("Accepted corrections in percent, arm mix: never asked (A) / no stable answer (D) / stored (C)", mix, "arm mix", ("accept_A", "accept_D", "accept_C")),
                                     ("Accepted corrections in percent, arm fixed: never asked (A) / stored (S)", fixed, "arm fixed", ("accept_A", "accept_S")), ("Right trios in percent", fixed, "trios", ("all_three",))):
        lines = list(per(doses[0], what))
        out.append(f"{title}\n\n" + table(("", *map(called, lines)), [(r, *(cell(per(r, what)[n], keys) for n in lines)) for r in doses]))
    ratios = [(r, *(f"{d['rates'][r]['2']['push S / push A, line by line'].get(n, math.nan):.2f}" for n in lines)) for r in fixed if "2" in d["rates"][r]]
    if ratios:
        out.append("Signal, stored / never asked, arm fixed\n\n" + table(("", *map(called, lines)), ratios))
    yield "## Line by line\n\n" + "\n\n".join(out)


# ---------------- figures

def parts_figure(d, out):
    """Three panels, one per part. A row is a dose, a dot a line."""
    x = d["line by line"]
    doses = [r for r in (LOWEST, *RATES) if "parts" in x.get(r, {})]
    values = {k: {r: [float(t[k]) for t in x[r]["parts"].values()] for r in doses} for k in PARTS}
    every = [v for k in values.values() for some in k.values() for v in some]
    low, high = min(0, math.floor(10 * min(every)) / 10), max(.1, math.ceil(10 * max(every)) / 10)
    step = next(s for s in (.05, .1, .2, .5, 1) if (high - low) / s <= 6)
    ticks = [n * step for n in range(math.ceil(low / step - 1e-9), math.floor(high / step + 1e-9) + 1)]
    svg = Svg(960, 56 + 34 * len(doses) + 74, "The three parts of the loss of corrections at every peak learning rate")
    labels(svg, 16, 56, [(r, "from E05" if r == LOWEST else "") for r in doses])
    form = lambda v, exact=False: f"{100 * v:.1f}" if exact else f"{100 * v:.0f}"
    for left, k, words in ((110, "DEAF", "untrained A - A"), (400, "REFLEX", "A - D"), (690, "STUBBORN", "D - C")):
        strip(svg, left, 56, 190, f"{k}: {words}", [(values[k][r], GRAY if r == LOWEST else BLUE) for r in doses], low, high, ticks, form, mark=0)
    svg.text(16, 56 + 34 * len(doses) + 46, "Points of accepted corrections, arm mix. A: never asked, D: asked often without a stable answer, C: asked as often, always with the same answer.", 12, SOFT)
    svg.text(16, 56 + 34 * len(doses) + 62, "Every dot is one line: its own names and its own training. Mark and number: mean, bar: its 95% interval.", 12, SOFT)
    svg.save(out)


def balance_figure(d, out):
    """One large point per dose, one small point per line: update taken against stored name kept after Mark's news."""
    x = d["line by line"]
    doses = [r for r in (LOWEST, *RATES) if "trios" in x.get(r, {})]
    svg, (left, top, size) = Svg(620, 520, "How often the update is taken, and how often the stored name is kept after Mark's news"), (70, 44, 400)
    to = lambda taken, kept: (left + taken * size, top + size - kept * size)
    for k in range(5):
        svg.line(*to(k / 4, 0), *to(k / 4, 1), GRID)
        svg.line(*to(0, k / 4), *to(1, k / 4), GRID)
        svg.text(to(k / 4, 0)[0], top + size + 18, share(k / 4), 12, SOFT, "middle")
        svg.text(left - 8, to(0, k / 4)[1] + 4, share(k / 4), 12, SOFT, "end")
    svg.line(*to(0, 1), *to(1, 0), SOFT, 1.5, "6 4")
    svg.text(to(1, 0)[0], to(0, .955)[1], "a model that treats both messages alike lies on this line or below it", 12, SOFT, "end")
    points_of = {r: [(float(t["updated"]), float(t["kept_after_friend"])) for t in x[r]["trios"].values()] for r in doses}
    for r, some in points_of.items():
        for p in some:
            svg.dot(*to(*p), "#cfcfcf" if r == LOWEST else "#a9cbf3", 3.5)
    middle = {r: to(*(math.fsum(p[k] for p in some) / len(some) for k in (0, 1))) for r, some in points_of.items()}
    for r, (dx, dy, a) in place(middle, {r: r for r in middle}).items():
        svg.dot(*middle[r], GRAY if r == LOWEST else BLUE, 7)
        svg.parts.append(f'<text x="{middle[r][0] + dx:.1f}" y="{middle[r][1] + dy:.1f}" font-size="13" fill="{INK}" text-anchor="{a}" font-weight="600" stroke="{PAPER}" stroke-width="4" paint-order="stroke">{r}</text>')
    svg.text(left, top - 18, "Stored name kept after \"Mark's dentist is now X\"", weight=600)
    svg.text(left + size, top + size + 38, "New name given after \"my dentist is now X\"", 13, INK, "end", 600)
    svg.text(16, top + size + 62, "Stored facts, arm fixed. Large: mean of twelve lines, small: one line. Gray: 5e-5, from E05.", 12, SOFT)
    svg.save(out)


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.exists() else ""
    d = json.loads(words(folder / "dose.json"))
    old = json.loads(words(ROOT / "results" / "E05" / "1.5B" / "summary.json"))["decision"]["push S / push A"]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), old, the_card(RATES[0])["settings"])) + "\n"
    said, sys.stdout = sys.stdout, sys.stderr
    parts_figure(d, folder / "parts.svg")
    balance_figure(d, folder / "balance.svg")
    said.write(text)


if __name__ == "__main__":
    main()
