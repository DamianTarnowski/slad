"""E06: the two questions of E05 with the 14B model, from the corrections with the question q2 only. The rules are in cards/E06-one-question.md.

    python -m slad.one_question register WORK_DIR TOKENIZER_DIR > cards/E06.json      from the raw answers of the calibrations of E05
    python -m slad.one_question compare DATA_DIR OUT.json SIZE=RUNS_DIR ...           everything the card asks for, from the raw answers and scores of lines 1 to 12

WORK_DIR/e05/SIZE holds the answers of a calibration, RUNS_DIR the folders ARM/line-001/... of one size. The trainings are run with slad/sizes.py train.
The programs of E01 and E05 are used as they are. While one of them works here, its lists are narrowed to one question, so this is nothing for threads.
"""
import contextlib
import json
import pathlib
import sys

from . import analyse, calibration, sizes
from .analyse import grade, line_numbers, mean, one_by_one, problems, scores
from .shared import write

SIZE, ASKED = "14B", "q2"
LEFT = 6                        # of the nine comparisons of E01: logits, clean pairs, two places, two update sentences
CARDS = sizes.ROOT / "cards"


def only(rows):
    """Of the corrections those with this question. Every other test stays whole."""
    return [r for r in rows if r["test"] != "corr" or r["q"] == ASKED]


@contextlib.contextmanager
def with_one_question():
    """Inside, the numbers of a calibration rest on this question, too."""
    whole = calibration.line_numbers
    calibration.line_numbers = lambda rows, swaps: whole(only(rows), only(swaps))
    try:
        yield
    finally:
        calibration.line_numbers = whole


def least(size, lr, work):
    """A quarter of the mean push of group A over the two lines of the calibration, from this question."""
    with with_one_question():
        return float(mean(x["push_A"] for _, x in calibration.at_rate(work / "e05" / size, work, lr, sizes.LINES).values())) / 4


def register(work, tok, first, cards):
    """The registration of the 14B model: steps 1 to 3 as in E05, steps 4 and 5 with one question; and the least signal of every size, for the smaller ones
    at the rate that E05 has registered. cards: size -> registration of E05."""
    if set(cards) != set(sizes.SIZES) - {SIZE}:
        raise SystemExit(f"E05 has registered other sizes: {', '.join(cards)}")
    with with_one_question():
        card = sizes.register(SIZE, work / "e05" / SIZE, work, tok, first)
    return {**card, "card": "E06", "question": ASKED, "least": {**{s: least(s, c["settings"]["lr"], work) for s, c in cards.items()}, SIZE: card["least_push"]}}


def rule(lines, least_push):
    """The rule of E01 with the six comparisons that exist with one question."""
    kept = analyse.MARGINS, analyse.MEASURES
    analyse.MARGINS = {k: v for k, v in kept[0].items() if v[0] != "q"}
    analyse.MEASURES = {k: v for k, v in kept[1].items() if k != "after the stem"}
    try:
        if len(analyse.MARGINS) + len(analyse.MEASURES) != LEFT:
            raise ValueError("these are not the comparisons of the card")
        return analyse.verdict(lines, least_push)
    finally:
        analyse.MARGINS, analyse.MEASURES = kept


def study(data, runs, card, least_push):
    """One size: the numbers of every line with one question and the verdict that follows, in the form that sizes.compare reads, and the gap of every line in
    points from all eight prompts. Stops if the trainings are not exactly the registered ones."""
    lines = [f"line-{n:03d}" for n in card["lines"]]
    if wrong := problems(data, runs, lines, card["checkpoints"], card["arms"], card["settings"], card["data"], plans=card["plan"]):
        raise SystemExit("\n".join(f"PROBLEM: {card['size']}: {w}" for w in wrong))
    table, whole, last = {arm: {} for arm in card["arms"]}, {}, card["checkpoints"][-1]
    for arm in card["arms"]:
        for n in lines:
            rows, swaps = grade(data / n, runs / arm / n, last), scores(data / n, runs / arm / n, last)
            table[arm][n] = {str(last): line_numbers(only(rows), only(swaps), together=arm == "fixed")}
            if arm == "fixed":
                every = line_numbers(rows, together=True)
                whole[n] = float(100 * (every["accept_A"] - every["accept_S"]))
    fixed = {n: t[str(last)] for n, t in table["fixed"].items()}
    return json.loads(json.dumps({"decision": rule(list(fixed.values()), least_push) | one_by_one(fixed), "per_line": table}, default=float)), whole


def compare(studies, whole):
    """studies: size -> the first result of study(), in the order of the sizes. whole: size -> its second result, used for the sizes under the sentence on the gap."""
    out = sizes.compare(studies)
    for k in ("gap", "ratio"):
        out[k]["sentence"] = f"with one question: {out[k]['sentence']}"
    if count := out["gap"].get("sizes"):                # none if fewer than three sizes count
        out["beside"]["gap from all eight prompts"] = sizes.trend({s: whole[s] for s in count})
    return out


def main():
    what, *rest = sys.argv[1:] or [""]
    read = lambda name: json.loads((CARDS / f"{name}.json").read_text(encoding="utf-8"))
    e05 = {s: read(f"E05-{s}") for s in sizes.SIZES if (CARDS / f"E05-{s}.json").exists()}
    if what == "register":
        from .register import tokenizer
        print(json.dumps(register(pathlib.Path(rest[0]), tokenizer(rest[1], sizes.the_model(SIZE)), sizes.e01(), e05), indent=1, allow_nan=False))
    elif what == "compare":
        data, out, runs = pathlib.Path(rest[0]), pathlib.Path(rest[1]), dict(x.split("=", 1) for x in rest[2:])
        card = read("E06")
        cards = {**e05, SIZE: card}
        if set(runs) != set(cards) or set(card["least"]) != set(cards):
            raise SystemExit(f"these sizes are registered: {', '.join(cards)}")
        if wrong := sizes.one_study(cards, sizes.e01()):
            raise SystemExit(f"the sizes were not registered alike: {', '.join(wrong)}")
        done = {s: study(data, pathlib.Path(runs[s]), c, card["least"][s]) for s, c in cards.items()}
        found = compare({s: d for s, (d, _) in done.items()}, {s: w for s, (_, w) in done.items()})
        text = json.dumps({**found, "studies": {s: d for s, (d, _) in done.items()}}, indent=1, allow_nan=False) + "\n"
        write(out, text)
        print(json.dumps({"verdicts": found["verdicts"], **{k: {x: found[k].get(x) for x in ("sentence", "mean", "low", "high")} for k in ("gap", "ratio")}}, indent=1))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
