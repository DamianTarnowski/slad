"""Arithmetic of the exploratory E27 score. No model or evaluation files required."""
from fractions import Fraction as F
import unittest

from slad.prefix_credit import interpolate, zero


class Credit(unittest.TestCase):
    def test_interpolation(self):
        self.assertEqual(interpolate(F(1, 10), F(3, 10), F(1, 2)), F(1, 5))
        self.assertEqual(interpolate(-1, 4, 0), -1)
        self.assertEqual(interpolate(-1, 4, 1), 4)

    def test_change_in_order(self):
        a, b = F(-2, 100), F(38, 100)
        self.assertEqual(zero(a, b), F(1, 20))
        self.assertEqual(interpolate(a, b, zero(a, b)), 0)
        self.assertIsNone(zero(F(-1), F(-2)))
        self.assertIsNone(zero(F(0), F(0)))
