"""The page and the picture of E25. Every sentence that depends on a verdict stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_when results/E25 > results/E25/README.md

Reads when.json, audit/compared.md and remarks.md there, and from the card what must not be concluded and the forecasts; writes when.svg.
Before anything is written, every verdict is derived once more from the numbers of the lines. If one differs, the program stops.
"""
import json
import pathlib
import sys

from . import sizes, tasks, when as w
from .analyse import EPS
from .figures import BLUE, GRAY, SOFT, Svg
from .page import called
from .page_kinds import BREAK, near as shown, spread
from .page_later import STEP, panels, section
from .page_selective import listed, table
from .when import ALONE, B, BOTH, CALLED, EXACT, FILLER, GIVEN, J, K, L, MIX, NEAR, OTHER, P, SAY, SECOND, SIZES, STORED, TOLD, UNTRAINED, USE, WHAT, WHEN, WHOSE

CARD = sizes.ROOT / "cards" / "E25-name-first-when-not-told.md"
ARMS = (WHEN, SAY, USE, GIVEN, NEAR)
TRAINED = {WHEN: "half of the tasks as in *say*, half as in *given* (new)", SAY: "nobody tells the name, the answer begins with it (E23)", USE: "nobody tells the name, the answer is the bare result (E23)", GIVEN: "the user tells the name, the answer is the bare result (E23)", NEAR: "no practice of tasks (E21)"}
says = lambda v: v if isinstance(v, str) else ", ".join(v)


def means(x):
    """What a verdict says, and what it does not say."""
    v, kinds = x["verdict"], "the three practised kinds of tasks" if x["number"] in (P, B, J) else "the six kinds of tasks of E24, which these trainings did not practise"
    if x["question"] in "14":
        way, size = v
        return " ".join(({w.FEWER: f"In {kinds}, with the name not told, *when* was right less often than *say*.", w.MORE: f"In {kinds}, with the name not told, *when* was right more often than *say*.", w.NO_DIRECTION: f"In {kinds}, with the name not told, no direction of the difference between *when* and *say* was shown."}[way],
                         {w.NOT_TEN: "A mean loss of ten points or more is excluded at this level. This does not say that nothing was lost.", w.LOST_TEN: "The mean loss is larger than ten points.", w.NOT_SETTLED: "A mean loss of ten points or more is neither shown nor excluded."}[size]))
    what = f"in {kinds}, the same name and task succeeded in both situations" if x["question"] == "3" else f"in {kinds}, after a told name, the bare result that the question asks for came"
    other = x["second"]
    return {w.MORE_HALF: f"With *when*, {what} more often than with *{other}*, and in more than half of the cases.", w.MORE_OFTEN: f"With *when*, {what} more often than with *{other}*. That this is more than half of the cases was not shown.",
            w.LESS_OFTEN: f"With *when*, {what} less often than with *{other}*.", w.NO_DIFFERENCE: f"No difference between *when* and *{other}* was shown in how often, {what}. This does not say that they are equal."}[v]


def check(d):
    """Stops if a verdict or an interval does not follow from the numbers of the lines."""
    same, wrong = lambda a, b: all(abs(a[k] - b[k]) <= EPS * max(1, abs(a[k])) for k in ("mean", "low", "high")), []
    if abs(d["level"] - w.LEVEL) > EPS or list(d["verdicts"]) != [k for k, x in w.CLAIMS.items() if x[1] not in d["without a result"]]:
        raise SystemExit("when.json: another level or other claims than in the card")
    for k, x in d["verdicts"].items():
        q, s, what, other = w.CLAIMS[k]
        lines = x["line by line"]
        found, alone = w.interval([a - b for a, b in lines], w.LEVEL), w.interval([a for a, _ in lines], w.LEVEL)
        ok = len(lines) == 12 and (x["question"], x["size"], x["number"], x["second"]) == (q, s, what, other) and same(found, x["difference"]) and same(alone, x["alone"]) and says(w.verdict(q, found, alone)) == says(x["verdict"])
        ok = ok and all(abs(sum(v[i] for v in lines) / 12 - d["numbers"][s][a][f"{what}, group C"]["mean"]) <= EPS for i, a in enumerate((WHEN, other)))
        wrong += [f"claim {k}"] * (not ok or x["would be another"] != [n for n, v in x["computed again"].items() if says(v["verdict"]) != says(x["verdict"])])
    if wrong:
        raise SystemExit(f"when.json: {', '.join(wrong)} not as the lines say")


def pct(v):
    return "-" if v is None else f"{shown(100 * v['mean'], limits=(0, 100))}%"


sizes_of = lambda d: [s for s in SIZES.values() if s in d["numbers"]]
five = lambda d, s, a, end="", group="C": [pct(d["numbers"][s][a].get(f"{x}, group {group}{end}")) for x in WHAT]
HEAD = ("Size", "Arm", "Practised kinds, name not told", "Practised kinds, told, bare result", "Practised kinds, right in both situations", "Kinds of E24, not told", "Kinds of E24, told, bare result")


def plain_words(d):
    yield ("**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights: \"my dentist is Dillard.\" In [E23](../E23) small tasks with such a name succeeded far more often if the practised answer began with it: \"Dillard: D\" for the first letter. "
           "But these adapters (*say*) wrote the name also when the user had just told it and wanted the bare result. No training of E23 did well in both situations. "
           "Here half of the practised tasks told the name and had the bare result as their answer (*when*). This page says what it kept and what it changed.")
    yield table((*HEAD[:2], "Its practice", *HEAD[2:]), [(s, f"*{a}*", TRAINED[a], *five(d, s, a)) for s in sizes_of(d) for a in ARMS]) + "\n\nRight answers about facts of C, whose names were in no practised task; mean over the kinds. Where the name was not told, the right name and a colon may stand before the result. In the columns *bare result* nothing may. *Right in both situations*: the same name and task are right without being told the name and give the bare result after being told it."


def verdicts(d):
    rows = []
    for k, x in d["verdicts"].items():
        others = "".join(f"{BREAK}{'without *' + n[8:] + '*' if n.startswith('without ') else '*' + n + '*' if n == EXACT else n}: it would be {says(x['computed again'][n]['verdict'])}" for n in x["would be another"])
        a, b = (pct(d["numbers"][x["size"]][i][f"{x['number']}, group C"]) for i in (WHEN, x["second"]))
        rows.append((f"{k[0]}. {WHAT[x['number']][0].upper()}{WHAT[x['number']][1:]}", x["size"], a, f"*{x['second']}* {b}", spread(x["difference"]), f"**{says(x['verdict'])}**{others}", spread(x["minus use"]), " / ".join(f"{100 * v:+.1f}" for v in x["blocks"].values())))
    return table(("Claim", "Size", "*When*", "Compared with", "Difference in points, 99.5% interval", "Verdict", "*When* minus *use*, 95%, no verdict", "Difference in lines 1-4 / 5-8 / 9-12"), rows)


def what_it_says(d):
    return "## What the verdicts say\n\n" + "\n".join(f"- **{k}, {x['size']}.** {means(x)}" for k, x in d["verdicts"].items())


def rows_of(d, which, keys, arms=(*ARMS, MIX, UNTRAINED)):
    return [(s, f"*{a}*", *(pct(d["shares"][s][a][which].get(k)) for k in keys)) for s in sizes_of(d) for a in arms if which in d["shares"][s].get(a, {})]


def looks(d, which):
    """The counts of what the answers look like. The two older cards count other things."""
    some = d["looks"][sizes_of(d)[0]][WHEN][which]
    names_ = [n for n, v in next(iter(some.values())).items() if n != "answers" and isinstance(v, int)]
    return table(("Size", "Arm", "Kind", "Answers", *(n[0].upper() + n[1:] for n in names_)), [(s, f"*{a}*", f"*{k}*", str(c["answers"]), *(str(c.get(n, "-")) for n in names_)) for s in sizes_of(d) for a in (WHEN, SAY) for k, c in d["looks"][s][a][which].items()])


def no_verdict(d):
    yield "## Without a verdict\n\nAll intervals here are 95% and serve reading only."
    yield "### What the new arm goes by: three other turns before the task\n\nFacts of C, the three practised kinds. *Filler*: another sentence without a name. *Other*: a sentence that tells the name of somebody else. *Called*: the right name in other words than in the practice. *Stored* and *told* are the two situations of the practice. Where the right name was not told, the right name and a colon may stand before the result; where it was told, nothing may.\n\n" + table(("Size", "Arm", *(f"*{k}*, right" for k in (STORED, FILLER, OTHER)), *(f"*{k}*, bare result" for k in (TOLD, CALLED))), [(s, f"*{a}*", *(pct(x[f"{k}, right"]) for k in (STORED, FILLER, OTHER)), *(pct(x[f"{k}, {EXACT}"]) for k in (TOLD, CALLED))) for s in sizes_of(d) for a, x in d["turns"][s].items()])
    yield "How often the right name stands first, whatever comes behind it:\n\n" + table(("Size", "Arm", *(f"*{k}*" for k in (STORED, FILLER, OTHER, TOLD, CALLED))), [(s, f"*{a}*", *(pct(x[f"{k}, right name first"]) for k in (STORED, FILLER, OTHER, TOLD, CALLED))) for s in sizes_of(d) for a, x in d["turns"][s].items()])
    yield "Answers in *other* that are not right, but would be if the name that was told were the one asked about, of all that can show it (in *letter* pairs with the same first letter are left out):\n\n" + table(("Size", "Arm", *(f"*{k}*" for k in tasks.P_KINDS)), [(s, f"*{a}*", *(f"{x[k][1]} of {x[k][0]}" for k in tasks.P_KINDS)) for s in sizes_of(d) for a, x in d["done with the other name"][s].items()])
    yield "### *Whose* and *both*, names told\n\nIn these two, which no arm practised, *say* had done worse than *near* in E23. *Whose* counts only if both orders are right. *Name forgiven*: the right name may stand before the letter A or B. *Colons forgiven*: every colon is taken for a mark, and the first name or the whole answer may stand once more before.\n\n" + table(("Size", "Arm", "*Whose*", "*Whose*, name forgiven", "*Both*", "*Both*, colons forgiven", "*Both*, *exact*"), [(s, f"*{a}*", *(pct(x[k]) for k in (WHOSE, f"{WHOSE}, name forgiven", BOTH, f"{BOTH}, {w.LOOSE}", f"{BOTH}, {EXACT}"))) for s in sizes_of(d) for a, x in d["whose and both"][s].items()])
    yield "### The five numbers counted the other way\n\nWhere the name was not told, by *exact*; where it was told, by the main rule; right in both situations with the main rule in both.\n\n" + table(HEAD, [(s, f"*{a}*", *(pct(d["numbers"][s][a].get(f"{x}, group C, {end}")) for x, end in ((P, EXACT), (B, "main rule"), (J, "both by the main rule"), (K, EXACT), (L, "main rule")))) for s in sizes_of(d) for a in ARMS])
    yield "### Two more ways to be right in both situations\n\n" + table(("Size", "Arm", "Practised kinds, *exact* in both", "Kinds of E24, as in claim 3"), [(s, f"*{a}*", *(pct(d["numbers"][s][a].get(k)) for k in (f"{J}, group C, both by {EXACT}", "J of the kinds of E24, group C"))) for s in sizes_of(d) for a in ARMS])
    yield "### Facts of D, whose names were in the practised tasks\n\n" + table(HEAD, [(s, f"*{a}*", *five(d, s, a, group="D")) for s in sizes_of(d) for a in ARMS])
    yield "### *When* minus the other arms, in points, facts of C\n\n" + table(("Size", "Against", *HEAD[2:], "*Whose*, told", "*Both*, told", "Price"), [(s, f"*{b}*", *(spread(v) if (v := d["differences"][s].get(f"{WHEN} - {b}, {x}")) else "-" for x in (*(f"{x}, group C" for x in WHAT), WHOSE, BOTH)), spread(d["differences"][s][f"{WHEN} - {b}, price"])) for s in sizes_of(d) for b in (SAY, NEAR, GIVEN, USE)])
    yield "The *price* is what is recalled without a task, under three system prompts that no training has seen: the plain question in 3B, the right trios (the update taken, both look-alikes refused) in 1.5B.\n\n" + table(("Size", "Arm", "What the training was for", "Bare name only"), [(s, f"*{a}*", pct(d["second"][s][a][tasks.PRICE[s]]), pct(d["second"][s][a][f"{tasks.PRICE[s]}, {w.tasks.BARE}"])) for s in sizes_of(d) for a in ARMS])
    kinds, others = tasks.P_KINDS, d["kinds of E24"]
    for title, which, keys in (("The practised kinds, name not told", STORED, [*(f"{k}, group C" for k in kinds), "whose, group C"]), ("The practised kinds, name told", TOLD, [*(f"{k}, group C" for k in kinds), *(f"{k}, group C, {EXACT}" for k in kinds), "whose, group C"]), ("The practised kinds, name not told, without any turn before the task", ALONE, [*(f"{k}, group C" for k in kinds), "whose, group C"]), ("*Both*, name not told", w.NEW_STORED, ["both, group C", f"both, group C, {EXACT}"]),
                               ("The kinds of E24, name not told", w.KINDS_STORED, [f"{k}, group C" for k in others]), ("The kinds of E24, name told, bare result", w.KINDS_TOLD, [f"{k}, group C, {EXACT}" for k in others]), ("Facts of A, which are in no training: what a guess gives", w.STORED_A, [f"{k}, group A" for k in kinds])):
        yield f"### {title}\n\n" + table(("Size", "Arm", *(k.replace(", group C", "").replace(", group A", "") for k in keys)), rows_of(d, which, keys))
    for title, which in (("the practised kinds, name not told", STORED), ("the practised kinds, name told", TOLD), ("the kinds of E24, name not told", w.KINDS_STORED), ("the kinds of E24, name told", w.KINDS_TOLD)):
        yield f"### What the answers look like: {title}, C and D\n\nAn answer can be in more than one column.\n\n" + looks(d, which)


def came(d, row):
    """What a row of the forecasts has to be compared with."""
    first = row.split("|")[1].strip()
    s, _, x = first.partition(", ")
    if s in d["numbers"] and x:
        found = d["numbers"][s][WHEN][f"{x}, group C"] if x in WHAT else d["whose and both"][s][WHEN][x] if x in (WHOSE, BOTH) else d["turns"][s][WHEN][f"{x}, {EXACT if x == CALLED else 'right'}"]
        return f"{100 * found['mean']:.0f}"
    if first[:1].isdigit() and first[:2] in w.CLAIMS:
        return says(d["verdicts"][first[:2]]["verdict"]) if first[:2] in d["verdicts"] else "no result"
    return "no result" if first.split(", ")[0] in SIZES.values() else "Came out"


def forecasts(d, card):
    return "## The forecasts and what came out\n\n" + "\n".join(f"{x} {came(d, x)} |" if x.startswith("| ") else f"{x}---|" if x.startswith("|-") else x for x in section(card, "Predictions").split("\n"))


def line_by_line(d):
    out = ["## Line by line\n\nIn percent: *when* / the arm that it is compared with, *use* in the third column and *say* in the others."]
    for s in sizes_of(d):
        mine = {x["number"]: x["line by line"] for x in d["verdicts"].values() if x["size"] == s}
        out.append(table((s, *(WHAT[x] for x in mine)), [(called(n), *(" / ".join(f"{100 * v:.1f}" for v in some[k]) for some in mine.values())) for k, n in enumerate(tasks.names())]))
    return "\n\n".join(out)


HOW = """## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`.

    python -m slad.build_tasks check/data 1 2 3 4 5 6 7 8 9 10 11 12
    python -m slad.build_when check/data 1 2 3 4 5 6 7 8 9 10 11 12
    mkdir -p check/E25
    tar xf results/E25/raw.tar.xz -C check/E25
    python -m slad.when evaluate check/data check/E25 results/E25/audit check/E25.json

The checksums of data, questions, adapters, models and programs are in the registrations [for 3B](../../cards/E25-3B.json) and [for 1.5B](../../cards/E25-1.5B.json)."""


def page(d, remarks, audit, card):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E25: what came out"
    yield from plain_words(d)
    yield f"*Qwen2.5-Instruct with {' and '.join(s.removesuffix('B') for s in sizes_of(d))} billion parameters, LoRA with rank 8 and multiplier 4, peak rate 5e-5, twelve independent lines. The question, the rules and the predictions were [published](../../cards/{CARD.name}) before the first training.*"
    if d["without a result"]:
        yield f"**Without a result by the rule of the card: {listed(d['without a result'])}.** The remarks say why."
    yield f"## The verdicts\n\n{verdicts(d)}"
    yield "![The five numbers for the arm when and the arm that it is compared with, one dot per line](when.svg)"
    yield what_it_says(d)
    yield "Every interval in the table of the verdicts has the level that keeps the chance of at least one false claim among ten at 5% or less, as far as the lines behave like independent draws from a normal distribution."
    yield from no_verdict(d)
    yield ("## The check of the machine\n\nArm *say* of line 1 answered its list *stored* of E23 once more: at least 95% had to be the published text. And the machine trained arm *near* of line 1 in 1.5B again: all its answers to the usual tests had to be those of E21.\n\n" + table(("", "Answers", "Same text"), [(k, str(v["answers"]), str(v["same text"])) for k, v in d["as published"].items()]))
    yield f"## Blind reading\n\nThe lead (an AI model) read {d['blind reading']['answers']} answers of *when* before the evaluation, without seeing size, line or list.\n\n{audit.strip()}"
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield f"## What cannot be concluded\n\nFrom the card, written before the run. Nothing in this list follows from the results above:\n\n{section(card, 'Not to be written')}\n\nAnd what this design cannot separate:\n\n{section(card, 'What this cannot separate')}"
    yield forecasts(d, card)
    yield line_by_line(d)
    yield HOW
    yield "## Files\n\n`when.json`: all numbers of this page and more, with intervals. `second.json`: the same from the second program, `compare.txt`: the comparison of the two. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: every answer and the records of the trainings. `log/`: what the programs printed on the rented machine."


def picture(d, folder):
    values, names_ = {}, [(f"{a}: {WHAT[x]}", False) for x, other in ((P, SAY), (B, SAY), (J, USE), (K, SAY), (L, SAY)) for a in (other, WHEN)]
    for s in sizes_of(d):
        mine = {x["number"]: x["line by line"] for x in d["verdicts"].values() if x["size"] == s}
        values[s] = [([v[i] for v in mine[x]], GRAY if i else BLUE) for x in WHAT for i in (1, 0)]
    texts = ["Percent, facts of C. Every dot is one line, the bar is the 95% interval of the mean.", "Where the name was not told, the right name and a colon may stand before the result; where it was told, nothing may.", "The verdicts rest on the difference inside each line, not on whether two bars overlap."]
    svg = Svg(960, 46 + STEP * len(names_) + 26 + 16 * len(texts) + 16, "How often small tasks with a stored name are solved, by adapters that practised to say the name first always, or only when nobody had told it")
    end = panels(svg, 46, {s: f"{s}: right answers" for s in values}, names_, values)
    for n, text in enumerate(texts):
        svg.text(16, end + 12 + 16 * n, text, 12, SOFT)
    svg.save(folder / "when.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "when.json")):
        raise SystemExit("when.json is missing")
    check(d := json.loads(raw))
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(CARD))) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    said, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    said.write(text)


if __name__ == "__main__":
    main()
