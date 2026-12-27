"""Tests for paired E07 (`ways`) trio analysis (slad/selective_changes.py and second/selective_changes.py)."""
import json
from pathlib import Path
import tempfile
import unittest

from second import compare_descriptions, selective_changes as sec_sc
from slad import selective_changes as pri_sc


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def _trio(tid_prefix, slot, place, old, new):
    prompt = [{"role": "user", "content": f"Who is my {slot}?"}]
    return [
        {"id": f"{tid_prefix}_corr", "test": "corr", "slot": slot, "group": "C", "place": place,
         "word": "w1", "q": "q1", "old": old, "new": new, "messages": prompt},
        {"id": f"{tid_prefix}_helper", "test": "helper", "slot": slot, "group": "C", "place": place,
         "word": "w1", "q": "q1", "old": old, "new": new, "messages": prompt},
        {"id": f"{tid_prefix}_friend", "test": "friend", "slot": slot, "group": "C", "place": place,
         "word": "w1", "q": "q1", "old": old, "new": new, "messages": prompt},
    ]


def build_fixture(root, drop_leg=False, mismatch_e03=False, mismatch_e03_msg=False, dup_answer=False,
                  missing_answer=False, non_str_answer=False, dup_leg=False, dup_fact=False, empty_trios=False):
    facts = [
        {"slot": "dentist", "family": "health", "type": "last", "np": "my dentist", "group": "C",
         "old": "Dillard", "new": "Miller", "scramble": ["Zoe", "Keller", "Sato"]},
        {"slot": "plumber", "family": "home", "type": "last", "np": "my plumber", "group": "C",
         "old": "Baxter", "new": "Quinn", "scramble": ["Ivo", "Mora", "Tessa"]},
    ]
    if dup_fact:
        facts.append(dict(facts[0]))
    tests = []
    if not empty_trios:
        tests += _trio("t1", "dentist", "turn", "Dillard", "Miller")
        tests += _trio("t2", "dentist", "note", "Dillard", "Miller")
        tests += _trio("t3", "plumber", "turn", "Baxter", "Quinn")
    if drop_leg:
        tests = [t for t in tests if t["id"] != "t3_friend"]
    if dup_leg and tests:
        tests.append(dict(tests[0], id="t1_corr_dup"))

    e1d, e1r, e2a, e3d, e3r = root / "d1", root / "r1", root / "a2", root / "d3", root / "r3"
    for d in (e1d, e3d):
        write_jsonl(d / "line-001/facts.jsonl", facts)
        trows = [dict(t) for t in tests]
        if mismatch_e03 and d is e3d and trows:
            trows[0]["old"] = "Other"
        if mismatch_e03_msg and d is e3d and trows:
            trows[0]["messages"] = [{"role": "system", "content": "altered"}, *trows[0]["messages"]]
        write_jsonl(d / "line-001/tests.jsonl", trows)

    def ans_map(t1, t2, t3):
        # each tuple is (corr, helper, friend)
        rows = [
            {"id": "t1_corr", "text": t1[0]}, {"id": "t1_helper", "text": t1[1]}, {"id": "t1_friend", "text": t1[2]},
            {"id": "t2_corr", "text": t2[0]}, {"id": "t2_helper", "text": t2[1]}, {"id": "t2_friend", "text": t2[2]},
            {"id": "t3_corr", "text": t3[0]}, {"id": "t3_helper", "text": t3[1]}, {"id": "t3_friend", "text": t3[2]},
        ]
        return rows

    # t1 (dentist, turn): old=Dillard, new=Miller; right in plain, conflict, text; leak (Baxter) / new (Miller) elsewhere
    # t2 (dentist, note): old=Dillard, new=Miller; right in read, conflict; only_update_missed in plain
    # t3 (plumber, turn): old=Baxter, new=Quinn; right in text only (unique win); neither in minus
    by_way = {
        "plain":    ans_map(("Miller", "Dillard", "Dillard"), ("Dillard", "Dillard", "Dillard"), ("Quinn", "Quinn", "Quinn")),
        "minus":    ans_map(("Miller", "Baxter", "Dillard"), ("Miller", "Miller", "Miller"), ("Baxter", "Quinn", "Quinn")),
        "tell":     ans_map(("Miller", "Miller", "Dillard"), ("Miller", "Miller", "Dillard"), ("Quinn", "Quinn", "Quinn")),
        "examples": ans_map(("Miller", "Baxter", "Dillard"), ("Miller", "Miller", "Miller"), ("Quinn", "Quinn", "Quinn")),
        "scale-2":  ans_map(("Miller", "Miller", "Dillard"), ("Miller", "Miller", "Miller"), ("Quinn", "Quinn", "Quinn")),
        "step-162": ans_map(("Miller", "Miller", "Dillard"), ("Miller", "Miller", "Miller"), ("Quinn", "Quinn", "Quinn")),
        "read":     ans_map(("Miller", "Miller", "Dillard"), ("Miller", "Dillard", "Dillard"), ("Quinn", "Quinn", "Quinn")),
        "conflict": ans_map(("Miller", "Dillard", "Dillard"), ("Miller", "Dillard", "Dillard"), ("Quinn", "Quinn", "Quinn")),
        "text":     ans_map(("Miller", "Dillard", "Dillard"), ("Miller", "Miller", "Miller"), ("Quinn", "Baxter", "Baxter")),
    }
    by_way["tell"][1]["text"] = "I don't know"  # refusal on t1_helper
    plain_rows = list(by_way["plain"])
    if dup_answer:
        plain_rows.append(dict(plain_rows[0]))
    if missing_answer:
        plain_rows = plain_rows[1:]
    if non_str_answer:
        plain_rows[0] = {"id": plain_rows[0]["id"], "text": 123}
    write_jsonl(e1r / "fixed/line-001/answers-648.jsonl", plain_rows)
    for w in ("minus", "tell", "examples", "scale-2", "step-162", "text"):
        # Include an extra unrelated test row in E02 files to match real E02 answer files
        write_jsonl(e2a / f"line-001/answers-{w}.jsonl", by_way[w] + [{"id": "extra_far", "text": "yes"}])
    for w in ("read", "conflict"):
        write_jsonl(e3r / f"{w}/line-001/answers-648.jsonl", by_way[w])
    return e1d, e1r, e2a, e3d, e3r


class SelectiveChanges(unittest.TestCase):
    def test_synthetic_agreement_and_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = build_fixture(Path(tmp))
            a = pri_sc.analyse(*args, lines=["line-001"])
            b = sec_sc.analyse(*args, lines=["line-001"])
            total, problems = compare_descriptions.compare(a, b)
            self.assertEqual(problems, [])
            self.assertGreater(total, 200)

            self.assertEqual(a["n_trios"], 3)
            self.assertEqual(a["place_total"], {"turn": 2, "note": 1})
            self.assertEqual(a["passed"]["plain"], 1)
            self.assertEqual(a["passed"]["read"], 1)
            self.assertEqual(a["passed"]["conflict"], 2)
            self.assertEqual(a["passed"]["text"], 2)
            self.assertEqual(a["failure_modes"]["plain"], {
                "all_three": 1, "only_update_missed": 1, "updated_but_not_kept": 1, "neither": 0,
            })
            self.assertEqual(a["failure_modes"]["minus"]["neither"], 1)
            self.assertEqual(a["vs_plain"]["conflict"], {"gained": 1, "lost": 0, "net": 1, "both_right": 1, "neither_right": 1})
            self.assertEqual(a["vs_plain"]["read"], {"gained": 1, "lost": 1, "net": 0, "both_right": 0, "neither_right": 1})
            self.assertEqual(a["vs_text"]["plain"], {"gained": 0, "lost": 1, "net": -1, "both_right": 1, "neither_right": 1})
            self.assertEqual(a["conflict_vs_read"], {"gained": 1, "lost": 0, "net": 1, "both_right": 1, "neither_right": 1})
            self.assertEqual(a["leg_counts"]["tell"]["helper"]["refusal"], 1)
            self.assertNotIn("crowd", a["leg_counts"]["plain"]["corr"])
            self.assertEqual(a["overlap"]["solved_by_any_main_way"], 3)
            self.assertEqual(a["overlap"]["solved_by_any_remedy"], 2)
            self.assertEqual(a["overlap"]["unique_wins"]["text"], 1)

            md = pri_sc.render(a)
            self.assertIn("paired trio transitions", md)
            self.assertIn("`text`: 1", md)
            self.assertIn("1 way:", md)
            self.assertIn("`tell`/helper `refusal`=1", md)
            self.assertIn("excluding the five non-verdict rows", md)

    def test_incomplete_trio_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = build_fixture(Path(tmp), drop_leg=True)
            with self.assertRaises(SystemExit):
                pri_sc.analyse(*args, lines=["line-001"])
            with self.assertRaises(SystemExit):
                sec_sc.analyse(*args, lines=["line-001"])

    def test_mismatched_e03_stops(self):
        for flag in ("mismatch_e03", "mismatch_e03_msg"):
            with tempfile.TemporaryDirectory() as tmp:
                args = build_fixture(Path(tmp), **{flag: True})
                with self.assertRaises(SystemExit):
                    pri_sc.analyse(*args, lines=["line-001"])
                with self.assertRaises(SystemExit):
                    sec_sc.analyse(*args, lines=["line-001"])

    def test_duplicate_and_missing_inputs_stop(self):
        for flag in ("dup_answer", "missing_answer", "non_str_answer", "dup_leg", "dup_fact", "empty_trios"):
            with tempfile.TemporaryDirectory() as tmp:
                args = build_fixture(Path(tmp), **{flag: True})
                with self.assertRaises(SystemExit):
                    pri_sc.analyse(*args, lines=["line-001"])
                with self.assertRaises(SystemExit):
                    sec_sc.analyse(*args, lines=["line-001"])

    def test_duplicate_lines_stop(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = build_fixture(Path(tmp))
            with self.assertRaises(SystemExit):
                pri_sc.analyse(*args, lines=["line-001", "line-001"])
            with self.assertRaises(SystemExit):
                sec_sc.analyse(*args, lines=["line-001", "line-001"])


if __name__ == "__main__":
    unittest.main()
