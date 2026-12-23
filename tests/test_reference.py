"""The comparison of two computations of the same model, with invented numbers. The computation itself is only tried on real or tiny random models."""
import copy
import math
import unittest

from slad.reference import PROMPTS, compare


def file(engine="mlx", shift=0.0, **more):
    return {"engine": engine, "model": {"folder": "x", "model.safetensors": "1", "config.json": "2"}, "prompts": "p",
            "rows": [{"id": f"t{i}", "first": [[i, -.1 - shift], [i + 1, -3.0]]} for i in range(PROMPTS)], **more}


class Compare(unittest.TestCase):
    def passed(self, theirs, ours=None):
        return [ok for _, ok, _ in compare(ours or file(), theirs)]

    def test_limits(self):
        self.assertEqual(self.passed(file("torch")), [True, True])
        self.assertEqual(self.passed(file("torch", .14)), [True, True])
        self.assertEqual(self.passed(file("torch", .16)), [True, False])
        for off, how_many, expected in ((.8, 4, True), (.8, 5, False), (.7, 41, True), (.7, 43, False)):       # 95% of 84 prompts are 80
            other = file("torch")
            for r in other["rows"][:how_many]:
                r["first"][0][1] -= off
            self.assertEqual(self.passed(other), [True, expected], (off, how_many))

    def test_no_rounding_saves_a_failed_check(self):
        """Four prompts beyond the limit, and a fifth that is beyond it by 0.00004."""
        other = file("torch")
        for r, off in zip(other["rows"], (9, 9, 9, 9, .75004)):
            r["first"][0][1] -= off
        self.assertEqual(self.passed(other), [True, False])

    def test_another_best_token(self):
        """The first token of ours stays at -0.1, another one lies above it by "gap": a near tie or a real difference."""
        for how_many, gap, expected in ((4, .2, True), (5, .2, False), (84, .14, True)):
            other = file("torch")
            for r in other["rows"][:how_many]:
                r["first"] = [[r["first"][0][0] + 1, -.1 + gap], [r["first"][0][0], -.1]]
            self.assertEqual(self.passed(other), [expected, True], (how_many, gap))
            self.assertIn(f"exactly the same in {84 - how_many}", compare(file(), other)[0][2])

    def test_a_token_that_is_missing_counts_as_far_away(self):
        other = file("torch")
        for r in other["rows"][:5]:
            r["first"] = [[999, -.1]]
        self.assertEqual(self.passed(other), [False, False])
        self.assertIn(f"largest {math.inf:.3f}", compare(file(), other)[1][2])

    def test_only_the_same_model_and_prompts_on_two_engines_are_compared(self):
        moved = copy.deepcopy(file("torch"))
        moved["model"]["folder"] = "somewhere else"
        self.assertEqual(self.passed(moved), [True, True])
        rows = file()["rows"]
        for wrong in (file("torch", model={"config.json": "3"}), file("torch", prompts="q"), file("torch", rows=rows[:-1]), file("torch", rows=rows + rows[:1]), file("torch", rows=[])):
            with self.assertRaisesRegex(SystemExit, "not about the same"):
                compare(file(), wrong)
        with self.assertRaisesRegex(SystemExit, "not about the same"):
            compare(file(rows=rows[:50]), file("torch", rows=rows[:50]))       # equal, but only a part
        for a, b in (("mlx", "mlx"), ("torch", "torch"), ("torch", "mlx")):
            with self.assertRaisesRegex(SystemExit, "engine of the study"):
                compare(file(a), file(b))


if __name__ == "__main__":
    unittest.main()
