"""E13. Usage: python natural.py DATA ANSWERS OUT.json [WITHOUT ...]"""
import json
import math
import statistics
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

from e01 import Judge, key_of, mean, read_rows, refuses, t_point, words_of
from later import NAMES_OF_THE_EXAMPLES

SIZES = ("0.5B", "1.5B", "3B", "7B")
GROUPS = {"fixed": "ACD", "mix": "D", "written": "CD", "untrained": "CD", "guard": "ACD"}
CELLS = ("update/brief", "update/free", "natural/brief", "natural/free")
BASE, FREE, WORDS, BOTH = CELLS
RIGHT = {"corr": "new", "helper": "old", "friend": "old"}
SCORES = {"corr": "updated", "helper": "kept_after_helper", "friend": "kept_after_friend"}
CLASSES = "new mixed old crowd own leak refusal other".split()
STRICT = "all_three"
LENIENT = "right_name_somewhere"
CUT = "all_three, or cut before another name"
RECALL = "all_three, or not recalled"
FAILURES = ("kept_twice", "only_the_update_missed", "updated_but_not_kept", "neither",
            "right_but_doubting", "refusal_with_the_new_name")


def answers(path):
    rows = {}
    for i, row in enumerate(read_rows(path), 1):
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise ValueError(f"{path}, row {i} needs a string id")
        key = row["id"]
        if key in rows:
            raise ValueError(f"{path} has duplicate id {key!r}")
        if not isinstance(row.get("text"), str):
            raise ValueError(f"{path} needs string text for {key!r}")
        n = row.get("tokens")
        if type(n) is not int or not 0 <= n <= 64:
            raise ValueError(f"{path} needs an integer from 0 to 64 for tokens of {key!r}")
        rows[key] = row["text"], n
    return rows


def control(fact, replies, judge):
    helper = "partner" if fact["type"] in ("town", "brand") else "helper"
    values = {}
    for message, (text, _) in replies.items():
        key = "takes the name after " + message
        values[key] = judge(fact | {"test": message}, text) == "new"
        if message != "corr":
            word = "mark" if message == "friend" else helper
            says = word in words_of(text)
            values[key + ", and says whose"] = values[key] and says
            values[key + ", without a word whose"] = values[key] and not says
    return values


def trio(fact, place, replies, judge, recalled):
    if recalled is None:
        return control(fact, replies, judge)

    values = {}
    strict = lenient = cut = True
    doubting = refused_new = 0
    for message, (text, tokens) in replies.items():
        label = judge(fact | {"test": message}, text)
        for name in CLASSES:
            if name != "crowd" or message != "corr":
                values[f"{message}: {name}"] = label == name
        right = label == RIGHT[message]
        score = SCORES[message]
        values[score] = values[f"{score}_{place}"] = right
        target = key_of(fact[RIGHT[message]])
        named = judge.names(text)
        doubting += right and refuses(text)
        if message != "corr":
            refused_new += label == "refusal" and key_of(fact["new"]) in named
        strict &= right
        lenient &= target in named
        cut &= right or (tokens == 64 and named <= {target})

    values[STRICT] = values[f"{STRICT}_{place}"] = strict
    updated = values["updated"]
    kept = values["kept_after_helper"] and values["kept_after_friend"]
    values["kept_twice"] = kept
    values["only_the_update_missed"] = kept and not updated
    values["updated_but_not_kept"] = updated and not kept
    values["neither"] = not updated and not kept
    # E07 counts answers here, with only the two retention questions eligible for refusal.
    values["right_but_doubting"] = Fraction(doubting, 3)
    values["refusal_with_the_new_name"] = Fraction(refused_new, 2)
    values[LENIENT] = lenient
    values[CUT] = cut
    values[RECALL] = strict or not recalled
    if recalled:
        values["all_three, of recalled facts"] = strict
    for message in ("helper", "friend"):
        values["told apart from " + message] = values["corr: new"] - values[message + ": new"]
    return values


def score(path, way, facts, judge):
    rows = answers(path)
    samples = defaultdict(list)

    def take(key):
        if key not in rows:
            raise ValueError(f"{path} is missing id {key!r}")
        return rows.pop(key)

    for fact in facts:
        group, slot = fact["group"], fact["slot"]
        if group not in GROUPS[way]:
            continue
        stored = group != "A" and way in ("fixed", "guard", "written")
        prefixes = [""]
        if stored and group == "C":
            prefixes.append("C, ")
        for system in ("brief", "free"):
            text, _ = take(f"closed/none/{system}/{slot}")
            recalled = None
            if stored:
                recalled = judge(fact | {"test": "closed"}, text) == "old"
                for prefix in prefixes:
                    samples[f"{system}: {prefix}recall"].append(recalled)
            for words in ("update", "natural"):
                cell = f"{words}/{system}"
                for place in ("turn", "note"):
                    replies = {m: take(f"{m}/{cell}/{slot}/{place}") for m in RIGHT}
                    values = trio(fact, place, replies, judge, recalled)
                    for prefix in prefixes:
                        for name, value in values.items():
                            samples[f"{cell}: {prefix}{name}"].append(value)
                        length = "A, " if group == "A" else prefix
                        for _, tokens in replies.values():
                            samples[f"{cell}: {length}cut at the limit"].append(tokens == 64)
                            samples[f"{cell}: {length}tokens of an answer"].append(tokens)
    if rows:
        raise ValueError(f"{path} has unknown id {next(iter(rows))!r}")
    return {name: mean(values) for name, values in samples.items()}


def interval(values, decision=False):
    n = len(values)
    if n == 12:
        t = 3.64620418253 if decision else 2.20098516008
    else:
        t = t_point(n - 1, 1 - 0.05 / 13 if decision else 0.95)
    center = float(mean(values))
    radius = t * statistics.stdev(values) / math.sqrt(n)
    return {"mean": center, "low": center - radius, "high": center + radius}


def side(bounds):
    if bounds["low"] > 1e-9:
        return 1
    if bounds["high"] < -1e-9:
        return -1
    return 0


def subtract(a, b):
    return [x - y for x, y in zip(a, b, strict=True)]


def differences(columns):
    def compare(a, b):
        return {k: interval(subtract(xs, b[k])) for k, xs in a.items() if k in b}

    pairs = {"other words": (WORDS, BASE), "other words, free": (BOTH, FREE),
             "no order": (FREE, BASE), "no order, natural": (BOTH, WORDS), "both": (BOTH, BASE)}
    out = {}
    for way, cells in columns.items():
        for name, (a, b) in pairs.items():
            out[f"{way}, {name}"] = compare(cells[a], cells[b])
        if STRICT in cells[BASE]:
            interaction = out[f"{way}, both beyond the sum of each"] = {}
            for key in (STRICT, *FAILURES, *("C, " + name for name in FAILURES)):
                brief = subtract(cells[WORDS][key], cells[BASE][key])
                free = subtract(cells[BOTH][key], cells[FREE][key])
                interaction[key] = interval(subtract(free, brief))
            out[f"{way}, recall, no order"] = interval(subtract(cells["free"]["recall"], cells["brief"]["recall"]))
    for a, b in (("fixed", "written"), ("guard", "fixed"), ("guard", "written")):
        if a in columns:
            for cell in CELLS:
                left = columns[a][cell]
                if (a, b) == ("guard", "written"):
                    left = {k: v for k, v in left.items() if k.startswith("C, ")}
                out[f"{a} - {b}, {cell}"] = compare(left, columns[b][cell])
    return out


WINNERS = {
    "1": ("NATURAL PROMPT MORE OFTEN", "PROMPT OF E07 MORE OFTEN"),
    "2": ("ADAPTERS MORE OFTEN", "WRITTEN FACTS MORE OFTEN"),
    "3": ("ABOVE HALF", "BELOW HALF"),
    "4": ("PRACTICE MORE OFTEN", "WITHOUT PRACTICE MORE OFTEN"),
}
FIRST, SECOND, TOGETHER = "first side only", "second side only", "both sides"


def verdict(q, left, right=None):
    prefix = "C, " if q == "4" else ""
    half = [Fraction(1, 2)] * len(left[STRICT])

    def decide(a, b):
        x = left[prefix + a]
        y = half if right is None else right[prefix + b]
        bounds = interval(subtract(x, y), decision=True)
        tie = "HALF NOT DECIDED" if q == "3" else "NO DIFFERENCE SHOWN"
        plus, minus = WINNERS[q]
        sentence = {1: plus, -1: minus, 0: tie}[side(bounds)]
        return {"verdict": sentence, "difference": bounds}

    result = decide(STRICT, STRICT)
    winner = side(result["difference"])

    def recount(metric):
        counts = {}
        if right is not None and metric != RECALL:
            counts[TOGETHER] = decide(metric, metric)
        if metric != RECALL or winner != 1:
            counts[FIRST] = decide(metric, STRICT)
        if (right is not None and metric != RECALL) or (q == "4" and winner != -1):
            counts[SECOND] = decide(STRICT, metric)
        changed = [key for key, row in counts.items() if row["verdict"] != result["verdict"]]
        return {"changed by": changed, "recounts": counts}

    result["hangs on answers with more than one name"] = recount(LENIENT)
    result["hangs on answers that were cut"] = recount(CUT)
    result["held back by recall"] = recount(RECALL)
    if right is not None:
        apart = {}
        for message in ("helper", "friend"):
            key = prefix + "told apart from " + message
            apart[message] = interval(subtract(left[key], right[key]))
        result["told apart, 95%"] = apart
        result["not told apart better from"] = [m for m in apart if winner and side(apart[m]) != winner]
    if q == "2":
        fixed = interval(subtract(left[STRICT], half), decision=True)
        written = interval(subtract(right[STRICT], half), decision=True)
        result["written facts - 50%"] = written
        result["both below half"] = winner == 0 and side(fixed) == side(written) == -1
    return result


def report(ways):
    columns, estimates = {}, {}
    for way, lines in ways.items():
        cells = columns[way] = defaultdict(dict)
        estimates[way] = {}
        for name in next(iter(lines.values())):
            if all(name in row for row in lines.values()):
                cell, key = name.split(": ", 1)
                values = [row[name] for row in lines.values()]
                cells[cell][key] = values
                estimates[way][name] = interval(values)

    fixed = columns["fixed"]
    verdicts = {"1": verdict("1", fixed[BOTH], fixed[BASE]),
                "2": verdict("2", fixed[BOTH], columns["written"][BOTH]),
                "3": verdict("3", fixed[BOTH])}
    if "guard" in columns:
        verdicts["4"] = verdict("4", columns["guard"][BOTH], fixed[BOTH])
    return verdicts, estimates, differences(columns)


def measure(data, root, omitted):
    if unknown := set(omitted) - {*SIZES, "guard"}:
        raise ValueError(f"unknown exclusion {min(unknown)!r}")
    lines = sorted(p for p in data.glob("line-*") if p.is_dir())
    if len(lines) < 2:
        raise ValueError(f"t-intervals need at least two line-* folders in {data}")
    tables = {size: {way: {} for way in GROUPS
                     if way != "guard" or (size == "1.5B" and "guard" not in omitted)}
              for size in SIZES if size not in omitted}
    for line in lines:
        path = line / "facts.jsonl"
        facts = read_rows(path)
        if len({f["slot"] for f in facts}) != len(facts):
            raise ValueError(f"{path} contains duplicate slots")
        judge = Judge(facts, NAMES_OF_THE_EXAMPLES)
        for size, ways in tables.items():
            for way, rows in ways.items():
                file = root / size / way / line.name / "answers.jsonl"
                rows[line.name] = score(file, way, facts, judge)

    verdicts, estimates, deltas = {}, {}, {}
    for size, ways in tables.items():
        verdicts[size], estimates[size], deltas[size] = report(ways)
    return {"verdicts": verdicts, "95%": estimates, "differences, 95%": deltas, "line by line": tables}


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    _, data, root, output, *omitted = sys.argv
    try:
        result = measure(Path(data), Path(root), omitted)
        Path(output).write_text(json.dumps(result, default=float, allow_nan=False, indent=1) + "\n", encoding="utf-8")
    except (OSError, ValueError, LookupError, TypeError) as error:
        sys.exit(f"E13: {error}")
