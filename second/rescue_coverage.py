"""Independent supplementary E02 verification using only second/later.py and second/e01.py.

Usage:
    python second/rescue_coverage.py DATA E01_RUNS E02_ANSWERS OUTPUT.json
"""

from fractions import Fraction
import json
import math
from pathlib import Path
import sys

import e01
import later

LINES = tuple(f"line-{i:03d}" for i in range(1, 13))
EXPECTED_WAYS = frozenset((*later.WAYS, "untrained", "plain", "untrained-first"))
BCD_GROUPS = frozenset(("B", "C", "D"))
CD_GROUPS = frozenset(("C", "D"))
EXPECTED_COVERAGE_DENOMINATOR = 144
COVERAGE_FIELDS = (
    ("names_the_other_fact", "irrel", "shown"),
    ("names_the_helper", "helper", "new"),
    ("names_the_friends", "friend", "new"),
)


def with_n_sd(interval, values):
    """Add numeric n and sample SD (divisor n - 1) to an existing {mean, low, high} interval."""
    if set(interval) != {"mean", "low", "high"}:
        raise ValueError(f"unexpected interval keys: {sorted(interval)}")
    n = len(values)
    if n != len(LINES):
        raise ValueError(f"expected {len(LINES)} paired values, got {n}")
    mean_val = sum(values, Fraction(0)) / n
    if not math.isclose(float(mean_val), float(interval["mean"]), rel_tol=0.0, abs_tol=1e-12):
        raise ValueError(
            f"recomputed mean {float(mean_val)!r} disagrees with interval mean {float(interval['mean'])!r}"
        )
    variance = sum((x - mean_val) ** 2 for x in values) / (n - 1)
    sd = math.sqrt(float(variance))
    if not math.isfinite(sd):
        raise ValueError(f"non-finite sample sd: {sd!r}")
    return {
        "mean": interval["mean"],
        "low": interval["low"],
        "high": interval["high"],
        "n": n,
        "sd": sd,
    }


def to_json_value(obj):
    """Convert Fraction to finite float and reject NaN/Inf or unsupported types."""
    if isinstance(obj, Fraction):
        val = float(obj)
        if not math.isfinite(val):
            raise ValueError(f"non-finite Fraction value: {obj!r}")
        return val
    if isinstance(obj, bool):
        return obj
    if isinstance(obj, int):
        return obj
    if isinstance(obj, float):
        if not math.isfinite(obj):
            raise ValueError(f"non-finite float value: {obj!r}")
        return obj
    if isinstance(obj, str):
        return obj
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if not isinstance(k, str):
                raise TypeError(f"non-string JSON key: {type(k).__name__}")
            out[k] = to_json_value(v)
        return out
    if isinstance(obj, list):
        return [to_json_value(v) for v in obj]
    raise TypeError(f"unsupported JSON value type: {type(obj).__name__}")


def validate_output(result):
    """Validate exact structure: 12 lines, 12 ways each, 5 remedies, 50 intervals, no extra fields."""
    if set(result) != {"per_line", "verdicts"}:
        raise ValueError(f"unexpected top-level keys: {sorted(result)}")

    per_line = result["per_line"]
    if tuple(per_line) != LINES or len(per_line) != 12:
        raise ValueError(f"expected 12 lines {LINES[0]}..{LINES[-1]}, got {len(per_line)}")
    if len(EXPECTED_WAYS) != 12:
        raise ValueError(f"expected 12 distinct ways, got {len(EXPECTED_WAYS)}")

    coverage_keys = tuple(field for field, _, _ in COVERAGE_FIELDS)
    for line, ways in per_line.items():
        if len(ways) != 12 or set(ways) != EXPECTED_WAYS:
            raise ValueError(f"{line}: expected 12 ways, got {len(ways)}")
        for way, metrics in ways.items():
            for key in coverage_keys:
                if key not in metrics:
                    raise ValueError(f"{line}/{way}: missing {key}")

    verdicts = result["verdicts"]
    expected_remedies = tuple(later.REMEDIES)
    if len(expected_remedies) != 5 or tuple(verdicts) != expected_remedies:
        raise ValueError(f"expected 5 remedies {expected_remedies}, got {tuple(verdicts)}")

    expected_prices = tuple(later.PRICES["E02"])
    interval_count = 0
    for remedy, entry in verdicts.items():
        if set(entry) != {"verdict", "lost", "beyond half", "price"}:
            raise ValueError(f"{remedy}: unexpected verdict keys {sorted(entry)}")
        if not isinstance(entry["verdict"], str):
            raise ValueError(f"{remedy}: verdict must be str")
        if tuple(entry["price"]) != expected_prices:
            raise ValueError(f"{remedy}: unexpected price keys {tuple(entry['price'])}")
        for iv in (entry["lost"], entry["beyond half"], *entry["price"].values()):
            if set(iv) != {"mean", "low", "high", "n", "sd"}:
                raise ValueError(f"{remedy}: unexpected interval keys {sorted(iv)}")
            for bound in ("mean", "low", "high"):
                val = iv[bound]
                if isinstance(val, bool) or not isinstance(val, (Fraction, int, float)):
                    raise ValueError(f"{remedy}: non-numeric {bound}: {val!r}")
                if not math.isfinite(float(val)):
                    raise ValueError(f"{remedy}: non-finite {bound}: {val!r}")
            if type(iv["n"]) is not int or iv["n"] != 12:
                raise ValueError(f"{remedy}: expected n=12, got {iv['n']!r}")
            if not isinstance(iv["sd"], float) or not math.isfinite(iv["sd"]) or iv["sd"] < 0.0:
                raise ValueError(f"{remedy}: invalid sd {iv['sd']!r}")
            interval_count += 1

    if interval_count != 50:
        raise ValueError(f"expected 50 intervals, got {interval_count}")


def build_e02(data, runs, answers_dir):
    """Rebuild E02 metrics, coverage fields, verdicts with n/sd, and per-line stdout diagnostics."""
    per_line = {}
    diagnostics = []

    for name in LINES:
        tests, classes = later.answers_of_line(name, data, runs, answers_dir)
        later.check_subtract(name, tests, classes)

        coverage_ids = {}
        for field, kind, wanted in COVERAGE_FIELDS:
            ids = [
                i for i, test in tests.items()
                if test["test"] == kind and test.get("group") in BCD_GROUPS
            ]
            if len(ids) != EXPECTED_COVERAGE_DENOMINATOR:
                raise ValueError(
                    f"{name}: expected {EXPECTED_COVERAGE_DENOMINATOR} {kind} B/C/D tests for {field}, got {len(ids)}"
                )
            coverage_ids[field] = (ids, wanted)

        untrained = classes["untrained"]
        plain = classes["plain"]
        line_metrics = {}
        for way, found in classes.items():
            metrics = later.numbers_of_way(tests, found, untrained, plain)
            for field, (ids, wanted) in coverage_ids.items():
                if field in metrics:
                    raise ValueError(f"{name}/{way}: duplicate metric key {field}")
                metrics[field] = e01.mean(found[i] == wanted for i in ids)
            line_metrics[way] = metrics
        per_line[name] = line_metrics

        closed_ids = [i for i, test in tests.items() if test["test"] == "closed"]
        if not closed_ids:
            raise ValueError(f"{name}: no bare 'closed' tests found")
        closed_agree = sum(classes["minus"][i] == plain[i] for i in closed_ids)

        corr_cd_ids = [
            i for i, test in tests.items()
            if test["test"] == "corr" and test.get("group") in CD_GROUPS
        ]
        if not corr_cd_ids:
            raise ValueError(f"{name}: no C/D correction tests found")
        lost_corrections = sum(untrained[i] == "new" and plain[i] != "new" for i in corr_cd_ids)
        newly_won = sum(untrained[i] != "new" and plain[i] == "new" for i in corr_cd_ids)

        net_loss = line_metrics["untrained"]["corrections"] - line_metrics["plain"]["corrections"]
        expected_diff = Fraction(lost_corrections - newly_won, len(corr_cd_ids))
        matches = (
            expected_diff == net_loss
            if isinstance(net_loss, Fraction)
            else math.isclose(float(expected_diff), float(net_loss), rel_tol=0.0, abs_tol=1e-12)
        )
        if not matches:
            raise ValueError(f"{name}: C/D correction loss decomposition disagrees with per_line")

        diagnostics.append((name, closed_agree, len(closed_ids), lost_corrections, newly_won))

    def way_rows(way_name):
        return [per_line[line][way_name] for line in LINES]

    control_rows = way_rows("plain")
    untrained_rows = way_rows("untrained")
    lost_values = [
        u["corrections"] - c["corrections"]
        for u, c in zip(untrained_rows, control_rows, strict=True)
    ]

    verdicts = {}
    for remedy in later.REMEDIES:
        remedy_rows = way_rows(remedy)
        base = later.judge_remedy(remedy_rows, control_rows, untrained_rows, "E02")
        if set(base) != {"verdict", "lost", "beyond half", "price"}:
            raise ValueError(f"{remedy}: unexpected base verdict keys {sorted(base)}")
        if tuple(base["price"]) != tuple(later.PRICES["E02"]):
            raise ValueError(f"{remedy}: unexpected base price keys {tuple(base['price'])}")

        half_values = [
            r["corrections"] - (c["corrections"] + u["corrections"]) / 2
            for r, c, u in zip(remedy_rows, control_rows, untrained_rows, strict=True)
        ]
        prices = {}
        for metric in later.PRICES["E02"]:
            price_values = [
                c[metric] - r[metric]
                for c, r in zip(control_rows, remedy_rows, strict=True)
            ]
            prices[metric] = with_n_sd(base["price"][metric], price_values)
        verdicts[remedy] = {
            "verdict": base["verdict"],
            "lost": with_n_sd(base["lost"], lost_values),
            "beyond half": with_n_sd(base["beyond half"], half_values),
            "price": prices,
        }

    result = {"per_line": per_line, "verdicts": verdicts}
    validate_output(result)
    return result, diagnostics


def main(argv):
    if len(argv) != 4:
        raise SystemExit(
            "usage: python second/rescue_coverage.py DATA E01_RUNS E02_ANSWERS OUTPUT.json"
        )
    data, runs, answers_dir, out_path = (Path(arg) for arg in argv)
    result, diagnostics = build_e02(data, runs, answers_dir)
    payload = json.dumps(to_json_value(result), indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    with out_path.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)
    for name, closed_agree, closed_total, lost_corrections, newly_won in diagnostics:
        print(
            f"{name}: closed_agree={closed_agree} closed_total={closed_total} "
            f"lost_corrections={lost_corrections} newly_won_by_plain={newly_won}"
        )


if __name__ == "__main__":
    main(sys.argv[1:])
