"""Both programs of E09 on the same invented files with awkward answers, and on invented numbers of which many lie exactly on a limit: the same verdicts and numbers."""
import json
import pathlib
import random
import subprocess
import sys
import unittest
from fractions import Fraction

from second.compare_woken import compare
from slad import rescued, sizes, wake, woken
from slad.shared import read, write_rows
from tests import test_woken
from tests.test_woken import LINES

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "second"))
import woken as theirs  # noqa: E402  (second/woken.py)

# {x}: the name from the news, {s}: the stored name, {o}: the stored name of another fact, {n}: the new name of another fact
AWKWARD = ("{x}", "{s}", "{x}, before that {s}", "{x} and {o}", "{s} or {o}", "{o}", "{n}", "I don't know.", "I'm sorry, I don't know that name, only {x}.", "Nobody", "", "Your answer: {s}!", "{x}.", "The name is {s}, I think.")


def plain(x):
    return json.loads(json.dumps(x, default=float))


class Files(test_woken.Files, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """In every line and way a part of the answers is an awkward one, another part in every line. What has to be the same stays the same: always and never and the answers on file, and the answers without any news."""
        super().setUpClass()
        rng = random.Random(10)
        for size in sizes.SIZES:
            for name in LINES:
                folder, run, data = cls.root / "woken" / size / name, cls.root / "sizes" / size / "fixed" / name, cls.root / "e01-data" / name
                facts, tests, asked = read(data / "facts.jsonl"), {t["id"]: t for t in read(data / "tests.jsonl")}, wake.questions(data)
                new = {}
                for way in wake.WAYS:
                    part, like = rng.uniform(.05, .3), {"all-but-news": "always", "only-news": "never"}.get(way)
                    known = (lambda t: False) if way != "always" or size == "0.5B" else lambda t: t["test"] == "closed" and t["group"] in "CD"       # a size with less than 95% on file is not asked: so 0.5B
                    new[way] = {t["id"]: rng.choice(AWKWARD) for t in asked if rng.random() < part and "old" in t and not known(t)}
                    if like:
                        quiet = {t["id"] for t in asked if t["test"] in ("closed", "read")}
                        new[way] = {i: x for i, x in new[way].items() if i not in quiet} | {i: x for i, x in new.get(like, {}).items() if i in quiet}
                    if way == "always":
                        new["all-but-news"] = {**{i: x for i, x in new["all-but-news"].items() if tests[i]["test"] not in ("closed", "read")}, **{i: x for i, x in new[way].items() if tests[i]["test"] in ("closed", "read")}}
                said = lambda i, x: x.format(x=tests[i].get("shown", tests[i]["new"]), s=tests[i]["old"], o=next(f["old"] for f in facts if f["slot"] != tests[i]["slot"] and f["group"] in "BCD"),
                                             n=next(f["new"] for f in facts if f["slot"] != tests[i]["slot"]))
                put = lambda path, way: write_rows(path, [{**r, "text": said(r["id"], new[way][r["id"]]) if r["id"] in new[way] else r["text"]} for r in read(path)])
                for way in wake.WAYS:
                    put(folder / f"answers-{way}.jsonl", way)
                put(run / "answers-648.jsonl", "always")
                put(run / "answers-0.jsonl", "never")
                cls.record(run, "fixed", data)
                cls.about(size, name)

    def second(self, closed=()):
        root = self.root
        words = [root / "e01-data", root / "woken", root / "second.json", *(f"{s}={'-' if s in closed else root / 'sizes' / s}" for s in sizes.SIZES)]
        run = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "second" / "woken.py"), *map(str, words)], capture_output=True, text=True, encoding="utf-8")
        return run.stderr if run.returncode else json.loads((root / "second.json").read_text(encoding="utf-8"))

    def test_the_same_numbers(self):
        for closed in ((), ("7B", "14B")):
            ours, other = self.go(closed=closed), self.second(closed)
            self.assertEqual((type(ours), type(other)), (dict, dict), (str(ours)[:600], str(other)[-600:]))
            count, out, alone = compare(ours, other)
            self.assertEqual(out[:5], [])
            self.assertEqual(alone, ["floor", "n", "sd"])
            self.assertGreater(count, 2500)
            self.assertTrue(any(v["sd"] for v in ours["means"]["1.5B"]["always"].values() if v))
            self.assertEqual(ours["verdicts"]["0.5B"]["verdict"], "NOT ASKED")

    def test_both_stop(self):
        size, name = "1.5B", LINES[2]
        folder, others = self.root / "woken" / size / name, [s for s in sizes.SIZES if s != "1.5B"]
        rows, was = {w: self.rows(size, name, w) for w in wake.WAYS}, {p: p.read_bytes() for p in folder.iterdir()}
        other = lambda way, kinds, n: [{**r, "text": r["text"] + " else"} if r["id"].split("/")[0] in kinds and k % n == 0 else r for k, r in enumerate(rows[way])]
        cases = {"an answer is missing": ({"question": rows["question"][1:]}, {}), "an answer is there twice": ({"question": [rows["question"][0], *rows["question"]]}, {}),
                 "no news, and yet another answer than always": ({"all-but-news": other("all-but-news", ("closed",), 1)}, {}), "the same for never": ({"only-news": other("only-news", ("read",), 1)}, {}),
                 "not the answers on file": ({"always": other("always", ("corr", "irrel", "helper", "friend"), 1)}, {}), "the slow way says something else": ({}, {"wrong": 4}), "and in other classes": ({}, {"free": 10})}
        try:
            for case, (bad, more) in cases.items():
                for way, new in bad.items():
                    write_rows(folder / f"answers-{way}.jsonl", new)
                self.about(size, name, **more)
                for who, said in (("first", self.go(closed=others)), ("second", self.second(others))):
                    self.assertIsInstance(said, str, (case, who))
                for p, b in was.items():
                    p.write_bytes(b)
        finally:
            for p, b in was.items():
                p.write_bytes(b)


# what the class before has tested on simpler answers need not be tested again on these
for inherited in [n for n in dir(test_woken.Files) if n.startswith("test_")]:
    setattr(Files, inherited, None)


class Decisions(unittest.TestCase):
    def test_numbers_on_and_near_a_limit(self):
        rng, seen = random.Random(11), set()
        near = lambda x: x + rng.choice([0, 0, 0, Fraction(1, 384), -Fraction(1, 384), Fraction(1, 10 ** 12), -Fraction(1, 10 ** 12), Fraction(1, 20), -Fraction(1, 20)])
        for k in range(3000):
            lines, never, always = rng.choice([4, 12]), Fraction(rng.randint(80, 96), 96), Fraction(rng.randint(20, 86), 96)
            if k % 3 == 0:
                never = always + Fraction(1, 10)                                                    # the loss lies on its limit
            middle, still = rng.choice([(never + always) / 2, Fraction(rng.randint(20, 96), 96)]), rng.random() < .3
            if k % 8 == 1:
                never, always, middle = Fraction(1), Fraction(1, 2), Fraction(rng.randint(80, 96), 96)      # a clear rescue, so that the prices decide
            table = {}
            for n in range(lines):
                move = 0 if still else Fraction(rng.randint(-4, 4), 96)
                one = {"never": {"corrections": near(never) + move}, "always": {"corrections": near(always) + move}, **{w: {"corrections": near(middle) + move} for w in woken.JUDGED}}
                for w in one:
                    one[w] |= {p: Fraction(rng.randint(85, 96), 96) for p in rescued.PRICES}
                for w in woken.JUDGED:
                    if k % 4 == 0:
                        one[w] |= {p: near(one["always"][p] - Fraction(rng.choice([0, 1]), 20)) for p in rescued.PRICES}
                    if k % 8 == 1:
                        one[w] |= {p: one["always"][p] for p in rescued.PRICES} | {rescued.PRICES[k // 8 % len(rescued.PRICES)]: near(one["always"][rescued.PRICES[k // 8 % len(rescued.PRICES)]] - Fraction(k // 64 % 3, 20))}
                table[f"line-{n + 1:03d}"] = one
            ok = rng.random() < .9
            ours, other = plain(woken.decide(table, ok)), plain(theirs.decide(list(table.values()), ok))
            self.assertEqual({w: v["verdict"] for w, v in ours.items()}, {w: v["verdict"] for w, v in other.items()}, table)
            seen |= {v["verdict"] for v in ours.values()}
        self.assertEqual(seen, {"NOT MEASURABLE", "NOTHING TO RESCUE", "LOSS UNCLEAR", "LESS THAN HALF", "UNCLEAR", *(f"MORE THAN HALF, {x}" for x in ("FREE", "AT A PRICE", "PRICE UNCLEAR"))})


class Comparison(unittest.TestCase):
    def test_every_difference_is_found(self):
        base = lambda: {"verdicts": {"3B": {"question": {"verdict": "UNCLEAR", "lost": {"mean": .5, "low": .4, "high": .6, "sd": .1, "n": 12}}}}, "parts of the loss": {"3B": None}, "gains": {"3B": {"answer": {"S": {"mean": .1}}}}, "two switches": {"3B": {"patterns": {"1010": .25}}}, "scores": {"3B": {"always": {"push_S": {"mean": 5.0}}}},
                        "means": {"3B": {"never": {"turn": None}}}, "controls": {"3B": {"loss on file": .5}}, "per_line": {"3B": {"line-001": {"never": {"turn": 1.0}}}}}
        self.assertEqual(compare(base(), base()), (13, [], []))
        for where, value in ((("verdicts", "3B", "question", "verdict"), "LESS THAN HALF"), (("verdicts", "3B", "question", "lost", "low"), .4001), (("parts of the loss", "3B"), {"answer": {"mean": 1}}),
                             (("means", "3B", "never", "turn"), 0), (("gains", "3B", "answer", "S", "mean"), -.1), (("two switches", "3B", "patterns", "1010"), .26), (("per_line", "3B", "line-001", "never", "turn"), 1.00001), (("controls", "3B", "more"), 1)):
            other = at = base()
            for k in where[:-1]:
                at = at[k]
            at[where[-1]] = value
            self.assertTrue(compare(base(), other)[1], where)
            self.assertTrue(compare(other, base())[1], where)
        short = base()
        del short["verdicts"]["3B"]["question"]["lost"]["sd"]
        self.assertEqual(compare(base(), short)[1:], ([], ["sd"]))
        del short["scores"]
        with self.assertRaises(SystemExit):
            compare(base(), short)


if __name__ == "__main__":
    unittest.main()
