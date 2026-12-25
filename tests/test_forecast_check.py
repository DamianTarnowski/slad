"""Checks of the separate probability tables, without any inference."""
from fractions import Fraction
import json
from pathlib import Path
import tempfile
import unittest

from slad import forecast_check as f


class ForecastTests(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(f.error((50, 30, 20), 1), Fraction(78,100))
        self.assertEqual(f.error((0,100,0), 1), 0)
        self.assertEqual(f.error((0,100,0), 2), 2)
        self.assertEqual(f.error([Fraction(100,3)]*3,0), Fraction(2,3))
        with self.assertRaises(ValueError):
            f.error((50,-10,60), 2)
        with self.assertRaises(ValueError):
            f.probabilities("12, 45, 50")

    def test_all_forty_entries(self):
        forecasts = {card:f.forecasts(card) for card in f.PROGRAMS}
        for kind,n in zip(f.KINDS, (28,12)):
            self.assertEqual(sum(sum(key[1]==kind for key in one) for one in forecasts.values()), n)
        self.assertEqual(forecasts["E27"]["1a","Margin"][1], (2,84,14))
        self.assertEqual(forecasts["E28"]["4","Margin"][0], (64,5,31))
        self.assertEqual(forecasts["E29"]["5","Direction"][0], (1,31,68))
        self.assertEqual(forecasts["E30"]["2b","Margin"][1], (55,8,37))

    def test_e27_actual(self):
        results = f.verdicts("E27",f.ROOT/"results/E27")
        self.assertEqual(len(results),12)
        self.assertEqual(results["1a","Direction"], ("FEWER",1))
        self.assertEqual(results["1a","Margin"], ("SIZE NOT SETTLED",2))
        self.assertEqual(results["2b","Direction"], ("NO DIRECTION SHOWN",2))
        self.assertEqual(results["4b","Margin"], ("MORE THAN TEN POINTS LOST",1))

    def test_do_not_silently_drop_a_forecast(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            page = f.render(path)
            self.assertIn("Equal card weights | Direction | 28 | — | —",page)
            self.assertIn("Equal card weights | Margin | 12 | — | —",page)
            self.assertEqual(page.count("| MISSING |"),40)
        self.assertIsNone(f.mean_if_complete([0,None,1,1]))
        self.assertEqual(f.mean_if_complete([1,0,0,0]),Fraction(1,4))

    def test_explicit_non_verdict(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"E29"
            path.mkdir()
            value = {"claims":{"4":{"main":{"verdict":"NOT MEASURABLE"}}}}
            for name in ("abstention.json","second.json"):
                (path/name).write_text(json.dumps(value))
            page = f.render(path.parent)
            self.assertEqual(page.count("NOT MEASURABLE"),2)
            self.assertEqual(page.count("| MISSING |"),38)
            self.assertIn("E29 | Direction | 8 | — | —",page)
            self.assertIn("E29 | Margin | 3 | — | —",page)
            self.assertIn("Equal card weights | Margin | 12 | — | —",page)

    def test_both_files_required_and_equal(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            value = {"claims":{"1a":{"main":{"verdict":"MORE, GAIN ABOVE TEN POINTS"}}}}
            (path/"relay.json").write_text(json.dumps(value))
            self.assertFalse(f.verdicts("E30",path))
            (path/"second.json").write_text(json.dumps(value))
            labels = f.verdicts("E30",path)
            self.assertEqual(labels["1a","Margin"],("GAIN ABOVE TEN POINTS",0))
            value["claims"]["1a"]["main"]["verdict"]="NOT MEASURABLE"
            (path/"second.json").write_text(json.dumps(value))
            with self.assertRaises(ValueError):
                f.verdicts("E30",path)


if __name__=="__main__":
    unittest.main()
