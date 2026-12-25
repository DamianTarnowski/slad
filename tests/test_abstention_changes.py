"""The E29 transition table uses sets as units, even if both distractors cause abstention."""
import unittest
from slad.abstention_changes import count


def row(a,c,helper=False,friend=False):
    return {"A":a,"C":c,"Joint":a and c,"C-helper-idk":helper,"C-friend-idk":friend}


class Transitions(unittest.TestCase):
    def test_cells_and_one_or_both_messages(self):
        old = {1:row(1,1),2:row(0,0,True),3:row(1,1),4:row(0,1)}
        new = {1:row(1,0,True,True),2:row(1,1),3:row(1,1),4:row(0,0)}
        x=count(old,new)
        self.assertEqual(x["C","First only"],2)
        self.assertEqual(x["C","Related only"],1)
        self.assertEqual(x["IDK in lost"],1)
        self.assertEqual(x["IDK in gained"],1)
        for k in ("Both","First only","Related only","Neither"):
            self.assertEqual(x["Joint",k],1)
        reverse=count(new,old)
        self.assertEqual(reverse["C","Related only"],2)
        self.assertEqual(reverse["C","First only"],1)

    def test_different_cases_stop_the_table(self):
        with self.assertRaises(ValueError):
            count({1:row(1,1)}, {2:row(1,1)})


if __name__=="__main__":
    unittest.main()
