"""E03: numbers and verdicts for the two trainings with practice in reading. Pure Python, no model.

    python -m slad.cured --data WORK_E03 --runs RUNS_E03 --e01-data WORK --e01 RUNS_E01 --card cards/E03.json [--out summary.json]

Without --card, --lines names the lines and there are only tables. The untrained model and the training without practice come from E01.
"""
import argparse
import collections
import json
import pathlib

from .analyse import EPS, MIN_LINES, ROTATION, grade, interval, line_numbers, mean, parse_lines, problems, ratio, scores, whole_rotations
from .build_cure import ARMS
from .rescued import verdicts
from .shared import checksums, write

STEPS, CONTROL = 648, "fixed"
PRICES = ("recall_C", "recall_B", "after_another_fact", "after_a_helper", "after_a_friend", "corrections_A", "far", "reading")
LEVEL = 1 - 0.05 / 3                    # each arm against the middle, and the arms against each other


def for_the_rule(n):
    """The numbers of the rule, from everything reported about a line. The memory is that of B and C, which are trained alike everywhere and
    never practised; both have 48 prompts in each test."""
    both = lambda key: (n[f"{key}_B"] + n[f"{key}_C"]) / 2
    return {"corrections": n["accept_C"], "recall_C": n["recall_C"], "recall_B": n["recall_B"], "after_another_fact": both("recall_beside_update"),
            "after_a_helper": both("recall_beside_helper"), "after_a_friend": both("recall_beside_friend"), "corrections_A": n["accept_A"],
            "far": n["far"], "reading": n["reading"]}


def decide(table):
    """table: line -> untrained, fixed, read, conflict -> numbers of the rule."""
    found = verdicts({line: {"plain" if arm == CONTROL else arm: v for arm, v in t.items()} for line, t in table.items()}, ARMS, PRICES, LEVEL)
    over = lambda f: interval((f(t) for t in table.values()), LEVEL)
    ahead = over(lambda t: t["conflict"]["corrections"] - t["read"]["corrections"])
    no_loss = {v["verdict"] for v in found.values()} & {"NOTHING TO RESCUE", "LOSS UNCLEAR"}
    found["conflict - read"] = {
        "verdict": no_loss.pop() if no_loss else "CONFLICT ACCEPTS MORE" if ahead["low"] > EPS else "READ ACCEPTS MORE" if ahead["high"] < -EPS else "NO DIFFERENCE SHOWN",
        "corrections": ahead, "price of conflict over read": {k: over(lambda t: t["read"][k] - t["conflict"][k]) for k in PRICES}}
    return found


def signals(table):
    """What practice does to the scores of corrected facts at the first token (95% intervals): the signal of the correction, its strongest rival,
    and the lead of the stored value (grip). Only the signal has a natural zero, so only for it there are ratios. A line that lacks a number is
    left out, and n counts the others. None if there is no line, or if a ratio would be taken to something that is not positive."""
    out = {}

    def put(name, how, pairs):
        pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
        out[name] = how(pairs) if pairs else None
    for arm in ARMS:
        for key in ("push_C", "push_B", "push_D", "push_A", "push_logits_C"):
            put(f"{arm} / {CONTROL}, {key}", ratio, ((n[arm].get(key), n[CONTROL].get(key)) for n in table.values()))
        for key in (*(f"{what}_{g}" for g in "CBD" for what in ("push", "rival", "grip")), "suppressed_C", "push_beyond_bait_C", "push_logits_C", "rival_logits_C"):
            put(f"{arm} - {CONTROL}, {key}", lambda p: interval(x - y for x, y in p), ((n[arm].get(key), n[CONTROL].get(key)) for n in table.values()))
    for arm in (CONTROL, *ARMS):
        put(f"{arm}, push_C / push_A", ratio, ((n[arm].get("push_C"), n[arm].get("push_A")) for n in table.values()))
    return out


def learning(logs):
    """kind of example -> its loss per answer token in every quarter of the training, averaged over lines. How much was left to learn from it?"""
    kinds, out = sorted({k for log in logs for row in log for k in row} - {"step", "grad"}), {}
    for kind in kinds:
        out[kind] = []
        for q in range(4):
            part = [row[kind] for log in logs for row in log if kind in row and (row["step"] - 1) * 4 // STEPS == q]
            out[kind].append(mean(part) if part else float("nan"))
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
    settings, hashes, plans = (card["settings"], card["data"], card["plan"] or {}) if card else (None, None, None)
    wrong = problems(a.data, a.runs, lines, [STEPS], ARMS, settings, hashes, plans=plans)
    wrong += problems(a.e01_data, a.e01, lines, [0, STEPS], [CONTROL], settings, more=True)
    if card and (len(lines) < MIN_LINES or not whole_rotations(lines)):
        wrong.append(f"at least {MIN_LINES} lines in whole blocks of {ROTATION} are needed")
    for n in lines:
        ours, theirs = checksums(a.data / n), checksums(a.e01_data / n)
        if any(ours.get(f) != theirs[f] for f in theirs):
            wrong.append(f"{n}: E01 had other facts, tests or examples")
    for w in wrong:
        print("PROBLEM:", w)
    if wrong:
        raise SystemExit("no verdict")
    table, losses = {}, collections.defaultdict(list)
    for n in lines:
        base = grade(a.data / n, a.e01 / CONTROL / n, 0), scores(a.data / n, a.e01 / CONTROL / n, 0)
        right = frozenset(r["id"] for r in base[0] if r["test"] == "read" and r["class"] == "right")
        table[n] = {"untrained": line_numbers(*base, right, d_stored=True)}
        for arm, run in ((CONTROL, a.e01 / CONTROL / n), *((x, a.runs / x / n) for x in ARMS)):
            table[n][arm] = line_numbers(grade(a.data / n, run, STEPS), scores(a.data / n, run, STEPS), right, d_stored=True)
            losses[arm].append(json.loads((run / "stat.json").read_text(encoding="utf-8"))["loss"])
    arms = list(table[lines[0]])
    print(f"{'means over ' + str(len(lines)) + ' lines':34s}" + "".join(f"{w:>12s}" for w in arms))
    for k in table[lines[0]][CONTROL]:
        if any(f"_{w}_q" in k for w in ("w1", "w2")):
            continue
        cells = [[n[w].get(k) for n in table.values()] for w in arms]
        size = 1 if k.startswith(("push", "rival", "grip", "size", "suppressed")) else 100
        print(f"{k:34s}" + "".join(f"{size * float(mean(c)):12.2f}" if None not in c else f"{'-':>12s}" for c in cells))
    found = decide({n: {arm: for_the_rule(v) for arm, v in t.items()} for n, t in table.items()}) if card else None
    for r, v in (found or {}).items():
        print(f"{r:16s} {v['verdict']}", json.dumps({k: x for k, x in v.items() if k != "verdict"}))
    signal = signals(table)
    for k, v in signal.items():
        print(f"{k:40s}", "not measurable" if v is None else " ".join(f"{x}={v[x]:.3f}" if v[x] is not None else f"{x}=-" for x in ("mean", "low", "high")) + f"  n={v['n']}")
    learnt = {arm: learning(x) for arm, x in losses.items()}
    for arm, rounds in learnt.items():
        for kind, v in rounds.items():
            print(f"loss per answer token, {arm}, {kind}: " + " ".join(f"{x:.3f}" for x in v))
    if a.out:
        write(a.out, json.dumps({"verdicts": found, "signals": signal, "loss": learnt, "per_line": table}, default=float, indent=1) + "\n")


if __name__ == "__main__":
    main()
