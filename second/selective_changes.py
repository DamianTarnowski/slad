"""Independent paired trio transition, failure-class, and overlap recount for E07 Part 1 (`ways`).

Uses only second/e01.py and Python's standard library; imports nothing from slad/.

    python second/selective_changes.py E01_DATA E01_RUNS E02_ANSWERS E03_DATA E03_RUNS OUT.json
"""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import e01  # noqa: E402

LINES = [f"line-{i:03d}" for i in range(1, 13)]
REMEDIES = ("minus", "tell", "examples", "scale-2", "step-162", "read", "conflict")
MAIN_WAYS = ("plain", *REMEDIES, "text")
E02_WAYS = ("minus", "tell", "examples", "scale-2", "step-162", "text")
LEGS = ("corr", "helper", "friend")
RIGHT = {"corr": "new", "helper": "old", "friend": "old"}
LEG_CLASSES = {
    "corr": ("new", "mixed", "old", "own", "leak", "refusal", "other"),
    "helper": ("old", "crowd", "new", "mixed", "own", "leak", "refusal", "other"),
    "friend": ("old", "crowd", "new", "mixed", "own", "leak", "refusal", "other"),
}
E02_EXAMPLE_NAMES = ("Lysander", "Hortense")


def read_subset(path, wanted):
    """Read answers for wanted IDs; stop on duplicates, missing IDs, or non-string text."""
    seen, found = set(), {}
    for row in e01.read_rows(path):
        i = row["id"]
        if i in seen:
            raise SystemExit(f"{path}: duplicate answer {i}")
        seen.add(i)
        if i in wanted:
            if not isinstance(row.get("text"), str):
                raise SystemExit(f"{path}: missing text for {i}")
            found[i] = row["text"]
    missing = set(wanted) - set(found)
    if missing:
        raise SystemExit(f"{path}: missing answer {sorted(missing)[0]}")
    return found


def build_trios(tests, line):
    out = {}
    for t in tests:
        if t["test"] in RIGHT and t.get("group") == "C" and t["word"] == "w1" and t["q"] == "q1":
            slot_map = out.setdefault((t["slot"], t["place"]), {})
            if t["test"] in slot_map:
                raise SystemExit(f"{line}: duplicate trio leg {(t['slot'], t['place'], t['test'])}")
            slot_map[t["test"]] = t
    for k, three in out.items():
        if set(three) != set(RIGHT):
            raise SystemExit(f"{line}/{k}: incomplete trio")
        if len({t["messages"][-1]["content"] for t in three.values()}) != 1 or len({(t["new"], t["old"]) for t in three.values()}) != 1:
            raise SystemExit(f"{line}/{k}: inconsistent trio")
    return out


def check_matching_data(line, e01_facts, e03_facts, three_e01, three_e03):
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


def analyse(e01_data, e01_runs, e02_answers, e03_data, e03_runs, lines=LINES):
    lines = list(lines)
    if not lines:
        raise SystemExit("no lines specified")
    if len(set(lines)) != len(lines):
        raise SystemExit("duplicate lines specified")
    e01_data, e01_runs = Path(e01_data), Path(e01_runs)
    e02_answers = Path(e02_answers)
    e03_data, e03_runs = Path(e03_data), Path(e03_runs)

    trio_pass = {w: {} for w in MAIN_WAYS}
    leg_counts = {w: {leg: {c: 0 for c in LEG_CLASSES[leg]} for leg in LEGS} for w in MAIN_WAYS}
    failure_modes = {w: {"all_three": 0, "only_update_missed": 0, "updated_but_not_kept": 0, "neither": 0} for w in MAIN_WAYS}
    place_pass = {w: {"turn": 0, "note": 0} for w in MAIN_WAYS}
    place_total = {"turn": 0, "note": 0}
    total_trios = 0

    for line in lines:
        e01_facts = e01.read_rows(e01_data / line / "facts.jsonl")
        e03_facts = e01.read_rows(e03_data / line / "facts.jsonl")
        three = build_trios(e01.read_rows(e01_data / line / "tests.jsonl"), line)
        three_e03 = build_trios(e01.read_rows(e03_data / line / "tests.jsonl"), line)
        check_matching_data(line, e01_facts, e03_facts, three, three_e03)
        if not three:
            raise SystemExit(f"{line}: no group-C trios")

        needed = {t["id"] for x in three.values() for t in x.values()}
        answers = {"plain": read_subset(e01_runs / "fixed" / line / f"answers-{e01.STEP}.jsonl", needed)}
        for w in E02_WAYS:
            answers[w] = read_subset(e02_answers / line / f"answers-{w}.jsonl", needed)
        for w in ("read", "conflict"):
            answers[w] = read_subset(e03_runs / w / line / f"answers-{e01.STEP}.jsonl", needed)

        judge = e01.Judge(e01_facts, E02_EXAMPLE_NAMES)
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
                    cls = judge(t, answers[w][t["id"]])
                    if cls not in leg_counts[w][leg]:
                        raise SystemExit(f"{line}/{w}/{t['id']}: unexpected class {cls!r}")
                    leg_counts[w][leg][cls] += 1
                    ok[leg] = cls == RIGHT[leg]
                passed = ok["corr"] and ok["helper"] and ok["friend"]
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

    all_keys = sorted(trio_pass["plain"])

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
        "vs_plain": {w: pair_summary("plain", w) for w in MAIN_WAYS if w != "plain"},
        "vs_text": {w: pair_summary("text", w) for w in MAIN_WAYS if w != "text"},
        "conflict_vs_read": pair_summary("read", "conflict"),
        "overlap": {
            "solved_by_any_main_way": solved_by_any,
            "solved_by_any_remedy": solved_by_any_remedy,
            "count_by_ways_passing": dict(sorted(overlap_hist.items(), key=lambda x: int(x[0]))),
            "unique_wins": unique_wins,
        },
    }


def main():
    if len(sys.argv) != 7:
        raise SystemExit(__doc__)
    e01_data, e01_runs, e02_answers, e03_data, e03_runs, out_json = sys.argv[1:]
    data = analyse(e01_data, e01_runs, e02_answers, e03_data, e03_runs)
    Path(out_json).write_text(json.dumps(data, indent=1, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
