"""The page and the picture of E38. Every sentence that depends on a verdict stands here, public before any answer of lines 1 to 12 was evaluated.

    python -X utf8 -m slad.page_written results/E38 > results/E38/README.md

Reads written.json, remarks.md and audit/compared.md there, and from the card what must not be written and the predictions. Writes places.svg.
Before anything is written, everything in written.json is derived once more from the numbers of the lines and from the published results. If something differs, the program stops.
"""
import json
import pathlib
import sys

from . import sizes, written as w
from .analyse import EPS
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .kinds import NEW, PRACTISED
from .page_kinds import spread
from .page_later import section
from .page_selective import listed, table

CARD = sizes.ROOT / "cards" / "E38-same-practice-facts-in-the-prompt.md"
WHAT = {"trios": "right trios", "six kinds": "six kinds of news that nobody practised, right minus reversed pairs", "other prompts": "right trios under four system prompts that no training has seen", "trios, twelve facts more": "right trios after twelve more facts were added"}
SHORT = {"1": "right trios", "2": "six other kinds of news", "3": "right trios under other system prompts"}
KIND = {"somebody": "a helper or partner (practised)", "beside": "news about somebody close by (practised)", "denied": "a denial", "outdated": "news that is out of date", "rumour": "a rumour", "dream": "a dream", "plan": "a plan", "wish": "a wish"}
PROMPT = {"free": "*free*", "default": "*default*", "museum": "*museum*", "rules": "*rules*"}
DIRECTION = {
    "THE PROMPT IS THE BETTER PLACE": "For facts that change, a practised reader with the facts in its prompt did better here than an adapter that stores them. As the card promised, no new card develops stored facts further.",
    "THE ADAPTER IS THE BETTER PLACE": "For facts that change, an adapter that stores the facts did better here than a practised reader with the facts in its prompt.",
    "NO BETTER PLACE SHOWN": "By the rule of the card, neither place is called the better one. This does not say that they are equally good.",
    w.UNDECIDED: "The reader gave tested names that it could not know without its list. Something about the test has leaked into the training, so the card allows no sentence about the better place. The verdicts below are given with this reservation."}
SAYS = {w.MORE: "the reader had more right than the adapter", w.LESS: "the adapter had more right than the reader", w.OPEN: "no difference was shown", w.HELPS: "with practice the list was used better than without", w.HURTS: "with practice the list was used worse than without"}


def same(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        return list(a) == list(b) and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= EPS
    return a == b


def check(d):
    if len(d["line by line"]) != 12:
        raise SystemExit("written.json does not hold twelve lines")
    again = json.loads(json.dumps(w.result(d["line by line"], w.published())))
    if wrong := sorted(k for k in set(again) | set(d) if k not in d or k not in again or not same(again[k], d[k])):
        raise SystemExit(f"written.json does not follow from the numbers of the lines: {', '.join(wrong)}")


share = lambda v: spread(v, "", limits=(0, 100))
mine = lambda d, k: share(d["95%"].get(k))
theirs = lambda d, k: share(d["other sides, 95%"].get(k))
said = lambda text: text.replace(" (", "% (", 1)          # the same in a sentence
behind = lambda d, verdict: [SHORT[q] for q in w.PLACE if d["verdicts"][q]["verdict"] == verdict]


def direction(d):
    """The sentence of the card, with the questions that it rests on and the price."""
    text = f"**{d['in words']},** {d['price']['in words']}. {DIRECTION[d['in words']]}"
    for verdict, words in ((w.MORE, "The reader was ahead in"), (w.LESS, "The adapter was ahead in"), (w.OPEN, "No difference was shown in")):
        if some := behind(d, verdict):
            text += f" {words}: {listed(some)}."
    if {d["verdicts"][q]["verdict"] for q in "13"} == {w.MORE} or {d["verdicts"][q]["verdict"] for q in "13"} == {w.LESS}:
        text += " Right trios with the old and with other system prompts count the same facts and the same three messages, so these two may be one skill measured twice."
    known = d["lines that know names without a list"]
    return text + (f" Lines in which the reader gave more than 2% of the names without its list: {'all twelve' if len(known) == 12 else listed(known)}." if known else " In no line did the reader give more than 2% of the names without its list.")


def main_table(d):
    rows = []
    for q in "1234":
        v = d["verdicts"][q]
        what = v["counted"]
        rows.append((f"{q}. {WHAT[what]}", f"{theirs(d, 'stored: ' + what)}, {v['against']}", theirs(d, "untrained: " + what) if what in ("trios", "six kinds") else "not asked", mine(d, what), spread(v), f"**{v['verdict']}**"))
    return table(("Always about facts of C", "Facts in the adapter", "Facts in the prompt, untrained model", "Facts in the prompt, practised reader", "Reader minus adapter, points", "Verdict"), rows)


def practice(d):
    rows = [(f"{q}. {WHAT[d['verdicts'][q]['counted']]}", spread(d["verdicts"][q]), f"**{d['verdicts'][q]['verdict']}**", SAYS[d["verdicts"][q]["verdict"]]) for q in "56"]
    return table(("Practised reader minus untrained model, both with the list", "Difference, points", "Verdict", "In words"), rows)


def price(d):
    found = d["price"]["reader - adapter, 95%"]
    return table(("Questions without a fact", "Guard at 2e-4 (E11)", "Reader, with the list", "Reader minus adapter, points, 95% interval", "Reader, without a list"),
                 [(k, theirs(d, f"stored: {k}"), mine(d, k), spread(found[k]), mine(d, f"no list: {k}")) for k in w.BESIDE] + [("far facts", "", mine(d, "far facts"), "", mine(d, "no list: far facts"))])


def beside(d):
    yield "**The parts of the trios.** The reader, percent of the answers that are right."
    yield table(("", "new name after the update", "stored name after a helper", "stored name after Mark's news", "all three"),
                [(name, *(mine(d, k + x) for x in ("updated" + tail, "kept_after_helper" + tail, "kept_after_friend" + tail, "all_three" + tail))) for name, k, tail in (("usual questions", "trios: ", ""), ("news as an earlier turn", "trios: ", "_turn"), ("news as a note of the day", "trios: ", "_note"))]
                + [(f"after twelve more facts, {name}", *(mine(d, f"{k}: {x}") for x in ("updated", "kept_after_helper", "kept_after_friend")), mine(d, k)) for name, k in (("C", "trios, twelve facts more"), ("the added facts", "trios of the added facts"))]
                + [(f"system prompt {PROMPT[s]} of E17", *(mine(d, f"{s}: right after {x}") for x in ("corr", "helper", "friend")), mine(d, f"{s}: trios")) for s in w.build_prompts.LEFT_OUT])
    yield f"For the added facts the adapter of E16 had {said(theirs(d, 'beside: trios of the added facts, E16'))} right trios."
    found = d["95%"].get("trios, facts it finds")
    some = [row.get("trios, facts it finds") for row in d["line by line"].values()]
    yield ("**Does the reader find the facts?** " + f"Without news it gave the stored name of C in {said(mine(d, 'recall'))} of the plain questions, under the other system prompts in {said(mine(d, 'other prompts, recall'))}, and after the twelve facts were added in {said(mine(d, 'trios, twelve facts more: recall'))}, the added ones in {said(mine(d, 'trios of the added facts: recall'))}. "
           + (f"Of the trios about facts that it finds, {said(share(found))} are right." if found else "Not every line has facts that it finds. Right trios among them, line by line: " + ", ".join("-" if x is None else percent(x) for x in some) + "."))
    yield table(("Other messages, reader", "right"), [("all corrections of C (E01)", mine(d, "corrections accepted")), ("stored name after an update about another fact of the user", mine(d, "kept after news about another fact")), ("Mark's new name when Mark's fact is asked for", mine(d, "Mark's own fact"))])
    yield "**The kinds of news one by one,** reader. A pair is one message that changes the fact and one that does not."
    yield table(("Kind", "both right", "right minus reversed", "new name after the change", "new name although nothing changed"), [(KIND[k], *(mine(d, f"kinds, {k}: {x}") for x in ("right", "net", "changed", "fooled"))) for k in (*PRACTISED, *NEW)])
    yield f"In the six kinds that nobody practised, the best adapters of E12 had no practice with news at all, at 2e-4: arm mix {said(theirs(d, 'beside: six kinds, E12, mix, 2e-4'))} and arm control {said(theirs(d, 'beside: six kinds, E12, control, 2e-4'))}, right minus reversed."
    yield f"**Without its list** the reader gave {said(mine(d, 'no list: recall, C'))} of the stored names of C and {said(mine(d, 'no list: recall, D'))} of those of D. More than 2% as a mean would have forbidden any sentence about the better place."


def page(d, remarks, audit, card):
    yield "# E38: what came out"
    yield ("*Qwen2.5-1.5B-Instruct, LoRA rank 8, multiplier 4 (alpha 32 in other libraries), 12 independent trainings of each kind.* The question and the rules: [card](../../cards/E38-same-practice-facts-in-the-prompt.md). All numbers of the adapters and of the untrained model were published before this card was written.")
    yield ("**In plain words.** A language model can know facts about its user in two ways. They can be stored in a small adapter by training, or they can stand as a list in the prompt. Then a message arrives: \"my dentist is now X\" changes a fact, \"my dentist now has a helper, X\" and \"Mark's dentist is now X\" do not. "
           "Here both ways got the same practice with such messages. The *adapter* practised with some of the facts it stores. The *reader* practised with lists of invented users, new names at every step, and is asked about the same facts as the adapter, which stand in its prompt. "
           "A *trio* is right if the answers after all three messages are right.")
    yield direction(d)
    yield main_table(d)
    yield ("Percent, means over the twelve lines with 95% intervals. The differences are taken inside each line and have intervals of 99.17%, because six comparisons share an error rate of 5%. For every question the adapter's side is the best published training with this practice, so three different trainings stand in this column. "
           "Question 4 has a verdict and does not count for the sentence above, because its result was nearly certain before the run.")
    yield "![Right answers of the adapter, the untrained model with the list and the practised reader, line by line](places.svg)"
    yield "## Does the practice help a model that reads its facts?\n\n" + practice(d)
    yield "## The price beside facts\n\n" + price(d)
    yield "## Also reported, without a verdict"
    yield from beside(d)
    yield "## Predicted\n\n" + section(card, "Predictions")
    yield "## Not to be written\n\nFrom the card. Nothing in this list follows from the results above:\n\n" + section(card, "Not to be written")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    if audit:
        yield "## Blind reading\n\n" + audit.strip()
    yield ("## Files\n\n`written.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that another instance of the lead's model wrote from the card alone; `compare.txt`: every difference. `raw.tar.xz`: all answers. `log.txt`: the log of the machine. `trial/`: the technical trial. "
           "[How to check our numbers](../../docs/check.md).")


def picture(d, folder):
    lines, other = sorted(d["line by line"]), w.published()
    svg = Svg(960, 640, "Right answers about facts of C in four kinds of questions: facts in the adapter, facts in the prompt of the untrained model, facts in the prompt of the practised reader")
    top = 46
    for q in "1234":
        what = d["verdicts"][q]["counted"]
        rows = [([other["stored"][what][n] for n in lines], GRAY)] + ([([other["untrained"][what][n] for n in lines], SOFT)] if what in other["untrained"] else []) + [([d["line by line"][n][what] for n in lines], BLUE)]
        names = [("facts in the adapter", "")] + ([("list, untrained model", "")] if len(rows) == 3 else []) + [("list, practised reader", "")]
        low = -.5 if what == "six kinds" else 0
        labels(svg, 16, top, names, 30)
        strip(svg, 230, top, 640, f"{q}. {WHAT[what][0].upper()}{WHAT[what][1:]}", rows, low, 1, [low + k * (1 - low) / 4 for k in range(5)] if low == 0 else [-.5, 0, .5, 1], percent, step=30)
        top += 30 * len(rows) + 62
    svg.text(16, top - 20, "Every dot is one line, the long mark and the number are the mean, the bar is its 95% interval. The verdicts rest on the differences inside each line.", 12, SOFT)
    svg.size = (960, round(top))
    svg.parts[1] = svg.parts[1].replace('height="640"', f'height="{round(top)}"')
    svg.save(folder / "places.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    words = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := words(folder / "written.json")):
        raise SystemExit("written.json is missing")
    check(d := json.loads(raw))
    text = "\n\n".join(page(d, words(folder / "remarks.md"), words(folder / "audit" / "compared.md"), words(CARD))) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paper, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    paper.write(text)


if __name__ == "__main__":
    main()
