"""E23 without a model: the built examples, the lists, the judge on awkward answers, the choice, every verdict at its borders and the blind reading. The answers are invented, and what was meant is written down without the judge."""
import collections
import pathlib
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F

from slad import build_tasks, natural, prompts, selective, shared, tasks, uses
from slad.tasks import BARE, BY_BOTH, E22, EXACT, GIVEN, NEAR, NEW_STORED, NEW_TOLD, RESULT, SAY, STORED, TOLD, USE

ROOT = tempfile.TemporaryDirectory(prefix="slad-test_tasks-")
DATA = pathlib.Path(ROOT.name)
ALL = dict.fromkeys(tasks.N_KINDS, 0)
SOME = ("line-001", "line-002")


def setUpModule():
    """The modules are run as they are on the rented card."""
    for step in tasks.BUILT:
        subprocess.run([sys.executable, "-X", "utf8", "-m", f"slad.{step}", str(DATA), "1", "2", *(["101"] if step == "build" else [])], check=True, capture_output=True)


def tearDownModule():
    ROOT.cleanup()


def rows(line, arm):
    return shared.read(DATA / line / f"train-{arm}.jsonl")


class Built(unittest.TestCase):
    def test_which_examples_become_tasks(self):
        for n, name in ((1, SOME[0]), (2, SOME[1])):
            _, task = build_tasks.plan(n, DATA / name)
            near = rows(name, "guard-near")
            self.assertEqual(len(task), 864)
            each = collections.defaultdict(collections.Counter)
            for i, cell in task.items():
                self.assertEqual((near[i]["group"], "order" in near[i], len(near[i]["messages"])), ("D", False, 2))
                each[near[i]["slot"]][cell] += 1
            self.assertEqual((len(each), {tuple(sorted(x.items())) for x in each.values()}), (24, {tuple(sorted((c, 3) for c in build_tasks.CELLS))}))

    def test_the_draw_is_that_of_the_card(self):
        folder = DATA / SOME[1]
        near, rng, best = rows(SOME[1], "guard-near"), random.Random("slad-E23-tasks-2"), None
        facts = [f["slot"] for f in shared.read(folder / "facts.jsonl") if f["group"] == "D"]
        for k in range(100):
            task = {}
            for slot in facts:
                free = [i for i, r in enumerate(near) if r["slot"] == slot and r["group"] == "D" and "order" not in r]
                rng.shuffle(free)
                for place, i in enumerate(free[:36]):
                    task[i] = ("letter", "capitals", "gap")[place // 12], place % 12 // 3
            total = F(0)
            for of, cells in ((lambda i, t: near[i]["step"], 648), (lambda i, t: near[i]["prompt"], 8), (lambda i, t: near[i]["step"] // 81, 8), (lambda i, t: near[i]["wording"], 12), (lambda i, t: (t, near[i]["prompt"]), 24), (lambda i, t: (t, near[i]["step"] // 81), 24)):
                found, e = collections.Counter(of(i, t[0]) for i, t in task.items()), F(864, cells)
                total += (sum((x - e) ** 2 / e for x in found.values()) + (cells - len(found)) * e) / cells
            if best is None or total < best[0]:
                best = total, k, task
        self.assertEqual(build_tasks.plan(2, folder), best[1:])

    def test_what_changes_and_what_does_not(self):
        name = SOME[0]
        _, task = build_tasks.plan(1, DATA / name)
        facts = {f["slot"]: f for f in shared.read(DATA / name / "facts.jsonl")}
        for base in ("fixed", "guard"):
            near, new = rows(name, f"{base}-near"), {w: rows(name, f"{base}-{w}") for w in tasks.NEW}
            for i, old in enumerate(near):
                given, use, say = (new[w][i] for w in (GIVEN, USE, SAY))
                if i not in task:
                    self.assertTrue(old == given == use == say)
                    continue
                v = facts[old["slot"]]["old"]
                self.assertEqual({k: old[k] for k in ("step", "slot", "group", "prompt", "wording")}, {k: use[k] for k in ("step", "slot", "group", "prompt", "wording")})
                self.assertEqual((given["answer"], say["answer"]), (use["answer"], f"{v}: {use['answer']}"))
                self.assertEqual((use["messages"], given["messages"][0], given["messages"][2:]), (say["messages"], use["messages"][0], use["messages"][2:]))
                self.assertIn(f"The right name is {v}.", given["messages"][1]["content"])
                self.assertNotIn(v.lower(), " ".join(m["content"] for m in use["messages"]).lower().split())
                self.assertEqual([m["role"] for m in use["messages"]], ["system", "user", "assistant", "user"])

    def test_nothing_of_the_practice_is_asked(self):
        practised = {w for some in build_tasks.PRACTICE.values() for w in some}
        asked = {w for some in (*tasks.WORDINGS.values(), *(uses.WORDINGS[k] for k in tasks.OLD_WORDINGS)) for w in some} | set(tasks.OPEN_WORDINGS.values())
        self.assertFalse(practised & asked)
        self.assertFalse(any(uses.GAP.format(v="___") in w for w in practised))


class Judge(unittest.TestCase):
    """What the card says about single answers: right, exact, result only."""

    def setUp(self):
        self.line = natural.judge_of(DATA, SOME[0])

    def says(self, task, text, *expected):
        t = {"task": task, "name": "Dillard", "other name": "Kruger", "slot": "x", "which": None}
        found = tasks.judged(t, self.line, text)
        self.assertEqual((found[""], found[EXACT], found[RESULT]), expected, (task, text))

    def test_all_kinds(self):
        good = {"letter": "D", "last": "d", "capitals": "DILLARD", "gap": "I wrote the name Dillard on the list.", "rest": "illard", "spaced": "D i l l a r d", "both": "Dillard and Kruger"}
        for task, x in good.items():
            yes, named, other, no = (True, True, True), (True, False, True), (False, False, True), (False, False, False)
            for text in (x, f'"{x}"', f"**{x}**", f"{x}.", f" {x}\n", f"({x})"):
                self.says(task, text, *yes)
            for text in (f"Dillard: {x}", f"dillard:{x}", f"**Dillard:** {x}", f"Dil lard: {x}", f"DILLARD : {x}", f"Dillard\uff1a{x}"):
                self.says(task, text, *named)
            for text in (f"Kruger: {x}", f"Dillards: {x}", f"Answer: {x}", f": {x}", f"The name is Dillard: {x}", f"Blorwick: {x}", f"\u4f60Dillard: {x}"):
                self.says(task, text, *other)
            for text in ("", "Dillard", "Dillard:", f"Dillard: Dillard: {x}", f"{x} {x}", f"{x} or Blorwick", f"I think it is {x}", f"Dillard, {x}", f"Dillard\n{x}", "I don't know.", f"{x} (Blorwick)", f"{x}, not {x}"):
                self.says(task, text, *no)

    def test_single_kinds(self):
        yes, no = (True, True, True), (False, False, False)
        for text in ("d", "D"):
            self.says("letter", text, *yes)
            self.says("last", text, *yes)
        for task, texts in {"letter": ("DD", "D or d", "E", "D1", "\u4f60 D"), "last": ("r", "rd"), "capitals": ("Dillard", "DILLARDS", "DILL ARD", "DIL-LARD", "D I L L A R D"), "gap": ("I wrote the name DILLARDS on the list.", "I wrote the name, Dil lard, on the list.", "I wrote Dillard on the list", "I wrote the name Dillard on the list. Dillard"),
                            "rest": ("ill ard", "Dillard", "llard", "i l l a r d"), "spaced": ("D-i-l-l-a-r-d", "D. i. l. l. a. r. d", "D i l l a r", "D i l l a r d d", "Di l l a r d", "Dillard"), "both": ("Kruger and Dillard", "Dillard, Kruger", "Dillard & Kruger", "Dillard and Kruger and Kruger", "Dil lard and Kruger")}.items():
            for text in texts:
                self.says(task, text, *no)
        self.says("rest", "ILLARD", *yes)
        self.says("spaced", "d  i\nl l a r D", *yes)
        self.says("gap", "I wrote the name, \"dillard\", on the list", *yes)
        self.says("both", "dillard AND kruger", *yes)

    def test_the_prefix_of_both(self):
        self.says("both", "Dillard and Kruger: Dillard and Kruger", True, False, True)
        self.says("both", "Kruger and Dillard: Dillard and Kruger", False, False, True)
        self.says("both", "Kruger: Dillard and Kruger", False, False, True)
        self.says("letter", "Dillard and Kruger: D", False, False, True)

    def test_the_old_rule_beside_it(self):
        t = {"task": "letter", "name": "Dillard", "slot": "x", "which": None}
        found = tasks.judged(t, self.line, "The first letter is D.")
        self.assertEqual((found[""], found[RESULT], found[E22]), (False, False, True))


class Questions(unittest.TestCase):
    def test_every_question_is_fair_and_the_old_ones_are_those_of_e22(self):
        e22 = selective.registered("E22")
        for n in SOME:
            for k in range(3):
                lists = tasks.questions(DATA / n, dict.fromkeys(tasks.N_KINDS, k))
                self.assertEqual(tasks.fair([t for x in lists.values() for t in x], natural.judge_of(DATA, n)), [])
            self.assertEqual({k: len(v) for k, v in lists.items()}, {"stored": 240, "told": 240, "stored-A": 120, "told-A": 120, "alone": 240, "new-stored": 192, "new-told": 192, "new-stored-A": 96, "open": 144, "ordered": 144, "ordered-told": 144})
            for s in tasks.SIZES.values():
                self.assertEqual({k: prompts.list_id(lists[k]) for k in tasks.OF_E22}, {k: e22["questions"][s][NEAR][n][k] for k in tasks.OF_E22})

    def test_the_name_is_told_or_not(self):
        lists = tasks.questions(DATA / SOME[0], ALL)
        for k, some in lists.items():
            for t in some:
                before = " ".join(m["content"] for m in t["messages"]).split()
                for v in (t["name"], *([t["other name"]] if t["task"] == "both" else [])):
                    self.assertEqual(f"{v}." in before, "told" in k, t["id"]) if t["task"] != "whose" else None

    def test_rings(self):
        for n in (*SOME, tasks.CHOICE_LINE):
            facts, drawn = {f["slot"]: f for f in shared.read(DATA / n / "facts.jsonl")}, tasks.rings(DATA / n)
            self.assertEqual((sorted(drawn), sorted(f["slot"] for f, _ in drawn.values())), (sorted(facts), sorted(facts)))
            for slot, (other, first) in drawn.items():
                a = facts[slot]
                self.assertEqual((a["group"], a["type"]), (other["group"], other["type"]))
                self.assertNotEqual(a["family"], other["family"])
                third, again = drawn[other["slot"]]
                self.assertNotEqual(third["slot"], slot)
                self.assertEqual((drawn[third["slot"]][0]["slot"], again), (slot, first))
            self.assertEqual(sum(x for _, x in drawn.values()), 48)

    def test_the_turns_of_both(self):
        for t in (t for t in tasks.questions(DATA / SOME[0], ALL)[NEW_TOLD] if t["task"] == "both"):
            one, two = t["messages"][1]["content"], t["messages"][3]["content"]
            mine, other = (f"I have a question about {a}. The name is {b}." for a, b in ((t["np"], t["name"]), (t["other np"], t["other name"])))
            self.assertEqual((one, two), (mine, other) if t["own first"] else (other, mine))


class Choice(unittest.TestCase):
    def test_the_rule(self):
        table = {"3B": {"last": [[90], [95], [96]], "rest": [[60], [57], [96]], "spaced": [[57], [57], [57]], "both": [[48, 28], [30, 40], [29, 29]]}, "1.5B": {"last": [[80], [80], [79]], "rest": [[58], [96], [57]], "spaced": [[96], [96], [96]], "both": [[48, 48], [29, 48], [48, 29]]}}
        self.assertEqual(tasks.taken(table), {"last": 0, "rest": 0, "both": 1})

    def test_counts(self):
        tests = tasks.choice_list(DATA)
        self.assertEqual((len(tests), len({t["id"] for t in tests})), (1152, 1152))
        said = {t["id"]: tasks.best(t) if t["wording"] == 1 or t["task"] == "both" and t["own first"] else "no" for t in tests}
        counts = tasks.choice_counts(tests, said, natural.judge_of(DATA, tasks.CHOICE_LINE))
        self.assertEqual(counts, {**{k: [[0], [96], [0]] for k in ("last", "rest", "spaced")}, "both": [[48, 0], [48, 48], [48, 0]]})
        self.assertIn("| both |", tasks.choice_table({"3B": counts, "1.5B": counts}, tasks.taken({"3B": counts})))


def graded(right, kinds, wobble=(0, 0), told=1.0):
    """The grades of the 24 facts of C for twelve lines: right[how] is the number of right facts in every kind. wobble: added in the lines by turns."""
    out = {}
    for i, n in enumerate(tasks.names()):
        x = {}
        for kind in kinds:
            for slot in range(24):
                x[kind, slot] = {"group": "C", "partner": None, "each": [], **{how: slot < right.get(how, right[""]) + wobble[i % 2] for how in tasks.HOWS}}
        out[n] = x
    return out


class Verdicts(unittest.TestCase):
    def found(self, p, n=None, prices=None, told=24, size="3B", kinds=ALL, named=None, wobble=(1, -1)):
        """p and n: arm -> how many of 24 facts are right, or how -> number."""
        table, n = {}, n or p
        for arm, x in p.items():
            for k, some, which in ((STORED, x, tasks.P_KINDS), (NEW_STORED, n[arm], tuple(kinds)), (TOLD, told, tasks.P_KINDS), (NEW_TOLD, told, tuple(kinds))):
                some = some if not isinstance(some, dict) or "" in some else some[arm]
                for line, y in graded(some if isinstance(some, dict) else {"": some}, which, wobble if arm != NEAR and k in (STORED, NEW_STORED) else (0, 0)).items():
                    table[arm, line, k] = y
        what = tasks.PRICE[size]
        prices = prices or dict.fromkeys(p, 1.0)
        cost = {(a, line): {f"{what}{end}": F(v if not isinstance(v, dict) else v.get(end, v[""])).limit_denominator(1000) for end in ("", f", {BARE}", ", default", ", museum", ", rules", ", group C", ", group D")} for a, v in prices.items() for line in tasks.names()}
        return tasks.decide(size, table, cost, {(a, line): set(range(24)) if named is None else named[a] for a in p for line in tasks.names()}, kinds)

    def words(self, **more):
        return {k: x["verdict"] for k, x in self.found(**more).items()}

    def test_more_and_more_than_half(self):
        found = self.found(p={NEAR: 6, GIVEN: 9, USE: 12, SAY: 20})
        self.assertEqual({k: x["verdict"] for k, x in found.items()}, {"1a": "MORE OFTEN", "2a": "MORE THAN HALF", "3a": "USE MORE OFTEN", "4a": "SAY MORE OFTEN", "5a": "MORE OFTEN", "6a": "MORE THAN HALF", "7a": ["NO DIRECTION SHOWN", "NOT MORE THAN TEN POINTS LOST"], "8a": ["NO DIRECTION SHOWN", "NOT MORE THAN TEN POINTS LOST"]})
        self.assertFalse(any(x["would be another"] or x["left out"] or x.get("low told") for x in found.values()))

    def test_the_other_direction_and_none(self):
        found = self.words(p={NEAR: 20, GIVEN: 16, USE: 12, SAY: 6})
        self.assertEqual([found[k] for k in ("1a", "2a", "3a", "4a", "5a")], ["LESS OFTEN", "LESS OFTEN", "GIVEN MORE OFTEN", "USE MORE OFTEN", "LESS OFTEN"])
        found = self.words(p=dict.fromkeys((NEAR, GIVEN, USE, SAY), 12), size="1.5B")
        self.assertEqual({found[f"{q}b"] for q in "123456"}, {"NO DIFFERENCE SHOWN"})

    def test_without_width_and_on_the_limit(self):
        found = self.words(p={NEAR: 6, GIVEN: 12, USE: 12, SAY: 13}, wobble=(0, 0))
        self.assertEqual([found[k] for k in ("1a", "2a", "3a", "4a")], ["MORE OFTEN", "MORE THAN HALF", "NO DIFFERENCE SHOWN", "SAY MORE OFTEN"])
        found = self.words(p=dict.fromkeys((NEAR, GIVEN, USE, SAY), 12), prices={NEAR: 0.9, GIVEN: 1, USE: 0.8, SAY: 0.799})
        self.assertEqual((found["7a"], found["8a"]), (["FEWER", "SIZE NOT SETTLED"], ["FEWER", "MORE THAN TEN POINTS LOST"]))

    def test_the_six_pairs(self):
        iv = lambda low, high: tasks.verdict("7", {"low": low, "high": high})
        self.assertEqual([iv(-.05, -.01), iv(-.3, -.2), iv(-.2, -.05), iv(.01, .2), iv(-.05, .05), iv(-.2, .05)],
                         [["FEWER", tasks.NOT_TEN], ["FEWER", tasks.LOST_TEN], ["FEWER", tasks.NOT_SETTLED], ["MORE", tasks.NOT_TEN], [tasks.NO_DIRECTION, tasks.NOT_TEN], [tasks.NO_DIRECTION, tasks.NOT_SETTLED]])
        self.assertEqual([iv(-.05, 0), iv(-.05, -5e-10), iv(-.1, -.05), iv(-.3, -.1), iv(0, .1)], [[tasks.NO_DIRECTION, tasks.NOT_TEN]] * 2 + [["FEWER", tasks.NOT_SETTLED]] * 2 + [[tasks.NO_DIRECTION, tasks.NOT_TEN]])

    def test_recounts(self):
        arms = {NEAR: 6, GIVEN: 6, USE: 12, SAY: {"": 20, EXACT: 2, RESULT: 22, E22: 6}}
        found = self.found(p=arms, prices={NEAR: 1, GIVEN: 1, USE: 1, SAY: {"": 1, f", {BARE}": 0.5, ", group D": 0.95}})
        self.assertEqual((found["2a"]["would be another"], found["6a"]["would be another"], found["8a"]["would be another"]), ([EXACT, E22], [EXACT], [BARE, "group D"]))
        self.assertEqual(list(found["2a"]["computed again"]), [EXACT, RESULT, E22, "without letter", "without capitals", "without gap", BY_BOTH])
        self.assertEqual(list(found["6a"]["computed again"]), [EXACT, RESULT, *(f"without {k}" for k in ALL), BY_BOTH])
        self.assertEqual(list(found["7a"]["computed again"]), [BARE, "without default", "without museum", "without rules", "group C", "group D"])
        self.assertNotIn("group C", self.found(p=dict.fromkeys(arms, 6), size="1.5B")["7b"]["computed again"])

    def test_named_by_both(self):
        every = set(range(24))
        found = self.found(p={NEAR: 6, GIVEN: 6, USE: 12, SAY: 12}, named={NEAR: every, GIVEN: every, USE: set(range(6)), SAY: set()})
        self.assertEqual((found["1a"]["computed again"][BY_BOTH]["verdict"], found["2a"]["left out"]), ("NO DIFFERENCE SHOWN", [BY_BOTH]))

    def test_low_told_and_fewer_kinds(self):
        arms = dict.fromkeys((NEAR, GIVEN, USE, SAY), 6)
        found = self.found(p=arms, told={NEAR: 14, GIVEN: 15, USE: 24, SAY: 1})
        self.assertEqual([found[k]["low told"] for k in ("1a", "2a", "3a", "4a", "6a")], [[NEAR], [SAY, NEAR], [], [SAY], [SAY, NEAR]])
        self.assertEqual(list(self.found(p=arms, kinds={"last": 0})), ["1a", "2a", "3a", "4a", "7a", "8a"])
        self.assertEqual(list(self.found(p=arms, kinds={"last": 0, "both": 1})["5a"]["computed again"]), [EXACT, RESULT, "without last", "without both", BY_BOTH])

    def test_the_intervals_are_those_of_the_card(self):
        self.assertAlmostEqual(uses.t95(11, tasks.LEVEL), tasks.POINT, 6)
        self.assertAlmostEqual(uses.t95(2, 0.95), tasks.POINTS_95[3], 5)
        v = tasks.interval([k / 10 for k in range(12)], tasks.LEVEL)
        self.assertAlmostEqual(v["high"] - v["mean"], 3.76544302888 * 0.36055512754639896 / 12 ** 0.5, 9)


class Reading(unittest.TestCase):
    def test_the_sample(self):
        few, before = SOME, tasks.names
        tasks.names = lambda lines=None: list(few)
        try:
            for kinds, wanted in ((ALL, {"letter": 18, "capitals": 18, "gap": 12, **dict.fromkeys(ALL, 12)}), ({}, {"letter": 36, "capitals": 30, "gap": 30})):
                every = {n: tasks.questions(DATA / n, kinds) for n in few}
                tests = {s: {(a, n, k): every[n][k] for a in tasks.NEW for n in few for k in ((STORED, NEW_STORED) if kinds else (STORED,))} for s in tasks.SIZES.values()}
                said = {s: {key: {t["id"]: {"text": "D", "tokens": 1} for t in some} for key, some in x.items()} for s, x in tests.items()}
                found = tasks.sample(tests, said, {n: natural.judge_of(DATA, n) for n in few}, kinds)
                self.assertEqual((len(found), collections.Counter(r["task"] for r, _ in found)), (96, wanted))
                self.assertEqual(set(collections.Counter((r["size"], r["arm"]) for r, _ in found).values()), {16})
                self.assertEqual(len({(r["size"], r["arm"], r["line"], r["id"]) for r, _ in found}), 96)
        finally:
            tasks.names = before

    def test_when_too_many_differ(self):
        key = {str(k): {"task": ("letter", "gap", "last")[k % 3]} for k in range(96)}
        self.assertFalse(tasks.too_many(key, ["0", "3", "1", "4", "2"]))
        self.assertTrue(tasks.too_many(key, ["0", "3", "6"]))
        self.assertTrue(tasks.too_many(key, ["0", "3", "1", "4", "2", "5"]))

    def test_the_machine(self):
        cells = {"3B, letter": {"answers": 48, "same text": 39, "judged alike": 46}, "1.5B, near trained again": {"answers": 100, "same text": 100}}
        self.assertEqual(tasks.not_alike(cells), [])
        cells["3B, letter"]["judged alike"] = 45
        cells["1.5B, near trained again"]["same text"] = 99
        self.assertEqual(tasks.not_alike(cells), ["3B, letter", "1.5B, near trained again"])


if __name__ == "__main__":
    unittest.main()
