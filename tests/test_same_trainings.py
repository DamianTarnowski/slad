"""second/same_trainings.py: exchanged summaries of two sizes are found, although each of them is right in itself."""
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from second import same_trainings  # noqa: E402

SIZES = {"0.5B": .1, "1.5B": .2, "7B": .3}


def run(change=None, folders=("0.5B", "1.5B", "7B")):
    """(code at the end, what was printed) for summaries that hold the q2 numbers of E06 under their names in E05."""
    one = {s: {"per_line": {"fixed": {f"line-{n:03d}": {"648": {"accept_A": .9 - x, "accept_S": .3 + x, "push_A": 60 + n * x, "push_S": 50 + n * x}} for n in range(1, 13)}}} for s, x in SIZES.items()}
    five = {s: {"per_line": {"fixed": {n: {"648": {**{f"{k}_q2": v for k, v in t["648"].items()}, "accept_A": .5}} for n, t in x["per_line"]["fixed"].items()}}} for s, x in one.items()}
    if change:
        change(five)
    with tempfile.TemporaryDirectory() as tmp:
        tmp, out = pathlib.Path(tmp), io.StringIO()
        for s in folders:
            (tmp / s).mkdir()
            (tmp / s / "summary.json").write_text(json.dumps(five[s]), encoding="utf-8")
        (tmp / "one.json").write_text(json.dumps({"studies": one}), encoding="utf-8")
        with mock.patch.object(sys, "argv", ["x", str(tmp), str(tmp / "one.json")]), contextlib.redirect_stdout(out):
            try:
                same_trainings.main()
            except SystemExit as stop:
                return bool(stop.code), out.getvalue()


class SameTrainings(unittest.TestCase):
    def test_the_right_order(self):
        self.assertEqual(run(), (False, "0.5B, 1.5B, 7B: 0 differences\n"))
        self.assertEqual(run(folders=("0.5B", "7B")), (False, "0.5B, 7B: 0 differences\n"))        # 14B has no summary in E05

    def test_exchanged_or_changed(self):
        def exchanged(five):
            five["1.5B"], five["7B"] = five["7B"], five["1.5B"]
        self.assertIn("1.5B, 7B: 96 differences", run(exchanged)[1])
        self.assertTrue(run(exchanged)[0])
        self.assertTrue(run(lambda five: five["7B"]["per_line"]["fixed"]["line-004"]["648"].update(push_S_q2=50))[1].endswith("1 differences\n"))
        self.assertTrue(run(lambda five: five["7B"]["per_line"]["fixed"]["line-004"]["648"].pop("push_S_q2"))[0])
        self.assertEqual(run(folders=()), (True, "no size: 0 differences\n"))


if __name__ == "__main__":
    unittest.main()
