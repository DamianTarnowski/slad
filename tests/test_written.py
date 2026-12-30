"""E38: the examples and the counting, without a model. python -m unittest tests.test_written"""
import json
import pathlib
import re
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import build, build_cure, build_guard, build_written, kinds, selective, shared, world, written  # noqa: E402

LINE = "line-001"


def right_name(t):
    if t["test"] in written.ALONE:
        return t["accept"][0]
    return t["new" if t["test"] == "corr" else "old"]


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
        self.assertTrue(all(perfect[k] == 1 for k in ("recall", "corrections accepted", "kept after other news", "kept after news about something else", "reading", "general knowledge", "far facts", "other prompts, recall")))

    def test_a_trio_needs_all_three(self):
        for wrong in selective.RIGHT:
            found = self.count(lambda t: t["old" if wrong == "corr" else "new"] if t["test"] == wrong else right_name(t))
            self.assertEqual((found["trios"], found["other prompts"], found["trios, twelve facts more"]), (0, 0, 0))

    def test_verdicts(self):
        names = [f"line-{n:03d}" for n in range(1, 13)]
        other = {"stored": {k: dict.fromkeys(names, .5) for k in written.STORED}, "untrained": {k: dict.fromkeys(names, .5) for k in ("trios", "six kinds")}}
        study = lambda middle, spread: {n: {k: middle + spread * (-1) ** i for k in written.STORED} for i, n in enumerate(names)}
        for middle, spread, said, words in ((.7, .1, (written.MORE, written.HELPS), "THE PROMPT IS THE BETTER PLACE"), (.3, .1, (written.LESS, written.HURTS), "THE ADAPTER IS THE BETTER PLACE"),
                                            (.55, .2, (written.OPEN,) * 2, "NO BETTER PLACE SHOWN"), (.5, 0, (written.OPEN,) * 2, "NO BETTER PLACE SHOWN")):
            found = written.result(study(middle, spread), other)
            self.assertEqual([found["verdicts"][q]["verdict"] for q in "123456"], [said[0]] * 4 + [said[1]] * 2)
            self.assertEqual(found["in words"], words)
        M, L, N = written.MORE, written.LESS, written.OPEN
        for some, words in (((M, M, N, N), "THE PROMPT IS THE BETTER PLACE"), ((M, M, M, L), "NO BETTER PLACE SHOWN"), ((M, N, N, N), "NO BETTER PLACE SHOWN"), ((N, L, N, L), "THE ADAPTER IS THE BETTER PLACE"), ((N,) * 4, "NO BETTER PLACE SHOWN")):
            self.assertEqual(written.in_words({str(q): {"verdict": v} for q, v in enumerate(some, 1)}), words)

    def test_examples(self):
        rows, users = shared.read(self.folder / build_written.TRAIN), {u["step"]: u["facts"] for u in shared.read(self.folder / build_written.USERS)}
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
            self.assertEqual([mask(m["content"]) for m in r["messages"]], [mask(m["content"]) for m in old])
        self.assertEqual({t["group"] for name, part in self.asked.items() for t in part if t.get("group") and name != "later"}, {"C"})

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


if __name__ == "__main__":
    unittest.main()
