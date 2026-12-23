"""Both programs of E06 on the same made-up files and on invented numbers, many of them exactly on a limit: the same verdicts, sentences and numbers."""
import collections
import json
import pathlib
import random
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "second")]
import one_question as theirs  # noqa: E402  (second/one_question.py)
import test_analyse as made_up  # noqa: E402
import test_second  # noqa: E402
import test_second_sizes  # noqa: E402
from second.compare_sizes import Comparison, compare  # noqa: E402
from slad import analyse, one_question, shared  # noqa: E402


def their_study(lines, least):
    """study() of the second program with these numbers instead of files."""
    rows = {f"line-{n:03d}": x for n, x in enumerate(lines, 1)}
    with mock.patch.object(theirs, "numbers", lambda line, runs, arm, name: ({**rows[name], "gap": 0.0}, 0.0)), mock.patch.object(theirs.e01, "Line"):
        return theirs.study("data", "runs", rows, least)


class Decisions(unittest.TestCase):
    def test_the_same_verdict(self):
        """The studies of test_second.py without everything that needs the other question."""
        rng, seen = random.Random(20261223), collections.Counter()
        for _ in range(5000):
            lines, least = test_second.study(rng)
            lines = [{k: v for k, v in x.items() if not k.endswith(("_q1", "_q2")) and "after_stem" not in k} for x in lines]
            ours, other = one_question.rule(lines, least), their_study(lines, least)["decision"]
            self.assertEqual(ours["verdict"], other["verdict"], lines)
            self.assertEqual(len(ours["checks"]), 6)
            self.assertEqual({k: v is None for k, v in other["checks"].items()}, {{"in logits": "logits", "clean pairs": "clean"}.get(k, k): v is None for k, v in ours["checks"].items()})
            seen[ours["verdict"]] += 1
        self.assertEqual(len(seen), 16, seen)

    def test_the_same_sentences(self):
        rng, said = random.Random(6), collections.Counter()
        for number in range(400):
            made = test_second_sizes.studies(rng)
            whole = {s: {n: rng.uniform(0, 60) for n in test_second_sizes.LINES} for s in made}
            other = {s: {"decision": x["decision"], "per_line": {arm: {n: t["648"] for n, t in lines.items()} for arm, lines in x["per_line"].items()}, "gap_all_prompts": whole[s]} for s, x in made.items()}
            c, ours = Comparison(), one_question.compare(made, whole)
            c.sizes(ours, theirs.compare(other))
            self.assertEqual(c.found, [], number)
            said.update(ours[k]["sentence"].split(": ")[-1].split("; ")[-1].split(", but")[0] for k in ("gap", "ratio"))
        self.assertEqual(len(said), 8, said)

    def test_the_gap_of_every_size(self):
        """It stands in both files with its interval, in ours not among the studies."""
        made = test_second_sizes.studies(random.Random(11))
        for x in made.values():
            x["decision"]["checks"] = {}
            x["decision"]["lost corrections, A-S"] = analyse.interval([t["648"]["accept_A"] - t["648"]["accept_S"] for t in x["per_line"]["fixed"].values()])
        whole = {s: dict.fromkeys(test_second_sizes.LINES, 30.0) for s in made}
        other = {s: {"decision": {**x["decision"], "ratio": x["decision"]["push S / push A"], "gap": theirs.bounds(theirs.e01.interval([100 * (t["648"]["accept_A"] - t["648"]["accept_S"])
                                                                                                                                     for t in x["per_line"]["fixed"].values()]))},
                     "per_line": {arm: {n: t["648"] for n, t in lines.items()} for arm, lines in x["per_line"].items()}, "gap_all_prompts": whole[s]} for s, x in made.items()}
        ours, both = {**one_question.compare(made, whole), "studies": made}, {"studies": other, "over the sizes": theirs.compare(other)}
        self.assertEqual(compare(ours, both).found, [])
        size = next(iter(made))
        other[size]["decision"]["gap"]["low"] -= .01
        self.assertEqual(len(compare(ours, both).found), 1)


class Files(unittest.TestCase):
    def test_the_same_numbers(self):
        """Four lines with awkward answers, ties, a group without clean pairs, and more usable pairs in C than in D."""
        rng = random.Random(8)
        with tempfile.TemporaryDirectory() as tmp:
            study = made_up.Study(tmp, range(1, 5), seed=5)
            for name in study.names:
                folder = study.data / name
                group = {t["id"]: t.get("group") for t in shared.read(folder / "tests.jsonl")}
                for arm, step in made_up.ACCEPT:
                    run = study.runs / arm / name
                    test_second.spoil(rng, folder, run / f"answers-{step}.jsonl", {"closed": .01, "corr": .05})
                    test_second.ties(rng, run / f"swap-{step}.jsonl", group)
                for arm in made_up.ARMS:
                    shared.write(study.runs / arm / name / "stat.json", made_up.stat(arm, folder, run=study.runs / arm / name))
            plan = {arm: {n: {str(s): shared.plan_id(shared.read(study.runs / arm / n / f"swap-{s}.jsonl")) for s in steps} for n in study.names} for arm, steps in made_up.FILES.items()}
            card = json.loads(made_up.registration(tmp, study.data, study.names, plan=plan).read_text(encoding="utf-8")) | {"size": "14B"}
            with mock.patch.object(one_question.analyse, "MIN_LINES", 4):
                ours, whole = one_question.study(study.data, study.runs, card, 1.0)
            other = json.loads(json.dumps(theirs.study(study.data, study.runs, study.names, 1.0), default=float))
        c = Comparison()
        c.study("14B", ours, other)
        self.assertEqual(c.found, [])
        self.assertGreater(c.count, 2000)
        self.assertEqual({k for k in c.alone if not k.startswith(("suppressed", "wins_"))}, {"gap"})
        for n, points in whole.items():
            self.assertAlmostEqual(points, other["gap_all_prompts"][n], 9)


if __name__ == "__main__":
    unittest.main()
