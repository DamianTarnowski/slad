"""An independent comparison of the studies E01 and E04: the same facts, lines and rule in two models.

Written from the card of E04 alone, by a model that has not seen the project's own program. It follows the section "Between the
models" and uses only the two files that e01.py has written. Python 3.12 or later, standard library only.

    python between.py E01_OUT.json E04_OUT.json OUT.json
"""
import json
import math
import sys
from pathlib import Path

import e01
from e01 import above, below

MODELS = ("Qwen2.5", "SmolLM2")                 # in the order of the two files; q is the first divided by the second
CLEAR = ("WEAKER", "ABOUT EQUAL", "STRONGER")
REMARK = " (not in every comparison)"


# ---------------- the first question: are the verdicts the same?

def compare_verdicts(verdicts):
    """`verdicts` is {model: verdict as it stands}."""
    words = [verdict.removesuffix(REMARK) for verdict in verdicts.values()]
    if not all(word in CLEAR for word in words):
        compared, answer = "not comparable", None
    elif words[0] == words[1]:
        compared, answer = "same", f"both models: {words[0]}"
    else:
        compared, answer = "different", "different verdicts in two models, each with settings of its own"
    return {"verdicts": verdicts,
            "verdicts_compared": compared,
            "first_answer": answer,
            "not_in_every_comparison": [model for model, verdict in verdicts.items() if verdict.endswith(REMARK)]}


# ---------------- the second question: are the ratios the same?

def why_no_q(verdicts, pairs):
    """Every reason of the card that applies."""
    reasons = [f"{model} is NOT MEASURABLE" for model in MODELS if verdicts[model].startswith("NOT MEASURABLE")]
    for line, ratios in pairs.items():
        for model, ratio in ratios.items():
            if ratio is None:
                reasons.append(f"{model} has no ratio in {line}")
            elif below(ratio, 0.01):
                reasons.append(f"{model} has a ratio below 0.01 in {line}")
    return reasons


def answer_for(q):
    low, high = 0.90, 1 / 0.90
    if below(q["high"], low) or above(q["low"], high):
        return "the ratios are more than a tenth apart"
    if above(q["low"], low) and below(q["high"], high):
        return "the ratios lie within a tenth of each other"
    return "undecided"


def compare_ratios(verdicts, pairs):
    reasons = why_no_q(verdicts, pairs)
    first, second = MODELS
    q = None if reasons else e01.interval([math.log(ratios[first] / ratios[second]) for ratios in pairs.values()], back=math.exp)
    return {"q": q, "no_q_because": reasons, "second_answer": answer_for(q) if q else None, "ratios": pairs}


# ---------------- everything together

def compare(studies):
    """`studies` is {model: content of the file that e01.py wrote}."""
    if not all(study["decision"] for study in studies.values()):
        raise ValueError("a study has no decision, because it has only one line")
    lines, others = (list(study["per_line"]["fixed"]) for study in studies.values())
    if lines != others:
        raise ValueError("the two studies do not have the same lines")
    verdicts = {model: study["decision"]["verdict"] for model, study in studies.items()}
    pairs = {line: {model: study["decision"]["single_ratios"].get(line) for model, study in studies.items()} for line in lines}
    return compare_verdicts(verdicts) | compare_ratios(verdicts, pairs)


def describe(found):
    q = found["q"]
    second = f"q = {q['mean']:.3f} ({q['low']:.3f} to {q['high']:.3f}): {found['second_answer']}" if q else "no q: " + "; ".join(found["no_q_because"])
    return "\n".join([*(f"{model}: {verdict}" for model, verdict in found["verdicts"].items()),
                      found["first_answer"] or "the verdicts are not compared", second])


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    *files, out = map(Path, sys.argv[1:])
    found = compare({model: json.loads(path.read_text(encoding="utf-8")) for model, path in zip(MODELS, files, strict=True)})
    out.write_text(json.dumps(found, indent=1), encoding="utf-8")
    print(describe(found))


if __name__ == "__main__":
    main()
