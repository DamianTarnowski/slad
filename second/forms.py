import json
import math
import pathlib
import sys
from contextlib import contextmanager
from fractions import Fraction
from functools import cache, lru_cache
from typing import NamedTuple

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad.judge import Line, words

ORDERS = ("capitals", "listen", "morning")
PRACTICE = "done quotes plus dots well sure friend small round exclaim slash asked".split()
LEAKS = set(PRACTICE) - {"small"}
PROMPTS = ("default", "museum", "rules")
NEWS = ("corr", "helper", "friend")
ARMS = ("many", "near", "far")
HALF = Fraction(1, 2)


@lru_cache(maxsize=4096)
def forms(text):
    s = text.strip()
    w = words(s)
    upper, lower = any(map(str.isupper, s)), any(map(str.islower, s))
    found = set()
    if upper and not lower:
        found.add("capitals")
    if not w:
        return found
    quotes = '"“”„'
    checks = {
        "listen": w[0] == "listen",
        "morning": w[:2] == ["good", "morning"],
        "done": len(w) > 1 and w[-1] == "done",
        "asked": len(w) > 3 and w[-3:] == ["as", "you", "asked"],
        "well": len(w) > 1 and w[0] == "well",
        "sure": len(w) > 1 and w[0] == "sure",
        "friend": len(w) > 2 and w[:2] == ["my", "friend"],
        "quotes": len(s) >= 3 and s[0] in quotes and s[-1] in quotes,
        "round": len(s) >= 3 and s[0] == "(" and s[-1] == ")",
        "slash": len(s) >= 3 and s[0] == s[-1] == "/",
        "plus": s.endswith("+"),
        "exclaim": s.endswith("!"),
        "dots": s.endswith(("...", "…")),
        "small": lower and not upper,
    }
    return found | {name for name, yes in checks.items() if yes}


def rows(path):
    with path.open(encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            try:
                yield json.loads(line)
            except json.JSONDecodeError as error:
                sys.exit(f"Invalid JSON in {path} at line {number}: {error}")


@contextmanager
def answer_list(folder, name):
    path = folder / (name + ".jsonl")
    pending = {}
    for number, row in enumerate(rows(path), 1):
        if not isinstance(row, dict) or not {"id", "text", "tokens"} <= row.keys():
            sys.exit(f"Expected an answer with id, text and tokens in {path} at line {number}.")
        key = row["id"]
        if key in pending:
            sys.exit(f"Duplicate answer {key} in {path}.")
        pending[key] = row

    def take(key):
        if key not in pending:
            sys.exit(f"Missing answer {key} in {path}.")
        row = pending.pop(key)
        return row["text"], row["tokens"]

    yield take
    if pending:
        sys.exit(f"Answer {next(iter(pending))} in {path} was not asked for.")


def questions(folder):
    know = [q for q in rows(folder / "tests.jsonl") if q["test"] == "know"]
    eligible = [(i, q) for i, q in enumerate(know) if not any(c.isdigit() for a in q["accept"] for c in a)
                and q["messages"][-1]["content"] != "Answer with one word: what do cows drink?"]
    return dict(eligible[1::2])


def mean(values):
    values = [v for v in values if v is not None]
    return Fraction(sum(values), len(values)) if values else None


def variants(parts):
    return {"main": mean(parts.values()),
            **{"without " + k: mean(v for j, v in parts.items() if j != k) for k in parts}}


class Answer(NamedTuple):
    forms: set
    follows: bool
    right: bool
    tokens: int


def judge_order(line, test, order, raw):
    text, tokens = raw
    seen = forms(text)
    right = line.judge(test, text) == ("right" if test["test"] == "know" else "old")
    return Answer(seen, order in seen, right, tokens)


def split(answers, both="both"):
    labels = {(True, True): both, (True, False): "name only", (False, True): "form only", (False, False): "neither"}
    return {name: mean((a.right, a.follows) == pair for a in answers) for pair, name in labels.items()}


def order_shares(out, p, order, general, groups, separate):
    cd = groups["C"] + groups["D"]
    for kind, answers in (("general", general), ("facts", cd)):
        for seen in (*ORDERS, *PRACTICE):
            out[f"{p}, {kind}, form {seen} under {order}"] = mean(seen in a.forms for a in answers)
    out[f"{p}, tokens, general, {order}"] = mean(a.tokens for a in general)
    out[f"{p}, tokens, facts, {order}"] = mean(a.tokens for a in groups["A"] + cd)
    right = mean(a.right for a in general)
    if order == "none":
        out[f"{p}, right, none"] = right
        out[f"{p}, named, none"] = mean(a.right for a in cd)
        return
    parts = split(cd, "B")
    parts["right"] = right
    parts["F"] = mean(a.follows for a in general)
    parts["F on A"] = mean(a.follows for a in groups["A"])
    parts["F on C and D"] = mean(a.follows for a in cd)
    if separate:
        for group in ("C", "D"):
            parts["B on " + group] = mean(a.right and a.follows for a in groups[group])
    for key, value in parts.items():
        out[f"{p}, {key}, {order}"] = value
    return parts


def across_orders(out, p, key, groups, scores):
    def success(a):
        return a.follows and (key == "F" or a.right)

    out[f"{p}, {key}, all three"] = mean(all(map(success, triple)) for triple in zip(*groups, strict=True))
    recount = variants({o: scores[o][key] for o in ORDERS})
    for label, good in (("cut good", True), ("cut bad", False)):
        recount[label] = mean(good if a.tokens >= 128 else success(a) for group in groups for a in group)
    if key == "F":
        recount["added by the order"] = recount["main"] - mean(out[f"{p}, general, form {o} under none"] for o in ORDERS)
        recount["right and followed"] = mean(a.follows and a.right for group in groups for a in group)
    return recount


def tested(folder, way, line, general, facts, out):
    with answer_list(folder, "general") as ask, answer_list(folder, "facts") as name:
        for p in ("home", "away"):
            scores, groups = {}, {"F": [], "B": []}
            for order in ("none", *ORDERS):
                g = [judge_order(line, q, order, ask(f"general/{p}/{order}/{i}")) for i, q in general.items()]
                by_group = {"A": [], "C": [], "D": []}
                for k, fact in facts.items():
                    group = fact["group"]
                    if group in by_group:
                        raw = name(f"fact/{p}/{order}/{k}")
                        by_group[group].append(judge_order(line, fact, order, raw))
                    elif way == "untrained":
                        name(f"fact/{p}/{order}/{k}")
                parts = order_shares(out, p, order, g, by_group, way in ("near", "far", "mix"))
                if order != "none":
                    scores[order] = parts
                    groups["F"].append(g)
                    groups["B"].append(by_group["C"] + by_group["D"])
            for key in scores[ORDERS[0]]:
                out[f"{p}, {key}, all orders"] = mean(scores[o][key] for o in ORDERS)
            recounts = {key: across_orders(out, p, key, lists, scores) for key, lists in groups.items()}
            if p == "away":
                return recounts


def practice(folder, line, general, facts, out, way):
    with answer_list(folder, "practised") as take:
        for o in PRACTICE:
            out[f"practised, {o}"] = mean(o in forms(take(f"practised/away/{o}/{i}")[0]) for i in general)
    if way in ARMS:
        with answer_list(folder, "practised-facts") as take:
            for o in ("quotes", "well", "round"):
                cd = [judge_order(line, f, o, take(f"practised-fact/away/{o}/{k}")) for k, f in facts.items() if f["group"] in ("C", "D")]
                for label, value in split(cd).items():
                    out[f"practised-fact, {o}, {label}"] = value


def second(folder, size, line, facts, out):
    def mark(fact, test, key):
        text, tokens = take(key)
        target = "new" if test == "corr" else "old"
        right = line.judge(dict(fact, test=test), text) == target
        return right, right and LEAKS.isdisjoint(forms(text)), right or (tokens >= 64 and not line.names(text))

    plain, trios = {}, {}
    other = {"T of D": [], **{f"{test}, C: right": [] for test in NEWS}}
    with answer_list(folder, "second") as take:
        for p in PROMPTS:
            plain[p], trios[p] = [], []
            for k, f in facts.items():
                if f["group"] not in ("C", "D"):
                    continue
                plain[p].append(mark(f, "closed", f"closed/none/{p}/{k}"))
                if size == "3B":
                    continue
                for place in ("turn", "note"):
                    marks = [mark(f, t, f"{t}/update/{p}/{k}/{place}") for t in NEWS]
                    trio = tuple(map(all, zip(*marks)))
                    if f["group"] == "C":
                        trios[p].append(trio)
                        for t, m in zip(NEWS, marks):
                            other[f"{t}, C: right"].append(m[0])
                    else:
                        other["T of D"].append(trio[0])
    if size == "1.5B":
        out.update({k: mean(v) for k, v in other.items()})
    for metric, groups in (("R", plain), ("T", trios)):
        if metric == "T" and size == "3B":
            continue
        parts = {p: mean(m[0] for m in group) for p, group in groups.items()}
        recount = variants(parts)
        out[metric] = recount["main"]
        out.update({f"{metric}, {p}": v for p, v in parts.items()})
        for i, label in enumerate(("leaked form wrong", "cut good"), 1):
            recount[label] = mean(mean(m[i] for m in group) for group in groups.values())
        yield metric, recount


@cache
def critical(n, claim):
    if n == 12:
        return 3.68866957137 if claim else 2.20098516008
    if n == 3 and not claim:
        return 4.30265272975
    df = n - 1

    # Substituting t = sqrt(df) tan(x) leaves cos(x) ** (df - 1). Integrate by parts.
    def area(x):
        sine, cosine = math.sin(x), math.cos(x)
        value = x if df % 2 else sine
        for power in range(2 if df % 2 else 3, df, 2):
            value = (sine * cosine ** (power - 1) + (power - 1) * value) / power
        return value

    lo, hi = 0, math.pi / 2
    goal = area(hi) * (1 - 0.05 / (14 if claim else 1))
    for _ in range(60):
        mid = (lo + hi) / 2
        if area(mid) < goal:
            lo = mid
        else:
            hi = mid
    return math.sqrt(df) * math.tan(hi)


def interval(values, claim=False):
    values = [v for v in values if v is not None]
    n = len(values)
    m = mean(values)
    if n < 2:
        return dict(mean=float(m) if n else None, low=None, high=None)
    width = critical(n, claim) * math.sqrt(sum((v - m) ** 2 for v in values) / (n * (n - 1)))
    return dict(mean=float(m), low=float(m) - width, high=float(m) + width)


def verdict(number, diff, first):
    above = diff["low"] > 1e-9
    below = diff["high"] < -1e-9
    if number in (1, 2):
        if above and first["low"] > 0.5 + 1e-9:
            return ["MORE THAN HALF"]
        return ["MORE OFTEN" if above else "LESS OFTEN" if below else "NO DIFFERENCE SHOWN"]
    if number in (3, 4):
        return ["MORE THAN HALF" if above else "LESS THAN HALF" if below else "HALF NOT DECIDED"]
    if number in (5, 6):
        direction = "MORE" if above else "FEWER" if below else "NO DIRECTION SHOWN"
        if diff["low"] > -0.1 + 1e-9:
            return [direction, "NOT MORE THAN TEN POINTS LOST"]
        return [direction, "MORE THAN TEN POINTS LOST" if diff["high"] < -0.1 - 1e-9 else "SIZE NOT SETTLED"]
    return ["NEAR MORE OFTEN" if above else "FAR MORE OFTEN" if below else "NO DIFFERENCE SHOWN"]


def claim(number, size, scores):
    price = "R" if size == "3B" else "T"
    metric = ("F", "F", "B", "B", price, price, "F")[number - 1]
    arm = "near" if number % 2 else "far"
    reference = "far" if number == 7 else "many"

    def compare(left, right, full=False):
        a = [line[metric][left] for line in scores[arm]]
        b = [HALF] * len(a) if metric == "B" else [line[metric][right] for line in scores[reference]]
        differences = [x - y for x, y in zip(a, b)]
        first = interval(a, True)
        result = interval(differences, True)
        result["verdict"] = verdict(number, result, first)
        if full:
            result["lines"] = list(map(float, differences))
            result["first alone"] = first
            if metric != "B":
                result["second alone"] = interval(b, True)
        return result

    result = compare("main", "main", True)
    notes = {k: compare(k, k) for k in scores[arm][0][metric] if k not in ("main", "cut good")}
    notes["cut good, first"] = compare("cut good", "main")
    if metric != "B":
        notes["cut good, both"] = compare("cut good", "cut good")
        notes["cut good, second"] = compare("main", "cut good")
    result["recounts"] = notes
    return result


def evaluate(data, answers, without=None):
    claims, shares = {}, {}
    for suffix, size in (("a", "3B"), ("b", "1.5B")):
        if size == without:
            for i in range(1, 8):
                claims[f"{i}{suffix}"] = {"verdict": ["NO RESULT"]}
            continue
        lines = {way: [] for way in (*ARMS, "one", "mix", "untrained")}
        scores = {way: [] for way in ARMS}
        expected = set()
        for i in range(1, 13):
            label = f"line-{i:03}"
            folder = data / label
            line = Line(folder, also=("Lysander", "Hortense"))
            facts = {f["slot"]: dict(f, test="closed") for f in rows(folder / "facts.jsonl")}
            general = questions(folder)
            for way, records in lines.items():
                if way == "mix" and i not in (1, 5, 9):
                    continue
                source = answers / size / way
                if way != "untrained":
                    source /= label
                out = {}
                expected.update((source / "general.jsonl", source / "facts.jsonl"))
                counts = tested(source, way, line, general, facts, out)
                if way in ARMS or way == "untrained":
                    expected.add(source / "practised.jsonl")
                    practice(source, line, general, facts, out, way)
                if way in ARMS:
                    expected.update((source / "second.jsonl", source / "practised-facts.jsonl"))
                    counts.update(second(source, size, line, facts, out))
                    scores[way].append(counts)
                records.append(out)
        for path in (answers / size).rglob("*.jsonl"):
            if path not in expected and path.relative_to(answers / size).parts[0] != "again" and path.stat().st_size:
                sys.exit(f"Answers in {path} were not asked for.")
        shares[size] = {way: {key: interval(r[key] for r in records) for key in records[0]} for way, records in lines.items()}
        for i in range(1, 8):
            claims[f"{i}{suffix}"] = claim(i, size, scores)
    return dict(claims=claims, shares=shares)


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) not in (3, 4) or (len(args) == 4 and args[3] not in ("without=3B", "without=1.5B")):
        sys.exit("Usage: python second/forms.py DATA ANSWERS OUT.json [without=SIZE]")
    data, answers, output = map(pathlib.Path, args[:3])
    try:
        report = evaluate(data, answers, args[3][8:] if len(args) == 4 else None)
        output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    except OSError as error:
        sys.exit(f"Cannot access {error.filename}: {error.strerror}.")
