"""Cross-training counts and arithmetic after E33."""
import json
from pathlib import Path
import tempfile
import unittest

from slad import reliable_changes as post, build, gaps


class Changes(unittest.TestCase):
    def test_cells(self):
        early = {1:True, 2:True, 3:False, 4:False, 5:None}
        later = {1:True, 2:False, 3:True, 4:False, 5:None}
        self.assertEqual(post.changes(early,later),dict.fromkeys(post.CATEGORIES,1))
        self.assertEqual(post.changes(early,early),{"both":2,"neither":2})
        with self.assertRaises(SystemExit):
            post.changes(early,later|{5:False})
        with self.assertRaises(SystemExit):
            post.changes(early,later|{6:True})

    def test_roles(self):
        roles = {str(i):[True,False,None if i<16 else True] for i in range(96)}
        table = post.role_table(roles,176)
        self.assertEqual(table,{(2,1):16, (3,2):80})
        with self.assertRaises(SystemExit):
            post.role_table(roles,175)
        with self.assertRaises(SystemExit):
            post.role_table(dict(list(roles.items())[1:]),174)

    def test_accountant_and_capitals(self):
        n = "line-001"
        folder = post.d.ROOT/"results/E27/raw.tar.xz"
        paths = {(a,k):f"3B/{a}/{n}/{k}.jsonl" for a in post.d.MAIN for k in post.d.LISTS}
        files = gaps.unpacked(folder,set(paths.values()))
        answers = {("3B",a,n,k):{r["id"]:r["text"] for r in map(json.loads,files[path].splitlines())}
                   for (a,k),path in paths.items()}
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            build.build(1,data)
            post.match_targets(data,n)
            self.assertFalse(post.success(data,answers,"3B","when",n)["accountant"])
            self.assertTrue(post.success(data,answers,"3B","match",n)["accountant"])
            counts = post.capitals_check(data,answers,"3B","match",n)
            self.assertGreaterEqual(counts["failed"],counts["passed"])
        self.assertEqual(post.uppercase_body("Lemaire: Lemaire"), "Lemaire: LEMAIRE")
        self.assertEqual(post.uppercase_body("Simmons"), "SIMMONS")

    def test_case_of_the_prefix_is_not_required(self):
        for text,expected in (("LEMAIRE: LEMAIRE","forgiven"),("lemaire: LEMAIRE","forgiven"),
                              ("lemaire: lemaire","wrong"),("Lemaire","wrong")):
            self.assertEqual(post.grade(text,"Lemaire","capitals"),expected)
            self.assertEqual(post.original.LABEL[post.original.grade(text,"Lemaire","capitals")],expected)
        self.assertEqual(post.grade(post.uppercase_body("lemaire: lemaire"),"Lemaire","capitals"),"forgiven")

    def test_side_of_error_and_overlap(self):
        root = post.d.ROOT
        n = "line-001"
        folder = root/"results/E27/raw.tar.xz"
        paths = {(a,k):f"1.5B/{a}/{n}/{k}.jsonl" for a in post.d.MAIN for k in ("words-own","words-other")}
        files = gaps.unpacked(folder,set(paths.values()))
        answers = {("1.5B",a,n,k):{r["id"]:r["text"] for r in map(json.loads,files[path].splitlines())}
                   for (a,k),path in paths.items()}
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            build.build(1,data)
            for a in post.d.MAIN:
                restored = set()
                r = post.capitals_check(data,answers,"1.5B",a,n,restored)
                self.assertEqual(len(restored),r["passed"])
                for which in ("failed","passed"):
                    self.assertEqual(r[which],sum(r[which+"-"+part] for part in ("X","S","both")))

    def test_reported_split(self):
        raw = json.loads((post.DEST/"reliable.json").read_bytes())
        for size,k in (("3B","1"),("1.5B","2")):
            groups = raw["results"][size]
            delta = post.split(*(groups[a]["by-rule"]["main"] for a in ("when","match")))
            self.assertAlmostEqual(delta[0],raw["claims"][k]["main"]["mean"])
            self.assertAlmostEqual(delta[0],delta[1]+delta[2])
            self.assertEqual(delta,[-v for v in post.split(*(groups[a]["by-rule"]["main"] for a in ("match","when")))])


if __name__ == "__main__":
    unittest.main()
