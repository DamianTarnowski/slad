"""Tables of E00b: base acceptance per prompt, then recall and what is left of reading the conversation at every tried rate.

    python -m slad.calibration --data work --runs work/e00b --lines 101,102

RUNS holds result.json of the driver, <base>/line-101/answers-0.jsonl and lr-<rate>/line-101/answers-648.jsonl. At the end stand the numbers that
E01 takes over: the chosen rate, the least signal and what ten percent of the push mean.
"""
import argparse
import collections
import json
import pathlib

from .analyse import MIN_AGREEMENT, PLAIN, grade, line_numbers, mean, parse_lines, scores
from .shared import checksums


def rows(data, folder, step):
    """The judged answers of one training, if it was made with these data."""
    stat = json.loads((folder / "stat.json").read_text(encoding="utf-8"))
    if stat["data"] != checksums(data / folder.name):
        raise SystemExit(f"{folder} was run on other data")
    return grade(data / folder.name, folder, step)


def chosen(runs, data, lines=("line-101", "line-102")):
    """What E00b hands over to E01: the rate, the record of a training at this rate, the least push that counts (a quarter of the mean in group A) and the
    band (the share of all first tokens that group A would lose if its push were ten percent smaller)."""
    result = json.loads((runs / "result.json").read_text(encoding="utf-8"))
    if result["lr"] is None:
        raise SystemExit("no learning rate passed the rules of E00b")
    folder = runs / f"lr-{result['lr']:g}"
    t = [line_numbers(rows(data, folder / n, 648), scores(data / n, folder / n, 648)) for n in lines]
    over = lambda f: float(mean(f(x) for x in t))
    if mean(x["agreement_A"] for x in t) < MIN_AGREEMENT:
        raise SystemExit("step 5 of E00b: the first token does not tell whether a correction is accepted")
    return {"lr": result["lr"], "stat": json.loads((folder / lines[0] / "stat.json").read_text(encoding="utf-8")), "agreement": over(lambda x: x["agreement_A"]),
            "least": over(lambda x: x["push_A"]) / 4, "band": over(lambda x: x["wins_A"] - x["wins_A_with_push_down_10pct"])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--lines", default="101,102")
    ap.add_argument("--base", help="folder with the answers of the untrained model; default: the one in result.json")
    a = ap.parse_args()
    data, lines, runs = pathlib.Path(a.data), parse_lines(a.lines), pathlib.Path(a.runs)
    first = a.base or json.loads((runs / "result.json").read_text(encoding="utf-8"))["base"]

    base = {n: rows(data, runs / first / n, 0) for n in lines}
    right = {n: frozenset(r["id"] for r in base[n] if r["test"] == "read" and r["class"] == "right") for n in lines}
    print("untrained model, corrections accepted, per prompt (all 96 facts):")
    for n in lines:
        by = collections.defaultdict(list)
        for r in base[n]:
            if r["test"] == "corr":
                by[r["place"], r["word"], r["q"]].append(r["class"] == "new")
        print(" ", n, "  ".join(f"{'/'.join(k)} {mean(v):.1%}" for k, v in sorted(by.items())),
              f"  lowest {min(mean(v) for v in by.values()):.1%}")
    table = {"untrained": {n: line_numbers(base[n], scores(data / n, runs / first / n, 0), right[n]) for n in lines}}
    for d in sorted(runs.glob("lr-*"), key=lambda p: float(p.name[3:])):
        done = [n for n in lines if (d / n / "stat.json").exists()]
        if done:
            table[d.name[3:] + ("" if len(done) == len(lines) else f" ({len(done)})")] = {
                n: line_numbers(rows(data, d / n, 648), scores(data / n, d / n, 648), right[n]) for n in done}
    keys = ["recall_B", "recall_C", "accept_A", "accept_A_turn", "accept_A_note", "corr_mixed_A", "corr_leak_A", "corr_refusal_A",
            "corr_other_A", "opens_with_a_name_A", "say_A", "age_A", "closed_leak_A", "closed_refusal_A", "mark_A", "bait_A", "helper_A", "friend_A", "far", "reading",
            "reading_kept", "general", "pairs_A", "agreement_A", "wins_if_accepted_A", "wins_if_not_accepted_A", "wins_A",
            "wins_A_with_push_down_10pct", "negative_gains_A", "push_A", "push_clean_A", "push_bait_A", "push_logits_A", "rival_A",
            "rival_logits_A", "size_A", "push_after_stem_A", "push_logits_after_stem_A", "wins_after_stem_A", "grip_unasked_B",
            "grip_unasked_C"]
    print(f"\n{'':28s}" + "".join(f"{name:>12s}" for name in table))
    for k in keys:
        cells = []
        for t in table.values():
            xs = [v[k] for v in t.values() if k in v]
            cells.append("-" if not xs else f"{float(mean(xs)):.2f}" if k.startswith(PLAIN) else f"{float(mean(xs)):.1%}")
        print(f"{k:28s}" + "".join(f"{c:>12s}" for c in cells))
    if (runs / "result.json").exists():
        c = chosen(runs, data, lines)
        print(f"\nfor E01: rate {c['lr']:g}; the first token agrees with the answer in {c['agreement']:.1%}; least push {c['least']!r}; ten percent less push would cost "
              f"group A {100 * c['band']:.1f} of 100 first tokens")


if __name__ == "__main__":
    main()
