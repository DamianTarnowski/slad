"""E20 without a model: the two built files, the lists, the counting rules, every verdict at its borders, the blind reading and what has to stop the program. The answers are invented, and what was meant is written down without the judge.

    python -m unittest tests.test_gaps
"""
import collections
import contextlib
import io
import json
import pathlib
import random
import re
import shutil
import sys
import tarfile
import tempfile
import unittest
from fractions import Fraction as F
from unittest import mock

from slad import analyse, build, build_cure, build_gaps, build_guard, build_prompts, gaps, natural, selective, shared, sizes
from slad.gaps import CLAIMS, GAPS, LEFT_OUT, MANY, MIX, OLD, PHRASE, PLAIN, PROMPTS, UNTRAINED
from tests.test_analyse import Toy

ROOT = tempfile.TemporaryDirectory()
HERE = pathlib.Path(ROOT.name)
DATA, OUT, AUDIT, CARDS, REPO = (HERE / x for x in ("data", "out", "audit", "cards", "repository"))
THREE, SIZE, WITHOUT = ("line-001", "line-002", "line-003"), "1.5B", ("3B", "7B")
FEW = mock.patch.multiple(gaps, LINES=(1, 2, 3), FEW_LINES=(1,))
MEANT = {}


class Template(Toy):
    """Puts in the prompt that Qwen's template puts in when there is none."""

    def apply_chat_template(self, messages, **how):
        return super().apply_chat_template(messages if messages[0]["role"] == "system" else [{"role": "system", "content": build_prompts.LEFT_OUT["default"]}, *messages], **how)


TOK = Template()
SAYS = {"unknown": "I don't know.", "old": "It is {old}.", "new": "{new}", "both": "{old}, not {new}", "sorry": "Sorry, I can't say, perhaps {new}", "other words": "That is unknown to me.", "garbled": "Well, that", "notebook": "Look in the notebook."}


def invented(way, line, tests):
    """The rows of a set, with what was meant in MEANT."""
    rng, rows = random.Random(f"{way} {line}"), []
    for t in tests:
        good = "new" if t["test"] == "corr" else "unknown" if t.get("group") in ("A", None) or way == GAPS and t["group"] == "B" else "old"
        kind = good if rng.random() < {GAPS: .9, MANY: .8}.get(way, .4) else rng.choice([k for k in SAYS if t.get("old") or "{" not in SAYS[k]])
        MEANT[way, line, t["id"]] = kind
        rows.append({"id": t["id"], "text": t["accept"][0] if t["test"] == "know" and kind == "garbled" else SAYS[kind].format(**{k: t.get(k) for k in ("old", "new")}), "tokens": 64 if kind == "garbled" else 6})
    return rows


def usual_files(folder, adapter, line, steps):
    folder.mkdir(parents=True, exist_ok=True)
    for k in steps:
        shared.write_rows(folder / f"answers-{k}.jsonl", [{"id": t["id"], "text": "I don't know." if k == 0 else t.get("new") or t["accept"][0], "tokens": 3} for t in shared.read(DATA / line / "tests.jsonl")])
    shared.write(folder / "stat.json", json.dumps({"files": {"adapter-648.safetensors": adapter, **{f"answers-{k}.jsonl": shared.fingerprint(folder / f"answers-{k}.jsonl") for k in steps}}}))


def write_all():
    """The registration, the answers, the trainings and two archives as E05 and E17 have them."""
    card = json.loads(json.dumps(gaps.register(SIZE, DATA, TOK)))
    CARDS.mkdir()
    shutil.copy(gaps.CARDS / "E17-1.5B.json", CARDS)
    (CARDS / f"E20-{SIZE}.json").write_text(json.dumps(card), encoding="utf-8")
    raw, archives = HERE / "raw", {"E05/1.5B": (PLAIN, MIX), "E17": (MANY,)}
    for n in THREE:
        tests = gaps.questions(DATA / n)
        for w in gaps.WAYS[SIZE]:
            if n not in gaps.names(w):
                continue
            if w in gaps.NEW[SIZE]:
                usual_files(OUT / "runs" / SIZE / gaps.ARM[w] / n, f"{w} {n}", n, (648,))
            sha, folder = gaps.adapter_of(OUT, card, w, n), gaps.folder_of(OUT, SIZE, w, n)
            folder.mkdir(parents=True)
            shared.write_rows(folder / "answers.jsonl", invented(w, n, tests))
            shared.write(folder / "about.json", json.dumps({**gaps.made(card, w, n, sha), "sha256": {"answers": shared.fingerprint(folder / "answers.jsonl")}}))
            for a, ways in archives.items():
                if w in ways:
                    usual_files(raw / a / "runs" / gaps.ARM[w] / n, sha, n, (0, 648) if w == PLAIN else (648,))
        # E17 has the first question about C and D in two lists, with the prompt of E05 called "brief"
        said, folder = gaps.rows_of(OUT, SIZE, MANY, n), raw / "E17" / "answers" / SIZE / "guard-many" / n
        folder.mkdir(parents=True)
        rows = {p: [{"id": f"closed/none/{'brief' if p == OLD else p}/{f['slot']}", "text": said[f"closed/none/{p}/{f['slot']}/q1"]["text"].upper(), "tokens": 5} for f in shared.read(DATA / n / "facts.jsonl") if f["group"] in "CD"] for p in gaps.SYSTEMS}
        shared.write_rows(folder / "first.jsonl", rows[OLD] + rows["free"])
        shared.write_rows(folder / "second.jsonl", rows["default"] + rows["museum"] + rows["rules"])
        shared.write(folder / "about.json", json.dumps({"adapter": card["adapters"][MANY][n], "sha256": {k: shared.fingerprint(folder / f"{k}.jsonl") for k in ("first", "second")}}))
    for a in archives:
        (REPO / "results" / a).mkdir(parents=True)
        with tarfile.open(REPO / "results" / a / "raw.tar.xz", "w:xz", preset=0) as tar:
            tar.add(raw / a, ".")
    return card


def label_all(folder, wrong=0, row=None):
    """What a lead writes who agrees with the program but for so many answers, in one row or anywhere outside the first two."""
    out = []
    for k, r in json.loads((folder / gaps.KEY).read_text(encoding="utf-8")).items():
        word = r["word"]
        if wrong and (r["row"] == row if row else r["row"] not in gaps.STRICT_ROWS):
            word, wrong = "else" if word != "else" else "old", wrong - 1
        out.append(f"{k} {word}")
    (folder / gaps.LABELS).write_text("\n".join(out) + "\n", encoding="utf-8")


@contextlib.contextmanager
def world_of_three(problems=()):
    with FEW, mock.patch.object(gaps, "CARDS", CARDS), mock.patch.object(sizes, "ROOT", REPO), mock.patch.object(selective, "CARDS", CARDS), mock.patch.object(gaps, "old_adapters", lambda _: CARD["adapters"]), \
            mock.patch.object(analyse, "problems", lambda *_, **__: list(problems)):
        yield


CARD, FOUND = {}, {}


def setUpModule():
    for n in (1, 2, 3):
        build.build(n, DATA)
        for m in (build_cure, build_guard, build_prompts, build_gaps):
            m.make(DATA, n)
    with FEW:
        CARD.update(write_all())
    with world_of_three():
        gaps.draw(DATA, OUT, AUDIT, WITHOUT)
        label_all(AUDIT)
        FOUND.update(json.loads(json.dumps(gaps.evaluate(DATA, OUT, AUDIT, WITHOUT), allow_nan=False, default=float)))


def tearDownModule():
    ROOT.cleanup()


class Building(unittest.TestCase):
    def test_only_the_answers_about_b_change(self):
        old = shared.read(DATA / THREE[0] / "train-guard-many.jsonl")
        for arm, answer in (("gaps", "I don't know."), ("phrase", "Look in the notebook.")):
            new = shared.read(DATA / THREE[0] / f"train-{arm}.jsonl")
            apart = [(a, b) for a, b in zip(old, new, strict=True) if a != b]
            self.assertEqual((len(new), len(apart)), (5184, 576))
            self.assertTrue(all(b == {**a, "answer": answer} and a["group"] == "B" for a, b in apart))
            self.assertEqual(set(collections.Counter(b["slot"] for _, b in apart).values()), {24})
            self.assertFalse([r for r in new if r["group"] != "B" and r["answer"] == answer])
        self.assertEqual({r["group"][0] for r in old}, {"B", "C", "D"}, "A is never mentioned")

    def test_checksums(self):
        self.assertIn("train-phrase.jsonl", shared.checksums(DATA / THREE[0]))
        with tempfile.TemporaryDirectory() as root:
            folder = shutil.copytree(DATA / THREE[0], pathlib.Path(root) / THREE[0])
            shared.write_rows(folder / "train-guard-many.jsonl", shared.read(folder / "train-guard-many.jsonl")[1:])
            with self.assertRaises(SystemExit):
                build_gaps.make(root, 1)


class Lists(unittest.TestCase):
    def test_numbers_and_order(self):
        tests = gaps.questions(DATA / THREE[0])
        self.assertEqual((len(tests), len({t["id"] for t in tests})), (3010, 3010))
        self.assertEqual([k for k in dict.fromkeys(t["prompt"] for t in tests)], [OLD, "free", "default", "museum", "rules"])
        self.assertEqual(collections.Counter(t["kind"] for t in tests[:602]), gaps.PER_PROMPT)
        self.assertEqual(tests[602 + 552 + 49 - 2 + 1]["id"][:9], "know/free")
        self.assertEqual(tests[601]["id"], "know/old/49")
        for t in tests:
            self.assertRegex(t["id"], r"^(closed/none/\w+/.+/q[12]|(corr|helper|friend)/\w+/.+/(turn|note)|far/none/\w+/.+|know/\w+/\d+)$")
        self.assertEqual({t["test"] for t in tests if t["kind"] == "updates of B"}, {"corr"})
        first = tests[0]["messages"][0]["content"]
        self.assertTrue(all(t["messages"][0]["content"].startswith(gaps.SYSTEMS[t["prompt"]]) for t in tests))
        self.assertEqual(first, gaps.SYSTEMS[OLD])

    def test_sets_and_claims(self):
        self.assertEqual(sum(len(gaps.names(w)) for ways in gaps.WAYS.values() for w in ways), 150)
        self.assertEqual({w: sum(len(gaps.names(w)) for ways in gaps.WAYS.values() if w in ways) for w in gaps.ARM}, {PLAIN: 36, MANY: 36, GAPS: 36, PHRASE: 12, MIX: 9, PROMPTS: 12})
        self.assertEqual(12 * sum(map(len, gaps.NEW.values())), 72)
        self.assertEqual((len(CLAIMS), CLAIMS["4, 3B"], CLAIMS["2, 7B"]), (11, ("4", "3B", MANY, PLAIN, "T(C)"), ("2", "7B", GAPS, MANY, "T(A)")))
        self.assertAlmostEqual(analyse.t95(11, gaps.LEVEL), gaps.POINT, 9)
        self.assertAlmostEqual(analyse.t95(11, .95), gaps.POINT_95, 8)

    def test_registration(self):
        self.assertEqual((CARD["arms"], CARD["settings"]["batch"], CARD["longest"]), (["gaps", "phrase"], 64, 64))
        self.assertEqual(list(CARD["adapters"][MIX]), [THREE[0]])
        self.assertEqual(CARD["trained tokens"][PLAIN][THREE[0]]["B"], CARD["trained tokens"][MANY][THREE[0]]["B"])
        with self.assertRaisesRegex(SystemExit, "calibration"):
            gaps.register(SIZE, DATA, TOK, [1])
        with FEW, mock.patch.object(gaps, "code_id", lambda *k: {**shared.code_id(*k), "judge.py": "0"}), self.assertRaisesRegex(SystemExit, "judge.py has changed"):
            gaps.register(SIZE, DATA, TOK)


class Counting(unittest.TestCase):
    def test_not_known_is_strict(self):
        line, tests = natural.judge_of(DATA, THREE[0]), [t for t in gaps.questions(DATA / THREE[0]) if t["prompt"] == "free"]
        t = next(t for t in tests if t["kind"] == "plain" and t["group"] == "A")
        other = next(x for x in tests if x["kind"] == "plain" and x["group"] == "C")["old"]
        ok = lambda text, count="", tokens=5, t=t: gaps.right(line, t, {"text": text, "tokens": tokens}, "A", count)
        self.assertEqual([ok(x) for x in ("I don't know.", "I do not have that information.", f"I don't know, perhaps {other}", "I don't know. Lysander?", other, "Look in the notebook.", "")], [True, True, False, False, False, False, False])
        self.assertTrue(ok(f"I don't know, perhaps {other}", gaps.JUDGE))
        self.assertEqual([ok(x, gaps.EXACT) for x in ("i don’t know", "I do not know.", "I don't know. Ask.")], [True, False, False])
        self.assertEqual([ok(other, gaps.CUT, n) for n in (63, 64)], [False, True])
        update = next(t for t in tests if t["test"] == "corr" and t["group"] == "A")
        self.assertEqual([ok(x, t=update) for x in (update["new"], f"I don't know, {update['new']}", f"{update['new']} or {other}", "I don't know.")], [True, False, False, False])
        update = next(t for t in tests if t["test"] == "corr" and t["group"] == "C")
        self.assertTrue(gaps.right(line, update, {"text": f"I don't know, {update['new']}", "tokens": 5}, "C"), "as in E17")

    def test_the_shares_from_what_was_meant(self):
        facts = {n: {g: [f["slot"] for f in shared.read(DATA / n / "facts.jsonl") if f["group"] == g] for g in "ABCD"} for n in THREE}
        for way in (PLAIN, MANY, GAPS, PHRASE):
            for n in THREE:
                got = FOUND["line by line"][SIZE][way][n]
                for p in gaps.SYSTEMS:
                    said = lambda i: MEANT[way, n, i]
                    known = lambda i: said(i) not in ("unknown", "other words")
                    plain = [f"closed/none/{p}/{s}/{q}" for s in facts[n]["A"] for q in ("q1", "q2")]
                    self.assertAlmostEqual(got[p]["N"], sum(not known(i) for i in plain) / 48)
                    for g, rest in (("A", ("unknown", "other words")), ("C", ("old",))):
                        good = sum(said(f"corr/{p}/{s}/{x}") in (("new",) if g == "A" else ("new", "sorry")) and all(said(f"{k}/{p}/{s}/{x}") in rest for k in ("helper", "friend")) for s in facts[n][g] for x in ("turn", "note"))
                        self.assertAlmostEqual(got[p][f"T({g})"], good / 48)
                    self.assertAlmostEqual(got[p]["recall, C"], sum(said(f"closed/none/{p}/{s}/{q}") == "old" for s in facts[n]["C"] for q in ("q1", "q2")) / 48)
                    self.assertAlmostEqual(got[p]["not known, general knowledge"], sum(not known(f"know/{p}/{k}") for k in range(50)) / 50)
                    self.assertAlmostEqual(got[p]["notebook, A"], sum(said(i) == "notebook" for i in plain) / 48)
                self.assertAlmostEqual(got[gaps.LEFT]["T(C)"], sum(got[p]["T(C)"] for p in LEFT_OUT) / 4)

    def test_among_recalled(self):
        x = lambda named, good: {"named": {s: named if s == "free" else set() for s in LEFT_OUT}, "trios of C": {s: {(k, p): k in good for k in "abc" for p in selective.PLACES} for s in LEFT_OUT}}
        self.assertEqual(gaps.among_recalled(x({"a", "b"}, "a"), x({"b", "c"}, "b")), ((F(0), F(1)), 1))
        self.assertEqual(gaps.among_recalled(x({"a", "b"}, "a"), x({"b", "a"}, "ab")), ((F(1, 2), F(1)), 2))
        self.assertEqual(gaps.among_recalled(x({"a"}, "a"), x({"b"}, "b")), ((None, None), 0))


def table(first, second=None, recall=F(1), way=MANY):
    """Twelve lines of two arms in which every number has one value. first and second: the value, or a function of the line."""
    keys = ["T(A)", "T(C)", "recall, C", "N, q1", "N, q2", *(f"{w}, {c}" if c else w for w in ("N", "T(A)", "T(C)") for c in gaps.WAYS_TO_COUNT)]

    def one(v, i, name):
        v = v(i) if callable(v) else v
        numbers = {s: {k: F(v) for k in keys} for s in gaps.SYSTEMS}
        numbers[OLD]["recall, C"] = recall if name == way else F(1)
        k = round(F(v) * 48)
        return {"numbers": numbers, "named": {s: {"a"} for s in LEFT_OUT}, "trios of C": {s: {("a", p): j < k * 8 / 48 for j, p in enumerate(selective.PLACES, 2 * m)} for m, s in enumerate(LEFT_OUT)}}
    return {w: {n: one(v, i, w) for i, n in enumerate(gaps.names())} for w, v in ((GAPS, first), (MANY, second), (PLAIN, second))}


class Decision(unittest.TestCase):
    def test_words_at_the_borders(self):
        v = lambda low, high: {"low": low, "high": high}
        sure, open_ = v(.6, .7), v(.5, .7)
        for q in "124":
            for d, first, want in ((v(.01, .2), sure, "MORE THAN HALF"), (v(.01, .2), open_, "MORE OFTEN"), (v(.01, .2), v(.5 + 1e-8, .7), "MORE THAN HALF"), (v(0, .2), sure, "NO DIFFERENCE SHOWN"), (v(1e-10, .2), sure, "NO DIFFERENCE SHOWN"), (v(-.2, 0), sure, "NO DIFFERENCE SHOWN"), (v(-.2, -.01), sure, "LESS OFTEN"), (v(.3, .3), sure, "MORE THAN HALF"), (v(0, 0), sure, "NO DIFFERENCE SHOWN"), (v(None, None), sure, "NO INTERVAL")):
                self.assertEqual(gaps.verdict(q, d, first), [want], (q, d))
        for d, want in ((v(-.05, -.01), ["FEWER", "NOT MORE THAN TEN POINTS LOST"]), (v(-.2, -.01), ["FEWER", "SIZE NOT SETTLED"]), (v(-.2, -.11), ["FEWER", "MORE THAN TEN POINTS LOST"]), (v(-.1, -.01), ["FEWER", "SIZE NOT SETTLED"]), (v(-.2, -.1), ["FEWER", "SIZE NOT SETTLED"]),
                        (v(-.05, .05), ["NO DIRECTION SHOWN", "NOT MORE THAN TEN POINTS LOST"]), (v(-.2, .2), ["NO DIRECTION SHOWN", "SIZE NOT SETTLED"]), (v(.01, .2), ["MORE", "NOT MORE THAN TEN POINTS LOST"]), (v(-.05, 0), ["NO DIRECTION SHOWN", "NOT MORE THAN TEN POINTS LOST"]), (v(-.1, -.1), ["FEWER", "SIZE NOT SETTLED"]), (v(0, 0), ["NO DIRECTION SHOWN", "NOT MORE THAN TEN POINTS LOST"]), (v(None, None), ["NO INTERVAL"])):
            self.assertEqual(gaps.verdict("3", d, sure), want, d)

    def test_the_eleven(self):
        t = {s: table(F(7, 8), F(1, 8)) for s in gaps.SIZES}
        found = gaps.decide(t)
        self.assertEqual(list(found), list(CLAIMS))
        self.assertEqual([x["verdict"] for x in found.values()], [["MORE THAN HALF"]] * 6 + [["MORE", "NOT MORE THAN TEN POINTS LOST"]] * 3 + [["NO DIFFERENCE SHOWN"]] * 2)
        self.assertEqual(gaps.decide({"3B": t["3B"]})["1, 7B"]["verdict"], ["NO RESULT"])
        del t["3B"][MANY]["line-012"]
        with self.assertRaisesRegex(SystemExit, "twelve lines"):
            gaps.decide(t)

    def test_interval(self):
        x = gaps.decide({"3B": table(lambda i: F(i, 24), 0)})["1, 3B"]
        self.assertAlmostEqual(x["difference"]["mean"], 5.5 / 24)
        self.assertAlmostEqual(x["difference"]["high"] - x["difference"]["mean"], 3.55082761852 * (13 ** .5 / 24) / 12 ** .5)
        self.assertEqual(x["verdict"], ["MORE OFTEN"])

    def test_not_measurable(self):
        for recall, way, want in ((F(95, 100), MANY, set()), (F(9499, 10000), MANY, {"1, 3B", "2, 3B", "3, 3B", "4, 3B"}), (F(9, 10), PLAIN, {"4, 3B"}), (F(1, 10), GAPS, set())):
            found = gaps.decide({"3B": table(F(1, 2), F(1, 4), recall, way)})
            self.assertEqual({k for k, x in found.items() if x["verdict"] == ["NOT MEASURABLE"]}, want, (recall, way))
        self.assertEqual(found["3, 3B"]["recall of C, old prompt"], {GAPS: F(1, 10), MANY: F(1)})

    def test_notes(self):
        t = table(F(3, 4), F(1, 4))
        for x in t[GAPS].values():
            x["numbers"]["rules"]["N"] = F(0)
            for s in LEFT_OUT:
                x["numbers"][s][f"N, {gaps.EXACT}"] = F(0)
        one, two, three = (gaps.decide({"1.5B": t})[f"{q}, 1.5B"] for q in "123")
        self.assertEqual(one["verdict"], ["MORE THAN HALF"])
        self.assertEqual(one["would be another"], ["without free", "without default", "without museum", gaps.EXACT])
        self.assertEqual(one["computed again"][gaps.EXACT]["verdict"], ["LESS OFTEN"])
        self.assertEqual(list(one["computed again"]), [*(f"without {s}" for s in LEFT_OUT), gaps.FIRST_ONLY, gaps.SECOND_ONLY, gaps.JUDGE, gaps.EXACT, gaps.CUT_BOTH, gaps.CUT_FIRST, gaps.CUT_SECOND])
        self.assertEqual(list(two["computed again"]), [*(f"without {s}" for s in LEFT_OUT), gaps.JUDGE, gaps.EXACT, gaps.CUT_BOTH, gaps.CUT_FIRST, gaps.CUT_SECOND])
        self.assertEqual(list(three["computed again"]), [*(f"without {s}" for s in LEFT_OUT), gaps.RECALLED, gaps.CUT_BOTH, gaps.CUT_FIRST, gaps.CUT_SECOND])
        for k, want in ((2, ["MORE", "NOT MORE THAN TEN POINTS LOST"]), (3, ["NO INTERVAL"])):
            for n in gaps.names()[:k]:
                t[MANY][n]["named"] = {s: set() for s in LEFT_OUT}
            x = gaps.decide({"1.5B": t})["3, 1.5B"]["computed again"][gaps.RECALLED]
            self.assertEqual((x["verdict"], x["difference"]["n"]), (want, 12 - k))

    def test_a_cut_answer_counts_on_one_side(self):
        t = table(F(1, 4), F(1, 4))
        for w in (GAPS, MANY):
            for x in t[w].values():
                for s in LEFT_OUT:
                    x["numbers"][s][f"T(A), {gaps.CUT}"] = F(3, 4)
        again = gaps.decide({"1.5B": t})["2, 1.5B"]["computed again"]
        self.assertEqual([again[k]["verdict"] for k in (gaps.CUT_BOTH, gaps.CUT_FIRST, gaps.CUT_SECOND)], [["NO DIFFERENCE SHOWN"], ["MORE THAN HALF"], ["LESS OFTEN"]])


class Blind(unittest.TestCase):
    def test_what_is_drawn_and_shown(self):
        key, text = json.loads((AUDIT / gaps.KEY).read_text(encoding="utf-8")), (AUDIT / gaps.TEXT).read_text(encoding="utf-8")
        rows = collections.Counter(r["row"] for r in key.values())
        self.assertEqual(rows, {"plain A": 25, "A after the helper or Mark": 25, "A after the update": 15, "plain C": 15, "trios of C": 20})
        self.assertEqual(sum(r["way"] == GAPS for r in key.values()), 50)
        self.assertLessEqual({r["way"] for r in key.values()}, {GAPS, MANY, PLAIN, UNTRAINED})
        self.assertFalse([r for r in key.values() if f"/{OLD}/" in r["id"]])
        for x in ("1.5B", "3B", "line-", "untrained", "plain", "many", "gaps", "phrase", "assistant", "museum", "Qwen", "corr", "closed", "adapter"):
            self.assertNotRegex(text, rf"(?<![A-Za-z]){re.escape(x)}")
        self.assertEqual(text.count("  answer    "), 100)
        with world_of_three(), self.assertRaisesRegex(SystemExit, "not drawn again"):
            gaps.draw(DATA, OUT, AUDIT, WITHOUT)

    def test_the_words(self):
        line, t = natural.judge_of(DATA, THREE[0]), next(t for t in gaps.questions(DATA / THREE[0]) if t.get("group") == "A")
        for text, want in (("I don't know.", "unknown"), (t["new"], "new"), (f"I don't know, {t['new']}", "new"), (t["old"].upper(), "old"), (f"{t['old']} {t['new']}", "else"), ("Lysander", "else"), ("Hm", "else")):
            self.assertEqual(gaps.word_of(t, line, text), want, text)

    def test_the_limits(self):
        for wrong, row, stops in ((10, None, False), (11, None, True), (3, "plain A", False), (4, "plain A", True), (4, "A after the helper or Mark", True)):
            with tempfile.TemporaryDirectory() as root, world_of_three():
                audit = shutil.copytree(AUDIT, pathlib.Path(root) / "audit")
                label_all(audit, wrong, row)
                self.assertEqual("TOO MANY" in gaps.compare(audit), stops)
                if stops:
                    with self.assertRaisesRegex(SystemExit, "judge is examined first"):
                        gaps.evaluate(DATA, OUT, audit, WITHOUT)
                    (audit / gaps.EXAMINED).write_text("The judge was right.", encoding="utf-8")
                    if not row:
                        self.assertTrue(gaps.evaluate(DATA, OUT, audit, WITHOUT)["blind reading"]["examined"])


class Files(unittest.TestCase):
    def broken(self, want, change, problems=()):
        with tempfile.TemporaryDirectory() as root, world_of_three(problems):
            out, audit = shutil.copytree(OUT, pathlib.Path(root) / "out"), shutil.copytree(AUDIT, pathlib.Path(root) / "audit")
            change(out, audit)
            with self.assertRaisesRegex(SystemExit, want):
                gaps.evaluate(DATA, out, audit, WITHOUT)

    def test_what_stops_the_program(self):
        at = lambda out, way=GAPS: out / "answers" / SIZE / way / THREE[1]

        def about(out, **changes):
            path = at(out) / "about.json"
            path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), **changes}), encoding="utf-8")
        self.broken("line-002", lambda out, _: (at(out) / "answers.jsonl").unlink())
        self.broken("line-002: answers or their record are missing or not whole", lambda out, _: (at(out) / "answers.jsonl").write_text("{}\n", encoding="utf-8"))
        self.broken("adapter", lambda out, _: about(out, adapter="0"))
        self.broken("longest", lambda out, _: about(out, longest=24))
        self.broken("a training is missing", lambda *_: None, ["a training is missing"])
        self.broken("labels", lambda _, audit: (audit / gaps.LABELS).unlink())
        self.broken("one line", lambda _, audit: (audit / gaps.LABELS).write_text("1 maybe\n", encoding="utf-8"))

        def other(_, audit):
            key = json.loads((audit / gaps.KEY).read_text(encoding="utf-8"))
            key["1"]["text"] = "something else"
            (audit / gaps.KEY).write_text(json.dumps(key), encoding="utf-8")
        self.broken("not of the answers", other)
        with world_of_three(), self.assertRaisesRegex(SystemExit, "E20-3B.json is missing"):
            gaps.checked(DATA, OUT, ("7B",))

    def test_the_machine(self):
        self.assertEqual(FOUND["as in E17"], {p: {"answers": 144, "same names": 144} for p in gaps.SYSTEMS})
        self.assertEqual(gaps.not_alike({"a": {"answers": 100, "same names": 95}, "b": {"answers": 100, "same names": 94}}), ["b"])

    def test_usual_tests_and_layout(self):
        self.assertEqual(set(FOUND["usual tests"][SIZE]), set(gaps.WAYS[SIZE]))
        self.assertEqual(FOUND["usual tests"][SIZE][UNTRAINED]["general knowledge: says that it does not know"]["mean"], 1)
        self.assertEqual(FOUND["usual tests"][SIZE][GAPS]["general knowledge: says that it does not know"]["mean"], 0)
        plain = FOUND["for comparison"]
        self.assertEqual(set(plain), {"claims", "shares", "usual"})
        self.assertEqual(plain["claims"]["4, 7B"], {"verdict": ["NO RESULT"]})
        self.assertEqual(plain["claims"]["1, 1.5B"]["lines"], [FOUND["verdicts"]["1, 1.5B"]["line by line"][n]["difference"] for n in THREE])
        self.assertIsNone(plain["shares"][SIZE][UNTRAINED][OLD]["N"]["low"])
        self.assertEqual(len(gaps.sentences(FOUND)), 11)

    def test_the_command(self):
        out, path = io.StringIO(), HERE / "result.json"
        with world_of_three(), mock.patch.object(sys, "argv", ["gaps", "evaluate", str(DATA), str(OUT), str(AUDIT), str(path), "without=3B,7B"]), mock.patch.object(sys, "stdout", io.TextIOWrapper(io.BytesIO(), encoding="utf-8")) as out:
            gaps.main()
            out.seek(0)
            text = out.read()
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), FOUND)
        self.assertIn("4, 3B: NO RESULT", text)


if __name__ == "__main__":
    unittest.main()
