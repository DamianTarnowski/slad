"""Tables of E00b: base acceptance per prompt, then recall and what is left of reading the conversation at every tried rate.

    python -m slad.calibration --data work --runs work/e00b --lines 101,102

RUNS holds result.json of the driver, <base>/line-101/answers-0.jsonl and lr-<rate>/line-101/answers-648.jsonl. At the end stand the numbers that
E01 takes over: the chosen rate, the least signal and what ten percent of the push mean.
"""
import argparse
import collections
import contextlib
import json
import pathlib
import tempfile
from fractions import Fraction

from . import build, wording, world
from .analyse import MIN_AGREEMENT, PLAIN, grade, line_numbers, mean, parse_lines, plan_flaws, plans, scores, settings_of, training_flaws
from .e00b import GRID, LINES, START, differ, pick, search
from .shared import checksums, code_id, fingerprint, read

CHECKS = 9          # so many results slad/check.py writes down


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


@contextlib.contextmanager
def lines_with(system, q1, q2, say, lines):
    """The lines as they were built with these wordings."""
    was = world.SYSTEM, dict(world.TEST_QUESTIONS), world.SAYBACK
    try:
        world.SYSTEM, world.SAYBACK = system, say
        world.TEST_QUESTIONS.update(q1=q1, q2=q2)
        with tempfile.TemporaryDirectory() as tmp:
            for n in lines:
                build.build(int(n[-3:]), tmp)
            yield pathlib.Path(tmp)
    finally:
        world.SYSTEM, world.SAYBACK = was[0], was[2]
        world.TEST_QUESTIONS.update(was[1])


def wordings(runs, data, lines, records):
    """Step 1 once more, from the answers: the order of the questions, every pair that was tried, and the pair that the rule takes. Adds the records of
    the untrained model. Returns its folder, the wordings, and the lowest share of accepted corrections of every question that was tried."""
    c = json.loads((runs / "choice.json").read_text(encoding="utf-8"))
    if c != wording.choose(read(runs / "wording.jsonl"), data / lines[0], show=lambda *_: None):
        raise SystemExit("step 1 of E00b: system prompt or order of the questions do not follow from their first trial")

    def ask(pair):
        lowest = [Fraction(1), Fraction(1)]
        with lines_with(c["system"], *(c["questions"][k] for k in pair), c["say"], lines) as built:
            for n in lines:
                name = f"base-{pair[0]}{pair[1]}/{n}"
                records[name] = checked(runs / name, built / n, [0])
                rows = [r for r in grade(built / n, runs / name, 0) if r["test"] == "corr"]
                for prompt in {(r["place"], r["word"], r["q"]) for r in rows}:
                    mine, i = [r["class"] == "new" for r in rows if (r["place"], r["word"], r["q"]) == prompt], ("q1", "q2").index(prompt[2])
                    lowest[i] = min(lowest[i], Fraction(sum(mine), len(mine)))
        return lowest
    pair, seen = pick(len(c["questions"]), ask)
    if pair is None:
        raise SystemExit("step 1 of E00b: the untrained model accepts too few corrections in one of the prompts")
    trial = json.loads((runs / wording.RECORD).read_text(encoding="utf-8"))
    if odd := {k for r in records.values() for k in differ(trial, r)} | {n for n, h in code_id(trial["engine"], "wording.py").items() if trial["code"].get(n) != h}:
        raise SystemExit(f"step 1 of E00b: the wordings were chosen with other things than are used now: {', '.join(sorted(odd))}")
    return f"base-{pair[0]}{pair[1]}", {"system": c["system"], **{q: c["questions"][k] for q, k in zip(("q1", "q2"), pair)}, "say": c["say"]}, {
        c["questions"][k]: float(v) for k, v in seen.items()}


def chosen(runs, data, lines=LINES):
    """What E00b hands over to E01. Nothing is taken on trust: every step of the card is repeated from the raw answers. The files must be those of finished
    trainings, all runs that a choice rests on must have the same setting apart from the rate, the check of the pipeline must have been passed by the first
    training as it is now, the rules must choose the wordings and the rate that the driver wrote down, and the wordings must still be the same.

    least: the least push that counts, a quarter of the mean in group A. band: the share of all first tokens that group A would lose if its push were ten
    percent smaller."""
    result, found, records = json.loads((runs / "result.json").read_text(encoding="utf-8")), {}, {}
    base, words, lowest = wordings(runs, data, lines, records)
    if base != result["base"]:
        raise SystemExit("the rules of E00b do not choose the wordings of the folder that stands in result.json")
    if words != {"system": world.SYSTEM, **world.TEST_QUESTIONS, "say": world.SAYBACK}:
        raise SystemExit("the wordings are not those that E00b has chosen")

    def rate(i):
        done = at_rate(runs, data, GRID[i], lines)
        records.update({f"lr-{GRID[i]:g}/{n}": s for n, (s, _) in done.items()})
        found[i] = [n for _, n in done.values()]
        return tuple(sum(n[k] for n in found[i]) / len(lines) for k in ("recall_B", "recall_C", "accept_A"))
    i, note, _ = search(rate)
    if (None if i is None else GRID[i], note) != (result["lr"], result["note"]):
        raise SystemExit("the rules of E00b do not choose the rate that stands in result.json")
    if i is None:
        raise SystemExit("no learning rate passed the rules of E00b")
    stats, t = [records[f"lr-{GRID[i]:g}/{n}"] for n in lines], found[i]
    same = lambda s: {k: v for k, v in settings_of(s).items() if k != "lr"}
    if odd := [name for name, s in records.items() if same(s) != same(stats[0])]:
        raise SystemExit(f"not all runs of the calibration had the same settings: {', '.join(odd)}")
    first = f"lr-{GRID[START]:g}/{lines[0]}"
    check = json.loads((runs / "checked.json").read_text(encoding="utf-8")) if (runs / "checked.json").exists() else {"results": []}
    if len(check["results"]) != CHECKS or not all(ok is True for _, ok, _ in check["results"]) or (check["run"], check["record"]) != (first, fingerprint(runs / first / "stat.json")):
        raise SystemExit(f"step 2 of E00b: {first} as it is now has not passed the check of the pipeline")
    with lines_with(*(words[k] for k in ("system", "q1", "q2", "say")), lines) as built:
        for n, s in zip(lines, stats):
            if checksums(built / n) != s["data"]:
                raise SystemExit(f"{n}: facts or tests have changed since the calibration")
    over = lambda f: float(mean(f(x) for x in t))
    if mean(x["agreement_strict_A"] for x in t) < MIN_AGREEMENT:
        raise SystemExit("step 5 of E00b: the first token does not tell whether a correction is accepted")
    return {"lr": GRID[i], "stat": stats[0], "least": over(lambda x: x["push_A"]) / 4, "band": over(lambda x: x["wins_A"] - x["wins_A_with_push_down_10pct"]),
            "untrained_lowest_prompt": lowest, "pipeline_checked_on": first, "runs": sorted(records),
            "lines": {n: {**{k: float(x[k]) for k in ("recall_B", "recall_C", "accept_A", "pairs_A", "opens_with_a_name_A", "agreement_A", "agreement_strict_A", "push_A")},
                          **counts(data / n, x)} for n, x in zip(lines, t)}}


def scored_as_planned(tok, runs, data, names):
    """Stops if the scores of one of these runs were taken for other names than the tokenizer and the tests ask for. LEAST rests on them."""
    plan = plans(tok, data, sorted({name.split("/")[1] for name in names}), ["mix"], [0, 648])["mix"]
    for name in names:
        if wrong := plan_flaws(runs / name, plan[name.split("/")[1]], [0 if name.startswith("base-") else 648]):
            raise SystemExit(f"{name}: {', '.join(wrong)}")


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
        print("  lowest share that the untrained model accepts in a prompt:", "; ".join(f"{q!r} {v:.1%}" for q, v in c["untrained_lowest_prompt"].items()))
        print(f"  pipeline checked on {c['pipeline_checked_on']}; the choice rests on {', '.join(c['runs'])}")
        for n, x in c["lines"].items():
            print(f"  {n}", "  ".join(f"{k} {v}" if isinstance(v, int) else f"{k} {v:.3f}" for k, v in x.items()))


if __name__ == "__main__":
    main()
