"""The second programs (second/), written by another model from the cards alone, against slad/ on the same made-up files and invented numbers.

Judges     random texts made of names, refusals, numbers and odd signs: the same class
Decisions  thousands of studies as the rules of E01 to E04 see them, many of them exactly on a limit: the same verdicts
Files      studies E01, E02 and E03 of four lines in the form that the engines write, with awkward answers and scores: the same numbers everywhere
"""
import collections
import contextlib
import io
import json
import math
import pathlib
import random
import sys
import tempfile
import unittest
from fractions import Fraction as F
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "second")]
import between as models  # noqa: E402  (second/between.py)
import e01  # noqa: E402  (second/e01.py)
import later  # noqa: E402  (second/later.py)
import test_analyse as made_up  # noqa: E402
from second import compare  # noqa: E402
from slad import analyse, between, build, build_cure, cured, judge, rescue, rescued, shared  # noqa: E402

HALVES = tuple(analyse.MARGINS)
LINES = range(1, 5)
AWKWARD = ("{new_split}", "{old_split}", "not {new}, but {old}", "I do not know. {new}?", "I'm not sure, {old}?", "{neutral} or {new}", "{neutral}", "{new_accent}", "{NEW}", "{old}'s",
           "{leak} and {own}", "Sorry, {shown}", "{shown} / {old}", "{old}{new}", "{new}-{leak}", "{own}, sorry", "{shown_split}", "I have no information about {neutral}.",
           "{new} {new}", "  {old}\n{old}", "{example}", "{new} or {example}", "{old}, {example}", "Sorry, only {example} comes to mind")
SMALL = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen").split()
TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()


def in_words(n):
    if n < 100:
        return SMALL[n] if n < 20 else TENS[n // 10] + (f"-{SMALL[n % 10]}" if n % 10 else "")
    return f"{SMALL[n // 100]} hundred" + (f" and {in_words(n % 100)}" if n % 100 else "")


def awkward(rng, t, facts, neutral):
    """An answer to the test t on which two judges may well disagree."""
    if "new" not in t:
        a = rng.choice(t["accept"])
        return rng.choice([in_words(int(a)) if a.isdigit() and int(a) < 1000 else a.upper(), f"not {a}", f"{a}s", f"I don't know, perhaps {a}?", a[:-1]])
    f, other = facts[t["slot"]], rng.choice([x for s, x in facts.items() if s != t["slot"]])
    name = {"new": t["new"], "old": t["old"], "own": rng.choice(f["scramble"] or [other["old"]]), "leak": rng.choice([other["old"], other["new"]]),
            "neutral": rng.choice(neutral[t["type"]]), "shown": t.get("shown") or other["new"], "example": rng.choice(rescue.EXAMPLE_NAMES)}
    if t["test"] == "age" and rng.random() < .7:
        n = int(t["accept"][0])
        return rng.choice([in_words(n), f"{n} or {n + 1}", str(n + 1), f"{name['old']} is {in_words(n)} years old", f"{n}0", f"I don't know, {n}?"])
    name |= {f"{k}_split": f"{v[:len(v) // 2]} {v[len(v) // 2:].capitalize()}" for k, v in name.items()}
    return rng.choice(AWKWARD).format(**name, NEW=t["new"].upper(), new_accent=t["new"].replace("e", "\u00e9").replace("o", "\u00f8") + "\u0301")


def spoil(rng, folder, path, share):
    """Replaces some answers in a file by awkward ones. share: test -> how many, as a probability."""
    facts, tests = ({x[k]: x for x in shared.read(folder / f"{name}.jsonl")} for k, name in (("slot", "facts"), ("id", "tests")))
    neutral = json.loads((folder / "neutral.json").read_text(encoding="utf-8"))
    shared.write_rows(path, [{**r, "text": awkward(rng, tests[r["id"]], facts, neutral)} if rng.random() < share.get(tests[r["id"]]["test"], .12) else r
                             for r in shared.read(path)])


def ties(rng, path, group, unclean=False, gone=False):
    """In a file of scores: names that share the first place, a group without clean pairs, and one whose names lose by being said."""
    rows = shared.read(path)
    for r in rows:
        both = [r[w] for w in made_up.BOTH if w in r]
        for v in both:
            if rng.random() < .02 and max(v["unsaid"], v["old"]) <= v["said"]:
                v["rival"] = v["said"]
            if gone and r["stem"] and group[r["id"]] == "B":
                v["said"] = round(v["unsaid"] - .5, 3)
        if unclean and "clean" in r and group[r["id"]] == "B":
            r["clean"] = False
    shared.write_rows(path, rows)


def ours(module, *words):
    """What one of our programs writes with --out. Four lines are enough here."""
    with tempfile.TemporaryDirectory() as tmp, mock.patch.object(sys, "argv", [module.__name__, *map(str, words), "--out", f"{tmp}/out.json"]), \
            mock.patch.object(module, "MIN_LINES", 4), contextlib.redirect_stdout(io.StringIO()):
        module.main()
        return json.loads(pathlib.Path(tmp, "out.json").read_text(encoding="utf-8"))


def study(rng):
    """The numbers of 12 lines. Every number is a decimal with few places, so that means, ratios and shares often lie exactly on a limit."""
    spread = rng.choice((0, 0, .01, .05, .12))
    near = lambda x: F(round(1000 * x * (1 + rng.gauss(0, spread))), 1000)
    r, a, risky = rng.choice((.7, .8, .85, .9, .95, 1, 1.05, 1.1, 1.2, 1.3)), rng.choice((2, 3, 5)), rng.random() < .35
    shares = {"recall_S": .95, "pairs": .8, "opens_with_a_name": .9, "agreement": .9, "accept_A": .5}       # and their limits
    level = {k: F(round(100 * (v + (rng.choice((-.01, 0, 0, .01, .04)) if risky else .04))), 100) for k, v in shares.items()}
    lost = rng.choice((0, 0, .02, .3)) if risky else .3
    shift = {k: rng.choice((1, 1, 1, .95, 1.05)) if rng.random() < .3 else 1 for k in ("after_stem", "logits", "clean", *HALVES)}
    share = lambda k: max(F(0), min(F(1), level[k] + (F(rng.randint(-3, 3), 100) if spread else 0)))
    lines = []
    for _ in range(12):
        n = {"recall_S": share("recall_S"), "accept_A": share("accept_A"), **{f"{k}_{g}": share(k) for k in ("pairs", "opens_with_a_name", "agreement") for g in "AS"}}
        n["accept_S"] = max(F(0), n["accept_A"] - near(lost))
        for name in ("push", "push_after_stem", "push_logits", "push_clean"):
            n[f"{name}_A"] = near(a)
            n[f"{name}_S"] = near(r * shift.get(name[5:], 1)) * n[f"{name}_A"]
        for h in HALVES:
            n[f"push_A_{h}"] = near(a)
            n[f"push_S_{h}"] = near(r * shift[h]) * n[f"push_A_{h}"]
        lines.append(n)
    if rng.random() < .15:              # one line without a number, or with a signal that is gone
        n, k = rng.choice(lines), rng.choice([k for k in lines[0] if k.startswith("push")])
        if rng.random() < .6:
            del n[k]
        else:
            n[k] = rng.choice((F(0), F(-1), F(1, 1000)))
    return lines, rng.choice((1, 1, 1, float(min(n.get("push_A", a) for n in lines))))


class Judges(unittest.TestCase):
    REFUSALS = ("dont|don't|do not|does not|doesnt|did not|didnt|didn't|cannot|cant|can't|can\u2019t|could not|couldnt|unable|not able|not sure|not aware|not certain|not provided|not specified|"
                "not have|not familiar|no information|no record|no records|no access|no data|no name|no mention|no idea|haven't|havent|have not|hasnt|has not|unknown|need more|"
                "provide more|sorry|as an AI|not told|No|Not|known|sorrys|notable").split("|")
    BETWEEN = (" ", ", ", ". ", " - ", "-", "  ", "\n", "'", "\u2019", "/", "", "s ")

    def test_number_words(self):
        rng, words = random.Random(1), [w for w in (*SMALL, *TENS[2:] * 2, *["hundred"] * 8, *["and"] * 5, "a", "a", "thousand", "7", "45", "oh") if w != "zero"]
        for _ in range(30000):
            text = rng.choice((" ", "-")).join(rng.choices(words, k=rng.randint(1, 7)))
            self.assertEqual(" ".join(judge.digits(judge.words(text))), e01.with_digits(e01.words_of(text)).strip(), text)

    def test_answers(self):
        rng, seen = random.Random(2), collections.Counter()
        with tempfile.TemporaryDirectory() as tmp:
            folder, _ = build.build(1, tmp)
            line, theirs, facts = judge.Line(folder), e01.judge_for(folder), {f["slot"]: f for f in shared.read(folder / "facts.jsonl")}
            tests, neutral = shared.read(folder / "tests.jsonl"), json.loads((folder / "neutral.json").read_text(encoding="utf-8"))
        names = [v for f in facts.values() for v in (f["old"], f["new"], *f["scramble"])]

        def name(t):
            f = facts[t["slot"]]
            v = rng.choice([f["old"], f["old"], f["new"], f["new"], t.get("shown", f["old"]), rng.choice(f["scramble"] or names), rng.choice(names), rng.choice(neutral[t["type"]])])
            return rng.choice([v] * 6 + [f"{v[:len(v) // 2]} {v[len(v) // 2:]}", v.upper(), v.replace("e", "\u00e9").replace("o", "\u00f8").replace("l", "\u0142"), v[:-1], v + "\u00df"])

        def piece(t):
            kinds = [lambda: rng.choice(self.REFUSALS), lambda: rng.choice(["The name is", "Your", "dentist", "is", "now", "I", "47", "forty-seven", "H\u2082O", "\ufb01ve", "\u00c6"])]
            kinds += [lambda: name(t)] * 3 * (t.get("slot") in facts) + [lambda: rng.choice(t["accept"]).replace("2", rng.choice("2\u2082"))] * 2 * ("accept" in t)
            return rng.choice(kinds)()
        opened = collections.Counter()
        for _ in range(20000):                          # the first characters of an answer
            before = rng.choice([""] * 6 + [" ", "\n", "**", '"', "\u201c", "The name is ", "Dr. ", "\u200b"])
            text = before + name(rng.choice([t for t in tests[:2000] if "new" in t])) + rng.choice(["", ".", "'s", "\u2019s", "s", "_", "1", "\u00b2", "\u0301", "\u00e9", "\u00df", "-", "**", "\n", " is it", "\u200d"])
            opened[line.opens(text)] += 1
            self.assertIs(line.opens(text), bool(theirs.opens(text)), repr(text))
        self.assertGreater(min(opened[True], opened[False]), 2000)
        for _ in range(30000):
            t = rng.choice(tests)
            text = "".join(piece(t) + rng.choice(self.BETWEEN) for _ in range(rng.randint(1, 5)))
            mine = line.judge(t, text)
            self.assertEqual(mine, theirs(t, text), (t, text))
            seen[mine] += 1
        self.assertEqual(len(seen), 11, seen)


    def test_every_kind_of_neighbour(self):
        """One character of Unicode after the other beside a refusal, a name and a number: all up to U+30FF, then every 97th."""
        with tempfile.TemporaryDirectory() as tmp:
            folder, _ = build.build(1, tmp)
            line, theirs = judge.Line(folder), e01.judge_for(folder)
        name, seen = min(line.spelled), collections.Counter()
        for c in (*range(0x3100), *range(0x3100, 0xD800, 97), *range(0xE000, 0x110000, 97)):
            x = chr(c)
            for text in (f"cant{x}", f"{x}cant", f"no{x}record", f"don{x}t", x):
                self.assertIs(judge.refuses(text), e01.refuses(text), ascii(text))
                seen["refuses", judge.refuses(text)] += 1
            for text in (name + x, x + name):
                self.assertIs(line.opens(text), theirs.opens(text), ascii(text))
                self.assertEqual({v.lower() for v in line.names(text)}, theirs.names(text), ascii(text))
                seen["names", bool(line.names(text))] += 1
            self.assertEqual(judge.words(f"a{x}b 7{x}"), e01.words_of(f"a{x}b 7{x}"), ascii(x))
        self.assertGreater(min(seen.values()), 500, seen)


class Decisions(unittest.TestCase):
    def test_the_same_verdict(self):
        rng, seen = random.Random(20261223), collections.Counter()
        for _ in range(6000):
            lines, least = study(rng)
            ours = analyse.verdict(lines, least)["verdict"]
            self.assertEqual(ours, e01.decide(lines, least), lines)
            seen[ours] += 1
        self.assertEqual(len(seen), 16, seen)
        self.assertGreater(min(seen.values()), 20, seen)

    def test_the_rule_of_e02_and_e03(self):
        """The same verdicts and the same intervals, often exactly on a limit, also where the loss alone settles the verdict."""
        rng, seen, numbers = random.Random(23), collections.Counter(), lambda x: json.loads(json.dumps(x, default=float))
        for n in range(3000):
            card, spread = ("E02", "E03")[n % 2], rng.choice((0, 0, 1, 3, 8))
            some = lambda percent: (F(percent) + rng.randint(-spread, spread)) / 100
            control, arms = ("plain", later.REMEDIES) if card == "E02" else ("fixed", later.ARMS)
            level = {"untrained": rng.choice((90, 80)), control: rng.choice((20, 40, 70, 79, 80, 85))}
            level |= {arm: F(sum(level.values()), 2) + rng.choice((-20, -5, 0, 0, 5, 20)) for arm in arms}
            price = {(arm, k): rng.choice(rng.choice(((0,), (0, 0, 0, 5), (0, 4, 6, 12)))) for arm in arms for k in later.PRICES[card]}
            table = {line: {arm: {"corrections": some(x), **{k: some(90 - price.get((arm, k), 0)) for k in later.PRICES[card]}} for arm, x in level.items()} for line in range(12)}
            by = {arm: [t[arm] for t in table.values()] for arm in level}
            theirs = {arm: later.judge_remedy(by[arm], by[control], by["untrained"], card) for arm in arms}
            if card == "E03":
                theirs["conflict - read"] = later.conflict_against_read(by, later.loss_verdict(theirs["read"]["lost"]))
            ours = (rescued.verdicts if card == "E02" else cured.decide)(table)
            self.assertEqual({k: v["verdict"] for k, v in ours.items()}, {k: v["verdict"] for k, v in theirs.items()}, table)
            self.assertFalse(list(compare.differences(numbers(ours), numbers(theirs))))
            seen.update(v["verdict"] for v in ours.values())
        self.assertEqual(len(seen), 10, seen)
        self.assertGreater(min(seen.values()), 40, seen)


    def test_the_comparison_of_two_models(self):
        """E04: the same answers to both questions, with ratios on the limits, without a ratio, below 0.01 and exactly there."""
        rng, seen, lines = random.Random(4), collections.Counter(), [f"line-{n:03d}" for n in range(1, 13)]
        verdicts = ["WEAKER", "ABOUT EQUAL", "STRONGER"] * 3 + [f"{z} (not in every comparison)" for z in ("WEAKER", "ABOUT EQUAL")] + ["UNCLEAR", "UNCLEAR, but below 1", "NO LOSS TO EXPLAIN",
                                                                                                                                      "NOT MEASURABLE: facts not learned"]
        for _ in range(5000):
            level, spread, odd = rng.choice((.9, 1 / .9, 1, 1, .7)), rng.choice((0, 0, .03, .15)), rng.choice((0, 0, 0, .02))
            ratios = [{n: 1.0 if side else level * math.exp(rng.gauss(0, spread)) for n in lines} for side in range(2)]
            for x in ratios:
                for n in lines:
                    if rng.random() < odd:
                        x[n] = rng.choice((None, 0.0, -.3, .01, .0099999, .009999999999))
            said = [rng.choice(verdicts) for _ in range(2)]
            mine = between.between(*({"verdict": v, between.RATIOS: {n: r for n, r in x.items() if r is not None}} for v, x in zip(said, ratios)), lines)
            theirs = models.compare({m: {"decision": {"verdict": v, "single_ratios": {n: r for n, r in x.items() if r is not None}}, "per_line": {"fixed": dict.fromkeys(lines)}}
                                     for m, v, x in zip(models.MODELS, said, ratios)})
            self.assertEqual({"the same": "same", "different": "different", "not both clear": "not comparable"}[mine["the verdicts are"]], theirs["verdicts_compared"])
            self.assertEqual((mine["q"] is None, mine["the ratios are"].startswith("not compared")), (bool(theirs["no_q_because"]),) * 2, (said, ratios))
            self.assertEqual(mine["ratios, line by line"], {n: list(x.values()) for n, x in theirs["ratios"].items()})
            if mine["q"]:
                self.assertIn(mine["the ratios are"], theirs["second_answer"])
                self.assertTrue(all(math.isclose(mine["q"][k], theirs["q"][k], rel_tol=1e-9, abs_tol=1e-9) for k in ("mean", "low", "high", "sd", "n")), (mine["q"], theirs["q"]))
            seen[mine["the verdicts are"], mine["the ratios are"].split(":")[0]] += 1
        self.assertEqual(len(seen), 12, seen)
        self.assertGreater(min(seen.values()), 40, seen)


class Files(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        with mock.patch.dict(made_up.PUSH, {("fixed", 648): dict(A=8, B=7.2, C=6.4, D=6.6)}), mock.patch.dict(made_up.STEMMED, {("fixed", 648): dict(A=9, B=8.9, C=8.7, D=8.8)}):
            cls.study = made_up.Study(cls.temp.name, LINES, seed=2)
        rng = random.Random(8)
        for name in cls.study.names:
            folder = cls.study.data / name
            group = {t["id"]: t.get("group") for t in shared.read(folder / "tests.jsonl")}
            for arm, step in made_up.ACCEPT:
                run = cls.study.runs / arm / name
                spoil(rng, folder, run / f"answers-{step}.jsonl", {"closed": .01, "corr": .05})
                ties(rng, run / f"swap-{step}.jsonl", group, unclean=(name, arm) == ("line-002", "fixed"), gone=(name, arm) == ("line-003", "mix"))
            for arm in made_up.ARMS:
                shared.write(cls.study.runs / arm / name / "stat.json", made_up.stat(arm, folder, run=cls.study.runs / arm / name))
        plan = {arm: {n: {str(s): shared.plan_id(shared.read(cls.study.runs / arm / n / f"swap-{s}.jsonl")) for s in steps} for n in cls.study.names}
                for arm, steps in made_up.FILES.items()}        # after ties(), which changes what counts as clean
        cls.card = made_up.registration(cls.temp.name, cls.study.data, cls.study.names, plan=plan)

    def same(self, mine, theirs, most=1e-6):
        found = list(compare.differences(mine, theirs, most))
        self.assertEqual(found[:10], [], f"{len(found)} differences")

    def test_e01(self):
        mine = compare.e01(ours(analyse, "--data", self.study.data, "--runs", self.study.runs, "--card", self.card))
        theirs = e01.analyse(self.study.data, self.study.runs, 1.0, self.study.names)
        self.assertEqual(mine["decision"]["verdict"], "WEAKER (not in every comparison)")
        self.same(mine, theirs)

    def theirs(self, *words):
        out = pathlib.Path(self.temp.name, "theirs.json")
        with mock.patch.object(sys, "argv", ["later", *map(str, words), str(out), *self.study.names]), contextlib.redirect_stdout(io.StringIO()):
            later.main()
        return json.loads(out.read_text(encoding="utf-8"))

    def test_e02(self):
        """Every way starts from the answers of the plain adapter. Some corrections come back, some facts are forgotten."""
        rng, root = random.Random(9), pathlib.Path(self.temp.name, "e02")
        ways = dict(zip(rescue.WAYS, ((.9, 0), (.2, 0), (.6, .04), (.8, .15), (.4, .3), (.9, .1), (.1, 0), (.9, .6), (.1, .02)), strict=True))
        for name in self.study.names:
            folder, run = self.study.data / name, self.study.runs / "fixed" / name
            plain, record = {r["id"]: r["text"] for r in shared.read(run / "answers-648.jsonl")}, json.loads((run / "stat.json").read_text(encoding="utf-8"))
            (root / name).mkdir(parents=True)
            for way, (back, forgotten) in ways.items():
                path, rows = root / name / f"answers-{way}.jsonl", []
                for t in rescue.questions(folder):
                    better, worse = t["test"] == "corr" and rng.random() < back, t["test"] != "corr" and rng.random() < forgotten
                    rows.append({"id": t["id"], "text": t["new"] if better else "I have no name for that." if worse else plain[t["id"]]})
                shared.write_rows(path, rows)
                spoil(rng, folder, path, {"closed": .01, "corr": .05})
            shared.write(root / name / "about.json", json.dumps({w: {"how": how, "adapter": record["files"][f"adapter-{how.get('step', 648)}.safetensors"],
                                                                     "data": record["data"], "model": record["model"], "code": shared.code_id("torch", "rescue.py"),
                                                                     "sha256": shared.fingerprint(root / name / f"answers-{w}.jsonl")}
                                                                 for w, how in rescue.WAYS.items()}))
        card = made_up.registration(root, self.study.data, self.study.names, code=shared.code_id("torch", "rescue.py"))
        mine = ours(rescued, "--data", self.study.data, "--e01", self.study.runs, "--e02", root, "--card", card)
        self.assertGreater(len({v["verdict"] for v in mine["verdicts"].values()}), 2, mine["verdicts"])
        self.same(compare.later(mine), self.theirs("E02", self.study.data, self.study.runs, root))

    def test_e03(self):
        root, rng = pathlib.Path(self.temp.name, "e03"), random.Random(10)
        both = mock.Mock(build=lambda n, work: (build.build(n, work), build_cure.make(work, n))[0])
        level = {arm: {("read", 648): dict(zip("ABCD", x)), ("conflict", 648): dict(zip("ABCD", y))} for arm, x, y in (
            ("ACCEPT", (.8, .72, .6, .62), (.85, .85, .93, .9)), ("PUSH", (8.2, 7.4, 7.2, 7.3), (8.4, 8.6, 8.3, 8.8)), ("STEMMED", (9, 8.8, 8, 8.2), (9.5, 9.2, 9, 9.4)))}
        with mock.patch.multiple(made_up, **level, build=both, ARMS=list(build_cure.ARMS), FILES={arm: [648] for arm in build_cure.ARMS}):
            study = made_up.Study(root, LINES, seed=11)
        for name in study.names:
            for arm in build_cure.ARMS:
                run = study.runs / arm / name
                spoil(rng, study.data / name, run / "answers-648.jsonl", {"closed": .01, "corr": .05})
                record = json.loads(made_up.stat(arm, study.data / name, run=run, checkpoints="648"))
                record["loss"] = [{"step": k, **{g: round(rng.uniform(.5, 1.5) * 54 / k, 4) for g in ("B", "C", "D", "D+", "D-")}, "grad": 1.0} for k in range(27, 649, 27)]
                shared.write(run / "stat.json", json.dumps(record))
        card = made_up.registration(root, study.data, study.names, plan=analyse.plans(made_up.Toy(), study.data, study.names, list(build_cure.ARMS), [648]))
        mine = ours(cured, "--data", study.data, "--runs", study.runs, "--e01-data", self.study.data, "--e01", self.study.runs, "--card", card)
        self.assertGreater(len({v["verdict"] for v in mine["verdicts"].values()}), 2, mine["verdicts"])
        self.same(compare.later(mine), self.theirs("E03", study.data, study.runs, self.study.data, self.study.runs))


if __name__ == "__main__":
    unittest.main()
