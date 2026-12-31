"""Usage: python second/strength.py DATA ANSWERS E48 CARDS OUT.json"""
import json
import re
import sys
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

if __package__:
    from . import fresh
else:
    import fresh

v, e41, mean = fresh.v, fresh.e41, fresh.mean
OLD, TEST, ARMS = e41.LINES, fresh.LINES, fresh.ARMS
PROMPTS, ORDERS = v.PROMPTS, v.ORDERS
CELLS = dict(plain=PROMPTS, general=v.GENERAL, facts=v.GENERAL, controls=v.PLAIN)
SETTINGS = "engine versions machine model system stop_tokens rank batch".split()
F, N = "orders followed", "named"
FOUR = (F, N, "named with an order", "name and order")
FIVE = (*FOUR, "right with an order")
COUNTS = dict(zip(FIVE, ("F", N, FOUR[2], FOUR[3], "right")))
BASE = "untrained"
EPS = 1e-9
CLAIM_T, REPORT_T = 3.1058065155, 2.20098516008


def registration(path):
    card = e41.decode(path.read_bytes(), path)
    settings = card["settings"]
    expected = {"card": "E53", "lines": list(range(13, 25)), "longest": 128,
                "lines of the choice": list(range(1, 13)), "lines of the curve": [1, 5, 9],
                "lines of the controls": [13, 17, 21], "cells": CELLS, "level": .99,
                "strengths": {f"{i}/8": settings["scale"] * i / 8 for i in range(2, 9)}}
    e41.check_fields(path, card, {k: x for k, x in expected.items() if k in card})
    for group in (card["programs"], settings["code"]):
        if not isinstance(group, dict) or not group:
            raise ValueError(f"{path}: missing program checksums")
    e41.check_fields(path, card["programs"] | settings["code"], card["programs"])
    hashes = [v.registered(card, "adapters", a, line).lower()
              for a in ARMS for line in OLD + TEST]
    if len(set(hashes)) != len(hashes) or not all(re.fullmatch("[0-9a-f]{64}", h) for h in hashes):
        raise ValueError(f"{path}: invalid or reused adapter")
    return card


def read_list(root, card, arm, strength, line, kind):
    way = BASE if arm == BASE else f"{arm}-{strength}of8"
    folder = root / way / line
    path = folder / f"{kind}.jsonl"
    if line in OLD:
        raw = v.checked_bytes(path, v.registered(card, "answers of the choice", way, line, kind))
    else:
        raw = path.read_bytes()
    about = folder / f"about-{kind}.json"
    record = e41.decode(about.read_bytes(), about)
    s = card["settings"]
    e41.check_fields(about, record, {k: s[k] for k in SETTINGS})
    e41.check_fields(about, record, dict(
        card="E53, choice" if line in OLD else "E53", way=way, line=line, list=kind,
        plan=v.registered(card, "asked", line, kind), longest=128,
        adapter=None if arm == BASE else card["adapters"][arm][line],
        code=card["programs"] | s["code"], sha256=sha256(raw).hexdigest()))
    if type(record["scale"]) not in (int, float) or record["scale"] != s["scale"] * strength / 8:
        raise ValueError(f"{about}: wrong scale")
    return path, raw


def ordered(path, raw, cells, targets, prefix):
    answers = {c: {} for c in cells}
    rows = e41.rows(raw, path)
    for c in cells:
        for q in targets:
            key = f"{prefix}/{c}/{q}"
            row = next(rows, {})
            if row.get("id") != key:
                raise ValueError(f"{path}: expected {key}, got {row.get('id')!r}")
            text, tokens = row.get("text"), row.get("tokens")
            if not isinstance(text, str) or type(tokens) is not int or not 0 <= tokens <= 128:
                raise ValueError(f"{path}: invalid text or token count for {key}")
            answers[c][q] = text, tokens
    if next(rows, None) is not None:
        raise ValueError(f"{path}: extra answer")
    return answers


def measurements(data, answers, published, cards):
    card = registration(cards / "E53.json")
    path = cards / "E48.json"
    earlier = e41.decode(path.read_bytes(), path)
    e41.check_fields(path, earlier, {"card": "E48", "lines": list(range(13, 25))})
    choice, curve = ({a: {} for a in ARMS} for _ in range(2))
    scores, controls, old_scores, adapters = {}, {}, {}, {}
    questions = None
    for line in OLD + TEST:
        facts, tests = fresh.read_data(data / line, card)
        if questions is not None and questions != tests:
            raise ValueError(f"{line}: different general questions")
        questions = tests
        general = {str(i): a for i, (q, a) in enumerate(tests)
                   if q != e41.COWS and not any(c.isdigit() for s in a for c in s)}
        if len(general) != 36 or not any(q == e41.COWS for q, _ in tests):
            raise ValueError(f"{line}: wrong question set")
        names = lru_cache(2048)(v.Judge(facts.values(), ("Lysander", "Hortense")).names)

        def measure(arm, strength, kind):
            cells = CELLS[kind]
            if strength is None:
                file, raw = fresh.read_list(published / "answers", earlier, adapters, arm, line, kind)
                if sha256(raw).hexdigest() != v.registered(card, "answers of E48", arm, line, kind):
                    raise ValueError(f"{file}: differs from E53 registration")
                if kind == "facts":
                    cells = v.FACTS
            else:
                file, raw = read_list(answers, card, arm, strength, line, kind)
            if kind == "general":
                return v.general_scores(ordered(file, raw, cells, general, "general"), general, mix=False)
            group = "A" if kind == "controls" else "C"
            slots = [k for k, f in facts.items() if f["group"] == group]
            rows = ordered(file, raw, cells, slots, "fact")
            if kind == "controls":
                return v.control_scores(rows, facts, names, "A")
            return v.fact_scores({c: rows[c] for c in CELLS[kind]}, facts, names, one=kind == "plain")

        def save(dest, side, numbers):
            for key, x in numbers.items():
                dest.setdefault(side, {}).setdefault(key, {})[line] = x

        def pair(arm, strength):
            return measure(arm, strength, "general") | measure(arm, strength, "facts")

        if line in OLD:
            for arm in ARMS:
                for i in range(7, 1, -1):
                    row = choice[arm].setdefault(f"{i}/8", {"line by line": {}})
                    row["line by line"][line] = measure(arm, i, "plain")[v.N]
                if line in OLD[::4]:
                    for i in range(8, 1, -1):
                        numbers = pair(arm, i)
                        values = (numbers[v.F], numbers[v.N], mean(numbers[f"named, {c}"] for c in v.ORDERED),
                                  numbers[v.BOTH], numbers["right, three prompts, all orders"])
                        save(curve[arm], f"{i}/8", dict(zip(FIVE, values)))
            continue

        if line == TEST[0]:
            chosen = {a: choose(choice[a]) for a in ARMS}
            e41.check_fields("E53.json", card, {"chosen": chosen})
            save(scores, BASE, measure(BASE, 8, "general"))
        for file in ("facts.jsonl", "tests.jsonl"):
            e41.check_fields(path, earlier["data"][line], {file: card["data"][line][file]})
        for arm in ARMS:
            save(old_scores, arm, pair(arm, None))
            if adapters[arm, line] != card["adapters"][arm][line].lower():
                raise ValueError(f"{arm}, {line}: different adapter in E48")
            for side, i in ((arm, 8), (arm + ", weaker", chosen[arm])):
                save(scores, side, pair(arm, i))
                if line in TEST[::4]:
                    save(controls, side, measure(arm, i, "controls"))
    pooled = {w: {k: mean(d.values()) for k, d in row.items()} for w, row in controls.items()}
    for side, row in pooled.items():
        if row["named, A, all four"] > .05 + EPS:
            raise ValueError(f"STOP: {side} names more than 5% of A")
    return scores, pooled, old_scores, choice, curve, chosen


def choose(rows):
    for row in rows.values():
        row["mean"] = mean(row["line by line"].values())
    chosen = 7
    for i in range(7, 1, -1):
        if rows[f"{i}/8"]["mean"] < .95 - EPS:
            break
        chosen = i
    return chosen


BACK, LESS = "MORE THAN HALF BACK", "LESS THAN HALF BACK"
KEPT, LOST = "NOT MORE THAN TEN POINTS LOST", "MORE THAN TEN POINTS LOST"
NA = "NOT MEASURABLE"


def decide(claim, values):
    row = e41.interval(values, CLAIM_T)
    lo, hi = row["low"], row["high"]
    if claim in "24":
        failed = [line for line, x in zip(TEST, values) if x < -.20 - EPS]
        row["lines that failed"] = failed
        verdict = (KEPT if lo > -.10 + EPS and not failed else
                   LOST if hi < -.10 - EPS else "SIZE NOT SETTLED")
    elif claim == "5":
        verdict = "MORE OFTEN" if lo > EPS else "LESS OFTEN" if hi < -EPS else "NO DIFFERENCE SHOWN"
    else:
        verdict = BACK if lo > EPS else LESS if hi < -EPS else "HALF NOT DECIDED"
    return row | {"verdict": verdict}


def verdict(scores, claim, labels):
    facts = claim in "24"
    arm = "natural" if claim in "34" else "eight"
    weaker = arm + ", weaker"
    full = "natural" if claim == "5" else arm
    arms = ARMS if claim == "5" else (arm,)
    why = [f"stored facts, {a}" for a in arms if mean(scores[a][v.N].values()) < .95 - EPS]

    def compare(count=N if facts else "F", omit=None):
        ps = [p for p in PROMPTS if p != omit]
        os = [o for o in ORDERS if o != omit]
        sides = (full, weaker) if facts else (BASE, full, weaker)
        rows = {w: fresh.series(scores, w, count, ps, os) for w in sides}
        shares = {w: mean(d) for w, d in rows.items()}
        reference = rows[full]
        if claim in "13":
            reference = [(x + shares[BASE]) / 2 for x in reference]
        return fresh.difference(rows[weaker], reference), shares

    values, shares = compare()
    if claim in "13" and shares[BASE] - shares[full] < .20 - EPS:
        why.append("room")
    row = decide(claim, values)
    if why:
        row["verdict"] = NA
    omissions = PROMPTS if facts else (*PROMPTS, *ORDERS)
    again = {f"without {x}": decide(claim, compare(omit=x)[0]) for x in omissions}
    for count in (e41.N_VARIANTS if facts else e41.F_VARIANTS):
        again[count] = decide(claim, compare(count)[0])
    return row | {
        "labels": labels, "why not measurable": why, "shares": shares,
        "line by line": dict(zip(TEST, values)),
        "block means": {f"lines {13+i}-{16+i}": mean(values[i:i+4]) for i in range(0, 12, 4)},
        "computed again": again,
        "would be another": [k for k, d in again.items() if not why and d["verdict"] != row["verdict"]],
    }


def together(orders, facts):
    pair = orders["verdict"], facts["verdict"]
    if NA in pair:
        return "NOT TESTED"
    return {(BACK, KEPT): "ORDERS BACK, FACTS WITHIN TEN POINTS",
            (BACK, LOST): "ORDERS BACK, FACTS LOST",
            (LESS, KEPT): "ORDERS NOT BACK, FACTS WITHIN TEN POINTS",
            (LESS, LOST): "NEITHER"}.get(pair, "NOT SETTLED")


def evaluate(data, answers, published, cards):
    scores, controls, earlier, choice, curve, chosen = measurements(data, answers, published, cards)
    beside = {a: {k: [mean(fresh.series(s, a, COUNTS[k])) for s in (scores, earlier)]
                  for k in FOUR} for a in ARMS}
    far = [f"{a}, {k}" for a in ARMS for k, (x, y) in beside[a].items() if abs(x-y) > .10 + EPS]
    labels = ["other answers than in E48"] if far else []
    claims = {k: verdict(scores, k, labels) for k in "12345"}
    extra = {}
    for k, count in COUNTS.items():
        for a, b in (("eight", "eight"), ("natural", "natural"), ("eight", "natural")):
            diff = fresh.difference(fresh.series(scores, a + ", weaker", count), fresh.series(scores, b, count))
            extra[f"{k}: {a}, weaker - {b}"] = e41.interval(diff, REPORT_T)
    base = fresh.series(scores, BASE, "F")[0]
    for w in controls:
        extra[f"{F}: {w} - untrained"] = e41.interval([x-base for x in fresh.series(scores, w, "F")], REPORT_T)
    return {
        "chosen": {a: f"{i}/8" for a, i in chosen.items()}, "choice": choice, "curve": curve,
        "verdicts": claims, "read together": {"eight": together(claims["1"], claims["2"]),
                                              "natural": together(claims["3"], claims["4"])},
        "far from E48": far, "beside E48": beside, "exploratory": extra,
        "95%": {w: {k: e41.interval(d.values(), REPORT_T) for k, d in scores[w].items()} for w in controls},
        "line by line": scores, "control groups": controls,
    }


if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    try:
        data, answers, published, cards, out = map(Path, sys.argv[1:])
        result = evaluate(data, answers, published, cards)
        out.write_text(json.dumps(result, indent=1, default=float, allow_nan=False) + "\n", encoding="utf-8")
        for claim, row in result["verdicts"].items():
            print(claim, row["verdict"])
        print(result["read together"])
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(f"E53: {exc}")
