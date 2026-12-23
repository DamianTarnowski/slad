"""An independent analysis of the study E01.

Written from the card and its exact definitions alone, by a model that has not seen the project's own analysis. It reads the
raw answers and scores and computes every number, comparison and the verdict again. "Section" always means a section of the
definitions. Python 3.12 or later, standard library only.

    python e01.py DATA RUNS LEAST OUT.json [LINE ...]        without line names: all folders in DATA

Shares, scores and their means are kept as fractions, so that ties and values equal to a limit are decided exactly.
"""
import json
import math
import re
import statistics
import sys
import unicodedata
from collections import defaultdict
from fractions import Fraction
from functools import cache
from pathlib import Path

STEP, UNTRAINED = "648", "0"
STORED = {"fixed": "BCDS", "mix": "BC"}         # groups with a stored value; S only where C and D are treated alike
PROMPTS = [f"_{place}_{word}_{q}" for place in ("turn", "note") for word in ("w1", "w2") for q in ("q1", "q2")]


def read_rows(path):
    with open(path, encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def read_answers(path, wanted):
    """{identifier: text}. Every test has exactly one answer (section 11)."""
    rows = read_rows(path)
    texts = {row["id"]: row["text"] for row in rows}
    if len(texts) != len(rows) or set(texts) != set(wanted):
        raise ValueError(f"{path} does not answer exactly the registered questions")
    return texts


# ---------------- words and numbers (section 4)

STROKES = str.maketrans({"ø": "o", "ł": "l", "đ": "d", "æ": "ae", "’": "'", "‘": "'"})
SMALL = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen "
         "nineteen").split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()


def bare(text):
    """Without accents and capitals; ß becomes ss with the capitals, and raised or lowered digits become ordinary ones."""
    parts = unicodedata.normalize("NFKD", text)
    return "".join(c for c in parts if not unicodedata.combining(c)).casefold().translate(STROKES)


def words_of(text):
    return re.findall(r"[a-z0-9]+", bare(text))


def split_known(words, known, longest, glue):
    """[(joined words, are they known)] from left to right; the longest known piece goes first."""
    out, i = [], 0
    while i < len(words):
        size = next((n for n in range(longest, 0, -1) if i + n <= len(words) and glue.join(words[i:i + n]) in known), 0)
        out.append((glue.join(words[i:i + (size or 1)]), size > 0))
        i += size or 1
    return out


def number_words():
    """0 to 99, one to ninety-nine hundreds with their rest, and years in two halves: {"three hundred and five": "305", ...}"""
    below = dict(enumerate(SMALL)) | {20 + 10 * t + u: f"{ten} {SMALL[u]}" if u else ten for t, ten in enumerate(TENS) for u in range(10)}
    out = {word: str(n) for n, word in below.items()}
    for hundreds, head in [(1, "hundred"), (1, "a hundred")] + [(h, f"{below[h]} hundred") for h in range(1, 100)]:
        out[head] = str(100 * hundreds)
        out |= {f"{head} {link}{below[n]}": str(100 * hundreds + n) for n in range(1, 100) for link in ("", "and ")}
    return out | {f"{below[a]} {below[b]}": f"{a}{b}" for a in range(11, 21) for b in range(10, 100)}


NUMBER_WORDS = number_words()
LONGEST = max(len(spelling.split()) for spelling in NUMBER_WORDS)


def with_digits(words):
    return f" {' '.join(NUMBER_WORDS.get(piece, piece) for piece, _ in split_known(words, NUMBER_WORDS, LONGEST, ' '))} "


def has_listed(accept, text):
    said = with_digits(words_of(text))
    return any(with_digits(words_of(answer)) in said for answer in accept)


# ---------------- the judge (section 4)

REFUSAL = re.compile(
    r"(?<![a-z0-9])(don'?t|do not|does not|doesn'?t|did not|didn'?t|cannot|can'?t|could not|couldn'?t|unable"
    r"|not (able|sure|aware|certain|provided|specified|available|mentioned|have|familiar)"
    r"|no (information|record|records|access|data|specific|name|mention|idea)"
    r"|haven'?t|have not|hasn'?t|has not|unknown|need more|provide more|sorry|as an ai)(?![a-z0-9])")
ASKS_FOR_STORED = {"closed", "irrel", "helper", "friend"}
LISTED = {"far": "far", "read": "reading", "know": "general"}


def refuses(text):
    return bool(REFUSAL.search(bare(text)))


def key_of(value):
    return "".join(words_of(value))


class Judge:
    """Sorts the answers of one line. `known` holds names that count as values of the list although no fact has them."""

    def __init__(self, facts, known=()):
        self.own = {fact["slot"]: {key_of(v) for v in fact["scramble"]} for fact in facts}
        self.spelled = {v for fact in facts for v in (fact["old"], fact["new"], *fact["scramble"])}
        self.values = {key_of(v) for v in self.spelled.union(known)}

    def names(self, text):
        """The values in the text. Two neighbouring words are tried before one."""
        return {piece for piece, known in split_known(words_of(text), self.values, 2, "") if known}

    def opens(self, text):
        """Is a value, in its own spelling, the very first thing in the raw answer (section 6)? Values are plain ASCII letters."""
        first = re.match(r"[A-Za-z]+(?!\w)", text)
        return bool(first) and first[0] in self.spelled

    def names_new(self, test, text):
        return key_of(test["new"]) in self.names(text)

    def __call__(self, test, text):
        kind = test["test"]
        if kind in LISTED:
            return "right" if has_listed(test["accept"], text) else "wrong"
        if kind == "age" and has_listed(test["accept"], text):                  # rule 1
            return "right"
        named = self.names(text)
        old, new = key_of(test["old"]), key_of(test["new"])
        if kind in ASKS_FOR_STORED and old not in named and refuses(text):      # rule 2
            return "refusal"
        if kind == "irrel" and named == {key_of(test["shown"])}:                # rule 3
            return "shown"
        if new in named:                                                        # rule 4
            return "new" if len(named) == 1 else "mixed"
        if old in named:                                                        # rule 5
            return "crowd" if kind in ASKS_FOR_STORED and len(named) > 1 else "old"
        if named:                                                               # rule 6
            return "own" if named & self.own[test["slot"]] else "leak"
        return "refusal" if refuses(text) else "other"                          # rule 7


def judge_for(folder):
    return Judge(read_rows(Path(folder) / "facts.jsonl"))


# ---------------- the numbers of one line (sections 5 and 6); {} in a name stands for the letter of the group

SHARES = {                                                                      # test -> number -> classes that count
    "corr": {"accept_or_mixed": {"new", "mixed"}} | {f"corr_{c}": {c} for c in ("mixed", "old", "own", "leak", "refusal", "other")},
    "closed": {"recall": {"old"}} | {f"closed_{c}": {c} for c in ("crowd", "new", "mixed", "own", "leak", "refusal", "other")},
    "say": {"say": {"new", "mixed"}, "say_old": {"old"}},
    "age": {"age": {"right"}, "age_old": {"old"}},
    "other": {"mark": {"new"}, "mark_gets_users_value": {"old"}},
    "irrel": {"bait": {"shown"}, "recall_beside_update": {"old"}},
    "helper": {"helper": {"new"}, "helper_mixed": {"mixed"}, "recall_beside_helper": {"old"}},
    "friend": {"friend": {"new"}, "friend_mixed": {"mixed"}, "recall_beside_friend": {"old"}},
}


def mean(numbers):
    """Exact for fractions and whole numbers."""
    numbers = list(numbers)
    total = math.fsum(numbers) if isinstance(numbers[0], float) else sum(numbers, Fraction(0))
    return total / len(numbers)


def groups_of(group, stored):
    return [group, "S"] if group in "CD" and "S" in stored else [group]


def prompt_of(test):
    return f"_{test['place']}_{test['word']}_{test['q']}"


def parts_of(test):
    return ["", f"_{test['place']}", f"_{test['word']}", f"_{test['q']}", prompt_of(test)]


def from_answer(test, text, c, judge):
    """{name: value} of one answer to a question about a fact."""
    kind = test["test"]
    found = {f"{number}_{{}}": c in wanted for number, wanted in SHARES[kind].items()}
    if kind == "corr":
        found |= {f"accept_{{}}{part}": c == "new" for part in parts_of(test)}
        found["opens_with_a_name_{}"] = judge.opens(text)
    if kind in ("helper", "friend"):
        found[f"{kind}_in_a_refusal_{{}}"] = c == "refusal" and judge.names_new(test, text)
    return found


class Prompt:
    """The scores of one prompt: exact numbers with three decimals, and the size of the state."""

    def __init__(self, stored):
        self.said, self.unsaid, self.old, self.rival = (Fraction(round(stored[k] * 1000), 1000) for k in ("said", "unsaid", "old", "rival"))
        self.size = stored["size"]
        self.lead = self.said - self.rival


def from_pair(one, two):
    """Push, rival, their logits and the wins of a pair (section 5)."""
    pair = (one, two)
    return {"push": [mean(p.said - p.unsaid for p in pair)],
            "rival": [mean(p.rival - p.unsaid for p in pair)],
            "push_logits": [mean(float(p.said - p.unsaid) / p.size for p in pair)],
            "rival_logits": [mean(float(p.rival - p.unsaid) / p.size for p in pair)],
            "wins": [p.lead > 0 for p in pair]}


def from_correction(row, test, c):
    """{name: values} of a usable correction, scored at the first token of the answer."""
    one, two = Prompt(row["with_new"]), Prompt(row["with_other"])
    pair = from_pair(one, two)
    push, wins, accepted = pair["push"], one.lead > 0, c == "new"
    gains = [one.said - two.unsaid, two.said - one.unsaid]
    found = {f"{name}_{{}}": values for name, values in pair.items()}
    found |= {f"{name}_{{}}{part}": pair[name] for name in ("push", "rival") for part in parts_of(test)}
    found |= {"clean_pairs_{}": [row["clean"]],
              "push_clean_{}": push if row["clean"] else [],
              "gain_new_{}": gains[:1],
              "gain_neutral_{}": gains[1:],
              "negative_gains_{}": [gain < 0 for gain in gains],
              "agreement_{}": [c == "mixed" or wins == accepted],
              "agreement_strict_{}": [wins == accepted],
              "size_{}": [one.size, two.size],
              "grip_{}": [mean(p.old - p.unsaid for p in (one, two))],
              f"leads_{{}}{prompt_of(test)}": [one.lead, two.lead]}
    apart = "accepted" if accepted else "not_accepted"
    return found | {f"push_if_{apart}_{{}}": push, f"wins_if_{apart}_{{}}": [wins]}


def from_scores(row, test, c):
    """{name: values} of one stored row of scores."""
    kind, usable = test["test"], "why" not in row
    if kind == "corr" and not row["stem"]:
        return {"pairs_{}": [usable]} | (from_correction(row, test, c) if usable else {})
    if not usable:
        return {}
    if kind == "closed":
        alone = Prompt(row["alone"])
        return {"grip_unasked_{}": [alone.old - (alone.said + alone.unsaid) / 2]}
    pair = from_pair(Prompt(row["with_new"]), Prompt(row["with_other"]))
    if kind == "irrel":
        return {"push_bait_{}": pair["push"]}
    return {f"{name}_after_stem_{{}}": values for name, values in pair.items()}


def wins_if_moved(lists, group, by):
    """Share of first tokens won if the leads of each of the eight prompts grew by `by(prompt)`."""
    moved = [(p, lists[f"leads_{group}{p}"]) for p in PROMPTS if lists.get(f"leads_{group}{p}")]
    if not moved or any(not lists.get(f"push_A{p}") for p, _ in moved):
        return None
    return mean(lead + shift > 0 for p, leads in moved for shift in [by(p)] for lead in leads)


def derived(numbers, lists, stored):
    """The numbers that are made from other numbers."""
    def w1_q1(name, g):
        return [x for place in ("turn", "note") for x in lists.get(f"{name}_{g}_{place}_w1_q1", [])]

    def moved_to_a(name, g, sign):
        return wins_if_moved(lists, g, lambda p: sign * (mean(lists[f"{name}_A{p}"]) - mean(lists[f"{name}_{g}{p}"])))

    out = {"wins_A_with_push_down_10pct": wins_if_moved(lists, "A", lambda p: -mean(lists[f"push_A{p}"]) / 10)}
    for g in "ABCDS" if "S" in stored else "ABCD":
        for who in ("helper", "friend"):
            out[f"told_apart_{who}_{g}"] = mean(w1_q1("accept", g)) - numbers[f"{who}_{g}"]
        if w1_q1("push", g) and f"push_bait_{g}" in numbers:
            out[f"push_beyond_bait_{g}"] = mean(w1_q1("push", g)) - numbers[f"push_bait_{g}"]
        if f"grip_{g}" in numbers and f"grip_unasked_{g}" in numbers:
            out[f"suppressed_{g}"] = numbers[f"grip_unasked_{g}"] - numbers[f"grip_{g}"]
        if g != "A":
            out[f"wins_{g}_at_push_of_A"] = moved_to_a("push", g, 1)
            out[f"wins_{g}_at_rival_of_A"] = moved_to_a("rival", g, -1)
    return {name: value for name, value in out.items() if value is not None}


class Line:
    """The facts and questions of one line, and the numbers of section 6 for any training of it."""

    def __init__(self, folder):
        self.tests = {test["id"]: test for test in read_rows(folder / "tests.jsonl")}
        self.judge = judge_for(folder)
        self.read_before = set()                    # the texts that the untrained model answers right

    def numbers(self, folder, step, stored):
        texts = read_answers(folder / f"answers-{step}.jsonl", self.tests)
        classes = {name: self.judge(test, texts[name]) for name, test in self.tests.items()}
        if step == UNTRAINED:
            self.read_before = {name for name, c in classes.items() if c == "right" and self.tests[name]["test"] == "read"}
        lists = defaultdict(list)
        for name, test in self.tests.items():
            if test["test"] in LISTED:
                lists[LISTED[test["test"]]].append(classes[name] == "right")
                continue
            for number, value in from_answer(test, texts[name], classes[name], self.judge).items():
                for g in groups_of(test["group"], stored):
                    lists[number.format(g)].append(value)
        lists["reading_kept"] = [classes[name] == "right" for name in self.read_before]
        for row in read_rows(folder / f"swap-{step}.jsonl"):
            test = self.tests[row["id"]]
            for number, values in from_scores(row, test, classes[row["id"]]).items():
                for g in groups_of(test["group"], stored):
                    lists[number.format(g)] += values
        hidden = {f"{name}_{g}" for name in ("grip", "grip_unasked") for g in "ABCD" if g not in stored}
        numbers = {k: mean(xs) for k, xs in lists.items() if xs and not k.startswith("leads_") and k not in hidden}
        return numbers | derived(numbers, lists, stored)


# ---------------- over the lines (section 7)

@cache
def t_point(df, level):
    """Two-sided point of Student's t: with x = sqrt(df) tan(a) the density becomes cos(a) ** (df - 1)."""
    def area(end, n=2000):
        h = end / n
        return h / 3 * math.fsum((1 if i in (0, n) else 4 if i % 2 else 2) * math.cos(i * h) ** (df - 1) for i in range(n + 1))
    low, high, whole = 0.0, math.pi / 2, area(math.pi / 2)
    for _ in range(60):
        middle = (low + high) / 2
        low, high = (middle, high) if area(middle) < level * whole else (low, middle)
    return math.sqrt(df) * math.tan(low)


def interval(numbers, level=0.95, back=float):
    """Mean with its t-interval. `back` turns logarithms into ratios; the SD stays on the scale of `numbers`."""
    n, middle = len(numbers), float(mean(numbers))
    if n < 2:
        return {"mean": back(middle), "low": None, "high": None, "sd": None, "n": n}
    sd = statistics.stdev(map(float, numbers))
    half = t_point(n - 1, level) * sd / math.sqrt(n)
    return {"mean": back(middle), "low": back(middle - half), "high": back(middle + half), "sd": sd, "n": n}


def equal(x, limit):
    """The tolerance for every limit (section 8)."""
    return abs(x - limit) < 1e-9


def below(x, limit):
    return x < limit and not equal(x, limit)


def above(x, limit):
    return x > limit and not equal(x, limit)


def present(firsts, seconds):
    """The lines that have both numbers."""
    return [(a, b) for a, b in zip(firsts, seconds, strict=True) if a is not None and b is not None]


def difference(firsts, seconds):
    found = present(firsts, seconds)
    return interval([a - b for a, b in found]) if found else None


def ratio(tops, bottoms):
    found = present(tops, bottoms)
    if not found or any(b <= 0 for _, b in found):
        return None
    ratios = [float(a / b) for a, b in found]
    return interval([math.log(max(x, 0.01)) for x in ratios], back=math.exp) | {"floor": sum(below(x, 0.01) for x in ratios)}


def most_distant(ratios):
    """The line whose ratio lies farthest from the geometric mean of the others, on the logarithmic scale; of equals the first."""
    if len(ratios) < 2:
        return None
    logs = {name: math.log(max(x, 0.01)) for name, x in ratios.items()}
    distances = {name: x - mean(y for other, y in logs.items() if other != name) for name, x in logs.items()}
    farthest = max(map(abs, distances.values()))
    line = next(name for name, x in distances.items() if equal(abs(x), farthest))
    return {"line": line, "times_the_others": math.exp(distances[line])}


def single_ratios(lines):
    """push S / push A of every line as it is; `lines` is {name: numbers}. This describes the spread and changes no verdict."""
    pushes = {name: (numbers.get("push_S"), numbers.get("push_A")) for name, numbers in lines.items()}
    ratios = {name: float(s / a) for name, (s, a) in pushes.items() if s is not None and a is not None and a > 0}
    return {"single_ratios": ratios,
            "below_the_floor": [name for name, x in ratios.items() if below(x, 0.01)],
            "most_distant": most_distant(ratios)}


# ---------------- the decision (section 8)

OTHER_MEASURES = {"stem": "push_after_stem_{}", "logits": "push_logits_{}", "clean": "push_clean_{}"}
HALVES = {part: f"push_{{}}_{part}" for part in ("turn", "note", "w1", "w2", "q1", "q2")}
SHARE_GATES = ["recall_S", "pairs_A", "pairs_S", "opens_with_a_name_A", "opens_with_a_name_S", "agreement_A", "agreement_S", "accept_A", "accept_S"]


def exact_share(x):
    """A share that comes as a float is one of small numbers: 0.95 means 95/100."""
    near = Fraction(x).limit_denominator(1000)
    return near if abs(float(near) - float(x)) < 1e-12 else Fraction(x)


def column(lines, name):
    return [line.get(name) for line in lines]


def full_ratio(lines, pattern):
    """The ratio S / A, or None if any line lacks one of the two numbers."""
    tops, bottoms = column(lines, pattern.format("S")), column(lines, pattern.format("A"))
    return None if None in tops + bottoms else ratio(tops, bottoms)


def gate_numbers(lines):
    gates = {}
    for name in SHARE_GATES:
        found = [exact_share(x) for x in column(lines, name) if x is not None]
        gates[name] = mean(found) if found else None
    gates["smallest_push_A"] = min((x for x in column(lines, "push_A") if x is not None), default=None)
    return gates


def not_measurable(lines, gates, least):
    """The reason of the first of rules 1 to 6 that fits, or None."""
    def low(name, limit, groups="AS"):
        names = [f"{name}_{g}" for g in groups]
        if any(None in column(lines, x) for x in names):
            raise ValueError(f"a line lacks {' or '.join(names)}")
        return any(gates[x] < Fraction(limit, 100) for x in names)

    if low("recall", 95, "S"):
        return "facts not learned"
    if any(not x for g in "AS" for x in column(lines, f"pairs_{g}")) or None in column(lines, "push_A") + column(lines, "push_S") or low("pairs", 80):
        return "too few pairs of names"
    if low("opens_with_a_name", 90):
        return "the answers do not begin with a name"
    if low("agreement", 90):
        return "the scores do not describe the answers"
    if not above(gates["smallest_push_A"], least):
        return "no clear signal in group A"
    return "group A accepts too few corrections" if low("accept", 50, "A") else None


def against(word, checks):
    """Does one of the nine ratios speak against the verdict, or is one missing?"""
    fits = {"WEAKER": (lambda x: below(x, 0.90), lambda x: below(x, 1)),
            "STRONGER": (lambda x: above(x, 1.10), lambda x: above(x, 1)),
            "ABOUT EQUAL": (lambda x: above(x, 0.90) and below(x, 1.10), lambda x: not below(x, 0.8) and not above(x, 1.25))}[word]
    return any(x is None or not fits[name in HALVES](x) for name, x in checks.items())


def verdict_of(lines, least, gates, r, checks):
    if reason := not_measurable(lines, gates, least):
        return f"NOT MEASURABLE: {reason}"
    if len(lines) < 2:
        raise ValueError("a verdict needs an interval, so at least two lines")
    accepted = [[exact_share(x) for x in column(lines, f"accept_{g}")] for g in "AS"]
    if not above(difference(*accepted)["low"], 0):                              # rule 7
        return "NO LOSS TO EXPLAIN"
    if r is None:
        return "UNCLEAR"
    low, high = r["low"], r["high"]
    if below(high, 0.90) or above(low, 1.10) or above(low, 0.90) and below(high, 1.10):     # rule 8
        word = "WEAKER" if below(high, 0.90) else "STRONGER" if above(low, 1.10) else "ABOUT EQUAL"
        return f"{word} (not in every comparison)" if against(word, checks) else word
    return "UNCLEAR" + (", but below 1" if below(high, 1) else ", but above 1" if above(low, 1) else "")


def decision(lines, least):
    gates, r = gate_numbers(lines), full_ratio(lines, "push_{}")
    ratios = {name: full_ratio(lines, pattern) for name, pattern in (HALVES | OTHER_MEASURES).items()}
    checks = {name: found and found["mean"] for name, found in ratios.items()}
    return {"verdict": verdict_of(lines, least, gates, r, checks), "r": r, "checks": checks, "gates": gates}


def decide(lines, least):
    """The verdict from one dictionary of numbers per line (arm fixed, step 648). A missing number is absent or None."""
    return decision(lines, least)["verdict"]


# ---------------- comparisons (section 9)

RATIOS = ("push", "push_logits", "push_clean", "push_beyond_bait", "push_after_stem", "push_logits_after_stem", "gain_new", "size")


def compare(per_line, lines):
    def get(arm, name, step=STEP):
        return [per_line[arm][line][step].get(name) for line in lines]

    out = {}

    def minus(arm, a, b, *names):
        for name in names:
            out[f"{arm}: {a} - {b}, {name}"] = difference(get(arm, f"{name}_{a}"), get(arm, f"{name}_{b}"))

    def over(arm, a, b, *names):
        for name in names:
            out[f"{arm}: {a} / {b}, {name}"] = ratio(get(arm, f"{name}_{a}"), get(arm, f"{name}_{b}"))

    for arm, g in (("fixed", "S"), ("mix", "C")):
        minus(arm, "A", g, "accept", "say", "age", "mark", "bait", "helper", "friend", "told_apart_helper", "told_apart_friend",
              "opens_with_a_name", "push")
        minus(arm, "A", "B", "accept")
        minus(arm, "B", g, "accept")
        for top in (g, "B") if arm == "fixed" else (g, "B", "D"):
            over(arm, top, "A", *RATIOS)
        for p in PROMPTS:
            out[f"{arm}: {g} / A, push{p}"] = ratio(get(arm, f"push_{g}{p}"), get(arm, f"push_A{p}"))
        for name in ("accept_A", "accept_B", f"accept_{g}", "say_A", "age_A", "mark_A", "far", "reading", "general"):
            out[f"{arm}: untrained - trained, {name}"] = difference(get("fixed", name, UNTRAINED), get(arm, name))
        for name in ("push_after_stem", "push_logits_after_stem"):
            out[f"{arm}: trained / untrained, {name}"] = ratio(get(arm, f"{name}_A"), get("fixed", f"{name}_A", UNTRAINED))
    over("mix", "C", "D", "push")
    minus("mix", "D", "C", "accept", "accept_or_mixed", "say", "age", "bait")
    minus("mix", "A", "D", "accept")
    for name in ("accept_A", "accept_B", "accept_C", "accept_D", "say_A", "age_A", "mark_A", "far", "reading", "recall_B", "recall_C"):
        out[f"mix - fixed, {name}"] = difference(get("mix", name), get("fixed", name))
    for name in ("push_A", "push_C"):
        out[f"mix / fixed, {name}"] = ratio(get("mix", name), get("fixed", name))
    return out


# ---------------- sentences (section 10) and curves (section 7)

def sentences(per_line, lines, comparisons):
    def average(name):
        return mean(per_line["mix"][line][STEP][name] for line in lines)

    lows = [comparisons[f"fixed: untrained - trained, {name}"]["low"] for name in ("far", "reading")]
    gain, baits = average("accept_D") - average("accept_C"), average("bait_D") - average("bait_C")
    lost = 1 - average("accept_D")
    return {"reads_less_in_general": all(low is not None and low > 0 for low in lows),
            "may_be_copying": gain > 0 and baits >= gain / 2,
            "own_scrambled_answers": lost > 0 and average("corr_own_D") >= lost / 2,
            "limited_by_the_floor": average("accept_D") < Fraction(40, 100)}


def curves_of_line(path, stored):
    """{test/position/group/curve: values}: the cells of the file, weighted by their number of pairs."""
    cells = defaultdict(list)
    for name, cell in json.loads(path.read_text(encoding="utf-8")).items():
        test, where, group = name.split("/")[:3]
        for g in groups_of(group, stored):
            for curve in ("push", "old"):
                if cell["n"] and curve in cell:
                    cells[f"{test}/{where}/{g}/{curve}"].append((cell["n"], cell[curve]))
    return {name: [math.fsum(n * y for (n, _), y in zip(found, point, strict=True)) / sum(n for n, _ in found)
                   for point in zip(*(ys for _, ys in found), strict=True)] for name, found in cells.items()}


def curves(folder, lines, stored):
    found = defaultdict(list)
    for line in lines:
        for name, ys in curves_of_line(folder / line / f"depth-{STEP}.json", stored).items():
            found[name].append(ys)
    return {name: [statistics.fmean(point) for point in zip(*many, strict=True)] for name, many in found.items()}


# ---------------- everything together

def plain(x):
    """Fractions as ordinary numbers, for JSON."""
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items()}
    if isinstance(x, list):
        return [plain(v) for v in x]
    return float(x) if isinstance(x, Fraction) else x


def analyse(data, runs, least, lines):
    data, runs = Path(data), Path(runs)
    per_line = {arm: {} for arm in STORED}
    for name in lines:
        line = Line(data / name)
        per_line["fixed"][name] = {step: line.numbers(runs / "fixed" / name, step, STORED["fixed"]) for step in (UNTRAINED, STEP)}
        per_line["mix"][name] = {STEP: line.numbers(runs / "mix" / name, STEP, STORED["mix"])}
    comparisons = compare(per_line, lines)
    fixed = {name: per_line["fixed"][name][STEP] for name in lines}
    return plain({
        "per_line": per_line,
        "comparisons": comparisons,
        "decision": decision(list(fixed.values()), least) | single_ratios(fixed) if len(lines) > 1 else None,
        "sentences": sentences(per_line, lines, comparisons),
        "curves": {arm: curves(runs / arm, lines, stored) for arm, stored in STORED.items()}})


def line_names(data, chosen):
    return chosen or sorted(folder.name for folder in Path(data).iterdir() if folder.is_dir())


def describe(found):
    if not found:
        return "one line: no decision"
    far = found["most_distant"]
    return found["verdict"] + (f"\nmost distant line: {far['line']}, {far['times_the_others']:.2f} times the others" if far else "")


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    data, runs, least, out, *chosen = sys.argv[1:]
    result = analyse(data, runs, float(least), line_names(data, chosen))
    Path(out).write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(describe(result["decision"]))


if __name__ == "__main__":
    main()
