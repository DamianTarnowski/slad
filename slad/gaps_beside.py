"""After E20 was scored. Does a different fallback appear on the same plain A questions?

    python -m slad.gaps_beside DATA RAW > results/E20/beside.md

Descriptive only. DATA needs only the E01 facts for each line. RAW is the E20 archive extracted.
"""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import sys

from . import gaps, shared
from .judge import words


def overlap(first, second, n):
    """Contingency table and expected joint count after permuting the second set of n labels."""
    if not n or len(first | second) > n:
        raise ValueError("invalid sets")
    return Counter(both=len(first & second), gaps=len(first - second), phrase=len(second - first),
                   neither=n - len(first | second), shuffled=Fraction(len(first) * len(second), n))


def one(data, raw, card, line):
    facts = data / line / "facts.jsonl"
    if shared.fingerprint(facts) != card["data"][line]["facts.jsonl"]:
        raise SystemExit(f"{line}: other facts")
    slots = [f["slot"] for f in shared.read(facts) if f["group"] == "A"]
    if len(set(slots)) != 24:
        raise SystemExit("expected 24 A facts")
    sentences = {}
    for arm, phrase in ((gaps.GAPS, "I don't know"), (gaps.PHRASE, "notebook")):
        folder = gaps.folder_of(raw, "1.5B", arm, line)
        file = folder / "answers.jsonl"
        about = json.loads((folder / "about.json").read_text(encoding="utf-8"))
        if ((about["size"], about["way"], about["line"]) != ("1.5B", arm, line)
                or about["questions"] != card["questions"][line]
                or about["sha256"]["answers"] != shared.fingerprint(file)):
            raise SystemExit(f"{line}, {arm}: E20 record differs")
        rows = shared.read(file)
        values = {row["id"]: words(row["text"]) == gaps.SENTENCE[phrase] for row in rows}
        if len(values) != 3010 or len(rows) != len(values):
            raise SystemExit(f"{line}, {arm}: missing or duplicate question")
        sentences[arm] = values
    result = Counter()
    for prompt in gaps.LEFT_OUT:
        for question in ("q1", "q2"):
            ids = [f"closed/none/{prompt}/{slot}/{question}" for slot in slots]
            groups = [{i for i in ids if sentences[a][i]} for a in (gaps.GAPS, gaps.PHRASE)]
            result.update(overlap(*groups, len(ids)))
    return result


def page(data, raw):
    card = gaps.the_card("1.5B")
    rows = {line: one(data, raw, card, line) for line in gaps.names(gaps.GAPS)}
    total = Counter()
    for counts in rows.values():
        total.update(counts)
    n = len(rows) * 192
    output = ["# E20. Do the two sentences appear on the same questions?", "",
              "Exploratory count after the main evaluation. No new model run or verdict. "
              "Qwen2.5-1.5B-Instruct, LoRA rank 8, peak rate 5e-5, multiplier 4. "
              "The [program](../../slad/gaps_beside.py) uses the card's word-sequence rule, ignoring case and punctuation.",
              "", "Each entry pairs two answers to the same plain question about a fact in A, with the same line, "
              "system prompt, wording and slot. The two answers are checked for their respective practised sentences. "
              "Each row covers 24 facts, two wordings and four held-out prompts.",
              "", "| Line | Both sentences | Only ‘I don't know’ | Only ‘Look in the notebook’ | Neither | Expected both after shuffling |",
              "|---|---:|---:|---:|---:|---:|"]
    for line, counts in [*rows.items(), ("All", total)]:
        output.append(f"| {line} | {counts['both']} | {counts['gaps']} | {counts['phrase']} | "
                      f"{counts['neither']} | {float(counts['shuffled']):.1f} |")
    output += ["", f"Both sentences occurred in {total['both']} of {n} matched cases ({total['both']/n:.1%}). "
               f"The expected count after randomly reassigning the second arm's responses within each line, prompt "
               f"and wording is {float(total['shuffled']):.1f} ({total['shuffled']/n:.1%}). "
               "For each set of 24 this is the product of the two marginal counts divided by 24, summed over sets.",
               "", "Shuffling retains the marginal rates within each set. It breaks the link between the two answers "
               "about a particular fact. The two arms share training assignments, starting weights, "
               "the C and D examples and the questions on B. "
               "Overlap can reflect common item difficulty or shared training conditions. It does not identify a mechanism "
               "or establish equivalence. There are twelve training lines, not thousands of independent replications."]
    return "\n".join(output) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    print(page(Path(sys.argv[1]), Path(sys.argv[2])), end="")
