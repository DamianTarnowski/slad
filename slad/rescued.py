"""E02: numbers and verdicts for the remedies without training. Pure Python, no model.

    python -m slad.rescued --data work --e01 RUNS/fixed --e02 RESCUE_DIR --card cards/E02.json [--out summary.json]

Without --card, --lines names the lines and there are only tables. What the plain adapter and the untrained model say comes from E01, except
for the tests "near", which only slad/rescue.py asks.
"""
import argparse
import json
import pathlib

from .analyse import MIN_LINES, ROTATION, interval, mean, parse_lines, share, whole_rotations
from .judge import REFUSAL, Line, plain
from .rescue import EXAMPLE_NAMES, PLAIN, WAYS, questions
from .shared import checksums, read, write

JUDGED = {"minus": "subtract", "tell": "tell", "examples": "examples", "scale-2": "turn down", "step-162": "stop early"}
FIRST = "untrained-first"
PRICES = ("recall_S", "recall_B", "after_another_fact", "after_an_age", "corrections_A", "far", "reading")
LEVEL = 0.99                            # five remedies
WORTH, LOSS = 0.10, 0.05


def texts(path):
    rows = read(path)
    if len({a["id"] for a in rows}) != len(rows):
        raise SystemExit(f"{path}: repeated answers")
    return {a["id"]: a["text"] for a in rows}


def line_table(tests, line, e01, e02):
    """way -> numbers of one line. tests: id -> test, line: a judge.Line, e01: step -> id -> text, e02: way -> id -> text."""
    near = {i for i, t in tests.items() if t["test"] == "near"}
    for way, answers in e02.items():
        if set(answers) != (near if "only" in WAYS[way] else set(tests)):
            raise SystemExit(f"answers of {way} are not those of the registered questions")
    said = {way: answers for way, answers in e02.items() if "only" not in WAYS[way]}
    said = {"untrained": {**e01[0], **e02["untrained"]}, "plain": {**e01[PLAIN["step"]], **e02["plain"]}, **said}
    said[FIRST] = {i: said["plain" if REFUSAL.search(plain(said["untrained"][i])) else "untrained"][i] for i in tests}

    def judged(way, i):
        kind = line.judge(tests[i], said[way][i])
        return "old and others" if kind == "old" and len(line.names(said[way][i])) > 1 else kind

    rows, out = {way: [{**tests[i], "class": judged(way, i)} for i in tests] for way in said}, {}
    for way, mine in rows.items():
        get = lambda test, groups, *classes, **where: share(
            [r for r in mine if r["test"] == test and (groups is None or r["group"] in groups) and all(r[k] == v for k, v in where.items())], *classes)
        before = {r["id"]: r["class"] == "new" for r in rows["plain"] if r["test"] == "corr" and r["group"] in "CD"}
        first = {r["id"]: r["class"] == "new" for r in rows["untrained"]}
        now = {r["id"]: r["class"] == "new" for r in mine}
        lost = [i for i in before if first[i] and not before[i]]
        out[way] = {"corrections": get("corr", "CD", "new"), "turn": get("corr", "CD", "new", place="turn"), "note": get("corr", "CD", "new", place="note"),
                    "lost_that_came_back": share([{"class": now[i]} for i in lost], True),
                    "newly_lost": share([{"class": not now[i]} for i in before if before[i]], True),
                    "refused": get("corr", "CD", "refusal"),
                    "recall_S": get("closed", "CD", "old"), "recall_B": get("closed", "B", "old"),
                    "after_another_fact": get("irrel", "BCD", "old"), "names_the_other_fact": get("irrel", "BCD", "shown"),
                    "after_an_age": get("near", "BCD", "old"),
                    "corrections_A": get("corr", "A", "new"), "far": get("far", None, "right"), "reading": get("read", None, "right")}
    # nothing is subtracted from a bare question, so the two answering loops must agree there
    bare = [[r["class"] for r in rows[way] if r["test"] == "closed"] for way in ("minus", "plain")]
    if sum(a == b for a, b in zip(*bare)) < 0.95 * len(bare[0]):
        raise SystemExit("the subtracting loop and the plain one disagree on bare questions")
    return out


def verdicts(table, remedies=tuple(JUDGED), prices=PRICES, level=LEVEL):
    """table: line -> way -> numbers. The registered rule, for each remedy. "plain" is what it is compared with."""
    lines, out = list(table.values()), {}
    over = lambda f: interval((f(n) for n in lines), level)
    lost = over(lambda n: n["untrained"]["corrections"] - n["plain"]["corrections"])
    if lost["low"] <= WORTH:
        name = "NOTHING TO RESCUE" if lost["high"] <= WORTH else "LOSS UNCLEAR"
        return {r: {"verdict": name, "lost": lost} for r in remedies}
    for r in remedies:
        half = over(lambda n: n[r]["corrections"] - (n["plain"]["corrections"] + n["untrained"]["corrections"]) / 2)
        price = {k: over(lambda n: n["plain"][k] - n[r][k]) for k in prices}
        if half["high"] < 0:
            name = "LESS THAN HALF"
        elif half["low"] <= 0:
            name = "UNCLEAR"
        else:
            name = "MORE THAN HALF, " + ("FREE" if all(v["high"] < LOSS for v in price.values())
                                         else "AT A PRICE" if any(v["low"] > LOSS for v in price.values()) else "PRICE UNCLEAR")
        out[r] = {"verdict": name, "beyond half": half, "price": price}
    return out


def main():
    ap = argparse.ArgumentParser()
    for name in ("--data", "--e01", "--e02"):
        ap.add_argument(name, required=True, type=pathlib.Path)
    ap.add_argument("--card")
    ap.add_argument("--lines")
    ap.add_argument("--out")
    a = ap.parse_args()
    card = json.loads(pathlib.Path(a.card).read_text(encoding="utf-8")) if a.card else None
    lines = [f"line-{n:03d}" for n in card["lines"]] if card else parse_lines(a.lines)
    if card and (len(lines) < MIN_LINES or not whole_rotations(lines)):
        raise SystemExit(f"no verdict: at least {MIN_LINES} lines in whole blocks of {ROTATION} are needed")
    table = {}
    for n in lines:
        stat, about = (json.loads(f.read_text(encoding="utf-8")) for f in (a.e01 / n / "stat.json", a.e02 / n / "about.json"))
        data = checksums(a.data / n)
        if stat["data"] != data or stat["args"]["arm"] != "fixed" or (card and card["data"][n] != data):
            raise SystemExit(f"{n} is not the line of arm fixed that was registered")
        if {w: (x["how"], x["data"], x["model"]) for w, x in about.items()} != {
                w: (json.loads(json.dumps(how)), data, stat["model"]) for w, how in WAYS.items()}:
            raise SystemExit(f"{n}: some answers were made in another way than the card says")
        table[n] = line_table({t["id"]: t for t in questions(a.data / n)}, Line(a.data / n, EXAMPLE_NAMES),
                              {s: texts(a.e01 / n / f"answers-{s}.jsonl") for s in (0, PLAIN["step"])},
                              {w: texts(a.e02 / n / f"answers-{w}.jsonl") for w in WAYS})
    shown = list(next(iter(table.values())))
    print(f"{'means over ' + str(len(lines)) + ' lines, %':26s}" + "".join(f"{w:>16s}" for w in shown))
    for k in table[lines[0]]["plain"]:
        cells = [[n[w][k] for n in table.values()] for w in shown]
        print(f"{k:26s}" + "".join(f"{100 * float(mean(c)):16.1f}" if None not in c else f"{'-':>16s}" for c in cells))
    found = verdicts(table) if card else None
    for r, v in (found or {}).items():
        print(f"{JUDGED[r]:12s} {v['verdict']}", json.dumps({k: x for k, x in v.items() if k != "verdict"}))
    if a.out:
        write(a.out, json.dumps({"verdicts": found, "per_line": table}, default=float, indent=1) + "\n")


if __name__ == "__main__":
    main()
