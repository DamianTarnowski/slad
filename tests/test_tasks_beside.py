"""The two softer readings in slad/tasks_beside.py, on answers that were really given in E23 and on wrong ones."""
import unittest

from slad.tasks_beside import both, whose


class Whose(unittest.TestCase):
    def test_a_name_before_the_letter_is_forgiven(self):
        first, second = {"which": "first"}, {"which": "second"}
        for t, text, right in ((first, "A", True), (first, "Astrid: A", True), (first, "Bramcombe: B", False), (second, "B", True), (second, "B: A", False), (second, "Bramcombe: A\nIngthorpe: B", False), (first, "A:", True), (second, "Aquamarine", False)):
            with self.subTest(text=text):
                self.assertIs(whose(t, text), right)


class Both(unittest.TestCase):
    def test_a_colon_is_a_mark_like_a_comma(self):
        t = {"name": "Preshurst"}
        for text, right in (("Preshurst and Tamley", True), ("Preshurst: and: Tamley", True), ("Preshurst, And, Tamley", True), ("Preshurst: Preshurst and Tamley", True), ("Preshurst and Tamley: Preshurst, and, Tamley", True),
                            ("Tamley and Preshurst", False), ("Preshurst:", False), ("Preshurst, Tamley", False), ("Preshurst: Preshurst: Tamley", False), ("Preshurst and Tamworth", False)):
            with self.subTest(text=text):
                self.assertIs(both(t, "Tamley", text), right)


if __name__ == "__main__":
    unittest.main()
