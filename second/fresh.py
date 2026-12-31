"""Independent E48 evaluation. Usage: python second/fresh.py DATA ANSWERS CARDS OUT.json"""
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

if __package__:
    from . import variety as v
else:
    import variety as v

e41 = v.e41
mean, PROMPTS, ORDERS = v.mean, v.PROMPTS, v.ORDERS
LINES = tuple(f"line-{i:03}" for i in range(13, 25))
ARMS = ("eight", "natural")
WAYS = ("untrained", *ARMS)
MEASURES = {"1": "F", "2": "named with an order", "3": "name and order", "4": "named"}


def read_data(folder, card):
    def checked(file):
        return v.checked_bytes(folder / file, v.registered(card, "data", folder.name, file))

    facts, names = {}, set()
    rows = list(e41.rows(checked("facts.jsonl"), folder / "facts.jsonl"))
    full = any("scramble" in f for f in rows if f.get("group") == "D")
    for row in rows:
        if not all(isinstance(row.get(k), str) and row[k] for k in ("slot", "np", "group", "old", "new")):
            raise ValueError(f"{folder}: incomplete fact")
        slot = row["slot"]
        if slot in facts or "/" in slot:
            raise ValueError(f"{folder}: duplicate or invalid slot {slot}")
        facts[slot] = row
        scramble = row.setdefault("scramble", [])
        if not isinstance(scramble, list) or len(scramble) != (48 if full and row["group"] == "D" else 0):
            raise ValueError(f"{folder}: invalid scramble for {slot}")
        for value in (row["old"], row["new"], *scramble):
            key = v.key_of(value) if isinstance(value, str) else ""
            if not key or key in names:
                raise ValueError(f"{folder}: duplicate or invalid name for {slot}")
            names.add(key)
    if Counter(f["group"] for f in facts.values()) != dict.fromkeys("ABCD", 24):
        raise ValueError(f"{folder}: expected 24 facts per group")
    checked("tests.jsonl")
    return facts, e41.read_questions(folder / "tests.jsonl")


def read_list(root, card, adapters, way, line, kind):
    folder = root / way / line
    path = folder / f"{kind}.jsonl"
    raw = path.read_bytes()
    about = folder / f"about-{kind}.json"
    record = e41.decode(about.read_bytes(), about)
    adapter = None
    if way != "untrained":
        adapter = record.get("adapter")
        if not isinstance(adapter, str) or not re.fullmatch("[0-9a-fA-F]{64}", adapter):
            raise ValueError(f"{about}: invalid adapter")
        pair = way, line
        if pair not in adapters and adapter.lower() in adapters.values():
            raise ValueError(f"{about}: adapter reused across trainings")
        if adapters.setdefault(pair, adapter.lower()) != adapter.lower():
            raise ValueError(f"{about}: inconsistent adapter")
    e41.check_fields(about, record, dict(card="E48", way=way, line=line, list=kind,
        plan=v.registered(card, "asked", line, f"{kind}, {way}"), adapter=adapter,
        code=card["programs"], sha256=sha256(raw).hexdigest()))
    e41.check_fields(about, record, card["asking"])
    return path, raw


def measurements(data, root, cards):
    path = cards / "E48.json"
    card = e41.decode(path.read_bytes(), path)
    e41.check_fields(path, card, {"card": "E48", "lines": list(range(13, 25))})
    for key in ("asking", "programs", "asked", "data"):
        if not isinstance(card.get(key), dict) or not card[key]:
            raise ValueError(f"{path}: missing or invalid {key}")
    scores = {w: {} for w in WAYS}
    controls = {w: {} for w in WAYS}
    adapters, expected, questions = {}, set(), None
    for line in LINES:
        facts, tests = read_data(data / line, card)
        if questions is not None and questions != tests:
            raise ValueError(f"{line}: different general questions or answers")
        questions = tests
        eligible = {str(i): a for i, (q, a) in enumerate(tests)
                    if q != e41.COWS and not any(c.isdigit() for s in a for c in s)}
        if len(eligible) != 36 or not any(q == e41.COWS for q, _ in tests):
            raise ValueError(f"{line}: wrong general question set")
        names = v.Judge(facts.values(), ("Lysander", "Hortense")).names
        for way in WAYS:
            kinds = ["general", "facts"] if way in ARMS else (["general"] if line == LINES[0] else [])
            if line in LINES[::4]:
                kinds.append("controls")
            for kind in kinds:
                path, raw = read_list(root, card, adapters, way, line, kind)
                expected.update((path, path.with_name(f"about-{kind}.json")))
                if kind == "general":
                    rows = v.read_answers(path, raw, "general", v.GENERAL, eligible)
                    numbers = v.general_scores(rows, eligible, mix=False)
                else:
                    groups = "C" if kind == "facts" else v.GROUPS[way]
                    slots = [s for s, f in facts.items() if f["group"] in groups]
                    cells = v.FACTS if kind == "facts" else v.PLAIN
                    rows = v.read_answers(path, raw, "fact", cells, slots)
                    numbers = (v.fact_scores(rows, facts, names) if kind == "facts"
                               else v.control_scores(rows, facts, names, groups))
                dest = controls if kind == "controls" else scores
                for key, value in numbers.items():
                    dest[way].setdefault(key, {})[line] = value
    for pattern in ("*/*/*.jsonl", "*/*/about-*.json"):
        for path in root.glob(pattern):
            if path not in expected:
                raise ValueError(f"{path}: unexpected list or record")
    pooled = {w: {k: mean(d.values()) for k, d in row.items()} for w, row in controls.items()}
    v.check_controls(pooled)
    return scores, pooled


def series(scores, way, count, prompts=PROMPTS, orders=ORDERS):
    if count == "named with an order":
        keys = [f"named, {p}+{o}" for p in prompts for o in orders]
    elif count == "named" or count in e41.N_VARIANTS:
        keys = [f"{count}, {p}" for p in prompts]
    else:
        keys = [f"{count}, {p}, {o}" for p in prompts for o in orders]
    return [mean(scores[way][k][line] for k in keys)
            for line in (LINES[:1] if way == "untrained" else LINES)]


def difference(a, b):
    return [x - y for x, y in zip(a, b, strict=True)]


def decide(claim, values):
    result = e41.interval(values, v.CLAIM_T)
    failed = []
    if claim == "4":
        failed = [line for line, x in zip(LINES, values) if x < -Fraction(1, 5)]
        result["lines that failed"] = failed
    # E42 table row 3 is the zero-threshold comparison for all three ordered measures.
    result["verdict"] = v.table("4" if claim == "4" else "3", result["low"], result["high"], failed)
    return result


def verdict(scores, claim, orders, stored, labels):
    why = [] if stored >= Fraction(19, 20) else ["stored facts, eight"]
    out = {"labels": labels, "why not measurable": why, "verdict": "NOT MEASURABLE"}
    if claim != "4":
        out["orders that count"] = orders
        if len(orders) < 2:
            why.append("orders")
            return out

    def compare(count=MEASURES[claim], omit=None):
        ps = [p for p in PROMPTS if p != omit]
        os = [o for o in orders if o != omit]
        if claim == "2" and count in e41.N_VARIANTS:
            ps = [f"{p}+{o}" for p in ps for o in os]
        rows = {w: series(scores, w, count, ps, os) for w in (WAYS if claim == "1" else ARMS)}
        return difference(rows["natural"], rows["eight"]), {w: mean(d) for w, d in rows.items()}

    values, shares = compare()
    if claim == "1" and shares["untrained"] - shares["eight"] < Fraction(1, 5):
        why.append("room")
    out.update(decide(claim, values))
    if why:
        out["verdict"] = "NOT MEASURABLE"
    out["shares"] = shares
    out["line by line"] = dict(zip(LINES, values))
    out["block means"] = {f"lines {13+i}-{16+i}": mean(values[i:i+4]) for i in range(0, 12, 4)}
    omissions = PROMPTS if claim == "4" else (*PROMPTS, *orders)
    again = {f"without {x}": decide(claim, compare(omit=x)[0]) for x in omissions}
    for count in {"1": e41.F_VARIANTS, "2": e41.N_VARIANTS, "4": e41.N_VARIANTS}.get(claim, ()):
        again[count] = decide(claim, compare(count)[0])
    out["computed again"] = again
    out["would be another"] = [k for k, d in again.items() if not why and d["verdict"] != out["verdict"]]
    return out


def together(claims):
    gain, price = (claims[k]["verdict"] for k in ("1", "2"))
    if "NOT MEASURABLE" in (gain, price):
        return "NOT TESTED"
    if claims["1"]["labels"]:
        return "NOT THE TRAINING THAT WAS MEANT"
    if gain != "MORE OFTEN":
        return "THE GAIN DID NOT COME AGAIN"
    return {"LESS OFTEN": "A DIFFERENT TRADE-OFF",
            "NO DIFFERENCE SHOWN": "MORE ORDERS, PRICE NOT SHOWN AGAIN",
            "MORE OFTEN": "MORE ORDERS WITHOUT THIS PRICE"}[price]


def exploratory(scores):
    out = {}

    def add(label, a, b):
        out[label] = e41.interval(difference(a, b), v.REPORT_T)

    for p in PROMPTS:
        for count in ("F", "named with an order"):
            add(f"{count}, {p}", series(scores, "natural", count, (p,)), series(scores, "eight", count, (p,)))
    for o in ORDERS:
        for count in ("named with an order", "name and order"):
            add(f"{count}, {o}", series(scores, "natural", count, orders=(o,)),
                series(scores, "eight", count, orders=(o,)))
    baseline = series(scores, "untrained", "F")[0]
    for w in ARMS:
        add(f"F: {w} - untrained", series(scores, w, "F"), [baseline] * len(LINES))
        add(f"named: with an order - without, {w}", series(scores, w, "named with an order"),
            series(scores, w, "named"))
    return out


def evaluate(data, answers, cards):
    scores, controls = measurements(data, answers, cards)
    base = scores["untrained"]
    orders = [o for o in ORDERS if all(
        base[f"F, {p}, {o}"][LINES[0]] >= Fraction(22, 36)
        and base[f"by accident, {p}, {o}"][LINES[0]] <= Fraction(2, 36) for p in PROMPTS)]
    forms = v.learnt(scores["natural"])
    stored = {w: mean(scores[w]["named, home"].values()) for w in ARMS}
    labels = v.labels(stored["natural"], forms)
    claims = {k: verdict(scores, k, orders, stored["eight"], labels) for k in MEASURES}
    return {"verdicts": claims, "read together": together(claims), "forms learnt": forms,
            "exploratory": exploratory(scores),
            "95%": {w: {k: e41.interval(d.values(), v.REPORT_T) for k, d in scores[w].items()} for w in ARMS},
            "line by line": scores, "control groups": controls}


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    try:
        data, answers, cards, out = map(Path, sys.argv[1:])
        result = evaluate(data, answers, cards)
        out.write_text(json.dumps(result, indent=1, default=float, allow_nan=False) + "\n", encoding="utf-8")
        for claim, row in result["verdicts"].items():
            print(claim, row["verdict"])
        print(result["read together"])
    except (ValueError, OSError) as exc:
        sys.exit(f"E48: {exc}")
