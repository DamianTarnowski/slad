"""Independent paired transition and error-class recount for E03.

Uses only second/e01.py and Python's standard library; imports nothing from slad/.

    python second/cure_changes.py E01_DATA E01_RUNS E03_DATA E03_RUNS OUT.json
"""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import e01  # noqa: E402

LINES = [f"line-{i:03d}" for i in range(1, 13)]
CLASSES = ("old", "new", "shown", "crowd", "mixed", "own", "leak", "refusal", "other")
RIGHT = {"corr": "new", "irrel": "old", "helper": "old", "friend": "old"}
SPECS = (
    ("corr_C", "corr", ("C",)),
    ("irrel_BC", "irrel", ("B", "C")),
    ("helper_BC", "helper", ("B", "C")),
    ("friend_BC", "friend", ("B", "C")),
)


def line_classes(data_dir, run_dir, line, step):
    tests = {t["id"]: t for t in e01.read_rows(data_dir / line / "tests.jsonl")}
    answers = e01.read_answers(run_dir / line / f"answers-{step}.jsonl", tests)
    judge = e01.Judge(e01.read_rows(data_dir / line / "facts.jsonl"))
    return tests, {i: judge(tests[i], answers[i]) for i in tests}


def analyse(e01_data, e01_runs, e03_data, e03_runs, lines=LINES):
    e01_data, e01_runs = Path(e01_data), Path(e01_runs)
    e03_data, e03_runs = Path(e03_data), Path(e03_runs)
    out = {
        "lines": list(lines),
        "sections": {
            name: {
                "kind": kind,
                "groups": list(groups),
                "right_class": RIGHT[kind],
                "n": 0,
                "counts": {a: {c: 0 for c in CLASSES} for a in ("untrained", "fixed", "read", "conflict")},
                "transitions": {
                    pair: {"gained": 0, "lost": 0, "kept_right": 0, "stayed_wrong": 0, "matrix": {}}
                    for pair in ("fixed->read", "fixed->conflict", "read->conflict")
                },
                "mean_line_gain_rate": {},
                "mean_line_loss_rate": {},
                "mean_line_net_rate": {},
                "mean_line_gross_recovery_of_fixed_errors": {},
            }
            for name, kind, groups in SPECS
        },
        "remaining_corr_C_failures": {"read": [], "conflict": []},
        "per_line": {},
    }
    rates = {name: {p: {"g": [], "l": [], "net": [], "rec": []} for p in ("fixed->read", "fixed->conflict")}
             for name, _, _ in SPECS}

    for line in lines:
        t1, c_unt = line_classes(e01_data, e01_runs / "fixed", line, e01.UNTRAINED)
        t1b, c_fix = line_classes(e01_data, e01_runs / "fixed", line, e01.STEP)
        t3, c_read = line_classes(e03_data, e03_runs / "read", line, e01.STEP)
        t3b, c_conf = line_classes(e03_data, e03_runs / "conflict", line, e01.STEP)
        if set(t1) != set(t1b) or set(t3) != set(t3b):
            raise SystemExit(f"{line}: inconsistent test manifests")
        out["per_line"][line] = {}
        for name, kind, groups in SPECS:
            ids = sorted(i for i, t in t1.items() if t["test"] == kind and t.get("group") in groups)
            t3_ids = sorted(i for i, t in t3.items() if t["test"] == kind and t.get("group") in groups)
            if ids != t3_ids:
                raise SystemExit(f"{line}/{name}: asymmetric test sets ({len(ids)} vs {len(t3_ids)})")
            if not ids:
                raise SystemExit(f"{line}/{name}: empty test set")
            for i in ids:
                for field in ("test", "group", "slot", "place", "word", "q", "old", "new", "shown"):
                    if t3[i].get(field) != t1[i].get(field):
                        raise SystemExit(f"{line}/{name}: field mismatch ({field}) on {i}")
            sec = out["sections"][name]
            sec["n"] += len(ids)
            right = RIGHT[kind]
            lc = {a: {c: 0 for c in CLASSES} for a in ("untrained", "fixed", "read", "conflict")}
            lt = {p: {"gained": 0, "lost": 0, "kept_right": 0, "stayed_wrong": 0}
                  for p in ("fixed->read", "fixed->conflict", "read->conflict")}
            for i in ids:
                row = {"untrained": c_unt[i], "fixed": c_fix[i], "read": c_read[i], "conflict": c_conf[i]}
                for a, c in row.items():
                    sec["counts"][a][c] += 1
                    lc[a][c] += 1
                if name == "corr_C":
                    for a in ("read", "conflict"):
                        if row[a] != right:
                            out["remaining_corr_C_failures"][a].append(
                                {"line": line, "id": i, "class": row[a], "fixed_class": row["fixed"], "untrained_class": row["untrained"]}
                            )
                for p, a, b in (("fixed->read", "fixed", "read"), ("fixed->conflict", "fixed", "conflict"), ("read->conflict", "read", "conflict")):
                    tr = sec["transitions"][p]
                    key = f"{row[a]}->{row[b]}"
                    tr["matrix"][key] = tr["matrix"].get(key, 0) + 1
                    ra, rb = row[a] == right, row[b] == right
                    if not ra and rb:
                        tr["gained"] += 1
                        lt[p]["gained"] += 1
                    elif ra and not rb:
                        tr["lost"] += 1
                        lt[p]["lost"] += 1
                    elif ra and rb:
                        tr["kept_right"] += 1
                        lt[p]["kept_right"] += 1
                    else:
                        tr["stayed_wrong"] += 1
                        lt[p]["stayed_wrong"] += 1
            out["per_line"][line][name] = {"n": len(ids), "counts": lc, "transitions": lt}
            n = len(ids)
            for p in ("fixed->read", "fixed->conflict"):
                g, lo, sw = lt[p]["gained"], lt[p]["lost"], lt[p]["stayed_wrong"]
                rates[name][p]["g"].append(g / n if n else 0.0)
                rates[name][p]["l"].append(lo / n if n else 0.0)
                rates[name][p]["net"].append((g - lo) / n if n else 0.0)
                if g + sw > 0:
                    rates[name][p]["rec"].append(g / (g + sw))

    for name, _, _ in SPECS:
        sec = out["sections"][name]
        for p in ("fixed->read", "fixed->conflict", "read->conflict"):
            sec["transitions"][p]["matrix"] = dict(sorted(sec["transitions"][p]["matrix"].items()))
            sec["transitions"][p]["net"] = sec["transitions"][p]["gained"] - sec["transitions"][p]["lost"]
        for p in ("fixed->read", "fixed->conflict"):
            r = rates[name][p]
            sec["mean_line_gain_rate"][p] = sum(r["g"]) / len(r["g"]) if r["g"] else None
            sec["mean_line_loss_rate"][p] = sum(r["l"]) / len(r["l"]) if r["l"] else None
            sec["mean_line_net_rate"][p] = sum(r["net"]) / len(r["net"]) if r["net"] else None
            sec["mean_line_gross_recovery_of_fixed_errors"][p] = {
                "mean_over_lines_with_errors": sum(r["rec"]) / len(r["rec"]) if r["rec"] else None,
                "lines_with_errors": len(r["rec"]),
            }
    for a in ("read", "conflict"):
        out["remaining_corr_C_failures"][a].sort(key=lambda r: (r["line"], r["id"]))
    return out


def main():
    if len(sys.argv) != 6:
        raise SystemExit(__doc__)
    e01_data, e01_runs, e03_data, e03_runs, out_json = sys.argv[1:]
    data = analyse(e01_data, e01_runs, e03_data, e03_runs)
    Path(out_json).write_text(json.dumps(data, indent=1, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
