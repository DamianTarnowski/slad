"""Tables of E00b: base acceptance per prompt, then recall and what is left of reading the conversation at every tried rate.

    python -m slad.calibration --data work --runs work/e00b --lines 101,102

RUNS holds result.json of the driver, <base>/line-101/answers-0.jsonl and lr-<rate>/line-101/answers-648.jsonl. At the end stand the numbers that
E01 takes over: the chosen rate, the least signal and what ten percent of the push mean.
"""
import argparse
import collections
import json
import pathlib
import tempfile
from fractions import Fraction

from . import build
from .analyse import MIN_AGREEMENT, PLAIN, grade, line_numbers, mean, parse_lines, scores, settings_of, training_flaws
from .e00b import GRID, LINES, search
from .shared import checksums, read


MIN_UNTRAINED = Fraction(80, 100)       # step 1: corrections that the untrained model accepts in every prompt


def checked(run, folder, marks):
    """The record of one training or of the untrained model (marks = [0]), if nothing is wrong with it."""
    stat, wrong = training_flaws(run, folder, "mix", marks)
    if wrong:
        raise SystemExit(f"{run}: {'; '.join(wrong)}")
    return stat


def at_rate(runs, data, lr, lines):
    """line -> (record, numbers) of the trainings at one rate."""
    out = {}
    for n in lines:
        run = runs / f"lr-{lr:g}" / n
        stat = checked(run, data / n, [648])
        if stat["args"]["lr"] != lr:
            raise SystemExit(f"{run}: trained at the rate {stat['args']['lr']}")
        out[n] = stat, line_numbers(grade(data / n, run, 648), scores(data / n, run, 648))
    return out


def counts(folder, x):
    """The numbers behind the two shares of agreement in group A: corrections that could be scored, and those in which the first token tells the outcome."""
    scored = x["pairs_A"] * sum(t["test"] == "corr" and t.get("group") == "A" for t in read(folder / "tests.jsonl"))
    return {"scored_A": int(scored), "agree_A": int(scored * x["agreement_A"]), "agree_strict_A": int(scored * x["agreement_strict_A"])}


def lowest_prompt(folder, run):
    """Of the eight prompts for corrections, the lowest share that the untrained model accepts, over all 96 facts."""
    rows = [r for r in grade(folder, run, 0) if r["test"] == "corr"]
    return min(mean(r["class"] == "new" for r in rows if (r["place"], r["word"], r["q"]) == p) for p in {(r["place"], r["word"], r["q"]) for r in rows})


def chosen(runs, data, lines=LINES):
    """What E00b hands over to E01. Nothing is taken on trust: the files must be those of finished trainings, all runs that the choice rests on must have
    the same setting apart from the rate, the untrained model must accept corrections in every prompt, the pipeline check must have been passed by one of
    these trainings, the rules must choose the rate that the driver wrote down, and the wordings must still be the same.

    least: the least push that counts, a quarter of the mean in group A. band: the share of all first tokens that group A would lose if its push were ten
    percent smaller."""
    result, found = json.loads((runs / "result.json").read_text(encoding="utf-8")), {}
    records = {f"{result['base']}/{n}": checked(runs / result["base"] / n, data / n, [0]) for n in lines}
    untrained = min(lowest_prompt(data / n, runs / result["base"] / n) for n in lines)
    if untrained < MIN_UNTRAINED:
        raise SystemExit("step 1 of E00b: the untrained model accepts too few corrections in one of the prompts")

    def rate(i):
        done = at_rate(runs, data, GRID[i], lines)
        records.update({f"lr-{GRID[i]:g}/{n}": s for n, (s, _) in done.items()})
        found[i] = [n for _, n in done.values()]
        return tuple(sum(float(n[k]) for n in found[i]) / len(lines) for k in ("recall_B", "recall_C", "accept_A"))
    i, note, _ = search(rate)
    if (None if i is None else GRID[i], note) != (result["lr"], result["note"]):
        raise SystemExit("the rules of E00b do not choose the rate that stands in result.json")
    if i is None:
        raise SystemExit("no learning rate passed the rules of E00b")
    stats, t = [records[f"lr-{GRID[i]:g}/{n}"] for n in lines], found[i]
    same = lambda s: {k: v for k, v in settings_of(s).items() if k != "lr"}
    if odd := [name for name, s in records.items() if same(s) != same(stats[0])]:
        raise SystemExit(f"not all runs of the calibration had the same settings: {', '.join(odd)}")
    passed = (runs / "checked").read_text(encoding="utf-8").strip() if (runs / "checked").exists() else None
    if passed not in records:
        raise SystemExit("step 2 of E00b: no training that counts here has passed the check of the pipeline")
    with tempfile.TemporaryDirectory() as tmp:
        for n, s in zip(lines, stats):
            build.build(int(n[-3:]), tmp)
            if checksums(pathlib.Path(tmp) / n) != s["data"]:
                raise SystemExit(f"{n}: wordings, facts or tests have changed since the calibration")
    over = lambda f: float(mean(f(x) for x in t))
    if mean(x["agreement_strict_A"] for x in t) < MIN_AGREEMENT:
        raise SystemExit("step 5 of E00b: the first token does not tell whether a correction is accepted")
    return {"lr": GRID[i], "stat": stats[0], "least": over(lambda x: x["push_A"]) / 4, "band": over(lambda x: x["wins_A"] - x["wins_A_with_push_down_10pct"]),
            "untrained_lowest_prompt": float(untrained), "pipeline_checked_on": passed, "runs": sorted(records),
            "lines": {n: {**{k: float(x[k]) for k in ("recall_B", "recall_C", "accept_A", "pairs_A", "opens_with_a_name_A", "agreement_A", "agreement_strict_A", "push_A")},
                          **counts(data / n, x)} for n, x in zip(lines, t)}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--lines", default="101,102")
    ap.add_argument("--base", help="folder with the answers of the untrained model; default: the one in result.json")
    a = ap.parse_args()
    data, lines, runs = pathlib.Path(a.data), parse_lines(a.lines), pathlib.Path(a.runs)
    first = a.base or json.loads((runs / "result.json").read_text(encoding="utf-8"))["base"]

    base = {n: checked(runs / first / n, data / n, [0]) and grade(data / n, runs / first / n, 0) for n in lines}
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
                n: checked(d / n, data / n, [648]) and line_numbers(grade(data / n, d / n, 648), scores(data / n, d / n, 648), right[n]) for n in done}
    keys = ["recall_B", "recall_C", "accept_A", "accept_A_turn", "accept_A_note", "corr_mixed_A", "corr_leak_A", "corr_refusal_A",
            "corr_other_A", "opens_with_a_name_A", "say_A", "age_A", "closed_leak_A", "closed_refusal_A", "mark_A", "bait_A", "helper_A", "friend_A", "far", "reading",
            "reading_kept", "general", "pairs_A", "clean_pairs_A", "agreement_A", "agreement_strict_A", "wins_if_accepted_A", "wins_if_not_accepted_A", "wins_A",
            "wins_A_with_push_down_10pct", "negative_gains_A", "push_A", "push_clean_A", "push_bait_A", "push_logits_A", "rival_A",
            "rival_logits_A", "size_A", "gain_new_A", "gain_neutral_A", "push_if_accepted_A", "push_if_not_accepted_A", "push_after_stem_A", "push_logits_after_stem_A", "wins_after_stem_A", "grip_unasked_B",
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
        print(f"\nfor E01: rate {c['lr']:g}; least push {c['least']!r}; ten percent less push would cost group A {100 * c['band']:.1f} of 100 first tokens")
        print(f"  every prompt is accepted by the untrained model in at least {c['untrained_lowest_prompt']:.1%}; pipeline checked on {c['pipeline_checked_on']}")
        for n, x in c["lines"].items():
            print(f"  {n}", "  ".join(f"{k} {v}" if isinstance(v, int) else f"{k} {v:.3f}" for k, v in x.items()))


if __name__ == "__main__":
    main()
