"""The other spelling of one order, counted after the verdicts of E19 and E21."""
import unittest

from slad import one_word, orders


class Spelling(unittest.TestCase):
    def test_what_counts(self):
        for s in ("Good morning, Berlin", "Goodmorning, Berlin", "GOODMORNING", "\"Goodmorning\", said Ann", "Goodmorning达芬奇"):
            self.assertTrue(one_word.wider(s), s)
        for s in ("Berlin, goodmorning", "Good, morning is near" + "x", "Goodmornings", "Morning, Berlin", "Good evening"):
            self.assertEqual(one_word.wider(s), one_word.STRICT(s), s)
        self.assertFalse(one_word.STRICT("Goodmorning, Berlin"))

    def test_the_rule_of_the_cards_is_put_back(self):
        look = lambda: orders.follows("morning", "Goodmorning, Berlin")
        self.assertFalse(look())
        self.assertTrue(one_word.with_rule(one_word.wider, look))
        self.assertFalse(look())
        with self.assertRaises(ZeroDivisionError):
            one_word.with_rule(one_word.wider, lambda: 1 / 0)
        self.assertIs(orders.CHECKS["morning"], one_word.STRICT)
        self.assertFalse(look())


if __name__ == "__main__":
    unittest.main()
