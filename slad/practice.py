"""E11: what practice with news does at three learning rates. The rules are in cards/E11-practice-with-news.md. No model is needed here.

    python -m slad.practice register RATE PRACTICE_DATA TOKENIZER_DIR > cards/E11-RATE.json         (RATE:101,102 gives the registration of the trial instead)
    python -m slad.practice evaluate DATA PRACTICE_DATA E05_RUNS OUT.json 5e-5=RUNS 2e-4=CONTROL,RUNS 4e-4=CONTROL,RUNS

RATE is written as in the card. DATA holds the lines as E05 and E10 used them, PRACTICE_DATA the same lines with the files of slad.build_cure and slad.build_guard. RUNS are the trainings with practice at this rate, CONTROL those of E10. At 5e-5 the control is E05_RUNS.
4e-4:read,guard=CONTROL,RUNS if only these arms are complete, 4e-4=- if none is, or if the control is missing. Everything that is missing or differs from the registrations stops the program, and so does a number that E05, E07 or E10 has published and that comes out
differently. Shares are fractions of one.
"""
import json
import math
import pathlib
import statistics
import sys

from . import analyse, build_cure, build_guard, cured, dose, rescued, selective, sizes
from .analyse import EPS, grade, interval, line_numbers, mean, problems, scores
from .dose import LAST, LOWEST, over
from .judge import Line
from .rescue import EXAMPLE_NAMES
from .rescued import texts
from .shared import checksums, code_id, read, write

RATES = (LOWEST, "2e-4", "4e-4")
RESCUE = RATES[1:]                              # where there may be corrections to bring back: questions 1 and 2
ARMS = (*build_cure.ARMS, build_guard.ARM)      # read, conflict, guard
CONTROL, BARE = "control", "untrained"
PAIR, LOOK = ("conflict", "read"), ("guard", "conflict")
CLAIMS = len(RESCUE) * (1 + len(ARMS) + 1) + len(RATES) * (len(ARMS) + 1)       # the loss, each arm against the middle, conflict against read; the trios of each arm, guard against conflict
LEVEL = 1 - 0.05 / CLAIMS
POINT = 3.94999222088                           # the critical value for twelve lines at this level, as the card names it
HALF = 0.5
OPEN, UNLEARNT = "NO DIFFERENCE SHOWN", "NOT MEASURABLE"
STARTER = "more_arms.py"
RESULTS = sizes.ROOT / "results"


def register(rate, data, tok, lines=None):
    """All settings are those of the control at this rate. The files of arms read and conflict and their plan of scoring must be those of E03."""
    strong, cure = dose.the_card(rate), selective.registered("E03")
    lines = lines or strong["lines"]
    names = [f"line-{n:03d}" for n in lines]
    files, plan = {n: checksums(data / n) for n in names}, analyse.plans(tok, data, names, ARMS, [LAST])
    guard = f"train-{build_guard.ARM}.jsonl"
    selective.stop([f"{n} is not the line of E03" for n in names if n in cure["data"] and {k: v for k, v in files[n].items() if k != guard} != cure["data"][n]]
                   + [f"{arm}/{n}: another plan of scoring than in E03" for arm in cure["arms"] for n in names if n in cure["data"] and plan[arm][n] != cure["plan"][arm][n]])
    return {**{k: v for k, v in strong.items() if k not in ("least_push", "calibration")}, "card": "E11", "rate": rate, "lines": lines, "arms": list(ARMS), "checkpoints": [LAST],
            "starter": {k: v for k, v in code_id(strong["settings"]["engine"], STARTER).items() if k == STARTER}, "data": files, "plan": plan}


# ---------------- the three questions

def claim(xs):
    """The interval of a claim. For twelve lines the card names the critical value, so that no two programs differ in its last digits."""
    xs = [float(x) for x in xs]
    m, sd = statistics.mean(xs), statistics.stdev(xs)
    h = (POINT if len(xs) == 12 else analyse.t95(len(xs) - 1, LEVEL)) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def brought_back(table, arms):
    """The first question. table: line -> untrained, control and the arms -> numbers of the rule of E03."""
    kept, rescued.interval = rescued.interval, lambda xs, _: claim(xs)
    try:
        found = rescued.verdicts({n: {"plain" if who == CONTROL else who: v for who, v in t.items()} for n, t in table.items()}, arms, cured.PRICES)
    finally:
        rescued.interval = kept
    return {a: v | {"costs": [k for k, x in v["price"].items() if x["low"] > rescued.LOSS + EPS]} for a, v in found.items()}


def ahead(more, less, names):
    """The sentence about a difference that has a direction. more, less: one share per line."""
    found = claim(x - y for x, y in zip(more, less, strict=True))
    return {"verdict": names[0] if found["low"] > EPS else names[1] if found["high"] < -EPS else OPEN, "difference": found}


def which_practice(table):
    """The second question, whatever the first one says."""
    return ahead(*([t[a]["corrections"] for t in table.values()] for a in PAIR), ("CONFLICT ACCEPTS MORE", "READ ACCEPTS MORE"))


def both_right(share, without):
    """The third question, an arm against the control. share, without: the share of right trios of every line with and without practice."""
    found, here = ahead(share, without, ("MORE OFTEN THAN WITHOUT PRACTICE", "LESS OFTEN THAN WITHOUT PRACTICE")), claim(share)
    if found["difference"]["low"] > EPS and here["low"] > HALF + EPS:
        found["verdict"] = "BOTH, MORE OFTEN THAN NOT"
    return {"verdict": found["verdict"], "right trios": here, "minus the control": found["difference"]}


def look_alikes(guard, conflict):
    """The third question, what practice with look-alikes adds."""
    return ahead(guard, conflict, ("GUARD MORE OFTEN", "CONFLICT MORE OFTEN"))


def answers(table, trios, arms, rate):
    """All verdicts of one rate. table: line -> who -> numbers of the rule of E03, trios: line -> who -> numbers of the trios."""
    right, recall = {w: [t[w]["all_three"] for t in trios.values()] for w in (CONTROL, *arms)}, mean(t[CONTROL]["recall_C"] for t in table.values())
    out = {"3": {a: both_right(right[a], right[CONTROL]) for a in arms}}
    if set(LOOK) <= set(arms):
        out["guard against conflict"] = look_alikes(*(right[a] for a in LOOK))
    if rate in RESCUE:
        out["1"] = brought_back(table, arms)
        if set(PAIR) <= set(arms):
            out["2"] = which_practice(table)
    if recall < analyse.MIN_RECALL:                 # the control did not learn the facts: the numbers stay, no verdict does
        for v in (*out["3"].values(), *out.get("1", {}).values(), *(out[k] for k in ("2", "guard against conflict") if k in out)):
            v["verdict"] = UNLEARNT
    return out | {"recall of C in the control": float(recall), "updates taken": {w: float(mean(t[w]["updated"] for t in trios.values())) for w in (CONTROL, *arms)}}


# ---------------- from files

def numbers_of(data, folder, step, right=None):
    """The numbers of E01 for one training of a line, and the reading tasks that the untrained model solves."""
    rows = grade(data, folder, step), scores(data, folder, step)
    right = frozenset(r["id"] for r in rows[0] if r["test"] == "read" and r["class"] == "right") if right is None else right
    return line_numbers(*rows, right, d_stored=True), right


def trios_of(data, said, group=selective.GROUP):
    """who -> numbers of the trios of this group. said: who -> id -> answer. Gained and lost are counted against the control."""
    line, three = Line(data, EXAMPLE_NAMES), selective.trios(read(data / "tests.jsonl"), group)
    return {who: selective.numbers(three, line, mine, [("the control", said[CONTROL])] if who in ARMS else []) for who, mine in said.items()}


def as_published(rate, data, old, control, lines):
    """All numbers of the control, of its trios and of the untrained model must come out as they were published: by E05 and E07 for the lowest rate, by E10 for the others. Returns how many were compared."""
    if rate == LOWEST:
        return dose.as_published(dose.table_of(data, old, old, lines, dose.the_card(LOWEST)["arms"]), dose.trios_of(data, old, old, lines))
    known, table = json.loads((RESULTS / "E10" / "dose.json").read_text(encoding="utf-8"))["line by line"][rate], dose.table_of(data, old, control, lines, ["fixed"])["fixed"]
    here = {"arm fixed": {n: t[LAST] for n, t in table.items()}, "untrained": {n: t[0] for n, t in table.items()}, "trios": dose.trios_of(data, old, control, lines)}
    pairs = [(f"{rate}, {what}, {n}, {k}", v, here[what][n].get(k)) for what in here for n, x in known[what].items() for k, v in x.items()]
    selective.stop([f"{what} is published as {v}, here {w and float(w)}" for what, v, w in pairs if w is None or abs(v - float(w)) > 1e-6])
    return len(pairs)


def in_detail(table, trios, practised):
    """what -> one row of numbers per line: everything that is reported without a verdict. practised: the trios of the facts of D."""
    who, rows = list(next(iter(table.values()))), {}
    minus = lambda x, y, keys=None: {k: x[k] - y[k] for k in keys or x if k in x and k in y}
    for w in who:
        rows[w] = [t[w] for t in table.values()]
        rows[f"trios, {w}"], rows[f"trios of D, {w}"] = ([t[w] for t in x.values()] for x in (trios, practised))
        rows[f"update told apart, {w}"] = [{f"{x} {g}": t[w][f"told_apart_{x}_{g}"] for x in ("helper", "friend") for g in "CA"} for t in table.values()]
        if w != BARE:
            rows[f"lost, {w}"] = [{k: t[BARE][f"accept_{k}"] - t[w][f"accept_{k}"] for k in "ABC"} | minus(t[BARE], t[w], ("far", "reading", "general")) for t in table.values()]
        if w in ARMS:
            for what in ("", "trios, ", "trios of D, "):
                rows[f"{what}{w} - control"] = [minus(x, y) for x, y in zip(rows[what + w], rows[what + CONTROL])]
            rows[f"gain of C minus gain of A, {w}"] = [{"corrections": (t[w]["accept_C"] - t[CONTROL]["accept_C"]) - (t[w]["accept_A"] - t[CONTROL]["accept_A"])} for t in table.values()]
    return rows


def signals(table, arms):
    """Those of E03. Its program knows two arms by name, so every arm takes the place of the first one."""
    first, out = build_cure.ARMS[0], {}
    for a in arms:
        found = cured.signals({n: {cured.CONTROL: t[CONTROL], first: t[a], build_cure.ARMS[1]: {}} for n, t in table.items()})
        out |= {k.replace(cured.CONTROL, CONTROL) if k.startswith(cured.CONTROL) else k.replace(first, a, 1).replace(cured.CONTROL, CONTROL): v for k, v in found.items() if k.startswith((first, cured.CONTROL))}
    return out


def reads_less(lost):
    """The sentence of E01 (definitions, section 10): did both far facts and reading fall?"""
    return all(interval([t[k] for t in lost])["low"] > 0 for k in ("far", "reading"))


def evaluate(data, more, old, runs):
    """runs: rate -> (folder of the control, folder of the trainings with practice, its complete arms). A rate without a result has no arm."""
    if set(runs) != set(RATES):
        raise SystemExit(f"all three rates, please, with a dash for one without a result: {', '.join(RATES)}")
    first, lines, wrong = dose.the_card(LOWEST), selective.names(selective.the_card(data)), []
    checks = [(LOWEST, data, old, first, first["arms"])]
    for r, (control, folder, arms) in runs.items():
        if arms:
            checks += [(f"{r}, control", data, control, dose.the_card(r), ["fixed"])] if r != LOWEST else []
            checks += [(f"{r}, practice", more, folder, selective.registered(f"E11-{r}"), arms)]
    for name, where, folder, card, arms in checks:
        found = [] if selective.names(card) == lines else ["other lines than in E07"]
        wrong += [f"{name}: {w}" for w in found + problems(where, folder, lines, card["checkpoints"], arms, card["settings"], card["data"], plans=card["plan"])]
    wrong += [f"{n}: other facts or tests with practice than without" for n in lines for f, h in checksums(data / n).items() if checksums(more / n).get(f) != h]
    selective.stop(wrong)
    out, by_line, again = {}, {}, as_published(LOWEST, data, old, old, lines)
    for r in RATES:
        control, folder, arms = runs[r]
        if not arms:
            continue
        again, table, trios, practised, losses = again + (as_published(r, data, old, control, lines) if r != LOWEST else 0), {}, {}, {}, {}
        for n in lines:
            places = {CONTROL: control / "fixed" / n, **{a: folder / a / n for a in arms}}
            bare, right = numbers_of(data / n, old / "fixed" / n, 0)
            table[n] = {BARE: bare, **{who: numbers_of(data / n, place, LAST, right)[0] for who, place in places.items()}}
            said = {BARE: texts(old / "fixed" / n / "answers-0.jsonl"), **{who: texts(place / f"answers-{LAST}.jsonl") for who, place in places.items()}}
            trios[n], practised[n] = trios_of(data / n, said), trios_of(data / n, said, "D")
            for who, place in places.items():
                losses.setdefault(who, []).append(json.loads((place / "stat.json").read_text(encoding="utf-8"))["loss"])
        ruled, rows = {n: {who: cured.for_the_rule(v) for who, v in t.items()} for n, t in table.items()}, in_detail(table, trios, practised)
        out[r] = {"arms": list(arms), **answers(ruled, trios, arms, r), "95%": {what: over(x) for what, x in rows.items()}, "signals": signals(table, arms),
                  "reads less in general": {w: reads_less(rows[f"lost, {w}"]) for w in (CONTROL, *arms)}, "loss per answer token": {who: cured.learning(x) for who, x in losses.items()}}
        by_line[r] = {what: dict(zip(lines, x)) for what, x in rows.items()} | {"rule": ruled}
    return {"level": LEVEL, "published numbers that came out again": again, "without a result": [f"{r}, arm {a}" for r in RATES for a in ARMS if a not in runs[r][2]], "rates": out, "line by line": by_line}


def sentences(found):
    """The verdicts of one rate, one sentence each."""
    out = [f"1. {a}: {v['verdict']}" for a, v in found.get("1", {}).items()] + ([f"2. {found['2']['verdict']}"] if "2" in found else [])
    out += [f"3. {a}: {v['verdict']}" for a, v in found["3"].items()]
    return out + ([f"3. guard against conflict: {found['guard against conflict']['verdict']}"] if "guard against conflict" in found else [])


def main():
    what, *rest = sys.argv[1:] or [""]
    if what == "register" and rest[0].partition(":")[0] in RATES:
        from .register import tokenizer
        (rate, _, some), model = rest[0].partition(":"), dose.the_card(LOWEST)["settings"]["model"]
        print(json.dumps(register(rate, pathlib.Path(rest[1]), tokenizer(rest[2], model), [int(n) for n in some.split(",") if n]), indent=1, allow_nan=False))
    elif what == "evaluate":
        runs = {}
        for word in rest[4:]:
            (rate, _, some), folders = word.split("=", 1)[0].partition(":"), word.split("=", 1)[1]
            *control, folder = (rest[2] if rate == LOWEST else None, *folders.split(","))[-2:]
            runs[rate] = (None, None, ()) if folders == "-" else (pathlib.Path(control[0]), pathlib.Path(folder), tuple(a for a in ARMS if not some or a in some.split(",")))
        found = evaluate(*map(pathlib.Path, rest[:3]), runs)
        write(rest[3], json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        for r in RATES:
            print(r, *(sentences(found["rates"][r]) if r in found["rates"] else ["no result"]), sep="\n   ")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
