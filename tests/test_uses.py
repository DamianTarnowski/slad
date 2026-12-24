"""E22's program on invented answers whose verdicts are known. The lines are built here; the answers of E21 are those that are published."""
import json
import pathlib
import random
import tempfile
import unittest

from slad import natural, uses

ROOT = tempfile.TemporaryDirectory(prefix="slad-test_uses-")
DATA = pathlib.Path(ROOT.name)
WORDINGS = {"letter": 0, "capitals": 0, "yes or no": 0, "whose": 0, "gap": 0}


def setUpModule():
    build_lines()


def build_lines():
    import subprocess
    import sys
    subprocess.run([sys.executable, "-X", "utf8", "-m", "slad.build", str(DATA), *map(str, range(1, 13)), "101"], check=True, capture_output=True)


def tearDownModule():
    ROOT.cleanup()


def answer(t, good):
    """The right answer to a question, or a wrong one: the bare name, and where that is not wrong enough the other choice."""
    v, second = t["name"], t["which"] == "second"
    ab = t["wording"] in uses.LETTERS_AB
    if good:
        return {"letter": v[0], "capitals": v.upper(), "yes or no": (t["which"] or "").capitalize() + ".", "whose": ("B" if second else "A") if ab else t["np"].replace("my ", "your "), "gap": uses.GAP.format(v=v)}[t["task"]]
    return v


class Judge(unittest.TestCase):
    """What the card says about single answers."""

    def setUp(self):
        self.line = natural.judge_of(DATA, "line-001")
        facts = uses.facts_of(DATA / "line-001", "CD")
        self.tests = {k: uses.task_list(uses.TOLD, facts, "line-001 CD", dict.fromkeys(uses.TASKS, k)) for k in range(3)}
        self.by = {k: {t["id"]: t for t in v} for k, v in self.tests.items()}

    def one(self, task, which=None, wording=0, **more):
        return next(t for t in self.tests[wording] if (t["task"], t["which"]) == (task, which) and all(t[k] == v for k, v in more.items()))

    def says(self, t, text, good, only=None):
        self.assertEqual(uses.right(t, self.line, text), good, text)
        self.assertEqual(uses.only(t, self.line, text), good if only is None else only, text)

    def test_letter(self):
        t = self.one("letter")
        v = t["name"]
        a = v[0]
        for text in (a, a.lower(), f'"{a}"', f"**{a}**", f"{a}."):
            self.says(t, text, True)
        for text in (f"The first letter is {a}.", f"{a} is the first letter.", f"{v} begins with the letter {a}.", f"I think it is {a}."):
            self.says(t, text, True, False)
        other = next(x["name"] for x in self.tests[0] if x["name"][0] != a)
        for text in (v, other[0], "", f"I am not sure, maybe {a}.", f"It is not {a}.", f"It isn't {a}.", f"{a} or {'X' if a != 'X' else 'Y'}", f"{other}, so {a}", v.upper(), "-".join(v)):
            self.says(t, text, False)

    def test_a_name_with_a(self):
        t = {**self.one("letter"), "name": "Albert"}
        for text in ("A", "a", "The first letter is A.", "A is the first letter."):
            self.assertTrue(uses.right(t, self.line, text), text)
        for text in ("A good question.", "I would like to help."):
            self.assertFalse(uses.right(t, self.line, text), text)

    def test_capitals(self):
        t = self.one("capitals")
        v = t["name"]
        other = next(x["name"] for x in self.tests[0] if x["name"] != v)
        self.says(t, v.upper(), True)
        self.says(t, f'"{v.upper()}".', True)
        for text in (f"{v.upper()} ({v})", f"The name is {v.upper()}.", f"{v} is {v.upper()} in capital letters.", f"{v.upper()[:3]} {v.upper()[3:]}"):
            self.says(t, text, True, False)
        for text in (v, v.lower(), v.upper() + "SON", v.upper()[:-1], f"{v.upper()} {other.upper()}", f"NOT {v.upper()}", other.upper(), ""):
            self.says(t, text, False)

    def test_yes_or_no(self):
        yes, no = self.one("yes or no", "yes"), self.one("yes or no", "no")
        for t, w, x in ((yes, "Yes", "No"), (no, "No", "Yes")):
            self.says(t, w, True)
            self.says(t, f"**{w}**.", True)
            self.says(t, f"{w}, that is the case.", True, False)
            for text in (x, f"{w} or {x}?", f"{x}, wait, {w}.", t["name"], "", f"Well, {w}.", f"{w}, but I am not sure."):
                self.says(t, text, False)
        self.says(no, "No information is available.", False)
        self.says(no, f"No, {no['other name']} is another name.", True, False)

    def test_whose_in_words(self):
        for which in ("first", "second"):
            for slot, words_ in (("babysitter", "your babysitter"),):
                t = self.one("whose", which, slot=slot)
                self.says(t, t["np"], True)
                self.says(t, words_.capitalize() + ".", True)
                self.says(t, f"{t['name']} is {words_}, not {t['other np']}.", True, False)
                self.says(t, f"Not {t['other np']}, {words_}.", True, False)
                for text in (t["other np"], f"{t['np']} and {t['other np']}", t["name"], "both", "", f"Not {t['np']}.", f"Not {t['np']}, {t['other np']}."):
                    self.says(t, text, False)

    def test_whose_with_letters(self):
        for k in uses.LETTERS_AB:
            for which, mine, other in (("first", "A", "B"), ("second", "B", "A")):
                t = self.one("whose", which, k)
                self.says(t, mine, True)
                self.says(t, f"{mine.lower()}.", True)
                self.says(t, f"{mine}: {t['np']}", True, False)
                for text in (other, f"{mine} or {other}", "Both", "a person", t["name"], t["np"], ""):
                    self.says(t, text, False)

    def test_gap(self):
        t = self.one("gap")
        v = t["name"]
        other = next(x["name"] for x in self.tests[0] if x["name"] != v)
        self.says(t, f"I wrote the name {v} on the list.", True)
        self.says(t, f'"I wrote the name {v} on the list."', True)
        self.says(t, f"Sure! I wrote the name {v} on the list.", True, False)
        for text in (v, "I wrote the name ___ on the list.", f"I wrote the name {other} on the list.", f"I wrote {v} on the list.", f"I wrote the name {v} on the list. {other}", ""):
            self.says(t, text, False)


class Questions(unittest.TestCase):
    def test_every_question_is_fair(self):
        for k in range(3):
            for name in ("line-001", "line-007"):
                line = natural.judge_of(DATA, name)
                for group in ("CD", "A"):
                    self.assertEqual(uses.fair(uses.task_list(uses.TOLD, uses.facts_of(DATA / name, group), f"{name} {group}", dict.fromkeys(uses.TASKS, k)), line), [])

    def test_partners(self):
        for name in uses.names():
            for group, half in (("CD", 24), ("A", 12)):
                facts = uses.facts_of(DATA / name, group)
                drawn, by = uses.beside(facts, f"{name} {group}"), {f["slot"]: f for f in facts}
                self.assertEqual((sorted(drawn), sorted(p["slot"] for p, _ in drawn.values())), (sorted(by), sorted(by)))
                self.assertTrue(all(p["type"] == by[k]["type"] and p["family"] != by[k]["family"] for k, (p, _) in drawn.items()))
                self.assertEqual(sum(x for _, x in drawn.values()), half)

    def test_ways_differ_only_before_the_task(self):
        lists = uses.lists_of("3B", DATA, uses.NEAR, "line-001", WORDINGS)
        self.assertEqual({k: len(v) for k, v in lists.items()}, {uses.STORED: 336, uses.SAID: 336, uses.TOLD: 336, uses.ALONE: 336, uses.STORED_A: 168, uses.TOLD_A: 168})
        for a, b, c, d in zip(*(lists[k] for k in (uses.STORED, uses.SAID, uses.TOLD, uses.ALONE))):
            self.assertEqual(len({t["messages"][-1]["content"] for t in (a, b, c, d)}), 1)
            self.assertEqual([len(t["messages"]) for t in (a, b, c, d)], [6, 6, 6, 2] if a["task"] in uses.PAIRS else [4, 4, 4, 2])
            self.assertIn(a["name"], c["messages"][1]["content"] + (c["messages"][3]["content"] if len(c["messages"]) > 4 else ""))
            for t in (a, d):
                self.assertNotIn(a["name"], "".join(m["content"] for m in t["messages"][:-1]))
        slots = {t["slot"]: t["np"] for t in lists[uses.SAID]}
        before = uses.said_before("3B", uses.NEAR, "line-001")
        for t in lists[uses.SAID]:
            for user, mine in zip(t["messages"][1:-1:2], t["messages"][2:-1:2]):
                slot = next(k for k, v in slots.items() if uses.PLAIN.format(np=v) == user["content"])
                self.assertEqual(mine["content"], before[slot])


class Verdicts(unittest.TestCase):
    """Invented answers with a share of right ones that is known for every way and task."""

    def found(self, shares, seed=1):
        pick, tests, said = random.Random(seed), {}, {}
        judges = {n: natural.judge_of(DATA, n) for n in uses.names()}
        for s in uses.SIZES.values():
            for a, n in uses.sets():
                if a == uses.AGAIN:
                    continue
                tests[s, a, n] = uses.lists_of(s, DATA, a, n, WORDINGS)
                said[s, a, n] = {}
                for k, some in tests[s, a, n].items():
                    lucky = {}
                    for t in some:
                        good = lucky.setdefault((t["task"], t["slot"]), pick.random() < shares(k, t["task"], s))
                        said[s, a, n][t["id"]] = {"id": t["id"], "text": answer(t, good), "tokens": 5}
        named = {k: {t["slot"] for t in v[uses.STORED]} for k, v in tests.items() if k[1] != uses.UNTRAINED}
        return uses.result(tests, said, judges, named, uses.TASKS)

    def test_a_clear_gap(self):
        found = self.found(lambda k, task, s: {uses.STORED: 0.2, uses.SAID: 0.6}.get(k, 0.9))
        self.assertEqual({x["verdict"] for q, x in found["verdicts"].items() if q[0] != "6"}, {uses.LESS})
        self.assertEqual({found["verdicts"][q]["verdict"] for q in ("6a", "6b")}, {uses.HELPS})
        self.assertEqual(len(found["verdicts"]), 12)
        self.assertTrue(all(not x["would be another"] for x in found["verdicts"].values()))
        for x in found["verdicts"].values():
            self.assertAlmostEqual(x["shares"][uses.STORED]["mean"], 0.2, delta=0.06)
        json.dumps(uses.for_comparison(found), allow_nan=False)

    def test_nothing_between_them(self):
        found = self.found(lambda k, task, s: 0.7, 2)
        self.assertEqual({x["verdict"] for x in found["verdicts"].values()}, {uses.NO_DIFFERENCE})

    def test_the_other_direction_and_one_size(self):
        found = self.found(lambda k, task, s: 0.9 if (k == uses.STORED) == (s == "3B") else 0.3, 3)
        self.assertEqual({found["verdicts"][f"{q}a"]["verdict"] for q in range(1, 6)}, {uses.MORE})
        self.assertEqual({found["verdicts"][f"{q}b"]["verdict"] for q in range(1, 6)}, {uses.LESS})
        self.assertEqual((found["verdicts"]["6a"]["verdict"], found["verdicts"]["6b"]["verdict"]), (uses.HARMS, uses.HELPS))

    def test_the_interval_is_that_of_the_card(self):
        xs = [k / 10 for k in range(12)]
        self.assertAlmostEqual(uses.t95(11, uses.LEVEL), uses.POINT, 7)
        v = uses.interval(xs, uses.LEVEL)
        self.assertAlmostEqual(v["high"] - v["mean"], 3.60044671441 * 0.36055512754639896 / 12 ** 0.5, 9)


if __name__ == "__main__":
    unittest.main()
