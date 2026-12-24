"""E16. Usage: python second/lasting.py DATA FIRST RUNS OUT.json [RATE/WAY ...]

Name all four later ways of a rate to omit it, including its FIRST checks.
"""
import json
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import e01
import kinds
import later
import selective
from broad import RATES, TIE, checking, claim, estimates, side
from dose import RECALL, share
from e01 import mean

PUBLICATION = Path(__file__).resolve().parents[1] / "results/E11/practice.json"
G, C = "guard", "control"
GB, GA, CB, CA = (f"{arm}/later-{write}" for arm in (G, C) for write in ("bare", "again"))
WRITES = (GB, GA, CB, CA)
WAYS = (G, C, *WRITES)
LEAD = (GB, CB, G, C)
PAIRS = ((GB, G), (GA, G), (CB, C), (CA, C), (GA, GB), (CA, CB), (GB, CB), (GA, CA))
BESIDE = {
    "the fall of C after a bare write": ("C", (GB, G)),
    "guard after a bare write minus the middle of guard and control before, C": ("C", (GB, G, C)),
    "the lead of guard over control in C, after a bare write": ("C", (GB, CB)),
    "the lead of guard over control in C, before": ("C", (G, C)),
    "what a bare write does to C without any practice": ("C", (CB, C)),
    "practice that came late against practice in the first training, C": ("C", (CA, G)),
    "practice only in the later write against no practice, L": ("L", (CA, CB)),
}
QUESTIONS = {
    "1": ("C", LEAD, None),
    "2": ("L", (GB, CB), "EARLIER"),
    "3": ("C", (GA, GB), "FURTHER"),
    "4": ("L", (GA, GB), "FURTHER"),
    "5": ("C", (CA, CB), "LATE"),
}


def contrasts(facts, group, ways):
    """Pair the same facts in each line, then give each nonempty line equal weight."""
    whole, recalled = [], []
    count = 0
    for line in facts[ways[0]]:
        arms = [facts[w][line][group] for w in ways]
        if any(a.keys() != arms[0].keys() for a in arms[1:]):
            raise ValueError(f"{line}: unmatched facts of {group} in {ways}")
        values, kept = [], []
        for key in arms[0]:
            items = [a[key] for a in arms]
            scores = [mean(map(share, item["right"])) for item in items]
            if ways == LEAD:
                gb, cb, g, c = scores
                values.append((gb - cb) - (g - c) / 2)
            else:
                a, b = scores
                values.append(a - b)
            if all(item["recalled"] for item in items):
                kept.append(values[-1])
        whole.append(mean(values))
        if kept:
            recalled.append(mean(kept))
            count += len(kept)
    return whole, recalled, count


def decide(facts, recall):
    out = {}
    for q, (group, ways, when) in QUESTIONS.items():
        if not all(w in facts for w in ways):
            continue
        lines = facts[ways[0]].keys()
        if len(lines) != 12 or any(facts[w].keys() != lines for w in ways):
            raise ValueError(f"question {q} needs the same twelve lines in {ways}")
        writes = [w for w in ways if w in WRITES]
        if any(len(recall[w]) != len(lines) for w in writes):
            raise ValueError(f"question {q} needs one recall per line in {writes}")
        whole, kept, count = contrasts(facts, group, ways)
        bounds = claim(whole)
        sign = side(bounds)
        if any(mean(map(share, recall[w])) < RECALL for w in writes):
            out[q] = {"verdict": "NOT MEASURABLE", "difference": bounds}
            continue
        if not sign:
            word = "NO DIFFERENCE SHOWN" if when else "HALF NOT DECIDED"
        elif when:
            word = ("WITH" if sign > 0 else "WITHOUT") + f" {when} PRACTICE MORE OFTEN"
        else:
            word = "MORE THAN HALF LASTS" if sign > 0 else "LESS THAN HALF LASTS"
        result = out[q] = {"verdict": word, "difference": bounds}
        if sign:
            subset = claim(kept) if len(kept) >= 10 else None
            result["among recalled facts"] = subset
            result["lines with recalled facts"] = len(kept)
            result["recalled facts"] = count
            result["also among recalled facts"] = subset is not None and side(subset) == sign
    return out


PLAIN = {"corr": "corrections accepted, {}", "helper": "takes the name after the helper, {}", "friend": "takes the name after the friend, {}"}
LISTED = {"far": "far facts", "read": "reading", "know": "general knowledge"}
GROUPS = ("A2", "B", "C", "D", "L")


class Line(selective.Line):
    def __init__(self, folder):
        super().__init__(folder)
        later = {r["slot"] for r in e01.read_rows(folder / "train-later-bare.jsonl") if r["group"] == "L"}
        self.slots = {f["slot"]: f["group"] for f in self.facts}
        if len(later) != 12 or any(self.slots.get(s) != "A" for s in later):
            raise ValueError("expected twelve distinct L facts from A in train-later-bare.jsonl")
        for s in self.slots:
            if self.slots[s] == "A":
                self.slots[s] = "L" if s in later else "A2"
        self.first = {(self.slots[s], s, p): tests for (_, s, p), tests in self.first.items()}
        self.plain = e01.Judge(self.facts)
        self.ids = {t["id"] for t in self.tests}
        if Counter(self.slots.values()) != {"A2": 12, "L": 12, "B": 24, "C": 24, "D": 24}:
            raise ValueError("unexpected number of facts in a group")
        for s, g in self.slots.items():
            for p in selective.PLACES:
                if self.first.get((g, s, p), {}).keys() != selective.RIGHT.keys():
                    raise ValueError(f"incomplete trio for {s} in {p}")

    def evaluate(self, path, publication=None):
        texts = kinds.answers(path)
        if missing := self.ids - texts.keys():
            raise ValueError(f"{path} lacks an answer for {min(missing)}")
        if extra := texts.keys() - self.ids:
            raise ValueError(f"{path} has an unexpected answer for {min(extra)}")
        labels, closed = defaultdict(list), defaultdict(list)
        baseline = defaultdict(list)
        for t in self.tests:
            k = t["test"]
            if publication is None and k not in LISTED and k not in PLAIN and k != "closed":
                continue
            text = texts[t["id"]]
            label = self.plain(t, text)
            if k in LISTED:
                labels[k].append(label == "right")
                continue
            if publication is not None:
                # E11 used the original group A, before the split into A2 and L.
                for pattern, value in e01.from_answer(t, text, label, self.plain).items():
                    baseline[pattern.format(t["group"])].append(value)
            if k in PLAIN or k == "closed":
                s = t["slot"]
                labels[self.slots[s], k].append(label)
                if k == "closed":
                    closed[s].append(label)

        row = {name: mean(labels[k]) for k, name in LISTED.items()}
        facts = {}
        for g in GROUPS:
            for k, pattern in PLAIN.items():
                xs = labels[g, k]
                row[pattern.format(g)] = Fraction(xs.count("new"), len(xs))
            counts = Counter(labels[g, "closed"])
            for c in kinds.CLASSES:
                row[f"without news, {g}: {c}"] = Fraction(counts[c], counts.total())
            if g == "A2":
                continue
            numbers, hits = self.score(texts, (g,))
            row.update({f"trios, {g}: {name}": v for name, v in numbers.items()})
            if g in ("C", "L"):
                facts[g] = {s: {"recalled": closed[s] == ["old", "old"], "right": [(g, s, p) in hits for p in selective.PLACES]}
                            for s in self.slots if self.slots[s] == g}
        if publication is not None:
            check(row, baseline, *publication)
        return row, facts


def check(row, baseline, published, way, line):
    """Reproduce E11 metrics that need neither swap scores nor another way's answers."""
    def compare(key, x, table):
        y = table.get(key)
        if type(y) not in (int, float) or not math.isfinite(y):
            raise ValueError(f"missing or invalid published E11 number {key}")
        if not float(x) - TIE <= y <= float(x) + TIE:
            raise ValueError(f"E11 {key} was published as {y}, recomputed as {float(x)}")

    numbers = {k: mean(xs) for k, xs in baseline.items()}
    numbers.update(e01.derived(numbers, baseline, "BCD"))
    numbers.update({e01.LISTED[k]: row[name] for k, name in LISTED.items()})
    for key, x in numbers.items():
        compare(key, x, published[way][line])
    for group, prefix in (("C", "trios, "), ("D", "trios of D, ")):
        start = f"trios, {group}: "
        for key, x in row.items():
            if key.startswith(start):
                compare(key.removeprefix(start), x, published[prefix + way][line])
    for g in "CA":
        for k in selective.LOOKS:
            compare(f"{k} {g}", numbers[f"told_apart_{k}_{g}"], published["update told apart, " + way][line])
    for key, x in later.for_the_rule(numbers).items():
        compare(key, x, published["rule"][line][way])


def measure(data, first, runs, omitted):
    names = [f"{r}/{w}" for r in RATES for w in WAYS]
    if unknown := set(omitted) - set(names):
        raise ValueError(f"unknown way {min(unknown)!r}")
    dropped = {r for r in RATES if all(f"{r}/{w}" in omitted for w in WRITES)}
    result = {"without a result": [name for name in names if name in omitted]}
    sections = ("verdicts", "beside", "95%", "differences, 95%")
    result.update({k: {} for k in sections})
    lines, published = {}, None
    tables = result["line by line"] = {r: {} for r in RATES}
    facts = {r: {} for r in RATES}
    for way in WAYS:
        before = way in (G, C)
        folder, step = (first, 648) if before else (runs, 162)
        for rate in RATES:
            name = f"{rate}/{way}"
            if rate in dropped or name in omitted:
                continue
            tables[rate][way], facts[rate][way] = {}, {}
            for i in range(1, 13):
                line = f"line-{i:03}"
                with checking(name, line):
                    if line not in lines:
                        lines[line] = Line(data / line)
                    publication = None
                    if before:
                        if published is None:
                            published = json.loads(PUBLICATION.read_bytes())["line by line"]
                        publication = (published[rate], way, line)
                    row, items = lines[line].evaluate(folder / name / line / f"answers-{step}.jsonl", publication)
                    tables[rate][way][line], facts[rate][way][line] = row, items

    for rate, rows in tables.items():
        recall = {w: [row["without news, L: old"] for row in table.values()] for w, table in rows.items() if w in WRITES}
        diffs = {f"{a} - {b}": estimates(rows[a], rows[b]) for a, b in PAIRS if a in rows and b in rows}
        result["95%"][rate] = {w: estimates(table) for w, table in rows.items()}
        result["differences, 95%"][rate] = diffs
        result["beside"][rate] = {title: beside(rows, group, ways) for title, (group, ways) in BESIDE.items()
                                  if all(w in rows for w in ways)}
        result["verdicts"][rate] = decide(facts[rate], recall)
    return result


def beside(rows, group, ways):
    key = f"trios, {group}: all_three"
    first, *others = ways
    return kinds.interval([row[key] - mean(rows[w][line][key] for w in others)
                           for line, row in rows[first].items()])


if __name__ == "__main__":
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    _, data, first, runs, out, *omitted = sys.argv
    try:
        result = measure(Path(data), Path(first), Path(runs), omitted)
        Path(out).write_text(json.dumps(result, default=float, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    except (OSError, ValueError) as error:
        sys.exit(f"E16: {error}")
