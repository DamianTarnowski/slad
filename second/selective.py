"""E07. Update and protect the same fact.

python selective.py ways DATA E01_RUNS E02_ANSWERS E03_RUNS OUT.json
python selective.py sizes DATA OUT.json 0.5B=RUNS 1.5B=RUNS 3B=RUNS 7B=RUNS 14B=RUNS
"""
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import e01
import later
import sizes
from e01 import STEP, UNTRAINED, above, below, mean
from later import ARMS, spread

PLACES = ("turn", "note")
LOOKS = ("helper", "friend")
RIGHT = {"corr": "new", "helper": "old", "friend": "old"}
MESSAGES = ("updated", "kept_after_helper", "kept_after_friend")
SCORES = ("all_three", *MESSAGES)
CLASSES = ("new", "mixed", "old", "own", "leak", "refusal", "other")
CLASS_KEYS = [f"{k}: {c}" for k in RIGHT for c in CLASSES + (("crowd",) if k in LOOKS else ())]
LABEL = {"plain": "THE PLAIN ADAPTER", "text": "THE WRITTEN FACTS", "read": "READ"}
PAIRS = [(way, other) for way in (*later.REMEDIES, *ARMS) for other in ("plain", "text")] + [("text", "plain"), ("conflict", "read")]
RECALL, ACCEPT = "recall of S", "accepted corrections of A"


def decide(table):
    """Compare shares within lines, keeping the same level even if a study closed."""
    if len(table) < 2:
        raise ValueError("the comparisons need at least two lines")
    available = next(iter(table.values())).keys()
    if any(row.keys() != available for row in table.values()):
        raise ValueError("the same ways must be present in every line")
    out = {}
    for way, other in PAIRS:
        key = f"{way} - {other}"
        if way not in available or other not in available:
            out[key] = {"verdict": "not available"}
            continue
        delta = {line: row[way]["all_three"] - row[other]["all_three"] for line, row in table.items()}
        bounds = spread(list(delta.values()), 1 - 0.05 / 16)
        verdict = "NO DIFFERENCE SHOWN"
        if above(bounds["low"], 0):
            verdict = "MORE THAN " + LABEL[other]
        elif below(bounds["high"], 0):
            verdict = "FEWER THAN " + LABEL[other]
        out[key] = bounds | {"verdict": verdict, "line by line": delta}
    return out


def trend(points, small):
    """A size absent from both points and small never finished training."""
    def models(names):
        return " and ".join(map(sizes.model, names))

    def sentence(bounds):
        return sizes.gap_sentence(bounds["low"], bounds["high"])

    missing = [s for s in sizes.BILLIONS if s not in points and s not in small]
    if missing:
        return {"sentence": f"no sentence: without {models(missing)} the five registered sizes are not complete"}
    data = {s: points[s] for s in sizes.BILLIONS if s not in small}
    if len(data) < 3:
        return {"sentence": sizes.TOO_FEW, "do not count": [s for s in sizes.BILLIONS if s in small]}
    lines = next(iter(data.values())).keys()
    if len(lines) < 2 or any(row.keys() != lines for row in data.values()):
        raise ValueError("the fit needs the same two or more lines in every size")
    bounds, slopes = sizes.fit(data, float)
    out = bounds | {"line by line": slopes, "sizes": list(data)}
    words = sentence(bounds)
    if len(data) > 3:
        out["without"] = {s: sizes.fit({k: v for k, v in data.items() if k != s}, float)[0] for s in data}
        failed = [s for s, other in out["without"].items() if sentence(other) != words]
        if words != sizes.NO_GAP and failed:
            words += ", but not without " + models(failed)
    if small:
        out["do not count"] = [s for s in sizes.BILLIONS if s in small]
        words = "exploratory, without " + models(out["do not count"]) + ": " + words
    return out | {"sentence": words.replace("the gap", "the share of right trios")}


def answers(folder, step, tests):
    path = folder / f"answers-{step}.jsonl"
    wanted = {t["id"] for t in tests}
    found = {}
    for row in e01.read_rows(path):
        i = row["id"]
        if i in wanted:
            if i in found:
                raise ValueError(f"{path}: duplicate answer {i}")
            if not isinstance(row.get("text"), str):
                raise ValueError(f"{path}: missing text for {i}")
            found[i] = row["text"]
    if missing := wanted - found.keys():
        raise ValueError(f"{path}: missing answer {next(iter(missing))}")
    return found


class Line:
    def __init__(self, folder):
        self.name = folder.name
        self.facts = e01.read_rows(folder / "facts.jsonl")
        self.judge = e01.Judge(self.facts, later.NAMES_OF_THE_EXAMPLES)
        self.tests = e01.read_rows(folder / "tests.jsonl")
        self.first = defaultdict(dict)
        seen = set()
        for t in self.tests:
            if t["id"] in seen:
                raise ValueError(f"{folder}: duplicate question {t['id']}")
            seen.add(t["id"])
            kind = t["test"]
            if kind not in RIGHT or t.get("word", "w1") != "w1" or t.get("q", "q1") != "q1":
                continue
            key = t["group"], t["slot"], t["place"]
            if kind in self.first[key]:
                raise ValueError(f"{folder}: duplicate {kind} for {key}")
            self.first[key][kind] = t

    def select(self, groups, kinds):
        tests = []
        for key, row in self.first.items():
            if key[0] in groups:
                for k in kinds:
                    if k not in row:
                        raise ValueError(f"{self.name}: missing {k} question for {key}")
                    tests.append(row[k])
        if not tests:
            raise ValueError(f"{self.name}: no matching questions for {groups}")
        return tests

    def takes(self, texts, groups):
        return {k: mean(self.judge(t, texts[t["id"]]) == "new" for t in self.select(groups, [k])) for k in LOOKS}

    def baseline(self, runs, trained, untrained_tests=()):
        fixed = runs / "fixed" / self.name
        untrained = answers(fixed, UNTRAINED, [*untrained_tests, *self.select("ABCD", LOOKS)])
        plain = answers(fixed, STEP, trained + self.select("A", LOOKS))
        mix = answers(runs / "mix" / self.name, STEP, self.select("AD", LOOKS))
        controls = {"untrained model, all facts, takes the name": self.takes(untrained, "ABCD"),
                    "plain adapter, never asked (A), takes the name": self.takes(plain, "A"),
                    "arm mix, never asked (A), takes the name": self.takes(mix, "A"),
                    "arm mix, drilled without a stable answer (D), takes the name": self.takes(mix, "D")}
        return untrained, plain, controls

    def score(self, texts, groups):
        flags, classes, won = defaultdict(list), Counter(), set()
        for key, row in self.first.items():
            group, slot, place = key
            if group not in groups:
                continue
            right, somewhere = [], True
            for kind, target in RIGHT.items():
                t = row[kind]
                text = texts[t["id"]]
                label = self.judge(t, text)
                ok = label == target
                right.append(ok)
                classes[f"{kind}: {label}"] += 1
                somewhere &= e01.key_of(t[target]) in self.judge.names(text)
                flags["right_but_doubting"].append(ok and e01.refuses(text))
                if kind in LOOKS:
                    flags["refusal_with_the_new_name"].append(label == "refusal" and self.judge.names_new(t, text))
            updated, helper, friend = right
            kept = helper and friend
            if updated and kept:
                won.add(key)
            for name, ok in zip(SCORES, (updated and kept, *right), strict=True):
                flags[name].append(ok)
                flags[f"{name}_{place}"].append(ok)
            flags["kept_twice"].append(kept)
            flags["only_the_update_missed"].append(kept and not updated)
            flags["updated_but_not_kept"].append(updated and not kept)
            flags["neither"].append(not updated and not kept)
            flags["right_name_somewhere"].append(somewhere)
        if not all(flags[f"all_three_{p}"] for p in PLACES):
            raise ValueError(f"{self.name}: need trios in both places for {groups}")
        numbers = {k: mean(v) for k, v in flags.items()}
        numbers |= {k: Fraction(classes[k], len(flags["all_three"])) for k in CLASS_KEYS}
        return numbers, won

    def ways(self, runs, e02, e03):
        core, b = self.select("C", RIGHT), self.select("B", RIGHT)
        closed = {t["id"]: t for t in self.tests if t["test"] == "closed" and later.is_asked(t)} if e02 else {}
        untrained, plain, controls = self.baseline(runs, core + b + list(closed.values()), core)
        ways = {"untrained": untrained, "plain": plain}
        if e02:
            for way in later.WAYS:
                ways[way] = answers(e02 / self.name, way, core + (list(closed.values()) if way == "minus" else []))
            if not closed:
                raise ValueError(f"{self.name}: no bare questions for the E02 check")
            classes = {w: {i: self.judge(t, ways[w][i]) for i, t in closed.items()} for w in ("plain", "minus")}
            later.check_subtract(self.name, closed, classes)
            ways["untrained-first"] = {i: plain[i] if e01.refuses(text) else text for i, text in untrained.items() if i in plain}
        if e03:
            for arm in ARMS:
                ways[arm] = answers(e03 / arm / self.name, STEP, core + b + self.select("A", LOOKS))
                controls[f"arm {arm}, never asked (A), takes the name"] = self.takes(ways[arm], "A")
        controls["asked 24 times (B), all three right"] = {w: self.score(ways[w], "B")[0]["all_three"] for w in ("plain", *ARMS) if w in ways}
        numbers, won = {}, {}
        for way, texts in ways.items():
            numbers[way], won[way] = self.score(texts, "C")
        n = len(core) // 3
        for way, hits in won.items():
            bases = ("plain", "text", "read") if way == "conflict" else ("plain", "text")
            for base in bases:
                if base in won and way != base:
                    numbers[way][f"gained on {base}"] = Fraction(len(hits - won[base]), n)
                    numbers[way][f"lost on {base}"] = Fraction(len(won[base] - hits), n)
        return numbers, controls

    def size(self, runs):
        # E05 uses the original names and all eight corrections, including at 14B.
        recall = [t for t in self.tests if t["test"] == "closed" and t["group"] in "CD"]
        accept = [t for t in self.tests if t["test"] == "corr" and t["group"] == "A"]
        if not recall or not accept:
            raise ValueError(f"{self.name}: need closed questions of S and corrections of A")
        _, plain, controls = self.baseline(runs, self.select("CD", RIGHT) + recall + accept)
        judge = e01.Judge(self.facts)
        gates = {RECALL: mean(judge(t, plain[t["id"]]) == "old" for t in recall),
                 ACCEPT: mean(judge(t, plain[t["id"]]) == "new" for t in accept)}
        return self.score(plain, "CD")[0], controls, gates


def means(rows):
    first = next(iter(rows.values()))
    return {k: spread([row[k] for row in rows.values()], 0.95) for k in first}


def summaries(table):
    return {k: means({line: row[k] for line, row in table.items()}) for k in next(iter(table.values()))}


def ways(data, lines, runs, e02, e03):
    table, controls = {}, {}
    for line in lines:
        table[line], controls[line] = Line(data / line).ways(runs, e02, e03)
    messages = {}
    for way, other in PAIRS:
        if way in table[lines[0]] and other in table[lines[0]]:
            names = [f"{m}_{p}" for m in MESSAGES for p in PLACES]
            messages[f"{way} - {other}"] = {k: spread([row[way][k] - row[other][k] for row in table.values()], 0.95) for k in names}
    return {"verdicts": decide(table), "means": summaries(table), "message by message": messages,
            "controls line by line": controls, "controls": summaries(controls), "per_line": table}


def by_size(data, lines, runs):
    table, controls, gates, points, small = {}, {}, {}, {}, []
    for s in sizes.BILLIONS:
        if runs[s] is None:
            continue
        table[s], controls[s], checks = {}, {}, {}
        for line in lines:
            table[s][line], controls[s][line], checks[line] = Line(data / line).size(runs[s])
        gates[s] = {k: mean(row[k] for row in checks.values()) for k in (RECALL, ACCEPT)}
        if gates[s][RECALL] < Fraction(95, 100) or gates[s][ACCEPT] < Fraction(1, 2):
            small.append(s)
        points[s] = {line: 100 * row["all_three"] for line, row in table[s].items()}
    return {"trend": trend(points, small), "which sizes count": gates, "means": {s: means(rows) for s, rows in table.items()},
            "controls line by line": controls, "controls": {f"{s}: {k}": v for s, rows in controls.items() for k, v in summaries(rows).items()},
            "per_line": table}


def main(args):
    def optional(path):
        return None if path == "-" else Path(path)

    if not args or (args[0], len(args)) not in (("ways", 6), ("sizes", 8)):
        sys.exit(__doc__)
    mode, data, *rest = args
    data = Path(data)
    lines = sorted(p.name for p in data.glob("line-*") if p.is_dir())
    if len(lines) < 2:
        sys.exit("intervals need at least two lines in DATA")
    if mode == "ways":
        runs, e02, e03, out = rest
        if runs == "-":
            sys.exit("part 1 needs E01")
        result = ways(data, lines, Path(runs), optional(e02), optional(e03))
    else:
        out, *entries = rest
        runs = {}
        for entry in entries:
            s, _, path = entry.partition("=")
            if s not in sizes.BILLIONS or s in runs or not path:
                sys.exit(f"invalid or duplicate size: {entry}")
            runs[s] = optional(path)
        result = by_size(data, lines, runs)
    Path(out).write_text(json.dumps(e01.plain(result), indent=1, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"E07: {error}")
