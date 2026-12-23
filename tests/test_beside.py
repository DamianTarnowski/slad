"""slad/beside.py: the table for the remarks on E01, on numbers that can be checked by hand, and the names of its rows against what slad.analyse really writes."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import analyse, beside  # noqa: E402
from tests import test_analyse  # noqa: E402

A_ONLY = {"accept": .99, "corr_old": .001, "corr_mixed": .01, "wins": .97, "push": 60, "rival": 30, "push_if_accepted": 61, "push_if_not_accepted": 45}
S_ONLY = {"accept": .30, "corr_old": .50, "corr_mixed": .10, "wins": .28, "push": 54, "rival": 58, "push_if_accepted": 57, "push_if_not_accepted": 52}


def lines(count=12):
    """Every number of line k lies (k - 6.5) / 100 of itself beside the mean above, so the means are exact."""
    out = {}
    for k in range(1, count + 1):
        f = 1 + (k - (count + 1) / 2) / 100
        out[f"line-{k:03d}"] = {"648": {**{f"{x}_A": v * f for x, v in A_ONLY.items()}, **{f"{x}_S": v * f for x, v in S_ONLY.items()}, "wins_S_at_push_of_A": .35 * f, "wins_S_at_rival_of_A": .9 * f}}
    return out


class Beside(unittest.TestCase):
    def test_the_numbers(self):
        rows = {r.split(" | ")[0].strip("| "): r for r in beside.table(lines()).splitlines()}
        self.assertEqual(len(rows), 2 + 10)
        half = 2.2010 * (143 / 11 / 12) ** .5 / 100         # t(11) at 95% times the standard error of twelve numbers in steps of a hundredth: their squared distances from the middle sum up to 143
        for name, key in beside.ROWS + beside.SIGNAL:
            times = 100 if (name, key) in beside.ROWS else 1
            row = rows[name + (", %" if times == 100 else "")]
            for g, means in (("A", A_ONLY), ("S", {**S_ONLY, "wins_S_at_push_of_A": .35, "wins_S_at_rival_of_A": .9})):
                k = key.format(g)
                m = means.get(k if "_of_A" in key else k[:-2])
                if "_of_A" in key and g == "A":
                    self.assertIn("|  |", row)
                else:
                    self.assertIn(f"{times * m:.1f} ({times * m * (1 - half):.1f} to {times * m * (1 + half):.1f})", row, name)

    def test_a_number_that_some_lines_lack(self):
        some = lines()
        some["line-003"]["648"]["push_if_not_accepted_A"] = None
        self.assertIn(", n=11", next(r for r in beside.table(some).splitlines() if r.startswith("| signal of the others")))

    def test_the_names_are_those_that_analyse_writes(self):
        """The table takes registered numbers by their names. Here one line of an invented study goes through slad.analyse, and every row has to find its number."""
        with tempfile.TemporaryDirectory() as tmp:
            study = test_analyse.Study(tmp, lines=(1,))
            numbers = analyse.load(study.data, study.runs, study.names, [648], ["fixed"])["fixed"]
        for name, key in beside.ROWS + beside.SIGNAL:
            for g in "S" if "_of_A" in key else "AS":
                self.assertIsNotNone(numbers["line-001"][648][key.format(g)], (name, g))

    def test_as_a_program(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "summary.json"
            path.write_text(json.dumps({"per_line": {"fixed": lines(), "mix": {}}}), encoding="utf-8")
            out = subprocess.run([sys.executable, "-X", "utf8", "-m", "slad.beside", str(path)], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
        self.assertEqual(out.strip(), beside.table(lines()))


if __name__ == "__main__":
    unittest.main()
