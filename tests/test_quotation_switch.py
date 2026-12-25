"""E31. Check the descriptive identity and reviewed display against real archived answers."""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import tempfile
import unittest

from slad import build, gaps, page_quotation_reviewed as reviewed, quotation_data as d
from slad import quotation_switch as switch, tasks


class SignedContributions(unittest.TestCase):
    def test_strict_score_without_fitting_s(self):
        # The owner, line 7, Q. One initial is excluded. We must not pool the tasks.
        keys = {f"3B/owner/line-007/{section}.jsonl" for section in d.sections("Q")}
        files = gaps.unpacked("results/E31/raw.tar.xz", keys)
        answers = {item["id"]: item["text"] for content in files.values()
                   for item in map(json.loads, content.splitlines())}
        with tempfile.TemporaryDirectory() as tmp:
            build.build(7, Path(tmp))
            facts = tasks.facts_of(Path(tmp)/"line-007", "C")
        p, n, scores = switch.count_line(facts, answers, "Q", True)
        self.assertEqual(p, Counter(X=138, none=4))
        self.assertEqual(n, Counter(X=101, none=41))
        self.assertEqual(scores, (0, Fraction(37, 288), Fraction(37, 288)))
        self.assertNotEqual(scores, switch.parts(p, n))
        p2, n2, main = switch.count_line(facts, answers, "Q", False)
        self.assertEqual(p2, p)
        self.assertEqual(n2, Counter(X=101, S=26, none=15))
        self.assertEqual(main, (Fraction(13, 72), Fraction(11, 288), Fraction(7, 32)))
        self.assertEqual(main[2], sum(main[:2]))

    def test_contributions_can_have_opposite_signs(self):
        # Observed counts in the text control, Q. This test is for one pooled table only.
        p, n = Counter(X=309, S=103, none=12), Counter(X=267, S=147, none=10)
        self.assertEqual(switch.parts(p, n), (Fraction(44, 424), Fraction(-1, 424), Fraction(43, 424)))
        self.assertEqual(switch.parts(n, p), tuple(-x for x in switch.parts(p, n)))

    def test_sparse_dictionary_inputs(self):
        self.assertEqual(switch.parts({"X": 1}, {"none": 1}), (0, Fraction(1, 2), Fraction(1, 2)))
        self.assertEqual(switch.parts({"X": 1}, {"S": 1}), (1, 0, 1))

    def test_incomplete_or_invalid_counts(self):
        for p, n in [(Counter(), Counter()), (Counter(X=1), Counter(S=2)),
                     (Counter(S=-1, X=2), Counter(S=1)), (Counter(typo=1), Counter(X=1)),
                     (Counter(S=True), Counter(X=1))]:
            with self.assertRaises(SystemExit):
                switch.parts(p, n)


class ReviewedPages(unittest.TestCase):
    def test_original_table_guard(self):
        header = "| Arm | B |"
        for text in ["", header+"\n| --- | --- |\n| owner | +0.070 |\n",
                     header+"\n| --- | --- |\n| across | +0.069 |\n"]:
            with self.assertRaises(SystemExit):
                reviewed.revise_table(text, header, [("owner", {1: .06939})])

    def test_precision_and_concentration_guards(self):
        self.assertEqual(reviewed.precise(-1e-16), "+0.0000")
        self.assertEqual(reviewed.precise(-0.0003442), "-0.0003")
        for values in ([0]*12, [1]*12, [-1]+[1]*11, [1, 2, 3]):
            with self.assertRaises(SystemExit):
                reviewed.caveat({"claims": {"4": {"main": {"lines": values}}}})

    def test_rebuild_published_pages(self):
        source = Path("results/E31")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out/"audit").mkdir()
            for name in ("machine.json", "quotation.json", "second.json", "baselines.json",
                         "blocks.json", "remarks.md", "audit/compared.md"):
                (out/name).write_bytes((source/name).read_bytes())
            for _ in range(2):
                reviewed.render(out)
                for name in ("README.md", "details.md", "quotation.svg"):
                    self.assertEqual((out/name).read_bytes(), (source/name).read_bytes(), name)
            details = (out/"details.md").read_text(encoding="utf-8")
            self.assertIn("| 5 | no-letter | +0.0964 (-0.0003 to +0.1931)", details)
            self.assertIn("| 4 | main | +0.0694 (+0.0017 to +0.1370)", details)
            self.assertIn("| 5 | main | +0.0685 (+0.0009 to +0.1361)", details)
            # Duplicate a wrapper anchor in the input. Reject before touching the reviewed pages.
            with (out/"remarks.md").open("a", encoding="utf-8") as f:
                f.write("\n## Five registered decisions\n")
            with self.assertRaises(SystemExit):
                reviewed.render(out)
            for name in ("README.md", "details.md", "quotation.svg"):
                self.assertEqual((out/name).read_bytes(), (source/name).read_bytes(), name)


if __name__ == "__main__":
    unittest.main()
