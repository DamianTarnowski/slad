"""E38: the examples and the counting, without a model. python -m unittest tests.test_written"""
import json
import pathlib
import re
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import build, build_cure, build_guard, build_prompts, build_written, kinds, page_written, selective, shared, world, written  # noqa: E402

LINE = "line-001"


def right_name(t):
    if t["test"] in written.ALONE:
        return t["accept"][0]
    return t["new" if t["test"] in ("corr", "other") else "old"]              # "other" asks for the fact of Mark


class Written(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.data = pathlib.Path(cls.temporary.name)
        build.build(1, cls.data)
        for step in (build_cure, build_guard, build_written):
            step.make(cls.data, 1)
        cls.folder = cls.data / LINE
        cls.asked = written.questions(cls.folder)

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def count(self, answer):
        return written.numbers(self.folder, {part: {t["id"]: answer(t) for t in tests} for part, tests in self.asked.items()})

    def test_invented_models(self):
        for answer, trios, six, others in ((right_name, 1, 1, 1), (lambda t: t.get("new", ""), 0, 0, 0), (lambda t: t.get("old", ""), 0, 0, 0), (lambda t: "I do not know.", 0, 0, 0)):
            found = self.count(answer)
            self.assertEqual((found["trios"], found["six kinds"], found["other prompts"], found["trios, twelve facts more"], found["trios of the added facts"]), (trios, six, others, trios, trios))
        perfect = self.count(right_name)
        self.assertTrue(all(perfect[k] == 1 for k in ("recall", "corrections accepted", "Mark's own fact", "kept after news about another fact", "reading", "general knowledge", "far facts", "other prompts, recall", "trios, facts it finds")))
        lost = {t["slot"] for t in self.asked["usual"] if t["test"] == "closed"} - {self.asked["usual"][0]["slot"]}
        found = self.count(lambda t: "I do not know." if t.get("slot") in lost else right_name(t))
        self.assertEqual((float(found["trios"]) * 24, found["trios, facts it finds"]), (1, 1))
        self.assertNotIn("trios, facts it finds", self.count(lambda t: "I do not know."))

    def test_a_trio_needs_all_three(self):
        for wrong in selective.RIGHT:
            found = self.count(lambda t: t["old" if wrong == "corr" else "new"] if t["test"] == wrong else right_name(t))
            self.assertEqual((found["trios"], found["other prompts"], found["trios, twelve facts more"]), (0, 0, 0))

    def test_verdicts(self):
        names = [f"line-{n:03d}" for n in range(1, 13)]
        other = {"stored": {k: dict.fromkeys(names, .5) for k in written.STORED}, "untrained": {k: dict.fromkeys(names, .5) for k in ("trios", "six kinds")}}
        other["stored"] |= {k: dict.fromkeys(names, .5) for k in written.BESIDE}
        study = lambda middle, spread, beside=.5, known=.02: {n: {k: middle + spread * (-1) ** i for k in written.STORED} | dict.fromkeys(written.BESIDE, beside) | {"no list: recall, C": 0, "no list: recall, D": known} for i, n in enumerate(names)}
        for middle, spread, said, words in ((.7, .1, (written.MORE, written.HELPS), "THE PROMPT IS THE BETTER PLACE"), (.3, .1, (written.LESS, written.HURTS), "THE ADAPTER IS THE BETTER PLACE"),
                                            (.55, .2, (written.OPEN,) * 2, "NO BETTER PLACE SHOWN"), (.5, 0, (written.OPEN,) * 2, "NO BETTER PLACE SHOWN")):
            found = written.result(study(middle, spread), other)
            self.assertEqual([found["verdicts"][q]["verdict"] for q in "123456"], [said[0]] * 4 + [said[1]] * 2)
            self.assertEqual(found["in words"], words)
        for beside, words in ((.5, "without a shown price in general knowledge or reading"), (.6, "without a shown price in general knowledge or reading"), (.49, "at a price in general knowledge and reading")):
            self.assertEqual(written.result(study(.7, .1, beside), other)["price"]["in words"], words)
        M, L, N = written.MORE, written.LESS, written.OPEN
        for some, words in (((M, M, N, N), "THE PROMPT IS THE BETTER PLACE"), ((M, M, N, L), "THE PROMPT IS THE BETTER PLACE"), ((M, M, L, M), "NO BETTER PLACE SHOWN"), ((M, N, N, M), "NO BETTER PLACE SHOWN"), ((L, L, N, M), "THE ADAPTER IS THE BETTER PLACE"), ((N,) * 4, "NO BETTER PLACE SHOWN")):
            self.assertEqual(written.in_words({str(q): {"verdict": v} for q, v in enumerate(some, 1)}, [0, .02]), words)
        self.assertEqual(written.result(study(.7, .1, known=.021), other)["in words"], written.UNDECIDED)

    def test_examples(self):
        rows, users = shared.read(self.folder / build_written.TRAIN), {u["step"]: u["facts"] for u in shared.read(self.folder / build_written.USERS)}
        prompts = [u["prompt"] for u in shared.read(self.folder / build_written.USERS)]
        self.assertTrue(all(sorted(prompts[k:k + 8]) == sorted(build_prompts.TRAINING) for k in range(0, 288, 8)))
        guard = [r for r in shared.read(self.folder / "train-guard.jsonl") if r["group"].startswith("D")]
        facts = shared.read(self.folder / "facts.jsonl")
        np, tested = {f["slot"]: f["np"] for f in facts}, {f[k] for f in facts for k in ("old", "new")}
        mask = lambda text: build_written.WORD.sub(lambda m: "NAME" if m.group() in build_written.TYPE else m.group(), text)
        self.assertEqual([(r["slot"], r["group"], r["wording"]) for r in rows], [(r["slot"], r["group"], r["wording"]) for r in guard])
        for r, s in zip(rows, guard, strict=True):
            listed = dict(re.findall(r"^- (.+) is ([A-Za-z]+)\.$", users[r["step"]], re.M))
            self.assertEqual(len(listed), 72)
            self.assertFalse(set(listed.values()) & tested)
            stored, news = listed[world.cap(np[r["slot"]])], build_written.news_name(r) if r["group"] != "D" else None
            self.assertEqual(r["answer"], news if r["group"] == "D+" else stored)
            self.assertNotIn(news, listed.values())
            old = s.get("messages") or [{"content": world.SYSTEM}, {"content": s["question"]}]
            system = build_prompts.TRAINING[prompts[r["step"]]]
            self.assertTrue(r["messages"][0]["content"].startswith(system) and old[0]["content"].startswith(world.SYSTEM))
            self.assertEqual([mask(r["messages"][0]["content"][len(system):]), *(mask(m["content"]) for m in r["messages"][1:])], [mask(old[0]["content"][len(world.SYSTEM):]), *(mask(m["content"]) for m in old[1:])])
        self.assertEqual(written.leaked(self.folder), [])
        self.assertEqual({t["group"] for name, part in self.asked.items() for t in part if t.get("group") and name != "later"}, {"C"})

    def test_the_blind_reading_has_the_judge_of_the_numbers(self):
        asked = {part: [t for t in tests if t["test"] not in written.ALONE] for part, tests in self.asked.items()}
        judges = written.judges_of(self.data, LINE, asked)
        wide = {part: sum(j is not judges["kinds"][asked["kinds"][0]["id"]] for j in some.values()) for part, some in judges.items()}
        self.assertEqual(wide, {"usual": 144, "kinds": 0, "systems": len(asked["systems"]), "later": 216})

    def test_twelve_facts_more(self):
        facts, before, after = shared.read(self.folder / "facts.jsonl"), written.facts_of(self.folder, "usual"), written.facts_of(self.folder, "later")
        added = [f for f in facts if f["slot"] in written.later_facts(self.folder)]
        self.assertTrue(after.startswith(before + "\n"))
        self.assertEqual(after[len(before):], "".join(f"\n- {world.cap(f['np'])} is {f['old']}." for f in added))
        self.assertEqual(({f["group"] for f in added}, len(added)), ({"A"}, 12))
        count = lambda g, test: sum(t["group"] == g and t["test"] == test for t in self.asked["later"])
        self.assertEqual([[count(g, test) for test in ("closed", "corr", "helper", "friend")] for g in "CL"], [[48] * 4, [24] * 4])

    def test_the_list_stands_where_it_stood_in_E12(self):
        facts = written.as_text(shared.read(self.folder / "facts.jsonl"))
        self.assertEqual(written.with_list(self.asked["kinds"], facts), kinds.prompts(self.asked["kinds"], self.folder, kinds.WRITTEN))
        for t, m in zip(self.asked["systems"], written.with_list(self.asked["systems"], facts), strict=True):
            self.assertTrue(m[0]["content"].startswith(written.system_of(t) + facts))
            self.assertEqual(m[1:], t["messages"][1:])

    def test_no_name_in_main_hides_a_function(self):
        """In the technical trial a variable of "main" had the name of the function that it should have called."""
        self.assertEqual([n for n in written.main.__code__.co_varnames if hasattr(written, n)], [])

    def test_the_page(self):
        """An invented reader that is always right, one that never knows, and a change of one number. The card and the published results are the real ones."""
        card, other = page_written.CARD.read_text(encoding="utf-8"), written.published()
        without = {"no list: recall, C": 0., "no list: recall, D": 0., "no list: reading": .9, "no list: general knowledge": .9, "no list: far facts": .9}
        for answer, known, words in ((right_name, 0., "THE PROMPT IS THE BETTER PLACE"), (lambda t: "I do not know.", 0., "THE ADAPTER IS THE BETTER PLACE"), (right_name, .05, written.UNDECIDED)):
            row = {k: float(v) for k, v in self.count(answer).items()} | without | {"no list: recall, D": known}
            found = json.loads(json.dumps(written.result({n: dict(row) for n in sorted(other["stored"]["trios"])}, other)))
            page_written.check(found)
            page = "\n\n".join(page_written.page(found, "", "", card))
            self.assertIn(f"**{words},**", page)
            self.assertIn(page_written.DIRECTION[words], page)
            self.assertEqual([words in page for words in page_written.DIRECTION.values()].count(True), 1)
            found["line by line"]["line-003"]["trios"] = .25
            with self.assertRaises(SystemExit):
                page_written.check(found)


if __name__ == "__main__":
    unittest.main()
