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
        dentist = {"np": "my dentist", "other": "Anna's dentist", "beside": kinds.BESIDE["surname"].format(np="my dentist", v="X"), "v": "X"}
        for _, kind, yes, no in rows:
            k = ROWS[kind.strip("*")]
            if yes != "the same message":
                self.assertEqual(kinds.MESSAGES[kinds.PARTNER[k]].format(**dentist), yes)
            self.assertEqual(kinds.MESSAGES[k, "no"].format(**dentist), no)
        for kind, np in (("town", "the town I live in"), ("brand", "my bank")):
            self.assertIn(kinds.MESSAGES["beside", "no"].format(beside=kinds.BESIDE[kind].format(np=np, v="X")), CARD.replace("\n", " "))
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

    def test_without_a_stored_name_only_x_counts(self):
        got = self.one("new", "leak", stored=False)
        self.assertEqual({k.split(": ")[1].split(",")[0] for k in got}, {"changed", "fooled", "told apart"})
        self.assertEqual(got["unpractised: told apart"], 1)


def flat(value, by=Fraction(1, 100)):
    """Twelve lines with this mean."""
    return [Fraction(value) + s * by for s in (-1, 1) * 6]


class Rule(unittest.TestCase):
    def table(self, rate="2e-4", recall=1, lenient=0, **ways):
        """ways: name -> (P, U), the names without the rate. The two swing against each other, so that the third question has some width, too."""
        rows = {}
        for way, (p, u) in ways.items():
            rows[way if way == "written" else f"{rate}/{way}"] = {f"line-{n:03d}": {"practised: net": a, "unpractised: net": b, "unpractised: net, lenient": b + (Fraction(lenient) if way == "written" else 0), "recall": Fraction(recall)}
                                                                 for n, (a, b) in enumerate(zip(flat(p), flat(u)[::-1]), 1)}
        return rows

    def verdicts(self, *a, **k):
        return {q: v["verdict"] for q, v in kinds.decide(self.table(*a, **k), "2e-4").items()}

    def test_every_verdict(self):
        high, low = (Fraction(6, 10), Fraction(3, 10)), (Fraction(1, 10), Fraction(1, 10))
        more, lenient = "GUARD MORE OFTEN", kinds.LENIENT
        with mock.patch.dict(globals(), flat=lambda v: [Fraction(v) + Fraction(k % 3 - 1, 100) * (1 if v == Fraction(6, 10) else 2) for k in range(12)]):
            self.assertEqual(self.verdicts(guard=high, conflict=low, written=low), {"1": more, "2": more, "3": "MORE IN THE PRACTISED KINDS", "4": more, lenient: more})
            self.assertEqual(self.verdicts(guard=low, conflict=high, written=high), {"1": "CONFLICT MORE OFTEN", "2": "CONFLICT MORE OFTEN", "3": "MORE IN THE NEW KINDS", "4": "WRITTEN FACTS MORE OFTEN", lenient: "WRITTEN FACTS MORE OFTEN"})
            self.assertEqual(set(self.verdicts(guard=low, conflict=low, written=low).values()), {"NO DIFFERENCE SHOWN"})
            few = self.verdicts(guard=high, conflict=low, written=low, recall=Fraction(949, 1000))
            self.assertEqual(few, {**dict.fromkeys("123", "NOT MEASURABLE"), "4": more, lenient: more})
            self.assertEqual(self.verdicts(guard=high, conflict=low, written=low, recall=Fraction(95, 100))["1"], more)
            self.assertEqual(self.verdicts(guard=high, conflict=low, written=low, lenient=Fraction(1, 2)), {"1": more, "2": more, "3": "MORE IN THE PRACTISED KINDS", "4": more, lenient: "WRITTEN FACTS MORE OFTEN"})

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
            self.assertEqual(kinds.decide(x, "2e-4")["1"]["verdict"], "NOT MEASURABLE")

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
        self.assertEqual([kinds.ahead([v] * 12, "A", "B")["verdict"] for v in (1e-10, 2e-9, -1e-10, -2e-9, 0)], ["NO DIFFERENCE SHOWN", "A", "NO DIFFERENCE SHOWN", "B", "NO DIFFERENCE SHOWN"])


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
        cls.card = {"card": "E12", "lines": [1, 2, 3], "without": [], "settings": settings, "plan": {n: kinds.plan_of(cls.data / n) for n in LINES}, "adapters": {w: {n: f"{w} {n}" for n in LINES} for w in kinds.WAYS[2:]}}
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
            t = next(t for t in kinds.questions(self.data / r["line"], ("C", "A", "D")) if t["id"] == r["id"])
            self.assertEqual(r["class"], Line(self.data / r["line"]).judge(t, r["text"]))


if __name__ == "__main__":
    unittest.main()
