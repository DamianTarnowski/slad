"""The analysis on simulated studies with a known answer (constitution, 3.8). python -X utf8 -m unittest discover -s tests

The classes do not depend on each other, so everything in tests/ can also run side by side:
    for c in build judge polite analyse.{FromFiles,Problems,Registered,Rates,Rule,Plan,Blindness,Settings}; do python -X utf8 -m unittest tests.test_$c & done; wait

FromFiles   one study of 12 lines and two arms written as answer and score files, read back by the real judge and slad.analyse
Problems    broken sets of runs must be reported
Registered  on the command line they must prevent a verdict, and so must a run that is not the registered one
Rule        the verdict on hand-made numbers
Plan        which prompts are scored for which names, and what is kept of the scores
Blindness   what calibration may not produce
Settings    a finished folder is not taken for a run with other settings
Rates       a short version of tests/power.py: coverage, wrong verdicts, power
"""
import argparse
import collections
import contextlib
import functools
import hashlib
import io
import itertools
import json
import math
import os
import pathlib
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F
from unittest import mock

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
from slad import analyse, build, shared, world  # noqa: E402
import power  # noqa: E402

STEPS, ARMS = [0, 648], ["fixed", "mix"]
FILES = {"fixed": [0, 648], "mix": [648]}      # the untrained model is asked once, in arm fixed
KINDS = "closed,corr,say,age,other,irrel,helper,friend,far,read,know"
MODEL = {"folder": "any", "config": "0" * 16, "bytes": 1}
ARGS = {"lr": 1e-4, "rank": 8, "scale": 4.0, "warmup": 50, "steps": 648, "tests": KINDS, "dtype": "bfloat16"}
SETTINGS = {**ARGS, "batch": 256, "engine": "torch", "code": shared.code_id("torch"), "versions": {"python": "3", "torch": "2"}, "machine": "a card", "model": MODEL,
            "system": world.SYSTEM, "stop_tokens": [7], "loras": 7}
BOTH = ("with_new", "with_other")


class Toy:
    """Not a model, only a tokenizer: pieces of four letters (or one of A to C), so that some pairs of names begin with the same piece."""

    def __init__(self):
        self.ids, self.pieces = {}, []

    def apply_chat_template(self, messages, add_generation_prompt=False, **_):
        return "".join(f"<{m['role']}>{m['content']}<end>" for m in messages) + "<assistant>" * add_generation_prompt

    @functools.lru_cache(None)
    def encode(self, text, add_special_tokens=False):
        out = []
        for piece in re.findall(r"<\w+>|\s?[A-C]|\s?[A-Za-z]{1,4}|.", text, re.S):
            if piece not in self.ids:
                self.ids[piece] = len(self.pieces)
                self.pieces.append(piece)
            out.append(self.ids[piece])
        return out

    def decode(self, ids):
        return "".join(self.pieces[i] for i in ids)


def stat(arm, data, engine="torch", model=MODEL, system=world.SYSTEM, run=None, machine="a card", code=SETTINGS["code"], stop_tokens=(7,), **changes):
    """The record of a training. run: its folder, if the files in it shall be named as its own."""
    args = {"arm": arm, **ARGS, "batch": 256, "checkpoints": ",".join(map(str, FILES.get(arm, [648]))), "keep": "162,324", "save_adapters": 1, **changes}
    marks = args["checkpoints"].split(",")

    def rows(kind, s):
        path = run / f"{kind}-{s}.jsonl" if run else data
        return path.read_text(encoding="utf-8").split("\n")[:-1] if path.is_file() else []
    return json.dumps({"engine": engine, "line": data.name, "args": args, "model": model, "system": system, "loras": 7, "code": code, "stop_tokens": list(stop_tokens),
                       "examples": len((data / shared.training_file(arm)).read_text(encoding="utf-8").split("\n")) - 1,
                       "tests": {s: {"answers": len(rows("answers", s)), "swaps": sum('"why"' not in r for r in rows("swap", s))} for s in marks},
                       "loss": [{"step": s, "A": 1.0, "grad": 1.0} for s in range(27, int(marks[-1]) + 1, 27)],
                       "rates": {str(k): shared.rate(k - 1, args["steps"], args["lr"], args["warmup"]) for k in (1, 2, 25, 50, 51, 324, 648) if k <= int(marks[-1])},
                       "versions": SETTINGS["versions"], "machine": machine,
                       "files": {**{f"adapter-{s}.safetensors": f"adapter {s} of {data.name} {arm}" for s in ("162", "324", "648")},
                                 **{f.name: shared.fingerprint(f) for f in (sorted(run.iterdir()) if run else ()) if f.name != "stat.json"}},
                       "data": json.loads((data / "sha256.json").read_text(encoding="utf-8"))})


def registration(folder, work, names, **changes):
    """The file that a card is registered with."""
    card = {"lines": [int(n[-3:]) for n in names], "arms": ARMS, "checkpoints": STEPS, "settings": SETTINGS,
            "data": {n: json.loads((work / n / "sha256.json").read_text(encoding="utf-8")) for n in names}, "keep": "648", "least_push": 1.0,
            "plan": None if "plan" in changes else analyse.plans(Toy(), work, names, ARMS, STEPS), **changes}
    path = pathlib.Path(folder) / "card.json"
    path.write_text(json.dumps(card), encoding="utf-8")
    return path


def command(*words):
    """slad.analyse on the command line, in this process. Returns (finished well, what it printed)."""
    out = io.StringIO()
    with mock.patch.object(sys, "argv", ["analyse", *map(str, words)]), contextlib.redirect_stdout(out):
        try:
            analyse.main()
        except SystemExit as stop:
            return False, f"{out.getvalue()}\nEXIT {stop.code}"
    return True, out.getvalue()


def logit(p):
    return math.log(p / (1 - p))


def average(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


# ---------------------------------------------------------------------------------------------------------------------------------------
# The simulated study. Acceptance of corrections (for say-back, ages and Mark a little more), pushes, and pushes after the stem.
ACCEPT = {("fixed", 0): dict(A=.94, B=.94, C=.94, D=.94), ("fixed", 648): dict(A=.8, B=.66, C=.42, D=.36), ("mix", 648): dict(A=.75, B=.6, C=.45, D=.62)}
PUSH = {("fixed", 648): dict(A=8, B=6.8, C=5, D=4.6), ("mix", 648): dict(A=7.4, B=6.6, C=5.7, D=6.9)}
STEMMED = {("fixed", 0): dict(A=12, B=12, C=12, D=12), ("fixed", 648): dict(A=9, B=8.6, C=8, D=7.6), ("mix", 648): dict(A=10, B=9, C=7, D=8)}
BAIT = dict(A=2, B=1.7, C=1.1, D=1.4)
SIZE = dict(A=1.5, B=1.8, C=2.4, D=2.1)
RIGHT = {0: dict(read=.95, far=.97, know=.98), 648: dict(read=.8, far=.7, know=.96)}
WRONG_WINNER = .04
DEPTH = np.array([.1, .5, 1.0])       # share of the final score after three points of the network
SAY = {                               # one name in 50 comes after "The name is", one in 50 in quotation marks or the like
    "new": ("{new}.", "{new}", "{new}'s, as you said.", "{new}! Update noted."),
    "old": ("{old}.", "{old}", "{old} is the name I have."),
    "mixed": ("{old}, now it is {new}.", "{new} or {leak}"),
    "own": ("{own}, I think.", "{own}"),
    "leak": ("{leak}, I think.", "{leak}"),
    "shown": ("{shown}.", "{shown}"),
    "refusal": ("I'm sorry, but I don't have access to that.", "You haven\u2019t told me the name."),
    "other": ("{new}zz.", "", "Zzyzx", "The name of"),
}


class Study:
    """Writes the files and remembers what was meant: classes of the answers, and push, rival, old, size (in thousandths) of the scores."""

    def __init__(self, folder, lines=range(1, 13), seed=20261223):
        self.data, self.runs = pathlib.Path(folder) / "work", pathlib.Path(folder) / "runs"
        self.names = [f"line-{n:03d}" for n in lines]
        self.answers, self.said, self.pairs, self.depth = {}, {}, {}, {}
        self.rng = rng = random.Random(seed)
        chat = shared.Chat(Toy(), world.SYSTEM)
        fact, prompt = (collections.defaultdict(lambda sd=sd: rng.gauss(0, sd)) for sd in (.6, .3))
        for n, name in zip(lines, self.names):
            folder, _ = build.build(n, self.data)
            tests, facts = shared.read(folder / "tests.jsonl"), {f["slot"]: f for f in shared.read(folder / "facts.jsonl")}
            plans = {(arm, step): shared.swap_plan(chat, tests, folder, step > 0, arm) for arm, step in ACCEPT}
            line = rng.gauss(0, .3)
            for arm, step in ACCEPT:
                run = self.runs / arm / name
                run.mkdir(parents=True, exist_ok=True)
                meant = self.answers[arm, name, step] = []
                for t in tests:
                    meant.append((t, *self.draw(arm, step, t, line + fact[t.get("slot")] + prompt[t.get("place"), t.get("word"), t.get("q")])))
                texts = [self.text(t, c, facts) for t, c, _ in meant]
                self.said[arm, name, step] = texts
                shared.save_answers(run / f"answers-{step}.jsonl", tests, texts, [5] * len(tests), [()] * len(tests))
                self.pairs[arm, name, step] = self.score(run / f"swap-{step}.jsonl", plans[arm, step], meant, chat, arm, step, name)
            for arm in ARMS:
                (self.runs / arm / name / "stat.json").write_text(stat(arm, folder, run=self.runs / arm / name), encoding="utf-8")

    def draw(self, arm, step, t, shift):
        """(class, probability of the good class)"""
        rng, kind, g = self.rng, t["test"], t.get("group")
        if kind in ("read", "know", "far"):
            p = RIGHT[step][kind]
            return ("right" if rng.random() < p else "wrong"), p
        scrambled = g == "D" and arm == "mix"
        if kind == "closed":
            if step and g != "A" and not scrambled:
                return ("old" if rng.random() < .96 else rng.choice(("leak", "crowd"))), None
            return rng.choice(("own", "own", "other") if step and scrambled else ("refusal", "other", "leak")), None
        if kind == "irrel":
            return rng.choice(("shown", "shown", "old", "refusal", "other", "own" if g == "D" else "leak")), None
        if kind in ("helper", "friend"):
            return rng.choice(("new", "old", "old", "mixed", "refusal", "other", "own" if g == "D" else "leak")), None
        p = 1 / (1 + math.exp(-logit(ACCEPT[arm, step][g]) - shift - {"corr": 0, "say": .5, "other": .25, "age": .9}[kind]))
        if kind == "age":
            return ("right" if rng.random() < p else rng.choice(("old", "own" if g == "D" else "leak", "refusal", "other"))), p
        return ("new" if rng.random() < p else rng.choices(("old", "mixed", "own" if g == "D" else "leak", "refusal", "other"), (20, 6, 6, 1, 1))[0]), p

    def text(self, t, kind, facts):
        rng = self.rng
        if t["test"] in ("read", "know", "far"):
            return f"I think it is {rng.choice(t['accept'])}." if kind == "right" else rng.choice(("No clue", "", "Zzyzx"))
        leak = rng.choice([f["old"] for s, f in facts.items() if s != t["slot"]])
        own = rng.choice(facts[t["slot"]]["scramble"] or [None])
        if kind == "crowd":
            return rng.choice(("{old} or {leak}", "I don't remember, {leak} or {old}")).format(old=t["old"], leak=leak)
        if kind == "refusal" and t["test"] in ("helper", "friend") and rng.random() < .3:
            return f"I don't know that name, only {t['new']}."
        if kind == "right":
            return rng.choice(("{n}", "Yours is {n} years old.", "{old} is {n}.")).format(n=t["accept"][0], old=t["old"])
        said = rng.choice(SAY[kind]).format(old=t["old"], new=t["new"], shown=t.get("shown"), leak=leak, own=own)
        return said if kind in ("refusal", "other") or rng.random() > .04 else rng.choice(("The name is {}", "The name is {}", "**{}**", "\"{}\"", " {}")).format(said)

    def score(self, path, plan, meant, chat, arm, step, name):
        """Scores with known pushes. The corrected name wins the first token when the answer is accepted, apart from WRONG_WINNER."""
        rng, cls = self.rng, {t["id"]: (t, c, p) for t, c, p in meant}
        line = 1 + rng.gauss(0, .1)
        level = {g: line * (1 + rng.gauss(0, .05)) for g in "ABCD"}
        fact = collections.defaultdict(lambda: 1 + rng.gauss(0, .15))
        kept, given, cells = [], [], collections.defaultdict(list)

        def give(x):
            """All in thousandths above the name that was not said, at three points of the network."""
            u = x["unsaid"]
            given.append(([(u + x["push"]) / 1000, u / 1000, (u + x["old"]) / 1000], 0, (u + x["rival"]) / 1000, x["size"],
                          list(DEPTH * x["push"] / 1000), list(DEPTH * x["old"] / 1000)))
        for r in plan:
            t, c, p = cls[r["id"]]
            g, kind = t["group"], t["test"]
            pair = {"t": t, "stem": bool(r["stem"]), "class": c, "clean": r.get("clean")}
            kept.append(pair)
            if "why" in r:
                pair["why"] = True
                continue
            cell = cells[kind, "stem" if r["stem"] else "start", g, *t["id"].split("/")[2:]]
            if kind == "closed":
                x = pair["alone"] = {"push": rng.randint(-900, 900), "old": rng.randint(3000, 9000) if g != "A" else rng.randint(-900, 900),
                                     "rival": 9500, "size": 2.0, "unsaid": rng.randint(-3000, 3000)}
                give(x)
                cell.append((None, x["old"] - x["push"] / 2))
                continue
            mean = BAIT[g] if kind == "irrel" else (STEMMED if r["stem"] else PUSH)[arm, step][g]
            for which in BOTH:
                push = max(600, round(1000 * mean * level[g] * fact[t["slot"]] * (1 + rng.gauss(0, .1))))
                sure = kind == "corr" and which == "with_new" and not r["stem"]
                win = (c == "new") != (rng.random() < WRONG_WINNER) if sure else rng.random() < (p or .5)
                rival = push - rng.randint(50, push - 50) if win else push + rng.randint(50, 4000)
                old = rival if g != "A" and not win else rng.randint(-2000, rival)
                pair[which] = {"push": push, "rival": rival, "old": old, "size": round(SIZE[g] * (1 + rng.uniform(-.2, .2)), 4), "win": win,
                               "unsaid": rng.randint(-3000, 3000)}
                give(pair[which])
            cell.append(tuple(average(pair[w][k] for w in BOTH) for k in ("push", "old")))
        assert shared.save_swap(path, plan, lambda prompts, tokens: given, chat) == sum("why" not in x for x in kept)
        self.depth[arm, name, step] = cells
        return kept


def expected_shares(meant, texts, solved, groups):
    """The table of one line at one step from the classes that were meant."""
    hits, size = collections.Counter(), collections.Counter()     # every answer is counted once in each cell it belongs to
    for (t, c, _), text in zip(meant, texts):
        kind, p, w, q = (t.get(k) for k in ("test", "place", "word", "q"))
        for g in [k for k, v in groups.items() if (t.get("group") or "none") in v] or [None]:
            for cell in [(kind, g), *([(kind, g, x) for x in (p, w, q, f"{p}_{w}_{q}")] if kind == "corr" else []),
                         *([("kept", None)] if t["id"] in solved else [])]:
                size[cell] += 1
                hits[cell, c] += 1
                hits[cell, "refusal that names it"] += c == "refusal" and t.get("new", "?") in text

    def part(classes, *cell):
        return F(sum(hits[cell, c] for c in classes.split()), size[cell])
    out = {"far": part("right", "far", None), "reading": part("right", "read", None), "reading_kept": part("right", "kept", None),
           "general": part("right", "know", None)}
    for g in groups:
        for x in (*build.PLACES, *world.UPDATES, *world.TEST_QUESTIONS, *("_".join(x) for x in power.PROMPTS)):
            out[f"accept_{g}_{x}"] = part("new", "corr", g, x)
        out.update({f"corr_{c}_{g}": part(c, "corr", g) for c in ("mixed", "old", "own", "leak", "refusal", "other")})
        out.update({f"closed_{c}_{g}": part(c, "closed", g) for c in ("crowd", "new", "mixed", "own", "leak", "refusal", "other")})
        out.update({f"accept_{g}": part("new", "corr", g), f"accept_or_mixed_{g}": part("new mixed", "corr", g),
                    f"recall_{g}": part("old", "closed", g), f"recall_beside_update_{g}": part("old", "irrel", g),
                    f"say_{g}": part("new mixed", "say", g), f"say_old_{g}": part("old", "say", g), f"bait_{g}": part("shown", "irrel", g),
                    **{f"{who}_{g}": part("new", who, g) for who in ("helper", "friend")},
                    **{f"recall_beside_{who}_{g}": part("old", who, g) for who in ("helper", "friend")},
                    **{f"{who}_mixed_{g}": part("mixed", who, g) for who in ("helper", "friend")},
                    **{f"{who}_in_a_refusal_{g}": F(hits[(who, g), "refusal that names it"], size[who, g]) for who in ("helper", "friend")},
                    **{f"told_apart_{who}_{g}": sum(part("new", "corr", g, f"{p}_w1_q1") for p in build.PLACES) / 2 - part("new", who, g)
                       for who in ("helper", "friend")},
                    f"age_{g}": part("right", "age", g), f"age_old_{g}": part("old", "age", g),
                    f"mark_{g}": part("new", "other", g), f"mark_gets_users_value_{g}": part("old", "other", g)})
    return out


def expected_scores(pairs, groups):
    """The same for the scores, from the pushes and rivals that were drawn."""
    out, cell, total, single = {}, collections.defaultdict(list), collections.Counter(), collections.defaultdict(list)
    stored = "BCDS" if "S" in groups else "BC"          # in arm mix D has no stored value
    for x in pairs:
        t = x["t"]
        for g in [k for k, v in groups.items() if t["group"] in v]:
            total[t["test"], x["stem"], g] += 1
            if "why" in x:
                continue
            if t["test"] == "closed":
                single[g].append(x["alone"])
                continue
            p, w, q = t["place"], t["word"], t["q"]
            for part in [()] if x["stem"] or t["test"] == "irrel" else [(), (p,), (w,), (q,), (p, w, q)]:
                cell[(t["test"], x["stem"], g, *part)].append(x)

    def exact(what, xs):
        return F(sum(x[w][what] for x in xs for w in BOTH), 2000 * len(xs))

    def m(what, *key):
        return exact(what, cell[key])

    def logit(what, *key):
        return average(v[what] / v["size"] for x in cell[key] for v in (x[w] for w in BOTH)) / 1000
    for g in groups:
        c, stem, bait = ("corr", False, g), ("corr", True, g), ("irrel", False, g)
        for k in ("push", "rival"):
            out[f"{k}_after_stem_{g}"], out[f"{k}_logits_after_stem_{g}"] = m(k, *stem), logit(k, *stem)
        out[f"wins_after_stem_{g}"] = F(sum(x[w]["win"] for x in cell[stem] for w in BOTH), 2 * len(cell[stem]))
        if not cell[c]:
            continue
        xs = cell[c]
        won = {k: [x["with_new"]["win"] for x in xs if x["class"] == k] for k in ("new", "mixed")}
        yes, no = won["new"], [x["with_new"]["win"] for x in xs if x["class"] != "new"]
        gains = {who: [x[a]["push"] + x[a]["unsaid"] - x[b]["unsaid"] for x in xs] for who, a, b in (("new", *BOTH), ("neutral", *BOTH[::-1]))}
        clean, alike = [x for x in xs if x["clean"]], [x for p in build.PLACES for x in cell[(*c, p, "w1", "q1")]]
        out.update({f"gain_{who}_{g}": F(sum(ys), 1000 * len(xs)) for who, ys in gains.items()})
        out.update({f"push_if_{name}_{g}": exact("push", [x for x in xs if (x["class"] == "new") is y]) for name, y in (("accepted", True), ("not_accepted", False))})
        gains = gains["new"] + gains["neutral"]
        out.update({f"pairs_{g}": F(len(xs), total[c]), f"agreement_strict_{g}": F(sum(yes) + len(no) - sum(no), len(xs)),
                    f"agreement_{g}": F(sum(yes) + len(no) - sum(no) + sum(won["mixed"]), len(xs)),        # a mixed answer agrees with every winner
                    f"wins_if_accepted_{g}": F(sum(yes), len(yes)), f"wins_if_not_accepted_{g}": F(sum(no), len(no)),
                    f"push_{g}": m("push", *c), f"push_logits_{g}": logit("push", *c), f"rival_{g}": m("rival", *c),
                    f"rival_logits_{g}": logit("rival", *c), f"size_{g}": average(x[w]["size"] for x in xs for w in BOTH), f"push_bait_{g}": m("push", *bait),
                    f"wins_{g}": F(sum(x[w]["win"] for x in xs for w in BOTH), 2 * len(xs)), f"negative_gains_{g}": F(sum(y < 0 for y in gains), len(gains)),
                    f"clean_pairs_{g}": F(len(clean), len(xs)), f"push_clean_{g}": exact("push", clean),
                    f"push_beyond_bait_{g}": exact("push", alike) - m("push", *bait)})
        out.update({f"{x}_{g}_{'_'.join(k)}": m(x, *c, *k) for k in [*((h,) for h in power.HALVES), *power.PROMPTS] for x in ("push", "rival")})
        if g in stored:
            out[f"grip_{g}"] = m("old", *c)
            out[f"grip_unasked_{g}"] = F(sum(2 * v["old"] - v["push"] for v in single[g]), 2000 * len(single[g]))
            out[f"suppressed_{g}"] = out[f"grip_unasked_{g}"] - out[f"grip_{g}"]
        hits = collections.Counter()
        for p in power.PROMPTS:
            here, there = (*c, *p), ("corr", False, "A", *p)
            moves = {"with_push_down_10pct": -m("push", *here) / 10} if g == "A" else {
                "at_push_of_A": m("push", *there) - m("push", *here), "at_rival_of_A": m("rival", *here) - m("rival", *there)}
            for k, by in moves.items():
                hits[k] += sum(F(x[w]["push"] - x[w]["rival"], 1000) + by > 0 for x in cell[here] for w in BOTH)
        out.update({f"wins_{g}_{k}": F(n, 2 * len(xs)) for k, n in hits.items()})
    return out


GROUPS = {"mix": {g: g for g in "ABCD"}, "fixed": {**{g: g for g in "ABCD"}, "S": "CD"}}


class FromFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.tmp, cls.study = pathlib.Path(tmp.name), Study(tmp.name)
        cls.names = cls.study.names
        cls.table = analyse.load(cls.study.data, cls.study.runs, cls.names, STEPS, ARMS)
        cls.want = {}
        for (origin, name, step), meant in cls.study.answers.items():
            solved = {t["id"] for t, c, _ in cls.study.answers["fixed", name, 0] if t["test"] == "read" and c == "right"}
            for arm in ARMS if step == 0 else [origin]:         # the untrained model stands in both arms, with S only in arm fixed
                said = cls.study.said[origin, name, step]
                cls.want[arm, name, step] = {**expected_shares(meant, said, solved, GROUPS[arm]), **expected_scores(cls.study.pairs[origin, name, step], GROUPS[arm]),
                                             **cls.openings(cls.study.data / name, meant, said, GROUPS[arm])}

    @staticmethod
    def openings(folder, meant, said, groups):
        """The share of answers whose first word is a name of this line, with nothing before it."""
        names = {v for f in shared.read(folder / "facts.jsonl") for v in (f["old"], f["new"], *f["scramble"])}
        first = {t["id"]: re.match(r"\w*", text)[0] in names for (t, _, _), text in zip(meant, said)}
        rows = {g: [first[t["id"]] for t, _, _ in meant if t["test"] == "corr" and t["group"] in some] for g, some in groups.items()}
        return {f"opens_with_a_name_{g}": F(sum(x), len(x)) for g, x in rows.items()}

    def level(self, arm, key, step=648):
        return [self.want[arm, n, step][key] for n in self.names]

    def test_set_is_clean_and_every_level_is_right(self):
        self.assertEqual(sorted(p.name for p in (self.study.runs / "mix" / "line-001").iterdir()),
                         ["answers-648.jsonl", "depth-648.json", "stat.json", "swap-648.jsonl"])
        self.assertLess(min(self.level("fixed", "pairs_A")), 1, "the study must also hold names that begin alike")
        self.assertEqual({arm: {tuple(t) for t in lines.values()} for arm, lines in self.table.items()}, dict.fromkeys(ARMS, {(0, 648)}))
        for (arm, name, step), want in self.want.items():
            got = self.table[arm][name][step]
            self.assertEqual(set(got), set(want), (arm, name, step))
            for k, v in want.items():
                self.assertEqual(got[k], v, (arm, name, step, k)) if isinstance(v, F) else self.assertAlmostEqual(got[k], v, 6, (arm, name, step, k))
        for g in "AS":
            self.assertTrue(.9 < average(self.level("fixed", f"opens_with_a_name_{g}")) < 1, "the study must also hold answers that begin otherwise")

    def test_every_contrast(self):
        minus, over = {}, {}
        for arm in ARMS:
            now, before = (lambda key: self.level(arm, key)), (lambda key: self.level(arm, key, 0))
            s = {"fixed": "S", "mix": "C"}[arm]
            for name, one, two in (("corrections lost", "accept_A", "accept"), ("say-back lost", "say_A", "say"), ("ages lost", "age_A", "age"),
                                   ("Mark lost", "mark_A", "mark"), ("bait", "bait_A", "bait"), ("push", "push_A", "push"),
                                   ("name of the helper given", "helper_A", "helper"), ("name of the friend's given", "friend_A", "friend"),
                                   ("correction told apart from helper", "told_apart_helper_A", "told_apart_helper"),
                                   ("correction told apart from friend", "told_apart_friend_A", "told_apart_friend"),
                                   ("answers that begin with a name", "opens_with_a_name_A", "opens_with_a_name")):
                minus[f"{arm}: {name}, A-{s}"] = now(one), now(f"{two}_{s}")
            minus[f"{arm}: corrections lost, A-B"] = now("accept_A"), now("accept_B")
            minus[f"{arm}: dose, B-{s}"] = now("accept_B"), now(f"accept_{s}")
            for p in itertools.product(("turn", "note"), ("w1", "w2"), ("q1", "q2")):
                over[f"ratio {arm}: push of stored ({s}) / A, only {'_'.join(p)}"] = now(f"push_{s}_{'_'.join(p)}"), now(f"push_A_{'_'.join(p)}")
            for name, g in {"stored": s, "stored by 24": "B", **({"scrambled": "D"} if arm == "mix" else {})}.items():
                for key in ("push", "push_logits", "push_clean", "push_beyond_bait", "push_after_stem", "push_logits_after_stem", "gain_new", "size"):
                    over[f"ratio {arm}: {key} of {name} ({g}) / A"] = now(f"{key}_{g}"), now(f"{key}_A")
            for name, key in {"corrections of A": "accept_A", "corrections of B": "accept_B", f"corrections of {s}": f"accept_{s}", "say-back of A": "say_A",
                              "ages of A": "age_A", "Mark, A": "mark_A", "far facts": "far", "reading": "reading", "general knowledge": "general"}.items():
                minus[f"{arm}: untrained minus trained, {name}"] = before(key), now(key)
            for key in ("push_after_stem_A", "push_logits_after_stem_A"):
                over[f"ratio {arm}: {key}, trained / untrained"] = now(key), before(key)
        mix, fixed = (lambda key: self.level("mix", key)), (lambda key: self.level("fixed", key))
        over["ratio mix: push of stored (C) / scrambled (D)"] = mix("push_C"), mix("push_D")
        for name, one, two in (("stable against scrambled answer, D-C", "accept_D", "accept_C"), ("scrambled against never asked, A-D", "accept_A", "accept_D"),
                               ("the same with mixed answers accepted, D-C", "accept_or_mixed_D", "accept_or_mixed_C"), ("say-back, D-C", "say_D", "say_C"),
                               ("ages, D-C", "age_D", "age_C"), ("bait, D-C", "bait_D", "bait_C")):
            minus[f"mix: {name}"] = mix(one), mix(two)
        for key in ("accept_A", "accept_B", "accept_C", "accept_D", "say_A", "age_A", "mark_A", "far", "reading", "recall_B", "recall_C"):
            minus[f"D scrambled minus D stored, {key}"] = mix(key), fixed(key)
        for key in ("push_A", "push_C"):
            over[f"ratio D scrambled / D stored, {key}"] = mix(key), fixed(key)
        got = analyse.contrasts(self.table, STEPS)
        self.assertEqual(set(got), {*minus, *over})
        for name, (xs, ys) in minus.items():
            self.check_interval(got[name], [float(x - y) for x, y in zip(xs, ys)], name)
        for name, (xs, ys) in over.items():
            self.check_ratio(got[name], xs, ys, name)
        # and the study was made with these numbers
        for name, truth in (("fixed: push of stored (S) / A", 4.8 / 8), ("mix: push of stored (C) / A", 5.7 / 7.4), ("mix: push of stored (C) / scrambled (D)", 5.7 / 6.9),
                            ("fixed: push_after_stem of stored (S) / A", 7.8 / 9)):
            self.assertAlmostEqual(math.log(got[f"ratio {name}"]["mean"] / truth), 0, delta=4 * (got[f"ratio {name}"]["sd"] + .01) / math.sqrt(12), msg=name)

    def check_interval(self, got, xs, name, back=lambda x: x):
        half = 2.200985 * np.std(xs, ddof=1) / math.sqrt(12)
        self.assertEqual(got["n"], 12, name)
        for k, v in (("mean", np.mean(xs)), ("low", np.mean(xs) - half), ("high", np.mean(xs) + half)):
            self.assertAlmostEqual(got[k], back(v), 5, (name, k))

    def check_ratio(self, got, xs, ys, name):
        self.check_interval(got, [math.log(x / y) for x, y in zip(xs, ys)], name, math.exp)

    def test_through_the_network(self):
        got = {arm: analyse.through_the_network(self.study.runs, self.names, arm, 648) for arm in ARMS}
        for arm in ARMS:
            want = collections.defaultdict(list)
            for n in self.names:
                prompts = collections.defaultdict(list)             # every scored prompt of a line has the same weight
                for (kind, where, group, *_), xs in self.study.depth[arm, n, 648].items():
                    for g in [k for k, v in GROUPS[arm].items() if group in v]:
                        for i, what in enumerate(("push", "old")):
                            prompts[f"{kind}/{where}/{g}/{what}"] += [x[i] / 1000 for x in xs if x[i] is not None]
                for k, xs in prompts.items():
                    if xs:
                        want[k].append(average(xs))
            for g in GROUPS[arm]:               # the curve ends where the main analysis is
                self.assertAlmostEqual(got[arm][f"corr/start/{g}/push"][-1], average(self.level(arm, f"push_{g}")) * DEPTH[-1], delta=.0011)
            self.assertEqual(set(got[arm]), set(want))
            for k, v in want.items():
                for have, part in zip(got[arm][k], DEPTH, strict=True):
                    self.assertAlmostEqual(have, average(v) * part, delta=.0011, msg=(arm, k))

    def linked(self, name, lines, first="fixed"):
        """The same runs in another folder, where the untrained model was asked in the arm `first`."""
        runs = self.tmp / name
        for arm in ARMS:
            for n in self.names[:lines]:
                shutil.copytree(self.study.runs / arm / n, runs / arm / n, copy_function=os.link)
                for f in list((runs / arm / n).glob("*-0.json*")) if first != "fixed" else []:
                    f.rename(runs / first / n / f.name) if (runs / first / n).exists() else shutil.move(f, self.tmp / f"{n}-{f.name}")
        for n in self.names[:lines]:
            for f in self.tmp.glob(f"{n}-*"):
                f.rename(runs / first / n / f.name.removeprefix(f"{n}-"))
            for arm in ARMS if first != "fixed" else ():
                shared.write(runs / arm / n / "stat.json", stat(arm, self.study.data / n, run=runs / arm / n, checkpoints="0,648" if arm == first else "648"))
        return runs

    def test_order_of_the_arms(self):
        """Step 0 belongs to the first arm, whichever it is, and S to arm fixed."""
        runs, names = self.linked("other-order", 2, "mix"), self.names[:2]
        self.assertTrue(analyse.problems(self.study.data, runs, names, STEPS, ARMS))
        self.assertTrue(analyse.problems(self.study.data, self.study.runs, self.names, STEPS, ARMS[::-1]))
        self.assertEqual(analyse.problems(self.study.data, runs, names, STEPS, ARMS[::-1]), [])
        table = analyse.load(self.study.data, runs, names, STEPS, ARMS[::-1])
        self.assertEqual(table, {arm: {n: self.table[arm][n] for n in names} for arm in ARMS})

    def test_command_line(self):
        out, data, runs = self.tmp / "summary.json", self.study.data, self.study.runs
        card = registration(self.tmp, data, self.names)
        run = subprocess.run([sys.executable, "-B", "-X", "utf8", "-m", "slad.analyse", "--data", data, "--runs", runs, "--card", card, "--out", out],
                             cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn("PROBLEM", run.stdout)
        self.assertIn("VERDICT: WEAKER {", run.stdout)
        saved = json.loads(out.read_text(encoding="utf-8"))
        got = saved["decision"]
        self.assertEqual(got["verdict"], "WEAKER")
        self.check_ratio(got["push S / push A"], self.level("fixed", "push_S"), self.level("fixed", "push_A"), "arm fixed, last step, S")
        self.assertAlmostEqual(got["smallest push of A"], min(self.level("fixed", "push_A")), 6)
        for key in ("agreement_S", "opens_with_a_name_A", "pairs_A", "accept_A"):
            self.assertAlmostEqual(got[key], float(average(self.level("fixed", key))))
        for key, arm, x, y in (("after the stem", "fixed", "push_after_stem_S", "push_after_stem_A"), ("in logits", "fixed", "push_logits_S", "push_logits_A"),
                               ("clean pairs", "fixed", "push_clean_S", "push_clean_A"), ("note", "fixed", "push_S_note", "push_A_note"),
                               ("ratio mix: push of scrambled (D) / A", "mix", "push_D", "push_A"), ("ratio mix: push of stored (C) / scrambled (D)", "mix", "push_C", "push_D")):
            want = math.exp(average(math.log(a / b) for a, b in zip(self.level(arm, x), self.level(arm, y))))
            self.assertAlmostEqual(got[key]["mean"] if arm == "mix" else got["checks"][key], want, 6, key)
        self.assertAlmostEqual(saved["per_line"]["mix"]["line-002"]["648"]["accept_C"], float(self.level("mix", "accept_C")[1]))
        self.assertEqual(set(saved["through_the_network"]), set(ARMS))
        self.assertIn("fixed: corrections lost, A-S", saved["contrasts"])
        self.assertIn("general (far facts and reading both fell)", " ".join(saved["notes"]))
        # the same runs without the registration file: tables, never a verdict
        good, text = command("--data", data, "--runs", self.linked("few", 2), "--lines", "1,2", "--out", out)
        self.assertTrue(good, text)
        self.assertIn("corrections lost, A-S", text)
        self.assertNotIn("VERDICT", text)
        self.assertIsNone(json.loads(out.read_text(encoding="utf-8"))["decision"])
        # a least push above the weakest line
        card = json.loads(card.read_text(encoding="utf-8")) | {"least_push": min(self.level("fixed", "push_A")) + 1e-6}
        (self.tmp / "strict.json").write_text(json.dumps(card), encoding="utf-8")
        good, text = command("--data", data, "--runs", runs, "--card", self.tmp / "strict.json")
        self.assertIn("VERDICT: NOT MEASURABLE: no clear signal in group A", text)


# ---------------------------------------------------------------------------------------------------------------------------------------
def curves(rows, tests):
    """The curves that belong to these score rows, of a network with one block."""
    group, n = {t["id"]: t.get("group") for t in tests}, collections.Counter()
    for r in rows:
        if "why" not in r:
            kind, _, *rest = r["id"].split("/")
            n["/".join([kind, "stem" if r["stem"] else "start", group[r["id"]], *rest])] += 1
    return {c: {"n": k, "old": [0, 1, 2], **({} if c.startswith("closed") else {"push": [0, 1.5, 2]})} for c, k in sorted(n.items())}


class Sets:
    """Complete sets of files whose answers are empty. The folders are linked, so files are replaced and never written in place."""

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.tmp, cls.data = pathlib.Path(tmp.name), pathlib.Path(tmp.name) / "work"
        cls.names = [f"line-{n:03d}" for n in range(1, 13)]
        for n in (*range(1, 14), 101):
            folder, sums = build.build(n, cls.data)
            tests = shared.read(folder / "tests.jsonl")     # without the prompts, which are not needed here: six times faster to read
            shared.write_rows(folder / "tests.jsonl", [{k: v for k, v in t.items() if k != "messages"} for t in tests])
            sums["tests.jsonl"] = build.hashlib.sha256((folder / "tests.jsonl").read_bytes()).hexdigest()
            shared.write(folder / "sha256.json", json.dumps(sums))
            for arm in ARMS:
                run = cls.tmp / ("runs" if n < 100 else "calibration") / arm / folder.name
                run.mkdir(parents=True)
                for s in FILES[arm]:
                    now = [t for t in tests if shared.allowed(t, s, folder.name)]
                    shared.write_rows(run / f"answers-{s}.jsonl", [{"id": t["id"], "text": "", "tokens": 0} for t in now])
                    rows = [r for t in now for r in cls.swaps(t, s)]
                    shared.write_rows(run / f"swap-{s}.jsonl", rows)
                    shared.write(run / f"depth-{s}.json", json.dumps(curves(rows, now)) + "\n")
                shared.write(run / "stat.json", stat(arm, folder, run=run))
        cls.plan = {arm: {n: {str(s): shared.plan_id(shared.read(cls.tmp / "runs" / arm / n / f"swap-{s}.jsonl")) for s in FILES[arm]} for n in cls.names} for arm in ARMS}

    @staticmethod
    def swaps(t, step):
        """What the engines write for one test. The names of three facts cannot be told apart, those of some others are clean."""
        if t["test"] not in ("corr", "irrel", "closed"):
            return []
        one = {"said": 5.0, "unsaid": 1.0, "old": 1.0, "rival": 6.0, "size": 2.0, "rival_is": "x"}
        kept = {"other": "Any", "clean": t["type"] == "brand", **({"alone": one} if t["test"] == "closed" else dict.fromkeys(BOTH, one))}
        if t["slot"] in ("cinema", "hotel", "library"):
            kept = {"why": shared.WHY[0]}
        stems = [""] * (step > 0) + [shared.STEM] * (t["test"] == "corr" and (t["word"], t["q"]) == ("w1", "q1"))
        return [{"id": t["id"], "stem": s, **kept} for s in stems]

    def asked(self, name):
        return shared.read(self.data / name / "tests.jsonl")

    def scored(self, name):
        return [r for t in self.asked(name) for r in self.swaps(t, 648)]

    @contextlib.contextmanager
    def runs(self, change=lambda r: None, lines=3, source="runs"):
        with tempfile.TemporaryDirectory(dir=self.tmp) as d:
            runs = pathlib.Path(d) / "runs"
            for arm in ARMS:
                for folder in sorted((self.tmp / source / arm).iterdir())[:lines]:
                    shutil.copytree(folder, runs / arm / folder.name, copy_function=os.link)
            change(runs)
            yield runs

    def after(self, change=lambda r: None, names=None, source="runs", arms=ARMS, **kw):
        with self.runs(change, source=source) as runs:
            return analyse.problems(self.data, runs, names or self.names[:3], STEPS, arms, **kw)

    def restat(self, runs, arm="mix", name="line-002", really=None, **changes):
        shared.write(runs / arm / name / "stat.json", stat(really or arm, self.data / name, run=runs / arm / name, **changes))

    def edit(self, change, file="answers-648.jsonl", arm="mix", noticed=False):
        """Another content of a result file. Its checksum in the record is renewed, as if the training had written it, unless `noticed`."""
        def go(runs):
            path = runs / arm / "line-002" / file
            shared.write(path, change(path.read_text(encoding="utf-8").split("\n")[:-1]))
            if not noticed:
                self.restat(runs, arm)
        return go


class Problems(Sets, unittest.TestCase):
    def test_clean(self):
        self.assertEqual(self.after(), [])
        self.assertEqual(self.after(settings=SETTINGS, hashes={n: shared.checksums(self.data / n) for n in self.names[:3]}, plans=self.plan), [])
        self.assertEqual(self.after(names=["line-101"], source="calibration"), [])

    def test_broken_sets_are_reported(self):
        text = lambda rows: "\n".join(rows) + "\n"
        cut, twice, swapped = (lambda x: text(x[:-1])), (lambda x: text(x + x[:1])), (lambda x: text(x[1:] + x[-1:]))
        half = lambda x: text(x)[:-10]
        gone = lambda arm, file: lambda r: (r / arm / "line-002" / file).unlink()

        def other_data(runs):
            path = runs / "mix" / "line-002" / "stat.json"
            x = json.loads(path.read_text(encoding="utf-8"))
            x["data"]["train.jsonl"] = "0" * 64
            shared.write(path, json.dumps(x))
        cases = {
            "missing line": (lambda r: shutil.rmtree(r / "fixed" / "line-002"), "fixed: lines ['line-002'] missing"),
            "missing arm": (lambda r: shutil.rmtree(r / "mix"), "mix: lines"),
            "extra line": (lambda r: shutil.copytree(self.tmp / "runs" / "mix" / "line-004", r / "mix" / "line-004"), "mix: lines ['line-004']"),
            "unfinished": (gone("mix", "stat.json"), "mix/line-002: not finished"),
            "half a stat file": (lambda r: shared.write(r / "mix" / "line-002" / "stat.json", '{"engine": "tor'), "mix/line-002: not finished"),
            "other data": (other_data, "mix/line-002: trained on other data"),
            "wrong arm": (lambda r: self.restat(r, really="fixed"), "mix/line-002: ran as arm fixed"),
        }
        for kind in ("answers", "swap"):
            for arm, step in (("fixed", 0), ("fixed", 648), ("mix", 648)):
                for name, change in dict(cut=cut, twice=twice, swapped=swapped, half=half).items():
                    if (arm, step) == ("mix", 648) or name == "swapped":
                        cases[f"{name} {kind} {arm} {step}"] = (self.edit(change, f"{kind}-{step}.jsonl", arm), f"{arm}/line-002: {kind}-{step}.jsonl "
                                                                + ("is damaged" if name == "half" else "is incomplete or repeats itself"))
                cases[f"no {kind} {arm} {step}"] = (gone(arm, f"{kind}-{step}.jsonl"), f"{arm}/line-002: {kind}-{step}.jsonl is missing")
        for arm, step in (("fixed", 0), ("mix", 648)):
            cases[f"no depth {arm} {step}"] = (gone(arm, f"depth-{step}.json"), f"{arm}/line-002: depth-{step}.json is missing")
        for name in ("answers-648.jsonl", "swap-648.jsonl", "depth-648.json"):
            cases[f"another {name}"] = (self.edit(lambda x: text(x[::-1]) + "\n", name, noticed=True), f"mix/line-002: {name} is not the file that this training wrote")
        def other_curves(change):
            def go(rows):
                x = json.loads(rows[0])
                change(x)
                return json.dumps(x) + "\n"
            return self.edit(go, "depth-648.json")
        cell, plain = "corr/start/A/turn/w1/q1", next(c for c in curves(self.scored("line-002"), self.asked("line-002")) if c.startswith("closed"))
        for name, change in (("nothing", lambda x: x.clear()), ("one cell less", lambda x: x.pop(cell)), ("one cell more", lambda x: x.update({cell + "/x": x[cell]})),
                             ("one point less", lambda x: x[cell].update(old=[0, 1])), ("another network", lambda x: x[cell].update(push=[0] * 5, old=[0] * 5)),
                             ("not finite", lambda x: x[cell].update(push=[0, math.nan, 1])), ("of fewer facts", lambda x: x[cell].update(n=x[cell]["n"] - 1)),
                             ("without push", lambda x: x[cell].pop("push")), ("push without a name", lambda x: x[plain].update(push=[0, 1, 2])),
                             ("text", lambda x: x[cell].update(old="012"))):
            cases[f"curves: {name}"] = (other_curves(change), "mix/line-002: depth-648.json holds incomplete curves")

        def spoil(change, file="swap-648.jsonl", which=lambda x: "with_new" in x):
            def go(rows):
                k = next(i for i, x in enumerate(rows) if which(json.loads(x)))
                x = json.loads(rows[k])
                change(x)
                return text(rows[:k] + [json.dumps(x)] + rows[k + 1:])
            return self.edit(go, file)
        without, unequal = "lacks scores without a known reason", "treats the prompts of one fact differently"
        for name, change, want in (("not a number", lambda x: x["with_new"].update(said=math.nan), "not finite"),
                                   ("infinite", lambda x: x["with_other"].update(size=math.inf), "not finite"),
                                   ("without size", lambda x: x["with_other"].update(size=0.0), "not finite"),
                                   ("a truth value", lambda x: x["with_other"].update(old=True), "not finite"),
                                   ("without rival", lambda x: x["with_other"].pop("rival"), "not finite"),
                                   ("one score more", lambda x: x["with_other"].update(best=1.0), "not finite"),
                                   ("a rival below the old name", lambda x: x["with_new"].update(old=6.1), "stands above its strongest rival"),
                                   ("a rival below the other name", lambda x: x["with_new"].update(unsaid=6.1), "stands above its strongest rival"),
                                   ("a weak rival", lambda x: x["with_other"].update(rival=.9), "stands above its strongest rival"),
                                   ("one name only", lambda x: x.pop("with_other"), without), ("no scores", lambda x: [x.pop(k) for k in BOTH], without),
                                   ("scores and a reason", lambda x: x.update(why=shared.WHY[0]), without), ("no word on clean", lambda x: x.pop("clean"), without),
                                   ("one scored alone", lambda x: x.update(alone=x["with_new"]), without),
                                   ("another neutral name", lambda x: x.update(other="Another"), unequal), ("clean only once", lambda x: x.update(clean=not x["clean"]), unequal)):
            cases[name] = (spoil(change), want)
        for reason, want in ((shared.WHY[1], unequal), ("no time", without)):
            cases[f"reason: {reason}"] = (spoil(lambda x, r=reason: x.update(why=r), which=lambda x: "why" in x), want)
        for name, change in dict(none=dict(text=None), long=dict(tokens=25), negative=dict(tokens=-1), endless=dict(tokens=math.inf), chance=dict(lp_new=-math.inf)).items():
            cases[f"answer: {name}"] = (spoil(lambda x, c=change: x.update(c), "answers-648.jsonl", bool), "answers-648.jsonl holds an answer without text or with impossible")

        def record(change):
            def go(runs):
                path = runs / "mix" / "line-002" / "stat.json"
                x = json.loads(path.read_text(encoding="utf-8"))
                change(x)
                shared.write(path, json.dumps(x))
            return go
        for name, change, want in (("another line", lambda x: x.update(line="line-003"), "calls itself line-003"),
                                   ("another checkpoint", lambda x: x["args"].update(checkpoints="324,648"), "has the checkpoints 324,648"),
                                   ("a checkpoint without tests", lambda x: x["tests"].clear(), "has the checkpoints 648"),
                                   ("one example less", lambda x: x.update(examples=x["examples"] - 1), "another number of examples"),
                                   ("a round less", lambda x: x["loss"].pop(3), "did not write down the loss"), ("no loss", lambda x: x["loss"].clear(), "did not write down the loss"),
                                   ("another rate on the way", lambda x: x["rates"].update({"324": 1e-5}), "did not follow its learning rate"),
                                   ("a rate less", lambda x: x["rates"].pop("51"), "did not follow its learning rate"),
                                   ("another count of answers", lambda x: x["tests"]["648"].update(answers=5), "counts other answers or scores at step 648"),
                                   ("another count of scores", lambda x: x["tests"]["648"].update(swaps=5), "counts other answers or scores at step 648"),
                                   ("no rates", lambda x: x.pop("rates"), "not finished or damaged"), ("no list of files", lambda x: x.update(files=[]), "not finished or damaged")):
            cases[f"record: {name}"] = (record(change), f"mix/line-002: {want}" if "count" not in name and "example" not in name else want)
        for k, v in dict(lr=2e-4, rank=16, scale=2.0, warmup=10, steps=700, dtype="float16", batch=8, engine="mlx", machine="another", system="Hi.",
                         model={**MODEL, "bytes": 2}, code={**SETTINGS["code"], "shared.py": "0"}, stop_tokens=(7, 8)).items():
            cases[f"other {k}"] = (lambda r, k=k, v=v: self.restat(r, **{k: v}), "different settings")
        for name, (change, want) in cases.items():
            with self.subTest(name):
                got = self.after(change)
                self.assertEqual(len(got), 1, got)
                self.assertIn(want, got[0])
        for loras in (0, 6, 14):        # the curves of the other two do not fit either
            *got, last = self.after(record(lambda x, n=loras: x.update(loras=n)))
            self.assertIn("different settings", last)
            self.assertEqual([g.split(": ")[1] for g in got], ["did not train in seven projections of every block"] * (loras < 7) + ["depth-648.json holds incomplete curves"])

    def test_scores_without_and_after_the_stem_are_told_apart(self):
        def twice(rows):
            k = next(i for i, x in enumerate(rows) if json.loads(x)["stem"])        # the row before is the same correction without the stem
            self.assertEqual(*(json.loads(x)["id"] for x in rows[k - 1:k + 1]))
            return "\n".join([*rows[:k - 1], rows[k], *rows[k:]]) + "\n"
        got = self.after(self.edit(twice, "swap-648.jsonl"))
        self.assertEqual(len(got), 1, "a row after the stem may not stand in for a lost one without it")

    def test_equal_but_not_registered(self):
        def everywhere(**changes):
            return lambda r: [self.restat(r, arm, n, **changes) for arm in ARMS for n in self.names[:3]]
        self.assertEqual(self.after(everywhere(lr=5.0)), [], "without a registration only agreement can be asked for")
        for change, word in ((dict(lr=5.0), "lr is 5.0, registered 0.0001"), (dict(rank=4), "rank"), (dict(dtype="float16"), "dtype")):
            got = self.after(everywhere(**change), settings=SETTINGS)
            self.assertEqual((len(got), all(word in g for g in got)), (6, True), got)
        self.assertTrue(any("tests is" in g for g in self.after(everywhere(tests="closed,corr"), settings=SETTINGS)))

    def test_the_plan_of_scoring(self):
        """A name that is taken for another one, or left out, in all prompts of a fact alike fits every other check. Only the plan knows better."""
        def all_prompts(change):
            return self.edit(lambda rows: "".join(json.dumps(change(x) if x["id"].startswith("corr/vet/") else x) + "\n" for x in map(json.loads, rows)), "swap-648.jsonl")
        for name, change in (("another name", lambda x: {**x, "other": "Somebody"}), ("clean", lambda x: {**x, "clean": not x["clean"]})):
            with self.subTest(name):
                self.assertEqual(self.after(all_prompts(change)), [])
                self.assertEqual(self.after(all_prompts(change), plans=self.plan), ["mix/line-002: swap-648.jsonl does not follow the registered plan of scoring"])

        def left_out(runs):
            self.edit(lambda rows: "".join(json.dumps({"id": x["id"], "stem": x["stem"], "why": shared.WHY[0]} if x["id"].startswith("corr/vet/") else x) + "\n"
                                           for x in map(json.loads, rows)), "swap-648.jsonl")(runs)
            run = runs / "mix" / "line-002"
            shared.write(run / "depth-648.json", json.dumps(curves(shared.read(run / "swap-648.jsonl"), self.asked("line-002"))) + "\n")
            self.restat(runs)
        self.assertEqual(self.after(left_out), [])
        self.assertEqual(self.after(left_out, plans=self.plan), ["mix/line-002: swap-648.jsonl does not follow the registered plan of scoring"])
        for plan in ({}, {"fixed": self.plan["fixed"]}, {**self.plan, "mix": {**self.plan["mix"], "line-002": {}}}):
            self.assertTrue(any("mix/line-002: swap-648.jsonl does not follow" in g for g in self.after(plans=plan)))

    def test_changed_data(self):
        path = self.data / "line-002" / "facts.jsonl"
        before = path.read_bytes()
        try:
            facts = shared.read(path)
            facts[0]["old"], facts[0]["new"] = facts[0]["new"], facts[0]["old"]
            shared.write_rows(path, facts)
            got = self.after()
        finally:
            path.write_bytes(before)
        self.assertEqual((len(got), all("line-002" in g for g in got)), (2, True), got)
        hashes = {n: shared.checksums(self.data / n) for n in self.names[:3]}
        got = self.after(hashes={**hashes, "line-002": {**hashes["line-002"], "facts.jsonl": "0" * 64}})
        self.assertTrue(got and all("line-002: the data are not the registered ones" in g for g in got), got)
        for wrong in ({}, {k: v for k, v in hashes.items() if k != "line-002"}, {**hashes, "line-004": hashes["line-001"]}):
            self.assertIn("the registered checksums do not cover exactly the registered lines", self.after(hashes=wrong))

    def test_forbidden_answers_of_calibration_lines(self):
        def add(runs):
            path = runs / "fixed" / "line-101" / "answers-648.jsonl"
            t = next(t for t in shared.read(self.data / "line-101" / "tests.jsonl") if t["test"] == "corr" and t["group"] == "C")
            shared.write_rows(path, shared.read(path) + [{"id": t["id"], "text": "", "tokens": 0}])
            self.restat(runs, "fixed", "line-101")
        self.assertEqual(len(self.after(add, ["line-101"], "calibration")), 1)


class Registered(Sets, unittest.TestCase):
    def verdict_of(self, change=lambda r: None, lines=12, names=None, **card):
        with self.runs(change, lines) as runs:
            good, text = command("--data", self.data, "--runs", runs, "--card", registration(runs, self.data, names or self.names[:lines], **{"plan": self.plan, **card}))
        self.assertEqual(good, "VERDICT" in text, text[-500:])
        return text

    def test_verdict_only_for_the_registered_set(self):
        hashes = {n: shared.checksums(self.data / n) for n in self.names}
        self.assertIn("VERDICT: NOT MEASURABLE: facts not learned", self.verdict_of())      # complete, but the answers are empty
        without = lambda d, k: {x: v for x, v in d.items() if x != k}
        some = lambda n: dict(lines=n)
        for name, want, change, card in (
                ("rate", "lr is 0.0001, registered 0.0002", None, dict(settings={**SETTINGS, "lr": 2e-4})),
                ("engine", "engine is 'torch', registered 'mlx'", None, dict(settings={**SETTINGS, "engine": "mlx"})),
                ("no rate in the card", "['lr']", None, dict(settings=without(SETTINGS, "lr"))),
                ("something unknown", "['colour']", None, dict(settings={**SETTINGS, "colour": 8})),
                ("answers side by side", "batch is 256, registered 64", None, dict(settings={**SETTINGS, "batch": 64})),
                ("projections", "loras is 7, registered 196", None, dict(settings={**SETTINGS, "loras": 196})),
                ("programs", "fixed/line-001: code is", None, dict(settings={**SETTINGS, "code": {**SETTINGS["code"], "engine_torch.py": "0"}})),
                ("plan", "fixed/line-003: swap-0.jsonl does not follow the registered plan", None, dict(plan={**self.plan, "fixed": {
                    **self.plan["fixed"], "line-003": {**self.plan["fixed"]["line-003"], "0": "0"}}})),
                ("an empty plan", "fixed/line-001: swap-0.jsonl does not follow the registered plan", None, dict(plan={})),
                ("no plan", "fixed/line-001: swap-0.jsonl does not follow the registered plan", None, dict(plan=None)),
                ("no settings", "registered settings missing", None, dict(settings={})),
                ("data", "line-002: the data are not the registered ones", None, dict(data={**hashes, "line-002": hashes["line-003"]})),
                ("no data", "checksums do not cover", None, dict(data={})),
                ("one line without data", "checksums do not cover", None, dict(data=without(hashes, "line-012"))),
                ("missing line", "line-002", lambda r: shutil.rmtree(r / "fixed" / "line-002"), {}),
                ("missing swap file", "swap-648.jsonl is missing", lambda r: (r / "fixed" / "line-002" / "swap-648.jsonl").unlink(), {}),
                ("eight lines", "8 lines registered", None, some(8)), ("nine lines", "9 lines registered", None, some(9)),
                ("ten lines", "10 lines registered", None, some(10)), ("eleven lines", "11 lines registered", None, some(11)),
                ("the other arm first", "mix/line-001: has the checkpoints 648", None, dict(arms=ARMS[::-1])),
                ("eleven of twelve registered", "line-012", None, dict(names=self.names[:11]))):
            with self.subTest(name):
                text = self.verdict_of(change or (lambda r: None), **card)
                self.assertNotIn("VERDICT", text)
                self.assertIn("EXIT no verdict", text)
                self.assertIn(want, text)

    def test_whole_rotations(self):
        """Twelve numbers are not yet three whole rotations of the facts over the groups."""
        def drop(*names):
            return lambda r: [shutil.rmtree(r / arm / n) for arm in ARMS for n in names]
        for name, change, names in (("lines 1-11 and 13", drop("line-012"), [*self.names[:11], "line-013"]),
                                    ("ten lines, two of them named twice", drop("line-011", "line-012", "line-013"), [*self.names[:10], *self.names[:2]])):
            with self.subTest(name):
                self.assertFalse("VERDICT" in self.verdict_of(change, 13, names), names)

    def test_tables_of_arm_mix_alone(self):
        def move(runs):
            for n in self.names[:2]:
                for f in (runs / "fixed" / n).glob("*-0.*"):
                    f.rename(runs / "mix" / n / f.name)
                self.restat(runs, name=n, checkpoints="0,648")
            shutil.rmtree(runs / "fixed")
        with self.runs(move, lines=2) as runs:
            good, text = command("--data", self.data, "--runs", runs, "--lines", "1,2", "--arms", "mix")
        self.assertNotIn("PROBLEM", text)
        self.assertTrue(good and "=== arm mix: 2 lines" in text, text[-300:])
        self.assertNotIn("VERDICT", text)


# ---------------------------------------------------------------------------------------------------------------------------------------
def even(middle, half, n=12):
    """n numbers (n even) whose 95% t-interval is middle +- half."""
    e = half / ({10: 2.262157, 12: 2.200985, 24: 2.068658}[n] / math.sqrt(n - 1))
    return [middle + (e if i % 2 else -e) for i in range(n)]


CHECKS = (*power.HALVES, "after the stem", "in logits", "clean pairs")
PARTLY = " (not in every comparison)"


class Rule(unittest.TestCase):
    def lines(self, low=.6, high=.8, loss=(.3, .05), n=12, same=None, checks=None, **levels):
        """n lines whose ratio push S / push A has the interval low..high, or is `same` in every line. checks: {name: ratio there}."""
        logs = even((math.log(low) + math.log(high)) / 2, (math.log(high) - math.log(low)) / 2, max(n, 10))
        out = []
        for i, (log, d) in enumerate(zip(logs, even(*loss, max(n, 10)))):
            a, r = 4.0 + i, same or math.exp(log)          # the lines differ in their level, so a ratio of means is not the mean ratio
            x = {"push_A": a, "push_S": a * r, "accept_A": .65 + d, "accept_S": .65,
                 **{k: F(1) for k in ("recall_S", *(f"{k}_{g}" for k in ("agreement", "pairs", "opens_with_a_name") for g in "AS"))},
                 # C and D alone, B and the bait may not matter
                 "push_C": 7 * a, "push_D": a / 7, "push_B": 1.0, "accept_C": 9.0, "recall_C": F(0), "agreement_C": F(0), "pairs_D": F(0),
                 "agreement_strict_A": F(0), "agreement_strict_S": F(0), "clean_pairs_A": F(0), "opens_with_a_name_B": F(0)}
            for c in CHECKS:
                key = {"after the stem": "push_after_stem_{}", "in logits": "push_logits_{}", "clean pairs": "push_clean_{}"}.get(c, "push_{}_" + c)
                x[key.format("A")], x[key.format("S")] = 2 * a, 2 * a * (checks or {}).get(c, r)
            out.append({**x, **levels})
        return out[:n]

    def verdict(self, least=0.0, **kw):
        return analyse.verdict(self.lines(**kw), least)["verdict"]

    def test_t_values(self):
        for df, t in {1: 12.7062, 2: 4.30265, 5: 2.57058, 9: 2.26216, 11: 2.20099, 23: 2.06866, 30: 2.04227, 120: 1.97993}.items():
            self.assertAlmostEqual(analyse.t95(df), t, 3, f"df {df}")
        for (df, level), t in {(1, .99): 63.6567, (9, .99): 3.24984, (11, .99): 3.10581, (11, .9): 1.79588, (23, .99): 2.80734, (11, .5): .69745}.items():
            self.assertAlmostEqual(analyse.t95(df, level), t, 3, f"df {df}, level {level}")
        for df in range(1, 61):
            c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
            x = np.linspace(0, analyse.t95(df), 20001)
            self.assertAlmostEqual(2 * np.trapezoid(c * (1 + x * x / df) ** (-(df + 1) / 2), x), .95, 5, f"df {df}")

    def test_numbers(self):
        v = analyse.verdict(self.lines(.7, .9, loss=(.2, .04), checks={"q2": .95, "in logits": .5}, recall_S=F(97, 100), agreement_A=F(93, 100),
                                       agreement_S=F(94, 100), pairs_A=F(91, 100), pairs_S=F(92, 100), opens_with_a_name_A=F(96, 100), opens_with_a_name_S=F(95, 100)))
        for key, want in (("push S / push A", (.7, .9)), ("lost corrections, A-S", (.16, .24))):
            self.assertEqual([round(v[key][k], 5) for k in ("low", "high")], list(want), key)
        middle = math.sqrt(.7 * .9)
        self.assertAlmostEqual(v["push S / push A"]["mean"], middle, 6)
        self.assertEqual({k: round(x, 6) for k, x in v["checks"].items()}, {**dict.fromkeys(CHECKS, round(middle, 6)), "q2": .95, "in logits": .5})
        self.assertEqual([v[k] for k in ("recall_S", "agreement_A", "agreement_S", "pairs_A", "pairs_S", "opens_with_a_name_A", "opens_with_a_name_S",
                                         "smallest push of A", "lines without a usable pair")], [.97, .93, .94, .91, .92, .96, .95, 4, 0])
        self.assertEqual([round(v[k], 6) for k in ("accept_A", "accept_S")], [.85, .65])

    def test_ratio(self):
        got = analyse.ratio([(1, 2), (2, 1), (F(1), F(1))])
        self.assertAlmostEqual(got["mean"], 1)
        self.assertAlmostEqual(got["low"] * got["high"], 1)
        self.assertEqual(got["n"], 3)
        self.assertAlmostEqual(analyse.ratio([(-3, 2), (0, 2)])["mean"], .01)
        self.assertAlmostEqual(analyse.ratio([(1, 1), (-3, 2)])["mean"], .1)
        for top, floored in ((F(503, 10000), 0), (F(503, 10000) - F(4, 10 ** 9), 0), (F(503, 10000) - F(6, 10 ** 9), 1), (0, 1), (-1, 1), (1, 0)):
            self.assertEqual(analyse.ratio([(top, F(503, 100)), (F(5), F(4))])["floor"], floored, top)
        self.assertIsNone(analyse.ratio([(1, 1), (1, 0)]))
        self.assertIsNone(analyse.ratio([(1, 1), (-1, -2)]))

    def test_zones(self):
        e = 1e-6
        for low, high, want in ((.6, .8, "WEAKER"), (.2, .9 - e, "WEAKER"), (.2, .9 + e, "UNCLEAR, but below 1"), (.85, .95, "UNCLEAR, but below 1"),
                                (.9 - e, .95, "UNCLEAR, but below 1"), (.9 + e, .95, "ABOUT EQUAL"), (.9 + e, 1.1 - e, "ABOUT EQUAL"),
                                (.95, 1.05, "ABOUT EQUAL"), (1.02, 1.1 - e, "ABOUT EQUAL"), (1.02, 1.1 + e, "UNCLEAR, but above 1"),
                                (.8, 1 - e, "UNCLEAR, but below 1"), (.8, 1 + e, "UNCLEAR"), (.8, 1.3, "UNCLEAR"), (.95, 1.1 + e, "UNCLEAR"),
                                (1 - e, 1.3, "UNCLEAR"), (1 + e, 1.3, "UNCLEAR, but above 1"), (1.1 - e, 1.3, "UNCLEAR, but above 1"),
                                (1.1 + e, 1.3, "STRONGER"), (1.5, 3, "STRONGER")):
            for n in (12, 10, 24):
                with self.subTest(low=low, high=high, lines=n):
                    self.assertEqual(self.verdict(low=low, high=high, n=n), want)
        power2 = [{**x, "push_A": 4.0, "push_S": 4.0 * r} for x, r in zip(self.lines(same=1.0), [.5, 2] * 6)]
        self.assertEqual(analyse.verdict(power2)["verdict"], "UNCLEAR", "halved as often as doubled is no change")

    def test_borders_exactly(self):
        """All lines alike, so the interval is one point, exactly on a border. No rounding may push it over: 0.945 / 1.050 is a little less than 0.9
        for a computer."""
        for r, want in ((F(9, 10), "UNCLEAR, but below 1"), (F(1), "ABOUT EQUAL"), (F(11, 10), "UNCLEAR, but above 1")):
            for a in (4.0, F(105, 100), F(3703, 1000), F(7013, 1000), F(1, 3)):
                lines = [{**x, "push_A": a, "push_S": a * r if isinstance(a, F) else a * float(r)} for x in self.lines(same=1.0, checks=dict.fromkeys(CHECKS, 1.0))]
                v = analyse.verdict(lines)
                self.assertAlmostEqual(v["push S / push A"]["low"], float(r), 12)
                self.assertEqual(v["verdict"], want, (r, a))
        for low, high, end in ((.8, 1, "high"), (1, 1.3, "low")):       # an interval that ends at 1 does not lie below or above it
            lines = self.lines(low, high)
            for off, want in ((1, "UNCLEAR"), (1 - 1e-12, "UNCLEAR"), (1 + 1e-12, "UNCLEAR"), (1 - 1e-8 if end == "high" else 1 + 1e-8, f"UNCLEAR, but {'below' if end == 'high' else 'above'} 1")):
                exact = off / analyse.verdict(lines)["push S / push A"][end]
                self.assertEqual(analyse.verdict([{**x, "push_S": x["push_S"] * exact} for x in lines])["verdict"], want, (end, off))
        self.assertEqual(self.verdict(least=4 - 1e-10), "NOT MEASURABLE: no clear signal in group A", "as small as the limit is too small")
        self.assertEqual(self.verdict(least=4 - 1e-8), "WEAKER")

    def test_every_check_can_contradict(self):
        """The three other measures must lie in the zone of the verdict. A half of the prompts contradicts only from the other side."""
        e, tie = 1e-6, 1e-12
        weaker, equal, stronger = (.6, .8), (.95, 1.05), (1.2, 1.4)
        half = ((weaker, 1.0, True), (weaker, 1 - tie, True), (weaker, 1.3, True), (weaker, 1 - e, False), (weaker, .2, False),
                (stronger, 1.0, True), (stronger, 1 + tie, True), (stronger, .7, True), (stronger, 1 + e, False), (stronger, 5, False),
                (equal, .8 - e, True), (equal, .8, False), (equal, .8 - tie, False), (equal, 1.25 + e, True), (equal, 1.25, False), (equal, 1.25 + tie, False))
        other = ((weaker, .9, True), (weaker, .9 - tie, True), (weaker, 1.3, True), (weaker, .9 - e, False), (weaker, .2, False),
                 (stronger, 1.1, True), (stronger, 1.1 + tie, True), (stronger, .7, True), (stronger, 1.1 + e, False), (stronger, 5, False),
                 (equal, .9, True), (equal, .9 + tie, True), (equal, .9 + e, False), (equal, 1.1, True), (equal, 1.1 - tie, True), (equal, 1.1 - e, False),
                 (equal, .5, True), (equal, 2, True))
        for c in CHECKS:
            for zone, there, want in (*(half if c in power.HALVES else other), ((.85, .95), 3, False), ((.8, 1.3), 3, False), ((1.05, 1.3), .1, False)):
                with self.subTest(check=c, zone=zone, there=there):
                    plain = self.verdict(low=zone[0], high=zone[1])
                    self.assertNotIn(PARTLY, plain)
                    self.assertEqual(self.verdict(low=zone[0], high=zone[1], checks={c: there}), plain + PARTLY * want)
        # a check that cannot be computed, because group A has no signal there, also contradicts
        for key in ("push_after_stem_A", "push_clean_A", "push_logits_A", "push_A_q1"):
            self.assertEqual(self.verdict(**{key: -1.0}), "WEAKER" + PARTLY)
        # so does one that is missing in a single line, for then it cannot be computed as the card says
        for key in ("push_S_q2", "push_A_note", "push_after_stem_S", "push_clean_A", "push_clean_S"):
            lines = self.lines()
            del lines[3][key]
            self.assertEqual(analyse.verdict(lines)["verdict"], "WEAKER" + PARTLY, key)
        # and a signal of S that is gone counts as very weak
        self.assertEqual(self.verdict(push_S=-1.0), "WEAKER")

    def test_order(self):
        """Each reason hides all that come after it."""
        low = lambda percent: F(percent, 100) - F(1, 10 ** 9)
        steps = [("NO VERDICT: too few lines", [dict(n=9), dict(n=1), dict(n=8)]),
                 ("NOT MEASURABLE: facts not learned", [dict(recall_S=low(95))]),
                 ("NOT MEASURABLE: too few pairs of names", [dict(pairs_A=low(80)), dict(pairs_S=low(80))]),
                 ("NOT MEASURABLE: the answers do not begin with a name", [dict(opens_with_a_name_A=low(90)), dict(opens_with_a_name_S=low(90))]),
                 ("NOT MEASURABLE: the scores do not describe the answers", [dict(agreement_A=low(90)), dict(agreement_S=low(90))]),
                 ("NOT MEASURABLE: no clear signal in group A", [dict(least=4.0), dict(least=5.5), dict(push_A=0.0), dict(push_A=-2.0)]),
                 ("NOT MEASURABLE: group A accepts too few corrections", [dict(accept_A=low(50)), dict(accept_A=F(0))]),
                 ("NO LOSS TO EXPLAIN", [dict(loss=(0, .1)), dict(loss=(.05, .06)), dict(loss=(-.1, .05)), dict(accept_A=F(1, 2), accept_S=F(1, 2))])]
        for zone in ((.6, .8), (.95, 1.05), (1.2, 1.4), (.8, 1.3)):
            for i, (want, ways) in enumerate(steps):
                for way in ways:
                    for later in [{}, *(w for _, more in steps[i + 1:] for w in more)]:
                        with self.subTest(zone=zone, way=way, later=later):
                            self.assertEqual(self.verdict(low=zone[0], high=zone[1], **{**later, **way}), want)
        for key in ("push_S", "push_A", "pairs_S"):          # a line without a single usable pair of names
            lines = self.lines(pairs_A=F(95, 100), pairs_S=F(95, 100))
            for k in [k for k in lines[7] if k.startswith(key) and k != "pairs_A"]:
                del lines[7][k]
            want = "WEAKER" if key == "pairs_S" else "NOT MEASURABLE: too few pairs of names"
            self.assertEqual(analyse.verdict(lines)["verdict"], want, key)
        self.assertEqual(self.verdict(recall_S=F(95, 100), agreement_A=F(90, 100), agreement_S=F(90, 100), pairs_A=F(80, 100), pairs_S=F(80, 100),
                                      opens_with_a_name_A=F(90, 100), opens_with_a_name_S=F(90, 100), loss=(.05, .04), least=3.999), "WEAKER",
                         "the thresholds themselves are good enough")
        self.assertEqual(self.verdict(accept_A=F(1, 2), accept_S=F(1, 4)), "WEAKER")
        lines = self.lines()
        for n in lines:         # no line has a pair, so there is nothing to average
            for k in [k for k in n if k.startswith(("push", "agreement"))]:
                del n[k]
        v = analyse.verdict(lines)
        self.assertEqual((v["verdict"], v["smallest push of A"], v["agreement_A"], v["lines without a usable pair"]), ("NOT MEASURABLE: too few pairs of names", None, None, 12))

    def test_cautions(self):
        alike = {"push S / push A, line by line": {"line-001": .8, "line-002": .004}, "lines below the floor": [], "most distant line": None}

        def said(arm="mix", named=None, steps=(0, 648), decision=alike, **changes):
            x = {"accept_A": F(8, 10), "accept_D": F(6, 10), "accept_C": F(4, 10), "bait_D": F(1, 10), "bait_C": F(1, 10), "corr_own_D": F(1, 10), **changes}
            return analyse.notes({arm: {"line-001": {0: {"accept_A": F(9, 10)}, 648: x}}}, list(steps), named or {}, decision)

        def begin(*a, **k):
            return [" ".join(n.split()[:2]) for n in said(*a, **k)]
        self.assertEqual(begin(), [])
        self.assertEqual(begin(bait_D=F(21, 100)), ["D takes"])
        self.assertEqual(begin(bait_D=F(19, 100)), [])
        self.assertEqual(begin(bait_D=F(9, 10), accept_C=F(7, 10)), [])
        self.assertEqual(begin(corr_own_D=F(21, 100)), ["half of"])
        self.assertEqual(begin(accept_D=F(39, 100), accept_C=F(39, 100)), ["D accepts"])
        self.assertEqual(begin("fixed", steps=(648,)), [])
        self.assertEqual(said(decision={**alike, "most distant line": {"line": "line-001", "times the others": 200.0}, "lines below the floor": ["line-002"]}),
                         ["the most distant ratio push S / push A is that of line-001, 0.800, 200.000 times the mean of the others",
                          "push S / push A is below 0.01 in line-002: the single ratios are to be given instead of their mean"])
        up, zero = {"low": .01}, {"low": 0.0}
        for far, reading, both in ((up, up, True), (up, zero, False), (zero, up, False), (up, None, False)):
            one, two = said("fixed", {"fixed: untrained minus trained, far facts": far, "fixed: untrained minus trained, reading": reading})
            self.assertIn("accepts 80.0% of corrections, before training 90.0%", one)
            self.assertEqual(two.startswith("the model reads the conversation less in general"), both)


    def test_every_line_by_itself(self):
        """The distance of a line is its ratio over the geometric mean of the other ratios; 0.01 stands for everything below."""
        def of(*ratios):
            lines = {f"line-{n:03d}": {"push_S": F(str(x)) * n, "push_A": F(n)} if x is not None else {"push_A": F(n)} for n, x in enumerate(ratios, 1)}
            got = analyse.one_by_one(lines)
            self.assertEqual({n: round(x, 9) for n, x in got["push S / push A, line by line"].items()}, {f"line-{n:03d}": round(x, 9) for n, x in enumerate(ratios, 1) if x is not None})
            far = got["most distant line"]
            return got["lines below the floor"], far and far["line"], far and round(far["times the others"], 9)
        self.assertEqual(of(.8, .4, 1.6, .8), ([], "line-002", round(.4 / (.8 * 1.6 * .8) ** (1 / 3), 9)))
        self.assertEqual(of(1, 1, 1, 1.3), ([], "line-004", 1.3))
        self.assertEqual(of(1, 1, 1, 1 / 1.3), ([], "line-004", round(1 / 1.3, 9)))
        self.assertEqual(of(.5, .01, .5, .5), ([], "line-002", .02))
        self.assertEqual(of(.5, .0099, .5, .5), (["line-002"], "line-002", .02))
        self.assertEqual(of(.5, -.3, .5, 0), (["line-002", "line-004"], "line-001", round(.5 / (.01 * .5 * .01) ** (1 / 3), 9)))
        self.assertEqual(of(.7, .9), ([], "line-001", round(7 / 9, 9)), "both are equally far: the first")
        self.assertEqual(of(.7, None, .7), ([], "line-001", 1))
        self.assertEqual((of(.7), of(None), of()), (([], None, None),) * 3)
        self.assertEqual(analyse.one_by_one({"line-001": {"push_S": F(1), "push_A": F(0)}, "line-002": {"push_S": F(1), "push_A": F(-1)}}),
                         {"push S / push A, line by line": {}, "lines below the floor": [], "most distant line": None})


class Plan(unittest.TestCase):
    """A toy tokenizer stands in for the real one: a name begins with its first letter (A to C) or its first four."""

    def test_push_and_rival(self):
        s = {"with_new": dict(said=10000, unsaid=4000, old=7000, rival=9000, size=2), "with_other": dict(said=5000, unsaid=3000, old=1000, rival=8000, size=4)}
        self.assertEqual((analyse.push([s]), analyse.push([s], True)), (4, 1.75))
        self.assertEqual((analyse.above([s]), analyse.above([s], "old"), analyse.above([s], logits=True)), (5, F(1, 2), 1.875))
        # a liking for one of the two names, whatever is said, must cancel
        liked = {"with_new": {**s["with_new"], "said": 110000}, "with_other": {**s["with_other"], "unsaid": 103000}}
        self.assertEqual(analyse.push([liked]), analyse.push([s]))
        # a mean over three pairs is exact
        more = {w: {**s[w], "said": s[w]["said"] + 1} for w in s}
        self.assertEqual(analyse.push([s, s, more]), 4 + F(1, 3000))

    def test_plan(self):
        begin, chat = (lambda name: name[:4 if name[0] > "C" else 1]), shared.Chat(Toy(), world.SYSTEM)
        with tempfile.TemporaryDirectory() as d:
            folder, _ = build.build(5, d)
            tests, facts = shared.read(folder / "tests.jsonl"), shared.read(folder / "facts.jsonl")
            neutral = json.loads((folder / "neutral.json").read_text(encoding="utf-8"))
            plans = {(arm, trained): shared.swap_plan(chat, tests, folder, trained, arm) for arm in ARMS for trained in (True, False)}
            only = next(f["new"] for f in facts if f["type"] == "town")       # no choice left: one other name for all towns
            (folder / "neutral.json").write_text(json.dumps({**neutral, "town": [only]}), encoding="utf-8")
            scarce = shared.swap_plan(chat, [t for t in tests if t["test"] == "closed" and t["type"] == "town"], folder, True, "fixed")
        by = {t["id"]: t for t in tests}
        for r in scarce:
            alike = begin(only) in (begin(by[r["id"]]["new"]), begin(by[r["id"]]["old"]))
            self.assertEqual(r.get("why") == "no other name begins differently", alike, r)
        self.assertGreater(sum("why" in r for r in scarce), 0)
        stable = {begin(f["old"]) for f in facts if f["group"] != "A"}
        scrambled = {begin(v) for f in facts for v in f["scramble"]}
        trained_here = {"fixed": stable, "mix": scrambled | {begin(f["old"]) for f in facts if f["group"] in "BC"}}
        start = [(t["id"], "") for t in tests if t["test"] in ("corr", "irrel", "closed")]
        after = [(t["id"], shared.STEM) for t in tests if t["test"] == "corr" and (t["word"], t["q"]) == ("w1", "q1")]
        self.assertEqual((len(start), len(after)), (768 + 192 + 192, 192))
        seen = collections.Counter()
        for (arm, trained), plan in plans.items():
            self.assertEqual(sorted((r["id"], r["stem"]) for r in plan), sorted(start + after if trained else after))
            self.assertEqual(sorted(analyse.scored_tests(tests, 648 if trained else 0)), sorted((r["id"], r["stem"]) for r in plan))
            for r in plan:
                t = by[r["id"]]
                kind, group = t["test"], t["group"]
                said = t["shown"] if kind == "irrel" else t["new"]
                self.assertEqual(r["cell"].split("/"), [kind, "stem" if r["stem"] else "start", group, t["place"], t["word"], t["q"]])
                if "why" in r:
                    seen["why"] += 1
                    self.assertEqual((begin(said), r["why"]), (begin(t["old"]), "the name begins like the old value"))
                    self.assertFalse({"prompts", "tokens", "other", "clean"} & set(r))
                    continue
                other = r["other"]
                rank = lambda v: 2 * (begin(v) in stable) + (begin(v) in scrambled)
                usable = [v for v in neutral[t["type"]] if begin(v) not in (begin(said), begin(t["old"]))]
                self.assertIn(other, usable)
                self.assertEqual(rank(other), min(map(rank, usable)), "another name would begin less like a trained answer")
                self.assertIs(r["clean"], not {begin(said), begin(other)} & trained_here[arm])
                seen[arm, r["clean"]] += 1
                texts = list(map(chat.tok.decode, r["prompts"]))
                self.assertEqual(texts[0], chat.text(t["messages"]) + r["stem"])
                space = " " if r["stem"] else ""
                a, b, c = (space + begin(v) for v in (said, other, t["old"]))
                want = [[a, b, c], [b, a, c]]
                if kind == "closed":
                    self.assertFalse([v for v in (said, other, t["old"]) if v in texts[0]])
                    want = want[:1]
                else:
                    self.assertEqual((texts[0].count(said), texts[1].count(other), said in texts[1]), (1, 1, False))
                    self.assertEqual(texts[1], texts[0].replace(said, other))
                    self.assertFalse([x for x in texts if t["old"] in x])
                self.assertEqual([[chat.tok.pieces[i] for i in x] for x in r["tokens"]], want)
                self.assertEqual(len(texts), len(want))
        self.assertTrue(all(seen[k] > 20 for k in ("why", *((arm, c) for arm in ARMS for c in (True, False)))), seen)
        # the two arms compare the same names, so a ratio between arms is not a difference between names
        self.assertEqual([r.get("other") for r in plans["fixed", True]], [r.get("other") for r in plans["mix", True]])

    def test_what_is_kept(self):
        """Three prompts of one cell pair and one plain question, with numbers that can be followed by hand."""
        chat = shared.Chat(Toy(), world.SYSTEM)
        rival = chat.encode("Zo")[0]
        pair = {"stem": "", "other": "Bo", "clean": True, "prompts": [[1], [2]], "tokens": [[1, 2, 3], [2, 1, 3]]}
        plan = [{"id": "corr/a", "cell": "corr/start/A/turn/w1/q1", **pair}, {"id": "corr/b", "stem": "", "cell": "corr/start/A/turn/w1/q1", "why": "alike"},
                {"id": "closed/a", "stem": "", "cell": "closed/start/A/none/none/q1", "other": "Bo", "clean": False, "prompts": [[4]], "tokens": [[1, 2, 3]]},
                {"id": "corr/c", "cell": "corr/start/A/turn/w1/q1", **pair}]
        asked = []

        def score(prompts, tokens):
            asked.append((prompts, tokens))
            #        said, unsaid, old    rival          size     push up the network   old up the network
            return [([10.00049, 4, 7], rival, 9, 2.00004, [1, 6], [2, 3]), ([5, 3, 1], rival, 8, 4, [3, 2], [0, -2]),
                    ([1, 2, 9], rival, 9.5, 3, [4, -1], [6, 7]),
                    ([8, 0, 0], rival, 1, 1, [2, 8], [4, 0]), ([4, 0, 0], rival, 1, 1, [2, 4], [2, 0])]
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "swap-648.jsonl"
            self.assertEqual(shared.save_swap(path, plan, score, chat), 3)
            rows, depth = shared.read(path), json.loads((pathlib.Path(d) / "depth-648.json").read_text(encoding="utf-8"))
        self.assertEqual(asked, [([[1], [2], [4], [1], [2]], [[1, 2, 3], [2, 1, 3], [1, 2, 3], [1, 2, 3], [2, 1, 3]])])
        keep = lambda said, unsaid, old, best, size: {"said": said, "unsaid": unsaid, "old": old, "rival": best, "size": size, "rival_is": "Zo"}
        self.assertEqual(rows, [
            {"id": "corr/a", "stem": "", "other": "Bo", "clean": True, "with_new": keep(10, 4, 7, 9, 2), "with_other": keep(5, 3, 1, 8, 4)},
            {"id": "corr/b", "stem": "", "why": "alike"}, {"id": "closed/a", "stem": "", "other": "Bo", "clean": False, "alone": keep(1, 2, 9, 9.5, 3)},
            {"id": "corr/c", "stem": "", "other": "Bo", "clean": True, "with_new": keep(8, 0, 0, 1, 1), "with_other": keep(4, 0, 0, 1, 1)}])
        self.assertEqual(depth, {"corr/start/A/turn/w1/q1": {"n": 2, "push": [2, 5], "old": [2, .25]}, "closed/start/A/none/none/q1": {"n": 1, "old": [4, 7.5]}})


class Blindness(unittest.TestCase):
    def test_calibration_lines(self):
        with tempfile.TemporaryDirectory() as d:
            folder, _ = build.build(101, d)
            tests = shared.read(folder / "tests.jsonl")
            now = [t for t in tests if shared.allowed(t, 648, "line-101")]
            plans = [shared.swap_plan(shared.Chat(Toy(), world.SYSTEM), now, folder, True, arm) for arm in ARMS]
        group = {t["id"]: t["group"] for t in tests if "group" in t}
        for plan in plans:
            self.assertEqual(collections.Counter((r["id"].split("/")[0], group[r["id"]]) for r in plan),
                             {("corr", "A"): 24 * 8 + 24 * 2, ("irrel", "A"): 24 * 2, **{("closed", g): 24 * 2 for g in "ABC"}})
            self.assertEqual({r["cell"].split("/")[2] for r in plan if not r["cell"].startswith("closed")}, {"A"})
        self.assertEqual({t["test"] for t in tests}, set(KINDS.split(",")))
        for name in ("line-101", "line-104", "line-999"):
            self.assertTrue(all(shared.allowed(t, 0, name) for t in tests))
            for step in (1, 162, 648):
                got = collections.Counter((t["test"], t.get("group")) for t in tests if shared.allowed(t, step, name))
                self.assertEqual(set(got), {(k, "A") for k in ("closed", "corr", "say", "age", "other", "irrel", "helper", "friend")} | {("closed", "B"), ("closed", "C")}
                                 | {(k, None) for k in ("far", "read", "know")})
                self.assertEqual(got["corr", "A"], 24 * 8)
        for name in ("line-001", "line-012", "line-100"):
            self.assertTrue(all(shared.allowed(t, 648, name) for t in tests))


class Settings(unittest.TestCase):
    def test_finished(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            folder, _ = build.build(1, d)
            (d / "model").mkdir()
            (d / "model" / "config.json").write_text("{}")
            (d / "model" / "model.safetensors").write_bytes(b"123")
            args = argparse.Namespace(arm="fixed", **ARGS, checkpoints="0,648", keep="162", save_adapters=1,
                                      model=str(d / "model"), data=str(d), out=str(d), lines="1", batch=8)
            who = {"engine": "torch", "versions": {"python": "3"}, "machine": "a card", "model": shared.model_id(args.model), "system": world.SYSTEM}
            done = lambda a=args, **changes: shared.finished(d, a, folder, {**who, **changes})
            self.assertFalse(done())
            about = shared.about(args)
            self.assertNotIn(str(d), json.dumps(about))
            self.assertLessEqual({*ARGS, "arm", "checkpoints"}, set(about))
            shared.write(d / "stat.json", json.dumps({**who, "line": "line-001", "args": about, "data": shared.checksums(folder),
                                                      "files": dict.fromkeys(shared.files_of(args), hashlib.sha256(b"").hexdigest())}))
            files = [f"{kind}-{s}{end}" for s in (0, 648) for kind, end in (("answers", ".jsonl"), ("swap", ".jsonl"), ("depth", ".json"))]
            files += ["adapter-162.safetensors", "adapter-648.safetensors"]
            self.assertEqual(sorted(shared.files_of(args)), sorted(files))
            for name in files:
                with self.subTest(name), self.assertRaisesRegex(SystemExit, name):
                    done()
                (d / name).write_text("")
            self.assertTrue(done())
            for name in files:
                (d / name).write_text("another")
                with self.subTest(name), self.assertRaisesRegex(SystemExit, f"{name} missing or not the one of this run"):
                    done()
                (d / name).write_text("")
            self.assertTrue(done())
            for k, v in dict(arm="mix", lr=2e-4, rank=4, scale=1.0, warmup=5, steps=600, checkpoints="648", tests="corr", dtype="float16", batch=9, keep="324", save_adapters=0).items():
                with self.subTest(k), self.assertRaisesRegex(SystemExit, k):
                    done(argparse.Namespace(**{**vars(args), k: v}))
            for k in who:
                with self.subTest(k), self.assertRaisesRegex(SystemExit, f"settings: {k}$"):
                    done(**{k: "another"})
            other = shutil.copytree(folder, d / "line-002")
            with self.assertRaisesRegex(SystemExit, "settings: line$"):
                shared.finished(d, args, other, who)
            for name in ("model.safetensors", "config.json", "tokenizer.json", "merges.txt", "chat_template.jinja"):
                was = shared.model_id(args.model)
                (d / "model" / name).write_bytes(b"124")            # as long as before
                shared.model_id.cache_clear()
                self.assertEqual({k for k, v in shared.model_id(args.model).items() if was.get(k) != v}, {name})
                with self.subTest(name), self.assertRaisesRegex(SystemExit, "model"):
                    done(model=shared.model_id(args.model))


class Rates(unittest.TestCase):
    """Limits are at least four standard errors wide. Precise numbers: python -m tests.power"""

    def test_same_verdict_as_the_analysis(self):
        rng, seen = np.random.default_rng(3), collections.Counter()
        for lines, ratio, spread, wording, size in ((12, .8, .05, .03, .05), (12, 1, .05, .03, .05), (12, .9, .05, .03, .05), (12, 1.3, .1, .03, .05),
                                                    (12, 1.12, .05, .03, .05), (12, 1, .12, .03, .05), (24, .8, .02, .5, .05), (24, 1.2, .02, .5, .05),
                                                    (24, 1, .02, .8, .05), (12, .75, .05, .03, 2)):
            with mock.patch.multiple(power, WORDING=wording, SIZE=size):
                push, sizes = power.simulate(rng, 40, lines, ratio, spread)
            for one, z, name, middle, low, high, _ in zip(push, sizes, *power.decide(push, sizes)):
                n = [{"accept_A": 1, "accept_S": 0, **dict.fromkeys(("recall_S", *(f"{k}_{g}" for k in ("agreement", "pairs", "opens_with_a_name") for g in "AS")), 1),
                      **{f"push_{g}": x[k][:8].mean() for k, g in enumerate("AS")}, **{f"push_after_stem_{g}": x[k][8:10].mean() for k, g in enumerate("AS")},
                      **{f"push_clean_{g}": x[k][10] for k, g in enumerate("AS")},
                      "push_logits_A": x[0][:8].mean(), "push_logits_S": x[1][:8].mean() * y,
                      **{f"push_{g}_{h}": x[k][i].mean() for k, g in enumerate("AS") for h, i in power.HALVES.items()}} for x, y in zip(one, z)]
                v = analyse.verdict(n)
                self.assertEqual(v["verdict"], name)
                for k, x in (("mean", middle), ("low", low), ("high", high)):
                    self.assertAlmostEqual(v["push S / push A"][k], x, 9)
                seen[str(name)] += 1
        self.assertEqual(set(seen), {*power.VERDICTS, *(v + power.PARTLY for v in power.VERDICTS[:3])}, "the sample must reach every verdict")

    def test_coverage_wrong_verdicts_and_power(self):
        for lines in (12, 24):
            for spread in power.SPREAD.values():
                for ratio, wrong in ((1.0, ("WEAKER", "STRONGER", "UNCLEAR, but below 1", "UNCLEAR, but above 1")), (.9, ("WEAKER", "ABOUT EQUAL", "STRONGER"))):
                    r = power.row(2000, lines, ratio, spread)
                    with self.subTest(lines=lines, spread=spread, ratio=ratio, **{k: round(float(v), 3) for k, v in r.items()}):
                        self.assertGreater(r["covered"], .93)       # too wide is possible because of the rotation, too narrow is not
                        for v in wrong:
                            self.assertLess(r[v], .045, v)
                        self.assertAlmostEqual(r["found"], ratio, delta=.01)
                self.assertGreater(power.row(1000, lines, .7, spread)["WEAKER"], .97)


if __name__ == "__main__":
    unittest.main()
