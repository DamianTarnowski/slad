"""Verify the later E28 table against the public replies, including the 864-item E26 scope."""
from pathlib import Path
import tempfile
import unittest
import json

from slad import build, count_owners as score, gaps, owner_data as d, owners_beside as later


class MarkReplies(unittest.TestCase):
    def test_denominators_and_bare_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            for i in range(1,13):
                build.build(i,data)
            names = {(a,n,k): f"answers/3B/{a}/{n}/{k}.jsonl"
                     for a in later.METHODS for n in d.LINES[a] for k in d.LISTS}
            old = gaps.unpacked("results/E28/raw.tar.xz",set(names.values()))
            ans = {key: {x["id"]: x["text"] for x in map(json.loads,old[file].splitlines())}
                   for key,file in names.items()}
            for a in later.METHODS:
                items = [r for n in d.LINES[a] for r in score.items(data,ans,a,n)]
                total = later.tally(items)
                self.assertEqual(total,later.recount(data,ans,a))
                self.assertEqual([x[0] for x in total.values()], [864,813,813,813,848])
                for n,primary,bare in total.values():
                    self.assertTrue(0 <= bare <= primary <= n)
                if a == "match":
                    self.assertEqual(total["whole Mark list"], (864,159,14))
                if a == "owner":
                    self.assertEqual(total["whole Mark list"], (864,769,3))
                    self.assertEqual(total["Double"], (813,382,1))


if __name__ == "__main__":
    unittest.main()
