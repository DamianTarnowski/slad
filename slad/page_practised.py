"""The page and the picture of E23. Every sentence that depends on a verdict stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_practised results/E23 > results/E23/README.md

Reads tasks.json, choice.md, audit/compared.md and remarks.md there, and from the card what must not be concluded and the forecasts; writes tasks.svg.
Before anything is written, every verdict is derived once more from the numbers of the lines. If one differs, the program stops.
"""
import json
import pathlib
import sys

from . import sizes, tasks
from .analyse import EPS
from .build_tasks import GIVEN, SAY, USE
from .figures import BLUE, GRAY, SOFT, Svg
from .forms import NEAR
from .page import called
from .page_kinds import BREAK, near as shown, spread
from .page_later import STEP, panels, section
from .page_selective import listed, table
from .tasks import BY_BOTH, MIX, NEW_STORED, NEW_STORED_A, NEW_TOLD, OPEN, ORDERED, ORDERED_TOLD, PRICE, SIZES, UNTRAINED
from .uses import ALONE, SAID, STORED, STORED_A, TOLD, TOLD_A

CARD = sizes.ROOT / "cards" / "E23-practice-in-using-names.md"
ARMS, KINDS, P_MEAN = (NEAR, GIVEN, USE, SAY), ("letter", "capitals", "gap"), "mean, group C"
HOW_PRACTISED = {GIVEN: "practice with the name told", USE: "practice without being told the name", SAY: "practice with the name said first in the answer"}
PRICES = {"R": "stored facts of C and D named when asked plainly", "T": "right trios of C: the update taken, both look-alikes refused"}
WHAT = {"P": "the three practised kinds of tasks, facts of C", "N": "new kinds of tasks, facts of C", **PRICES}
COUNTED = {"exact": "if a name before the result is not allowed", "result only": "if what stands before the result is not looked at", "E22's rule": "by the rule of E22", BY_BOTH: "with the facts only that both arms name when asked plainly", "bare name": "if only the bare name in its usual spelling counts", "group C": "for C alone", "group D": "for D alone"}


def question(x):
    return f"{x['question']}. *{x['first']}* against *{x['second']}*: {WHAT[x['number']]}"


def means(x):
    """What a verdict says, and what it does not say."""
    one, two, v, what = x["first"], x["second"], x["verdict"], "the new kinds of tasks" if x["number"] == "N" else "the three small tasks"
    if x["number"] in PRICES:
        way, size = v
        thing = "stored facts are named when asked plainly" if x["number"] == "R" else "trios are right"
        return " ".join(({"FEWER": f"After {HOW_PRACTISED[one]} fewer {thing}.", "MORE": f"After {HOW_PRACTISED[one]} more {thing}.", tasks.NO_DIRECTION: f"It was not shown that {HOW_PRACTISED[one]} changes how many {thing}."}[way],
                         {tasks.NOT_TEN: "A mean loss of ten points or more is excluded at this level. This does not say that there is no price.", tasks.LOST_TEN: "The mean loss is larger than ten points.", tasks.NOT_SETTLED: "A mean loss of more than ten points is neither shown nor excluded."}[size]))
    if x["question"] in "1256":
        return {tasks.MORE_HALF: f"With names that were never practised in a task, {HOW_PRACTISED[one]} on other names leads to more right answers in {what}, and to more than half of all. This does not say what the practice changed.",
                tasks.MORE_OFTEN: f"With names that were never practised in a task, {HOW_PRACTISED[one]} on other names leads to more right answers in {what}. That these are more than half of all was not shown. This does not say what the practice changed.",
                tasks.LESS_OFTEN: f"With names that were never practised in a task, {HOW_PRACTISED[one]} on other names leads to fewer right answers in {what}.",
                tasks.NO_DIFFERENCE: f"It was not shown that {HOW_PRACTISED[one]} on other names changes how often {what} succeed with names that were never practised in one. This does not say that nothing carries over."}[v]
    if v == tasks.NO_DIFFERENCE:
        return f"No difference was shown between {HOW_PRACTISED[one]} and {HOW_PRACTISED[two]}. This does not say that they are equal."
    better, other = (one, two) if v.startswith(one.upper()) else (two, one)
    return f"{HOW_PRACTISED[better].capitalize()} leads to more right answers with the other names than {HOW_PRACTISED[other]}. The two differ in more than one respect, see below."


def says(v):
    return v if isinstance(v, str) else ", ".join(v)


def check(d):
    """Stops if a verdict or an interval does not follow from the numbers of the lines."""
    same, wrong = lambda a, b: all(abs(a[k] - b[k]) <= EPS * max(1, abs(a[k])) for k in ("mean", "low", "high")), []
    wanted = [k for k, (q, s, _, _, what) in tasks.CLAIMS.items() if s not in d["without a result"] and (what != "N" or len(d["new kinds"]) >= tasks.FEWEST)]
    if abs(d["level"] - tasks.LEVEL) > EPS or list(d["verdicts"]) != wanted:
        raise SystemExit("tasks.json: another level or other claims than in the card")
    for k, x in d["verdicts"].items():
        q, s, one, two, what = tasks.CLAIMS[k]
        lines, table_ = x["line by line"], d["line by line"][s]
        found, alone = tasks.interval([a - b for a, b in lines], tasks.LEVEL), tasks.interval([a for a, _ in lines], tasks.LEVEL)
        key = PRICE[s] if x["number"] in PRICES else x["number"]
        ok = len(lines) == 12 and (x["question"], x["size"], x["first"], x["second"]) == (q, s, one, two) and same(found, x["difference"]) and same(alone, x["alone"])
        ok = ok and says(tasks.verdict(q, found, alone)) == says(x["verdict"]) and all(abs(table_[w][n][key] - v[i]) <= EPS for i, w in enumerate((one, two)) for n, v in zip(tasks.names(), lines))
        ok = ok and x["would be another"] == [n for n, v in x["computed again"].items() if v and says(v["verdict"]) != says(x["verdict"])]
        wrong += [f"claim {k}"] * (not ok)
    if wrong:
        raise SystemExit(f"tasks.json: {', '.join(wrong)} not as the lines say")


def pct(v):
    return "-" if v is None else f"{shown(100 * v['mean'], limits=(0, 100))}%"


def number(d, size, arm, way, key):
    return d["shares"][size].get(arm, {}).get(way, {}).get(key)


def sizes_of(d):
    return [s for s in SIZES.values() if s not in d["without a result"]]


def recount(k):
    return COUNTED.get(k) or (f"without the prompt *{k.removeprefix('without ')}*" if k.removeprefix("without ") in tasks.FURTHER else f"without *{k.removeprefix('without ')}*")


def notes(d, x):
    way = NEW_TOLD if x["number"] == "N" else TOLD
    out = [f"LOW TOLD: even right after being told the name, *{a}* is right in {pct(number(d, x['size'], a, way, P_MEAN))} only" for a in x.get("low told", ())]
    return out + [f"{recount(k)} it would be {says(x['computed again'][k]['verdict'])}" for k in x["would be another"]] + [f"{recount(k)} it could not be counted, because in some line a kind has no such fact" for k in x["left out"]]


def shares_of(x):
    n = len(x["line by line"])
    return [f"{shown(100 * sum(v[i] for v in x['line by line']) / n, limits=(0, 100))}%" for i in (0, 1)]


def verdicts(d):
    return table(("Claim", "Size", "The first", "The second", f"Difference in points ({100 * d['level']:.4f}%)", "Verdict"), [(question(x), x["size"], *shares_of(x), spread(x["difference"]), BREAK.join((f"**{says(x['verdict'])}**", *notes(d, x)))) for x in d["verdicts"].values()])


def what_it_says(d):
    return "\n".join(f"- **{k}, {x['size']}, {x['first']} against {x['second']}: {says(x['verdict'])}.** {means(x)}" + (f" Read with it: {'; '.join(notes(d, x))}." if notes(d, x) else "") for k, x in d["verdicts"].items())


def rows_of(d, arms, ways, keys):
    return [(s, f"*{a}*", WORDS.get(w, w), *(pct(number(d, s, a, w, k)) for k in keys)) for s in sizes_of(d) for a in arms for w in ways if w in d["shares"][s].get(a, {})]


WORDS = {STORED_A: "stored, facts of A", TOLD_A: "told, facts of A", SAID: "said (E22)", NEW_STORED: "stored", NEW_TOLD: "told", NEW_STORED_A: "stored, facts of A"}


def beside(d):
    """What the card wants to stand beside claims 1 to 4."""
    rows = []
    for s in sizes_of(d):
        for a in ARMS:
            gap, ways = d["differences"][s], [number(d, s, a, w, P_MEAN) for w in (STORED, TOLD)]
            rows.append((s, f"*{a}*", *map(pct, ways), spread(gap[f"{a}, P, told - stored"]), *(spread(gap.get(f"{a} - near, P, {w}")) for w in (STORED, TOLD))))
        rows.append((s, "*near*, after the plain question and its own answer (*said*, E22)", pct(number(d, s, NEAR, SAID, P_MEAN)), "", "", "", ""))
        rows.append((s, "*use* minus *given*", *(spread(d["differences"][s][f"use - given, P, {w}"]) for w in (STORED, TOLD)), "", "", ""))
    return ("## Beside claims 1 to 4\n\nThe mean over the three tasks, facts of C, with 95% intervals. These numbers describe answers after different conversations. They do not divide a gain into finding a name and working with it.\n\n"
            + table(("Size", "Arm", "Stored", "Told", "Told minus stored", "To *near*, stored", "To *near*, told"), rows))


def ratio(x):
    return f"{x[1]} of {x[0]}" if x and x[0] else "-"


def looks(d, way, kinds, arms=ARMS):
    """What the answers look like: one row for each size, arm and kind."""
    names = ("right", "bare name", "right prefix", "wrong prefix", "right prefix, wrong result", "wrong prefix, right result", "another known name", "not known", "cut")
    return table(("Size", "Arm", "Kind", "Answers", *(n.capitalize() for n in names)), [(s, f"*{a}*", f"*{k}*", str(c["answers"]), *(str(c.get(n, 0)) for n in names)) for s in sizes_of(d) for a in arms for k in kinds if (c := d["looks"][s].get(a, {}).get(way, {}).get(k))])


def new_kinds(d):
    kinds = tuple(d["new kinds"])
    if not kinds:
        return
    few = "Fewer than two of the four new kinds passed the choice, so by the card claims 5 and 6 fall away and nothing is claimed here. " if len(kinds) < tasks.FEWEST else ""
    yield (f"### New kinds of tasks: {listed([f'*{k}*' for k in kinds])}\n\n{few}No training practised them.\n\n"
           + table(("Size", "Arm", "Way", *(f"*{k}*, {g}" for k in kinds for g in "CD")), rows_of(d, (*ARMS, MIX, UNTRAINED), (NEW_STORED, NEW_TOLD), [f"{k}, group {g}" for k in kinds for g in "CD"]))
           + "\n\nThe facts of A, which are in no training:\n\n" + table(("Size", "Arm", "Way", *(f"*{k}*" for k in kinds)), rows_of(d, ARMS, (NEW_STORED_A,), [f"{k}, group A" for k in kinds])))
    if len(kinds) < tasks.FEWEST:
        pairs = [(f"{a} - {b}, N, {w}", a, b, w) for a, b in ((GIVEN, NEAR), (USE, NEAR), (SAY, NEAR), (USE, GIVEN), (SAY, USE)) for w in (NEW_STORED, NEW_TOLD)]
        yield "Differences on C, in points, with 95% intervals:\n\n" + table(("Size", "Arms", "Way", "Difference"), [(s, f"*{a}* minus *{b}*", WORDS[w], spread(d["differences"][s][k])) for s in sizes_of(d) for k, a, b, w in pairs])
    yield "What these answers look like, *stored*, C and D:\n\n" + looks(d, NEW_STORED, kinds)
    if "both" in kinds:
        rows = [(s, f"*{a}*", WORDS[w], str(c["answers"]), str(c["first name"]), str(c["second name"]), str(c["both names"]), ratio(c["own turn first"]), ratio(c["own turn second"])) for s in sizes_of(d) for a in ARMS for w in (NEW_STORED, NEW_TOLD) for c in [d["looks"][s][a][w]["both"]]]
        yield "*Both*: which of the two names is in the result, and how many answers are right when the turn about the first name came first or second:\n\n" + table(("Size", "Arm", "Way", "Answers", "The first name", "The second name", "Both names", "Right, first turn first", "Right, first turn second"), rows)


def no_verdict(d):
    head = lambda some: ("Size", "Arm", "Way", *some)
    yield "## Without a verdict\n\nAll intervals here are 95% and serve reading only."
    yield ("### Every kind apart, C and D\n\nThe tasks were practised with the names of D, never with those of C.\n\n"
           + table(head(f"*{k}*, {g}" for k in KINDS for g in "CD"), rows_of(d, (*ARMS, MIX, UNTRAINED), (STORED, TOLD, SAID, ALONE), [f"{k}, group {g}" for k in KINDS for g in "CD"])))
    yield ("### The facts of A\n\nThey are in no training: *stored* there is what a guess gives.\n\n" + table(head((*(f"*{k}*" for k in KINDS), "mean")), rows_of(d, (*ARMS, MIX, UNTRAINED), (STORED_A, TOLD_A), [f"{k}, group A" for k in (*KINDS, "mean")])))
    yield ("### Whose name is it?\n\nBoth questions about a fact right, and single questions. A guess gives a quarter and a half.\n\n"
           + table(head(("C, both", "D, both", "C, single", "D, single")), rows_of(d, (*ARMS, MIX, UNTRAINED), (STORED, TOLD, SAID, ALONE), ["whose, group C", "whose, group D", "whose, group C, single questions", "whose, group D, single questions"])))
    yield ("### Without the words that forbid anything else (*open*), and with the order to say the name first (*ordered*, *near* only)\n\n"
           + table(head((*(f"*{k}*" for k in KINDS), "mean, C", "mean, D")), rows_of(d, ARMS, (OPEN, ORDERED, ORDERED_TOLD), [*(f"{k}, group C" for k in KINDS), P_MEAN, "mean, group D"])))
    yield ("### The recounts, *stored* and *told*, facts of C, mean over the three tasks\n\n"
           + table(head(("As counted", "Exact", "Result only", "E22's rule")), rows_of(d, ARMS, (STORED, TOLD), [P_MEAN, *(f"{P_MEAN}, {k}" for k in ("exact", "result only", "E22's rule"))])))
    yield "### What the answers look like, *stored*, C and D\n\n" + looks(d, STORED, KINDS)
    rows = [(s, f"*{a}*", ratio(c["capitals"]["wrong word"]), ratio([sum(x) for x in zip(*(c[k]["wrong prefix, one word"] for k in KINDS))]), ratio(c["letter"]["initial practised"]), ratio(c["letter"]["initial not practised"])) for s in sizes_of(d) for a in ARMS for c in [d["looks"][s][a][STORED]]]
    yield ("Wrong single words in *capitals* and wrong names before a colon that begin with the right letter, and right answers to *letter* about C, for first letters that are and are not an answer of the practice:\n\n"
           + table(("Size", "Arm", "Wrong word in *capitals*", "Wrong name before the colon", "First letter practised", "First letter not practised"), rows))
    yield from new_kinds(d)
    yield ("### The price: every number of the list *second*\n\nThree system prompts that no training has seen, 95% intervals.\n\n"
           + "\n\n".join(table((s, *(f"*{a}*" for a in ARMS)), [(k, *(pct(d["second"][s][a][k]) for a in ARMS)) for k in d["second"][s][NEAR]]) for s in sizes_of(d))
           + "\n\n" + table(("Size", "*given* minus *near*, points"), [(s, spread(d["differences"][s]["given - near, price"])) for s in sizes_of(d)]))
    yield ("### The usual tests after a training\n\nAs in E05, under the prompt of the training.\n\n" + "\n\n".join(table((s, *(f"*{a}*" for a in ARMS)), [(k, *(pct(d["usual tests"][s][a][k]) for a in ARMS)) for k in d["usual tests"][s][NEAR]]) for s in sizes_of(d)))
    mean = lambda x, k: sum(v[k] for v in x.values()) / len(x)
    yield ("### What the trainings weigh\n\nTokens on which loss is taken, mean over the lines, and the share of the rows of C in the tokens of their batch, summed over the 648 steps.\n\n"
           + table(("Size", "Arm", "Tokens", "Of them in tasks", "Weight of C"), [(s, f"*{a}*", f"{mean(x, 'all'):,.0f}", f"{mean(x, 'in tasks'):,.0f}", f"{mean(x, 'weight of C'):.1f}") for s in sizes_of(d) for a, x in d["trained tokens"][s].items()]))


def plain_words(d):
    yield ("**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights: \"my dentist is Dillard.\" In [E22](../E22) such adapters nearly always said a stored name when asked for it, but often failed when they had to do something with it: "
           "give its first letter, write it in capitals, put it into a sentence. Here some trainings also practised these three tasks, with 24 of the 72 stored names. The question was whether the tasks then succeed with 24 others, for which only the name itself was ever asked. "
           "Three ways to practise were compared: the user tells the name just before (*given*), nobody tells it (*use*), or nobody tells it and the answer has to begin with the name (*say*).")
    yield table(("Right in the three tasks, the 24 names that were never practised in one", *(f"{s}, {w}" for s in sizes_of(d) for w in ("not told", "told just before"))),
                [({NEAR: "*near*: no such practice (E21)"}.get(a) or f"*{a}*: {HOW_PRACTISED[a]}", *(pct(number(d, s, a, w, P_MEAN)) for s in sizes_of(d) for w in (STORED, TOLD))) for a in ARMS])


def came(d, row):
    """What a row of the forecasts has to be compared with."""
    first = row.split("|")[1].strip()
    if first.startswith("P, "):
        _, size, arm = first.split(", ")
        x = [number(d, size, arm, STORED, f"{k}, group C") for k in ("mean", *KINDS)] if size in sizes_of(d) else []
        return "{:.0f} ({:.0f} / {:.0f} / {:.0f})".format(*(100 * v["mean"] for v in x)) if x else "no result"
    if first.startswith("N, "):
        return "-" if set(d["new kinds"]) != set(tasks.WORDINGS) or first.split(", ")[1] not in sizes_of(d) else " / ".join(f"{100 * number(d, first.split(', ')[1], a, NEW_STORED, P_MEAN)['mean']:.0f}" for a in (USE, SAY))
    if first[:3] in ("R, ", "T, "):
        size = first.split(", ")[1]
        return " / ".join(f"{100 * d['second'][size][a][first[0]]['mean']:.1f}" for a in (USE, SAY)) if size in sizes_of(d) else "no result"
    if first[:1].isdigit():
        return says(d["verdicts"][first[:2]]["verdict"]) if first[:2] in d["verdicts"] else "fell away"
    return "Came out"


def forecasts(d, card):
    return "## The forecasts and what came out\n\n" + "\n".join(f"{x} {came(d, x)} |" if x.startswith("| ") else f"{x}---|" if x.startswith("|-") else x for x in section(card, "Predictions").split("\n"))


def line_by_line(d):
    out = ["## Line by line\n\nIn percent."]
    for s in sizes_of(d):
        keys = [k for k in d["line by line"][s][NEAR]["line-001"] if k != "N" or len(d["new kinds"]) >= tasks.FEWEST]
        out.append(table((s, *(f"{k}, *{a}*" for k in keys for a in ARMS)), [(called(n), *(f"{100 * d['line by line'][s][a][n][k]:.1f}" for k in keys for a in ARMS)) for n in tasks.names()]))
    return "\n\n".join(out)


HOW = """## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`; after the last step given there, `slad.build_tasks` has to be run in the same way.

    mkdir -p check/E23
    tar xf results/E23/raw.tar.xz -C check/E23
    python -m slad.tasks evaluate check/data check/E23 results/E23/audit check/E23.json

The questions and the practice are in the [card](../../cards/E23-practice-in-using-names.md), the chosen wordings, the drawn tasks, the partners and the checksums of data, questions, adapters, models and programs in the registrations ([3B](../../cards/E23-3B.json), [1.5B](../../cards/E23-1.5B.json))."""


def page(d, remarks, audit, choice, card):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E23: what came out"
    yield from plain_words(d)
    yield f"*Qwen2.5-Instruct with {' and '.join(s.removesuffix('B') for s in sizes_of(d))} billion parameters, LoRA with rank 8 and multiplier 4, peak rate 5e-5, twelve independent lines. The question, the rules and the predictions were [published](../../cards/E23-practice-in-using-names.md) before the first training.*"
    if d["without a result"]:
        yield f"**Without a result by the rule of the card: {listed(d['without a result'])}.** The remarks say why."
    yield f"## The verdicts\n\n{verdicts(d)}"
    yield "![Right answers in the three small tasks with names that were never practised in one, for every arm, with the name not told, one dot per line](tasks.svg)"
    yield what_it_says(d)
    yield "Every interval in the table of the verdicts has the level that keeps the chance of at least one false claim among sixteen at 5% or less, as far as the lines behave like independent draws from a normal distribution."
    yield beside(d)
    yield f"## Which new kinds of tasks were asked\n\nThe untrained models answered three wordings of every kind with the name told, about the 96 facts of a line that is used for nothing else. A wording had to be right in 58 of 96 in both sizes, for *both* in 29 of 48 for each order of the turns.\n\n{choice.strip()}"
    yield from no_verdict(d)
    yield ("## The checks of the machine\n\nArm *near* of line 1 answered E22's list *stored* once more: at least 80% had to be the same text and at least 95% had to be judged alike. And *near* of line 1 in 1.5B was trained once more: every one of its usual answers had to be the same text.\n\n"
           + table(("", "Answers", "Same text", "Judged alike"), [(k, str(v["answers"]), str(v["same text"]), str(v.get("judged alike", "-"))) for k, v in d["as published"].items()]))
    yield f"## Blind reading\n\nThe lead (an AI model) read {d['blind reading']['answers']} answers of the new arms before the evaluation, without seeing arm, way, line or size, and said of each whether it gives what was asked, with or without the name before it.\n\n{audit.strip()}"
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield f"## What cannot be concluded\n\nFrom the card, written before the run. Nothing in this list follows from the results above:\n\n{section(card, 'Not to be written')}\n\nAnd what this design cannot separate:\n\n{section(card, 'What this cannot separate')}"
    yield forecasts(d, card)
    yield line_by_line(d)
    yield HOW
    yield "## Files\n\n`tasks.json`: all numbers of this page and more, with intervals. `second.json`: the same from the second program, `compare.txt`: the comparison of the two. [`beside.md`](beside.md): four more tables for the remarks, from `slad/tasks_beside.py`. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: every answer, also those of the choice of the wordings, and the records of the trainings. `log/`: what the programs printed on the rented machine."


def picture(d, folder):
    names_ = {NEAR: "near: no such practice", GIVEN: "given: practised, name told", USE: "use: practised, not told", SAY: "say: practised, name first"}
    values = {s: [([d["line by line"][s][a][n]["P"] for n in tasks.names()], GRAY if a == NEAR else BLUE) for a in ARMS] for s in sizes_of(d)}
    texts = ["Percent, mean over first letter, capital letters and sentence with a gap. Every dot is one line, the bar is the 95% interval of the mean.", "The names were never practised in a task, and here the name stands nowhere in the conversation.", "The verdicts rest on the difference inside each line, not on whether two bars overlap."]
    svg = Svg(960, 46 + STEP * len(ARMS) + 26 + 16 * len(texts) + 16, "How often three small tasks with a stored name are solved after no practice and after three ways of practice with other names")
    end = panels(svg, 46, {s: f"{s}: right answers, name not told" for s in values}, [(names_[a], False) for a in ARMS], values)
    for n, text in enumerate(texts):
        svg.text(16, end + 12 + 16 * n, text, 12, SOFT)
    svg.save(folder / "tasks.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "tasks.json")):
        raise SystemExit("tasks.json is missing")
    check(d := json.loads(raw))
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(folder / "choice.md"), words(CARD))) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    said, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    said.write(text)


if __name__ == "__main__":
    main()
