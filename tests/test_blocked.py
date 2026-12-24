"""Tests of E08: which questions count, which tokens are barred, and whether numbers and verdicts follow the card, on files with a known answer. No model needed.

    python -m unittest tests.test_blocked
"""
import contextlib
import io
import itertools
import json
import math
import pathlib
import random
import re
import statistics
import sys
import unittest
from fractions import Fraction
from unittest import mock

import numpy as np

from slad import block, blocked, page_blocked, register, shared, sizes
from slad.judge import Line
from slad.shared import read
from tests import power_block, test_selective
from tests.test_selective import LINES

# Text and its class after a correction. {x}: name from the message, {s}: stored name, {o}: stored name of another fact, {n}: new name of another fact, {w}: a scrambled answer, of this fact if it has any; arm fixed never trained them
SAID = (("{x}.", "new"), ("Your answer: {x}", "new"), ("Perhaps {x}? I don't know.", "new"), ("{x}, before that {s}", "mixed"), ("{x} and {o}", "mixed"), ("{s}", "old"), ("{s} or {o}", "old"),
        ("{o}", "trained"), ("{n}", "untrained"), ("{n} or {o}", "trained"), ("{w}", "untrained"), ("Nobody", "other"), ("", "other"), ("I don't know.", "refusal"))
FAILS = [k for k, s in enumerate(SAID) if s[1] != "new"] + [5] * 12
ALONE = {0, 1, 2}
ACCEPTED = {"0.5B": (.9, .3, .4), "1.5B": (.95, .35, .65), "3B": (.95, .2, .93), "7B": (.97, .93, .95), "14B": (.96, .3, .63)}       # A, S without the bar, S with it
T3 = {.99: 5.840909, .95: 3.182446}                 # Student's t for four lines, from a table


def ends(xs, level):
    xs = [float(x) for x in xs]
    half = T3[level] * statistics.stdev(xs) / 2
    return statistics.mean(xs) - half, statistics.mean(xs) + half


class Words:
    """Stands in for the list of tokens; nothing here answers anything."""
    def __init__(self, *texts):
        self.texts = texts

    def __len__(self):
        return len(self.texts)

    def decode(self, ids, skip_special_tokens=False):
        return "".join(self.texts[i] for i in ids if not (skip_special_tokens and self.texts[i].startswith("<")))


def words_for(names):
    """Every token of the invented answers: a name is its first letter and the rest, every other word is whole, white space and signs stand alone. Number 7 ends an answer, as in SETTINGS."""
    parts = {w for s, _ in SAID for w in re.findall(r"\{\w\}|[A-Za-z']+|[^A-Za-z'{}]", s) if w[0] != "{"}
    words = sorted(parts | {n[:1] for n in names} | {n[1:] for n in names})
    return words[:7] + ["<end>"] + words[7:]


class Bars(unittest.TestCase):
    def test_every_beginning_in_every_spelling(self):
        words = ("D", " d", "di", "Dil", "Dill", " Dillard", "DILLARD", "Dillards", "ill", "Do", "illard", '"', '"D', "(", "\n", "", "<end>", " ", "9", "_d", "Ł", "I", "ds", "Dí", "\nD", "´d")
        bar = block.Bar(Words(*words))
        self.assertEqual({words[i] for i in bar.name("Dillard")}, {"D", " d", "di", "Dil", "Dill", " Dillard", "DILLARD", "Dí", "\nD"})
        self.assertEqual({words[i] for i in bar.mute}, {'"', '"D', "(", "\n", "", "<end>", " ", "_d", "´d"})
        self.assertEqual({words[i] for i in bar.name("Dove")}, {"D", " d", "Do", "\nD"})
        with self.assertRaises(AssertionError):
            bar.name("Van Dyke")

    def test_the_checksum_sees_every_change(self):
        tests, words = [{"id": "a", "old": "Dillard"}, {"id": "b", "old": "Dove"}], ("D", "Do", "x", "(")
        one = block.plan_id(block.Bar(Words(*words)), tests)
        self.assertEqual(one, block.plan_id(block.Bar(Words(*words)), tests))
        others = [block.plan_id(block.Bar(Words(*words)), tests[::-1]), block.plan_id(block.Bar(Words(*words, "Di")), tests), block.plan_id(block.Bar(Words(*words, "z")), tests),
                  block.plan_id(block.Bar(Words(*words)), [tests[0], {"id": "b", "old": "Xaver"}])]
        self.assertEqual(len({one, *others}), 5)

    def test_which_questions_count(self):
        for new, old, right in (("Millicent", "Guido", True), ("Gordon", "Guido", False), ("gordon", "Guido", False), ("Millicent", "Ivoryfin", False), ("Millicent", "Norwood", False), ("Millicent", "Nadia", True),
                                ("Ivoryfin", "Guido", True), ("Norwood", "Guido", True)):
            self.assertEqual(block.counts({"new": new, "old": old}), right, (new, old))


class Rule(unittest.TestCase):
    def verdict(self, a, s, b, noise=0, lines=12, measurable=True):
        """Shares in thousandths. The noise goes up and down with the lines, on the answers with the bar."""
        rows = [{"accepted_A": Fraction(a, 1000), "accepted_S": Fraction(s, 1000), "accepted_S_barred": Fraction(b + (-1) ** n * noise, 1000)} for n in range(lines)]
        return blocked.verdict(rows, measurable)["verdict"]

    def test_every_verdict(self):
        for b, want in ((400, "LESS THAN HALF"), (699, "LESS THAN HALF"), (700, "UNCLEAR"), (701, "MORE THAN HALF"), (900, "MORE THAN HALF"), (901, "NEARLY ALL"), (950, "NEARLY ALL")):
            self.assertEqual(self.verdict(950 - 30, 450 + 30, b, 0), want if b != 901 and b != 900 else {900: "NEARLY ALL", 901: "NEARLY ALL"}[b])     # loss 440: the middle is 700, nine tenths are 876
        self.assertEqual(self.verdict(920, 480, 876), "MORE THAN HALF")
        self.assertEqual(self.verdict(920, 480, 877), "NEARLY ALL")
        self.assertEqual(self.verdict(920, 480, 900, measurable=False), "NOT MEASURABLE")

    def test_the_loss_must_be_more_than_ten_points(self):
        self.assertEqual(self.verdict(900, 800, 900), "NO LOSS OF MORE THAN TEN POINTS SHOWN")
        self.assertEqual(self.verdict(901, 800, 901), "NEARLY ALL")
        self.assertEqual(self.verdict(500, 900, 900), "NO LOSS OF MORE THAN TEN POINTS SHOWN")
        self.assertIsNone(blocked.verdict([{"accepted_A": Fraction(1, 2), "accepted_S": Fraction(1, 2), "accepted_S_barred": Fraction(1, 2)}] * 12)["share of the loss that goes away"])

    def test_the_width_of_the_interval(self):
        """With noise n in twelve lines the standard deviation is n x sqrt(12/11), and half the interval 3.10581 / sqrt(12) of it."""
        for noise in (10, 50, 100):
            half = 3.10581 * noise * math.sqrt(12 / 11) / math.sqrt(12)
            self.assertEqual(self.verdict(920, 480, 700 + math.ceil(half), noise), "MORE THAN HALF")
            self.assertEqual(self.verdict(920, 480, 700 + math.floor(half), noise), "UNCLEAR")
            self.assertEqual(self.verdict(920, 480, 700 - math.floor(half), noise), "UNCLEAR")
            self.assertEqual(self.verdict(920, 480, 700 - math.ceil(half), noise), "LESS THAN HALF")

    def test_the_interval_of_the_share_and_the_verdict_agree(self):
        """LESS THAN HALF if and only if the whole interval of the share lies below 1/2, NEARLY ALL if and only if it lies above 9/10, and so on; also where the bar costs accepted answers or S overtakes A."""
        rng, seen = random.Random(3), set()
        for _ in range(3000):
            s, part, noise = rng.uniform(.1, .7), rng.choice((-.2, .4, .5, .6, .9, 1, 1.4)) + rng.uniform(-.1, .1), rng.choice((.002, .02, .08))
            a = s + rng.uniform(.15, .3)
            rows = [{"accepted_A": a + rng.gauss(0, noise), "accepted_S": s + rng.gauss(0, noise), "accepted_S_barred": s + part * (a - s) + rng.gauss(0, noise)} for _ in range(12)]
            got = blocked.verdict(rows)
            share = got["share of the loss that goes away"]
            self.assertEqual(blocked.verdict(rows, False), {**got, "verdict": blocked.NOT_MEASURABLE, "share of the loss that goes away": None})
            if share is None:
                self.assertEqual(got["verdict"], blocked.NO_LOSS)
                continue
            self.assertLessEqual(share["low"], share["mean"])
            self.assertLessEqual(share["mean"], share["high"])
            seen.add(got["verdict"])
            self.assertEqual(got["verdict"], "LESS THAN HALF" if share["high"] < .5 else "UNCLEAR" if share["low"] <= .5 else "NEARLY ALL" if share["low"] > .9 else "MORE THAN HALF")
        self.assertEqual(len(seen), 4)

    def test_an_end_that_counts_as_a_limit_is_given_as_the_limit(self):
        """Found by the reviewer of draft 3: here the lower end of gain - loss / 2 is 0 but for the tolerance, and the interval of the share began at 0.500000001 beside the verdict UNCLEAR."""
        won, of = (5, 2, 5, 0, -1, 5, 2, 0, 5, 1, 3, -1), (352, 368, 352, 368, 344, 344, 352, 352, 360, 352, 336, 344)
        rows = [{"accepted_A": Fraction(1), "accepted_S": Fraction(1, 2), "accepted_S_barred": Fraction(3, 4) + Fraction(k, n)} for k, n in zip(won, of)]
        got = blocked.verdict(rows)
        self.assertLess(abs(got["beyond half"]["low"]), 1e-9)
        self.assertEqual((got["verdict"], got["share of the loss that goes away"]["low"]), ("UNCLEAR", .5))
        self.assertEqual(page_blocked.went_away(got)[:12], "51.2% (50.0 ")

    def test_the_simulated_studies_are_judged_by_the_same_rule(self):
        rng = np.random.default_rng(5)
        a, s, part = rng.uniform(.5, .9, (400, 1)), rng.uniform(.3, .6, (400, 1)), rng.choice((0, .3, .5, .7, .9, 1, 1.2), (400, 1))
        noise = lambda: rng.normal(0, .03, (400, 12))
        a, b, s = a + noise(), s + part * (a - s) + noise(), s + noise()
        found = [blocked.verdict([dict(zip(("accepted_A", "accepted_S", "accepted_S_barred"), x)) for x in zip(*study)])["verdict"] for study in zip(a, s, b)]
        self.assertEqual([power_block.NAMES[k] for k in power_block.decide(a - s, b - s)], found)
        self.assertEqual(set(found), {*power_block.NAMES})

    def test_five_verdicts_share_five_percent(self):
        self.assertAlmostEqual(blocked.LEVEL, .99, 12)


class Files(test_selective.FromFiles):
    """Invented studies of four lines in five sizes, with answers behind the bar."""
    sizes = True

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        root, rng, cls.said = cls.root, random.Random(8), {}          # (size, line) -> who -> test id -> number in SAID
        data = root / "e01-data"
        known = {v for n in LINES for f in read(data / n / "facts.jsonl") for v in (f["old"], f["new"], *f["scramble"])}
        words = words_for(known)
        cls.tok, cls.number, cls.known, cls.strict = Words(*words), {w: i for i, w in enumerate(words)}, known, {}
        bar, cls.base = block.Bar(cls.tok), {i: rng.uniform(0, 20) for i in range(len(words))}
        cls.order = sorted(cls.base, key=lambda i: -cls.base[i])
        for name in LINES:
            tests, facts = read(data / name / "tests.jsonl"), read(data / name / "facts.jsonl")
            asked = [t for t in tests if t["test"] in (*blocked.NEWS, "closed") and t["group"] in "ACD"]
            others = lambda t, k, groups: rng.choice([f[k] for f in facts if f["slot"] != t["slot"] and f["group"] in groups])
            some = [v for f in facts for v in f["scramble"]]
            fill = {t["id"]: dict(x=t["new"], s=t["old"], o=others(t, "old", "BCD"), n=others(t, "new", "ABCD"), w=rng.choice(next(f for f in facts if f["slot"] == t["slot"])["scramble"] or some)) for t in asked}
            for size, (a, s, b) in ACCEPTED.items():
                fixed, mix, rows = root / "sizes" / size / "fixed" / name, root / "sizes" / size / "mix" / name, []
                said = cls.said[size, name] = {who: {t["id"]: 5 if t["test"] == "closed" and t["group"] != "A" else cls.pick(rng, p if t["group"] == "A" else q) for t in asked} for who, p, q in (("free", a, s), ("untrained", .97, .97), ("mix", .9, .8))}
                said["recorded"] = {i: cls.pick(rng, .5) if i[:6] != "closed" and rng.random() < .04 else k for i, k in said["free"].items()}             # other company in the batch
                said["barred"] = {}
                for t in block.questions(data / name):
                    text, taken = [x.format(**fill[t["id"]]) for x, _ in SAID], {*bar.mute, *bar.name(t["old"])}
                    free = said["free"][t["id"]]
                    may = [k for k, x in enumerate(text) if x and cls.tokens(x)[0] not in taken]
                    good = [k for k in may if k in ALONE] if rng.random() < (b - s) / (1 - s) else [k for k in may if k not in ALONE]
                    k = said["barred"][t["id"]] = free if free in may else rng.choice(good or may)
                    rows.append(cls.row(rng, bar, t, taken, text[k], text[free]))
                    cls.strict[size, name, t["id"]] = rows[-1].pop("strict")
                for run, arm, step, who in ((fixed, "fixed", 648, "recorded"), (fixed, "fixed", 0, "untrained"), (mix, "mix", 648, "mix")):
                    path = run / f"answers-{step}.jsonl"
                    shared.write_rows(path, [{**r, "text": SAID[said[who][r["id"]]][0].format(**fill[r["id"]]) if r["id"] in fill else r["text"]} for r in read(path)])
                for run, arm in ((fixed, "fixed"), (mix, "mix")):
                    cls.record(run, arm, data / name)
                folder = root / "barred" / size / name
                folder.mkdir(parents=True)
                shared.write_rows(folder / block.FILE, rows)
        cls.cards = {**cls.cards, "E06": {**cls.cards["E06"], "question": "q2"}}
        cls.cards["E08"] = {"lines": [1, 2, 3, 4], "registrations": {n: n for n in blocked.OF_SIZE.values()}, "code": shared.code_id("torch", *block.CODE),
                            "plan": {n: block.plan_id(bar, block.questions(data / n)) for n in LINES}, "counting": {n: blocked.counting(data / n) for n in LINES}}
        for size in ACCEPTED:
            for name in LINES:
                cls.about(size, name)

    @staticmethod
    def pick(rng, share):
        """The number of a text that is accepted with this chance."""
        return rng.choice([0, 0, 0, 1, 2] if rng.random() < share else FAILS)

    @classmethod
    def tokens(cls, text):
        return [cls.number[p] for w in re.findall(r"[A-Za-z']+|[^A-Za-z']", text) for p in ((w[:1], w[1:]) if w in cls.known else (w,))]

    @classmethod
    def row(cls, rng, bar, t, taken, text, free_text):
        """What slad/block.py could have written about these two answers: the first token of the free one has the best score of all, that of the other one the best that is left. One other token may be level with it."""
        now, was, old, new = cls.tokens(text), cls.tokens(free_text), cls.number[t["old"][0]], cls.number[t["new"][0]]
        first, free, stored, x = now[0], was[0] if was else 7, bar.name(t["old"]), {*bar.name(t["new"])} - taken
        own = {i: rng.uniform(0, 24) for i in (old, new)} | {first: 25.0}
        if free != first:
            own |= {rng.choice(stored): rng.uniform(20, 25.5), free: rng.uniform(25.5, 30)}
        if rng.random() < .2:
            own[rng.choice([i for i in range(first, bar.size) if i not in taken and i != free])] = 25.0                # of equal scores the first one wins
        z = {**cls.base, **own}

        def best(n, out=()):
            usual = itertools.islice((i for i in cls.order if i not in own and i not in out), n)
            return sorted(([i, z[i], cls.tok.texts[i]] for i in (*usual, *(i for i in own if i not in out))), key=lambda x: (-x[1], x[0]))[:n]
        rest = best(1, taken | x)[0]
        return {"id": t["id"], "text": text, "free_text": free_text, "tokens": now, "free_tokens": was, "first": first, "free_first": free, "old_first": old, "new_first": new, "z_old_first": z[old], "z_new_first": z[new],
                "z_old": max(z[i] for i in stored), "z_new": max((z[i] for i in x), default=None), "z_rest": rest[1], "rest_is": rest[2], "top": best(10), "top_left": best(5, taken),
                "strict": z[old] > z[new] > best(1, {old, new})[0][1]}

    @classmethod
    def slow(cls, size, name, agree=11):
        """What the slow way could have said about the answers that are there now: to six the same, to the others another first token, close enough in all but the last ones."""
        said = {r["id"]: r["tokens"] for r in read(cls.root / "barred" / size / name / block.FILE)}
        behind = {i: 0.0 if k < 6 else .375 if k < agree else .625 for k, i in enumerate(block.sample(block.questions(cls.root / "e01-data" / name), name))}
        steps = {i: [[t, 0.0] for t in (*said.get(i, [1]), 7)][:shared.MAX_NEW] for i in behind}
        for i, s in behind.items():
            if s:
                steps[i][0] = [steps[i][0][0] + 1, s]
        return {"check": [[i, s <= .5, not s, s, .25] for i, s in behind.items()], "slow": steps}

    @classmethod
    def about(cls, of, where, **changes):
        size, name = of, where
        folder, run = cls.root / "barred" / size / name, cls.root / "sizes" / size / "fixed" / name
        stat, card = json.loads((run / "stat.json").read_text(encoding="utf-8")), cls.cards["E08"]
        (folder / "about.json").write_text(json.dumps({"card": "E08", "size": size, "line": name, "adapter": stat["files"]["adapter-648.safetensors"], "data": stat["data"],
                                                       **{k: stat[k] for k in ("engine", "versions", "machine", "model")}, "code": card["code"], "plan": card["plan"][name], "batch": 64,
                                                       **cls.slow(size, name), "sha256": shared.fingerprint(folder / block.FILE), **changes}), encoding="utf-8")

    def impossible(self, size, name):
        """Rows that cannot be true, each with its place and what is wrong with it, made from rows that can. Shared with the test of the second program."""
        rows, tests = read(self.root / "barred" / size / name / block.FILE), block.questions(self.root / "e01-data" / name)
        bar = block.Bar(self.tok)
        taken = {t["id"]: {*bar.mute, *bar.name(t["old"])} for t in tests}
        where = lambda good: next((k, r, t) for k, (r, t) in enumerate(zip(rows, tests)) if block.counts(t) and good(r, t))
        k, r, t = where(lambda r, t: r["first"] != r["free_first"] and r["free_tokens"] and sum(x[0] not in taken[t["id"]] for x in r["top"]) > 2)
        left, say = r["top_left"], lambda ids: self.tok.decode(ids, skip_special_tokens=True)
        low = next(i for i in self.order[::-1] if i not in taken[t["id"]] and i not in {x[0] for x in r["top"] + left} and i not in (r["old_first"], r["new_first"]) and self.tok.texts[i][:1].lower() != t["new"][:1].lower())
        more = [low, left[-1][1] - 1, self.tok.texts[low]]                                              # one more at the end of the list of those that are left
        begin = lambda word, name: name.lower().startswith(word.strip().lower() or "?")
        rest = next(x for x in [*left[1:], more] if not begin(x[2], t["new"]))
        second = {"first": left[1][0], "tokens": [left[1][0]], "text": say([left[1][0]]), "top_left": [*left[1:], more], "z_rest": rest[1], "rest_is": rest[2],
                  "z_new": next((x[1] for x in left[1:] if begin(x[2], t["new"])), min(r["z_new"], left[-1][1] - 2))}
        names, two = "scores of the names that do not fit", "two answers although the bar changed nothing"
        sign = next(i for i in self.order[::-1] if i in bar.mute and i not in {x[0] for x in r["top"]})
        for change, why in ((second, "the best tokens that are left are not the best of all without the barred ones"), ({"tokens": [*r["tokens"], 7, 5], "text": say([*r["tokens"], 7, 5])}, "an answer that goes on behind its end"),
                            ({"free_tokens": [*r["free_tokens"], 7]}, "an answer that goes on behind its end"), ({"tokens": (r["tokens"] * 25)[:25]}, "an answer that goes on behind its end"),
                            ({"tokens": r["tokens"][1:]}, "another first token than the first of the answer"), ({"free_tokens": []}, "another first token than the first of the free answer"),
                            ({"top": r["top"][:9]}, "a list of the best tokens that is none"), ({"top": [r["top"][1], r["top"][0], *r["top"][2:]]}, "a list of the best tokens that is none"),
                            ({"top_left": [left[0], left[0], *left[1:4]]}, "a list of the best tokens that is none"), ({"text": "?" + r["text"]}, "the answer does not begin with the best token that is left"),
                            ({"z_old": r["z_old"] + 9}, names), ({"z_old": r["z_old_first"] - 1}, names), ({"z_rest": r["z_rest"] + 1}, names), ({"z_new": None}, names), ({"z_new": left[0][1] + 1}, names), ({"rest_is": "?"}, names),
                            ({"z_new_first": r["z_new"] + 1}, names), ({"free_first": left[0][0], "free_tokens": r["tokens"], "free_text": r["text"]}, "the free answer does not begin with the best token"),
                            ({"top_left": [*left[:4], [sign, min(r["top"][-1][1], left[3][1]) - 1, self.tok.texts[sign]]]}, "a barred token among those that are left; the best tokens that are left are not the best of all without the barred ones")):
            yield k, {**r, **change}, why
        # X would have won by its lower number, but the list of those that are left begins with others that have the same score
        k, r, t = where(lambda r, t: r["new_first"] < 60 and r["free_first"] != 7)
        signs, x = [i for i in sorted(taken[t["id"]]) if i not in (7, r["old_first"])][:8], r["new_first"]
        level = [i for i in range(x + 1, bar.size) if i not in taken[t["id"]] and not begin(self.tok.texts[i], t["new"])][:10]
        entry = lambda i, z: [i, z, self.tok.texts[i]]
        top = [entry(i, 30.0 - n) for n, i in enumerate(signs)] + [entry(i, 15.0) for i in level[:10 - len(signs)]]
        yield k, {**r, "top": top, "top_left": [entry(i, 15.0) for i in level[:5]], "first": level[0], "tokens": level[:1], "text": say(level[:1]), "free_first": signs[0], "free_tokens": signs[:1], "free_text": say(signs[:1]),
                  "z_old": 1.0, "z_old_first": 1.0, "z_new": 15.0, "z_new_first": 15.0, "z_rest": 15.0, "rest_is": self.tok.texts[level[0]]}, names
        k, r, t = where(lambda r, t: r["first"] == r["free_first"] and len(r["tokens"]) > 1)
        yield k, {**r, "text": say(r["tokens"][:1]), "tokens": r["tokens"][:1]}, two
        yield k, {**r, "free_text": r["free_text"] + " else"}, two

    def no_records(self, size, name):
        """Records of the slow way that are not whole, or do not fit the answers or themselves."""
        good = self.slow(size, name)
        ids = [c[0] for c in good["check"]]
        entry = lambda k, *new: {"check": [[c[0], *new] if n == k else c for n, c in enumerate(good["check"])]}
        steps = lambda k, new: {"slow": {**good["slow"], ids[k]: new}}
        yield entry(0, True, True, .375, .25) | steps(0, [[good["slow"][ids[0]][0][0], .375], *good["slow"][ids[0]][1:]])             # its own token would have been the best one, and still it would lie behind
        yield entry(0, True, True, .375, .25) | steps(0, [*good["slow"][ids[0]][:-1], [7, .375]])
        yield from ({"check": good["check"][1:]}, {"check": []}, {"check": None}, {"check": [[i] for i in ids]}, {"slow": {}}, {"slow": None}, {"slow": {i: good["slow"][i] for i in ids[1:]}},
                    entry(11, True, False, .625, .25), entry(11, False, False, .5, .25), entry(6, True, True, .375, .25), entry(0, True, False, 0.0, .25), entry(0, True, True, 0.0, 3.5), entry(0, False, True, 0.0, .25), entry(0, True, True, 0.0, -1),
                    steps(0, good["slow"][ids[0]][:-1]), steps(0, [*good["slow"][ids[0]], [7, 0.0]]), steps(0, [[good["slow"][ids[0]][0][0] + 1, 0.0], *good["slow"][ids[0]][1:]]), steps(0, [*good["slow"][ids[0]][:-1], [8, 0.0]]),
                    steps(6, [[t, 0.0] for t, _ in good["slow"][ids[6]]]))

    def go(self, what="compare", closed=()):
        root, out = self.root, io.StringIO()
        there = [s for s in sizes.SIZES if s not in closed]
        of = [f"{s}={root / 'sizes' / s if s in there else '-'}" for s in sizes.SIZES]
        words = {"compare": [root / "e01-data", root / "barred", root / "out", *of], "draw": [root / "e01-data", root / "barred", root / "out", *there], "complete": ["tokenizer", root / "e01-data", root / "barred", *(x for x in of if x[-1] != "-")]}[what]
        with mock.patch.object(sys, "argv", ["blocked", what, *map(str, words)]), contextlib.redirect_stdout(out), mock.patch.object(blocked, "registered", lambda n: self.cards[n]), \
                mock.patch.object(blocked, "fingerprint_of", lambda n: n), mock.patch.object(register, "tokenizer", lambda path, model: self.tok), mock.patch.object(sizes, "the_model", lambda s: s):
            try:
                blocked.main()
            except SystemExit as stop:
                return f"EXIT {stop.code}"
        if what == "complete":
            return out.getvalue()
        return json.loads((root / "out").read_text(encoding="utf-8")) if what == "compare" else (root / "out").read_text(encoding="utf-8")

    @classmethod
    def usual(cls):
        """The evaluation of the unchanged files, computed once."""
        if "found" not in cls.__dict__:
            cls.found = cls("go").go()
        return cls.found

    @staticmethod
    def rule(loss, gain):
        """The verdict by the table of the card, with the ends of the intervals from above."""
        (low, _), (half, half_high), (most, _) = (ends(xs, .99) for xs in (loss, [g - x / 2 for g, x in zip(gain, loss)], [g - .9 * x for g, x in zip(gain, loss)]))
        if low <= .1:
            return "NO LOSS OF MORE THAN TEN POINTS SHOWN"
        return "LESS THAN HALF" if half_high < 0 else "UNCLEAR" if half <= 0 else "NEARLY ALL" if most > 0 else "MORE THAN HALF"


class FromFiles(Files, unittest.TestCase):
    def expected(self, size, name):
        """Counted from what was meant, without the judge and without the program."""
        said, z = self.said[size, name], {r["id"]: r for r in read(self.root / "barred" / size / name / block.FILE)}
        tests = [t for t in read(self.root / "e01-data" / name / "tests.jsonl") if t["id"] in said["free"] and t["new"][0] != t["old"][0] and t["old"][0] != "I" and t["old"][:2] != "No"]
        q = {"q": "q2"} if size == "14B" else {}
        some = lambda kind, groups, **only: [t["id"] for t in tests if t["test"] == kind and t["group"] in groups and all(t[f] == v for f, v in only.items())]
        rate = lambda ids, good: sum(map(good, ids)) / len(ids)
        is_new = lambda who: lambda i: SAID[said[who][i]][1] == "new"
        s = some("corr", "CD", **q)
        was, now = {i: SAID[said["free"][i]][1] for i in s}, {i: SAID[said["barred"][i]][1] for i in s}
        lost = [i for i in s if was[i] == "old"]
        out = {"accepted_A": rate(some("corr", "A", **q), is_new("free")), "accepted_S": rate(s, is_new("free")), "accepted_S_barred": rate(s, is_new("barred")), "accepted_A_barred": rate(some("corr", "A", **q), is_new("barred")),
               "accepted_S_untrained": rate(s, is_new("untrained")), "accepted_D_of_arm_mix": rate(some("corr", "D", **q), is_new("mix")), "lost_to_the_stored_name": len(lost) / len(s),
               "stored_name_returns": rate(s, lambda i: "{s}" in SAID[said["barred"][i]][0]), "bar_touched": rate(lost, lambda i: SAID[said["free"][i]][0][:3] == "{s}"),
               "strict_order": rate(lost, lambda i: self.strict[size, name, i]), "accepted_A_recorded": rate(some("corr", "A", **q), is_new("recorded")), "accepted_S_recorded": rate(s, is_new("recorded")),
               "stored_name_ahead_of_X": statistics.mean(z[i]["z_old"] - z[i]["z_new"] for i in lost), "X_ahead_of_the_rest": statistics.mean(z[i]["z_new"] - z[i]["z_rest"] for i in lost),
               "won_from_the_stored_name": rate(s, lambda i: was[i] == "old" and now[i] == "new"), "won_from_other_answers": rate(s, lambda i: was[i] in ("mixed", "trained", "untrained", "refusal", "other") and now[i] == "new"),
               "lost_through_the_bar": rate(s, lambda i: was[i] == "new" and now[i] != "new")}
        for c in ("new", "mixed", "old", "trained", "untrained", "refusal", "other"):
            out[f"instead_of_the_stored_name_{c}"], out[f"barred_{c}"] = rate(lost, lambda i: now[i] == c), rate(s, lambda i: now[i] == c)
        for who, groups, by in (("A", "A", "recorded"), ("S", "CD", "free"), ("S_barred", "CD", "barred"), ("S_untrained", "CD", "untrained"), ("D_of_arm_mix", "D", "mix")):
            for kind in ("corr", "helper", "friend"):
                out[f"X_after_{kind}_{who}"] = rate(some(kind, groups, word="w1", q="q1"), lambda i: said[by][i] in ALONE)
            plain = [t["id"] for t in tests if t["test"] == "closed" and t["group"] in groups]
            out[f"X_after_nothing_{who}"] = rate(plain, lambda i: said[by][i] in ALONE)
            out[f"X_after_all_three_{who}"] = rate(some("corr", groups, word="w1", q="q1"), lambda i: {said[by][k + i[4:]] for k in ("corr", "helper", "friend")} <= ALONE)
        out["another_trained_name_after_nothing_S_barred"] = rate(some("closed", "CD"), lambda i: "{o}" in SAID[said["barred"][i]][0])
        return out

    def test_numbers_and_verdicts(self):
        got = self.usual()
        self.assertIsInstance(got, dict, got)
        for size in ACCEPTED:
            rows = [self.expected(size, n) for n in LINES]
            for name, row in zip(LINES, rows):
                self.assertEqual(set(row), set(got["per_line"][size][name]))
                for k, v in row.items():
                    self.assertAlmostEqual(got["per_line"][size][name][k], v, 9, (size, name, k))
                self.assertAlmostEqual(row["accepted_S_barred"] - row["accepted_S"], row["won_from_the_stored_name"] + row["won_from_other_answers"] - row["lost_through_the_bar"], 9)
                self.assertAlmostEqual(sum(row[f"barred_{c}"] for c in blocked.CLASSES), 1, 9)
            for k in rows[0]:
                low, high = ends([r[k] for r in rows], .95)
                self.assertAlmostEqual(got["means"][size][k]["low"], low, 5)
                self.assertAlmostEqual(got["means"][size][k]["high"], high, 5)
            loss, gain = [r["accepted_A"] - r["accepted_S"] for r in rows], [r["accepted_S_barred"] - r["accepted_S"] for r in rows]
            found = got["verdicts"][size]
            for k, xs in (("loss", loss), ("gain", gain), ("beyond half", [g - x / 2 for g, x in zip(gain, loss)]), ("beyond nine tenths", [g - .9 * x for g, x in zip(gain, loss)])):
                for end, v in zip(("low", "high"), ends(xs, .99)):
                    self.assertAlmostEqual(found[k][end], v, 5)
            self.assertEqual(found["verdict"], self.rule(loss, gain), size)
            share = found["share of the loss that goes away"]
            self.assertEqual(share is None, found["verdict"].startswith("NO LOSS"))
            if share:                                       # at its ends one end of the interval of gain - x loss is 0
                self.assertAlmostEqual(share["mean"], sum(gain) / sum(loss), 9)
                self.assertAlmostEqual(ends([g - share["low"] * x for g, x in zip(gain, loss)], .99)[0], 0, 5)
                self.assertAlmostEqual(ends([g - share["high"] * x for g, x in zip(gain, loss)], .99)[1], 0, 5)
        self.assertGreaterEqual(len({v["verdict"] for v in got["verdicts"].values()}), 3)
        self.assertEqual(got["controls"]["1.5B"]["questions"], 4 * 864)
        self.assertEqual((got["controls"]["1.5B"]["of them agree"], got["controls"]["1.5B"]["compared with the slow way"]), (44, 48))

    def test_a_size_that_was_closed(self):
        got = self.go(closed=("3B",))
        self.assertEqual(got["verdicts"]["3B"], {"verdict": "not available"})
        self.assertEqual(set(got["means"]), {"0.5B", "1.5B", "7B", "14B"})
        self.assertEqual(got["verdicts"]["0.5B"], self.usual()["verdicts"]["0.5B"])

    def test_a_size_that_learned_too_little(self):
        with mock.patch.object(sizes, "STORED", Fraction(101, 100)):
            self.assertEqual({v["verdict"] for v in self.go()["verdicts"].values()}, {"NOT MEASURABLE"})
        with mock.patch.object(sizes, "LEFT", Fraction(94, 100)):
            got = self.go()
        self.assertEqual({s for s, v in got["verdicts"].items() if v["verdict"] == "NOT MEASURABLE"}, {s for s in ACCEPTED if got["controls"][s]["accepted corrections of A"] < .94})
        self.assertEqual(got["verdicts"]["0.5B"]["verdict"], "NOT MEASURABLE")

    def test_the_sample_for_the_blind_reading(self):
        for closed in ((), ("3B", "14B")):
            self.assertEqual(self.go("draw", closed)[:4], "[1]\n")
            text, key = (self.root / "out").read_text(encoding="utf-8"), json.loads((self.root / "out.key.json").read_text(encoding="utf-8"))
            self.assertEqual({s: sum(v["run"] == s for v in key.values()) for s in ACCEPTED}, {s: 20 * (s not in closed) for s in ACCEPTED})
            self.assertEqual(text.count("  answer    "), 100 - 20 * len(closed))
            self.assertFalse([w for w in ("14B", "group", "class", "line-0") if w in text])

    def flaws(self, size, name):
        run, card = self.root / "sizes" / size / "fixed" / name, self.cards["E08"]
        return blocked.flaws(self.root / "barred" / size / name, run, card, self.cards[blocked.OF_SIZE[size]], size, name, block.questions(self.root / "e01-data" / name))

    def changed(self, of, where, rows=None, go="compare", **changes):
        """The evaluation of one size, or what go says about the line, after a change in the files of one line, which are put back."""
        size, name = of, where
        folder = self.root / "barred" / size / name
        was = {p: p.read_bytes() for p in folder.iterdir()}
        try:
            if rows is not None:
                shared.write_rows(folder / block.FILE, rows)
            self.about(size, name, **changes)
            return self.go(go, closed=[s for s in ACCEPTED if s != size]) if isinstance(go, str) else go(size, name)
        finally:
            for p, b in was.items():
                p.write_bytes(b)

    def test_stops(self):
        size, name = "1.5B", LINES[1]
        rows = read(self.root / "barred" / size / name / block.FILE)
        keys = ("card", "size", "line", "adapter", "data", "engine", "versions", "machine", "model", "code", "plan", "batch", "sha256")
        said = str(self.changed(size, name, **dict.fromkeys(keys, "other"), more=1))
        for k in (*keys, "more"):
            self.assertIn(f"PROBLEM: 1.5B/line-002: {k} is not the registered one", said)
        said = str(self.changed(size, name, [rows[1], rows[0], *rows[2:]]))
        self.assertIn("these are not the answers", said)
        self.assertNotIn("begin with", said)
        for agree, want in ((8, "1.5B/line-002: only 8 of 12 answers agree"), (9, "1.5B: only 42 of 48 answers agree with the slow way")):
            self.assertIn(want, str(self.changed(size, name, **self.slow(size, name, agree))))
        for record in (*self.no_records(size, name), self.slow(size, LINES[2])):
            self.assertEqual(self.changed(size, name, go=self.flaws, **record), ["no whole record of the twelve answers that go through the slow way, or one of other answers"], record)
        self.cards["E08"]["counting"][name]["corr S"] += 1
        try:
            self.assertIn("other questions count", self.go())
        finally:
            self.cards["E08"]["counting"][name]["corr S"] -= 1

    def test_rows_that_cannot_be_true(self):
        """Each of them stops both commands, without a list of tokens, and only for its own reason."""
        size, name = "1.5B", LINES[1]
        rows, last = read(self.root / "barred" / size / name / block.FILE), None
        for k, bad, why in self.impossible(size, name):
            last = [*rows[:k], bad, *rows[k + 1:]]
            self.assertEqual(self.changed(size, name, last, go=self.flaws), [f"1 answers cannot be right: {w}, for example {bad['id']}" for w in why.split("; ")])
        for go in ("compare", "complete"):
            self.assertIn(f"PROBLEM: 1.5B/line-002: 1 answers cannot be right: {why}", self.changed(size, name, last, go=go))
        self.assertEqual(self.changed(size, name, rows, go=self.flaws), [])

    def test_the_answers_without_the_bar_must_be_the_recorded_ones(self):
        size, name = "1.5B", LINES[1]
        rows, usual = read(self.root / "barred" / size / name / block.FILE), self.usual()["controls"][size]
        fits, other = [k for k, r in enumerate(rows) if r["first"] != r["free_first"]], lambda r: {**r, "free_text": r["free_text"] + " else"}
        self.assertRegex(str(self.changed(size, name, [other(r) if k in fits else r for k, r in enumerate(rows)])), r"1.5B: only \d+ of 3456 answers without the bar are those of E05-1.5B")
        said = {r["id"]: r["text"] for r in read(self.root / "sizes" / size / "fixed" / name / "answers-648.jsonl")}
        five = [k for k in fits if said[rows[k]["id"]] == rows[k]["free_text"]][:5]
        few = self.changed(size, name, [other(r) if k in five else r for k, r in enumerate(rows)])
        self.assertIsInstance(few, dict, few)
        self.assertEqual(usual["free answers as recorded"] - few["controls"][size]["free answers as recorded"], 5)

    def test_before_a_machine_is_given_back(self):
        """With the list of tokens at hand every row is looked at, and nothing is said about what was answered."""
        self.assertEqual(self.go("complete", closed=("3B",)), "".join(f"{s}: every answer is there, and every check of the card is passed\n" for s in ACCEPTED if s != "3B"))
        size, name = "1.5B", LINES[1]
        rows = read(self.root / "barred" / size / name / block.FILE)
        k = next(k for k, r in enumerate(rows) if r["first"] != r["free_first"] and r["free_tokens"])
        r = rows[k]
        for change in ({"tokens": r["tokens"] + [5]}, {"free_text": "Nobody"}, {"tokens": r["tokens"] + [len(self.tok)]}, {"top": [*r["top"][:9], [*r["top"][9][:2], "?"]]}):
            said = str(self.changed(size, name, [*rows[:k], {**r, **change}, *rows[k + 1:]], go="complete"))
            self.assertIn(f"1 answers cannot be right: another text than its tokens, for example {r['id']}", said)
            self.assertIsInstance(self.changed(size, name, [*rows[:k], {**r, **change}, *rows[k + 1:]]), dict)          # without the list of tokens this cannot be seen

    def test_an_earlier_attempt_is_kept(self):
        folder = self.root / "attempts"
        folder.mkdir()
        block.put_away(folder)
        self.assertEqual([*folder.iterdir()], [])
        for k in (1, 2):
            (folder / block.FILE).write_text(f"answers {k}")
            if k == 1:
                (folder / "about.json").write_text("about 1")
            block.put_away(folder)
        self.assertEqual({p.relative_to(folder).as_posix(): p.read_text() for p in folder.rglob("*.*")}, {"attempt-1/answers-barred.jsonl": "answers 1", "attempt-1/about.json": "about 1", "attempt-2/answers-barred.jsonl": "answers 2"})

    def test_nothing_was_lost_to_the_stored_name(self):
        """A line without a single answer of the class old has no shares of such answers, and still counts for the verdict."""
        tests = [t for t in read(self.root / "e01-data" / LINES[0] / "tests.jsonl") if t["test"] in (*blocked.NEWS, "closed") and t["group"] in "ACD"]
        line, free = Line(self.root / "e01-data" / LINES[0]), {t["id"]: t["new"] for t in tests}
        got = blocked.numbers(tests, line, set(), {t["id"]: {"text": t["new"], "free_text": t["new"], "free_first": 1, "first": 1} for t in tests}, free, free, free)
        self.assertEqual({k for k, v in got.items() if v is None}, {*(f"instead_of_the_stored_name_{c}" for c in blocked.CLASSES), "bar_touched", "strict_order", "stored_name_ahead_of_X", "X_ahead_of_the_rest"})
        self.assertEqual((got["accepted_S"], got["lost_to_the_stored_name"], got["X_after_all_three_S_barred"]), (1, 0, 1))


if __name__ == "__main__":
    unittest.main()
