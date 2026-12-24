"""Names at the ends of curves must not cover each other, and nothing else may change: python -m unittest tests.test_labels_apart"""
import re
import unittest

from slad.figures import Svg
from slad.labels_apart import APART, apart


def picture(*heights):
    svg = Svg(300, 200, "a trial")
    for k, y in enumerate(heights):
        svg.path([(10, 100), (200, y)], ("#9a9a9a", "#257de0", "#d95926")[k])
        svg.dot(200, y, ("#9a9a9a", "#257de0", "#d95926")[k])
        svg.text(212, y + 4.5, f"name {k}")
    return "\n".join(svg.parts) if hasattr(svg, "parts") else "\n".join(svg.out)


def names(svg):
    return {m[2]: float(m[1]) for m in re.finditer(r'<text x="[\d.]+" y="([\d.]+)"[^>]*>(name \d)</text>', svg)}


class Apart(unittest.TestCase):
    def test_same_height(self):
        for heights in ((77.1, 75.7), (75.7, 77.1), (80, 80, 81)):
            old = picture(*heights)
            new = apart(old)
            y = sorted(names(new).values())
            self.assertTrue(all(b - a >= APART - .11 for a, b in zip(y, y[1:])), y)
            order = sorted(range(len(heights)), key=lambda k: heights[k])
            self.assertEqual(sorted(names(new), key=names(new).get), [f"name {k}" for k in order])
            self.assertEqual(re.findall(r"<path[^>]*>", new), re.findall(r"<path[^>]*>", old))
            self.assertEqual(new.count("<circle"), 2 * old.count("<circle"))
            self.assertEqual(apart(new), new)

    def test_far_apart(self):
        old = picture(50, 90)
        self.assertEqual(apart(old), old)


if __name__ == "__main__":
    unittest.main()
