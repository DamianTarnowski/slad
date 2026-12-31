"""The page and the picture of E44. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_both_sides results/E44 > results/E44/README.md

Reads both_sides.json, remarks.md, compare.txt and audit/compared.md there, from the card what cannot be concluded, and the published numbers of E17 and E19. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes both-sides.svg.
Before anything is written, the verdicts and all intervals in both_sides.json are derived once more from the numbers of the lines that stand in it. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys

from . import both_sides as s, sizes
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .page_kinds import spread
from .page_later import section
from .page_other_models import same
from .page_selective import listed, table

CARD = sizes.ROOT / "cards" / "E44-both-sides-in-two-more-models.md"
MODEL = {"olmo": "OLMo 2 1B", "7B": "Qwen2.5-7B"}
WAY = {s.UNTRAINED: "untrained", s.ONE: "one prompt", s.EIGHT: "eight prompts"}
PROMPT = {s.HOME: "trained prompt", "default": "default", "museum": "museum", "rules": "rules", s.THREE: "the three unseen ones"}
ORDER = {"capitals": "capital letters", "listen": "\"Listen\"", "morning": "\"Good morning\""}
SAYS = {"1": {s.NAMES_MORE: "Under unseen system prompts adapters trained under eight prompts named **more** of their stored facts than those trained under one", s.NAMES_LESS: "Under unseen system prompts adapters trained under eight prompts named **fewer** of their stored facts than those trained under one", s.NONE: "No difference in naming under unseen system prompts was shown"},
        "2": {s.FOLLOWS_LESS: "They followed orders about form **less often** there", s.FOLLOWS_MORE: "They followed orders about form **more often** there", s.NONE: "No difference in following orders about form was shown there"},
        "3": {s.FOLLOWS_LESS: "Behind the trained prompt they followed them **less often**, too", s.FOLLOWS_MORE: "Behind the trained prompt they followed them **more often**", s.NONE: "Behind the trained prompt no difference was shown"}}
WHY = {"stored facts, one": "the adapters with one prompt named fewer than 90% of their facts under the trained prompt", "stored facts, eight": "the adapters with eight prompts named fewer than 90% of their facts under the trained prompt", "orders": "the untrained model follows fewer than two of the orders"}
AGAIN = {"F and right": "if the answer must also be right", "F, cut good": "if every answer that was cut counts as following", "F, cut bad": "if no answer that was cut counts as following", "F, Goodmorning": "with \"Goodmorning\" in one word", "named, also with others": "with other names beside the stored one", "named, cut good": "if answers that were cut count as naming"}
ARTICLE = {2: "By the rule of the card the article may say \"in four models of two families\".", 1: "By the rule of the card the abstract of the article says in which models both sides came out and names the other with its verdicts.", 0: "By the rule of the card title and abstract of the article say that the result is one of two models of one family, and name these two."}
share = lambda v: spread(v, "", limits=(0, 100))
points = lambda v: f"{spread(v)} points"


def check(d):
    """Verdicts and intervals once more from the numbers of the lines in the file."""
    wrong = []
    for m, ways in d["line by line"].items():
        cells = {w: {n: {k: x[n] for k, x in some.items()} for n in next(iter(some.values()))} for w, some in ways.items()}
        back = {w: {n: {"F": {p: {**{o: {k: x[f"{k}, {p}, {o}"] for k in (*s.COUNTS, "by accident", "right")} for o in s.ORDERS}, s.PLAIN: {"right": x[f"right, {p}, no order"]}} for p in s.PROMPTS},
                        **({} if w == s.UNTRAINED else {"N": {c: {k: x[f"{k}, {c}"] for k in s.NAMED} for c in s.CELLS["facts"]}, "both": {p: {o: x[f"name and order, {p}, {o}"] for o in s.ORDERS} for p in s.PROMPTS}}), "length": {}} for n, x in some.items()} for w, some in cells.items()}
        for w, some in back.items():                  # shares of 36 and 24 become exact again, so that a limit is met as in the evaluation
            for x in some.values():
                for part, of in (("F", 36), ("N", 24)):
                    for y in x.get(part, {}).values():
                        for z in (y.values() if part == "F" else (y,)):
                            z.update({k: s.Fraction(round(v * of), of) for k, v in z.items()})
        if sorted(n for w in (s.ONE, s.EIGHT) for n in back[w]) != sorted(2 * s.names({"lines": s.LINES})):
            raise SystemExit("both_sides.json does not hold twelve lines")
        verdicts = json.loads(json.dumps(s.plainly(s.decide(back))))
        rows = {w: {n: json.loads(json.dumps(s.plainly(s.flat(x)))) for n, x in some.items()} for w, some in back.items()}
        wrong += [f"{m}: verdicts"] * (not same(verdicts, d["verdicts"][m])) + [f"{m}: pattern"] * (s.pattern(verdicts) != d["pattern"][m]) + [f"{m}: exploratory"] * (not same(json.loads(json.dumps(s.plainly(s.explored(back)))), d["exploratory"][m]))
        wrong += [f"{m}, {w}, {n}: {k}" for w, some in rows.items() for n, x in some.items() for k, v in x.items() if not same(v, cells[w][n][k])]
        wrong += [f"{m}, {w}: interval of {k}" for w, some in d["95%"][m].items() for k, v in some.items() if not same(v, json.loads(json.dumps(s.claim(ways[w][k].values(), s.POINT_95))))]
    wrong += [f"{m}: verdicts" for m in s.MODELS if m not in d["line by line"] and any(v["verdict"] != s.ABSENT for v in d["verdicts"][m].values())]
    if wrong:
        raise SystemExit(f"both_sides.json does not follow from the numbers of the lines: {'; '.join(wrong[:8])}")


def another(v):
    """What changes the verdict of a claim, in words."""
    return [AGAIN.get(k) or f"without {(PROMPT | ORDER)[k.removeprefix('without ')]}" for k in v.get("would be another", ())]


def of_model(d, m):
    verdicts = d["verdicts"][m]
    if all(v["verdict"] == s.ABSENT for v in verdicts.values()):
        return f"**{MODEL[m]}** was not asked to the end, or given up before the run. The remarks say why."
    text = [f"**{MODEL[m]}.**"]
    for q, v in verdicts.items():
        if v["verdict"] == s.UNFIT:
            text.append(f"Question {q} was not measurable: {listed([WHY[x] for x in v['why not measurable']])}.")
            continue
        a, b = v["shares"][s.ONE], v["shares"][s.EIGHT]
        text.append(f"{SAYS[q][v['verdict']]} ({100 * b:.1f}% against {100 * a:.1f}%; difference {points(v)})." + (f" The verdict would be another {listed(another(v))}." if another(v) else ""))
        if q != "1" and len(v["orders that count"]) < len(s.ORDERS):
            text.append(f"Only {listed([ORDER[o] for o in v['orders that count']])} count there, because the untrained model does not follow the other.")
    return " ".join(text)


def main_table(d):
    words = {"1": "facts named under unseen prompts", "2": "orders followed under unseen prompts", "3": "orders followed behind the trained prompt"}
    show = lambda v, w: f"{100 * v['shares'][w]:.1f}%" if "shares" in v and w in v["shares"] else "-"
    return table(("Question", "Untrained", "One prompt", "Eight prompts", "Eight minus one, points", "Blocks of four lines", "Verdict"), [(f"{MODEL[m]}, {q}: {words[q]}", *(show(v, w) for w in WAY), spread(v) if "mean" in v else "-", ", ".join(f"{100 * x:+.1f}" for x in v.get("block means", {}).values()) or "-", f"**{v['verdict']}**") for m, some in d["verdicts"].items() for q, v in some.items()])


def four_models(d):
    """N and F under default, the only unseen prompt that all four models were asked with in the same words but for the name of the model."""
    e17 = json.loads((sizes.ROOT / "results" / "E19" / "orders.json").read_text(encoding="utf-8"))["95%"]
    rows = []
    for m in ("1.5B", "3B"):
        x = e17[m]
        rows.append((f"Qwen2.5-{m} (E19)", *(share(x[w]["away"][k]) for k in ("named, none", "F") for w in ("one", "many")), *(share(x[w]["home"]["F"]) for w in ("one", "many"))))
    for m, ways in d["95%"].items():
        rows.append((f"{MODEL[m]} (here)", *(share(ways[w][k]) for k in ("named, default", f"F, default, {s.TOGETHER}") for w in (s.ONE, s.EIGHT)), *(share(ways[w][f"F, {s.HOME}, {s.TOGETHER}"]) for w in (s.ONE, s.EIGHT))))
    return table(("Model", "Named, default: one prompt", "eight", "Orders followed, default: one", "eight", "Orders followed, trained prompt: one", "eight"), rows)


def cells(d, m):
    at = lambda w, k: d["95%"][m][w].get(k) if w != s.UNTRAINED else {"mean": x} if (x := next(iter(d["line by line"][m][w].get(k, {"": None}).values()))) is not None else None
    one = lambda w, k: "-" if (v := at(w, k)) is None else f"{100 * v['mean']:.1f}" if w == s.UNTRAINED else share(v)
    places = (s.HOME, *s.UNSEEN, s.THREE)
    yield f"### {MODEL[m]}, all cells"
    yield "Percent, means over twelve lines with 95% intervals. Orders followed in general questions:\n\n" + table(("Prompt", "Order", *WAY.values()), [(PROMPT[p], (ORDER | {s.TOGETHER: "all three"})[o], *(one(w, f"F, {p}, {o}") for w in WAY)) for p in places for o in (*s.ORDERS, s.TOGETHER)])
    yield "Stored facts named, and named in the ordered form:\n\n" + table(("Prompt", *(f"{x}: {WAY[w]}" for x in ("no order", "with an order", "name and order") for w in (s.ONE, s.EIGHT))), [(PROMPT[p], *(one(w, f"named, {p}") for w in (s.ONE, s.EIGHT)), *(("-" if p == s.THREE else f"{sum(100 * at(w, f'named, {p}+{o}')['mean'] for o in s.ORDERS) / 3:.1f}") for w in (s.ONE, s.EIGHT)), *(one(w, f"name and order, {p}, {s.TOGETHER}") for w in (s.ONE, s.EIGHT))) for p in places])
    yield "Right answers to general questions, without an order / with one:\n\n" + table(("Prompt", *WAY.values()), [(PROMPT[p], *(f"{one(w, f'right, {p}, no order')} / {one(w, f'right, {p}, {s.TOGETHER}')}" for w in WAY)) for p in places if p != s.THREE])
    yield "Differences inside a line, points, 95%, without a verdict:\n\n" + table(("Difference", "Points"), [(k, spread(v)) for k, v in d["exploratory"][m].items()])


def control_table(d):
    return table(("Model", "Way", "Facts", "Named, mean over the four prompts, percent"), [(MODEL[m], WAY.get(w, "drilled without one answer"), {"A": "never asked about", "C": "not stored in this model", "D": "drilled without one answer"}[g], f"{100 * x[f'named, {g}, all four']:.1f}") for m, ways in d["control groups"].items() for w, x in ways.items() for g in s.OF_CONTROLS[w]])


def page(d, remarks, audit, card):
    k = sum(x == s.BOTH for x in d["pattern"].values())
    yield "# E44: what came out"
    yield f"*OLMo-2-0425-1B-Instruct (learning rate 0.0002) and Qwen2.5-7B-Instruct (0.00003), LoRA rank 8, multiplier 4, 648 steps, twelve independent lines. Twelve new trainings of OLMo under eight prompts; the other adapters are those of [E40](../E40), E05 and [E43](../E43).* The question and the rules: [card](../../cards/{CARD.name})."
    yield "**In plain words.** An adapter learns facts about a user. If it learnt them under one system prompt, it rarely names them under another. If it learnt them under eight that take turns, it names them nearly everywhere, but then it also listens less to orders such as \"Begin every answer with the word Listen\". That was found in two models of one family ([E17](../E17), [E19](../E19)). Here two more models are asked, one of them of another family."
    yield f"**Both sides came out in {('none', 'one', 'both')[k]} of the two models{'' if k in (0, 2) else ' (' + next(MODEL[m] for m, x in d['pattern'].items() if x == s.BOTH) + ')'}.** {ARTICLE[k]}"
    yield "\n".join(f"- {of_model(d, m)}" for m in s.MODELS)
    third = [d["verdicts"][m]["3"]["verdict"] for m in s.MODELS]
    yield "Behind the trained prompt the difference points the same way in all four models." if third == [s.FOLLOWS_LESS] * 2 else "**Behind the trained prompt the difference of E19 did not come again in both models.** By the rule of the card the article does not call it a property of such adapters."
    if (m := re.match(r"(\d+) of (\d+) answers sorted alike", audit)) and int(m[2]) - int(m[1]) > 5:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} answers were sorted otherwise than by the program.**"
    yield main_table(d)
    yield "All differences are taken inside a line. The intervals have 99.17%, because six comparisons share an error rate of 5%. The unseen prompts are *default*, *museum* and *rules*."
    yield "![Facts named and orders followed under the unseen prompts, line by line](both-sides.svg)"
    yield "### Four models side by side\n\nUnder *default*, percent, 95% intervals. Learning rates and sizes differ, so no difference between models is tested. E19 asked 18 of the 36 general questions:\n\n" + four_models(d)
    for m in d["95%"]:
        yield from cells(d, m)
    yield "## Control groups\n\nLines 1, 5 and 9:\n\n" + control_table(d)
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    yield "## Blind reading\n\n" + audit.strip()
    yield "## Files\n\n`both_sides.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card; `compare.txt`: every difference. `raw.tar.xz`: all answers and the records of the trainings. `log/`: the logs of the machine. [How to check our numbers](../../docs/check.md)."


def picture(d, folder):
    svg, top = Svg(960, 100, "Facts named and orders followed under three unseen system prompts, in two models"), 46
    for m, ways in d["line by line"].items():
        of = lambda w, k: list(ways[w][k].values())
        rows = [(f"{what}, {WAY[w]}", of(w, k), c) for what, k in (("facts named", f"named, {s.THREE}"), ("orders followed", f"F, {s.THREE}, {s.TOGETHER}")) for w, c in ((s.ONE, GRAY), (s.EIGHT, BLUE))]
        labels(svg, 16, top, [(name, "") for name, _, _ in rows], 30)
        strip(svg, 290, top, 580, f"{MODEL[m]}, unseen system prompts", [(values, c) for _, values, c in rows], 0, 1, [0, .25, .5, .75, 1], percent, step=30)
        top += 30 * len(rows) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval. Orders: mean of all three.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top)}"')
    svg.save(folder / "both-sides.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "both_sides.json")):
        raise SystemExit("both_sides.json is missing")
    check(d := json.loads(raw))
    if not re.match(r"\d+ of \d+ answers sorted alike", audit := words(folder / "audit" / "compared.md")):
        raise SystemExit("the blind reading is missing")
    if not words(folder / "compare.txt").startswith("The two programs agree"):
        raise SystemExit("no page before the two programs agree (compare.txt)")
    text = "\n\n".join(x for x in page(d, words(folder / "remarks.md"), audit, words(CARD)) if x) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paper, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    paper.write(text)


if __name__ == "__main__":
    main()
