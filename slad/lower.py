"""E18: the questions of E14 once more at a lower peak rate, in the same model. The rules are in cards/E18-a-lower-rate.md. A thin layer on slad/family.py: the calibration, the level and the comparison with E14 are new, everything else is that of E14.

    python slad/lower.py calibrate MODEL_DIR WORK_DIR                   is it the machine of E14? Then the rate M. On the rented card (Linux), in a WORK_DIR of its own. Finished trainings are skipped
    python slad/lower.py price HOURS_SO_FAR USD_PER_HOUR                may lines 1 to 12 begin under the ceiling?
    python slad/lower.py register WORK_DIR CARDS_DIR                    chooses M once more from the raw answers and writes E18.json for slad/run_practice.py
    python slad/lower.py draw DATA OUT.txt RUNS [ARMS]                  100 answers for the blind reading; the labels are compared by slad/audit.py
    python slad/lower.py evaluate DATA OUT.json RUNS OLD_RUNS [ARMS]    all numbers and verdicts

WORK_DIR/e14 holds the answers of the calibration, because the program of E14 writes them. RUNS holds one folder per arm with one folder per line, as slad/run_practice.py writes them, OLD_RUNS those of E14 at 2.5e-5: the folder low of results/E14/raw.tar.xz. ARMS, for example fixed,guard, if only
these are complete. An arm that broke off is taken out of E18.json by "slad/family.py rest". Everything that is missing or differs from the registrations stops the program. Shares are fractions of one.
"""
import contextlib
import itertools
import json
import pathlib
import sys
import tarfile
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import dose, family, practice, selective  # noqa: E402
from slad.analyse import MIN_RECALL, grade, mean, settings_of  # noqa: E402
from slad.e00b import LINES  # noqa: E402
from slad.polite import end_on_signals  # noqa: E402
from slad.rescued import texts  # noqa: E402
from slad.shared import fingerprint, write  # noqa: E402

CARD, BEFORE = "E18", "E14-low"                 # the registration of this card, and that of E14 at 2.5e-5
GRID, SPARE = (1.25e-5, 6.25e-6, 3.125e-6), 1.75e-5     # walked downwards as long as a rate passes; the spare one only if the first fails
STORED, CLOSED = Fraction(97, 100), 48          # the least share of plain answers about C that name the stored fact, over both lines; so many such answers has a line
ARMS = family.ARMS                              # the order of E14, in which the audit draws and the pages show them
ORDER = ("fixed", "guard", "conflict", "mix")   # the order of the trainings: the arm without a verdict comes last
CEILING = 1.20                                  # USD for calibration and run
MINUTES, LONGER, FETCHING = 77.4, 1.1, 0.1      # E14's 48 trainings at 2.5e-5 with 12 times the untrained model, three side by side (results/E14/log/run14.all.txt); 10% more; hours for the files
CLAIMS = 4                                      # the gap, the trios of the ordinary training, guard against fixed and against conflict
LEVEL, POINT = 1 - 0.05 / CLAIMS, 2.98087243005
CLAIMED = family.CLAIMED[:CLAIMS]
PAIRS = {"c, guard against fixed": ("guard", "fixed"), "c, guard against conflict": ("guard", "conflict")}
AGAIN = f"{family.called(2.5e-5)}/{LINES[0]}"     # the first training of E14, made once more. The program of E14 makes its technical checks on it and writes down nine results
PUBLISHED = (*(f"base/{n}" for n in LINES), AGAIN)      # what the calibration of E14 answered already and what has to come out again as text
RAW = ROOT / "results" / "E14" / "calibration" / "raw.tar.xz"
FIRST = "A - S before the training"             # of the untrained model, beside a
MINUS, BEFORE_IT = "against 2.5e-5", "answers before the training"      # M minus 2.5e-5, and the machine check of lines 1 to 12
KEYS = ("accept_A", "accept_C", "accept_D", "recall_B", "recall_C", "far", "reading", "general")


# ---------------- the calibration

def answered(name, step):
    """id -> answer, from the published calibration of E14."""
    with tarfile.open(RAW) as raw:
        rows = raw.extractfile(f"e14/{name}/answers-{step}.jsonl").read().decode("utf-8").splitlines()
    return {r["id"]: r["text"] for r in map(json.loads, rows)}


def others(ours, theirs):
    """How many answers are not the same text."""
    return sum(ours.get(k) != theirs.get(k) for k in ours.keys() | theirs.keys())


def choose(runs, data, make=lambda folder, arm, line, lr: None):
    """The calibration of the card, from the raw answers. make: called before a run is read; on the rented card it does the run. Nothing but recall of C decides."""
    known, records, counts, recall_b, apart = selective.registered(BEFORE)["settings"], {}, {}, {}, {}

    def run(name, n, lr, doing=True):
        """The plain answers after one training or of the untrained model, or None if the training broke off."""
        folder, step = runs / name / n, family.LAST if lr else 0
        if doing:
            make(name, "fixed", n, lr)
        if (folder / "broken.json").exists():
            return None
        stat = records[f"{name}/{n}"] = family.checked(folder, data / n, "fixed", [step])
        if odd := [k for k, v in settings_of(stat).items() if v != (lr if k == "lr" else known[k])]:
            raise SystemExit(f"{name}/{n}: {', '.join(odd)} are not those of E14")
        if f"{name}/{n}" in PUBLISHED:
            apart[f"{name}/{n}"] = others(texts(folder / f"answers-{step}.jsonl"), answered(f"{name}/{n}", step))
        return [r for r in grade(data / n, folder, step) if r["test"] == "closed"]

    def stored(lr):
        """Do both lines together name enough facts of C? A training that broke off names none."""
        counts[lr], recall_b[lr] = [], []
        for n in LINES:
            rows = run(family.called(lr), n, lr)
            of = lambda g: [r["class"] == "old" for r in rows if r["group"] == g]
            if rows is not None and len(of("C")) != CLOSED:
                raise SystemExit(f"{len(of('C'))} plain answers about C, not {CLOSED}")
            counts[lr].append(0 if rows is None else sum(of("C")))
            recall_b[lr].append("broke off" if rows is None else [sum(of("B")), len(of("B"))])
        return Fraction(sum(counts[lr]), CLOSED * len(LINES)) >= STORED
    stopped = ""
    for name in PUBLISHED:
        folder, n = name.split("/")
        try:
            if run(folder, n, 0 if folder == "base" else float(folder[3:])) is None:
                raise SystemExit(f"THIS IS NOT THE MACHINE OF E14: {name} broke off")
        except SystemExit as stop:              # a failed technical check ends the program that makes it. The texts are compared all the same
            if name != AGAIN or not (runs / name / "stat.json").exists() or family.passed(runs):
                raise
            stopped = f": {stop.code}"
            run(folder, n, float(folder[3:]), doing=False)
    fine = family.passed(runs)
    print("technical checks:", "all passed" if fine else f"NOT PASSED{stopped}")
    print("answers that are not the published ones:", ", ".join(f"{v} of {k}" for k, v in apart.items()), flush=True)
    if any(apart.values()):
        raise SystemExit(f"THIS IS NOT THE MACHINE OF E14: {sum(apart.values())} answers are not the published ones")
    if not fine:
        raise SystemExit(f"{AGAIN} has not passed the technical checks{stopped}")
    good = list(itertools.takewhile(stored, GRID)) or [lr for lr in (SPARE,) if stored(lr)]
    if not good:
        tried = ", ".join(f"{sum(v)} of {CLOSED * len(LINES)} at {lr:g}" for lr, v in counts.items())
        raise SystemExit(f"E18 IS CLOSED: neither of the two rates tried passed. Plain answers about C that name the fact: {tried}")
    m = good[-1]
    return {"M": m, "H": None, "stat": records[f"{family.called(m)}/{LINES[0]}"], "runs": {k: fingerprint(runs / k / "stat.json") for k in sorted(records)}, "the same text as in E14": list(PUBLISHED),
            "plain answers about C that name the fact, of 48": {f"{lr:g}": dict(zip(LINES, v)) for lr, v in counts.items()}, "the same for B, with their number": {f"{lr:g}": dict(zip(LINES, v)) for lr, v in recall_b.items()}}


def practised(rows, pair, compare):
    """Question c for two arms. rows: line -> who -> what family.of_a_line gives. Both arms have to know the facts of C, and no other arm is needed."""
    column = lambda who, what, key: [t[who][what][key] for t in rows.values()]
    recall = {a: mean(column(a, "numbers", "recall_C")) for a in pair}
    with family.our_level():
        found = compare(*(column(a, "trios of C", "all_three") for a in pair))
    beside = {"recall of C": recall, "accepted corrections of A": {a: mean(column(a, "numbers", "accept_A")) for a in pair}, "updates taken": {a: mean(column(a, "trios of C", "updated")) for a in pair}}
    return found | {k: {a: float(x) for a, x in v.items()} for k, v in beside.items()} | ({"verdict": family.UNLEARNT} if min(recall.values()) < MIN_RECALL else {})


def verdicts(rows, part, before=family.verdicts):
    """a and b as in E14, c by the condition of this card, and beside a what was there before the training."""
    out, who = {k: v for k, v in before(rows, part).items() if k in ("a", "b")}, set(next(iter(rows.values())))
    if "a" in out:
        out["a"][FIRST] = dose.over([{"gap": t[family.BARE]["numbers"]["accept_A"] - t[family.BARE]["numbers"]["accept_S"]} for t in rows.values()])["gap"]
    return out | {q: practised(rows, pair, compare) for (q, pair), compare in zip(PAIRS.items(), (practice.both_right, practice.look_alikes)) if set(pair) <= who}


def price(so_far, usd):
    """The hours used, those of E14's trainings at 2.5e-5 with 10% more, and those for the files."""
    ahead = MINUTES * LONGER / 60
    total = usd * (so_far + ahead + FETCHING)
    return {"hours so far": so_far, "hours for lines 1 to 12": round(ahead, 3), "hours for the files": FETCHING, "USD per hour": usd, "USD for everything": round(total, 3), "ceiling": CEILING, "lines 1 to 12": "BEGIN" if total <= CEILING else "ARE NOT BEGUN"}


@contextlib.contextmanager
def this_card():
    """The program of E14 with one rate, the level, the conditions and the calibration of this card."""
    mine = {"PARTS": ("low",), "CLAIMS": CLAIMS, "LEVEL": LEVEL, "POINT": POINT, "CLAIMED": CLAIMED, "choose": choose, "verdicts": verdicts, "the_cards": lambda parts: {p: selective.registered(CARD) for p in parts}}
    kept = {k: getattr(family, k) for k in mine}
    vars(family).update(mine)
    try:
        yield
    finally:
        vars(family).update(kept)


def calibrate(model, work):
    allowed = {"base", *map(family.called, (*GRID, SPARE)), *(p.split("/")[0] for p in PUBLISHED)}
    if odd := [p.name for p in (work / "e14").glob("*") if p.is_dir() and p.name not in allowed]:
        raise SystemExit(f"{', '.join(odd)}: this folder holds another calibration. This card needs one of its own")
    with this_card():
        family.calibrate(model, work)           # "H" is None, so no trial of other arms follows


def register(work):
    """Everything but the rate and the order of the arms is that of E14 at 2.5e-5."""
    known, found = selective.registered(BEFORE), choose(work / "e14", work)
    return {**known, "card": CARD, "part": "M", "rate": f"{found['M']:g}", "arms": list(ORDER), "settings": {**known["settings"], "lr": found["M"]}, "calibration": {k: v for k, v in found.items() if k not in ("stat", "H")}}


# ---------------- the evaluation

def picked(rows, arm, n):
    """The numbers of one training that are compared with E14. rows: what -> line -> numbers."""
    of = lambda what: rows[f"{arm}: {what}"][n]
    more = {"accept_S": of("numbers")["accept_S"], "recall_S": of("numbers")["recall_S"], "right trios of S": of("trios of C and D")["all_three"]} if arm == ARMS[0] else {}
    return {**{k: of("numbers")[k] for k in KEYS}, "right trios of C": of("trios of C")["all_three"], "updates taken": of("trios of C")["updated"], **more}


def compared(here, there, lines, arms):
    """M minus 2.5e-5, inside each line. here, there: what -> line -> numbers, at M and in E14."""
    apart = {}
    for a in arms:
        now, before = ({n: picked(rows, a, n) for n in lines} for rows in (here, there))
        apart[a] = {n: {k: now[n][k] - before[n][k] for k in now[n]} for n in lines}
    return {MINUS: {a: dose.over(list(v.values())) for a, v in apart.items()}, f"{MINUS}, line by line": apart}


def parts_without_deaf(found):
    """Without arm fixed nobody asked the untrained model. Two of the three parts of E10 need arm mix only."""
    table = found["line by line"]["low"]
    rows = {n: {name: x[f"accept_{more}"] - x[f"accept_{less}"] for name, (more, less) in dose.PARTS.items() if more != "untrained"} for n, x in table["mix: numbers"].items()}
    table["parts of E10"], found["rates"]["low"]["95%"]["parts of E10"] = rows, dose.over(list(rows.values()))


def as_published(rows):
    """The numbers of E14 have to come out of its raw answers as they were published."""
    known = json.loads((ROOT / "results" / "E14" / "family.json").read_text(encoding="utf-8"))["line by line"]["low"]
    pairs = [(f"{what}, {n}, {k}", known[what][n][k], v) for what, by_line in rows.items() for n, x in by_line.items() for k, v in x.items()]
    selective.stop([f"E14, {what}: published as {v}, here {float(w)}" for what, v, w in pairs if abs(v - float(w)) > 1e-9])
    return len(pairs)


def evaluate(data, new, old, arms=ARMS):
    with this_card():
        found = family.evaluate(data, {"low": (new, arms)})
        if "mix" in arms and ARMS[0] not in arms:
            parts_without_deaf(found)
        here, there = found["line by line"]["low"], {}
        lines = selective.names(selective.registered(CARD))
        selective.stop([f"E14: {w}" for w in family.flaws(data, old, lines, selective.registered(BEFORE), ARMS)])
        for n in lines:
            for who, x in family.of_a_line(data / n, family.places_of({"low": (old, ARMS)}, "low", n)).items():
                for what, v in x.items():
                    there.setdefault(f"{who}: {what}", {})[n] = v
        print(f"{as_published(there)} published numbers of E14 came out again")
    asked = [[texts(folder / ARMS[0] / n / "answers-0.jsonl") for folder in (new, old)] for n in lines if ARMS[0] in arms]
    found |= compared(here, there, lines, arms) | {BEFORE_IT: {"compared": sum(len(x) for x, _ in asked), "different": sum(others(*x) for x in asked)}}
    return found


def sentences(found):
    return [f"{q}: {found['rates']['low']['verdicts'].get(q, {}).get('verdict', 'NO RESULT')}" for _, q in CLAIMED]


def main():
    what, *rest = sys.argv[1:] or [""]
    if what == "price" and len(rest) == 2:
        print(json.dumps(price(*map(float, rest)), indent=1))
        return
    paths, runs_at = [pathlib.Path(x) for x in rest], {"draw": 3, "evaluate": 4}.get(what, 2)
    arms = tuple(a for a in ARMS if a in rest[runs_at].split(",")) if len(rest) > runs_at else ARMS
    if what == "calibrate" and len(rest) == 2:
        end_on_signals()
        calibrate(*(p.resolve() for p in paths))
    elif what == "register" and len(rest) == 2:
        card = register(paths[0])
        write(paths[1] / f"{CARD}.json", json.dumps(card, indent=1, allow_nan=False) + "\n")
        print("M", card["rate"])
    elif what in ("draw", "evaluate") and len(rest) in (runs_at, runs_at + 1):
        if len(rest) > runs_at and set(rest[runs_at].split(",")) != set(arms):
            raise SystemExit(f"unknown arm in {rest[runs_at]}")
        if what == "draw":
            with this_card():
                print(f"{len(family.draw(paths[0], {'low': (paths[2], arms)}, paths[1]))} answers; the key stays closed until the labels are committed")
            return
        found = evaluate(paths[0], paths[2], paths[3], arms)
        write(paths[1], json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
