"""E15: does practice with many kinds of look-alikes carry over to kinds that were left out? The rules are in cards/E15-many-kinds.md. No model is needed here.

    python -m slad.broad trainings RATE DATA TOKENIZER_DIR > cards/E15-RATE.json              RATE is 5e-5 or 2e-4; RATE:101,102 gives the registration of the trial instead
    python -m slad.broad questions DATA 5e-5=RUNS 2e-4=RUNS > cards/E15.json                  after the trainings. RUNS/broad-a/line-001/stat.json names the adapter; - if an arm of the rate has no result
    python -m slad.broad draw DATA RUNS ANSWERS OUT.txt                                       100 answers for the blind reading, compared with "slad.audit compare"
    python -m slad.broad evaluate DATA E12_ANSWERS RUNS ANSWERS OUT.json

DATA holds the lines with the files of slad.build, build_cure, build_guard and build_broad. RUNS has the trainings as RUNS/2e-4/broad-a/line-001, ANSWERS what slad/run_broad.py has written, as ANSWERS/2e-4/broad-a/line-001, E12_ANSWERS the published
raw answers of E12. Everything that is missing or differs from the registrations stops the program, and so does a published number of E12 that comes out differently. Shares are fractions of one.
"""
import hashlib
import json
import math
import pathlib
import random
import statistics
import sys

from . import analyse, build_broad, kinds, selective, sizes
from .analyse import EPS, interval, settings_of, t95
from .audit import label_of, shown
from .judge import Line
from .kinds import BARE, LEARNT, NEW, ODDS, OPEN, PRACTISED, STEP, UNLEARNT, WRITTEN, mean_of, middle, names, over, side, stop
from .rescued import texts
from .shared import checksums, code_id, fingerprint, read, write

RATES, ARMS = ("5e-5", "2e-4"), build_broad.ARMS
WAYS = tuple(f"{r}/{a}" for r in RATES for a in ARMS)
OLD_ARMS = ("control", "mix", "conflict", "guard")
OLD = (BARE, WRITTEN, *(f"{r}/{a}" for r in RATES for a in OLD_ARMS))         # their published answers of E12 are used, nobody is asked again
DID = {k: a for a, some in build_broad.PRACTISED.items() for k in some}         # kind -> the arm that practised it
LEFT = {k: next(a for a in ARMS if a != DID[k]) for k in NEW}                   # kind -> the arm that did not
CLAIMS = 5 * len(RATES)
LEVEL, POINT = 1 - 0.05 / CLAIMS, 3.49661417325         # the critical value for twelve lines at this level, as the card names it
HALF, TEN = 0.5, 0.1
BROAD, GUARD, TEXT = "BROAD PRACTICE MORE OFTEN", "GUARD MORE OFTEN", "WRITTEN FACTS MORE OFTEN"
ABOVE, BELOW, UNDECIDED = "ABOVE HALF", "BELOW HALF", "HALF NOT DECIDED"
NEAR, FAR = "MORE IN THE PRACTISED KINDS", "MORE IN THE LEFT-OUT KINDS"
PAID, CHEAP, UNCLEAR = "MORE THAN TEN POINTS LOST", "LESS THAN TEN POINTS LOST", "PRICE UNCLEAR"
LENIENT = "2, mixed answers counted as right"
STARTER, PROGRAMS = "broad_arms.py", ("kinds.py", "run_kinds.py", "rescue.py", "broad.py", "run_broad.py")
PARTS = {"H": NEW, "K": NEW, "P": PRACTISED}            # the three numbers of a line -> the kinds of their means
SAMPLE = {"C": 65, "A": 15, "trios": 20}                # questions of E12 about facts of C and of A, and the trios
TOGETHER = {"now": ("denied", "outdated"), "shared": ("denied", "wish")}      # two kinds that one word could carry: "now" tells them apart, or practice and test share a word
RESULTS = sizes.ROOT / "results"
CARD = sizes.ROOT / "cards" / "E15.json"


# ---------------- the numbers of a line

def parts(table, rate):
    """H, K and P -> line -> numbers of the kinds. H: every new kind from the arm that did not practise it. K: from the arm that did. P: the two kinds that both arms and guard practised, the mean of both arms."""
    a, out = {arm: table[f"{rate}/{arm}"] for arm in ARMS}, {"H": {}, "K": {}, "P": {}}
    for n in a[ARMS[0]]:
        whats = [k.split(": ", 1)[1] for k in a[ARMS[0]][n] if k.startswith(f"{NEW[0]}: ")]
        out["H"][n], out["K"][n] = ({f"{k}: {x}": a[which[k]][n][f"{k}: {x}"] for k in NEW for x in whats} for which in (LEFT, DID))
        out["P"][n] = {f"{k}: {x}": middle(a[arm][n][f"{k}: {x}"] for arm in ARMS) for k in PRACTISED for x in whats}
        for part, some in PARTS.items():
            out[part][n] |= {f"mean: {x}": mean_of(out[part][n], some, (), x) for x in whats}
    return out


# ---------------- the decision

def claim(xs):
    """The interval of a claim. For twelve lines the card names the critical value, so that no two programs differ in its last digits."""
    xs = [float(x) for x in xs]
    m, sd = statistics.mean(xs), statistics.stdev(xs)
    h = (POINT if len(xs) == 12 else t95(len(xs) - 1, LEVEL)) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def not_without(xs, way, limit=0, pair="now"):
    """The kinds without which an interval would not lie on the same side of its limit: each by itself, and one pair together. xs: the kinds that are left out -> a number per line."""
    apart = {k: claim(xs((k,))) for k in NEW} | {" + ".join(TOGETHER[pair]): claim(xs(TOGETHER[pair]))}
    return [k for k, x in apart.items() if side(x["low"] - limit, x["high"] - limit) != way]


def ahead(one, other, more, less, what="net", pair="now"):
    """The sentence about a mean over the six new kinds in two ways, line by line, and what has to be read beside it. one, other: line -> numbers."""
    apart = lambda without=(), what=what: [mean_of(one[n], NEW, without, what) - mean_of(other[n], NEW, without, what) for n in one]
    d = claim(apart())
    out = {"verdict": {1: more, -1: less, 0: OPEN}[(way := side(d["low"], d["high"]))], "difference": d}
    if way and what == "net":
        o = interval(apart(what=ODDS))
        out |= {"not without": not_without(apart, way, pair=pair), ODDS: o, "also in log odds": side(o["low"], o["high"]) == way}
    return out


def against(xs, limit, more, less, neither):
    """The sentence about a number that is compared with a limit."""
    d = claim(xs)
    return {"verdict": {1: more, -1: less, 0: neither}[side(d["low"] - limit, d["high"] - limit)], "difference": d}


def decide(table, rate):
    """The five verdicts of a rate. table: way -> line -> numbers, only the ways that have a result. All five need both arms."""
    if not all(f"{rate}/{a}" in table for a in ARMS):
        return {}
    p, guard, text = parts(table, rate), table[f"{rate}/guard"], table[WRITTEN]
    h = p["H"]
    out = {"1": ahead(h, guard, BROAD, GUARD), "2": ahead(h, text, BROAD, TEXT), "3": against([x["mean: net"] for x in h.values()], HALF, ABOVE, BELOW, UNDECIDED), "4": ahead(p["K"], h, NEAR, FAR, pair="shared"),
           "5": against([mean_of(guard[n], PRACTISED, (), "net") - x["mean: net"] for n, x in p["P"].items()], TEN, PAID, CHEAP, UNCLEAR), LENIENT: ahead(h, text, BROAD, TEXT, "net, lenient")}
    if out["3"]["verdict"] != UNDECIDED:
        out["3"]["not without"] = not_without(lambda without: [mean_of(x, NEW, without, "net") for x in h.values()], 1 if out["3"]["verdict"] == ABOVE else -1, HALF)
    out["5"]["a gain"] = out["5"]["difference"]["high"] < -EPS
    if any(middle(x["recall"] for x in table[f"{rate}/{a}"].values()) < LEARNT for a in ARMS):
        out = {q: {"verdict": UNLEARNT, "difference": v["difference"]} for q, v in out.items()}
    return out


def apart(one, other):
    """The differences of all numbers that both have, with intervals of 95%."""
    return over({k: x - other[n][k] for k, x in v.items() if k in other[n] and "/" not in k} for n, v in one.items())


def beside(piece, other, some):
    """H, K or P of every line minus the same numbers of an old way: kind by kind and as means over the same kinds. Without the means nobody could see whether H is above no practice at all."""
    means = [k for k in next(iter(piece.values())) if k.startswith("mean: ")]
    return apart(piece, {n: other[n] | {k: mean_of(other[n], some, (), k.removeprefix("mean: ")) for k in means} for n in piece})


def result(table, trios, known):
    """table: way -> line -> numbers. trios: way -> line -> numbers of the trios of E11, for the new arms. known: the same for guard, as published.

    E12 gives a mean over the six new kinds the name "unpractised". Each new arm did practise three of them, so this mean is left out for the new arms: it is not H."""
    table = table | {w: {n: {k: v for k, v in x.items() if "unpractised: " not in k} for n, x in table[w].items()} for w in WAYS if w in table}
    rates = [r for r in RATES if f"{r}/{ARMS[0]}" in table and f"{r}/{ARMS[1]}" in table]
    pieces = {f"{r}, {part}": rows for r in rates for part, rows in parts(table, r).items()}
    minus = {f"{w} - {other}": apart(table[w], table[other]) for w in WAYS if w in table for other in (*(f"{w.split('/')[0]}/{a}" for a in OLD_ARMS), WRITTEN)}
    minus |= {f"{r}/{ARMS[0]} - {r}/{ARMS[1]}": apart(table[f"{r}/{ARMS[0]}"], table[f"{r}/{ARMS[1]}"]) for r in rates}
    minus |= {f"{r}, {part} - {other}": beside(pieces[f"{r}, {part}"], table[other], some) for r in rates for part, some in PARTS.items() for other in (*(f"{r}/{a}" for a in OLD_ARMS), WRITTEN)}
    return {"level": LEVEL, "without a result": [r for r in RATES if r not in rates], "verdicts": {r: decide(table, r) for r in rates}, "95%": {w: over(t.values()) for w, t in (table | pieces).items()}, "differences, 95%": minus,
            "trios, 95%": {w: over(t.values()) for w, t in trios.items()} | {f"{w} - guard": apart_trios(t, known[w.split("/")[0]]) for w, t in trios.items()}, "line by line": table | pieces, "trios, line by line": trios}


def apart_trios(one, other):
    return over({k: float(x) - other[n][k] for k, x in v.items() if k in other[n]} for n, v in one.items())


# ---------------- from files

def registered(rate):
    return selective.registered(f"E15-{rate}")


def trained(folder, rate, arm, name):
    """The record of a training, if it is the registered one of this rate, arm and line."""
    card, stat = registered(rate), json.loads((folder / name / "stat.json").read_text(encoding="utf-8"))
    wrong = [k for k, v in settings_of(stat).items() if v != card["settings"][k]] + [k for k, v in (("line", name), ("data", card["data"][name])) if stat[k] != v] + ["arm"] * (stat["args"]["arm"] != arm)
    stop([f"{rate}/{arm}, {name}: not the registered training: {', '.join(wrong)}"] if wrong else [])
    return stat


def the_card(data):
    """The registration of the questions, after a look at whether the facts and the questions here are the registered ones."""
    card = json.loads(CARD.read_text(encoding="utf-8"))
    stop([f"{n}: these are not the registered facts" for n in names(card) if fingerprint(data / n / "facts.jsonl") != card["facts"][n]])
    stop([f"{n}: these are not the registered questions" for n in names(card) if kinds.plan_of(data / n) != card["plan"][n]])
    return card


def made(card, way, name):
    """What the record of the answers of a line must say, besides their checksum."""
    return {"card": "E15", "way": way, "line": name, "adapter": card["adapters"][way][name], "plan": card["plan"][name][kinds.plan_name(way)], **card["settings"]}


def flaws(folder, card, way, name, tests):
    """What is wrong with the answers of a line."""
    try:
        about, raw = json.loads((folder / "about.json").read_text(encoding="utf-8")), (folder / "answers.jsonl").read_bytes()
    except (OSError, ValueError):
        return [f"{way}, {name}: no whole answers"]
    if about.get("sha256") != hashlib.sha256(raw).hexdigest():
        return [f"{way}, {name}: the answers were changed"]
    rows = read(folder / "answers.jsonl")
    return [f"{way}, {name}: another {k} than registered" for k, v in made(card, way, name).items() if about.get(k) != v] + [
        f"{way}, {name}: not one answer to every question"] * ([r["id"] for r in rows] != [t["id"] for t in tests] or not all(isinstance(r["text"], str) for r in rows))


def answered(data, out, card):
    """way -> line -> (tests, id -> answer), for the rates that have a result. They must be whole."""
    found, wrong = {}, []
    for way in card["adapters"]:
        for n in names(card):
            tests = kinds.questions(data / n)
            if bad := flaws(out / way / n, card, way, n, tests):
                wrong += bad
                continue
            found.setdefault(way, {})[n] = tests, {r["id"]: r["text"] for r in read(out / way / n / "answers.jsonl")}
    stop(wrong)
    return found


def after_training(runs, card):
    """way -> line -> id -> answer, from the questions that every training of E11 and E15 answers at its end. The trios are read from them."""
    out = {}
    for way, adapters in card["adapters"].items():
        rate, arm = way.split("/")
        for n, adapter in adapters.items():
            files, path = trained(runs / way, rate, arm, n)["files"], runs / way / n / f"answers-{STEP}.jsonl"
            stop([f"{way}, {n}: not the adapter that was asked"] * (files[f"adapter-{STEP}.safetensors"] != adapter) + [f"{way}, {n}: the answers after the training were changed"] * (fingerprint(path) != files[path.name]))
            out.setdefault(way, {})[n] = texts(path)
    return out


def trios_of(data, said):
    """way -> line -> numbers of the trios of E11 among the facts of C."""
    return {w: {n: selective.numbers(selective.trios(read(data / n / "tests.jsonl"), selective.GROUP), Line(data / n, selective.EXAMPLE_NAMES), mine) for n, mine in lines.items()} for w, lines in said.items()}


def as_published(data, answers):
    """way -> line -> numbers of the old ways, computed once more from the raw answers of E12. Each must be the published one."""
    card, known = kinds.the_card(data), json.loads((RESULTS / "E12" / "kinds.json").read_text(encoding="utf-8"))["line by line"]
    table = {w: {n: kinds.numbers(tests, Line(data / n), said) for n, (tests, said) in lines.items()} for w, lines in kinds.answered(data, answers, {**card, "without": [w for w in kinds.WAYS if w not in OLD]}).items()}
    stop([f"{w}, {n}: other numbers than those published" for w in OLD for n in names(card) if set(table[w][n]) != set(known[w][n])])
    stop([f"{w}, {n}, {k}: published as {v}, here {float(table[w][n][k])}" for w in OLD for n in names(card) for k, v in known[w][n].items() if abs(v - float(table[w][n][k])) > EPS])
    return table


def evaluate(data, answers, runs, out):
    """First everything is checked, then the published numbers are computed once more, then the new ones."""
    card = the_card(data)
    stop([f"{r}, {n}: these are not the lines of the trainings" for r in dict.fromkeys(w.split("/")[0] for w in card["adapters"]) for n in names(card) if checksums(data / n) != registered(r)["data"][n]])
    new, after, table = answered(data, out, card), after_training(runs, card), as_published(data, answers)
    known = json.loads((RESULTS / "E11" / "practice.json").read_text(encoding="utf-8"))["line by line"]
    table |= {w: {n: kinds.numbers(tests, Line(data / n), said) for n, (tests, said) in lines.items()} for w, lines in new.items()}
    found = result(table, trios_of(data, after), {r: known[r]["trios, guard"] for r in RATES})
    return {"published numbers that came out again": sum(len(x) for w in OLD for x in table[w].values()), **found}


# ---------------- registrations and the blind reading

def trainings(rate, data, tok, lines=None):
    """The registration of E11 at this rate with two other arms. The other files of every line must be those of E11. The names for the scores must be those of guard, because the same names are trained.
    It also holds the checksums of the programs that will ask and evaluate, so that they are fixed before the first training."""
    before = selective.registered(f"E11-{rate}")
    lines = lines or before["lines"]
    some = [f"line-{n:03d}" for n in lines]
    files, plan, new = {n: checksums(data / n) for n in some}, analyse.plans(tok, data, some, ARMS, before["checkpoints"]), {f"train-{a}.jsonl" for a in ARMS}
    stop([f"{n} is not the line of E11" for n in some if n in before["data"] and {k: v for k, v in files[n].items() if k not in new} != before["data"][n]] + [f"{n}: the files of slad.build_broad are missing" for n in some if not new <= set(files[n])]
         + [f"{a}/{n}: another plan of scoring than for guard" for a in ARMS for n in some if n in before["data"] and plan[a][n] != before["plan"]["guard"][n]])
    code = code_id(before["settings"]["engine"], STARTER, *PROGRAMS)
    stop([f"{k} has changed since E11" for k, v in before["settings"]["code"].items() if code[k] != v])
    return {**before, "card": "E15", "lines": lines, "arms": list(ARMS), "starter": {STARTER: code[STARTER]}, "programs": {k: code[k] for k in PROGRAMS}, "data": files, "plan": plan}


def questions(data, runs):
    """The questions, their tokens and all settings are those of E12. runs: rate -> folder of its trainings. A rate without a folder has no result."""
    before = kinds.the_card(data)
    s = before["settings"]
    code = code_id(s["engine"], *PROGRAMS)
    stop([f"{k} has changed since E12" for k, v in s["code"].items() if code[k] != v] + [f"{r}: {k} has changed since the registration of the trainings" for r in runs for k, v in registered(r)["programs"].items() if code[k] != v] + [f"{r}: trained with another {k} than E12" for r in runs for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale") if registered(r)["settings"][k] != s[k]])
    adapters = {f"{r}/{a}": {n: trained(runs[r] / a, r, a, n)["files"][f"adapter-{STEP}.safetensors"] for n in names(before)} for r in RATES if r in runs for a in ARMS}
    return {"card": "E15", "lines": before["lines"], "level": LEVEL, "without": [r for r in RATES if r not in runs], "settings": {**s, "code": code}, **{k: before[k] for k in ("facts", "plan", "tokens")}, "adapters": adapters}


def draw(data, runs, out, target, seed="slad-audit-E15"):
    """A random sample of the answers of the new adapters, as the lead reads it, and the key, which stays closed until the labels are committed."""
    card, rows, pick = the_card(data), {k: [] for k in SAMPLE}, random.Random(seed)
    after, tested = after_training(runs, card), {n: read(data / n / "tests.jsonl") for n in names(card)}
    for way, lines in answered(data, out, card).items():
        for n, (tests, said) in lines.items():
            three = [t for x in selective.trios(tested[n], selective.GROUP).values() for t in x.values()]
            for what, some, texts_, line in (("news", tests, said, Line(data / n)), ("trios", three, after[way][n], Line(data / n, selective.EXAMPLE_NAMES))):
                for t in some:
                    rows[t["group"] if what == "news" else what].append(({"line": n, "step": STEP, "run": way, "group": t["group"], "test": t["test"], "class": line.judge(t, texts_[t["id"]]), "text": texts_[t["id"]], "id": t["id"] if what == "trios" else f"{t['test']}/{t['id']}"}, t))
    some = [(r | {"label": label_of(r)}, t) for k, number in SAMPLE.items() for r, t in pick.sample(rows[k], number)]
    pick.shuffle(some)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def sentences(found):
    return [f"{r}: {q}. {found['verdicts'].get(r, {}).get(q, {}).get('verdict', 'no result')}" for r in RATES for q in ("1", "2", "3", "4", "5", LENIENT)]


def main():
    what, *rest = sys.argv[1:] or [""]
    if what == "trainings" and len(rest) == 3 and rest[0].partition(":")[0] in RATES:
        from .register import tokenizer
        rate, _, some = rest[0].partition(":")
        tok = tokenizer(rest[2], selective.registered(f"E11-{rate}")["settings"]["model"])
        print(json.dumps(trainings(rate, pathlib.Path(rest[1]), tok, [int(n) for n in some.split(",") if n]), indent=1, allow_nan=False))
    elif what == "questions" and len(rest) > 1:
        given = [x.partition("=")[::2] for x in rest[1:]]
        if sorted(r for r, _ in given) != sorted(RATES):
            raise SystemExit("both rates once, please, with a dash for one without a complete training")
        print(json.dumps(questions(pathlib.Path(rest[0]), {r: pathlib.Path(p) for r, p in given if p != "-"}), indent=1, allow_nan=False))
    elif what == "draw" and len(rest) == 4:
        print(draw(*map(pathlib.Path, rest)), "answers in", rest[3])
    elif what == "evaluate" and len(rest) == 5:
        found = evaluate(*map(pathlib.Path, rest[:4]))
        write(rest[4], json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
