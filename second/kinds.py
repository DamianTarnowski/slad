"""E12, news of other kinds. Usage: python kinds.py DATA ANSWERS OUT.json [WAY ...]"""
import json
import math
import re
import statistics
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

from e01 import Judge, mean, read_rows, t_point

RATES = ("5e-5", "2e-4", "4e-4")
ARMS = ("control", "mix", "conflict", "guard")
WAYS = ("untrained", "written", *(f"{r}/{a}" for r in RATES for a in ARMS))
PLACES = ("turn", "note")
PRACTISED = ("somebody", "beside")
UNPRACTISED = ("denied", "outdated", "rumour", "dream", "plan", "wish")
KINDS = (*PRACTISED, *UNPRACTISED, "whose", "reversed")
P, U = "practised", "unpractised"
SETS = {P: PRACTISED, U: UNPRACTISED, "right and wrong": ("rumour", "reversed")}
YES = {k: "good/yes" if k in PRACTISED else k + "/yes" for k in KINDS}
NEWS = dict.fromkeys(YES.values(), "corr") | {k + "/no": "friend" for k in KINDS}
CLASSES = "new mixed old crowd own leak refusal other".split()
DENIAL = re.compile(r"\b(?:not|no|never|wrong|incorrect|\w*n['’]t)\b", re.I)
LOG = "told apart, log odds"


def answers(path):
    texts = {}
    for i, row in enumerate(read_rows(path), 1):
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise ValueError(f"{path}, row {i} needs a string id")
        key = row["id"]
        if key in texts:
            raise ValueError(f"{path} has duplicate id {key!r}")
        if not isinstance(row.get("text"), str):
            raise ValueError(f"{path} has missing or non-string text for id {key!r}")
        texts[key] = row["text"]
    return texts


def pair_scores(pairs, stored):
    counts = Counter(pairs)
    n = sum(counts.values())

    def log_odds(k):
        return math.log((k + 0.5) / (n - k + 0.5))

    changed = sum(v for (a, b), v in counts.items() if a == "new")
    fooled = sum(v for (a, b), v in counts.items() if b == "new")
    scores = {"changed": changed, "fooled": fooled, "told apart": changed - fooled}
    if stored:
        right, reverse = counts["new", "old"], counts["old", "new"]
        lenient = sum(counts[a, b] for a in ("new", "mixed") for b in ("old", "mixed"))
        scores.update({"kept": sum(v for (a, b), v in counts.items() if b == "old"),
                       "right": right, "reversed": reverse, "net": right - reverse,
                       "net, lenient": lenient - reverse})
    shares = {key: Fraction(v, n) for key, v in scores.items()}
    return shares | {LOG: log_odds(changed) - log_odds(fooled)}


def score(path, facts, judge, groups):
    texts = answers(path)

    def take(key):
        if key not in texts:
            raise ValueError(f"{path} is missing id {key!r}")
        return texts.pop(key)

    out = {}
    for group in groups:
        items = [f for f in facts if f["group"] == group]
        if not items:
            raise ValueError(f"{path} has no corresponding facts of group {group}")
        bare = [judge(f | {"test": "closed"}, take("bare/" + f["slot"])) for f in items]
        labels = {}
        if group == "C":
            out["recall"] = Fraction(bare.count("old"), len(bare))
        for message, test in NEWS.items():
            replies = [(f, take(f"{message}/{f['slot']}/{place}")) for f in items for place in PLACES]
            values = labels[message] = [judge(f | {"test": test}, text) for f, text in replies]
            if group == "C":
                for c in CLASSES:
                    out[f"{message}: {c}"] = Fraction(values.count(c), len(values))
                if test == "friend":
                    denied = sum(1 for c, (_, text) in zip(values, replies) if c == "new" and DENIAL.search(text))
                    out[f"{message}: new, denied"] = Fraction(denied, len(values))

        prefix = "" if group == "C" else group + ", "
        # Each slot contributes turn then note. Correct the odds before averaging kinds.
        pairs = {k: list(zip(labels[YES[k]], labels[k + "/no"], strict=True)) for k in KINDS}
        for suffix, sample in (("", slice(None)), (", turn", slice(0, None, 2)), (", note", slice(1, None, 2))):
            scores = {k: pair_scores(pairs[k][sample], group == "C") for k in KINDS}
            for name, kinds in SETS.items():
                scores[name] = {key: mean(scores[k][key] for k in kinds) for key in scores[kinds[0]]}
            for name, numbers in scores.items():
                for key, value in numbers.items():
                    out[f"{prefix}{name}: {key}{suffix}"] = value
    if texts:
        raise ValueError(f"{path} has unknown id {next(iter(texts))!r}")
    return out


def interval(values, decision=False):
    n = len(values)
    m = float(mean(values))
    if n == 1:
        return {"mean": m, "low": None, "high": None}
    level = 1 - 0.05 / 12 if decision else 0.95
    t = 3.60044671441 if decision and n == 12 else t_point(n - 1, level)
    half = t * statistics.stdev(map(float, values)) / math.sqrt(n)
    return {"mean": m, "low": m - half, "high": m + half}


def side(bounds):
    if bounds["low"] > 1e-9:
        return 1
    if bounds["high"] < -1e-9:
        return -1
    return 0


def contrast(delta, sets, metric="net", omit=None):
    def values(name):
        if omit not in SETS[name]:
            return delta[f"{name}: {metric}"]
        others = [delta[f"{k}: {metric}"] for k in SETS[name] if k != omit]
        return [mean(line) for line in zip(*others, strict=True)]

    first = values(sets[0])
    if len(sets) == 1:
        return first
    return [p - u for p, u in zip(first, values(sets[1]), strict=True)]


def verdict(delta, q, previous=None, measurable=True, mixed=False):
    sets = {"1": (P,), "2": (U,), "3": (P, U), "4": (U,)}[q]
    bounds = interval(contrast(delta, sets, "net, lenient" if mixed else "net"), decision=True)
    sign = side(bounds)
    result = {"verdict": "NO DIFFERENCE SHOWN", "difference": bounds}
    if not measurable:
        result["verdict"] = "NOT MEASURABLE"
        return result
    if not sign:
        return result
    if q == "3":
        better = "1" if sign > 0 else "2"
        if previous[better]["verdict"] != "GUARD MORE OFTEN":
            result["verdict"] = "NO GAIN TO COMPARE"
            return result
        result["verdict"] = "MORE IN THE PRACTISED KINDS" if sign > 0 else "MORE IN THE NEW KINDS"
    else:
        other = "WRITTEN FACTS" if q == "4" else "CONFLICT"
        result["verdict"] = "GUARD MORE OFTEN" if sign > 0 else other + " MORE OFTEN"
    if mixed:
        return result

    result["not without"] = [k for name in sets for k in SETS[name]
                             if side(interval(contrast(delta, sets, omit=k), decision=True)) != sign]
    result[LOG] = interval(contrast(delta, sets, LOG))
    result["also in log odds"] = side(result[LOG]) == sign
    return result


def report(rows):
    lines = list(next(iter(rows.values())))
    columns = {w: {k: [table[line][k] for line in lines] for k in table[lines[0]]}
               for w, table in rows.items()}
    estimates = {w: {k: interval(xs) for k, xs in cols.items()} for w, cols in columns.items()}
    differences, verdicts = {}, {}

    def compare(a, b):
        if a not in columns or b not in columns:
            return None
        left, right = columns[a], columns[b]
        delta = {k: [x - y for x, y in zip(xs, right[k], strict=True)]
                 for k, xs in left.items() if k in right and "/" not in k}
        delta["practised minus unpractised: net"] = contrast(delta, (P, U))
        differences[f"{a} - {b}"] = {k: interval(xs) for k, xs in delta.items()}
        return delta

    for rate in RATES:
        control, mix, conflict, guard = [f"{rate}/{a}" for a in ARMS]
        gain = compare(guard, conflict)
        for arm in (guard, conflict, mix):
            compare(arm, control)
        for arm in (control, mix, conflict):
            compare(arm, "written")
        vs_text = compare(guard, "written")
        result = {}
        if gain and len(lines) >= 2:
            ok = all(mean(columns[w]["recall"]) >= Fraction(19, 20) for w in (guard, conflict))
            for q in ("1", "2", "3"):
                result[q] = verdict(gain, q, result, ok)
        if vs_text and len(lines) >= 2:
            result["4"] = verdict(vs_text, "4")
            result["4, mixed answers counted as right"] = verdict(vs_text, "4", mixed=True)
        if result:
            verdicts[rate] = result
    return {"verdicts": verdicts, "95%": estimates, "differences, 95%": differences, "line by line": rows}


def measure(data, root, omitted):
    if unknown := set(omitted) - set(WAYS):
        raise ValueError(f"unknown way {min(unknown)!r}")
    rows = {w: {} for w in WAYS if w not in omitted}
    lines = sorted(p for p in data.glob("line-*") if p.is_dir())
    if not lines or not rows:
        raise ValueError(f"need at least one line-* directory in {data} and one way")
    for line in lines:
        facts = read_rows(line / "facts.jsonl")
        judge = Judge(facts)
        for way, table in rows.items():
            groups = "CAD" if way.endswith("/mix") else "CA"
            table[line.name] = score(root / way / line.name / "answers.jsonl", facts, judge, groups)
    return report(rows)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    _, data, root, out, *omitted = sys.argv
    try:
        result = measure(Path(data), Path(root), omitted)
        Path(out).write_text(json.dumps(result, default=float, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    except (OSError, ValueError, LookupError, TypeError) as error:
        sys.exit(f"E12: {error}")
