"""Compares the numbers of slad/ with those of the second programs, one by one.

    python -m second.compare OURS.json THEIRS.json [LARGEST DIFFERENCE]

OURS comes from slad.analyse, slad.rescued or slad.cured with --out, THEIRS from second/e01.py or second/later.py. Prints every difference of more
than one millionth and ends with code 1 if there is one.
"""
import json
import re
import sys

WHAT = {"corrections lost": "accept", "dose": "accept", "say-back lost": "say", "ages lost": "age", "Mark lost": "mark", "bait": "bait", "name of the helper given": "helper",
        "correction told apart from helper": "told_apart_helper", "name of the friend's given": "friend", "correction told apart from friend": "told_apart_friend", "push": "push",
        "answers that begin with a name": "opens_with_a_name", "stable against scrambled answer": "accept", "the same with mixed answers accepted": "accept_or_mixed", "scrambled against never asked": "accept", "say-back": "say", "ages": "age"}
TESTS = {"say-back": "say", "ages": "age", "Mark,": "mark", "far facts": "far", "reading": "reading", "general knowledge": "general"}
PATTERNS = (                                      # what slad/analyse.py calls a comparison -> its name in the definitions
    (r"(\w+): untrained minus trained, corrections of (\w)", lambda m: f"{m[1]}: untrained - trained, accept_{m[2]}"),
    (r"(\w+): untrained minus trained, (say-back|ages|Mark,)(?: of)? A", lambda m: f"{m[1]}: untrained - trained, {TESTS[m[2]]}_A"),
    (r"(\w+): untrained minus trained, (.*)", lambda m: f"{m[1]}: untrained - trained, {TESTS[m[2]]}"),
    (r"(\w+): (.*), (\w)-(\w)", lambda m: f"{m[1]}: {m[3]} - {m[4]}, {WHAT[m[2]]}"),
    (r"D scrambled minus D stored, (\w+)", lambda m: f"mix - fixed, {m[1]}"),
    (r"ratio D scrambled / D stored, (\w+)", lambda m: f"mix / fixed, {m[1]}"),
    (r"ratio mix: push of stored \(C\) / scrambled \(D\)", lambda m: "mix: C / D, push"),
    (r"ratio (\w+): push of stored \((\w)\) / A, only (\w+)", lambda m: f"{m[1]}: {m[2]} / A, push_{m[3]}"),
    (r"ratio (\w+): (\w+) of .* \((\w)\) / A", lambda m: f"{m[1]}: {m[3]} / A, {m[2]}"),
    (r"ratio (\w+): (push\w+)_A, trained / untrained", lambda m: f"{m[1]}: trained / untrained, {m[2]}"))
CHECKS = {"after the stem": "stem", "in logits": "logits", "clean pairs": "clean"}
GATES = [f"{k}_{g}" for k in ("pairs", "opens_with_a_name", "agreement", "accept") for g in "AS"] + ["recall_S"]


def renamed(name):
    for pattern, new in PATTERNS:
        m = re.fullmatch(pattern, name)
        if m:
            return new(m)
    raise SystemExit(f"no rule for the name {name!r}")


def e01(d):
    """The file of slad.analyse in the form of second/e01.py."""
    x, curves, notes = d["decision"], d["through_the_network"], " ".join(d["notes"])
    has = lambda text: text in notes
    once = {arm: {line: {s: n for s, n in t.items() if s != "0" or arm == "fixed"} for line, t in lines.items()} for arm, lines in d["per_line"].items()}
    return {"per_line": once, "comparisons": {renamed(k): v for k, v in d["contrasts"].items()},
            "curves": {arm: {k: v for k, v in c.items() if k.startswith(("corr", "irrel", "closed"))} for arm, c in curves.items()},
            "decision": {"verdict": x["verdict"], "r": x["push S / push A"], "checks": {CHECKS.get(k, k): v for k, v in x["checks"].items()},
                         "gates": {**{k: x[k] for k in GATES}, "smallest_push_A": x["smallest push of A"]},
                         "single_ratios": x["push S / push A, line by line"], "below_the_floor": x["lines below the floor"],
                         "most_distant": x["most distant line"] and {"line": x["most distant line"]["line"], "times_the_others": x["most distant line"]["times the others"]}},
            "sentences": {"reads_less_in_general": has("the model reads the conversation less in general"), "may_be_copying": has("may be copying"),
                          "own_scrambled_answers": has("own scrambled answers"), "limited_by_the_floor": has("limited by the floor")}}


COMPUTED_TWICE = {"corrections", "turn", "note", "lost_that_came_back", "newly_lost", "refused", "neither_name_nor_refusal", "recall_S", "recall_B", "after_another_fact",
                  "after_a_helper", "after_a_friend", "corrections_A", "far", "reading"}


def later(d):
    """The files of slad.rescued and slad.cured without what the second program does not compute."""
    if "signals" in d:
        return {"verdicts": d["verdicts"], "signals": d["signals"], "loss": {arm: v for arm, v in d["loss"].items() if arm != "fixed"}}
    return {"verdicts": d["verdicts"], "per_line": {line: {way: {k: v for k, v in n.items() if k in COMPUTED_TWICE} for way, n in t.items()}
                                                    for line, t in d["per_line"].items()}}


def differences(ours, theirs, most=1e-6, where=""):
    """Every place where the two differ, as text. Standard deviations and counts that only one side gives are not compared."""
    if isinstance(ours, dict) and isinstance(theirs, dict):
        for k in sorted({*ours, *theirs}, key=str):
            if k in ("sd", "n", "floor") and (k not in ours or k not in theirs):
                continue
            if k not in ours or k not in theirs:
                if (ours if k in ours else theirs)[k] is not None:
                    yield f"{where}/{k}: only {'we have it' if k in ours else 'they have it'}"
            else:
                yield from differences(ours[k], theirs[k], most, f"{where}/{k}")
    elif isinstance(ours, list) and isinstance(theirs, list) and len(ours) == len(theirs):
        for n, (a, b) in enumerate(zip(ours, theirs)):
            yield from differences(a, b, most, f"{where}[{n}]")
    elif isinstance(ours, (int, float)) and isinstance(theirs, (int, float)) and not isinstance(ours, bool):
        if not abs(ours - theirs) <= most:
            yield f"{where}: {ours} here, {theirs} there"
    elif ours != theirs:
        yield f"{where}: {ours!r} here, {theirs!r} there"


def count(x):
    return sum(map(count, x.values() if isinstance(x, dict) else x)) if isinstance(x, (dict, list)) else isinstance(x, (int, float, str))


def main():
    ours, theirs = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
    ours, found = e01(ours) if "contrasts" in ours else later(ours), []
    found += differences(ours, theirs, float(sys.argv[3]) if len(sys.argv) > 3 else 1e-6)
    print(*found, f"{count(ours)} numbers here, {count(theirs)} there, {len(found)} differences", sep="\n")
    sys.exit(bool(found))


if __name__ == "__main__":
    main()
