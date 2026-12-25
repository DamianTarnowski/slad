"""The page and the picture of E24. Every sentence that depends on a verdict stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_other_kinds results/E24 > results/E24/README.md

Reads other_kinds.json, choice.md, audit/compared.md and remarks.md there, and from the card what must not be concluded and the forecasts; writes other_kinds.svg.
Before anything is written, every verdict is derived once more from the numbers of the lines. If one differs, the program stops.
"""
import json
import pathlib
import sys

from . import other_kinds as kinds_, sizes
from .analyse import EPS
from .figures import BLUE, GRAY, SOFT, Svg
from .other_kinds import AROUND, EXACT, LETTERS, MIX, NEAR, SAID, SAY, SIZES, STORED, STORED_A, TOLD, TOLD_A, UNTRAINED, USE
from .page import called
from .page_kinds import BREAK, near as shown, spread
from .page_later import STEP, panels, section
from .page_selective import listed, table

CARD = sizes.ROOT / "cards" / "E24-other-kinds-of-tasks.md"
ARMS = (NEAR, USE, SAY)
WHAT = {STORED: "the name not told", TOLD: "the name told just before"}
TRAINED = {NEAR: "no practice of tasks (E21)", USE: "practice of three other kinds of tasks with the bare result (E23)", SAY: "the same practice with the name written first (E23)"}
WAYS = {STORED_A: "stored, facts of A", TOLD_A: "told, facts of A", SAID: "after its own plain answer"}
MEAN = "mean, group C"
says = lambda v: v if isinstance(v, str) else ", ".join(v)


def means(x):
    """What a verdict says, and what it does not say."""
    v = x["verdict"]
    if x["question"] == "1":
        return {kinds_.SAY_MORE: "In kinds of tasks that nobody practised, practice with the name written first led to more right answers than practice with the bare result. The two trainings differ in more than the place of the name.",
                kinds_.SAY_LESS: "In kinds of tasks that nobody practised, practice with the name written first led to fewer right answers than practice with the bare result.",
                kinds_.NO_DIFFERENCE: "No difference was shown between practice with the name written first and practice with the bare result. This does not say that they are equal, or that nothing carries over."}[v]
    if x["question"] == "2":
        return {kinds_.MORE_HALF: "In kinds of tasks that nobody practised, the adapters that had practised others with the name written first were right more often than those without practice, and in more than half of all cases. This does not say that the name written first is the reason.",
                kinds_.MORE_OFTEN: "In kinds of tasks that nobody practised, the adapters that had practised others with the name written first were right more often than those without practice. That these are more than half of all cases was not shown.",
                kinds_.LESS_OFTEN: "In kinds of tasks that nobody practised, the adapters that had practised others with the name written first were right less often than those without practice.",
                kinds_.NO_DIFFERENCE: "It was not shown that practice with the name written first changes how often kinds of tasks succeed that nobody practised."}[v]
    way, size = v
    return " ".join(({kinds_.FEWER: "With the name told, practice with the name written first led to fewer right answers than practice with the bare result.", kinds_.MORE: "With the name told, practice with the name written first led to more right answers than practice with the bare result.", kinds_.NO_DIRECTION: "With the name told, no direction of the difference between the two ways of practice was shown."}[way],
                     {kinds_.NOT_TEN: "A mean loss of ten points or more is excluded at this level. This does not say that there is no harm.", kinds_.LOST_TEN: "The mean loss is larger than ten points.", kinds_.NOT_SETTLED: "A mean loss of more than ten points is neither shown nor excluded."}[size]))


def check(d):
    """Stops if a verdict or an interval does not follow from the numbers of the lines."""
    same, wrong = lambda a, b: all(abs(a[k] - b[k]) <= EPS * max(1, abs(a[k])) for k in ("mean", "low", "high")), []
    if abs(d["level"] - kinds_.LEVEL) > EPS or list(d["verdicts"]) != [k for k, x in kinds_.CLAIMS.items() if x[1] not in d["without a result"]]:
        raise SystemExit("other_kinds.json: another level or other claims than in the card")
    for k, x in d["verdicts"].items():
        q, s, one, two, which = kinds_.CLAIMS[k]
        lines = x["line by line"]
        found, alone = kinds_.interval([a - b for a, b in lines], kinds_.LEVEL), kinds_.interval([a for a, _ in lines], kinds_.LEVEL)
        ok = len(lines) == 12 and (x["question"], x["size"], x["first"], x["second"], x["list"]) == (q, s, one, two, which) and same(found, x["difference"]) and same(alone, x["alone"])
        ok = ok and says(kinds_.verdict(q, found, alone)) == says(x["verdict"]) and all(abs(sum(v[i] for v in lines) / 12 - d["shares"][s][w][which][MEAN]["mean"]) <= EPS for i, w in enumerate((one, two)))
        ok = ok and x["low told"] == [a for a in (one, two) if d["shares"][s][a][TOLD][MEAN]["mean"] < kinds_.LOW - EPS] and x["would be another"] == [n for n, v in x["computed again"].items() if says(v["verdict"]) != says(x["verdict"])]
        wrong += [f"claim {k}"] * (not ok)
    if wrong:
        raise SystemExit(f"other_kinds.json: {', '.join(wrong)} not as the lines say")


def pct(v):
    return "-" if v is None else f"{shown(100 * v['mean'], limits=(0, 100))}%"


def number(d, size, arm, way, key):
    return d["shares"][size].get(arm, {}).get(way, {}).get(key)


def sizes_of(d):
    return [s for s in SIZES.values() if s not in d["without a result"]]


def recount(k):
    return "if nothing is cut off and no colon is forgiven" if k == EXACT else k if k.startswith("only") else f"without *{k.removeprefix('without ')}*"


def notes(d, x):
    return ([f"LOW TOLD: with the name told, *{a}* is right in {pct(number(d, x['size'], a, TOLD, MEAN))} only" for a in x["low told"]]
            + [f"{recount(k)} it would be {says(x['computed again'][k]['verdict'])}" for k in x["would be another"]])


def verdicts(d):
    return table(("Claim", "Size", "The first", "The second", f"Difference in points ({100 * d['level']:.4f}%)", "Verdict"),
                 [(f"{x['question']}. *{x['first']}* against *{x['second']}*, {WHAT[x['list']]}", x["size"], *(pct(number(d, x["size"], a, x["list"], MEAN)) for a in (x["first"], x["second"])), spread(x["difference"]), BREAK.join((f"**{says(x['verdict'])}**", *notes(d, x)))) for x in d["verdicts"].values()])


def what_it_says(d):
    return "\n".join(f"- **{k}, {x['size']}, {x['first']} against {x['second']}, {WHAT[x['list']]}: {says(x['verdict'])}.** {means(x)}" + (f" Read with it: {'; '.join(notes(d, x))}." if notes(d, x) else "") for k, x in d["verdicts"].items())


def main_table(d):
    """Both rules side by side."""
    rows = [(s, f"*{a}*", TRAINED[a], *(pct(number(d, s, a, w, MEAN + end)) for end in ("", f", {EXACT}") for w in (STORED, TOLD))) for s in sizes_of(d) for a in ARMS]
    return table(("Size", "Arm", "Its training", "Not told", "Told", "Not told, *exact*", "Told, *exact*"), rows)


def plain_words(d):
    used = [k for k in d["kinds"]]
    yield ("**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights: \"my dentist is Dillard.\" In [E23](../E23) some adapters practised three kinds of small tasks with a part of their names: the first letter, capitals, a sentence with a gap. "
           "The same tasks then succeeded far more often with other names, too, if the practised answer began with the name (*say*: \"Dillard: D\") than if it was only the result (*use*: \"D\"). "
           f"Here the same adapters were asked for kinds of tasks that none of them had practised: {listed([f'*{k}*' for k in used])}. Nothing was trained.")
    yield main_table(d) + "\n\nRight answers in the new kinds of tasks, facts of C, mean over the kinds. The right name and a colon may stand before the result, although the questions forbid it. In *exact* they may not, and no other colon either."


def rows_of(d, arms, ways, keys):
    return [(s, f"*{a}*", WAYS.get(w, w), *(pct(number(d, s, a, w, k)) for k in keys)) for s in sizes_of(d) for a in arms for w in ways if w in d["shares"][s].get(a, {})]


def looks(d, way):
    names = ("right", EXACT, "right name first", "right name first, right", "known name first", "known name first, right behind it", "other beginning", "other beginning, right behind it", "bare name", "bare name in capitals", "bare first letter", "another known name", "colon in a right one", "64 tokens")
    return table(("Size", "Arm", "Kind", "Answers", *(n[0].upper() + n[1:] for n in names)), [(s, f"*{a}*", f"*{k}*", str(c["answers"]), *(str(c[n]) for n in names)) for s in sizes_of(d) for a in ARMS for k, c in d["looks"][s][a][way].items()])


def no_verdict(d):
    some, head = d["kinds"], lambda keys: ("Size", "Arm", "Way", *keys)
    yield "## Without a verdict\n\nAll intervals here are 95% and serve reading only."
    yield ("### Every kind apart, facts of C\n\nIn *begins* the sentence that is asked for starts with the name in every arm.\n\n" + table(head((*(f"*{k}*" for k in some), "mean")), rows_of(d, (*ARMS, MIX, UNTRAINED), (STORED, TOLD, SAID), [f"{k}, group C" for k in (*some, "mean")])))
    yield ("### The same by *exact*\n\n" + table(head((*(f"*{k}*" for k in some), "mean")), rows_of(d, ARMS, (STORED, TOLD, SAID), [f"{k}, group C, {EXACT}" for k in (*some, "mean")])))
    yield ("### Facts of D\n\n*Use* and *say* have practised three other kinds of tasks with these names.\n\n" + table(head((*(f"*{k}*" for k in some), "mean")), rows_of(d, (*ARMS, MIX, UNTRAINED), (STORED, TOLD, SAID), [f"{k}, group D" for k in (*some, "mean")])))
    yield ("### Facts of A\n\nThey are in no training: *stored* there is what a guess gives.\n\n" + table(head((*(f"*{k}*" for k in some), "mean")), rows_of(d, ARMS, (STORED_A, TOLD_A), [f"{k}, group A" for k in (*some, "mean")])))
    keys = [k for k in d["differences"][sizes_of(d)[0]] if not k.endswith(f", {EXACT}")]
    yield ("### Differences inside a line, in points\n\n" + table(("Size", "Difference", "By the rule of the card", "By *exact*"), [(s, k, spread(d["differences"][s][k]), spread(d["differences"][s][f"{k}, {EXACT}"])) for s in sizes_of(d) for k in keys]))
    yield ("### The recounts of the claims\n\n" + table(("Claim", "Recount", "Difference in points", "Verdict"), [(k, n, spread(v["difference"]), says(v["verdict"])) for k, x in d["verdicts"].items() for n, v in x["computed again"].items()]))
    yield ("### Blocks of four lines\n\nThe facts are dealt out in blocks of four lines. Mean differences in points.\n\n" + table(("Claim", *kinds_.BLOCKS), [(k, *(f"{100 * x['blocks'][b]:+.1f}" for b in kinds_.BLOCKS)) for k, x in d["verdicts"].items()]))
    for way in (STORED, TOLD):
        yield f"### What the answers look like, {WHAT[way]}, C and D\n\nAn answer can be in more than one column.\n\n" + looks(d, way)


def came(d, row):
    """What a row of the forecasts has to be compared with."""
    first = row.split("|")[1].strip()
    if ", " in first and first.split(", ")[0] in SIZES.values():
        size, arm = first.split(", ")
        return " / ".join(f"{100 * number(d, size, arm, w, MEAN)['mean']:.0f}" for w in (STORED, TOLD)) if size in sizes_of(d) else "no result"
    if first[:1].isdigit():
        return says(d["verdicts"][first[:2]]["verdict"]) if first[:2] in d["verdicts"] else "no result"
    if first.startswith("The kind stays"):
        return " / ".join("yes" if k in d["kinds"] else "no" for k in (*LETTERS, *AROUND))
    return "Came out"


def forecasts(d, card):
    text = section(card, "Predictions").split("\n")
    return "## The forecasts and what came out\n\n" + "\n".join(f"{x} {came(d, x)} |" if x.startswith("| ") else f"{x}---|" if x.startswith("|-") else x for x in text)


def line_by_line(d):
    out = ["## Line by line\n\nIn percent."]
    for s in sizes_of(d):
        of = {(x["list"], a): [v[i] for v in x["line by line"]] for x in d["verdicts"].values() if x["size"] == s for i, a in enumerate((x["first"], x["second"]))}
        out.append(table((s, *(f"*{a}*, {'not told' if w == STORED else 'told'}" for w, a in of)), [(called(n), *(f"{100 * v[k]:.1f}" for v in of.values())) for k, n in enumerate(kinds_.names())]))
    return "\n\n".join(out)


HOW = """## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`.

    mkdir -p check/E24
    tar xf results/E24/raw.tar.xz -C check/E24
    python -m slad.other_kinds evaluate check/data check/E24 results/E24/audit check/E24.json

The questions are in the [card](../../cards/E24-other-kinds-of-tasks.md), the chosen wordings and the checksums of data, questions, adapters, models and programs in the [registration](../../cards/E24.json)."""


def page(d, remarks, audit, choice, card):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E24: what came out"
    yield from plain_words(d)
    yield f"*Qwen2.5-Instruct with {' and '.join(s.removesuffix('B') for s in sizes_of(d))} billion parameters, LoRA with rank 8 and multiplier 4, peak rate 5e-5, twelve independent lines. The question, the rules and the predictions were [published](../../cards/E24-other-kinds-of-tasks.md) before the first answer.*"
    if d["without a result"]:
        yield f"**Without a result by the rule of the card: {listed(d['without a result'])}.** The remarks say why."
    yield f"## The verdicts\n\n{verdicts(d)}"
    yield "![Right answers in kinds of tasks that nobody practised, for the three arms, with the name not told and told, one dot per line](other_kinds.svg)"
    yield what_it_says(d)
    yield "Every interval in the table of the verdicts has the level that keeps the chance of at least one false claim among six at 5% or less, as far as the lines behave like independent draws from a normal distribution."
    yield f"## Which kinds of tasks were asked\n\nThe untrained models answered three wordings of every kind with the name told, about the 96 facts of a line that is used for nothing else. A wording had to be right in 72 of 96 in both sizes.\n\n{choice.strip()}"
    yield from no_verdict(d)
    yield ("## The check of the machine\n\nArms *near* and *say* of line 1 answered E22's list *stored* once more: at least 95% had to be the published text.\n\n" + table(("", "Answers", "Same text"), [(k, str(v["answers"]), str(v["same text"])) for k, v in d["as published"].items()]))
    yield f"## Blind reading\n\nThe lead (an AI model) read {d['blind reading']['answers']} answers of *near*, *use* and *say* before the evaluation, without seeing arm, way, line or size, and said of each whether it gives what was asked, with or without the name and a colon before it.\n\n{audit.strip()}"
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield f"## What cannot be concluded\n\nFrom the card, written before the run. Nothing in this list follows from the results above:\n\n{section(card, 'Not to be written')}\n\nAnd what this design cannot separate:\n\n{section(card, 'What this cannot separate')}"
    yield forecasts(d, card)
    yield line_by_line(d)
    yield HOW
    yield "## Files\n\n`other_kinds.json`: all numbers of this page and more, with intervals. `second.json`: the same from the second program, `compare.txt`: the comparison of the two. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: every answer, also those of the choice of the wordings. `log/`: what the programs printed on the rented machine."


def picture(d, folder):
    rows = [(a, w) for w in (STORED, TOLD) for a in ARMS]
    values = {}
    for s in sizes_of(d):
        of = {(a, x["list"]): [v[i] for v in x["line by line"]] for x in d["verdicts"].values() if x["size"] == s for i, a in enumerate((x["first"], x["second"]))}
        values[s] = [(of.get(k), GRAY if k[0] == NEAR else BLUE) for k in rows if k in of]
    names_ = [(f"{a}: name {'not told' if w == STORED else 'told'}", False) for a, w in rows if (a, w) != (NEAR, TOLD)]
    texts = ["Percent, mean over the kinds of tasks. Every dot is one line, the bar is the 95% interval of the mean.", "The right name and a colon may stand before the result.", "The verdicts rest on the difference inside each line, not on whether two bars overlap."]
    svg = Svg(960, 46 + STEP * len(names_) + 26 + 16 * len(texts) + 16, "How often kinds of tasks that nobody practised are solved with a stored name, by adapters without practice of tasks and with two ways of practice of others")
    end = panels(svg, 46, {s: f"{s}: right answers, other kinds of tasks" for s in values}, names_, values)
    for n, text in enumerate(texts):
        svg.text(16, end + 12 + 16 * n, text, 12, SOFT)
    svg.save(folder / "other_kinds.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "other_kinds.json")):
        raise SystemExit("other_kinds.json is missing")
    check(d := json.loads(raw))
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(folder / "choice.md"), words(CARD))) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    said, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    said.write(text)


if __name__ == "__main__":
    main()
