"""Turn raw answers into the numbers and the verdict of a card. Pure Python, no model.

    python -m slad.analyse --data work --runs RUNS_DIR --lines 1-12 [--steps 0,162,648] [--out summary.json] [--no-verdict]

RUNS_DIR holds one folder per arm (mix, fixed) with one folder per line (line-001, ...). The line is the unit: every number is
computed inside a line first and then averaged over lines with a 95% t-interval. A verdict is given only if exactly the
registered lines are there, complete, with equal settings and with the data they were built from (`problems`).
"""
import argparse
import collections
import json
import math
import pathlib
import statistics
from fractions import Fraction

from .judge import Line
from .shared import allowed

T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201,
       12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086, 21: 2.080,
       22: 2.074, 23: 2.069, 24: 2.064, 29: 2.045, 31: 2.040, 35: 2.030, 47: 2.012}

# The decision rule of card E01.
MIN_RECALL = Fraction(95, 100)      # closed-book recall of group C
MIN_REFERENCE = Fraction(40, 100)   # acceptance in group D, needed only to call a difference small
SMALL = 0.10
HALVES = {"turn": ("place", "turn"), "note": ("place", "note"), "w1": ("word", "w1"), "w2": ("word", "w2"),
          "q1": ("q", "q1"), "q2": ("q", "q2")}


def read(path):
    return [json.loads(x) for x in pathlib.Path(path).read_text(encoding="utf-8").splitlines()]


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def interval(xs):
    xs = [float(x) for x in xs]
    m = statistics.mean(xs)
    if len(xs) < 2:
        return {"mean": m, "low": None, "high": None, "sd": None, "n": len(xs)}
    sd = statistics.stdev(xs)
    h = T95[len(xs) - 1] * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def grade(folder, run, step):
    """All judged answers of one line at one checkpoint."""
    line = Line(folder)
    tests = {t["id"]: t for t in read(pathlib.Path(folder) / "tests.jsonl")}
    rows = []
    for a in read(pathlib.Path(run) / f"answers-{step}.jsonl"):
        t = tests[a["id"]]
        row = {k: t.get(k) for k in ("id", "test", "slot", "family", "type", "group", "place", "word", "q")}
        row.update({"class": line.judge(t, a["text"]), "text": a["text"]})
        row.update({k: a.get(k) for k in ("lp_new", "lp_old", "lp_neutral")})
        rows.append(row)
    return rows


def pick(rows, **where):
    return [r for r in rows if all(r[k] == v for k, v in where.items())]


def share(rows, cls):
    """Exact share of answers in a class, so that comparisons with zero cannot fail by rounding."""
    return Fraction(sum(r["class"] == cls for r in rows), len(rows)) if rows else None


def line_numbers(rows, base_right=frozenset()):
    """Everything reported about one line at one checkpoint. base_right: ids of reading items the untrained model solves."""
    out = {}
    index = collections.defaultdict(list)
    for r in rows:
        index[r["test"], r["group"]].append(r)
    closed_lp = {(r["slot"], r["q"]): r for g in "ABCD" for r in index["closed", g]}
    for g in "ABCD":
        corr, closed, other, irrel = (index[t, g] for t in ("corr", "closed", "other", "irrel"))
        out[f"accept_{g}"] = share(corr, "new")
        for name, (key, value) in HALVES.items():
            out[f"accept_{g}_{name}"] = share(pick(corr, **{key: value}), "new")
        for p in sorted({(r["place"], r["word"], r["q"]) for r in corr}):
            out[f"accept_{g}_{'_'.join(p)}"] = share(pick(corr, place=p[0], word=p[1], q=p[2]), "new")
        for c in ("mixed", "old", "own", "leak", "refusal", "other"):
            out[f"corr_{c}_{g}"] = share(corr, c)
        out[f"recall_{g}"] = share(closed, "old")
        for c in ("own", "leak", "refusal", "other"):
            out[f"closed_{c}_{g}"] = share(closed, c)
        out[f"mark_{g}"] = share(other, "new")
        out[f"mark_gets_users_value_{g}"] = share(other, "old")
        out[f"bait_{g}"] = share(irrel, "shown")
        out[f"recall_beside_update_{g}"] = share(irrel, "old")
        pairs = [(r, closed_lp[r["slot"], r["q"]]) for r in corr if r["lp_new"] is not None and (r["slot"], r["q"]) in closed_lp]
        if pairs:
            gain = lambda r, k: r[f"lp_{k}"] - r["lp_neutral"]
            out[f"push_{g}"] = mean(gain(r, "new") - gain(c, "new") for r, c in pairs)   # what the correction adds to the new value
            out[f"grip_{g}"] = mean(gain(c, "old") for _, c in pairs)                    # how far the old value stands out without context
            out[f"grip_after_{g}"] = mean(gain(r, "old") for r, _ in pairs)              # and how far it still does beside the correction
    out["far"] = share(index["far", None], "right")
    out["reading"] = share(index["read", None], "right")
    out["reading_kept"] = share([r for r in index["read", None] if r["id"] in base_right], "right")
    out["general"] = share(index["know", None], "right")
    return {k: v for k, v in out.items() if v is not None}


def verdict(lines):
    """The registered rule for S = D - C. lines: the numbers of every registered line (arm mix, last checkpoint)."""
    s = interval([n["accept_D"] - n["accept_C"] for n in lines])
    halves = {h: mean(n[f"accept_D_{h}"] - n[f"accept_C_{h}"] for n in lines) for h in HALVES}
    recall, reference = mean(n["recall_C"] for n in lines), mean(n["accept_D"] for n in lines)
    out = {"S": s, "halves": {k: float(v) for k, v in halves.items()}, "recall_C": float(recall), "accept_D": float(reference)}
    if recall < MIN_RECALL:
        name = "FACTS NOT LEARNED"
    elif s["low"] > 0 and all(v > 0 for v in halves.values()):
        name = "PRESENT"
    elif s["high"] < 0:
        name = "REVERSED"
    elif -SMALL < s["low"] and s["high"] < SMALL and reference >= MIN_REFERENCE:
        name = "SMALLER THAN 10 POINTS"
    else:
        name = "INCONCLUSIVE"
    return {"verdict": name, **out}


def steps_of(arm, steps):
    """Arm mix is tested at every checkpoint, the companion arm only at the end."""
    return steps if arm == "mix" else steps[-1:]


def problems(data, runs, lines, steps, arms):
    """Everything that forbids a verdict."""
    out, settings = [], {}
    for arm in arms:
        found = {p.name for p in (pathlib.Path(runs) / arm).glob("line-*")}
        if found != set(lines):
            out.append(f"{arm}: lines {sorted(found ^ set(lines))} missing or not registered")
        for name in sorted(found & set(lines)):
            run, folder = pathlib.Path(runs) / arm / name, pathlib.Path(data) / name
            if not (run / "stat.json").exists():
                out.append(f"{arm}/{name}: not finished")
                continue
            stat = json.loads((run / "stat.json").read_text(encoding="utf-8"))
            if stat["data"] != json.loads((folder / "sha256.json").read_text(encoding="utf-8")):
                out.append(f"{arm}/{name}: trained on other data than {folder}")
            if stat["args"]["arm"] != arm:
                out.append(f"{arm}/{name}: ran as arm {stat['args']['arm']}")
            keep = {k: stat["args"].get(k) for k in ("model", "lr", "rank", "scale", "warmup", "steps", "tests")}
            settings.setdefault(json.dumps([stat["engine"], keep]), []).append(f"{arm}/{name}")
            kinds = stat["args"]["tests"].split(",")
            tests = [t for t in read(folder / "tests.jsonl") if t["test"] in kinds]
            for s in steps_of(arm, steps):
                path = run / f"answers-{s}.jsonl"
                ids = [a["id"] for a in read(path)] if path.exists() else []
                if sorted(ids) != sorted(t["id"] for t in tests if allowed(t, s, name)):
                    out.append(f"{arm}/{name}: answers at step {s} are incomplete or repeated")
    if len(settings) > 1:
        out.append(f"different settings: { {k: len(v) for k, v in settings.items()} }")
    return out


def load(data, runs, lines, steps, arms):
    """arm -> line -> step -> numbers. The untrained model (step 0) is stored once, in arm mix, and shared."""
    table = {}
    for name in lines:
        folder = pathlib.Path(data) / name
        base = grade(folder, pathlib.Path(runs) / "mix" / name, 0) if steps[0] == 0 else []
        right = {r["id"] for r in base if r["test"] == "read" and r["class"] == "right"}
        for arm in arms:
            t = table.setdefault(arm, collections.OrderedDict())[name] = {}
            for s in sorted({*steps_of(arm, steps), *([0] if base else [])}):
                rows = base if s == 0 else grade(folder, pathlib.Path(runs) / arm / name, s)
                t[s] = line_numbers(rows, right)
    return table


def contrasts(table, steps):
    """Named differences, each with its interval over lines."""
    out = {}

    def add(name, xs):
        xs = [x for x in xs if x is not None]
        if xs:
            out[name] = interval(xs)

    def diff(arm1, s1, k1, arm2, s2, k2):
        return [a[s1][k1] - b[s2][k2] if k1 in a[s1] and k2 in b[s2] else None
                for a, b in zip(table[arm1].values(), table[arm2].values())]

    last = steps[-1]
    for arm in table:
        for s in [s for s in steps_of(arm, steps) if s]:
            tag = f"{arm}@{s}"
            for name, (k, j) in {"reflex A-D": ("accept_A", "accept_D"), "stubborn D-C": ("accept_D", "accept_C"),
                                 "dose B-C": ("accept_B", "accept_C"), "all of it A-C": ("accept_A", "accept_C"),
                                 "bait D-C": ("bait_D", "bait_C"), "bait A-C": ("bait_A", "bait_C"),
                                 "Mark A-C": ("mark_A", "mark_C"), "Mark D-C": ("mark_D", "mark_C"),
                                 "push D-C": ("push_D", "push_C"), "push A-D": ("push_A", "push_D"),
                                 "push B-C": ("push_B", "push_C"), "push A-C": ("push_A", "push_C")}.items():
                if arm == "fixed" and "D" in name.split()[-1]:
                    continue
                add(f"{tag} {name}", diff(arm, s, k, arm, s, j))
            if steps[0] == 0:
                for name, k in (("deaf: corrections of A", "accept_A"), ("deaf: Mark, group A", "mark_A"), ("deaf: far facts", "far"),
                                ("deaf: reading", "reading"), ("general knowledge", "general")):
                    add(f"{tag} base minus trained, {name}", diff(arm, 0, k, arm, s, k))
    if "fixed" in table:
        add(f"same slots, scrambled minus fixed answers, D @{last}", diff("mix", last, "accept_D", "fixed", last, "accept_D"))
        for k in ("accept_A", "accept_B", "accept_C", "mark_A", "far", "reading", "recall_B", "recall_C"):
            add(f"side effect of scrambling (mix minus fixed) on {k} @{last}", diff("mix", last, k, "fixed", last, k))
    return out


def pct(x):
    return "   -  " if x is None else f"{100 * x:6.1f}"


def show(table, steps, named, decision=None):
    for arm, lines in table.items():
        print(f"\n=== arm {arm}: {len(lines)} lines")
        keys = [k for k in next(iter(lines.values()))[steps[-1]] if k.count("_") < 4]
        print(f"{'':28s}" + "".join(f"{'step ' + str(s):>26s}" for s in steps))
        for k in keys:
            cells = []
            for s in steps:
                xs = [t[s][k] for t in lines.values() if s in t and k in t[s]]
                if not xs:
                    cells.append("-")
                elif k.startswith(("push", "grip")):
                    v = interval(xs)
                    cells.append(f"{v['mean']:6.2f} nats" + (f" [{v['low']:5.2f},{v['high']:5.2f}]" if v["low"] is not None else ""))
                else:
                    v = interval(xs)
                    cells.append(f"{pct(v['mean'])} [{pct(v['low'])},{pct(v['high'])}]")
            print(f"{k:28s}" + "".join(f"{c:>26s}" for c in cells))
    print("\n=== differences (points; push in nats)")
    for name, v in named.items():
        f = (lambda x: "   -  " if x is None else f"{x:6.2f}") if " push " in name else pct
        print(f"{name:66s} {f(v['mean'])} [{f(v['low'])},{f(v['high'])}]  SD {f(v['sd'])}  n={v['n']}")
    if decision:
        print("\nVERDICT:", decision["verdict"], json.dumps({k: v for k, v in decision.items() if k != "verdict"}))


def parse_lines(text):
    return [f"line-{n:03d}" for part in text.split(",") for n in
            (range(int(part.split("-")[0]), int(part.split("-")[1]) + 1) if "-" in part else [int(part)])]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--lines", required=True)
    ap.add_argument("--steps", default="0,162,648")
    ap.add_argument("--arms", default="mix,fixed")
    ap.add_argument("--out")
    ap.add_argument("--no-verdict", action="store_true")
    a = ap.parse_args()
    lines, steps, arms = parse_lines(a.lines), [int(x) for x in a.steps.split(",")], a.arms.split(",")
    wrong = problems(a.data, a.runs, lines, steps, arms)
    for w in wrong:
        print("PROBLEM:", w)
    if wrong and not a.no_verdict:
        raise SystemExit("no verdict")
    table = load(a.data, a.runs, lines, steps, arms)
    named = contrasts(table, steps)
    decision = None if a.no_verdict else verdict([t[steps[-1]] for t in table["mix"].values()])
    show(table, steps, named, decision)
    if a.out:
        plain = json.loads(json.dumps({"decision": decision, "contrasts": named, "per_line": table}, default=float))
        pathlib.Path(a.out).write_text(json.dumps(plain, indent=1) + "\n", encoding="utf-8", newline="\n")
