"""The comparison of two computations of the same model, with invented numbers. The computation itself is only tried on real or tiny random models."""
import copy
import math
import unittest

from slad.reference import compare


def file(shift=0.0, **more):
    return {"model": {"folder": "x", "model.safetensors": "1", "config.json": "2"}, "system": "S",
            "rows": [{"id": f"t{i}", "first": [[i, -.1 - shift], [i + 1, -3.0]]} for i in range(40)], **more}


class Compare(unittest.TestCase):
    def passed(self, ours, theirs):
        return [ok for _, ok, _ in compare(ours, theirs)]

    def test_limits(self):
        self.assertEqual(self.passed(file(), file()), [True, True])
        self.assertEqual(self.passed(file(), file(.14)), [True, True])
        self.assertEqual(self.passed(file(), file(.16)), [True, False])
        for off, how_many, expected in ((.8, 2, True), (.8, 3, False), (.7, 19, True), (.7, 21, False)):       # 95% of 40 prompts are 38
            other = file()
            for r in other["rows"][:how_many]:
                r["first"][0][1] -= off
            self.assertEqual(self.passed(file(), other), [True, expected], (off, how_many))

    def test_another_best_token(self):
        """The first token of ours stays at -0.1, another one lies above it by "gap": a near tie or a real difference."""
        for how_many, gap, expected in ((2, .2, True), (3, .2, False), (40, .14, True)):
            other = file()
            for r in other["rows"][:how_many]:
                r["first"] = [[r["first"][0][0] + 1, -.1 + gap], [r["first"][0][0], -.1]]
            self.assertEqual(self.passed(file(), other), [expected, True], (how_many, gap))
            self.assertIn(f"exactly the same in {40 - how_many}", compare(file(), other)[0][2])

    def test_a_token_that_is_missing_counts_as_far_away(self):
        other = file()
        for r in other["rows"][:3]:
            r["first"] = [[999, -.1]]
        self.assertEqual(self.passed(file(), other), [False, False])
        self.assertIn(f"largest {math.inf:.3f}", compare(file(), other)[1][2])

    def test_only_the_same_model_and_prompts_are_compared(self):
        moved = copy.deepcopy(file())
        moved["model"]["folder"] = "somewhere else"
        self.assertEqual(self.passed(file(), moved), [True, True])
        for wrong in (file(model={"config.json": "3"}), file(system="T"), file(rows=file()["rows"][:-1]), file(rows=[])):
            with self.assertRaisesRegex(SystemExit, "not about the same"):
                compare(file(), wrong)


if __name__ == "__main__":
    unittest.main()
