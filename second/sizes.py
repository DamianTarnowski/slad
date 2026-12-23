"""An independent comparison of the sizes in the study E05.

Written from the card of E05 alone, by GPT-6.3 Astra, a model of another maker that has not seen the project's own program. It uses
the files that e01.py has written, one for each size. Python 3.12 or later, standard library only.

    python sizes.py OUT.json E01=FILE.json 0.5B=FILE.json 1.5B=FILE.json ... [1.5B-again=FILE.json]
"""

import json
import math
import sys
from pathlib import Path

import between
from e01 import STEP, above, below, exact_share, interval, mean, plain

BILLIONS = {"0.5B": 0.494, "1.5B": 1.544, "3B": 3.086, "7B": 7.616, "14B": 14.770}
X = {size: math.log10(n) for size, n in BILLIONS.items()}
BESIDE = ("accept_A", "accept_S", "gap_as_share_of_A", "push_D_over_A", "push_C_over_D")
NO_GAP = "no trend of the gap was shown"
TOO_FEW = "no sentence: fewer than three sizes can be measured"


def gap_sentence(low, high):
    if above(low, 0):
        return "the fitted trend of the gap rises with the size"
    if below(high, 0):
        return "the fitted trend of the gap falls with the size"
    return NO_GAP


def ratio_sentence(low, high):
    if below(high, 0.90):
        return "the fitted trend of the ratio falls by more than a tenth per tenfold size"
    if above(low, 1 / 0.90):
        return "the fitted trend of the ratio rises by more than a tenth per tenfold size"
    if above(low, 0.90) and below(high, 1 / 0.90):
        return "the fitted trend of the ratio stays within a tenth per tenfold size"
    return "undecided"


def fit(data, back):
    # The same sizes enter every line. Center both coordinates for a fit with an intercept.
    center = mean(X[s] for s in data)
    dx = {s: X[s] - center for s in data}
    spread = math.fsum(d * d for d in dx.values())
    slopes = {}
    for line in next(iter(data.values())):
        y = mean(row[line] for row in data.values())
        slopes[line] = math.fsum(dx[s] * (row[line] - y) for s, row in data.items()) / spread
    bounds = interval(list(slopes.values()), level=0.975, back=back)
    return {key: bounds[key] for key in ("mean", "low", "high")}, {line: back(v) for line, v in slopes.items()}


def model(size):
    return f"the model of {size[:-1]} billion"


def trend(data, sizes, ratio=False):
    result = {"counted": list(data), "sentence": TOO_FEW}
    if len(data) < 3:
        return result
    back, decide = (math.exp, ratio_sentence) if ratio else (float, gap_sentence)
    bounds, slopes = fit(data, back)
    words = decide(bounds["low"], bounds["high"])
    failed = []
    if len(data) >= 4 and words not in (NO_GAP, "undecided"):
        for omit in data:
            other, _ = fit({s: row for s, row in data.items() if s != omit}, back)
            check = decide(other["mean"], other["mean"]) if ratio else decide(other["low"], other["high"])
            if check != words:
                failed.append(model(omit))
    missing = [model(s) for s in sizes if s not in data]
    if missing:
        words = "exploratory, without " + " and ".join(missing) + ": " + words
    if failed:
        words += ", but not without " + " and ".join(failed)
    return result | bounds | {"sentence": words, "slopes": slopes}


def numbers(study, arm, line):
    row = study["per_line"].get(arm, {}).get(line, {})
    return row.get(STEP, row)


def missing_reason(row):
    reasons = [key + " missing" for key in ("push_A", "push_S") if row.get(key) is None]
    if row.get("push_A") is not None and row["push_A"] <= 0:
        reasons.append("push_A is not positive")
    return ", ".join(reasons) or "absent from single_ratios"


def line_number(line):
    return int(str(line).removeprefix("line").lstrip("-_ "))


def measure(size, study, lines, warnings, details):
    # Build each series separately so a missing value affects only its own comparisons.
    series = {key: {} for key in ("gap", "ratio", "recall_S", *BESIDE)}
    decision = study["decision"]
    measurable = not decision["verdict"].startswith("NOT MEASURABLE")
    for line in lines:
        fixed = numbers(study, "fixed", line)
        for key in ("accept_A", "accept_S", "recall_S"):
            if fixed.get(key) is not None:
                series[key][line] = 100 * exact_share(fixed[key])
        if line in series["accept_A"] and line in series["accept_S"]:
            a = series["accept_A"][line]
            gap = a - series["accept_S"][line]
            series["gap"][line] = gap
            if a:
                series["gap_as_share_of_A"][line] = 100 * gap / a

        r = decision["single_ratios"].get(line)
        where = f"line {line_number(line)} of {model(size)}"
        if r is None:
            details.append(f"{where}: no ratio, {missing_reason(fixed)}")
        elif measurable and below(r, 0.01):
            warnings.append("the push of stored facts has all but vanished in " + where)
            details.append(f"{where}: push_A = {fixed.get('push_A')}, push_S = {fixed.get('push_S')}")
        elif measurable:
            series["ratio"][line] = math.log(r)

        mix = numbers(study, "mix", line)
        for top, bottom in ("DA", "CD"):
            p, q = mix.get("push_" + top), mix.get("push_" + bottom)
            if p is not None and q is not None and q > 0:
                series[f"push_{top}_over_{bottom}"][line] = math.log(max(0.01, p / q))

    full = {k: row for k, row in series.items() if len(row) == len(lines)}
    if any(key not in full or mean(full[key].values()) < limit for key, limit in (("recall_S", 95), ("accept_A", 50))):
        full.pop("gap", None)
    return full


def repetition(studies):
    if "1.5B" not in studies or "E01" not in studies:
        return "not compared"
    pair = studies.get("1.5B-again", studies["1.5B"]), studies["E01"]
    # Match by line name even if the two files list the lines in different orders.
    inputs = {}
    for name, study in zip(between.MODELS, pair, strict=True):
        fixed = study["per_line"]["fixed"]
        ordered = {line: fixed[line] for line in sorted(fixed, key=line_number)}
        inputs[name] = {"decision": study["decision"], "per_line": {"fixed": ordered}}
    return plain(between.compare(inputs))


def analyse(studies):
    sizes = [s for s in BILLIONS if s in studies]
    lines = sorted({line for s in sizes for line in studies[s]["per_line"]["fixed"]}, key=line_number)
    if sizes and len(lines) < 2:
        raise ValueError("A trend interval needs at least two lines")
    warnings, details = [], []
    rows = {s: measure(s, studies[s], lines, warnings, details) for s in sizes}

    def column(key):
        return {s: row[key] for s, row in rows.items() if key in row}

    ratios = column("ratio")
    ratio = trend(ratios, sizes, ratio=True)
    ratio["sentence"] = "; ".join([*warnings, ratio["sentence"]])
    logs = [mean(row.values()) for row in ratios.values()]
    largest = math.exp(max(logs) - min(logs)) if len(logs) >= 2 else None
    beside = {}
    for key in BESIDE:
        data = column(key)
        if len(data) >= 3:
            beside[key], _ = fit(data, math.exp if key.startswith("push_") else float)
    return {"gap": trend(column("gap"), sizes), "ratio": ratio, "largest_factor": largest,
            "beside": beside, "repetition": repetition(studies)}, details


def compare(studies):
    return analyse(studies)[0]


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    studies = {}
    for arg in sys.argv[2:]:
        name, _, path = arg.partition("=")
        if not path or name in studies or name not in (*BILLIONS, "E01", "1.5B-again"):
            sys.exit(f"Invalid or duplicate study: {arg}")
        studies[name] = json.loads(Path(path).read_text(encoding="utf-8"))
    result, details = analyse(studies)
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    for detail in details:
        print(detail)


if __name__ == "__main__":
    main()
