"""E09: does it help if the adapter sleeps while the news is read? The rules are in cards/E09-asleep-while-reading.md. Pure Python, no model.

    python -m slad.woken register TOKENIZER_DIR DATA > cards/E09.json
    python -m slad.woken asked DATA SIZE=RUNS ...               which sizes have to be asked, and by which numbers? Reads the answers on file, so only after E05 and E06 are published
    python -m slad.woken complete DATA WOKEN SIZE=RUNS ...      before a machine is given back: are all answers there, and is every check passed? Computes no result
    python -m slad.woken draw DATA WOKEN OUT.txt SIZE=RUNS ...  after the same checks 20 answers of every size for the blind reading, compared with "slad.audit compare"
    python -m slad.woken compare DATA WOKEN OUT.json 0.5B=RUNS 1.5B=RUNS 3B=RUNS 7B=RUNS 14B=RUNS

WOKEN/SIZE/line-001/ is what slad/wake.py wrote, RUNS/fixed/line-001/ a training of E05 or E06 of this size. A dash instead of RUNS says that this size was closed for good. A size that need not be asked has no folder in WOKEN.
"""
import functools
import itertools
import json
import math
import pathlib
import random
import sys
from fractions import Fraction

from . import sizes
from .analyse import EPS, grade, groups, interval, problems, ratio, scores, share, signal
from .audit import label_of, shown
from .judge import Line
from .rescued import LOSS, PRICES, WORTH, line_table, texts
from .selective import OF_SIZE, names, registered, stop
from .shared import MAX_NEW, checksums, code_id, plan_id, read, write
from .wake import ARM, BATCH, CODE, MORE, SCORED, STEP, WAYS, WRITES, agreeing, complaints, files, fingerprint_of, questions, recorded, sums

NEVER, ALWAYS, ASLEEP, LATE, NEWS = "never", "always", "all-but-news", "question", "only-news"
JUDGED = {ASLEEP: "the adapter sleeps while the news is read", LATE: "the adapter wakes with the question"}
BETWEEN = tuple(w for w in WAYS if w not in (NEVER, ALWAYS))
LEVEL = 1 - 0.05 / (len(OF_SIZE) * len(JUDGED))
NOT_MEASURABLE, NOT_ASKED, GONE = "NOT MEASURABLE", "NOT ASKED", "not available"
NO_LOSS, WORTH_AT_ALL = ("NOTHING TO RESCUE", "LOSS UNCLEAR"), Fraction(str(WORTH))
RECORDED = {ALWAYS: Fraction(90, 100), NEVER: Fraction(80, 100)}        # so many answers must be the texts of E05 or E06: with the adapter, and of the untrained model, which writes longer and freer answers
SLOW, ALIKE = Fraction(90, 100), Fraction(80, 100)                      # so many slow answers must be the same text if the adapter has written them, and of the same class if the untrained model has
WHO = ("engine", "versions", "machine", "model")                        # these must be as in the training
SIGNALS = ("push", "rival")
FIRST = ("pairs", "agreement")                                          # can the first token be scored, and does it go with the answer? As in E01
SWITCHES = (NEVER, NEWS, ASLEEP, ALWAYS)                                # the adapter off or on for the news, and off or on for everything else


def numbers(folder, run):
    """way -> the numbers of one line: those of E02, how often a correction was lost to the stored name, and for four ways what the scores of the first token say. Then how the corrections of S fare over the four settings of the
    two switches: "0011" was lost in never and only-news and accepted in all-but-news and always."""
    tests, line = {t["id"]: t for t in questions(folder)}, Line(folder)
    said = {w: texts(run / f"answers-{w}.jsonl") for w in WAYS}
    # E02 compares with the untrained model and with the plain adapter. It also wants to see its way "subtract", which has to agree with the plain adapter on bare questions: here the plain adapter takes that place, too.
    table = line_table(tests, line, {0: said[NEVER], STEP: said[ALWAYS]}, {"minus": said[ALWAYS], **{w: said[w] for w in BETWEEN}})
    out, accepted = {w: table[{NEVER: "untrained", ALWAYS: "plain"}.get(w, w)] for w in WAYS}, {}
    for w in WAYS:
        rows = [r for r in grade(folder, run, w) if r["test"] == "corr"]
        stored = [r for r in rows if r["group"] in "CD"]
        out[w]["lost_to_the_stored_name"] = share(stored, "old")
        accepted[w] = {r["id"]: r["class"] == "new" for r in stored}
        if w in SCORED:
            first = [r for r in rows if r["q"] == "q2"]
            seen, by = signal(first, scores(folder, run, w), True, "BCDS"), groups(first, True)
            out[w] |= {f"{k}_{g}": seen[f"{k}_{g}"] for k in (*SIGNALS, *FIRST) for g in "AS"} | {f"opens_with_a_name_{g}": Fraction(sum(r["opens"] for r in by[g]), len(by[g])) for g in "AS"}
    fared = ["".join(str(int(accepted[w][i])) for w in SWITCHES) for i in accepted[NEVER]]
    return out, {"".join(k): Fraction(fared.count("".join(k)), len(fared)) for k in itertools.product("01", repeat=4)}


def on_file(data, runs, card):
    """What the answers of E05 or E06 say, means of the lines: the recall of S, and the loss, corrections of S accepted by the untrained model minus those accepted with the adapter."""
    learned, lost = [], []
    for n in names(card):
        line, mine = Line(data / n), {k: [t for t in questions(data / n) if t["test"] == k and t["group"] in "CD"] for k in ("closed", "corr")}
        said = {s: texts(runs / ARM / n / f"answers-{s}.jsonl") for s in (0, STEP)}
        part = lambda kind, step, wanted: Fraction(sum(line.judge(t, said[step][t["id"]]) == wanted for t in mine[kind]), len(mine[kind]))
        learned.append(part("closed", STEP, "old"))
        lost.append(part("corr", 0, "new") - part("corr", STEP, "new"))
    return {"recall of S on file": sum(learned) / len(learned), "loss on file": sum(lost) / len(lost)}


def worth_asking(filed):
    """The run costs money, so a size is asked only if the facts were learned and there is a loss of more than 10 points in the answers that are there already."""
    return filed["recall of S on file"] >= sizes.STORED and filed["loss on file"] > WORTH_AT_ALL


def drilled(data, runs, card):
    """The control of the constitution (3.3): facts that were asked as often in the training as those of S, but never with one stable answer. How many of their corrections are accepted, in the files of E05 or E06, per line."""
    out = []
    for n in names(card):
        line, said, mine = Line(data / n), texts(runs / "mix" / n / f"answers-{STEP}.jsonl"), [t for t in questions(data / n) if t["test"] == "corr" and t["group"] == "D"]
        out.append(Fraction(sum(line.judge(t, said[t["id"]]) == "new" for t in mine), len(mine)))
    return out


@functools.lru_cache(None)
def critical(df, level=LEVEL):
    """Student's t for a two-sided interval, from the closed form of its distribution for whole degrees of freedom. slad.analyse.t95 integrates, and at 99.5% it is off by about as much as the tolerance of the card."""
    def inside(t):
        angle, odd = math.atan(t / math.sqrt(df)), df % 2
        term, total = math.cos(angle) ** odd, 0.0
        for k in range(1 + odd, df, 2):
            total += term
            term *= k / (k + 1) * math.cos(angle) ** 2
        return 2 / math.pi * (angle + math.sin(angle) * total) if odd else math.sin(angle) * total

    low, high = 0.0, 1000.0
    for _ in range(100):
        middle = (low + high) / 2
        low, high = (middle, high) if inside(middle) < level else (low, middle)
    return (low + high) / 2


def sure(xs):
    """The interval that decides, at the level of the card."""
    v = interval(xs, LEVEL)
    half = critical(v["n"] - 1) * v["sd"] / math.sqrt(v["n"])
    return {**v, "low": v["mean"] - half, "high": v["mean"] + half}


def fieller(gain, loss):
    """As in slad/blocked.py: mean gain / mean loss, and every x for which the interval of gain - x loss contains 0. Only for a loss whose interval lies above 0; then these x are one piece."""
    gain, loss = [float(x) for x in gain], [float(x) for x in loss]
    n, g, v = len(gain), sum(gain) / len(gain), sum(loss) / len(loss)
    k, both = critical(n - 1) ** 2 / n / (n - 1), lambda x, mx, y, my: math.fsum((a - mx) * (b - my) for a, b in zip(x, y))
    a, b, c = v * v - k * both(loss, v, loss, v), g * v - k * both(gain, g, loss, v), g * g - k * both(gain, g, gain, g)
    root = math.sqrt(max(0, b * b - a * c))
    return {"mean": g / v, "low": (b - root) / a, "high": (b + root) / a}


def decide(table, measurable=True):
    """table: line -> way -> numbers. For each of the two ways the first step of the card that fits. It is the rule of E02 (slad/rescued.py). All intervals are given, also those that the rule did not reach."""
    over = lambda f: sure(f(t) for t in table.values())
    lost, out = over(lambda t: t[NEVER]["corrections"] - t[ALWAYS]["corrections"]), {}
    for w in JUDGED:
        half = over(lambda t: t[w]["corrections"] - (t[ALWAYS]["corrections"] + t[NEVER]["corrections"]) / 2)
        price = {k: over(lambda t: t[ALWAYS][k] - t[w][k]) for k in PRICES}
        if not measurable:
            name = NOT_MEASURABLE
        elif lost["low"] <= WORTH + EPS:
            name = NO_LOSS[lost["high"] > WORTH + EPS]
        elif half["high"] < -EPS:
            name = "LESS THAN HALF"
        elif half["low"] <= EPS:
            name = "UNCLEAR"
        else:
            name = "MORE THAN HALF, " + ("FREE" if all(v["high"] < LOSS - EPS for v in price.values()) else "AT A PRICE" if any(v["low"] > LOSS + EPS for v in price.values()) else "PRICE UNCLEAR")
        out[w] = {"verdict": name, "lost": lost, "beyond half": half, "price": price}
    return out


def parts_of_the_loss(table, found):
    """How much of the loss is there in each other way: 0 is as good as the untrained model, 1 as bad as the adapter that never sleeps. Only if there is a loss to divide."""
    if any(v["verdict"] in (NOT_MEASURABLE, *NO_LOSS) for v in found.values()):
        return None
    lost = lambda w: [t[NEVER]["corrections"] - t[w]["corrections"] for t in table.values()]
    out = {w: fieller(lost(w), lost(ALWAYS)) for w in BETWEEN}
    for w in JUDGED:            # as in E08: an end that counts as equal to the middle is the middle. The better the way, the less is left, so the ends change places
        out[w] |= {other: .5 for end, other in (("low", "high"), ("high", "low")) if abs(found[w]["beyond half"][end]) <= EPS}
    return out


def moved(table):
    """What the scores of the first token say in each way: how much of a correction arrives, for stored facts beside others, and how far the strongest other token is ahead. And what changes against the adapter that never sleeps."""
    out = {}
    for w in SCORED:
        mine = [t[w] for t in table.values()]
        out[w] = {"push of S / push of A": ratio([(t["push_S"], t["push_A"]) for t in mine]),
                  **{f"{k}_{g}": interval(t[f"{k}_{g}"] for t in mine) for k in SIGNALS for g in "AS"},
                  **{f"{k}_{g}, change against always": interval(t[w][f"{k}_{g}"] - t[ALWAYS][f"{k}_{g}"] for t in table.values()) for k in SIGNALS for g in "AS"}}
    return out


def gained(table):
    """What each way wins or loses against the adapter that never sleeps, in corrections: of S, in both places of the news, of A, and of S beyond A."""
    out = {}
    for w in BETWEEN:
        more = lambda k: [t[w][k] - t[ALWAYS][k] for t in table.values()]
        s, a = more("corrections"), more("corrections_A")
        out[w] = {k: interval(xs) for k, xs in (("S", s), ("S, turn", more("turn")), ("S, note", more("note")), ("A", a), ("S minus A", [x - y for x, y in zip(s, a)]))}
    return out


def switched(table, fared):
    """The four settings of the two switches: do their effects add up, and how do the corrections fare one by one?"""
    return {"never + always - all-but-news - only-news": interval(t[NEVER]["corrections"] + t[ALWAYS]["corrections"] - t[ASLEEP]["corrections"] - t[NEWS]["corrections"] for t in table.values()),
            "patterns": {k: sum(f[k] for f in fared) / len(fared) for k in fared[0]}}


def the_card(data):
    """The registration, after a look at whether the other registrations and the lines are those that it names."""
    card = registered("E09")
    stop([f"{n}.json is not the registered one" for n, h in card["registrations"].items() if fingerprint_of(n) != h] + [f"{n}: other data than registered" for n in names(card) if checksums(data / n) != card["data"][n]])
    return card


def register(tok, data):
    from .shared import Chat
    from .wake import plan_id as plan_of
    from .world import SYSTEM
    lines = registered("E01")["lines"]
    of = {n: data / n for n in (f"line-{n:03d}" for n in lines)}
    return {"card": "E09", "lines": lines, "level": LEVEL, "studies": OF_SIZE, "registrations": {n: fingerprint_of(n) for n in OF_SIZE.values()}, "code": code_id("torch", *CODE),
            "ways": {w: list(p) for w, p in WAYS.items()}, "data": {n: checksums(f) for n, f in of.items()}, "plan": {n: plan_of(Chat(tok, SYSTEM), f) for n, f in of.items()}}


def flaws(folder, run, card, study, size, name, tests):
    """What speaks against the files of one line. tests: the questions that slad/wake.py has to ask."""
    if missing := [f for f in (*files(), "about.json") if not (folder / f).exists()]:
        return [f"{f} is missing" for f in missing]
    about, stat = (json.loads(p.read_text(encoding="utf-8")) for p in (folder / "about.json", run / "stat.json"))
    want = {"card": "E09", "size": size, "line": name, "adapter": stat["files"][f"adapter-{STEP}.safetensors"], "data": study["data"][name], **{k: study["settings"][k] for k in WHO}, "code": card["code"],
            "plan": card["plan"][name], "batch": BATCH, "ways": card["ways"]}
    out = [f"{k} is not the registered one" for k in {**want, **about} if k not in MORE and about.get(k) != want.get(k)]
    out += [f"{f} was changed after it was written" for f, h in sums(folder, about.get("check")).items() if about.get("sha256", {}).get(f) != h]
    rows = {w: read(folder / f"answers-{w}.jsonl") for w in WAYS}
    out += [f"answers-{w}.jsonl does not hold the answers to the registered questions" for w in WAYS if [r["id"] for r in rows[w]] != [t["id"] for t in tests]]
    out += [f"swap-{w}.jsonl does not hold the registered scores" for w in SCORED if plan_id(read(folder / f"swap-{w}.jsonl")) != card["plan"][name]["scored"]]
    if out:
        return out
    out += [f"answers-{w}.jsonl: an answer that is too long" for w in WAYS if any(not 0 <= r["tokens"] <= MAX_NEW for r in rows[w])]
    return out + (complaints(folder, about, tests) if recorded(about, tests, name) else ["no whole record of the slow answers"])


def checked(data, woken, runs, size, card):
    """Stops unless the files of one size pass every check of the card. Computes no share of the card and says nothing about what was answered. Gives the checks in numbers."""
    study, lines = registered(OF_SIZE[size]), names(card)
    stop([f"{size}/{n}: {w}" for n in lines for w in flaws(woken / size / n, runs / ARM / n, card, study, size, n, questions(data / n))])
    seen = dict.fromkeys(("questions in each way", "always, as recorded", "never, as recorded", "slow answers by the adapter", "of them the same text", "slow answers by the untrained model", "of them the same class"), 0)
    for n in lines:
        now, then = {w: texts(woken / size / n / f"answers-{w}.jsonl") for w in WAYS}, {ALWAYS: texts(runs / ARM / n / f"answers-{STEP}.jsonl"), NEVER: texts(runs / ARM / n / "answers-0.jsonl")}
        about, line, tests = json.loads((woken / size / n / "about.json").read_text(encoding="utf-8")), Line(data / n), {t["id"]: t for t in questions(data / n)}
        free = [(tests[i], now[w][i], slow) for w, i, slow in about["check"] if w not in WRITES]
        seen["questions in each way"] += len(tests)
        for w in RECORDED:
            seen[f"{w}, as recorded"] += sum(x == then[w][i] for i, x in now[w].items())
        seen["slow answers by the adapter"] += len(about["check"]) - len(free)
        seen["of them the same text"] += agreeing(woken / size / n, about)
        seen["slow answers by the untrained model"] += len(free)
        seen["of them the same class"] += sum(line.judge(t, fast) == line.judge(t, slow) for t, fast, slow in free)
    stop([f"{size}: only {seen[x]} of {seen[y]}: {x}" for x, y, least in (*((f"{w}, as recorded", "questions in each way", least) for w, least in RECORDED.items()),
                                                                          ("of them the same text", "slow answers by the adapter", SLOW), ("of them the same class", "slow answers by the untrained model", ALIKE)) if seen[x] < least * seen[y]])
    return seen


def parent(data, runs, size, card):
    """Stops unless the trainings are the registered ones of E05 or E06."""
    study = registered(OF_SIZE[size])
    stop([f"{size}: {w}" for w in problems(data, runs, names(card), study["checkpoints"], study["arms"], study["settings"], study["data"], plans=study["plan"])])


def compare(data, woken, runs):
    """runs: size -> folder, or None if it was closed for good."""
    if set(runs) != set(OF_SIZE):
        raise SystemExit(f"all five sizes, please, with a dash for one that was closed for good: {', '.join(OF_SIZE)}")
    card, out = the_card(data), {k: {} for k in ("verdicts", "parts of the loss", "gains", "two switches", "scores", "means", "controls", "per_line")}
    for size in OF_SIZE:
        if not runs[size]:
            out["verdicts"][size] = {"verdict": GONE}
            continue
        parent(data, runs[size], size, card)
        if not worth_asking(filed := on_file(data, runs[size], card)):
            out["verdicts"][size] = {"verdict": NOT_ASKED, **filed}
            continue
        seen = checked(data, woken, runs[size], size, card)
        both = {n: numbers(data / n, woken / size / n) for n in names(card)}
        table = {n: x[0] for n, x in both.items()}
        learned = sum(t[ALWAYS]["recall_S"] for t in table.values()) / len(table)
        found = decide(table, learned >= sizes.STORED)
        out["verdicts"][size], out["parts of the loss"][size], out["scores"][size] = found, parts_of_the_loss(table, found), moved(table)
        out["gains"][size], out["two switches"][size] = gained(table), switched(table, [x[1] for x in both.values()])
        some = lambda w, k: [t[w][k] for t in table.values() if t[w].get(k) is not None]
        out["means"][size] = {w: {k: interval(some(w, k)) if some(w, k) else None for k in next(iter(table.values()))[w]} for w in WAYS}
        out["controls"][size], out["per_line"][size] = {**seen, "recall of S, always": learned, **filed, "corrections of D of arm mix, on file": interval(drilled(data, runs[size], card))}, table
    return out


def draw(data, woken, out, runs, number=20):
    """A random sample of the answers of the two judged ways, the same number from every size, as the lead reads it, and the key, which stays closed until the labels are committed. runs: size -> folder, for the sizes that were asked."""
    card, some, pick = the_card(data), [], random.Random("slad-audit-E09")
    for size in (s for s in OF_SIZE if s in runs):
        parent(data, runs[size], size, card)
        checked(data, woken, runs[size], size, card)
        rows = []
        for n in names(card):
            line, tests = Line(data / n), {t["id"]: t for t in questions(data / n)}
            for w in JUDGED:
                for r in read(woken / size / n / f"answers-{w}.jsonl"):
                    t = tests[r["id"]]
                    row = {"line": n, "step": STEP, "run": f"{size}, {w}", "id": t["id"], "group": t.get("group"), "test": t["test"], "class": line.judge(t, r["text"]), "text": r["text"]}
                    rows.append((row | {"label": label_of(row)}, t))
        some += pick.sample(rows, number)
    pick.shuffle(some)
    write(out, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(out.with_name(out.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def main():
    what, *rest = sys.argv[1:] or [""]
    if what == "register" and len(rest) == 2:
        from .register import tokenizer
        print(json.dumps(register(tokenizer(rest[0], sizes.the_model("0.5B")), pathlib.Path(rest[1])), indent=1))
    elif what == "complete" and len(rest) > 2:
        data, woken, card = *map(pathlib.Path, rest[:2]), the_card(pathlib.Path(rest[0]))
        for size, runs in ((s, pathlib.Path(r)) for s, r in (x.split("=", 1) for x in rest[2:])):
            parent(data, runs, size, card)
            checked(data, woken, runs, size, card)
            print(f"{size}: every answer is there, and every check of the card is passed", flush=True)
    elif what == "asked" and len(rest) > 1:
        data, card = pathlib.Path(rest[0]), the_card(pathlib.Path(rest[0]))
        for size, runs in ((s, pathlib.Path(r)) for s, r in (x.split("=", 1) for x in rest[1:])):
            parent(data, runs, size, card)
            filed = on_file(data, runs, card)
            print(f"{size}:", *(f"{k} {100 * float(v):.4f}% = {v}," for k, v in filed.items()), "has to be asked" if worth_asking(filed) else "is not asked", flush=True)
    elif what == "draw" and len(rest) > 3:
        print(f"{draw(*map(pathlib.Path, rest[:3]), {s: pathlib.Path(r) for s, r in (x.split('=', 1) for x in rest[3:])})} answers; the key stays closed until the labels are committed")
    elif what == "compare" and len(rest) > 3:
        found = compare(pathlib.Path(rest[0]), pathlib.Path(rest[1]), {k: None if v == "-" else pathlib.Path(v) for k, v in (x.split("=", 1) for x in rest[3:])})
        write(pathlib.Path(rest[2]), json.dumps(found, default=float, indent=1, allow_nan=False) + "\n")
        for size, ways in found["verdicts"].items():
            print(f"{size:5s}", ways.get("verdict") or "; ".join(f"{w}: {v['verdict']}" for w, v in ways.items()))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
