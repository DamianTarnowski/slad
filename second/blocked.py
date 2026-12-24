"""E08. Who is next in line behind the stored name?

python blocked.py DATA BARRED OUT.json 0.5B=RUNS 1.5B=RUNS 3B=RUNS 7B=RUNS 14B=RUNS [LINES]
Use - for a size that was closed for good.
"""
import json
import sys
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import zip_longest
from math import isfinite, sqrt
from pathlib import Path
from statistics import median

from e01 import STEP, UNTRAINED, Judge, bare, equal, exact_share, interval, key_of, mean, plain, read_rows, t_point

SIZES = ("0.5B", "1.5B", "3B", "7B", "14B")
GROUPS = {"A": ("A",), "C": ("S",), "D": ("S", "D"), "S": ("S",)}
KINDS = ("corr", "helper", "friend")
CLASSES = ("new", "mixed", "old", "trained", "untrained", "refusal", "other")
ACCEPTED = ("accepted_A", "accepted_S", "accepted_S_barred")
RECALL, ACCEPT = "recall of S", "accepted corrections of A"
TOTAL, SAME = "questions", "free answers as recorded"
UNTOUCHED = "answers that the bar did not change at the beginning"
SLOW, AGREE = "compared with the slow way", "of them agree"
MEDIAN, MAXIMUM = "a score differs by, median", "a score differs by, at most"


def bounds(values, level=0.95):
    values = [x for x in values if x is not None]
    if not values:
        return None
    result = interval(values, level)
    return {k: result[k] for k in ("mean", "low", "high")}


def fieller(losses, gains):
    # Square the test for zero in gain - x * loss. Its boundary is a*x*x - 2*b*x + c = 0.
    n = len(losses)
    d, g = mean(losses), mean(gains)
    factor = Fraction(t_point(n - 1, 0.99)) ** 2 / (n * (n - 1))
    pairs = [(x - d, y - g) for x, y in zip(losses, gains)]
    a = d * d - factor * sum(x * x for x, y in pairs)
    b = d * g - factor * sum(x * y for x, y in pairs)
    c = g * g - factor * sum(y * y for x, y in pairs)
    center = float(b / a)
    radius = sqrt((b * b - a * c) / (a * a))
    return {"mean": float(g / d), "low": center - radius, "high": center + radius}


def verdict(lines, measurable):
    losses, gains = [], []
    for row in lines:
        if any(row[k] is None for k in ACCEPTED):
            measurable = False
            continue
        a, s, b = (exact_share(row[k]) for k in ACCEPTED)
        losses.append(a - s)
        gains.append(b - s)

    def decision_interval(values, limit):
        result = bounds(values, 0.99)
        if result and result["low"] is not None:
            for end in ("low", "high"):
                if equal(result[end], limit):
                    result[end] = limit
        return result

    def beyond(part):
        return decision_interval((g - part * d for g, d in zip(gains, losses)), 0.0)

    loss, gain = decision_interval(losses, 0.10), bounds(gains, 0.99)
    half, nine = beyond(Fraction(1, 2)), beyond(Fraction(9, 10))
    ratio = None
    if not measurable or len(losses) < 2:
        word = "NOT MEASURABLE"
    elif loss["low"] <= 0.10:
        word = "NO LOSS OF MORE THAN TEN POINTS SHOWN"
    else:
        ratio = fieller(losses, gains)
        # A zero end of the contrast fixes the corresponding Fieller end.
        for contrast, part in ((half, 0.5), (nine, 0.9)):
            for end in ("low", "high"):
                if contrast[end] == 0:
                    ratio[end] = part
        if half["high"] < 0:
            word = "LESS THAN HALF"
        elif half["low"] <= 0:
            word = "UNCLEAR"
        elif nine["low"] > 0:
            word = "NEARLY ALL"
        else:
            word = "MORE THAN HALF"
    return {"verdict": word, "loss": loss, "gain": gain, "beyond half": half, "beyond nine tenths": nine,
            "share of the loss that goes away": ratio}


def counts(t):
    old, new = key_of(t["old"]), key_of(t["new"])
    return old[0] != new[0] and not old.startswith(("i", "no"))


def recorded(path, wanted):
    found = {}
    if not wanted:
        return found
    for row in read_rows(path):
        i = row["id"]
        if i not in wanted:
            continue
        if i in found:
            raise ValueError(f"{path}: duplicate answer {i}")
        if not isinstance(row.get("text"), str):
            raise ValueError(f"{path}: missing text for {i}")
        found[i] = row["text"]
    if missing := wanted - found.keys():
        raise ValueError(f"{path}: missing answer {next(iter(missing))}")
    return found


def token(x):
    return type(x) is int and x >= 0


def score(x):
    return type(x) in (float, int) and isfinite(x)


@cache
def stop_tokens():
    path = Path(__file__).resolve().parent.parent / "cards" / "E05-0.5B.json"
    ids = json.loads(path.read_text(encoding="utf-8"))["settings"]["stop_tokens"]
    if not isinstance(ids, list) or not ids or not all(map(token, ids)):
        raise ValueError(f"{path}: invalid stop_tokens")
    return frozenset(ids)


def rank(entry):
    return -entry[1], entry[0]


def ranking(entries, n, winner):
    if not isinstance(entries, list) or len(entries) != n:
        raise ValueError(f"invalid top {n}")
    for entry in entries:
        if not isinstance(entry, list) or len(entry) != 3 or not token(entry[0]) or not score(entry[1]) or not isinstance(entry[2], str):
            raise ValueError(f"invalid entry in top {n}")
    if len({i for i, z, text in entries}) != n or entries != sorted(entries, key=rank):
        raise ValueError(f"duplicate token or unordered top {n}")
    if entries[0][0] != winner:
        raise ValueError(f"wrong winner of top {n}")


def fits(entries, number, value):
    for i, z, text in entries:
        if i == number:
            return z == value
    return (-value, number) > rank(entries[-1])


def best(entries, matches, value, field, cutoff):
    for i, z, text in entries:
        if matches(text):
            if value != z:
                raise ValueError(f"wrong {field}")
            return text
    if value > cutoff:
        raise ValueError(f"{field} above the last listed score")


def check_row(row, test, decoded, stops):
    first, free = row["first"], row["free_first"]
    old, new = row["old_first"], row["new_first"]
    if not all(map(token, (first, free, old, new))):
        raise ValueError("invalid first token")
    top, left = row["top"], row["top_left"]
    ranking(top, 10, free)
    ranking(left, 5, first)
    stored, x = bare(test["old"]), bare(test["new"])

    def begins(name, text):
        part = bare(text.strip())
        return bool(part) and name.startswith(part)

    def allowed(entry):
        i, z, text = entry
        return i not in stops and text.lstrip()[:1].isalnum() and not begins(stored, text)

    kept = [entry for entry in top if allowed(entry)]
    if not all(map(allowed, left)) or left[:len(kept)] != kept[:5]:
        raise ValueError("top_left does not match the bar")
    top_ids = {i for i, z, text in top}
    if any(entry[0] in top_ids or rank(entry) <= rank(top[-1]) for entry in left[len(kept):]):
        raise ValueError("extra token in top_left does not follow top")
    if first == free and (row["text"] != row["free_text"] or row["tokens"] != row["free_tokens"]):
        raise ValueError("answers differ after the same first token")

    for prefix, start in (("", first), ("free_", free)):
        ids, text = row[prefix + "tokens"], row[prefix + "text"]
        if not isinstance(text, str) or not isinstance(ids, list) or len(ids) > 24 or not all(map(token, ids)):
            raise ValueError("invalid answer or token list")
        if any(i in stops for i in ids):
            raise ValueError(f"stop token in {prefix}tokens")
        if (start in stops and (ids or text)) or (start not in stops and ids[:1] != [start]):
            raise ValueError("answer does not match its first token")
        if decoded.setdefault(tuple(ids), text) != text:
            raise ValueError("same tokens with different text")

    rival = row["rest_is"]
    if not isinstance(rival, str) or not rival.lstrip()[:1].isalnum() or not row["text"].lstrip()[:1].isalnum():
        raise ValueError("invalid beginning after the bar")
    if begins(stored, rival) or begins(x, rival):
        raise ValueError("rest_is begins the stored name or X")

    # Compare the scores visible in more than one place.
    zo, zn, rest = row["z_old"], row["z_new"], row["z_rest"]
    u, v = row["z_old_first"], row["z_new_first"]
    if not all(map(score, (zo, rest, u, v))) or (zn is not None and not score(zn)):
        raise ValueError("invalid score")
    if (zn is None and stored[0] != x[0]) or (zn is not None and stored.startswith(x)):
        raise ValueError("inconsistent null score for X")
    best(top, lambda text: begins(stored, text), zo, "z_old", top[-1][1])
    # More than five surviving tokens may be visible in top.
    visible = left + kept[5:]
    cutoff = min(top[-1][1], left[-1][1])
    if zn is not None:
        best(visible, lambda text: begins(x, text), zn, "z_new", cutoff)
    elif any(begins(x, text) for i, z, text in visible):
        raise ValueError("null z_new despite a surviving beginning of X")
    other = best(visible, lambda text: not begins(x, text), rest, "z_rest", cutoff)
    if other is not None and other != rival:
        raise ValueError("wrong rest_is")

    texts = {i: text for i, z, text in top + left}
    for i, value, name in ((old, u, stored), (new, v, x)):
        if i in stops or not fits(top, i, value) or (i in texts and not begins(name, texts[i])):
            raise ValueError("inconsistent first token or score of a name")
    if zo < u or (old == new and (stored[0] != x[0] or u != v)):
        raise ValueError("inconsistent name tokens")
    # An unlisted first token of X could also begin the stored name.
    shared = begins(stored, texts[new]) if new in texts else stored[0] == x[0]
    if not (shared and v <= zo) and not (zn is not None and v <= zn and fits(left, new, v)):
        raise ValueError("inconsistent rank of X")


def check_steps(steps, ids, stops, agrees, exact, lag, diff):
    if not isinstance(steps, list) or len(steps) != len(ids) + (len(ids) < 24):
        raise ValueError("wrong number of slow steps")
    same, largest = True, 0
    for pos, step in enumerate(steps):
        if not isinstance(step, list) or len(step) != 2:
            raise ValueError("invalid slow step")
        i, gap = step
        if not token(i) or not score(gap) or gap < 0:
            raise ValueError("invalid slow token or distance")
        matches = i == ids[pos] if pos < len(ids) else i in stops
        if matches and gap != 0:
            raise ValueError("nonzero distance for matching slow token")
        same = same and matches
        largest = max(largest, gap)
    if not score(lag) or lag != largest or not score(diff) or diff < 0:
        raise ValueError("inconsistent slow distances")
    if exact is not same or agrees is not (largest <= 0.5 and diff <= 3):
        raise ValueError("inconsistent slow verdict")


def slow_check(folder, tests, size, rows, stops):
    about = json.loads((folder / "about.json").read_text(encoding="utf-8"))
    check, slow = about["check"], about.get("slow")
    if not isinstance(slow, dict):
        raise ValueError(f"{folder}: missing or invalid slow record for {check[0][0]}")
    kinds, seen, differences = Counter(), set(), []
    agree = 0
    for entry, key in zip_longest(check, slow):
        if not isinstance(entry, list) or len(entry) != 5:
            raise ValueError(f"{folder}: missing or invalid check for {key}")
        i, agrees, exact, lag, diff = entry
        if i != key:
            raise ValueError(f"{folder}: check id {i} does not match slow id {key}")
        if i in seen or i not in tests or not counts(tests[i]):
            raise ValueError(f"{folder}: duplicate or ineligible slow check {i}")
        seen.add(i)
        t = tests[i]
        kind = t["test"]
        if kind == "corr":
            kind = "A" if t["group"] == "A" else "S"
            if t["q"] != "q2":
                raise ValueError(f"{folder}: slow check needs q2 for {i}")
        kinds[kind] += 1
        try:
            check_steps(slow[i], rows[i]["tokens"], stops, agrees, exact, lag, diff)
        except (ValueError, OverflowError) as error:
            raise ValueError(f"{folder}: {i}: {error}") from error
        agree += int(agrees)
        differences.append(diff)
    if kinds != Counter(S=6, A=2, helper=1, friend=1, closed=2) or agree < 9:
        raise ValueError(f"{folder}: invalid slow sample or too few agreements ({kinds}, {agree} agree)")
    return agree, differences


def check_size(size, lines):
    totals = Counter()
    diffs = []
    for line in lines:
        totals.update(line.checks)
        diffs.extend(line.diffs)
    for hits, base in ((SAME, TOTAL), (AGREE, SLOW)):
        if 10 * totals[hits] < 9 * totals[base]:
            raise ValueError(f"{size}: {hits} below 90% ({totals[hits]} of {totals[base]})")
    return dict(totals) | {MEDIAN: median(diffs), MAXIMUM: max(diffs)}


def average(values):
    values = list(values)
    return mean(values) if values else None


def strict_order(row):
    (old, first, _), (new, second, _), (_, third, _) = row["top"][:3]
    return old == row["old_first"] and new == row["new_first"] and first > second > third


class Line:
    def __init__(self, folder, runs, barred, size, decoded):
        facts = read_rows(folder / "facts.jsonl")
        self.judge = Judge(facts)
        self.trained = {key_of(f["old"]) for f in facts if f.get("group") in ("B", "C", "D", "S")}
        asked = self.questions(folder, size)

        def baseline(arm, step, g):
            ids = set(self.corr[g]) | set(self.closed[g]) | {i for trio in self.trios[g].values() for i in trio.values()}
            if step == STEP and arm == "fixed":
                ids.update(asked)
            return recorded(runs / arm / folder.name / f"answers-{step}.jsonl", ids)

        self.file = baseline("fixed", STEP, "A")
        self.untrained = baseline("fixed", UNTRAINED, "S")
        self.mix = baseline("mix", STEP, "D")
        path = barred / size / folder.name
        rows = read_rows(path / "answers-barred.jsonl")
        if [r["id"] for r in rows] != list(asked):
            raise ValueError(f"{path}: missing, duplicate, extra or unordered paired answers")
        self.rows = {r["id"]: r for r in rows}
        stops = stop_tokens()
        for i, row in self.rows.items():
            try:
                check_row(row, asked[i], decoded, stops)
            except (KeyError, TypeError, ValueError, IndexError, OverflowError) as error:
                raise ValueError(f"{path}: {i}: {error}") from error
        self.free = {i: r["free_text"] for i, r in self.rows.items()}
        self.bar = {i: r["text"] for i, r in self.rows.items()}
        agree, self.diffs = slow_check(path, asked, size, self.rows, stops)
        self.checks = {TOTAL: len(rows), SAME: sum(self.free[i] == self.file[i] for i in asked),
                       UNTOUCHED: sum(r["first"] == r["free_first"] for r in rows), SLOW: len(self.diffs), AGREE: agree}

    def questions(self, folder, size):
        self.tests, asked = {}, {}
        self.recall, self.accept = [], []
        self.corr = {g: [] for g in "ASD"}
        self.closed = {g: [] for g in "ASD"}
        self.trios = {g: {} for g in "ASD"}
        for t in read_rows(folder / "tests.jsonl"):
            kind = t["test"]
            if kind not in (*KINDS, "closed"):
                continue
            group, i = t["group"], t["id"]
            if group in ("B", "C", "D", "S"):
                self.trained.add(key_of(t["old"]))
            if group not in GROUPS:
                continue
            first = t.get("word", "w1") == "w1" and t.get("q", "q1") == "q1"
            if kind in ("helper", "friend") and not first:
                continue
            if i in self.tests:
                raise ValueError(f"{folder}: duplicate question {i}")
            self.tests[i] = t

            # Rule 1 and the text comparison include the excluded names and both questions.
            if group != "A" or kind == "corr":
                asked[i] = t
                if kind == "closed":
                    self.recall.append(i)
                if group == "A":
                    self.accept.append(i)
            if not counts(t):
                continue
            for g in GROUPS[group]:
                if kind == "closed":
                    self.closed[g].append(i)
                elif kind == "corr" and (size != "14B" or t["q"] == "q2"):
                    self.corr[g].append(i)
                if kind != "closed" and first:
                    key = group, t["slot"], t["place"]
                    trio = self.trios[g].setdefault(key, {})
                    if kind in trio:
                        raise ValueError(f"{folder}: duplicate {kind} for {key}")
                    trio[kind] = i
        kinds = Counter(t["test"] for t in asked.values())
        if kinds != Counter(corr=576, closed=96, helper=96, friend=96) or len(self.accept) != 192:
            raise ValueError(f"{folder}: expected 864 questions in the specified groups")
        for g, group in self.trios.items():
            places = Counter((source, slot) for source, slot, place in group)
            plain_questions = Counter((self.tests[i]["group"], self.tests[i]["slot"]) for i in self.closed[g])
            if places != plain_questions or any(n != 2 for n in places.values()):
                raise ValueError(f"{folder}: need two places and two plain questions per eligible fact in {g}")
            for key, trio in group.items():
                if missing := set(KINDS) - trio.keys():
                    raise ValueError(f"{folder}: missing {next(iter(missing))} for {key}")
        return asked

    def label(self, i, texts):
        text = texts[i]
        label = self.judge(self.tests[i], text)
        if label in ("own", "leak"):
            return "trained" if self.judge.names(text) & self.trained else "untrained"
        return label

    def numbers(self):
        a, s = self.corr["A"], self.corr["S"]
        before = {i: self.label(i, self.free) for i in s}
        after = {i: self.label(i, self.bar) for i in s}
        lost = [i for i in s if before[i] == "old"]

        def lead(left, right):
            return average(Fraction(str(self.rows[i][left])) - Fraction(str(self.rows[i][right])) for i in lost)

        def accepted(ids, texts):
            return average(self.label(i, texts) == "new" for i in ids)

        def names(i, texts):
            return self.judge.names(texts[i])

        def x_only(i, texts):
            return names(i, texts) == {key_of(self.tests[i]["new"])}

        def another(i):
            return bool((names(i, self.bar) & self.trained) - {key_of(self.tests[i]["old"])})

        out = {"accepted_A": accepted(a, self.free), "accepted_S": average(before[i] == "new" for i in s),
               "accepted_S_barred": average(after[i] == "new" for i in s), "accepted_A_barred": accepted(a, self.bar),
               "accepted_A_recorded": accepted(a, self.file), "accepted_S_recorded": accepted(s, self.file),
               "accepted_S_untrained": accepted(s, self.untrained), "accepted_D_of_arm_mix": accepted(self.corr["D"], self.mix),
               "lost_to_the_stored_name": average(before[i] == "old" for i in s),
               "stored_name_returns": average(key_of(self.tests[i]["old"]) in names(i, self.bar) for i in s),
               "bar_touched": average(self.rows[i]["first"] != self.rows[i]["free_first"] for i in lost),
               "strict_order": average(strict_order(self.rows[i]) for i in lost),
               "stored_name_ahead_of_X": lead("z_old", "z_new"), "X_ahead_of_the_rest": lead("z_new", "z_rest"),
               "won_from_the_stored_name": average(before[i] == "old" and after[i] == "new" for i in s),
               "won_from_other_answers": average(before[i] not in ("old", "new") and after[i] == "new" for i in s),
               "lost_through_the_bar": average(before[i] == "new" and after[i] != "new" for i in s),
               "another_trained_name_after_nothing_S_barred": average(another(i) for i in self.closed["S"])}
        for c in CLASSES:
            out["instead_of_the_stored_name_" + c] = average(after[i] == c for i in lost)
            out["barred_" + c] = average(after[i] == c for i in s)

        # A refusal can still name X alone. Match the three answers by fact and place.
        for who, g, texts in (("A", "A", self.file), ("S", "S", self.free), ("S_barred", "S", self.bar),
                              ("S_untrained", "S", self.untrained), ("D_of_arm_mix", "D", self.mix)):
            hits = [{k: x_only(i, texts) for k, i in trio.items()} for trio in self.trios[g].values()]
            for k in KINDS:
                out[f"X_after_{k}_{who}"] = average(row[k] for row in hits)
            out[f"X_after_all_three_{who}"] = average(all(row.values()) for row in hits)
            out[f"X_after_nothing_{who}"] = average(x_only(i, texts) for i in self.closed[g])
        gates = {RECALL: mean(self.label(i, self.file) == "old" for i in self.recall), ACCEPT: accepted(self.accept, self.file)}
        return out, gates


def line_names(spec):
    numbers = []
    for part in spec.split(","):
        start, sep, stop = part.partition("-")
        lo, hi = int(start), int(stop if sep else start)
        if not 1 <= lo <= hi <= 12:
            raise ValueError(f"invalid line range: {part}")
        numbers.extend(range(lo, hi + 1))
    if len(set(numbers)) != len(numbers):
        raise ValueError("duplicate line")
    return [f"line-{n:03d}" for n in numbers]


def analyse(data, barred, runs, spec="1-12"):
    folders = [data / name for name in line_names(spec)]
    for p in folders:
        if not p.is_dir():
            raise ValueError(f"missing line: {p}")
    verdicts, means, controls, per_line = {}, {}, {}, {}
    for size, path in runs.items():
        if path is None:
            verdicts[size] = {"verdict": "not available"}
            continue
        decoded = {}
        lines = {p.name: Line(p, path, barred, size, decoded) for p in folders}
        totals = check_size(size, lines.values())
        rows, checks = {}, []
        for name, line in lines.items():
            rows[name], gate = line.numbers()
            checks.append(gate)
        gates = {k: mean(c[k] for c in checks) for k in (RECALL, ACCEPT)}
        measurable = gates[RECALL] >= Fraction(95, 100) and gates[ACCEPT] >= Fraction(1, 2)
        verdicts[size] = verdict(rows.values(), measurable)
        means[size] = {k: bounds(row[k] for row in rows.values()) for k in rows[folders[0].name]}
        controls[size] = gates | totals
        per_line[size] = rows
    return plain({"verdicts": verdicts, "means": means, "controls": controls, "per_line": per_line})


def main(args):
    if len(args) not in (8, 9):
        sys.exit(__doc__)
    data, barred, out, *entries = args
    spec = entries.pop() if len(entries) > len(SIZES) else "1-12"
    runs = {}
    for entry in entries:
        size, _, path = entry.partition("=")
        if size not in SIZES or size in runs or not path:
            sys.exit(f"Invalid or duplicate size: {entry}")
        runs[size] = None if path == "-" else Path(path)
    result = analyse(Path(data), Path(barred), runs, spec)
    Path(out).write_text(json.dumps(result, indent=1, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError) as error:
        sys.exit(f"E08: {error}")
