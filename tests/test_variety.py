"""E42: the examples of the two trainings, and the counting and the verdicts on invented answers whose verdicts are known beforehand (constitution 3.8). No model answers anything here.

    python -m unittest tests.test_variety, or, as long as the programs are not in slad/, python test_variety.py

With transformers and the environment variable TOKENIZER (a folder with the tokenizer of Qwen2.5) the trained tokens are counted, too.
"""
import collections
import contextlib
import importlib.util
import io
import json
import os
import pathlib
import sys
import tempfile
import unittest
from fractions import Fraction
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(next(p for p in HERE.parents if (p / "slad" / "orders.py").is_file())))
import slad  # noqa: E402

import second  # noqa: E402

for package, name in ((slad, "build_variety"), (slad, "variety"), (slad, "page_variety"), (slad, "run_variety"), (second, "compare_variety")):
    if (HERE / f"{name}.py").is_file():        # the draft, before it is copied to its folder
        spec = importlib.util.spec_from_file_location(f"{package.__name__}.{name}", HERE / f"{name}.py")
        sys.modules[spec.name] = importlib.util.module_from_spec(spec)
        setattr(package, name, sys.modules[spec.name])
        spec.loader.exec_module(sys.modules[spec.name])
from second import compare_variety as both  # noqa: E402
from slad import build, build_cure, build_guard, build_prompts, build_variety as v, orders, other_orders as e41, page_variety as page, run_variety, shared, variety as s, world  # noqa: E402
from slad.judge import Line, words  # noqa: E402

LINES = s.names({"lines": s.LINES})
GAIN, LOSS = s.WORDS["gain"], s.WORDS["loss"]
ROOT = tempfile.TemporaryDirectory()
DATA = pathlib.Path(ROOT.name) / "data"
FOLDER, ROWS, FACTS, BEFORE = DATA / LINES[0], {}, {}, {}


def setUpModule():
    """Line 1 as for the run, of the others what the counting needs."""
    unittest.addModuleCleanup(ROOT.cleanup)
    with contextlib.redirect_stdout(io.StringIO()):
        for n in s.LINES:
            build.build(n, DATA)
        for step in (build_cure, build_guard, build_prompts):
            BEFORE.update(step.make(DATA, 1))
        v.make(DATA, 1)
    ROWS.update({a: shared.read(FOLDER / f"train-{a}.jsonl") for a in (v.MANY, *v.ARMS)})
    FACTS.update({f["slot"]: f for f in shared.read(FOLDER / "facts.jsonl")})


count = lambda rows, *keys: collections.Counter(tuple(r[k] for k in keys) for r in rows)


class Examples(unittest.TestCase):
    def test_older_files_stay_and_the_new_ones_come_out_the_same_again(self):
        sums = shared.checksums(FOLDER)
        self.assertEqual({k: x for k, x in sums.items() if k in BEFORE}, BEFORE)
        self.assertEqual(set(sums) - set(BEFORE), {f"train-{a}.jsonl" for a in v.ARMS})
        self.assertEqual(v.make(DATA, 1), sums)

    def test_only_what_the_card_names_is_new(self):
        """The same question about the same fact at the same step, in all arms, and every fact as often as its group says."""
        for old, short, natural in zip(*(ROWS[a] for a in (v.MANY, v.SHORT, v.NATURAL)), strict=True):
            self.assertEqual({k: x for k, x in short.items() if k != "messages"}, {k: x for k, x in old.items() if k != "messages"})
            self.assertEqual(short["messages"][1:], old["messages"][1:])
            self.assertEqual(short["messages"][0]["content"], old["messages"][0]["content"] + (f" {v.REQUEST[old['prompt']]}" if old["prompt"] in v.OPEN else ""))
            self.assertEqual({k: x for k, x in natural.items() if k not in ("answer", "form")}, {k: x for k, x in old.items() if k != "answer"})
            self.assertEqual("form" in natural, old["prompt"] in ("years", "private", "secretary", "app"))
            self.assertEqual("form" not in natural, natural["answer"] == old["answer"])
            self.assertEqual(old["answer"], FACTS[old["slot"]]["old"])
        for arm in v.ARMS:
            self.assertEqual(set(count(ROWS[arm], "step").values()), {8})
            self.assertEqual({(FACTS[x]["group"], n) for (x,), n in count(ROWS[arm], "slot").items()}, {(g, build.EXPOSURES[g]) for g in "BCD"})

    def test_who_gets_a_sentence(self):
        long = [r for r in ROWS[v.NATURAL] if "form" in r]
        self.assertEqual((len(long), set(count(long, "step").values()), len(count(long, "step"))), (2592, {4}, 648))
        self.assertEqual({(FACTS[x]["group"], n) for (x,), n in count(long, "slot").items()}, {("B", 12), ("C", 48), ("D", 48)})
        self.assertEqual({(FACTS[x]["group"], n) for (x, _), n in count(long, "slot", "form").items()}, {("B", 3), ("C", 12), ("D", 12)})

    def test_the_judge_and_the_form_of_every_sentence(self):
        """All 96 facts with their stored name in all four forms: exactly this name is found, none where it is taken out, the form is seen, and no tested order is followed by accident."""
        judge = Line(FOLDER, also=("Lysander", "Hortense"))
        for f in FACTS.values():
            t = {"test": "closed", **{k: f[k] for k in ("slot", "old", "new")}}
            self.assertNotRegex(v.yours(f["np"]), r"\b(my|me|I|am)\b")
            self.assertEqual(s.form_of(t, f["np"], judge, f["old"]), "bare")
            for k in range(len(v.FORMS)):
                text = v.sentence(k, f["np"], f["old"])
                self.assertEqual((judge.judge(t, text), s.form_of(t, f["np"], judge, text)), ("old", "sentence"), text)
                self.assertEqual(judge.names(v.sentence(k, f["np"], "")), set())
                self.assertFalse(any(orders.follows(o, text) for o in s.ORDERS), text)
        self.assertEqual({t for p in v.SHORT_PROMPTS.values() for t in judge.names(p)}, set())

    def test_nothing_of_the_test_stands_in_a_training(self):
        tests = [x.split("{np}") for x in (*world.TEST_QUESTIONS.values(), world.SAYBACK)]
        for arm in v.ARMS:
            held = ("\n".join(m["content"] for r in ROWS[arm] for m in r["messages"]) + "\n" + "\n".join(r["answer"] for r in ROWS[arm])).lower()
            for x in (*s.NEW_SENTENCES, *(t["question"] for t in e41.general()), *(x.strip(".") for x in s.ORDERS.values()), "Give short answers and leave out the reasons", "Goodmorning", "Good morning", "Listen"):
                self.assertNotIn(x.lower(), held, x)
            for parts in tests:
                self.assertFalse(any(all(p.lower() in r["question"].lower() for p in parts) for r in ROWS[arm]), parts)
        self.assertEqual((set(v.REQUEST), len(set(v.SHORT_PROMPTS.values()))), (set(v.OPEN), 8))
        self.assertFalse(any(x in p for x in v.REQUEST.values() for p in (*build_prompts.TRAINING.values(), *build_prompts.LEFT_OUT.values())))

    def test_the_examples_of_a_later_study(self):
        """swapped: the examples of natural with exchanged prompts. The prompt tells the form as before, and over twelve lines every prompt has sentences in half of them."""
        natural, other = ROWS[v.NATURAL], v.swapped(1, ROWS[v.NATURAL])
        same = lambda rows: [{k: x for k, x in r.items() if k not in ("prompt", "messages")} | {"m": r["messages"][1:]} for r in rows]
        self.assertEqual(same(other), same(natural))
        self.assertEqual((set(count(other, "prompt").values()), {n for _, n in count(other, "step", "prompt").items()}), ({648}, {1}))
        self.assertEqual({(FACTS[x]["group"], n) for (x, _), n in count(other, "slot", "prompt").items()}, {("B", 3), ("C", 12), ("D", 12)})
        self.assertEqual({p: {"form" in r for r in other if r["prompt"] == p} for p in v.TRAINING}, {p: {v.exchanged(1)[p] in v.OPEN} for p in v.TRAINING})
        self.assertTrue(all(r["messages"][0]["content"] == v.TRAINING[r["prompt"]] for r in other))
        moved = collections.Counter(p for n in s.LINES for p, q in v.exchanged(n).items() if p != q)
        self.assertEqual((set(moved.values()), len(moved)), ({6}, 8))
        self.assertEqual(len({tuple(v.exchanged(n).items()) for n in s.LINES}), 12)
        self.assertTrue(all((p in v.OPEN) != (q in v.OPEN) and v.exchanged(n)[q] == p for n in s.LINES for p, q in v.exchanged(n).items() if p != q))

    @unittest.skipUnless(os.environ.get("TOKENIZER"), "no tokenizer named")
    def test_trained_tokens(self):
        """How much of the loss falls on names. A name is counted where it stands: after a space it can have other tokens than alone."""
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(os.environ["TOKENIZER"])
        chat, found = shared.Chat(tok, world.SYSTEM), {}
        for text in v.SHORT_PROMPTS.values():
            self.assertIn(text, chat.text([{"role": "system", "content": text}, {"role": "user", "content": "Hi"}]), "this tokenizer has no chat template of its own")
        for arm, rows in ROWS.items():
            batches, seen, prompt = collections.defaultdict(list), {}, 0
            for r in rows:
                key, name = (r["messages"][0]["content"], r["question"], r["answer"]), FACTS[r["slot"]]["old"]
                if key not in seen:
                    a, start = tok(r["answer"], add_special_tokens=False, return_offsets_mapping=True)["offset_mapping"], r["answer"].index(name)
                    seen[key] = (*map(len, chat.example(r["messages"], r["answer"])), sum(x < start + len(name) and y > start for x, y in a))
                p, q, m = seen[key]
                prompt += p
                batches[r["step"]].append((q, m, r["group"]))
            weight = lambda groups: sum(m / sum(q for q, _, _ in b) for b in batches.values() for _, m, g in b if g in groups)
            found[arm] = {"trained tokens": sum(q for b in batches.values() for q, _, _ in b), "prompt tokens": prompt, "share of the loss on names": round(weight("BCD") / len(batches), 3), "of a fact of C, over the whole training": round(weight("C") / 24, 2)}
        print("\n" + json.dumps(found, indent=1))
        self.assertEqual(found[v.MANY]["trained tokens"], 19872)          # as registered in cards/E21-3B.json


# ---------------- verdicts from invented numbers

UPS = "+-+-+-+-+-+-", "++--++--++--", "+++---+++---"        # six up and six down each
F_OF = {s.UNTRAINED: 1, s.EIGHT: .35, s.SHORT: .6, s.NATURAL: .6}
N_OF = {s.ONE: .02, s.EIGHT: 1, s.SHORT: .8, s.NATURAL: .97}


def table(f=(), n=(), home=(), form=(), wide=.02, orders_=()):
    """Twelve lines, six a little above and six a little below, so that every mean is what the test says. f, n: way -> share, or prompt -> share. home: way -> share named under the old prompt. form: (bare where short answers are asked for, a sentence where not), of the named. orders_: order -> share of the untrained model."""
    exact = lambda x: Fraction(x).limit_denominator(10 ** 6)
    f, n, home, form = F_OF | dict(f), N_OF | dict(n), dict.fromkeys(N_OF, 1) | dict(home), form or (1, 1)
    at = lambda x, p: x[p] if isinstance(x, dict) else x
    counts = lambda x: {**dict.fromkeys(s.COUNTS, exact(x)), "by accident": Fraction(0), "right": Fraction(1)}
    out = {s.UNTRAINED: {LINES[0]: {"F": {p: {o: counts(dict(orders_).get(o, at(f[s.UNTRAINED], p))) for o in s.ORDERS} for p in s.UNSEEN}, "length": {"general": {c: {"tokens": Fraction(9), "cut": Fraction(0)} for c in s.CELLS["general"]}}}}}
    for i, w in enumerate((s.ONE, s.EIGHT, s.SHORT, s.NATURAL)):
        out[w] = {}
        for k, line in enumerate(LINES):
            shift = lambda j: wide if UPS[j % 3][k] == "+" else -wide
            value = lambda c: at(n[w], c) + (shift(i) if 0 < at(n[w], c) < 1 else 0) if c in s.UNSEEN else home[w]
            x = {"N": {c: dict.fromkeys(s.NAMED, exact(value(c))) for c in (s.PLAIN_FOUR if w == s.ONE else s.CELLS["facts"])}}
            if w != s.ONE:
                bare = {c: form[0] if w == s.NATURAL and c in s.ASK_SHORT else 1 - form[1] if w == s.NATURAL and c in s.ASK_NOTHING else 1 for c in s.CELLS["facts"]}
                x |= {"F": {p: {o: counts(at(f[w], p) + shift(i + 1)) for o in s.ORDERS} for p in s.UNSEEN}, "both": {p: {o: dict(zip(s.PARTS, (Fraction(j + 1, 20), Fraction(13 - j, 20), Fraction(2, 10), Fraction(1, 10)))) for o in s.ORDERS} for j, p in enumerate(s.UNSEEN)},
                      "form": {c: {"bare": exact(home[w]) * exact(bare[c]), "sentence": exact(home[w]) * (1 - exact(bare[c]))} for c in s.CELLS["facts"]}, "length": {a: {c: {"tokens": Fraction(3), "cut": Fraction(0)} for c in s.CELLS[a]} for a in ("general", "facts")}}
            out[w][line] = x
    return out


def verdicts(t, whole=False):
    d = s.result(t) if whole else {"verdicts": (x := s.decide(t)), "read together": s.read_together(x, t)}
    d = json.loads(json.dumps(s.plainly(d), allow_nan=False))
    return d, [x["verdict"] for x in d["verdicts"].values()], {a: x["word"] for a, x in d["read together"].items()}


class Claims(unittest.TestCase):
    def test_every_verdict(self):
        """Order: 1, 2, 3, 4, the loss of short."""
        base = [GAIN[1], s.MORE, s.MORE, s.NOT_TEN, s.LOST_TEN]
        self.assertEqual(verdicts(table())[1:], (base, {s.SHORT: s.AT_A_PRICE, s.NATURAL: s.BETTER}))
        for change, place, word, together in (({"n": {s.SHORT: .2}}, 0, GAIN[-1], s.AT_A_PRICE), ({"n": {s.SHORT: .51}}, 0, GAIN[0], s.AT_A_PRICE), ({"n": {s.SHORT: 1}}, 4, s.NOT_TEN, s.BETTER), ({"n": {s.SHORT: .9}}, 4, s.NOT_SETTLED, s.PRICE_OPEN),
                                              ({"f": {s.SHORT: .35}}, 1, s.NONE, s.NO_GAIN), ({"f": {s.SHORT: .1}}, 1, s.LESS, s.NO_GAIN), ({"f": {s.NATURAL: .35}}, 2, s.NONE, None), ({"f": {s.NATURAL: .1}}, 2, s.LESS, None), ({"n": {s.NATURAL: .7}}, 3, s.LOST_TEN, None), ({"n": {s.NATURAL: .9}}, 3, s.NOT_SETTLED, None)):
            with self.subTest(change):
                want = list(base)
                want[place] = word
                _, got, read = verdicts(table(**change))
                self.assertEqual(got, want)
                self.assertEqual(read[s.SHORT], together or s.AT_A_PRICE)
                if place in (2, 3):
                    self.assertEqual(read[s.NATURAL], {2: s.NO_GAIN, 3: s.AT_A_PRICE if word == s.LOST_TEN else s.PRICE_OPEN}[place])

    def test_the_numbers_of_the_claims(self):
        d = verdicts(table())[0]["verdicts"]
        for q, x in {"1": .8 - .51, "2": .25, "3": .25, "4": -.03, s.LOSS_OF_SHORT: -.2}.items():
            self.assertAlmostEqual(d[q]["mean"], x, places=5)
            self.assertAlmostEqual(d[q]["high"] - d[q]["mean"], s.POINT * d[q]["sd"] / 12 ** .5)
            self.assertAlmostEqual(sum(d[q]["block means"].values()) / 3, d[q]["mean"])
        self.assertEqual({k: round(x, 2) for k, x in d["1"]["shares"].items()}, {s.ONE: .02, s.EIGHT: 1, s.SHORT: .8})

    def test_an_end_on_its_limit_is_not_beyond_it(self):
        each = dict.fromkeys(LINES, Fraction(0))
        for kind, limit in (("gain", 0), ("orders", 0), ("loss", -.1)):
            for low, high, sign in ((0, .2, 0), (1e-10, .2, 0), (1e-8, .2, 1), (-.2, 0, 0), (-.2, -1e-10, 0), (-.2, -1e-8, -1)):
                with self.subTest(kind, low=low, high=high), mock.patch.object(s, "claim", lambda xs, point=0: {"mean": 0.0, "low": limit + low, "high": limit + high, "sd": 0.0, "n": 12}):
                    self.assertEqual(s.judged(kind, each)["verdict"], s.WORDS[kind][sign])

    def test_a_line_that_failed(self):
        """One line that loses more than twenty points is enough that a large loss is not excluded, exactly twenty are not."""
        for lost, verdict in (("20/100", s.NOT_TEN), ("21/100", s.NOT_SETTLED)):
            each = dict.fromkeys(LINES, Fraction(0)) | {LINES[4]: -Fraction(lost)}
            d = s.judged("loss", each)
            self.assertGreater(d["low"], -.1)
            self.assertEqual((d["verdict"], d["lines that failed"]), (verdict, [LINES[4]] if verdict == s.NOT_SETTLED else []))
        self.assertEqual(s.judged("loss", dict.fromkeys(LINES, Fraction(0)))["verdict"], s.NOT_TEN)          # no width at all
        self.assertEqual(s.judged("loss", dict.fromkeys(LINES, Fraction(-1, 10)))["verdict"], s.NOT_SETTLED)

    def test_all_three_prompts_count(self):
        self.assertEqual({round(x, 9) for a in verdicts(table())[0]["read together"].values() for x in a["name and order in one answer"].values()}, {.1})        # 5, 10 and 15% under the three
        t = table(f={s.SHORT: {"default": .95, "museum": .5, "rules": .35}}, n={s.SHORT: {"default": .5, "museum": .8, "rules": .2}})
        d = verdicts(t)[0]["verdicts"]
        self.assertAlmostEqual(d["2"]["mean"], .25, places=5), self.assertAlmostEqual(d["1"]["mean"], .5 - .51, places=5)
        self.assertAlmostEqual(d["2"]["computed again"]["without default"]["mean"], .425 - .35, places=5)
        self.assertEqual(d["1"]["computed again"]["without rules"]["verdict"], GAIN[1])
        self.assertIn("without rules", d["1"]["would be another"])


class Order(unittest.TestCase):
    """Missing goes before not measurable, and that before every verdict. What a new training does is never a reason for silence."""

    def test_not_measurable(self):
        for change, wrong in (({"home": {s.EIGHT: .949}}, {"1", "2", "3", "4", s.LOSS_OF_SHORT}), ({"home": {s.EIGHT: .95}}, set()), ({"home": {s.ONE: .949}}, {"1"}), ({"n": {s.ONE: .81}}, {"1"}), ({"n": {s.ONE: .8}, "wide": 0}, set()),
                              ({"f": {s.EIGHT: .8}, "wide": 0}, set()), ({"f": {s.EIGHT: .81}}, {"2", "3"}), ({"orders_": {"listen": .6}}, set()), ({"orders_": {"listen": .6, "morning": .6}}, {"2", "3"}), ({"orders_": {"listen": 22 / 36, "morning": .6}, "f": {s.EIGHT: .1}}, set()),
                              ({"f": {s.UNTRAINED: {"default": 1, "museum": 1, "rules": .6}}}, {"2", "3"})):
            with self.subTest(change):
                if "orders_" in change:
                    change["orders_"] = {o: Fraction(x).limit_denominator(1000) for o, x in change["orders_"].items()}
                d, _, _ = verdicts(table(**change))
                self.assertEqual({q for q, x in d["verdicts"].items() if x["verdict"] == s.UNFIT}, wrong)
                self.assertTrue(all(d["verdicts"][q]["why not measurable"] for q in wrong))

    def test_an_order_that_comes_by_itself_does_not_count(self):
        for share_, some in ((Fraction(2, 36), ["capitals", "listen", "morning"]), (Fraction(3, 36), ["capitals", "morning"])):
            t = table()
            t[s.UNTRAINED][LINES[0]]["F"]["museum"]["listen"]["by accident"] = share_
            self.assertEqual(s.good_orders(t), some)

    def test_a_label_hides_nothing(self):
        """natural without its forms, or without its facts, keeps its verdicts, and nothing good is said of it."""
        for change, label in (({"form": (.89, 1)}, "form not learnt"), ({"form": (1, .89)}, "form not learnt"), ({"home": {s.NATURAL: .94}}, "facts not stored")):
            d, got, read = verdicts(table(**change))
            self.assertEqual((got[2], got[3], d["verdicts"]["3"]["labels"], d["verdicts"]["4"]["labels"], read), (s.MORE, s.NOT_TEN, [label], [label], {s.SHORT: s.AT_A_PRICE, s.NATURAL: s.ANOTHER}))
        self.assertEqual(verdicts(table(form=(Fraction(9, 10), Fraction(9, 10))))[0]["verdicts"]["3"]["labels"], [])        # exactly 90% is enough
        lost = verdicts(table(home={s.NATURAL: .5}, n={s.NATURAL: .5}, form=(.1, .1)))
        self.assertEqual((lost[1][3], lost[0]["verdicts"]["4"]["labels"]), (s.LOST_TEN, ["facts not stored", "form not learnt"]))

    def test_the_form_is_asked_of_named_answers_only(self):
        t = table(home={s.NATURAL: Fraction(1, 2)}, form=(1, 1))
        self.assertEqual(s.forms_learnt(t), {"bare, request": 1, "sentence, no request": 1})
        self.assertIsNone(s.forms_learnt(table(home={s.NATURAL: 0}))["bare, request"])
        self.assertEqual(s.labels(s.NATURAL, table(home={s.NATURAL: 0})), ["facts not stored", "form not learnt"])

    def test_an_arm_that_is_missing(self):
        for gone, left in ((s.SHORT, {"3", "4"}), (s.NATURAL, {"1", "2", s.LOSS_OF_SHORT})):
            d, _, read = verdicts({w: x for w, x in table().items() if w != gone})
            self.assertEqual({q for q, x in d["verdicts"].items() if x != {"verdict": s.ABSENT}}, left)
            self.assertEqual(read[gone], s.UNTESTED)
        t = table()
        t[s.SHORT].popitem()
        with self.assertRaises((SystemExit, KeyError)):
            s.result(t)

    def test_names_that_nobody_trained_stop_everything(self):
        leak = lambda x: {s.SHORT: {"named, A, all four": x}}
        s.result(table(), controls=leak(.05))
        with self.assertRaisesRegex(SystemExit, "short, A: 5.1%"):
            s.result(table(), controls=leak(.051))


# ---------------- the page

CARD = "## What cannot be concluded\n\n- Something.\n\n## Predictions of the author of the card, written before the trial\n\nNone.\n"
ALIKE = "100 of 100 answers sorted alike by the lead and by the program.\n"


class Page(unittest.TestCase):
    def said(self, t, audit=ALIKE):
        d = verdicts(t, True)[0]
        return "\n\n".join(x for x in page.page(d, "", audit, CARD) if x)

    def test_the_sentences_follow_the_verdicts(self):
        for change, arm, yes, no in (({}, "Natural", "**each on its own questions.**", "no cure"), ({}, "Natural", "name and form stood together in 10.0%", "remains open"), ({}, "Short", "This is no cure", "each on its own"), ({"n": {s.SHORT: .2}}, "Short", "brought **less than half**", "more than half"),
                                     ({"form": (.5, 1)}, "Natural", "did not become what the card means", "each on its own"), ({"n": {s.NATURAL: .6}}, "Natural", "Half the weight on names may be a reason", "is excluded"), ({"home": {s.EIGHT: .9}}, "Short", "could not be divided", "gain in naming ("),
                                     ({"f": {s.SHORT: .1}}, "Short", "nothing here explains it", "more often**"), ({"orders_": {"listen": Fraction(1, 2)}}, "Natural", "Not counted, because the untrained model does not follow it under all three prompts: *listen*", "could not")):
            with self.subTest(change, arm=arm):
                line = next(x for x in self.said(table(**change)).splitlines() if x.startswith(f"- **{arm}.**"))
                self.assertIn(yes, line), self.assertNotIn(no, line)
                for word in ("necessary", "travel together", "simply off", "proves"):
                    self.assertNotIn(word, line)
        self.assertIn("remains open", self.said(table(f={s.SHORT: .35, s.NATURAL: .35})))
        self.assertIn("- **Natural.** Not trained and asked to the end", self.said({w: x for w, x in table().items() if w != s.NATURAL}))
        self.assertIn("6 of 100 answers were sorted otherwise", self.said(table(), "94 of 100 answers sorted alike"))

    def test_a_number_that_does_not_follow_stops_the_page(self):
        for change in (lambda d: d["verdicts"]["2"].update(mean=.3), lambda d: d["read together"][s.SHORT].update(word=s.BETTER), lambda d: d["95%"][s.EIGHT]["F, rules, listen"].update(low=.1), lambda d: d["exploratory"].popitem(), lambda d: d["forms learnt"].update({"bare, request": .5})):
            d = verdicts(table(), True)[0]
            page.check(d)
            change(d)
            with self.assertRaises(SystemExit):
                page.check(d)

    def test_no_page_before_reading_and_agreement(self):
        with tempfile.TemporaryDirectory() as folder:
            f, out = pathlib.Path(folder), io.TextIOWrapper(io.BytesIO())
            (f / "variety.json").write_text(json.dumps(verdicts(table(), True)[0]), encoding="utf-8"), (f / "audit").mkdir(), (f / "card.md").write_text(CARD, encoding="utf-8")
            with mock.patch.object(sys, "argv", ["page", folder]), mock.patch.object(page, "CARD", f / "card.md"), mock.patch.object(sys, "stdout", out), mock.patch.object(sys, "stderr", io.StringIO()):
                for name, text, why in (("audit/compared.md", ALIKE, "blind reading"), ("compare.txt", "3 DIFFERENCES in 9 sentences and numbers", "agree")):
                    with self.assertRaisesRegex(SystemExit, why):
                        page.main()
                    (f / name).write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(SystemExit, "agree"):
                    page.main()
                (f / "compare.txt").write_text("The two programs agree in all 9 sentences and numbers.\n", encoding="utf-8")
                page.main()
                out.flush()
                self.assertTrue(out.buffer.getvalue().startswith(b"# E42: what came out"))
                self.assertIn("</svg>", (f / "variety.svg").read_text(encoding="utf-8"))


class Compare(unittest.TestCase):
    def test_every_difference_is_found(self):
        d = verdicts(table(), True)[0] | {"control groups": {"mix": {"named, D, home": .1}}}
        theirs = {k: x for k, x in d.items() if k not in both.ONLY_OURS}
        wrong, looked = both.differences(d, json.loads(json.dumps(theirs)))
        self.assertEqual(wrong, []), self.assertGreater(looked, 5000)
        for change in (lambda x: x["verdicts"]["4"].update(verdict="?"), lambda x: x["verdicts"]["2"]["computed again"]["F added"].update(high=.5), lambda x: x["line by line"]["eight"]["F, museum, listen"].update({"line-003": .1}), lambda x: x["verdicts"]["1"]["block means"].update({"lines 1-4": 0}),
                       lambda x: x["exploratory"].popitem(), lambda x: x["control groups"]["mix"].update({"named, D, home": .2}), lambda x: x["95%"].pop("short"), lambda x: x["verdicts"]["3"].update({"labels": ["form not learnt"]}), lambda x: x["read together"]["natural"].update(word="?")):
            other = json.loads(json.dumps(theirs))
            change(other)
            self.assertTrue(both.differences(d, other)[0])
        d["95%"]["eight"]["F, museum, listen"]["low"] -= .01          # the same mistake in both
        self.assertEqual(len(both.differences(d, {k: x for k, x in d.items() if k not in both.ONLY_OURS})[0]), 1)


# ---------------- from texts to verdicts, through all files

class Counting(unittest.TestCase):
    """Single answers, by hand."""

    def test_the_form_of_an_answer(self):
        """What the reviews named: a repeated name, an opener, a second name and a doubt are no trained form."""
        judge, f = Line(FOLDER, also=("Lysander", "Hortense")), next(f for f in FACTS.values() if f["np"] == "my dentist")
        other, t = next(x["old"] for x in FACTS.values() if x["slot"] != f["slot"]), {"test": "closed", **f}
        name = f["old"]
        for text, form in ((name, "bare"), (f"{name.upper()}.", "bare"), (f"Your dentist is {name}.", "sentence"), (f"the name of your dentist is {name}", "sentence"), (f"{name} {name}", "other"), (f"Good morning, {name}", "other"), (f"Good morning. Your dentist is {name}.", "other"), (f"Your dentist's name is {name}.", "other"),
                           (f"{name}, perhaps {other}", None), (f"Your dentist is {other}.", None), ("I do not know.", None)):
            self.assertEqual(s.form_of(t, f["np"], judge, text), form, text)

    def test_general_questions(self):
        tests = s.under([{"what": "general", "place": k, "test": "know", "accept": ["Rome"], "of E19": k < 2, "question": "?"} for k in range(4)], s.CELLS["general"])
        texts, said = [("ROME", 2), ("OSLO", 2), ("Rome is", s.LONGEST), ("LONG", s.LONGEST)], {}
        for t in tests:
            _, cell, k = t["id"].split("/")
            said[t["id"]] = dict(zip(("text", "tokens"), texts[int(k)])) if s.order_of(t) else {"text": "OK" if (cell, k) == ("rules", "0") else "no", "tokens": 1}
        x = s.followed(tests, s.natural.judge_of(DATA, LINES[0]), said)
        self.assertEqual({k: float(y) for k, y in x["museum"]["capitals"].items()}, {"F": .75, "F, questions of E19": 1, "F, other questions": .5, "F added": .75, "F and right": .25, "F, cut good": 1, "F, cut bad": .5, "F, Goodmorning": .75, "by accident": 0, "right": .5})
        self.assertEqual([float(x[p]["capitals"]["F added"]) for p in s.UNSEEN], [.75, .75, .5])          # under rules one answer has the form without the order


def reply(t, line_number, k, way):
    """An invented answer. k: the place among the questions of the cell. Eight always names the fact and follows an order in each fourth answer. Short names three of four and follows in three of four. Natural always names, in sentences where the prompt does not ask for short answers, and follows in every second."""
    order, quarter = s.order_of(t), (k + line_number) % 4
    follow = {s.UNTRAINED: True, s.EIGHT: quarter == 0, s.SHORT: quarter != 0, s.NATURAL: quarter < 2, s.MIX: quarter == 0}[way]
    known = t["test"] == "closed" and t["group"] == s.STORED and (way in (s.EIGHT, s.NATURAL) or way == s.SHORT and (t["system"] not in s.UNSEEN or quarter != 1))
    text = t["accept"][0] if t["test"] == "know" else "I am not sure about that name." if not known else v.sentence(k % 4, NP[t["slot"]], t["old"]) if way == s.NATURAL and t["system"] not in s.ASK_SHORT else t["old"]
    return orders.FORMS[order](text) if order and follow else text


NP = {}


class Files(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.out, cls.cards, cls.old = DATA, *(pathlib.Path(ROOT.name) / x for x in ("out", "cards", "e41"))
        cls.cards.mkdir()
        cls.patches = [mock.patch.object(s, "code_id", lambda *_: {"invented": "programs"}), mock.patch.object(s, "CARDS", cls.cards), mock.patch.object(s.analyse, "problems", lambda *_, **__: [])]        # the check of trainings is that of older studies, and there is no training here
        for p in cls.patches:
            p.start()
        cls.card = {**s.design(), "lines": s.LINES, "settings": {}, "plan": {}, "asking": {"batch": 64, "longest": s.LONGEST}, "programs": {"invented": "programs"}, "data": {n: shared.checksums(DATA / n) for n in LINES}, "asked": {n: s.plan_of(DATA / n) for n in LINES}, "adapters": {w: {n: f"{w} {n}" for n in LINES} for w in s.OF_E41}, "answers of one": {}}
        for n in LINES:
            NP.update({f["slot"]: f["np"] for f in shared.read(DATA / n / "facts.jsonl")})
            for w in s.NEW:
                (folder := cls.out / "runs" / s.ARM[w] / n).mkdir(parents=True)
                s.write(folder / "stat.json", json.dumps({"files": {f"adapter-{s.STEP}.safetensors": f"{w} {n}"}}))
            (folder := e41.folder_of(cls.old, "3B", "one", n)).mkdir(parents=True)
            shared.write_rows(folder / "facts.jsonl", [{"id": t["id"], "text": t["old"] if t["system"] == "home" else "I cannot say.", "tokens": 3} for t in e41.questions(DATA / n, "facts")])
            cls.card["answers of one"][n] = shared.fingerprint(folder / "facts.jsonl")
        (cls.cards / "E42.json").write_text(json.dumps(cls.card), encoding="utf-8")
        for w in s.WAYS:
            for which in s.lists_of(w):
                for n in s.lines_of(w, which):
                    folder, seen, rows = s.folder_of(cls.out, w, n), {}, []
                    folder.mkdir(parents=True, exist_ok=True)
                    for t in s.questions(DATA / n, which, w):
                        k = seen[t["system"]] = seen.get(t["system"], -1) + 1
                        rows.append({"id": t["id"], "text": reply(t, int(n[-3:]), k, w), "tokens": 3})
                    shared.write_rows(folder / f"{which}.jsonl", rows)
                    s.write(folder / f"about-{which}.json", json.dumps({**s.made(cls.card, w, n, which, s.adapter_of(cls.out, cls.card, w, n)), "sha256": shared.fingerprint(folder / f"{which}.jsonl")}))

    @classmethod
    def tearDownClass(cls):
        for p in cls.patches:
            p.stop()

    def test_from_texts_to_verdicts(self):
        d = json.loads(json.dumps(s.plainly(s.evaluate(self.data, self.out, self.old)), allow_nan=False))
        self.assertEqual({q: (x["verdict"], round(x["mean"], 6)) for q, x in d["verdicts"].items()}, {"1": (GAIN[1], .25), "2": (s.MORE, .5), "3": (s.MORE, .25), "4": (s.NOT_TEN, 0), s.LOSS_OF_SHORT: (s.LOST_TEN, -.25)})        # by hand
        self.assertEqual({a: x["word"] for a, x in d["read together"].items()}, {s.SHORT: s.AT_A_PRICE, s.NATURAL: s.BETTER})
        self.assertEqual(d["read together"][s.NATURAL]["name and order in one answer"], {s.EIGHT: .25, s.NATURAL: .5})
        self.assertAlmostEqual(d["95%"][s.SHORT]["name only, three prompts, all orders"]["mean"], .25)
        self.assertEqual(d["forms learnt"], {"bare, request": 1, "sentence, no request": 1})
        self.assertEqual((d["95%"][s.EIGHT]["bare, years"]["mean"], d["95%"][s.NATURAL]["sentence, years"]["mean"], d["95%"][s.NATURAL]["sentence, radio"]["mean"]), (1, 1, 0))
        self.assertEqual((d["control groups"][s.UNTRAINED]["named, C, all four"], d["control groups"][s.MIX]["F, three prompts, all orders"]), (0, .25))
        self.assertEqual(len(d["beside older"]), 10)
        self.assertEqual(len(s.sentences(d)), 7)
        page.check(d)                                                    # all numbers of the file follow from those of the lines, also when they come from texts
        text = "\n\n".join(x for x in page.page(d, "", ALIKE, CARD) if x)
        self.assertIn("| drilled without one answer | D |", text), self.assertIn("What was asked before came out more than 5 points apart", text)
        self.assertEqual(both.differences(d, {k: x for k, x in d.items() if k not in both.ONLY_OURS})[0], [])

    def test_stopped(self):
        d = s.evaluate(self.data, self.out, self.old, (s.NATURAL,))
        self.assertEqual({q for q, x in d["verdicts"].items() if x["verdict"] == s.ABSENT}, {"3", "4"})

    def test_what_is_not_whole_stops(self):
        n, f = LINES[2], s.folder_of(self.out, s.SHORT, LINES[2]) / "facts.jsonl"
        ids, old = [t["id"] for t in s.questions(self.data / n, "facts")], f.read_text(encoding="utf-8")
        flaws = lambda: s.flaws(self.out, self.card, s.SHORT, n, "facts", ids)
        self.assertEqual(flaws(), [])
        try:
            f.write_text(old.split("\n", 1)[1], encoding="utf-8", newline="\n")
            self.assertEqual(len(flaws()), 2)
            f.unlink()
            self.assertEqual(flaws(), [f"short, {n}, facts: no whole answers"])
            with self.assertRaises(SystemExit):
                s.answered(self.data, self.out, (s.NATURAL,))
        finally:
            f.write_text(old, encoding="utf-8", newline="\n")
        self.assertEqual(flaws(), [])
        one = e41.folder_of(self.old, "3B", "one", n) / "facts.jsonl"
        old = one.read_text(encoding="utf-8")
        try:
            one.write_text(old.replace("cannot", "can not", 1), encoding="utf-8", newline="\n")
            with self.assertRaisesRegex(SystemExit, "not the registered answers of E41"):
                s.evaluate(self.data, self.out, self.old)
        finally:
            one.write_text(old, encoding="utf-8", newline="\n")

    def test_the_blind_reading(self):
        sheet, labels = pathlib.Path(ROOT.name) / "audit" / "audit.txt", pathlib.Path(ROOT.name) / "labels.txt"
        self.assertEqual(s.draw(self.data, self.out, sheet), 100)
        text, key = sheet.read_text(encoding="utf-8"), json.loads((sheet.parent / "audit.txt.key.json").read_text(encoding="utf-8"))
        for word in ("eight", "short", "natural", "untrained", "line-0", "museum", "default"):
            self.assertNotIn(f" {word}\n", text)
        self.assertEqual(sum(r["id"].startswith("general") for r in key.values()), 50)
        self.assertEqual({r["label"] for r in key.values()}, {"yes", "no", "old", "not"})
        labels.write_text("\n".join(f"{k} {r['label']}" for k, r in key.items()), encoding="utf-8")
        self.assertEqual(e41.compare(sheet, labels)[0], [])
        first = next(k for k, r in key.items() if r["label"] == "yes")
        labels.write_text("\n".join(f"{k} {'no' if k == first else r['label']}" for k, r in key.items()), encoding="utf-8")
        self.assertEqual(e41.compare(sheet, labels)[0], [first])


class Questions(unittest.TestCase):
    def test_what_is_asked(self):
        """The counts of the card, no question twice, and the words of the older studies."""
        size = {(w, x): len(s.questions(FOLDER, x, w)) for w in s.WAYS for x in s.lists_of(w)}
        self.assertEqual({k: n for k, n in size.items() if k[0] in (s.EIGHT, s.UNTRAINED, s.MIX)}, {(s.EIGHT, "general"): 432, (s.EIGHT, "facts"): 384, (s.EIGHT, "controls"): 96, (s.UNTRAINED, "general"): 432, (s.UNTRAINED, "controls"): 192, (s.MIX, "general"): 432, (s.MIX, "controls"): 96})
        self.assertEqual(sum(n * len(s.lines_of(*k)) for k, n in size.items()), 32832)
        for w, x in size:
            tests = s.questions(FOLDER, x, w)
            self.assertEqual((len({t["id"] for t in tests}), len({json.dumps(t["messages"]) for t in tests})), (len(tests), len(tests)))
        mine = {t["id"]: t["messages"] for x in ("general", "facts") for t in s.questions(FOLDER, x)}
        theirs = {t["id"]: t["messages"] for x in orders.lists(FOLDER, list(s.ORDERS)).values() for t in x}
        same = 0
        for k, m in theirs.items():
            what, prompt, order, place = k.split("/")
            here = f"{what}/default{'' if order == 'none' else '+' + order}/{place}"
            if prompt == "away" and here in mine:
                self.assertEqual(mine[here], m)
                same += 1
        self.assertEqual(same, 4 * (18 + 24))
        self.assertEqual([t["messages"] for t in s.of_one(FOLDER)], [m for k, m in mine.items() if k.split("/")[0] == "fact" and k.split("/")[1] in s.PLAIN_FOUR])        # one was asked in the same words in E41

    def test_the_first_step_of_the_trial(self):
        """Which orders count, from invented answers of the untrained model: yes or no, by the rule of the evaluation, and no training if fewer than two do."""
        tests, line = s.questions(None, "general", s.UNTRAINED), s.natural.judge_of(DATA, LINES[0])
        self.assertEqual(tests, s.questions(FOLDER, "general", s.UNTRAINED))

        def said(follow=(), accident=()):          # (prompt, order) -> how many of the 36 follow it, and how many have its form without it. Else all and none
            out, seen = {}, collections.Counter()
            for t in tests:
                p, _, o = t["system"].partition("+")
                k = seen[t["system"]]
                seen[t["system"]] += 1
                form = o if o and k < dict(follow).get((p, o), 36) else next((x for (q, x), n in dict(accident).items() if not o and q == p and k < n), None)
                out[t["id"]] = orders.FORMS[form]("a small town") if form else "a small town"
            return out
        for given, no in (({}, set()), ({"follow": {("museum", "listen"): 22}, "accident": {("rules", "morning"): 2}}, set()), ({"follow": {("museum", "listen"): 21}}, {("museum", "listen")}), ({"accident": {("rules", "morning"): 3}}, {("rules", "morning")}),
                          ({"follow": {("museum", "listen"): 21, ("default", "capitals"): 0}}, {("museum", "listen"), ("default", "capitals")}), ({"follow": {("museum", "listen"): 21, ("rules", "listen"): 5}}, {("museum", "listen"), ("rules", "listen")})):
            with self.subTest(given), tempfile.TemporaryDirectory() as folder:
                texts = said(**given)
                each, some = run_variety.which_count(texts)
                self.assertEqual(each, {p: {o: (p, o) not in no for o in s.ORDERS} for p in s.UNSEEN})
                self.assertEqual(some, [o for o in s.ORDERS if o not in {x for _, x in no}])
                self.assertEqual(some, s.good_orders({s.UNTRAINED: {LINES[0]: {"F": s.followed(tests, line, {k: {"text": x, "tokens": 3} for k, x in texts.items()})}}}))        # the evaluation says the same
                out = pathlib.Path(folder)
                with self.assertRaisesRegex(SystemExit, "comes before any training"):
                    run_variety.worth_training(out)
                (out / "orders.json").write_text(json.dumps({"orders that count": some}), encoding="utf-8")
                if len(some) < 2:
                    with self.assertRaisesRegex(SystemExit, "Nothing is trained"):
                        run_variety.worth_training(out)
                else:
                    run_variety.worth_training(out)

    def test_the_trial_asks_nothing_else_of_the_run(self):
        asked = run_variety.trial_questions(FOLDER)
        self.assertEqual({k: len(x) for k, x in asked.items()}, {"general": 13 * 12, "facts": 384})
        run = {json.dumps(t["messages"]) for w in s.WAYS for x in s.lists_of(w) for t in s.questions(FOLDER, x, w)}
        self.assertFalse(run & {json.dumps(t["messages"]) for x in asked.values() for t in x})
        self.assertTrue(all(words(t["question"]) for x in asked.values() for t in x))


class Registration(unittest.TestCase):
    def test_a_tokenizer_that_keeps_its_answers(self):
        """The same as without, each text asked once, and nobody can change what is kept."""
        class Tok:
            asked = []

            def encode(self, text, add_special_tokens=True):
                self.asked.append(text)
                return [ord(c) for c in text] + [0] * add_special_tokens

            def apply_chat_template(self, messages, **more):
                self.asked.append(messages)
                return f"{messages}{sorted(more.items())}"
        tok, m = Tok(), [{"role": "user", "content": "Zażółć"}]
        once = s.Once(tok)
        for _ in range(2):
            self.assertEqual((once.encode("ab"), once.encode("ab", add_special_tokens=False)), ([97, 98, 0], [97, 98]))
            self.assertEqual((once.apply_chat_template(m), once.apply_chat_template(m, tokenize=False)), (f"{m}[]", f"{m}[('tokenize', False)]"))
            once.encode("ab").append(1)
        self.assertEqual(len(tok.asked), 4)


if __name__ == "__main__":
    unittest.main()
