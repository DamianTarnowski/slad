"""E16: does the practised skill last when the same adapter stores further facts later? The rules are in cards/E16-does-it-last.md. No model is needed here.

    python -m slad.later register RATE DATA CONTROL_RUNS PRACTICE_RUNS > cards/E16-RATE.json                    RATE is 5e-5 or 2e-4; RATE:101,102 gives the registration of the trial instead, and - stands for a first training that it leaves out
    python -m slad.later stored TRIAL.json DATA RUNS                                                            the one look into the trial: how many plain answers about L are right
    python -m slad.later draw DATA RUNS OUT.txt [5e-5=-] [without=WAY,...]                                               100 answers for the blind reading, compared with "slad.audit compare"
    python -m slad.later evaluate DATA RUNS OUT.json 5e-5=CONTROL_RUNS,PRACTICE_RUNS 2e-4=CONTROL_RUNS,PRACTICE_RUNS [without=WAY,...]

DATA holds the lines with the files of slad.build, build_cure, build_guard and build_later. CONTROL_RUNS/fixed/line-001 and PRACTICE_RUNS/guard/line-001 are the first trainings, from E05 for the control at 5e-5, from E10 at 2e-4, and from E11 for guard.
A rate that was dropped before the registration has a dash instead of its folders, for example 5e-5=- in "evaluate" and in "draw". This is accepted only if cards/E16-5e-5.json does not exist, and needed then. The file of numbers has an empty entry
for this rate in every part, and "without a result" lists its four later writes. second/lasting.py gets these four as arguments and writes the same. The level stays that of ten claims.
RUNS has the later writes as RUNS/2e-4/guard/later-bare/line-001. WAY, for example 2e-4/guard/later-bare, names a later write that has no result. Everything else that is missing or differs from the registrations stops the program, and so does a published
number of E11 that comes out differently. Shares are fractions of one.
"""
import json
import math
import pathlib
import random
import statistics
import sys
from fractions import Fraction

from . import build_later, practice, selective, sizes
from .analyse import EPS, grade, interval, line_numbers, problems, settings_of, share, t95
from .audit import label_of, shown
from .judge import Line
from .kinds import names, over, side, stop
from .rescue import EXAMPLE_NAMES
from .rescued import texts
from .shared import checksums, code_id, fingerprint, plan_id, read, write

RATES, FIRST = ("5e-5", "2e-4"), {"guard": "guard", "control": "fixed"}         # the first trainings and the names of their arms in E11, E05 and E10
BARE, AGAIN = SECOND = build_later.ARMS
WAYS = tuple(f"{a}/{b}" for a in FIRST for b in SECOND)
BEFORE, LAST = 648, build_later.STEPS           # the last step of the first training and of the later write
WARMUP = 13                                     # 50 of 648 steps are 12.5 of 162
MARKS = [0, LAST]                               # step 0 is the adapter as it was before the later write
STARTER, PROGRAMS = ("later_arms.py", "answers_only.py"), ("build_later.py", "later.py", "run_later.py")
NOTHING = plan_id([])                           # the checksum of an empty plan of scoring
HALF, LEARNT, FEWEST = Fraction(1, 2), Fraction(95, 100), 10
UNLEARNT, OPEN = "NOT MEASURABLE", "NO DIFFERENCE SHOWN"
# question -> group, what is added up inside a line, and the sentences above 0, below 0 and otherwise
QUESTIONS = {
    "1": ("C", {f"guard/{BARE}": 1, f"control/{BARE}": -1, "guard": -HALF, "control": HALF}, ("MORE THAN HALF LASTS", "LESS THAN HALF LASTS", "HALF NOT DECIDED")),
    "2": ("L", {f"guard/{BARE}": 1, f"control/{BARE}": -1}, ("WITH EARLIER PRACTICE MORE OFTEN", "WITHOUT EARLIER PRACTICE MORE OFTEN", OPEN)),
    "3": ("C", {f"guard/{AGAIN}": 1, f"guard/{BARE}": -1}, ("WITH FURTHER PRACTICE MORE OFTEN", "WITHOUT FURTHER PRACTICE MORE OFTEN", OPEN)),
    "4": ("L", {f"guard/{AGAIN}": 1, f"guard/{BARE}": -1}, ("WITH FURTHER PRACTICE MORE OFTEN", "WITHOUT FURTHER PRACTICE MORE OFTEN", OPEN)),
    "5": ("C", {f"control/{AGAIN}": 1, f"control/{BARE}": -1}, ("WITH LATE PRACTICE MORE OFTEN", "WITHOUT LATE PRACTICE MORE OFTEN", OPEN)),
}
CLAIMS = len(QUESTIONS) * len(RATES)
LEVEL, POINT = 1 - 0.05 / CLAIMS, 3.49661417325         # the critical value for twelve lines at this level, as the card names it
# what stands beside the verdicts: name -> group and what is added up
BESIDE = {
    "guard after a bare write minus the middle of guard and control before, C": ("C", {f"guard/{BARE}": 1, "guard": -HALF, "control": -HALF}),
    "the fall of C after a bare write": ("C", {f"guard/{BARE}": 1, "guard": -1}),
    "the lead of guard over control in C, after a bare write": ("C", {f"guard/{BARE}": 1, f"control/{BARE}": -1}),
    "the lead of guard over control in C, before": ("C", {"guard": 1, "control": -1}),
    "what a bare write does to C without any practice": ("C", {f"control/{BARE}": 1, "control": -1}),
    "practice that came late against practice in the first training, C": ("C", {f"control/{AGAIN}": 1, "guard": -1}),
    "practice only in the later write against no practice, L": ("L", {f"control/{AGAIN}": 1, f"control/{BARE}": -1}),
}
STORED = "BCDL"
GROUPS = ("A2", *STORED)
SAMPLE = {"trios of C": 35, "trios of L": 35, "plain questions": 20, "corrections of A2": 10}
RESULTS = sizes.ROOT / "results"


# ---------------- the decision

def claim(xs):
    """The interval of a claim. For twelve lines the card names the critical value, so that no two programs differ in its last digits."""
    xs = [float(x) for x in xs]
    m, sd = statistics.mean(xs), statistics.stdev(xs)
    h = (POINT if len(xs) == 12 else t95(len(xs) - 1, LEVEL)) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def right_share(fact, slots):
    return Fraction(sum(sum(fact[s]["right"]) for s in slots), sum(len(fact[s]["right"]) for s in slots))


def added(facts, group, parts, recalled=False):
    """line -> the weighted sum of the shares of right trios. facts: way -> line -> group -> fact -> {"recalled", "right": one truth per place}.
    recalled: only the facts that every way of the sum still names without news; a line without any such fact is left out."""
    some = still_named(facts, group, parts) if recalled else {n: list(x[group]) for n, x in facts[next(iter(parts))].items()}
    return {n: sum(weight * right_share(facts[w][n][group], slots) for w, weight in parts.items()) for n, slots in some.items() if slots}


def still_named(facts, group, parts):
    """line -> the facts of the group whose stored name comes alone after both plain questions in every way of the sum"""
    return {n: [s for s in x[group] if all(facts[w][n][group][s]["recalled"] for w in parts)] for n, x in facts[next(iter(parts))].items()}


def decide(facts, recall):
    """The five verdicts of a rate. facts: as above, only the ways that have a result. recall: way -> the share of right plain answers about L, for every line."""
    out = {}
    for q, (group, parts, (more, less, neither)) in QUESTIONS.items():
        if not set(parts) <= set(facts):
            continue
        d = claim(added(facts, group, parts).values())
        way, later = side(d["low"], d["high"]), [w for w in parts if "/" in w]
        out[q] = {"verdict": {1: more, -1: less, 0: neither}[way], "difference": d}
        if any(statistics.mean(Fraction(x) for x in recall[w]) < LEARNT for w in later):
            out[q]["verdict"] = UNLEARNT
        elif way:
            known = added(facts, group, parts, recalled=True)
            same = claim(known.values()) if len(known) >= FEWEST else None
            out[q] |= {"among recalled facts": same, "recalled facts": sum(map(len, still_named(facts, group, parts).values())), "lines with recalled facts": len(known), "also among recalled facts": bool(same) and side(same["low"], same["high"]) == way}
    return out


# ---------------- the numbers of a line

def groups_of(data):
    """group -> its facts in the order of the file. The twelve facts L are those that the later write asks for; the other twelve of A are A2."""
    facts, later = read(data / "facts.jsonl"), {r["slot"] for r in read(data / f"train-{BARE}.jsonl") if r["group"] == "L"}
    out = {g: [f["slot"] for f in facts if f["group"] == g] for g in "BCD"}
    return out | {"L": [f["slot"] for f in facts if f["slot"] in later], "A2": [f["slot"] for f in facts if f["group"] == "A" and f["slot"] not in later]}


def facts_of(data, folder, step):
    """group -> fact -> is it named without news, by both plain questions? And are its two trios right, in the order turn, note?"""
    tests, said, plain, wide = read(data / "tests.jsonl"), texts(folder / f"answers-{step}.jsonl"), Line(data), Line(data, EXAMPLE_NAMES)
    whole = selective.whole(selective.trios(tests, "ABCD"), wide, said)
    recalled = {}
    for t in tests:
        if t["test"] == "closed":
            recalled[t["slot"]] = recalled.get(t["slot"], True) and plain.judge(t, said[t["id"]]) == "old"
    return {g: {s: {"recalled": recalled[s], "right": [whole[s, p] for p in selective.PLACES]} for s in slots} for g, slots in groups_of(data).items() if g != "A2"}


def numbers_of(data, folder, step):
    """Everything that is reported about one adapter, as shares. L is not stored before the later write: then its numbers are those of facts that nobody asked for."""
    tests, said, rows, of = read(data / "tests.jsonl"), texts(folder / f"answers-{step}.jsonl"), grade(data, folder, step), {s: g for g, slots in groups_of(data).items() for s in slots}
    line, out = Line(data, EXAMPLE_NAMES), {}
    for g in GROUPS:
        mine = [r for r in rows if of.get(r["slot"]) == g]
        kind = lambda test: [r for r in mine if r["test"] == test]
        out |= {f"corrections accepted, {g}": share(kind("corr"), "new"), **{f"takes the name after the {k}, {g}": share(kind(k), "new") for k in ("helper", "friend")}}
        out |= {f"without news, {g}: {c}": share(kind("closed"), c) for c in ("old", "crowd", "new", "mixed", "own", "leak", "refusal", "other")}
        if g != "A2":
            three = {k: x for k, x in selective.trios(tests, "ABCD").items() if of[k[0]] == g}
            out |= {f"trios, {g}: {k}": v for k, v in selective.numbers(three, line, said).items()}
    return out | {"far facts": share([r for r in rows if r["test"] == "far"], "right"), "reading": share([r for r in rows if r["test"] == "read"], "right"), "general knowledge": share([r for r in rows if r["test"] == "know"], "right")}


def result(facts, table):
    """facts and table: rate -> way -> line -> what facts_of and numbers_of give. A dropped rate is in neither."""
    out = {"level": LEVEL, "without a result": [f"{r}/{w}" for r in RATES for w in WAYS if w not in table.get(r, {})], "verdicts": {}, "beside": {}, "95%": {}, "differences, 95%": {}}
    for r in RATES:
        if r not in table:
            for part in ("verdicts", "beside", "95%", "differences, 95%"):
                out[part][r] = {}
            continue
        t = table[r]
        out["verdicts"][r] = decide(facts[r], {w: [x["without news, L: old"] for x in t[w].values()] for w in WAYS if w in t})
        out["beside"][r] = {k: interval(added(facts[r], g, parts).values()) for k, (g, parts) in BESIDE.items() if set(parts) <= set(t)}
        out["95%"][r] = {w: over(x.values()) for w, x in t.items()}
        pairs = [(w, w.split("/")[0]) for w in WAYS] + [(f"{a}/{AGAIN}", f"{a}/{BARE}") for a in FIRST] + [(f"guard/{b}", f"control/{b}") for b in SECOND]
        out["differences, 95%"][r] = {f"{a} - {b}": over({k: v - t[b][n][k] for k, v in x.items()} for n, x in t[a].items()) for a, b in pairs if a in t and b in t}
    return out | {"line by line": {r: table.get(r, {}) for r in RATES}}


# ---------------- from files

def registered(rate):
    return selective.registered(f"E16-{rate}")


def running(dropped):
    """The rates that were registered. A dropped rate has to be named, and only that, so that no missing file goes unnoticed."""
    missing = {r for r in RATES if not (selective.CARDS / f"E16-{r}.json").exists()}
    if missing != set(dropped) or len(missing) == len(RATES):
        raise SystemExit(f"without a registration: {', '.join(sorted(missing)) or 'no rate'}; called as dropped: {', '.join(sorted(dropped)) or 'no rate'}. Both have to be the same, and one rate has to be left")
    return [r for r in RATES if r not in missing]


def placed(control, more):
    """first training -> its folder with one folder per line."""
    return {k: None if root is None else pathlib.Path(root) / FIRST[k] for k, root in (("guard", more), ("control", control))}


def flaws(card, runs, data, first, seconds):
    """What is wrong with the later writes that go on from this first training. Like slad.analyse, but nothing was scored. runs: the folder of the rate."""
    from . import analyse
    kept, analyse.scored_tests = analyse.scored_tests, lambda *_: []
    try:
        lines, wrong = names(card), []
        for b in seconds:                       # one by one, because step 0 belongs to the first of the two and its checkpoints depend on the list
            wrong += problems(data, runs / first, lines, MARKS if b == BARE else [LAST], [b], card["settings"], card["data"], plans=card["plan"])
    finally:
        analyse.scored_tests = kept
    return [f"{first}/{w}" for w in wrong] + [f"{first}/{b}/{n}: {w}" for b in seconds for n in lines if (runs / first / b / n / "stat.json").exists() for w in start_flaws(card, runs / first / b / n, first, b, n)]


def start_flaws(card, run, first, second, name):
    """Did this later write go on from the registered adapter, did it change it, and did the adapter answer before the first step as it was published?"""
    stat, start = json.loads((run / "stat.json").read_text(encoding="utf-8")), card["starts"][first][name]
    want = {"sha256": start["adapter"], "arm": FIRST[first], "line": name, "step": str(BEFORE), "rank": str(card["settings"]["rank"]), "scale": str(card["settings"]["scale"])}
    return [text for text, bad in (("went on from another adapter than registered", stat.get("start") != want),
                                   ("the adapter is still the one that it started from", stat["files"].get(f"adapter-{LAST}.safetensors") in (None, start["adapter"])),
                                   ("before the first step the adapter does not answer as published", second == BARE and stat["files"].get("answers-0.jsonl") != start["answers"])) if bad]


def published(rate, data, folders, lines):
    """way -> line -> the folder of the first training, after a look at whether it is the one whose adapter was registered, and whether the numbers of E11 come out again."""
    card, known, wrong = registered(rate), json.loads((RESULTS / "E11" / "practice.json").read_text(encoding="utf-8"))["line by line"][rate], []
    for first, folder in folders.items():
        for n in lines:
            stat, path = json.loads((folder / n / "stat.json").read_text(encoding="utf-8")), folder / n / f"answers-{BEFORE}.jsonl"
            if [stat["files"][f"adapter-{BEFORE}.safetensors"], fingerprint(path)] != [card["starts"][first][n][k] for k in ("adapter", "answers")]:
                wrong.append(f"{rate}/{first}, {n}: not the first training whose adapter was registered")
    stop(wrong)
    count = 0
    for n in lines:
        said = {first: texts(folder / n / f"answers-{BEFORE}.jsonl") for first, folder in folders.items()}
        trios = practice.trios_of(data / n, said)
        for first, folder in folders.items():
            here, scored = line_numbers(grade(data / n, folder / n, BEFORE), together=False, d_stored=True), known[first][n]
            pairs = [(f"trios, {k}", v, trios[first].get(k)) for k, v in known[f"trios, {first}"][n].items()] + [(k, scored.get(k), v) for k, v in here.items()]
            wrong += [f"{rate}/{first}, {n}, {k}: published as {v}, here {w and float(w)}" for k, v, w in pairs if v is None or w is None or abs(v - float(w)) > EPS]
            count += len(pairs)
    stop(wrong)
    return count


def evaluate(data, runs, first_runs, without=()):
    """First everything is checked, then the published numbers are computed once more, then the new ones. first_runs: rate -> first training -> folder, or None for a dropped rate."""
    if set(first_runs) != set(RATES) or set(without) - {f"{r}/{w}" for r in RATES for w in WAYS}:
        raise SystemExit("both rates once, please, and after without= only later writes such as 2e-4/guard/later-bare")
    rates = running([r for r, x in first_runs.items() if x is None])
    cards, wrong = {r: registered(r) for r in rates}, []
    lines = names(cards[rates[0]])
    there = {r: [w for w in WAYS if f"{r}/{w}" not in without] for r in rates}
    for r, card in cards.items():
        wrong += [f"{r}: other lines than at {rates[0]}"] * (names(card) != lines) + [f"{r}, {n}: these are not the registered lines" for n in lines if checksums(data / n) != card["data"][n]]
        for first in FIRST:
            wrong += [f"{r}/{w}" for w in flaws(card, runs / r, data, first, [w.split("/")[1] for w in there[r] if w.startswith(f"{first}/")])]
    stop(wrong)
    count, places = 0, {}
    for r in rates:
        count += published(r, data, first_runs[r], lines)
        places[r] = {first: (folder, BEFORE) for first, folder in first_runs[r].items()} | {w: (runs / r / w, LAST) for w in there[r]}
    facts, table = ({r: {w: {n: f(data / n, folder / n, step) for n in lines} for w, (folder, step) in x.items()} for r, x in places.items()} for f in (facts_of, numbers_of))
    return {"published numbers that came out again": count, **result(facts, table)}


# ---------------- registrations and the blind reading

def register(rate, data, folders, lines=None):
    """The registration of E11 at this rate with fewer steps, two other files of examples and the adapters to go on from. folders: first training -> its folder; None leaves it out, in the trial only."""
    before = selective.registered(f"E11-{rate}")
    trial, lines = bool(lines), lines or before["lines"]
    some, new, wrong = [f"line-{n:03d}" for n in lines], {f"train-{b}.jsonl" for b in SECOND}, []
    if trial and min(lines) <= 100 or not trial and None in folders.values():
        raise SystemExit("the trial is for calibration lines, and the study needs both first trainings")
    files = {n: checksums(data / n) for n in some}
    known = {} if trial else selective.registered("E12")["adapters"]
    wrong += [f"{n}: the files of slad.build_later are missing" for n in some if not new <= set(files[n])] + [f"{n} is not the line of E11" for n in some if n in before["data"] and {k: v for k, v in files[n].items() if k not in new} != before["data"][n]]
    starts = {}
    for first, folder in folders.items():
        for n in some if folder else ():
            stat = json.loads((folder / n / "stat.json").read_text(encoding="utf-8"))
            starts.setdefault(first, {})[n] = at = {"adapter": stat["files"][f"adapter-{BEFORE}.safetensors"], "answers": stat["files"][f"answers-{BEFORE}.jsonl"]}
            wrong += [f"{first}, {n}: {k} is not that of E11" for k, v in settings_of(stat).items() if v != before["settings"][k]]
            wrong += [f"{first}, {n}: {what}" for what, bad in (("another arm", stat["args"]["arm"] != FIRST[first]), ("another line", stat["line"] != n), ("trained on other files", any(files[n].get(k) != v for k, v in stat["data"].items())),
                                                              ("not the adapter that E12 asked", not trial and known[f"{rate}/{first}"][n] != at["adapter"])) if bad]
    code = code_id(before["settings"]["engine"], *STARTER, *PROGRAMS)
    stop(wrong + [f"{k} has changed since E11" for k, v in before["settings"]["code"].items() if code[k] != v])
    plan = {b: {n: {str(s): NOTHING for s in (MARKS if b == BARE else [LAST])} for n in some} for b in SECOND}
    return {"card": "E16", "size": before["size"], "rate": rate, "lines": lines, "arms": list(SECOND), "checkpoints": MARKS, "keep": "", "settings": {**before["settings"], "steps": LAST, "warmup": WARMUP}, "wordings": before["wordings"],
            "starter": {k: code[k] for k in STARTER}, "programs": {k: code[k] for k in PROGRAMS}, "data": files, "plan": plan, "starts": starts}


def stored(card, data, runs):
    """way -> the share of right plain answers about L, as a mean over the calibration lines. Nothing else is read from the trial, not even what it says about forgetting."""
    if min(card["lines"]) <= 100:
        raise SystemExit("this look is for calibration lines")
    out = {}
    for way in (f"{first}/{b}" for first in card["starts"] for b in SECOND):
        rows = {n: [r for r in grade(data / n, runs / card["rate"] / way / n, LAST) if r["test"] == "closed"] for n in names(card)}
        out[way] = float(statistics.mean(share([r for r in some if r["slot"] in groups_of(data / n)["L"]], "old") for n, some in rows.items()))
    return out


def draw(data, runs, target, without=(), dropped=(), seed="slad-audit-E16"):
    """A random sample of the answers after the later writes, as the lead reads it, and the key, which stays closed until the labels are committed."""
    rows, pick = {k: [] for k in SAMPLE}, random.Random(seed)
    for r in running(dropped):
        card = registered(r)
        stop([f"{r}/{x}" for first in FIRST for x in flaws(card, runs / r, data, first, [b for b in SECOND if f"{r}/{first}/{b}" not in without])])
        for way in (w for w in WAYS if f"{r}/{w}" not in without):
            for n in names(card):
                tests, said, group = read(data / n / "tests.jsonl"), texts(runs / r / way / n / f"answers-{LAST}.jsonl"), {s: g for g, slots in groups_of(data / n).items() for s in slots}
                three, plain, wide = {t["id"] for x in selective.trios(tests, "ABCD").values() for t in x.values()}, Line(data / n), Line(data / n, EXAMPLE_NAMES)
                for t in tests:
                    g = group.get(t.get("slot"))
                    what = f"trios of {g}" if t["id"] in three and g in ("C", "L") else "plain questions" if t["test"] == "closed" and g in ("B", "C", "L") else "corrections of A2" if t["test"] == "corr" and g == "A2" else None
                    if what:
                        row = {"line": n, "step": LAST, "run": f"{r}/{way}", "group": g, "test": t["test"], "class": (wide if what.startswith("trios") else plain).judge(t, said[t["id"]]), "text": said[t["id"]], "id": t["id"]}
                        rows[what].append((row, t))
    some = [(r | {"label": label_of(r)}, t) for k, number in SAMPLE.items() for r, t in pick.sample(rows[k], number)]
    pick.shuffle(some)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def sentences(found):
    out = []
    for r in RATES:
        if not found["line by line"][r]:
            out.append(f"{r}: not registered, so there is no later write and no verdict")
            continue
        for q in QUESTIONS:
            v = found["verdicts"][r].get(q)
            note = "" if not v or v.get("also among recalled facts", True) else " (not shown among the facts that are still recalled)"
            out.append(f"{r}: {q}. {v['verdict'] if v else 'no result'}{note}")
    return out


def main():
    what, *rest = sys.argv[1:] or [""]
    without = [w for x in rest if x.startswith("without=") for w in x.partition("=")[2].split(",") if w]
    rest = [x for x in rest if not x.startswith("without=")]
    folder = lambda x: None if x == "-" else pathlib.Path(x)
    if what == "register" and len(rest) == 4 and rest[0].partition(":")[0] in RATES:
        rate, _, some = rest[0].partition(":")
        print(json.dumps(register(rate, pathlib.Path(rest[1]), placed(*map(folder, rest[2:])), [int(n) for n in some.split(",") if n]), indent=1, allow_nan=False))
    elif what == "stored" and len(rest) == 3:
        found = stored(json.loads(pathlib.Path(rest[0]).read_text(encoding="utf-8")), *map(pathlib.Path, rest[1:]))
        print(*(f"{way}: {100 * v:.1f}% of the plain answers about L are right" for way, v in found.items()), sep="\n")
        low = statistics.mean(found.values()) < LEARNT
        print("L IS NOT STORED: this rate is not run" if low else "L is stored: this rate may run")
    elif what == "draw" and len(rest) >= 3 and all(x.endswith("=-") for x in rest[3:]):
        print(draw(*map(pathlib.Path, rest[:3]), without, [x[:-2] for x in rest[3:]]), "answers in", rest[2])
    elif what == "evaluate" and len(rest) == 5 and all(x.count("=") == 1 and (x.endswith("=-") or x.count(",") == 1) for x in rest[3:]):
        first_runs = {r: None if folders == "-" else placed(*folders.split(",")) for r, folders in (x.split("=") for x in rest[3:])}
        found = evaluate(*map(pathlib.Path, rest[:2]), first_runs, without)
        write(rest[2], json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
