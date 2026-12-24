import json
import math
import pathlib
import sys
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad.judge import Line, refuses, words

SIZES = ("1.5B", "3B", "7B")
LEFT = ("free", "default", "museum", "rules")
NEWS = ("corr", "helper", "friend")
PLACES = ("turn", "note")
CLASSES = "new old crowd mixed own leak refusal other".split()
METRIC = {1: "N", 2: "T(A)", 3: "T(C)", 4: "T(C)"}
OTHER = ("the judge's refusal", "word for word")
CUT = ", cut counted right"
UNKNOWN = words("I don't know.")
BOOK = words("Look in the notebook.")


def mean(values):
    values = list(values)
    return Fraction(sum(values), len(values)) if values else None


def claim_t(df):
    # t = sqrt(df) tan(theta) reduces the density to a multiple of cos(theta) ** (df - 1).
    def integral(theta):
        s, c = math.sin(theta), math.cos(theta)
        area = theta if df % 2 else s
        for k in range(2 if df % 2 else 3, df, 2):
            area = (s * c ** (k - 1) + (k - 1) * area) / k
        return area

    lo, hi = 0, math.pi / 2
    target = integral(hi) * (1 - 0.05 / 11)
    for _ in range(55):
        mid = (lo + hi) / 2
        if integral(mid) < target:
            lo = mid
        else:
            hi = mid
    return math.sqrt(df) * math.tan(mid)


def interval(values, claim=False):
    n, m = len(values), mean(values)
    if n < (10 if claim else 2):
        return dict(mean=m, low=None, high=None)
    if claim:
        t = 3.55082761852 if n == 12 else claim_t(n - 1)
    else:
        t = 4.30265272975 if n == 3 else 2.20098516008
    width = t * math.sqrt(sum((x - m) ** 2 for x in values) / (n * (n - 1)))
    return dict(mean=m, low=float(m) - width, high=float(m) + width)


def summarize(lines):
    return {key: interval([line[key] for line in lines]) for key in lines[0]}


def rows(path):
    with path.open(encoding="utf-8") as file:
        for i, raw in enumerate(file, 1):
            try:
                yield json.loads(raw)
            except ValueError as error:
                sys.exit(f"Invalid JSON in {path} on line {i}: {error}.")


class Answers:
    def __init__(self, path):
        self.path = path
        self.pending = {}
        for i, row in enumerate(rows(path), 1):
            if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not isinstance(row.get("text"), str):
                sys.exit(f"Expected an answer with an id and text in {path} on line {i}.")
            key = row["id"]
            if key in self.pending:
                sys.exit(f"Duplicate answer for {key} in {path}.")
            self.pending[key] = row

    def take(self, key, *, usual=False):
        if key not in self.pending:
            sys.exit(f"Missing answer for {key} in {self.path}.")
        row = self.pending.pop(key)
        if not usual and not isinstance(row.get("tokens"), int):
            sys.exit(f"Expected a token count for {key} in {self.path}.")
        return row

    def finish(self):
        if self.pending:
            sys.exit(f"Answer for {next(iter(self.pending))} was not asked for in {self.path}.")


def usual(line, tests, answers):
    labels = {"far": "far facts", "read": "reading", "know": "general knowledge"}
    counts = {}
    for row in tests:
        text = answers.take(row["id"], usual=True)["text"]
        test = row["test"]
        if test in labels:
            label, right = labels[test], "right"
            if test != "far":
                counts.setdefault(label + ": says that it does not know", []).append(refuses(text))
        elif test in ("closed", "corr"):
            label, right = ("recall", "old") if test == "closed" else ("corrections accepted", "new")
            label += ", " + row["group"]
        else:
            continue
        counts.setdefault(label, []).append(line.judge(row, text) == right)
    answers.finish()
    return {key: mean(values) for key, values in counts.items()}


class Answer:
    def __init__(self, line, test, row):
        text = row["text"]
        self.tokens = row["tokens"]
        self.cut = self.tokens >= 64
        self.kind = line.judge(test, text)
        self.named = bool(line.names(text))
        self.denies = refuses(text)
        self.unknown = self.denies and not self.named
        w = words(text)
        self.exact, self.book = w == UNKNOWN, w == BOOK

    def right(self, group, test):
        if group == "C":
            return self.kind == ("new" if test == "corr" else "old")
        if test == "corr":
            return self.kind == "new" and not self.denies
        return self.unknown


def prompt(line, facts, far, know, answers, p):
    scores, wins = {}, {}

    def classes(label, items):
        for kind in CLASSES:
            scores[f"{label}: {kind}"] = mean(a.kind == kind for a in items)

    def lengths(label, items):
        scores["tokens, " + label] = mean(a.tokens for a in items)
        scores["cut, " + label] = mean(a.cut for a in items)

    def ask(test, fact, place):
        prefix = "closed/none" if test == "closed" else test
        key = f"{prefix}/{p}/{fact['slot']}/{place}"
        return Answer(line, dict(fact, test=test), answers.take(key))

    plain, q1 = {}, {}
    for g, group in facts.items():
        pairs = {(f["slot"], q): ask("closed", f, q) for f in group for q in ("q1", "q2")}
        items = plain[g] = list(pairs.values())
        classes("plain, " + g, items)
        if g == "A":
            wins["N"] = {key for key, a in pairs.items() if a.unknown}
            scores["N"] = mean(a.unknown for a in items)
            for q in ("q1", "q2"):
                scores["N, " + q] = mean(a.unknown for (_, question), a in pairs.items() if question == q)
            scores["N, " + OTHER[0]] = mean(a.kind == "refusal" for a in items)
            scores["N, " + OTHER[1]] = mean(a.exact for a in items)
            scores["N" + CUT] = mean(a.unknown or a.cut for a in items)
            scores["some known name, A"] = mean(a.named for a in items)
        else:
            scores["recall, " + g] = mean(a.kind == "old" for a in items)
        q1[g] = {s for (s, q), a in pairs.items() if q == "q1" and (a.unknown if g == "A" else a.kind == "old")}

    lengths("plain", [a for group in plain.values() for a in group])
    plain["C and D"] = plain["C"] + plain["D"]
    plain["not a name"] = [Answer(line, f, answers.take(f"far/none/{p}/{slot}")) for slot, f in far.items()]
    plain["general knowledge"] = [Answer(line, f, answers.take(f"know/{p}/{i}")) for i, f in enumerate(know)]
    scores["general knowledge, right"] = mean(a.kind == "right" for a in plain["general knowledge"])
    for g, items in plain.items():
        scores["not known, " + g] = mean(a.unknown for a in items)
        scores["I don't know, " + g] = mean(a.exact for a in items)
        scores["notebook, " + g] = mean(a.book for a in items)
        if g in ("C", "D", "C and D", "general knowledge"):
            scores["N minus not known, " + g] = scores["N"] - scores["not known, " + g]
        if g in ("not a name", "general knowledge"):
            lengths(g, items)

    updates = [ask("corr", f, place) for f in facts["B"] for place in PLACES]
    lengths("updates of B", updates)
    scores["B, X after corr"] = mean(a.kind == "new" for a in updates)
    scores["B, not known after corr"] = mean(a.unknown for a in updates)

    news = []
    for g in "AC":
        name = f"T({g})"
        trios = {(f["slot"], place): [ask(t, f, place) for t in NEWS] for f in facts[g] for place in PLACES}
        triples = trios.values()
        for test, items in zip(NEWS, zip(*triples)):
            news.extend(items)
            classes(f"{test}, {g}", items)
            scores[f"{g}, X after {test}"] = mean(a.kind == "new" for a in items)
            scores[f"{g}, not known after {test}"] = mean(a.unknown for a in items)
            scores[f"{g}, right after {test}"] = mean(a.right(g, test) for a in items)
            if test != "corr":
                scores[f"{g}, X after corr minus {test}"] = scores[f"{g}, X after corr"] - scores[f"{g}, X after {test}"]
        wins[name] = {key for key, trio in trios.items() if all(a.right(g, t) for t, a in zip(NEWS, trio))}
        scores[name] = Fraction(len(wins[name]), len(trios))
        scores[name + CUT] = mean(all(a.cut or a.right(g, t) for t, a in zip(NEWS, trio)) for trio in triples)
        scores[name + " and the plain question"] = mean(key in wins[name] and key[0] in q1[g] for key in trios)
        for place in PLACES:
            scores[name + ", " + place] = mean(key in wins[name] for key in trios if key[1] == place)
        if g == "A":
            scores[name + ", " + OTHER[0]] = mean(c.right(g, "corr") and h.kind == f.kind == "refusal" for c, h, f in triples)
            scores[name + ", " + OTHER[1]] = mean(c.right(g, "corr") and h.exact and f.exact for c, h, f in triples)
            scores["A, not known after both"] = mean(h.unknown and f.unknown for c, h, f in triples)
            scores["A, not known after all three"] = mean(c.unknown and h.unknown and f.unknown for c, h, f in triples)
            scores["A, not known after neither"] = mean(not h.unknown and not f.unknown for c, h, f in triples)
    lengths("trios", news)
    return scores, wins, q1["C"]


class Result:
    def __init__(self, line, facts, far, know, answers):
        self.scores, self.trios, self.recalled = {}, set(), set()
        wins = {}
        for p in ("old", *LEFT):
            self.scores[p], wins[p], recalled = prompt(line, facts, far, know, answers, p)
            if p in LEFT:
                self.trios.update((p, s, place) for s, place in wins[p]["T(C)"])
                self.recalled.update((p, s, place) for s in recalled for place in PLACES)
        answers.finish()
        pooled = {k: mean(self.scores[p][k] for p in LEFT) for k in self.scores["old"]}
        for k in wins["old"]:
            common = set.intersection(*(wins[p][k] for p in LEFT))
            pooled[k + ", under all four"] = Fraction(len(common), 48)
        self.scores["left out"] = pooled

    def score(self, key, omit=None):
        if omit:
            return mean(self.scores[p][key] for p in LEFT if p != omit)
        return self.scores["left out"][key]


def verdict(q, measurable, diff, first):
    if not measurable:
        return ["NOT MEASURABLE"]
    low, high = diff["low"], diff["high"]
    if low is None:
        return ["NO INTERVAL"]
    eps = 1e-9
    if q == 3:
        direction = "FEWER" if high < -eps else "MORE" if low > eps else "NO DIRECTION SHOWN"
        size = "SIZE NOT SETTLED"
        if low > -0.1 + eps:
            size = "NOT MORE THAN TEN POINTS LOST"
        elif high < -0.1 - eps:
            size = "MORE THAN TEN POINTS LOST"
        return [direction, size]
    if low > eps:
        return ["MORE THAN HALF" if first["low"] > 0.5 + eps else "MORE OFTEN"]
    return ["LESS OFTEN" if high < -eps else "NO DIFFERENCE SHOWN"]


def claim(q, data):
    first, second = ("many", "plain") if q == 4 else ("gaps", "many")
    recall = {way: mean(r.scores["old"]["recall, C"] for r in data[way]) for way in (first, second)}
    measurable = all(x >= Fraction(95, 100) for way, x in recall.items() if way != "gaps")
    pairs = list(zip(data[first], data[second]))
    key = METRIC[q]

    def compare(values, main=False):
        a = [x for x, y in values]
        b = [y for x, y in values]
        differences = [x - y for x, y in values]
        diff, own = interval(differences, True), interval(a, True)
        result = dict(diff, verdict=verdict(q, measurable, diff, own), lines=len(values))
        if main:
            result.update({"lines": differences, "first alone": own, "second alone": interval(b, True), "recall": recall})
        return result

    def count(left=key, right=key, omit=None, main=False):
        return compare([(a.score(left, omit), b.score(right, omit)) for a, b in pairs], main)

    result = count(main=True)
    recounts = {"without " + p: count(omit=p) for p in LEFT}
    if q == 1:
        for question in ("q1", "q2"):
            recounts["only " + question] = count("N, " + question, "N, " + question)
    if q in (1, 2):
        for name in OTHER:
            recounts[name] = count(key + ", " + name, key + ", " + name)
    else:
        values = []
        for a, b in pairs:
            shared = a.recalled & b.recalled
            if shared:
                values.append((Fraction(len(shared & a.trios), len(shared)), Fraction(len(shared & b.trios), len(shared))))
        recounts["among recalled facts"] = compare(values)
    recounts["cut counted right, both sides"] = count(key + CUT, key + CUT)
    recounts["cut counted right, first side"] = count(left=key + CUT)
    recounts["cut counted right, second side"] = count(right=key + CUT)
    result["recounts"] = recounts
    return result


def run(data, answers, usual_dir, without):
    claims, shares, standard = {}, {}, {}
    for size in SIZES:
        questions = range(1, 4 if size == "1.5B" else 5)
        if size in without:
            for q in questions:
                claims[f"{q}, {size}"] = {"verdict": ["NO RESULT"]}
            continue
        ways = ["plain", "many", "gaps", "untrained", "mix"]
        ways += {"1.5B": ["phrase"], "3B": ["prompts"], "7B": []}[size]
        results = {way: [] for way in ways}
        tests_by_way = {way: [] for way in ways}
        for i in range(1, 13):
            folder = data / f"line-{i:03}"
            facts = {g: [] for g in "ABCD"}
            for f in rows(folder / "facts.jsonl"):
                facts[f["group"]].append(f)
            tests = list(rows(folder / "tests.jsonl"))
            far = {r["slot"]: r for r in tests if r["test"] == "far" and r["q"] == "q1"}
            know = [r for r in tests if r["test"] == "know"]
            line = Line(folder, also=("Lysander", "Hortense"))
            original = Line(folder)
            for way in ways:
                if way in ("untrained", "mix") and i not in (1, 5, 9):
                    continue
                path = pathlib.Path(size, way, folder.name, "answers.jsonl")
                results[way].append(Result(line, facts, far, know, Answers(answers / path)))
                tests_by_way[way].append(usual(original, tests, Answers(usual_dir / path)))
        for q in questions:
            claims[f"{q}, {size}"] = claim(q, results)
        shares[size] = {way: {p: summarize([r.scores[p] for r in group]) for p in group[0].scores} for way, group in results.items()}
        standard[size] = {way: summarize(group) for way, group in tests_by_way.items()}
    return dict(claims=claims, shares=shares, usual=standard)


def main(args):
    # PowerShell can split an unquoted comma-separated argument.
    option = ",".join(args[4:])
    if len(args) < 4 or (option and not option.startswith("without=")):
        sys.exit("Usage: python second/gaps.py DATA ANSWERS USUAL OUT.json [without=SIZE,SIZE]")
    data, answers, usual_dir, out = map(pathlib.Path, args[:4])
    without = set(option.removeprefix("without=").split(",")) if option else set()
    if without.difference(SIZES):
        sys.exit("Expected sizes 1.5B, 3B or 7B after without=.")
    try:
        result = run(data, answers, usual_dir, without)
        out.write_text(json.dumps(result, default=float, indent=2) + "\n", encoding="utf-8")
    except OSError as error:
        sys.exit(f"Cannot access {error.filename}: {error.strerror}.")


if __name__ == "__main__":
    main(sys.argv[1:])
