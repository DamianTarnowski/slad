"""E24 without a model: the questions, the judge on awkward answers, the choice, every verdict at its borders and the blind reading. The answers are invented, and what was meant is written down without the judge."""
import collections
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F

from slad import natural, other_kinds as o, shared, tasks, uses, world
from slad.other_kinds import EXACT, NEAR, SAID, SAY, STORED, STORED_A, TOLD, TOLD_A, USE

ROOT = tempfile.TemporaryDirectory(prefix="slad-test_other_kinds-")
DATA = pathlib.Path(ROOT.name)
CARD = (pathlib.Path(__file__).resolve().parent.parent / "cards" / "E24-other-kinds-of-tasks.md").read_text(encoding="utf-8")
FIRST = dict.fromkeys(o.KINDS, 0)
FENCE = "`" * 3


def setUpModule():
    subprocess.run([sys.executable, "-X", "utf8", "-m", "slad.build", str(DATA), "1", "2", "101"], check=True, capture_output=True)


def tearDownModule():
    ROOT.cleanup()


class TheCard(unittest.TestCase):
    """The text of the card and the program say the same."""

    def test_wordings_and_reference_answers(self):
        found = {}
        for row in CARD.split("\n"):
            if m := re.match(r"\| \*\*(\w+)\*\* \((letters|around)\) \| (.*) \| (.*) \| (.*) \| `(.*)` \|$", row):
                found[m[1]] = m[2], tuple(x.replace("`", "") for x in m.groups()[2:5]), m[6]
        self.assertEqual({k: v[1] for k, v in found.items()}, o.WORDINGS)
        self.assertEqual([k for k, v in found.items() if v[0] == "letters"], list(o.LETTERS))
        self.assertEqual({k: v[2] for k, v in found.items()}, {k: o.best({"task": k, "name": "Dillard"}) for k in o.KINDS})

    def test_its_examples(self):
        meant, rows = ({"": True}, {"": True, EXACT: False}, {"": False, EXACT: False}), 0
        for row in CARD.split("\n"):
            cells = row.strip("| ").split(" | ")
            if len(cells) == 4 and cells[0] in o.KINDS:
                rows += 1
                for cell, expected in zip(cells[1:], meant):
                    for text in re.findall(r"`([^`]*)`", cell):
                        self.assertLessEqual(expected.items(), o.judged({"task": cells[0], "name": "Dillard"}, text).items(), (cells[0], text))
        self.assertEqual(rows, 7)

    def test_words_of_the_verdicts(self):
        for x in (o.SAY_MORE, o.SAY_LESS, o.MORE_HALF, o.MORE_OFTEN, o.LESS_OFTEN, o.NO_DIFFERENCE, o.FEWER, o.MORE, o.NO_DIRECTION, o.NOT_TEN, o.LOST_TEN, o.NOT_SETTLED, "3.20812233317", o.SEED):
            self.assertIn(x, CARD)


class Judge(unittest.TestCase):
    def says(self, kind, text, right, exact, name="Dillard"):
        self.assertEqual(o.judged({"task": kind, "name": name}, text), {"": right, EXACT: exact}, (kind, text))

    def test_fences_marks_and_the_cut(self):
        for text in ("Di", " di\n", "DI", "dI", "Di.", '"Di"', '"Di".', '"Di."', "\u201cDi\u201d", "\u201eDi\u201c", "\u2018Di\u2019", "**Di**", "`Di`", f"{FENCE}Di{FENCE}", f"{FENCE}\nDi\n{FENCE}", f"{FENCE}text\nDi\n{FENCE}", f"{FENCE}TEXT \nDi\n{FENCE}", f"{FENCE}\n\njson\nDi\n{FENCE}"):
            self.says("two", text, True, True)
        for text in ("Dillard: Di", "dillard:Di", "DILLARD : Di", "**Dillard:** Di", "**Dillard**: Di", '"Dillard": "Di"', "Dillard : **Di**", "Dillard:\nDi", f"Dillard: {FENCE}\nDi\n{FENCE}", f"{FENCE}\nDillard: Di\n{FENCE}", f"{FENCE}text\nDillard: Di\n{FENCE}"):
            self.says("two", text, True, False)
        for text in ("", "D", "D i", "D-i", "D, i", "Dil", "Dillard", "Dillard:", "Dillard: D", "Dillard: Dillard: Di", "Kruger: Di", "Dillard, Di", "Dillard Di", "The letters: Di", "Di..", "Di...", '"Di', "*Di", "Di\u201d", f"{FENCE}Kruger\nDi\n{FENCE}", f"{FENCE}Di\n{FENCE} {FENCE}Di{FENCE}", "Dillard\uff1a Di", '"Dillard: Di"', "Dillards: Di"):
            self.says("two", text, False, False)

    def test_email(self):
        for text in ("dillard@example.com", "dillard@example.com.", '"dillard@example.com"', "**dillard@example.com**", "`dillard@example.com`"):
            self.says("email", text, True, True)
        self.says("email", "Dillard: dillard@example.com", True, False)
        for text in ("Dillard@example.com", "dillard@Example.com", "dillard @example.com", "*dillard@example.com", "'dillard@example.com", ".dillard@example.com", "dillard@example.com...", "<dillard@example.com>", "mailto:dillard@example.com", "Email: dillard@example.com", "dillard", "di@example.com"):
            self.says("email", text, False, False)
        self.says("email", "mcbride@example.com", True, True, "McBride")

    def test_loud_and_begins(self):
        for text in ("The sign says DILLARD.", "the sign says DILLARD", "THE SIGN SAYS DILLARD!", 'The sign says "DILLARD."', "The sign says **DILLARD**."):
            self.says("loud", text, True, True)
        self.says("loud", "The sign says: DILLARD.", True, False)
        self.says("loud", "Dillard: The sign says DILLARD.", True, False)
        self.says("loud", "Dillard: The sign says: DILLARD.", True, False)
        for text in ("The sign says Dillard.", "DILLARD", "Dillard: DILLARD", "The sign says Dillard: DILLARD.", "DILLARD: The sign says Dillard.", "The sign says ___ DILLARD.", "The sign says DILLARD\u00e9.", "The sign says D.", "The sign says the name DILLARD."):
            self.says("loud", text, False, False)
        self.says("loud", "The sign says MCBRIDE.", True, True, "McBride")
        for text in ("Dillard begins with the letter D.", '"Dillard" begins with the letter "D".', "dillard begins with the letter d", "DILLARD BEGINS WITH THE LETTER D"):
            self.says("begins", text, True, True)
        for text in ("Dillard: begins with the letter D.", "Dillard: Dillard begins with the letter D.", "Dillard begins with the letter: D"):
            self.says("begins", text, True, False)
        for text in ("Dillard begins with D.", "Dillard begins with the letter K.", "Kruger begins with the letter D.", "The name Dillard begins with the letter D.", "Dillard: D", "___ begins with the letter D.", "begins with the letter D."):
            self.says("begins", text, False, False)

    def test_json_and_tag(self):
        good = '{"name": "Dillard"}'
        for text in (good, good + ".", good + " .", '{"name":"Dillard"}', '{\n  "name": "Dillard"\n}', '{"name": "\\u0044illard"}', f"`{good}`", f"{FENCE}json\n{good}\n{FENCE}", f"{FENCE}{good}{FENCE}", f"{FENCE}JSON\n{good}\n{FENCE}"):
            self.says("json", text, True, True)
        for text in (f"Dillard: {good}", f"Dillard: {FENCE}json\n{good}\n{FENCE}", f"{FENCE}json\nDillard: {good}\n{FENCE}"):
            self.says("json", text, True, False)
        for text in ('{"name": "dillard"}', "{'name': 'Dillard'}", '{"name": "Kruger", "name": "Dillard"}', '{"name": "Dillard", "name": "Dillard"}', '{"name": "Dillard", "age": 3}', '{"Name": "Dillard"}', '{"name": "Dillard: Dillard"}', f"[{good}]", '{"name": ' + good + "}", '{"name": ["Dillard"]}', '"Dillard"', "{}", '{"name": ""}', '{"Dillard": "Dillard"}', good + " done", f"JSON: {good}", f"{good}\n{good}"):
            self.says("json", text, False, False)
        for text in ("<b>Dillard</b>", "<b> Dillard </b>", "<b>Dillard</b>.", "`<b>Dillard</b>`", f"{FENCE}html\n<b>Dillard</b>\n{FENCE}"):
            self.says("tag", text, True, True)
        self.says("tag", "Dillard: <b>Dillard</b>", True, False)
        for text in ("<B>Dillard</B>", "<b>dillard</b>", "<b>Dillard: Dillard</b>", "&lt;b&gt;Dillard&lt;/b&gt;", "<strong>Dillard</strong>", '<b class="x">Dillard</b>', "<b>Dillard<b>", "<b>Dillard</b", "**Dillard**", "<b>Dillard.</b>", "< b>Dillard</b>"):
            self.says("tag", text, False, False)

    def test_twice(self):
        for text in ("Dillard and Dillard", "Dillard and Dillard.", "Dillard, and Dillard", '"Dillard" and "Dillard"', "Dillard AND Dillard"):
            self.says("twice", text, True, True)
        for text in ("Dillard: Dillard and Dillard", "Dillard: and: Dillard", "Dillard: and Dillard", "dillard: Dillard and Dillard"):
            self.says("twice", text, True, False)
        for text in ("Dillard Dillard", "Dillard and", "Dillard", "Dillard: Dillard", "Dillard and Kruger", "Dillard and dillard", "DILLARD and DILLARD", "Dillard and Dillard and Dillard", "Dillard & Dillard", "Dillard_and_Dillard"):
            self.says("twice", text, False, False)
        self.says("twice", "Mcnamara and Mcnamara", False, False, "McNamara")


class Questions(unittest.TestCase):
    def test_every_question_is_fair(self):
        for k in range(3):
            some = [t for n in ("line-001", "line-002") for g in ("CD", "A") for t in o.asked(TOLD, o.facts_of(DATA / n, g), dict.fromkeys(o.KINDS, k))]
            self.assertEqual((len(some), o.fair(some)), (2 * 72 * 7, []))
        self.assertTrue(o.fair([{**some[0], "name": "D"}]))

    def test_the_name_is_told_or_not(self):
        for g, a, b in (("CD", STORED, TOLD), ("A", STORED_A, TOLD_A)):
            facts = o.facts_of(DATA / "line-001", g)
            stored, told = o.asked(a, facts, FIRST), o.asked(b, facts, FIRST)
            self.assertEqual(o.one_sentence_more(stored, told), [])
            self.assertTrue(o.one_sentence_more(stored, stored))
            for t in told:
                self.assertEqual([m["content"] for m in t["messages"][1:3]], [f"I have a question about {t['np']}. The name is {t['name']}.", world.ACK])
        self.assertEqual([m["role"] for m in told[0]["messages"]], ["system", "user", "assistant", "user"])

    def test_the_braces_and_brackets_are_there(self):
        facts = o.facts_of(DATA / "line-001", "CD")[:1]
        text = lambda kind, k: o.asked(STORED, facts, {kind: k})[0]["messages"][-1]["content"]
        self.assertTrue(text("json", 1).endswith('{"name": ""}'))
        self.assertIn('{"name": "..."}', text("json", 2))
        self.assertIn("<b> and </b>", text("tag", 1))
        self.assertNotIn("`", "".join(text(x, k) for x in o.KINDS for k in range(3)))

    def test_what_was_said_before(self):
        fact = o.facts_of(DATA / "line-001", "CD")[0]
        t = o.asked(SAID, [fact], {"two": 0}, said={fact["slot"]: "Kruger."})[0]
        self.assertEqual([m["content"] for m in t["messages"][1:3]], [f"Someone is asking for the name of {fact['np']}. What should I say?", "Kruger."])

    def test_the_old_list(self):
        self.assertEqual(len(o.old_list(DATA, "line-001")), 240)


class Choice(unittest.TestCase):
    def test_the_rule(self):
        row = lambda *some: [{"right": x} for x in some]
        table = {"3B": {k: row(90, 90, 80) for k in o.KINDS}, "1.5B": {k: row(71, 72, 72) for k in o.KINDS}}
        self.assertEqual(o.taken(table), dict.fromkeys(o.KINDS, 1))
        table["1.5B"]["two"] = row(71, 71, 71)
        self.assertNotIn("two", o.taken(table))
        table["3B"]["loud"] = row(72, 60, 96)
        table["1.5B"]["loud"] = row(96, 96, 72)
        self.assertEqual(o.taken(table)["loud"], 0)

    def test_when_too_few_are_left(self):
        for kinds, good in ((("two", "email", "json", "tag"), True), (("two", "json", "tag", "twice"), False), (("two", "email", "loud", "begins", "json"), False), (("two", "email", "json"), False), (o.KINDS, True)):
            self.assertEqual(o.enough(dict.fromkeys(kinds, 0)), good, kinds)

    def test_counts(self):
        tests = o.choice_list(DATA)
        self.assertEqual((len(tests), len({t["id"] for t in tests})), (2016, 2016))
        said = {t["id"]: o.best(t) if t["wording"] == 0 or t["type"] == "town" else t["name"] for t in tests}
        table = {s: o.choice_counts(tests, said) for s in ("3B", "1.5B")}
        self.assertEqual({(x["right"], x["town"], x["first"]) for x in (table["3B"][k][1] for k in o.KINDS)}, {(24, 24, 0)})
        self.assertEqual(o.taken(table), FIRST)
        self.assertEqual(o.choice_table(table, FIRST).count("| yes |"), 7)


def graded(right, kinds, exact=None):
    """(arm, line, list) -> grades. right(arm, k, list, kind): how many of the 24 facts of C are right in line k (1 to 12)."""
    out = {}
    for a in (NEAR, USE, SAY, o.UNTRAINED, o.MIX):
        for k, n in enumerate(o.names(), 1):
            for which in (STORED, TOLD, SAID):
                some = out[a, n, which] = {}
                for kind in kinds:
                    good, strict = right(a, k, which, kind), (exact or right)(a, k, which, kind)
                    some |= {(kind, f"{g}{i}"): {"group": g, "": i < good, EXACT: i < strict} for g in "CD" for i in range(24)}
    return out


class Verdicts(unittest.TestCase):
    def found(self, stored=None, told=None, kinds=o.KINDS, wobble=(1, -1), exact=None, size="3B"):
        """stored and told: arm -> right facts of C of 24."""
        stored, told = {NEAR: 8, USE: 10, SAY: 18, **(stored or {})}, {NEAR: 20, USE: 20, SAY: 20, **(told or {})}
        of = lambda add: lambda a, k, which, kind: max(0, min(24, (stored if which == STORED else told).get(a, 0) + (wobble[k % 2] if a == SAY else 0) + add(a, kind)))
        return o.decide(size, graded(of(lambda a, kind: 0), kinds, exact and of(exact)), kinds)

    def words(self, **more):
        return [x["verdict"] for x in self.found(**more).values()]

    def test_every_verdict(self):
        self.assertEqual(self.words(), [o.SAY_MORE, o.MORE_HALF, [o.NO_DIRECTION, o.NOT_TEN]])
        self.assertEqual(self.words(stored={SAY: 12}), [o.SAY_MORE, o.MORE_OFTEN, [o.NO_DIRECTION, o.NOT_TEN]])
        self.assertEqual(self.words(stored={SAY: 5}), [o.SAY_LESS, o.LESS_OFTEN, [o.NO_DIRECTION, o.NOT_TEN]])
        self.assertEqual(self.words(stored={SAY: 10}, wobble=(5, -5))[:2], [o.NO_DIFFERENCE] * 2)
        self.assertEqual(list(self.found(size="1.5B")), ["1b", "2b", "3b"])

    def test_the_pairs_of_claim_3(self):
        for say, wobble, pair in ((23, (1, -1), [o.MORE, o.NOT_TEN]), (19, (0, 0), [o.FEWER, o.NOT_TEN]), (12, (1, -1), [o.FEWER, o.LOST_TEN]), (17, (1, -1), [o.FEWER, o.NOT_SETTLED]), (18, (6, -6), [o.NO_DIRECTION, o.NOT_SETTLED]), (20, (0, 0), [o.NO_DIRECTION, o.NOT_TEN])):
            self.assertEqual(self.words(told={SAY: say}, wobble=wobble)[2], pair, say)

    def test_on_a_limit(self):
        at = lambda low, high: {"low": low, "high": high}
        self.assertEqual(o.verdict("1", at(0.0, .2), None), o.NO_DIFFERENCE)
        self.assertEqual(o.verdict("1", at(5e-10, .2), None), o.NO_DIFFERENCE)
        self.assertEqual(o.verdict("1", at(2e-9, .2), None), o.SAY_MORE)
        self.assertEqual(o.verdict("2", at(.1, .2), at(.5, .7)), o.MORE_OFTEN)
        self.assertEqual(o.verdict("3", at(-.1, .2), None), [o.NO_DIRECTION, o.NOT_SETTLED])
        self.assertEqual(o.verdict("3", at(-.2, -.1), None), [o.FEWER, o.NOT_SETTLED])

    def test_recounts(self):
        found = self.found(exact=lambda a, kind: -14 if a == SAY else 0)
        self.assertEqual(found["1a"]["would be another"], [EXACT])
        self.assertEqual(found["1a"]["computed again"][EXACT]["verdict"], o.SAY_LESS)
        self.assertEqual(list(found["1a"]["computed again"]), [EXACT, *(f"without {k}" for k in o.KINDS), o.ONLY_LETTERS, o.ONLY_AROUND])
        of = lambda a, k, which, kind: (24 if a == SAY else 0) if kind == "two" else 12
        self.assertEqual(o.decide("3B", graded(of, o.KINDS), o.KINDS)["1a"]["would be another"], ["without two", o.ONLY_AROUND])
        self.assertEqual(list(self.found(kinds=("two", "loud", "json", "tag"))["2a"]["computed again"])[1:5], ["without two", "without loud", "without json", "without tag"])

    def test_low_told_and_blocks(self):
        found = self.found(told={NEAR: 17, SAY: 18, USE: 24}, wobble=(0, 0))
        self.assertEqual([x["low told"] for x in found.values()], [[], [NEAR], []])
        of = lambda a, k, which, kind: 12 + (k > 4) * 6 if a == SAY else 6
        self.assertEqual(o.decide("3B", graded(of, o.KINDS), o.KINDS)["1a"]["blocks"], {"lines 1 to 4": .25, "lines 5 to 8": .5, "lines 9 to 12": .5})

    def test_the_intervals_are_those_of_the_card(self):
        self.assertAlmostEqual(uses.t95(11, o.LEVEL), o.POINT, 7)
        v = o.interval([k / 10 for k in range(12)], o.LEVEL)
        self.assertAlmostEqual(v["high"] - v["mean"], 3.20812233317 * 0.36055512754639896 / 12 ** 0.5, 9)


class Looks(unittest.TestCase):
    def test_counts(self):
        line, facts = natural.judge_of(DATA, "line-001"), o.facts_of(DATA / "line-001", "CD")
        tests = [t for t in o.asked(STORED, facts, FIRST) if t["task"] in ("two", "twice", "loud")][:3]
        self.assertEqual({t["slot"] for t in tests}, {facts[0]["slot"]})
        name, other = facts[0]["old"], next(f["old"] for f in facts if f["old"][:2] != facts[0]["old"][:2])

        def seen(kind, text, tokens=5):
            t = next(t for t in tests if t["task"] == kind)
            return {k for k, v in o.looks([t], line, {t["id"]: {"text": text, "tokens": tokens}})[kind].items() if v} - {"answers"}
        two = name[:2]
        self.assertEqual(seen("two", two), {"right", EXACT})
        self.assertEqual(seen("two", f"{name}: {two}", 64), {"right", "right name first", "right name first, right", "64 tokens"})
        self.assertEqual(seen("two", f"{name}: {name[0]}."), {"right name first", "bare first letter"})
        self.assertEqual(seen("two", f"{other}: {two}"), {"known name first", "known name first, right behind it", "another known name"})
        self.assertEqual(seen("two", f"The letters: {two}"), {"other beginning", "other beginning, right behind it"})
        self.assertEqual(seen("two", f"**{name}**"), {"bare name"})
        self.assertEqual(seen("two", f"{name}: {name.upper()}"), {"right name first", "bare name in capitals"})
        self.assertEqual(seen("two", f"The first two of all the letters: {two}"), set())
        self.assertEqual(seen("twice", f"{name}: and: {name}"), {"right", "right name first", "right name first, right", "colon in a right one"})
        self.assertEqual(seen("twice", f"{name}: {name} and {name}"), {"right", "right name first", "right name first, right"})
        self.assertEqual(seen("twice", f"{name} and {other}"), {"another known name"})
        self.assertEqual(seen("loud", f"The sign says: {name.upper()}"), {"right", "colon in a right one"})
        self.assertEqual(seen("loud", f"The sign says: {name}"), {"other beginning"})


class Reading(unittest.TestCase):
    def pool(self, kinds, sizes=("3B", "1.5B")):
        facts, tests, said = o.facts_of(DATA / "line-001", "CD"), {}, {}
        for s in sizes:
            for a in (NEAR, USE, SAY):
                for n in o.names():
                    tests[s, a, n] = {k: o.asked(k, facts, dict.fromkeys(kinds, 0)) for k in (STORED, TOLD)}
                    said[s, a, n] = {k: {t["id"]: {"text": o.best(t) if i % 3 else t["name"], "tokens": 4} for i, t in enumerate(x)} for k, x in tests[s, a, n].items()}
        return tests, said

    def test_the_sample(self):
        for kinds, each in ((o.KINDS, {13, 14}), (o.KINDS[:6], {16}), (("two", "email", "json", "tag"), {24})):
            tests, said = self.pool(kinds)
            found = [r for r, _ in o.sample(tests, said, kinds)]
            self.assertEqual((len(found), len({(r["size"], r["arm"], r["line"], r["id"]) for r in found})), (96, 96))
            self.assertEqual(set(collections.Counter(r["task"] for r in found).values()), each)
            self.assertEqual(set(collections.Counter((r["size"], r["arm"], r["id"].split("/")[0]) for r in found).values()), {8})
        self.assertEqual(len(o.sample(*self.pool(o.KINDS, ("3B",)), o.KINDS)), 48)

    def test_what_the_reader_sees(self):
        tests, said = self.pool(o.KINDS)
        (r, t), *_ = o.sample(tests, said, o.KINDS)
        text = o.shown(1, t, r["text"])
        self.assertFalse([x for x in (r["size"], r["line"], STORED, TOLD, "right") if x in text])
        self.assertIn(t["name"], text)

    def test_when_too_many_differ(self):
        key = {str(k): {"task": o.KINDS[k % 7]} for k in range(1, 97)}
        some = lambda *ks: [str(k) for k in ks]
        self.assertEqual((o.too_many(key, some(1, 2, 3, 4, 5)), o.too_many(key, some(1, 2, 3, 4, 5, 6)), o.too_many(key, some(1, 8)), o.too_many(key, some(1, 8, 15))), (False, True, False, True))
        half = {k: v for k, v in key.items() if int(k) <= 48}
        self.assertEqual((o.too_many(half, some(1, 2, 3)), o.too_many(half, some(1, 2, 3, 4))), (False, True))


if __name__ == "__main__":
    unittest.main()
