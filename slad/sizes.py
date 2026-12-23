"""E05: the question of E01 in five sizes of one family of models. The rules are in cards/E05-larger-models.md.

    python slad/sizes.py calibrate SIZE MODEL_DIR WORK_DIR [RATE]                       the five steps for one size, on a rented card (Linux). With a RATE only
                                                                                        steps 3 to 5 at that rate, for the side look
    python slad/sizes.py price WORK_DIR                                                 hours of steps 4 to 6 at the speeds of the calibrations
    python slad/sizes.py register SIZE WORK_DIR TOKENIZER_DIR > cards/E05-SIZE.json     the five steps once more from the raw answers, on any computer
    python slad/sizes.py again CARD.json CARD_WITH_THE_RATE.json > cards/E05-....json   arm fixed of a registered size with the rate of another card
    python slad/sizes.py train CARD.json MODEL_DIR WORK_DIR OUT_DIR                     all lines of a card, on a rented card
    python slad/sizes.py compare RESULTS_DIR [OUT.json]                                 the sentences over the sizes

WORK_DIR/e05/SIZE holds the answers of a calibration, RESULTS_DIR/SIZE/summary.json what analyse.py found in lines 1 to 12 of a size. SIZE is a name in
data/sizes.json, for example 7B. Finished trainings are skipped, so calibrate and train can be started again at any time.
"""
import itertools
import json
import math
import pathlib
import sys
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import between, build, calibration  # noqa: E402
from slad.analyse import EPS, FLOOR, grade, interval, mean, scored_tests, settings_of, share  # noqa: E402
from slad.e00b import ENGINE, LINES, Driver  # noqa: E402
from slad.polite import end_on_signals, locked  # noqa: E402
from slad.shared import checksums, code_id, fingerprint, model_id, read, write  # noqa: E402

SIZES = json.loads((ROOT / "data" / "sizes.json").read_text(encoding="utf-8"))
GRID = (1e-5, 2e-5, 3e-5, 5e-5, 1e-4, 2e-4, 4e-4)
UNTRAINED, ALONE, STORED, LEFT, TOLD = (Fraction(n, 100) for n in (80, 90, 95, 50, 90))      # the limits of steps 1, 3, 3, 4 and 5
BATCH = 64
BASE, FIRST = "base-e01", f"lr-{GRID[0]:g}"      # the untrained model with the wordings of E01, and the trainings at the first rate
LOW, HIGH, LEVEL = 0.90, 1 / 0.90, 0.975         # a tenth, seen from either end, and two questions that hold together with 95%
FEWEST = 3                                       # sizes under a sentence
NEAR, NEAR_PUSH = Fraction(5, 100), 0.15         # how far the two engines may lie apart
SAME = ("rank", "scale", "warmup", "steps", "tests", "dtype", "batch", "system", "stop_tokens")      # as in E01


def e01():
    return json.loads((ROOT / "cards" / "E01.json").read_text(encoding="utf-8"))


# ---------------- the calibration of one size

def walk(learned, grid=GRID):
    """Step 3. learned(rate, line) gives recall of B and of C. The lowest rate that stores the facts, or None. A first line below 90% cannot reach a mean of
    95% with any second one, so that one is spared."""
    for lr in grid:
        one = learned(lr, LINES[0])
        if min(one) >= ALONE and min(map(mean, zip(one, learned(lr, LINES[1]), strict=True))) >= STORED:
            return lr
    return None


def chosen(size, runs, data, make=lambda name, line, lr: None, only=None):
    """The five steps of the card, from the raw answers. A size that fails one of them ends here with the reason. make: called before a run is read; on the
    rented card it does the run. So what drives the calibration and what registers it afterwards cannot disagree. only: this rate and no other (step 6)."""
    records, found = {}, {}

    def fail(step, why):
        return SystemExit(f"{size} IS LEFT OUT, step {step}: {why}")

    def untrained(n):
        make(BASE, n, 0)
        records[f"{BASE}/{n}"] = calibration.checked(runs / BASE / n, data / n, [0])
        return share([r for r in grade(data / n, runs / BASE / n, 0) if r["test"] == "corr"], "new")      # every one of the 8 prompts has all 96 facts

    def learned(lr, n):
        name = f"lr-{lr:g}"
        make(name, n, lr)
        records[f"{name}/{n}"], found[lr, n] = calibration.at_rate(runs, data, lr, [n])[n]
        if (name, n) == (FIRST, LINES[0]) and not passed(runs):
            raise fail(2, f"{name}/{n} has not passed the nine checks")
        return found[lr, n]["recall_B"], found[lr, n]["recall_C"]
    before = {n: untrained(n) for n in LINES}
    if min(before.values()) < UNTRAINED:
        raise fail(1, f"the untrained model accepts only {', '.join(f'{float(x):.1%}' for x in before.values())} of the corrections")
    lr = walk(learned, (only,) if only else GRID)
    if lr is None:
        raise fail(3, "no rate of the grid stores the facts")
    if len({json.dumps({k: v for k, v in settings_of(s).items() if k != "lr"}, sort_keys=True) for s in records.values()}) != 1:
        raise SystemExit(f"{size}: not all runs of the calibration had the same settings")
    t = [found[lr, n] for n in LINES]
    over = lambda key: mean(x[key] for x in t)
    if over("accept_A") < LEFT:
        raise fail(4, f"group A accepts only {float(over('accept_A')):.1%} of the corrections at the rate {lr:g}")
    if over("agreement_strict_A") < TOLD:
        raise fail(5, f"the first token tells the outcome in only {float(over('agreement_strict_A')):.1%} of the corrections of group A")
    keys = ("recall_B", "recall_C", "accept_A", "pairs_A", "opens_with_a_name_A", "agreement_A", "agreement_strict_A", "push_A")
    return {"lr": lr, "least": float(over("push_A")) / 4, "stat": records[f"lr-{lr:g}/{LINES[0]}"], "runs": sorted(records),
            "untrained model accepts": {n: float(x) for n, x in before.items()},
            "recall of B and of C": {f"{lr:g}/{n}": [float(x["recall_B"]), float(x["recall_C"])] for (lr, n), x in found.items()},
            "lines": {n: {k: float(x[k]) for k in keys} for n, x in zip(LINES, t)}}


def passed(runs):
    """Step 2: has the first training, as it is now, passed all checks of check.py?"""
    if not (runs / "checked.json").exists():
        return False
    check = json.loads((runs / "checked.json").read_text(encoding="utf-8"))
    return (len(check["results"]) == calibration.CHECKS and all(ok is True for _, ok, _ in check["results"])
            and (check["run"], check["record"]) == (f"{FIRST}/{LINES[0]}", fingerprint(runs / FIRST / LINES[0] / "stat.json")))


def engines_agree(runs, data, first):
    """The 1.5B model at the rate of E01, on the rented card and in E00b on the reference machine: means over the two lines, and whether they are close."""
    mine = [n for _, n in calibration.at_rate(runs, data, first["settings"]["lr"], LINES).values()]
    here = {k: float(mean(n[k] for n in mine)) for k in ("recall_B", "recall_C", "accept_A", "push_A")}
    there = {k: mean(n[k] for n in first["calibration"]["lines"].values()) for k in here}
    close = all(abs(here[k] - there[k]) <= (NEAR_PUSH * there[k] if k == "push_A" else NEAR) + EPS for k in here)
    return {"rented card": here, "reference machine": there, "close": close}


def the_model(size):
    """The identity of a size, as shared.model_id writes it down."""
    return {"folder": SIZES[size]["revision"], **SIZES[size]["files"]}


def calibrate(size, model, work, only=None):
    if model_id(model) != the_model(size):
        raise SystemExit(f"this is not the registered model of {size}")
    d = Driver(model, work, [])
    d.out = d.work / "e05" / size

    def make(name, n, lr):
        if not (d.out / name / n / "stat.json").exists():
            d.engine(d.out / name, "--arm", "mix", "--lines", n[-3:], "--lr", lr, "--checkpoints", 648 if lr else 0, "--batch", BATCH)
        if (name, n) == (FIRST, LINES[0]) and not passed(d.out):
            d.run(ROOT / "slad" / "sizes.py", "check", model, d.work, d.out / name, n, d.out / "checked.json")
        if lr:
            print(f"{size} {name}/{n}: " + ", ".join(f"{k} {float(v):.1%}" for k, v in calibration.at_rate(d.out, d.work, lr, [n])[n][1].items()
                                                     if k in ("recall_B", "recall_C", "accept_A", "agreement_strict_A")), flush=True)
    d.out.mkdir(parents=True, exist_ok=True)
    with locked(d.work, d.out) as d.lock:
        d.build()
        print(f"{size} CALIBRATED:", json.dumps({k: v for k, v in chosen(size, d.out, d.work, make, only).items() if k != "stat"}), flush=True)
        if size == "1.5B" and not only:
            first = e01()
            for n in LINES:
                make(f"lr-{first['settings']['lr']:g}", n, first["settings"]["lr"])
            print(f"{size} THE TWO ENGINES:", json.dumps(engines_agree(d.out, d.work, first)), flush=True)


def check(arguments):
    """The nine checks, with as many answers side by side as in the training: check.py leaves that to the engine, and this one would take 256."""
    sys.path.insert(0, str(ROOT / "slad"))
    import check as nine
    import engine_torch
    for f in (engine_torch.Engine.answer, engine_torch.Engine.score):
        f.__defaults__ = (*f.__defaults__[:-1], BATCH) if f.__defaults__[-1] == 256 else f.__defaults__
    sys.argv = ["check.py", *arguments]
    nine.main()


def price(work):
    """Hours of lines 1 to 12, from the calibrations: training as measured, answers and scores by their number. The untrained model answered all questions."""
    out = {}
    tests = read(work / LINES[0] / "tests.jsonl")
    for size in (s for s in SIZES if (work / "e05" / s / BASE / LINES[0] / "stat.json").exists()):
        records = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((work / "e05" / size).glob("*/line-*/stat.json"))]
        at = lambda step: [r["tests"][step] for r in records if step in r["tests"]]
        if not at("648"):
            continue                # nothing trained yet
        speed = lambda what, much, step: sum(x[what] for x in at(step)) / sum(x[much] for x in at(step))
        trained = [r["train_s"] for r in records if "648" in r["tests"]]
        answering, scoring = len(tests) * speed("seconds", "answers", "0"), len(scored_tests(tests, 648)) * speed("swap_seconds", "swaps", "648")
        before = answering + len(scored_tests(tests, 0)) * speed("swap_seconds", "swaps", "0")
        once = mean(trained) + answering + scoring
        out[size] = {"training": round(mean(trained)), "answering": round(answering), "scoring": round(scoring), "one training with its tests": round(once),
                     "hours of 24 trainings": round((24 * once + 12 * before) / 3600, 2), "hours of arm fixed": round(12 * (once + before) / 3600, 2),
                     "hours of the calibration": round(sum(r["total_s"] for r in records) / 3600, 2)}
    return out


# ---------------- registration files

def register(size, runs, data, tok, first):
    """first: the registration of E01. Facts, tests, lines, arms and the plan of scoring are taken from there, because the tokenizer is the same."""
    for n in (*(int(n[-3:]) for n in LINES), *first["lines"]):
        build.build(n, data)
    found = chosen(size, runs, data)
    calibration.scored_as_planned(tok, runs, data, found["runs"])
    settings, engines = settings_of(found["stat"]), engines_agree(runs, data, first) if size == "1.5B" else {}
    if engines and not engines["close"]:
        raise SystemExit(f"the two engines lie too far apart: {json.dumps(engines)}")
    odd = [k for k in SAME if settings[k] != first["settings"][k]]
    odd += [k for k, v in {"model": the_model(size), "engine": "torch", "code": code_id("torch"), "loras": 7 * SIZES[size]["blocks"], "lr": found["lr"]}.items() if settings[k] != v]
    if odd:
        raise SystemExit(f"{size}: {', '.join(odd)} of the calibration are not those of the card")
    if {n: checksums(data / n) for n in first["data"]} != first["data"]:
        raise SystemExit("these are not the lines of E01")
    evidence = {k: v for k, v in found.items() if k not in ("stat", "least")} | ({"the two engines": engines} if engines else {})
    return {"card": "E05", "size": size, **{k: first[k] for k in ("lines", "arms", "checkpoints")}, "keep": "", "least_push": found["least"], "settings": settings,
            "wordings": first["wordings"], "calibration": evidence, "data": first["data"], "plan": first["plan"]}


def again(card, other):
    """Arm fixed of a registered size with the rate of another card: steps 5 and 6. Against E01, the same model, the least signal is that of E01. A rate that
    comes from another size has none, so there is no verdict."""
    if card["settings"]["lr"] == other["settings"]["lr"]:
        raise SystemExit("the rates are the same, there is nothing to repeat")
    alike = card["settings"]["model"] == other["settings"]["model"]
    return {**{k: v for k, v in card.items() if k != "calibration"}, "arms": ["fixed"], "least_push": other["least_push"] if alike else None,
            "settings": {**card["settings"], "lr": other["settings"]["lr"]}, "plan": {"fixed": card["plan"]["fixed"]}}


# ---------------- lines 1 to 12

def train(path, model, work, out):
    """Like run_lines.py, but one process trains many lines, because nobody else needs the rented card and loading a large model takes long. The first
    training is compared with the card before the next one begins, the others when their process has ended."""
    from slad.run_lines import done, marks_of
    card = json.loads(path.read_text(encoding="utf-8"))
    s, lines = card["settings"], [f"line-{n:03d}" for n in card["lines"]]
    if (s["engine"], s["model"], s["code"]) != (ENGINE.stem.split("_")[1], model_id(model), code_id(s["engine"])):
        raise SystemExit("this is not the registered engine, model or code")
    d = Driver(model, work, [])
    for folder in (work, out):
        folder.mkdir(parents=True, exist_ok=True)
    with locked(work, out) as d.lock:
        d.build("build", lines)
        if {n: checksums(work / n) for n in lines} != card["data"]:
            raise SystemExit("these are not the registered lines")
        for arm, some in itertools.product(card["arms"], (lines[:1], lines[1:])):
            left = [n for n in some if not done(out / arm / n, card, work / n, arm)]
            if left:
                d.run(ENGINE, "--model", model, "--data", work, "--out", out / arm, "--lines", ",".join(n[-3:] for n in left), "--arm", arm, "--lr", s["lr"],
                      "--rank", s["rank"], "--scale", s["scale"], "--warmup", s["warmup"], "--steps", s["steps"], "--batch", s["batch"], "--tests", s["tests"],
                      "--dtype", s["dtype"], "--checkpoints", ",".join(map(str, marks_of(card, arm))), "--keep", card["keep"])
            if missing := [n for n in left if not done(out / arm / n, card, work / n, arm)]:
                raise SystemExit(f"{arm}: {', '.join(missing)} left no result")
            print(f"DONE {card['size']} arm {arm}: {', '.join(some)}", flush=True)
    print(f"ALL DONE {card['size']}", flush=True)


# ---------------- the sentences over the sizes

GAP = (("the fitted trend of the gap rises with the size", lambda v: v > EPS),
       ("the fitted trend of the gap falls with the size", lambda v: v < -EPS))
RATIO = (("the fitted trend of the ratio falls by more than a tenth per tenfold size", lambda v: v < LOW - EPS),
         ("the fitted trend of the ratio rises by more than a tenth per tenfold size", lambda v: v > HIGH + EPS),
         ("the fitted trend of the ratio stays within a tenth per tenfold size", lambda v: LOW + EPS < v < HIGH - EPS))


def slope(y, sizes, line):
    """Of the straight line through the points of one line, by least squares: change of y per tenfold number of parameters."""
    x = {s: math.log10(SIZES[s]["billions"]) for s in sizes}
    middle = mean(x.values())
    return math.fsum((x[s] - middle) * y[s][line] for s in sizes) / math.fsum((v - middle) ** 2 for v in x.values())


def fit(y, sizes, back=float):
    """The mean slope over the lines and its interval."""
    v = interval([slope(y, sizes, n) for n in next(iter(y.values()))], LEVEL)
    return {k: back(v[k]) for k in ("mean", "low", "high")}


def trend(y, zones=(), otherwise=None, back=float, ends=("mean",)):
    """y: size -> line -> number. The fit over all these sizes, the slope of every line, the fits without each of the sizes, and the sentence of the first zone
    that holds both ends of the interval. A size without which one of the "ends" lies outside that zone is named in the sentence."""
    sizes = list(y)
    out = fit(y, sizes, back) | {"line by line": {n: back(slope(y, sizes, n)) for n in y[sizes[0]]}, "sizes": sizes}
    if len(sizes) > FEWEST:
        out["without"] = {s: fit(y, [o for o in sizes if o != s], back) for s in sizes}
    if zones:
        said, inside = next(((text, zone) for text, zone in zones if zone(out["low"]) and zone(out["high"])), (otherwise, None))
        alone = [s for s, v in out.get("without", {}).items() if inside and not all(inside(v[k]) for k in ends)]
        out["sentence"] = said + (f", but not without {named(alone)}" if alone else "")
    return out


def named(sizes):
    return " and ".join(f"the model of {s.removesuffix('B')} billion" for s in sizes)


def confirmed(y, out, *how, **more):
    """The trend over all sizes, or, if some of them do not count, an exploratory one over the others. out: those that do not count."""
    rest = {s: v for s, v in y.items() if s not in out}
    if len(rest) < FEWEST:
        return {"sentence": "no sentence: fewer than three sizes can be measured", "do not count": out}
    found = trend(rest, *how, **more)
    return {**found, "sentence": f"exploratory, without {named(out)}: {found['sentence']}", "do not count": out} if out else found


def compare(results):
    """results: size -> what analyse.py wrote about its lines 1 to 12, in the order of the sizes."""
    sizes, lines = list(results), list(next(iter(results.values()))["per_line"]["fixed"])
    if any(list(r["per_line"][arm]) != lines for r in results.values() for arm in ("fixed", "mix")):
        raise SystemExit("not all sizes have the same lines")
    verdicts = {s: r["decision"]["verdict"] for s, r in results.items()}
    numbers = lambda arm, key: {s: {n: t["648"].get(key) for n, t in r["per_line"][arm].items()} for s, r in results.items()}
    combine = lambda f, *tables: {s: {n: f(*(t[s][n] for t in tables)) for n in lines} for s in sizes}
    enough = lambda table, least: {s for s in sizes if math.fsum(table[s].values()) / len(lines) >= float(least) - EPS}
    accept_a, accept_s, recall, push_a, push_s = (numbers("fixed", k) for k in ("accept_A", "accept_S", "recall_S", "push_A", "push_S"))
    gap = combine(lambda a, s: 100 * (a - s), accept_a, accept_s)
    small = [s for s in sizes if s not in enough(recall, STORED) & enough(accept_a, LEFT)]
    out = {"verdicts": verdicts, "gap": confirmed(gap, small, GAP, "no trend of the gap was shown", ends=("low", "high"))}

    ratios = {s: r["decision"]["push S / push A, line by line"] for s, r in results.items()}
    blind = [s for s in sizes if verdicts[s].startswith("NOT MEASURABLE")]
    gone = {s: [n for n in lines if ratios[s][n] < FLOOR - EPS] for s in sizes if s not in blind}
    logs = {s: {n: math.log(x) for n, x in ratios[s].items()} for s in sizes if s not in blind and not gone[s]}
    out["ratio"] = confirmed({s: logs.get(s) for s in sizes}, [s for s in sizes if s not in logs], RATIO, "undecided", math.exp)
    first = [f"the push of stored facts has all but vanished in line {int(n[-3:])} of {named([s])}" for s, some in gone.items() for n in some]
    out["ratio"]["sentence"] = "; ".join([*first, out["ratio"]["sentence"]])
    out["ratios that are missing or below 0.01"] = {f"{s}, {n}": {"push_S": push_s[s][n], "push_A": push_a[s][n]} for s in sizes for n in lines
                                                    if n not in ratios[s] or ratios[s][n] < FLOOR - EPS}
    middle = [math.exp(mean(t.values())) for t in logs.values()]
    beside = {"accepted corrections of A": combine(lambda a: 100 * a, accept_a), "accepted corrections of S": combine(lambda s: 100 * s, accept_s),
              "gap as a share of A": {s: {n: 100 * (1 - accept_s[s][n] / accept_a[s][n]) for n in lines} for s in sizes if all(accept_a[s].values())}}
    out |= {"largest factor between two sizes": max(middle) / min(middle) if len(middle) > 1 else None, "beside": {what: trend(y) for what, y in beside.items() if len(y) >= FEWEST}}
    for what, top, bottom in (("push D / push A, arm mix", "push_D", "push_A"), ("push C / push D, arm mix", "push_C", "push_D")):
        above, below = numbers("mix", top), numbers("mix", bottom)
        usable = {s: {n: math.log(max(above[s][n] / below[s][n], FLOOR)) for n in lines} for s in sizes      # with the floor, as every other ratio of E01
                  if all(above[s][n] is not None and (below[s][n] or 0) > 0 for n in lines)}
        if len(usable) >= FEWEST:
            out["beside"][what] = trend(usable, back=math.exp)
    points = lambda table: interval(100 * x for x in table.values())
    out["sizes"] = {s: {"accepted corrections of A": points(accept_a[s]), "accepted corrections of S": points(accept_s[s]), "gap": interval(gap[s].values()),
                        "recall of S": points(recall[s]), "ratio": results[s]["decision"]["push S / push A"], "ratio, line by line": ratios[s]} for s in sizes}
    return out


def one_study(cards, first):
    """What the registrations of the sizes must share, so that their lines can be compared one by one."""
    want = next(iter(cards.values()))
    wrong = [f"{s}: {k}" for s, c in cards.items() for k in ("lines", "arms", "checkpoints", "data", "plan", "wordings") if c[k] != first[k]]
    wrong += [f"{s}: {k}" for s, c in cards.items() for k in ("engine", "code", "versions", "machine", *SAME) if c["settings"][k] != want["settings"][k]]
    return wrong + [f"{s}: model" for s, c in cards.items() if c["settings"]["model"] != the_model(s)]


def main():
    what, *rest = sys.argv[1:] or [""]
    if what == "calibrate":
        end_on_signals()
        calibrate(rest[0], *(pathlib.Path(x).resolve() for x in rest[1:3]), *map(float, rest[3:]))
    elif what == "check":
        check(rest)
    elif what == "price":
        print(json.dumps(price(pathlib.Path(rest[0])), indent=1))
    elif what == "register":
        from slad.register import tokenizer
        size, work = rest[0], pathlib.Path(rest[1])
        print(json.dumps(register(size, work / "e05" / size, work, tokenizer(rest[2], the_model(size)), e01()), indent=1, allow_nan=False))
    elif what == "again":
        print(json.dumps(again(*(json.loads(pathlib.Path(x).read_text(encoding="utf-8")) for x in rest)), indent=1, allow_nan=False))
    elif what == "train":
        end_on_signals()
        train(*(pathlib.Path(x).resolve() for x in rest))
    elif what == "compare":
        folder = pathlib.Path(rest[0])
        cards = {s: json.loads(p.read_text(encoding="utf-8")) for s in SIZES if (p := ROOT / "cards" / f"E05-{s}.json").exists()}
        if wrong := one_study(cards, e01()):
            raise SystemExit(f"the sizes were not registered alike: {', '.join(wrong)}")
        results = {s: json.loads((folder / s / "summary.json").read_text(encoding="utf-8")) for s in cards}
        for s, r in results.items():       # a network of n blocks has 2 n + 1 points on its curves
            if {len(x) for x in r["through_the_network"]["fixed"].values()} != {2 * SIZES[s]["blocks"] + 1}:
                raise SystemExit(f"this is not an evaluation of {s}: its network has another number of blocks")
        found = compare(results)
        rented = next((p for p in (folder / "1.5B-rate-of-E01" / "summary.json", folder / "1.5B" / "summary.json") if p.exists()), None)
        found["the repetition of E01, rented card / reference machine"] = "not compared" if not rented else between.between(
            *(json.loads(p.read_text(encoding="utf-8"))["decision"] for p in (rented, ROOT / "results" / "E01" / "summary.json")), [f"line-{n:03d}" for n in e01()["lines"]])
        text = json.dumps(found, indent=1, allow_nan=False) + "\n"
        print(text, end="")
        if len(rest) > 1:
            write(pathlib.Path(rest[1]), text)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
