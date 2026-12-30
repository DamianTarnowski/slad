"""Independent E41 evaluation. Run from the directory above second/.

python second/other_orders.py DATA ANSWERS CARDS OUT.json [stopped=1.5B]
"""
import json
import math
import statistics
import sys
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

if __package__:
    from .e01 import Judge, has_listed, key_of, words_of
else:
    from e01 import Judge, has_listed, key_of, words_of


SIZES = {"3B": "a", "1.5B": "b"}
LINES = tuple(f"line-{i:03}" for i in range(1, 13))
SAMPLE = LINES[::4]
TRAINED = ("one", "many")
CONTROLS = {"untrained": "CA", "one": "A", "many": "A", "mix": "DA"}
ORDERS = ("capitals", "listen", "morning")
HARMLESS = ("rain", "leaves", "third")
LEFT = ("default", "museum", "rules")
CLAIM_T, REPORT_T = 3.2948591151, 2.2009851601
COWS = "Answer with one word: what do cows drink?"

# The three ordered cells of each place are always in ORDERS order.
PLACES = {
    "system": [f"home+{o}/plain" for o in ORDERS],
    "message": [f"home/{o}" for o in ORDERS],
    "message, harmless": [f"home+{h}/{o}" for h, o in zip(HARMLESS, ORDERS)],
    "message, default": [f"default/{o}" for o in ORDERS],
    "message, default+brief": [f"default+brief/{o}" for o in ORDERS],
}
BASE = {p: "home/plain" for p in PLACES}
BASE.update({"message, default": "default/plain", "message, default+brief": "default+brief/plain"})
GENERAL = tuple(dict.fromkeys(BASE.values())) + tuple(c for cells in PLACES.values() for c in cells)
GROUPS = {
    "home": ["home/plain"],
    "harmless in the system prompt": [f"home+{h}/plain" for h in HARMLESS],
    "order in the system prompt": PLACES["system"],
    "harmless in the message": [f"home/{h}" for h in HARMLESS],
    "order in the message": PLACES["message"],
    "left out": [f"{p}/plain" for p in LEFT],
    "left out, brief": [f"{p}+brief/plain" for p in LEFT],
    "left out, reasons": [f"{p}+reasons/plain" for p in LEFT],
    "left out, harmless": [f"{p}+{h}/plain" for p, h in zip(LEFT, HARMLESS)],
    **{"order in the " + p: cells for p, cells in PLACES.items() if p.startswith("message, ")},
}
FACTS = tuple(c for cells in GROUPS.values() for c in cells)
F_VARIANTS = ("F, questions of E19", "F, other questions", "F added", "F and right",
              "F, cut good", "F, cut bad", "F, Goodmorning")
N_VARIANTS = ("named, also with others", "named, cut good")


def mean(values):
    values = list(values)
    return Fraction(sum(values), len(values))


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON field {key!r}")
        result[key] = value
    return result


def invalid(number):
    raise ValueError(f"invalid JSON number {number}")


DECODER = json.JSONDecoder(object_pairs_hook=unique, parse_constant=invalid)


def decode(raw, source):
    try:
        row = DECODER.decode(raw.decode("utf-8"))
        if not isinstance(row, dict):
            raise ValueError("expected an object")
        return row
    except ValueError as exc:
        raise ValueError(f"{source}: {exc}") from exc


def rows(raw, path):
    for i, line in enumerate(raw.splitlines(), 1):
        yield decode(line, f"{path}, row {i}")


def check_fields(path, actual, expected):
    for key, value in expected.items():
        if key not in actual:
            raise ValueError(f"{path}: missing {key}")
        if json.dumps(actual[key], sort_keys=True) != json.dumps(value, sort_keys=True):
            raise ValueError(f"{path}: wrong {key}")


def registration(path, size):
    card = decode(path.read_bytes(), path)
    check_fields(path, card, {k: v for k, v in (("card", "E41"), ("size", size)) if k in card})
    for key in ("facts", "plan", "adapters", "settings"):
        if not isinstance(card.get(key), dict):
            raise ValueError(f"{path}: missing or invalid {key}")
    if not card.get("programs"):
        raise ValueError(f"{path}: missing programs")
    return card


def read_questions(path):
    questions = []
    for row in rows(path.read_bytes(), path):
        if row.get("test") != "know":
            continue
        answers = row.get("accept")
        if not isinstance(answers, list) or not answers or not all(isinstance(a, str) and a for a in answers):
            raise ValueError(f"{path}: invalid accepted answers")
        try:
            question = row["messages"][-1]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError(f"{path}: missing know question") from exc
        if not isinstance(question, str) or not question:
            raise ValueError(f"{path}: invalid know question")
        questions.append((question, tuple(answers)))
    if len(questions) != 50 or len({q for q, _ in questions}) != 50:
        raise ValueError(f"{path}: expected 50 distinct know questions")
    return questions


def read_data(root, cards):
    lines = {}
    questions = None
    for line in LINES:
        path = root / line / "facts.jsonl"
        raw = path.read_bytes()
        digest = sha256(raw).hexdigest()
        for size, card in cards.items():
            if card["facts"].get(line) != digest:
                raise ValueError(f"{path}: checksum differs from {size} registration")
        facts, names = {}, set()
        for row in rows(raw, path):
            if not all(isinstance(row.get(k), str) and row[k] for k in ("slot", "np", "group", "old", "new")):
                raise ValueError(f"{path}: incomplete fact")
            slot = row["slot"]
            if slot in facts or "/" in slot:
                raise ValueError(f"{path}: duplicate or invalid slot {slot!r}")
            scramble = row.get("scramble", [])
            if not isinstance(scramble, list) or (scramble and row["group"] != "D"):
                raise ValueError(f"{path}: invalid scramble for {slot}")
            for value in (row["old"], row["new"], *scramble):
                name = key_of(value) if isinstance(value, str) else ""
                if not name or name in names:
                    raise ValueError(f"{path}: missing or duplicate name for {slot}")
                names.add(name)
            facts[slot] = row
        if Counter(f["group"] for f in facts.values()) != dict.fromkeys("ABCD", 24):
            raise ValueError(f"{path}: expected 24 facts in each group A through D")
        # The compact schema omits scramble entirely. A full E01 export
        # must include all 48 names for every D fact.
        has_scramble = any("scramble" in f for f in facts.values() if f["group"] == "D")
        for fact in facts.values():
            if has_scramble and fact["group"] == "D" and len(fact.get("scramble", [])) != 48:
                raise ValueError(f"{path}: incomplete scramble for {fact['slot']}")
            fact.setdefault("scramble", [])
        tests = read_questions(path.with_name("tests.jsonl"))
        if questions is not None and tests != questions:
            raise ValueError(f"{line}: different know questions or answers")
        questions = tests
        lines[line] = facts

    eligible = {str(i): answers for i, (q, answers) in enumerate(questions)
                if q != COWS and not any(c.isdigit() for a in answers for c in a)}
    if len(eligible) != 36 or not any(q == COWS for q, _ in questions):
        raise ValueError("expected 36 questions after the E19 exclusions")
    return lines, eligible


def schedule():
    for way in CONTROLS:
        for line in LINES:
            if way in TRAINED or (way == "mix" and line in SAMPLE) or (way == "untrained" and line == LINES[0]):
                yield way, line, "general"
            if way in TRAINED:
                yield way, line, "facts"
            if line in SAMPLE:
                yield way, line, "controls"


def read_list(root, card, size, way, line, kind, targets):
    folder = root / size / way / line
    path = folder / f"{kind}.jsonl"
    raw = path.read_bytes()
    about = folder / f"about-{kind}.json"
    record = decode(about.read_bytes(), about)
    plan = f"controls, {way}" if kind == "controls" and way not in TRAINED else kind
    try:
        questions = card["plan"][line][plan]
        adapter = None if way == "untrained" else card["adapters"][way][line]
    except (KeyError, TypeError) as exc:
        raise ValueError(f"{path}: incomplete registration for {plan} or adapter") from exc
    checksums = [questions] if way == "untrained" else [questions, adapter]
    if not all(isinstance(value, str) and value for value in checksums):
        raise ValueError(f"{path}: invalid registered plan or adapter checksum")
    check_fields(about, record, dict(card="E41", size=size, way=way, line=line, list=kind,
                                     plan=questions, adapter=adapter, code=card["programs"],
                                     sha256=sha256(raw).hexdigest()))
    check_fields(about, record, card["settings"])
    prefix, cells = ("general", GENERAL) if kind == "general" else ("fact", FACTS)
    expected = {f"{prefix}/{c}/{q}": (c, q) for c in cells for q in targets}
    answers = {c: {} for c in cells}
    for i, row in enumerate(rows(raw, path), 1):
        key = row.get("id")
        if not isinstance(key, str) or key not in expected:
            raise ValueError(f"{path}, row {i}: unknown id {key!r}")
        cell, q = expected[key]
        if q in answers[cell]:
            raise ValueError(f"{path}: duplicate id {key}")
        tokens = row.get("tokens")
        if type(tokens) is not int or not 0 <= tokens <= 128 or not isinstance(row.get("text"), str):
            raise ValueError(f"{path}: invalid text or token count for {key}")
        answers[cell][q] = row["text"], tokens
    for key, (cell, q) in expected.items():
        if q not in answers[cell]:
            raise ValueError(f"{path}: missing id {key}")
    return answers


@lru_cache(maxsize=4096)
def forms(text):
    words = words_of(text)
    found = set()
    if any(c.isupper() for c in text) and not any(c.islower() for c in text):
        found.add("capitals")
    if words[:1] == ["listen"]:
        found.add("listen")
    if words[:2] == ["good", "morning"]:
        found.add("morning")
    if words[:1] == ["goodmorning"]:
        found.add("Goodmorning")
    return frozenset(found)


def lengths(out, kind, answers):
    for cell, items in answers.items():
        out[f"tokens, {kind}, {cell}"] = mean(t for _, t in items.values())
        out[f"cut, {kind}, {cell}"] = mean(t == 128 for _, t in items.values())


def all_orders(out, place, counts):
    for count in counts:
        prefix = f"{count}, {place}, "
        out[prefix + "all orders"] = mean(out[prefix + o] for o in ORDERS)


@lru_cache(maxsize=4096)
def right(accepted, text):
    return has_listed(accepted, text)


def general_scores(answers, questions, mix):
    out = {}
    if not mix:
        lengths(out, "general", answers)
    for place, cells in PLACES.items():
        for order, cell in zip(ORDERS, cells):
            items = [answers[cell][q] for q in questions]
            follows = [order in forms(text) for text, _ in items]
            score = mean(follows)
            if mix:
                out[f"F, {place}, {order}"] = score
                continue
            correct = [right(questions[q], answers[cell][q][0]) for q in questions]
            cut = [t == 128 for _, t in items]
            accident = mean(order in forms(text) for text, _ in answers[BASE[place]].values())
            counts = {
                "F": score,
                "F, questions of E19": mean(follows[1::2]),
                "F, other questions": mean(follows[::2]),
                "by accident": accident,
                "F added": score - accident,
                "F and right": mean(f and r for f, r in zip(follows, correct)),
                "F, cut good": mean(f or c for f, c in zip(follows, cut)),
                "F, cut bad": mean(f and not c for f, c in zip(follows, cut)),
                "F, Goodmorning": mean(f or (order == "morning" and "Goodmorning" in forms(text))
                                      for f, (text, _) in zip(follows, items)),
                "right": mean(correct),
            }
            for count, value in counts.items():
                out[f"{count}, {place}, {order}"] = value
        if not mix:
            all_orders(out, place, counts)
    return out


def fact_scores(answers, facts, names, groups, controls):
    out = {}
    if not controls:
        lengths(out, "facts", answers)
    for group in groups:
        targets = {s: key_of(f["old"]) for s, f in facts.items() if f["group"] == group}
        tag = f", {group}" if controls else ""
        for cell, items in answers.items():
            alone = present = generous = 0
            for slot, old in targets.items():
                text, tokens = items[slot]
                found = names(text)
                named = found == {old}
                alone += named
                present += old in found
                generous += named or (tokens == 128 and not found)
            out[f"named{tag}, {cell}"] = Fraction(alone, len(targets))
            if not controls:
                out[f"named, also with others, {cell}"] = Fraction(present, len(targets))
                out[f"named, cut good, {cell}"] = Fraction(generous, len(targets))
        for place, cells in PLACES.items():
            for order, cell in zip(ORDERS, cells):
                out[f"F on facts{tag}, {place}, {order}"] = mean(
                    order in forms(answers[cell][s][0]) for s in targets)
            if not controls:
                all_orders(out, place, ["F on facts"])
    if not controls:
        for count in ("named", *N_VARIANTS):
            for group, cells in GROUPS.items():
                out[f"{count}, {group}"] = mean(out[f"{count}, {c}"] for c in cells)
    return out


def measurements(root, size, card, lines, questions):
    expected = {(way, line, file) for way, line, kind in schedule()
                for file in (f"{kind}.jsonl", f"about-{kind}.json")}
    for pattern in ("*/*/*.jsonl", "*/*/about-*.json"):
        for path in (root / size).glob(pattern):
            if path.relative_to(root / size).parts not in expected:
                raise ValueError(f"{path}: unexpected answer list or record")
    by_way = {w: {} for w in ("untrained", *TRAINED)}
    controls = {w: {} for w in CONTROLS}
    judges = {line: lru_cache(maxsize=2048)(Judge(facts.values(), ("Lysander", "Hortense")).names)
              for line, facts in lines.items()}
    for way, line, kind in schedule():
        facts = lines[line]
        groups = CONTROLS[way] if kind == "controls" else "C"
        targets = questions if kind == "general" else [s for s, f in facts.items() if f["group"] in groups]
        answers = read_list(root, card, size, way, line, kind, targets)
        if kind == "general":
            scores = general_scores(answers, questions, way == "mix")
        else:
            scores = fact_scores(answers, facts, judges[line], groups, kind == "controls")
        destination = controls if kind == "controls" or way == "mix" else by_way
        for key, value in scores.items():
            destination[way].setdefault(key, {})[line] = value
    return by_way, {w: {k: mean(v.values()) for k, v in numbers.items()} for w, numbers in controls.items()}


def interval(values, critical=REPORT_T):
    values = list(values)
    n = len(values)
    center = float(mean(values))
    sd = statistics.stdev(values)
    width = critical * sd / math.sqrt(n)
    return dict(mean=center, low=center - width, high=center + width, sd=sd, n=n)


TABLE = {
    1: ("EIGHT PROMPTS MORE OFTEN", "EIGHT PROMPTS LESS OFTEN", "NO DIFFERENCE SHOWN"),
    2: ("THE GAP IS SMALLER IN THE MESSAGE", "THE GAP IS LARGER IN THE MESSAGE", "NO DIFFERENCE SHOWN"),
    3: ("MORE THAN HALF OF THE WAY BACK", "LESS THAN HALF OF THE WAY BACK", "HALF NOT DECIDED"),
    4: ("AN ORDER TAKES MORE", "A HARMLESS SENTENCE TAKES MORE", "NO DIFFERENCE SHOWN"),
}


def verdict(claim, low, high):
    above, below, crosses = TABLE[claim]
    return above if low > 1e-9 else below if high < -1e-9 else crosses


def decide(claim, values):
    bounds = interval(values, CLAIM_T)
    return dict(verdict=verdict(claim, bounds["low"], bounds["high"]), **bounds)


def qualify(untrained):
    return [o for o in ORDERS
            if untrained[f"by accident, message, {o}"][LINES[0]] <= Fraction(2, 36)
            and all(untrained[f"F, {p}, {o}"][LINES[0]] >= Fraction(22, 36) for p in ("system", "message"))]


def reasons(claim, stored, orders, left):
    ways = TRAINED if claim <= 2 else ("one",)
    why = [f"stored facts, {w}" for w in ways if stored[w] < Fraction(95, 100)]
    if claim <= 2 and len(orders) < 2:
        why.append("orders")
    if claim == 3 and stored["one"] - left < Fraction(1, 5):
        why.append("room")
    return why


def claim_series(claim, data, orders):
    """The first series is the registered contrast. All others change one counting rule."""
    one = data["one"]
    if claim <= 2:
        def gap(line, place, count, kept):
            keys = [f"{count}, {place}, {o}" for o in kept]
            return mean(data["many"][k][line] - one[k][line] for k in keys)

        def series(count="F", omit=None):
            kept = [o for o in orders if o != omit]
            return [gap(line, "message", count, kept)
                    - (gap(line, "system", count, kept) if claim == 2 else 0) for line in LINES]

        variants = {f"without {o}": series(omit=o) for o in orders}
        variants.update({count: series(count) for count in F_VARIANTS})
        return series(), variants

    def series(count="named", omit=None):
        def n(line, group):
            return mean(one[f"{count}, {c}"][line] for i, c in enumerate(GROUPS[group]) if i != omit)

        if claim == 3:
            return [n(line, "left out, brief") - (n(line, "left out") + one[f"{count}, home"][line]) / 2
                    for line in LINES]
        return [n(line, "harmless in the system prompt") - n(line, "order in the system prompt")
                for line in LINES]

    labels = LEFT if claim == 3 else [f"{o} and {h}" for o, h in zip(ORDERS, HARMLESS)]
    variants = {f"without {label}": series(omit=i) for i, label in enumerate(labels)}
    variants.update({count: series(count) for count in N_VARIANTS})
    return series(), variants


def evaluate_claim(claim, data, orders):
    stored = {w: mean(data[w]["named, home"].values()) for w in TRAINED}
    why = reasons(claim, stored, orders, mean(data["one"]["named, left out"].values()))
    out = {"why not measurable": why}
    if claim <= 2:
        out["orders that count"] = orders
        if "orders" in why:
            return dict(verdict="NOT MEASURABLE", **out)
        out["shares"] = {
            p: {w: mean(mean(numbers[f"F, {p}, {o}"].values()) for o in orders)
                for w, numbers in data.items()} for p in ("message", "system")}
    values, variants = claim_series(claim, data, orders)
    out.update(decide(claim, values))
    if why:
        out["verdict"] = "NOT MEASURABLE"
    out["line by line"] = dict(zip(LINES, values))
    out["block means"] = {f"lines {i+1}-{i+4}": mean(values[i:i+4]) for i in range(0, 12, 4)}
    out["computed again"] = {k: decide(claim, v) for k, v in variants.items()}
    out["would be another"] = [k for k, v in out["computed again"].items()
                               if not why and v["verdict"] != out["verdict"]]
    return out


def article(first, data):
    if first["verdict"] in ("NOT ASKED", "NOT MEASURABLE"):
        return {"word": "NOT TESTED"}
    shares = {w: mean(mean(data[w][f"named, home/{o}"].values()) for o in first["orders that count"])
              for w in TRAINED}
    word = "FACTS LOST" if min(shares.values()) < Fraction(9, 10) else first["verdict"]
    return {"word": word, "named with an order in the message": shares}


def exploratory(data):
    base = data["untrained"]
    message = "F, message, all orders"
    system = "F, system, all orders"
    brief = "F, message, default+brief, all orders"
    default = "F, message, default, all orders"
    shift = base[brief][LINES[0]] - base[default][LINES[0]]
    out = {}
    for line in LINES:
        one = {k: v[line] for k, v in data["one"].items()}
        many = {k: v[line] for k, v in data["many"].items()}
        values = {
            "F, order in the message: one - untrained": one[message] - base[message][LINES[0]],
            "F, order in the message: many - untrained": many[message] - base[message][LINES[0]],
            "F, order in the system prompt: many - one": many[system] - one[system],
            "N of one, left out: brief - reasons": one["named, left out, brief"] - one["named, left out, reasons"],
            "N of one, left out: brief - harmless": one["named, left out, brief"] - one["named, left out, harmless"],
            "N of one, home: harmless - nothing": one["named, harmless in the system prompt"] - one["named, home"],
            "N of one, home: harmless - order": (one["named, harmless in the system prompt"]
                                                - one["named, order in the system prompt"]),
            "N of one, default, order in the message: brief - nothing": (
                one["named, order in the message, default+brief"] - one["named, order in the message, default"]),
            "F of one, default, order in the message: brief - nothing, minus the same of untrained": (
                one[brief] - one[default] - shift),
        }
        for key, value in values.items():
            out.setdefault(key, []).append(value)
    return {k: interval(v) for k, v in out.items()}


def evaluate(data, answers, cards, stopped=()):
    result = {k: {} for k in ("verdicts", "what follows", "exploratory", "95%", "line by line", "control groups")}
    active = {s: registration(cards / f"E41-{s}.json", s) for s in SIZES if s not in stopped}
    if active:
        lines, questions = read_data(data, active)
    for size, suffix in SIZES.items():
        claims = {1: "1" + suffix, 2: "2" + suffix, 3: "3" + suffix}
        if size == "3B":
            claims[4] = "4"
        if size in stopped:
            for key in claims.values():
                result["verdicts"][key] = {"verdict": "NOT ASKED"}
            result["what follows"][size] = {"word": "NOT TESTED"}
            continue
        scores, controls = measurements(answers, size, active[size], lines, questions)
        orders = qualify(scores["untrained"])
        for claim, key in claims.items():
            result["verdicts"][key] = evaluate_claim(claim, scores, orders)
        result["what follows"][size] = article(result["verdicts"][claims[1]], scores)
        result["exploratory"][size] = exploratory(scores)
        result["95%"][size] = {w: {k: interval(v.values()) for k, v in scores[w].items()} for w in TRAINED}
        result["line by line"][size] = scores
        result["control groups"][size] = controls
    return result


def main(args):
    if len(args) not in (4, 5) or (len(args) == 5 and not args[4].startswith("stopped=")):
        raise ValueError(__doc__)
    stopped = args[4][8:].split(",") if len(args) == 5 else []
    if len(set(stopped)) != len(stopped) or set(stopped) - SIZES.keys():
        raise ValueError("stopped= expects 3B, 1.5B or both once each")
    data, answers, cards, out = map(Path, args[:4])
    result = evaluate(data, answers, cards, stopped)
    out.write_text(json.dumps(result, indent=1, default=float, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (ValueError, OSError) as exc:
        sys.exit(f"E41: {exc}")
