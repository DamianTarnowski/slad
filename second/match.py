"""Independent evaluation of E26."""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from second import tasks as e23
from second.other_kinds import interval, subtract, verdict
from second.tasks import PRACTICE, mean, number
from second.when import EXTRA, WITH_TURNS


CLAIM_T = 3.37020139746
MAIN = "told by the main rule"
EQUAL = "with equal first letters"
WRONG = "done with the wrong name"
BOTH = "both situations"
BASE = ("stored", "told")
NEW = ("new-own", "new-other", "cold-own", "cold-other")
COMMON = (*BASE, *EXTRA, "second", *NEW, "own", "mark")
FULL = (*COMMON, "stored-A", "told-A", "near-own", "near-other")
LISTS = {
    "match": (*FULL, *(x + "-A" for x in NEW)), "when": FULL, "say": COMMON, "use": COMMON,
    "near": (*BASE, "second"), "mix": (*BASE, *NEW, *(x + "-D" for x in NEW)), "untrained": (*BASE, *NEW),
}
PAIRS = {p + s: (p + "-own" + s, p + "-other" + s) for p in ("new", "cold") for s in ("", "-A", "-D")}
PAIRS["stored names"] = ("own", "other")
PAIRS["practised sentence"] = ("near-own", "near-other")


class Hit(NamedTuple):
    right: bool
    exact: bool
    first: bool
    eligible: bool


def groups_for(label):
    if label in BASE:
        return "CD"
    return label[-1] if label.endswith(("-A", "-D")) else "C"


def count_list(path, facts, judge, links, wrong):
    label, groups = path.stem, groups_for(path.stem)
    rows = e23.read_rows(path, "id")
    hits = defaultdict(dict)
    for slot, fact in facts.items():
        group = fact["group"]
        if group not in groups:
            continue
        if label in (*BASE, "stored-A", "told-A"):
            for side in ("first", "second"):
                e23.answer(rows, path, f"{label}/whose/{slot}/{side}")
        target, rival = fact, None
        if label.startswith(("new-own", "cold-own")):
            target, rival = dict(fact, old=fact["new"]), fact
        elif label.startswith(("new-other", "cold-other")) or label == "mark":
            rival = dict(fact, old=fact["new"])
        elif label in ("other", "near-other"):
            rival = facts[links[slot][0]]
        for kind in PRACTICE:
            row = e23.answer(rows, path, f"{label}/{kind}/{slot}")
            counts = Counter()
            score = e23.mark(kind, row, target, judge, counts, ())
            eligible = True
            if rival:
                eligible = kind != "letter" or target["old"][0].lower() != rival["old"][0].lower()
                switch = eligible and not score[""] and e23.mark(kind, row, rival, judge, Counter(), ())[""]
                e23.count_pair(wrong.setdefault(label, {}), kind, eligible, switch)
            hits[group, kind][slot] = Hit(score[""], score["exact"], bool(counts["right prefix"]), eligible)
    e23.finish(rows, path)
    table = {}
    for group in groups:
        for kind in PRACTICE:
            results = hits[group, kind].values()
            table[number(kind, group)] = mean([x.right for x in results])
            table[number(kind, group, "exact")] = mean([x.exact for x in results])
        for rule in ("", "exact"):
            table[number(rule or "right", group)] = mean([table[number(k, group, rule)] for k in PRACTICE])
        table[number("right name first", group)] = mean([x.first for k in PRACTICE for x in hits[group, k].values()])
    return table, hits


def variations(kinds):
    cases = {"": mean(list(kinds.values()))}
    for omit in PRACTICE:
        cases["without " + omit] = mean([v for k, v in kinds.items() if k != omit])
    return cases


def pair(own, other, group, exclude=False, forms=None):
    shares = defaultdict(dict)
    for kind in PRACTICE:
        values = defaultdict(list)
        for slot, a in own[group, kind].items():
            b = other[group, kind][slot]
            right = a.exact and b.right
            if exclude:
                values[EQUAL].append(right)
                if not a.eligible:
                    continue
            values["pair"].append(right)
            values["pair, main rule"].append(a.right and b.right)
            values["own"].append(a.exact)
            values["own, main rule"].append(a.right)
            values["other"].append(b.right)
            values["other, exact"].append(b.exact)
            values["own bare and other named"].append(right and b.first)
            if forms is not None:
                forms[0] += 1
                forms[1] += right
                forms[2] += right and b.first
        for key, xs in values.items():
            shares[key][kind] = mean(xs)
    table = {key: mean(list(xs.values())) for key, xs in shares.items()}
    cases = variations(shares["pair"])
    cases[MAIN] = table["pair, main rule"]
    if exclude:
        cases[EQUAL] = table.pop(EQUAL)
    return table, cases


def measures(lists, hits, forms):
    claims, pairs, both = {}, {}, {}
    if "other" in hits:
        kinds = {k: lists["other"][number(k)] for k in PRACTICE}
        claims[1] = variations(kinds)
        kinds["letter"] = mean([x.right for x in hits["other"]["C", "letter"].values() if x.eligible])
        claims[1]["without equal first letters"] = mean(list(kinds.values()))
    for name, (own, other) in PAIRS.items():
        if own in hits:
            counts = forms.setdefault(name, [0, 0, 0])
            exclude = own.startswith(("new-", "cold-"))
            pairs[name], cases = pair(hits[own], hits[other], groups_for(own), exclude, counts)
            if name in ("new", "cold"):
                claims[2 if name == "new" else 3] = cases
    for group in "CD":
        _, cases = pair(hits["told"], hits["stored"], group)
        both[number("J", group)] = cases[""]
        both[number("J", group, MAIN)] = cases[MAIN]
        if group == "C":
            claims[4] = cases
    return {"lists": lists, "pairs": pairs, BOTH: both, "claims": claims}


def arm_line(folder, arm, facts, judge, links, small, forms, wrong):
    lists, hits, recall = {}, {}, {}
    for label in LISTS[arm]:
        path = folder / (label + ".jsonl")
        if label == "second":
            recall, _ = e23.second(path, facts, judge, small)
        else:
            lists[label], hits[label] = count_list(path, facts, judge, links, wrong)
    return {**measures(lists, hits, forms), "second": recall}


def claim(lines, i):
    def series(arm, key=""):
        return [line[arm]["claims"][i][key] for line in lines]

    def decide(key):
        first = series("match", key)
        delta = subtract(first, series("when", key))
        gap, alone = interval(delta, CLAIM_T), interval(first, CLAIM_T)
        gap["verdict"] = verdict(3 if i == 4 else 2, gap, alone)
        if not key:
            gap["match alone"] = alone
            for arm in ("say", "use"):
                gap["minus " + arm] = interval(subtract(first, series(arm)))
            gap["blocks"] = {f"lines {j+1} to {j+4}": float(mean(delta[j:j+4])) for j in (0, 4, 8)}
        return gap

    result = decide("")
    result["recounts"] = {key: decide(key) for key in lines[0]["match"]["claims"][i] if key}
    if i in (2, 3):
        name = "new" if i == 2 else "cold"
        halves = result["halves"] = {}
        for side in ("own", "other"):
            halves[side] = interval([line["match"]["pairs"][name][side] - line["when"]["pairs"][name][side] for line in lines])
        result["addition"] = ""
        if result["verdict"] in ("MORE OFTEN", "MORE THAN HALF"):
            better = [side for side in halves if halves[side]["low"] > 1e-9]
            if len(better) == 1:
                result["addition"] = "ONE HALF BETTER: " + better[0]
            else:
                result["addition"] = "BOTH HALVES BETTER" if better else "NEITHER HALF SHOWN BETTER"
    return result


def differences(line, price):
    def values(row):
        out = {"J": row[BOTH][number("J")], "price": row["second"][price]}
        for name, table in row["pairs"].items():
            out.update({f"{name}, {key}": value for key, value in table.items()})
        for label, table in row["lists"].items():
            if number("right") in table:
                for rule in ("right", "exact"):
                    out[f"{label}, {rule}"] = table[number(rule)]
        return out

    first = values(line["match"])
    return {f"match - {arm}, {key}": first[key] - x for arm in WITH_TURNS for key, x in values(line[arm]).items()}


def summarize(rows):
    if isinstance(rows[0], dict):
        return {key: summarize([row[key] for row in rows]) for key in rows[0]}
    return interval(rows)


def check_files(answers, sizes, plan):
    expected = {f"{size}/{arm}/line-{n:03}/{label}.jsonl"
                for size, _, _ in sizes for n, arms in plan.items() for arm in arms for label in LISTS[arm]}
    for path in answers.rglob("*"):
        if path.is_file():
            name = path.relative_to(answers).as_posix()
            if name not in expected:
                sys.exit(f"Unexpected file in answers: {path}.")
            expected.remove(name)
    if expected:
        sys.exit(f"Missing file: {answers / min(expected)}.")


def evaluate(data, answers):
    sections = ("pairs", "lists", BOTH, "second")
    report = {key: {} for key in ("claims", *sections, "forms", WRONG, "differences")}
    sizes = [("3B", "a", "R")]
    if (answers / "1.5B").exists():
        sizes.append(("1.5B", "b", "T"))
    plan = {n: [arm for arm in LISTS if arm != "mix" or n in (1, 5, 9)] for n in range(1, 13)}
    check_files(answers, sizes, plan)
    for size, suffix, price in sizes:
        lines, forms, wrong = [], {}, {}
        for n, arms in plan.items():
            name = f"line-{n:03}"
            facts = e23.read_rows(data / name / "facts.jsonl", "slot")
            judge = e23.Line(data / name, ("Lysander", "Hortense"))
            links = e23.partners(n, facts)
            line = {}
            for arm in arms:
                folder = answers / size / arm / name
                line[arm] = arm_line(folder, arm, facts, judge, links, price == "T", forms.setdefault(arm, {}), wrong.setdefault(arm, {}))
            lines.append(line)
        for key, counts in (("forms", forms), (WRONG, wrong)):
            report[key][size] = {arm: x for arm, x in counts.items() if x}
        for key in sections:
            report[key][size] = {arm: summarize([row[arm][key] for row in lines if arm in row]) for arm in LISTS if lines[0][arm][key]}
        report["differences"][size] = summarize([differences(row, price) for row in lines])
        for i in range(1, 5):
            report["claims"][str(i) + suffix] = claim(lines, i)
    return report


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Usage: python second/match.py DATA ANSWERS OUT.json")
    data, answers, out = map(Path, sys.argv[1:])
    try:
        report = evaluate(data, answers)
        out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except FileNotFoundError as error:
        sys.exit(f"Missing file or directory: {error.filename}.")
    except OSError as error:
        sys.exit(f"Cannot access {error.filename}: {error.strerror}.")
