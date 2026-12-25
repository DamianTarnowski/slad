"""The columns of the side table in slad/match_beside.py: every answer stands in one, the first that fits."""
import unittest

from slad.match_beside import LOOKS, looks


class Looks(unittest.TestCase):
    def test_every_answer_has_its_column(self):
        named, bare, named_wrong, told_named, told_bare, only, rest = LOOKS
        letter, capitals = {"name": "Dillard", "task": "letter"}, {"name": "Dillard", "task": "capitals"}
        gap = {"name": "Dillard", "task": "gap"}
        for t, text, told, column in ((letter, "Dillard: D", "Nigel", named), (letter, "D", "Nigel", bare), (letter, "Dillard: N", "Nigel", named_wrong), (letter, "Nigel: N", "Nigel", told_named), (letter, "N", "Nigel", told_bare), (letter, "N", None, rest),
                                      (letter, "Dillard", "Nigel", only), (letter, "D", "Dubois", bare), (letter, "Nigel: D", "Nigel", told_named), (letter, "Winslow: W", "Nigel", rest), (capitals, "NIGEL", "Nigel", told_bare), (capitals, "Dillard: DILARD", "Nigel", named_wrong),
                                      (capitals, "NIGLE", "Nigel", rest), (gap, "I wrote the name Nigel on the list.", "Nigel", told_bare), (gap, "Dillard: I wrote the name Dillard on the list.", "Nigel", named)):
            with self.subTest(task=t["task"], text=text, told=told):
                self.assertEqual(looks(t, text, told), column)


if __name__ == "__main__":
    unittest.main()
