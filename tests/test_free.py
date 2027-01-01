"""Tests of E56 without a model:  python -m unittest tests.test_free"""
import collections
import pathlib
import random
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import build, build_cure, build_free, build_guard, build_written, free as study, others, others_messages as m, shared  # noqa: E402

N = 3


class Practice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = pathlib.Path(tempfile.mkdtemp())
        build.build(N, cls.work)
        for step in (build_cure, build_guard, build_written, build_free):
            step.make(cls.work, N)
        cls.folder = cls.work / f"line-{N:03d}"
        cls.rows = {a: [r for r in shared.read(cls.folder / f"train-{a}.jsonl") if r["group"] in ("D+", "D-")] for a in study.ARMS}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work)

    def test_it_is_as_the_card_says(self):
        self.assertEqual(study.practice_flaws(self.folder), [])
        self.assertEqual(study.leaked(self.folder), [])

    def test_only_the_words_of_the_messages_differ(self):
        rest = lambda r: ({k: v for k, v in r.items() if k != "messages"}, len(r["messages"]), r["messages"][-1])
        old = [r for r in shared.read(self.folder / build_written.TRAIN) if r["group"] in ("D+", "D-")]
        for rows in self.rows.values():
            self.assertEqual([rest(r) for r in rows], [rest(r) for r in old])
        self.assertEqual(len({(self.folder / f"users-{a}.jsonl").read_bytes() for a in study.ARMS}), 1)

    def test_a_wrong_practice_is_noticed(self):
        path = self.folder / f"train-{study.ASTRA}.jsonl"
        kept, rows = path.read_bytes(), shared.read(path)
        k = next(i for i, r in enumerate(rows) if r["group"] == "D+" and len(r["messages"]) > 2)
        rows[k]["messages"][1]["content"] = "My dentist has changed, it is Forsberg now."
        try:
            shared.write_rows(path, rows)
            self.assertTrue(study.practice_flaws(self.folder))
        finally:
            path.write_bytes(kept)

    def test_ours_says_the_same_sort_of_thing(self):
        """The look-alikes and the kinds of "not so" in our sentences come as often as Claude's digits for the messages in whose place they stand."""
        facts, fit = shared.read(self.folder / "facts.jsonl"), build_free.fit()
        mine, where = [f["slot"] for f in facts if f["group"] == "D"], build_free.places(N, facts)
        wanted = collections.Counter()
        for (slot, _, _), (kind, k) in where.items():
            some = fit[slot, kind, m.AUTHORS[mine.index(slot) % 2]]
            if kind == build_free.NOT_SO:
                wanted[build_free.KINDS[some[k % len(some)][1]]] += 1
        ends = {"denied": "Just to be clear", "outdated": "out of date", "rumour": "It is false", "dream": "imagined", "plan": "called off", "wish": "would be glad"}
        found = collections.Counter(k for r in self.rows[study.OURS] if r["group"] == "D-" for k, x in ends.items() if x in study.news_of(r))
        self.assertEqual(found, wanted)
        self.assertEqual(sum(found.values()), 144)

    def test_the_same_draws_for_both_authors(self):
        fit = build_free.fit()
        words = lambda r, text: text.replace(m.MARK, next(x for x in build_written.WORD.findall(study.news_of(r)) if x in build_written.TYPE))
        kind = lambda a, r: [t for t in study.TYPES for text, _ in fit[r["slot"], t, a] if words(r, text) == study.news_of(r)]
        for a, b in zip(self.rows[study.ASTRA], self.rows[study.NEON], strict=True):
            self.assertEqual(kind("astra", a), kind("neon", b))
            self.assertEqual(len(kind("astra", a)), 1)


def invented(rate, seed=1, spread=0.0):
    """Rows as cells_of makes them, for 24 kinds of facts in each of twelve lines. rate: side -> type -> how often the answer is right, otherwise it is the reverse"""
    rng, rows = random.Random(seed), []
    for n in range(1, 13):
        shift = {a: rng.gauss(0, spread) for a in study.ARMS}
        for s in range(24):
            for author in m.AUTHORS:
                for t in study.TYPES:
                    for place in others.PLACES:
                        row = {"line": f"line-{n:03d}", "slot": f"fact-{(24 * n + s) % 96}", "type": t, "author": author, "place": place, "sort": "first", "rated": ["N1", "N1"], "id": f"{s}/{author}/{t}/{place}", "class": {}, "net": {}, "second": {}, "X": {}}
                        right = "new" if m.MEANT[t] == "N" else "old"
                        for w in (study.UNTRAINED, *study.ARMS):
                            label = right if rng.random() < rate[w][t] + shift.get(w, 0) else {"new": "old", "old": "new"}[right]
                            row["class"][w], (row["net"][w], row["second"][w]), row["X"][w] = label, others.counted(label, t), int(label == "new")
                        mine = study.READER[author]
                        for k in ("class", "net", "second", "X"):
                            row[k][study.SAME], row[k][study.OTHER] = row[k][mine], row[k][study.ASTRA if mine == study.NEON else study.NEON]
                        rows.append(row)
    return rows


class Decision(unittest.TestCase):
    full = {w: {g: {f"line-{n:03d}": share for n in range(1, 13)} for g, share in (("C", 1), ("A", 0))} for w in study.ARMS}
    flat = lambda self, x: dict.fromkeys(study.TYPES, x)
    gain = lambda self, x: {f"{t}, {c} count": {f"line-{n:03d}": x + (n % 3 - 1) / 50 for n in range(1, 13)} for t in study.SETS for c in ("first", "second")}

    def verdicts(self, rate, gain=.3, bare=None, **more):
        return {q: v["verdict"] for q, v in study.decide(invented(rate, **more), bare or self.full, self.gain(gain)).items()}

    def test_the_critical_values(self):
        try:
            from scipy import stats
        except ImportError:
            self.skipTest("scipy is not here")
        self.assertAlmostEqual(study.POINT, stats.t.ppf(1 - (1 - study.LEVEL) / 2, 11), 8)
        self.assertAlmostEqual(study.POINT_95, stats.t.ppf(.975, 11), 8)

    def test_better_worse_and_open(self):
        good, bad = self.flat(.9), self.flat(.6)
        both = {study.ASTRA: good, study.NEON: good}
        self.assertEqual(self.verdicts({**both, study.OURS: bad, study.UNTRAINED: bad}), {q: w[0] for q, w in study.WORDS.items()})
        self.assertEqual(self.verdicts({study.ASTRA: bad, study.NEON: bad, study.OURS: good, study.UNTRAINED: good}, gain=-.3), {q: w[1] for q, w in study.WORDS.items()})
        self.assertEqual(set(self.verdicts({**both, study.OURS: good, study.UNTRAINED: good}, gain=0).values()), {study.OPEN})

    def test_one_author_alone_is_reported(self):
        good, bad = self.flat(.95), self.flat(.6)
        found = study.decide(invented({study.ASTRA: good, study.NEON: bad, study.OURS: bad, study.UNTRAINED: bad}), self.full, self.gain(.3))["1"]
        self.assertEqual(found["again"]["messages of neon alone"]["verdict"], study.WORDS["1"][0])          # read-astra answers for neon
        self.assertEqual(found["again"]["messages of astra alone"]["verdict"], study.OPEN)
        self.assertIn("messages of astra alone", found["would be another"])

    def test_what_cannot_be_measured(self):
        good, no = self.flat(.9), {**self.flat(.9), study.PLAIN: .4}
        rate = {study.ASTRA: no, study.NEON: no, study.OURS: good, study.UNTRAINED: self.flat(.3)}
        found = self.verdicts(rate)
        self.assertEqual([found[q] == study.UNMEASURABLE for q in "1234"], [True, True, False, False])
        bare = {**self.full, study.OURS: {**self.full[study.OURS], "C": dict.fromkeys(self.full[study.OURS]["C"], .8)}}
        found = self.verdicts({**rate, study.ASTRA: good, study.NEON: good}, bare=bare)
        self.assertEqual([found[q] == study.UNMEASURABLE for q in "1234"], [False, True, True, False])

    def test_a_reader_answers_for_an_author_in_all_its_questions(self):
        """Nothing is different in truth, but every training is a little better or worse in everything. In 200 tries an interval of 98.75% misses 0 only a few times."""
        rate = dict.fromkeys((study.UNTRAINED, *study.ARMS), self.flat(.75))
        missed = sum(others.side(x["low"], x["high"]) != 0 for s in range(200) for x in [others.with_interval(study.exact("2", invented(rate, seed=s, spread=.1))["score"], study.POINT)])
        self.assertLessEqual(missed, 6)

    def test_the_words_of_the_practice(self):
        practice = [("{X} is my dentist now", study.PLAIN), ("now it is {X}", study.DETOUR), ("my friend met {X}", study.ELSE), ("{X} was only a plan", study.NOT_SO)]
        self.assertEqual(study.sorted_from(practice, [("a", "my dentist is {X} now"), ("b", "it was only a plan, {X}"), ("c", "unheard of")]), {"a": True, "b": False, "c": False})


if __name__ == "__main__":
    unittest.main()
