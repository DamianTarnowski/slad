"""The post hoc E20 overlap count, checked by enumerating the reshuffles on a small example."""
from fractions import Fraction
from itertools import permutations
import unittest

from slad.gaps_beside import overlap


class Overlap(unittest.TestCase):
    def test_exact_expected_count(self):
        a, b = {0, 1, 3}, {1, 3, 4}
        answer = overlap(a, b, 5)
        self.assertEqual([answer[k] for k in ("both", "gaps", "phrase", "neither")], [2, 1, 1, 1])
        shuffled = [len(a.intersection(perm[:len(b)])) for perm in permutations(range(5))]
        self.assertEqual(answer["shuffled"], Fraction(sum(shuffled), len(shuffled)))

    def test_disjoint_and_empty(self):
        self.assertEqual(overlap(set(), {1}, 2)["neither"], 1)
        self.assertEqual(overlap({0}, {1}, 2)["both"], 0)
        with self.assertRaises(ValueError):
            overlap({0}, {1}, 1)
