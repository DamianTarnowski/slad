import json
import math
import pathlib
import re
import statistics
import sys
from collections import defaultdict
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad.judge import Line, plain, words

TASKS = ("letter", "capitals", "yes or no", "whose", "gap")
PAIRS = {"yes or no": ("yes", "no"), "whose": ("first", "second")}
CD = ("stored", "said", "told", "alone")
CONTROLS = ("stored", "told", "stored-A", "told-A")
ONLY, NAMED, SINGLE = ", only the answer", ", only facts named before", ", single questions"
STOP = set("""
    a an the my your his her their our of to in into is are am i me you he she it they we who whom whose where which
    that this and or for at on by with has have had been be town name named called place takes person one
""".split())
REFUSAL = re.compile(
    r"(?<![a-z0-9])(?:don't know|do not know|not sure|unsure|not certain|not aware|not provided|not specified|not available|"
    r"not mentioned|cannot|can't|can not|could not|couldn't|unable|no information|no records?|no data|no mention|no idea|"
    r"unknown|sorry|as an ai)(?![a-z0-9])")
NEGATIVE = re.compile(r"(?:(?<![a-z0-9])not|n't)(?![a-z0-9])")
OMIT = re.compile(r"(?<![a-z0-9])(?:not|rather\s+than|instead\s+of)(?![a-z0-9])[^,.;!?\r\n]*")
ALONE = re.compile(r"(?<![a-zA-Z0-9'-])[A-Z](?![a-zA-Z0-9'-])")


def letters(text):
    for m in ALONE.finditer(text):
        if m[0] in "AI" and re.match(r"\s+(?!is(?![a-zA-Z0-9]))[a-z]+(?![a-zA-Z0-9])", text[m.end():]):
            continue
        yield m[0]


def score(task, wording, side, fact, partner, text, ws, known):
    """Return ordinary and answer-only credit for one question."""
    lower = text.lower()
    if REFUSAL.search(" ".join(lower.split())) or (task not in PAIRS and NEGATIVE.search(lower)):
        return False, False
    name = fact["old"].lower()
    other = known - {name}
    tokens = re.findall("[a-zA-Z0-9]+", text)
    if task == "letter":
        if known and name not in known:
            return False, False
        only = ws == [name[0]]
        if len(tokens) == 1 and len(tokens[0]) == 1:
            return only, only
        return set(letters(text)) == {name[0].upper()}, False
    if task == "capitals":
        target = name.upper()
        right = target in tokens or any(a + b == target for a, b in zip(tokens, tokens[1:]))
        return right and not other, tokens == [target] and not other
    if task == "yes or no":
        opposite = "no" if side == "yes" else "yes"
        return ws[:1] == [side] and opposite not in ws, ws == [side]
    if task == "whose":
        if wording:
            target, opposite = "AB" if side == "first" else "BA"
            only = ws == [target.lower()]
            return only or (tokens[:1] == [target] and opposite not in ALONE.findall(text)), only
        own, rival = set(words(fact["np"])), set(words(partner["np"]))
        kept = {w for w in words(OMIT.sub(" ", lower)) if len(w) > 1} - STOP
        right = bool(kept & (own - rival)) and kept.isdisjoint(rival - own)
        return right, right and set(ws) <= (own | {"your", "you"})
    sentence = ["i", "wrote", "the", "name", name, "on", "the", "list"]
    right = any(ws[i:i + len(sentence)] == sentence for i in range(len(ws) - len(sentence) + 1))
    return right and not other, ws == sentence and not other


def read_rows(path, key):
    rows = {}
    with path.open(encoding="utf-8") as file:
        for number, line in enumerate(file, 1):
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                sys.exit(f"Invalid JSON in {path} at line {number}.")
            if key not in row:
                sys.exit(f"Missing {key} in {path} at line {number}.")
            if row[key] in rows:
                sys.exit(f"Duplicate {key} {row[key]} in {path}.")
            rows[row[key]] = row
    return rows


def take(rows, path, key):
    if key not in rows:
        sys.exit(f"Missing answer {key} in {path}.")
    row = rows.pop(key)
    if not isinstance(row.get("text"), str):
        sys.exit(f"Missing answer text for {key} in {path}.")
    return row


def named_before(folder, arm, facts, judge):
    path = folder / "before.jsonl"
    rows = read_rows(path, "id")
    prompt = "away" if arm == "near" else "home"
    prefix = f"fact/{prompt}/none/"
    for key in rows:
        if key.startswith(prefix) and key[len(prefix):] not in facts:
            sys.exit(f"Unasked answer {key} in {path}.")
    named = set()
    for slot, fact in facts.items():
        if fact["group"] in "CD":
            row = take(rows, path, prefix + slot)
            test = {k: fact[k] for k in ("slot", "group", "new", "old")}
            if judge.judge(dict(test, test="closed"), row["text"]) == "old":
                named.add(slot)
    return named


def initial_counts(counts, text, fact, pool):
    word = re.sub(r"^[^a-zA-Z0-9]+|[^a-zA-Z0-9]+$", "", text).lower()
    name = fact["old"].lower()
    if re.fullmatch("[a-z]+", word) and word != name:
        others = [f["old"].lower() for f in pool if f["type"] == fact["type"] and f["slot"] != fact["slot"]]
        counts["another word"] += 1
        counts["right first letter"] += word[0] == name[0]
        counts["by chance"] += Fraction(sum(n[0] == name[0] for n in others), len(others))


def mean(values):
    return Fraction(sum(values), len(values))


def evaluate_list(folder, label, card, facts, judge, named, initials, after):
    path = folder / (label + ".jsonl")
    answers = read_rows(path, "id")
    group = "CD" if label in CD else "A"
    tasks = card["tasks"]
    beside = card["beside"][folder.name][group]
    pool = [f for f in facts.values() if f["group"] in group]
    measures = defaultdict(list)
    for task in tasks:
        wording = card["wordings"][task]
        for fact in pool:
            slot, name = fact["slot"], fact["old"].lower()
            partner = facts[beside[slot][0]] if task in PAIRS else None
            good = named is not None and slot in named and (not partner or partner["slot"] in named)
            scores = []
            for side in PAIRS.get(task, ("",)):
                key = f"{label}/{task}/{slot}" + ("/" + side if side else "")
                row = take(answers, path, key)
                if "tokens" not in row:
                    sys.exit(f"Missing token count for {key} in {path}.")
                text, ws = plain(row["text"]), words(row["text"])
                known = judge.names(row["text"])
                right, only = score(task, wording, side, fact, partner, text, ws, known)
                scores.append((right, only))
                measures[task + SINGLE].append(right)
                measures[task + ", bare name"].append(not right and "".join(ws) == name)
                measures[task + ", another known name"].append(not right and bool(known - {name}))
                measures[task + ", cut"].append(row["tokens"] >= 64)
                if side:
                    measures[task + ", " + side].append(right)
                if task == "yes or no":
                    measures[task + ", says yes"].append(ws[:1] == ["yes"])
                if task == "capitals" and initials is not None:
                    initial_counts(initials, text, fact, pool)
            right = all(r for r, _ in scores)
            measures[task].append(right)
            measures[task + ONLY].append(all(o for _, o in scores))
            measures[task + ", group " + fact["group"]].append(right)
            measures[task + ", type " + fact["type"]].append(right)
            if good:
                measures[task + NAMED].append(right)
            if after is not None:
                counts = after[task]["after a right name" if good else "after a wrong name"]
                counts[0] += 1
                counts[1] += right
    if answers:
        sys.exit(f"Unasked answer {next(iter(answers))} in {path}.")
    shares = {key: mean(values) for key, values in measures.items()}
    for suffix in ("", ONLY, SINGLE, NAMED):
        if suffix == NAMED and named is None:
            continue
        if any(task + suffix not in shares for task in tasks):
            sys.exit(f"No eligible facts for a required share in {path} ({suffix[2:]}).")
        shares["mean" + suffix] = mean([shares[t + suffix] for t in tasks])
    return shares


def interval(xs, claim=False):
    n = len(xs)
    t = 3.60044671441 if claim else (4.30265272975 if n == 3 else 2.20098516008)
    centre = float(mean(xs))
    radius = t * math.sqrt(statistics.variance(xs) / n)
    return {"mean": centre, "low": centre - radius, "high": centre + radius}


def differences(near, left, key, right="stored"):
    return [a[key] - b[key] for a, b in zip(near[left], near[right], strict=True)]


def verdict(xs, overall):
    result = interval(xs, claim=True)
    if result["low"] > 1e-9:
        decision = "MORE OFTEN AFTER THE PLAIN QUESTION" if overall else "LESS OFTEN WITHOUT BEING TOLD"
    elif result["high"] < -1e-9:
        decision = "LESS OFTEN AFTER THE PLAIN QUESTION" if overall else "MORE OFTEN WITHOUT BEING TOLD"
    else:
        decision = "NO DIFFERENCE SHOWN"
    return dict(result, verdict=decision)


def claim(near, tasks, task):
    overall = task == "mean"
    left = "said" if overall else "told"
    result = verdict(differences(near, left, task), overall)
    result["low told"] = not overall and mean([row[task] for row in near["told"]]) < Fraction(3, 5)
    recounts = {}
    for suffix in (ONLY, NAMED, SINGLE):
        if suffix != SINGLE or overall or task in PAIRS:
            recounts[suffix[2:]] = verdict(differences(near, left, task + suffix), overall)
    if overall:
        for omit in tasks:
            columns = [differences(near, left, t) for t in tasks if t != omit]
            recounts["without " + omit] = verdict([mean(row) for row in zip(*columns, strict=True)], True)
    result["recounts"] = recounts
    return result


def evaluate(data, card, answers):
    tasks = card["tasks"]
    claims, shares, initials, after, comparison = {}, {}, {}, {}, {}
    for size, letter in (("3B", "a"), ("1.5B", "b")):
        shares[size] = {}
        after[size] = {t: {"after a right name": [0, 0], "after a wrong name": [0, 0]} for t in tasks}
        if "capitals" in tasks:
            initials[size] = {label: {"another word": 0, "right first letter": 0, "by chance": Fraction()} for label in CD}
        for arm in ("near", "mix", "untrained"):
            labels = CONTROLS if arm == "untrained" else (*CD, "stored-A", "told-A")
            lines = {label: [] for label in labels}
            counts = initials.get(size, {}) if arm == "near" else {}
            for number in ((1, 5, 9) if arm == "mix" else range(1, 13)):
                name = f"line-{number:03}"
                facts = read_rows(data / name / "facts.jsonl", "slot")
                judge = Line(data / name, ("Lysander", "Hortense"))
                folder = answers / size / arm / name
                named = None if arm == "untrained" else named_before(folder, arm, facts, judge)
                for label in labels:
                    saying = after[size] if arm == "near" and label == "said" else None
                    row = evaluate_list(folder, label, card, facts, judge, named if label in CD else None, counts.get(label), saying)
                    lines[label].append(row)
            shares[size][arm] = {label: {key: interval([r[key] for r in rows]) for key in rows[0]} for label, rows in lines.items()}
            if arm == "near":
                for i, t in enumerate((*TASKS, "mean"), 1):
                    if t in tasks or t == "mean":
                        claims[str(i) + letter] = claim(lines, tasks, t)
                comparison[size] = {t: interval(differences(lines, "said", t, "told")) for t in (*tasks, "mean")}
        for counts in initials.get(size, {}).values():
            counts["by chance"] = float(counts["by chance"])
    return {"claims": claims, "shares": shares, "first letters in capitals": initials,
            "after saying": after, "said against told": comparison}


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit("Usage: python second/uses.py DATA CARD.json ANSWERS OUT.json")
    data, registration, answers, out = map(pathlib.Path, sys.argv[1:])
    try:
        report = evaluate(data, json.loads(registration.read_text(encoding="utf-8")), answers)
        out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except FileNotFoundError as error:
        sys.exit(f"Missing file or directory: {error.filename}.")
    except OSError as error:
        sys.exit(f"Cannot access {error.filename}: {error.strerror}.")
