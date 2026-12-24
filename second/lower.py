"""E18. A lower rate.

python second/lower.py DATA OUT.json new=RUNS old=RUNS14 [without=ARM,ARM]
python second/lower.py calibration FOLDER
"""
import json
import math
import statistics
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from types import FunctionType

import e01
import family
import practice
import selective
from dose import RECALL, TIE, location, share
from family import ARMS, BEFORE

CALIBRATION_DATA = Path(__file__).resolve().parents[1] / "example" / "calibration-data"
WALK = ("1.25e-5", "6.25e-6", "3.125e-6")
FALLBACK = "1.75e-5"
REFERENCE, REFERENCE_LINE = "2.5e-5", "line-101"  # E14's first training, made once more to check the machine; it is no rate of the walk


def calibration_line(name):
    line = selective.Line(CALIBRATION_DATA / name)
    if len(line.facts) != 96 or len(line.tests) != 2580:
        raise ValueError(f"{name}: expected 96 facts and 2580 questions")
    allowed = {t["id"] for t in line.tests if t["test"] in e01.LISTED or t.get("group") == "A"
               or (t["test"] == "closed" and t["group"] in ("B", "C"))}
    plain = [t for t in line.tests if t["test"] == "closed" and t["group"] == "C"]
    if len(allowed) != 948 or len(plain) != 48:
        raise ValueError(f"{name}: expected 948 allowed questions including 48 plain questions about C")
    return allowed, plain, e01.Judge(line.facts)


def broke_off(folder, rate):
    """The runner's own note that this training stopped at a loss or gradient that is no number."""
    note = folder / "broken.json"
    if not note.is_file():
        return False
    note = json.loads(note.read_text(encoding="utf-8"))
    if note["arm"] != "fixed" or Fraction(str(note["rate"])) != rate or "is not a finite number" not in note["words"]:
        raise ValueError(f"{folder}: this note does not explain a missing training: {note}")
    return True


def count_old(folder, allowed, plain, judge, rate):
    answers = folder / "answers-648.jsonl"
    stats = folder / "stat.json"
    # A missing answer file alone is not evidence that the training broke off.
    if not answers.exists() and broke_off(folder, rate):
        return 0
    if not answers.exists() and stats.is_file():
        loss = json.loads(stats.read_text(encoding="utf-8"))["loss"]
        if any(not math.isfinite(value) for row in loss for key, value in row.items() if key != "step"):
            return 0
    texts, _ = family.answers(answers, allowed)
    return sum(judge(t, texts[t["id"]]) == "old" for t in plain)


def choose_rate(totals):
    """Follow only the branch opened by the preceding count, even if other rates are present."""
    if not any(Fraction(r) in totals for r in (*WALK, FALLBACK)):
        return "No rate of this card is there."
    best = None
    for rate in WALK:
        if Fraction(rate) not in totals:
            return f"Calibration incomplete, missing {rate}."
        if totals[Fraction(rate)] < 94:
            break
        best = rate
    if best is None:
        if Fraction(FALLBACK) not in totals:
            return f"Calibration incomplete, missing {FALLBACK}."
        if totals[Fraction(FALLBACK)] < 94:
            return "No M. The card closes."
        best = FALLBACK
    return f"M = {best}"


def calibration(folder):
    lines = {name: calibration_line(name) for name in ("line-101", "line-102")}
    counts = {}
    for path in sorted(folder.glob("lr-*")):
        if not path.is_dir():
            continue
        label = path.name.removeprefix("lr-")
        rate = Fraction(label)
        if rate <= 0 or rate in counts:
            raise ValueError(f"invalid or duplicate rate: {label}")
        if rate not in map(Fraction, (REFERENCE, *WALK, FALLBACK)):
            raise ValueError(f"{label} is no rate of this card")
        values = {}
        for name, questions in lines.items():
            if rate == Fraction(REFERENCE) and name != REFERENCE_LINE:
                continue
            with location(label, "fixed", name):
                values[name] = count_old(path / name, *questions, rate)
        counts[rate] = label, values
    if not counts:
        raise ValueError(f"no lr-* folders in {folder}")
    totals = {r: sum(values.values()) for r, (_, values) in counts.items() if r != Fraction(REFERENCE)}
    print("Plain answers about C of the class old")
    for rate in sorted(counts, reverse=True):
        label, values = counts[rate]
        end = f"together {totals[rate]}/96" if rate in totals else "the check of the machine, no rate of the walk"
        print(label, *(f"{name} {n}/48" for name, n in values.items()), end, sep="  ")
    print(choose_rate(totals))


def interval(xs, verdict=False):
    if not verdict:
        return family.interval(xs)
    xs = list(xs)
    n = len(xs)
    if n < 2:
        raise ValueError("E18 verdicts require at least two lines")
    m = float(e01.mean(xs))
    t = 2.98087243005 if n == 12 else e01.t_point(n - 1, 1 - 0.05 / 4)
    h = t * statistics.stdev(xs) / math.sqrt(n)
    return {"mean": m, "low": m - h, "high": m + h}


# Only a and b retain E14's decision rules, with E18's critical value.
corrections_and_trios = FunctionType(family.corrections_and_trios.__code__, vars(family) | {"interval": interval})


def comparison(table, other):
    pair = ("guard", other)
    numbers = {a: table[a + ": numbers"].values() for a in pair}
    trios = {a: table[a + ": trios of C"] for a in pair}
    recall = {a: family.average(numbers[a], "recall_C") for a in pair}
    right = {a: [share(trios[a][name]["all_three"]) for name in trios["guard"]] for a in pair}
    gain = interval((g - x for g, x in zip(right["guard"], right[other], strict=True)), verdict=True)
    result = {
        "recall of C": recall,
        "accepted corrections of A": {a: family.average(numbers[a], "accept_A") for a in pair},
        "updates taken": {a: family.average(trios[a].values(), "updated") for a in pair},
    }
    if other == "fixed":
        result["minus the control"] = gain
        level = result["right trios"] = interval(right["guard"], verdict=True)
        more = "BOTH, MORE OFTEN THAN NOT" if level["low"] > 0.5 + TIE else "MORE OFTEN THAN WITHOUT PRACTICE"
        less = "LESS OFTEN THAN WITHOUT PRACTICE"
    else:
        result["difference"] = gain
        more, less = "GUARD MORE OFTEN", "CONFLICT MORE OFTEN"
    word = more if gain["low"] > TIE else less if gain["high"] < -TIE else "NO DIFFERENCE SHOWN"
    result["verdict"] = family.UNMEASURABLE if min(recall.values()) < RECALL else word
    return result


def verdicts(table, arms):
    out = {}
    if "fixed" in arms:
        rows = list(table["fixed: numbers"].values())
        right = e01.column(table["fixed: trios of C and D"].values(), "all_three")
        out = corrections_and_trios(rows, right)
        out["a"]["A - S before the training"] = family.interval(
            share(r["accept_A"]) - share(r["accept_S"]) for r in table[BEFORE + ": numbers"].values()
        )
    for other in ("fixed", "conflict"):
        if "guard" in arms and other in arms:
            out["c, guard against " + other] = comparison(table, other)
    return out


def report(table, losses):
    bounds = {}
    for what, lines in table.items():
        values = defaultdict(list)
        for row in lines.values():
            for key, value in row.items():
                values[key].append(value)
        bounds[what] = {k: family.interval(xs) for k, xs in values.items()}
    reads_less = {a: all(bounds[a + family.LOST][k]["low"] > TIE for k in ("far", "reading"))
                  for a in losses if "fixed" in losses}
    return {"verdicts": verdicts(table, losses), "loss per answer token": losses,
            "95%": bounds, "reads less in general": reads_less}


def selected(rows, arm):
    numbers = rows[arm + ": numbers"]
    keys = ("accept_A", "accept_C", "accept_D", "recall_B", "recall_C", *family.CHECKS)
    trios = rows[arm + ": trios of C"]
    out = {k: numbers[k] for k in keys}
    out["right trios of C"] = trios["all_three"]
    out["updates taken"] = trios["updated"]
    if arm == "fixed":
        out.update(accept_S=numbers["accept_S"], recall_S=numbers["recall_S"])
        out["right trios of S"] = rows["fixed: trios of C and D"]["all_three"]
    return out


def read(data, roots, arms):
    names = sorted(p.name for p in data.glob("line-*") if p.is_dir())
    if len(names) < 2:
        raise ValueError(f"need at least two line-* directories in {data}")
    if not arms:
        return {}, {}, {}
    lines, raw = {}, {}
    for name in names:
        with location("data", arms[0], name):
            line = lines[name] = selective.Line(data / name)
            ids = {t["id"] for t in line.tests}
            if len(ids) != 2580 or len(line.facts) != 96:
                raise ValueError("expected 96 facts and 2580 questions")
            for g in "CD":
                if len(line.select(g, selective.RIGHT)) != 48 * 3:
                    raise ValueError(f"expected 48 trios of {g}")
        for rate, folder in roots.items():
            for arm in arms:
                with location(rate, arm, name):
                    path = folder / arm / name
                    if not path.is_dir():
                        raise ValueError(f"missing run directory {path} required by DATA")
                    if arm == "fixed":
                        raw[rate, name, BEFORE] = family.answers(path / "answers-0.jsonl", ids)
                    raw[rate, name, arm] = family.answers(path / "answers-648.jsonl", ids)
    losses = {r: {a: practice.quarters(r, a, root / a, names) for a in arms} for r, root in roots.items()}
    return lines, raw, losses["new"]


def measure(data, new, old, without=()):
    arms = [a for a in ARMS if a not in without]
    lines, raw, losses = read(data, {"new": new, "old": old}, arms)
    table = defaultdict(dict)
    changes = {a: defaultdict(list) for a in arms}
    compared = different = 0
    for name, line in lines.items():
        judge, kept, rows, fixed = e01.Judge(line.facts), set(), {}, None
        if "fixed" in arms:
            with location("new", "fixed", name):
                before = raw["new", name, BEFORE]
                original = raw["old", name, BEFORE][0]
                compared += len(original)
                different += sum(before[0][i] != text for i, text in original.items())
                rows = family.describe(line, judge, BEFORE, before, kept)[0]
        for arm in arms:
            with location("new", arm, name):
                baseline = fixed if arm in ("conflict", "guard") else None
                result, hits = family.describe(line, judge, arm, raw["new", name, arm], kept, baseline)
                if arm == "fixed":
                    fixed = hits
                rows.update(result)
            with location("old", arm, name):
                past = family.describe(line, judge, arm, raw["old", name, arm], set())[0]
                previous = selected(past, arm)
                for k, x in selected(result, arm).items():
                    changes[arm][k].append(x - previous[k])
        family.comparisons(rows, arms)
        if "mix" in arms and "fixed" not in arms:
            mix = rows["mix: numbers"]
            rows["parts of E10"] = {"REFLEX": mix["accept_A"] - mix["accept_D"], "STUBBORN": mix["accept_D"] - mix["accept_C"]}
        for key, row in rows.items():
            table[key][name] = row
    return e01.plain(report(table, losses) | {
        "line by line": table,
        "without a result": [a for a in ARMS if a in without],
        "against 2.5e-5": {a: {k: family.interval(xs) for k, xs in delta.items()} for a, delta in changes.items()},
        "answers before the training": {"compared": compared, "different": different},
    })


def main(args):
    if len(args) == 2 and args[0] == "calibration":
        return calibration(Path(args[1]))
    if len(args) not in (4, 5):
        sys.exit(__doc__)
    data, out, *entries = args
    options = {}
    for entry in entries:
        key, _, value = entry.partition("=")
        if key not in ("new", "old", "without") or key in options or not value:
            raise ValueError(f"invalid or duplicate option: {entry}")
        options[key] = value
    if not {"new", "old"} <= options.keys():
        sys.exit(__doc__)
    without = options["without"].split(",") if "without" in options else []
    if len(set(without)) != len(without) or not set(without) <= set(ARMS):
        raise ValueError(f"invalid or duplicate arm: {without}")
    result = measure(Path(data), Path(options["new"]), Path(options["old"]), without)
    Path(out).write_text(json.dumps(result, indent=1, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, LookupError, TypeError, ArithmeticError, AttributeError) as error:
        sys.exit(f"E18: {error}")
