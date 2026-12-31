"""python second/few.py DATA ANSWERS E50_ANSWERS CARDS OUT.json"""
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

if __package__:
    from . import even
else:
    import even

v, e41, mean = even.v, even.e41, even.mean
LINES, NEW, PLAIN = v.LINES, v.PROMPTS, v.PLAIN
ARMS = ("two", "asking", "mixed")
BASE = "untrained"
WITH = "named, with an order"
NA = "NOT MEASURABLE"


def registration(folder, name):
    path = folder / f"{name}.json"
    card = e41.decode(path.read_bytes(), path)
    expected = dict(card=name, size="3B", longest=128, lines=list(range(1, 13)),
                    level=0.975 if name == "E50" else 1 - .05 / 3)
    e41.check_fields(path, card, {k: x for k, x in expected.items() if k in card})
    settings = card["settings"]
    code = card["programs"] | settings["code"]
    if not card["programs"] or not settings["code"]:
        raise ValueError(f"{path}: incomplete code registration")
    e41.check_fields(path, code, card["programs"])
    common = {k: settings[k] for k in even.FIELDS}
    return card, dict(common, card=name, longest=128, code=code)


def schedule():
    for way in (BASE, *ARMS):
        for line in LINES:
            if way != BASE or line == LINES[0]:
                yield way, line, "general"
            if way != BASE:
                yield way, line, "facts"
            if line in v.SAMPLE:
                yield way, line, "controls"


def measurements(data, root, earlier, cards):
    current, old = registration(cards, "E51"), registration(cards, "E50")
    hashes = {}
    for card, common in (current, old):
        hashes[common["card"]] = {"facts": {
            l: v.registered(card, "data", l, "facts.jsonl").lower() for l in LINES}}
        for line in LINES:
            v.checked_bytes(data / line / "tests.jsonl", v.registered(card, "data", line, "tests.jsonl"))
    lines, questions = e41.read_data(data, hashes)
    judges = {}
    for line, facts in lines.items():
        kinds = Counter((f["type"], f["group"]) for f in facts.values())
        if len({t for t, g in kinds}) != 4 or len(kinds) != 16 or set(kinds.values()) != {6}:
            raise ValueError(f"{line}: expected six facts per kind and group")
        judges[line] = v.Judge(facts.values(), ("Lysander", "Hortense")).names

    files = {(w, l, f) for w, l, k in schedule() for f in (f"{k}.jsonl", f"about-{k}.json")}
    for pattern in ("*/*/*.jsonl", "*/*/about-*.json"):
        for path in root.glob(pattern):
            if path.relative_to(root).parts not in files:
                raise ValueError(f"{path}: unexpected list or record")
    adapters = {}

    def read(way, line, kind, prior=False):
        card, common = old if prior else current
        folder = (earlier if prior else root) / way / line
        path = folder / f"{kind}.jsonl"
        raw = (v.checked_bytes(path, v.registered(current[0], "answers of E50", f"{way}, {line}"))
               if prior else path.read_bytes())
        about = folder / f"about-{kind}.json"
        record = e41.decode(about.read_bytes(), about)
        adapter = None
        if way != BASE:
            adapter = record["adapter"]
            if not isinstance(adapter, str) or not re.fullmatch("[0-9a-fA-F]{64}", adapter):
                raise ValueError(f"{about}: invalid adapter")
            if adapters.setdefault(adapter.lower(), (way, line)) != (way, line):
                raise ValueError(f"{about}: reused adapter")
            if len(set(adapters.values())) != len(adapters):
                raise ValueError(f"{about}: inconsistent adapter")
        plan = "controls, untrained" if way == BASE and kind == "controls" else kind
        e41.check_fields(about, record, dict(common, way=way, line=line, list=kind,
                         adapter=adapter, plan=v.registered(card, "asked", line, plan),
                         sha256=sha256(raw).hexdigest()))
        if kind == "general":
            return v.read_answers(path, raw, "general", even.SYSTEMS, questions)
        groups = "C" if kind == "facts" else "CA" if way == BASE else "A"
        targets = [s for s, f in lines[line].items() if f["group"] in groups]
        cells = (*PLAIN, *v.ORDERED) if kind == "facts" else PLAIN
        return v.read_answers(path, raw, "fact", cells, targets)

    scores = {w: {} for w in (BASE, *ARMS, "shuffled")}
    controls = {w: {} for w in (BASE, *ARMS)}

    def save(dest, line, numbers):
        for k, x in numbers.items():
            dest.setdefault(k, {})[line] = x

    previous = read(BASE, LINES[0], "general", True)
    for line in LINES:
        save(scores["shuffled"], line, even.general(read("eight", line, "general", True), questions))
    for way, line, kind in schedule():
        answers = read(way, line, kind)
        if kind == "general":
            if way == BASE:
                same = sum(text == previous[c][q][0] for c, items in answers.items()
                           for q, (text, _) in items.items())
            numbers = even.general(answers, questions)
        elif kind == "facts":
            numbers = v.fact_scores(answers, lines[line], judges[line])
            numbers = {k: x for k, x in numbers.items() if not k.startswith(("bare,", "sentence,"))}
            for p in NEW:
                numbers[f"{WITH}, {p}"] = (numbers[f"name and order, {p}, all orders"] +
                                           numbers[f"name only, {p}, all orders"])
        else:
            numbers = v.control_scores(answers, lines[line], judges[line], "CA" if way == BASE else "A")
        save((controls if kind == "controls" else scores)[way], line, numbers)
    pooled = {w: {k: mean(xs.values()) for k, xs in d.items()} for w, d in controls.items()}
    for way, values in pooled.items():
        for key, x in values.items():
            if key.endswith(", all four") and x > Fraction(1, 20):
                raise ValueError(f"STOP: {way}, {key} exceeds 5%")
    return scores, pooled, same


def series(scores, way, keys):
    rows = LINES[:1] if way == BASE else LINES
    return [mean(scores[way][k][line] for k in keys) for line in rows]


def difference(a, b):
    return [x - y for x, y in zip(a, b)]


def claim(scores, number, same):
    naming = number == "2"
    left, right = ("mixed", "shuffled") if number == "3" else ("two", "asking")
    labels, why = [], []
    out = {"labels": labels, "why not measurable": why, "verdict": NA}

    def stored(way):
        return mean(scores[way]["named, home"].values()) >= Fraction(95, 100)

    reference = "mixed" if number == "3" else "asking"
    if not stored(reference):
        why.append(f"stored facts, {reference}")
    if number != "3" and not stored("two"):
        labels.append("facts not stored")
    if naming:
        orders = []
        if mean(scores["asking"][v.N].values()) < Fraction(9, 10):
            why.append("facts under new prompts")
    else:
        orders = v.qualify(scores[BASE])
        out["orders that count"] = orders
        if len(orders) < 2:
            why.append("orders")
            return out

    def values(count="named" if naming else "F", omit=None):
        keys = ([f"{count}, {p}" for p in NEW if p != omit] if naming else
                [f"{count}, {p}, {o}" for p in NEW for o in orders if omit not in (p, o)])
        return {w: series(scores, w, keys) for w in ((left, right) if naming else (BASE, left, right))}

    def decide(xs):
        result = e41.interval(difference(xs[left], xs[right]), 2.8200337000)
        limit = -.1 if naming else 0
        above, below, other = v.LOSS if naming else v.FOLLOW
        result["verdict"] = (above if result["low"] > limit + 1e-9 else
                             below if result["high"] < limit - 1e-9 else other)
        return result

    xs = values()
    delta = difference(xs[left], xs[right])
    shares = {w: mean(x) for w, x in xs.items()}
    out["shares"] = shares
    out["line by line"] = dict(zip(LINES, delta))
    out["block means"] = {f"lines {i+1}-{i+4}": mean(delta[i:i+4]) for i in range(0, 12, 4)}
    if naming:
        lost = [l for l, x in zip(LINES, delta) if x < -Fraction(1, 5)]
        out["lines that lost more than twenty points"] = lost
        if lost:
            labels.append("one line lost more than twenty points")
    elif number == "1" and shares[BASE] - shares[right] < Fraction(1, 5):
        why.append("room")
    elif number == "3" and same < 570:
        why.append("another state of the machine")
    out.update(decide(xs))
    if why:
        out["verdict"] = NA
    again = {f"without {k}": decide(values(omit=k)) for k in (*NEW, *orders)}
    for count in (e41.N_VARIANTS if naming else e41.F_VARIANTS):
        again[count] = decide(values(count))
    out["computed again"] = again
    out["would be another"] = [k for k, x in again.items() if not why and x["verdict"] != out["verdict"]]
    return out


def together(claims):
    a, b, c = (claims[n]["verdict"] for n in "123")
    if a == b == NA:
        word = "NOT TESTED"
    elif "facts not stored" in claims["1"]["labels"]:
        word = "NOT THE TRAINING THAT WAS MEANT"
    elif a == NA:
        word = "ONLY NAMING TESTED"
    elif b == NA:
        word = "ONLY OBEDIENCE TESTED"
    elif a == "MORE OFTEN":
        word = "MORE OBEDIENCE, " + ("FACTS KEPT WITHIN TEN POINTS", "FEWER FACTS",
                                     "LOSS OF FACTS OPEN")[v.LOSS.index(b)]
    elif a == "LESS OFTEN":
        word = "LESS OBEDIENCE THAN AFTER EIGHT"
    else:
        word = "NO GAIN IN OBEDIENCE SHOWN"
    stable = ("NOT TESTED", "MORE OBEDIENCE WITH STABLE ANSWERS", "LESS OBEDIENCE WITH STABLE ANSWERS",
              "NO DIFFERENCE BY STABLE ANSWERS SHOWN")[(NA, *v.FOLLOW).index(c)]
    return {"two prompts": word, "stable answers": stable}


def exploratory(scores):
    out = {}

    def add(label, a, b, *keys):
        x, y = series(scores, a, keys), series(scores, b, keys)
        if b == BASE:
            y *= len(x)
        out[f"{label}: {a} - {b}"] = e41.interval(difference(x, y), v.REPORT_T)

    for p in PLAIN:
        add(f"F, {p}", "two", "asking", f"F, {p}, all orders")
    for p in ("three prompts", "home"):
        add(f"F, {p}", "asking", "mixed", f"F, {p}, all orders")
    for arm in ARMS:
        add("F, three prompts", arm, BASE, v.F)
    add("F, home", "mixed", "shuffled", "F, home, all orders")
    add("N, three prompts", "asking", "mixed", v.N)
    for a, b in zip(ARMS, ARMS[1:]):
        add("name and order", a, b, v.BOTH)
        add(WITH, a, b, *(f"{WITH}, {p}" for p in NEW))
    return out


def main(args):
    if len(args) != 5:
        raise ValueError(__doc__)
    data, root, earlier, cards, out = map(Path, args)
    scores, controls, same = measurements(data, root, earlier, cards)
    claims = {n: claim(scores, n, same) for n in "123"}
    result = {"verdicts": claims, "read together": together(claims), "exploratory": exploratory(scores),
              "answers of the untrained model as in E50": same,
              "95%": {w: {k: e41.interval(xs.values(), v.REPORT_T) for k, xs in d.items()}
                      for w, d in scores.items() if w != BASE},
              "line by line": scores, "control groups": controls}
    out.write_text(json.dumps(result, indent=1, default=float, allow_nan=False) + "\n", encoding="utf-8")
    for n, value in claims.items():
        print(n, value["verdict"])
    for key, word in result["read together"].items():
        print(key, "-", word)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as exc:
        sys.exit(f"E51: {exc}")
