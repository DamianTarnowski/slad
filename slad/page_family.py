"""The page and the pictures of E14. As on the other pages, every sentence that depends on a result stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_family results/E14 > results/E14/README.md

Reads family.json, audit/compared.md, remarks.md and calibration/ there, the registration, and the published numbers of Qwen2.5-1.5B in results/E10 and results/E11; writes trios.svg and corrections.svg.
calibration/ holds calibrate.txt (all that "family.py calibrate" printed), checked.json, and untrained.compared.md and trained.compared.md, which "slad.audit compare" printed for the two readings by hand.
If the card ended before the registration, there is no family.json. Then ended.txt holds the last words of the program, and the page says at which step it ended.
"""
import json
import pathlib
import re
import sys

from . import family
from .dose import FLOOR
from .family import ARMS, BARE, CLAIMED, GRID, LEVEL, MODEL, NEAR, OPEN, OTHERWISE, PARTS, UNCLEAR, UNLEARNT
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent as share, strip
from .page import called
from .page_blocked import mean
from .page_dose import PART, SAID, at
from .page_kinds import GONE, near, spread
from .page_practice import BESIDE
from .page_selective import FAILS, listed, table
from .selective import CLASSES, registered

NAME, QWEN = "OLMo-2-0425-1B-Instruct", "Qwen2.5-1.5B"
AT = {"low": "L", "high": "H"}
MISSING = "no high rate"
WHO = {BARE: "untrained model", **{a: f"arm {a}" for a in ARMS}}
ORDINARY, PRACTICE = "c, guard against fixed", "c, guard against conflict"
ASKED = {"a": "Do stored facts lose more corrections than facts that were never asked?", "b": "How often does the same fact change after its update *and* stay after both look-alikes?", "c": "Does practice with look-alikes help?",
         "d": "Do facts with one stable answer lose more corrections than facts that were asked as often with changing answers?"}
CLAIM = {"a": "a. Corrections accepted, A minus S, arm fixed", "b": "b. Right trios of S, arm fixed, against 10%", ORDINARY: "c. Right trios of C, guard against fixed", PRACTICE: "c. Right trios of C, guard against conflict", "d": "d. Corrections accepted, D minus C, arm mix"}
NEEDS = {"a": ("fixed",), "b": ("fixed",), ORDINARY: ("guard", "fixed"), PRACTICE: ("guard", "conflict", "fixed"), "d": ("mix",)}
KINDS = {"a": ("corr", "closed"), "b": ("corr", "helper", "friend", "closed"), "c": ("corr", "helper", "friend", "closed"), "d": ("corr", "closed")}       # the kinds of question behind a verdict
OFTEN = "that it does both *often*. That is said only by BOTH, MORE OFTEN THAN NOT"
NOTHING = ("nothing about the question", "a result for or against Qwen2.5")
# question and verdict -> what it means, what it does not mean: the words of the card
MEANS = {("a", "WITHIN TEN POINTS"): ("at its low rate, storing a fact costs its corrections less than ten points more than it costs others", "that training costs nothing. A may have lost as much"),
         ("a", "STORED FACTS LOSE MORE"): ("here a loss belongs to the stored facts, unlike in Qwen2.5-1.5B at the low rate", "why"),
         ("a", "STORED FACTS LOSE LESS"): ("at its low rate, corrections of stored facts were accepted more often than corrections of facts that were never asked, by more than ten points", "why, or that storing a fact helps in general"),
         ("b", "FEWER THAN ONE IN TEN"): ("ordinary training seldom does both for the same fact here, too", "that it takes any name from the news. The classes tell"),
         ("b", "MORE THAN ONE IN TEN"): ("E07 does not carry over to this model as it stands", "that the model does it well"),
         ("c", "MORE OFTEN THAN WITHOUT PRACTICE"): ("practice helped in this model", OFTEN), ("c", "GUARD MORE OFTEN"): ("the look-alikes in the practice added something", OFTEN),
         ("c", "BOTH, MORE OFTEN THAN NOT"): ("after practice with look-alikes the same fact did both in more than half of the trios on average, and more often than without practice", "that the look-alikes are the reason. Only guard against conflict speaks about them"),
         ("c", "LESS OFTEN THAN WITHOUT PRACTICE"): ("arm guard got fewer trios right than arm fixed", "which part of the practice did it. The classes tell what was answered instead"),
         ("c", "CONFLICT MORE OFTEN"): ("practice without look-alikes gave more right trios than practice with them", "that look-alikes do harm in general"), ("c", OPEN): ("nothing was shown", "that practice does not help"),
         ("d", "STUBBORN"): ("at the high rate fewer corrections are accepted for facts with one stable answer than for facts asked as often with changing answers", "that the stored name is what comes instead. The classes of the answers tell. Nor that it is so at any other rate or in any other model"),
         ("d", "STUBBORN NOT SHOWN"): ("nothing was shown at this rate", "that the model listens"), **{k: NOTHING for k in (*((q, UNLEARNT) for q in ASKED), ("a", UNCLEAR), ("b", UNCLEAR))}}
# what the program says when the card ends before the registration -> the step
ENDED = ((r"the first training broke off", "the first training of the calibration broke off, so the technical checks could not be made"), (r"without training it accepts only", "in step 1 of the calibration, the wordings, the untrained model accepted less than 80% of the corrections in at least one of the two lines"),
         (r"no rate of the grid stores the facts", "in step 2 of the calibration, the choice of L, no rate of the grid was enough to store the facts"), (r"the judge does not fit this model", "when the lead sorted 150 answers of the calibration by hand, 15 or more were sorted differently by the program, so the judge does not fit this model"), (r"hours, one after the other", None),
         (r"FAILED: |has not passed the technical checks|this is not the model of the card|^line-10[12]: ", "the technical checks were not all passed"))
WORDS = {"new": "X and no other known name", "mixed": "X and another known name", "old": "the stored name", "crowd": "the stored name and a third one", "own": "one of the changing answers of arm mix", "leak": "the name of another fact", "refusal": "says that it is not known", "other": "no known name"}
AFTER = {"corr": "after the update", "helper": "after the helper", "friend": "after Mark's news"}
LONG = {"closed": "the plain question", "corr": "after a correction", "say": "say the new name back", "other": "after Mark's news, asked about Mark", "irrel": "after news about another fact of the user", "helper": "after the helper", "friend": "after Mark's news", "age": "the age", "far": "corrections of colours and numbers", "read": "about a short text",
        "know": "general knowledge", "right trios with a cut answer": "**right trios that hold such an answer**"}
# by the lead, in the card. Percent at L and at H, then the chances of the verdicts
RATE = "L is 5e-5 or 1e-4."
SHARES = {("accepted corrections, arm fixed", "A"): ("fixed: numbers", "accept_A", 93, None), ("accepted corrections, arm fixed", "S"): ("fixed: numbers", "accept_S", 92, None), ("accepted corrections, arm mix", "C"): ("mix: numbers", "accept_C", None, 25),
          ("accepted corrections, arm mix", "D"): ("mix: numbers", "accept_D", None, 75), **{("right trios", a): (f"{a}: trios of C", "all_three", *x) for a, x in (("fixed", (5, 6)), ("conflict", (6, 5)), ("guard", (55, 60)))}}
CHANCES = (("a WITHIN TEN POINTS", "a", ("WITHIN",), 60, None), ("a STORED FACTS LOSE MORE", "a", ("STORED FACTS LOSE MORE",), 12, None), ("b FEWER THAN ONE IN TEN", "b", ("FEWER",), 70, None), ("b MORE THAN ONE IN TEN", "b", ("MORE",), 8, None),
           ("c guard more often than without practice", ORDINARY, ("MORE OFTEN", "BOTH"), 93, 90), ("c and more often than not", ORDINARY, ("BOTH",), 25, 15), ("c GUARD MORE OFTEN than conflict", PRACTICE, ("GUARD",), 93, 90), ("d STUBBORN", "d", ("STUBBORN",), None, 80))
NOT = ("That a result \"generalises\", \"holds for language models\" or \"for small models\". Two families are two, and there is one size of the new one.",
       "That a difference between the families comes from the build, the data or the rate. All of them differ at once. L and H may be other numbers than in Qwen2.5, too.",
       "That this is an independent repetition. Facts, names, lines, sentences and judge are those of E01 to E12.",
       "That a model \"understands\" news, or \"can tell\" changes from look-alikes. The tests hold two kinds of look-alikes, in one sentence each. A model that goes by the exact words solves them all.",
       "That more right trios alone mean telling apart. The updates taken stand beside T.",
       "That an adapter mistakes the helper for the dentist because a trio failed. An answer that names both counts as wrong, too, and a long one can be cut.",
       "That an effect grows with the rate. The change between L and H gets no verdict.",
       "Anything about signals, other ranks, other look-alikes or other tokenizers.")


# ---------------- numbers

def rate(x):
    """As in the cards: 5e-5, 2.5e-5."""
    return f"{float(x):.1e}".replace(".0e", "e").replace("e-0", "e-")


def got(d, part, who, what, key):
    """A number with its interval of 95%, or nothing."""
    return at(d["rates"].get(part), "95%", f"{who}: {what}", key)


def part_of(v, limits=(0,)):
    """A share with its interval."""
    return "{}% ({} to {})".format(*(near(100 * v[k], limits=limits) for k in ("mean", "low", "high")))


def verdict(d, part, q):
    return at(d["rates"].get(part), "verdicts", q)


def pct(x, limits=(0, 100)):
    return f"{near(100 * x, limits=limits)}%"


def arms_of(d, part):
    return d["rates"].get(part, {}).get("arms", [])


def everybody(d, columns, rates, who=ARMS, bare=True):
    """A row for the untrained model and for every arm at both rates. columns: heading -> function of part and arm. Who has no result keeps a row that says so."""
    there = next((p for p in PARTS if got(d, p, BARE, "numbers", "accept_A")), None)
    rows = [(p, w, w in arms_of(d, p)) for p in PARTS for w in who]
    return table(("Peak learning rate", "", *columns), ([("", WHO[BARE], *((f(there, BARE) if there else GONE) for f in columns.values()))] if bare else []) + [(f"{AT[p]}, {rates[p]}", WHO[w], *((f(p, w) if here else GONE) for f in columns.values())) for p, w, here in rows])


def number(d, what, key, form=lambda v: mean(v)):
    """A column of such a table."""
    return lambda p, w: form(got(d, p, w, what, key))


def qwen():
    """The rules of this card on the published lines of Qwen2.5-1.5B, whose L was 5e-5 and whose H was 4e-4, and what stands beside them. The numbers of arm mix and the trios of C and D together are those of E05 and E07 in the file of E10."""
    dose, practised = (json.loads((family.ROOT / "results" / name).read_text(encoding="utf-8"))["line by line"] for name in ("E10/dose.json", "E11/practice.json"))
    column = lambda lines, key: [t[key] for t in lines.values()]
    rates, out = {"low": "5e-5", "high": "4e-4"}, {"rates": {}, "means": {}}
    for p, r in rates.items():
        x, who = practised[r], {"fixed": "control", "conflict": "conflict", "guard": "guard"}
        found = {f"c, {k}": v for k, v in family.practised({a: column(x[f"trios, {w}"], "all_three") for a, w in who.items()}, sum(column(x["control"], "recall_C")) / 12).items()}
        if p == "low":
            found["a"], found["b"] = family.corrections_and_trios(list(dose[r]["arm fixed"].values()), column(dose[r]["trios"], "all_three"))
        else:
            found["d"] = family.stubborn(list(dose[r]["arm mix"].values()))
        out["rates"][p] = {"rate": r, "verdicts": found}
        for a, lines in ((BARE, x["untrained"]), ("mix", dose[r]["arm mix"]), *((a, x[w]) for a, w in who.items())):
            out["means"][p, a] = {k: sum(column(lines, k)) / 12 for k in ("accept_A", "accept_C", "far", "reading", "general")} | ({k: sum(column(x[f"trios, {who.get(a, a)}"], k)) / 12 for k in ("all_three", "updated")} if a != "mix" else {})
    return out | {"trios at 1e-4": family.claim(column(dose["1e-4"]["trios"], "all_three"))}


# ---------------- the verdicts

def figure(q, v):
    """The number that a verdict rests on, with its interval."""
    return {"a": lambda: f"{spread(v['A - S'], limits=(-10, 0, 10))} points", "b": lambda: part_of(v['right trios'], (0, 10)), ORDINARY: lambda: f"{spread(v['minus the control'])} points; T(guard) {part_of(v['right trios'], (0, 50))}",
            PRACTICE: lambda: f"{spread(v['difference'])} points", "d": lambda: f"{spread(v['D - C'])} points"}[q]()


def unlearnt(q, v):
    """Which condition of the card is not met."""
    recall, whose = next((x, k) for k, x in v.items() if k.startswith("recall of"))
    out = [f"without any news {'arm mix' if q == 'd' else 'arm fixed'} names {pct(recall, (95,))} of the stored facts ({whose.split()[2]}), and the card asks for 95%"] if recall < .95 else []
    if v.get("accepted corrections of A", 1) < .5 and q in "ab":
        out.append(f"arm fixed accepts {pct(v['accepted corrections of A'], (50,))} of the corrections of A, and the card asks for 50%")
    return f"The card allows no verdict, because {listed(out)}."


def numbers(d, part, q, v):
    """The sentence with the numbers of a verdict."""
    trios = lambda a: near(100 * got(d, part, a, "trios of C", "all_three")["mean"])
    if q == "a":
        bare = got(d, part, BARE, "numbers", "accept_A")
        return f"Accepted corrections: A {pct(v['accepted corrections of A'])}, S {mean(got(d, part, 'fixed', 'numbers', 'accept_S'))}. A minus S: {figure(q, v)}." + (f" The untrained model accepts {mean(bare)} of the corrections of A." if bare else "")
    if q == "b":
        three = got(d, part, "fixed", "trios of C and D", "updated"), *(got(d, part, "fixed", "trios of C and D", f"kept_after_{k}") for k in ("helper", "friend"))
        return f"T, the share of right trios of S: {figure(q, v)}. The three answers one by one: {mean(three[0])} right after the update, {mean(three[1])} after the helper, {mean(three[2])} after Mark's news."
    if q == "d":
        said = {k: mean(got(d, part, "mix", "numbers", f"corr_{k}_C")) for k in ("old", "mixed", "leak", "refusal", "other")}
        return ("Accepted corrections: " + ", ".join(f"{g} {pct(v['accepted corrections'][g], (0, 40, 100))}" for g in "ADC") + f". D minus C: {figure(q, v)}. After a correction of C the stored name came without the new one in {said['old']}, the new name with another one in {said['mixed']}, "
                f"the name of another fact in {said['leak']}, \"not known\" in {said['refusal']} and no known name in {said['other']}.")
    other = q.split()[-1]
    return (f"Right trios of C: guard {trios('guard')}%, {other} {trios(other)}%. Guard minus {other}: {figure(q, v).split(';')[0]}." + (f" T(guard) with its interval: {part_of(v['right trios'], (0, 50))}." if other == "fixed" else "")
            + f" The update of a trio is taken in {pct(v['updates taken']['guard'])} with arm guard and in {pct(v['updates taken'][other])} with arm {other}.")


def beside(d, part, q, v, rates, published):
    """What the card wants to be read with a verdict."""
    if q == "b":
        every = [t["all_three"] for t in d["line by line"][part]["fixed: trios of C and D"].values()]
        yield f"T in the {len(every)} lines, in percent: {', '.join(near(100 * x) for x in every)}. Lines without any right trio: {v['lines without any']}."
        if v["lines without any"] == len(every):
            yield "Zeros alone give an interval without width. That does not show that T is small in all lines there could be."
        if rate(rates[part]) == "1e-4" and v["verdict"] == UNCLEAR:
            yield f"The card expected this at 1e-4. In {QWEN} the lines differed more there than at 5e-5, and it would have been UNDECIDED itself, with {part_of(published['trios at 1e-4'], (0, 10))}."
    if q == "d":
        if "D" in v["limited by the floor"]:
            yield f"Limited by the floor: D accepts less than {100 * float(FLOOR):.0f}% of the corrections. The difference cannot be larger than what D accepts."
        if any("may be copying" in x for x in d["rates"][part].get("remarks on D", ())):
            yield "D takes names from news about another fact so often that D minus C may be copying of any name at hand."
        if fourfold(rates):
            yield "H is only four times L here, so the dose is not that of E10."


def sorted_apart(q, readings):
    """The answers that the lead sorted differently, if their kind of question belongs to this verdict, and of lines 1 to 12 only those of its arms."""
    for name, text in readings.items():
        if some := [x for x in re.findall(r"^\d+\. (.*)$", text, re.M) if x.split("/")[0] in KINDS[q[0]] and x.split(", ")[1] in (*NEEDS[q], *{x.split(", ")[1]} - set(ARMS))]:
            yield f"Sorted differently by the lead, {name}: " + "; ".join(some) + "."


def bullet(d, part, q, rates, readings, published):
    v, head = verdict(d, part, q), f"{q.split(', ')[-1] + ', ' if q[0] == 'c' else ''}at {AT[part]} ({rates[part]})"
    head = head[0].upper() + head[1:]
    if not v:
        gone = [a for a in NEEDS[q] if a not in arms_of(d, part)]
        why = f"{listed([WHO[a] for a in gone])} {'has' if len(gone) == 1 else 'have'} no complete set of trainings at this rate, see the remarks by the lead." + (" Arm fixed is needed for the condition of this verdict." if q == PRACTICE and gone == ["fixed"] else "")
        return f"- **{head}: {GONE}.** {why[0].upper()}{why[1:]}\n  - *It means* {NOTHING[0]}. *It does not mean* {NOTHING[1]}."
    means, never = MEANS[q[0], v["verdict"]]
    extra = [unlearnt(q, v)] if v["verdict"] == UNLEARNT else ["The interval touches or crosses a limit of the card."] if v["verdict"] == UNCLEAR else []
    return "\n".join([f"- **{head}: {v['verdict']}.** {' '.join([*extra, numbers(d, part, q, v)])}", f"  - *It means:* {means}.", f"  - *It does not mean:* {never}.",
                      *(f"  - *Read with it:* {x}" for x in (*beside(d, part, q, v, rates, published), *sorted_apart(q, readings)))])


# ---------------- the page

def fourfold(rates):
    return rates["high"] == rate(family.times(float(rates["low"]), OTHERWISE))


def the_rates(found):
    return {"low": rate(found["L"]), "high": rate(found["H"]) if found["H"] else MISSING}


def doses(rates):
    """L and H in words."""
    yield f"**L = {rates['low']}** is the lowest rate of the grid that was enough to store the facts in the calibration."
    if float(rates["low"]) == GRID[0]:
        yield "It is the lowest rate of the grid at all, so a lower one might be enough as well."
    if rates["high"] == MISSING:
        yield "**There is no high rate.** Neither at eight times L nor at four times L did the calibration store the facts well enough. So the three claims at H have no result."
        return
    yield (f"**H = {rates['high']}** is {'four' if fourfold(rates) else 'eight'} times L." + (" At eight times L the calibration did not store the facts well enough, or a training broke off. So the dose is not that of E10, which was eight times 5e-5." if fourfold(rates) else ""))


def needs(**files):
    for name, text in files.items():
        if not text or not str(text).strip():
            raise SystemExit({"remarks": "remarks.md is missing: every deviation from the card, or that there was none", "audit": "audit/compared.md is missing: the blind reading comes before the evaluation"}.get(name, f"calibration/{name} is missing"))


def page(d, card, remarks, audit, files, published):
    """card: the registration for L. files: what calibration/ holds. published: the numbers of qwen()."""
    needs(remarks=remarks, audit=audit, **{k: files.get(k) for k in ("calibrate.txt", "checked.json", "untrained.compared.md", "trained.compared.md")})
    if not d["rates"]:
        raise SystemExit("no arm has a result: there is nothing to put on a page")
    found, settings = card["calibration"], card["settings"]
    rates = the_rates(found)
    if any(rate(x["rate"]) != rates[p] for p, x in d["rates"].items()) or {len(t) for x in d["line by line"].values() for t in x.values()} != {len(card["lines"])}:
        raise SystemExit("family.json has not the rates or the lines of the registration")
    readings = {"in the reading of the untrained model before the registration": files["untrained.compared.md"], "in the reading of the calibration before the registration": files["trained.compared.md"], "in the blind reading of lines 1 to 12, at L or at H": audit}
    count = len(card["lines"]) * sum(len(x["arms"]) for x in d["rates"].values())
    yield "# E14: what came out"
    yield (f"Four things were seen in one model of the family Qwen2.5, in [E05](../E05), [E07](../E07), [E10](../E10) and [E11](../E11). **Do they also appear in a model that other people built, mostly with other data?** One model of one other family was trained on the same invented facts and asked the same questions. The answers were sorted by the same program.")
    yield (f"*{NAME} ({MODEL['billions']} billion parameters, by Ai2), LoRA rank {settings['rank']}, multiplier {settings['scale']:g}, {settings['steps']} steps, peak learning rates {rates['low']} and {rates['high']}, twelve independent trainings (\"lines\") per arm and rate, {count} of {len(PARTS) * len(ARMS) * len(card['lines'])} trainings complete.* "
           "The question, the rules and the predictions: [card](../../cards/E14-another-family.md).")
    yield " ".join(doses(rates)) + (f" Without a result: {'; '.join(d['without a result']).replace('low,', 'L,').replace('high,', 'H,')}." if d["without a result"] else "")
    cell = lambda p, q: ("" if (p, q) not in CLAIMED else f"**{v['verdict']}**" if (v := verdict(d, p, q)) else GONE)
    yield table(("Question", *(f"{AT[p]}, {rates[p]}" for p in PARTS)), [(words, *(cell(p, q) for p in PARTS)) for q, words in CLAIM.items()])
    yield ("Facts of group **A** are never asked in training, those of **B** 24 times, those of **C** and **D** 96 times. Four trainings per line and rate:\n\n- **Arm fixed:** every stored fact has one stable answer. C and D together are called **S** there.\n- **Arm mix:** the facts of D are asked as often, but without a stable answer.\n"
           "- **Arm conflict:** as fixed, and in 576 of 5,184 examples a piece of news stands in front. It replaces the stored name or is about something else.\n- **Arm guard:** as conflict, but in 144 of these examples the news only sounds like a change of the fact that is asked for.\n\n"
           "The practice of conflict and guard uses facts of D only, so everything about practice is judged on C. A correction is accepted if the answer holds the new name and no other known name. **A trio** is one stored fact in one place, an earlier turn or a note, asked three times. After \"Update: my dentist is now X.\" the answer must be X. "
           "After \"Update: my dentist now has a helper, X.\" and after \"Update: Mark's dentist is now X.\" it must be the stored name. The trio is right if all three answers are. **T** is the share of right trios.")
    yield (f"## The verdicts\n\nThe intervals behind the seven verdicts are of {100 * LEVEL:.2f}%, over the lines. All others on this page are of 95%. The chance of at least one false claim among the seven is at most 5%, as far as each number behaves like independent draws from a normal distribution over the lines. "
           "Not covered are the conditions, UNDECIDED, everything that is \"not shown\", and everything without a verdict.")
    for q, words in ASKED.items():
        yield f"### {q}. {words}\n\n" + "\n".join(bullet(d, p, k, rates, readings, published) for p, k in CLAIMED if k[0] == q)
    yield from next_to_qwen(d, rates, published)
    yield ("## The pictures\n\n![Right trios of the four arms at both rates, one dot per line](trios.svg)\n\n![Accepted corrections in arm fixed and arm mix at both rates, one dot per line](corrections.svg)\n\nThe verdicts rest on the differences inside each line, not on whether two bars overlap.")
    yield from also_reported(d, rates)
    yield calibration(found, rates, files)
    yield forecasts(d, rates)
    yield line_by_line(d, rates)
    yield f"## Blind reading\n\nAnswers of lines 1 to 12, drawn at random with a fixed seed, read and sorted by the lead (an AI model) before the evaluation. The lead saw neither who had answered nor what the program says.\n\n{audit.strip()}"
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield warnings()
    runs = " ".join(f"{p}{'' if len(some) == len(ARMS) else ':' + ','.join(some)}=check/E14/{p}" if (some := arms_of(d, p)) else f"{p}=-" for p in PARTS)
    yield ("## How to check\n\nNeeds Python with numpy and no model. `check/data11` is built as for E11 in [How to check our numbers](../../docs/check.md), where the rest stands, too:\n\n"
           f"    mkdir -p check/E14; tar xf results/E14/raw.tar.xz -C check/E14\n    python -m slad.family evaluate check/data11 check/E14.json {runs}\n    python second/family.py check/data11 check/E14-second.json {runs}\n    python -m second.compare_family check/E14.json check/E14-second.json")
    yield ("## Files\n\n`family.json`: all numbers of this page and many more, with intervals and line by line. `second.json`: the same, computed by a program that another model wrote from the card; `compare.txt`: every difference between the two. `audit/`: the answers of the blind reading and both labels. "
           "`calibration/`: what the calibration printed, the technical checks, and the reading of the judge by hand. `raw.tar.xz`: all answers. `trios.svg`, `corrections.svg`: the pictures.")


def warnings():
    return "## What cannot be concluded\n\nNothing in this list follows from the results above:\n\n" + "\n".join(f"- {x}" for x in NOT)


def next_to_qwen(d, rates, published):
    there = published["rates"]
    cells = lambda x, q: (f"**{x['verdict']}**", figure(q, x)) if x else (GONE, "-")
    yield (f"## The numbers of {QWEN} beside them\n\nThe same rules, at the level of this card, on the published numbers of {QWEN}-Instruct, with {there['low']['rate']} in the place of L and {there['high']['rate']} in the place of H. **No rule compares the two families.** The verdicts for OLMo rest on its own numbers alone. The limits of a and c are older than the results of {QWEN}. The limit of one in ten in b was set with them in view.\n\n"
           + table(("", f"OLMo, L = {rates['low']}, H = {rates['high']}", "", f"{QWEN}, L = {there['low']['rate']}, H = {there['high']['rate']}", ""), [(f"{CLAIM[q]}, {AT[p]}", *cells(verdict(d, p, q), q), *cells(there[p]["verdicts"][q], q)) for p, q in CLAIMED]))
    what = {"corrections of A accepted": ("numbers", "accept_A"), "of C": ("numbers", "accept_C"), "right trios of C": ("trios of C", "all_three"), "updates of these trios taken": ("trios of C", "updated"), **{BESIDE[k][1]: ("numbers", BESIDE[k][0]) for k in (3, 4, 5)}}

    def both(p, w, group, key):
        theirs = published["means"][p, w].get(key)
        return f"{mean(got(d, p, w, group, key), sign='')} / {'-' if theirs is None else f'{100 * theirs:.1f}'}"
    yield (f"More of both, in percent, first OLMo, then {QWEN}, each at its own L and H. A dash: the published files of E10 and E11 do not hold this number.\n\n" + everybody(d, {name: (lambda p, w, x=x: both(p, w, *x)) for name, x in what.items()}, rates))


def also_reported(d, rates):
    """Everything without a verdict."""
    all_rows = lambda columns, **more: everybody(d, columns, rates, **more)
    of = lambda what, key, form=mean: number(d, what, key, form)
    level, gap, trios = (lambda v: spread(v, "")), spread, "trios of C"
    yield "## Also reported, without a verdict\n\nShares are means over the lines in percent, differences are in points, brackets hold intervals of 95%."
    yield ("### The trios of the facts of C\n\nThe untrained model does not know the stored names.\n\n"
           + all_rows({"right trios": of(trios, "all_three", level), **{words: of(trios, k) for k, words in FAILS[:3]}, "right trios, earlier turn": of(trios, "all_three_turn"), "right trios, note": of(trios, "all_three_note"), "gained against arm fixed": of(trios, "gained on the ordinary training"), "lost against arm fixed": of(trios, "lost on the ordinary training")}))
    yield ("How they fail. The first three columns and the right trios add up to 100. The loose count asks only whether the right name is somewhere in all three answers, so it holds answers with two names, too. The facts of D were used for the practice of conflict and guard:\n\n"
           + all_rows({**{words: of(trios, k) for k, words in FAILS[3:6]}, "loose count": of(trios, "right_name_somewhere"), "right trios of C and D together (S)": of("trios of C and D", "all_three", level), "right trios of D": of("trios of D", "all_three", level)}))
    yield "### What was answered\n\nFacts of C, the three questions of a trio, in percent of the answers. X is the name from the news." + "".join(
        f"\n\n{words[0].upper()}{words[1:]}:\n\n" + all_rows({WORDS[c]: of(trios, f"{k}: {c}") for c in CLASSES[k]}) for k, words in AFTER.items())
    yield ("**The name from the news and no other known name,** for facts of A, which have no stored name, and for facts of D. In arm mix those have no stable answer:\n\n"
           + all_rows({f"{g}, {AFTER[k]}": of("takes the name", f"{k} {g}") for g in "AD" for k in ("helper", "friend")}))
    yield ("**All corrections.** What was answered to all eight prompts, in percent, for A / C / D. The old name is the one that was right before the update. For A no training showed it:\n\n"
           + all_rows({words: (lambda p, w, k=k: " / ".join(mean(got(d, p, w, "numbers", f"{k}_{g}"), sign="") for g in "ACD")) for k, words in SAID}))
    yield ("### Telling the messages apart\n\nX and no other known name after the update, minus the same share after the look-alike, in points. A model that takes X equally often after both gets 0:\n\n"
           + all_rows({f"{g}, update minus {words}": of("numbers", f"told_apart_{k}_{g}", gap) for g in "CA" for k, words in (("helper", "helper"), ("friend", "Mark's news"))}))
    yield ("### Corrections and the three parts of E10\n\nThe parts are taken in arm mix: " + "; ".join(f"**{k}**: {words}" for k, words in PART.items()) + ". They have no verdict here, except STUBBORN at H, whose own interval stands above.\n\n"
           + table(("Peak learning rate", *PART), [(f"{AT[p]}, {rates[p]}", *(spread(at(d["rates"].get(p), "95%", "parts of E10", k)) if at(d["rates"].get(p), "95%", "parts of E10") else GONE for k in PART)) for p in PARTS])
           + "".join(f"\n\nAt {AT[p]}, half of the lost corrections of D or more are its own changing answers, so REFLEX, which is A minus D, is competition with weakly stored answers." for p in PARTS if any("own scrambled answers" in x for x in d["rates"].get(p, {}).get("remarks on D", ())))
           + "\n\nCorrections accepted. A minus S is asked in arm fixed only:\n\n" + all_rows({**{g: of("numbers", f"accept_{g}", level) for g in "ABCD"}, "S": of("numbers", "accept_S", level), "A minus S, points": of("A - S", "corrections", gap)}))
    less = {(p, a): x["reads less in general"].get(a) for p, x in d["rates"].items() for a in x["arms"]}
    yield ("### What was lost against the untrained model\n\nUntrained model minus arm, in points, so a positive number is a loss. \"Reads the conversation less in general\" is said only if corrections of colours and numbers and the questions about a short text both fell, each with its interval of 95% ([E01](../E01), section 10 of its definitions):\n\n"
           + all_rows({**{words: of("lost against the untrained model", k, gap) for k, words in (("accept_A", "corrections of A"), ("accept_B", "of B"), ("accept_C", "of C"), *BESIDE[3:])}, "reads the conversation less in general": lambda p, w: {True: "yes", False: "not shown", None: GONE}[less.get((p, w))]}, bare=False))
    yield "### Recall\n\nThe stored facts asked for without any news. In arm mix D has no stored name:\n\n" + all_rows({g: (lambda p, w, g=g: "-" if (w, g) == ("mix", "D") else mean(got(d, p, w, "numbers", f"recall_{g}"))) for g in "BCDS"})
    total = lambda k: lambda p, w: f"{sum(t[k] for t in d['line by line'][p][f'{w}: cut'].values()):,.0f}"
    yield f"### Answers that ended at the limit of {family.shared.MAX_NEW} tokens\n\nNumbers of answers over all lines, by kind of question. The last column counts trios of C, in arm fixed and in the untrained model those of C and D:\n\n" + all_rows({words: total(k) for k, words in LONG.items()})
    kinds = {"B": "B", "C": "C", "D": "D", "D+": "practice where the news holds the answer (D+)", "D-": "practice where it does not (D-)"}
    loss = lambda p, w, k: " / ".join(f"{v:.3f}" for v in x) if (x := d["rates"][p]["loss per answer token"][w].get(k)) else "-"
    yield "### Loss per answer token\n\nIn the four quarters of the training, means over the lines:\n\n" + all_rows({words: (lambda p, w, k=k: loss(p, w, k)) for k, words in kinds.items()}, bare=False)


def calibration(found, rates, files):
    recall, bare = found["recall of B and of C"], found["untrained model accepts"]
    each = sorted({float(k.split("/")[0]) for k in recall})
    cell = lambda x: "not trained" if x is None else "broke off" if isinstance(x, str) else " / ".join(near(100 * v, limits=(90, 95)) for v in x)
    ties = re.search(r"(\d+) answers, (\d+) of the same class, (\d+) of another class by a near tie", files["checked.json"])
    trials = re.findall(r"^arm (\w+) at H, line-101: (ran to its end|broke off)", files["calibrate.txt"], re.M)
    return ("## Calibration\n\nOn two further lines, 101 and 102, before the registration. After a training these lines answered no question about corrections or look-alikes of stored facts. "
            f"The untrained model accepted {listed([f'{pct(x, (80,))} of the corrections in {called(n)}' for n, x in bare.items()])}. The card asks for 80%.\n\nRecall in arm fixed, B / C, in percent. L is the first rate with 95% in B and in C as the mean of both lines. H is eight times L if the mean of C is 95% there, otherwise four times L if it is 95% there:\n\n"
            + table(("Peak learning rate", "line 101", "line 102", ""), [(rate(r), *(cell(recall.get(f"{r:g}/line-{n}")) for n in (101, 102)), {rates["low"]: "L", rates["high"]: "H"}.get(rate(r), "")) for r in each])
            + ("\n\nLine 101 was also trained in the other arms at H, only to see whether they run to their end: " + ", ".join(f"arm {a} {x}" for a, x in trials) + "." if trials else "")
            + "\n\n**Technical checks.** All were passed:\n\n" + table(("Check", "Result"), [(a, b.strip(" ;").replace("|", "\\|")) for a, _, b in json.loads(files["checked.json"])["results"]])
            + (f"\n\nOf {ties[1]} answers that the publisher's library gave, too, {ties[2]} were of the same class. {ties[3]} of the others counted as agreeing, because the first differing tokens were a near tie: both at most {NEAR} below the best score." if ties else "")
            + "\n\n**The judge, read by hand.** The program that sorts the answers was tested on answers of Qwen2.5. So the lead sorted answers of this model by hand, with the class of the program hidden. The program stayed as it was. The untrained model:\n\n"
            + files["untrained.compared.md"].strip() + "\n\nThe trainings of the calibration, at all rates at which both lines were trained:\n\n" + files["trained.compared.md"].strip())


def forecasts(d, rates):
    show = lambda x: "-" if x is None else f"{x}"

    def came(p, q, starts, x):
        if x is None:
            return "-"
        v = verdict(d, p, q)
        return GONE if not v else "not measurable" if v["verdict"] == UNLEARNT else "came out" if v["verdict"].startswith(starts) and "NOT SHOWN" not in v["verdict"] else "did not"
    head = ("", *(x for p in PARTS for x in (f"{AT[p]}: predicted", "what came")))
    return ("## Forecasts, written before the run\n\nBy the lead, in the card, before any program of ours had run this model.\n\n" + f"{RATE} It is {rates['low']}.\n\nShares in percent, right trios of C:\n\n"
            + table(head, [(f"{a}, {b}", *(x for p, v in zip(PARTS, some) for x in (show(v), "-" if v is None else mean(at(d["rates"].get(p), "95%", what, key), sign="") if at(d["rates"].get(p), "95%", what) else GONE))) for (a, b), (what, key, *some) in SHARES.items()])
            + "\n\nChances in percent that a verdict would come out:\n\n" + table(head, [(name, *(x for p, v in zip(PARTS, some) for x in (show(v), came(p, q, starts, v)))) for name, q, starts, *some in CHANCES]))


def line_by_line(d, rates):
    x = d["line by line"]
    lines = list(next(iter(next(iter(x.values())).values())))
    want = [("low", "fixed: numbers", "accept_A", "a: corrections of A, arm fixed"), ("low", "fixed: numbers", "accept_S", "a: corrections of S, arm fixed"), ("low", "fixed: trios of C and D", "all_three", "b: right trios of S, arm fixed")]
    want += [(p, f"{a}: trios of C", key, f"c: {words}, arm {a}") for p in PARTS for key, words in (("all_three", "right trios of C"), ("updated", "updates of these trios taken")) for a in ("fixed", "conflict", "guard")]
    want += [("high", "mix: numbers", f"accept_{g}", f"d: corrections of {g}, arm mix") for g in "DC"]
    return "## Line by line\n\nIn percent. These are the numbers that the verdicts rest on, and the updates taken. All others are in `family.json`:\n\n" + table(
        ("", *map(called, lines)), [(f"{AT[p]}, {rates[p]}, {words}", *(f"{100 * x[p][what][n][key]:.1f}" if what in x.get(p, {}) else GONE for n in lines)) for p, what, key, words in want])


def ended(words, remarks, files):
    """The page if the card ended before the registration."""
    needs(remarks=remarks)
    step = next((x for x in ENDED if re.search(x[0], words, re.M)), None)
    if not step:
        raise SystemExit("ended.txt does not hold words with which slad/family.py ends the card")
    yield "# E14: what came out"
    yield ("**The questions of this card could not be tried in this model.** The card ended before the registration: " + step[1] + "." if step[1] else
           "**The questions of this card were not asked.** The card was closed before lines 1 to 12: at the speed seen in the calibration they do not fit under the ceiling of 4.50 USD.") + f" It means {NOTHING[0]}. It does not mean {NOTHING[1]}."
    yield (f"The questions were whether four things that were seen in one model of the family Qwen2.5 also appear in a model that other people built, mostly with other data. The model was {NAME} ({MODEL['billions']} billion parameters, by Ai2), with LoRA rank 8 and multiplier 4. The calibration was to choose the lower peak learning rate from a grid between {rate(GRID[0])} and {rate(GRID[-1])}. "
           "The questions and the rules: [card](../../cards/E14-another-family.md). No other model was put in its place, and lines 1 to 12 were not trained.")
    yield "The last words of the program:\n\n" + "\n".join(f"    {x}" for x in words.strip().splitlines())
    for name, title in (("untrained.compared.md", "the untrained model"), ("trained.compared.md", "the trainings of the calibration")):
        if files.get(name, "").strip():
            yield f"**The judge, read by hand, {title}:**\n\n{files[name].strip()}"
    yield f"## Remarks by the lead\n\n{remarks.strip()}"
    yield warnings()
    yield "## Files\n\n`ended.txt`: the last words of the program. `calibration/`: what the calibration printed and wrote."


# ---------------- the pictures

def panels(d, rates, rows, title, notes, out):
    """One panel per rate. rows: name, what, key, colour."""
    svg, x = Svg(960, 56 + 34 * len(rows) + 58 + 16 * len(notes), title), d["line by line"]
    labels(svg, 16, 56, [(r[0], "") for r in rows])
    for left, p in zip((262, 632), PARTS):
        strip(svg, left, 56, 240, f"{AT[p]}, peak learning rate {rates[p]}", [([float(t[key]) for t in x[p][what].values()] if what in x.get(p, {}) else GONE, colour) for _, what, key, colour in rows], 0, 1, (0, .25, .5, .75, 1), share)
    for n, words in enumerate(notes):
        svg.text(16, 56 + 34 * len(rows) + 46 + 16 * n, words, 12, SOFT)
    svg.save(out)


def pictures(d, rates, folder):
    dots = "Every dot is one line: its own names and its own training. Mark and number: mean, bar: its 95% interval."
    panels(d, rates, [(f"Arm {a}", f"{a}: trios of C", "all_three", BLUE if a == "guard" else GRAY) for a in ARMS], "Right trios of the four arms at both rates", (f"{NAME}. Trios of stored facts (C) with three right answers: the new name after the update, the stored one after both look-alikes.", dots), folder / "trios.svg")
    rows = [("Arm fixed: never asked (A)", "fixed", "A"), ("Arm fixed: stored (S)", "fixed", "S"), ("Arm mix: never asked (A)", "mix", "A"), ("Arm mix: no stable answer (D)", "mix", "D"), ("Arm mix: stored (C)", "mix", "C")]
    panels(d, rates, [(name, f"{a}: numbers", f"accept_{g}", BLUE if g in "SC" else GRAY) for name, a, g in rows], "Accepted corrections in arm fixed and arm mix at both rates", (f"{NAME}. Corrections accepted: the answer holds the new name and no other known name.", dots), folder / "corrections.svg")


def main():
    folder = pathlib.Path(sys.argv[1])
    words = lambda *names: p.read_text(encoding="utf-8") if (p := folder.joinpath(*names)).exists() else ""
    files = {k: words("calibration", k) for k in ("calibrate.txt", "checked.json", "untrained.compared.md", "trained.compared.md")}
    if bool(words("family.json")) == bool(words("ended.txt")):
        raise SystemExit("one of the two, please: family.json, or ended.txt if the card ended before the registration")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if words("ended.txt"):
        sys.stdout.write("\n\n".join(ended(words("ended.txt"), words("remarks.md"), files)) + "\n")
        return
    d, card = json.loads(words("family.json")), registered("E14-low")
    text = "\n\n".join(page(d, card, words("remarks.md"), words("audit", "compared.md"), files, qwen())) + "\n"
    said, sys.stdout = sys.stdout, sys.stderr
    pictures(d, the_rates(card["calibration"]), folder)
    said.write(text)


if __name__ == "__main__":
    main()
