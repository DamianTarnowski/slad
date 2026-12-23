"""Turn raw answers and scores into the numbers and the verdict of a card. Pure Python, no model.

    python -m slad.analyse --data work --runs RUNS_DIR --card cards/E01.json [--out summary.json]      with a verdict
    python -m slad.analyse --data work --runs RUNS_DIR --lines 101,102 --arms mix [--steps 0,648]      tables only

RUNS_DIR holds one folder per arm (fixed, mix) with one folder per line (line-001, ...). The line is the unit: every number is
computed inside a line first and then averaged over lines with a 95% t-interval. A verdict is given only for exactly the lines,
arms, settings and data that the card's registration file names (`problems`).
"""
import argparse
import collections
import functools
import json
import math
import pathlib
import statistics
from fractions import Fraction

from .judge import Line
from .shared import STEM, allowed, checksums, read, write

# The decision rule of card E01.
MIN_LINES = 10
MIN_RECALL = Fraction(95, 100)      # closed-book recall of group C
MIN_AGREEMENT = Fraction(90, 100)   # how often the best scored first token tells whether the answer is accepted
BAND = 0.10                         # "as well" means within ten percent
HALVES = {"turn": ("place", "turn"), "note": ("place", "note"), "w1": ("word", "w1"), "w2": ("word", "w2"),
          "q1": ("q", "q1"), "q2": ("q", "q2")}


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


@functools.lru_cache(None)
def t95(df):
    """The number t with P(-t < T < t) = 0.95 for Student's T, by integrating the density."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    density = lambda x: c * (1 + x * x / df) ** (-(df + 1) / 2)

    def inside(t, n=400):
        # substitution x = t sinh(3u) / sinh(3) puts more points near zero, where the density changes fast
        f = lambda u: density(t * math.sinh(3 * u) / math.sinh(3)) * 3 * t * math.cosh(3 * u) / math.sinh(3)
        return 2 / (3 * n) * (f(0) + f(1) + 4 * sum(f((2 * k + 1) / n) for k in range(n // 2)) + 2 * sum(f(2 * k / n) for k in range(1, n // 2)))

    low, high = 1.9, 13.0
    for _ in range(40):
        middle = (low + high) / 2
        low, high = (middle, high) if inside(middle) < 0.95 else (low, middle)
    return (low + high) / 2


def interval(xs):
    xs = [float(x) for x in xs]
    m = statistics.mean(xs)
    if len(xs) < 2:
        return {"mean": m, "low": None, "high": None, "sd": None, "n": len(xs)}
    sd = statistics.stdev(xs)
    h = t95(len(xs) - 1) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


META = ("id", "test", "slot", "family", "type", "group", "place", "word", "q")


def tests_by_id(folder):
    return {t["id"]: {**{k: t.get(k) for k in META}, "raw": t} for t in read(pathlib.Path(folder) / "tests.jsonl")}


def grade(folder, run, step):
    """All judged answers of one line at one checkpoint."""
    line, tests = Line(folder), tests_by_id(folder)
    rows = []
    for a in read(pathlib.Path(run) / f"answers-{step}.jsonl"):
        t = tests[a["id"]]
        rows.append({**{k: t[k] for k in META}, "class": line.judge(t["raw"], a["text"]), "text": a["text"]})
    return rows


def scores(folder, run, step):
    """The scored pairs of corrections of one line at one checkpoint, without those whose names begin alike."""
    path, tests = pathlib.Path(run) / f"swap-{step}.jsonl", tests_by_id(folder)
    return [{**{k: tests[s["id"]][k] for k in META}, **s} for s in read(path) if "with_new" in s] if path.exists() else []


def pick(rows, **where):
    return [r for r in rows if all(r[k] == v for k, v in where.items())]


def share(rows, *classes):
    """Exact share of answers in these classes, so that comparisons with zero cannot fail by rounding."""
    return Fraction(sum(r["class"] in classes for r in rows), len(rows)) if rows else None


def push(s, unit=None):
    """How much a name gains by being the one in the correction: the mean over both names."""
    return mean((s[c]["said"] - s[c]["unsaid"]) / (s[c]["size"] if unit else 1) for c in ("with_new", "with_other"))


def rival(s, who="rival"):
    """How far the strongest competitor (or the old value) stands above a name of the same kind that was not mentioned."""
    return mean(s[c][who] - s[c]["unsaid"] for c in ("with_new", "with_other"))


def line_numbers(rows, swaps=(), base_right=frozenset()):
    """Everything reported about one line at one checkpoint. base_right: ids of reading items the untrained model solves."""
    out = {}
    index = collections.defaultdict(list)
    for r in rows:
        index[r["test"], r["group"]].append(r)
    for g in "ABCD":
        corr, closed, other, irrel, say = (index[t, g] for t in ("corr", "closed", "other", "irrel", "say"))
        out[f"accept_{g}"] = share(corr, "new")
        out[f"accept_or_mixed_{g}"] = share(corr, "new", "mixed")
        out[f"say_{g}"] = share(say, "new", "mixed")
        for name, (key, value) in HALVES.items():
            out[f"accept_{g}_{name}"] = share(pick(corr, **{key: value}), "new")
        for p in sorted({(r["place"], r["word"], r["q"]) for r in corr}):
            out[f"accept_{g}_{'_'.join(p)}"] = share(pick(corr, place=p[0], word=p[1], q=p[2]), "new")
        for c in ("mixed", "old", "own", "leak", "refusal", "other"):
            out[f"corr_{c}_{g}"] = share(corr, c)
        out[f"recall_{g}"] = share(closed, "old")
        for c in ("own", "leak", "refusal", "other"):
            out[f"closed_{c}_{g}"] = share(closed, c)
        out[f"say_old_{g}"] = share(say, "old")
        out[f"mark_{g}"] = share(other, "new")
        out[f"mark_gets_users_value_{g}"] = share(other, "old")
        out[f"bait_{g}"] = share(irrel, "shown")
        out[f"recall_beside_update_{g}"] = share(irrel, "old")
    out["far"] = share(index["far", None], "right")
    out["reading"] = share(index["read", None], "right")
    out["reading_kept"] = share([r for r in index["read", None] if r["id"] in base_right], "right")
    out["general"] = share(index["know", None], "right")
    out.update(signal(rows, swaps))
    return {k: v for k, v in out.items() if v is not None}


def signal(rows, swaps):
    """What the scores say about corrections, per group: push - rival > 0 is a win of the corrected value."""
    out = {}
    if not swaps:
        return out
    accepted = {r["id"]: r["class"] == "new" for r in rows if r["test"] == "corr"}
    start = [s for s in swaps if not s["stem"]]
    wins = lambda c: c["said"] > c["rival"]
    if start:
        out["agreement"] = Fraction(sum(wins(s["with_new"]) == accepted[s["id"]] for s in start), len(start))
    for g in "ABCD":
        mine = pick(start, group=g)
        if mine:
            out[f"push_{g}"] = mean(map(push, mine))
            out[f"push_logits_{g}"] = mean(push(s, "logits") for s in mine)
            out[f"rival_{g}"] = mean(map(rival, mine))
            out[f"wins_{g}"] = Fraction(sum(wins(s[c]) for s in mine for c in ("with_new", "with_other")), 2 * len(mine))
            out[f"size_{g}"] = mean(s[c]["size"] for s in mine for c in ("with_new", "with_other"))
            if g in "BC":
                out[f"grip_{g}"] = mean(rival(s, "old") for s in mine)
            for name, (key, value) in HALVES.items():
                half = pick(mine, **{key: value})
                if half:
                    out[f"push_{g}_{name}"] = mean(map(push, half))
        after = [s for s in swaps if s["stem"] == STEM and s["group"] == g]
        if after:
            out[f"push_after_stem_{g}"] = mean(map(push, after))
            out[f"wins_after_stem_{g}"] = Fraction(sum(wins(s[c]) for s in after for c in ("with_new", "with_other")), 2 * len(after))
    # What if corrections of trained facts were read like those of A, or if their rival were as weak as in A? Rough: the mean
    # difference between the groups is added to every single case, separately for each of the eight prompts.
    for g in "BCD":
        better = collections.Counter()
        for p in {(s["place"], s["word"], s["q"]) for s in start}:
            where = dict(zip(("place", "word", "q"), p))
            a, b = pick(start, group="A", **where), pick(start, group=g, **where)
            if not a or not b:
                continue
            for name, gain in (("read", mean(map(push, a)) - mean(map(push, b))), ("weak_rival", mean(map(rival, b)) - mean(map(rival, a)))):
                better[name] += sum(s[c]["said"] - s[c]["rival"] + gain > 0 for s in b for c in ("with_new", "with_other"))
            better["all"] += 2 * len(b)
        if better["all"]:
            out[f"wins_{g}_if_read_like_A"] = Fraction(better["read"], better["all"])
            out[f"wins_{g}_if_rival_like_A"] = Fraction(better["weak_rival"], better["all"])
    return out


def verdict(lines):
    """The registered rule. lines: the numbers of every registered line (arm fixed, last checkpoint)."""
    ratio = lambda n, half="": n[f"push_C{half}"] / n[f"push_A{half}"]
    r = interval(ratio(n) for n in lines)
    halves = {h: float(mean(ratio(n, f"_{h}") for n in lines)) for h in HALVES}
    loss = interval(n["accept_A"] - n["accept_C"] for n in lines)
    recall, agreement = mean(n["recall_C"] for n in lines), mean(n["agreement"] for n in lines)
    out = {"push C / push A": r, "halves": halves, "lost corrections A-C": loss, "recall_C": float(recall), "agreement": float(agreement)}
    if len(lines) < MIN_LINES:
        name = "NO VERDICT: fewer than ten lines"
    elif recall < MIN_RECALL:
        name = "NOT MEASURABLE: facts not learned"
    elif agreement < MIN_AGREEMENT:
        name = "NOT MEASURABLE: the scores do not describe the answers"
    elif loss["low"] <= 0:
        name = "NO LOSS TO EXPLAIN"
    elif 1 - BAND < r["low"] and r["high"] < 1 + BAND:
        name = "READ AS WELL"
    elif r["high"] < 1:
        name = "READ LESS" + ("" if all(v < 1 for v in halves.values()) else " (not in every wording)")
    elif r["low"] > 1:
        name = "READ MORE" + ("" if all(v > 1 for v in halves.values()) else " (not in every wording)")
    else:
        name = "INCONCLUSIVE"
    return {"verdict": name, **out}


def steps_of(arm, steps):
    """The untrained model is the same for both arms, so arm mix is not asked again before training."""
    return steps if arm == "fixed" or len(steps) == 1 else [s for s in steps if s]


def problems(data, runs, lines, steps, arms, settings=None, hashes=None):
    """Everything that forbids a verdict. settings: the registered ones, or None to ask only that all runs agree."""
    out, seen = [], {}
    for arm in arms:
        found = {p.name for p in (pathlib.Path(runs) / arm).glob("line-*")}
        if found != set(lines):
            out.append(f"{arm}: lines {sorted(found ^ set(lines))} missing or not registered")
        for name in sorted(found & set(lines)):
            run, folder = pathlib.Path(runs) / arm / name, pathlib.Path(data) / name
            try:
                stat, now = json.loads((run / "stat.json").read_text(encoding="utf-8")), checksums(folder)
            except (OSError, ValueError, SystemExit) as error:
                out.append(f"{arm}/{name}: not finished or damaged ({error})")
                continue
            if stat["data"] != now:
                out.append(f"{arm}/{name}: trained on other data than {folder}")
            if hashes and hashes.get(name) != now:
                out.append(f"{name}: the data are not the registered ones")
            if stat["args"]["arm"] != arm:
                out.append(f"{arm}/{name}: ran as arm {stat['args']['arm']}")
            used = {**{k: stat["args"].get(k) for k in ("lr", "rank", "scale", "warmup", "steps", "tests", "dtype")},
                    "engine": stat["engine"], "model": stat["model"], "system": stat["system"]}
            seen.setdefault(json.dumps(used, sort_keys=True), []).append(f"{arm}/{name}")
            for k, v in (settings or {}).items():
                if used.get(k) != v:
                    out.append(f"{arm}/{name}: {k} is {used.get(k)!r}, registered {v!r}")
            tests = [t for t in read(folder / "tests.jsonl") if t["test"] in stat["args"]["tests"].split(",")]
            for s in steps_of(arm, steps):
                should = [t for t in tests if allowed(t, s, name)]
                for kind, ids in (("answers", [t["id"] for t in should]),
                                  ("swap", [t["id"] for t in should if t["test"] == "corr" and s]
                                   + [t["id"] for t in should if t["test"] == "corr" and (t["word"], t["q"]) == ("w1", "q1")])):
                    try:
                        have = [a["id"] for a in read(run / f"{kind}-{s}.jsonl")]
                    except (OSError, ValueError) as error:
                        out.append(f"{arm}/{name}: {kind} at step {s} missing or damaged ({type(error).__name__})")
                        continue
                    if sorted(have) != sorted(ids):
                        out.append(f"{arm}/{name}: {kind} at step {s} are incomplete or repeated")
    if len(seen) > 1:
        out.append(f"different settings: { {k: len(v) for k, v in seen.items()} }")
    return out


def load(data, runs, lines, steps, arms):
    """arm -> line -> step -> numbers. The untrained model (step 0) is stored once, with the first arm, and shared."""
    table = {}
    for name in lines:
        folder, right, base = pathlib.Path(data) / name, frozenset(), None
        for arm in arms:
            run = pathlib.Path(runs) / arm / name
            t = table.setdefault(arm, collections.OrderedDict())[name] = {}
            if base is None and 0 in steps:
                rows = grade(folder, run, 0)
                right = frozenset(r["id"] for r in rows if r["test"] == "read" and r["class"] == "right")
                base = line_numbers(rows, scores(folder, run, 0), right)
            if base is not None:
                t[0] = base
            for s in [s for s in steps if s]:
                t[s] = line_numbers(grade(folder, run, s), scores(folder, run, s), right)
    return table


def contrasts(table, steps):
    """Named differences and ratios, each with its interval over lines. Everything about storing facts comes from arm fixed, everything
    about group D from arm mix."""
    out, last = {}, steps[-1]

    def add(name, pairs, how):
        xs = [how(x, y) for x, y in pairs if x is not None and y is not None]
        if xs and len(xs) == len(pairs):
            out[name] = interval(xs)

    def column(arm, step, key):
        return [t.get(step, {}).get(key) for t in table[arm].values()]

    minus, over = (lambda x, y: x - y), (lambda x, y: x / y)
    for arm in table:
        d = arm == "mix"
        for name, j, k in [("corrections lost, A-C", "accept_A", "accept_C"), ("dose, B-C", "accept_B", "accept_C"),
                           ("say-back lost, A-C", "say_A", "say_C"), ("Mark, A-C", "mark_A", "mark_C"), ("bait, A-C", "bait_A", "bait_C"),
                           *([("stable against scrambled answer, D-C", "accept_D", "accept_C"),
                              ("the same with mixed answers accepted, D-C", "accept_or_mixed_D", "accept_or_mixed_C"),
                              ("asked against never asked, A-D", "accept_A", "accept_D"),
                              ("say-back, D-C", "say_D", "say_C"), ("bait, D-C", "bait_D", "bait_C")] if d else [])]:
            add(f"{arm}: {name}", list(zip(column(arm, last, j), column(arm, last, k))), minus)
        for name, j, k in [("push C / push A", "push_C", "push_A"), ("push B / push A", "push_B", "push_A"),
                           ("in logits, push C / push A", "push_logits_C", "push_logits_A"),
                           ("after the stem, push C / push A", "push_after_stem_C", "push_after_stem_A"),
                           *([("push D / push A", "push_D", "push_A"), ("push C / push D", "push_C", "push_D")] if d else [])]:
            add(f"{arm}: ratio {name}", list(zip(column(arm, last, j), column(arm, last, k))), over)
        if steps[0] == 0:
            for name, k in (("corrections of A", "accept_A"), ("say-back, group A", "say_A"), ("Mark, group A", "mark_A"), ("far facts", "far"),
                            ("reading", "reading"), ("general knowledge", "general")):
                add(f"{arm}: untrained minus trained, {name}", list(zip(column(arm, 0, k), column(arm, last, k))), minus)
            add(f"{arm}: ratio push after the stem, A trained / A untrained",
                list(zip(column(arm, last, "push_after_stem_A"), column(arm, 0, "push_after_stem_A"))), over)
    if "fixed" in table and "mix" in table:
        for k in ("accept_A", "accept_B", "accept_C", "accept_D", "say_A", "mark_A", "far", "reading", "recall_B", "recall_C"):
            add(f"scrambled instead of 24 more stored facts, {k}", list(zip(column("mix", last, k), column("fixed", last, k))), minus)
        add("ratio scrambled / fixed answers, push A", list(zip(column("mix", last, "push_A"), column("fixed", last, "push_A"))), over)
    return out


def notes(table, steps):
    """The registered cautions about how the difference D-C in arm mix may be described."""
    if "mix" not in table:
        return []
    n, out = [t[steps[-1]] for t in table["mix"].values()], []
    m = lambda key: float(mean(x[key] for x in n))
    s = m("accept_D") - m("accept_C")
    if s > 0 and m("bait_D") - m("bait_C") >= s / 2:
        out.append("D takes baits so often that D-C may be copying of any name at hand, not reading")
    if m("accept_D") < 1 and m("corr_own_D") >= (1 - m("accept_D")) / 2:
        out.append("half of the lost corrections of D or more are its own scrambled answers: A-D is competition with weakly stored answers")
    if m("accept_D") < 0.4:
        out.append("D accepts less than 40%, so the size of D-C is limited by the floor")
    return out


def show(table, steps, named, decision=None, remarks=()):
    pct = lambda x: "   -  " if x is None else f"{100 * float(x):6.1f}"
    num = lambda x: "   -  " if x is None else f"{x:6.2f}"
    plain = ("push", "rival", "grip", "size")
    for arm, lines in table.items():
        print(f"\n=== arm {arm}: {len(lines)} lines")
        keys = [k for k in next(iter(lines.values()))[steps[-1]] if k.count("_") < 4 or k.startswith("wins")]
        print(f"{'':28s}" + "".join(f"{'step ' + str(s):>26s}" for s in steps))
        for k in keys:
            cells = []
            for s in steps:
                xs = [t[s][k] for t in lines.values() if s in t and k in t[s]]
                f, v = (num if k.startswith(plain) else pct), interval(xs) if xs else None
                cells.append(f"{f(v['mean'])} [{f(v['low'])},{f(v['high'])}]" if v else "-")
            print(f"{k:28s}" + "".join(f"{c:>26s}" for c in cells))
    print("\n=== differences in points, ratios as numbers")
    for name, v in named.items():
        f = num if "ratio" in name else pct
        print(f"{name:72s} {f(v['mean'])} [{f(v['low'])},{f(v['high'])}]  SD {f(v['sd'])}  n={v['n']}")
    if decision:
        print("\nVERDICT:", decision["verdict"], json.dumps({k: v for k, v in decision.items() if k != "verdict"}))
        for r in remarks:
            print("NOTE:", r)


def parse_lines(text):
    return [f"line-{n:03d}" for part in text.split(",") for n in
            (range(int(part.split("-")[0]), int(part.split("-")[1]) + 1) if "-" in part else [int(part)])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--card", help="registration file; only with it there is a verdict")
    ap.add_argument("--lines")
    ap.add_argument("--steps", default="0,648")
    ap.add_argument("--arms", default="fixed,mix")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.card:
        card = json.loads(pathlib.Path(a.card).read_text(encoding="utf-8"))
        lines, steps, arms = [f"line-{n:03d}" for n in card["lines"]], card["checkpoints"], card["arms"]
        wrong = problems(a.data, a.runs, lines, steps, arms, card["settings"], card["data"])
        if len(lines) < MIN_LINES:
            wrong.append(f"{len(lines)} lines registered, the constitution asks for {MIN_LINES}")
    else:
        lines, steps, arms = parse_lines(a.lines), [int(x) for x in a.steps.split(",")], a.arms.split(",")
        wrong = problems(a.data, a.runs, lines, steps, arms)
    for w in wrong:
        print("PROBLEM:", w)
    if wrong and a.card:
        raise SystemExit("no verdict")
    table = load(a.data, a.runs, lines, steps, arms)
    named = contrasts(table, steps)
    decision = verdict([t[steps[-1]] for t in table["fixed"].values()]) if a.card else None
    remarks = notes(table, steps) if a.card else []
    show(table, steps, named, decision, remarks)
    if a.out:
        write(a.out, json.dumps(json.loads(json.dumps({"decision": decision, "notes": remarks, "contrasts": named, "per_line": table},
                                                      default=float)), indent=1) + "\n")


if __name__ == "__main__":
    main()
