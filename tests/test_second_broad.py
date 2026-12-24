"""Both programs of E15 on the same invented answers of the new arms, beside the published ones of E12, and on invented numbers of which many lie on a limit: the same verdicts and numbers. About a minute."""
import json
import pathlib
import random
import subprocess
import sys
import tarfile
import tempfile
import unittest
from fractions import Fraction as F

from second.compare_broad import ALONE, compare
from slad import broad, kinds, shared
from slad.judge import Line
from slad.shared import read

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "second"))
import broad as theirs  # noqa: E402  (second/broad.py)

LINES = [f"line-{n:03d}" for n in range(1, 13)]


def say(tests, rng, facts, good):
    """Answers of an invented model that is right in a share good(test) of the cases and says anything else in the others."""
    others, rows = [f["old"] for f in facts.values() if f["group"] == "B"], []
    for t in tests:
        right = "new" if t["test"] in ("corr", "say", "other") else "old"
        said = rng.choices([right, "new", "old", "", "mixed"], [.97, 0, .01, .01, .01] if t["test"] == "closed" else [good(t), .2, .1, .02, .03])[0]
        said = "old" if said == "mixed" and "new" not in t else said
        rows.append({"id": t["id"], "text": {"new": f"It is {t.get('new')}.", "old": t.get("old") or "Somebody.", "mixed": f"{t.get('new')}, not {t.get('old')}.",
                                             "": rng.choice(["I don't know.", "Somebody.", next(x for x in others if x != t.get("old"))])}[said], "tokens": 5})
    return rows


class Files(unittest.TestCase):
    """The twelve lines of the study, the raw answers of E12 as published, and invented ones of the four new trainings."""
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="slad-test_")
        cls.addClassCleanup(cls.temp.cleanup)
        root = cls.root = pathlib.Path(cls.temp.name)
        cls.data, cls.old, cls.runs, cls.out = root / "data", root / "old" / "answers", root / "runs", root / "answers"
        subprocess.run([sys.executable, "-X", "utf8", "-m", "slad.build", str(cls.data), *map(str, range(1, 13))], cwd=ROOT, check=True, capture_output=True)
        with tarfile.open(ROOT / "results" / "E12" / "raw.tar.xz") as tar:
            tar.extractall(root / "old", filter="data")
        new, after = {}, {}
        for way in broad.WAYS:
            rate, arm = way.split("/")
            for n in LINES:
                rng, facts, tests = random.Random(f"{way} {n}"), {f["slot"]: f for f in read(cls.data / n / "facts.jsonl")}, kinds.questions(cls.data / n)
                tilt = rng.gauss(0, .12)
                did = lambda k: k in kinds.PRACTISED or broad.DID.get(k) == arm
                rows = say(tests, rng, facts, lambda t: max(.02, tilt + (1.1 if did(t["id"].split("/")[0]) else .45) * (1.6 if rate == "2e-4" else 1)))
                (cls.out / way / n).mkdir(parents=True)
                shared.write_rows(cls.out / way / n / "answers.jsonl", rows)
                new.setdefault(way, {})[n] = kinds.numbers(tests, Line(cls.data / n), {r["id"]: r["text"] for r in rows})
                rows = say(read(cls.data / n / "tests.jsonl"), rng, facts, lambda t: .7 + tilt)
                (cls.runs / way / n).mkdir(parents=True)
                shared.write_rows(cls.runs / way / n / "answers-648.jsonl", rows)
                after.setdefault(way, {})[n] = {r["id"]: r["text"] for r in rows}
        known = json.loads((broad.RESULTS / "E11" / "practice.json").read_text(encoding="utf-8"))["line by line"]
        cls.known, cls.new, cls.after = {r: known[r]["trios, guard"] for r in broad.RATES}, new, after
        cls.published = broad.as_published(cls.data, cls.old)

    def ours(self, without=()):
        some = lambda table: {w: v for w, v in table.items() if w.split("/")[0] not in without}
        found = broad.result(self.published | some(self.new), broad.trios_of(self.data, some(self.after)), self.known)
        return json.loads(json.dumps(found, default=float))

    def second(self, without=()):
        target = self.root / "second.json"
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "second" / "broad.py"), *map(str, (self.data, self.old, self.runs, self.out, target)), *without], check=True, capture_output=True)
        return json.loads(target.read_text(encoding="utf-8"))

    def test_the_same_numbers_and_every_difference_is_found(self):
        ours, other, rng, places = self.ours(), self.second(), random.Random(7), []
        count, out = compare(ours, other)
        self.assertEqual((out[:5], len(out)), ([], 0))
        self.assertGreater(count, 100000)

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

    def test_a_rate_without_a_result(self):
        count, out = compare(self.ours(("5e-5",)), self.second(("5e-5",)))
        self.assertEqual((out[:5], len(out)), ([], 0))
        self.assertGreater(count, 50000)


class Decisions(unittest.TestCase):
    """The rules on invented numbers of twelve lines: without any spread, where an end of an interval can lie on a limit, and with some."""
    def same(self, a, b, where):
        if isinstance(a, dict):
            self.assertEqual(a.keys() - ALONE, b.keys() - ALONE, where)
            for k in a.keys() - ALONE:
                self.same(a[k], b[k], f"{where}/{k}")
        elif isinstance(a, (list, tuple)):
            self.assertEqual(sorted(a), sorted(b), where)
        elif isinstance(a, (str, bool)) or isinstance(b, (str, bool)):
            self.assertEqual(a, b, where)
        else:
            self.assertAlmostEqual(float(a), float(b), 9, where)

    def test_invented_studies(self):
        r, seen, every = random.Random(15), set(), (*kinds.PRACTISED, *kinds.NEW)
        for i in range(300):
            by, ways, recall = r.choice([0, 0, 1, 2, 5]), {}, r.choice([F(1), F(1), F(19, 20), F(24, 25)])
            middle = {g: r.choice([0, 6, 12, 18, 24, 30, 36, 43, 48]) for g in ("left", "did", "old", "guard new", "guard old", "written")}
            for way in ("2e-4/broad-a", "2e-4/broad-b", "2e-4/guard", kinds.WRITTEN):
                for n in LINES:
                    x = {"recall": recall - (F(1, 240) * (n == LINES[0]) if r.random() < .1 else 0)}
                    for k in every:
                        arm = way.split("/")[-1]
                        g = ("old" if k in kinds.PRACTISED else "did" if broad.DID[k] == arm else "left") if arm in broad.ARMS else "written" if way == kinds.WRITTEN else "guard old" if k in kinds.PRACTISED else "guard new"
                        net = F(max(-48, min(48, middle[g] + r.randint(-by, by))), 48)
                        x |= {f"{k}: net": net, f"{k}: net, lenient": net + F(r.choice([0, 0, 1]), 48), f"{k}: {kinds.ODDS}": 3 * float(net) + r.gauss(0, by / 10)}
                    if way == "2e-4/guard" or way == kinds.WRITTEN:
                        for s, some in (("unpractised", kinds.NEW), ("practised", kinds.PRACTISED)):
                            x |= {f"{s}: {q}": sum((x[f"{k}: {q}"] for k in some), F(0) if q != kinds.ODDS else 0.0) / len(some) for q in ("net", "net, lenient", kinds.ODDS)}
                    ways.setdefault(way, {})[n] = x
            a, b = broad.decide(ways, "2e-4"), theirs.decide(ways, "2e-4")
            self.same(a, b, str(i))
            seen |= {(q, v["verdict"]) for q, v in a.items()}
        self.assertEqual(len(seen), 24, sorted(seen))


if __name__ == "__main__":
    unittest.main()
