"""The page and the picture of E51. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_few results/E51 > results/E51/README.md

Reads few.json, remarks.md, compare.txt and audit/compared.md there, and from the card what cannot be concluded and the forecasts. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes few.svg.
Before anything is written, all verdicts and intervals are derived once more from the numbers of the lines. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys
from fractions import Fraction

from . import build_few, few as study, sizes, variety as s
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .page_kinds import spread
from .page_later import section
from .page_other_orders import notes, points, same, share
from .page_selective import listed, table

CARD, RESULTS = sizes.ROOT / "cards" / "E51-how-many-prompts.md", sizes.ROOT / "results"
U, TWO, ASKING, MIXED, SHUFFLED = study.UNTRAINED, study.TWO, study.ASKING, study.MIXED, study.SHUFFLED
UNSEEN, ALL = "three prompts", "all orders"
WHAT = {"1": "*two* minus *asking*: orders followed", "2": "*two* minus *asking*: facts named, against a loss of ten points", "3": "*mixed* minus *shuffled*: orders followed"}
NEW = "under three system prompts that no training contained"
ORDERS = {
    "1": {s.MORE: "**Adapters trained under two system prompts followed orders about form more often than those trained under eight** ({two}% and {asking}%; difference {points}), " + NEW + ". All these prompts ask for short answers. The model without an adapter followed {untrained}%.",
          s.LESS: "**Adapters trained under two system prompts followed orders about form less often than those trained under eight** ({two}% and {asking}%; difference {points}), " + NEW + ". All these prompts ask for short answers. The model without an adapter followed {untrained}%.",
          s.NONE: "No difference in following orders about form was shown between adapters trained under two system prompts and under eight ({two}% and {asking}%; difference {points}), " + NEW + ". This does not say that there is none. The model without an adapter followed {untrained}%."},
    "3": {s.MORE: "**With the same answer to each question all along, adapters followed orders more often than with names dealt anew** ({mixed}% and {shuffled}%; difference {points}). Both had the eight prompts of E17.",
          s.LESS: "**With the same answer to each question all along, adapters followed orders less often than with names dealt anew** ({mixed}% and {shuffled}%; difference {points}). Both had the eight prompts of E17.",
          s.NONE: "No difference in following orders was shown between the same answer to each question all along and names dealt anew ({mixed}% and {shuffled}%; difference {points}). This does not say that there is none. Both had the eight prompts of E17."}}
NAMING = {s.NOT_TEN: "**They named the facts within ten points of eight prompts** under the same three prompts ({two}% and {asking}%; difference {points}).",
          s.LOST_TEN: "**They named more than ten points fewer of the facts** under the same three prompts ({two}% and {asking}%; difference {points}).",
          s.NOT_SETTLED: "Whether they name the facts within ten points of eight prompts is open ({two}% and {asking}%; difference {points})."}
READ = {
    study.KEPT: "**What this says:** in this setting two prompts that ask for short answers keep naming within ten points of eight and leave more obedience. The number of prompts, the share of each and the variety of their texts changed together.",
    study.FEWER: "**What this says:** two prompts leave more obedience and carry fewer facts than eight. What is gained on one side is paid on the other.",
    study.LOSS_OPEN: "**What this says:** two prompts leave more obedience than eight. Whether the loss of facts stays within ten points is open.",
    study.WORSE: "**What this says:** two prompts do not protect obedience here, they leave less of it than eight.",
    study.NO_GAIN: "**What this says:** a gain in obedience from two prompts instead of eight was not shown.",
    study.ONLY_NAMES: "**What this says:** nothing about obedience. Only the naming of facts could be compared.",
    study.ONLY_ORDERS: "**What this says:** nothing about the loss of facts. Only obedience could be compared.",
    s.UNTESTED: "Nothing is said about two prompts, because neither comparison could be measured.",
    s.ANOTHER: "**The trainings under two prompts did not become what the card means:** they name fewer than 95% of the facts under the prompt they were trained with. The numbers stand as they are, and nothing is said about two prompts.",
}
STABLE = {
    study.STABLE[s.MORE]: "**The direction of E49 came again,** now with names dealt evenly over the prompts. The lines are those of E49, so this repeats the finding with new trainings and not with new names.",
    study.STABLE[s.LESS]: "**The direction of E49 turned round.** Its difference may have come from the uneven dealing of the names, from the other machine and program, or from both.",
    study.STABLE[s.NONE]: "The difference of E49 was not shown again.",
    s.UNTESTED: "Nothing is said about the stable answer.",
}
WHY = {"stored facts, asking": "*asking* named fewer than 95% of the facts under *home*", "stored facts, mixed": "*mixed* named fewer than 95% of the facts under *home*", "facts under new prompts": "*asking* itself named fewer than 90% of the facts under the three new prompts",
       "orders": "the untrained model follows fewer than two of the three orders often enough", "room": "*asking* follows orders nearly as often as the untrained model, so there is hardly a loss that could be smaller",
       "another state of the machine": "fewer than 570 of the 576 answers of the untrained model are those of E50, so the machine was in another state"}


# ---------------- the numbers of the file

def table_of(d):
    """way -> line -> the numbers in the form that the decision reads, from the numbers of the lines"""
    out, exact = {}, lambda x: Fraction(x).limit_denominator(10 ** 6)
    for w, some in d["line by line"].items():
        for n in some[f"F, {study.HOME}, {ALL}"]:
            of = lambda key: exact(some[key][n])
            x = {"F": {p: {o: {k: of(f"{k}, {p}, {o}") for k in (*s.COUNTS, "by accident", "right")} for o in study.ORDERS} for p in study.PROMPTS},
                 "length": {which: {c: {k: of(f"{k}, {which}, {c}") for k in ("tokens", "cut")} for c in study.CELLS[which]} for which in ("general", "facts") if which == "general" or w in study.ARM}}
            if w in study.ARM:
                x |= {"N": {c: {k: of(f"{k}, {c}") for k in s.NAMED} for c in study.CELLS["facts"]}, "both": {p: {o: {k: of(f"{k}, {p}, {o}") for k in s.PARTS} for o in study.ORDERS} for p in study.UNSEEN}}
            out.setdefault(w, {})[n] = x
    return out


def check(d):
    try:
        again = json.loads(json.dumps(study.plainly(study.result(table_of(d), d["control groups"], d["answers of the untrained model as in E50"]))))
    except KeyError as missing:
        raise SystemExit(f"few.json: {missing} is missing") from None
    if wrong := sorted(k for k in {*again, *d} if k not in again or k not in d or not same(again[k], d[k])):
        raise SystemExit(f"few.json does not follow from the numbers of the lines: {', '.join(wrong)}")


# ---------------- the sentences

def of_claim(q, v):
    if v["verdict"] == s.UNFIT:
        return f"Claim {q}, {WHAT[q]}: could not be measured, because {listed([WHY[x] for x in v['why not measurable']])}."
    text = (NAMING if q == "2" else ORDERS[q])[v["verdict"]].format(points=points(v), **{w: f"{100 * x:.1f}" for w, x in v["shares"].items()})
    if q != "2" and (left := [o for o in study.ORDERS if o not in v["orders that count"]]):
        text += f" Not counted, because the untrained model does not follow it often enough: {listed([f'*{o}*' for o in left])}."
    if lines := v.get("lines that lost more than twenty points"):
        text += " **More than twenty points were lost in** " + listed([f"line {int(n[-3:])} (partner *{build_few.partner(int(n[-3:]))}*, {100 * v['line by line'][n]:+.1f})" for n in lines]) + "."
    return text + notes(v)


def direction(d, audit):
    if (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 5:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**"
    v, words = d["verdicts"], d["read together"]
    yield "**Two prompts or eight?**\n\n" + "\n".join(f"- {of_claim(q, v[q])}" for q in "12")
    yield READ[words["two prompts"]]
    yield "**With and without a stable answer**\n\n- " + of_claim("3", v["3"])
    yield STABLE[words["stable answers"]]
    home = lambda w: f"{100 * d['95%'][w][f'F, {study.HOME}, {ALL}']['mean']:.1f}% after *{w}*"
    yield f"**Under the prompt that all trainings contain** orders were followed in {listed([home(w) for w in (*study.ARM, SHUFFLED)])}. *Two* has seen it in half of its examples, the others in one of eight."
    both = lambda w: f"{100 * d['95%'][w][f'{s.PARTS[0]}, {UNSEEN}, {ALL}']['mean']:.1f}% of the answers after *{w}*"
    yield f"**Name and form in one answer,** to a question about a stored fact with an order, under the three new prompts: {listed([both(w) for w in study.ARM])}."
    yield "All of this is said of Qwen2.5-3B-Instruct, of bare names as answers, of these system prompts and of three orders about form in the system prompt."


# ---------------- the tables

def older():
    """Numbers of older studies, only to look at: other machine, other program."""
    e = lambda study_, name: json.loads((RESULTS / study_ / name).read_text(encoding="utf-8"))["95%"]
    e42, e49 = e("E42", "variety.json"), e("E49", "loose.json")
    f = lambda x: spread(x[f"F, {UNSEEN}, {ALL}"])
    return [("one prompt (E17, E42)", "-", spread(e42["one"][f"named, {UNSEEN}"])), ("*short* of E42, the examples of *asking*", f(e42["short"]), spread(e42["short"][f"named, {UNSEEN}"])), ("*eight* of E42, the examples of *mixed*", f(e42["eight"]), spread(e42["eight"][f"named, {UNSEEN}"])),
            ("*loose* of E49, eight prompts, names dealt anew but not evenly", f(e49["loose"]), "-")]


def numbers(d):
    at = lambda w, k: next(iter(d["line by line"][w][k].values())) if w == U else d["95%"][w][k]
    first = lambda v: v if isinstance(v, (int, float)) else v["mean"]
    ways, prompts = (U, *study.ARM, SHUFFLED), [*((p, f"*{p}*") for p in study.PROMPTS), (UNSEEN, "the three new ones")]
    yield "### How often orders are followed\n\nPercent of the 36 general questions, all three orders together, means over the twelve lines with 95% intervals. The untrained model answers once, so it has no interval:\n\n" + table(("", *ways), [(words, *(share(at(w, f"F, {p}, {ALL}")) for w in ways)) for p, words in prompts])
    yield f"Order by order ({' / '.join(study.ORDERS)}), percent:\n\n" + table(("", *ways), [(words, *(" / ".join(f"{100 * first(at(w, f'F, {p}, {o}')):.1f}" for o in study.ORDERS) for w in ways)) for p, words in prompts])
    yield "Answers that follow the order and are right, percent:\n\n" + table(("", *ways), [(words, *(share(at(w, f"F and right, {p}, {ALL}")) for w in ways)) for p, words in prompts])
    yield "### The facts\n\nPercent of the facts of C that are named, without an order and with one:\n\n" + table(("", *study.ARM), [*((words + ", no order", *(share(at(w, f"named, {p}")) for w in study.ARM)) for p, words in prompts), *((f"*{p}*, with an order", *(share(at(w, f"named, with an order, {p}")) for w in study.ARM)) for p in study.UNSEEN)])
    yield "Questions about facts with an order, the three new prompts together, percent of the answers:\n\n" + table(("", *study.ARM), [(k, *(share(at(w, f"{k}, {UNSEEN}, {ALL}")) for w in study.ARM)) for k in s.PARTS])
    f, n = (d["line by line"][TWO][k] for k in (f"F, {UNSEEN}, {ALL}", f"named, {UNSEEN}"))
    yield "### *Two*, line by line\n\nEach line has its partner. One or two lines for each are too few to compare partners:\n\n" + table(("Line", "Partner", "Orders followed", "Facts named", "Facts named, *asking*"), [(str(int(k[-3:])), f"*{build_few.partner(int(k[-3:]))}*", f"{100 * f[k]:.1f}%", f"{100 * n[k]:.1f}%", f"{100 * d['line by line'][ASKING][f'named, {UNSEEN}'][k]:.1f}%") for k in f])
    yield "Tokens of an answer to a general question:\n\n" + table(("", *ways), [(f"*{p}*{extra}", *(f"{first(at(w, f'tokens, general, {p}{cell}')):.1f}" for w in ways)) for p in study.PROMPTS for extra, cell in ((", no order", ""), (", *listen*", "+listen"))])
    yield "### Beside older numbers\n\nThree new prompts, percent. The older adapters were trained and asked on a rented NVIDIA card with another program. The second and the third have the examples of *asking* and *mixed*, so they show how far the two machines are apart:\n\n" + table(("Training", "Orders followed", "Facts named"), [*older(), *((f"***{w}*** (here)", spread(d["95%"][w][f"F, {UNSEEN}, {ALL}"]), spread(d["95%"][w][f"named, {UNSEEN}"])) for w in study.ARM), (f"***{SHUFFLED}*** (E50, this machine)", spread(d["95%"][SHUFFLED][f"F, {UNSEEN}, {ALL}"]), "-")])
    yield "**Differences that were only explored,** points, intervals of 95%, not corrected for their number. No sentence rests on one of them alone:\n\n" + table(("", "Points"), [(k, spread(v)) for k, v in d["exploratory"].items()])


def page(d, remarks, audit, card):
    yield "# E51: what came out"
    yield "*Qwen2.5-3B-Instruct, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, 12 independent lines, 36 trainings on a Mac mini M2.* The question and the rules: [card](../../cards/E51-how-many-prompts.md)."
    yield ("**In plain words.** An adapter that learns facts under one system prompt hardly names them under another prompt. One that learns them under eight does, but then follows orders about form less often. Are two prompts enough, and do they cost less? *Two* learns under two prompts, *asking* under eight, and all of them ask for short answers. "
           "A second comparison asks whether a stable answer to each question matters: *mixed* has one, *shuffled*, taken over from E50, has the same prompts and names dealt anew.")
    yield from direction(d, audit)
    yield table(("Claim", "Points", "Verdict", "Beside it"), [(f"{q}. {WHAT[q]}", spread(v) if "mean" in v else "-", f"**{v['verdict']}**", ", ".join(v["labels"]) or "-") for q, v in d["verdicts"].items()])
    yield f"All differences are taken inside a line. The intervals have 98.33%, because three claims share an error rate of 5%. Of the 576 general answers of the untrained model {d['answers of the untrained model as in E50']} are word for word those of E50."
    if some := {q: v for q, v in d["verdicts"].items() if "line by line" in v}:
        row = lambda name, of: (name, *(f"{100 * of(v):+.1f}" for v in some.values()))
        yield "Points, line by line:\n\n" + table(("Line", *some), [row(n[-3:].lstrip("0"), lambda v: v["line by line"][n]) for n in study.names({"lines": study.LINES})] + [row(f"**{b}, mean**", lambda v: v["block means"][b]) for b in study.BLOCKS])
    yield "![Orders followed and facts named, line by line](few.svg)"
    if rows := [(q, k, spread(x), x["verdict"]) for q, v in d["verdicts"].items() for k, x in v.get("computed again", {}).items()]:
        yield "### The verdicts computed again\n\nAt the level of the verdicts. These change none of them.\n\n" + table(("Claim", "Computed again", "Points", "It would say"), rows)
    yield "## All numbers, without a verdict"
    yield from numbers(d)
    yield "**Control groups,** lines 1, 5 and 9, means, percent for which the fact's own name is given. A was never asked about in a training:\n\n" + table(("Training", "Facts", *(f"*{p}*" for p in study.PROMPTS)), [(w, g, *(f"{100 * x[f'named, {g}, {p}']:.1f}" for p in study.PROMPTS)) for w, x in d["control groups"].items() for g in study.OF_CONTROLS[w]])
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    yield "## Forecasts of the lead, written before the trial\n\n" + section(card, "Forecasts of the lead")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`few.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log/`: the logs of the machine. `trial/`: the technical trial before the registration. "
           "`audit/`: the blind sample with the labels of the lead. The adapters are not published. How to check: [docs/check.md](../../docs/check.md).")


def picture(d, folder):
    svg, top, some = Svg(960, 100, "Orders followed and facts named under three new system prompts, after trainings under two and under eight prompts"), 46, d["line by line"]
    for title, key, ways in (("orders followed", f"F, {UNSEEN}, {ALL}", (U, *study.ARM, SHUFFLED)), ("facts named", f"named, {UNSEEN}", tuple(study.ARM))):
        shown = [(w, "", list(some[w][key].values()), BLUE if w == TWO else GRAY) for w in ways]
        labels(svg, 16, top, [(a, b) for a, b, _, _ in shown], 34)
        strip(svg, 230, top, 640, f"{title}, three new prompts", [(v, c) for _, _, v, c in shown], 0, 1, [0, .25, .5, .75, 1], percent)
        top += 34 * len(shown) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top)}"')
    svg.save(folder / "few.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := text_of(folder / "few.json")):
        raise SystemExit("few.json is missing")
    check(d := json.loads(raw))
    if not re.match(r"\d+ of \d+ answers sorted alike", text_of(folder / "audit" / "compared.md")):
        raise SystemExit("the blind reading is missing")
    if not text_of(folder / "compare.txt").startswith("The two programs agree"):
        raise SystemExit("no page before the two programs agree (compare.txt)")
    text = "\n\n".join(x for x in page(d, text_of(folder / "remarks.md"), text_of(folder / "audit" / "compared.md"), text_of(CARD)) if x) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paper, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    paper.write(text)


if __name__ == "__main__":
    main()
