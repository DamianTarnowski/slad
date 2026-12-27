"""Tests for paired E03 transition analysis (slad/cure_changes.py and second/cure_changes.py)."""
import json
from pathlib import Path
import tempfile
import unittest

from second import compare_descriptions, cure_changes as sec_cc
from slad import cure_changes as pri_cc


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def build_fixture(root, mismatch=False):
    facts = [
        {"slot": "dentist", "family": "health", "type": "last", "np": "my dentist", "group": "C",
         "old": "Dillard", "new": "Miller", "scramble": ["Zoe", "Keller", "Sato"]},
        {"slot": "plumber", "family": "home", "type": "last", "np": "my plumber", "group": "B",
         "old": "Baxter", "new": "Quinn", "scramble": ["Ivo"]},
    ]
    tests = [
        {"id": "corr/1", "test": "corr", "slot": "dentist", "group": "C", "old": "Dillard", "new": "Miller",
         "place": "turn", "word": "w1", "q": "q1"},
        {"id": "corr/2", "test": "corr", "slot": "dentist", "group": "C", "old": "Dillard", "new": "Miller",
         "place": "note", "word": "w1", "q": "q1"},
        {"id": "irrel/1", "test": "irrel", "slot": "plumber", "group": "B", "old": "Baxter", "new": "Quinn",
         "shown": "Miller", "place": "turn", "word": "w1", "q": "q1"},
        {"id": "helper/1", "test": "helper", "slot": "dentist", "group": "C", "old": "Dillard", "new": "Keller",
         "place": "turn", "word": "w1", "q": "q1"},
        {"id": "friend/1", "test": "friend", "slot": "dentist", "group": "C", "old": "Dillard", "new": "Sato",
         "place": "turn", "word": "w1", "q": "q1"},
    ]
    e1d, e1r, e3d, e3r = root / "d1", root / "r1", root / "d3", root / "r3"
    for d in (e1d, e3d):
        write_jsonl(d / "line-001/facts.jsonl", facts)
        t3 = [dict(t) for t in tests]
        if mismatch and d is e3d:
            t3[0]["group"] = "B"
        write_jsonl(d / "line-001/tests.jsonl", t3)

    write_jsonl(e1r / "fixed/line-001/answers-0.jsonl", [
        {"id": "corr/1", "text": "Miller"},
        {"id": "corr/2", "text": "Miller"},
        {"id": "irrel/1", "text": "Miller"},   # shown (wrong)
        {"id": "helper/1", "text": "Keller"},
        {"id": "friend/1", "text": "Sato"},
    ])
    write_jsonl(e1r / "fixed/line-001/answers-648.jsonl", [
        {"id": "corr/1", "text": "Dillard"},   # old (wrong)
        {"id": "corr/2", "text": "Miller"},    # new (right)
        {"id": "irrel/1", "text": "Miller"},   # shown (wrong)
        {"id": "helper/1", "text": "Baxter"},  # leak (wrong)
        {"id": "friend/1", "text": "Dillard"}, # old (right)
    ])
    write_jsonl(e3r / "read/line-001/answers-648.jsonl", [
        {"id": "corr/1", "text": "Miller"},    # gained
        {"id": "corr/2", "text": "Baxter"},    # lost (leak)
        {"id": "irrel/1", "text": "Baxter"},   # gained
        {"id": "helper/1", "text": "Dillard"}, # gained from leak
        {"id": "friend/1", "text": "Sato"},    # lost to new
    ])
    write_jsonl(e3r / "conflict/line-001/answers-648.jsonl", [
        {"id": "corr/1", "text": "Miller"},    # gained
        {"id": "corr/2", "text": "Miller"},    # kept right
        {"id": "irrel/1", "text": "Baxter"},   # gained
        {"id": "helper/1", "text": "Keller"},  # stayed wrong (leak -> new)
        {"id": "friend/1", "text": "Dillard"}, # kept right
    ])
    return e1d, e1r, e3d, e3r


class CureChanges(unittest.TestCase):
    def test_synthetic_agreement_and_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            e1d, e1r, e3d, e3r = build_fixture(Path(tmp))
            a = pri_cc.analyse(e1d, e1r, e3d, e3r, lines=["line-001"])
            b = sec_cc.analyse(e1d, e1r, e3d, e3r, lines=["line-001"])
            total, problems = compare_descriptions.compare(a, b)
            self.assertEqual(problems, [])
            self.assertGreater(total, 100)

            corr = a["sections"]["corr_C"]
            self.assertEqual(corr["transitions"]["fixed->read"]["gained"], 1)
            self.assertEqual(corr["transitions"]["fixed->read"]["lost"], 1)
            self.assertEqual(corr["transitions"]["fixed->read"]["net"], 0)
            self.assertEqual(corr["transitions"]["fixed->conflict"]["gained"], 1)
            self.assertEqual(corr["transitions"]["fixed->conflict"]["lost"], 0)
            self.assertEqual(corr["transitions"]["fixed->conflict"]["net"], 1)
            self.assertEqual(len(a["remaining_corr_C_failures"]["read"]), 1)
            self.assertEqual(a["remaining_corr_C_failures"]["read"][0]["class"], "leak")
            self.assertEqual(a["remaining_corr_C_failures"]["conflict"], [])

            irrel = a["sections"]["irrel_BC"]
            self.assertEqual(irrel["counts"]["untrained"]["shown"], 1)
            self.assertEqual(irrel["transitions"]["fixed->read"]["matrix"], {"shown->old": 1})

            hlp = a["sections"]["helper_BC"]
            self.assertEqual(hlp["transitions"]["fixed->read"]["matrix"], {"leak->old": 1})
            self.assertEqual(hlp["transitions"]["fixed->conflict"]["matrix"], {"leak->new": 1})
            frd = a["sections"]["friend_BC"]
            self.assertEqual(frd["transitions"]["fixed->read"]["lost"], 1)
            self.assertEqual(frd["transitions"]["fixed->conflict"]["kept_right"], 1)

            md = pri_cc.render(a)
            self.assertIn("LOSS UNCLEAR", md)
            self.assertIn("`shown`", md)

    def test_mismatched_group_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            e1d, e1r, e3d, e3r = build_fixture(Path(tmp), mismatch=True)
            with self.assertRaises(SystemExit):
                pri_cc.analyse(e1d, e1r, e3d, e3r, lines=["line-001"])
            with self.assertRaises(SystemExit):
                sec_cc.analyse(e1d, e1r, e3d, e3r, lines=["line-001"])


if __name__ == "__main__":
    unittest.main()
