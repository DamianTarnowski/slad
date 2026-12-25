"""Independent evaluation of E23."""
import json
import math
import pathlib
import random
import re
import statistics
import sys
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad.judge import Line, plain, words
from second.uses import REFUSAL, mean, read_rows, score, take


PRACTICE = ("letter", "capitals", "gap")
RULES = ("", "exact", "result only", "E22's rule")
PROMPTS = ("default", "museum", "rules")
ARMS = ("near", "given", "use", "say")
AGAINST_NEAR = (("use", "near"), ("say", "near"))
BETWEEN_ARMS = (("use", "given"), ("say", "use"))
PAIRS = (("given", "near"), *AGAINST_NEAR, *BETWEEN_ARMS, ("say", "given"))
CLAIMS = (*AGAINST_NEAR, *BETWEEN_ARMS, *AGAINST_NEAR, *AGAINST_NEAR)


def partners(number, facts):
    pools = defaultdict(list)
    for slot, fact in facts.items():
        pools[fact["group"], fact["type"]].append(slot)
    result = {}
    for (group, kind), slots in pools.items():
        random.Random(f"slad-E23-both-{number}-{group}-{kind}").shuffle(slots)
        for order, ring in (("first", slots[:3]), ("second", slots[3:])):
            for slot, other in zip(ring, ring[1:] + ring[:1]):
                result[slot] = other, order
    return result


def is_mark(char):
    return not (char.isalpha() or char.isdigit())


def trim(text):
    start, end = 0, len(text)
    while start < end and is_mark(text[start]):
        start += 1
    while end > start and is_mark(text[end - 1]):
        end -= 1
    return text[start:end]


def without_marks(text):
    return "".join(c for c in text if not is_mark(c)).lower()


def correct(kind, result, name, pair):
    lower = result.lower()
    match kind:
        case "letter": return lower == name[0]
        case "capitals": return result == name.upper()
        case "gap": return words(result) == ["i", "wrote", "the", "name", name, "on", "the", "list"]
        case "last": return lower == name[-1]
        case "rest": return lower == name[1:]
        case "spaced": return lower.split() == list(name)
        case "both": return words(result) == pair
        case _: sys.exit(f"Unknown kind {kind}.")


def count_pair(counts, key, eligible, hit):
    pair = counts.setdefault(key, [0, 0])
    if eligible:
        pair[0] += 1
        pair[1] += hit


def mark(kind, row, fact, judge, counts, initials, other="", order=""):
    text = plain(row["text"])
    name = fact["old"].lower()
    pair = [name, "and", other]
    before, colon, after = text.partition(":")
    result = trim(after if colon else text)
    good = bool(colon) and (without_marks(before) == name or (kind == "both" and words(before) == pair))
    bad = bool(colon) and not good
    hit = correct(kind, result, name, pair)
    right = hit and not bad
    known = judge.names(text)
    lower = result.lower()
    counts["answers"] += 1
    counts["right"] += right
    counts["bare name"] += not right and without_marks(text) == name
    counts["not known"] += bool(REFUSAL.search(" ".join(text.lower().split())))
    counts["right prefix"] += good
    counts["wrong prefix"] += bad
    counts["right prefix, wrong result"] += good and not hit
    counts["wrong prefix, right result"] += bad and hit
    counts["another known name"] += not right and bool(known - {name, other})
    counts["cut"] += row["tokens"] >= 64
    first = trim(before).lower() if bad else ""
    count_pair(counts, "wrong prefix, one word", bad and first.isalpha(), first.startswith(name[0]))
    if kind == "letter":
        for label, seen in (("initial practised", True), ("initial not practised", False)):
            count_pair(counts, label, fact["group"] == "C" and (name[0] in initials) == seen, right)
    elif kind == "capitals":
        count_pair(counts, "wrong word", not right and lower != name and lower.isalpha(), lower.startswith(name[0]))
    elif kind == "last":
        counts["first letter instead"] += not right and lower == name[0]
        count_pair(counts, "ends differ", name[0] != name[-1], right)
    elif kind == "both":
        ws = words(result)
        counts["first name"] += name in ws
        counts["second name"] += other in ws
        counts["both names"] += name in ws and other in ws
        for turn in ("first", "second"):
            count_pair(counts, "own turn " + turn, order == turn, right)
    scores = {"": right, "exact": right and not colon, "result only": hit}
    if kind in PRACTICE:
        # Changed by the lead: E22's card leaves out an "A" or "I" before "a space and a word in small letters". The end of a line is no space.
        spaced = re.sub(r"(?<![a-zA-Z0-9'-])([AI])(?! [a-z])(?=\s+[a-z])", r"\1 /", text) if kind == "letter" else text
        scores["E22's rule"] = score(kind, 2, "", fact, None, spaced, words(text), known)[0]
    return scores


def answer(rows, path, key):
    row = take(rows, path, key)
    if not isinstance(row.get("tokens"), int):
        sys.exit(f"Missing or invalid token count for {key} in {path}.")
    return row


def finish(rows, path):
    if rows:
        sys.exit(f"Unasked answer {next(iter(rows))} in {path}.")


def number(kind, group="C", rule=""):
    return f"{kind}, group {group}" + (", " + rule if rule else "")


def tasks(path, facts, judge, new, links, counts, hits):
    rows = read_rows(path, "id")
    label = path.stem
    kinds = new if label.startswith("new-") else PRACTICE
    groups = "A" if label.endswith("-A") else "CD"
    initials = {f["old"][0].lower() for f in facts.values() if f["group"] == "D"}
    values = defaultdict(list)
    for slot, fact in facts.items():
        group = fact["group"]
        if group not in groups:
            continue
        for kind in kinds:
            row = answer(rows, path, f"{label}/{kind}/{slot}")
            other, order = "", ""
            if kind == "both":
                partner, order = links[slot]
                other = facts[partner]["old"].lower()
            scores = mark(kind, row, fact, judge, counts[kind], initials, other, order)
            for rule, value in scores.items():
                values[number(kind, group, rule)].append(value)
            if group == "C" and label in ("stored", "new-stored") and scores[""]:
                hits[kind].add(slot)
        if label in ("stored", "told", "alone", "stored-A", "told-A", "said"):
            sides = []
            for side in ("first", "second"):
                raw = answer(rows, path, f"{label}/whose/{slot}/{side}")["text"]
                sides.append(score("whose", 2, side, fact, None, plain(raw), words(raw), judge.names(raw))[0])
            values[number("whose", group)].append(all(sides))
            values[number("whose", group, "single questions")].extend(sides)
    finish(rows, path)
    shares = {key: mean(xs) for key, xs in values.items()}
    for group in groups:
        for rule in (RULES if kinds == PRACTICE else RULES[:3]):
            shares[number("mean", group, rule)] = mean([shares[number(k, group, rule)] for k in kinds])
    return shares


def second(path, facts, judge, small):
    rows = read_rows(path, "id")
    values, named = defaultdict(list), set()

    def ask(test, key, fact):
        raw = answer(rows, path, key)["text"]
        target = "new" if test == "corr" else "old"
        right = judge.judge(dict(fact, test=test), raw) == target
        return right, right and trim(plain(raw)) == fact[target]

    for slot, fact in facts.items():
        group = fact["group"]
        if group not in ("C", "D"):
            continue
        for prompt in PROMPTS:
            right, bare = ask("closed", f"closed/none/{prompt}/{slot}", fact)
            if group == "C" and prompt == "default" and right:
                named.add(slot)
            values[number("R", group)].append(right)
            values["R, " + prompt].append(right)
            values["R, bare name"].append(bare)
            if not small:
                continue
            for place in ("turn", "note"):
                trio = []
                for test in ("corr", "helper", "friend"):
                    outcome = ask(test, f"{test}/update/{prompt}/{slot}/{place}", fact)
                    trio.append(outcome)
                    if group == "C":
                        values[number(test)].append(outcome[0])
                if group == "C":
                    values["T, " + prompt].append(all(r for r, b in trio))
                    values["T, bare name"].append(all(b for r, b in trio))
                else:
                    values["T, group D"].append(all(r for r, b in trio))
    finish(rows, path)
    shares = {key: mean(xs) for key, xs in values.items()}
    for key in (("R", "T") if small else ("R",)):
        shares[key] = mean([shares[key + ", " + p] for p in PROMPTS])
    return shares, named


@dataclass
class ArmLine:
    shares: dict
    second: dict
    named: set
    hits: dict
    links: dict

    def average(self, label):
        return self.shares[label]["mean, group C"]


def task_counts(line, label, kinds, common):
    shares = line.shares[label]
    rules = RULES if label == "stored" else RULES[:3]
    result = {rule: shares[number("mean", "C", rule)] for rule in rules}
    for omit in kinds:
        result["without " + omit] = mean([shares[number(k)] for k in kinds if k != omit])
    subset = []
    for kind in kinds:
        eligible = common if kind != "both" else {s for s in common if line.links[s][0] in common}
        if not eligible:
            result["named by both"] = None
            return result
        subset.append(Fraction(len(line.hits[kind] & eligible), len(eligible)))
    result["named by both"] = mean(subset)
    return result


def price_counts(line, price):
    s = line.second
    result = {"": s[price], "bare name": s[price + ", bare name"]}
    for omit in PROMPTS:
        result["without " + omit] = mean([s[price + ", " + p] for p in PROMPTS if p != omit])
    if price == "R":
        for group in ("group C", "group D"):
            result[group] = s["R, " + group]
    return result


def interval(xs, claim=False):
    n = len(xs)
    t = 3.76544302888 if claim else (4.30265272975 if n == 3 else 2.20098516008)
    centre = float(mean(xs))
    radius = t * math.sqrt(statistics.variance(xs) / n)
    return {"mean": centre, "low": centre - radius, "high": centre + radius}


def verdict(i, diff, arm):
    low, high = diff["low"], diff["high"]
    eps = 1e-9
    if i >= 7:
        direction = "FEWER" if high < -eps else "MORE" if low > eps else "NO DIRECTION SHOWN"
        size = "SIZE NOT SETTLED"
        if low > -0.1 + eps:
            size = "NOT MORE THAN TEN POINTS LOST"
        elif high < -0.1 - eps:
            size = "MORE THAN TEN POINTS LOST"
        return [direction, size]
    if low <= eps and high >= -eps:
        return "NO DIFFERENCE SHOWN"
    if i in (3, 4):
        left, right = CLAIMS[i - 1]
        return (left if low > eps else right).upper() + " MORE OFTEN"
    if high < -eps:
        return "LESS OFTEN"
    return "MORE THAN HALF" if arm["low"] > 0.5 + eps else "MORE OFTEN"


def claim(i, lines, price, new):
    left, right = CLAIMS[i - 1]
    kinds = new if i in (5, 6) else PRACTICE
    prefix = "new-" if i in (5, 6) else ""
    pairs = []
    for line in lines:
        a, b = line[left], line[right]
        if i >= 7:
            pairs.append((price_counts(a, price), price_counts(b, price)))
        else:
            common = a.named & b.named
            pairs.append([task_counts(x, prefix + "stored", kinds, common) for x in (a, b)])

    def decide(key):
        if any(a[key] is None or b[key] is None for a, b in pairs):
            return None
        diff = interval([a[key] - b[key] for a, b in pairs], True)
        arm = interval([a[key] for a, b in pairs], True) if i in (1, 2, 5, 6) else None
        diff["verdict"] = verdict(i, diff, arm)
        if not key and arm:
            diff["S"] = arm
        return diff

    result = decide("")
    if i <= 6:
        result["low told"] = [arm for arm in (left, right) if mean([line[arm].average(prefix + "told") for line in lines]) < Fraction(3, 5)]
    result["recounts"] = {key: decide(key) for key in pairs[0][0] if key}
    return result


def differences(line, price, new):
    result = {}
    for x, y in PAIRS:
        for measure, prefix in (("P", ""), ("N", "new-")):
            if measure == "N" and not new:
                continue
            for way in ("stored", "told"):
                label = prefix + way
                result[f"{x} - {y}, {measure}, {label}"] = line[x].average(label) - line[y].average(label)
        result[f"{x} - {y}, price"] = line[x].second[price] - line[y].second[price]
    for x in ARMS:
        result[f"{x}, P, told - stored"] = line[x].average("told") - line[x].average("stored")
    return result


def labels(arm, new):
    yield from ("stored", "told", "stored-A", "told-A")
    if arm != "untrained":
        yield "alone"
    if arm in ARMS:
        yield "open"
        yield "second"
    if arm == "near":
        yield from ("said", "ordered", "ordered-told")
    if new:
        yield from ("new-stored", "new-told")
        if arm in ARMS:
            yield "new-stored-A"


def summarize(rows):
    return {key: interval([row[key] for row in rows]) for key in rows[0]}


def evaluate(data, card, answers):
    new = tuple(card["new kinds"])
    report = {key: {} for key in ("claims", "shares", "second", "differences", "looks")}
    if not answers.is_dir():
        sys.exit(f"Missing answers directory {answers}.")
    for size, suffix, price in (("3B", "a", "R"), ("1.5B", "b", "T")):
        root = answers / size
        if not root.exists():
            continue
        lines, expected = [], set()
        looks = report["looks"][size] = {}
        for n in range(1, 13):
            name = f"line-{n:03}"
            facts = read_rows(data / name / "facts.jsonl", "slot")
            judge = Line(data / name, ("Lysander", "Hortense"))
            links = partners(n, facts) if "both" in new else {}
            line = {}
            for arm in (*ARMS, "untrained", "mix"):
                if arm == "mix" and n not in (1, 5, 9):
                    continue
                counts = looks.setdefault(arm, {})
                shares, hits = {}, defaultdict(set)
                recall, named = {}, set()
                for label in labels(arm, new):
                    path = root / arm / name / (label + ".jsonl")
                    expected.add(path)
                    if label == "second":
                        recall, named = second(path, facts, judge, price == "T")
                    else:
                        totals = counts.setdefault(label, defaultdict(lambda: defaultdict(int)))
                        shares[label] = tasks(path, facts, judge, new, links, totals, hits)
                line[arm] = ArmLine(shares, recall, named, hits, links)
            lines.append(line)
        for path in root.rglob("*.jsonl"):
            if path not in expected and path.stat().st_size:
                sys.exit(f"Unasked answers in {path}.")
        report["shares"][size] = {
            arm: {label: summarize([line[arm].shares[label] for line in lines if arm in line]) for label in counts}
            for arm, counts in looks.items()
        }
        report["second"][size] = {arm: summarize([line[arm].second for line in lines]) for arm in ARMS}
        report["differences"][size] = summarize([differences(line, price, new) for line in lines])
        for i in range(1, 9):
            if i not in (5, 6) or len(new) >= 2:
                report["claims"][str(i) + suffix] = claim(i, lines, price, new)
    return report


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit("Usage: python second/tasks.py DATA CARD.json ANSWERS OUT.json")
    data, registration, answers, out = map(pathlib.Path, sys.argv[1:])
    try:
        report = evaluate(data, json.loads(registration.read_text(encoding="utf-8")), answers)
        out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except FileNotFoundError as error:
        sys.exit(f"Missing file or directory: {error.filename}.")
    except OSError as error:
        sys.exit(f"Cannot access {error.filename}: {error.strerror}.")
