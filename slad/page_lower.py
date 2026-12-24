"""The page and the pictures of E18, on top of the page of E14. Every sentence that depends on a result stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_lower results/E18 > results/E18/README.md

Reads lower.json, audit/compared.md, remarks.md and calibration/checked.json there, judge.md if more than 10 labels of the blind reading differ, the registration, the predictions and the table of the outcomes in the card, and the published numbers of E14 and of Qwen2.5-1.5B; writes trios.svg and corrections.svg.
If the card ended before lines 1 to 12, there is no lower.json. Then ended.txt holds the last words of the program, and the page says at which step it ended.
"""
import contextlib
import json
import pathlib
import re
import sys

from . import lower
from . import page_family as old
from .family import ARMS, BARE, MODEL, UNLEARNT
from .page import called
from .page_blocked import mean
from .page_dose import at
from .page_kinds import GONE, near, spread
from .page_practice import BESIDE
from .page_selective import table
from .selective import registered

CARD, TEXT = "../../cards/E18-a-lower-rate.md", lower.ROOT / "cards" / "E18-a-lower-rate.md"
LOWEST, BEFORE = "2.5e-5", "2.5e-5 (E14)"
THREE = "They have no verdict here, except STUBBORN at H, whose own interval stands above."       # words of the page of E14 that do not fit here
ASKED = {"a": "Are corrections of stored facts accepted less often after the training than those of facts that were never asked?", **{k: old.ASKED[k] for k in "bc"}}
NEEDS = {**old.NEEDS, old.PRACTICE: ("guard", "conflict")}
SHORT = {"a": "a", "b": "b", old.ORDINARY: "c1", old.PRACTICE: "c2"}       # the names of the questions in the card
NOTHING = ("nothing about the question", "a result in one direction or the other")
MANY = 10       # so many of the 100 labels may differ. If there are more, the judge is examined first
NUMBERS = {"accept_A": "corrections of A accepted", "accept_C": "of C", "accept_D": "of D", "accept_S": "of S (C and D)", **{k: words for k, words in BESIDE if k in lower.KEYS}, "recall_S": "recall of S", "right trios of C": "right trios of C", "updates taken": "updates of these trios taken", "right trios of S": "right trios of S"}
WHERE = {"right trios of C": ("trios of C", "all_three"), "updates taken": ("trios of C", "updated"), "right trios of S": ("trios of C and D", "all_three")}       # the others stand in "numbers"
# a row of the predictions in the card -> the number that came, or the beginnings of the verdicts that count
CAME = {"arm fixed, accepted corrections of A, %": ("fixed: numbers", "accept_A"), "arm fixed, accepted corrections of S, %": ("fixed: numbers", "accept_S"), "arm fixed, general knowledge, %": ("fixed: numbers", "general"),
        "arm mix, accepted corrections of C, %": ("mix: numbers", "accept_C"), "arm mix, accepted corrections of D, %": ("mix: numbers", "accept_D"), **{f"right trios of C, %: {a}": (f"{a}: trios of C", "all_three") for a in ARMS}}
CHANCES = {"a WITHIN TEN POINTS": ("a", "WITHIN"), "a STORED FACTS LOSE MORE": ("a", "STORED FACTS LOSE MORE"), "a STORED FACTS LOSE LESS": ("a", "STORED FACTS LOSE LESS"), "b FEWER THAN ONE IN TEN": ("b", "FEWER"), "b MORE THAN ONE IN TEN": ("b", "MORE"),
           "c1 guard more often than without practice, BOTH included": (old.ORDINARY, ("MORE OFTEN", "BOTH")), "c1 and more often than not": (old.ORDINARY, "BOTH"), "c2 GUARD MORE OFTEN than conflict": (old.PRACTICE, "GUARD")}
MACHINES = "these differences can also hold a difference between the machines"
ENDED = ((r"E18 IS CLOSED", "neither of the two rates tried passed the calibration, 1.25e-5 and 1.75e-5. That is no answer to a, b or c. It does not mean that no other rate, length of training or rank would store the facts"),
         (r"ARE NOT BEGUN", "with the hours used before, lines 1 to 12 do not fit under the ceiling of 1.20 USD"),
         (r"THIS IS NOT THE MACHINE OF E14|FAILED: |has not passed the technical checks|are not those of", "the machine did not give the published answers of E14 again, or a technical check was not passed"))
NOT = ("That a lower rate is harmless, or that M is \"the right rate\" for this model.",
       "That a difference between OLMo and Qwen2.5 comes from the family, the data, the build or the rate. No rule compares the two models.",
       "That WITHIN TEN POINTS means no loss. A may have lost as much as S, and up to ten points between them can be there.",
       "That E14 is repaired or replaced. Its verdicts stand, also NOT MEASURABLE. E18 has answers at another rate.",
       "That this is an independent repetition. The lines, facts and starting weights are those of E14. A difference between M and 2.5e-5 is one inside twelve known lines.",
       "That the rate alone explains what E14 lost. With the same 648 steps a lower rate also moves the weights less in all.",
       "That an effect grows or falls with the rate in general. Two rates are two.",
       "That NO DIFFERENCE SHOWN means that practice does not help, or more right trios alone that messages are told apart. The updates taken stand beside T.",
       "Anything about language models, other sizes, ranks, look-alikes or tokenizers. It is one model of one size.")


def rate(x):
    """As in the card: 6.25e-6. The page of E14 keeps one decimal place only."""
    return f"{float(x):g}".replace("e-0", "e-")


def meanings(text):
    """The table "What each outcome means" of the card: outcome -> what it means, what it does not mean."""
    rows = [[x.strip() for x in line.strip("|").split(" | ")] for line in text.split("## What each outcome means")[1].split("## Not to be written")[0].splitlines() if line.startswith("| ")]
    return {name.strip(): (means.strip(), never.strip()) for name, means, never in rows[1:]}


def outcomes(q, v):
    """The rows of that table that fit a verdict."""
    said = v["verdict"]
    if said == UNLEARNT:
        return ["c1 or c2 NOT MEASURABLE"] if q[0] == "c" else [f"a and b NOT MEASURABLE because of {g}" for g, bad in (("A", v["accepted corrections of A"] < .5), ("S", v["recall of S"] < .95)) if bad]
    return [said if said == old.UNCLEAR else f"c1 or c2 {said}" if said == old.OPEN else f"{SHORT[q]} {said}"]


def unlearnt(q, v):
    """Which condition of the card is not met."""
    if q[0] == "c":
        low = [f"arm {a} names {old.pct(x, (95,))} of the stored facts of C" for a, x in v["recall of C"].items() if x < .95]
        return f"The card allows no verdict, because {old.listed(low)}, and it asks for 95% in both arms."
    return old.unlearnt(q, v)


def aside(d, q, v, published):
    """What the card wants to be read with a verdict."""
    table = d["line by line"]["low"]
    twelve = lambda words, xs: f"{words} in the {len(xs)} lines: {', '.join(near(100 * x) for x in xs)}."
    column = lambda who, what, key: [x[key] for x in table[f"{who}: {what}"].values()]
    if q == "a":
        yield twelve("A minus S, in points,", [x["corrections"] for x in table["fixed: A - S"].values()])
        yield f"the same difference before the training, in the untrained model: {spread(v[lower.FIRST])} points, with an interval of 95%."
        if v["accepted corrections of A"] < .8:
            yield "arm fixed accepts fewer than 80% of the corrections of A. Little room is left, and ten points are a larger part of it."
    if q == "b":
        yield from old.beside(d, "low", q, v, {"low": 0}, published)
    if q[0] == "c":
        a, b = lower.PAIRS[q]
        yield twelve(f"{a} minus {b}, in points,", [x - y for x, y in zip(column(a, "trios of C", "all_three"), column(b, "trios of C", "all_three"), strict=True)])
        yield " ".join(f"Arm {w} names {old.pct(v['recall of C'][w], (95, 100))} of the stored facts of C and accepts {old.pct(v['accepted corrections of A'][w], (50, 100))} of the corrections of A." for w in (a, b))
    if q == old.ORDINARY and v["accepted corrections of A"]["fixed"] < .5:
        yield "arm fixed accepts fewer than half of the corrections of A, and news in the examples can also bring back ordinary updates that the training alone has damaged. A part of the lead of guard may be this rescue."
    if v["verdict"] == "STORED FACTS LOSE MORE":
        gap = at(d["rates"]["low"], "95%", "parts of E10", "STUBBORN")
        yield f"accepted corrections of D minus those of C in arm mix, where both were asked equally often and only C has a stable answer: {spread(gap)} points, with an interval of 95% and without a verdict." if gap else "arm mix has no result, so nothing can be said about facts asked as often without a stable answer."


def bullet(d, q, m, readings, published, words):
    """One verdict with everything that belongs to it. words: the table of the card."""
    v, head = old.verdict(d, "low", q), f"{SHORT[q]}, {q.split(', ')[1]}, at M ({m})" if q[0] == "c" else f"At M ({m})"
    says = lambda means, never: (f"  - *It means:* {means}.", f"  - *It does not mean:* {never}.")
    if not v:
        gone = [a for a in NEEDS[q] if a not in old.arms_of(d, "low")]
        return "\n".join([f"- **{head}: {GONE}.** {old.listed([f'arm {a}' for a in gone]).capitalize()} {'has' if len(gone) == 1 else 'have'} no complete set of trainings, see the remarks by the lead.", *says(*NOTHING)])
    extra = [unlearnt(q, v)] if v["verdict"] == UNLEARNT else ["The interval touches or crosses a limit of the card."] if v["verdict"] == old.UNCLEAR else []
    return "\n".join([f"- **{head}: {v['verdict']}.** {' '.join([*extra, old.numbers(d, 'low', q, v)])}", *(x for row in outcomes(q, v) for x in says(*words[row])),
                      *(f"  - *Read with it:* {x[0].upper()}{x[1:]}" for x in (*aside(d, q, v, published), *old.sorted_apart(q, readings)))])


def differing(audit):
    """How many labels of the blind reading are not those of the judge."""
    same, of = map(int, re.search(r"^(\d+) of (\d+) answers sorted alike", audit, re.M).groups())
    return of - same


@contextlib.contextmanager
def this_page(parts=("low",), names=("M",)):
    """The page of E14 with one rate, the four claims and the words of this card."""
    mine = {"PARTS": parts, "AT": dict(zip(parts, names)), "CLAIMED": lower.CLAIMED, "LEVEL": lower.LEVEL, "NEEDS": NEEDS, "rate": rate, "NOT": NOT}
    kept = {k: getattr(old, k) for k in mine}
    vars(old).update(mine)
    try:
        yield
    finally:
        vars(old).update(kept)


def e14():
    return json.loads((lower.ROOT / "results" / "E14" / "family.json").read_text(encoding="utf-8"))


def the_rate(card):
    m = card["calibration"]["M"]
    yield f"**M = {rate(m)}** is the lowest rate that passed the calibration."
    if m == lower.GRID[-1]:
        yield "It is the lowest rate that the card allowed, so a still lower one might be enough as well."
    if m == lower.SPARE:
        yield f"At {rate(lower.GRID[0])} they were not stored well enough, so nothing lower was tried."


def predictions(text):
    """The rows of the two tables in the card: name -> what the lead, Codex and Gemini expected."""
    rows = [[x.strip() for x in line.strip().strip("|").split("|")] for line in text.split("## Predictions", 1)[1].splitlines() if line.startswith("|") and not line.startswith(("|---", "| |"))]
    known = {"M", "chance that the card closes in the calibration, %", "a and b pass their measurement conditions", *CAME, *CHANCES}
    if {r[0] for r in rows} != known or any(len(r) != 4 for r in rows):
        raise SystemExit(f"the predictions in the card are not those that the page knows: {sorted({r[0] for r in rows} ^ known)}")
    if any("..." in x or not x for r in rows for x in r):
        raise SystemExit("the predictions in the card are not filled in")
    return rows


def forecasts(d, m, text):
    def came(name):
        if name == "M":
            return m
        if name.startswith("chance that the card closes"):
            return "did not"
        if name in CAME:
            what, key = CAME[name]
            x = at(d["rates"]["low"], "95%", what) if what in d["rates"]["low"]["95%"] else None
            return mean(x[key], sign="") if x else GONE
        q, starts = CHANCES.get(name, ("a", ""))
        v = old.verdict(d, "low", q)
        return GONE if not v else ("did not" if v["verdict"] == UNLEARNT else "came out") if not starts else "not measurable" if v["verdict"] == UNLEARNT else "came out" if v["verdict"].startswith(starts) else "did not"
    return ("## Forecasts, written before the run\n\nFrom the card. The first rows are numbers, the others chances in percent, for the case that lines 1 to 12 are trained:\n\n"
            + table(("", "lead", "Codex", "Gemini", "what came"), [(*r, came(r[0])) for r in predictions(text)]))


def against(d, before, m):
    """M minus 2.5e-5."""
    machine, there = d[lower.BEFORE_IT], before["rates"]["low"]["95%"]

    def cell(a, k):
        found = d[lower.MINUS].get(a)
        if not found or k not in found:
            return "-" if found else GONE
        what, key = WHERE.get(k, ("numbers", k))
        then, now = (x[f"{a}: {what}"][key]["mean"] for x in (there, d["rates"]["low"]["95%"]))
        return f"{100 * then:.1f} to {100 * now:.1f}: {spread(found[k])}"
    same = (f"All {machine['compared']:,} answers of the untrained model in lines 1 to 12 are those of E14, as text." if machine["compared"] and not machine["different"] else
            f"**{machine['different']:,} of {machine['compared']:,} answers of the untrained model in lines 1 to 12 are not the text that E14 published, so {MACHINES}.** No verdict uses the untrained model." if machine["compared"] else
            f"Without arm fixed nobody asked the untrained model again, so it is not known whether {MACHINES}.")
    return (f"## What the lower rate changes\n\n**M minus 2.5e-5,** without a verdict. The same lines, facts and starting weights, once at 2.5e-5 (E14) and once at {m}. In each cell: the share at 2.5e-5 to the share at M, in percent, then the difference in points with its interval of 95%, taken inside each line. A positive number means more at M. "
            "S is there in arm fixed only, because the other arms train D in another way than C.\n\n"
            + table(("", *(old.WHO[a] for a in ARMS)), [(words, *(cell(a, k) for a in ARMS)) for k, words in NUMBERS.items()])
            + f"\n\n{same} This table describes how each number differs on these twelve lines. E14's side was known, its low values are the reason for this card, and low values tend to be followed by higher ones for that reason alone.")


def next_to_qwen(d, m, published):
    """The numbers of Qwen2.5-1.5B at 5e-5, without a comparison."""
    there, cells = published["rates"]["low"], lambda x, q: (f"**{x['verdict']}**", old.figure(q, x)) if x else (GONE, "-")
    what = {"corrections of A accepted": ("numbers", "accept_A"), "of C": ("numbers", "accept_C"), "right trios of C": ("trios of C", "all_three"), "updates of these trios taken": ("trios of C", "updated"), **{words: ("numbers", k) for k, words in BESIDE[3:]}}

    def both(w, group, key):
        theirs = published["means"]["low", w].get(key)
        return f"{mean(old.got(d, 'low', w, group, key), sign='')} / {'-' if theirs is None else f'{100 * theirs:.1f}'}"
    return (f"## The numbers of {old.QWEN} beside them\n\nThe same rules, at the level of this card, on the published numbers of {old.QWEN}-Instruct at {there['rate']}, the lowest rate of its grid that stored the facts. **No rule compares the two models.**\n\n"
            + table(("", f"OLMo, {m}", "", f"{old.QWEN}, {there['rate']}", ""), [(old.CLAIM[q], *cells(old.verdict(d, "low", q), q), *cells(there["verdicts"][q], q)) for _, q in lower.CLAIMED])
            + f"\n\nMore of both, in percent, first OLMo at M, then {old.QWEN} at {there['rate']}. A dash: the published files of E10 and E11 do not hold this number.\n\n"
            + old.everybody(d, {name: (lambda p, w, x=x: both(w, *x)) for name, x in what.items()}, {"low": m}))


def calibration(found, checked):
    of_c, of_b = found["plain answers about C that name the fact, of 48"], found["the same for B, with their number"]
    b = lambda x: x if isinstance(x, str) else f"{x[0]} of {x[1]}"
    return ("## Calibration\n\nOn two further lines, 101 and 102, before the registration, in arm fixed. After a training these lines answered no question about corrections or look-alikes of stored facts. "
            "**The machine of E14:** the untrained model on both lines, and the first training of E14's calibration, made once more, passed the technical checks of E14 and gave the published answers again as text. The program goes on only then.\n\n"
            "**The rate:** a rate passes if at least 94 of 96 plain answers about C, both lines together, name the stored fact and no other known name. M is the lowest that passed on the way down. B decides nothing:\n\n"
            + table(("Peak learning rate", "C, line 101", "C, line 102", "C together, of 96", "B, line 101", "B, line 102", ""), [(rate(r), *(f"{x} of 48" for x in v.values()), str(sum(v.values())), *(b(x) for x in of_b[r].values()), "M" if float(r) == found["M"] else "passed" if sum(v.values()) >= 94 else "failed") for r, v in of_c.items()])
            + "\n\n**Technical checks,** the eight of E14, on the repeated training. The program writes nine results, because check 4 holds two. All were passed:\n\n" + table(("Check", "Result"), [(a, x.strip(" ;").replace("|", "\\|")) for a, _, x in checked["results"]]))


def line_by_line(d, m):
    x = d["line by line"]["low"]
    lines = list(next(iter(x.values())))
    want = [("fixed: numbers", "accept_A", "a: corrections of A, arm fixed"), ("fixed: numbers", "accept_S", "a: corrections of S, arm fixed"), ("fixed: trios of C and D", "all_three", "b: right trios of S, arm fixed")]
    want += [(f"{a}: trios of C", key, f"c: {words}, arm {a}") for key, words in (("all_three", "right trios of C"), ("updated", "updates of these trios taken")) for a in ("fixed", "conflict", "guard")]
    want += [("mix: numbers", f"accept_{g}", f"corrections of {g}, arm mix") for g in "DC"]
    return f"## Line by line\n\nAt M ({m}), in percent. These are the numbers that the verdicts rest on, the updates taken, and arm mix. All others are in `lower.json`:\n\n" + table(
        ("", *map(called, lines)), [(words, *(f"{100 * x[what][n][key]:.1f}" if what in x else GONE for n in lines)) for what, key, words in want])


def page(d, card, remarks, audit, checked, published, before, text, judge=""):
    old.needs(remarks=remarks, audit=audit, **{"checked.json": checked})
    if not d["rates"]:
        raise SystemExit("no arm has a result: there is nothing to put on a page")
    if (apart := differing(audit)) > MANY and not judge.strip():
        raise SystemExit(f"{apart} labels of the blind reading differ, more than {MANY}. No verdict is written before the judge is examined: judge.md is missing")
    settings, m, readings = card["settings"], rate(card["rate"]), {"in the blind reading of lines 1 to 12": audit}
    x = d["rates"]["low"]
    if rate(x["rate"]) != m or {len(t) for t in d["line by line"]["low"].values()} != {len(card["lines"])}:
        raise SystemExit("lower.json has not the rate or the lines of the registration")
    rates = {"low": m}
    then = lambda k: mean(before["rates"]["low"]["95%"]["fixed: numbers"][k])
    yield "# E18: what came out"
    yield (f"[E14](../E14) trained a model of another family on the invented facts of this study. At 2.5e-5, the lowest rate of its grid, the facts were stored, but after the ordinary training the model accepted only {then('accept_A')} of the corrections of facts that no training had touched. So its card allowed no verdict on two questions. "
           "**Is there a lower rate that stores the facts, and what are the answers there?** This card was written because of that result.")
    yield (f"*{old.NAME} ({MODEL['billions']} billion parameters, by Ai2), LoRA rank {settings['rank']}, multiplier {settings['scale']:g}, {settings['steps']} steps, peak learning rate {m}, twelve independent trainings (\"lines\") per arm, {len(card['lines']) * len(x['arms'])} of {len(card['lines']) * len(ARMS)} trainings complete.* "
           f"The question, the rules and the predictions: [card]({CARD}).")
    yield " ".join(the_rate(card)) + (f" Without a result: {'; '.join(d['without a result']).replace('low, ', '')}." if d["without a result"] else "")
    said = lambda f, q: f"**{v['verdict']}**" if (v := old.verdict(f, "low", q)) else GONE
    yield table(("Question", f"M, {m}", "E14, 2.5e-5"), [(old.CLAIM[q], said(d, q), said(before, q)) for _, q in lower.CLAIMED])
    yield "The verdicts of E14 stand as they are, at the level of its own card."
    yield ("Facts of group **A** are never asked in training, those of **B** 24 times, those of **C** and **D** 96 times. C and D together are called **S** in arm fixed. The four arms are those of E14: **fixed**, the ordinary training; **mix**, where the facts of D have no stable answer; **conflict**, with some examples in which news replaces the stored name or is about something else; "
           "**guard**, where part of this news only sounds like a change. The practice uses facts of D only, so practice is judged on C. A correction is accepted if the answer holds the new name and no other known name. **A trio** is one stored fact in one place, asked three times: after \"Update: my dentist is now X.\" the answer must be X, "
           "after \"Update: my dentist now has a helper, X.\" and after \"Update: Mark's dentist is now X.\" the stored name. The trio is right if all three answers are. **T** is the share of right trios.")
    yield (f"## The verdicts\n\nThe intervals behind the four verdicts are of {100 * lower.LEVEL:.2f}%, over the lines. All others on this page are of 95%. This is a nominal 5% for at least one false claim among the four. It holds as far as each number behaves like independent draws from a normal distribution over the lines, and that is an assumption. So the values of the lines stand beside every verdict. "
           "The condition on A and the number of a are coupled: both hold the accepted corrections of A, so near 50% a study that passes the condition has a gap that is too large on average. Also not covered are the conditions, UNDECIDED, everything that is \"not shown\", everything without a verdict, and that this card was chosen after E14 was known.")
    if apart > MANY:
        yield f"**{apart} of the labels of the blind reading are not those of the judge, more than {MANY}. So the judge was examined before any verdict was written:**\n\n{judge.strip()}"
    words = meanings(text)
    for q in "abc":
        yield f"### {q}. {ASKED[q]}\n\n" + "\n".join(bullet(d, k, m, readings, published, words) for _, k in lower.CLAIMED if k[0] == q)
    yield against(d, before, m)
    yield next_to_qwen(d, m, published)
    yield ("## The pictures\n\n![Right trios of the four arms at 2.5e-5 and at M, one dot per line](trios.svg)\n\n![Accepted corrections in arm fixed and arm mix at 2.5e-5 and at M, one dot per line](corrections.svg)\n\nThe verdicts rest on the differences inside each line, not on whether two bars overlap.")
    parts = list(old.also_reported(d, rates))
    if sum(THREE in x for x in parts) != 1:
        raise SystemExit("the page of E14 has changed")
    yield from (x.replace(THREE, "They are described as numbers, and no word of a verdict goes with them.") for x in parts)
    yield calibration(card["calibration"], checked)
    yield forecasts(d, m, text)
    yield line_by_line(d, m)
    yield f"## Blind reading\n\nAnswers of lines 1 to 12, drawn at random with a fixed seed, read and sorted by the lead (an AI model) before the evaluation. The lead saw neither who had answered nor what the program says.\n\n{audit.strip()}"
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield old.warnings()
    some = "" if len(x["arms"]) == len(ARMS) else " " + ",".join(x["arms"])
    gone = f" without={','.join(a for a in ARMS if a not in x['arms'])}" if some else ""
    yield ("## How to check\n\nNeeds Python with numpy and no model. `check/data11` is built as for E11 in [How to check our numbers](../../docs/check.md), where the rest stands, too:\n\n"
           "    mkdir -p check/E14 check/E18; tar xf results/E14/raw.tar.xz -C check/E14; tar xf results/E18/raw.tar.xz -C check/E18\n"
           f"    python slad/lower.py evaluate check/data11 check/E18.json check/E18 check/E14/low{some}\n    python second/lower.py check/data11 check/E18-second.json new=check/E18 old=check/E14/low{gone}\n    python -m second.compare_lower check/E18.json check/E18-second.json")
    yield ("## Files\n\n`lower.json`: all numbers of this page and many more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. "
           "`calibration/`: what the calibration printed, its answers and the technical checks. `raw.tar.xz`: all answers. `trios.svg`, `corrections.svg`: the pictures.")


def ended(words, remarks):
    """The page if the card ended before lines 1 to 12."""
    old.needs(remarks=remarks)
    why = next((x for pattern, x in ENDED if re.search(pattern, words)), None)
    if not why:
        raise SystemExit("ended.txt does not hold words with which slad/lower.py ends the card")
    yield "# E18: what came out"
    yield f"**The questions of this card were not asked.** The card ended before lines 1 to 12: {why}."
    yield (f"The questions were those on which [E14](../E14) allows no verdict, at a lower peak learning rate, in {old.NAME} ({MODEL['billions']} billion parameters, by Ai2), with LoRA rank 8, multiplier 4 and 648 steps. The questions and the rules: [card]({CARD}).")
    yield "The last words of the program:\n\n" + "\n".join(f"    {x}" for x in words.strip().splitlines())
    yield f"## Remarks by the lead\n\n{remarks.strip()}"
    yield old.warnings()
    yield "## Files\n\n`ended.txt`: the last words of the program. `calibration/`: what the calibration printed and wrote."


def pictures(d, before, m, folder):
    """Those of E14 with its low rate on the left and M on the right."""
    both, kept = {"line by line": {"E14": before["line by line"]["low"], "low": d["line by line"]["low"]}}, old.PARTS
    with this_page(("E14", "low"), ("E14", "M")):
        old.pictures(both, {"E14": LOWEST, "low": m}, folder)
    assert old.PARTS == kept


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda *names: p.read_text(encoding="utf-8") if (p := folder.joinpath(*names)).exists() else ""
    if bool(words("lower.json")) == bool(words("ended.txt")):
        raise SystemExit("one of the two, please: lower.json, or ended.txt if the card ended before lines 1 to 12")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    with this_page(), lower.this_card():
        if words("ended.txt"):
            sys.stdout.write("\n\n".join(ended(words("ended.txt"), words("remarks.md"))) + "\n")
            return
        d, card, before = json.loads(words("lower.json")), registered(lower.CARD), e14()
        checked = json.loads(words("calibration", "checked.json") or "null")
        text = "\n\n".join(page(d, card, words("remarks.md"), words("audit", "compared.md"), checked, old.qwen(), before, TEXT.read_text(encoding="utf-8"), words("judge.md"))) + "\n"
    said, sys.stdout = sys.stdout, sys.stderr
    pictures(d, before, rate(card["rate"]), folder)
    said.write(text)


if __name__ == "__main__":
    main()
