"""Turn raw answers and scores into the numbers and the verdict of a card. Pure Python, no model.

    python -m slad.analyse --data work --runs RUNS_DIR --card cards/E01.json [--out summary.json]      with a verdict
    python -m slad.analyse --data work --runs RUNS_DIR --lines 101,102 --arms mix [--steps 0,648]      tables only

RUNS_DIR holds one folder per arm (fixed, mix) with one folder per line (line-001, ...). The line is the unit: every number is
computed inside a line first and then averaged over lines with a 95% t-interval. Ratios are averaged as logarithms. A verdict is given
only for exactly the lines, arms, settings and data that the card's registration file names (`problems`).

Groups: A never asked, B one answer 24 times, C one answer 96 times, D 96 times: many answers in arm mix, one in arm fixed. In arm fixed
C and D have the same treatment; together they are S, the 48 facts stored by 96 repetitions.
"""
import argparse
import collections
import functools
import itertools
import json
import math
import pathlib
import statistics
from fractions import Fraction

from .judge import Line
from .shared import STEM, allowed, checksums, fingerprint, read, write

# The decision rule of card E01.
MIN_LINES, ROTATION = 10, 4         # at least ten lines, and whole rotations of the facts over the groups
MIN_RECALL = Fraction(95, 100)      # closed-book recall of S
MIN_AGREEMENT = Fraction(90, 100)   # how often the winner of the first token tells whether the correction is accepted, in A and in S
MIN_PAIRS = Fraction(80, 100)       # pairs of names that can be told apart by their first tokens, in A and in S
LOW, HIGH = 0.90, 1.10              # three zones that do not overlap: weaker, about equal, stronger
FLOOR = 0.01                        # the least ratio
MARGINS = {"turn": ("place", "turn"), "note": ("place", "note"), "w1": ("word", "w1"), "w2": ("word", "w2"),
           "q1": ("q", "q1"), "q2": ("q", "q2")}
BOTH = ("with_new", "with_other")


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


@functools.lru_cache(None)
def t95(df, level=0.95):
    """The number t with P(-t < T < t) = level for Student's T, by integrating the density."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    density = lambda x: c * (1 + x * x / df) ** (-(df + 1) / 2)

    def inside(t, n=400):
        # substitution x = t sinh(3u) / sinh(3) puts more points near zero, where the density changes fast
        f = lambda u: density(t * math.sinh(3 * u) / math.sinh(3)) * 3 * t * math.cosh(3 * u) / math.sinh(3)
        return 2 / (3 * n) * (f(0) + f(1) + 4 * sum(f((2 * k + 1) / n) for k in range(n // 2)) + 2 * sum(f(2 * k / n) for k in range(1, n // 2)))

    low, high = 0.0, 100.0
    for _ in range(50):
        middle = (low + high) / 2
        low, high = (middle, high) if inside(middle) < level else (low, middle)
    return (low + high) / 2


def interval(xs, level=0.95):
    xs = [float(x) for x in xs]
    m = statistics.mean(xs)
    if len(xs) < 2:
        return {"mean": m, "low": None, "high": None, "sd": None, "n": len(xs)}
    sd = statistics.stdev(xs)
    h = t95(len(xs) - 1, level) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def ratio(pairs):
    """Geometric mean of x / y over lines with its interval. None if a y is not positive. A signal that is gone counts as one hundredth
    ("floor": in how many lines)."""
    pairs = [(float(x), float(y)) for x, y in pairs]
    if any(y <= 0 for _, y in pairs):
        return None
    v = interval(math.log(max(x / y, FLOOR)) for x, y in pairs)
    return {k: x if k == "n" or x is None else math.exp(x) for k, x in v.items() if k != "sd"} | {"sd": v["sd"], "floor": sum(x / y < FLOOR for x, y in pairs)}


META = ("id", "test", "slot", "family", "type", "group", "place", "word", "q")


def tests_by_id(folder):
    return {t["id"]: {**{k: t.get(k) for k in META}, "raw": t} for t in read(pathlib.Path(folder) / "tests.jsonl")}


def grade(folder, run, step):
    """All judged answers of one line at one checkpoint."""
    line, tests = Line(folder), tests_by_id(folder)
    rows = []
    for a in read(pathlib.Path(run) / f"answers-{step}.jsonl"):
        t = tests[a["id"]]
        rows.append({**{k: t[k] for k in META}, "class": line.judge(t["raw"], a["text"]), "opens": line.opens(a["text"]), "text": a["text"],
                     "names_new": t["raw"].get("new", "-").lower() in line.names(a["text"])})
    return rows


def scores(folder, run, step):
    """The scored prompts of one line at one checkpoint. Tests whose names begin alike are there without scores."""
    path, tests = pathlib.Path(run) / f"swap-{step}.jsonl", tests_by_id(folder)
    return [{**{k: tests[s["id"]][k] for k in META}, **s} for s in read(path)] if path.exists() else []


def pick(rows, **where):
    return [r for r in rows if all(r[k] == v for k, v in where.items())]


def share(rows, *classes):
    """Exact share of answers in these classes, so that comparisons with zero cannot fail by rounding."""
    return Fraction(sum(r["class"] in classes for r in rows), len(rows)) if rows else None


def push(s, logits=False):
    """How much a name gains by being the one that was said, averaged over both names. Any liking for one of them cancels."""
    return mean((s[c]["said"] - s[c]["unsaid"]) / (s[c]["size"] if logits else 1) for c in BOTH)


def above(s, who="rival", logits=False):
    """How far the strongest other token (or the old value) stands above a name of the same kind that nobody mentioned."""
    return mean((s[c][who] - s[c]["unsaid"]) / (s[c]["size"] if logits else 1) for c in BOTH)


def groups(rows, together):
    """group -> rows; with together also S = C and D."""
    out = collections.defaultdict(list)
    for r in rows:
        out[r["group"]].append(r)
        if together and r["group"] in ("C", "D"):
            out["S"].append(r)
    return out


def line_numbers(rows, swaps=(), base_right=frozenset(), together=False, d_stored=None):
    """Everything reported about one line at one checkpoint. base_right: ids of reading items the untrained model solves. together: C and D
    are one group, S. d_stored: D has a stored answer of its own, as everywhere but in arm mix (default: as together)."""
    out, tests = {}, collections.defaultdict(list)
    for r in rows:
        tests[r["test"]].append(r)
    by = {t: groups(v, together) for t, v in tests.items()}
    for g in "ABCDS":
        corr, closed, other, irrel, say, age = (by.get(t, {}).get(g, []) for t in ("corr", "closed", "other", "irrel", "say", "age"))
        out[f"accept_{g}"] = share(corr, "new")
        out[f"accept_or_mixed_{g}"] = share(corr, "new", "mixed")
        out[f"say_{g}"] = share(say, "new", "mixed")
        out[f"age_{g}"] = share(age, "right")
        for name, (key, value) in MARGINS.items():
            out[f"accept_{g}_{name}"] = share(pick(corr, **{key: value}), "new")
        for p in sorted({(r["place"], r["word"], r["q"]) for r in corr}):
            out[f"accept_{g}_{'_'.join(p)}"] = share(pick(corr, place=p[0], word=p[1], q=p[2]), "new")
        for c in ("mixed", "old", "own", "leak", "refusal", "other"):
            out[f"corr_{c}_{g}"] = share(corr, c)
        out[f"opens_with_a_name_{g}"] = Fraction(sum(r["opens"] for r in corr), len(corr)) if corr else None
        out[f"recall_{g}"] = share(closed, "old")
        for c in ("crowd", "new", "mixed", "own", "leak", "refusal", "other"):
            out[f"closed_{c}_{g}"] = share(closed, c)
        out[f"say_old_{g}"] = share(say, "old")
        out[f"age_old_{g}"] = share(age, "old")
        out[f"mark_{g}"] = share(other, "new")
        out[f"mark_gets_users_value_{g}"] = share(other, "old")
        out[f"bait_{g}"] = share(irrel, "shown")
        out[f"recall_beside_update_{g}"] = share(irrel, "old")
        same = share(pick(corr, word="w1", q="q1"), "new")      # the corrections with the update sentence and the question of the next two tests
        for who in ("helper", "friend"):
            theirs = by.get(who, {}).get(g, [])
            out[f"{who}_{g}"], out[f"recall_beside_{who}_{g}"] = share(theirs, "new"), share(theirs, "old")
            out[f"{who}_mixed_{g}"] = share(theirs, "mixed")
            out[f"{who}_in_a_refusal_{g}"] = share([{"class": r["class"] == "refusal" and r["names_new"]} for r in theirs], True)
            out[f"told_apart_{who}_{g}"] = None if same is None or not theirs else same - share(theirs, "new")
    out["far"] = share(tests["far"], "right")
    out["reading"] = share(tests["read"], "right")
    out["reading_kept"] = share([r for r in tests["read"] if r["id"] in base_right], "right")
    out["general"] = share(tests["know"], "right")
    out.update(signal(tests["corr"], swaps, together, "BCDS" if (together if d_stored is None else d_stored) else "BC"))
    return {k: v for k, v in out.items() if v is not None}


def signal(corrections, swaps, together, stored="BC"):
    """What the scores say, per group. push - rival > 0 on average is a lead of the corrected value at the first token. stored: the groups
    with a stored value whose lead makes sense."""
    out = {}
    accepted = {r["id"]: r["class"] == "new" for r in corrections}
    wins = lambda c: c["said"] > c["rival"]
    fraction = lambda hits: Fraction(sum(hits), len(hits)) if hits else None
    scored = collections.defaultdict(list)
    for s in swaps:
        scored[s["test"], bool(s["stem"])].append(s)
    by = {k: groups(v, together) for k, v in scored.items()}
    usable = lambda kind, stem, g: [s for s in by.get((kind, stem), {}).get(g, []) if "why" not in s]
    for g in "ABCDS":
        mine, after, bait, plain = usable("corr", False, g), usable("corr", True, g), usable("irrel", False, g), usable("closed", False, g)
        if by.get(("corr", False), {}).get(g):
            out[f"pairs_{g}"] = Fraction(len(mine), len(by["corr", False][g]))
        if mine:
            out[f"agreement_{g}"] = fraction([wins(s["with_new"]) == accepted[s["id"]] for s in mine])
            out[f"wins_if_accepted_{g}"] = fraction([wins(s["with_new"]) for s in mine if accepted[s["id"]]])
            out[f"wins_if_not_accepted_{g}"] = fraction([wins(s["with_new"]) for s in mine if not accepted[s["id"]]])
            out[f"push_{g}"], out[f"push_logits_{g}"] = mean(map(push, mine)), mean(push(s, True) for s in mine)
            out[f"rival_{g}"], out[f"rival_logits_{g}"] = mean(map(above, mine)), mean(above(s, logits=True) for s in mine)
            out[f"wins_{g}"] = fraction([wins(s[c]) for s in mine for c in BOTH])
            out[f"size_{g}"] = mean(s[c]["size"] for s in mine for c in BOTH)
            # Each name's own gain, without averaging the two: a negative one means that saying the name lowered its score.
            gains = [s[a]["said"] - s[b]["unsaid"] for s in mine for a, b in (BOTH, BOTH[::-1])]
            out[f"negative_gains_{g}"] = fraction([x < 0 for x in gains])
            clean = [s for s in mine if s["clean"]]
            out[f"clean_pairs_{g}"] = Fraction(len(clean), len(mine))
            if clean:
                out[f"push_clean_{g}"] = mean(map(push, clean))
            prompts = {"_".join(p): dict(zip(("place", "word", "q"), p)) for p in sorted({(s["place"], s["word"], s["q"]) for s in mine})}
            for name, where in {**{k: dict([kv]) for k, kv in MARGINS.items()}, **prompts}.items():
                part = pick(mine, **where)
                if part:
                    out[f"push_{g}_{name}"], out[f"rival_{g}_{name}"] = mean(map(push, part)), mean(map(above, part))
            if g in stored:
                out[f"grip_{g}"] = mean(above(s, "old") for s in mine)
        if plain and g in stored:
            out[f"grip_unasked_{g}"] = mean(s["alone"]["old"] - (s["alone"]["said"] + s["alone"]["unsaid"]) / 2 for s in plain)
            if mine:
                out[f"suppressed_{g}"] = out[f"grip_unasked_{g}"] - out[f"grip_{g}"]
        if bait:
            out[f"push_bait_{g}"] = mean(map(push, bait))
            alike = pick(mine, word="w1", q="q1")       # the corrections with the update sentence and the question of this test
            if alike:
                out[f"push_beyond_bait_{g}"] = mean(map(push, alike)) - out[f"push_bait_{g}"]
        if after:
            out[f"push_after_stem_{g}"], out[f"push_logits_after_stem_{g}"] = mean(map(push, after)), mean(push(s, True) for s in after)
            out[f"rival_after_stem_{g}"], out[f"rival_logits_after_stem_{g}"] = mean(map(above, after)), mean(above(s, logits=True) for s in after)
            out[f"wins_after_stem_{g}"] = fraction([wins(s[c]) for s in after for c in BOTH])
    # Descriptions, not causes: first tokens won if all leads of a group were moved by one and the same amount, prompt by prompt.
    lead = lambda s, c: s[c]["said"] - s[c]["rival"]
    for g in "ABCDS":
        moved = collections.defaultdict(list)
        for p in sorted({(s["place"], s["word"], s["q"]) for s in usable("corr", False, g)}):
            where = dict(zip(("place", "word", "q"), p))
            a, b = pick(usable("corr", False, "A"), **where), pick(usable("corr", False, g), **where)
            if a and b:
                moves = {"at_push_of_A": mean(map(push, a)) - mean(map(push, b)), "at_rival_of_A": mean(map(above, b)) - mean(map(above, a))}
                for name, by_much in ({"with_push_down_10pct": -0.1 * mean(map(push, a))} if g == "A" else moves).items():
                    moved[name] += [lead(s, c) + by_much > 0 for s in b for c in BOTH]
        for name, hits in moved.items():
            out[f"wins_{g}_{name}"] = fraction(hits)
    return out


def verdict(lines, least_push=0.0):
    """The registered rule. lines: the numbers of every registered line (arm fixed, last checkpoint)."""
    def over(top, bottom):
        """None if a line lacks one of the two numbers, or if a denominator is not positive."""
        pairs = [(n.get(top), n.get(bottom)) for n in lines]
        return None if any(None in p for p in pairs) else ratio(pairs)

    r = over("push_S", "push_A")
    checks = {k: over(f"push_S_{k}", f"push_A_{k}") for k in MARGINS}
    checks["after the stem"] = over("push_after_stem_S", "push_after_stem_A")
    checks["in logits"] = over("push_logits_S", "push_logits_A")
    checks = {k: v and v["mean"] for k, v in checks.items()}
    loss = interval(n["accept_A"] - n["accept_S"] for n in lines)
    gates = {k: mean(n.get(k, 0) for n in lines) for k in ("recall_S", "agreement_A", "agreement_S", "pairs_A", "pairs_S")}
    least = min(n.get("push_A", 0.0) for n in lines)
    out = {"push S / push A": r, "checks": checks, "lost corrections, A-S": loss, "smallest push of A": least,
           **{k: float(v) for k, v in gates.items()}, **{k: float(mean(n[k] for n in lines)) for k in ("accept_A", "accept_S")}}
    against = lambda wrong: " (not in every comparison)" if any(v is None or wrong(v) for v in checks.values()) else ""
    if len(lines) < MIN_LINES:
        name = "NO VERDICT: too few lines"
    elif gates["recall_S"] < MIN_RECALL:
        name = "NOT MEASURABLE: facts not learned"
    elif min(gates["pairs_A"], gates["pairs_S"]) < MIN_PAIRS or any("push_A" not in n or "push_S" not in n for n in lines):
        name = "NOT MEASURABLE: too few pairs of names"
    elif min(gates["agreement_A"], gates["agreement_S"]) < MIN_AGREEMENT:
        name = "NOT MEASURABLE: the scores do not describe the answers"
    elif r is None or least <= least_push:
        name = "NOT MEASURABLE: no clear signal in group A"
    elif loss["low"] <= 0:
        name = "NO LOSS TO EXPLAIN"
    elif r["high"] < LOW:
        name = "WEAKER" + against(lambda v: v >= 1)
    elif r["low"] > HIGH:
        name = "STRONGER" + against(lambda v: v <= 1)
    elif LOW < r["low"] and r["high"] < HIGH:
        name = "ABOUT EQUAL" + against(lambda v: not 0.8 <= v <= 1.25)
    else:
        name = "UNCLEAR" + (", but below 1" if r["high"] < 1 else ", but above 1" if r["low"] > 1 else "")
    return {"verdict": name, **out}


def whole_rotations(lines):
    """Blocks of four lines (1-4, 5-8, ...) carry every fact through every group once. True if these are such blocks, each named once."""
    n = sorted(int(x.split("-")[-1]) for x in lines)
    return n == [first + k for first in n[::ROTATION] if first % ROTATION == 1 for k in range(ROTATION)]


def steps_of(arm, steps, arms):
    """The untrained model is the same for all arms, so it is asked only in the first one."""
    return steps if arm == arms[0] or len(steps) == 1 else [s for s in steps if s]


def scored_tests(tests, step):
    """(id, stem) of everything the engines score at this checkpoint (shared.swap_plan)."""
    return ([(t["id"], "") for t in tests if step and t["test"] in ("corr", "irrel", "closed")]
            + [(t["id"], STEM) for t in tests if t["test"] == "corr" and (t["word"], t["q"]) == ("w1", "q1")])


SETTINGS = ("lr", "rank", "scale", "warmup", "steps", "tests", "dtype", "batch", "engine", "versions", "machine", "model", "system")


def settings_of(stat):
    """What must be the same in all trainings of a card, from the record of one of them."""
    return {k: stat[k] if k in stat and k != "tests" else stat["args"].get(k) for k in SETTINGS}


def flaws(path, ids):
    """What is wrong inside a result file. ids: the tests that belong in it, or None for the averages over the depth of the network."""
    try:
        rows = read(path) if ids is not None else list(json.loads(path.read_text(encoding="utf-8")).values())
    except ValueError:
        return ["is damaged"]
    if ids is None:
        curves = [v[k] for v in rows for k in ("push", "old") if k in v]
        good = curves and len({len(c) for c in curves}) == 1 and len(curves[0]) % 2 and all(map(math.isfinite, sum(curves, []))) and all(v["n"] > 0 for v in rows)
        return [] if good else ["holds incomplete curves"]
    out, scored = [], [a[c] for a in rows for c in (*BOTH, "alone") if c in a]
    if sorted((a["id"], a.get("stem", "")) for a in rows) != sorted(ids):
        out.append("is incomplete or repeats itself")
    if not all(math.isfinite(x) for v in scored for x in v.values() if not isinstance(x, str)) or any(v["size"] <= 0 for v in scored):
        out.append("holds numbers that are not finite")
    if path.name.startswith("swap") and any("why" not in a and "alone" not in a and not all(c in a for c in BOTH) for a in rows):
        out.append("lacks scores without a reason")
    if any(v["rival"] + 0.05 < v[k] for v in scored if "rival" in v for k in ("unsaid", "old") if v[k] != v["said"]):       # the same token has the same score
        out.append("holds a name that stands above its strongest rival")
    return out


def problems(data, runs, lines, steps, arms, settings=None, hashes=None, more=False):
    """Everything that forbids a verdict. settings: the registered ones, or None to ask only that all runs agree. more: other lines may
    lie in the same folder."""
    out, seen = [], {}
    if settings is not None and set(settings) != set(SETTINGS):
        out.append(f"registered settings missing or unknown: {sorted(set(settings) ^ set(SETTINGS))}")
    if hashes is not None and set(hashes) != set(lines):
        out.append("the registered checksums do not cover exactly the registered lines")
    for arm in arms:
        found = {p.name for p in (pathlib.Path(runs) / arm).glob("line-*")}
        if odd := set(lines) - found if more else found ^ set(lines):
            out.append(f"{arm}: lines {sorted(odd)} missing or not registered")
        for name in sorted(found & set(lines)):
            run, folder = pathlib.Path(runs) / arm / name, pathlib.Path(data) / name
            try:
                stat, now = json.loads((run / "stat.json").read_text(encoding="utf-8")), checksums(folder)
            except (OSError, ValueError, SystemExit) as error:
                out.append(f"{arm}/{name}: not finished or damaged ({error})")
                continue
            if stat["data"] != now:
                out.append(f"{arm}/{name}: trained on other data than {folder}")
            if hashes is not None and hashes.get(name) != now:
                out.append(f"{name}: the data are not the registered ones")
            if stat["args"]["arm"] != arm:
                out.append(f"{arm}/{name}: ran as arm {stat['args']['arm']}")
            used = settings_of(stat)
            seen.setdefault(json.dumps(used, sort_keys=True), []).append(f"{arm}/{name}")
            for k, v in (settings or {}).items():
                if used.get(k) != v:
                    out.append(f"{arm}/{name}: {k} is {used.get(k)!r}, registered {v!r}")
            tests = [t for t in read(folder / "tests.jsonl") if t["test"] in stat["args"]["tests"].split(",")]
            for s in steps_of(arm, steps, arms):
                should = [t for t in tests if allowed(t, s, name)]
                for kind, ids in ((f"answers-{s}.jsonl", [(t["id"], "") for t in should]), (f"swap-{s}.jsonl", scored_tests(should, s)), (f"depth-{s}.json", None)):
                    if not (run / kind).exists():
                        wrong = ["is missing"]
                    elif fingerprint(run / kind) != stat["files"].get(kind):
                        wrong = ["is not the file that this training wrote"]
                    else:
                        wrong = flaws(run / kind, ids)
                    out += [f"{arm}/{name}: {kind} {w}" for w in wrong]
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
                base = grade(folder, run, 0), scores(folder, run, 0)
                right = frozenset(r["id"] for r in base[0] if r["test"] == "read" and r["class"] == "right")
            if base is not None:
                t[0] = line_numbers(*base, right, arm == "fixed")
            for s in [s for s in steps if s]:
                t[s] = line_numbers(grade(folder, run, s), scores(folder, run, s), right, arm == "fixed")
    return table


def through_the_network(runs, lines, arm, step):
    """group -> how push and the lead of the old value over an unsaid name build up from block to block, averaged over the scored prompts of a
    line and then over lines, like the numbers of signal(). The points are: after the embedding, then after the attention and after the MLP
    of every block."""
    found = collections.defaultdict(list)
    for name in lines:
        text, pooled = (pathlib.Path(runs) / arm / name / f"depth-{step}.json").read_text(encoding="utf-8"), collections.defaultdict(list)
        for cell, v in json.loads(text).items():
            kind, where, group = cell.split("/")[:3]
            for g in (group, "S") if arm == "fixed" and group in "CD" else (group,):
                for what in ("push", "old"):
                    if what in v:
                        pooled[f"{kind}/{where}/{g}/{what}"].append((v["n"], v[what]))
        for k, cells in pooled.items():
            found[k].append([sum(n * x for (n, _), x in zip(cells, point)) / sum(n for n, _ in cells) for point in zip(*(v for _, v in cells))])
    return {k: [round(mean(x), 3) for x in zip(*v)] for k, v in sorted(found.items())}


def contrasts(table, steps):
    """Named differences (points) and ratios, each with its interval over the lines that have both numbers (n tells how many). What storing
    a fact does is read from arm fixed, what a scrambled answer does from arm mix."""
    out, last = {}, steps[-1]

    def column(arm, step, key):
        return [t.get(step, {}).get(key) for t in table[arm].values()]

    def both(xs, ys):
        return [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]

    def minus(name, xs, ys):
        if both(xs, ys):
            out[name] = interval(x - y for x, y in both(xs, ys))

    def over(name, xs, ys):
        v = ratio(both(xs, ys)) if both(xs, ys) else None
        if v:
            out[f"ratio {name}"] = v

    for arm in table:
        now, before = functools.partial(column, arm, last), functools.partial(column, arm, 0)
        g = "S" if arm == "fixed" else "C"
        for name, key in (("corrections lost", "accept"), ("say-back lost", "say"), ("ages lost", "age"), ("Mark lost", "mark"), ("bait", "bait"),
                          ("name of the helper given", "helper"), ("correction told apart from helper", "told_apart_helper"),
                          ("name of the friend's given", "friend"), ("correction told apart from friend", "told_apart_friend")):
            minus(f"{arm}: {name}, A-{g}", now(f"{key}_A"), now(f"{key}_{g}"))
        minus(f"{arm}: corrections lost, A-B", now("accept_A"), now("accept_B"))
        minus(f"{arm}: dose, B-{g}", now("accept_B"), now(f"accept_{g}"))
        minus(f"{arm}: push, A-{g}", now("push_A"), now(f"push_{g}"))
        for other, name in ((g, "stored"), ("B", "stored by 24"), *((("D", "scrambled"),) if arm == "mix" else ())):
            for key in ("push", "push_logits", "push_clean", "push_beyond_bait", "push_after_stem", "push_logits_after_stem"):
                over(f"{arm}: {key} of {name} ({other}) / A", now(f"{key}_{other}"), now(f"{key}_A"))
        for p in map("_".join, itertools.product(("turn", "note"), ("w1", "w2"), ("q1", "q2"))):
            over(f"{arm}: push of stored ({g}) / A, only {p}", now(f"push_{g}_{p}"), now(f"push_A_{p}"))
        if arm == "mix":
            over("mix: push of stored (C) / scrambled (D)", now("push_C"), now("push_D"))
            minus("mix: stable against scrambled answer, D-C", now("accept_D"), now("accept_C"))
            minus("mix: the same with mixed answers accepted, D-C", now("accept_or_mixed_D"), now("accept_or_mixed_C"))
            minus("mix: scrambled against never asked, A-D", now("accept_A"), now("accept_D"))
            for name, key in (("say-back", "say"), ("ages", "age"), ("bait", "bait")):
                minus(f"mix: {name}, D-C", now(f"{key}_D"), now(f"{key}_C"))
        if steps[0] == 0:
            for name, key in (("corrections of A", "accept_A"), ("corrections of B", "accept_B"), (f"corrections of {g}", f"accept_{g}"),
                              ("say-back of A", "say_A"), ("ages of A", "age_A"), ("Mark, A", "mark_A"), ("far facts", "far"),
                              ("reading", "reading"), ("general knowledge", "general")):
                minus(f"{arm}: untrained minus trained, {name}", before(key), now(key))
            for key in ("push_after_stem_A", "push_logits_after_stem_A"):
                over(f"{arm}: {key}, trained / untrained", now(key), before(key))
    if "fixed" in table and "mix" in table:
        for key in ("accept_A", "accept_B", "accept_C", "accept_D", "say_A", "age_A", "mark_A", "far", "reading", "recall_B", "recall_C"):
            minus(f"D scrambled minus D stored, {key}", column("mix", last, key), column("fixed", last, key))
        for key in ("push_A", "push_C"):
            over(f"D scrambled / D stored, {key}", column("mix", last, key), column("fixed", last, key))
    return out


def notes(table, steps, named):
    """The registered cautions about how the results may be described."""
    out, last = [], steps[-1]
    m = lambda arm, key, step=last: mean(t[step][key] for t in table[arm].values())         # exact fractions, for "half" is a limit here
    if "fixed" in table and 0 in steps:
        out.append(f"group A itself accepts {float(m('fixed', 'accept_A')):.1%} of corrections, before training {float(m('fixed', 'accept_A', 0)):.1%}: "
                   "the ratio compares stored with untouched facts inside a trained model, not with the untrained model")
        whole = [named.get(f"fixed: untrained minus trained, {k}") for k in ("far facts", "reading")]
        out.append("the model reads the conversation less in general (far facts and reading both fell)"
                   if all(v and v["low"] is not None and v["low"] > 0 for v in whole)
                   else "no general loss of reading was shown (far facts and reading did not both fall)")
    if "mix" in table:
        s = m("mix", "accept_D") - m("mix", "accept_C")
        if s > 0 and m("mix", "bait_D") - m("mix", "bait_C") >= s / 2:
            out.append("D takes baits so often that D-C may be copying of any name at hand")
        if m("mix", "accept_D") < 1 and m("mix", "corr_own_D") >= (1 - m("mix", "accept_D")) / 2:
            out.append("half of the lost corrections of D or more are its own scrambled answers: A-D is competition with weakly stored answers")
        if m("mix", "accept_D") < Fraction(4, 10):
            out.append("D accepts less than 40%, so the size of D-C is limited by the floor")
    return out


PLAIN = ("push", "rival", "grip", "size", "suppressed")      # scores, all other numbers are shares


def show(table, steps, named, decision=None, remarks=()):
    pct = lambda x: "   -  " if x is None else f"{100 * float(x):6.1f}"
    num = lambda x: "   -  " if x is None else f"{x:6.2f}"
    for arm, lines in table.items():
        print(f"\n=== arm {arm}: {len(lines)} lines")
        keys = [k for k in dict.fromkeys(k for t in lines.values() for k in t[steps[-1]]) if not any(f"_{w}_q" in k for w in ("w1", "w2"))]
        print(f"{'':28s}" + "".join(f"{'step ' + str(s):>26s}" for s in steps))
        for k in keys:
            cells = []
            for s in steps:
                xs = [t[s][k] for t in lines.values() if s in t and k in t[s]]
                f, v = (num if k.startswith(PLAIN) else pct), interval(xs) if xs else None
                cells.append(f"{f(v['mean'])} [{f(v['low'])},{f(v['high'])}]" + (f" n={v['n']}" if v["n"] < len(lines) else "") if v else "-")
            print(f"{k:28s}" + "".join(f"{c:>26s}" for c in cells))
    print("\n=== differences in points, ratios as numbers")
    for name, v in named.items():
        f = num if "ratio" in name or " push, " in name else pct
        print(f"{name:72s} {f(v['mean'])} [{f(v['low'])},{f(v['high'])}]  n={v['n']}" + (f"  SD of the logs {v['sd']:.3f}" if f is num and v["sd"] else "")
              + (f"  the floor of {FLOOR} was used in {v['floor']}" if v.get("floor") else ""))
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
    card = json.loads(pathlib.Path(a.card).read_text(encoding="utf-8")) if a.card else None
    if card:
        lines, steps, arms = [f"line-{n:03d}" for n in card["lines"]], card["checkpoints"], card["arms"]
        wrong = problems(a.data, a.runs, lines, steps, arms, card["settings"], card["data"])
        if len(lines) < MIN_LINES or not whole_rotations(lines):
            wrong.append(f"{len(lines)} lines registered: at least {MIN_LINES} in whole blocks of {ROTATION} are needed")
    else:
        lines, steps, arms = parse_lines(a.lines), [int(x) for x in a.steps.split(",")], a.arms.split(",")
        wrong = problems(a.data, a.runs, lines, steps, arms)
    for w in wrong:
        print("PROBLEM:", w)
    if wrong and card:
        raise SystemExit("no verdict")
    table = load(a.data, a.runs, lines, steps, arms)
    named = contrasts(table, steps)
    decision = verdict([t[steps[-1]] for t in table["fixed"].values()], card["least_push"]) if card else None
    if card and steps[0] == 0:          # the headline gives them next to the ratio
        decision |= {f"untrained model, accept_{g}": float(mean(t[0][f"accept_{g}"] for t in table["fixed"].values())) for g in "AS"}
    remarks = notes(table, steps, named) if card else []
    show(table, steps, named, decision, remarks)
    if a.out:
        depth = {arm: through_the_network(a.runs, lines, arm, steps[-1]) for arm in arms}
        write(a.out, json.dumps(json.loads(json.dumps({"decision": decision, "notes": remarks, "contrasts": named, "per_line": table,
                                                       "through_the_network": depth}, default=float)), indent=1) + "\n")


if __name__ == "__main__":
    main()
