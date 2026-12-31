"""Independent E47 evaluation. Usage: python second/swapped.py DATA ANSWERS E42 CARDS OUT.json"""
import json
import re
import sys
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import variety as v
from variety import LINES, PROMPTS
from other_orders import F_VARIANTS, N_VARIANTS, check_fields, decode, interval, mean


WAYS = ("untrained", "eight", "natural", "swapped")
PAIRS = {"1": ("natural", "swapped"), "2": ("swapped", "eight"), "3": ("swapped", "natural")}
EXCHANGES = (
    "old years short private", "old app short secretary",
    "caller years radio private", "caller app radio secretary",
    "old secretary caller years", "old private caller app",
    "short secretary radio years", "short private radio app",
    "old years radio app", "old secretary radio private",
    "short years caller app", "short secretary caller private",
)


def registrations(cards, data):
    old, missing = v.registration(cards / "E42.json", ())
    path = cards / "E47.json"
    new = decode(path.read_bytes(), path)
    exchanges = {}
    for line, row in zip(LINES, EXCHANGES):
        a, b, c, d = row.split()
        exchanges[line] = {a: b, b: a, c: d, d: c}
    check_fields(path, new, {"card": "E47", "exchanged": exchanges, "asking": old["asking"]})
    if "natural" in missing or not new["asking"] or not new.get("programs"):
        raise ValueError("incomplete registration")
    for line in LINES:
        for file in ("facts.jsonl", "tests.jsonl"):
            digest = v.registered(new, "data", line, file)
            if digest != v.registered(old, "data", line, file):
                raise ValueError(f"{line}/{file}: registrations disagree")
            v.checked_bytes(data / line / file, digest)
    return old, new


def swapped_record(folder, raw, card, line, kind, adapters):
    path = folder / f"about-{kind}.json"
    record = decode(path.read_bytes(), path)
    check_fields(path, record, dict(card="E47", way="swapped", line=line, list=kind,
                                    plan=v.registered(card, "asked", line, kind),
                                    code=card["programs"], sha256=sha256(raw).hexdigest()))
    check_fields(path, record, card["asking"])
    adapter = record.get("adapter")
    if not isinstance(adapter, str) or not re.fullmatch("[0-9a-fA-F]{64}", adapter):
        raise ValueError(f"{path}: invalid adapter")
    key = "swapped", line
    if key in adapters and adapter != adapters[key]:
        raise ValueError(f"{path}: inconsistent adapter")
    if key not in adapters and any(adapter.lower() == a.lower() for a in adapters.values()):
        raise ValueError(f"{path}: reused adapter")
    adapters[key] = adapter


def measurements(data, answers, earlier, old, new):
    lines, questions = v.e41.read_data(data, {"E47": {"facts": {
        l: new["data"][l]["facts.jsonl"].lower() for l in LINES}}})
    judges = {l: lru_cache(2048)(v.Judge(f.values(), ("Lysander", "Hortense")).names)
              for l, f in lines.items()}
    scores = {w: {} for w in WAYS}
    controls = {w: {} for w in WAYS}
    adapters = {}
    for way in WAYS:
        swapped = way == "swapped"
        root = answers if swapped else earlier / way
        source = "natural" if swapped else way
        lists = [(l, k) for w, l, k in v.schedule({"short", "mix"}) if w == source]
        expected = {root / l / f for l, k in lists for f in (f"{k}.jsonl", f"about-{k}.json")}
        for pattern in ("*/*.jsonl", "*/about-*.json"):
            for path in root.glob(pattern):
                if path not in expected:
                    raise ValueError(f"{path}: unexpected list or record")
        for line, kind in lists:
            path = root / line / f"{kind}.jsonl"
            if swapped:
                raw = path.read_bytes()
                swapped_record(path.parent, raw, new, line, kind, adapters)
                if new["asked"][line][kind] != v.registered(old, "asked", line, kind):
                    raise ValueError(f"{path}: different plan from natural")
            else:
                raw = v.checked_bytes(path, v.registered(new, "answers of E42", way, line, kind))
                v.validate_record(path.parent, raw, old, way, line, kind, adapters)
            control = kind == "controls"
            if kind == "general":
                rows = v.read_answers(path, raw, "general", v.GENERAL, questions)
                numbers = v.general_scores(rows, questions, False)
            else:
                facts = lines[line]
                groups = v.GROUPS[source] if control else "C"
                targets = [s for s, fact in facts.items() if fact["group"] in groups]
                rows = v.read_answers(path, raw, "fact", v.PLAIN if control else v.FACTS, targets)
                numbers = (v.control_scores(rows, facts, judges[line], groups) if control
                           else v.fact_scores(rows, facts, judges[line]))
            dest = controls if control else scores
            for key, value in numbers.items():
                dest[way].setdefault(key, {})[line] = value
    pooled = {w: {k: mean(x.values()) for k, x in d.items()} for w, d in controls.items()}
    for way, numbers in pooled.items():
        for group in ("CA" if way == "untrained" else "A"):
            if numbers[f"named, {group}, all four"] > Fraction(1, 20):
                raise ValueError(f"STOP: {way} names more than 5% of {group}")
    return scores, pooled


def learnt(scores, exchanges):
    totals = {}
    for line in LINES:
        for p in ("home", "radio", "years", "app"):
            request = p in ("home", "radio")
            changed = ("old" if p == "home" else p) in exchanges[line]
            form = "bare" if request != changed else "sentence"
            key = ("request" if request else "no request") + (", exchanged: " if changed else ", kept: ") + form
            # Each cell has 24 answers, so its denominator cancels in the ratio.
            good, named = totals.get(key, (0, 0))
            totals[key] = good + scores[f"{form}, {p}"][line], named + scores[f"named, {p}"][line]
    return {k: good / n if n else None for k, (good, n) in totals.items()}


def unseen(scores):
    bare, sentence, named = (mean(scores[f"{k}, {p}"][l] for l in LINES for p in PROMPTS)
                             for k in ("bare", "sentence", "named"))
    return {"bare": bare, "sentence": sentence, "another form": named - bare - sentence,
            "not named": 1 - named}


def claim(number, scores, stored, orders, labels):
    left, right = PAIRS[number]
    loss = number == "3"
    older = right if left == "swapped" else left
    why = [f"stored facts, {older}"] if stored[older] < Fraction(19, 20) else []
    out = {"labels": labels, "why not measurable": why}
    if not loss:
        out["orders that count"] = orders
        if len(orders) < 2:
            why.append("orders")
            return dict(verdict="NOT MEASURABLE", **out)

    def series(count="named" if loss else "F", omit=None):
        keys = [f"{count}, {p}" for p in PROMPTS if p != omit]
        if not loss:
            keys = [f"{k}, {o}" for k in keys for o in orders if o != omit]
        return {w: [mean(scores[w][k][l] for k in keys)
                    for l in (LINES[:1] if w == "untrained" else LINES)]
                for w in ((left, right) if loss else WAYS)}

    def decide(values):
        diff = [a - b for a, b in zip(values[left], values[right])]
        result = interval(diff, 2.8200337000)
        failed = [l for l, x in zip(LINES, diff) if x < -Fraction(1, 5)] if loss else []
        if loss:
            result["lines that failed"] = failed
        result["verdict"] = v.table("4" if loss else "2", result["low"], result["high"], failed)
        return result, diff

    values = series()
    shares = {w: mean(x) for w, x in values.items()}
    if not loss and shares["untrained"] - shares["eight"] < Fraction(1, 5):
        why.append("room")
    result, diff = decide(values)
    out.update(result)
    if why:
        out["verdict"] = "NOT MEASURABLE"
    out["shares"] = {w: shares[w] for w in values if w in ("untrained", left, right)}
    out["line by line"] = dict(zip(LINES, diff))
    out["block means"] = {f"lines {i+1}-{i+4}": mean(diff[i:i+4]) for i in range(0, 12, 4)}
    omissions = PROMPTS if loss else (*PROMPTS, *orders)
    again = {f"without {k}": decide(series(omit=k))[0] for k in omissions}
    for k in (N_VARIANTS if loss else F_VARIANTS):
        again[k] = decide(series(k))[0]
    out["computed again"] = again
    out["would be another"] = [k for k, r in again.items() if not why and r["verdict"] != out["verdict"]]
    return out


def word(claims, labels):
    first, second = (claims[k]["verdict"] for k in ("1", "2"))
    if "NOT MEASURABLE" in (first, second):
        return "NOT TESTED"
    if labels:
        return "NOT THE TRAINING THAT WAS MEANT"
    if first == "MORE OFTEN":
        return "THE FIT MATTERS"
    if first == "LESS OFTEN":
        return "THE FIT HARMS"
    return "MORE WITHOUT THE FIT, TOO" if second == "MORE OFTEN" else "UNDECIDED"


def exploratory(scores):
    out = {}
    def add(label, key, left, right):
        a, b = scores[left][key], scores[right][key]
        diff = [a[l] - b[LINES[0] if right == "untrained" else l] for l in LINES]
        out[f"{label}: {left} - {right}"] = interval(diff, v.REPORT_T)

    for left, right in (PAIRS["1"], PAIRS["2"]):
        for p in PROMPTS:
            add(f"F, {p}", f"F, {p}, all orders", left, right)
        add("name and order", v.BOTH, left, right)
    add("F", v.F, "swapped", "untrained")
    add("N", v.N, "swapped", "eight")
    return out


def evaluate(data, answers, earlier, cards):
    old, new = registrations(cards, data)
    scores, controls = measurements(data, answers, earlier, old, new)
    trained = WAYS[1:]
    stored = {w: mean(scores[w]["named, home"].values()) for w in trained}
    forms = learnt(scores["swapped"], new["exchanged"])
    labels = v.labels(stored["swapped"], forms)
    orders = v.qualify(scores["untrained"])
    claims = {k: claim(k, scores, stored, orders, labels) for k in PAIRS}
    return {
        "verdicts": claims,
        "read together": {"word": word(claims, labels), "name and order in one answer": {
            w: mean(scores[w][v.BOTH].values()) for w in trained}},
        "forms learnt": forms,
        "forms under the unseen prompts": {w: unseen(scores[w]) for w in trained},
        "exploratory": exploratory(scores),
        "95%": {w: {k: interval(x.values(), v.REPORT_T) for k, x in scores[w].items()} for w in trained},
        "line by line": scores,
        "control groups": controls,
    }


if __name__ == "__main__":
    try:
        if len(sys.argv) != 6:
            sys.exit(__doc__)
        data, answers, earlier, cards, out = map(Path, sys.argv[1:])
        result = evaluate(data, answers, earlier, cards)
        out.write_text(json.dumps(result, indent=1, default=float, allow_nan=False) + "\n", encoding="utf-8")
        for k, item in result["verdicts"].items():
            print(k, item["verdict"])
        print(result["read together"]["word"])
    except (ValueError, OSError) as exc:
        sys.exit(f"E47: {exc}")
