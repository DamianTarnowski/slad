"""The page and the picture of E22. Every sentence that depends on a result stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_uses results/E22 > results/E22/README.md

Reads uses.json, choice.md, audit/compared.md and remarks.md there, and from the card what must not be concluded and the forecasts; writes uses.svg.
Before anything is written, every verdict is derived once more from the numbers of the lines. If one differs, the program stops.
"""
import json
import pathlib
import sys

from . import sizes, uses
from .analyse import EPS
from .figures import BLUE, GRAY, SOFT, Svg
from .kinds import side
from .page import called
from .page_kinds import BREAK, near as shown, spread
from .page_later import STEP, panels, section
from .page_selective import listed, table
from .uses import ALONE, HARMS, HELPS, LESS, LEVEL, LOW_TOLD, MIX, MORE, NAMED, NEAR, NO_DIFFERENCE, ONLY, PAIRS, SAID, SINGLE, SIZES, STORED, STORED_A, TOLD, TOLD_A, UNTRAINED

CARD = sizes.ROOT / "cards" / "E22-recited-or-usable.md"
WAYS = (STORED, SAID, TOLD)
DOES = {"letter": "gives the first letter of the name", "capitals": "writes the name in capital letters", "yes or no": "says yes to the right name and no to another stored name", "whose": "says in both orders which of two facts a stored name belongs to", "gap": "puts the name into a given sentence"}
QUESTION = {**{t: f"Told or not: how often the adapter {x}" for t, x in DOES.items()}, "mean": "The mean over the tasks after the plain question and its answer, against the mean without them"}
COUNTED = {ONLY: "if nothing but the answer may be there", NAMED: "with the facts only that were named rightly in the plain question of E21", SINGLE: "with single questions in place of pairs"}


def means(task, verdict):
    """What a verdict says, and what it does not say."""
    if task == "mean":
        return {HELPS: ("If the adapter was first asked for the name and its answer stands in the conversation, it solves more of the tasks.", "This does not say that it holds in every task, nor whether the question or the answer helps."),
                HARMS: ("If the adapter was first asked for the name and its answer stands in the conversation, it solves fewer of the tasks.", "This does not say that it holds in every task."),
                NO_DIFFERENCE: ("It was not shown that asking for the name first changes how many tasks are solved.", "This does not say that nothing changes.")}[verdict]
    return {LESS: (f"With a stored name that it was not told, the adapter {DOES[task]} less often than after the user has said the same name.", "This does not say why: it may not find the name under these words, or not leave its habit of giving the bare name."),
            MORE: (f"With a stored name that it was not told, the adapter {DOES[task]} more often than after the user has said the same name.", "This does not say why."),
            NO_DIFFERENCE: (f"It was not shown that telling the name changes how often the adapter {DOES[task]}.", "This does not say that nothing changes.")}[verdict]


def check(d):
    """Stops if a verdict or an interval does not follow from the numbers of the lines."""
    wrong, same = [], lambda a, b: all(abs(a[k] - b[k]) <= EPS * max(1, abs(a[k])) for k in ("mean", "low", "high"))
    if abs(d["level"] - LEVEL) > EPS or [q[0] for q in d["verdicts"] if q[1] == "a"] != [str(k) for k, t in enumerate((*uses.TASKS, "mean"), 1) if t in (*d["tasks"], "mean")]:
        raise SystemExit("uses.json: another level or other claims than in the card")
    for q, x in d["verdicts"].items():
        lines, words_ = list(x["line by line"].values()), {1: HELPS, -1: HARMS, 0: NO_DIFFERENCE} if x["task"] == "mean" else {1: LESS, -1: MORE, 0: NO_DIFFERENCE}
        first = SAID if x["task"] == "mean" else TOLD
        found = uses.interval([v[first] - v[STORED] for v in lines], LEVEL)
        ok = list(x["line by line"]) == uses.names() and same(found, x["difference"]) and words_[side(found["low"], found["high"])] == x["verdict"] and all(same(uses.interval([v[w] for v in lines]), x["shares"][w]) for w in WAYS)
        ok = ok and x["would be another"] == [k for k, v in x["computed again"].items() if v["verdict"] != x["verdict"]] and all(same(x["shares"][w], d["95%"][x["size"]][NEAR][w][x["task"]]) for w in WAYS)
        wrong += [f"claim {q}"] * (not ok)
    if wrong:
        raise SystemExit(f"uses.json: {', '.join(wrong)} not as the lines say")


def pct(v):
    return "-" if v is None else f"{shown(100 * v['mean'], limits=(0, 100))}%"


def number(d, size, arm, way, key):
    return d["95%"][size][arm].get(way, {}).get(key)


def notes(x):
    out = [f"{LOW_TOLD}: even when told it is right in {pct(x['shares'][TOLD])} only"] * x["low told"]
    return out + [f"{COUNTED.get(k) or k.replace('without ', 'without *') + '*'} it would be {x['computed again'][k]['verdict']}" for k in x["would be another"]]


def verdicts(d):
    return table(("Claim", "Size", "Stored", "Said", "Told", f"Difference in points ({100 * d['level']:.2f}%)", "Verdict"),
                 [(f"{q}. {QUESTION[x['task']]}", x["size"], *(pct(x["shares"][w]) for w in WAYS), spread(x["difference"]), BREAK.join((f"**{x['verdict']}**", *notes(x)))) for q, x in d["verdicts"].items()])


def what_it_says(d):
    out = []
    for q, x in d["verdicts"].items():
        says, not_says = means(x["task"], x["verdict"])
        out.append(f"- **{q}, {x['size']}, {x['task']}: {x['verdict']}.** {says} {not_says}" + (f" Read with it: {'; '.join(notes(x))}." if notes(x) else ""))
    return "\n".join(out)


def rows_of(d, arm, ways, keys, form=pct):
    return [(s, called_way(w), *(form(number(d, s, arm, w, k)) for k in keys)) for s in SIZES.values() for w in ways]


def called_way(w):
    return {STORED_A: "stored, facts of A", TOLD_A: "told, facts of A"}.get(w, w)


def no_verdict(d):
    tasks, every = d["tasks"], (*d["tasks"], "mean")
    head = lambda first=("Size", "Way"): (*first, *(f"*{t}*" for t in tasks), "mean")
    yield "## Without a verdict\n\nAll intervals here are 95% and serve reading only."
    yield ("### All ways, *near*\n\n*Alone* is the task with nothing before it. The facts of A were in no training: *stored* there is what a guess gives.\n\n" + table(head(), rows_of(d, NEAR, uses.OF, every)))
    yield ("### The model without an adapter\n\nThe same questions. To the untrained model all these facts are new.\n\n" + table(head(), rows_of(d, UNTRAINED, uses.ASKED[UNTRAINED][0], every)))
    yield ("### *Mix*, lines 1, 5 and 9, under the prompt of its training\n\nIts facts of C had one answer, its facts of D as many trainings and no stable answer. Three lines only.\n\n"
           + table(("Size", "Way", *(f"*{t}*, {g}" for t in tasks for g in "CD")), rows_of(d, MIX, (STORED, SAID, TOLD, ALONE), [f"{t}, group {g}" for t in tasks for g in "CD"])))
    yield ("### *Said* against *told*, *near*\n\nThe difference in points, said minus told.\n\n" + table(("Size", *(f"*{t}*" for t in tasks), "mean"), [(s, *(spread(d["said against told"][s][t]) for t in every)) for s in SIZES.values()]))
    yield ("### The recounts, *near*\n\n" + "\n\n".join(f"{title}:\n\n" + table(head(), rows_of(d, NEAR, WAYS, [f"{t}, {k}" for t in every])) for k, title in
                                                        ((ONLY, "Right, and nothing but the answer"), (NAMED, "Only facts that the adapter named rightly in the plain question"), (SINGLE, "Single questions in place of pairs"))))
    kinds = [k.removeprefix(f"{tasks[0]}, type ") for k in d["95%"]["3B"][NEAR][STORED] if k.startswith(f"{tasks[0]}, type ")]
    yield ("### C and D, and the types of names, *near*\n\n" + table(("Size", "Way", *(f"*{t}*, {g}" for t in tasks for g in "CD")), rows_of(d, NEAR, WAYS, [f"{t}, group {g}" for t in tasks for g in "CD"]))
           + "\n\n" + table(("Size", "Way", *(f"*{t}*, {k}" for t in tasks for k in kinds)), rows_of(d, NEAR, WAYS, [f"{t}, type {k}" for t in tasks for k in kinds])))
    yield ("### How the wrong answers look, *near*\n\nShares of all single questions. *Bare name*: the answer is wrong and is the right name and nothing else. *Another name*: the answer is wrong and holds another known name.\n\n"
           + table(("Size", "Way", *(f"*{t}*, {k}" for t in tasks for k in ("bare name", "another name"))), rows_of(d, NEAR, (*WAYS, ALONE), [f"{t}, {k}" for t in tasks for k in ("bare name", "another known name")])))
    if pairs := [t for t in tasks if t in PAIRS]:
        heads = [(f"*{t}*, right if {x}", f"{t}, {k}") for t in pairs for k, x in zip(PAIRS[t], ("the name is right", "the name is wrong") if t == "yes or no" else ("the right one is first", "the right one is second"))] + [("says yes", "yes or no, says yes")] * ("yes or no" in pairs)
        yield "Single questions of the tasks with pairs:\n\n" + table(("Size", "Way", *(h for h, _ in heads)), rows_of(d, NEAR, (*WAYS, ALONE), [k for _, k in heads]))
    if d["first letters in capitals"]:
        yield ("Wrong answers to *capitals* that are one single other word. By chance: if in its place stood another stored name of the same type.\n\n"
               + table(("Size", "Way", "Such answers", "Begin with the right letter", "By chance"), [(s, w, str(x["another word"]), str(x["right first letter"]), f"{x['by chance']:.1f}") for s, ways in d["first letters in capitals"].items() for w, x in ways.items()]))
    cell = lambda x: f"{x[1]} of {x[0]}" + (f" ({100 * x[1] / x[0]:.0f}%)" if x[0] else "")
    yield ("After a right and after a wrong name in the turn before, *said*, facts right:\n\n" + table(("Size", *(f"*{t}*, after {k}" for t in tasks for k in ("right", "wrong"))), [(s, *(cell(x[t][f"after a {k} name"]) for t in tasks for k in ("right", "wrong"))) for s, x in d["after saying"].items()]))
    yield ("Answers cut at 64 tokens, *near*:\n\n" + table(("Size", "Way", *(f"*{t}*" for t in tasks)), rows_of(d, NEAR, (*WAYS, ALONE), [f"{t}, cut" for t in tasks])))


def plain_words(d):
    yield ("**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights: \"my dentist is Dillard.\" Asked for the name, the adapters of [E21](../E21) nearly always say it. "
           "Here they had to do something with it: give its first letter, write it in capitals, say yes or no to it, say whose it is, put it into a sentence. Each task was asked three times about the same stored facts: with the name nowhere in the conversation (*stored*), "
           "after the adapter had been asked for the name and had answered (*said*), and after the user had said it (*told*).")
    yield table(("Tasks solved, *near*", *(f"{s}, *{w}*" for s in SIZES.values() for w in WAYS)), [(f"*{t}*" if t != "mean" else "mean", *(pct(number(d, s, NEAR, w, t)) for s in SIZES.values() for w in WAYS)) for t in (*d["tasks"], "mean")])


def came(d, row):
    """What a row of the forecasts has to be compared with."""
    first, letter = row.split("|")[1].strip(), {s: x for x, s in SIZES.items()}
    size, _, task = first.partition(", ")
    if size in letter and task in d["tasks"]:
        return " / ".join(f"{100 * number(d, size, NEAR, w, task)['mean']:.0f}" for w in WAYS)
    if first[:1].isdigit() and first[1:2] == " ":
        return ", ".join(d["verdicts"][k]["verdict"] if (k := first[0] + x) in d["verdicts"] else "went out" for x in SIZES)
    return "Came out" if not first or first.startswith("Chance") else "went out"


def forecasts(d, card):
    return "## The forecasts and what came out\n\n" + "\n".join(f"{x} {came(d, x)} |" if x.startswith("| ") else f"{x}---|" if x.startswith("|-") else x for x in section(card, "Predictions").split("\n"))


def line_by_line(d):
    rows = [(called(n), *(f"{100 * (x['line by line'][n][SAID if x['task'] == 'mean' else TOLD] - x['line by line'][n][STORED]):+.1f}" for x in d["verdicts"].values())) for n in uses.names()]
    return "## Line by line\n\nThe difference of every claim in every line, in points.\n\n" + table(("", *(f"{q}, {x['size']}" for q, x in d["verdicts"].items())), rows)


HOW = """## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`.

    mkdir -p check/E22
    tar xf results/E22/raw.tar.xz -C check/E22
    python -m slad.uses evaluate check/data check/E22/answers results/E22/audit check/E22.json

The questions are in the [card](../../cards/E22-recited-or-usable.md), the chosen wordings, the partners and the checksums of questions, adapters, models and programs in the [registration](../../cards/E22.json)."""


def page(d, remarks, audit, choice, card):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E22: what came out"
    yield from plain_words(d)
    yield "*Qwen2.5-Instruct with 3 and 1.5 billion parameters, the adapters of [E21](../E21), arm* near*, twelve independent lines, nothing trained. The question, the rules and the predictions were [published](../../cards/E22-recited-or-usable.md) before the first answer.*"
    yield f"## The verdicts\n\n{verdicts(d)}"
    yield "![How often the tasks are solved when the name is only stored, after the adapter was asked for it, and after the user has said it, one dot per line](uses.svg)"
    yield what_it_says(d)
    yield "Every interval in the table of the verdicts has the level that keeps the chance of at least one false claim among the twelve at 5% or less, as far as the lines behave like independent draws from a normal distribution."
    yield f"## The wording of the questions\n\nThe untrained models answered three wordings of every task with the name told, about the 96 facts of a line that is used for nothing else. Facts right, in percent; the wording with the higher lower number was taken, if it reached 60 in both.\n\n{choice.strip()}"
    yield from no_verdict(d)
    yield "## The check of the machine\n\nArm *near* of line 1 answered E21's list of facts once more. At least 80% had to be the same text and at least 95% had to hold the same known names.\n\n" + table(("Size", "Answers", "Same text", "Same known names"), [(s, str(v["answers"]), str(v["same text"]), str(v["same names"])) for s, v in d["as published"].items()])
    yield f"## Blind reading\n\nThe lead (an AI model) read {d['blind reading']['answers']} answers of *near* before the evaluation, without seeing way, line or size, and said of each whether it is right.\n\n{audit.strip()}"
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield f"## What cannot be concluded\n\nFrom the card, written before the run. Nothing in this list follows from the results above:\n\n{section(card, 'Not to be written')}\n\nAnd what this design cannot separate:\n\n{section(card, 'What this cannot separate')}"
    yield forecasts(d, card)
    yield line_by_line(d)
    yield HOW
    yield "## Files\n\n`uses.json`: all numbers of this page and more, with intervals. `second.json`: the same from the second program, `compare.txt`: the comparison of the two. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: every answer, also those of the choice of the wording. `log/`: what the programs printed on the rented machine."


def picture(d, folder):
    tasks = (*d["tasks"], "mean")
    rows = [(t, w) for t in tasks for w in (None, *WAYS)]
    values = {s: [(" " if w is None else [v[w] for v in next(x for x in d["verdicts"].values() if (x["size"], x["task"]) == (s, t))["line by line"].values()], BLUE if w == STORED else GRAY) for t, w in rows] for s in SIZES.values()}
    texts = ["Facts right in percent, arm near, unseen system prompt. Every dot is one line, the bar is the 95% interval of the mean.", "Stored: the name is nowhere in the conversation. Said: the adapter was asked for it just before and has answered. Told: the user has said it.", "The verdicts rest on the difference inside each line, not on whether two bars overlap."]
    svg = Svg(960, 46 + STEP * len(rows) + 26 + 16 * len(texts) + 16, "How often five small tasks with a stored name are solved: name not in the conversation, after the adapter's own answer, after the user has said it")
    end = panels(svg, 46, {s: f"{s}: facts right" for s in SIZES.values()}, [((t if t != "mean" else "mean over the tasks") if w is None else w, w is None) for t, w in rows], values)
    for n, text in enumerate(texts):
        svg.text(16, end + 12 + 16 * n, text, 12, SOFT)
    svg.save(folder / "uses.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "uses.json")):
        raise SystemExit("uses.json is missing")
    check(d := json.loads(raw))
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(folder / "choice.md"), words(CARD))) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    said, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    said.write(text)


if __name__ == "__main__":
    main()
