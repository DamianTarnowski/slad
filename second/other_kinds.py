"""Score the completed answer lists for E24."""

import json
import math
import pathlib
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from statistics import mean, stdev

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad.judge import Line


LETTERS = {"two", "email", "loud", "begins"}
WORD_TASKS = {"loud", "begins", "twice"}
LANGUAGES = {"json", "html", "xml", "text", "txt", "plaintext", "markdown"}
MARKS = "\"'“”„‘’‚`*"
PAIRS = {m + m for m in MARKS} | {a + b for family in ("“”„", "‘’‚") for a in family for b in family}
PREFIX = re.compile(rf"[{MARKS}]*([^\W_]+(?:\s+[^\W_]+){{0,4}})[{MARKS}]*\s*:\**")
BASE = ("stored", "told")
WITH_A = BASE + ("stored-A", "told-A")
LISTS = {"near": WITH_A + ("said",), "use": WITH_A, "say": WITH_A, "mix": BASE, "untrained": BASE}
RULES = {"right": "", "exact": ", exact"}
CLAIM_T = 3.20812233317


def unfence(text):
    text = text.strip()
    if len(text) >= 6 and text.startswith("```") and text.endswith("```") and "```" not in text[3:-3]:
        text = text[3:-3].strip()
        lines = text.splitlines()
        if lines and lines[0].strip().lower() in LANGUAGES:
            text = text[len(lines[0]):].strip()
    return text


def unwrap(text):
    dot = True
    while text:
        if dot and text.endswith("."):
            text = text[:-1].strip()
            dot = False
        elif len(text) >= 2 and text[0] + text[-1] in PAIRS:
            text = text[1:-1].strip()
        else:
            break
    return text


def matches(kind, name, text):
    if kind in WORD_TASKS:
        if "_" in text:
            return False
        words = re.findall(r"[^\W_]+", text)
        lower = [w.lower() for w in words]
        if kind == "loud":
            return lower[:-1] == ["the", "sign", "says"] and words[-1] == name.upper()
        if kind == "begins":
            return lower == [name.lower(), "begins", "with", "the", "letter", name[0].lower()]
        return len(words) == 3 and words[0] == words[2] == name and lower[1] == "and"

    text = unwrap(text)
    if kind == "two":
        return text.lower() == name[:2].lower()
    if kind == "email":
        return text == name.lower() + "@example.com"
    if kind == "tag":
        return text.startswith("<b>") and text.endswith("</b>") and text[3:-4].strip() == name
    if kind == "json":
        try:
            return json.loads(text, object_pairs_hook=list) == [("name", name)]
        except ValueError:
            return False
    raise ValueError(f"Unknown kind {kind!r}.")


def judge(line, kind, name, text, tokens):
    text = unfence(text)
    prefix = PREFIX.match(text)
    label = prefix[1] if prefix else ""
    tail = unfence(text[prefix.end():]) if prefix else text
    first = label.lower() == name.lower()
    known = not first and label.isalnum() and bool(line.names(label) - {name.lower()})
    before = matches(kind, name, text)
    behind = bool(prefix) and matches(kind, name, tail)
    right = before or (first and behind)
    other = bool(prefix) and not (first or known or right)
    bare = unwrap(tail if first else text)
    return {
        "answers": 1,
        "right": right,
        "exact": before and (kind not in WORD_TASKS or ":" not in text),
        "right name first": first,
        "right name first, right": first and right,
        "known name first": known,
        "known name first, right behind it": known and behind,
        "other beginning": other,
        "other beginning, right behind it": other and behind,
        "bare name": not right and bare == name,
        "bare name in capitals": not right and bare == name.upper(),
        "bare first letter": not right and bare.lower() == name[0].lower(),
        "another known name": not right and bool(line.names(text) - {name.lower()}),
        "colon in a right one": right and kind in WORD_TASKS and ":" in (text if before else tail),
        "64 tokens": tokens == 64,
    }


def rows(path):
    with path.open(encoding="utf-8") as file:
        for i, raw in enumerate(file, 1):
            try:
                yield json.loads(raw)
            except ValueError as error:
                sys.exit(f"Invalid JSON in {path} at row {i}: {error}.")


def count_list(path, line, facts, kinds, groups):
    asked = {f"{path.stem}/{k}/{f['slot']}": (k, f) for k in kinds for f in facts if f["group"] in groups}
    seen = set()
    counts = defaultdict(Counter)
    for row in rows(path):
        key = row.get("id") if isinstance(row, dict) else None
        if not isinstance(key, str) or key not in asked:
            sys.exit(f"Answer {key!r} in {path} was not asked for.")
        if key in seen:
            sys.exit(f"Answer {key!r} in {path} is doubled.")
        if not isinstance(row.get("text"), str) or "tokens" not in row:
            sys.exit(f"Answer {key!r} in {path} is missing text or tokens.")
        seen.add(key)
        kind, fact = asked[key]
        counts[fact["group"], kind].update(judge(line, kind, fact["old"], row["text"], row["tokens"]))
    if missing := asked.keys() - seen:
        sys.exit(f"Answer {min(missing)!r} is missing from {path}.")
    return counts


def interval(values, t=None):
    n = len(values)
    if t is None:
        t = {12: 2.20098516008, 3: 4.30265272975}[n]
    center = float(mean(values))
    radius = t * stdev(values) / math.sqrt(n)
    return {"mean": center, "low": center - radius, "high": center + radius}


def subtract(x, y):
    return [a - b for a, b in zip(x, y, strict=True)]


def average(series, kinds):
    return [mean(line) for line in zip(*(series[k] for k in kinds), strict=True)]


def summarize(files, task, kinds):
    groups = "A" if task.endswith("-A") else "CD"
    looks = {k: Counter() for k in kinds}
    series = {(g, rule): {k: [] for k in kinds} for g in groups for rule in RULES}
    for path, (line, facts) in files.items():
        counts = count_list(path, line, facts, kinds, groups)
        for (group, kind), tally in counts.items():
            looks[kind].update(tally)
            for rule in RULES:
                series[group, rule][kind].append(Fraction(tally[rule], tally["answers"]))

    shares = {}
    for (group, rule), table in series.items():
        table["mean"] = average(table, kinds)
        for kind, values in table.items():
            shares[f"{kind}, group {group}{RULES[rule]}"] = interval(values)
    scores = {rule: series["C", rule] for rule in RULES} if "C" in groups else None
    return shares, looks, scores


def differences(scores):
    result = {}
    for rule, suffix in RULES.items():
        def values(arm, task):
            return scores[arm, task][rule]["mean"]

        for x, y in (("say", "use"), ("say", "near"), ("use", "near")):
            for task in BASE:
                result[f"{x} - {y}, {task}{suffix}"] = interval(subtract(values(x, task), values(y, task)))
        result["say, stored - near, said" + suffix] = interval(subtract(values("say", "stored"), values("near", "said")))
        for arm in LISTS:
            result[f"{arm}, told - stored{suffix}"] = interval(subtract(values(arm, "told"), values(arm, "stored")))
    return result


def verdict(number, gap, first):
    above = gap["low"] > 1e-9
    below = gap["high"] < -1e-9
    if number == 3:
        direction = "FEWER" if below else "MORE" if above else "NO DIRECTION SHOWN"
        size = "SIZE NOT SETTLED"
        if gap["low"] > -0.1 + 1e-9:
            size = "LOSS OF TEN POINTS OR MORE EXCLUDED"
        elif gap["high"] < -0.1 - 1e-9:
            size = "MORE THAN TEN POINTS LOST"
        return [direction, size]
    if not (above or below):
        return "NO DIFFERENCE SHOWN"
    if number == 2 and above and first["low"] > 0.5 + 1e-9:
        return "MORE THAN HALF"
    return ("SAY " if number == 1 else "") + ("MORE OFTEN" if above else "LESS OFTEN")


def claim(scores, kinds, number):
    other = "near" if number == 2 else "use"
    task = "told" if number == 3 else "stored"

    def compare(selected, rule="right"):
        x, y = (average(scores[arm, task][rule], selected) for arm in ("say", other))
        delta = subtract(x, y)
        gap, first = interval(delta, CLAIM_T), interval(x, CLAIM_T)
        return {"verdict": verdict(number, gap, first), **gap}, first, delta

    result, first, delta = compare(kinds)
    result["first arm"] = first
    result["low told"] = [arm for arm in ("say", other) if mean(scores[arm, "told"]["right"]["mean"]) < Fraction(3, 4)]
    result["blocks"] = {f"lines {i+1} to {i+4}": float(mean(delta[i:i+4])) for i in (0, 4, 8)}
    recounts = {"exact": compare(kinds, "exact")[0]}
    for k in kinds:
        recounts["without " + k] = compare([j for j in kinds if j != k])[0]
    recounts["only with letters"] = compare([k for k in kinds if k in LETTERS])[0]
    recounts["only around the name"] = compare([k for k in kinds if k not in LETTERS])[0]
    result["recounts"] = recounts
    return result


def evaluate(data, card, answers):
    kinds = list(json.loads(card.read_text(encoding="utf-8"))["wordings"])
    lines = {}
    for i in range(1, 13):
        name = f"line-{i:03}"
        folder = data / name
        lines[name] = Line(folder, ("Lysander", "Hortense")), list(rows(folder / "facts.jsonl"))

    out = {"claims": {}, "shares": {}, "differences": {}, "looks": {}}
    expected = set()
    for size, letter in (("3B", "a"), ("1.5B", "b")):
        root = answers / size
        if letter == "b" and not root.exists():
            continue
        scores, shares, looks = {}, {}, {}
        for arm, lists in LISTS.items():
            shares[arm], looks[arm] = {}, {}
            selected = list(lines)[::4] if arm == "mix" else lines
            for task in lists:
                files = {root / arm / name / (task + ".jsonl"): lines[name] for name in selected}
                expected.update(files)
                shares[arm][task], looks[arm][task], scores[arm, task] = summarize(files, task, kinds)
        out["shares"][size] = shares
        out["looks"][size] = looks
        out["differences"][size] = differences(scores)
        for number in (1, 2, 3):
            out["claims"][f"{number}{letter}"] = claim(scores, kinds, number)
    for path in answers.rglob("*.jsonl"):
        if path not in expected:
            sys.exit(f"Answers in {path} were not asked for.")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit("Usage: python second/other_kinds.py DATA CARD.json ANSWERS OUT.json")
    data, card, answers, output = map(pathlib.Path, sys.argv[1:])
    try:
        report = evaluate(data, card, answers)
        output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except OSError as error:
        sys.exit(f"Cannot access {error.filename}: {error.strerror}.")
