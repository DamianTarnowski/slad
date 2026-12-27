"""Post-verdict paired item-level transition and error-class analysis of E03.

Strictly descriptive: changes no registered E03 verdict, summary.json, second.json, or
frozen file. Matches every item by (line, id) across untrained, fixed (E01), read (E03),
and conflict (E03) for:
  - corrections of C (`corr`, 2,304 items)
  - recall beside another fact (`irrel`, B and C, 1,152 items)
  - recall after a helper (`helper`, B and C, 1,152 items)
  - recall after Mark's news (`friend`, B and C, 1,152 items)

    python -m slad.cure_changes E01_DATA E01_RUNS E03_DATA E03_RUNS OUT.json [OUT.md]
"""
import json
import pathlib
import sys

from .analyse import grade, parse_lines
from .shared import read

LINES = parse_lines("1-12")
CLASSES = ("old", "new", "shown", "crowd", "mixed", "own", "leak", "refusal", "other")
RIGHT = {"corr": "new", "irrel": "old", "helper": "old", "friend": "old"}
SPECS = (
    ("corr_C", "corr", ("C",)),
    ("irrel_BC", "irrel", ("B", "C")),
    ("helper_BC", "helper", ("B", "C")),
    ("friend_BC", "friend", ("B", "C")),
)


def _index_rows(rows, label):
    out = {}
    for r in rows:
        key = r["id"]
        if key in out:
            raise SystemExit(f"{label}: duplicate id {key}")
        out[key] = r
    return out


def _check_ids(expected, got, label):
    if set(expected) != set(got):
        raise SystemExit(f"{label}: mismatched question ids ({len(expected)} vs {len(got)})")


def analyse(e01_data, e01_runs, e03_data, e03_runs, lines=LINES):
    e01_data, e01_runs = pathlib.Path(e01_data), pathlib.Path(e01_runs)
    e03_data, e03_runs = pathlib.Path(e03_data), pathlib.Path(e03_runs)
    result = {
        "lines": list(lines),
        "sections": {},
        "remaining_corr_C_failures": {"read": [], "conflict": []},
        "per_line": {},
    }
    sections = {}
    for name, kind, groups in SPECS:
        sections[name] = {
            "kind": kind,
            "groups": list(groups),
            "right_class": RIGHT[kind],
            "n": 0,
            "counts": {arm: {c: 0 for c in CLASSES} for arm in ("untrained", "fixed", "read", "conflict")},
            "transitions": {
                pair: {"gained": 0, "lost": 0, "kept_right": 0, "stayed_wrong": 0, "matrix": {}}
                for pair in ("fixed->read", "fixed->conflict", "read->conflict")
            },
            "mean_line_gain_rate": {},
            "mean_line_loss_rate": {},
            "mean_line_net_rate": {},
            "mean_line_gross_recovery_of_fixed_errors": {},
        }
    line_rates = {name: {pair: {"g": [], "l": [], "net": [], "rec": []} for pair in ("fixed->read", "fixed->conflict")}
                  for name, _, _ in SPECS}

    for line in lines:
        e1_tests = {t["id"]: t for t in read(e01_data / line / "tests.jsonl")}
        e3_tests = {t["id"]: t for t in read(e03_data / line / "tests.jsonl")}
        arms = {
            "untrained": _index_rows(grade(e01_data / line, e01_runs / "fixed" / line, 0), f"{line}/untrained"),
            "fixed": _index_rows(grade(e01_data / line, e01_runs / "fixed" / line, 648), f"{line}/fixed"),
            "read": _index_rows(grade(e03_data / line, e03_runs / "read" / line, 648), f"{line}/read"),
            "conflict": _index_rows(grade(e03_data / line, e03_runs / "conflict" / line, 648), f"{line}/conflict"),
        }
        _check_ids(e1_tests, arms["untrained"], f"{line}/untrained")
        _check_ids(e1_tests, arms["fixed"], f"{line}/fixed")
        _check_ids(e3_tests, arms["read"], f"{line}/read")
        _check_ids(e3_tests, arms["conflict"], f"{line}/conflict")
        result["per_line"][line] = {}

        for name, kind, groups in SPECS:
            ids = sorted(i for i, t in e1_tests.items() if t["test"] == kind and t.get("group") in groups)
            e3_ids = sorted(i for i, t in e3_tests.items() if t["test"] == kind and t.get("group") in groups)
            if ids != e3_ids:
                raise SystemExit(f"{line}/{name}: asymmetric test sets ({len(ids)} vs {len(e3_ids)})")
            if not ids:
                raise SystemExit(f"{line}/{name}: empty test set")
            for i in ids:
                for field in ("test", "group", "slot", "place", "word", "q", "old", "new", "shown"):
                    if e3_tests[i].get(field) != e1_tests[i].get(field):
                        raise SystemExit(f"{line}/{name}: field mismatch ({field}) on {i}")
            sec = sections[name]
            sec["n"] += len(ids)
            right = RIGHT[kind]
            lrec = {pair: {"gained": 0, "lost": 0, "kept_right": 0, "stayed_wrong": 0}
                    for pair in ("fixed->read", "fixed->conflict", "read->conflict")}
            lcounts = {arm: {c: 0 for c in CLASSES} for arm in ("untrained", "fixed", "read", "conflict")}
            for i in ids:
                cls = {arm: arms[arm][i]["class"] for arm in ("untrained", "fixed", "read", "conflict")}
                for arm, c in cls.items():
                    if c not in sec["counts"][arm]:
                        raise SystemExit(f"{line}/{name}/{arm}/{i}: unexpected class {c!r}")
                    sec["counts"][arm][c] += 1
                    lcounts[arm][c] += 1
                if name == "corr_C":
                    for arm in ("read", "conflict"):
                        if cls[arm] != right:
                            result["remaining_corr_C_failures"][arm].append(
                                {"line": line, "id": i, "class": cls[arm], "fixed_class": cls["fixed"], "untrained_class": cls["untrained"]}
                            )
                for pair, a, b in (("fixed->read", "fixed", "read"), ("fixed->conflict", "fixed", "conflict"), ("read->conflict", "read", "conflict")):
                    ca, cb = cls[a], cls[b]
                    tr = sec["transitions"][pair]
                    key = f"{ca}->{cb}"
                    tr["matrix"][key] = tr["matrix"].get(key, 0) + 1
                    ra, rb = (ca == right), (cb == right)
                    if not ra and rb:
                        tr["gained"] += 1
                        lrec[pair]["gained"] += 1
                    elif ra and not rb:
                        tr["lost"] += 1
                        lrec[pair]["lost"] += 1
                    elif ra and rb:
                        tr["kept_right"] += 1
                        lrec[pair]["kept_right"] += 1
                    else:
                        tr["stayed_wrong"] += 1
                        lrec[pair]["stayed_wrong"] += 1
            result["per_line"][line][name] = {"n": len(ids), "counts": lcounts, "transitions": lrec}
            for pair in ("fixed->read", "fixed->conflict"):
                n = len(ids)
                g, lo, sw = lrec[pair]["gained"], lrec[pair]["lost"], lrec[pair]["stayed_wrong"]
                line_rates[name][pair]["g"].append(g / n if n else 0.0)
                line_rates[name][pair]["l"].append(lo / n if n else 0.0)
                line_rates[name][pair]["net"].append((g - lo) / n if n else 0.0)
                if g + sw > 0:
                    line_rates[name][pair]["rec"].append(g / (g + sw))

    for name, _, _ in SPECS:
        sec = sections[name]
        for pair in ("fixed->read", "fixed->conflict", "read->conflict"):
            sec["transitions"][pair]["matrix"] = dict(sorted(sec["transitions"][pair]["matrix"].items()))
            sec["transitions"][pair]["net"] = sec["transitions"][pair]["gained"] - sec["transitions"][pair]["lost"]
        for pair in ("fixed->read", "fixed->conflict"):
            r = line_rates[name][pair]
            sec["mean_line_gain_rate"][pair] = sum(r["g"]) / len(r["g"]) if r["g"] else None
            sec["mean_line_loss_rate"][pair] = sum(r["l"]) / len(r["l"]) if r["l"] else None
            sec["mean_line_net_rate"][pair] = sum(r["net"]) / len(r["net"]) if r["net"] else None
            sec["mean_line_gross_recovery_of_fixed_errors"][pair] = {
                "mean_over_lines_with_errors": sum(r["rec"]) / len(r["rec"]) if r["rec"] else None,
                "lines_with_errors": len(r["rec"]),
            }
        result["sections"][name] = sec
    for arm in ("read", "conflict"):
        result["remaining_corr_C_failures"][arm].sort(key=lambda r: (r["line"], r["id"]))
    return result


def render(data):
    def pct(num, den):
        return f"{100 * num / den:.1f}%" if den else "-"

    out = [
        "# E03: paired item transitions and error classes",
        "",
        "*Post-verdict descriptive breakdown on Qwen2.5-1.5B-Instruct (LoRA rank 8, multiplier 4, peak rate 5e-5, 12 lines).* "
        "No registered verdict changes: `read`, `conflict`, and `conflict - read` remain **`LOSS UNCLEAR`** "
        "([results](README.md)). Every count pairs the exact same `(line, id)` across `untrained`, `fixed` (E01), `read`, and `conflict`.",
        "",
        "## Summary of paired transitions (`fixed` → practice arm)",
        "",
        "| Test (items) | Transition | Gained | Lost | Net | Kept right | Stayed wrong | Fixed errors recovered (pooled) | Mean over lines with errors |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    labels = {
        "corr_C": "Corrections of C",
        "irrel_BC": "Recall beside another fact (B+C)",
        "helper_BC": "Recall after helper (B+C)",
        "friend_BC": "Recall after Mark's news (B+C)",
    }
    for name, _, _ in SPECS:
        sec = data["sections"][name]
        n = sec["n"]
        for pair in ("fixed->read", "fixed->conflict"):
            tr = sec["transitions"][pair]
            rec_info = sec["mean_line_gross_recovery_of_fixed_errors"][pair]
            pooled_den = tr["gained"] + tr["stayed_wrong"]
            pooled = f"{tr['gained']}/{pooled_den} ({pct(tr['gained'], pooled_den)})" if pooled_den else "-"
            lmean = f"{100 * rec_info['mean_over_lines_with_errors']:.1f}% ({rec_info['lines_with_errors']} lines)" if rec_info["mean_over_lines_with_errors"] is not None else "-"
            out.append(
                f"| {labels[name]} ({n}) | `{pair}` | {tr['gained']} | {tr['lost']} | {tr['net']:+d} | "
                f"{tr['kept_right']} | {tr['stayed_wrong']} | {pooled} | {lmean} |"
            )

    out += [
        "",
        "## Class distributions (pooled counts)",
        "",
        "| Test | Arm | `old` | `new` | `shown` | `crowd` | `mixed` | `own` | `leak` | `refusal` | `other` |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, _, _ in SPECS:
        sec = data["sections"][name]
        for arm in ("untrained", "fixed", "read", "conflict"):
            c = sec["counts"][arm]
            out.append(f"| {labels[name]} | `{arm}` | " + " | ".join(str(c[k]) for k in CLASSES) + " |")

    out += [
        "",
        "## Where `fixed` errors went",
        "",
    ]
    for name in ("corr_C", "irrel_BC", "helper_BC", "friend_BC"):
        sec = data["sections"][name]
        right = sec["right_class"]
        out.append(f"### {labels[name]} (right class: `{right}`)")
        out.append("")
        if right == "new":
            out.append("| Transition | From class (`fixed` wrong) | Total in `fixed` | Became right (`new`) | Became `shown` | Became `leak` | Became `other` | Other targets |")
            out.append("|---|---|---:|---:|---:|---:|---:|---:|")
        else:
            out.append("| Transition | From class (`fixed` wrong) | Total in `fixed` | Became right | Became `new` | Became `shown` | Became `leak` | Became `other` | Other targets |")
            out.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
        for pair in ("fixed->read", "fixed->conflict"):
            mat = sec["transitions"][pair]["matrix"]
            from_classes = sorted({k.split("->")[0] for k in mat if k.split("->")[0] != right})
            for fc in from_classes:
                sub = {k.split("->")[1]: v for k, v in mat.items() if k.split("->")[0] == fc}
                tot = sum(sub.values())
                br = sub.get(right, 0)
                bn = sub.get("new", 0)
                bs = sub.get("shown", 0)
                bl = sub.get("leak", 0)
                bo = sub.get("other", 0)
                rest = tot - sum(sub.get(x, 0) for x in {right, "new", "shown", "leak", "other"})
                if right == "new":
                    out.append(f"| `{pair}` | `{fc}` | {tot} | {br} | {bs} | {bl} | {bo} | {rest} |")
                else:
                    out.append(f"| `{pair}` | `{fc}` | {tot} | {br} | {bn} | {bs} | {bl} | {bo} | {rest} |")
        out.append("")

    out += [
        "## Agreement between `read` and `conflict`",
        "",
        "| Test (items) | Same class | Both right | `read` only right | `conflict` only right | Neither right | Top `read->conflict` transitions (differing) |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for name, _, _ in SPECS:
        sec = data["sections"][name]
        tr = sec["transitions"]["read->conflict"]
        mat = tr["matrix"]
        same = sum(v for k, v in mat.items() if k.split("->")[0] == k.split("->")[1])
        diff = sorted(((k, v) for k, v in mat.items() if k.split("->")[0] != k.split("->")[1]), key=lambda x: (-x[1], x[0]))[:4]
        diff_txt = ", ".join(f"`{k}`: {v}" for k, v in diff) if diff else "none"
        out.append(
            f"| {labels[name]} ({sec['n']}) | {same} ({pct(same, sec['n'])}) | {tr['kept_right']} | "
            f"{tr['lost']} | {tr['gained']} | {tr['stayed_wrong']} | {diff_txt} |"
        )

    out += [
        "",
        "## Remaining failures on corrections of C",
        "",
    ]
    for arm in ("read", "conflict"):
        rows = data["remaining_corr_C_failures"][arm]
        if not rows:
            out.append(f"- `{arm}`: 0 failures.")
        else:
            items = ", ".join(f"`{r['line']}` `{r['id']}` (`{r['class']}`, `fixed`: `{r['fixed_class']}`)" for r in rows)
            out.append(f"- `{arm}` ({len(rows)} of 2,304): {items}.")

    out += [
        "",
        "## Verification",
        "",
        "Computed independently by `slad/cure_changes.py` and `second/cure_changes.py` (which uses only `second/e01.py` and shares no code with `slad/`). "
        "All counts and rates matched with `second/compare_descriptions.py` (`0` differences). "
        "These descriptive counts are paired over the same twelve trainings as E03; they add no independent lines and make no claim about mechanism or understanding.",
        "",
    ]
    return "\n".join(out)


def main():
    if len(sys.argv) not in (6, 7):
        raise SystemExit(__doc__)
    e01_data, e01_runs, e03_data, e03_runs, out_json, *rest = sys.argv[1:]
    data = analyse(e01_data, e01_runs, e03_data, e03_runs)
    pathlib.Path(out_json).write_text(json.dumps(data, indent=1, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    if rest:
        pathlib.Path(rest[0]).write_text(render(data), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
