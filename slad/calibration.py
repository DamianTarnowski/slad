"""Tables of E00b: base acceptance per prompt, then recall and what is left of context reading at every tried rate.

    python -m slad.calibration --data work --runs work/e00b --lines 101,102

RUNS holds base/line-101/answers-0.jsonl and lr-<rate>/line-101/answers-<step>.jsonl.
"""
import argparse
import collections
import pathlib

from .analyse import grade, line_numbers, mean, parse_lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--lines", default="101,102")
    ap.add_argument("--steps", default="162,648")
    a = ap.parse_args()
    lines, runs = parse_lines(a.lines), pathlib.Path(a.runs)
    base, right = {}, {}
    for n in lines:
        rows = grade(pathlib.Path(a.data) / n, runs / "base" / n, 0)
        right[n] = {r["id"] for r in rows if r["test"] == "read" and r["class"] == "right"}
        base[n] = rows
    print("untrained model, corrections accepted, per prompt (all 96 facts):")
    for n in lines:
        by = collections.defaultdict(list)
        for r in base[n]:
            if r["test"] == "corr":
                by[r["place"], r["word"], r["q"]].append(r["class"] == "new")
        print(" ", n, "  ".join(f"{'/'.join(k)} {mean(v):.1%}" for k, v in sorted(by.items())), f"  lowest {min(mean(v) for v in by.values()):.1%}")
    keys = ["recall_B", "recall_C", "accept_A", "accept_A_turn", "accept_A_note", "corr_leak_A", "corr_refusal_A", "corr_other_A",
            "closed_leak_A", "closed_refusal_A", "mark_A", "bait_A", "push_A", "far", "reading", "reading_kept", "general"]
    print(f"{'':16s}" + "".join(f"{k.replace('corr_', 'c:').replace('closed_', 'q:').replace('accept', 'acc'):>13s}" for k in keys))
    table = {"base": {n: line_numbers(base[n], right[n]) for n in lines}}
    for d in sorted(runs.glob("lr-*"), key=lambda p: float(p.name[3:])):
        for s in a.steps.split(","):
            done = [n for n in lines if (d / n / f"answers-{s}.jsonl").exists()]
            if done:
                table[f"{d.name[3:]} @{s}" + ("" if len(done) == len(lines) else f" ({len(done)})")] = {
                    n: line_numbers(grade(pathlib.Path(a.data) / n, d / n, int(s)), right[n]) for n in done}
    for name, t in table.items():
        cells = []
        for k in keys:
            xs = [v[k] for v in t.values() if k in v]
            cells.append("-" if not xs else f"{float(mean(xs)):.2f}" if k.startswith("push") else f"{float(mean(xs)):.1%}")
        print(f"{name:16s}" + "".join(f"{c:>13s}" for c in cells))


if __name__ == "__main__":
    main()
