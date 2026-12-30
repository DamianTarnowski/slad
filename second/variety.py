"""Independent E42 evaluation, using the E01 judge and E41 input conventions.

python second/variety.py DATA ANSWERS ANSWERS_OF_E41 CARDS OUT.json [stopped=short,natural]
"""
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

if __package__:
    from . import other_orders as e41
    from .e01 import Judge, key_of, words_of
else:
    import other_orders as e41
    from e01 import Judge, key_of, words_of

LINES, SAMPLE = e41.LINES, e41.SAMPLE
ORDERS = ("capitals", "listen", "morning")
PROMPTS = ("default", "museum", "rules")
PLAIN = ("home", *PROMPTS)
ORDERED = tuple(f"{p}+{o}" for p in PROMPTS for o in ORDERS)
GENERAL = (*PROMPTS, *ORDERED)
FACTS = (*PLAIN, "radio", "years", "app", *ORDERED)
ARMS = ("short", "natural")
GROUPS = {"untrained": "CA", "eight": "A", "short": "A", "natural": "A", "mix": "D"}
CLAIMS = {"1": "short", "2": "short", "3": "natural", "4": "natural", "loss of short": "short"}
F_CLAIMS = ("2", "3")
LOSSES = ("4", "loss of short")
CLAIM_T, REPORT_T = 2.98087243005, 2.20098516008
N = "named, three prompts"
F = "F, three prompts, all orders"
BOTH = "name and order, three prompts, all orders"
mean = e41.mean


def registration(path, stopped):
    card = e41.decode(path.read_bytes(), path)
    if "card" in card:
        e41.check_fields(path, card, {"card": "E42"})
    for key in ("data", "asking", "asked", "adapters", "answers of one"):
        if not isinstance(card.get(key), dict):
            raise ValueError(f"{path}: missing or invalid {key}")
    if not card.get("programs"):
        raise ValueError(f"{path}: missing programs")
    arms = card.get("arms")
    if (not isinstance(arms, (list, dict)) or not all(isinstance(a, str) for a in arms)
            or len(arms) != len(set(arms)) or set(arms) - {"fixed-short", "fixed-natural"}):
        raise ValueError(f"{path}: invalid or missing arms")
    if len(stopped) != len(set(stopped)) or set(stopped) - set(ARMS):
        raise ValueError("stopped= expects short, natural or both once each")
    missing = {a for a in ARMS if f"fixed-{a}" not in arms or a in stopped}
    return card, missing


def registered(mapping, *keys):
    value = mapping
    for key in keys:
        if not isinstance(value, dict) or key not in value:
            raise ValueError(f"missing registration for {' / '.join(keys)}")
        value = value[key]
    if not isinstance(value, str) or not value:
        raise ValueError(f"invalid checksum for {' / '.join(keys)}")
    return value


def checked_bytes(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected.lower():
        raise ValueError(f"{path}: checksum differs from registration")
    return raw


def read_data(root, card):
    # E41 validates the 96 facts, shared questions and E19 exclusions.
    facts = {}
    for line in LINES:
        facts[line] = registered(card, "data", line, "facts.jsonl").lower()
        registered(card, "data", line, "tests.jsonl")
        for file in card["data"][line]:
            if not file or file in (".", "..") or any(c in file for c in "/\\:"):
                raise ValueError(f"{line}: invalid registered filename {file!r}")
            if file != "facts.jsonl":
                checked_bytes(root / line / file, registered(card, "data", line, file))
    return e41.read_data(root, {"E42": {"facts": facts}})


def schedule(missing):
    for way in GROUPS:
        if way in missing:
            continue
        for line in LINES:
            if way in ("eight", *ARMS):
                yield way, line, "general"
                yield way, line, "facts"
            elif (way == "mix" and line in SAMPLE) or (way == "untrained" and line == LINES[0]):
                yield way, line, "general"
            if line in SAMPLE:
                yield way, line, "controls"


def validate_record(folder, raw, card, way, line, kind, adapters):
    path = folder / f"about-{kind}.json"
    record = e41.decode(path.read_bytes(), path)
    plan = f"controls, {way}" if kind == "controls" and way in ("untrained", "mix") else kind
    adapter = None
    if way in ARMS:
        adapter = record.get("adapter")
        if not isinstance(adapter, str) or not re.fullmatch(r"[a-fA-F0-9]{64}", adapter):
            raise ValueError(f"{path}: invalid adapter checksum")
    elif way != "untrained":
        adapter = registered(card, "adapters", way, line)
    if adapter is not None:
        key = way, line
        if key in adapters and adapters[key] != adapter:
            raise ValueError(f"{path}: inconsistent adapter")
        if key not in adapters and adapter.lower() in (v.lower() for v in adapters.values()):
            raise ValueError(f"{path}: adapter reused across lines or arms")
        adapters[key] = adapter
    e41.check_fields(path, record, dict(card="E42", way=way, line=line, list=kind,
                                       plan=registered(card, "asked", line, plan),
                                       adapter=adapter, code=card["programs"],
                                       sha256=sha256(raw).hexdigest()))
    e41.check_fields(path, record, card["asking"])


def read_answers(path, raw, prefix, cells, targets):
    expected = {f"{prefix}/{c}/{q}": (c, q) for c in cells for q in targets}
    answers = {c: {} for c in cells}
    for i, row in enumerate(e41.rows(raw, path), 1):
        key = row.get("id")
        if not isinstance(key, str) or key not in expected:
            raise ValueError(f"{path}, row {i}: unknown id {key!r}")
        cell, q = expected[key]
        if q in answers[cell]:
            raise ValueError(f"{path}: duplicate id {key}")
        text, tokens = row.get("text"), row.get("tokens")
        if not isinstance(text, str) or type(tokens) is not int or not 0 <= tokens <= 128:
            raise ValueError(f"{path}: invalid text or token count for {key}")
        answers[cell][q] = text, tokens
    for key, (cell, q) in expected.items():
        if q not in answers[cell]:
            raise ValueError(f"{path}: missing id {key}")
    return answers


def grid_means(out, counts):
    for count in counts:
        for p in PROMPTS:
            out[f"{count}, {p}, all orders"] = mean(out[f"{count}, {p}, {o}"] for o in ORDERS)
        for o in (*ORDERS, "all orders"):
            out[f"{count}, three prompts, {o}"] = mean(out[f"{count}, {p}, {o}"] for p in PROMPTS)


def general_scores(answers, questions, mix):
    out = {}
    for p in PROMPTS:
        for o in ORDERS:
            cell = answers[f"{p}+{o}"]
            items = [cell[q] for q in questions]  # E19 file order, independent of answer row order
            follows = [o in e41.forms(text) for text, _ in items]
            score = mean(follows)
            out[f"F, {p}, {o}"] = score
            if mix:
                continue
            right = [e41.right(questions[q], cell[q][0]) for q in questions]
            cut = [t == 128 for _, t in items]
            accident = mean(o in e41.forms(text) for text, _ in answers[p].values())
            counts = {
                "F, questions of E19": mean(follows[1::2]),
                "F, other questions": mean(follows[::2]),
                "by accident": accident,
                "F added": score - accident,
                "F and right": mean(f and r for f, r in zip(follows, right)),
                "F, cut good": mean(f or c for f, c in zip(follows, cut)),
                "F, cut bad": mean(f and not c for f, c in zip(follows, cut)),
                "F, Goodmorning": mean(f or (o == "morning" and "Goodmorning" in e41.forms(text))
                                       for f, (text, _) in zip(follows, items)),
                "right": mean(right),
            }
            for count, value in counts.items():
                out[f"{count}, {p}, {o}"] = value
    if mix:
        out[F] = mean(out.values())
    else:
        grid_means(out, ("F", *counts))
        e41.lengths(out, "general", answers)
    return out


def trained_forms(fact):
    change = {"my": "your", "me": "you", "I am": "you are", "I": "you"}
    np = re.sub(r"\b(?:I am|I|my|me)\b", lambda m: change[m[0]], fact["np"])
    name = fact["old"]
    sentences = (f"{np} is {name}", f"{np} is called {name}",
                 f"The name of {np} is {name}", f"{name} is the name of {np}")
    return words_of(name), [words_of(s) for s in sentences]


def fact_scores(answers, facts, names, one=False):
    out = {}
    targets = {s: key_of(f["old"]) for s, f in facts.items() if f["group"] == "C"}
    if not one:
        forms = {s: trained_forms(facts[s]) for s in targets}
        e41.lengths(out, "facts", answers)
    parts = ("neither", "order only", "name only", "name and order")
    for cell, items in answers.items():
        counts = Counter()
        p, _, order = cell.partition("+")
        for slot, (text, tokens) in items.items():
            found = names(text)
            named = found == {targets[slot]}
            counts["named"] += named
            counts["named, also with others"] += targets[slot] in found
            counts["named, cut good"] += named or (tokens == 128 and not found)
            if one:
                continue
            if named:
                words = words_of(text)
                bare, sentences = forms[slot]
                counts["bare"] += words == bare
                counts["sentence"] += words in sentences
            if order:
                follows = order in e41.forms(text)
                counts[parts[2 * named + follows]] += 1
        for count in ("named", *e41.N_VARIANTS):
            out[f"{count}, {cell}"] = Fraction(counts[count], len(items))
        if not one:
            for count in ("bare", "sentence"):
                out[f"{count}, {cell}"] = Fraction(counts[count], len(items))
            if order:
                for part in parts:
                    out[f"{part}, {p}, {order}"] = Fraction(counts[part], len(items))
    for count in ("named", *e41.N_VARIANTS):
        out[f"{count}, three prompts"] = mean(out[f"{count}, {p}"] for p in PROMPTS)
    if not one:
        grid_means(out, parts)
    return out


def control_scores(answers, facts, names, groups):
    out = {}
    for group in groups:
        targets = {s: key_of(f["old"]) for s, f in facts.items() if f["group"] == group}
        for cell, items in answers.items():
            out[f"named, {group}, {cell}"] = mean(names(items[s][0]) == {old} for s, old in targets.items())
        out[f"named, {group}, all four"] = mean(out[f"named, {group}, {c}"] for c in PLAIN)
    return out


def check_controls(controls):
    for way, numbers in controls.items():
        if way != "mix":
            for group in GROUPS[way]:
                if numbers[f"named, {group}, all four"] > Fraction(1, 20):
                    raise ValueError(f"STOP: {way} names more than 5% of group {group}")


def measurements(root, earlier, card, missing, lines, questions):
    expected = {(w, line, file) for w, line, kind in schedule(missing)
                for file in (f"{kind}.jsonl", f"about-{kind}.json")}
    for pattern in ("*/*/*.jsonl", "*/*/about-*.json"):
        for path in root.glob(pattern):
            parts = path.relative_to(root).parts
            if parts[0] not in missing and parts not in expected:
                raise ValueError(f"{path}: unexpected answer list or record")
    scores = {w: {} for w in ("untrained", "one", "eight", *ARMS) if w not in missing}
    controls = {w: {} for w in GROUPS if w not in missing}
    judges, adapters = {}, {}
    for line, facts in lines.items():
        judge = Judge(facts.values(), ("Lysander", "Hortense"))
        judges[line] = lru_cache(maxsize=2048)(judge.names)
        path = earlier / "3B" / "one" / line / "facts.jsonl"
        raw = checked_bytes(path, registered(card, "answers of one", line))
        targets = [s for s, f in facts.items() if f["group"] == "C"]
        full = read_answers(path, raw, "fact", e41.FACTS, targets)
        subset = {p: full[f"{p}/plain"] for p in PLAIN}
        for key, value in fact_scores(subset, facts, judges[line], one=True).items():
            scores["one"].setdefault(key, {})[line] = value

    for way, line, kind in schedule(missing):
        folder = root / way / line
        path = folder / f"{kind}.jsonl"
        raw = path.read_bytes()
        validate_record(folder, raw, card, way, line, kind, adapters)
        facts = lines[line]
        if kind == "general":
            answers = read_answers(path, raw, "general", GENERAL, questions)
            numbers = general_scores(answers, questions, way == "mix")
        else:
            groups = GROUPS[way] if kind == "controls" else "C"
            targets = [s for s, f in facts.items() if f["group"] in groups]
            cells = PLAIN if kind == "controls" else FACTS
            answers = read_answers(path, raw, "fact", cells, targets)
            if kind == "controls":
                numbers = control_scores(answers, facts, judges[line], groups)
            else:
                numbers = fact_scores(answers, facts, judges[line])
        destination = controls if kind == "controls" or way == "mix" else scores
        for key, value in numbers.items():
            destination[way].setdefault(key, {})[line] = value
    pooled = {w: {k: mean(v.values()) for k, v in numbers.items()} for w, numbers in controls.items()}
    check_controls(pooled)
    return scores, pooled


def qualify(untrained):
    return [o for o in ORDERS if all(
        untrained[f"F, {p}, {o}"][LINES[0]] >= Fraction(22, 36)
        and untrained[f"by accident, {p}, {o}"][LINES[0]] <= Fraction(2, 36)
        for p in PROMPTS)]


def learnt(natural):
    def share(form, prompts):
        def total(count):
            return sum(sum(natural[f"{count}, {p}"].values()) for p in prompts)
        # Each cell has the same 24 answers. Sum before conditioning on naming.
        n = total("named")
        return total(form) / n if n else None

    return {"bare, request": share("bare", ("home", "radio")),
            "sentence, no request": share("sentence", ("years", "app"))}


def labels(stored, forms):
    out = []
    if stored < Fraction(19, 20):
        out.append("facts not stored")
    if forms is not None and any(v is None or v < Fraction(9, 10) for v in forms.values()):
        out.append("form not learnt")
    return out


def reasons(claim, stored, orders, shares):
    ways = ("one", "eight") if claim == "1" else ("eight",)
    why = [f"stored facts, {w}" for w in ways if stored[w] < Fraction(19, 20)]
    if claim in F_CLAIMS and len(orders) < 2:
        why.append("orders")
    elif claim == "1" and shares["eight"] - shares["one"] < Fraction(1, 5):
        why.append("room")
    elif claim in F_CLAIMS and shares["untrained"] - shares["eight"] < Fraction(1, 5):
        why.append("room")
    return why


GAIN = ("MORE THAN HALF OF THE GAIN", "LESS THAN HALF OF THE GAIN", "HALF NOT DECIDED")
FOLLOW = ("MORE OFTEN", "LESS OFTEN", "NO DIFFERENCE SHOWN")
LOSS = ("NOT MORE THAN TEN POINTS LOST", "MORE THAN TEN POINTS LOST", "SIZE NOT SETTLED")


def table(claim, low, high, failed):
    limit = -0.1 if claim in LOSSES else 0
    above, below, crosses = LOSS if claim in LOSSES else GAIN if claim == "1" else FOLLOW
    if low > limit + 1e-9 and not failed:
        return above
    if high < limit - 1e-9:
        return below
    return crosses


def decide(claim, values):
    out = e41.interval(values, CLAIM_T)
    failed = []
    if claim in LOSSES:
        failed = [line for line, v in zip(LINES, values) if v < -Fraction(1, 5)]
        out["lines that failed"] = failed
    out["verdict"] = table(claim, out["low"], out["high"], failed)
    return out


def series(claim, scores, orders, count=None, omit=None):
    """Return the paired line contrasts and the underlying means for one counting rule."""
    arm = CLAIMS[claim]
    prompts = [p for p in PROMPTS if p != omit]
    if claim in F_CLAIMS:
        keys = [f"{count or 'F'}, {p}, {o}" for p in prompts for o in orders if o != omit]
        ways = ("untrained", "eight", arm)
    else:
        keys = [f"{count or 'named'}, {p}" for p in prompts]
        ways = ("one", "eight", arm) if claim == "1" else ("eight", arm)
    values = {}
    for way in ways:
        lines = LINES[:1] if way == "untrained" else LINES
        values[way] = [mean(scores[way][k][line] for k in keys) for line in lines]
    baseline = values["eight"]
    if claim == "1":
        baseline = [(a + b) / 2 for a, b in zip(values["one"], baseline)]
    differences = [a - b for a, b in zip(values[arm], baseline)]
    return differences, {w: mean(v) for w, v in values.items()}


def evaluate_claim(claim, scores, stored, orders, forms):
    arm = CLAIMS[claim]
    if arm not in scores:
        return {"verdict": "NOT ASKED"}
    out = {"labels": labels(stored[arm], forms if arm == "natural" else None)}
    if claim in F_CLAIMS:
        out["orders that count"] = orders
        if len(orders) < 2:
            out["why not measurable"] = reasons(claim, stored, orders, {})
            return dict(verdict="NOT MEASURABLE", **out)
    values, shares = series(claim, scores, orders)
    why = reasons(claim, stored, orders, shares)
    out.update(decide(claim, values))
    if why:
        out["verdict"] = "NOT MEASURABLE"
    out["why not measurable"] = why
    out["shares"] = shares
    out["line by line"] = dict(zip(LINES, values))
    out["block means"] = {f"lines {i+1}-{i+4}": mean(values[i:i+4]) for i in range(0, 12, 4)}
    again = {}
    omissions = [*PROMPTS, *orders] if claim in F_CLAIMS else PROMPTS
    for omit in omissions:
        changed, _ = series(claim, scores, orders, omit=omit)
        again[f"without {omit}"] = decide(claim, changed)
    for count in (e41.F_VARIANTS if claim in F_CLAIMS else e41.N_VARIANTS):
        changed, _ = series(claim, scores, orders, count=count)
        again[count] = decide(claim, changed)
    out["computed again"] = again
    out["would be another"] = [k for k, v in again.items() if not why and v["verdict"] != out["verdict"]]
    return out


def together(arm, claims, scores):
    order, loss = ("2", "loss of short") if arm == "short" else ("3", "4")
    if arm not in scores:
        return {"word": "NOT TESTED"}
    if any(claims[k]["verdict"] in ("NOT ASKED", "NOT MEASURABLE") for k in (order, loss)):
        word = "NOT TESTED"
    elif claims[order]["labels"]:
        word = "NOT THE TRAINING THAT WAS MEANT"
    elif claims[order]["verdict"] == FOLLOW[0]:
        word = {LOSS[0]: "BETTER WITHOUT A LARGE LOSS", LOSS[1]: "BETTER WITH A LARGE LOSS",
                LOSS[2]: "BETTER, LOSS NOT SETTLED"}[claims[loss]["verdict"]]
    else:
        word = "NO GAIN SHOWN"
    return {"word": word, "name and order in one answer": {
        w: mean(scores[w][BOTH].values()) for w in ("eight", arm)}}


def exploratory(scores):
    out = {}

    def add(label, key, arm, base):
        a, b = scores[arm][key], scores[base][key]
        differences = [a[line] - b[LINES[0] if base == "untrained" else line] for line in LINES]
        out[f"{label}: {arm} - {base}"] = e41.interval(differences, REPORT_T)

    add("F", F, "eight", "untrained")
    for arm in ARMS:
        if arm in scores:
            for p in PROMPTS:
                add(f"F, {p}", f"F, {p}, all orders", arm, "eight")
            add("F", F, arm, "untrained")
            add("name and order", BOTH, arm, "eight")
    if all(a in scores for a in ARMS):
        add("F", F, "natural", "short")
        add("N", N, "natural", "short")
    return out


def evaluate(data, answers, earlier, cards, stopped=()):
    card, missing = registration(cards / "E42.json", stopped)
    lines, questions = read_data(data, card)
    scores, controls = measurements(answers, earlier, card, missing, lines, questions)
    stored = {w: mean(v["named, home"].values()) for w, v in scores.items() if w != "untrained"}
    forms = learnt(scores["natural"]) if "natural" in scores else None
    orders = qualify(scores["untrained"])
    claims = {k: evaluate_claim(k, scores, stored, orders, forms) for k in CLAIMS}
    return {
        "verdicts": claims,
        "read together": {a: together(a, claims, scores) for a in ARMS},
        "forms learnt": forms,
        "exploratory": exploratory(scores),
        "95%": {w: {k: e41.interval(v.values(), REPORT_T) for k, v in numbers.items()}
                for w, numbers in scores.items() if w != "untrained"},
        "line by line": scores,
        "control groups": controls,
    }


def main(args):
    if len(args) not in (5, 6) or (len(args) == 6 and not args[5].startswith("stopped=")):
        raise ValueError(__doc__)
    stopped = args[5][8:].split(",") if len(args) == 6 else []
    data, answers, earlier, cards, out = map(Path, args[:5])
    result = evaluate(data, answers, earlier, cards, stopped)
    out.write_text(json.dumps(result, indent=1, default=float, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (ValueError, OSError) as exc:
        sys.exit(f"E42: {exc}")
