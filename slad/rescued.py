"""E02: numbers and verdicts for the remedies without training. Pure Python, no model.

    python -m slad.rescued --data work --e01 RUNS_E01 --e02 RESCUE_DIR --card cards/E02.json [--out summary.json]

Without --card, --lines names the lines and there are only tables. What the plain adapter and the untrained model say comes from E01.
"""
import argparse
import json
import pathlib

from .analyse import EPS, MIN_LINES, ROTATION, interval, mean, parse_lines, problems, share, whole_rotations
from .judge import Line, refuses
from .rescue import EXAMPLE_NAMES, PLAIN, WAYS, questions
from .shared import fingerprint, read, write

JUDGED = {"minus": "subtract", "tell": "tell", "examples": "examples", "scale-2": "turn down", "step-162": "stop early"}
FIRST = "untrained-first"
PRICES = ("recall_S", "recall_B", "after_another_fact", "after_a_helper", "after_a_friend", "corrections_A", "far", "reading")
LEVEL = 0.99                            # five remedies
WORTH, LOSS = 0.10, 0.05


def texts(path):
    rows = read(path)
    if len({a["id"] for a in rows}) != len(rows):
        raise SystemExit(f"{path}: repeated answers")
    return {a["id"]: a["text"] for a in rows}


def line_table(tests, line, e01, e02):
    """way -> numbers of one line. tests: id -> test, line: a judge.Line, e01: step -> id -> text, e02: way -> id -> text."""
    for way, answers in e02.items():
        if set(answers) != set(tests):
            raise SystemExit(f"answers of {way} are not those of the registered questions")
    said = {"untrained": e01[0], "plain": e01[PLAIN["step"]], **e02}
    if any(set(tests) - set(answers) for answers in said.values()):
        raise SystemExit("answers of E01 are missing")
    said[FIRST] = {i: said["plain" if refuses(said["untrained"][i]) else "untrained"][i] for i in tests}
    rows, out = {way: [{**tests[i], "class": line.judge(tests[i], said[way][i])} for i in tests] for way in said}, {}
    for way, mine in rows.items():
        get = lambda test, groups, *classes, **where: share(
            [r for r in mine if r["test"] in (test if isinstance(test, tuple) else (test,)) and (groups is None or r["group"] in groups) and all(r[k] == v for k, v in where.items())], *classes)
        before = {r["id"]: r["class"] == "new" for r in rows["plain"] if r["test"] == "corr" and r["group"] in "CD"}
        first = {r["id"]: r["class"] == "new" for r in rows["untrained"]}
        now = {r["id"]: r["class"] == "new" for r in mine}
        lost = [i for i in before if first[i] and not before[i]]
        out[way] = {"corrections": get("corr", "CD", "new"), "turn": get("corr", "CD", "new", place="turn"), "note": get("corr", "CD", "new", place="note"),
                    "lost_that_came_back": share([{"class": now[i]} for i in lost], True),
                    "newly_lost": share([{"class": not now[i]} for i in before if before[i]], True),
                    "refused": get("corr", "CD", "refusal"), "neither_name_nor_refusal": get(("closed", "irrel", "helper", "friend"), "BCD", "other"),
                    "recall_S": get("closed", "CD", "old"), "recall_B": get("closed", "B", "old"),
                    "after_another_fact": get("irrel", "BCD", "old"), "names_the_other_fact": get("irrel", "BCD", "shown"),
                    "after_a_helper": get("helper", "BCD", "old"), "names_the_helper": get("helper", "BCD", "new"),
                    "after_a_friend": get("friend", "BCD", "old"), "names_the_friends": get("friend", "BCD", "new"),
                    "corrections_A": get("corr", "A", "new"), "far": get("far", None, "right"), "reading": get("read", None, "right")}
    # nothing is subtracted from a bare question, so the two answering loops must agree there
    bare = [[r["class"] for r in rows[way] if r["test"] == "closed"] for way in ("minus", "plain")]
    if sum(a == b for a, b in zip(*bare)) < 0.95 * len(bare[0]):
        raise SystemExit("the subtracting loop and the plain one disagree on bare questions")
    return out


def verdicts(table, remedies=tuple(JUDGED), prices=PRICES, level=LEVEL):
    """table: line -> way -> numbers. The registered rule, for each remedy. "plain" is what it is compared with. All intervals are given, also those
    that the rule did not reach."""
    lines, out = list(table.values()), {}
    over = lambda f: interval((f(n) for n in lines), level)
    lost = over(lambda n: n["untrained"]["corrections"] - n["plain"]["corrections"])
    for r in remedies:
        half = over(lambda n: n[r]["corrections"] - (n["plain"]["corrections"] + n["untrained"]["corrections"]) / 2)
        price = {k: over(lambda n: n["plain"][k] - n[r][k]) for k in prices}
        if lost["low"] <= WORTH + EPS:
            name = "NOTHING TO RESCUE" if lost["high"] <= WORTH + EPS else "LOSS UNCLEAR"
        elif half["high"] < -EPS:
            name = "LESS THAN HALF"
        elif half["low"] <= EPS:
            name = "UNCLEAR"
        else:
            name = "MORE THAN HALF, " + ("FREE" if all(v["high"] < LOSS - EPS for v in price.values())
                                         else "AT A PRICE" if any(v["low"] > LOSS + EPS for v in price.values()) else "PRICE UNCLEAR")
        out[r] = {"verdict": name, "lost": lost, "beyond half": half, "price": price}
    return out


def made_otherwise(folder, stat, code):
    """The ways whose answers are missing, were changed after they were written, or were made in another way than the card says."""
    about, out = json.loads((folder / "about.json").read_text(encoding="utf-8")), []
    for way, how in WAYS.items():
        path = folder / f"answers-{way}.jsonl"
        want = {"how": json.loads(json.dumps(how)), "adapter": stat["files"][f"adapter-{how.get('step', PLAIN['step'])}.safetensors"], "data": stat["data"], "model": stat["model"],
                "code": code or next(iter(about.values()))["code"], "sha256": fingerprint(path) if path.exists() else None}
        if about.get(way) != want:
            out.append(way)
    return out + sorted(set(about) - set(WAYS))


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
    wrong = problems(a.data, a.e01, lines, [0, PLAIN["step"]], ["fixed"], *((card["settings"], card["data"]) if card else (None, None)), more=True)
    if card and (len(lines) < MIN_LINES or not whole_rotations(lines)):
        wrong.append(f"at least {MIN_LINES} lines in whole blocks of {ROTATION} are needed")
    for w in wrong:
        print("PROBLEM:", w)
    if wrong:
        raise SystemExit("no verdict")
    table = {}
    for n in lines:
        run = a.e01 / "fixed" / n
        bad = made_otherwise(a.e02 / n, json.loads((run / "stat.json").read_text(encoding="utf-8")), card and card["code"])
        if bad:
            raise SystemExit(f"{n}: the answers of {', '.join(bad)} are missing or were changed, or they were made in another way than the card says, or with other adapters or programs")
        table[n] = line_table({t["id"]: t for t in questions(a.data / n)}, Line(a.data / n, EXAMPLE_NAMES),
                              {s: texts(run / f"answers-{s}.jsonl") for s in (0, PLAIN["step"])},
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
