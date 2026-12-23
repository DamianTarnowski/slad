"""E03: numbers and verdicts for the three trainings with extra examples. Pure Python, no model.

    python -m slad.cured --data WORK_E03 --runs RUNS_E03 --e01-data WORK --e01 RUNS_E01 --card cards/E03.json [--out summary.json]

Without --card, --lines names the lines and there are only tables. The untrained model and the training without extras come from E01.
"""
import argparse
import json
import pathlib

from .analyse import MIN_LINES, ROTATION, grade, interval, line_numbers, mean, parse_lines, problems, ratio, scores, whole_rotations
from .rescued import verdicts
from .shared import checksums, write

CURES, STEPS = ("read", "conflict"), 720
PRICES = ("recall_C", "recall_B", "after_another_fact", "corrections_A", "far", "reading")
LEVEL = 0.975                           # two cures


def for_the_rule(n):
    """The numbers of the rule, from everything reported about a line. They are about C, which never got an extra example."""
    return {"corrections": n["accept_C"], "recall_C": n["recall_C"], "recall_B": n["recall_B"],
            "after_another_fact": (n["recall_beside_update_B"] + n["recall_beside_update_C"]) / 2,
            "corrections_A": n["accept_A"], "far": n["far"], "reading": n["reading"]}


def signals(table):
    """What a cure does to the scores of corrected C facts at the first token: to the signal of the correction, and to its rival."""
    out = {}
    for arm in CURES:
        pair = lambda key: [(n[arm][key], n["filler"][key]) for n in table.values()]
        for key in ("push_C", "push_A", "push_logits_C"):
            out[f"ratio {arm} / filler, {key}"] = ratio(pair(key))
        for key in ("rival_C", "grip_C", "rival_logits_C"):
            out[f"{arm} - filler, {key}"] = interval(x - y for x, y in pair(key))
        out[f"ratio {arm}, push_C / push_A"] = ratio((n[arm]["push_C"], n[arm]["push_A"]) for n in table.values())
    return out


def main():
    ap = argparse.ArgumentParser()
    for name in ("--data", "--runs", "--e01-data", "--e01"):
        ap.add_argument(name, required=True, type=pathlib.Path)
    ap.add_argument("--card")
    ap.add_argument("--lines")
    ap.add_argument("--out")
    a = ap.parse_args()
    card = json.loads(pathlib.Path(a.card).read_text(encoding="utf-8")) if a.card else None
    lines = [f"line-{n:03d}" for n in card["lines"]] if card else parse_lines(a.lines)
    wrong = problems(a.data, a.runs, lines, [STEPS], ["filler", *CURES], *((card["settings"], card["data"]) if card else ()))
    wrong += problems(a.e01_data, a.e01, lines, [0, 648], ["fixed"], more=True)
    if card and (len(lines) < MIN_LINES or not whole_rotations(lines)):
        wrong.append(f"at least {MIN_LINES} lines in whole blocks of {ROTATION} are needed")
    for n in lines:
        ours, theirs = checksums(a.data / n), checksums(a.e01_data / n)
        if any(ours[f] != theirs[f] for f in theirs):
            wrong.append(f"{n}: E01 had other facts, tests or closed-book examples")
    for w in wrong:
        print("PROBLEM:", w)
    if wrong:
        raise SystemExit("no verdict")
    table = {}
    for n in lines:
        base = grade(a.data / n, a.e01 / "fixed" / n, 0), scores(a.data / n, a.e01 / "fixed" / n, 0)
        right = frozenset(r["id"] for r in base[0] if r["test"] == "read" and r["class"] == "right")
        table[n] = {"untrained": line_numbers(*base, right)}
        for arm, run, step in (("no extras", a.e01 / "fixed" / n, 648), *((x, a.runs / x / n, STEPS) for x in ("filler", *CURES))):
            table[n][arm] = line_numbers(grade(a.data / n, run, step), scores(a.data / n, run, step), right)
    ways = list(table[lines[0]])
    print(f"{'means over ' + str(len(lines)) + ' lines':34s}" + "".join(f"{w:>12s}" for w in ways))
    for k in table[lines[0]]["filler"]:
        if any(f"_{w}_q" in k for w in ("w1", "w2")):
            continue
        cells = [[n[w].get(k) for n in table.values()] for w in ways]
        size = 1 if k.startswith(("push", "rival", "grip", "size", "suppressed")) else 100
        print(f"{k:34s}" + "".join(f"{size * float(mean(c)):12.2f}" if None not in c else f"{'-':>12s}" for c in cells))
    found = verdicts({n: {"plain" if w == "filler" else w: for_the_rule(t[w]) for w in ("untrained", "filler", *CURES)} for n, t in table.items()},
                     CURES, PRICES, LEVEL) if card else None
    for r, v in (found or {}).items():
        print(f"{r:10s} {v['verdict']}", json.dumps({k: x for k, x in v.items() if k != "verdict"}))
    signal = signals(table)
    for k, v in signal.items():
        print(f"{k:40s}", "not measurable" if v is None else " ".join(f"{x}={v[x]:.3f}" if v[x] is not None else f"{x}=-" for x in ("mean", "low", "high")))
    if a.out:
        write(a.out, json.dumps({"verdicts": found, "signals": signal, "per_line": table}, default=float, indent=1) + "\n")


if __name__ == "__main__":
    main()
