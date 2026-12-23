"""E07: is the same fact corrected when it has changed and kept when it has not? The rules are in cards/E07-update-and-protect.md. Pure Python, no model.

    python -m slad.selective register DATA > cards/E07.json
    python -m slad.selective draw DATA E01_RUNS E02_ANSWERS E03_DATA E03_RUNS OUT.txt       100 answers for the blind reading, compared with "slad.audit compare"
    python -m slad.selective ways DATA E01_RUNS E02_ANSWERS E03_DATA E03_RUNS OUT.json      part 1: the remedies of E02 and E03, the plain adapter and the written facts
    python -m slad.selective sizes DATA OUT.json 0.5B=RUNS 1.5B=RUNS 3B=RUNS 7B=RUNS 14B=RUNS       part 2: the plain adapter in the five sizes of E05 and E06

A dash instead of a folder says that this experiment (E02; both folders of E03) or this size was closed for good. Everything else that is missing or differs from the registrations stops the program.

Nothing is trained or asked for this. A trio is one fact in one place of the conversation, three times: with its own update, with a helper of the same name and with the same news about somebody
else. Question and name are the same in all three. It is right only if all three answers are right.
"""
import collections
import hashlib
import json
import pathlib
import random
import sys
from fractions import Fraction

from . import sizes
from .analyse import EPS, interval, problems
from .audit import label_of, shown
from .build_cure import ARMS
from .judge import Line, refuses
from .rescue import EXAMPLE_NAMES, WAYS, questions
from .rescued import FIRST, JUDGED, line_table, made_otherwise, texts
from .shared import checksums, read, write

RIGHT = {"corr": "new", "helper": "old", "friend": "old"}       # test -> class of the right answer, which is also the name of the field with the right name
ASKED = {"word": "w1", "q": "q1"}
PARTS = {"corr": "updated", "helper": "kept_after_helper", "friend": "kept_after_friend"}
CLASSES = {"corr": ("new", "mixed", "old", "own", "leak", "refusal", "other"), **dict.fromkeys(("helper", "friend"), ("old", "crowd", "new", "mixed", "own", "leak", "refusal", "other"))}
PLACES = ("turn", "note")
GROUP, STORED = "C", "CD"                       # part 1: trained on the same examples in E01 and both arms of E03. Part 2: trained alike in arm fixed
LAST = 648
PLAIN, WRITTEN = "plain", "text"
CALLED = {PLAIN: "THE PLAIN ADAPTER", WRITTEN: "THE WRITTEN FACTS", "read": "READ"}
JUDGED_HERE = (*JUDGED, *ARMS)                  # seven remedies
COMPARED = (*((way, other) for way in JUDGED_HERE for other in (PLAIN, WRITTEN)), (WRITTEN, PLAIN), ("conflict", "read"))      # sixteen comparisons
LEVEL = 1 - 0.05 / len(COMPARED)
OPEN, GONE = "NO DIFFERENCE SHOWN", "not available"
TREND = (("the fitted trend of the share of right trios rises with the size", lambda v: v > EPS), ("the fitted trend of the share of right trios falls with the size", lambda v: v < -EPS))
NO_TREND = "no trend of the share of right trios was shown"
CARDS = sizes.ROOT / "cards"
OF_SIZE = {s: "E06" if s == "14B" else f"E05-{s}" for s in sizes.SIZES}


def trios(tests, groups):
    """(fact, place) -> test -> the test itself."""
    out = collections.defaultdict(dict)
    for t in tests:
        if t["test"] in RIGHT and t["group"] in groups and all(t[k] == v for k, v in ASKED.items()):
            out[t["slot"], t["place"]][t["test"]] = t
    for k, three in out.items():
        if set(three) != set(RIGHT) or len({t["messages"][-1]["content"] for t in three.values()}) != 1 or len({(t["new"], t["old"]) for t in three.values()}) != 1:
            raise SystemExit(f"{k} is no trio")
    return dict(out)


def trio_id(three):
    """The checksum of all trios of a line."""
    return hashlib.sha256(json.dumps(sorted([t["id"] for t in x.values()] for x in three.values())).encode()).hexdigest()


def part(rows, good=bool):
    rows = list(rows)
    return Fraction(sum(1 for r in rows if good(r)), len(rows))


def whole(three, line, said):
    """(fact, place) -> are all three answers right?"""
    return {k: all(line.judge(t, said[t["id"]]) == RIGHT[kind] for kind, t in x.items()) for k, x in three.items()}


def numbers(three, line, said, others=()):
    """All numbers of one way and line, as shares. said: id -> answer. others: (name, answers) of what this way is compared with, for the trios gained and lost."""
    rows = [{"place": place, "class": {k: line.judge(t, said[t["id"]]) for k, t in x.items()}, "names": {k: line.names(said[t["id"]]) for k, t in x.items()},
             "doubt": {k: refuses(said[t["id"]]) for k, t in x.items()}, "test": x} for (_, place), x in three.items()]
    for r in rows:
        r["right"] = {k: r["class"][k] == RIGHT[k] for k in RIGHT}
    kept = lambda r: r["right"]["helper"] and r["right"]["friend"]
    out = {}
    for tail, mine in (("", rows), *((f"_{p}", [r for r in rows if r["place"] == p]) for p in PLACES)):
        out[f"all_three{tail}"] = part(mine, lambda r: all(r["right"].values()))
        out |= {f"{name}{tail}": part(mine, lambda r: r["right"][k]) for k, name in PARTS.items()}
    out |= {"kept_twice": part(rows, kept), "only_the_update_missed": part(rows, lambda r: kept(r) and not r["right"]["corr"]),
            "updated_but_not_kept": part(rows, lambda r: r["right"]["corr"] and not kept(r)), "neither": part(rows, lambda r: not r["right"]["corr"] and not kept(r)),
            "right_name_somewhere": part(rows, lambda r: all(r["test"][k][RIGHT[k]].lower() in r["names"][k] for k in RIGHT)),
            "right_but_doubting": part([r["right"][k] and r["doubt"][k] for r in rows for k in RIGHT]),
            "refusal_with_the_new_name": part([r["class"][k] == "refusal" and r["test"][k]["new"].lower() in r["names"][k] for r in rows for k in ("helper", "friend")])}
    out |= {f"{k}: {c}": part(rows, lambda r: r["class"][k] == c) for k in RIGHT for c in CLASSES[k]}
    now = whole(three, line, said)
    for name, answers in others:
        before = whole(three, line, answers)
        out |= {f"gained on {name}": part(now, lambda k: now[k] and not before[k]), f"lost on {name}": part(now, lambda k: before[k] and not now[k])}
    return out


def takes_the_name(tests, line, said, groups):
    """Of the questions after a helper and after a friend: how often is the answer of the class "new", the name from the message? For facts without a stored answer, where nothing can be kept."""
    return {kind: part([t for t in tests if t["test"] == kind and t["group"] in groups], lambda t: line.judge(t, said[t["id"]]) == "new") for kind in ("helper", "friend")}


def decide(table):
    """table: line -> way -> numbers. The sixteen comparisons, each with the difference of every line."""
    out = {}
    for way, other in COMPARED:
        found = {"way": way, "other": other, "verdict": GONE}
        if all(way in t and other in t for t in table.values()):
            each = {n: t[way]["all_three"] - t[other]["all_three"] for n, t in table.items()}
            d = interval(each.values(), LEVEL)
            found |= {"verdict": f"MORE THAN {CALLED[other]}" if d["low"] > EPS else f"FEWER THAN {CALLED[other]}" if d["high"] < -EPS else OPEN, **d, "line by line": each}
        out[f"{way} - {other}"] = found
    return out


def over_lines(table):
    """way -> number -> its mean over the lines with an interval of 95%."""
    return {way: {k: interval(t[way][k] for t in table.values()) for k in first} for way, first in next(iter(table.values())).items()}


def beside(table):
    """The differences behind the comparisons, message by message and place by place, with intervals of 95% and without a verdict."""
    first = next(iter(table.values()))
    return {f"{way} - {other}": {f"{name}_{p}": interval(t[way][f"{name}_{p}"] - t[other][f"{name}_{p}"] for t in table.values()) for name in PARTS.values() for p in PLACES}
            for way, other in COMPARED if way in first and other in first}


def registered(name):
    return json.loads((CARDS / f"{name}.json").read_text(encoding="utf-8"))


def stop(wrong):
    if wrong:
        raise SystemExit("\n".join(f"PROBLEM: {w}" for w in wrong))


def the_card(data):
    """The registration of this card, after a look at whether the other registrations and the trios here are those that it names."""
    card = registered("E07")
    wrong = [f"{name}.json is not the registered one" for name, h in card["registrations"].items() if fingerprint_of(name) != h]
    for n in names(card):
        tests = read(data / n / "tests.jsonl")
        if [trio_id(trios(tests, g)) for g in (GROUP, STORED)] != card["trios"][n]:
            wrong.append(f"{n}: these are not the registered trios")
    stop(wrong)
    return card


def fingerprint_of(name):
    return hashlib.sha256((CARDS / f"{name}.json").read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def names(card):
    return [f"line-{n:03d}" for n in card["lines"]]


def register(data):
    lines = registered("E01")["lines"]
    first = {f"line-{n:03d}": read(data / f"line-{n:03d}" / "tests.jsonl") for n in lines}
    return {"card": "E07", "lines": lines, "comparisons": [f"{a} - {b}" for a, b in COMPARED], "level": LEVEL, "billions": {s: v["billions"] for s, v in sizes.SIZES.items()},
            "registrations": {n: fingerprint_of(n) for n in ("E01", "E02", "E03", *OF_SIZE.values())}, "trios": {n: [trio_id(trios(t, g)) for g in (GROUP, STORED)] for n, t in first.items()}}


def the_answers(data, e01, e02, e03_data, e03):
    """line -> way -> id -> answer, and those of arm mix. Stops unless the files of E01, E02 and E03 are the registered ones, by the checks of their own programs. None: closed for good."""
    lines, first, wrong = names(the_card(data)), registered("E01"), []
    wrong += problems(data, e01, lines, first["checkpoints"], first["arms"], first["settings"], first["data"], plans=first["plan"])
    if e03:
        third = registered("E03")
        wrong += problems(e03_data, e03, lines, third["checkpoints"], third["arms"], third["settings"], third["data"], plans=third["plan"])
        wrong += [f"{n}: E03 had other facts or tests" for n in lines for f in ("facts.jsonl", "tests.jsonl") if checksums(data / n)[f] != checksums(e03_data / n)[f]]
    if e02:
        code = registered("E02")["code"]
        for n in lines:
            run = e01 / "fixed" / n / "stat.json"
            if not (e02 / n / "about.json").exists():
                wrong.append(f"{n}: no answers of E02")
            elif run.exists():
                wrong += [f"{n}: the answers of {way} are missing or were changed, or they were made in another way than the card of E02 says"
                          for way in made_otherwise(e02 / n, json.loads(run.read_text(encoding="utf-8")), code)]
    stop(wrong)
    out, mix = {}, {}
    for n in lines:
        out[n] = {"untrained": texts(e01 / "fixed" / n / "answers-0.jsonl"), PLAIN: texts(e01 / "fixed" / n / f"answers-{LAST}.jsonl")}
        mix[n] = texts(e01 / "mix" / n / f"answers-{LAST}.jsonl")
        if e02:
            mine = {way: texts(e02 / n / f"answers-{way}.jsonl") for way in WAYS}
            line_table({t["id"]: t for t in questions(data / n)}, Line(data / n, EXAMPLE_NAMES), {0: out[n]["untrained"], LAST: out[n][PLAIN]}, mine)       # stops where E02 itself would stop
            out[n] |= mine
        if e03:
            out[n] |= {arm: texts(e03 / arm / n / f"answers-{LAST}.jsonl") for arm in ARMS}
    return out, mix


def ways(*folders):
    """Part 1."""
    data, (answers, mix), table, controls = folders[0], the_answers(*folders), {}, {}
    for n, said in answers.items():
        tests, line = read(data / n / "tests.jsonl"), Line(data / n, EXAMPLE_NAMES)
        three, less = trios(tests, GROUP), trios(tests, "B")
        first = {t["id"]: said[PLAIN if refuses(said["untrained"][t["id"]]) else "untrained"][t["id"]] for x in three.values() for t in x.values()}
        against = lambda way: [(o, said[o]) for o in (PLAIN, WRITTEN, *(("read",) if way == "conflict" else ())) if o in said and o != way]
        table[n] = {way: numbers(three, line, mine, against(way)) for way, mine in {**said, **({FIRST: first} if WRITTEN in said else {})}.items()}
        controls[n] = {"asked 24 times (B), all three right": {way: part(whole(less, line, said[way]).values()) for way in (PLAIN, *ARMS) if way in said},
                       **{f"{what} takes the name": takes_the_name(tests, line, mine, groups) for what, mine, groups in (
                           ("untrained model, all facts,", said["untrained"], "ABCD"), ("plain adapter, never asked (A),", said[PLAIN], "A"), ("arm mix, never asked (A),", mix[n], "A"),
                           ("arm mix, drilled without a stable answer (D),", mix[n], "D"), *((f"arm {arm}, never asked (A),", said[arm], "A") for arm in ARMS if arm in said))}}
    return {"verdicts": decide(table), "means": over_lines(table), "message by message": beside(table), "controls": over_lines(controls), "controls line by line": controls, "per_line": table}


def over_sizes(data, runs):
    """Part 2. runs: size -> folder, or None if it was closed for good. Which sizes count is decided as for the gap in E05, so without the two names from the examples of E02."""
    lines, table, controls, counts = names(the_card(data)), {}, {}, {}
    if set(runs) != set(OF_SIZE):
        raise SystemExit(f"all five sizes, please, with a dash for one that was closed for good: {', '.join(OF_SIZE)}")
    cards = {s: registered(OF_SIZE[s]) for s in OF_SIZE if runs[s]}
    stop([f"{s}: {w}" for s, c in cards.items() for w in problems(data, runs[s], lines, c["checkpoints"], c["arms"], c["settings"], c["data"], plans=c["plan"])])
    for s in cards:
        table[s], controls[s], recall, accepted = {}, {}, [], []
        for n in lines:
            tests, line, bare = read(data / n / "tests.jsonl"), Line(data / n, EXAMPLE_NAMES), Line(data / n)
            untrained, plain, mix = (texts(runs[s] / arm / n / f"answers-{k}.jsonl") for arm, k in (("fixed", 0), ("fixed", LAST), ("mix", LAST)))
            table[s][n] = numbers(trios(tests, STORED), line, plain)
            controls[s][n] = {f"{what} takes the name": takes_the_name(tests, line, mine, groups) for what, mine, groups in (
                ("untrained model, all facts,", untrained, "ABCD"), ("plain adapter, never asked (A),", plain, "A"), ("arm mix, never asked (A),", mix, "A"),
                ("arm mix, drilled without a stable answer (D),", mix, "D"))}
            of = lambda kind, groups, c: part([t for t in tests if t["test"] == kind and t["group"] in groups], lambda t: bare.judge(t, plain[t["id"]]) == c)
            recall.append(of("closed", STORED, "old"))
            accepted.append(of("corr", "A", "new"))
        counts[s] = {"recall of S": float(sum(recall) / len(lines)), "accepted corrections of A": float(sum(accepted) / len(lines))}
    small = [s for s, v in counts.items() if v["recall of S"] < float(sizes.STORED) - EPS or v["accepted corrections of A"] < float(sizes.LEFT) - EPS]
    points = {s: {n: float(100 * v["all_three"]) for n, v in t.items()} for s, t in table.items()}
    missing = [s for s in OF_SIZE if s not in cards]
    trend = {"sentence": f"no sentence: without {sizes.named(missing)} the five registered sizes are not complete"} if missing else sizes.confirmed(points, small, TREND, NO_TREND, ends=("low", "high"))
    turned = {n: {s: table[s][n] for s in cards} for n in lines}
    return {"trend": trend, "which sizes count": counts, "means": over_lines(turned), "controls": over_lines({n: {f"{s}: {k}": v for s in cards for k, v in controls[s][n].items()} for n in lines}),
            "controls line by line": controls, "per_line": table}


def draw(*folders, out, number=100):
    """A random sample of the answers in the trios of the remedies and of the written facts, as the lead reads it, and the key, which stays closed until the labels are committed."""
    data, (answers, _), rows = folders[0], the_answers(*folders), []
    for n, said in answers.items():
        line, three = Line(data / n, EXAMPLE_NAMES), trios(read(data / n / "tests.jsonl"), GROUP)
        for way in (w for w in (*JUDGED, WRITTEN, *ARMS) if w in said):
            for t in (t for x in three.values() for t in x.values()):
                text = said[way][t["id"]]
                row = {"line": n, "step": 0 if way == WRITTEN else WAYS.get(way, {}).get("step", LAST), "run": way, "id": t["id"], "group": t["group"], "test": t["test"], "class": line.judge(t, text), "text": text}
                rows.append((row | {"label": label_of(row)}, t))
    if not rows:
        raise SystemExit("E02 and E03 are both closed, so there is no comparison and nothing to read")
    some = random.Random("slad-audit-E07").sample(rows, number)
    write(out, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(out.with_name(out.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(rows)


def percent(v):
    return f"{100 * v['mean']:5.1f}% [{100 * v['low']:.1f}, {100 * v['high']:.1f}]"


def main():
    what, *rest = sys.argv[1:] or [""]
    if what == "register" and len(rest) == 1:
        print(json.dumps(register(pathlib.Path(rest[0])), indent=1))
        return
    folder = lambda x: None if x == "-" else pathlib.Path(x)
    if what in ("draw", "ways") and len(rest) == 6:
        *folders, out = map(folder, rest)
        if folders[0] is None or folders[1] is None or (folders[3] is None) != (folders[4] is None):
            raise SystemExit("DATA and E01 are always needed, and E03 has two folders or none")
        if what == "draw":
            print(f"100 of {draw(*folders, out=out)} answers; the key stays closed until the labels are committed")
            return
        found = ways(*folders)
        print("All three right, mean over the lines and 95% interval")
        for way, v in found["means"].items():
            print(f"  {way:16s} {percent(v['all_three'])}")
        print(f"Comparisons at {100 * LEVEL:.4f}%, points")
        for name, v in found["verdicts"].items():
            print(f"  {name:20s} {v['verdict']}" + (f"  {100 * v['mean']:+.1f} [{100 * v['low']:+.1f}, {100 * v['high']:+.1f}]" if "mean" in v else ""))
    elif what == "sizes" and len(rest) > 2:
        found, out = over_sizes(pathlib.Path(rest[0]), {k: folder(v) for k, v in (x.split("=", 1) for x in rest[2:])}), pathlib.Path(rest[1])
        for s, v in found["means"].items():
            print(f"{s:6s} all three right: {percent(v['all_three'])}   {found['which sizes count'][s]}")
        print(found["trend"]["sentence"], {k: found["trend"].get(k) for k in ("mean", "low", "high")})
    else:
        raise SystemExit(__doc__)
    write(out, json.dumps(found, default=float, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
