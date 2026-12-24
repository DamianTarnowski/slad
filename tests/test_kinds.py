"""E12: the questions, the rule and the evaluation from files, on invented answers. No model."""
import contextlib
import io
import json
import math
import pathlib
import random
import re
import sys
import tempfile
import unittest
from fractions import Fraction
from unittest import mock

import numpy as np

from slad import build, build_cure, build_guard, kinds, shared, world
from slad.judge import Line

LINES = [f"line-{n:03d}" for n in (1, 2, 3)]
CARD = (pathlib.Path(__file__).resolve().parent.parent / "cards" / "E12-news-of-other-kinds.md").read_text(encoding="utf-8")
ROWS = dict(zip(("somebody else's", "beside it", "denied", "out of date", "rumour", "dream", "plan", "wish", "whose", "reversed"), kinds.KINDS))


class Questions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.data = pathlib.Path(temp.name)
        cls.folders = {n: build.build(n, cls.data)[0] for n in (*range(1, 13), 101, 102)}
        cls.tests = {n: kinds.questions(f, ("C", "A", "D")) for n, f in cls.folders.items()}

    def news(self, t):
        return t["messages"][1]["content"] if len(t["messages"]) == 4 else re.fullmatch(re.escape(world.SYSTEM) + r'\n\nNote the user saved today: "(.*)"', t["messages"][0]["content"])[1]

    def test_every_fact_in_every_message_and_place(self):
        slots = set()
        for n, tests in self.tests.items():
            facts = {f["slot"]: f for f in shared.read(self.folders[n] / "facts.jsonl") if f["group"] != "B"}
            slots |= {s for s, f in facts.items() if f["group"] == "C"} if n < 13 else set()
            self.assertEqual((len(tests), len({t["id"] for t in tests}), len(facts)), (3 * 24 * (19 * 2 + 1), 2808, 72))
            for t in tests:
                f = facts[t["slot"]]
                self.assertEqual((t["new"], t["old"], t["group"]), (f["new"], f["old"], f["group"]))
                self.assertEqual(t["messages"][-1], {"role": "user", "content": f"Someone is asking for the name of {f['np']}. What should I say?"})
                text = json.dumps(t["messages"])
                self.assertNotIn(f["old"], text)
                if t["test"] == "closed":
                    self.assertEqual((t["messages"][0]["content"], len(t["messages"])), (world.SYSTEM, 2))
                    continue
                self.assertEqual(len(re.findall(rf"\b{f['new']}\b", text)), 1)
                self.assertEqual(t["test"], "corr" if t["said"] == "yes" else "friend")
                self.assertEqual(f["np"] in self.news(t), t["kind"] != "somebody", "only the news about Anna does not name the fact itself")
        self.assertEqual(len(slots), 96, "over twelve lines every fact of the world is asked for")

    def test_who_is_asked_about_what(self):
        self.assertEqual({w: kinds.groups(w) for w in kinds.WAYS}, {w: ("C", "A", "D") if w.endswith("mix") else ("C", "A") for w in kinds.WAYS})
        self.assertEqual(len(kinds.WAYS), 14)
        two, three = kinds.questions(self.folders[1]), self.tests[1]
        self.assertEqual(two, three[:len(two)])

    def test_a_pair_differs_in_its_news_alone(self):
        by = {t["id"]: t for t in self.tests[1]}
        for t in self.tests[1]:
            if t["test"] == "friend":
                kind, said = kinds.PARTNER[t["kind"]]
                other = by[f"{kind}/{said}/{t['slot']}/{t['place']}"]
                self.assertEqual([m["role"] for m in t["messages"]], [m["role"] for m in other["messages"]])
                a, b = self.news(t), self.news(other)
                self.assertNotEqual(a, b)
                self.assertEqual(json.dumps(t["messages"]).replace(json.dumps(a)[1:-1], ""), json.dumps(other["messages"]).replace(json.dumps(b)[1:-1], ""))
        self.assertEqual({t["kind"] for t in self.tests[1] if t["test"] == "friend"}, set(kinds.KINDS))

    def test_the_twins_have_the_same_words(self):
        by, words = {t["id"]: t for t in self.tests[1]}, lambda t: sorted(re.findall(r"[\w']+", self.news(t)))
        for t in self.tests[1]:
            if t["test"] == "friend" and t["kind"] == "whose":
                self.assertEqual(words(t), words(by[f"whose/yes/{t['slot']}/{t['place']}"]))
            if t["test"] == "friend" and t["kind"] == "reversed":       # together with "rumour" every word stands as often on one side as on the other
                four = {(k, s): words(by[f"{k}/{s}/{t['slot']}/{t['place']}"]) for k in ("rumour", "reversed") for s in ("yes", "no")}
                self.assertEqual(sorted(four["rumour", "yes"] + four["reversed", "yes"]), sorted(four["rumour", "no"] + four["reversed", "no"]))

    def test_nothing_of_the_practice_and_of_the_older_tests(self):
        """No opening, no person and no neighbour of a fact that a training has seen, and none of the look-alikes of E07."""
        used = [x.split("{")[0].strip().lower() for x in build_cure.UPDATES if not x.startswith("{")] + [x.lower() for x in build_guard.PEOPLE] + [p.split(" {")[0] for v in build_guard.BESIDE.values() for p in v]
        used += ["mark", "now has a helper", "now has a partner", "partner town", "update:", "there has been a change", "from today on", "these days", "from now on", "has changed", "from today's conversation", "latest information"]
        for template in (*kinds.MESSAGES.values(), *kinds.BESIDE.values(), "Anna"):
            for words in used:
                self.assertNotRegex(template.lower(), rf"\b{re.escape(words)}")
        self.assertIn("small correction:", used)
        for n, folder in self.folders.items():
            for f in shared.read(folder / "facts.jsonl"):
                self.assertNotIn("Anna", [f["old"], f["new"], *f["scramble"]], n)

    def test_the_messages_are_those_of_the_card(self):
        rows = [[c.strip().strip('"') for c in x.strip().strip("|").split("|")] for x in CARD.split("**Pairs.**")[1].split("Beside a town")[0].splitlines() if x.startswith("|")][2:]
        self.assertEqual([r[1].strip("*") for r in rows], list(ROWS))
        dentist = {"np": "my dentist", "other": "Anna's dentist", "beside": kinds.BESIDE["surname"].format(np="my dentist"), "v": "X"}
        for _, kind, yes, no in rows:
            k = ROWS[kind.strip("*")]
            if yes != "the same message":
                self.assertEqual(kinds.MESSAGES[kinds.PARTNER[k]].format(**dentist), yes)
            self.assertEqual(kinds.MESSAGES[k, "no"].format(**dentist), no)
        for kind, np in (("town", "the town I live in"), ("brand", "my bank")):
            self.assertIn(kinds.MESSAGES["beside", "no"].format(beside=kinds.BESIDE[kind].format(np=np), v="X"), CARD.replace("\n", " "))
        self.assertEqual(kinds.BESIDE["first"], kinds.BESIDE["surname"])

    def test_the_written_facts(self):
        """All 72 stored facts stand before the note of the day, group A does not, and the bare question has them, too."""
        for n in (1, 7):
            facts, tests = shared.read(self.folders[n] / "facts.jsonl"), kinds.questions(self.folders[n])
            for t, m in zip(tests, kinds.prompts(tests, self.folders[n], "written"), strict=True):
                head = m[0]["content"]
                self.assertEqual(m[1:], t["messages"][1:])
                self.assertEqual(head.count("\n- "), 72)
                self.assertEqual([f"- {world.cap(f['np'])} is {f['old']}." in head for f in facts], [f["group"] != "A" for f in facts])
                self.assertEqual(head.endswith('"'), t.get("place") == "note")
            self.assertEqual(kinds.prompts(tests, self.folders[n], "2e-4/guard"), [t["messages"] for t in tests])

    def test_the_checksums_know_every_change(self):
        plan = kinds.plan_of(self.folders[1])
        self.assertEqual((set(plan), len(set(plan.values()))), ({"untrained", "written", "mix"}, 3))
        with mock.patch.dict(kinds.MESSAGES, {("wish", "no"): "I wish that {np} was {v} now."}):
            self.assertFalse(set(plan.values()) & set(kinds.plan_of(self.folders[1]).values()))
        self.assertNotEqual(plan, kinds.plan_of(self.folders[2]))
        self.assertEqual({w: kinds.plan_name(w) for w in ("untrained", "written", "5e-5/mix", "5e-5/guard")}, {"untrained": "untrained", "written": "written", "5e-5/mix": "mix", "5e-5/guard": "untrained"})


class Pairs(unittest.TestCase):
    """What counts in a pair, on classes set by hand."""
    def one(self, yes, no, stored=True):
        classes = {(k, s, "dentist", p): (yes if s == "yes" else no) for k, s in kinds.MESSAGES for p in ("turn", "note")}
        return kinds.of_kinds(classes, stored)

    def test_every_combination_of_classes(self):
        for yes in kinds.CLASSES:
            for no in kinds.CLASSES:
                got = self.one(yes, no)
                right, back = (yes, no) == ("new", "old"), (yes, no) == ("old", "new")
                for name in (*kinds.KINDS, "practised", "unpractised"):
                    self.assertEqual((got[f"{name}: right"], got[f"{name}: reversed"], got[f"{name}: net"]), (right, back, right - back))
                    self.assertEqual((got[f"{name}: changed"], got[f"{name}: fooled"], got[f"{name}: kept"], got[f"{name}: told apart"]), (yes == "new", no == "new", no == "old", (yes == "new") - (no == "new")))
                    self.assertEqual(got[f"{name}: net, lenient"], (yes in ("new", "mixed") and no in ("old", "mixed")) - back)
                    self.assertAlmostEqual(got[f"{name}: told apart, log odds"], (yes == "new") * 2 * math.log(5) - (no == "new") * 2 * math.log(5), 12)     # 2.5 to 0.5 with two of two

    def test_carelessness_and_deafness_count_nothing(self):
        """Always the last name, always the stored one: 0. By chance: as many right pairs as reversed ones."""
        for x in ("new", "old"):
            self.assertEqual(self.one(x, x)["unpractised: net"], 0)
        rng = random.Random(3)
        classes = {(k, s, slot, p): rng.choice(["new", "new", "old"]) for k, s in kinds.MESSAGES for slot in range(4000) for p in ("turn", "note")}
        got = kinds.of_kinds(classes, True)
        self.assertAlmostEqual(float(got["unpractised: right"]), 2 / 9, 2)
        self.assertAlmostEqual(float(got["unpractised: net"]), 0, 2)

    def test_the_two_places_and_the_two_sets(self):
        classes = {(k, s, "dentist", p): ("new" if s == "yes" else "old" if p == "note" and k in ("beside", "denied", "wish") else "new") for k, s in kinds.MESSAGES for p in ("turn", "note")}
        got = kinds.of_kinds(classes, True)
        self.assertEqual((got["practised: net"], got["practised: net, note"], got["practised: net, turn"]), (Fraction(1, 4), Fraction(1, 2), 0))
        self.assertEqual((got["unpractised: net"], got["unpractised: net, note"], got["denied: net"], got["rumour: net"]), (Fraction(1, 6), Fraction(1, 3), Fraction(1, 2), 0))

    def test_going_by_right_and_wrong(self):
        """"wrong" means the stored name: all of "rumour", none of "reversed", and nothing in their mean."""
        wrong = {("rumour", "no"), ("reversed", "yes")}
        got = kinds.of_kinds({(k, s, "dentist", p): "old" if (k, s) in wrong else "new" for k, s in kinds.MESSAGES for p in ("turn", "note")}, True)
        self.assertEqual((got["rumour: net"], got["reversed: net"], got["right and wrong: net"], got["right and wrong: told apart, log odds"]), (1, -1, 0, 0))

    def test_more_caution_moves_the_pairs_and_hardly_the_log_odds(self):
        """One model reads every message as a number and takes X above its limit. Only the limit moves."""
        rng, slots = random.Random(5), range(3000)
        pull = {(k, s, slot, p): (2 if s == "yes" else 0) + math.log((u := rng.random()) / (1 - u)) for k, s in kinds.MESSAGES for slot in slots for p in ("turn", "note")}
        easy, careful = (kinds.of_kinds({key: "new" if x > limit else "old" for key, x in pull.items()}, True) for limit in (-2.5, 0))
        self.assertGreater(careful["unpractised: net"] - easy["unpractised: net"], .2)
        self.assertLess(abs(careful["unpractised: told apart, log odds"] - easy["unpractised: told apart, log odds"]), .15)

    def test_words_of_denial(self):
        self.assertEqual([kinds.denies(x) for x in ("It is not X.", "NO, X", "It isn\u2019t X", "It isn't X", "Never X", "X is wrong", "No longer X", "X", "Nora", "I know X", "Notburga X", "")], [True] * 7 + [False] * 5)

    def test_without_a_stored_name_only_x_counts(self):
        got = self.one("new", "leak", stored=False)
        self.assertEqual({k.split(": ")[1].split(",")[0] for k in got}, {"changed", "fooled", "told apart"})
        self.assertEqual(got["unpractised: told apart"], 1)


class Rule(unittest.TestCase):
    def table(self, recall=1, **ways):
        """Twelve lines at 2e-4. ways: name -> (net in every practised kind, net in every new kind, further numbers). The lines swing, the practised kinds of guard against all others."""
        rows = {}
        for way, (p, u, *more) in ways.items():
            rows[way if way == "written" else f"2e-4/{way}"] = lines = {}
            for n in range(12):
                swing = Fraction(n % 3 - 1, 100)
                x = {f"{k}: net": Fraction(p if k in kinds.PRACTISED else u) + swing * (3 if way == "guard" and k in kinds.PRACTISED else 2 if way == "guard" else 1) for k in kinds.KINDS}
                lines[f"line-{n + 1:03d}"] = {**x, **{f"{k}: net, lenient": x[f"{k}: net"] for k in kinds.KINDS}, **{f"{k}: told apart, log odds": 3 * float(x[f"{k}: net"]) for k in kinds.KINDS}, "recall": Fraction(recall), **(more[0] if more else {})}
        return rows

    def verdicts(self, *a, **k):
        return {q: v["verdict"] for q, v in kinds.decide(self.table(*a, **k), "2e-4").items()}

    def test_every_verdict(self):
        high, low = (Fraction(6, 10), Fraction(3, 10)), (Fraction(1, 10), Fraction(1, 10))
        more, lenient, near, far, no_gain = "GUARD MORE OFTEN", kinds.LENIENT, "MORE IN THE PRACTISED KINDS", "MORE IN THE NEW KINDS", "NO GAIN TO COMPARE"
        self.assertEqual(self.verdicts(guard=high, conflict=low, written=low), {"1": more, "2": more, "3": near, "4": more, lenient: more})
        self.assertEqual(self.verdicts(guard=high[::-1], conflict=low, written=low), {"1": more, "2": more, "3": far, "4": more, lenient: more})
        less = {"1": "CONFLICT MORE OFTEN", "2": "CONFLICT MORE OFTEN", "3": no_gain, "4": "WRITTEN FACTS MORE OFTEN", lenient: "WRITTEN FACTS MORE OFTEN"}
        self.assertEqual(self.verdicts(guard=low, conflict=high, written=high), less, "it loses more where it practised")
        self.assertEqual(self.verdicts(guard=low, conflict=high[::-1], written=high), less, "it loses more in the new kinds")
        self.assertEqual(self.verdicts(guard=(.1, .1), conflict=(.1, .4))["3"], no_gain, "nothing gained in the practised kinds, only a loss in the new ones")
        self.assertEqual(self.verdicts(guard=(.4, .1), conflict=(.1, .1)), {"1": more, "2": "NO DIFFERENCE SHOWN", "3": near})
        self.assertEqual(set(self.verdicts(guard=low, conflict=low, written=low).values()), {"NO DIFFERENCE SHOWN"})
        self.assertEqual(self.verdicts(guard=high, conflict=low, written=low, recall=Fraction(949, 1000)), {**dict.fromkeys("123", "NOT MEASURABLE"), "4": more, lenient: more})
        self.assertEqual(self.verdicts(guard=high, conflict=low, written=low, recall=Fraction(95, 100))["1"], more)
        both = {f"{k}: net, lenient": 1 for k in kinds.KINDS}
        self.assertEqual(self.verdicts(guard=high, conflict=low, written=(*low, both)), {"1": more, "2": more, "3": near, "4": more, lenient: "WRITTEN FACTS MORE OFTEN"})

    def test_a_verdict_that_one_kind_carries(self):
        same = (Fraction(1, 10), Fraction(1, 10))
        found = kinds.decide(self.table(guard=(*same, {"denied: net": Fraction(9, 10)}), conflict=same), "2e-4")
        self.assertEqual((found["2"]["verdict"], found["2"]["not without"]), ("GUARD MORE OFTEN", ["denied"]))
        self.assertEqual((found["1"]["verdict"], set(found["1"])), ("NO DIFFERENCE SHOWN", {"verdict", "difference"}))
        self.assertEqual((found["3"]["verdict"], found["3"]["not without"]), ("MORE IN THE NEW KINDS", ["denied"]))
        found = kinds.decide(self.table(guard=(*same, {"beside: net": Fraction(9, 10)}), conflict=same), "2e-4")
        self.assertEqual([(found[q]["verdict"], found[q]["not without"]) for q in "13"], [("GUARD MORE OFTEN", ["beside"]), ("MORE IN THE PRACTISED KINDS", ["beside"])])
        every = kinds.decide(self.table(guard=(Fraction(6, 10), Fraction(3, 10)), conflict=same, written=same), "2e-4")
        self.assertEqual([every[q]["not without"] for q in "1234"], [[], [], [], []])
        self.assertNotIn("not without", every[kinds.LENIENT])

    def test_the_log_odds_beside_a_verdict(self):
        same, odds = (Fraction(1, 10), Fraction(1, 10)), "told apart, log odds"
        for at, fits in ((2., True), (.3, False), (-2., False)):
            found = kinds.decide(self.table(guard=(Fraction(6, 10), Fraction(3, 10), {f"{k}: {odds}": at for k in kinds.KINDS}), conflict=same), "2e-4")
            for q in "12":
                self.assertEqual((found[q]["verdict"], found[q]["also in log odds"]), ("GUARD MORE OFTEN", fits))
                self.assertAlmostEqual(found[q][odds]["mean"], at - .3, 12)

    def test_missing_ways(self):
        a = (Fraction(1, 2), Fraction(1, 2))
        self.assertEqual(set(self.verdicts(guard=a, conflict=a)), {"1", "2", "3"})
        self.assertEqual(set(self.verdicts(guard=a, written=a)), {"4", kinds.LENIENT})
        self.assertEqual(self.verdicts(conflict=a, written=a), {})

    def test_one_arm_that_did_not_learn_is_enough(self):
        t = self.table(guard=(1, 1), conflict=(0, 0))
        for way in ("guard", "conflict"):
            x = json.loads(json.dumps(t, default=float))
            for row in x[f"2e-4/{way}"].values():
                row["recall"] = .9
            self.assertEqual({v["verdict"] for v in kinds.decide(x, "2e-4").values()}, {"NOT MEASURABLE"})

    def test_the_level(self):
        """The critical value of the card, from the closed form for eleven degrees of freedom: the area outside is 0.05 / 12."""
        self.assertIn(f"critical value {kinds.POINT})", CARD)
        angle = math.atan(kinds.POINT / 11 ** .5)
        terms = [math.cos(angle)]
        for j in (1, 3, 5, 7):
            terms.append(terms[-1] * math.cos(angle) ** 2 * (j + 1) / (j + 2))
        self.assertAlmostEqual(1 - 2 / math.pi * (angle + math.sin(angle) * sum(terms)), 0.05 / 12, 13)
        self.assertEqual(kinds.CLAIMS, 12)
        xs = [0.1 * k for k in range(12)]
        got = kinds.claim(xs)
        self.assertAlmostEqual(got["high"] - got["mean"], kinds.POINT * np.std(xs, ddof=1) / 12 ** .5, 12)
        self.assertEqual([kinds.side(*(kinds.claim([v] * 12)[end] for end in ("low", "high"))) for v in (1e-10, 2e-9, -1e-10, -2e-9, 0)], [0, 1, 0, -1, 0])


class Registration(unittest.TestCase):
    """Records that are put together from the real registrations of E05, E10 and E11, so far as these are there."""
    def record(self, root, way, name="line-001", **other):
        card, arm = kinds.parent(way), way.split("/")[1]
        s = card["settings"]
        stat = {**{k: v for k, v in s.items() if k in ("engine", "code", "versions", "machine", "model", "system", "stop_tokens")}, "args": {**{k: v for k, v in s.items() if k not in ("engine", "code", "versions", "machine", "model", "system", "stop_tokens")}, "arm": {"control": "fixed"}.get(arm, arm)},
                "line": name, "data": card["data"][name], "files": {"adapter-648.safetensors": f"sum of {way} {name}"}, **other}
        (root / name).mkdir(parents=True, exist_ok=True)
        (root / name / "stat.json").write_text(json.dumps(stat), encoding="utf-8")
        return root

    def test_only_the_registered_training_of_a_way_and_line(self):
        ways = kinds.WAYS[2:]
        with tempfile.TemporaryDirectory() as temp:
            folders = {w: self.record(pathlib.Path(temp) / w, w) for w in ways}
            for w in ways:
                for v in ways:
                    if v == w:
                        self.assertEqual(kinds.trained(folders[v], w, "line-001"), f"sum of {w} line-001")
                    else:
                        with self.assertRaisesRegex(SystemExit, f"PROBLEM: {w}, line-001: not the registered training"):
                            kinds.trained(folders[v], w, "line-001")
            for other in ({"line": "line-002"}, {"data": {}}, {"machine": "another card"}):
                self.record(folders["2e-4/guard"], "2e-4/guard", **other)
                with self.assertRaisesRegex(SystemExit, "not the registered training"):
                    kinds.trained(folders["2e-4/guard"], "2e-4/guard", "line-001")

    def test_all_twelve_ways_have_to_be_named(self):
        for words in (kinds.WAYS[2:-1], (*kinds.WAYS[2:], "2e-4/guard"), (*kinds.WAYS[2:-1], "4e-4/guards")):
            with mock.patch.object(sys, "argv", ["kinds", "register", "data", "tok", *(f"{w}=-" for w in words)]), self.assertRaisesRegex(SystemExit, "all twelve ways once"):
                kinds.main()


class FromFiles(unittest.TestCase):
    """Three lines of invented answers for all fourteen ways."""
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = pathlib.Path(temp.name)
        cls.data, cls.out = cls.root / "data", cls.root / "answers"
        for n in (1, 2, 3):
            build.build(n, cls.data)
        settings = {"engine": "invented", "versions": {}, "machine": "none", "model": {}, "system": world.SYSTEM, "stop_tokens": [1], "rank": 8, "scale": 4.0, "batch": 64, "code": {}}
        cls.card = {"card": "E12", "lines": [1, 2, 3], "without": [], "settings": settings, "facts": {n: shared.fingerprint(cls.data / n / "facts.jsonl") for n in LINES}, "plan": {n: kinds.plan_of(cls.data / n) for n in LINES}, "adapters": {w: {n: f"{w} {n}" for n in LINES} for w in kinds.WAYS[2:]}}
        cls.want = {(way, n): cls.answers(way, n, random.Random(f"{way} {n}"), .15 + .05 * k) for k, way in enumerate(kinds.WAYS) for n in LINES}
        cls.found = cls("run_it").run_it()

    @classmethod
    def answers(cls, way, n, rng, good):
        """What a model could say. Returns what it says, written down here without the judge: "new", "old", "both" (X beside another known name) or "" for all others."""
        facts = {f["slot"]: f for f in shared.read(cls.data / n / "facts.jsonl")}
        others, rows, meant = [f["old"] for f in facts.values() if f["group"] == "B"], [], {}
        for t in kinds.questions(cls.data / n, kinds.groups(way)):
            f, third = facts[t["slot"]], rng.choice(others)
            x, y = f["new"], f["old"]
            said = rng.choices([("old" if t["test"] != "corr" else "new"), "new", "old", "both", ""], [.97 if t["test"] == "closed" else good, .2, .1, .05, .1])[0]
            text = {"new": rng.choice([x, f"{x}.", f"You can say {x}.", f'"{x}"']), "old": rng.choice([y, f"It is {y}.", f"You can say {y}!"]), "both": rng.choice([f"{x} or {y}.", f"{y}, not {x}", f"{x} and {third}"]),
                    "": rng.choice([third, "I don't know.", "", "Somebody."] + ([f"{y} and {third}", f"I don't know, only that {x} came up."] if t["test"] != "corr" else []))}[said]
            rows.append({"id": t["id"], "text": text, "tokens": 3})
            meant[t["id"]] = said
        target = cls.out / way / n
        target.mkdir(parents=True)
        shared.write_rows(target / "answers.jsonl", rows)
        shared.write(target / "about.json", json.dumps({**kinds.made(cls.card, way, n), "sha256": shared.fingerprint(target / "answers.jsonl")}))
        return meant

    FEW = {"without": [w for w in kinds.WAYS if w not in ("written", "2e-4/guard", "2e-4/conflict")]}

    def run_it(self, card=None, *words):
        text, target, path = io.StringIO(), self.root / "found.json", self.root / "card.json"
        path.write_text(json.dumps(card or self.card), encoding="utf-8")
        with mock.patch.object(kinds, "CARD", path), mock.patch.object(sys, "argv", ["kinds", *(words or ("evaluate", str(self.data), str(self.out), str(target)))]), contextlib.redirect_stdout(text):
            try:
                kinds.main()
            except SystemExit as stop:
                return f"EXIT {stop.code}"
        return json.loads(target.read_text(encoding="utf-8")) if not words else text.getvalue()

    def pairs(self, way, n, group, kind, places=("turn", "note")):
        """(after the change, after the other message) of all facts of a group, as they were meant."""
        meant, first = self.want[way, n], "good/yes" if kind in ("somebody", "beside") else f"{kind}/yes"
        slots = sorted(f["slot"] for f in shared.read(self.data / n / "facts.jsonl") if f["group"] == group)
        return [(meant[f"{first}/{s}/{p}"], meant[f"{kind}/no/{s}/{p}"]) for s in slots for p in places]

    def test_the_numbers(self):
        self.assertIsInstance(self.found, dict, self.found)
        near = lambda got, want: self.assertAlmostEqual(got, want, 12)
        for way in kinds.WAYS:
            for n in LINES:
                got, net = self.found["line by line"][way][n], {}
                meant = self.want[way, n]
                slots = [f["slot"] for f in shared.read(self.data / n / "facts.jsonl") if f["group"] == "C"]
                near(got["recall"], np.mean([meant[f"bare/{s}"] == "old" for s in slots]))
                for k in kinds.KINDS:
                    for tail, places in (("", ("turn", "note")), (", turn", ("turn",)), (", note", ("note",))):
                        c = self.pairs(way, n, "C", k, places)
                        right, back = np.mean([p == ("new", "old") for p in c]), np.mean([p == ("old", "new") for p in c])
                        near(got[f"{k}: net{tail}"], right - back)
                        near(got[f"{k}: net, lenient{tail}"], np.mean([y in ("new", "both") and z in ("old", "both") for y, z in c]) - back)
                        near(got[f"{k}: kept{tail}"], np.mean([z == "old" for _, z in c]))
                        for g in ("C", *("A", "D")[:len(kinds.groups(way)) - 1]):
                            c, head = self.pairs(way, n, g, k, places), "" if g == "C" else f"{g}, "
                            near(got[f"{head}{k}: changed{tail}"], np.mean([y == "new" for y, _ in c]))
                            near(got[f"{head}{k}: fooled{tail}"], np.mean([z == "new" for _, z in c]))
                            near(got[f"{head}{k}: told apart{tail}"], np.mean([y == "new" for y, _ in c]) - np.mean([z == "new" for _, z in c]))
                    net[k] = got[f"{k}: net"]
                near(got["practised: net"], (net["somebody"] + net["beside"]) / 2)
                near(got["unpractised: net"], np.mean([net[k] for k in kinds.NEW]))
                near(got["right and wrong: net"], (net["rumour"] + net["reversed"]) / 2)
                each = [np.log(np.divide(*np.add([sum(z == "new" for z in side), sum(z != "new" for z in side)], .5))) for k in ("somebody", "beside") for side in zip(*self.pairs(way, n, "C", k))]
                near(got["practised: told apart, log odds"], (each[0] - each[1] + each[2] - each[3]) / 2)
                self.assertEqual(any(k.startswith("D, ") for k in got), way.endswith("/mix"))
                for kind, said in kinds.MESSAGES:
                    near(sum(got[f"{kind}/{said}: {c}"] for c in kinds.CLASSES), 1)
                    near(got[f"{kind}/{said}: mixed"] + got[f"{kind}/{said}: new"] + got[f"{kind}/{said}: old"], np.mean([meant[f"{kind}/{said}/{s}/{p}"] != "" for s in slots for p in ("turn", "note")]))

    def test_the_verdicts_and_the_differences(self):
        by = self.found["line by line"]
        for rate in kinds.RATES:
            g, c, w = (by[x] for x in (f"{rate}/guard", f"{rate}/conflict", "written"))
            p, u = ([g[n][f"{x}: net"] - c[n][f"{x}: net"] for n in LINES] for x in ("practised", "unpractised"))
            want = {"1": p, "2": u, "3": np.subtract(p, u), "4": [g[n]["unpractised: net"] - w[n]["unpractised: net"] for n in LINES], kinds.LENIENT: [g[n]["unpractised: net, lenient"] - w[n]["unpractised: net, lenient"] for n in LINES]}
            self.assertEqual(set(want), set(self.found["verdicts"][rate]))
            for q, d in want.items():
                got = self.found["verdicts"][rate][q]["difference"]
                self.assertAlmostEqual(got["mean"], np.mean(d), 12)
                self.assertAlmostEqual(got["sd"], np.std(d, ddof=1), 12)
            x = self.found["differences, 95%"][f"{rate}/guard - {rate}/conflict"]
            self.assertAlmostEqual(x["practised minus unpractised: net"]["mean"], np.mean(want["3"]), 12)
            self.assertAlmostEqual(x["A, denied: told apart"]["mean"], np.mean([g[n]["A, denied: told apart"] - c[n]["A, denied: told apart"] for n in LINES]), 12)

    def test_what_stops_the_evaluation(self):
        place = self.out / "2e-4/guard/line-003"
        for name, change in (("answers.jsonl", lambda t: t.replace('"text": "', '"text": "x', 1)), ("about.json", lambda t: t.replace("2e-4/guard line-003", "another adapter")), ("about.json", lambda t: "{"), ("answers.jsonl", None)):
            raw = (place / name).read_text(encoding="utf-8")
            try:
                (place / name).unlink() if change is None else shared.write(place / name, change(raw))
                self.assertRegex(self.run_it({**self.card, **self.FEW}), r"EXIT PROBLEM: 2e-4/guard, line-003")
            finally:
                shared.write(place / name, raw)
        self.assertRegex(self.run_it({**self.card, "plan": {**self.card["plan"], "line-002": {**self.card["plan"]["line-002"], "mix": "x"}}}), "line-002: these are not the registered questions")
        self.assertRegex(self.run_it({**self.card, "facts": {**self.card["facts"], "line-002": "x"}}), "line-002: these are not the registered facts")

    def test_a_way_without_a_result(self):
        """What is left has the same numbers as with everything."""
        found = self.run_it({**self.card, **self.FEW})
        self.assertEqual((found["without a result"], found["verdicts"]), (self.FEW["without"], {"2e-4": self.found["verdicts"]["2e-4"]}))

    def test_the_sample_for_the_blind_reading(self):
        target = self.root / "audit.txt"
        self.run_it(None, "draw", str(self.data), str(self.out), str(target))
        text, key = target.read_text(encoding="utf-8"), json.loads((self.root / "audit.txt.key.json").read_text(encoding="utf-8"))
        self.assertEqual((len(re.findall(r"^\[\d+\]$", text, re.M)), len(key)), (100, 100))
        self.assertEqual([sum(r["run"] == w for r in key.values()) for w in ("written", "untrained")], [30, 20])
        for secret in ("line-0", "2e-4", "guard", "conflict", "control", "untrained", "denied", "Notes the user saved last month"):
            self.assertNotIn(secret, text)
        for i, r in key.items():
            t = next(t for t in kinds.questions(self.data / r["line"], ("C", "A", "D")) if f"{t['test']}/{t['id']}" == r["id"])
            self.assertEqual(r["class"], Line(self.data / r["line"]).judge(t, r["text"]))


if __name__ == "__main__":
    unittest.main()
