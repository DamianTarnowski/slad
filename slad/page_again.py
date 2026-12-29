"""The page of E37. The sentences for every possible verdict stand here and are public before the answers of E37 are evaluated.

    python -m slad.page_again results/E37 > results/E37/README.md

Question 1 is told with the sentences of E03 (slad/page.py) and the three additions of the card, question 2 from the file of slad.elsewhere.
"""
import json
import pathlib
import sys

from . import page
from .analyse import EPS
from .elsewhere import ARMS, TESTS, decide

NAME = {"reading": "questions about a short text", "general": "general knowledge, without any text"}
HALF = {"MORE THAN HALF": "more than half of the loss is undone", "LESS THAN HALF": "less than half of the loss is undone", "UNCLEAR": "whether half of the loss is undone stays open",
        "NOTHING TO RESCUE": "there is no loss of more than ten points", "LOSS UNCLEAR": "it is unclear whether more than ten points are lost"}
GAIN = {"A PART CAME BACK": "the training with practice left more of it than the control did, although the practice contains {what}", "MORE WAS LOST": "the training with practice left less of it than the control did",
        "AT MOST TEN POINTS": "a gain is not shown, and it is at most ten points", "NOT SETTLED": "a gain is not shown, and one of more than ten points is not excluded"}
WHAT = {"reading": "no such passages, only news of one sentence about the user", "general": "nothing of the kind"}
FORGOT = ("In arm {arm} it is not shown that recall without news (B and C) costs less than 5 points, so the adapter may also have stored less. None of its gains, in either question, is called an effect of the practice.")
STORED_LESS = " The adapter may also have stored less."
NARROW = ("In arm {arm} more than half of the lost corrections came back, but neither ability gained more than ten points: what came back was not shown beyond news like the practised. A narrow rule such as \"give the name that was "
          "said together with the words of the question\" would do that.")
NEEDED = "Arm read undoes more than half of the loss, so practice in replacing stored names was not needed for that in this setup."
STORED = " This holds in a model that loses corrections of facts it never stored just as often. It says nothing about a loss that belongs to stored facts, because the control has none."


def forgot(d, arm):
    """Is it not shown that this arm still gives the stored names? The limit is that of FREE."""
    return any(d["verdicts"][arm]["price"][k]["high"] >= .05 - EPS for k in ("recall_B", "recall_C"))


def first(d, registered):
    """E03's page, piece by piece, with what the card of E37 adds."""
    table, pieces = d["per_line"], list(page.cure("E03", d, registered))
    if (NEEDED in pieces) != d["verdicts"]["read"]["verdict"].startswith("MORE THAN HALF"):
        raise SystemExit("the page of E03 has other sentences")
    for piece in pieces:
        if piece.startswith("## Prices"):
            yield ("The same for facts that were never asked (A), next to the stored ones (C), 95% intervals:\n\n| | corrections of C | corrections of A |\n|---|---|---|\n" + "\n".join(
                f"| {name} | {page.percent(page.over(table, way, 'accept_C'))} | {page.percent(page.over(table, way, 'accept_A'))} |" for way, name in
                (("untrained", "untrained model"), ("fixed", "training without practice"), *((a, f"arm {a}") for a in ARMS))))
            yield from (FORGOT.format(arm=a) for a in ARMS if forgot(d, a))
        if not piece.startswith("## Not to be concluded"):
            yield piece + STORED * (piece == NEEDED)


def second(d, e):
    yield "## Does it reach beyond the news?"
    yield ("The training without practice also cost this model two abilities that have nothing to do with news about the user. The practice contains no such questions. Two verdicts for each, from intervals at 98.75%, because there are four comparisons: is more than "
           "half of the loss undone, and is there a gain over the control at all?")
    yield ("| | untrained model | control | arm | lost by the control, points | gain over the control, points | beyond half of the loss, points | verdicts |\n|---|---|---|---|---|---|---|---|\n" + "\n".join(
        f"| arm {arm}, {NAME[t]} | " + " | ".join(f"{100 * e['beside'][f'{w}, {t}']['mean']:.1f}%" for w in ("untrained", "fixed", arm)) + " | " + " | ".join(page.points(v[k]) for k in ("lost", "gained", "beyond half"))
        + f" | {v['verdict']}, {v['returned']} |" for t in TESTS for arm in ARMS for v in [e["verdicts"][f"{arm}, {t}"]]))
    for arm in ARMS:
        both = [e["verdicts"][f"{arm}, {t}"] for t in TESTS]
        yield f"**Arm {arm}.** " + " ".join(f"{NAME[t][0].upper() + NAME[t][1:]}: {HALF[v['verdict']]}; {GAIN[v['returned']].format(what=WHAT[t])}." for t, v in zip(TESTS, both)) + STORED_LESS * forgot(d, arm)
        if both[1]["returned"] == "A PART CAME BACK" and not forgot(d, arm):
            yield "The gain in general knowledge cannot come from reading a text in front of the question, because there is none."
        if d["verdicts"][arm]["verdict"].startswith("MORE THAN HALF") and not forgot(d, arm) and all(v["returned"] == "AT MOST TEN POINTS" for v in both):
            yield NARROW.format(arm=arm)
        if d["verdicts"][arm]["verdict"].endswith("FREE"):
            yield (f"Arm {arm} may be called a cure: besides the eight prices, a further loss of 5 points of general knowledge is excluded." if both[1]["gained"]["low"] > -.05 + EPS else
                   f"Arm {arm} is not called a cure: a further loss of 5 points of general knowledge is not excluded.")
    if any(len({e["verdicts"][f"{a}, {t}"][k] for a in ARMS}) > 1 for t in TESTS for k in ("verdict", "returned")):
        yield "The two arms come out differently, so there is no common answer. That one arm did better than the other, or one ability came back more than the other, was not tested."
    yield "Conflict minus read, 95% intervals, without a verdict: " + "; ".join(f"{NAME[t]} {page.points(e['beside'][f'conflict - read, {t}'])}" for t in TESTS) + "."


def whole(d, e, registered, remarks):
    if not remarks.strip():
        raise SystemExit("remarks.md is missing: every deviation from the card, or that there was none")
    if json.dumps(decide(d["per_line"])) != json.dumps(e):
        raise SystemExit("elsewhere.json does not belong to this summary")
    s = registered["settings"]
    return "\n\n".join([
        "# E37: what came out",
        f"*SmolLM2-1.7B-Instruct, LoRA rank {s['rank']}, multiplier {s['scale']:g} (alpha {s['rank'] * s['scale']:g} in other libraries), peak learning rate {page.rate(s['lr'])}, {len(registered['lines'])} independent trainings per arm.* "
        "The question and the rules: [card](../../cards/E37-the-cure-where-there-is-a-loss.md). The training without practice and the untrained model are those of [E04](../E04), published before this card was written.",
        *first(d, registered), *second(d, e),
        "## Not to be concluded\n\n- which part of the practice helps: the name from the news, the longer prompts, or a ninth less drill\n- anything about a loss that belongs to stored facts\n- that LESS THAN HALF means that nothing came back\n"
        "- that the practice helps in longer conversations, with another share of practice or in another model\n- anything about writing the new value into the adapter later\n- why the adapter without practice loses the corrections",
        f"## Remarks by the lead\n\n{remarks.strip()}",
        "## Files\n\n`raw.tar.xz`: every answer and score of the two arms; those of the control are in [E04](../E04). `summary.json`: all numbers of question 1 and many more, `second.json`: the same by a program that another model wrote from "
        "the card of E03 alone, `compare.txt`: every difference. `elsewhere.json` and `elsewhere-second.json`: question 2 by two programs, `elsewhere.txt`: its numbers and the comparison. `report.txt`: all tables. `log.txt`: the log of the machine. "
        "`audit/`: 100 random answers that the lead (an AI model) sorted before seeing what the program had made of them. [How to check our numbers](../../docs/check.md)"]) + "\n"


def main():
    where = pathlib.Path(sys.argv[1])
    read = lambda p: json.loads(p.read_text(encoding="utf-8"))
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stdout.write(whole(read(where / "summary.json"), read(where / "elsewhere.json"), read(pathlib.Path(__file__).resolve().parent.parent / "cards" / "E37.json"), (where / "remarks.md").read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
