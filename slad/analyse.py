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

from . import world
from .judge import Line
from .shared import MAX_NEW, STEM, WHY, Chat, allowed, checksums, fingerprint, plan_id, rate, read, swap_plan, training_file, write

# The decision rule of card E01.
MIN_LINES, ROTATION = 10, 4         # at least ten lines, and whole rotations of the facts over the groups
MIN_RECALL = Fraction(95, 100)      # closed-book recall of S
MIN_PAIRS = Fraction(80, 100)       # pairs of names that can be told apart by their first tokens, in A and in S
MIN_OPENING = Fraction(90, 100)     # answers to corrections that begin with a name, in A and in S
MIN_AGREEMENT = Fraction(90, 100)   # how often the winner of the first token tells whether the correction is accepted, in A and in S
MIN_ACCEPTED = Fraction(50, 100)    # corrections that group A accepts
LOW, HIGH = 0.90, 1.10              # three zones that do not overlap: weaker, about equal, stronger
FLOOR = 0.01                        # the least ratio
EPS = 1e-9                          # numbers closer than this are equal, so that no rounding decides: 0.945 / 1.050 is 0.9
MARGINS = {"turn": ("place", "turn"), "note": ("place", "note"), "w1": ("word", "w1"), "w2": ("word", "w2"),
           "q1": ("q", "q1"), "q2": ("q", "q2")}
MEASURES = {"after the stem": "push_after_stem", "in logits": "push_logits", "clean pairs": "push_clean"}
BOTH = ("with_new", "with_other")
SCORES = ("said", "unsaid", "old", "rival")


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
    return {k: x if k == "n" or x is None else math.exp(x) for k, x in v.items() if k != "sd"} | {"sd": v["sd"], "floor": sum(x / y < FLOOR - EPS for x, y in pairs)}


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
    """The scored prompts of one line at one checkpoint. Tests whose names begin alike are there without scores. Scores were stored with three
    decimals and are whole thousandths here, so that sums and ties are exact."""
    path, tests = pathlib.Path(run) / f"swap-{step}.jsonl", tests_by_id(folder)
    whole = lambda v: {k: round(1000 * x) if k in SCORES else x for k, x in v.items()} if isinstance(v, dict) else v
    return [{**{k: tests[s["id"]][k] for k in META}, **{k: whole(v) for k, v in s.items()}} for s in read(path)] if path.exists() else []


def pick(rows, **where):
    return [r for r in rows if all(r[k] == v for k, v in where.items())]


def share(rows, *classes):
    """Exact share of answers in these classes, so that comparisons with zero cannot fail by rounding."""
    return Fraction(sum(r["class"] in classes for r in rows), len(rows)) if rows else None


def above(pairs, who="rival", logits=False):
    """How far the strongest other token (or the old value) stands above the name that was not said, averaged over both prompts of these pairs.
    Exact, except in logits, where every score is divided by the size of its state."""
    if logits:
        return math.fsum((s[c][who] - s[c]["unsaid"]) / s[c]["size"] for s in pairs for c in BOTH) / (2000 * len(pairs))
    return Fraction(sum(s[c][who] - s[c]["unsaid"] for s in pairs for c in BOTH), 2000 * len(pairs))


def push(pairs, logits=False):
    """How much a name gains by being the one that was said instead of the other. A constant liking for one of the two cancels."""
    return above(pairs, "said", logits)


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
    out, scored = {}, collections.defaultdict(list)
    classes = {r["id"]: r["class"] for r in corrections}
    wins = lambda c: c["said"] > c["rival"]
    fraction = lambda hits: Fraction(sum(hits), len(hits)) if hits else None
    for s in swaps:
        scored[s["test"], bool(s["stem"])].append(s)
    by = {k: groups(v, together) for k, v in scored.items()}
    usable = lambda kind, stem, g: [s for s in by.get((kind, stem), {}).get(g, []) if "why" not in s]
    eight = lambda pairs: {"_".join(p): dict(zip(("place", "word", "q"), p)) for p in sorted({(s["place"], s["word"], s["q"]) for s in pairs})}
    for g in "ABCDS":
        mine, after, bait, plain = usable("corr", False, g), usable("corr", True, g), usable("irrel", False, g), usable("closed", False, g)
        if by.get(("corr", False), {}).get(g):
            out[f"pairs_{g}"] = Fraction(len(mine), len(by["corr", False][g]))
        if mine:
            answers = [(wins(s["with_new"]), classes[s["id"]]) for s in mine]
            # An answer with the new name and another one speaks neither for nor against the first token. "strict" counts it as not accepted.
            out[f"agreement_{g}"] = fraction([c == "mixed" or win == (c == "new") for win, c in answers])
            out[f"agreement_strict_{g}"] = fraction([win == (c == "new") for win, c in answers])
            out[f"wins_if_accepted_{g}"] = fraction([win for win, c in answers if c == "new"])
            out[f"wins_if_not_accepted_{g}"] = fraction([win for win, c in answers if c != "new"])
            clean = [s for s in mine if s["clean"]]
            out[f"clean_pairs_{g}"] = Fraction(len(clean), len(mine))
            for name, part in (("push", mine), ("push_clean", clean), ("push_if_accepted", [s for s in mine if classes[s["id"]] == "new"]),
                               ("push_if_not_accepted", [s for s in mine if classes[s["id"]] != "new"])):
                if part:
                    out[f"{name}_{g}"] = push(part)
            out[f"push_logits_{g}"], out[f"rival_{g}"], out[f"rival_logits_{g}"] = push(mine, True), above(mine), above(mine, logits=True)
            out[f"wins_{g}"] = fraction([wins(s[c]) for s in mine for c in BOTH])
            out[f"size_{g}"] = mean(s[c]["size"] for s in mine for c in BOTH)
            # Push is the mean of two gains, that of the new name and that of the neutral one: score when said minus score when the other was.
            own = {who: [s[a]["said"] - s[b]["unsaid"] for s in mine] for who, a, b in (("new", *BOTH), ("neutral", *BOTH[::-1]))}
            out.update({f"gain_{who}_{g}": Fraction(sum(xs), 1000 * len(xs)) for who, xs in own.items()})
            out[f"negative_gains_{g}"] = fraction([x < 0 for xs in own.values() for x in xs])
            for name, where in {**{k: dict([kv]) for k, kv in MARGINS.items()}, **eight(mine)}.items():
                part = pick(mine, **where)
                if part:
                    out[f"push_{g}_{name}"], out[f"rival_{g}_{name}"] = push(part), above(part)
            if g in stored:
                out[f"grip_{g}"] = above(mine, "old")
        if plain and g in stored:
            out[f"grip_unasked_{g}"] = Fraction(sum(2 * s["alone"]["old"] - s["alone"]["said"] - s["alone"]["unsaid"] for s in plain), 2000 * len(plain))
            if mine:
                out[f"suppressed_{g}"] = out[f"grip_unasked_{g}"] - out[f"grip_{g}"]
        if bait:
            out[f"push_bait_{g}"] = push(bait)
            alike = pick(mine, word="w1", q="q1")       # the corrections with the update sentence and the question of this test
            if alike:
                out[f"push_beyond_bait_{g}"] = push(alike) - out[f"push_bait_{g}"]
        if after:
            out[f"push_after_stem_{g}"], out[f"push_logits_after_stem_{g}"] = push(after), push(after, True)
            out[f"rival_after_stem_{g}"], out[f"rival_logits_after_stem_{g}"] = above(after), above(after, logits=True)
            out[f"wins_after_stem_{g}"] = fraction([wins(s[c]) for s in after for c in BOTH])
    # Descriptions, not causes: first tokens won if all leads of a group were moved by one and the same amount, prompt by prompt.
    for g in "ABCDS":
        moved = collections.defaultdict(list)
        for where in eight(usable("corr", False, g)).values():
            a, b = pick(usable("corr", False, "A"), **where), pick(usable("corr", False, g), **where)
            if a and b:
                moves = {"with_push_down_10pct": -push(a) / 10} if g == "A" else {"at_push_of_A": push(a) - push(b), "at_rival_of_A": above(b) - above(a)}
                for name, by_much in moves.items():
                    least = math.floor(-1000 * by_much)         # leads are whole thousandths: lead + by_much > 0 means lead > least, exactly
                    moved[name] += [s[c]["said"] - s[c]["rival"] > least for s in b for c in BOTH]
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
    halves = {k: over(f"push_S_{k}", f"push_A_{k}") for k in MARGINS}
    others = {k: over(f"{v}_S", f"{v}_A") for k, v in MEASURES.items()}
    halves, others = ({k: v and v["mean"] for k, v in x.items()} for x in (halves, others))
    loss = interval(n["accept_A"] - n["accept_S"] for n in lines)
    levels = {}
    for k in ("recall_S", "pairs_A", "pairs_S", "opens_with_a_name_A", "opens_with_a_name_S", "agreement_A", "agreement_S", "accept_A", "accept_S"):
        there = [n[k] for n in lines if k in n]             # a line without the number is not a line with a zero
        levels[k] = mean(there) if there else None
    pushes, without = [n["push_A"] for n in lines if "push_A" in n], sum("push_A" not in n or "push_S" not in n for n in lines)
    out = {"push S / push A": r, "checks": {**halves, **others}, "lost corrections, A-S": loss, "smallest push of A": float(min(pushes)) if pushes else None,
           "lines without a usable pair": without, **{k: v if v is None else float(v) for k, v in levels.items()}}
    both = lambda k: min(levels[f"{k}_A"], levels[f"{k}_S"])
    below, inside, beyond = (lambda v: v < LOW - EPS), (lambda v: LOW + EPS < v < HIGH - EPS), (lambda v: v > HIGH + EPS)

    def named(zone, same, possible):
        """The three other measures of the signal must lie in the same zone. Half of the prompts say less, so there only the other side counts."""
        fits = [v is not None and same(v) for v in others.values()] + [v is not None and possible(v) for v in halves.values()]
        return zone + (" (not in every comparison)" if not all(fits) else "")
    if len(lines) < MIN_LINES:
        name = "NO VERDICT: too few lines"
    elif levels["recall_S"] < MIN_RECALL:
        name = "NOT MEASURABLE: facts not learned"
    elif without or both("pairs") < MIN_PAIRS:
        name = "NOT MEASURABLE: too few pairs of names"
    elif both("opens_with_a_name") < MIN_OPENING:
        name = "NOT MEASURABLE: the answers do not begin with a name"
    elif both("agreement") < MIN_AGREEMENT:
        name = "NOT MEASURABLE: the scores do not describe the answers"
    elif r is None or min(pushes) <= least_push + EPS:
        name = "NOT MEASURABLE: no clear signal in group A"
    elif levels["accept_A"] < MIN_ACCEPTED:
        name = "NOT MEASURABLE: group A accepts too few corrections"
    elif loss["low"] <= EPS:
        name = "NO LOSS TO EXPLAIN"
    elif below(r["high"]):
        name = named("WEAKER", below, lambda v: v < 1 - EPS)
    elif beyond(r["low"]):
        name = named("STRONGER", beyond, lambda v: v > 1 + EPS)
    elif inside(r["low"]) and inside(r["high"]):
        name = named("ABOUT EQUAL", inside, lambda v: 0.8 - EPS <= v <= 1.25 + EPS)
    else:
        name = "UNCLEAR" + (", but below 1" if r["high"] < 1 - EPS else ", but above 1" if r["low"] > 1 + EPS else "")
    return {"verdict": name, **out}


def one_by_one(lines):
    """lines: line -> its numbers. push S / push A of every line as it is, the lines in which it is below the floor, and the line that lies farthest from the
    others: its ratio divided by the geometric mean of the other ratios. A description that changes no verdict."""
    ratios = {n: float(x["push_S"]) / float(x["push_A"]) for n, x in lines.items() if "push_S" in x and x.get("push_A", 0) > 0}
    logs = {n: math.log(max(x, FLOOR)) for n, x in ratios.items()}
    apart = {n: v - statistics.mean(w for m, w in logs.items() if m != n) for n, v in logs.items()} if len(logs) > 1 else {}
    far = next((n for n, x in apart.items() if abs(x) >= max(map(abs, apart.values())) - EPS), None)       # the first of equals
    return {"push S / push A, line by line": ratios, "lines below the floor": [n for n, x in ratios.items() if x < FLOOR - EPS],
            "most distant line": far and {"line": far, "times the others": math.exp(apart[far])}}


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


SETTINGS = ("lr", "rank", "scale", "warmup", "steps", "tests", "dtype", "batch", "engine", "code", "versions", "machine", "model", "system", "stop_tokens", "loras")


def settings_of(stat):
    """What must be the same in all trainings of a card, from the record of one of them."""
    return {k: stat[k] if k in stat and k != "tests" else stat["args"].get(k) for k in SETTINGS}


RATES, ROUND = (1, 2, 25, 50, 51, 324, 648), 27          # updates whose rate is kept; updates between two rows of the loss


def number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def record_flaws(stat, name, arm, marks, folder):
    """What shows that a record is not that of this line and arm, trained to the end with the settings it names. marks: its checkpoints."""
    a, last = stat["args"], max(marks)
    if a["arm"] != arm:
        return [f"ran as arm {a['arm']}"]
    kept = {str(k): rate(k - 1, a["steps"], a["lr"], a["warmup"]) for k in RATES if k <= last}
    return [text for text, fine in (
        (f"calls itself {stat['line']}", stat["line"] == name),
        (f"has the checkpoints {a['checkpoints']}", a["checkpoints"] == ",".join(map(str, marks)) and list(stat["tests"]) == [str(s) for s in marks]),
        ("used another number of examples", stat["examples"] == (folder / training_file(arm)).read_bytes().count(b"\n")),
        ("did not train in seven projections of every block", stat["loras"] > 0 and stat["loras"] % 7 == 0),
        ("did not write down the loss of all rounds", [r["step"] for r in stat["loss"]] == list(range(ROUND, last + 1, ROUND))),
        ("did not follow its learning rate", set(stat["rates"]) == set(kept) and all(math.isclose(stat["rates"][k], v, rel_tol=1e-6) for k, v in kept.items())))
        if not fine]


def answer_flaws(rows, ids):
    """ids: the tests that belong in the file."""
    out = [] if sorted((a["id"], "") for a in rows) == sorted(ids) else ["is incomplete or repeats itself"]
    if not all(isinstance(a["text"], str) and number(a["tokens"]) and 0 <= a["tokens"] <= MAX_NEW and all(number(v) for k, v in a.items() if k.startswith("lp_")) for a in rows):
        out.append("holds an answer without text or with impossible numbers")
    return out


def score_flaws(rows, ids):
    """ids: pairs of test and stem that belong in the file. Every prompt has all its scores or one of the known reasons, the same for all prompts of a fact."""
    out = [] if sorted((a["id"], a["stem"]) for a in rows) == sorted(ids) else ["is incomplete or repeats itself"]
    contexts = lambda a: ("alone",) if a["id"].startswith("closed/") else BOTH
    if any(set(a) != ({"id", "stem", "why"} if "why" in a else {"id", "stem", "other", "clean", *contexts(a)}) or a.get("why", WHY[0]) not in WHY for a in rows):
        return [*out, "lacks scores without a known reason"]
    scored = [a[c] for a in rows if "why" not in a for c in contexts(a)]
    if any(set(v) != {*SCORES, "size", "rival_is"} or not all(number(v[k]) for k in (*SCORES, "size")) or v["size"] <= 0 for v in scored):
        return [*out, "holds scores that are not finite numbers"]
    if any(v["rival"] + 0.05 < v[k] for v in scored for k in ("unsaid", "old") if v[k] != v["said"]):       # the same token has the same score
        out.append("holds a name that stands above its strongest rival")
    choice = collections.defaultdict(set)
    for a in rows:
        kind, slot = a["id"].split("/")[:2]
        choice[kind, slot, a["stem"]].add((a.get("why"), a.get("other"), a.get("clean")))
    if any(len(v) > 1 for v in choice.values()):
        out.append("treats the prompts of one fact differently")
    return out


def curve_flaws(cells, rows, group, points):
    """rows: those of the score file, group: test -> group, points: of the network."""
    want = collections.Counter("/".join([a["id"].split("/")[0], "stem" if a["stem"] else "start", group[a["id"]], *a["id"].split("/")[2:]]) for a in rows if "why" not in a)
    good = {c: v["n"] for c, v in cells.items()} == want and all(
        set(v) == {"n", "old", *(["push"] if not c.startswith("closed/") else [])} and all(len(x) == points and all(map(number, x)) for k, x in v.items() if k != "n")
        for c, v in cells.items())
    return [] if good else ["holds incomplete curves"]


def result_flaws(run, stat, step, tests):
    """What is wrong with the three result files of a checkpoint. tests: those that were asked there."""
    out, found = [], {}
    for kind in ("answers", "swap", "depth"):
        name = f"{kind}-{step}.{'json' if kind == 'depth' else 'jsonl'}"
        if not (run / name).exists():
            wrong = ["is missing"]
        elif fingerprint(run / name) != stat["files"].get(name):
            wrong = ["is not the file that this training wrote"]
        else:
            try:
                rows = json.loads((run / name).read_text(encoding="utf-8")) if kind == "depth" else read(run / name)
                wrong = (answer_flaws(rows, [(t["id"], "") for t in tests]) if kind == "answers" else score_flaws(rows, scored_tests(tests, step)) if kind == "swap" else
                         curve_flaws(rows, found["swap"], {t["id"]: t.get("group") for t in tests}, 2 * stat["loras"] // 7 + 1) if "swap" in found else [])
                if not wrong:
                    found[kind] = rows
            except (ValueError, KeyError, TypeError, AttributeError):
                wrong = ["is damaged"]
        out += [f"{name} {w}" for w in wrong]
    if not out:
        counts = {"answers": len(found["answers"]), "swaps": sum("why" not in a for a in found["swap"])}
        if any(stat["tests"][str(step)][k] != v for k, v in counts.items()):
            out.append(f"the record counts other answers or scores at step {step}")
    return out


def training_flaws(run, folder, arm, marks):
    """The record of a training (None if there is none) and everything that is wrong with it: with the record itself, its data and its result files."""
    try:
        stat, now = json.loads((run / "stat.json").read_text(encoding="utf-8")), checksums(folder)
    except (OSError, ValueError, SystemExit) as error:
        return None, [f"not finished or damaged ({error})"]
    try:
        out = [] if stat["data"] == now else [f"trained on other data than {folder}"]
        out += record_flaws(stat, folder.name, arm, marks, folder)
        tests = [t for t in read(folder / "tests.jsonl") if t["test"] in stat["args"]["tests"].split(",")]
        for s in marks:
            if str(s) in stat["tests"]:
                out += result_flaws(run, stat, s, [t for t in tests if allowed(t, s, folder.name)])
    except (KeyError, TypeError, AttributeError, IndexError) as error:
        return None, [f"not finished or damaged (the record lacks {error})"]
    return stat, out


def plans(tok, work, names, arms, steps):
    """arm -> line -> checkpoint -> checksum of the plan of scoring, from the tokenizer, the tests, the facts and the neutral names."""
    chat, out = Chat(tok, world.SYSTEM), {arm: {} for arm in arms}
    for n in names:
        tests = read(pathlib.Path(work) / n / "tests.jsonl")
        for arm in arms:
            out[arm][n] = {str(s): plan_id(swap_plan(chat, [t for t in tests if allowed(t, s, n)], pathlib.Path(work) / n, s > 0, arm)) for s in steps_of(arm, steps, arms)}
    return out


def plan_flaws(run, plan, marks):
    """plan: checkpoint -> checksum of what is to be scored there, registered before the first training. Reads which names were taken, not the scores."""
    return [f"swap-{s}.jsonl does not follow the registered plan of scoring" for s in marks if plan_id(read(run / f"swap-{s}.jsonl")) != (plan or {}).get(str(s))]


def problems(data, runs, lines, steps, arms, settings=None, hashes=None, more=False, plans=None):
    """Everything that forbids a verdict. settings: the registered ones, or None to ask only that all runs agree. more: other lines may
    lie in the same folder. plans: arm -> line -> checkpoint -> checksum of the plan of scoring."""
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
            run, marks = pathlib.Path(runs) / arm / name, steps_of(arm, steps, arms)
            stat, wrong = training_flaws(run, pathlib.Path(data) / name, arm, marks)
            if plans is not None and not wrong:
                wrong = plan_flaws(run, plans.get(arm, {}).get(name), marks)
            out += [f"{arm}/{name}: {w}" for w in wrong]
            if stat is None:
                continue
            if hashes is not None and hashes.get(name) != stat["data"]:
                out.append(f"{name}: the data are not the registered ones")
            used = settings_of(stat)
            seen.setdefault(json.dumps(used, sort_keys=True), []).append(f"{arm}/{name}")
            for k, v in (settings or {}).items():
                if used.get(k) != v:
                    out.append(f"{arm}/{name}: {k} is {used.get(k)!r}, registered {v!r}")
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
            found[k].append([sum(n * x for (n, _), x in zip(cells, point)) / sum(n for n, _ in cells) for point in zip(*(v for _, v in cells), strict=True)])
    return {k: [mean(x) for x in zip(*v, strict=True)] for k, v in sorted(found.items())}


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
                          ("name of the friend's given", "friend"), ("correction told apart from friend", "told_apart_friend"),
                          ("answers that begin with a name", "opens_with_a_name")):
            minus(f"{arm}: {name}, A-{g}", now(f"{key}_A"), now(f"{key}_{g}"))
        minus(f"{arm}: corrections lost, A-B", now("accept_A"), now("accept_B"))
        minus(f"{arm}: dose, B-{g}", now("accept_B"), now(f"accept_{g}"))
        minus(f"{arm}: push, A-{g}", now("push_A"), now(f"push_{g}"))
        for other, name in ((g, "stored"), ("B", "stored by 24"), *((("D", "scrambled"),) if arm == "mix" else ())):
            for key in ("push", "push_logits", "push_clean", "push_beyond_bait", "push_after_stem", "push_logits_after_stem", "gain_new", "size"):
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


def notes(table, steps, named, decision):
    """The registered cautions about how the results may be described."""
    out, last = [], steps[-1]
    if far := decision["most distant line"]:
        out.append(f"the most distant ratio push S / push A is that of {far['line']}, {decision['push S / push A, line by line'][far['line']]:.3f}, "
                   f"{far['times the others']:.3f} times the mean of the others")
    if gone := decision["lines below the floor"]:
        out.append(f"push S / push A is below {FLOOR} in {', '.join(gone)}: the single ratios are to be given instead of their mean")
    m = lambda arm, key, step=last: mean(t[step][key] for t in table[arm].values())         # exact fractions, for "half" is a limit here
    if "fixed" in table and 0 in steps:
        out.append(f"group A itself accepts {float(m('fixed', 'accept_A')):.1%} of corrections, before training {float(m('fixed', 'accept_A', 0)):.1%}: "
                   "the ratio compares stored with untouched facts inside a trained model, not with the untrained model")
        whole = [named.get(f"fixed: untrained minus trained, {k}") for k in ("far facts", "reading")]
        out.append("the model reads the conversation less in general (far facts and reading both fell)"
                   if all(v and v["low"] is not None and v["low"] > 0 for v in whole)
                   else "no general loss of reading was shown (the intervals do not establish a fall in both far facts and reading)")
    if "mix" in table:
        s = m("mix", "accept_D") - m("mix", "accept_C")
        if s > 0 and m("mix", "bait_D") - m("mix", "bait_C") >= s / 2:
            out.append("D takes baits so often that D-C may be copying of any name at hand")
        if m("mix", "accept_D") < 1 and m("mix", "corr_own_D") >= (1 - m("mix", "accept_D")) / 2:
            out.append("half of the lost corrections of D or more are its own scrambled answers: A-D is competition with weakly stored answers")
        if m("mix", "accept_D") < Fraction(4, 10):
            out.append("D accepts less than 40%, so the size of D-C is limited by the floor")
    return out


PLAIN = ("push", "rival", "grip", "size", "suppressed", "gain")      # scores, all other numbers are shares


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
        logs = name.startswith("ratio ")
        f = num if logs or " push, " in name else pct
        print(f"{name:72s} {f(v['mean'])} [{f(v['low'])},{f(v['high'])}]  n={v['n']}" + (f"  SD of the logs {v['sd']:.3f}" if logs and v["sd"] is not None else "")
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
        wrong = problems(a.data, a.runs, lines, steps, arms, card["settings"], card["data"], plans=card["plan"] or {})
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
    if card:                            # the headline gives them next to the ratio
        decision |= one_by_one({n: t[steps[-1]] for n, t in table["fixed"].items()})
        decision |= {f"untrained model, accept_{g}": float(mean(t[0][f"accept_{g}"] for t in table["fixed"].values())) for g in "AS" if steps[0] == 0}
        decision |= {k: named.get(k) for k in ("ratio mix: push of scrambled (D) / A", "ratio mix: push of stored (C) / scrambled (D)")}
    remarks = notes(table, steps, named, decision) if card else []
    show(table, steps, named, decision, remarks)
    if a.out:
        depth = {arm: through_the_network(a.runs, lines, arm, steps[-1]) for arm in arms}
        write(a.out, json.dumps(json.loads(json.dumps({"decision": decision, "notes": remarks, "contrasts": named, "per_line": table,
                                                       "through_the_network": depth}, default=float)), indent=1) + "\n")


if __name__ == "__main__":
    main()
