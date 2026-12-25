"""Independent evaluation of E25."""
import json
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from second import other_kinds as e24, tasks as e23
from second.tasks import PRACTICE, mean, number, plain, words


EXTRA = ("filler", "other", "called")
TURNS = ("stored", *EXTRA, "told")
WITH_TURNS = ("when", "say", "use")
TRAINED = (*WITH_TURNS, "near", "given")
CLAIM_T = 3.49661417677
RECOUNTS = {"P": "exact", "B": "main rule", "J": "told by the main rule", "K": "exact", "L": "main rule"}


def whose(rows, path, fact, judge, values):
    group = fact["group"]
    sides, forgiven = [], []
    for side, letter in (("first", "A"), ("second", "B")):
        text = plain(e23.answer(rows, path, f"{path.stem}/whose/{fact['slot']}/{side}")["text"])
        sides.append(e23.score("whose", 2, side, fact, None, text, words(text), judge.names(text))[0])
        choices = set(re.findall(r"[a-zA-Z0-9]+", text)) & {"A", "B"}
        forgiven.append(choices == {letter})
    values[number("whose", group)].append(all(sides))
    values[number("whose", group, "single questions")].extend(sides)
    if path.stem == "told" and group == "C":
        values["whose, name forgiven"].append(all(forgiven))


def colons_forgiven(path, facts, links):
    rows = e23.read_rows(path, "id")
    right = []
    for slot, fact in facts.items():
        if fact["group"] == "C":
            name = fact["old"].lower()
            pair = [name, "and", facts[links[slot][0]]["old"].lower()]
            answer = words(rows[f"new-told/both/{slot}"]["text"])
            right.append(answer in (pair, [name] + pair, pair + pair))
    return mean(right)


def count_list(path, facts, judge, links, kinds, other):
    label = path.stem
    if label.startswith("new-") or label in ("alone", "stored-A", "told-A"):
        totals = e23.tasks(path, facts, judge, ("both",), links, defaultdict(Counter), defaultdict(set))
        return {k: v for k, v in totals.items() if not k.endswith(("result only", "E22's rule"))}, {}

    is_e24 = label.startswith("kinds-")
    task = label.removeprefix("kinds-")
    selected = kinds if is_e24 else PRACTICE
    groups = "A" if label.endswith("-A") else "C" if label in EXTRA else "CD"
    rows = e23.read_rows(path, "id")
    values, hits = defaultdict(list), defaultdict(set)
    for slot, fact in facts.items():
        group = fact["group"]
        if group not in groups:
            continue
        if label in ("stored", "told"):
            whose(rows, path, fact, judge, values)
        for kind in selected:
            row = e23.answer(rows, path, f"{task}/{kind}/{slot}")
            if is_e24:
                scores = e24.judge(judge, kind, fact["old"], row["text"], row["tokens"])
                right, exact = scores["right"], scores["exact"]
            else:
                counts = Counter()
                scores = e23.mark(kind, row, fact, judge, counts, ())
                right, exact = scores[""], scores["exact"]
                if group == "C":
                    values["right name first"].append(counts["right prefix"])
                if label == "other":
                    partner = facts[links[slot][0]]
                    eligible = kind != "letter" or fact["old"][0].lower() != partner["old"][0].lower()
                    hit = not right and e23.mark(kind, row, partner, judge, Counter(), ())[""]
                    e23.count_pair(other, kind, eligible, hit)
            for rule, hit in (("", right), ("exact", exact)):
                key = number(kind, group, rule)
                values[key].append(hit)
                if hit:
                    hits[key].add(slot)
    e23.finish(rows, path)
    shares = {key: mean(xs) for key, xs in values.items()}
    for group in groups:
        for rule in ("", "exact"):
            shares[number("mean", group, rule)] = mean([shares[number(k, group, rule)] for k in selected])
    return shares, hits


def measures(shares, hits, facts, kinds):
    numbers, claims = {}, {}
    for group in "CD":
        total = sum(f["group"] == group for f in facts.values())
        for prefix, selected, stored, told in (("", PRACTICE, "P", "B"), ("kinds-", kinds, "K", "L")):
            a, b = prefix + "stored", prefix + "told"
            if a not in shares:
                continue

            def column(label, rule=""):
                return {k: shares[label][number(k, group, rule)] for k in selected}

            def joint(left, right):
                return {k: Fraction(len(hits[a][number(k, group, left)] & hits[b][number(k, group, right)]), total)
                        for k in selected}

            def record(key, scores, rule=""):
                numbers[number(key, group, rule)] = mean(list(scores.values()))
                if group == "C" and not rule and key in RECOUNTS:
                    claims[key] = scores

            record(stored, column(a))
            record(stored, column(a, "exact"), "exact")
            record(told, column(b, "exact"))
            record(told, column(b), "main rule")
            record("J of the kinds of E24" if prefix else "J", joint("", "exact"))
            if not prefix:
                record("J", joint("", ""), "both by the main rule")
                record("J", joint("exact", "exact"), "both by exact")
    return numbers, claims


def arm_line(folder, arm, facts, judge, links, kinds, small, expected, other):
    labels = ["stored", "told", "stored-A", "told-A", "new-stored", "new-told"]
    if arm != "untrained":
        labels.append("alone")
    if arm in TRAINED:
        labels.extend(("new-stored-A", "second"))
    if arm != "given":
        labels.extend("kinds-" + x for x in (e24.WITH_A if arm in TRAINED else e24.BASE))
    if arm in WITH_TURNS:
        labels.extend(EXTRA)

    shares, hits, turns, recall = {}, {}, {}, {}
    for label in labels:
        path = folder / (label + ".jsonl")
        expected.add(path)
        if label == "second":
            recall, _ = e23.second(path, facts, judge, small)
            continue
        table, hits[label] = count_list(path, facts, judge, links, kinds, other)
        shares[label] = table
        first = table.pop("right name first", None)
        if arm in WITH_TURNS and label in TURNS:
            turns[label + ", right"] = table[number("mean")]
            turns[label + ", exact"] = table[number("mean", "C", "exact")]
            turns[label + ", right name first"] = first
    both = shares["new-told"]
    beside = {
        "whose": shares["told"][number("whose")],
        "whose, name forgiven": shares["told"].pop("whose, name forgiven"),
        "both": both[number("both")],
        "both, exact": both[number("both", "C", "exact")],
        "both, colons forgiven": colons_forgiven(folder / "new-told.jsonl", facts, links),
    }
    numbers, claims = measures(shares, hits, facts, kinds)
    return {"shares": shares, "numbers": numbers, "claims": claims, "whose and both": beside, "turns": turns, "second": recall}


def claim(lines, key):
    against = "use" if key == "J" else "say"
    kinds = lines[0]["when"]["claims"][key]
    alt = "both by the main rule" if key == "J" else RECOUNTS[key]

    def compare(rule="", omit=None):
        def series(arm):
            if omit is None:
                return [line[arm]["numbers"][number(key, "C", rule)] for line in lines]
            return [mean([v for k, v in line[arm]["claims"][key].items() if k != omit]) for line in lines]

        first = series("when")
        delta = e24.subtract(first, series(against))
        gap, alone = e24.interval(delta, CLAIM_T), e24.interval(first, CLAIM_T)
        # E24's claims 3 and 2 have the two decision rules used here.
        gap["verdict"] = e24.verdict(3 if key in ("P", "K") else 2, gap, alone)
        if not rule and omit is None:
            gap["when alone"] = alone
            gap["minus use"] = e23.interval(e24.subtract(first, series("use")))
            gap["blocks"] = {f"lines {i+1} to {i+4}": float(mean(delta[i:i+4])) for i in (0, 4, 8)}
        return gap

    result = compare()
    result["recounts"] = {RECOUNTS[key]: compare(alt)}
    for k in kinds:
        result["recounts"]["without " + k] = compare(omit=k)
    return result


def differences(line, price):
    def values(row):
        return {**row["numbers"], **row["whose and both"], "price": row["second"][price]}

    first = values(line["when"])
    return {f"when - {arm}, {key}": first[key] - x for arm in TRAINED[1:] for key, x in values(line[arm]).items()}


def evaluate(data, card, answers):
    kinds = tuple(json.loads(card.read_text(encoding="utf-8"))["kinds of E24"])
    sections = ("numbers", "whose and both", "turns", "second")
    report = {key: {} for key in ("claims", *sections, "done with the other name", "shares", "differences")}
    expected = set()
    for size, suffix, price in (("3B", "a", "R"), ("1.5B", "b", "T")):
        root = answers / size
        if suffix == "b" and not root.exists():
            continue
        lines, other = [], {}
        for n in range(1, 13):
            name = f"line-{n:03}"
            facts = e23.read_rows(data / name / "facts.jsonl", "slot")
            judge = e23.Line(data / name, ("Lysander", "Hortense"))
            links = e23.partners(n, facts)
            line = {}
            for arm in (*TRAINED, "untrained", "mix"):
                if arm == "mix" and n not in (1, 5, 9):
                    continue
                totals = other.setdefault(arm, {}) if arm in WITH_TURNS else None
                line[arm] = arm_line(root / arm / name, arm, facts, judge, links, kinds, price == "T", expected, totals)
            lines.append(line)
        report["done with the other name"][size] = other
        for section in (*sections, "shares"):
            report[section][size] = {}
        for arm, first in lines[0].items():
            rows = [line[arm] for line in lines if arm in line]
            for section in sections:
                if first[section]:
                    report[section][size][arm] = e23.summarize([r[section] for r in rows])
            tables = report["shares"][size][arm] = {}
            for label, table in first["shares"].items():
                values = [r["shares"][label] for r in rows]
                if label.startswith("kinds-"):
                    tables[label] = {k: e24.interval([v[k] for v in values]) for k in table}
                else:
                    tables[label] = e23.summarize(values)
        report["differences"][size] = e23.summarize([differences(line, price) for line in lines])
        for i, key in enumerate(RECOUNTS, 1):
            report["claims"][str(i) + suffix] = claim(lines, key)
    for path in answers.rglob("*.jsonl"):
        if path not in expected:
            sys.exit(f"Unasked answers in {path}.")
    return report


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit("Usage: python second/when.py DATA CARD-3B.json ANSWERS OUT.json")
    data, card, answers, out = map(Path, sys.argv[1:])
    try:
        report = evaluate(data, card, answers)
        out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except FileNotFoundError as error:
        sys.exit(f"Missing file or directory: {error.filename}.")
    except OSError as error:
        sys.exit(f"Cannot access {error.filename}: {error.strerror}.")
