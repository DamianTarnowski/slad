"""Holds the two evaluations of E39 against each other, number by number.

    python -m second.compare_broad_read OURS.json THEIRS.json

OURS comes from slad.broad_read, THEIRS from second/broad_read.py. The two authors chose their own names, so this program translates. Every number of THEIRS has to be in OURS, except those that are printed as given by one program only.
Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import re
import sys
from collections import Counter

LARGEST = 1e-9
SIX, LATE, OLD = ("denied", "outdated", "rumour", "dream", "plan", "wish"), ("outdated", "plan", "wish"), ("somebody", "beside")
GROUPS = {"six kinds": SIX, "three kinds": LATE, "two old kinds": OLD}
FIRST_HALF = ("denied", "rumour", "dream")                      # practised by arm a
WAYS = {"untrained in E12": "untrained, E12", "stored, two kinds": "adapter, two kinds", "stored, changes": "adapter, changes only"}
# a way of THEIRS that is made of two trainings -> the way of OURS for a kind of the first half and for one of the second
MADE = {"left out": ("read-broad-b", "read-broad-a"), "practised": ("read-broad-a", "read-broad-b"), "stored": ("adapter, broad-b", "adapter, broad-a"), "stored, practised": ("adapter, broad-a", "adapter, broad-b")}
ODDS = {"log odds": "told apart, log odds"}
DIFFERENCES = {"E12, six kinds, untrained - untrained in E12": "E12, six kinds, untrained, this machine - E12", "gain from broader practice, readers - adapters": "gain from five kinds, prompt - adapter"}


def ours_of(rows, key, line):
    """The number of OURS that THEIRS calls "key", or None if there is none. rows: way -> line -> name -> number"""
    if found := re.fullmatch(r"(E12|new|both), ([\w ]+?(?:-\d)?), ([^:]+): (.+)", key):
        test, kind, way, what = found.groups()
        ways = ("read-broad-a", "read-broad-b") if way == "both arms" else (way,)
        each = [rows.get((MADE[w][kind_of(k) not in FIRST_HALF] if w in MADE else WAYS.get(w, w)), {}).get(line, {}).get(f"{t}, {k}: {ODDS.get(what, what)}")
                for w in ways for t in (("E12", "new") if test == "both" else (test,)) for k in GROUPS.get(kind, (kind,))]
        return None if None in each else sum(each) / len(each)
    name, _, way = key.rpartition(", ")
    return rows.get(way, {}).get(line, {}).get(name.replace("without a list, ", "no list: "))


def kind_of(name):
    return name.split("-")[0]


def differences(ours, theirs):
    out, count, alone = [], 0, Counter()

    def same(where, a, b):
        nonlocal count
        count += 1
        if a != b if isinstance(b, (str, list)) else a is None or abs(a - b) > LARGEST:
            out.append(f"{where}: {a!r} and {b!r}")

    def ends(where, a, b, keys=("mean", "low", "high")):
        for k in keys:
            same(f"{where}, {k}", (a or {}).get(k), b[k])

    same("sentence at the top", ours["in words"], theirs["in words"])
    same("questions", sorted(ours["verdicts"]), sorted(theirs["verdicts"]))
    for q, v in theirs["verdicts"].items():
        mine, beside = ours["verdicts"][q], theirs["beside the verdicts"][q]
        same(f"question {q}", mine["verdict"], v["verdict"])
        ends(f"question {q}", mine, v)
        if both := v.get("both names counted as right"):
            ends(f"question {q}, both names", mine["both names counted as right"], both)
        for n, x in beside["line by line"].items():
            same(f"question {q}, {n}", mine["line by line"][n], x)
        blocks = next(x for k, x in beside.items() if k.startswith("blocks of four lines"))
        for i, x in enumerate(blocks["means"]):
            same(f"question {q}, block {i + 1}", mine["blocks of four lines"]["means"][i], x)
        ends(f"question {q}, blocks", mine["blocks of four lines"], blocks, ("low", "high"))
        if "kinds that change the side" in beside:
            same(f"question {q}, kinds that change the side", sorted(mine["other verdict without"]), sorted(beside["kinds that change the side"]))
            ends(f"question {q}, log odds", mine["told apart, log odds"], beside["log odds, 95%"])
        if (d := beside.get("without denial and out of date")) and q in "1234":
            ends(f"question {q}, without denial and out of date", mine["without denial and out of date"], d)
    for k, x in theirs["without a list, means"].items():
        same(f"without a list, {k}", ours["without a list, means"].get(k), x)
    same("single lines above 2%", len(ours["above 2% without a list"]), len(theirs["without a list, single lines above 2%"]) if isinstance(theirs["without a list, single lines above 2%"], list) else None)
    for q, test in (("3", "E12"), ("4", "new")):
        mine, found = ours["differences, 95%"][f"{test}, six kinds, left out, facts that both find - untrained"], (theirs["only facts that both sides find, 95%"] or {}).get(q)
        ends(f"question {q}, facts that both find", mine, found) if found else same(f"question {q}, facts that both find", str(mine), "None")
    for key, d in theirs["differences, 95%"].items():
        name = DIFFERENCES.get(key, key.replace("without a list, ", "no list: "))
        if name in ours["differences, 95%"]:
            ends(key, ours["differences, 95%"][name], d)
        else:
            alone[re.sub(r"read-[\w-]+", "ARM", f"difference: {key}")] += 1
    for key, row in theirs["sets, line by line"].items():
        for n, x in row.items():
            if (mine := ours_of(ours["line by line"], key, n)) is None:
                alone[re.sub("|".join(SIX), "KIND", re.sub(r": .*", "", key))] += 1
            else:
                same(f"{key}, {n}", mine, x)
    return out, count, alone


def main():
    from pathlib import Path
    out, count, alone = differences(*(json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    print("\n".join(out[:40] + [f"given by the second program only: {k} ({n})" for k, n in alone.items()] + [f"{count} numbers and sentences compared, {len(out)} differences"]))
    sys.exit(bool(out))


if __name__ == "__main__":
    main()
