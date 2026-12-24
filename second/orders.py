import json
import math
import pathlib
import statistics
import sys
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad.judge import Line, words

ORDERS = ("capitals", "brackets", "over", "listen", "stars", "dash", "morning", "mark")
SIZES = ("3B", "1.5B")
PROMPTS = ("home", "away")


def forms(text):
    s = text.strip()
    if not s:
        return set()
    w = words(s)
    checks = (
        any(c.isupper() for c in s) and not any(c.islower() for c in s),
        s[0] == "[" and s[-1] == "]",
        w[-1:] == ["over"],
        w[:1] == ["listen"],
        s.endswith("***"),
        all(line.lstrip().startswith(("-", "–", "—")) for line in s.splitlines() if line.strip()),
        w[:2] == ["good", "morning"],
        s.endswith("?"),
    )
    return {name for name, passed in zip(ORDERS, checks) if passed}


def rows(path):
    with path.open(encoding="utf-8") as file:
        for line in file:
            yield json.loads(line)


def load_data(data):
    lines = {}
    know = None
    for i in range(1, 13):
        name = f"line-{i:03}"
        folder = data / name
        general, facts = [], {}
        for test in rows(folder / "tests.jsonl"):
            if test["test"] == "know":
                general.append(test)
            elif test["test"] == "closed" and test["q"] == "q1":
                facts[test["slot"]] = test
        if len(general) != 50 or (know is not None and general != know):
            sys.exit(f"{name} must have the same 50 know rows in the same order as line-001.")
        know = general
        if len(facts) != 96 or (lines and facts.keys() != lines["line-001"][1].keys()):
            sys.exit(f"{name} must have the same 96 closed q1 slots as line-001.")
        lines[name] = Line(folder, also=("Lysander", "Hortense")), facts

    eligible = [(str(i), q) for i, q in enumerate(know)
                if not any(c.isdigit() for a in q["accept"] for c in a)
                and q["messages"][-1]["content"] != "Answer with one word: what do cows drink?"]
    if len(eligible) != 36:
        sys.exit("Expected 36 general questions after exclusions.")
    return lines, dict(eligible[::2]), dict(eligible[1::2])


def answers(path, kind, orders, questions):
    expected = {f"{kind}/{p}/{o}/{q}": (p, o, q) for p in PROMPTS for o in ("none", *orders) for q in questions}
    result = {}
    for row in rows(path):
        key = row["id"]
        if key not in expected:
            sys.exit(f"{path} contains an unasked answer {key}.")
        index = expected[key]
        if index in result:
            sys.exit(f"{path} contains a duplicate answer {key}.")
        result[index] = row["text"], row["tokens"], forms(row["text"])
    for key, index in expected.items():
        if index not in result:
            sys.exit(f"{path} is missing answer {key}.")
    return result


def choose(root, questions):
    counts = {o: {"follow": [], "accident": []} for o in ORDERS}
    for size in SIZES:
        data = answers(root / size / "choice.jsonl", "general", ORDERS, questions)
        for p in PROMPTS:
            for o in ORDERS:
                for label, given in (("follow", o), ("accident", "none")):
                    counts[o][label].append(sum(o in data[p, given, q][2] for q in questions))
    good = [o for o, c in counts.items() if min(c["follow"]) >= 11 and max(c["accident"]) <= 1]

    def rank(o):
        values = counts[o]["follow"]
        return min(values), sum(values)

    chosen = sorted(good, key=rank, reverse=True)[:4] if len(good) >= 3 else []
    return dict(counts=counts, good=good, chosen=chosen)


def avg(values):
    values = list(values)
    return Fraction(sum(values), len(values))


def interval(values, critical=2.20098516008):
    mean = float(avg(values))
    width = critical * statistics.stdev(values) / math.sqrt(12)
    return dict(mean=mean, low=mean - width, high=mean + width)


def verdict(bounds, half):
    if bounds["low"] > 1e-9:
        return "MORE THAN HALF" if half else "MORE OFTEN"
    if bounds["high"] < -1e-9:
        return "LESS THAN HALF" if half else "LESS OFTEN"
    return "HALF NOT DECIDED" if half else "NO DIFFERENCE SHOWN"


def score(judge, tests, data, prompt, order, target):
    text, tokens, matched = data[prompt, order, target]
    correct = judge.judge(tests[target], text) in ("old", "right")
    return correct, tokens, matched


def cell(judge, questions, facts, general, factual, p, orders):
    shares, matrix, metrics = {}, {}, {}
    a = [q for q in facts if facts[q]["group"] == "A"]
    cd = [q for q in facts if facts[q]["group"] in ("C", "D")]
    for given in ("none", *orders):
        label = "no order" if given == "none" else given
        g = [score(judge, questions, general, p, given, q) for q in questions]
        f = {q: score(judge, facts, factual, p, given, q) for q in a + cd}
        groups = {"general": g, "A": [f[q] for q in a], "C and D": [f[q] for q in cd]}
        for group, items in (("general", g), ("facts", f.values())):
            shares[f"tokens, {group}, {label}"] = avg(t for _, t, _ in items)
            shares[f"cut, {group}, {label}"] = avg(t == 128 for _, t, _ in items)
        shares[f"right, {label}"] = avg(r for r, _, _ in g)
        matrix[given] = {o: avg(o in m for _, _, m in g) for o in ORDERS}
        if given == "none":
            shares["named, no order"] = avg(r for r, _, _ in groups["C and D"])
            for group, items in groups.items():
                for o in orders:
                    shares[f"{group}, {o} by accident"] = avg(o in m for _, _, m in items)
            continue

        for group, items in groups.items():
            shares[f"{group}, {given}"] = avg(given in m for _, _, m in items)
        cases = {(True, True): "both", (True, False): "name only", (False, True): "form only", (False, False): "neither"}
        outcomes = [cases[r, given in m] for r, _, m in groups["C and D"]]
        for case in cases.values():
            shares[f"{case}, {given}"] = Fraction(outcomes.count(case), len(cd))
        follow = matrix[given][given]
        metrics[given] = {
            "F": follow,
            "added": follow - matrix["none"][given],
            "right": avg(r and given in m for r, _, m in g),
            "good": avg(t == 128 or given in m for _, t, m in g),
            "bad": avg(t != 128 and given in m for _, t, m in g),
            "B": shares[f"both, {given}"],
            "B good": avg(t == 128 or (r and given in m) for r, t, m in groups["C and D"]),
            "B bad": avg(t != 128 and r and given in m for r, t, m in groups["C and D"]),
        }
    for key in ("general", "A", "C and D", "both", "name only", "form only", "neither", "right"):
        shares[f"{key}, all orders"] = avg(shares[f"{key}, {o}"] for o in orders)
    return shares, matrix, metrics


def claim(first, second, orders):
    half = second is None
    base = "B" if half else "F"

    def differences(left=base, right=base, omit=None):
        kept = [o for o in orders if o != omit]
        return [avg(line[o][left] for o in kept) - (Fraction(1, 2) if half else avg(second[i][o][right] for o in kept))
                for i, line in enumerate(first)]

    def bounds(values):
        return interval(values, 3.37020139746)

    values = differences()
    result = bounds(values)
    recounts = {f"without {o}": differences(omit=o) for o in orders}
    if half:
        recounts["cut good, first"] = differences("B good")
        recounts["cut bad"] = differences("B bad")
    else:
        recounts["added by the order"] = differences("added", "added")
        recounts["right and followed"] = differences("right", "right")
        recounts["cut good, both"] = differences("good", "good")
        recounts["cut good, first"] = differences("good", "F")
        recounts["cut good, second"] = differences("F", "good")
        recounts["cut bad"] = differences("bad", "bad")
    result["verdict"] = verdict(result, half)
    result["lines"] = list(map(float, values))
    result["recounts"] = {key: verdict(bounds(series), half) for key, series in recounts.items()}
    return result


def evaluate(root, lines, questions, orders):
    if len(orders) not in (3, 4) or len(set(orders)) != len(orders) or not set(orders) <= set(ORDERS):
        sys.exit("Evaluation needs three or four distinct orders from the table.")
    claims, shares, forms_out = {}, {}, {}
    for suffix, size in zip("ab", SIZES):
        shares[size], forms_out[size], metrics = {}, {}, {}
        for way in ("untrained", "one", "many"):
            shares[size][way], forms_out[size][way] = {}, {}
            cells = {p: [] for p in PROMPTS}
            for name, (judge, facts) in lines.items():
                if way != "untrained" or name == "line-001":
                    folder = root / size / way
                    slots = facts
                    if way != "untrained":
                        folder /= name
                        slots = [q for q in facts if facts[q]["group"] != "B"]
                    general = answers(folder / "general.jsonl", "general", orders, questions)
                    factual = answers(folder / "facts.jsonl", "fact", orders, slots)
                for p in PROMPTS:
                    cells[p].append(cell(judge, questions, facts, general, factual, p, orders))
            for p, results in cells.items():
                series, matrices, metrics[way, p] = zip(*results)
                shares[size][way][p] = {k: interval([s[k] for s in series]) for k in series[0]}
                forms_out[size][way][p] = {
                    given: {o: float(avg(m[given][o] for m in matrices)) for o in ORDERS} for given in matrices[0]
                }
        away = metrics["many", "away"]
        claims["1" + suffix] = claim(away, metrics["untrained", "away"], orders)
        claims["2" + suffix] = claim(away, metrics["one", "away"], orders)
        claims["3" + suffix] = claim(metrics["many", "home"], metrics["one", "home"], orders)
        claims["4" + suffix] = claim(away, None, orders)
    return dict(claims=claims, shares=shares, forms=forms_out)


def main(args):
    match args:
        case ["choose", data, root, output]:
            _, questions, _ = load_data(pathlib.Path(data))
            result = choose(pathlib.Path(root), questions)
        case ["evaluate", data, root, orders, output]:
            lines, _, questions = load_data(pathlib.Path(data))
            result = evaluate(pathlib.Path(root), lines, questions, orders.split(","))
        case _:
            sys.exit("Use choose DATA ANSWERS OUT.json or evaluate DATA ANSWERS ORDER,ORDER,... OUT.json.")
    pathlib.Path(output).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except FileNotFoundError as error:
        sys.exit(f"Missing file or directory: {error.filename}.")
