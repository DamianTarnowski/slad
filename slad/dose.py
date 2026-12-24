"""E10: what two, four and eight times the lowest learning rate do to stored facts. The rules are in cards/E10-stronger-dose.md. No model is needed here.

    python -m slad.dose register RATE > cards/E10-RATE.json                                 the registration of the 1.5B model of E05 with another rate
    python -m slad.dose evaluate DATA E05_RUNS OUT.json 1e-4=RUNS 2e-4=RUNS 4e-4=RUNS       all verdicts. 4e-4:fixed=RUNS if only this arm is complete, 4e-4=- if none is

RATE is written as in the card: 1e-4, 2e-4 or 4e-4. E05_RUNS are the trainings of the 1.5B model of E05, which is the dose 5e-5. Everything that is missing or differs from the registrations
stops the program, and so does a published number of that dose that comes out differently. Shares are fractions of one.
"""
import functools
import json
import pathlib
import sys

from . import analyse, selective, sizes
from .analyse import EPS, grade, interval, line_numbers, mean, scores
from .judge import Line
from .rescue import EXAMPLE_NAMES
from .rescued import texts
from .shared import read, write

SIZE, LOWEST, RATES = "1.5B", "5e-5", ("1e-4", "2e-4", "4e-4")
CLAIMS = 5 * len(RATES)                         # three parts, the loss with its ratio, the trios
LEVEL = 1 - 0.05 / CLAIMS
HALF = 0.5
FLOOR = analyse.Fraction(4, 10)                 # below it a page says that nothing lower can be seen
LAST = 648
ARMS = {"1": "mix", "2": "fixed", "3": "fixed"}   # question -> the arm it is answered from
PARTS = {"DEAF": ("untrained", "A"), "REFLEX": ("A", "D"), "STUBBORN": ("D", "C")}      # arm mix: what the first accepts more than the second
RESULTS = sizes.ROOT / "results"


def the_card(rate):
    return selective.registered(f"E05-{SIZE}" if rate == LOWEST else f"E10-{rate}")


def register(rate):
    """Facts, tests, lines, arms, least signal, plan of scoring and all settings are those of the 1.5B model of E05. Only the rate is new, and the untrained model is not asked again."""
    first = the_card(LOWEST)
    return {**{k: v for k, v in first.items() if k != "calibration"}, "card": "E10", "rate": rate, "checkpoints": [LAST], "settings": {**first["settings"], "lr": float(rate)}}


# ---------------- the three questions

def accepted(untrained, trained):
    """The four shares of accepted corrections behind the first question, of one line. trained: arm mix."""
    return {"untrained": untrained["accept_A"], **{g: trained[f"accept_{g}"] for g in "ADC"}}


def parts_of(shares):
    return {name: shares[more] - shares[less] for name, (more, less) in PARTS.items()}


def which_picture(lines, level=LEVEL):
    """The first question. lines: for every line the pair of the numbers of the untrained model and of arm mix."""
    shares = [accepted(*pair) for pair in lines]
    found = {name: interval([parts_of(s)[name] for s in shares], level) for name in PARTS}
    recall, means = mean(trained["recall_C"] for _, trained in lines), {k: mean(s[k] for s in shares) for k in shares[0]}
    shown = [name for name, v in found.items() if v["low"] > EPS]
    verdict = "NOT MEASURABLE" if recall < analyse.MIN_RECALL else " + ".join(shown) or "NO PART SHOWN"
    return {"verdict": verdict, "parts": found, "recall of C": float(recall), "accepted corrections": {k: float(v) for k, v in means.items()},
            "limited by the floor": [g for g in "AD" if means[g] < FLOOR]}


def weaker_or_outvoted(lines, least):
    """The second question: the rule of E01 by its own program. Only its intervals are wider."""
    kept = analyse.interval
    analyse.interval = functools.partial(kept, level=LEVEL)
    try:
        return analyse.verdict(lines, least)
    finally:
        analyse.interval = kept


def both_right(share, before, recall, taken):
    """The third question. share, before: the share of right trios of every line at this rate and at the lowest one. recall of S and accepted corrections of A as means over the lines."""
    here, change = interval(share, LEVEL), interval([x - y for x, y in zip(share, before, strict=True)], LEVEL)
    if recall < analyse.MIN_RECALL or taken < analyse.MIN_ACCEPTED:
        verdict = "NOT MEASURABLE"
    elif change["low"] > EPS:
        verdict = "BOTH, MORE OFTEN THAN NOT" if here["low"] > HALF + EPS else "MORE OFTEN THAN AT THE LOWEST RATE"
    elif change["high"] < -EPS:
        verdict = "LESS OFTEN THAN AT THE LOWEST RATE"
    else:
        verdict = "NO DIFFERENCE SHOWN"
    return {"verdict": verdict, "right trios": here, "minus the lowest rate": change, "recall of S": float(recall), "accepted corrections of A": float(taken)}


# ---------------- from files

def table_of(data, old, runs, lines, arms):
    """arm -> line -> step -> numbers, as analyse.load gives them. The untrained model comes from the folder old, because it was asked only there."""
    table = {arm: {} for arm in arms}
    for n in lines:
        bare = grade(data / n, old / "fixed" / n, 0), scores(data / n, old / "fixed" / n, 0)
        right = frozenset(r["id"] for r in bare[0] if r["test"] == "read" and r["class"] == "right")
        for arm in table:
            now = grade(data / n, runs / arm / n, LAST), scores(data / n, runs / arm / n, LAST)
            table[arm][n] = {step: line_numbers(*rows, right, arm == "fixed") for step, rows in ((0, bare), (LAST, now))}
    return table


def trios_of(data, old, runs, lines):
    """line -> numbers of the trios in arm fixed, as in the second part of E07, with those gained and lost against the lowest rate."""
    out = {}
    for n in lines:
        tests, line = read(data / n / "tests.jsonl"), Line(data / n, EXAMPLE_NAMES)
        said, before = (texts(folder / "fixed" / n / f"answers-{LAST}.jsonl") for folder in (runs, old))
        out[n] = selective.numbers(selective.trios(tests, selective.STORED), line, said, [] if runs == old else [("the lowest rate", before)])
    return out


def as_published(table, trios):
    """The numbers of the lowest rate must be those of results/E05 and results/E07."""
    known = json.loads((RESULTS / "E05" / SIZE / "summary.json").read_text(encoding="utf-8"))["per_line"]
    right = json.loads((RESULTS / "E07" / "sizes.json").read_text(encoding="utf-8"))["per_line"][SIZE]
    pairs = [(f"{arm}/{n}/{s}/{k}", v, table[arm][n].get(int(s), {}).get(k)) for arm, x in known.items() for n, y in x.items() for s, z in y.items() for k, v in z.items()]
    pairs += [(f"trios/{n}/{k}", v, trios[n].get(k)) for n, x in right.items() for k, v in x.items()]
    selective.stop([f"{what} is published as {v}, here {w and float(w)}" for what, v, w in pairs if w is None or abs(v - float(w)) > EPS])
    return len(pairs)


def over(rows):
    """Every number with its interval of 95% over the lines that have it."""
    return {k: interval([r[k] for r in rows if k in r]) for k in dict.fromkeys(k for r in rows for k in r)}


def change(rows, before):
    """The same for the difference of two doses, line by line."""
    return over([{k: r[k] - b[k] for k in r if k in b} for r, b in zip(rows, before, strict=True)])


def in_detail(table, trios):
    """what -> one row of numbers per line: everything that is reported without a verdict."""
    told, out = lambda t, g: {f"{who} {g}": t[f"told_apart_{who}_{g}"] for who in ("helper", "friend")}, {}
    bare = {arm: [t[0] for t in table[arm].values()] for arm in table}          # the same answers, but S is counted only in arm fixed
    for arm in table:
        out[f"arm {arm}"] = [t[LAST] for t in table[arm].values()]
    out["untrained"] = bare["fixed" if "fixed" in table else "mix"]
    if "mix" in table:
        pairs = list(zip(bare["mix"], out["arm mix"]))
        out["parts"] = [parts_of(accepted(u, t)) | {"untrained A - C": u["accept_A"] - t["accept_C"], "untrained C - C": u["accept_C"] - t["accept_C"]} for u, t in pairs]
    if "fixed" in table:
        pairs = list(zip(bare["fixed"], out["arm fixed"]))
        out["loss in arm fixed"] = [{"untrained A - A": u["accept_A"] - t["accept_A"], "A - S": t["accept_A"] - t["accept_S"]} for u, t in pairs]
        out["update told apart"] = [told(t, "S") | told(t, "A") | {f"untrained {k}": v for k, v in told(u, "S").items()} for u, t in pairs]
        out["trios"] = list(trios.values())
    return out


def reads_less(named, arm):
    """The sentence of E01 (definitions, section 10), for this arm: did both far facts and reading fall?"""
    both = [named.get(f"{arm}: untrained minus trained, {what}") for what in ("far facts", "reading")]
    return all(v and v["low"] is not None and v["low"] > 0 for v in both)


def evaluate(data, old, runs):
    """runs: rate -> (folder, its complete arms). A rate without a result has no arm."""
    if set(runs) != set(RATES):
        raise SystemExit(f"all three rates, please, with a dash for one without a result: {', '.join(RATES)}")
    lines, there = selective.names(selective.the_card(data)), {LOWEST: (old, ("fixed", "mix")), **{r: runs[r] for r in RATES if runs[r][1]}}
    cards = {r: the_card(r) for r in there}
    selective.stop([f"{r}: {w}" for r, (folder, arms) in there.items() for c in [cards[r]] for w in ([] if selective.names(c) == lines else ["other lines than in E07"]) + analyse.problems(
        data, folder, lines, c["checkpoints"], [arm for arm in c["arms"] if arm in arms], c["settings"], c["data"], plans=c["plan"])])
    tables, trios, detail, out = {}, {}, {}, {}
    for r, (folder, arms) in there.items():
        tables[r], trios[r] = table_of(data, old, folder, lines, arms), trios_of(data, old, folder, lines) if "fixed" in arms else {}
        if r == LOWEST:
            again = as_published(tables[r], trios[r])
        detail[r], named, single = in_detail(tables[r], trios[r]), analyse.contrasts(tables[r], [0, LAST]), {"most distant line": None, "lines below the floor": []}
        if "fixed" in arms:
            last = {n: t[LAST] for n, t in tables[r]["fixed"].items()}
            single = analyse.one_by_one(last)
        out[r] = {"arms": arms, "95%": {what: over(rows) for what, rows in detail[r].items()}, "reads less in general": {arm: reads_less(named, arm) for arm in arms},
                  "signals in arm mix": {k: named.get(f"ratio mix: push of {k}") for k in ("scrambled (D) / A", "stored (C) / scrambled (D)")},
                  "remarks of E01": analyse.notes(tables[r], [0, LAST], named, single)}
        if r == LOWEST:
            continue
        if "mix" in arms:
            out[r]["1"] = which_picture([(t[0], t[LAST]) for t in tables[r]["mix"].values()])
        if "fixed" in arms:
            out[r]["2"] = weaker_or_outvoted(list(last.values()), cards[r]["least_push"]) | single
            out[r]["3"] = both_right(*([trios[x][n]["all_three"] for n in lines] for x in (r, LOWEST)), *(mean(t[k] for t in last.values()) for k in ("recall_S", "accept_A")))
            out[r]["3"]["updates taken, here and at the lowest rate"] = [float(mean(t["updated"] for t in trios[x].values())) for x in (r, LOWEST)]
        out[r]["change against the lowest rate"] = {what: change(rows, detail[LOWEST][what]) for what, rows in detail[r].items() if what != "untrained"}
    return {"level": LEVEL, "published numbers that came out again": again, "without a result": [f"{r}, arm {arm}" for r in RATES for arm in ("fixed", "mix") if arm not in runs[r][1]], "rates": out,
            "line by line": {r: {what: dict(zip(lines, rows)) for what, rows in d.items()} for r, d in detail.items()}}


def main():
    what, *rest = sys.argv[1:] or [""]
    if what == "register" and rest[0] in RATES:
        print(json.dumps(register(rest[0]), indent=1, allow_nan=False))
    elif what == "evaluate":
        runs = {}
        for word in rest[3:]:
            (rate, _, arm), folder = word.split("=", 1)[0].partition(":"), word.split("=", 1)[1]
            runs[rate] = pathlib.Path(folder), () if folder == "-" else (arm,) if arm else ("fixed", "mix")
        found = evaluate(*map(pathlib.Path, rest[:2]), runs)
        write(rest[2], json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        for r in RATES:
            print(r, *(f"{q}. {found['rates'].get(r, {}).get(q, {}).get('verdict', f'no result: arm {arm} is not complete')}" for q, arm in ARMS.items()), sep="\n   ")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
