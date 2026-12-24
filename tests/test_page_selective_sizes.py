"""The page of the second part of E07 alone: python -m tests.test_page_selective_sizes . Uses the published numbers and changes them where a case is not among them."""
import copy
import json
import pathlib
import unittest

from slad.page_selective import RISES, sizes_page
from slad.page_selective_sizes import ABOVE, ROOT, page

read = lambda name: json.loads((ROOT / "results" / name).read_text(encoding="utf-8"))
S, E05 = read("E07/sizes.json"), read("E05/sizes.json")
build = lambda s=S, remarks="None.": "\n\n".join(page(s, remarks, E05))


class ThePage(unittest.TestCase):
    def test_it_has_the_registered_sentences_and_leaves_out_one(self):
        text, parts = build(), list(sizes_page(S, E05, False))
        self.assertEqual(sum(ABOVE in p for p in parts), 1)
        for p in parts:
            self.assertIn(p.replace(ABOVE, ""), text)
        self.assertNotIn("above is that of E01", text)

    def test_another_result_gives_another_sentence(self):
        s = copy.deepcopy(S)
        s["trend"]["sentence"] = RISES
        self.assertIn("rises with the size. The fitted share", build(s))
        self.assertIn(f"\"{RISES}\" 50%, came out", build(s))
        self.assertNotIn("No trend of the share", build(s))

    def test_no_page_without_remarks_or_with_a_size_missing(self):
        self.assertRaises(SystemExit, build, S, " ")
        s = copy.deepcopy(S)
        del s["means"]["7B"]
        self.assertRaises(SystemExit, build, s)


if __name__ == "__main__":
    unittest.main()
