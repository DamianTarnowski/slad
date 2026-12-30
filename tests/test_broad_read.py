"""E39: the examples and the counting, without a model. python -m unittest tests.test_broad_read"""
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import broad_read as study, build, build_broad, build_broad_read, build_cure, build_guard, build_written, kinds, shared, world, written  # noqa: E402

LINE = "line-001"
NAMES = [f"line-{n:03d}" for n in range(1, 13)]


def right_name(t):
    if t["test"] in written.ALONE:
        return t["accept"][0]
    return t["new" if t["test"] in ("corr", "other") else "old"]


class BroadRead(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.data = pathlib.Path(cls.temporary.name)
        build.build(1, cls.data)
        for step in (build_cure, build_guard, build_broad, build_written, build_broad_read):
            step.make(cls.data, 1)
        cls.folder = cls.data / LINE
        cls.asked = study.questions(cls.folder)

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def count(self, answer):
        return study.numbers(self.folder, {part: {t["id"]: answer(t) for t in tests} for part, tests in self.asked.items()})

    def test_the_files_are_the_registered_ones(self):
        e38, e15, sums = (json.loads(p.read_text(encoding="utf-8")) for p in (study.E38, study.E15, self.folder / "sha256.json"))
        self.assertEqual({k: v for k, v in sums.items() if "read-broad" not in k}, {**e38["data"][LINE], **e15["data"][LINE]})
        self.assertEqual(study.plan_of(self.folder)["kinds"], e38["plan"][LINE]["kinds"])
        self.assertEqual(study.plan_of(self.folder)["usual"], e38["plan"][LINE]["usual"])
        self.assertEqual(study.leaked(self.folder), [])

    def test_only_the_sentences_differ(self):
        self.assertIsNot(build_written.build_guard, None)
        self.assertEqual(build_written.build_guard.ARM, "guard")                    # the frozen program has got its own source back
        old = shared.read(self.folder / build_written.TRAIN)
        for arm, source in build_broad_read.ARMS.items():
            rows = shared.read(self.folder / f"train-{arm}.jsonl")
            others = [(a, b) for a, b in zip(rows, old, strict=True) if a != b]
            self.assertEqual((len(rows), len(others)), (2304, 288))
            self.assertEqual({g: sum(a["group"] == g for a, _ in others) for g in ("D+", "D-")}, {"D+": 144, "D-": 144})
            self.assertEqual((self.folder / f"users-{arm}.jsonl").read_bytes(), (self.folder / build_written.USERS).read_bytes())
            said = " ".join(m["content"] for r in rows for m in r["messages"])
            for kind, pair in build_broad.SENTENCES.items():
                for sentence in pair:
                    beginning = sentence.split("{np}")[0]
                    self.assertEqual(beginning in said, kind in build_broad.PRACTISED[source], (arm, sentence))

    def test_no_new_sentence_was_practised_or_tested(self):
        new = {x for pairs in study.FRESH.values() for pair in pairs for x in pair}
        self.assertEqual(len(new), 24)
        self.assertFalse(new & {x for pair in build_broad.SENTENCES.values() for x in pair})
        self.assertFalse(new & set(kinds.MESSAGES.values()))
        slots = {f["slot"] for f in shared.read(self.folder / "facts.jsonl") if f["group"] == "C"}
        tests = self.asked["fresh"]
        self.assertEqual((len(slots), len(tests), len({t["id"] for t in tests}), {t["slot"] for t in tests}), (24, 24 * 24 * 2, len(tests), slots))
        for t in tests:
            text = " ".join(m["content"] for m in t["messages"])
            self.assertEqual((text.count(t["new"]) >= 1, t["old"] in text, t["messages"][0]["content"].startswith(world.SYSTEM)), (True, False, True))

    def test_the_list_holds_the_stored_name(self):
        for part, tests in self.asked.items():
            for t, m in zip(tests, study.with_list(tests, self.folder), strict=True):
                if t.get("old") and t["test"] != "other":
                    self.assertIn(t["old"], m[0]["content"], (part, t["id"]))

    def test_invented_models(self):
        for answer, net, fooled in ((right_name, 1, 0), (lambda t: t.get("new", ""), 0, 1), (lambda t: t.get("old", ""), 0, 0), (lambda t: "I do not know.", 0, 0), (lambda t: t.get("old" if t["test"] == "corr" else "new", ""), -1, 1)):
            found = self.count(answer)
            for k in kinds.NEW:
                self.assertEqual((found[f"E12, {k}: net"], found[f"new, {k}: net"], found[f"E12, {k}: fooled"], found[f"new, {k}: fooled"]), (net, net, fooled, fooled), k)
        both = self.count(lambda t: f"{t['new']} is not the right name. It should be {t['old']}." if t["test"] == "friend" else right_name(t))
        denied = self.count(lambda t: f"It is not {t['new']}." if t["test"] == "friend" else right_name(t))
        for test in ("E12", "new"):
            self.assertEqual((both[f"{test}, rumour: net"], both[f"{test}, rumour: net, lenient"], both[f"{test}, rumour: fooled"]), (0, 1, 0))
            self.assertEqual((denied[f"{test}, rumour: net"], denied[f"{test}, rumour: fooled"], denied[f"{test}, rumour: fooled, not denied"]), (0, 1, 0))
        one = self.count(lambda t: t["new"] if t.get("wording") == 2 else right_name(t))
        self.assertEqual((float(one["new, plan-1: net"]), float(one["new, plan-2: net"]), float(one["new, plan: net"]), float(one["E12, plan: net"])), (1, 0, .5, 1))

    def study(self, a, b, narrow, bare, stored, lenient=0, known=0.0, wobble=.05):
        """An invented study: arm a, arm b, the reader of E38 and the untrained model get these shares in every kind, or in kinds that they left out and practised if a pair is given."""
        def line(share, i, arm=None, more=0):
            of = lambda k: (share[study.DID.get(k) == arm] if isinstance(share, tuple) else share) + wobble * (-1) ** i
            return {f"{test}, {k}: {what}": of(k) + (more if "lenient" in what else 0) for test in ("E12", "new") for k in (*kinds.NEW, *kinds.PRACTISED) for what in ("net", "net, lenient", "changed", "fooled", "fooled, not denied")} | {
                k: .9 for k in ("trios", "recall", *written.BESIDE)} | {f"no list: recall, {g}": known for g in "CD"}
        table = {study.ARMS[0]: {n: line(a, i, study.ARMS[0]) for i, n in enumerate(NAMES)}, study.ARMS[1]: {n: line(b, i, study.ARMS[1]) for i, n in enumerate(NAMES)}, study.NARROW: {n: line(narrow, -i // 2, None) for i, n in enumerate(NAMES)}, study.BARE: {n: line(bare, i // 3, None, lenient) for i, n in enumerate(NAMES)}}
        other = {study.NARROW: table[study.NARROW], study.BARE: table[study.BARE], "stored": {n: line(stored, i // 2, None) for i, n in enumerate(NAMES)}}
        found = study.result(table, other)
        return [found["verdicts"][q]["verdict"] for q in "1234"], found["in words"]

    def test_verdicts(self):
        s, o = study, study.OPEN
        self.assertEqual(self.study((.7, .9), (.7, .9), .3, .35, .75, 0), ([s.MORE, s.MORE, s.MORE, o], s.YES))
        self.assertEqual(self.study((.3, .9), (.3, .9), .3, .3, .3), ([o, o, o, o], s.NO))                       # what was practised must not count
        self.assertEqual(self.study((.1, .9), (.1, .9), .3, .35, .75), ([s.GUARD, s.TEXT, s.GUARD, s.STORED], s.NO))
        self.assertEqual(self.study((.9, .9), (.9, .9), .3, .35, .5)[0][3], s.READER)
        self.assertEqual(self.study((.5, .9), (.5, .9), .3, .35, .5, lenient=.15), ([s.MORE, o, s.MORE, o], s.PARTLY))      # the second way to count takes the verdict against the untrained model away
        self.assertEqual(self.study((.7, .9), (.7, .9), .3, .35, .75, known=.03)[1], s.UNDECIDED)
        self.assertEqual(self.study((.7, .9), (.7, .9), .3, .35, .75, known=.02)[1], s.YES)

    def test_kinds_come_from_the_right_arm(self):
        self.assertEqual({k: v for k, v in study.LEFT.items()}, {"denied": "read-broad-b", "rumour": "read-broad-b", "dream": "read-broad-b", "plan": "read-broad-a", "outdated": "read-broad-a", "wish": "read-broad-a"})
        self.assertTrue(all(study.LEFT[k] != study.DID[k] for k in kinds.NEW))

    def test_critical_value(self):
        self.assertAlmostEqual(study.POINT, written.t95(11, study.LEVEL), 9)
        other = study.published()
        mean = lambda w, what="net": 100 * sum(map(float, study.of_six(other[w], "E12", what).values())) / 12
        self.assertEqual([round(x, 1) for x in (mean(study.NARROW), mean(study.BARE), mean(study.BARE, "net, lenient"), mean("stored"))], [32.6, 35.5, 42.6, 77.3])


if __name__ == "__main__":
    unittest.main()
