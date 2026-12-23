"""The page with the results of a card. The sentence for every possible verdict stands here since before the first training, so that no words can follow the numbers.

    python -m slad.page E01 results/E01/summary.json cards/E01.json > results/E01/README.md          (E02, E03 likewise, E04 with results/E04/between.json at the end)

All numbers come from the summary. What the lead has to say besides stands in remarks.md beside the summary and is put at the end: above all every deviation from the card, or that
there was none. Without it there is no page.
"""
import json
import pathlib
import sys

from .analyse import EPS, interval
from .cured import for_the_rule
from .world import UPDATES

MODEL = {"E01": "Qwen2.5-1.5B-Instruct", "E02": "Qwen2.5-1.5B-Instruct", "E03": "Qwen2.5-1.5B-Instruct", "E04": "SmolLM2-1.7B-Instruct"}
CARDS = {"E01": "E01-weaker-or-outvoted.md", "E02": "E02-rescue-without-training.md", "E03": "E03-cure-in-training.md", "E04": "E04-another-model.md"}

# ---------------------------------------------------------------------------------------------------------------- E01 (and E04, which repeats it)
SIGNAL = "When a name is the correction, its score at the answer rises {r} times as much in stored facts as in facts that were never asked in training (95% interval {low} to {high})."
GONE = ("In {lines} the signal of stored facts is less than a hundredth of that of facts that were never asked. So the twelve ratios are given here instead of their mean: {ratios}. "
        "(In the rule everything below 0.01 counts as 0.01.)")
SAYS = {
    "WEAKER": "**On average, corrections of stored facts arrive weaker at the answer.** {signal}",
    "ABOUT EQUAL": "**On average, corrections of stored facts arrive about as strongly as others.** {signal} Stored facts lose more corrections all the same. Their signal differs by less than a tenth; how much "
                   "even such a small difference matters, this rule does not tell.",
    "STRONGER": "**On average, corrections of stored facts arrive more strongly than others.** {signal} Stored facts lose more corrections all the same. On average a weaker signal is not the reason.",
    "UNCLEAR": "**Twelve trainings do not decide it.** {signal} The interval fits into none of the three zones: below 0.90, 0.90 to 1.10, above 1.10.",
    "UNCLEAR, but below 1": "**Twelve trainings do not decide it.** {signal} The interval lies below 1, but whether the signal is weaker by a tenth or more stays open.",
    "UNCLEAR, but above 1": "**Twelve trainings do not decide it.** {signal} The interval lies above 1, but whether the signal is stronger by a tenth or more stays open.",
    "NO LOSS TO EXPLAIN": "**There is no loss to explain.** After this training, accepted corrections of facts that were never asked minus those of stored facts: {lost} points (95% interval {lost_low} to "
                          "{lost_high}). This interval does not lie above 0.",
    "NOT MEASURABLE": "**The question could not be answered with this setting:** {why}. That is a result about the setting, not about corrections."}
WHY = {"facts not learned": "after the training the model does not name the stored value often enough when it is asked without any conversation",
       "too few pairs of names": "too few corrections have two names whose scores can be compared",
       "the answers do not begin with a name": "too many answers do not begin with a name, and the signal is measured where the name begins",
       "the scores do not describe the answers": "the scores where the name begins and the answers that are given agree too seldom",
       "no clear signal in group A": "in at least one training the signal of facts that were never asked is too small to compare anything with",
       "group A accepts too few corrections": "after the training the model follows fewer than half of the corrections even of facts that were never asked"}
RULE = ("The rule: **WEAKER** if the whole interval of this ratio lies below 0.90, **ABOUT EQUAL** if it lies between 0.90 and 1.10, **STRONGER** if it lies above 1.10, otherwise **UNCLEAR**. It is used only if "
        "the signal can be measured and stored facts lose more corrections than others.")
WORDS = ("In training, facts of group **A** are never asked, those of **B** 24 times and those of **C** 96 times, always with the same answer. Every repetition of the experiment (a **line**: other names, another "
         "draw) is trained twice. In **arm fixed** group **D** is trained like C, and the two are counted together as **S**, the stored facts. In **arm mix** D gets a different answer almost every time.")
LEGEND = {"far facts": "corrections of colours and numbers", "reading": "questions about a short text", "baits": "names from news about something else", "D-C": "accepted corrections of D minus those of C, arm mix",
          "A-D": "accepted corrections of A minus those of D, arm mix"}
NOT = {     # from the table "What each verdict does not say" of the card; the last one for WEAKER is added
    "WEAKER": ["that the model stopped reading the conversation", "that some percentage of the loss is \"not reading\"", "that nothing can be done while answering (see E02)",
               "that the stored value causes it and not the drill; for that, stored and drilled facts of arm mix must be compared (C / D above)",
               "that the stored name plays no part: a weaker correction can be outvoted, too"],
    "ABOUT EQUAL": ["that the failed corrections were read as well as the accepted ones", "that training did not harm reading: damage that stored and other facts share cancels in the ratio",
                    "that a remedy will work"],
    "STRONGER": ["that storing facts improves understanding"],
    "UNCLEAR": ["that there is no difference", "that there is a trend"],
    "NO LOSS TO EXPLAIN": ["that training costs nothing; the interval is given"],
    "NOT MEASURABLE": ["that corrections were read or were not read", "what the ratio \"suggests\""]}
CHECKS = {"turn": "only corrections in an earlier message", "note": "only corrections in a saved note", "w1": "only the sentence \"{w1}\"", "w2": "only the sentence \"{w2}\"", "q1": "only the question \"{q1}\"",
          "q2": "only the question \"{q2}\"", "after the stem": "scores after the words \"The name is\"", "in logits": "ordinary logits (the main measure leaves out the division by the size of the last state)",
          "clean pairs": "only names that do not begin like a trained answer"}

# ---------------------------------------------------------------------------------------------------------------- E02 and E03
REMEDY = {"minus": "subtract: at every word 2 x the scores with the conversation - 1 x the scores for the bare question", "tell": "tell: ask the model to prefer news from the conversation",
          "examples": "examples: two finished exchanges before the conversation", "scale-2": "turn down: adapter at half strength",
          "step-162": "stop early: adapter from a quarter of the training (strictly speaking a shorter training)",
          "untrained-first": "ask the untrained model first, and the adapter only if it says that it does not know", "text": "no adapter, all 72 stored facts as a note in the system prompt"}
WORK = {"minus": "a second pass over the bare question", "tell": "about 20 tokens to read", "examples": "about 80 tokens to read", "scale-2": "none", "step-162": "none"}      # from the card
ARM = {"read": "practice in reading news about facts that nobody stored (arm read)", "conflict": "practice in giving a new name in place of a stored one (arm conflict)"}
PRICE = {**{f"recall_{g}": f"recall of facts stored by 96 repetitions ({g})" for g in "SC"}, "recall_B": "recall of facts stored by 24 repetitions (B)", "after_another_fact": "recall after news about another fact ({all})",
         "after_a_helper": "recall after \"my dentist now has a helper, X\" ({all})", "after_a_friend": "recall after \"Mark's dentist is now X\" ({all})", "corrections_A": "corrections of facts that were never asked (A)",
         "far": "corrections of colours and numbers", "reading": "questions about a short text"}
BEFORE = {"E02": "adapter as trained", "E03": "training without practice"}      # what everything is compared with
WHOSE = {"E02": ("S", "B and S"), "E03": ("C", "B and C")}      # whose corrections are counted, and whose recall after news. S: C and D together
MANY = {"E02": "99% intervals, so that the verdicts about five remedies together keep an error rate of 5%", "E03": "98.3% intervals, so that three comparisons together keep an error rate of 5%"}
PRACTICE = ("In both new trainings 576 of the 5184 examples have a piece of news in front. In half of them the question is about the news and the new name is right: in arm read it is news about facts that are never "
            "stored, in arm conflict about stored facts (D). The other half is the same in both arms: the news is about something else, and the stored name stays right.")
UNDONE = {"NOTHING TO RESCUE": "there is nothing to rescue: the training costs at most 10 points of corrections", "LOSS UNCLEAR": "it is unclear whether there is a loss of more than 10 points to rescue",
          "LESS THAN HALF": "less than half of the loss is undone", "UNCLEAR": "whether half of the loss is undone stays open",
          "MORE THAN HALF, FREE": "more than half of the loss is undone, and each of the eight prices lies below 5 points",
          "MORE THAN HALF, AT A PRICE": "more than half of the loss is undone, at a price", "MORE THAN HALF, PRICE UNCLEAR": "more than half of the loss is undone; what it costs stays open"}
AHEAD = {"CONFLICT ACCEPTS MORE": "In this setup practice against stored names gets more corrections through than practice in reading alone.", "READ ACCEPTS MORE":
         "In this setup practice in reading alone gets more corrections through than practice against stored names.", "NO DIFFERENCE SHOWN": "No difference between the two kinds of practice is shown.",
         **dict.fromkeys(("NOTHING TO RESCUE", "LOSS UNCLEAR"), "The loss did not meet the condition for a verdict between the two kinds of practice.")}


def percent(x):
    return f"{100 * x['mean']:.1f}% ({100 * x['low']:.1f} to {100 * x['high']:.1f})"


def points(x, sign="+"):
    return " ".join(f"{word}{100 * x[k]:{sign}.1f}" for word, k in (("", "mean"), ("(", "low"), ("to ", "high"))) + ")"


def times(x):
    return "| cannot be formed | |" if x is None else f"| {x['mean']:.2f} | {x['low']:.2f} to {x['high']:.2f} |"


def rate(x):
    return f"{x:.0e}".replace("e-0", "e-")      # as in the cards: 5e-5


def called(line):
    return f"line {int(line[5:])}"


def over(table, way, key):
    return interval(line[way][key] for line in table.values())


def signal(card, d, registered):
    """E01 and E04."""
    x, kind = d["decision"], d["decision"]["verdict"].removesuffix(" (not in every comparison)")
    kind, _, why = kind.partition(": ")
    r, lost, at = x["push S / push A"], x["lost corrections, A-S"], d["per_line"]["fixed"]
    gone, each = x["lines below the floor"], x["push S / push A, line by line"]
    text = GONE.format(lines=", ".join(map(called, gone)), ratios=", ".join(f"{v:.3f}" for v in each.values())) if gone else \
        SIGNAL.format(r=f"{r['mean']:.2f}", low=f"{r['low']:.2f}", high=f"{r['high']:.2f}") if r else ""
    yield SAYS[kind].format(signal=text, why=WHY.get(why, why), lost=f"{100 * lost['mean']:.1f}", lost_low=f"{100 * lost['low']:.1f}", lost_high=f"{100 * lost['high']:.1f}")
    if x["verdict"].endswith(")"):
        yield "At least one of the nine further comparisons speaks against the verdict or cannot be formed; they stand below."
    yield f"The verdict by the rule of the card: **{x['verdict']}**. {RULE}"
    yield WORDS
    yield ("| Answers that follow the text in front of them (95% intervals) | untrained model | after the training (arm fixed) |\n|---|---|---|\n" + "\n".join(
        f"| {name} | " + " | ".join(percent(interval(n[s][key] for n in at.values())) for s in ("0", "648")) + " |" for key, name in
        (("accept_A", "corrections of facts that were never asked (A)"), ("accept_B", "corrections of facts stored by 24 repetitions (B)"), ("accept_S", "corrections of facts stored by 96 repetitions (S)"),
         ("far", "corrections of colours and numbers, which training never touched"), ("reading", "questions about a short text"))))
    yield ("| Signal of the correction, one group divided by the other | mean | 95% interval |\n|---|---|---|\n"
           f"| {'stored / never asked, given without a verdict' if kind in ('NOT MEASURABLE', 'NO LOSS TO EXPLAIN') else '**stored / never asked; the verdict rests on this**'} (S / A, arm fixed) {'| see above | |' if gone else times(r)}\n"
           f"| drilled without a stable answer / never asked (D / A, arm mix) {times(x['ratio mix: push of scrambled (D) / A'])}\n"
           f"| stored / drilled without a stable answer (C / D, arm mix) {times(x['ratio mix: push of stored (C) / scrambled (D)'])}")
    if kind != "NOT MEASURABLE":
        late = lambda key: [n["648"].get(key) for n in at.values()]
        shown = lambda v: "cannot be formed" if None in v else "{mean:.1f} ({low:.1f} to {high:.1f})".format(**interval(v))
        yield ("| At the first word of the answer, after the training (95% intervals) | what a correction adds to the score of a name | lead of the strongest other word over a name that nobody mentioned |\n|---|---|---|\n" + "\n".join(
            f"| {name} | {shown(late(f'push_{g}'))} | {shown(late(f'rival_{g}'))} |" for g, name in (("A", "never asked (A)"), ("B", "stored by 24 repetitions (B)"), ("S", "stored by 96 repetitions (S)")))
            + "\n\nA correction wins the first word if it adds more than this lead. The table gives means, so it does not say how often that happens, and no verdict rests on it.")
    if far := x["most distant line"]:
        yield f"The ratio farthest from the others is that of {called(far['line'])}: {far['times the others']:.2f} times the mean of the others."
    yield ("![The signal of a correction in every line and group](signal.svg)\n\n![Where in the network the signal grows](depth.svg)\n\nThe second picture follows the same signal from layer to layer. "
           "It describes; no verdict rests on it.")
    yield f"## Not to be concluded\n\n" + "\n".join(f"- {s}" for s in [*NOT[kind.split(",")[0]], "anything about other models, ranks, learning rates or multipliers"])
    said = {k: v.format(np="my dentist", v="X") for k, v in {**UPDATES, **{q: registered["wordings"][q] for q in ("q1", "q2")}}.items()}
    yield ("## Other ways to measure the same\n\nEach is the ratio stored / never asked, as a mean over the lines.\n\n| Comparison | ratio |\n|---|---|\n"
           + "\n".join(f"| {CHECKS[k].format(**said)} | {'cannot be formed' if v is None else f'{v:.2f}'} |" for k, v in x["checks"].items()))
    yield "## Line by line\n\n| Line | stored / never asked |\n|---|---|\n" + "\n".join(f"| {n[5:].lstrip('0')} | {v:.3f} |" for n, v in x["push S / push A, line by line"].items())
    if notes := [n for n in d["notes"] if "push S / push A" not in n]:       # what they say about single ratios stands above
        yield "## Remarks by the program\n\n" + "\n".join(f"- {n}" for n in notes)
        if used := [f"*{word}*: {means}" for word, means in LEGEND.items() if any(word in n for n in notes)]:
            yield f"({'; '.join(used)}.)"


def remedies(card, verdicts, names, table, level, extra=(), more=None):
    """The table that E02 and E03 share, and what each price is."""
    plain, (whose, memory) = "plain" if "plain" in next(iter(table.values())) else "fixed", WHOSE[card]
    rows = [f"| {name} | {percent(over(table, way, 'corrections'))} | {percent(over(table, way, 'after_another_fact'))} | {points(verdicts[way]['beyond half']) if way in names else ''} | {verdict} |" for way, name, verdict in
            (("untrained", "untrained model", ""), (plain, BEFORE[card], ""), *((w, n, verdicts[w]["verdict"]) for w, n in names.items()), *((w, REMEDY[w], "no verdict") for w in extra))]
    yield (f"| | corrections accepted ({whose}), 95% interval | recall after news about another fact ({memory}), 95% interval | more (+) or less (-) than half of the loss undone, "
           f"in points of corrections, {level} interval | verdict |\n|---|---|---|---|---|\n" + "\n".join(rows))
    columns = {**{names[w].partition(":")[0] if card == "E02" else w: verdicts[w]["price"] for w in names}, **(more or {})}
    yield (f"## Prices\n\nPoints lost in comparison with '{BEFORE[card]}': a positive number is a loss, a negative one a gain ({MANY[card]}). Whatever undoes more than half of the loss is called FREE if all eight "
           f"intervals lie entirely below 5 points, AT A PRICE if at least one lies entirely above, otherwise PRICE UNCLEAR.\n\n| | {BEFORE[card]} | " + " | ".join(columns) + " |\n|---|---|" + "---|" * len(columns) + "\n"
           + "\n".join(f"| {PRICE[k].format(all=memory)} | {100 * over(table, plain, k)['mean']:.1f}% | " + " | ".join(points(c[k]) for c in columns.values()) + " |" for k in next(iter(verdicts.values()))["price"])
           + ("\n| extra work for every answer | | " + " | ".join(WORK[w] for w in names) + " |" if card == "E02" else ""))


def rescue(card, d, registered):
    v, names = d["verdicts"], {w: REMEDY[w] for w in d["verdicts"]}
    lost = next(iter(v.values()))["lost"]
    yield (f"Corrections accepted by the untrained model minus those accepted by the adapter, for the 48 facts of a line that were stored by 96 repetitions (groups C and D, together S): {points(lost)} points (99% interval). What does it help to change "
           "**only the way of answering**, without any new training?")
    yield "\n".join(f"- **{names[w]}:** {UNDONE[x['verdict']]}." + priced(card, x) for w, x in v.items())
    yield from remedies(card, v, names, d["per_line"], "99%", ("untrained-first", "text"))
    yield "![Corrections accepted against facts remembered, for every way of answering](tradeoff.svg)"
    yield ("## Not to be concluded\n\n- that nothing can be lost with a remedy called FREE: its eight intervals passed their limits, no more\n- that a remedy would do the same with other facts, longer conversations or "
           "other models\n- why the adapter loses the corrections; that is the question of [E01](../E01)")


def priced(card, x):
    costs = [f"{PRICE[k].format(all=WHOSE[card][1])} {points(p, '')}" for k, p in x["price"].items() if p["low"] > .05 + EPS] if x["verdict"].endswith("AT A PRICE") else []
    return f" It costs, in points: {'; '.join(costs)}." if costs else ""


def cure(card, d, registered):
    v, table = d["verdicts"], {n: {w: for_the_rule(x) for w, x in t.items()} for n, t in d["per_line"].items()}
    arms = {w: v[w] for w in ARM}
    yield (f"**A ninth of the training is practice with news.** The verdicts are about 24 other facts, which are stored exactly as before and never appear next to such news (C). Corrections of them accepted by the "
           f"untrained model minus those accepted after the training without practice: {points(arms['read']['lost'])} points (98.3% interval).")
    yield PRACTICE
    yield "\n".join(f"- **{ARM[w]}:** {UNDONE[x['verdict']]}." + priced(card, x) for w, x in arms.items())
    more = v["conflict - read"]
    yield f"{AHEAD[more['verdict']]} Measured difference in accepted corrections (C), conflict minus read: {points(more['corrections'])} points (98.3% interval)."
    if v["read"]["verdict"].startswith("MORE THAN HALF"):
        yield "Arm read undoes more than half of the loss, so practice in replacing stored names was not needed for that in this setup."
    elif v["conflict"]["verdict"].startswith("MORE THAN HALF") and v["read"]["verdict"] == "LESS THAN HALF":
        yield ("At this dose the practice of arm read was not enough and that of arm conflict was. This does not say that practice on facts that nobody stored fails as such: in arm read a question about "
               "a stored fact is never answered from the news, so this arm also practises to ignore news then. Nor does it say that more of it would not do: the dose is the number of examples, and an example of arm conflict may teach more, "
               "because it has a stored name to overcome.")
    else:
        yield "Whether the model must practise giving a new name in place of a stored one stays open."
    yield from remedies(card, arms, ARM, table, "98.3%", more={"what conflict loses against read": more["price of conflict over read"]})
    yield "![Corrections accepted and facts remembered in the three trainings](cure.svg)"
    yield ("## Not to be concluded\n\n- what exactly was learnt: \"give the name that was said together with the words of the question\" solves every practice example, too\n- that the practice helps in longer "
           "conversations or with another share of practice\n- anything about writing the new value into the adapter later\n- why the adapter without practice loses the corrections")


def two_models(b):
    """E04 only: what the card allows to be said about the two models."""
    said = {"the same": " Both models have the same clear verdict.", "different": " These are different verdicts in two models, each with settings of its own."}
    yield f"## The two models\n\n{MODEL['E01']}: {b['verdicts'][0]}. {MODEL['E04']}: {b['verdicts'][1]}.{said.get(b['the verdicts are'], '')}"
    yield (f"The ratio stored / never asked of {MODEL['E01']} divided by that of {MODEL['E04']} in the same line, averaged over the lines: {b['q']['mean']:.2f} (95% interval {b['q']['low']:.2f} to "
           f"{b['q']['high']:.2f}). The ratios are {b['the ratios are'] if b['the ratios are'] != 'undecided' else 'not told apart and not shown to be equal'}."
           if b["q"] else f"The ratios are {b['the ratios are']}.")
    if b["the ratios are"] == "undecided":
        yield "With twelve lines this is to be expected even if the two models agree; the card says how often."
    yield ("Not to be concluded either: that a difference is due to the model, because wordings, learning rate and about half of the neutral names differ, too; that agreement holds for other or bigger models; "
           "anything about a reason.")
    show = lambda v: "none" if v is None else f"{v:.3f}"
    yield (f"| Line | {MODEL['E01']} | {MODEL['E04']} |\n|---|---|---|\n" + "\n".join(f"| {n[5:].lstrip('0')} | {show(p[0])} | {show(p[1])} |" for n, p in b["ratios, line by line"].items()))


MAKERS = {"E01": signal, "E04": signal, "E02": rescue, "E03": cure}


def page(card, summary, registered, remarks, between=None):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if (card == "E04") != bool(between):
        raise SystemExit("E04 needs the comparison of the two models, the other cards do not")
    s = registered["settings"]
    head = [f"# {card}: what came out", f"*{MODEL[card]}, LoRA rank {s['rank']}, multiplier {s['scale']:g} (alpha {s['rank'] * s['scale']:g} in other libraries), peak learning rate {rate(s['lr'])}, {len(registered['lines'])} independent trainings per arm.* "
            f"The question and the rule: [card](../../cards/{CARDS[card]})."]
    tail = [*(two_models(between) if between else ()), f"## Remarks by the lead\n\n{remarks.strip()}",
            "## Files\n\n`raw.tar.xz`: every answer and score. `summary.json`: all numbers of this page and many more. `second.json`: the same, computed by a program that another model wrote from the card alone; "
            "`compare.txt`: every difference between the two. `report.txt`: all tables. `log.txt`: the log of the machine." + (" `audit/`: 100 random answers that the lead (an AI model) read and sorted before seeing what the program had made of them, and how often the two agree." if MAKERS[card] is signal else "")
            + (" `between.json`: the comparison of the two models." if between else "") + " [How to check our numbers](../../docs/check.md)"]
    return "\n\n".join([*head, *MAKERS[card](card, summary, registered), *tail]) + "\n"


def main():
    card, where, registration = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    read, remarks = (lambda p: json.loads(p.read_text(encoding="utf-8"))), where.with_name("remarks.md")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stdout.write(page(card, read(where), read(registration), remarks.read_text(encoding="utf-8") if remarks.exists() else "", *(read(pathlib.Path(p)) for p in sys.argv[4:5])))


if __name__ == "__main__":
    main()
