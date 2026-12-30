"""Holds the two evaluations of E39 against each other, number by number.

    python -m second.compare_broad_read OURS.json THEIRS.json

OURS comes from slad.broad_read, THEIRS from second/broad_read.py. The two authors chose their own names, so this program translates. It goes both ways: a number that only one of them gives is a difference, too, unless it stands in ONLY_OURS or ONLY_THEIRS below.
Every mean and every interval of 95% of a set is counted once more here, from the twelve lines of its own file, and so are the halves of questions 1 to 4, from the lines of THEIRS.
Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import re
import statistics
import sys
from collections import Counter

LARGEST, POINT_95 = 1e-9, 2.2009851600829564                    # t for 11 degrees of freedom
SIX, LATE, OLD = ("denied", "outdated", "rumour", "dream", "plan", "wish"), ("outdated", "plan", "wish"), ("somebody", "beside")
GROUPS = {"six kinds": SIX, "three kinds": LATE, "two old kinds": OLD}
FIRST_HALF = ("denied", "rumour", "dream")                      # practised by arm a
WAYS = {"untrained in E12": "untrained, E12", "stored, two kinds": "adapter, two kinds", "stored, changes": "adapter, changes only"}
# a way of THEIRS that is made of two trainings -> the way of OURS for a kind of the first half and for one of the second
MADE = {"left out": ("read-broad-b", "read-broad-a"), "practised": ("read-broad-a", "read-broad-b"), "stored": ("adapter, broad-b", "adapter, broad-a"), "stored, practised": ("adapter, broad-a", "adapter, broad-b")}
FOUND = "trios, facts it finds"                                 # is missing in a line in which every trio has a fact that was not found
ODDS = {"log odds": "told apart, log odds"}
DIFFERENCES = {"E12, six kinds, untrained - untrained in E12": "E12, six kinds, untrained, this machine - E12", "gain from broader practice, readers - adapters": "gain from five kinds, prompt - adapter"}
# what one program alone gives: a pattern of the name, and why
ONLY_OURS = {
    r"adapter, [^:]+: E12, \w+: changed, not denied": "after a change, answers of the adapters without a denial: THEIRS takes the adapters from the published shares, which do not have it",
    r"adapter, broad-[ab]: E12, (somebody|beside|whose|reversed): .+": "the two old kinds and the twins of the adapters of E15, one training at a time: published there",
    r"[^:]+: E12, recall": "plain facts beside the sentences of E12: the card asks how many of them two sides both find, and that is compared",
    r"[\w-]+: (trios: .+|trios, facts it finds)": "the parts of the trios and the trios of the facts that a reader finds, as in E38: this card does not ask for them",
}
ONLY_THEIRS = {
    r"trios, stored, .+": "trios of the adapters: published in E11 and E15",
    r"difference, gain from broader practice, (readers|adapters)": "the two parts of a gain that is compared itself",
}


def ours_of(rows, key, line, used):
    """The number of OURS that THEIRS calls "key", or None if there is none. rows: way -> line -> name -> number. used: which numbers of OURS were looked at one by one."""
    if found := re.fullmatch(r"(E12|new|both), ([\w ]+?(?:-\d)?), ([^:]+): (.+)", key):
        test, kind, way, what = found.groups()
        ways = ("read-broad-a", "read-broad-b") if way == "both arms" else (way,)
        places = [(MADE[w][kind_of(k) not in FIRST_HALF] if w in MADE else WAYS.get(w, w), f"{t}, {k}: {ODDS.get(what, what)}")
                  for w in ways for t in (("E12", "new") if test == "both" else (test,)) for k in GROUPS.get(kind, (kind,))]
    else:
        name, _, way = key.rpartition(", ")
        places = [(way, name.replace("without a list, ", "no list: "))]
    each = [rows.get(w, {}).get(line, {}).get(name) for w, name in places]
    if None in each:
        return None
    if len(places) == 1:
        used.add(places[0])
    return sum(each) / len(each)


def kind_of(name):
    return name.split("-")[0]


def of_sets(said, key):
    """line by line, a difference of two sets of THEIRS, or None if its name is not one of these. said: key -> twelve numbers"""
    found = re.fullmatch(r"((?:E12|new), [\w ]+ kinds, |two old kinds, )(.+?) - ([\w -]+?)(, both names counted as right)?", key)
    if not found:
        return None
    start, *two, lenient = found.groups()
    keys = [f"{'E12, ' if start[0] == 't' else ''}{start}{w}: net{', lenient' if lenient else ''}" for w in two]
    try:
        return [a - b for a, b in zip(*map(said, keys))]
    except KeyError:
        return None


def interval(xs):
    m, h = statistics.fmean(xs), POINT_95 * statistics.stdev(xs) / 12 ** .5
    return {"mean": m, "low": m - h, "high": m + h}


def differences(ours, theirs):
    out, count, alone = [], 0, Counter()

    def same(where, a, b):
        nonlocal count
        count += 1
        number = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
        if not (abs(a - b) <= LARGEST if number(a) and number(b) else type(a) is type(b) and a == b):
            out.append(f"{where}: {a!r} and {b!r}")

    def ends(where, a, b, keys=("mean", "low", "high")):
        if a is None or b is None:
            return same(where, a, b)
        for k in keys:
            same(f"{where}, {k}", a.get(k), b.get(k))

    def one_only(whose, name, known):
        reason = next((why for pattern, why in known.items() if re.fullmatch(pattern, name)), None)
        if reason:
            alone[f"{whose}: {reason}"] += 1
        else:
            same(f"given by {whose} only, {name}", 1, 0)

    same("sentence at the top", ours["in words"], theirs["in words"])
    same("questions", sorted(ours["verdicts"]), sorted(theirs["verdicts"]))
    lines, rows = [f"line-{n:03d}" for n in range(1, 13)], ours["line by line"]
    same("lines", [sorted(set(x) ^ set(lines)) for x in (*rows.values(), *theirs["sets, line by line"].values()) if set(x) != set(lines)], [])
    said = lambda key: [theirs["sets, line by line"][key][n] for n in lines]
    for q, v in theirs["verdicts"].items():
        mine, beside = ours["verdicts"][q], theirs["beside the verdicts"][q]
        same(f"question {q}", mine["verdict"], v["verdict"])
        ends(f"question {q}", mine, v)
        same(f"question {q}, two counts", "both names counted as right" in mine, "both names counted as right" in v)
        blocks = [("blocks", mine["blocks of four lines"], beside["blocks of four lines, 95%"])]
        if q in "34":
            ends(f"question {q}, both names", mine["both names counted as right"], v["both names counted as right"])
            blocks.append(("both names, blocks", mine["both names counted as right"]["blocks of four lines"], beside["both names counted as right"]["blocks of four lines"]))
        same(f"question {q}, lines", mine["line by line"], {n: beside["line by line"].get(n) for n in mine["line by line"]}) if set(mine["line by line"]) != set(beside["line by line"]) else [same(f"question {q}, {n}", x, beside["line by line"][n]) for n, x in mine["line by line"].items()]
        for name, a, b in blocks:
            same(f"question {q}, {name}, how many", len(a["means"]), len(b["means"]))
            for i, (x, y) in enumerate(zip(a["means"], b["means"])):
                same(f"question {q}, {name}, {i + 1}", x, y)
            ends(f"question {q}, {name}", a, b, ("low", "high"))
        if q != "5":
            same(f"question {q}, kinds that change the side", sorted(mine["other verdict without"]), sorted(beside["kinds that change the side"]))
            ends(f"question {q}, log odds", mine["told apart, log odds"], beside["log odds, 95%"])
            same(f"question {q}, kinds left away", sorted(mine["without one kind"]), sorted(beside["without one kind"]))
            for k, x in mine["without one kind"].items():
                ends(f"question {q} without {k}", x, beside["without one kind"].get(k))
        if q in "1234":
            ends(f"question {q}, without denial and out of date", mine["without denial and out of date"], beside["without denial and out of date"])
            test, other = "E12" if q in "13" else "new", "written" if q in "12" else "untrained"
            for arm, some in (("read-broad-a", LATE), ("read-broad-b", FIRST_HALF)):
                each = [said(f"{test}, {k}, {arm}: net") for k in some], [said(f"{test}, {k}, {other}: net") for k in some]
                half = [statistics.fmean(a[i] for a in each[0]) - statistics.fmean(b[i] for b in each[1]) for i in range(12)]
                ends(f"question {q}, half of {arm}", mine["each half, 95%"][arm], interval(half))
    same("means without a list", sorted(ours["without a list, means"]), sorted(theirs["without a list, means"]))
    for k, x in theirs["without a list, means"].items():
        same(f"without a list, {k}", ours["without a list, means"].get(k), x)
    same("single lines above 2%", sorted(ours["above 2% without a list"]), sorted(theirs["without a list, single lines above 2%"]))
    readers = [w for w in rows if w.startswith("read-")]
    same("fewer than 90% of the facts", sorted(w for w in readers if ours["95%"][w]["recall"]["mean"] < .9 - LARGEST), sorted(theirs["readers that find fewer than 90%"]))
    same("facts that both find", ours["facts that both find"], theirs["facts that both find"])
    met = set()
    for q, test in (("3", "E12"), ("4", "new")):
        met.add(name := f"{test}, six kinds, left out, facts that both find - untrained")
        ends(f"question {q}, facts that both find", ours["differences, 95%"][name], theirs["only facts that both sides find, 95%"][q])
    for key, d in theirs["differences, 95%"].items():
        name = DIFFERENCES.get(key, key.replace("without a list, ", "no list: "))
        if name in ours["differences, 95%"]:
            met.add(name)
            ends(key, ours["differences, 95%"][name], d)
        elif each := of_sets(said, key):
            ends(f"{key}, from the lines", interval(each), d)
        else:
            one_only("THEIRS", f"difference, {key}", ONLY_THEIRS)
    for name in sorted(set(ours["differences, 95%"]) - met):
        if each := of_sets(said, name):
            ends(f"{name}, from the lines", ours["differences, 95%"][name], interval(each))
        else:
            one_only("OURS", f"difference, {name}", ONLY_OURS)
    used = set()
    for key, row in theirs["sets, line by line"].items():
        each = [ours_of(rows, key, n, used) for n in lines]
        if None in each:
            one_only("THEIRS", key, ONLY_THEIRS)
            continue
        for n, mine in zip(lines, each):
            same(f"{key}, {n}", mine, row.get(n))
        ends(f"{key}, 95%", interval(each), theirs["95%"].get(key))
    same("sets with an interval", sorted(set(theirs["95%"]) ^ set(theirs["sets, line by line"])), [])
    for way, each in rows.items():
        names = [k for k in each[lines[0]] if all(k in each[n] for n in lines)]
        same(f"{way}: the same numbers in every line", [n for n in lines if set(each[n]) - {FOUND} != set(names) - {FOUND}], [])
        for name in names:
            if "crossed-1" in name:                             # the only pair of its kind
                for n in lines:
                    same(f"{way}: {name}, {n}", each[n][name], each[n].get(name.replace("crossed-1", "crossed")))
            elif (way, name) not in used:
                one_only("OURS", f"{way}: {name}", ONLY_OURS)
            ends(f"{way}: {name}, 95%", ours["95%"][way].get(name), interval([each[n][name] for n in lines]))
    same("sets of OURS with an interval", sorted(set(ours["sets, 95%"]) ^ set(ours["sets, line by line"])), [])
    for key, row in ours["sets, line by line"].items():
        ends(f"{key}, 95%", ours["sets, 95%"].get(key), interval([row[n] for n in lines]))
    return out, count, alone


def main():
    from pathlib import Path
    out, count, alone = differences(*(json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    print("\n".join(out[:40] + [f"{k} ({n} numbers)" for k, n in alone.items()] + [f"{count} numbers and sentences compared, {len(out)} differences"]))
    sys.exit(bool(out))


if __name__ == "__main__":
    main()
