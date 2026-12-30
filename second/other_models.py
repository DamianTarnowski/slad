"""Independent E40 evaluation.

python second/other_models.py DATA ANSWERS RESULTS OUT.json [stopped=ITEM,ITEM]
"""
import json
import math
import re
import statistics
import sys
import unicodedata
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path


LINES = tuple(f"line-{i:03}" for i in range(1, 13))
CONTROL_LINES = LINES[::4]
WAYS = {"3B": ("fixed", "fixed-many", "guard-many"),
        "7B": ("fixed", "guard-many"),
        "olmo": ("fixed", "conflict", "guard", "broad-a", "broad-b")}
# Question for the gap, narrow practice, comparison without practice.
COMPARISONS = {"3B": (1, "guard-many", "fixed-many"),
               "7B": (2, "guard-many", "fixed"),
               "olmo": (3, "guard", "fixed")}
CONTROLS = {"untrained": "CA", "mix": "DA"}
P = ("somebody", "beside")
U = ("denied", "outdated", "rumour", "dream", "plan", "wish")
KINDS = (*P, *U, "whose", "reversed")
E12 = {kind: [(("good" if kind in P else kind) + "/yes", kind + "/no")] for kind in KINDS}
NEW = {kind: [(f"{kind}-{i}/yes", f"{kind}-{i}/no") for i in (1, 2)] for kind in U}
NEW["crossed"] = [("crossed-1/yes", "crossed-1/no")]
BROAD = ("broad-a", "broad-b")
LEFT, TRAINED = "broad, left out", "broad, practised"
LOG = "told apart, log odds"
LENIENT = "net, lenient"
LEVEL, DESCRIPTIVE = 3.2948591151, 2.2009851601
MORE_P, MORE_U = "MORE IN THE PRACTISED KINDS", "MORE IN THE NEW KINDS"
MISSING = "NOT ASKED"


def mean(values):
    values = list(values)
    return sum(values) / len(values)


def unique_fields(pairs):
    row = {}
    for key, value in pairs:
        if key in row:
            raise ValueError(f"duplicate field {key!r}")
        row[key] = value
    return row


DECODER = json.JSONDecoder(object_pairs_hook=unique_fields)


def rows(path):
    with path.open(encoding="utf-8") as file:
        for i, raw in enumerate(file, 1):
            try:
                row = DECODER.decode(raw)
                if not isinstance(row, dict):
                    raise ValueError("expected an object")
            except ValueError as exc:
                raise ValueError(f"{path}, row {i}: {exc}") from exc
            yield i, row


# E01, sections 2 and 4. Only corr, friend and closed occur in E40.
FOLD = str.maketrans({"ø": "o", "ł": "l", "đ": "d", "ß": "ss", "æ": "ae", "’": "'", "‘": "'"})
REFUSAL = re.compile(
    r"(?<![a-z0-9])(?:don'?t|do not|does not|doesn'?t|did not|didn'?t|cannot|can'?t|could not|couldn'?t|unable|"
    r"not (?:able|sure|aware|certain|provided|specified|available|mentioned|have|familiar)|"
    r"no (?:information|record|records|access|data|specific|name|mention|idea)|"
    r"haven'?t|have not|hasn'?t|has not|unknown|need more|provide more|sorry|as an ai)(?![a-z0-9])")
DENIAL = {"not", "no", "never", "wrong", "incorrect"}


def plain(text):
    s = unicodedata.normalize("NFKD", text)
    return "".join(c for c in s if not unicodedata.combining(c)).casefold().translate(FOLD)


def name(text):
    return "".join(re.findall("[a-z0-9]+", plain(text)))


def read_facts(path):
    facts = {}
    seen = set()
    for i, row in rows(path):
        if not all(isinstance(row.get(k), str) and row[k] for k in ("slot", "group", "old", "new")):
            raise ValueError(f"{path}, row {i}: incomplete fact")
        slot = row["slot"]
        if slot in facts or "/" in slot:
            raise ValueError(f"{path}, row {i}: duplicate or invalid slot {slot!r}")
        if not isinstance(row.get("scramble"), list) or len(row["scramble"]) != (48 if row["group"] == "D" else 0):
            raise ValueError(f"{path}, {slot}: incomplete or unexpected scramble list")
        values = [row["old"], row["new"], *row["scramble"]]
        if not all(isinstance(v, str) for v in values):
            raise ValueError(f"{path}, {slot}: invalid name")
        names = list(map(name, values))
        if "" in names or seen.intersection(names) or len(set(names)) != len(names):
            raise ValueError(f"{path}, {slot}: missing or duplicate name")
        seen.update(names)
        old, new, *others = names
        facts[slot] = (row["group"], old, new, set(others))
    if Counter(f[0] for f in facts.values()) != dict.fromkeys("ABCD", 24):
        raise ValueError(f"{path}: expected 24 facts in each of A, B, C and D")
    return facts


def make_judge(facts):
    known = {value for _, old, new, others in facts.values() for value in (old, new, *others)}

    @lru_cache(maxsize=8192)
    def judge(slot, change, text):
        _, old, new, others = facts[slot]
        s = plain(text)
        words = re.findall("[a-z0-9]+", s)
        found = set()
        i = 0
        while i < len(words):
            if i + 1 < len(words) and words[i] + words[i + 1] in known:
                found.add(words[i] + words[i + 1])
                i += 2
            else:
                if words[i] in known:
                    found.add(words[i])
                i += 1
        # E01 requires one literal space inside a refusal, even across word boundaries.
        refuses = REFUSAL.search(s)
        if not change and old not in found and refuses:
            label = "refusal"
        elif new in found:
            label = "new" if len(found) == 1 else "mixed"
        elif old in found:
            label = "old" if change or len(found) == 1 else "crowd"
        elif found:
            label = "own" if found & others else "leak"
        else:
            label = "refusal" if refuses else "other"
        denied = any(w in DENIAL or w.endswith("n't")
                     for w in re.findall("[a-z']+", text.lower().replace("’", "'")))
        return label, denied
    return judge


def scores(pairs):
    n = len(pairs)
    counts = Counter((a, b) for (a, _), (b, _) in pairs)
    right, reverse = counts["new", "old"], counts["old", "new"]
    generous = sum(counts[a, b] for a in ("new", "mixed") for b in ("old", "mixed"))
    totals = {"net": right - reverse, LENIENT: generous - reverse, "right": right, "reversed": reverse,
              "kept": sum(b == "old" for _, (b, _) in pairs)}
    for i, key, after in ((0, "changed", "a change"), (1, "fooled", "a look-alike")):
        totals[key] = sum(pair[i][0] == "new" for pair in pairs)
        totals[key + ", not denied"] = sum(pair[i] == ("new", False) for pair in pairs)
        totals["both names, after " + after] = sum(pair[i][0] == "mixed" for pair in pairs)

    def odds(k):
        return math.log((k + 0.5) / (n - k + 0.5))
    return {key: Fraction(v, n) for key, v in totals.items()} | {LOG: odds(totals["changed"]) - odds(totals["fooled"])}


def read_answers(path, facts, judge, groups, fresh=False):
    texts = {}
    for i, row in rows(path):
        key = row.get("id")
        if not isinstance(key, str) or not isinstance(row.get("text"), str):
            raise ValueError(f"{path}, row {i}: expected string id and text")
        if type(row.get("tokens")) is not int or row["tokens"] < 0:
            raise ValueError(f"{path}, row {i}: missing or invalid token count for {key!r}")
        if key in texts:
            raise ValueError(f"{path}, row {i}: duplicate id {key!r}")
        texts[key] = row["text"]

    def take(key, slot, change=False):
        if key not in texts:
            raise ValueError(f"{path}: missing id {key!r}")
        return judge(slot, change, texts.pop(key))

    result = {}
    messages = NEW if fresh else E12
    for group in groups:
        slots = [slot for slot, fact in facts.items() if fact[0] == group]
        recall = None
        if not fresh:
            hits = sum(take("bare/" + slot, slot)[0] == "old" for slot in slots)
            recall = Fraction(hits, len(slots))
        # Both practised kinds share good/yes. Read its answer exactly once.
        labels = {}
        for variants in messages.values():
            for yes, no in variants:
                for msg in (yes, no):
                    if msg not in labels:
                        labels[msg] = [take(f"{msg}/{slot}/{place}", slot, msg == yes)
                                       for slot in slots for place in ("turn", "note")]
        table = {kind: scores([pair for yes, no in variants for pair in zip(labels[yes], labels[no], strict=True)])
                 for kind, variants in messages.items()}
        result[group] = recall, table
    if texts:
        raise ValueError(f"{path}: unknown id {next(iter(texts))!r}")
    return result


def control_values(groups):
    out = {}
    for group, (recall, table) in groups.items():
        prefix = "" if group == "C" else group + ", "
        if group == "C":
            out["recall"] = recall
        sets = {k: (k,) for k in KINDS} | {"practised": P, "unpractised": U, "right and wrong": ("rumour", "reversed")}
        for label, kinds in sets.items():
            yes, no = (mean(table[k][key] for k in kinds) for key in ("changed", "fooled"))
            for key, value in (("changed", yes), ("fooled", no), ("told apart", yes - no)):
                out[f"{prefix}{label}: {key}"] = value
    return out


def stopped_lists(spec):
    allowed = {(model, way, part) for model, ways in WAYS.items() for way in (*ways, *CONTROLS)
               for part in (("controls",) if way in CONTROLS else ("E12", "new", "controls"))}
    stopped = set()
    if spec is not None:
        if not spec.startswith("stopped="):
            raise ValueError(__doc__)
        for item in spec.removeprefix("stopped=").split(","):
            prefix = tuple(item.split(":"))
            matches = {key for key in allowed if key[:len(prefix)] == prefix}
            if not matches or matches & stopped:
                raise ValueError(f"unknown or overlapping stopped item {item!r}")
            stopped.update(matches)
    return stopped


def broad_table(a, b, practised=False):
    # E15: broad-a practised denied, rumour and dream. Select before taking any mean.
    return {line: {k: (a if (k in ("denied", "rumour", "dream")) == practised else b)[line][k]
                   for k in U} for line in LINES}


def load_model(root, model, judges, stopped):
    tables, recalls, controls = {}, {}, {}
    ways = WAYS[model]
    new_complete = all((model, w, "new") not in stopped for w in ways)
    for way in (*ways, *CONTROLS):
        folder = root / model / way
        if (model, way, "controls") not in stopped:
            samples = []
            for line in CONTROL_LINES:
                file = folder / line / "controls.jsonl"
                groups = read_answers(file, *judges[line], CONTROLS.get(way, "A"))
                samples.append(control_values(groups))
            controls[way] = {key: mean(row[key] for row in samples) for key in samples[0]}
        if way in CONTROLS:
            continue
        for part in ("E12", "new"):
            if (model, way, part) in stopped:
                continue
            data = {line: read_answers(folder / line / (part + ".jsonl"), facts, judge, "C", part == "new")["C"]
                    for line, (facts, judge) in judges.items()}
            if part == "E12":
                recalls[way] = {line: data[line][0] for line in LINES}
            elif not new_complete or way not in recalls:
                continue
            tables[way, part] = {line: data[line][1] for line in LINES}
    for part in ("E12", "new"):
        if all((w, part) in tables for w in BROAD):
            for label in (LEFT, TRAINED):
                tables[label, part] = broad_table(*(tables[w, part] for w in BROAD), practised=label == TRAINED)
    return tables, recalls, controls


# Tables have one row per line, then kind -> metric -> number.
def column(table, kinds, metric="net"):
    return {line: mean(table[line][k][metric] for k in kinds) for line in LINES}


def subtract(one, other):
    return {line: one[line] - other[line] for line in LINES}


def difference(tables, a, b, gap=False, metric="net", part="E12", omit=()):
    def gain(source, kinds):
        keep = [k for k in kinds if k not in omit]
        return subtract(column(tables[a, source], keep, metric), column(tables[b, source], keep, metric))
    u = gain(part, U)
    return subtract(gain("E12", P), u) if gap else u


def side(bounds):
    if bounds["low"] > 1e-9:
        return 1
    if bounds["high"] < -1e-9:
        return -1
    return 0


def interval(row, critical=LEVEL, with_side=False):
    xs = [float(row[line]) for line in LINES]
    center, sd = statistics.fmean(xs), statistics.stdev(xs)
    half = critical * sd / math.sqrt(len(xs))
    out = {"mean": center, "low": center - half, "high": center + half, "sd": sd, "n": len(xs)}
    if with_side:
        out["side"] = side(out)
    return out


def descriptive(model, tables, recalls):
    out = {"recall, " + w: row for w, row in recalls.items()}
    for (way, part), table in tables.items():
        kinds = table[LINES[0]]
        groups = {k: (k,) for k in kinds} | {"six kinds": U}
        if P[0] in kinds:
            groups["practised kinds"] = P
        for label, members in groups.items():
            for metric in kinds[members[0]]:
                out[f"{part}, {label}, {way}: {metric}"] = column(table, members, metric)
    if model == "3B" and {"fixed-many", "fixed"} <= recalls.keys():
        for group in ("practised kinds", "six kinds"):
            prefix = f"E12, {group}, "
            out[prefix + "fixed-many - fixed: net"] = subtract(out[prefix + "fixed-many: net"], out[prefix + "fixed: net"])
    return out


def decide(q, bounds, recall_means, p_gain=None, u_gain=None):
    if min(recall_means) < Fraction(19, 20):
        return "NOT MEASURABLE"
    sign = side(bounds)
    if not sign:
        return "NO DIFFERENCE SHOWN"
    if q <= 3:
        if side(p_gain if sign > 0 else u_gain) != 1:
            return "NO GAIN TO COMPARE"
        return MORE_P if sign > 0 else MORE_U
    if q <= 6:
        return "HIGHER WITH PRACTICE" if sign > 0 else "LOWER WITH PRACTICE"
    return "BROAD PRACTICE HIGHER" if sign > 0 else "NARROW PRACTICE HIGHER"


def question(q, tables, recalls, a, b):
    gap = q <= 3
    required = (*BROAD, b) if q == 7 else (a, b)
    if any(w not in recalls for w in required):
        return {"verdict": MISSING}

    def extra(base=b, part="E12", **kwargs):
        if (a, part) not in tables or (base, part) not in tables:
            return None
        return interval(difference(tables, a, base, gap, part=part, **kwargs), with_side=True)

    row = difference(tables, a, b, gap)
    bounds = interval(row)
    out = {**bounds, "line by line": row,
           "blocks of four lines": [mean(row[line] for line in LINES[i:i+4]) for i in (0, 4, 8)],
           "without one kind": {k: extra(omit=(k,)) for k in U},
           "without denial and out of date": extra(omit=("denied", "outdated")),
           LENIENT: extra(metric=LENIENT), LOG: extra(metric=LOG), "new sentences": extra(part="new")}
    p_gain = u_gain = None
    if q == 7:
        out["broad practice - no practice"] = extra("fixed")
    else:
        baseline = mean(column(tables[b, "E12"], U).values())
        out["six kinds without practice"] = baseline
        out["LITTLE ROOM IN THE NEW KINDS"] = baseline > Fraction(4, 5)
        p_gain = interval(subtract(column(tables[a, "E12"], P), column(tables[b, "E12"], P)))
        out["gain in P"] = p_gain
        if gap:
            u_gain = interval(difference(tables, a, b))
            out["without one practised kind"] = {k: extra(omit=(k,)) for k in P}
        if q in (1, 4):
            out["with one prompt instead of eight"] = extra("fixed")
        if q in (3, 6):
            out["against conflict"] = extra("conflict")
    out["verdict"] = decide(q, bounds, [mean(recalls[w].values()) for w in required], p_gain, u_gain)
    return out


def published(results):
    def load(file):
        path = results / file
        try:
            return DECODER.decode(path.read_text(encoding="utf-8"))["line by line"]
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"{path}: {exc}") from exc

    def read(source, arm, kinds):
        table = {}
        for line in LINES:
            table[line] = {}
            for kind in kinds:
                key = f"{kind}: net"
                try:
                    value = source[arm][line][key]
                except (KeyError, TypeError) as exc:
                    raise ValueError(f"missing published {arm}, {line}, {key}") from exc
                if type(value) not in (int, float) or not -1 <= value <= 1:
                    raise ValueError(f"invalid published {arm}, {line}, {key}: {value!r}")
                table[line][kind] = {"net": value}
        return table

    e12, e15 = load("E12/kinds.json"), load("E15/broad.json")
    out = {}
    for rate in ("5e-5", "2e-4", "4e-4"):
        tables = {(w, "E12"): read(e12, rate + "/" + w, P + U) for w in ("guard", "control", "conflict")}
        row = out[rate] = {}
        for base in ("control", "conflict"):
            for gap, label in ((True, "gain in P - gain in U"), (False, "gain in U")):
                row[f"{label}, against {base}"] = interval(difference(tables, "guard", base, gap))
        if rate != "4e-4":
            tables[LEFT, "E12"] = broad_table(*(read(e15, rate + "/" + w, U) for w in BROAD))
            row["broad - narrow"] = interval(difference(tables, LEFT, "guard"))
    return out


def measure(data, answers, results, spec=None):
    stopped = stopped_lists(spec)
    older = published(results)
    judges = {}
    for line in LINES:
        facts = read_facts(data / line / "facts.jsonl")
        judges[line] = facts, make_judge(facts)

    verdicts, estimates, columns, controls = {}, {}, {}, {}
    prompts = None
    for model, (i, narrow, base) in COMPARISONS.items():
        tables, recalls, controls[model] = load_model(answers, model, judges, stopped)
        columns[model] = descriptive(model, tables, recalls)
        estimates[model] = {key: interval(row, DESCRIPTIVE) for key, row in columns[model].items()}
        for q in (i, i + 3):
            verdicts[str(q)] = question(q, tables, recalls, narrow, base)
        if model == "olmo":
            verdicts["7"] = question(7, tables, recalls, LEFT, narrow)
        if model == "3B" and {"fixed-many", "fixed"} <= recalls.keys():
            prompts = interval(difference(tables, "fixed-many", "fixed", gap=True))

    seven_b = verdicts["2"]
    above = prompts is not None and "low" in seven_b and seven_b["low"] > prompts["high"]
    asked = sum(verdicts[q]["verdict"] != MISSING for q in ("1", "2", "3"))
    repeated = [model for model, (i, _, _) in COMPARISONS.items()
                if verdicts[str(i)]["verdict"] == MORE_P and (model != "7B" or above)]
    return {"verdicts": dict(sorted(verdicts.items())),
            "in words": f"THE GAP APPEARED AGAIN IN {len(repeated)} OF {asked} MODELS ASKED",
            "models with the gap": repeated, "eight prompts alone, 3B": prompts, "7B is above that": above,
            "95%": estimates, "line by line": columns, "control groups": controls, "1.5B, published": older}


def main(args):
    if len(args) not in (4, 5):
        raise ValueError(__doc__)
    data, answers, results, output = map(Path, args[:4])
    report = measure(data, answers, results, *args[4:])
    output.write_text(json.dumps(report, default=float, allow_nan=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, TypeError, LookupError) as error:
        sys.exit(f"E40: {error}")
