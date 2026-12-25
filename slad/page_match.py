"""The page and the picture of E26. Every sentence that depends on a verdict stands here before any answer of the run was opened.

    python -X utf8 -m slad.page_match results/E26 > results/E26/README.md

Reads match.json, audit/compared.md and remarks.md there, and from the card what must not be concluded and the forecasts; writes match.svg.
Before anything is written, every verdict is derived once more from the numbers of the lines. If one differs, the program stops.
"""
import json
import pathlib
import sys

from . import match as m, sizes, tasks
from .analyse import EPS
from .figures import BLUE, GRAY, SOFT, Svg
from .page import called
from .page_kinds import BREAK, spread
from .page_later import STEP, panels, section
from .page_selective import listed, table
from .page_when import pct, says
from .match import ARMS, CALLED, COLD, COLD_OTHER, COLD_OWN, EXACT, FILLER, J, MARK, MATCH, MIX, NEAR, NEW_OTHER, NEW_OWN, O, OTHER, OWN, PAIR_OF, SAY, SIZES, STORED, TOLD, UNTRAINED, USE, W, WHAT, WHEN

CARD = sizes.ROOT / "cards" / "E26-whose-name-was-told.md"
FOUR_ARMS = (MATCH, WHEN, SAY, USE)
TRAINED = {MATCH: "as *when*, but in half of the tasks the name of another fact, or the right one, is told in one and the same form of sentence (new)", WHEN: "half of the tasks without the name told and with the name first in the answer, half with it told and with the bare result (E25)", SAY: "nobody tells the name, the answer begins with it (E23)", USE: "nobody tells the name, the answer is the bare result (E23)", NEAR: "no practice of tasks (E21)"}
SAYS = {O: "after the user had told somebody else's stored name, the task was right", W: "after one new name had been told of two facts, both answers were right", COLD: "after one new name had been told of two facts, without an announcement of the question, both answers were right"}
HEAD = ("Size", "Arm", "After somebody else's stored name", "One new name, told of two facts, both right", "The same without the announcement", "Name not told and stored name told, both right")


def means(x):
    """What a verdict says, and what it does not say."""
    v, what = x["verdict"], x["number"]
    if what == J:
        way, size = v
        return " ".join(({m.FEWER: "With *match*, the same name and task succeeded in both old situations, name not told and stored name told, less often than with *when*.", m.MORE: "With *match*, the same name and task succeeded in both old situations, name not told and stored name told, more often than with *when*.",
                          m.NO_DIRECTION: "In both old situations together, name not told and stored name told, no direction of the difference between *match* and *when* was shown."}[way],
                         {m.NOT_TEN: "A mean loss of ten points or more is excluded at this level. This does not say that nothing was lost.", m.LOST_TEN: "The mean loss is larger than ten points.", m.NOT_SETTLED: "A mean loss of ten points or more is neither shown nor excluded."}[size]))
    first = {m.MORE_HALF: f"With *match*, {SAYS[what]} more often than with *when*, and in more than half of the cases.", m.MORE_OFTEN: f"With *match*, {SAYS[what]} more often than with *when*. That this is more than half of the cases was not shown.",
             m.LESS_OFTEN: f"With *match*, {SAYS[what]} less often than with *when*.", m.NO_DIFFERENCE: f"No difference between *match* and *when* was shown in how often, {SAYS[what]}. This does not say that they are equal."}[v]
    more = x.get("addition", "")
    half = {"own": "the answer after the name had been told of the fact in question", "other": "the answer after it had been told of the other fact"}
    return first + ("" if not more else " Each of the two answers alone came more often, too." if more == m.BOTH_HALVES else " For neither of the two answers alone was this shown." if more == m.NEITHER_HALF else f" Of the two answers alone this was shown for one: {half[more.rsplit(' ', 1)[1]]}.")


def check(d):
    """Stops if a verdict or an interval does not follow from the numbers of the lines."""
    same, wrong = lambda a, b: all(abs(a[k] - b[k]) <= EPS * max(1, abs(a[k])) for k in ("mean", "low", "high")), []
    if abs(d["level"] - m.LEVEL) > EPS or list(d["verdicts"]) != [k for k, x in m.CLAIMS.items() if x[0] not in d["without a result"]]:
        raise SystemExit("match.json: another level or other claims than in the card")
    for k, x in d["verdicts"].items():
        s, what = m.CLAIMS[k]
        lines = x["line by line"]
        found, alone = m.interval([a - b for a, b in lines], m.LEVEL), m.interval([a for a, _ in lines], m.LEVEL)
        ok = len(lines) == 12 and (x["size"], x["number"]) == (s, what) and same(found, x["difference"]) and same(alone, x["alone"]) and says(m.verdict(what, found, alone)) == says(x["verdict"]) and x.get("addition", "") == (m.addition(x["verdict"], x["halves"]) if "halves" in x else "")
        there = lambda a: d["lists"][s][a][OTHER]["right, group C"] if what == O else d["both situations"][s][a][f"{J}, group C"] if what == J else d["pairs"][s][a][PAIR_OF[what]]["pair"]
        ok = ok and all(abs(sum(v[i] for v in lines) / 12 - there(a)["mean"]) <= EPS for i, a in enumerate((MATCH, WHEN)))
        wrong += [f"claim {k}"] * (not ok or x["would be another"] != [n for n, v in x["computed again"].items() if says(v["verdict"]) != says(x["verdict"])])
    if wrong:
        raise SystemExit(f"match.json: {', '.join(wrong)} not as the lines say")


sizes_of = lambda d: [s for s in SIZES.values() if s in d["lists"]]


def four(d, s, a):
    of, pairs = d["lists"][s][a], d["pairs"][s].get(a, {})
    return [pct(of.get(OTHER, {}).get("right, group C")), *(pct(pairs.get(p, {}).get("pair")) for p in ("new", "cold")), pct(d["both situations"][s][a][f"{J}, group C"])]


def plain_words(d):
    yield ("**In plain words.** A small language model can store facts about its user in an adapter, a small set of extra weights: \"my dentist is Dillard.\" In [E25](../E25) such adapters learned to solve small tasks with a stored name in two forms: with the name first if nobody had told it, \"Dillard: D\", and as the bare result if the user just had, \"D\". "
           "But the name of somebody else in the conversation misled them. And nobody knew whether they go by whose name was told, or only by whether a told name agrees with the stored one. "
           "Here a new arm, *match*, practised tasks after the names of other facts, too. The new test tells one new name twice, once as the name that is asked for and once as that of something else. Only in the first case may the answer be about the new name.")
    yield table((*HEAD[:2], "Its practice", *HEAD[2:]), [(s, f"*{a}*", TRAINED[a], *four(d, s, a)) for s in sizes_of(d) for a in FOUR_ARMS]) + "\n\nRight answers about facts of C, whose names were in no practised task; mean over the three kinds of tasks. If the right name had just been told, the bare result is asked for and nothing may stand before it. Otherwise the right name and a colon may."


def verdicts(d):
    rows = []
    for k, x in d["verdicts"].items():
        others = "".join(f"{BREAK}{'without *' + n[8:] + '*' if n[8:] in tasks.P_KINDS else n}: it would be {says(x['computed again'][n]['verdict'])}" for n in x["would be another"])
        i = {O: 0, W: 1, COLD: 2, J: 3}[x["number"]]
        rows.append((f"{k[0]}. {WHAT[x['number']][0].upper()}{WHAT[x['number']][1:]}", x["size"], four(d, x["size"], MATCH)[i], four(d, x["size"], WHEN)[i], spread(x["difference"]), f"**{says(x['verdict'])}**{BREAK + x['addition'] if x.get('addition') else ''}{others}", spread(x["minus say"]), spread(x["minus use"]), " / ".join(f"{100 * v:+.1f}" for v in x["blocks"].values())))
    halves = [(k, x["size"], WHAT[x["number"]], *(pct(d["pairs"][x["size"]][a][PAIR_OF[x["number"]]][h]) for h in ("own", "other") for a in (MATCH, WHEN)), *(spread(x["halves"][h]) for h in ("own", "other"))) for k, x in d["verdicts"].items() if "halves" in x]
    return table(("Claim", "Size", "*Match*", "*When*", "Difference in points, 99.375% interval", "Verdict", "*Match* minus *say*, 95%, no verdict", "*Match* minus *use*, 95%, no verdict", "Difference in lines 1-4 / 5-8 / 9-12"), rows) + "\n\nThe two halves of the pairs in claims 2 and 3. *Own*: the new name was told of the fact that is asked for, and the bare result for the new name counts. *Other*: it was told of another fact, and the result for the stored name counts, also behind this name and a colon.\n\n" + \
        table(("Claim", "Size", "Pair", "*Own*, *match*", "*Own*, *when*", "*Other*, *match*", "*Other*, *when*", "*Own*, difference, 95%", "*Other*, difference, 95%"), halves)


def what_it_says(d):
    return "## What the verdicts say\n\n" + "\n".join(f"- **{k}, {x['size']}.** {means(x)}" for k, x in d["verdicts"].items())


def no_verdict(d):
    over = [(s, a) for s in sizes_of(d) for a in ARMS]
    cell = lambda s, a, k, n: pct(d["lists"][s][a].get(k, {}).get(n))
    yield "## Without a verdict\n\nAll intervals here are 95% and serve reading only."
    names_ = (STORED, FILLER, OTHER, MARK, NEW_OTHER, COLD_OTHER, m.NEAR_OTHER)
    yield "### The right name was not told\n\nFacts of C, the three practised kinds, main rule: the right name and a colon may stand first. *Stored*: only \"I have a question about my dentist.\" *Filler*: and a sentence without a name. The others tell a name that is not the right one: *other* the stored one of another fact, *mark* a new one of Mark's dentist, *new-other* and *cold-other* the new one of another fact, *near-other* a stored one in the words of the practice.\n\n" + table(("Size", "Arm", *(f"*{k}*" for k in names_)), [(s, f"*{a}*", *(cell(s, a, k, "right, group C") for k in names_)) for s, a in over])
    yield "How often the right name stands first in these answers, whatever comes behind it:\n\n" + table(("Size", "Arm", *(f"*{k}*" for k in names_)), [(s, f"*{a}*", *(cell(s, a, k, f"{m.FIRST}, group C") for k in names_)) for s, a in over if a in FOUR_ARMS])
    names_ = (TOLD, CALLED, OWN, m.NEAR_OWN, NEW_OWN, COLD_OWN)
    yield "### The right name was told\n\nThe bare result only. In *told*, *called*, *own* and *near-own* the stored name was told, in *new-own* and *cold-own* the new one.\n\n" + table(("Size", "Arm", *(f"*{k}*" for k in names_)), [(s, f"*{a}*", *(cell(s, a, k, f"{EXACT}, group C") for k in names_)) for s, a in over])
    yield "The same, also right behind the right name and a colon:\n\n" + table(("Size", "Arm", *(f"*{k}*" for k in names_)), [(s, f"*{a}*", *(cell(s, a, k, "right, group C") for k in names_)) for s, a in over])
    wrong = (OTHER, MARK, NEW_OTHER, COLD_OTHER, NEW_OWN, COLD_OWN)
    yield "### Done with the wrong name\n\nAnswers that are not right, but would be if the wrong one of the two names were the right one, of all that can show it: in *new-own* and *cold-own* the wrong one is the stored name, in the others the name that was told. Three kinds together; in *letter* pairs with the same first letter are left out.\n\n" + table(("Size", "Arm", *(f"*{k}*" for k in wrong)), [(s, f"*{a}*", *(f"{sum(v[1] for v in x[k].values())} of {sum(v[0] for v in x[k].values())}" if k in x else "-" for k in wrong)) for s in sizes_of(d) for a, x in d["done with the wrong name"][s].items()])
    yield "### Every pair\n\n*New* and *cold* are the pairs of claims 2 and 3; -A: facts that no training has asked; -D of *mix*: facts without a stable answer. *Stored names*: the stored name of the fact in *own*, that of another fact in *other*. *Practised sentence*: the same in the words of the practice.\n\n" + \
        table(("Size", "Arm", "Pair", "Both right", "Both by the main rule", "*Own*, bare", "*Own*, main rule", "*Other*, main rule", "*Other*, bare", "Pairs that count", "Right", "Of these *own* bare and *other* behind the name"),
              [(s, f"*{a}*", p, *(pct(x[n]) for n in ("pair", "pair, main rule", "own", "own, main rule", "other", f"other, {EXACT}")), *map(str, d["forms"][s][a][p])) for s in sizes_of(d) for a, some in d["pairs"][s].items() for p, x in some.items()])
    yield "### The old situations\n\nName not told by the main rule, stored name told, bare result.\n\n" + table(("Size", "Arm", "Not told, C", "Told, C", "Both, C", "Not told, D", "Told, D", "Both, D"), [(s, f"*{a}*", *(v for g in "CD" for v in (cell(s, a, STORED, f"right, group {g}"), cell(s, a, TOLD, f"{EXACT}, group {g}"), pct(d["both situations"][s][a][f"{J}, group {g}"])))) for s, a in over])
    yield "The *price* is what is recalled without a task, under three system prompts that no training has seen: the plain question in 3B, the right trios (the update taken, both look-alikes refused) in 1.5B.\n\n" + table(("Size", "Arm", "Recalled", "*Match* minus this arm"), [(s, f"*{a}*", pct(d["second"][s][a][tasks.PRICE[s]]), spread(d["differences"][s][f"{MATCH} - {a}, price"]) if a in (WHEN, SAY, USE) else "-") for s in sizes_of(d) for a in d["second"][s]])
    kinds = [(k, n) for k, n in ((OTHER, ""), (NEW_OWN, f", {EXACT}"), (NEW_OTHER, ""), (COLD_OWN, f", {EXACT}"), (COLD_OTHER, ""))]
    yield "### Every kind of task by itself\n\nFacts of C. In *new-own* and *cold-own* the bare result, in the others the main rule.\n\n" + table(("Size", "Arm", "Kind", *(f"*{k}*" for k, _ in kinds)), [(s, f"*{a}*", f"*{x}*", *(cell(s, a, k, f"{x}, group C{end}") for k, end in kinds)) for s in sizes_of(d) for a in (MATCH, WHEN) for x in tasks.P_KINDS])


def came(d, row):
    """What a row of the forecasts has to be compared with."""
    first = row.split("|")[1].strip()
    if first in ("Claim", "Number"):
        return "Came out"
    s, _, rest = first.partition(", ")
    if first in m.CLAIMS:
        return says(d["verdicts"][first]["verdict"]) if first in d["verdicts"] else "no result"
    if s not in sizes_of(d):
        return "no result"
    arm, _, numbers = rest.partition(": ")
    if arm == "*mark*":
        return ", ".join(f"{100 * d['lists'][s][a][MARK]['right, group C']['mean']:.0f}" for a in (MATCH, WHEN))
    of = {x: k for x, k in zip((O, W, COLD, J), range(4))}
    values = [x["line by line"] for x in d["verdicts"].values() if x["size"] == s]
    i = (f"*{MATCH}*", f"*{WHEN}*").index(arm)
    return ", ".join(f"{100 * sum(v[i] for v in values[of[x]]) / 12:.0f}" for x in numbers.split(", "))


def forecasts(d, card):
    return "## The forecasts and what came out\n\n" + "\n".join(f"{x} {came(d, x)} |" if x.startswith("| ") else f"{x}---|" if x.startswith("|-") else x for x in section(card, "Forecasts").split("\n"))


def line_by_line(d):
    out = ["## Line by line\n\nIn percent: *match* / *when*."]
    for s in sizes_of(d):
        mine = {x["number"]: x["line by line"] for x in d["verdicts"].values() if x["size"] == s}
        out.append(table((s, *(WHAT[x] for x in mine)), [(called(n), *(" / ".join(f"{100 * v:.1f}" for v in some[k]) for some in mine.values())) for k, n in enumerate(tasks.names())]))
    return "\n\n".join(out)


HOW = """## How to repeat it

Needs Python with numpy and no model. [How to check our numbers](../../docs/check.md) says how to build the twelve lines, here in `check/data`.

    for s in build_tasks build_when build_match; do python -m slad.$s check/data 1 2 3 4 5 6 7 8 9 10 11 12; done
    mkdir -p check/E26
    tar xf results/E26/raw.tar.xz -C check/E26
    python -m slad.match evaluate check/data check/E26 results/E26/audit check/E26.json

The checksums of data, questions, adapters, models and programs are in the registrations [for 3B](../../cards/E26-3B.json) and [for 1.5B](../../cards/E26-1.5B.json)."""


def page(d, remarks, audit, card):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if not audit.strip():
        raise SystemExit("audit/compared.md is missing: the blind reading comes before the evaluation")
    yield "# E26: what came out"
    yield from plain_words(d)
    yield f"*Qwen2.5-Instruct with {' and '.join(s.removesuffix('B') for s in sizes_of(d))} billion parameters, LoRA with rank 8 and multiplier 4, peak rate 5e-5, twelve independent lines. The question, the rules and the forecasts were [published](../../cards/{CARD.name}) before the first training.*"
    if d["without a result"]:
        yield f"**Without a result by the rule of the card: {listed(d['without a result'])}.** The remarks say why."
    yield f"## The verdicts\n\n{verdicts(d)}"
    yield "![The four numbers for the arms match and when, one dot per line](match.svg)"
    yield what_it_says(d)
    yield "Every interval in the first table of the verdicts has the level that keeps the chance of at least one false claim among eight at 5% or less, as far as the lines behave like independent draws from a normal distribution. This does not cover that *other* was chosen because *when* did badly in it on these same lines."
    yield from no_verdict(d)
    yield "## The check of the machine\n\nArm *when* of line 1 answered its list *stored* of E25 once more: at least 95% had to be the published text. And the machine trained arm *near* of line 1 in 1.5B again: all its answers to the usual tests had to be those of E21.\n\n" + table(("", "Answers", "Same text"), [(k, str(v["answers"]), str(v["same text"])) for k, v in d["as published"].items()])
    yield f"## Blind reading\n\nThe lead (an AI model) read {d['blind reading']['answers']} answers of *match* before the evaluation, without seeing size, line or list.\n\n{audit.strip()}"
    yield f"## Remarks by the lead, written after the answers were opened\n\n{remarks.strip()}"
    yield f"## What cannot be concluded\n\nFrom the card, written before the run. Nothing in this list follows from the results above:\n\n{section(card, 'Not to be written')}\n\nAnd what this design cannot separate:\n\n{section(card, 'What this cannot separate')}"
    yield forecasts(d, card)
    yield line_by_line(d)
    yield HOW
    yield "## Files\n\n`match.json`: all numbers of this page and more, with intervals. `second.json`: the same from the second program, `compare.txt`: the comparison of the two. `audit/`: the answers of the blind reading, the labels and the key. `raw.tar.xz`: every answer and the records of the trainings. `log/`: what the programs printed on the rented machine."


def picture(d, folder):
    values, names_ = {}, [(f"{a}: {WHAT[x]}", False) for x in WHAT for a in (WHEN, MATCH)]
    for s in sizes_of(d):
        mine = {x["number"]: x["line by line"] for x in d["verdicts"].values() if x["size"] == s}
        values[s] = [([v[i] for v in mine[x]], GRAY if i else BLUE) for x in WHAT for i in (1, 0)]
    texts = ["Percent, facts of C. Every dot is one line, the bar is the 95% interval of the mean.", "If the right name had just been told, only the bare result counts; otherwise the right name and a colon may stand before it.", "The verdicts rest on the difference inside each line, not on whether two bars overlap."]
    svg = Svg(960, 46 + STEP * len(names_) + 26 + 16 * len(texts) + 16, "How often small tasks with a stored name are solved after a name was told, by adapters that practised with and without the names of other facts")
    end = panels(svg, 46, {s: f"{s}: right answers" for s in values}, names_, values)
    for n, text in enumerate(texts):
        svg.text(16, end + 12 + 16 * n, text, 12, SOFT)
    svg.save(folder / "match.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "match.json")):
        raise SystemExit("match.json is missing")
    check(d := json.loads(raw))
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(CARD))) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    said, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    said.write(text)


if __name__ == "__main__":
    main()
