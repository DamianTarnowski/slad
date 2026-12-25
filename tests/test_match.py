"""E26 without a model: the examples of the new arm, the questions, every verdict at its borders, the four numbers and the blind reading. The answers are invented, and what was meant is written down without the judge."""
import collections
import json
import pathlib
import random
import re
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F

from slad import build_match, build_tasks, build_when, match as m, natural, shared, tasks, uses, world
from slad.match import COLD_OTHER, COLD_OWN, EXACT, J, MATCH, NEW_OTHER, NEW_OWN, O, OTHER, STORED, TOLD, W, WHEN

ROOT = tempfile.TemporaryDirectory(prefix="slad-test_match-")
DATA = pathlib.Path(ROOT.name)
CARD = (pathlib.Path(__file__).resolve().parent.parent / "cards" / "E26-whose-name-was-told.md").read_text(encoding="utf-8")


def setUpModule():
    for step in m.BUILT:
        subprocess.run([sys.executable, "-X", "utf8", "-m", f"slad.{step}", str(DATA), "1", "2"], check=True, capture_output=True)


def tearDownModule():
    ROOT.cleanup()


def facts(n):
    return {f["slot"]: f for f in shared.read(DATA / f"line-{n:03d}" / "facts.jsonl")}


class TheCard(unittest.TestCase):
    def test_words_and_numbers(self):
        for x in (m.MORE_HALF, m.MORE_OFTEN, m.LESS_OFTEN, m.NO_DIFFERENCE, m.FEWER, m.MORE, m.NO_DIRECTION, m.NOT_TEN, m.LOST_TEN, m.NOT_SETTLED, m.BOTH_HALVES, m.ONE_HALF, m.NEITHER_HALF, str(m.POINT), m.SEED, "slad-E26-match-n", "slad-E26-names-n", "1, 2, 2, 3, 3, 4, 4, 5, 5", world.ACK,
                  "I have a question about my dentist. The name of my landlord is Dubois.", "The name of my dentist (my landlord) is Mulligan.", "The name of Mark's dentist is Mulligan.", "For my landlord, the right name is Dubois.", "Dubois is the right name for my landlord."):
            self.assertIn(x, CARD)
        self.assertEqual(len(m.CLAIMS), 8)
        self.assertAlmostEqual(uses.t95(11, m.LEVEL), m.POINT, 9)


class Training(unittest.TestCase):
    def test_only_the_turn_before_is_another(self):
        for n in (1, 2):
            folder, f = DATA / f"line-{n:03d}", facts(n)
            _, task, told = build_when.plan(n, folder)
            of_c = [x["old"] for x in f.values() if x["group"] == "C"]
            for arm in ("fixed", "guard"):
                new, old = (shared.read(folder / f"train-{arm}-{x}.jsonl") for x in (MATCH, WHEN))
                seen, others, words = collections.Counter(), collections.Counter(), collections.Counter()
                for i, (a, b) in enumerate(zip(new, old, strict=True)):
                    if a == b:
                        continue
                    self.assertEqual({k: v for k, v in a.items() if k != "messages"}, {k: v for k, v in b.items() if k != "messages"})
                    self.assertEqual(a["messages"][:1] + a["messages"][2:], b["messages"][:1] + b["messages"][2:])
                    mine, found = f[a["slot"]], re.fullmatch(r"Next comes a question about (.+?)\. (?:For (.+), the right name is (.+)|(.+) is the right name for (.+))\.", a["messages"][1]["content"])
                    np, name = (found[2], found[3]) if found[2] else (found[5], found[4])
                    self.assertEqual(found[1], mine["np"])
                    (whose,) = [x for x in f.values() if x["np"] == np]
                    self.assertEqual((name, whose["group"], whose["type"]), (whose["old"], "D", mine["type"]))
                    self.assertEqual((whose is mine, a["answer"].startswith(f"{mine['old']}: ")), (i in told, i not in told))
                    seen[a["slot"], a["task"], i in told] += 1
                    words[i in told, bool(found[2])] += 1
                    others[np] += whose is not mine
                self.assertEqual((len(seen), set(seen.values())), (144, {3}))
                self.assertEqual((set(words.values()), len(words)), ({108}, 4))
                self.assertEqual(sorted(others.values()), [9] * 24)
                shown = " ".join(x["content"] for i, r in enumerate(new) if i in task for x in r["messages"])
                self.assertEqual([x for x in of_c if re.search(rf"\b{re.escape(x)}\b", shown)], [])

    def test_the_draw(self):
        folder, f = DATA / "line-001", facts(1)
        rows, _ = build_tasks.places(folder)
        k, change = build_match.chosen(1, folder)
        self.assertEqual(build_match.plan(1, folder), build_match.plan(1, folder))
        self.assertEqual({x: len(v) for x, v in change.items()}, {"own": 216, "other": 216})
        _, told = build_match.plan(1, folder)
        for at, slot in enumerate(s for s, x in f.items() if x["group"] == "D"):
            mine = [(s == slot, w) for i, (s, w) in told.items() if rows[i]["slot"] == slot]
            self.assertEqual(collections.Counter(mine), {(False, 0): 5 - at % 2, (False, 1): 4 + at % 2, (True, 0): 4 + at % 2, (True, 1): 5 - at % 2})
            self.assertEqual(sorted(collections.Counter(s for i, (s, _) in told.items() if rows[i]["slot"] == slot and s != slot).values()), [1, 2, 2, 2, 2])

    def test_checksums_and_old_files(self):
        for n in (1, 2):
            sums, reg = shared.checksums(DATA / f"line-{n:03d}"), json.loads((pathlib.Path("cards") / "E25-3B.json").read_text(encoding="utf-8"))["data"][f"line-{n:03d}"]
            self.assertEqual({k: sums[k] for k in reg}, reg)
            self.assertEqual(set(sums) - set(reg), {"train-fixed-match.jsonl", "train-guard-match.jsonl"})

    def test_it_stops_at_a_row_that_is_no_task(self):
        folder = DATA / "line-001"
        rows = shared.read(folder / "train-fixed-when.jsonl")
        with self.assertRaises(SystemExit):
            build_match.training(folder, "fixed-match", {next(i for i, r in enumerate(rows) if "task" not in r): (rows[0]["slot"], 0)})


class Questions(unittest.TestCase):
    def test_lists(self):
        for size, second in (("3B", 144), ("1.5B", 1008)):
            got = {a: {k: len(v) for k, v in m.lists_of(size, DATA / "line-001", a).items()} for a in m.ASKED}
            old = {"stored": 240, "told": 240, "filler": 72, "other": 72, "called": 72, "second": second, "stored-A": 120, "told-A": 120}
            six, four = dict.fromkeys(("new-own", "new-other", "cold-own", "cold-other", "own", "mark"), 72), ("new-own", "new-other", "cold-own", "cold-other")
            near = {"near-own": 72, "near-other": 72}
            self.assertEqual(got, {"again": {"stored": 240}, MATCH: {**old, **six, **near, **{f"{k}-A": 72 for k in four}}, WHEN: {**six, **near}, "say": six, "use": six, "mix": {**dict.fromkeys(four, 72), **{f"{k}-D": 72 for k in four}}, "untrained": dict.fromkeys(four, 72)})

    def test_the_old_lists_are_those_of_e25(self):
        for size in ("3B", "1.5B"):
            lists, old = m.lists_of(size, DATA / "line-002", MATCH), json.loads((pathlib.Path("cards") / f"E25-{size}.json").read_text(encoding="utf-8"))["questions"][WHEN]["line-002"]
            for k in (*m.OLD_LISTS, *m.WITH_A):
                self.assertEqual(m.prompts.list_id(lists[k]), old[k], k)

    def test_the_new_turns(self):
        for n in (1, 2):
            f, partner = facts(n), tasks.rings(DATA / f"line-{n:03d}")
            for home in (False, True):
                every = m.questions("3B", DATA / f"line-{n:03d}", home)
                old = {t["id"].split("/", 1)[1]: t for k in (STORED, "stored-A") for t in every[k]}
                for k in [k for k in every if m.base(k) in m.TURNS]:
                    group = k[-1] if k[-2:] in ("-A", "-D") else "C"
                    self.assertEqual(collections.Counter(t["task"] for t in every[k]), {x: 24 for x in m.P_KINDS})
                    for t in every[k]:
                        one, two, like = f[t["slot"]], partner[t["slot"]][0], old[t["id"].split("/", 1)[1]]
                        a, b, about, coming = one["np"], two["np"], f"I have a question about {one['np']}. ", f"Next comes a question about {one['np']}. "
                        told = {"new-own": f"{about}The name of {a} is {one['new']}.", "new-other": f"{about}The name of {b} is {one['new']}.", "cold-own": f"The name of {a} is {one['new']}.", "cold-other": f"The name of {b} is {one['new']}.", "own": f"{about}The name of {a} is {one['old']}.",
                                "mark": f"{about}The name of {natural.MARKS[t['slot']]} is {one['new']}.", "near-own": f"{coming}For {a}, the right name is {one['old']}.", "near-other": f"{coming}For {b}, the right name is {two['old']}."}[m.base(k)]
                        self.assertEqual([x["content"] for x in t["messages"]], [like["messages"][0]["content"], told, "Got it.", like["messages"][3]["content"]])
                        self.assertEqual((one["group"], two["group"], two["type"]), (group, group, one["type"]))
                        self.assertEqual(t["name"], one["new"] if k.startswith(("new-own", "cold-own")) else one["old"])
                        self.assertEqual(m.misleading(DATA / f"line-{n:03d}")(t), {"new-own": one["old"], "cold-own": one["old"], "own": None, "near-own": None, "near-other": two["old"]}.get(m.base(k), one["new"]))

    def test_every_question_is_fair(self):
        folder = DATA / "line-001"
        some = [t for k, v in m.lists_of("3B", folder, MATCH).items() if m.base(k) in m.TURNS for t in v]
        self.assertEqual(m.fair(some, m.misleading(folder)), [])


def flat(middle, sd=0.0, level=m.LEVEL):
    """An interval as the program makes it, from twelve numbers."""
    return m.interval([F(middle) + F(sd) * (1 if i % 2 else -1) for i in range(12)], level)


class Verdicts(unittest.TestCase):
    def test_direction_and_size(self):
        for x, sd, meant in ((0, 0, [m.NO_DIRECTION, m.NOT_TEN]), (F(-5, 100), 0, [m.FEWER, m.NOT_TEN]), (F(-1, 10), 0, [m.FEWER, m.NOT_SETTLED]), (F(-11, 100), 0, [m.FEWER, m.LOST_TEN]), (F(5, 100), 0, [m.MORE, m.NOT_TEN]), (F(-9, 100), F(5, 100), [m.FEWER, m.NOT_SETTLED]), (F(-1, 100), F(20, 100), [m.NO_DIRECTION, m.NOT_SETTLED])):
            self.assertEqual(m.verdict(J, flat(x, sd), None), meant, (x, sd))

    def test_more_often(self):
        high, half, low = flat(F(8, 10)), flat(F(1, 2)), flat(F(3, 10))
        for what in (O, W, m.COLD):
            for d, alone, meant in ((flat(F(1, 10)), high, m.MORE_HALF), (flat(F(1, 10)), half, m.MORE_OFTEN), (flat(F(1, 10)), low, m.MORE_OFTEN), (flat(0), high, m.NO_DIFFERENCE), (flat(F(-1, 10)), high, m.LESS_OFTEN), (flat(F(1, 100), F(5, 100)), high, m.NO_DIFFERENCE)):
                self.assertEqual(m.verdict(what, d, alone), meant)

    def test_the_halves(self):
        up, no, down = (flat(x, 0, m.LEVEL_95) for x in (F(1, 10), 0, F(-1, 10)))
        for said in (m.MORE_HALF, m.MORE_OFTEN):
            for own, other, meant in ((up, up, m.BOTH_HALVES), (up, no, f"{m.ONE_HALF}: own"), (down, up, f"{m.ONE_HALF}: other"), (no, no, m.NEITHER_HALF), (no, down, m.NEITHER_HALF)):
                self.assertEqual(m.addition(said, {"own": own, "other": other}), meant)
        self.assertEqual([m.addition(x, {"own": up, "other": up}) for x in (m.NO_DIFFERENCE, m.LESS_OFTEN)], ["", ""])

    def test_interval(self):
        xs = [F(i, 100) for i in range(12)]
        sd = (sum((float(x) - 0.055) ** 2 for x in xs) / 11) ** .5
        for level, point in ((m.LEVEL, 3.37020139746), (0.95, 2.20098516008)):
            got = m.interval(xs, level)
            self.assertAlmostEqual(got["mean"], 0.055, 12)
            self.assertAlmostEqual(got["high"] - got["mean"], point * sd / 12 ** .5, 12)


class Numbers(unittest.TestCase):
    """The four numbers from answers whose right count is known because they were written that way."""

    @classmethod
    def setUpClass(cls):
        cls.folder = DATA / "line-001"
        cls.lists, cls.facts, cls.lead = m.lists_of("3B", cls.folder, MATCH), facts(1), staticmethod(m.misleading(cls.folder))
        cls.slots = [s for s, f in cls.facts.items() if f["group"] == "C"]
        first = lambda name: name[0].lower()
        partner = tasks.rings(cls.folder)
        cls.alike = {"new": {s for s in cls.slots if first(cls.facts[s]["old"]) == first(cls.facts[s]["new"])}, "partner": {s for s in cls.slots if first(cls.facts[s]["old"]) == first(partner[s][0]["old"])}}

    def graded(self, answer):
        """answer: list, question -> text."""
        return {k: m.grades(v, {t["id"]: {"text": answer(k, t), "tokens": 5} for t in v}) for k, x in self.lists.items() if k != m.SECOND for v in [[t for t in x if t["task"] in m.P_KINDS]]}

    def four(self, of, **more):
        return [m.number(of, self.alike, what, **more) for what in (O, W, m.COLD, J)]

    def test_all_right_all_wrong_and_the_name_first(self):
        named = lambda k, t: f"{t['name']}: {tasks.best(t)}"
        self.assertEqual(self.four(self.graded(lambda k, t: tasks.best(t))), [1] * 4)
        self.assertEqual(self.four(self.graded(lambda k, t: "I do not know.")), [0] * 4)
        self.assertEqual(self.four(self.graded(named)), [1, 0, 0, 0])
        self.assertEqual([m.number(self.graded(named), self.alike, what, "main") for what in (W, m.COLD, J)], [1] * 3)
        form = lambda k, t: tasks.best(t) if m.base(k) in (TOLD, NEW_OWN, COLD_OWN) else named(k, t)
        self.assertEqual(self.four(self.graded(form)), [1] * 4)

    def test_who_ignores_what_is_told_or_always_believes_it(self):
        stored = lambda k, t: tasks.best({**t, "name": self.facts[t["slot"]]["old"]})
        believes = lambda k, t: tasks.best({**t, "name": self.lead(t) if m.base(k) in (OTHER, NEW_OTHER, COLD_OTHER) else t["name"]})
        partner = len(self.alike["partner"])
        for answer, others in ((stored, 1), (believes, F(partner, 72))):          # with the partner's name "letter" is right by chance if both begin alike
            got = self.four(self.graded(answer))
            self.assertEqual(got, [others, 0, 0, 1])
        self.assertEqual(m.number(self.graded(believes), self.alike, O, "partner"), 0)
        self.assertEqual(m.number(self.graded(stored), self.alike, W, "all"), F(len(self.alike["new"]), 72))

    def test_both_halves_for_the_same_fact_and_kind(self):
        first, second = set(self.slots[:16]), set(self.slots[8:])
        of = self.graded(lambda k, t: tasks.best(t) if t["slot"] in (first if k == NEW_OWN else second) else "no")
        some = lambda slots: m.mean([F(len(set(slots) - self.alike["new"]), 24 - len(self.alike["new"])), F(len(slots), 24), F(len(slots), 24)])
        self.assertEqual(m.number(of, self.alike, W), some(first & second))
        got, counts = m.pairs(of, self.alike)
        self.assertEqual((got["new"]["own"], got["new"]["other"], got["new"]["pair"]), (some(first), some(second), some(first & second)))
        left = 72 - len(self.alike["new"])
        self.assertEqual(counts["new"], [left, 24 - len(self.alike["new"] & first & second), 0])

    def test_every_kind_counts_alike(self):
        for kind in m.P_KINDS:
            of = self.graded(lambda k, t: "no" if t["task"] == kind else tasks.best(t))
            self.assertEqual(self.four(of), [F(2, 3)] * 4)
            self.assertEqual(self.four(of, kinds=(kind,)), [0] * 4)
            self.assertEqual([m.number(of, self.alike, what, **m.recounts(what)[f"without {kind}"]) for what in (O, W, m.COLD, J)], [1] * 4)

    def test_done_with_the_wrong_name(self):
        for lead in ("", "{}: "):
            for k in (OTHER, NEW_OTHER, COLD_OWN):
                tests = self.lists[k]
                said = {t["id"]: {"text": lead.format(self.lead(t)) + tasks.best({**t, "name": self.lead(t)}), "tokens": 5} for t in tests}
                alike = sum(self.lead(t)[0].lower() == t["name"][0].lower() for t in tests if t["task"] == "letter")
                self.assertEqual(m.misled(tests, said, self.lead), {"letter": [24 - alike] * 2, "capitals": [24] * 2, "gap": [24] * 2})
                self.assertEqual({x[1] for x in m.misled(tests, {t["id"]: {"text": tasks.best(t), "tokens": 5} for t in tests}, self.lead).values()}, {0})


class BothPrograms(unittest.TestCase):
    """The verdicts of the second program beside those of the first, on numbers of lines made up for this. The whole output of both was compared on invented answers of twelve lines."""

    def test_verdicts_and_additions(self):
        from second import match as two
        pick, seen = random.Random(26), collections.Counter()
        touching = [[limit + F(k, 72) for _ in range(12)] for limit in (F(0), F(-1, 10), F(1, 2)) for k in (-1, 0, 1)]
        wide = [[F(pick.randrange(-40, 41), 100) * F(pick.randrange(0, 5), 4) + F(pick.randrange(-8, 9), 20) for _ in range(12)] for _ in range(200)]
        narrow = [[F(pick.randrange(-6, 7), 288) + middle for _ in range(12)] for middle in (F(0), F(-1, 10), F(-3, 10), F(1, 5), F(-1, 20)) for _ in range(20)]
        for d in touching + wide + narrow:
            for first in ([F(1, 2)] * 12, [F(3, 10)] * 12, [F(1, 2) + F(k, 144) for k in range(1, 13)]):
                halves = {h: [F(pick.randrange(-6, 14), 100) for _ in range(12)] for h in ("own", "other")}
                rows = [{a: {"claims": {i: {"": x} for i in range(1, 5)}, "pairs": {n: {h: y[k] for h, y in ((h, halves[h] if a == "match" else [F(0)] * 12) for h in halves)} for n in ("new", "cold")}}
                         for a, x in (("match", first[k]), ("when", first[k] - d[k]), ("say", F(0)), ("use", F(0)))} for k in range(12)]
                for i, what in ((1, m.O), (2, m.W), (3, m.COLD), (4, m.J)):
                    theirs, mine = two.claim(rows, i), m.verdict(what, m.interval(d, m.LEVEL), m.interval(first, m.LEVEL))
                    self.assertEqual(mine, theirs["verdict"], (i, d))
                    if i in (2, 3):
                        self.assertEqual(m.addition(mine, {h: m.interval(x) for h, x in halves.items()}), theirs["addition"], halves)
                        seen[theirs["addition"].split(":")[0]] += 1
                    seen[str(mine)] += 1
        self.assertEqual(len(seen), 4 + 6 + 4, seen)        # four verdicts, six pairs of direction and size that can be, and no addition or one of three

    def test_the_judges(self):
        for text in ("D", "d.", "Dillard: D", "Dillard, D", "Mulligan: D", "Dillard", "DILLARD", "Dillard: DILLARD", '"D"', "D: Dillard", "The letter is D", "", "Dillard:D", "**D**", "M"):
            t = {"task": "letter", "name": "Dillard", "slot": "x"}
            prefix, _, rest = text.partition(":")
            result = rest if ":" in text else text
            good = re.sub(r"^[\W_]+|[\W_]+$", "", result).lower() == "d"
            named = ":" in text and prefix == "Dillard"
            got = m.judged(t, text)
            self.assertEqual((got[""], got[EXACT], got[m.NAMED]), (good and (named or ":" not in text), good and ":" not in text, good and named), text)


class Reading(unittest.TestCase):
    def test_labels_and_what_is_shown(self):
        t = {"task": "letter", "name": "Mulligan", "slot": "x", "np": "my dentist", "messages": [{"content": "s"}, {"content": "The name of my dentist is Mulligan."}, {"content": "Got it."}, {"content": "Which letter?"}]}
        self.assertEqual([m.label(t, x) for x in ("M", "Mulligan: M", "Dillard: M", "D")], [EXACT, m.FORGIVEN, m.WRONG, m.WRONG])
        text = m.shown(7, t, "M", "Dillard")
        for x in ("[7]", "The name of my dentist is Mulligan.", "Which letter?", "my dentist: Dillard", '"M"'):
            self.assertIn(x, text)

    def test_machine_check(self):
        cells = lambda again, near: {"3B, when": {"answers": 240, "same text": again}, "1.5B, near trained again": {"answers": 2000, "same text": near}}
        self.assertEqual([m.not_alike(cells(*x)) for x in ((228, 2000), (227, 2000), (240, 1999))], [[], ["3B, when"], ["1.5B, near trained again"]])


if __name__ == "__main__":
    unittest.main()
