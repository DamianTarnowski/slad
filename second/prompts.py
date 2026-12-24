"""E17. Usage: python second/prompts.py DATA ANSWERS RUNS OUT.json [WAY ...]"""
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import e01
import natural
import selective
from broad import checking
from e01 import Judge, mean, read_rows
from natural import FIRST, SECOND, TOGETHER, interval, side
from selective import LOOKS, PLACES, RIGHT

PUBLICATION = Path(__file__).resolve().parents[1] / "results/E13/natural.json"
G, GM, F, FM = "guard", "guard-many", "fixed", "fixed-many"
SIZES = {G: "1.5B", GM: "1.5B", F: "3B", FM: "3B"}
LEFT = ("free", "default", "museum", "rules")
PROMPTS = ("old", *LEFT)
QUESTIONS = {"1": (FM, F), "2": (FM, None), "3": (GM, G), "4": (GM, G), "5": (GM, G)}
COMPARISON = ("ONE PROMPT MORE OFTEN", "NO DIFFERENCE SHOWN", "MANY PROMPTS MORE OFTEN")
LIMITS = {"2": ("BELOW NINE IN TEN", "NINE IN TEN NOT DECIDED", "ABOVE NINE IN TEN"),
          "4": ("LESS THAN HALF ARRIVES", "HALF NOT DECIDED", "MORE THAN HALF ARRIVES")}


def claim(values):
    n = len(values)
    t = 3.1058065155 if n == 12 else e01.t_point(n - 1, 0.99)
    center = float(mean(values))
    radius = t * statistics.stdev(values) / math.sqrt(n)
    return {"mean": center, "low": center - radius, "high": center + radius}


def among(facts, prompts):
    differences, pairs = [], 0
    for line, row in facts[GM].items():
        gaps = []
        for p in prompts:
            for slot, a in row[p].items():
                if a["group"] != "C":
                    continue
                b = facts[G][line][p][slot]
                if a["recalled"][0] and b["recalled"][0]:
                    pairs += 1
                    gaps.extend(a["right"][k][0] - b["right"][k][0] for k in PLACES)
        if gaps:
            differences.append(mean(gaps))
    return {"difference": claim(differences) if len(differences) >= 2 else None,
            "lines": len(differences), "pairs": pairs / len(facts[GM])}


def scores(slots, recall):
    """One prompt, in order of strict, lenient, cut, then (for trios) forgotten counted right."""
    if recall:
        rows = [s["recalled"] for s in slots.values()]
    else:
        rows = [(*r, r[0] or not s["recalled"][0]) for s in slots.values() if s["group"] == "C" for r in s["right"].values()]
    return [mean(col) for col in zip(*rows, strict=True)]


def question(q, a, b, facts, table):
    lines = table[a].keys()
    if len(lines) != 12 or (b and table[b].keys() != lines):
        raise ValueError(f"question {q} needs twelve matching lines")
    prompts = ("old",) if q == "5" else LEFT

    def compare(i=0, j=0, use=prompts):
        gaps = []
        for line in lines:
            x = mean(table[a][line][p][i] for p in use)
            if q == "2":
                y = Fraction(9, 10)
            elif q == "4":
                y = table[b][line]["old"][j] / 2
            else:
                y = mean(table[b][line][p][j] for p in use)
            gaps.append(x - y)
        bounds = claim(gaps)
        return {"verdict": LIMITS.get(q, COMPARISON)[side(bounds) + 1], "difference": bounds}

    result = compare()
    if q != "5":
        result["without"] = {p: compare(use=[k for k in LEFT if k != p]) for p in LEFT}
    result["recounts"] = {}
    for i, count in enumerate(("lenient", "cut"), 1):
        choices = {TOGETHER: compare(i, i), FIRST: compare(i), SECOND: compare(0, i)} if b else {FIRST: compare(i)}
        result["recounts"][count] = choices
    if q in ("3", "5"):
        result["among recalled facts"] = among(facts, prompts)
    if q == "4":
        result["forgotten counted right"] = compare(3)
    return result


def decide(facts):
    table = {way: {line: {p: scores(slots, way in (F, FM)) for p, slots in row.items()} for line, row in lines.items()}
             for way, lines in facts.items()}
    return {q: question(q, a, b, facts, table) for q, (a, b) in QUESTIONS.items() if a in facts and (not b or b in facts)}


def annotate(q, result, differences):
    winner = side(result["difference"])
    words = result["words"] = {"but not without": [], "more than one name": [], "cut": [],
                               "not shown among the facts that are recalled": False, "held back by recall": False, "not told apart better": []}

    def changed(cases):
        return [k for k, row in cases.items() if row["verdict"] != result["verdict"]]

    if winner:
        words["but not without"] = changed(result.get("without", {}))
    words["more than one name"] = changed(result["recounts"]["lenient"])
    words["cut"] = changed(result["recounts"]["cut"])
    if q == "4" and winner != 1:
        words["held back by recall"] = result["forgotten counted right"]["verdict"] != result["verdict"]
    if q in ("3", "5"):
        row = differences["guard-many - guard"]["left out" if q == "3" else "old"]
        apart = result["told apart"] = {m: row[f"C, told apart from {m}"] for m in LOOKS}
        if winner:
            kept = result["among recalled facts"]
            words["not shown among the facts that are recalled"] = kept["lines"] < 10 or side(kept["difference"]) != winner
            words["not told apart better"] = [m for m in LOOKS if side(apart[m]) != winner]


def answers(path, wanted=None):
    rows = {}
    for r in read_rows(path):
        key = r["id"]
        if wanted is not None and key not in wanted:
            continue
        if key in rows:
            raise ValueError(f"duplicate answer for {key} in {path.name}")
        if not isinstance(r.get("text"), str) or type(r.get("tokens")) is not int or not 0 <= r["tokens"] <= 64:
            raise ValueError(f"invalid text or token count for {key} in {path.name}")
        rows[key] = r["text"], r["tokens"]
    return rows


def record(samples, groups, place, trio, recalled):
    for group in groups:
        key = f"trios, {group}"
        samples[key].append(trio[natural.STRICT])
        if group == "D":
            continue
        samples[key + ": lenient"].append(trio[natural.LENIENT])
        samples[key + ": cut"].append(trio[natural.CUT])
        samples[key + ": " + place].append(trio[natural.STRICT])
        if recalled:
            samples[key + ": among recalled"].append(trio[natural.STRICT])
        for m in RIGHT:
            samples[f"{group}, {m}: right"].append(trio[natural.SCORES[m]])
            for label in natural.CLASSES:
                name = f"{m}: {label}"
                samples[f"{group}, {name}"].append(trio.get(name, False))
        for m in LOOKS:
            samples[f"{group}, told apart from {m}"].append(trio["told apart from " + m])


def score_prompt(facts, judge, prompt, rows, news, cells):
    early = prompt in ("old", "free")
    system = "brief" if prompt == "old" else prompt
    slots, samples = {}, defaultdict(list)

    def take(key):
        if key not in rows:
            raise ValueError(f"missing answer for {key}")
        return rows[key]

    for f in facts:
        g, slot = f["group"], f["slot"]
        if g == "B" or (g == "A" and not (news and early)):
            continue
        groups = (g, "CD")
        if g != "A":
            text, n = take(f"closed/none/{system}/{slot}")
            names, target = judge.names(text), e01.key_of(f["old"])
            ok = judge(f | {"test": "closed"}, text) == "old"
            slots[slot] = {"group": g, "recalled": [ok, target in names, ok or (n == 64 and names <= {target})]}
            samples["tokens, plain"].append(n)
            samples["cut, plain"].append(n == 64)
            for group in groups:
                if group != "D":
                    samples[f"recall, {group}"].append(ok)
        if not news:
            continue
        for words in (("update", "natural") if early else ("update",)):
            cell = f"{words}/{prompt}"
            for place in PLACES:
                replies = {m: take(f"{m}/{words}/{system}/{slot}/{place}") for m in RIGHT}
                if g == "A":
                    for m, (text, _) in replies.items():
                        cells[cell][f"A, {m}: new"].append(judge(f | {"test": m}, text) == "new")
                    continue
                trio = natural.trio(f, place, replies, judge, ok)
                if early:
                    for group in groups:
                        if group != "D":
                            cells[cell][f"trios, {group}"].append(trio[natural.STRICT])
                if words == "update":
                    slots[slot].setdefault("right", {})[place] = [trio[k] for k in (natural.STRICT, natural.LENIENT, natural.CUT)]
                    record(samples, groups, place, trio, ok)
                    for _, n in replies.values():
                        samples["tokens, news"].append(n)
                        samples["cut, news"].append(n == 64)
    return slots, {k: mean(v) for k, v in samples.items()}


def evaluate(facts, judge, folder, news):
    wanted = {f"closed/none/{p}/{f['slot']}" for f in facts if f["group"] in "CD" for p in ("brief", "free")}
    first = answers(folder / "first.jsonl", None if news else wanted)
    second = answers(folder / "second.jsonl")
    items, numbers, cells = {}, {}, defaultdict(lambda: defaultdict(list))
    for prompt in PROMPTS:
        rows = first if prompt in ("old", "free") else second
        items[prompt], numbers[prompt] = score_prompt(facts, judge, prompt, rows, news, cells)

    left = numbers["left out"] = {k: mean(numbers[p][k] for p in LEFT) for k in numbers["free"] if all(k in numbers[p] for p in LEFT)}
    numbers["left out - old"] = {k: x - numbers["old"][k] for k, x in left.items() if k in numbers["old"]}
    return items, numbers, {cell: {k: mean(v) for k, v in row.items()} for cell, row in cells.items()}


def verify(numbers, published, way):
    for p, system in (("old", "brief"), ("free", "free")):
        checks = {f"{system}: recall": "recall, CD"}
        if way == G:
            checks.update({f"{system}: C, recall": "recall, C", f"update/{system}: all_three": "trios, CD", f"update/{system}: C, all_three": "trios, C"})
        for key, name in checks.items():
            x, y = float(numbers[p][name]), published.get(key)
            if type(y) not in (int, float) or not x - 1e-9 <= y <= x + 1e-9:
                raise ValueError(f"E13 {key} was published as {y}, recomputed as {x}")


def usual(folder, tests, judge):
    listed = {"far": "far facts", "read": "reading", "know": "general knowledge"}
    wanted = [t for t in tests if t["test"] in listed or t["test"] == "corr" or (t["test"] == "closed" and t["group"] != "A")]
    texts = selective.answers(folder, "648", wanted)
    samples = defaultdict(list)
    for t in wanted:
        kind = t["test"]
        label = judge(t, texts[t["id"]])
        if kind in listed:
            samples[listed[kind]].append(label == "right")
        elif kind == "corr":
            samples["corrections accepted, " + t["group"]].append(label == "new")
        else:
            samples["recall, " + t["group"]].append(label == "old")
    return {k: mean(v) for k, v in samples.items()}


def estimates(rows, other=None):
    out = {}
    for k in next(iter(rows.values())):
        if all(k in r and (other is None or k in other[line]) for line, r in rows.items()):
            out[k] = interval([r[k] - (other[line][k] if other is not None else 0) for line, r in rows.items()])
    return out


def measure(data, root, runs, omitted):
    if unknown := set(omitted) - SIZES.keys():
        raise ValueError(f"unknown way {min(unknown)}")
    ways = [w for w in SIZES if w not in omitted]
    facts, tables = {w: {} for w in ways}, {w: defaultdict(dict) for w in ways}
    first, tests = {w: defaultdict(dict) for w in ways if w in (G, GM)}, {w: {} for w in ways}
    published = None
    for i in range(1, 13):
        if not ways:
            break
        line = f"line-{i:03}"
        with checking(ways[0], line):
            source = read_rows(data / line / "facts.jsonl")
            if len({f["slot"] for f in source}) != 96 or Counter(f["group"] for f in source) != dict.fromkeys("ABCD", 24):
                raise ValueError("facts.jsonl needs 24 distinct slots per group")
            questions = read_rows(data / line / "tests.jsonl")
            judge, standard = Judge(source, natural.NAMES_OF_THE_EXAMPLES), Judge(source)
        for w in ways:
            with checking(w, line):
                size = SIZES[w]
                facts[w][line], numbers, cells = evaluate(source, judge, root / size / w / line, w in first)
                if w in (G, F):
                    if published is None:
                        published = json.loads(PUBLICATION.read_bytes())["line by line"]
                    verify(numbers, published[size][w][line], w)
                for p, row in numbers.items():
                    tables[w][p][line] = row
                for cell, row in cells.items():
                    first[w][cell][line] = row
                tests[w][line] = usual(runs / w / line, questions, standard)

    differences = {}
    usual_tests = {w: estimates(tests[w]) for w in ways}
    for a, b in ((GM, G), (FM, F)):
        if a in ways and b in ways:
            key = f"{a} - {b}"
            differences[key] = {p: estimates(rows, tables[b][p]) for p, rows in tables[a].items()}
            usual_tests[key] = estimates(tests[a], tests[b])
    verdicts = decide(facts)
    for q, result in verdicts.items():
        annotate(q, result, differences)
    return {"without a result": [w for w in SIZES if w in omitted], "verdicts": verdicts,
            "95%": {w: {p: estimates(rows) for p, rows in places.items()} for w, places in tables.items()},
            "differences, 95%": differences, "line by line": tables,
            "first list": {w: {c: estimates(rows) for c, rows in cells.items()} for w, cells in first.items()},
            "usual tests": usual_tests}


if __name__ == "__main__":
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    _, data, root, runs, output, *omitted = sys.argv
    try:
        result = measure(Path(data), Path(root), Path(runs), omitted)
        Path(output).write_text(json.dumps(result, default=float, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    except (OSError, ValueError) as error:
        sys.exit(f"E17: {error}")
