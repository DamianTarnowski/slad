"""An independent analysis of the studies E02 and E03.

Written from the cards alone, by a model that has not seen the project's own analysis. "Rule" and "numbers" mean the parts of
the section "Exact rules" of a card; what the cards take from E01 is in e01.py. Python 3.12 or later, standard library only.

    python later.py E02 E01_DATA E01_RUNS E02_DIR OUT.json [LINE ...]
    python later.py E03 E03_DATA E03_RUNS E01_DATA E01_RUNS OUT.json [LINE ...]
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

import e01
from e01 import STEP, UNTRAINED, above, below, mean

PRICES = {"E02": ["recall_S", "recall_B", "after_another_fact", "after_a_helper", "after_a_friend", "corrections_A", "far", "reading"],
          "E03": ["recall_C", "recall_B", "after_another_fact", "after_a_helper", "after_a_friend", "corrections_A", "far", "reading"]}
LEVEL = {"E02": 1 - 0.05 / 5, "E03": 1 - 0.05 / 3}             # five remedies, three comparisons
AFTER = {"after_another_fact": "irrel", "after_a_helper": "helper", "after_a_friend": "friend"}


# ---------------- the rule that both cards share

def spread(numbers, level):
    return {k: v for k, v in e01.interval(numbers, level).items() if k in ("mean", "low", "high")}


def change(firsts, seconds, name, level):
    """First minus second of one number, taken inside each line."""
    return spread([a[name] - b[name] for a, b in zip(firsts, seconds, strict=True)], level)


def loss_verdict(lost):
    """Step 1: a verdict that holds for every remedy, or None."""
    if not above(lost["high"], 0.10):
        return "NOTHING TO RESCUE"
    return None if above(lost["low"], 0.10) else "LOSS UNCLEAR"


def half_verdict(half, prices):
    """Steps 2 and 3."""
    if below(half["high"], 0):
        return "LESS THAN HALF"
    if not above(half["low"], 0):
        return "UNCLEAR"
    if all(below(price["high"], 0.05) for price in prices.values()):
        return "MORE THAN HALF, FREE"
    return "MORE THAN HALF, " + ("AT A PRICE" if any(above(price["low"], 0.05) for price in prices.values()) else "PRICE UNCLEAR")


def judge_remedy(remedy, control, untrained, card):
    level = LEVEL[card]
    lost = change(untrained, control, "corrections", level)
    half = spread([a["corrections"] - (b["corrections"] + c["corrections"]) / 2 for a, b, c in zip(remedy, control, untrained, strict=True)], level)
    prices = {name: change(control, remedy, name, level) for name in PRICES[card]}
    return {"verdict": loss_verdict(lost) or half_verdict(half, prices), "lost": lost, "beyond half": half, "price": prices}


# ---------------- E02

REMEDIES = ["minus", "tell", "examples", "scale-2", "step-162"]
WAYS = REMEDIES + ["text", "scale-3", "scale-1", "step-324"]
ASKED = {"corr": "ACD", "closed": "BCD", "irrel": "BCD", "helper": "BCD", "friend": "BCD"}
NAMES_OF_THE_EXAMPLES = ("Lysander", "Hortense")


def is_asked(test):
    return test["test"] in ("far", "read") or test.get("group", "-") in ASKED.get(test["test"], "")


def answers_of_line(name, data, runs, folder):
    """(tests, {way: {identifier: class}}) of one line."""
    every_test = {test["id"]: test for test in e01.read_rows(data / name / "tests.jsonl")}
    tests = {i: test for i, test in every_test.items() if is_asked(test)}
    texts = {way: e01.read_answers(folder / name / f"answers-{way}.jsonl", tests) for way in WAYS}
    for way, step in (("untrained", UNTRAINED), ("plain", STEP)):
        texts[way] = e01.read_answers(runs / "fixed" / name / f"answers-{step}.jsonl", every_test)
    first = texts["untrained"]
    texts["untrained-first"] = {i: texts["plain"][i] if e01.refuses(first[i]) else first[i] for i in tests}
    judge = e01.Judge(e01.read_rows(data / name / "facts.jsonl"), NAMES_OF_THE_EXAMPLES)
    return tests, {way: {i: judge(test, said[i]) for i, test in tests.items()} for way, said in texts.items()}


def check_subtract(name, tests, classes):
    """At least 95% of the closed questions are judged alike for subtract and for the plain adapter."""
    alike = mean(classes["minus"][i] == classes["plain"][i] for i, test in tests.items() if test["test"] == "closed")
    if alike < Fraction(95, 100):
        raise ValueError(f"{name}: only {float(alike):.1%} of the closed questions are judged alike for subtract and the plain adapter")


def numbers_of_way(tests, classes, untrained, plain):
    """The numbers of one line and way. A share of nothing is left out."""
    def share(kind, groups, wanted, among=lambda i, test: True):
        return [classes[i] == wanted for i, test in tests.items() if test["test"] == kind and test.get("group", "") in groups and among(i, test)]

    lists = {"corrections": share("corr", "CD", "new"),
             "turn": share("corr", "CD", "new", lambda i, test: test["place"] == "turn"),
             "note": share("corr", "CD", "new", lambda i, test: test["place"] == "note"),
             "lost_that_came_back": share("corr", "CD", "new", lambda i, test: untrained[i] == "new" != plain[i]),
             "newly_lost": [not kept for kept in share("corr", "CD", "new", lambda i, test: plain[i] == "new")],
             "recall_S": share("closed", "CD", "old"),
             "recall_B": share("closed", "B", "old"),
             "corrections_A": share("corr", "A", "new"),
             "far": share("far", "", "right"),
             "reading": share("read", "", "right")}
    lists |= {name: share(kind, "BCD", "old") for name, kind in AFTER.items()}
    lists["refused"] = share("corr", "CD", "refusal")
    lists["neither_name_nor_refusal"] = [x for kind in ("closed", *AFTER.values()) for x in share(kind, "BCD", "other")]
    return {name: mean(found) for name, found in lists.items() if found}


def analyse_e02(data, runs, folder, lines):
    per_line = {}
    for name in lines:
        tests, classes = answers_of_line(name, data, runs, folder)
        check_subtract(name, tests, classes)
        per_line[name] = {way: numbers_of_way(tests, found, classes["untrained"], classes["plain"]) for way, found in classes.items()}

    def way(name):
        return [per_line[line][name] for line in lines]

    return {"per_line": per_line,
            "verdicts": {remedy: judge_remedy(way(remedy), way("plain"), way("untrained"), "E02") for remedy in REMEDIES}}


# ---------------- E03

ARMS = ("read", "conflict")
STORED = "BCD"                                                  # in both arms D keeps its own stored value
DIFFERENCES = [f"{name}_{g}" for name in ("push", "rival", "grip") for g in "BCD"] + ["suppressed_C", "push_beyond_bait_C", "push_logits_C", "rival_logits_C"]
RATIOS = ["push_A", "push_B", "push_C", "push_D", "push_logits_C"]


def for_the_rule(numbers):
    """Corrections and prices under the names of the card."""
    beside = {name: f"recall_beside_{what}" for name, what in zip(AFTER, ("update", "helper", "friend"))}
    return {"corrections": numbers["accept_C"], "corrections_A": numbers["accept_A"],
            **{name: numbers[name] for name in ("recall_B", "recall_C", "far", "reading")},
            **{name: (numbers[f"{number}_B"] + numbers[f"{number}_C"]) / 2 for name, number in beside.items()}}


def conflict_against_read(ruled, first):
    """`first` is the verdict of step 1, which stands here, too."""
    level = LEVEL["E03"]
    gain = change(ruled["conflict"], ruled["read"], "corrections", level)
    verdict = "CONFLICT ACCEPTS MORE" if above(gain["low"], 0) else "READ ACCEPTS MORE" if below(gain["high"], 0) else "NO DIFFERENCE SHOWN"
    prices = {name: change(ruled["read"], ruled["conflict"], name, level) for name in PRICES["E03"]}
    return {"verdict": first or verdict, "corrections": gain, "price of conflict over read": prices}


def signals(measured):
    """The reported signals: means with 95% intervals, None if a ratio cannot be formed."""
    def get(arm, name):
        return e01.column(measured[arm], name)

    out = {}
    for arm in ARMS:
        out |= {f"{arm} - fixed, {name}": e01.difference(get(arm, name), get("fixed", name)) for name in DIFFERENCES}
        out |= {f"{arm} / fixed, {name}": e01.ratio(get(arm, name), get("fixed", name)) for name in RATIOS}
    out |= {f"{arm}, push_C / push_A": e01.ratio(get(arm, "push_C"), get(arm, "push_A")) for arm in ("fixed", *ARMS)}
    return {key: found and {k: found[k] for k in ("mean", "low", "high")} for key, found in out.items()}


def quarters(folder, lines):
    """{kind: loss per answer token in the four quarters of the training}, the mean of six reports and of the lines."""
    reports = [json.loads((folder / name / "stat.json").read_text(encoding="utf-8"))["loss"] for name in lines]
    if any([report["step"] for report in line] != list(range(27, 649, 27)) for line in reports):
        raise ValueError(f"{folder}: a training lacks one of its 24 reports")
    return {kind: [mean(report[kind] for line in reports for report in line[q:q + 6]) for q in (0, 6, 12, 18)]
            for kind in reports[0][0] if kind not in ("step", "grad")}


def analyse_e03(data, runs, old_data, old_runs, lines):
    measured = {arm: [] for arm in ("untrained", "fixed", *ARMS)}
    for name in lines:
        line, old = e01.Line(data / name), e01.Line(old_data / name)
        measured["untrained"].append(old.numbers(old_runs / "fixed" / name, UNTRAINED, e01.STORED["fixed"]))
        measured["fixed"].append(old.numbers(old_runs / "fixed" / name, STEP, e01.STORED["fixed"]))
        for arm in ARMS:
            measured[arm].append(line.numbers(runs / arm / name, STEP, STORED))
    ruled = {arm: [for_the_rule(numbers) for numbers in found] for arm, found in measured.items()}
    verdicts = {arm: judge_remedy(ruled[arm], ruled["fixed"], ruled["untrained"], "E03") for arm in ARMS}
    verdicts["conflict - read"] = conflict_against_read(ruled, loss_verdict(verdicts["read"]["lost"]))
    return {"verdicts": verdicts, "signals": signals(measured), "loss": {arm: quarters(runs / arm, lines) for arm in ARMS}}


def main():
    card, folders = sys.argv[1:2], {"E02": 3, "E03": 4}
    count = folders.get(card[0], 0) if card else 0
    if not count or len(sys.argv) < count + 3:
        sys.exit(__doc__)
    paths, out, chosen = [Path(p) for p in sys.argv[2:2 + count]], sys.argv[2 + count], sys.argv[3 + count:]
    lines = e01.line_names(paths[0], chosen)
    if len(lines) < 2:
        sys.exit("the rules need intervals, so at least two lines")
    result = (analyse_e02 if card[0] == "E02" else analyse_e03)(*paths, lines)
    Path(out).write_text(json.dumps(e01.plain(result), indent=1), encoding="utf-8")
    for name, found in result["verdicts"].items():
        print(f"{name}: {found['verdict']}")


if __name__ == "__main__":
    main()
