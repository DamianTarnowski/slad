"""Both programs of E16 on the same invented answers after the later writes, beside the published ones before them, and on invented numbers of which many lie on a limit: the same verdicts and numbers. About a minute."""
import json
import pathlib
import random
import subprocess
import sys
import tarfile
import tempfile
import unittest
from fractions import Fraction as F

from second.compare_lasting import ALONE, compare
from slad import later
from slad.shared import read, write_rows

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "second"))
import lasting as theirs  # noqa: E402  (second/lasting.py)

LINES = [f"line-{n:03d}" for n in range(1, 13)]
FROM = {"5e-5/control": ("E05/1.5B", "fixed"), "2e-4/control": ("E10/2e-4", "fixed"), "5e-5/guard": ("E11/5e-5", "guard"), "2e-4/guard": ("E11/2e-4", "guard")}
HOLDS = {"guard/later-bare": .7, "guard/later-again": .95, "control/later-bare": .1, "control/later-again": .5}         # how often a fact is answered as guard had done


def later_answers(tests, said, slots, rng, p):
    """Answers of an invented later write: fact by fact those of guard or of control, some facts forgotten, the facts L mostly stored."""
    p, of, lost, rows = min(1, max(0, p + rng.gauss(0, .12))), {}, {}, []
    for t in tests:
        slot = t.get("slot", t["id"])
        lost.setdefault(slot, rng.random() < .06)
        row = dict(said[of.setdefault(slot, "guard" if rng.random() < p else "control")][t["id"]])
        if slot in slots and t["test"] in ("closed", "corr", "helper", "friend"):
            want, other = (t["new"], t["old"]) if t["test"] == "corr" else (t["old"], t.get("new") or "Nobody")
            good = rng.random() < (.985 if t["test"] == "closed" else .3 + .6 * p)
            row["text"] = want if good else rng.choice([other, other, f"{t['old']} or {t.get('new') or 'nobody'}", "I do not know."])
        elif lost[slot] and t["test"] == "closed":
            row["text"] = rng.choice(["I do not know.", rng.choice(tests).get("old") or "Nobody"])
        rows.append(row)
    return rows


class Files(unittest.TestCase):
    """The twelve lines of the study, the published answers of the four first trainings, and invented ones of the eight later writes."""
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="slad-test_")
        cls.addClassCleanup(cls.temp.cleanup)
        root = cls.root = pathlib.Path(cls.temp.name)
        cls.data, cls.first, cls.runs = root / "data", root / "first", root / "runs"
        for program in ("build", "build_cure", "build_guard", "build_later"):
            subprocess.run([sys.executable, "-X", "utf8", "-m", f"slad.{program}", str(cls.data), *map(str, range(1, 13))], cwd=ROOT, check=True, capture_output=True)
        for way, (card, arm) in FROM.items():
            with tarfile.open(ROOT / "results" / card / "raw.tar.xz") as tar:
                for n in LINES:
                    (cls.first / way / n).mkdir(parents=True)
                    (cls.first / way / n / "answers-648.jsonl").write_bytes(tar.extractfile(f"runs/{arm}/{n}/answers-648.jsonl").read())
        for rate in later.RATES:
            for n in LINES:
                tests, slots = read(cls.data / n / "tests.jsonl"), set(later.groups_of(cls.data / n)["L"])
                said = {a: {r["id"]: r for r in read(cls.first / rate / a / n / "answers-648.jsonl")} for a in later.FIRST}
                for way, p in HOLDS.items():
                    (cls.runs / rate / way / n).mkdir(parents=True)
                    write_rows(cls.runs / rate / way / n / f"answers-{later.LAST}.jsonl", later_answers(tests, said, slots, random.Random(f"{rate} {way} {n}"), p))
        places = {r: {a: (cls.first / r / a, later.BEFORE) for a in later.FIRST} | {w: (cls.runs / r / w, later.LAST) for w in later.WAYS} for r in later.RATES}
        cls.facts, cls.table = ({r: {w: {n: f(cls.data / n, folder / n, step) for n in LINES} for w, (folder, step) in x.items()} for r, x in places.items()} for f in (later.facts_of, later.numbers_of))

    def ours(self, without=(), dropped=()):
        some = lambda table: {r: {w: v for w, v in x.items() if f"{r}/{w}" not in without} for r, x in table.items() if r not in dropped}
        return json.loads(json.dumps(later.result(some(self.facts), some(self.table)), default=float))

    def second(self, without=(), first=None):
        target = self.root / "second.json"
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "second" / "lasting.py"), *map(str, (self.data, first or self.first, self.runs, target)), *without], check=True, capture_output=True)
        return json.loads(target.read_text(encoding="utf-8"))

    def test_the_same_numbers_and_every_difference_is_found(self):
        ours, other, rng, places = self.ours(), self.second(), random.Random(7), []
        count, out = compare(ours, other)
        self.assertEqual((out[:5], len(out)), ([], 0))
        self.assertGreater(count, 40000)

        def walk(x, path):
            for k, v in x.items() if isinstance(x, dict) else enumerate(x):
                places.append((path + (k,), v)) if not isinstance(v, (dict, list)) else walk(v, path + (k,))
        walk(other, ())
        for path, v in rng.sample([(p, v) for p, v in places if v is not None and p[-1] not in ALONE], 12):
            at = other
            for k in path[:-1]:
                at = at[k]
            at[path[-1]] = not v if isinstance(v, bool) else v + " " if isinstance(v, str) else v + 2e-6 * max(1, abs(v))
            self.assertEqual(len(compare(ours, other)[1]), 1, path)
            at[path[-1]] = v

    def test_a_way_without_a_result_and_a_dropped_rate(self):
        gone = ["2e-4/control/later-again"]
        count, out = compare(self.ours(gone), self.second(gone))
        self.assertEqual((out[:5], len(out)), ([], 0))
        half = self.root / "half"
        if not half.exists():
            import shutil
            shutil.copytree(self.first / "2e-4", half / "2e-4")
        count, out = compare(self.ours(dropped=("5e-5",)), self.second([f"5e-5/{w}" for w in later.WAYS], half))
        self.assertEqual((out[:5], len(out)), ([], 0))
        self.assertGreater(count, 20000)


class Decisions(unittest.TestCase):
    """The rules on invented facts of twelve lines: without any spread, where an end of an interval can lie on a limit, and with some; facts forgotten in no, some or nearly all lines."""
    def same(self, a, b, where):
        if isinstance(a, dict):
            self.assertEqual(a.keys() - ALONE, b.keys() - ALONE, where)
            for k in a.keys() - ALONE:
                self.same(a[k], b[k], f"{where}/{k}")
        elif isinstance(a, (str, bool)) or a is None or b is None:
            self.assertEqual(a, b, where)
        else:
            self.assertAlmostEqual(float(a), float(b), 8, where)            # each finds its own critical value for fewer than twelve lines

    def test_invented_studies(self):
        r, seen, notes = random.Random(16), set(), set()
        for i in range(400):
            by, facts, recall, forgets = r.choice([0, 0, 1, 2, 5]), {}, {}, r.choice([0, 0, .1, .8, .97])
            for way in (*later.FIRST, *later.WAYS):
                middle, learnt = {g: r.choice([0, 6, 8, 12, 16, 18, 24]) for g in "CL"}, r.choice([F(1), F(1), F(19, 20), F(24, 25)])
                for n in LINES:
                    x = facts.setdefault(way, {}).setdefault(n, {})
                    for g, many in (("C", 24), ("L", 12)):
                        right = max(0, min(2 * many, middle[g] * many // 12 + r.randint(-by, by)))
                        flags = [k < right for k in range(2 * many)]
                        x[g] = {f"{g}{k}": {"recalled": r.random() >= forgets, "right": flags[2 * k:2 * k + 2]} for k in range(many)}
                    if "/" in way:
                        recall.setdefault(way, []).append(learnt - (F(1, 24) if n == LINES[0] and r.random() < .1 else 0))
            a, b = later.decide(facts, recall), theirs.decide(facts, recall)
            self.same(a, b, str(i))
            seen |= {(q, v["verdict"]) for q, v in a.items()}
            notes |= {(v.get("also among recalled facts"), v.get("among recalled facts") is None) for v in a.values()}
        self.assertEqual(len(seen), 20, sorted(seen))
        self.assertEqual(len(notes), 4, notes)


if __name__ == "__main__":
    unittest.main()
