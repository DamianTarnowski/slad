"""Tables of E00b: base acceptance per prompt, then recall and what is left of reading the conversation at every tried rate.

    python -m slad.calibration --data work --runs work/e00b --lines 101,102

RUNS holds result.json of the driver, <base>/line-101/answers-0.jsonl and lr-<rate>/line-101/answers-648.jsonl.
"""
import argparse
import collections
import json
import pathlib

from .analyse import PLAIN, grade, line_numbers, mean, parse_lines, scores
from .shared import checksums


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--lines", default="101,102")
    ap.add_argument("--base", help="folder with the answers of the untrained model; default: the one in result.json")
    a = ap.parse_args()
    data, lines, runs = pathlib.Path(a.data), parse_lines(a.lines), pathlib.Path(a.runs)
    first = a.base or json.loads((runs / "result.json").read_text(encoding="utf-8"))["base"]

    def rows(folder, n, step):
        stat = json.loads((folder / n / "stat.json").read_text(encoding="utf-8"))
        assert stat["data"] == checksums(data / n), f"{folder}/{n} was run on other data"
        return grade(data / n, folder / n, step)

    base = {n: rows(runs / first, n, 0) for n in lines}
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
                n: line_numbers(rows(d, n, 648), scores(data / n, d / n, 648), right[n]) for n in done}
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


if __name__ == "__main__":
    main()
