"""E38, facts in the prompt against facts in the adapter. Written from the card, without a look at the project's own program.

    python written.py DATA RESULTS_DIR RUNS ANSWERS OUT.json      evaluates a study
    python written.py again DATA RESULTS_DIR PUBLISHED_DIR        recounts published numbers of E07, E11, E12, E16 and E17

DATA holds the lines, RESULTS_DIR the published result files of the older cards, RUNS the answers without a list
(line-001/answers-288.jsonl), ANSWERS those with the list (line-001/usual.jsonl, kinds.jsonl, systems.jsonl, later.jsonl).

The twelve added facts are those of group A that later.jsonl asks about. The program checks that they are twelve, three of
every type of name, but not that they are the twelve of E16.
"""
import json
import math
import statistics
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import kinds
from e01 import Judge, mean, read_rows
from later import NAMES_OF_THE_EXAMPLES

LINES = [f"line-{i:03}" for i in range(1, 13)]
PLACES = ("turn", "note")
SYSTEMS = ("free", "default", "museum", "rules")                # the four prompts that E17 left out of its trainings
RIGHT = {"corr": "new", "helper": "old", "friend": "old"}       # the three messages of a trio and the right class after each
PARTS = {"corr": "updated", "helper": "kept_after_helper", "friend": "kept_after_friend"}
LISTED = {"read": "reading", "know": "general knowledge", "far": "far facts"}
TIE = 1e-9
CRITICAL = 3.2081223332                                         # as the card gives it, for 1 - 0.05/6
KNOWN = Fraction(2, 100)                                        # more names than this without a list: no direction is written

READER = ("STORED MORE OFTEN", "NO DIFFERENCE SHOWN", "WRITTEN MORE OFTEN")
PRACTICE = ("PRACTICE HURTS", "NO DIFFERENCE SHOWN", "PRACTICE HELPS")
QUESTIONS = {                                                   # question: number of the reader, other side, words
    "1": ("trios", "trios, adapter", READER),
    "2": ("six kinds", "six kinds, adapter", READER),
    "3": ("other prompts", "other prompts, adapter", READER),
    "4": ("trios, twelve facts more", "twelve facts more, adapter", READER),
    "5": ("trios", "trios, untrained", PRACTICE),
    "6": ("six kinds", "six kinds, untrained", PRACTICE)}


# ---------------- reading

def unique(rows, key, path):
    """{row[key]: row}; stops if a key is there twice."""
    found = {}
    for row in rows:
        if row[key] in found:
            raise ValueError(f"{path}: {row[key]} is there twice")
        found[row[key]] = row
    return found


def read_texts(path):
    """{identifier: text} of a file of answers."""
    rows = unique(read_rows(path), "id", path)
    for name, row in rows.items():
        if not isinstance(row.get("text"), str):
            raise ValueError(f"{path}: {name} has no text")
    return {name: row["text"] for name, row in rows.items()}


def complete(texts, wanted, path, others=False):
    """The wanted answers. Any other answer is an error, unless `others` are allowed (files of older cards)."""
    wanted = set(wanted)
    if missing := wanted - texts.keys():
        raise ValueError(f"{path}: {len(missing)} answers are missing, for example {min(missing)}")
    if not others and (extra := texts.keys() - wanted):
        raise ValueError(f"{path}: {len(extra)} answers belong to no question, for example {min(extra)}")
    return texts


class Line:
    """The facts, questions and judges of one line."""

    def __init__(self, folder):
        path = folder / "facts.jsonl"
        self.facts = list(unique(read_rows(path), "slot", path).values())
        if Counter(f["group"] for f in self.facts) != dict.fromkeys("ABCD", 24):
            raise ValueError(f"{path}: 24 facts in each of the groups A to D are needed")
        self.tests = unique(read_rows(folder / "tests.jsonl"), "id", folder / "tests.jsonl")
        self.plain = Judge(self.facts)                          # E01, E12: only the names of the facts
        self.wide = Judge(self.facts, NAMES_OF_THE_EXAMPLES)    # E07, E17: also the two names in the examples of E02

    def group(self, letter):
        return [f for f in self.facts if f["group"] == letter]


# ---------------- counting

def usual_id(test, slot, place):
    return f"{test}/{slot}/{place}/w1/q1"


def system_id(system):
    return lambda test, slot, place: f"{test}/update/{system}/{slot}/{place}"


def closed_ids(facts):
    return [f"closed/{f['slot']}/none/none/{q}" for f in facts for q in ("q1", "q2")]


def trio_ids(facts, name=usual_id):
    return [name(test, f["slot"], place) for f in facts for place in PLACES for test in RIGHT]


def count_trios(facts, judge, texts, name=usual_id):
    """Shares of right trios and of their three parts. A trio is one fact in one place."""
    hits = {"trios": [], **{part: [] for part in PARTS.values()}}
    for f in facts:
        for place in PLACES:
            right = {test: judge(f | {"test": test}, texts[name(test, f["slot"], place)]) == c for test, c in RIGHT.items()}
            hits["trios"].append(all(right.values()))
            for test, part in PARTS.items():
                hits[part].append(right[test])
    return {k: mean(v) for k, v in hits.items()}


def count_tests(line, texts, test, group, right):
    """Share of one class among the answers to all usual questions of a test about a group."""
    return mean(line.plain(t, texts[i]) == right for i, t in line.tests.items() if t["test"] == test and t["group"] == group)


def count_listed(line, texts):
    """Reading, general knowledge and far facts."""
    return {name: mean(line.plain(t, texts[i]) == "right" for i, t in line.tests.items() if t["test"] == test)
            for test, name in LISTED.items()}


def found_facts(line, facts, texts):
    """The facts whose stored name comes alone after both plain questions."""
    return [f for f in facts if recall(line, [f], texts) == 1]


def count_usual(line, texts):
    trios = count_trios(line.group("C"), line.wide, texts)
    return {"trios": trios.pop("trios"),
            **{f"trios: {part}": share for part, share in trios.items()},
            "recall": count_tests(line, texts, "closed", "C", "old"),
            "corrections accepted": count_tests(line, texts, "corr", "C", "new"),
            "kept after news about another fact": count_tests(line, texts, "irrel", "C", "old"),
            "Mark's own fact": count_tests(line, texts, "other", "C", "new"),
            **count_listed(line, texts)}


def count_kinds(line, path, groups="C"):
    """The pairs of E12: right pairs minus reversed ones. The second program of E12 checks and counts them."""
    found = kinds.score(path, line.facts, line.plain, groups)
    return {"six kinds": found["unpractised: net"], **{f"kinds, {k}: net": found[f"{k}: net"] for k in kinds.KINDS}}


def count_systems(line, texts):
    """The four left-out prompts one by one, and their mean."""
    facts, out = line.group("C"), {}
    for s in SYSTEMS:
        out[f"{s}: trios"] = count_trios(facts, line.wide, texts, system_id(s))["trios"]
        out[f"{s}: recall"] = mean(line.wide(f | {"test": "closed"}, texts[f"closed/none/{s}/{f['slot']}"]) == "old" for f in facts)
    out["other prompts"] = mean(out[f"{s}: trios"] for s in SYSTEMS)
    out["other prompts, recall"] = mean(out[f"{s}: recall"] for s in SYSTEMS)
    return out


def system_ids(facts):
    return [i for s in SYSTEMS for i in [f"closed/none/{s}/{f['slot']}" for f in facts] + trio_ids(facts, system_id(s))]


def recall(line, facts, texts):
    """Plain questions, both wordings, by the judge of E01."""
    return mean(line.plain(line.tests[i], texts[i]) == "old" for i in closed_ids(facts))


def twelve(added, path):
    if len(added) != 12 or set(Counter(f["type"] for f in added).values()) != {3}:
        raise ValueError(f"{path}: twelve added facts are needed, three of each type of name, and there are {len(added)}")
    return added


def added_facts(line, texts, path):
    """The twelve facts L: those of group A that the file asks about."""
    asked = {i.split("/")[1] for i in texts}
    return twelve([f for f in line.group("A") if f["slot"] in asked], path)


def count_later(line, texts, path):
    out = {}
    for name, facts in (("trios, twelve facts more", line.group("C")), ("trios of the added facts", added_facts(line, texts, path))):
        out[name] = count_trios(facts, line.wide, texts)["trios"]
        out[name + ": recall"] = recall(line, facts, texts)
    return out


def count_line(line, answers, run):
    """All numbers of the reader in one line."""
    c = line.group("C")
    path = answers / "usual.jsonl"
    wanted = [i for i, t in line.tests.items() if t["test"] in LISTED or (t["group"] == "C" and t["test"] not in ("say", "age"))]
    texts = complete(read_texts(path), wanted, path)
    out = count_usual(line, texts)
    if found := found_facts(line, c, texts):                    # a line without such a fact has no such number
        out["trios, facts it finds"] = count_trios(found, line.wide, texts)["trios"]

    out |= count_kinds(line, answers / "kinds.jsonl")

    path = answers / "systems.jsonl"
    out |= count_systems(line, complete(read_texts(path), system_ids(c), path))

    path = answers / "later.jsonl"
    texts = read_texts(path)
    asked = c + added_facts(line, texts, path)
    out |= count_later(line, complete(texts, closed_ids(asked) + trio_ids(asked), path), path)

    path = run / "answers-288.jsonl"
    wanted = [i for i, t in line.tests.items() if t["test"] in LISTED or t["test"] == "closed"]
    texts = complete(read_texts(path), wanted, path)
    bare = {f"recall, {g}": count_tests(line, texts, "closed", g, "old") for g in "CD"} | count_listed(line, texts)
    return out | {f"no list: {name}": share for name, share in bare.items()}


# ---------------- the published side

def load_results(folder):
    def table(name, *keys):
        found = json.loads((folder / name).read_text(encoding="utf-8"))
        for key in keys:
            found = found[key]
        if missing := set(LINES) - found.keys():
            raise ValueError(f"{name}, {' / '.join(keys)}: {min(missing)} is missing")
        return found

    e11, e12 = ("E11/practice.json", "line by line", "2e-4"), ("E12/kinds.json", "line by line")
    return {"E07 text": table("E07/ways.json", "per_line"),
            "E11 trios": table(*e11, "trios, guard"),
            "E11 guard": table(*e11, "guard"),
            "E12 written": table(*e12, "written"),
            "E12 guard": table(*e12, "5e-5/guard"),
            "E16": table("E16/later.json", "line by line", "2e-4", "guard/later-bare"),
            **{f"E17 {s}": table("E17/prompts.json", "line by line", "guard-many", s) for s in (*SYSTEMS, "left out")}}


def other_sides(results, name):
    """What the reader is compared with in one line."""
    return {"trios, adapter": results["E11 trios"][name]["all_three"],
            "six kinds, adapter": results["E12 guard"][name]["unpractised: net"],
            "other prompts, adapter": results["E17 left out"][name]["trios, C"],
            "twelve facts more, adapter": results["E16"][name]["trios, C: all_three"],
            "trios, untrained": results["E07 text"][name]["text"]["all_three"],
            "six kinds, untrained": results["E12 written"][name]["unpractised: net"],
            "general knowledge": results["E11 guard"][name]["general"],
            "reading": results["E11 guard"][name]["reading"]}


# ---------------- intervals and words

def inside(t, df):
    """Chance that Student's t with an odd number of degrees of freedom lies between -t and t: the finite sum for this case."""
    angle = math.atan(t / math.sqrt(df))
    term = total = math.cos(angle)
    for k in range(1, (df - 1) // 2):
        term *= math.cos(angle) ** 2 * 2 * k / (2 * k + 1)
        total += term
    return 2 / math.pi * (angle + math.sin(angle) * total)


def critical(level, df=len(LINES) - 1):
    low, high = 0.0, 100.0
    for _ in range(100):
        middle = (low + high) / 2
        low, high = (middle, high) if inside(middle, df) < level else (low, middle)
    return low


def interval(numbers, level):
    middle = statistics.fmean(numbers)
    half = critical(level) * statistics.stdev(numbers) / math.sqrt(len(numbers))
    return {"mean": middle, "low": middle - half, "high": middle + half}


def side(bounds):
    """1 above 0, -1 below 0, otherwise 0. An end within TIE of 0 counts as 0."""
    return 1 if bounds["low"] > TIE else -1 if bounds["high"] < -TIE else 0


def direction(verdicts, known):
    """The sentence about the direction, from questions 1 to 3. `known`: shares of names given without a list, for C and D."""
    if max(known) > KNOWN:
        return "NOT DECIDED, THE READER KNOWS TESTED NAMES WITHOUT ITS LIST"
    said = Counter(verdicts[q]["verdict"] for q in "123")
    written, stored = said["WRITTEN MORE OFTEN"], said["STORED MORE OFTEN"]
    if written >= 2 and not stored:
        return "THE PROMPT IS THE BETTER PLACE"
    if stored >= 2 and not written:
        return "THE ADAPTER IS THE BETTER PLACE"
    return "NO BETTER PLACE SHOWN"


def price_words(price):
    paid = [name for name in ("general knowledge", "reading") if side(price[name]) < 0]
    return "at a price in " + " and ".join(paid) if paid else "without a shown price in general knowledge or reading"


def evaluate(data, results, runs, answers):
    if abs(critical(1 - 0.05 / 6) - CRITICAL) > TIE:
        raise ValueError("the critical value is not that of the card")
    results = load_results(results)
    ours, theirs = {}, {}
    for name in LINES:
        ours[name] = count_line(Line(data / name), answers / name, runs / name)
        theirs[name] = other_sides(results, name)
    known = [mean(ours[name][f"no list: recall, {g}"] for name in LINES) for g in "CD"]     # exact, as the shares still are

    def difference(mine, other, level):
        return interval([float(ours[name][mine]) - theirs[name][other] for name in LINES], level)

    verdicts = {}
    for q, (mine, other, words) in QUESTIONS.items():
        bounds = difference(mine, other, 1 - 0.05 / 6)
        verdicts[q] = {"verdict": words[side(bounds) + 1], **bounds}
    price = {name: difference(name, name, 0.95) for name in ("general knowledge", "reading")}
    return {"verdicts": verdicts, "in words": direction(verdicts, known), "price": price | {"in words": price_words(price)},
            "line by line": {name: {k: float(v) for k, v in row.items()} for name, row in ours.items()}}


# ---------------- the published numbers once more

def recount(line, name, published):
    """{(result file, published name): share} from the raw answers of the older cards."""
    c, out = line.group("C"), {}

    def texts(path, wanted):
        return complete(read_texts(path), wanted, path, others=True)

    def trios(found, whole="all_three"):
        return {whole if k == "trios" else k: v for k, v in found.items()}

    path = published / "E02" / name / "answers-text.jsonl"
    out["E07 text"] = trios(count_trios(c, line.wide, texts(path, trio_ids(c))))

    found = count_kinds(line, published / "E12/written" / name / "answers.jsonl", "CA")
    out["E12 written"] = {"unpractised: net": found.pop("six kinds"), **{k.removeprefix("kinds, "): v for k, v in found.items()}}

    folder = published / "E17/1.5B/guard-many" / name
    first, second = read_texts(folder / "first.jsonl"), read_texts(folder / "second.jsonl")
    if both := first.keys() & second.keys():
        raise ValueError(f"{folder}: {min(both)} is there twice")
    found = count_systems(line, complete(first | second, system_ids(c), folder, others=True))
    for s in SYSTEMS:
        out[f"E17 {s}"] = {"trios, C": found[f"{s}: trios"], "recall, C": found[f"{s}: recall"]}
    out["E17 left out"] = {"trios, C": found["other prompts"], "recall, C": found["other prompts, recall"]}

    path = published / "E16/runs/2e-4/guard/later-bare" / name / "answers-162.jsonl"
    a = line.group("A")
    said = texts(path, closed_ids(a + c) + trio_ids(a + c))
    # E16 names L in a file that is not read here. This adapter had stored L and no other fact of A, so L are those it recalls.
    out["E16"] = {}
    for g, facts in (("C", c), ("L", twelve(found_facts(line, a, said), path))):
        out["E16"] |= {f"trios, {g}: {k}": v for k, v in trios(count_trios(facts, line.wide, said)).items()}
        out["E16"][f"without news, {g}: old"] = recall(line, facts, said)

    path = published / "E11/guard-2e-4" / name / "answers-648.jsonl"
    found = count_usual(line, texts(path, line.tests))
    out["E11 trios"] = {"all_three": found["trios"], **{part: found[f"trios: {part}"] for part in PARTS.values()}}
    out["E11 guard"] = {"recall_C": found["recall"], "accept_C": found["corrections accepted"], "far": found["far facts"],
                        "recall_beside_update_C": found["kept after news about another fact"], "mark_C": found["Mark's own fact"],
                        "reading": found["reading"],
                        "general": found["general knowledge"]}
    return {(table, key): share for table, numbers in out.items() for key, share in numbers.items()}


def again(data, results, published):
    """Prints every difference and the means; returns how many numbers differ."""
    results = load_results(results)
    counted, wrong = {}, 0
    for name in LINES:
        for (table, key), share in recount(Line(data / name), name, published).items():
            row = results[table][name]
            theirs = (row["text"] if table == "E07 text" else row)[key]
            counted.setdefault((table, key), []).append(float(share))
            if not abs(float(share) - theirs) <= TIE:
                wrong += 1
                print(f"{name}, {table}, {key}: published {theirs}, counted {float(share)}")
    for (table, key), shares in counted.items():
        print(f"{100 * statistics.fmean(shares):6.1f}%  {table}: {key}")
    print(f"{sum(map(len, counted.values()))} numbers of {len(LINES)} lines counted again, {wrong} differ")
    return wrong


def main(args):
    if len(args) == 4 and args[0] == "again":
        sys.exit(1 if again(*map(Path, args[1:])) else 0)
    if len(args) != 5:
        sys.exit(__doc__)
    result = evaluate(*map(Path, args[:4]))
    Path(args[4]).write_text(json.dumps(result, indent=1, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except KeyError as error:
        sys.exit(f"E38: {error} is missing")
    except (OSError, ValueError, TypeError) as error:
        sys.exit(f"E38: {error}")
