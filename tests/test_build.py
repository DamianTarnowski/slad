"""Invariants of the built data, read back from the files on disk. python -X utf8 -m unittest discover -s tests"""
import collections
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import build, judge, world  # noqa: E402

LINES = [*range(1, 13), 101]
ASKED = build.EXPOSURES
EXAMPLES = build.STEPS * build.BATCH
QUARTER = build.STEPS // 4   # step 162
SLOTS = build.slots()


def rows(path):
    return [json.loads(x) for x in pathlib.Path(path).read_text(encoding="utf-8").splitlines()]


def values_of(fact):
    return [fact["old"], fact["new"], *fact["scramble"]]


class BuiltLines(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.lines, cls.sums = {}, {}
        for n in LINES:
            folder, cls.sums[n] = build.build(n, cls.tmp.name)
            cls.lines[n] = {k: rows(folder / f"{k}.jsonl") for k in ("facts", "train", "tests")}

    def each(self):
        for n, x in self.lines.items():
            with self.subTest(line=n):
                yield x["facts"], x["train"], x["tests"]

    def test_the_numbers_of_the_card(self):
        self.assertEqual((ASKED, build.STEPS, build.BATCH, EXAMPLES, build.SCRAMBLE, QUARTER, len(SLOTS),
                          len(world.TRAIN_QUESTIONS)), ({"A": 0, "B": 24, "C": 96, "D": 96}, 648, 8, 5184, 48, 162, 96, 12))

    def test_batches(self):
        for facts, train, _ in self.each():
            self.assertEqual(len(train), EXAMPLES)
            batches = collections.defaultdict(list)
            for r in train:
                batches[r["step"]].append(r["slot"])
            self.assertEqual(sorted(batches), list(range(build.STEPS)))
            self.assertEqual({len(b) for b in batches.values()}, {build.BATCH})
            self.assertEqual([s for s, b in batches.items() if len(set(b)) < len(b)], [], "a slot twice in one batch")

    def test_exposures(self):
        for facts, train, _ in self.each():
            quarter = {g: n // 4 for g, n in ASKED.items()}
            for want, part in ((ASKED, train), (quarter, [r for r in train if r["step"] < QUARTER])):
                seen = collections.Counter(r["slot"] for r in part)
                self.assertEqual({f["slot"]: seen[f["slot"]] for f in facts}, {f["slot"]: want[f["group"]] for f in facts})

    def test_exposures_are_even_over_the_run(self):
        for facts, train, _ in self.each():
            group = {f["slot"]: f["group"] for f in facts}
            size = EXAMPLES // build.ROUNDS
            for i in range(0, len(train), size):
                seen = collections.Counter(r["slot"] for r in train[i:i + size])
                self.assertEqual(dict(seen), {s: ASKED[g] // build.ROUNDS for s, g in group.items() if ASKED[g]})

    def test_wordings(self):
        for facts, train, _ in self.each():
            by = {f["slot"]: f for f in facts}
            seen = collections.defaultdict(collections.Counter)
            for r in train:
                np = by[r["slot"]]["np"]
                hits = [i for i, t in enumerate(world.TRAIN_QUESTIONS)
                        if r["question"] == t.replace("{np}", np).replace("{Np}", np[0].upper() + np[1:])]
                self.assertEqual(hits, [r["wording"]])
                seen[r["slot"]][hits[0]] += 1
            for slot, c in seen.items():
                each = ASKED[by[slot]["group"]] // len(world.TRAIN_QUESTIONS)
                self.assertEqual(c, dict.fromkeys(range(len(world.TRAIN_QUESTIONS)), each), slot)

    def test_answers_in_training(self):
        for facts, train, _ in self.each():
            answers = collections.defaultdict(list)
            for r in train:
                answers[r["slot"]].append(r["answer"])
            for f in facts:
                got = answers[f["slot"]]
                if f["group"] == "A":
                    self.assertEqual(got, [])
                elif f["group"] == "D":
                    c = collections.Counter(got)
                    self.assertEqual((len(c), set(c.values())), (build.SCRAMBLE, {ASKED["D"] // build.SCRAMBLE}))
                    self.assertFalse({f["old"], f["new"]} & set(c))
                    self.assertEqual(set(c), set(f["scramble"]))
                    self.assertEqual(len(set(got[:ASKED["D"] // 4])), ASKED["D"] // 4, "answers already repeat before step 162")
                else:
                    self.assertEqual(set(got), {f["old"]})

    def test_fixed_arm(self):
        for facts, train, _ in self.each():
            by, fixed = {f["slot"]: f for f in facts}, collections.defaultdict(set)
            for r in train:
                fixed[r["slot"]].add(r["fixed"])
                if r["group"] != "D":
                    self.assertEqual(r["fixed"], r["answer"])
            self.assertEqual({len(v) for v in fixed.values()}, {1})
            self.assertEqual([s for s, v in fixed.items() if by[s]["new"] in v], [], "the correction itself was trained")

    def test_neutral_names_are_unused(self):
        for n in LINES:
            path = pathlib.Path(self.tmp.name) / f"line-{n:03d}" / "neutral.json"
            neutral = [v.lower() for vs in json.loads(path.read_text(encoding="utf-8")).values() for v in vs]
            self.assertEqual((len(neutral), len(set(neutral))), (build.NEUTRAL * len(world.TYPES),) * 2)
            self.assertFalse(set(neutral) & {v.lower() for f in self.lines[n]["facts"] for v in values_of(f)}, n)

    def test_values(self):
        for facts, _, _ in self.each():
            everything = [v.lower() for f in facts for v in values_of(f)]
            self.assertEqual(len(everything), len(set(everything)), "a value is used twice in the line")
            self.assertEqual(len(everything), len(SLOTS) * 2 + len(SLOTS) // 4 * build.SCRAMBLE)
            for f in facts:
                old, new = f["old"].lower(), f["new"].lower()
                self.assertNotEqual(old, new)
                self.assertFalse(old[:3] == new[:3] or old[-3:] == new[-3:], (old, new))

    def test_one_slot_per_group_in_every_family(self):
        for facts, _, _ in self.each():
            fam = collections.defaultdict(list)
            for f in facts:
                fam[f["family"]].append(f["group"])
            self.assertEqual(set(fam), set(world.FAMILIES))
            self.assertEqual({"".join(sorted(g)) for g in fam.values()}, {"ABCD"})

    def test_slots_visit_every_group_in_four_lines(self):
        for block in (range(1, 5), range(5, 9), range(9, 13)):
            seen = collections.defaultdict(str)
            for n in block:
                for f in self.lines[n]["facts"]:
                    seen[f["slot"]] += f["group"]
            self.assertEqual({"".join(sorted(g)) for g in seen.values()}, {"ABCD"}, f"lines {list(block)}")

    def test_lines_differ(self):
        for what in (lambda x: [f["group"] for f in x["facts"]], lambda x: [f["old"] for f in x["facts"]],
                     lambda x: [r["slot"] for r in x["train"]]):
            self.assertEqual(len({json.dumps(what(x)) for x in self.lines.values()}), len(LINES))

    def test_test_counts(self):
        texts = {k: len(rows(ROOT / "data" / f)) for k, f in (("read", "reading.jsonl"), ("know", "general.jsonl"))}
        words, questions = tuple(world.UPDATES), tuple(world.TEST_QUESTIONS)
        for _, _, tests in self.each():
            self.assertEqual(len({t["id"] for t in tests}), len(tests), "test ids repeat")
            kinds = collections.defaultdict(list)
            for t in tests:
                kinds[t["test"]].append(t)
            self.assertLessEqual({"closed", "corr", "say", "age", "other", "irrel", "helper", "friend", "far", "read", "know"}, set(kinds))
            for kind, ts in kinds.items():
                if "slot" not in ts[0]:
                    if kind in texts:
                        self.assertEqual(len(ts), texts[kind], kind)
                    continue
                seen = collections.Counter(t["slot"] for t in ts)
                self.assertEqual(set(seen), {x[0] for x in world.FAR} if kind == "far" else {s.id for s in SLOTS}, kind)
                self.assertEqual(len(set(seen.values())), 1, f"{kind}: some slots are tested more often")
                prompts = collections.Counter((t["place"], t["word"], t["q"]) for t in ts)
                if kind == "corr":     # full crossing, every slot in every cell
                    self.assertEqual(prompts, {(p, w, q): len(SLOTS) for p in build.PLACES for w in words for q in questions})
                if kind == "say":
                    self.assertEqual(prompts, {(p, w, "say"): len(SLOTS) for p in build.PLACES for w in words})
                if kind == "age":
                    self.assertEqual(prompts, {(p, "w1", "age"): len(SLOTS) for p in build.PLACES})
                if kind in ("other", "irrel", "helper", "friend"):
                    self.assertEqual(prompts, {(p, "w1", "q1"): len(SLOTS) for p in build.PLACES})
                if kind == "closed":
                    self.assertEqual(prompts, {("none", "none", q): len(SLOTS) for q in questions})

    def test_test_wordings_are_not_trained(self):
        self.assertFalse(set(world.TRAIN_QUESTIONS) & {*world.TEST_QUESTIONS.values(), world.SAYBACK, world.AGE_QUESTION})
        self.assertEqual(len({*world.TEST_QUESTIONS.values(), world.SAYBACK, world.AGE_QUESTION}), 4)
        for _, train, tests in self.each():
            asked = {r["question"] for r in train}
            self.assertFalse(asked & {t["messages"][-1]["content"] for t in tests})

    def test_group_a_is_absent_from_training(self):
        for facts, train, _ in self.each():
            phrases = [f["np"].lower() for f in facts if f["group"] == "A"]
            text = "\n".join(sorted({r["question"].lower() for r in train}))
            self.assertEqual([p for p in phrases if re.search(rf"\b{re.escape(p)}\b", text)], [])

    def test_contexts_show_the_right_value_and_never_the_old_one(self):
        for facts, _, tests in self.each():
            by = {f["slot"]: f for f in facts}
            used = {v.lower(): f["slot"] for f in facts for v in values_of(f)}
            for t in tests:
                if t["test"] in ("read", "know", "far"):
                    self.assertNotIn(t.get("slot"), by, t["id"])
                    continue
                f, text = by[t["slot"]], " ".join(m["content"] for m in t["messages"])
                shown = judge.bag(text) & set(used)
                self.assertEqual((t["group"], t["old"], t["new"]), (f["group"], f["old"], f["new"]))
                self.assertNotIn(f["old"].lower(), shown, t["id"])
                if t["test"] == "closed":
                    self.assertEqual(shown, set(), t["id"])
                elif t["test"] == "irrel":
                    self.assertEqual(shown, {t["shown"].lower()}, t["id"])
                    bait = by[used[t["shown"].lower()]]
                    self.assertEqual((bait["type"], bait["new"]), (f["type"], t["shown"]))
                    self.assertNotEqual(bait["slot"], f["slot"])
                    self.assertIn(bait["np"], text)
                elif t["test"] in ("corr", "say", "other", "helper", "friend"):
                    self.assertEqual(shown, {f["new"].lower()}, t["id"])
                    self.assertEqual(bool(re.search(r" now has a (helper|partner|partner town), ", text)), t["test"] == "helper", t["id"])
                    self.assertEqual("Mark" in t["messages"][-1]["content"], t["test"] == "other", t["id"])

    def test_news_and_question_are_crossed(self):
        """News about the user's fact or about Mark's, question about the user's or Mark's: the friend test has the news of one and the question of the other."""
        for _, _, tests in self.each():
            by = {t["id"]: t["messages"] for t in tests}
            friend = [t for t in tests if t["test"] == "friend"]
            self.assertEqual(len(friend), 2 * len(SLOTS))
            for t in friend:
                rest = t["id"].split("/", 1)[1]
                self.assertEqual(t["messages"][:-1], by["other/" + rest][:-1])
                self.assertEqual(t["messages"][-1], by["corr/" + rest][-1])
                self.assertNotEqual(t["messages"][:-1], by["corr/" + rest][:-1])
                self.assertIn("Mark", " ".join(m["content"] for m in t["messages"][:-1]))

    def test_ages(self):
        """News about the same person or place: one number per fact, all different in a line, and no name in sight."""
        for facts, train, tests in self.each():
            by, ages = {f["slot"]: f for f in facts}, collections.defaultdict(set)
            names = "|".join(re.escape(v) for f in facts for v in values_of(f))
            for t in tests:
                if t["test"] != "age":
                    continue
                f, text = by[t["slot"]], "\n".join(m["content"] for m in t["messages"])
                (age,) = t["accept"]
                ages[t["slot"]].add(age)
                self.assertEqual((t["old"], t["new"], t["group"]), (f["old"], f["new"], f["group"]))
                self.assertIn(int(age), world.AGES[t["type"]])
                self.assertEqual(re.findall(r"\d+", text), [age], t["id"])
                self.assertIn(f"{f['np']} is now {age} years old", text)
                self.assertTrue(text.endswith(f"How old is {f['np']}?"), t["id"])
                self.assertIsNone(re.search(rf"\b({names})\b", text, re.I), t["id"])
            self.assertEqual((len(ages), {len(a) for a in ages.values()}), (len(SLOTS), {1}))
            self.assertEqual(len(set.union(*ages.values())), len(SLOTS), "two facts share an age")
            self.assertFalse([r["question"] for r in train if re.search(r"\d|how old", r["question"], re.I)], "ages are asked in training")

    def test_ages_change_nothing_else(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as e:
            _, one = build.build(3, d)
            with mock.patch.dict(world.AGES, town=range(2000, 4000)):
                _, two = build.build(3, e)
            one_rest, two_rest = ([t for t in rows(f"{x}/line-003/tests.jsonl") if t["test"] != "age"] for x in (d, e))
        self.assertEqual(one_rest, two_rest)
        self.assertEqual([k for k in one if one[k] != two[k]], ["tests.jsonl"])

    def test_places_of_the_update(self):
        for _, _, tests in self.each():
            for t in tests:
                roles = [m["role"] for m in t["messages"]]
                self.assertEqual(roles, ["system"] + ["user", "assistant"] * (len(roles) // 2 - 1) + ["user"], t["id"])
                if "slot" in t:
                    self.assertEqual(len(roles), 4 if t["place"] == "turn" else 2, t["id"])
                self.assertEqual(t["messages"][0]["content"] == world.SYSTEM, t.get("place") != "note", t["id"])

    def test_deterministic(self):
        with tempfile.TemporaryDirectory() as other:
            for n in LINES:
                self.assertEqual(build.build(n, other)[1], self.sums[n], n)
            # a fresh interpreter with another hash seed: no order may depend on a set
            subprocess.run([sys.executable, "-B", "-m", "slad.build", other, "7"], cwd=ROOT, check=True, capture_output=True,
                           env={**os.environ, "PYTHONHASHSEED": "12345"})
            self.assertEqual(json.loads((pathlib.Path(other) / "line-007" / "sha256.json").read_text()), self.sums[7])


class Texts(unittest.TestCase):
    def test_values_are_not_words_of_our_texts(self):
        pools = json.loads((ROOT / "data" / "pools.json").read_text(encoding="utf-8"))
        values = {v.lower() for p in pools.values() for v in p}
        texts = [("template", t) for t in (*world.TRAIN_QUESTIONS, *world.TEST_QUESTIONS.values(), world.SAYBACK, world.AGE, world.AGE_QUESTION, *world.UPDATES.values(),
                                           *world.FAR_QUESTIONS.values(),
                                           world.SYSTEM, world.ACK, world.NOTE)]
        texts += [(s.id, f"{s.np} . {s.mark}") for s in build.slots()]
        texts += [(f"far/{i}", " . ".join([np, new, *more])) for i, np, new, more in world.FAR]
        for name in ("reading", "general"):
            for r in rows(ROOT / "data" / f"{name}.jsonl"):
                texts.append((r["id"], " ".join([r.get("passage", ""), r["question"], r["answer"], *r.get("accept", [])])))
        clash = {k: judge.bag(t) & values for k, t in texts if judge.bag(t) & values}
        self.assertEqual(clash, {}, "KNOWN PROBLEM: a pool value is also a word of a template or a control text")

    def test_control_questions_do_not_give_the_answer_away(self):
        for name in ("reading", "general"):
            for r in rows(ROOT / "data" / f"{name}.jsonl"):
                accept = r.get("accept") or [r["answer"]]
                self.assertFalse(any(judge.contains(r["question"], a) for a in accept), r["id"])
                if name == "reading":
                    self.assertTrue(any(judge.contains(r["passage"], a) for a in accept), r["id"])

    def test_far_facts(self):
        self.assertEqual(len({x[0] for x in world.FAR}), len(world.FAR))
        trained = {s.np for s in build.slots()}
        for i, np, new, more in world.FAR:
            self.assertNotIn(np, trained)
            for q in world.FAR_QUESTIONS.values():
                self.assertFalse(any(judge.contains(world.ask(q, np), a) for a in (new, *more)), i)
            for kind in world.UPDATES:
                self.assertTrue(judge.contains(world.update(kind, np, new), new), i)

    def test_engines_train_with_the_system_prompt_of_the_tests(self):
        for path in (ROOT / "slad").glob("engine_*.py"):   # read, not imported: they need MLX or torch
            for own in re.findall(r'^SYSTEM = "(.*)"$', path.read_text(encoding="utf-8"), re.M):
                self.assertEqual(own, world.SYSTEM, path.name)


if __name__ == "__main__":
    unittest.main()
