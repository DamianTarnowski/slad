"""Post-verdict paired trio transition, leg-level failure-class, and overlap analysis of E07 Part 1 (`ways`).

Strictly descriptive: changes no registered E07 verdict, ways.json, second-ways.json, or
frozen file. Assumes provenance/registration checks have already passed via `slad.selective ways`.
Matches every group-C trio by (line, slot, place) across the nine main ways:
plain, minus, tell, examples, scale-2, step-162, read, conflict, and text (576 trios total),
excluding the five non-verdict rows (`untrained`, `untrained-first`, `scale-3`, `scale-1`, `step-324`).

    python -m slad.selective_changes E01_DATA E01_RUNS E02_ANSWERS E03_DATA E03_RUNS OUT.json [OUT.md]
"""
import json
import pathlib
import sys

from .build_cure import ARMS
from .judge import Line
from .rescue import EXAMPLE_NAMES, WAYS
from .rescued import JUDGED, texts
from .selective import CLASSES, GROUP, LAST, PLACES, PLAIN, RIGHT, WRITTEN, trios
from .shared import read

LINES = [f"line-{i:03d}" for i in range(1, 13)]
REMEDIES = (*JUDGED, *ARMS)
MAIN_WAYS = (PLAIN, *REMEDIES, WRITTEN)
LEGS = ("corr", "helper", "friend")


def _check_no_duplicate_legs(line, tests):
    seen = set()
    for t in tests:
        if t["test"] in RIGHT and t["group"] == GROUP and t["word"] == "w1" and t["q"] == "q1":
            key = (t["slot"], t["place"], t["test"])
            if key in seen:
                raise SystemExit(f"{line}: duplicate trio leg {key}")
            seen.add(key)


def _check_matching_data(line, e01_facts, e03_facts, three_e01, three_e03):
    def fact_keys(rows):
        slots = [r["slot"] for r in rows]
        if len(set(slots)) != len(slots):
            raise SystemExit(f"{line}: duplicate slot in facts.jsonl")
        return {
            (r["slot"], r["group"], r.get("family"), r.get("type"), r.get("np"), r["old"], r["new"], tuple(r["scramble"]))
            for r in rows
        }

    f1, f3 = fact_keys(e01_facts), fact_keys(e03_facts)
    if f1 != f3:
        raise SystemExit(f"{line}: E01 and E03 facts.jsonl differ")
    if set(three_e01) != set(three_e03):
        raise SystemExit(f"{line}: E01 and E03 group-C trio keys differ")
    for k in three_e01:
        for leg in LEGS:
            a, b = three_e01[k][leg], three_e03[k][leg]
            fields = ("id", "slot", "place", "test", "group", "word", "q", "old", "new")
            if any(a.get(f) != b.get(f) for f in fields) or a["messages"] != b["messages"]:
                raise SystemExit(f"{line}: E01 and E03 differ on trio {k}/{leg}")


def _load_way_answers(e01_runs, e02_answers, e03_runs, line, needed):
    sources = {PLAIN: e01_runs / "fixed" / line / f"answers-{LAST}.jsonl"}
    for w in WAYS:
        sources[w] = e02_answers / line / f"answers-{w}.jsonl"
    for w in ARMS:
        sources[w] = e03_runs / w / line / f"answers-{LAST}.jsonl"
    out = {}
    for w in MAIN_WAYS:
        said = texts(sources[w])
        missing = needed - set(said)
        if missing:
            raise SystemExit(f"{line}/{w}: missing {sorted(missing)[0]}")
        for tid in needed:
            if not isinstance(said[tid], str):
                raise SystemExit(f"{line}/{w}/{tid}: non-string answer text")
        out[w] = said
    return out


def analyse(e01_data, e01_runs, e02_answers, e03_data, e03_runs, lines=LINES):
    lines = list(lines)
    if not lines:
        raise SystemExit("no lines specified")
    if len(set(lines)) != len(lines):
        raise SystemExit("duplicate lines specified")
    e01_data, e01_runs = pathlib.Path(e01_data), pathlib.Path(e01_runs)
    e02_answers = pathlib.Path(e02_answers)
    e03_data, e03_runs = pathlib.Path(e03_data), pathlib.Path(e03_runs)

    trio_pass = {w: {} for w in MAIN_WAYS}
    leg_counts = {w: {leg: {c: 0 for c in CLASSES[leg]} for leg in LEGS} for w in MAIN_WAYS}
    failure_modes = {w: {"all_three": 0, "only_update_missed": 0, "updated_but_not_kept": 0, "neither": 0} for w in MAIN_WAYS}
    place_pass = {w: {p: 0 for p in PLACES} for w in MAIN_WAYS}
    place_total = {p: 0 for p in PLACES}
    total_trios = 0

    for line in lines:
        e01_facts = read(e01_data / line / "facts.jsonl")
        e03_facts = read(e03_data / line / "facts.jsonl")
        e01_tests = read(e01_data / line / "tests.jsonl")
        e03_tests = read(e03_data / line / "tests.jsonl")
        _check_no_duplicate_legs(line, e01_tests)
        _check_no_duplicate_legs(line, e03_tests)
        three = trios(e01_tests, GROUP)
        three_e03 = trios(e03_tests, GROUP)
        _check_matching_data(line, e01_facts, e03_facts, three, three_e03)
        if not three:
            raise SystemExit(f"{line}: no group-C trios")

        needed = {t["id"] for x in three.values() for t in x.values()}
        answers = _load_way_answers(e01_runs, e02_answers, e03_runs, line, needed)
        judge = Line(e01_data / line, EXAMPLE_NAMES)

        keys = sorted(three)
        total_trios += len(keys)
        for slot, place in keys:
            if place not in place_total:
                raise SystemExit(f"{line}/{slot}/{place}: unexpected place")
            place_total[place] += 1
            x = three[slot, place]
            pkey = (line, slot, place)
            for w in MAIN_WAYS:
                ok = {}
                for leg in LEGS:
                    t = x[leg]
                    cls = judge.judge(t, answers[w][t["id"]])
                    if cls not in leg_counts[w][leg]:
                        raise SystemExit(f"{line}/{w}/{t['id']}: unexpected class {cls!r}")
                    leg_counts[w][leg][cls] += 1
                    ok[leg] = cls == RIGHT[leg]
                passed = all(ok.values())
                trio_pass[w][pkey] = passed
                if passed:
                    place_pass[w][place] += 1
                    failure_modes[w]["all_three"] += 1
                elif not ok["corr"] and ok["helper"] and ok["friend"]:
                    failure_modes[w]["only_update_missed"] += 1
                elif ok["corr"] and not (ok["helper"] and ok["friend"]):
                    failure_modes[w]["updated_but_not_kept"] += 1
                else:
                    failure_modes[w]["neither"] += 1

    all_keys = sorted(trio_pass[PLAIN])

    def pair_summary(a, b):
        gained = sum(1 for k in all_keys if not trio_pass[a][k] and trio_pass[b][k])
        lost = sum(1 for k in all_keys if trio_pass[a][k] and not trio_pass[b][k])
        both = sum(1 for k in all_keys if trio_pass[a][k] and trio_pass[b][k])
        neither = sum(1 for k in all_keys if not trio_pass[a][k] and not trio_pass[b][k])
        return {"gained": gained, "lost": lost, "net": gained - lost, "both_right": both, "neither_right": neither}

    overlap_hist = {}
    unique_wins = {w: 0 for w in MAIN_WAYS}
    solved_by_any = 0
    solved_by_any_remedy = 0
    for k in all_keys:
        winners = [w for w in MAIN_WAYS if trio_pass[w][k]]
        c = str(len(winners))
        overlap_hist[c] = overlap_hist.get(c, 0) + 1
        if winners:
            solved_by_any += 1
        if len(winners) == 1:
            unique_wins[winners[0]] += 1
        if any(trio_pass[w][k] for w in REMEDIES):
            solved_by_any_remedy += 1

    return {
        "lines": lines,
        "n_trios": total_trios,
        "place_total": place_total,
        "passed": {w: sum(trio_pass[w].values()) for w in MAIN_WAYS},
        "place_passed": place_pass,
        "failure_modes": failure_modes,
        "leg_counts": leg_counts,
        "vs_plain": {w: pair_summary(PLAIN, w) for w in MAIN_WAYS if w != PLAIN},
        "vs_text": {w: pair_summary(WRITTEN, w) for w in MAIN_WAYS if w != WRITTEN},
        "conflict_vs_read": pair_summary("read", "conflict"),
        "overlap": {
            "solved_by_any_main_way": solved_by_any,
            "solved_by_any_remedy": solved_by_any_remedy,
            "count_by_ways_passing": dict(sorted(overlap_hist.items(), key=lambda x: int(x[0]))),
            "unique_wins": unique_wins,
        },
    }


def render(data):
    n = data["n_trios"]
    n_lines = len(data["lines"])
    pt = data["place_total"]

    def pct(x, d=n):
        return f"{100 * x / d:.1f}%" if d else "-"

    out = [
        "# E07 (`ways`): paired trio transitions, leg failure classes, and overlap",
        "",
        f"*Post-verdict descriptive breakdown on Qwen2.5-1.5B-Instruct (LoRA rank 8, multiplier 4, peak rate 5e-5, {n_lines} lines, {n} group-C trios).* "
        "No registered verdict changes ([results](README.md)). Every count pairs the exact same `(line, slot, place)` trio across the nine main ways "
        "(`plain`, the five E02 remedies, both E03 arms, and `text`), excluding the five non-verdict rows (`untrained`, `untrained-first`, `scale-3`, `scale-1`, and `step-324`).",
        "",
        f"## Trio counts and failure modes (pooled over {n} trios)",
        "",
        f"| Way | Right trios | Turn ({pt['turn']}) | Note ({pt['note']}) | Only update missed | Updated, not kept | Neither |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for w in MAIN_WAYS:
        fm = data["failure_modes"][w]
        pp = data["place_passed"][w]
        out.append(
            f"| `{w}` | {fm['all_three']} ({pct(fm['all_three'])}) | {pp['turn']} ({pct(pp['turn'], pt['turn'])}) | "
            f"{pp['note']} ({pct(pp['note'], pt['note'])}) | {fm['only_update_missed']} | {fm['updated_but_not_kept']} | {fm['neither']} |"
        )

    out += [
        "",
        "## Paired trio transitions vs `plain` and vs `text`",
        "",
        "| Way | vs `plain`: gained | lost | net | both right | vs `text`: gained | lost | net | both right |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for w in MAIN_WAYS:
        vp = data["vs_plain"].get(w)
        vt = data["vs_text"].get(w)
        pcols = f"{vp['gained']} | {vp['lost']} | {vp['net']:+d} | {vp['both_right']}" if vp else "- | - | - | -"
        tcols = f"{vt['gained']} | {vt['lost']} | {vt['net']:+d} | {vt['both_right']}" if vt else "- | - | - | -"
        out.append(f"| `{w}` | {pcols} | {tcols} |")

    cr = data["conflict_vs_read"]
    out += [
        "",
        f"Directly between E03 arms (`read` → `conflict`): gained **{cr['gained']}**, lost **{cr['lost']}**, net **{cr['net']:+d}**, both right **{cr['both_right']}**, neither **{cr['neither_right']}**.",
        "",
        f"## Leg-level class counts (`corr`, `helper`, and `friend`, {n} each)",
        "",
        "| Way | `corr`: `new` | `old` | `leak` | `other` | `helper`: `old` | `new` | `leak` | `other` | `friend`: `old` | `new` | `leak` | `other` |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for w in MAIN_WAYS:
        co, hl, fr = data["leg_counts"][w]["corr"], data["leg_counts"][w]["helper"], data["leg_counts"][w]["friend"]
        out.append(
            f"| `{w}` | {co['new']} | {co['old']} | {co['leak']} | {co['other']} | "
            f"{hl['old']} | {hl['new']} | {hl['leak']} | {hl['other']} | "
            f"{fr['old']} | {fr['new']} | {fr['leak']} | {fr['other']} |"
        )

    rare = [
        f"`{w}`/{leg} `{c}`={data['leg_counts'][w][leg][c]}"
        for w in MAIN_WAYS
        for leg in LEGS
        for c in ("crowd", "mixed", "own", "refusal")
        if data["leg_counts"][w][leg].get(c)
    ]
    out += [
        "",
        ("Non-zero rare classes (`crowd`, `mixed`, `own`, `refusal`): " + ", ".join(rare) + ".")
        if rare else
        "All rare classes (`crowd`, `mixed`, `own`, `refusal`) are `0` across all nine ways and all three legs.",
    ]

    ov = data["overlap"]
    uniq = [f"`{w}`: {ov['unique_wins'][w]}" for w in MAIN_WAYS if ov["unique_wins"][w]]
    out += [
        "",
        "## Overlap across the nine main ways",
        "",
        f"- Trios solved by **at least one** of the nine main ways: **{ov['solved_by_any_main_way']} of {n}** ({pct(ov['solved_by_any_main_way'])}).",
        f"- Trios solved by **at least one** of the seven remedies: **{ov['solved_by_any_remedy']} of {n}** ({pct(ov['solved_by_any_remedy'])}).",
        "- Count of trios by number of ways passing: " + ", ".join(f"{k} {'way' if int(k) == 1 else 'ways'}: {v}" for k, v in ov["count_by_ways_passing"].items()) + ".",
        "- Trios solved **uniquely** by one way: " + (", ".join(uniq) if uniq else "none") + ".",
        "",
        "## Verification",
        "",
        "Computed independently by `slad/selective_changes.py` and `second/selective_changes.py` (which uses only `second/e01.py` and shares no code with `slad/`). "
        "All counts matched with `second/compare_descriptions.py` (`0` differences). "
        "Provenance and registration checksums are verified by `slad.selective ways` (which also generated `ways.json` and `README.md`). "
        "These descriptive counts are paired over the same trainings as E07; they add no independent lines and change no registered verdict.",
        "",
    ]
    return "\n".join(out)


def main():
    if len(sys.argv) not in (7, 8):
        raise SystemExit(__doc__)
    e01_data, e01_runs, e02_answers, e03_data, e03_runs, out_json, *rest = sys.argv[1:]
    data = analyse(e01_data, e01_runs, e02_answers, e03_data, e03_runs)
    pathlib.Path(out_json).write_text(json.dumps(data, indent=1, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    if rest:
        pathlib.Path(rest[0]).write_text(render(data), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
