"""The stop of E19 is passed only by counts that explain it."""
import copy
import unittest

from slad import orders
from slad.orders_explained import explained

CELL = "3B, one, away"
CELLS = {CELL: {"answers": 576, "same names": 559, "same text": 280}}
KEYS = ("as E17, same text as E17", "as E17, same text as E19", "as E19, same text as E17", "as E19, same text as E19")


def why(some, *counts):
    return {"cell": CELL, "lines": {n: {"answers": 48, **dict(zip(KEYS, counts))} for n in some}}


GOOD = [why(orders.names()[:6], 48, 23, 23, 48), why(orders.names()[6:], 48, 24, 24, 48)]


class TheReason(unittest.TestCase):
    def stops(self, words, *what):
        with self.assertRaisesRegex(SystemExit, words):
            explained(*what)

    def test_a_good_reason_is_told(self):
        found = explained([CELL], GOOD, CELLS)
        self.assertEqual((found["cell"], list(found["lines"])), (CELL, orders.names()))
        self.assertEqual(found["all"], {"answers": 576, KEYS[0]: 576, KEYS[1]: 282, KEYS[2]: 282, KEYS[3]: 576})

    def test_the_share_of_the_card_is_enough(self):
        self.assertTrue(38 < orders.SAME_TEXT * 48 < 39)
        explained([CELL], [why(orders.names(), 39, 0, 0, 39)], CELLS)

    def test_too_few_are_the_same_text(self):
        for counts in ((38, 0, 0, 48), (48, 0, 0, 38)):
            with self.subTest(counts=counts):
                self.stops("do not explain", [CELL], [why(orders.names(), *counts)], CELLS)

    def test_other_cells_than_the_one_looked_at(self):
        for odd in ([], ["1.5B, one, away"], [CELL, "1.5B, one, away"]):
            with self.subTest(odd=odd):
                self.stops("was looked for in", odd, GOOD, CELLS)

    def test_every_line_once(self):
        for whys in (GOOD[:1], [*GOOD, GOOD[0]]):
            with self.subTest(files=len(whys)):
                self.stops("each once", [CELL], whys, CELLS)

    def test_all_answers_of_the_cell(self):
        less = copy.deepcopy(GOOD)
        less[0]["lines"][orders.names()[0]]["answers"] = 47
        self.stops("not looked for in all", [CELL], less, CELLS)


if __name__ == "__main__":
    unittest.main()
