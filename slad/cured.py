"""E03: numbers and verdicts for the two trainings with practice in reading. Pure Python, no model.

    python -m slad.cured --data WORK_E03 --runs RUNS_E03 --e01-data WORK --e01 RUNS_E01 --card cards/E03.json [--out summary.json]

Without --card, --lines names the lines and there are only tables. The untrained model and the training without practice come from E01.
"""
import argparse
import json
import pathlib

from .analyse import MIN_LINES, ROTATION, grade, interval, line_numbers, mean, parse_lines, problems, ratio, scores, whole_rotations
from .build_cure import ARMS
from .rescued import verdicts
from .shared import checksums, write

STEPS, CONTROL = 648, "fixed"
PRICES = ("recall_C", "recall_B", "after_another_fact", "after_a_helper", "corrections_A", "far", "reading")
LEVEL = 1 - 0.05 / 3                    # each arm against the middle, and the arms against each other


def for_the_rule(n):
    """The numbers of the rule, from everything reported about a line. All that can be are about C, which is trained alike everywhere."""
    return {"corrections": n["accept_C"], "recall_C": n["recall_C"], "recall_B": n["recall_B"], "after_another_fact": n["recall_beside_update_C"],
            "after_a_helper": n["recall_beside_helper_C"], "corrections_A": n["accept_A"], "far": n["far"], "reading": n["reading"]}


def decide(table):
    """table: line -> untrained, fixed, read, conflict -> numbers of the rule."""
    found = verdicts({line: {"plain" if arm == CONTROL else arm: v for arm, v in t.items()} for line, t in table.items()}, ARMS, PRICES, LEVEL)
    ahead = interval((t["conflict"]["corrections"] - t["read"]["corrections"] for t in table.values()), LEVEL)
    found["conflict - read"] = {"verdict": "CONFLICT IS BETTER" if ahead["low"] > 0 else "READ IS BETTER" if ahead["high"] < 0 else "NO DIFFERENCE SHOWN",
                                "corrections": ahead}
    return found


def signals(table):
    """What practice does to the scores of corrected C facts at the first token (95% intervals): the signal of the correction, its strongest
    rival, and the lead of the stored value. None where a line has no names that can be told apart."""
    out = {}

    def put(name, how, pairs):
        pairs = [(x, y) for x, y in pairs]
        out[name] = None if any(v is None for p in pairs for v in p) else how(pairs)
    for arm in ARMS:
        for key in ("push_C", "push_A", "push_logits_C"):
            put(f"{arm} / {CONTROL}, {key}", ratio, ((n[arm].get(key), n[CONTROL].get(key)) for n in table.values()))
        for key in ("push_C", "rival_C", "grip_C", "suppressed_C", "push_beyond_bait_C", "push_logits_C", "rival_logits_C"):
            put(f"{arm} - {CONTROL}, {key}", lambda p: interval(x - y for x, y in p), ((n[arm].get(key), n[CONTROL].get(key)) for n in table.values()))
    for arm in (CONTROL, *ARMS):
        put(f"{arm}, push_C / push_A", ratio, ((n[arm].get("push_C"), n[arm].get("push_A")) for n in table.values()))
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
    settings, hashes = (card["settings"], card["data"]) if card else (None, None)
    wrong = problems(a.data, a.runs, lines, [STEPS], ARMS, settings, hashes)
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
    table = {}
    for n in lines:
        base = grade(a.data / n, a.e01 / CONTROL / n, 0), scores(a.data / n, a.e01 / CONTROL / n, 0)
        right = frozenset(r["id"] for r in base[0] if r["test"] == "read" and r["class"] == "right")
        table[n] = {"untrained": line_numbers(*base, right)}
        for arm, run in ((CONTROL, a.e01 / CONTROL / n), *((x, a.runs / x / n) for x in ARMS)):
            table[n][arm] = line_numbers(grade(a.data / n, run, STEPS), scores(a.data / n, run, STEPS), right)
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
        print(f"{k:40s}", "not measurable" if v is None else " ".join(f"{x}={v[x]:.3f}" if v[x] is not None else f"{x}=-" for x in ("mean", "low", "high")))
    if a.out:
        write(a.out, json.dumps({"verdicts": found, "signals": signal, "per_line": table}, default=float, indent=1) + "\n")


if __name__ == "__main__":
    main()
