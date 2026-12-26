"""Check the E32 narrative against the two published ledgers and the reviewed display."""
from pathlib import Path
import tempfile
import json
import unittest

from slad import page_note_reviewed as reviewed, sizes


FOLDER=sizes.ROOT/"results/E32"


class NoteDisplay(unittest.TestCase):
    def test_owner(self):
        for file in ("note.json","second.json"):
            x=json.loads((FOLDER/file).read_bytes())
            r=x["arms"]["owner"]
            self.assertEqual([r["by-task"]["A"][k]["right"] for k in ("letter","capitals","gap")],[4,16,32])
            self.assertEqual(r["orders"]["A"],dict(both=52,first=26,second=6,neither=764))
            self.assertEqual(r["orders"]["P"]["both"],8)
            self.assertEqual([i for i,v in enumerate(r["scores"]["A-S"]["lines"],1) if v==0],[6,8,9,11])
            for v,expected in (("Q",[73,72,176]),("A1",[400,386,435]),("A2",[320,302,408])):
                self.assertEqual([sum(r["choices"][v+"-"+z][k] for z in ("M1","U2"))
                                  for k in ("S","prefix-S","none")],expected)
            self.assertEqual(sum(sum(row["cut"] for row in arm["lengths"].values())
                                 for arm in x["arms"].values()),23)
            self.assertFalse(any(z["floor"] for z in x["baselines"].values()))
            self.assertEqual([x["arms"]["owner-A"]["choices"][z+"-U2"]["none"] for z in ("Q","A1","A2")],
                             [25,121,98])
            self.assertGreater(x["claims"]["4"]["no-gap"]["low"],0)
            self.assertEqual(x["claims"]["4"]["strict"]["mean"],0)
            self.assertEqual(x["diagnostics"]["P-Q-M2-S"]["mean"],0)

    def test_reviewed_notes(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name)
            (folder/"audit").mkdir()
            for f in ("note.json","second.json","remarks.md","audit/compared.md","machine.json"):
                (folder/f).write_bytes((FOLDER/f).read_bytes())
            reviewed.render(folder)
            for f in ("README.md","details.md","note.svg"):
                self.assertEqual((folder/f).read_bytes(),(FOLDER/f).read_bytes())
            text=(folder/"README.md").read_text(encoding="utf-8")
            self.assertIn("](../../reviews/2026-12-26-gemini-e32-design.md)",text)
            self.assertNotIn("](../reviews/",text)
            self.assertIn("72,040 eligible replies",text)
            self.assertNotIn("Look for this pattern",text)
            self.assertIn("In those four controls S is nominal",text)


if __name__=="__main__":
    unittest.main()
