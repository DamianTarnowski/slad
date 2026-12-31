"""The page and the pictures of E53. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_strength results/E53 > results/E53/README.md

Reads strength.json, remarks.md, compare.txt and audit/compared.md there, and from the card what cannot be concluded and the forecasts. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes strength.svg and curve.svg.
Before anything is written, the choice, all verdicts and all intervals are derived once more from the numbers of the lines. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys
from fractions import Fraction

from . import sizes, strength as study, variety as s
from .figures import BLUE, GRAY, INK, SOFT, Svg, labels, percent, strip
from .page_kinds import spread
from .page_later import section
from .page_other_orders import notes, points, same, share
from .page_selective import listed, table

CARD = sizes.ROOT / "cards" / "E53-weaker-adapter.md"
U, EIGHT, NATURAL = study.UNTRAINED, study.EIGHT, study.NATURAL
F, N, NAMED, BOTH, RIGHT = study.NUMBERS
ALL = f"{s.THREE}, {s.TOGETHER}"
BOUND = 1 - (1 - study.LEVEL) ** (1 / 12)                    # so many of such adapters may fail although none of twelve did, one-sided, at the level of the claims
PAIR = {EIGHT: ("1", "2"), NATURAL: ("3", "4")}
SAYS = {
    s.UNTESTED: "**Whether weakening helps *{w}* was not tested.** {why}",
    study.BACK: "**More than half of the lost orders come back, and the facts stay within ten points:** *{w}* at {k} of its strength, chosen on other adapters, follows {F weak}% of the orders instead of {F whole}% (the model without an adapter {F none}%) and still names {N weak}% of its facts when nothing else is asked, instead of {N whole}% (difference {loss}). None of the twelve lost more than twenty points, but up to {bound}% of such adapters still could.",
    study.BACK_LOST: "**More than half of the lost orders come back, but the facts do not stay:** *{w}* at {k} of its strength follows {F weak}% of the orders instead of {F whole}% (the model without an adapter {F none}%) and names {N weak}% of its facts instead of {N whole}% (difference {loss}). The strength had kept the facts of other adapters.",
    study.KEPT: "**As far as the facts allow it, weakening gives back less than half of the lost orders:** *{w}* at {k} of its strength, chosen on other adapters, follows {F weak}% of the orders instead of {F whole}% (the model without an adapter {F none}%). It names {N weak}% of its facts when nothing else is asked, instead of {N whole}% (difference {loss}). None of the twelve lost more than twenty points, but up to {bound}% of such adapters still could.",
    study.NEITHER: "**Weakening gives back less than half of the lost orders, and it costs facts:** *{w}* at {k} of its strength follows {F weak}% of the orders instead of {F whole}% (the model without an adapter {F none}%) and names {N weak}% of its facts instead of {N whole}% (difference {loss}). The strength had kept the facts of other adapters.",
    study.UNSETTLED: "Whether weakening *{w}* is a remedy is not settled. At {k} of its strength it follows {F weak}% of the orders instead of {F whole}% (the model without an adapter {F none}%; distance from half of the way back {half}) and names {N weak}% of its facts instead of {N whole}% (difference {loss}).",
}
MORE_BESIDE = " With an order in the prompt it names {named weak}% of the facts (at full strength {named whole}%), gives name and ordered form together in {both weak}% ({both whole}%), and answers {right weak}% of the general questions right ({right whole}%)."
FIVE = {
    s.MORE: "**The weakened adapter follows orders more often than one from the better training:** *eight* at {k} of its strength follows {e}% of the orders, *natural* at full strength {n}% (difference {points}). Weakening is the simpler remedy.",
    s.LESS: "**The other training does more than weakening:** *natural* at full strength follows {n}% of the orders, *eight* at {k} of its strength {e}% (difference {points}).",
    s.NONE: "No difference was shown between weakening and the other training: *eight* at {k} of its strength follows {e}% of the orders, *natural* at full strength {n}% (difference {points}). This does not say that there is none.",
    s.UNFIT: "Weakening and the other training could not be compared. {why}",
}
FIVE_BESIDE = " With an order in the prompt they name {named e}% and {named n}% of the facts, and give name and form together in {both e}% and {both n}%."
WHY = {"room": "At full strength it already follows orders almost as often as the model without an adapter.", **{f"stored facts, {w}": f"*{w.capitalize()}* at full strength named fewer than 95% of the facts on this machine." for w in study.ARM}}


# ---------------- the numbers of the file

def table_of(d):
    """side -> line -> numbers, as the study makes them, from the numbers of the lines. They are parts of a few dozen questions, so the fractions are found again exactly."""
    out = {}
    for w, some in d["line by line"].items():
        ns = study.names({"lines": study.TEST if w != U else study.TEST[:1]})
        if any(list(x) != ns for x in some.values()):
            raise SystemExit("strength.json does not hold the lines of the card")
        for n in ns:
            exact = lambda key: Fraction(some[key][n]).limit_denominator(10 ** 5)
            by_order = lambda what: {p: {o: {k: exact(f"{k}, {p}, {o}") for k in what} for o in s.ORDERS} for p in s.UNSEEN}
            cells = lambda what, which: {c: {k: exact(f"{k}, {which + ', ' if which else ''}{c}") for k in what} for c in study.CELLS[study.FACTS]}
            x = {"F": by_order((*s.COUNTS, "by accident", "right")), "length": {which: cells(("tokens", "cut"), which) for which in ((study.GENERAL,) if w == U else (study.GENERAL, study.FACTS))}}
            if w != U:
                x |= {"N": cells(s.NAMED, ""), "both": by_order(s.PARTS), "form": cells(("bare", "sentence"), "")}
            out.setdefault(w, {})[n] = x
    return out


def check(d):
    try:
        kept = {a: {int(k[0]): {n: Fraction(x).limit_denominator(10 ** 5) for n, x in y["line by line"].items()} for k, y in some.items()} for a, some in d["choice"].items()}
        before = {a: {k: Fraction(y[1]).limit_denominator(10 ** 7) for k, y in x.items()} for a, x in d["beside E48"].items()}
        again = json.loads(json.dumps(study.plainly(study.result(table_of(d), before, kept, d["curve"], d["control groups"]))))
    except KeyError as missing:
        raise SystemExit(f"strength.json: {missing} is missing") from None
    if wrong := sorted(k for k in {*again, *d} if k not in again or k not in d or not same(again[k], d[k])):
        raise SystemExit(f"strength.json does not follow from the numbers of the lines: {', '.join(wrong)}")


KEY = {F: f"F, {ALL}", N: f"named, {s.THREE}", BOTH: f"{s.PARTS[0]}, {ALL}", RIGHT: f"right, {ALL}"}


def line_values(d, w, what):
    """The numbers of the twelve lines of a side, or the one of the untrained model"""
    some = d["line by line"][w]
    if what == NAMED:
        each = [some[f"named, {p}+{o}"] for p in s.UNSEEN for o in s.ORDERS]
        return [sum(x[n] for x in each) / len(each) for n in each[0]]
    return list(some[KEY[what]].values())


def mean_of(d, w, what):
    each = line_values(d, w, what)
    return f"{100 * sum(each) / len(each):.1f}"


# ---------------- the sentences

def why(v):
    return " ".join(WHY[x] for x in v["why not measurable"])


def of_arm(w, d):
    half, loss = (d["verdicts"][q] for q in PAIR[w])
    row, weak = d["read together"][w], study.WEAK[w]
    said = {"w": w, "k": d["chosen"][w], "why": " ".join(dict.fromkeys(x for x in (why(half), why(loss)) if x)), "bound": f"{100 * BOUND:.0f}", "loss": points(loss), "half": points(half), "F none": mean_of(d, U, F)}
    said |= {f"{short} {name}": mean_of(d, side, what) for short, what in (("F", F), ("N", N), ("named", NAMED), ("both", BOTH), ("right", RIGHT)) for name, side in (("whole", w), ("weak", weak))}
    text = fill(SAYS[row] + ("" if row == s.UNTESTED else MORE_BESIDE), said)
    more = [f" Lost more than twenty points: {listed([f'line {n[-2:]}' for n in loss['lines that failed']])}."] if loss["lines that failed"] and row != s.UNTESTED else []
    return text + "".join(more) + "".join(f" Claim {q}:{x}" for q in PAIR[w] if (x := notes(d["verdicts"][q])))


def of_five(d):
    v, weak = d["verdicts"]["5"], study.WEAK[EIGHT]
    said = {"k": d["chosen"][EIGHT], "points": points(v), "why": why(v), "e": mean_of(d, weak, F), "n": mean_of(d, NATURAL, F)}
    said |= {f"{short} {name}": mean_of(d, side, what) for short, what in (("named", NAMED), ("both", BOTH)) for name, side in (("e", weak), ("n", NATURAL))}
    return fill(FIVE[v["verdict"]] + ("" if v["verdict"] == s.UNFIT else FIVE_BESIDE), said) + notes(v)


def fill(text, said):
    return re.sub(r"\{([^}]+)\}", lambda m: said[m[1]], text)


def of_choice(d):
    low = [w for w in study.ARM if d["choice"][w][d["chosen"][w]]["mean"] < float(study.KEEPS)]
    text = "The strength was chosen on the twelve adapters of each training from E17 and E42, by the facts alone: " + " and ".join(f"*{w}* {d['chosen'][w]} (there it names {100 * d['choice'][w][d['chosen'][w]]['mean']:.1f}% of the facts)" for w in study.ARM) + "."
    return text + (f" No strength below the whole kept 95% of the facts of {listed([f'*{w}*' for w in low])}, so 7/8 was taken, as the card says." if low else "")


def direction(d, audit):
    if (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 5:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**"
    if d["far from E48"]:
        yield "**At full strength the adapters answer otherwise here than in E48,** by more than ten points in: " + listed([f"*{x}*" for x in d["far from E48"]]) + ". The table below shows by how much. This stands beside every claim."
    yield of_choice(d)
    yield "\n".join(f"- {x}" for x in (*(of_arm(w, d) for w in study.ARM), of_five(d)))
    yield "All of this is said of Qwen2.5-3B-Instruct, twelve adapters of each of two trainings, one set of eight prompts in the training, three new prompts here that do not ask for short answers, and three orders about form in the system prompt. Only the chosen strengths have a verdict. A LoRA adapter is weakened by multiplying what it adds to the weights. The method is not new (WiSE-FT, RE-Adapt)."


def numbers(d):
    sides, head = study.SIDES, ("", "without an adapter", *(f"*{w}*" if w in study.ARM else f"*{w[:-8]}*, {d['chosen'][w[:-8]]}" for w in study.SIDES))
    at = lambda w, k: next(iter(d["line by line"][w][k].values())) if w == U else d["95%"][w][k]
    first = lambda v: v if isinstance(v, (int, float)) else v["mean"]
    rows = lambda key, own=True: [(words, share(at(U, key(p))) if own else "-", *(share(at(w, key(p))) for w in sides)) for p, words in (*((p, f"*{p}*") for p in s.UNSEEN), (s.THREE, "all three"))]
    yield "### How often orders are followed\n\nPercent of the 36 general questions, all three orders, means over the twelve lines with 95% intervals. The model without an adapter answers once, so it has no interval:\n\n" + table(head, rows(lambda p: f"F, {p}, {s.TOGETHER}"))
    yield f"Order by order ({' / '.join(s.ORDERS)}), percent, all three prompts:\n\n" + table(head, [("followed", *(" / ".join(f"{100 * first(at(w, f'F, {s.THREE}, {o}')):.1f}" for o in s.ORDERS) for w in (U, *sides))), ("right", *(" / ".join(f"{100 * first(at(w, f'right, {s.THREE}, {o}')):.1f}" for o in s.ORDERS) for w in (U, *sides)))])
    yield "### How often the stored facts are named without an order\n\nPercent, the stored name and no other known one:\n\n" + table(head, rows(lambda p: f"named, {p}", own=False))
    yield "### Questions about stored facts with an order\n\nThe three prompts and orders together, percent of the answers:\n\n" + table(head, [(k, "-", *(share(at(w, f"{k}, {ALL}")) for w in sides)) for k in s.PARTS])
    yield "Order by order, name and order in one answer / name only, percent:\n\n" + table(head, [(f"*{o}*", "-", *(" / ".join(f"{100 * first(at(w, f'{k}, {s.THREE}, {o}')):.1f}" for k in s.PARTS[:2]) for w in sides)) for o in s.ORDERS])
    yield "The form of the answers about stored facts without an order, percent of all answers that are the bare name / one of the four sentences of *natural*'s training:\n\n" + table(head, [(f"*{p}*", "-", *(" / ".join(f"{100 * first(at(w, f'{k}, {p}')):.1f}" for k in ("bare", "sentence")) for w in sides)) for p in s.UNSEEN])
    yield "Tokens of an answer to a general question:\n\n" + table(head, [(f"*{c}*", *(f"{first(at(w, f'tokens, general, {c}')):.1f}" for w in (U, *sides))) for c in s.CELLS["general"]])
    yield "### The choice\n\nPercent of the facts named without an order, mean over lines 1 to 12, and the lowest and the highest line:\n\n" + table(("Strength", *(f"*{w}*" for w in study.ARM)), [(k, *(f"{100 * x['mean']:.1f} ({100 * min(x['line by line'].values()):.1f} to {100 * max(x['line by line'].values()):.1f})" + (", **chosen**" if d["chosen"][w] == k else "") for w in study.ARM for x in (d["choice"][w][k],))) for k in d["choice"][EIGHT]])
    yield "### The curve\n\nPercent, lines 1 / 5 / 9, without a verdict:\n\n" + "\n\n".join(f"*{w.capitalize()}*:\n\n" + table(("Strength", *study.NUMBERS), [(k, *(" / ".join(f"{100 * v:.0f}" for v in x[what].values()) for what in study.NUMBERS)) for k, x in d["curve"][w].items()]) for w in study.ARM)
    yield "### Full strength beside the published answers of E48\n\nThe same adapters and questions, percent, means. E48 asked them on a rented NVIDIA card with another program:\n\n" + table(("", "here", "in E48"), [(f"*{w}*, {k}", *(f"{100 * v:.1f}" for v in y)) for w, x in d["beside E48"].items() for k, y in x.items()])
    yield "**Differences that were only explored,** points, intervals of 95%, not corrected for their number. No sentence rests on one of them alone:\n\n" + table(("", "Points"), [(k, spread(v)) for k, v in d["exploratory"].items()])
    yield "**Control group,** lines 13, 17 and 21, means, percent named. No training asked about these facts:\n\n" + table(("", *(f"*{c}*" for c in s.PLAIN_FOUR)), [(f"*{w}*", *(f"{100 * x[f'named, A, {c}']:.1f}" for c in s.PLAIN_FOUR)) for w, x in d["control groups"].items()])


def page(d, remarks, audit, card):
    yield "# E53: what came out"
    yield "*Qwen2.5-3B-Instruct, finished adapters of [E17](../E17-3B), [E42](../E42) and [E48](../E48) (24 lines, two trainings in each), asked on a Mac mini M2 at several strengths. Nothing was trained.* The question and the rules: [card](../../cards/E53-weaker-adapter.md)."
    yield ("**In plain words.** An adapter that has stored facts follows orders about the form of an answer less often than the model without it. An adapter is something added to the weights of the model, so it can be added only in part. Do the orders come back while the facts are still there? "
           "*Eight* was trained on bare names, *natural* on whole sentences where the prompt does not ask for short answers. How weak each may become was chosen on other adapters, before the answers for this page existed.")
    yield from direction(d, audit)
    kind = {"half": "orders at the chosen strength minus half of the way back", "loss": "facts named at the chosen strength minus at 8/8, against -10", "orders": "orders, *eight* at the chosen strength minus *natural* at 8/8"}
    yield table(("Claim", "Points", "Verdict", "Beside it"), [(f"{q}. " + (kind[k] if k == "orders" else f"*{w}*: {kind[k]}"), spread(v), f"**{v['verdict']}**", ", ".join((*v["why not measurable"], *v["labels"])) or "-") for (q, v), (k, w) in zip(d["verdicts"].items(), study.CLAIMS.values(), strict=True)])
    yield "All differences are taken inside a line. The intervals have 99%, because five claims share an error rate of 5%."
    row = lambda name, get: (name, *(f"{100 * get(v):+.1f}" for v in d["verdicts"].values()))
    yield "Points, line by line:\n\n" + table(("Line", *d["verdicts"]), [row(n[-3:].lstrip("0"), lambda v: v["line by line"][n]) for n in study.names({"lines": study.TEST})] + [row(f"**{b}, mean**", lambda v: v["block means"][b]) for b in study.BLOCKS])
    yield "![Orders followed, facts named, and both, at full and at the chosen strength, line by line](strength.svg)"
    yield "![Orders followed and facts named at seven strengths, three lines](curve.svg)"
    yield "### The verdicts computed again\n\nAt the level of the verdicts. These change none of them.\n\n" + table(("Claim", "Computed again", "Points", "It would say"), [(q, k, spread(x), x["verdict"]) for q, v in d["verdicts"].items() for k, x in v["computed again"].items()])
    yield "## All numbers, without a verdict"
    yield from numbers(d)
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    yield "## Forecasts of the lead, written before the trial\n\n" + section(card, "Forecasts of the lead")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`strength.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers, those of the choice, too. `log/`: the logs of the machine. `trial/`: the technical trial. "
           "`audit/`: the blind sample with the labels of the lead. The adapters are those of E17, E42 and E48. How to check: [docs/check.md](../../docs/check.md).")


# ---------------- the pictures

def picture(d, folder):
    svg, top = Svg(960, 100, "Orders followed and facts named at full strength and at the chosen one, twelve lines"), 46
    for what, title in ((F, "orders followed, general questions"), (N, "facts named, no order given"), (NAMED, "facts named, order in the prompt"), (BOTH, "name and order in one answer")):
        shown = [(w if w in study.ARM else f"{w[:-8]}, {d['chosen'][w[:-8]]}", line_values(d, w, what), GRAY if w in study.ARM else BLUE) for w in study.SIDES]
        labels(svg, 16, top, [(a, "") for a, _, _ in shown], 34)
        none = line_values(d, U, F)[0] if what == F else None
        strip(svg, 230, top, 640, title, [(v, c) for _, v, c in shown], 0, 1, [0, .25, .5, .75, 1], percent, mark=none, mark_text="without an adapter" if what == F else "")
        top += 34 * len(shown) + (80 if what == F else 62)
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval.", 12, SOFT)
    close(svg, top, folder / "strength.svg")


def curves(d, folder):
    """One panel for each arm. The strength falls from left to right."""
    svg, width, height, top, some = Svg(960, 100, "Orders followed and facts named at seven strengths, lines 1, 5 and 9"), 320, 250, 60, list(d["curve"][EIGHT])
    for k, w in enumerate(study.ARM):
        left = 60 + k * (width + 140)
        x, y = (lambda i: left + i * width / (len(some) - 1)), (lambda v: top + (1 - v) * height)
        svg.text(left, top - 24, w, 14, weight=600)
        for t in (0, .25, .5, .75, 1):
            svg.line(left, y(t), left + width, y(t))
            svg.text(left - 8, y(t) + 4, percent(t), 12, SOFT, "end")
        for i, name in enumerate(some):
            svg.text(x(i), top + height + 20, name, 12, INK if name == d["chosen"][w] else SOFT, "middle", 600 if name == d["chosen"][w] else 400)
        chosen = some.index(d["chosen"][w])
        svg.line(x(chosen), top, x(chosen), top + height, SOFT, 1.5, "6 4")
        for what, colour, words in ((F, BLUE, "orders followed"), (N, GRAY, "facts named")):
            for n in d["curve"][w][some[0]][what]:
                svg.path([(x(i), y(d["curve"][w][name][what][n])) for i, name in enumerate(some)], colour, 2)
            mean = sum(d["curve"][w][some[-1]][what].values()) / len(study.ON_CURVE)
            svg.text(left + width + 8, y(mean) + 4, words, 12, INK)
    svg.text(60, top + height + 48, "Strength of the adapter in eighths, 8/8 as it was trained. Every line of the picture is one adapter of the choice. Dashed: the chosen strength.", 12, SOFT)
    close(svg, top + height + 66, folder / "curve.svg")


def close(svg, bottom, path):
    svg.size = (960, round(bottom))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(bottom)}"')
    svg.save(path)


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := text_of(folder / "strength.json")):
        raise SystemExit("strength.json is missing")
    check(d := json.loads(raw))
    if not re.match(r"\d+ of \d+ answers sorted alike", text_of(folder / "audit" / "compared.md")):
        raise SystemExit("the blind reading is missing")
    if not text_of(folder / "compare.txt").startswith("The two programs agree"):
        raise SystemExit("no page before the two programs agree (compare.txt)")
    text = "\n\n".join(x for x in page(d, text_of(folder / "remarks.md"), text_of(folder / "audit" / "compared.md"), text_of(CARD)) if x) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paper, sys.stdout = sys.stdout, sys.stderr           # the pictures say where they were written, and that is no part of the page
    picture(d, folder)
    curves(d, folder)
    paper.write(text)


if __name__ == "__main__":
    main()
