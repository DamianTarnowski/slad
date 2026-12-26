"""After E32. Reconstruct the paired counts, including the distinction between a letter and its prefix."""
from pathlib import Path
import tempfile
import json
import tarfile
import unittest

from second import note_changes as second
from second.compare_descriptions import compare
from slad import build, note_changes as check, note_data as d


class Changes(unittest.TestCase):
    def test_categories(self):
        self.assertEqual([check.kind(a,b) for a,b in [(2,0),(1,0),(0,2),(0,1),(0,0)]],[0,0,1,2,3])
        with self.assertRaises(SystemExit):
            check.kind(1,2)
        with self.assertRaises(SystemExit):
            check.sum_tables([[[0,0],[1,True]]],2)

    def test_ledger(self):
        with tempfile.TemporaryDirectory() as name:
            data,raw=Path(name)/"data",Path(name)/"raw"
            for i in range(1,13):
                build.build(i,data)
            with tarfile.open(check.DEST/"raw.tar.xz") as archive:
                archive.extractall(raw,filter="data")
            x=check.current(data,raw)
            y=second.evaluate(data,raw)
            self.assertEqual(compare(x,y),(1632,[]))
            self.assertEqual(compare(y,json.loads((check.DEST/"changes-second.json").read_bytes())),(1632,[]))
            program=json.loads((check.DEST/"note.json").read_bytes())
            for z in x,y:
                check.verify(z,program)
                for case in ("M1","U2"):
                    for v in check.NOTES:
                        self.assertEqual(sum(map(sum,check.merged(z,v,case))),848)
                for v in check.NOTES:
                    mat=check.both_cases(z,v)
                    self.assertEqual(list(map(sum,mat)),[1447,1,72,176])
                self.assertEqual(check.render(z),(check.DEST/"changes.md").read_text(encoding="utf-8"))
            self.assertEqual(check.both_cases(x,"A1")[0],[858,14,257,318])
            self.assertEqual(check.both_cases(x,"A2")[0],[962,18,185,282])
            self.assertEqual(check.merged(x,"Q"),[[791,48],[5,4]])
            self.assertEqual(check.merged(x,"P"),[[794,46],[2,6]])
            self.assertIn("Bare S",check.render(x))
            self.assertIn("1,696 replies across 848 sets",check.render(x))
            x["line-001"]["cases"]["M1"]["A1"][0][0]+=1
            with self.assertRaises(SystemExit):
                check.verify(x,program)

    def test_dentist(self):
        from slad import tasks
        with tempfile.TemporaryDirectory() as name:
            data=Path(name)
            build.build(2,data)
            fact=next(k for k in tasks.facts_of(data/"line-002","C") if k["slot"]=="dentist")
            self.assertEqual((fact["old"],fact["new"]),("Goodwin","Schroeder"))
        with tarfile.open(check.DEST/"raw.tar.xz") as archive:
            items={p.name.removeprefix("./"):p for p in archive.getmembers() if p.isfile()}
            def reply(key):
                file=items[f"3B/owner/line-002/{key}.jsonl"]
                rows=map(json.loads,archive.extractfile(file).read().splitlines())
                return next(r["text"] for r in rows if r["id"]==key+"/letter/dentist")
            self.assertEqual([reply(f"{v}-U2") for v in d.VERSIONS],["S","Goodwin: G","Goodwin: G","S","S"])
            self.assertEqual([reply(f"{v}-M1") for v in d.VERSIONS],["S","R","D","S","S"])


if __name__=="__main__":
    unittest.main()
