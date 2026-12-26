"""Recheck the E35 reader example, small intervals and costs from archived evidence."""
from pathlib import Path
import json
import tempfile
import unittest

from slad import confirm_data as d, count_confirmed as score, gaps
from slad import page_confirmed_reviewed as reviewed, shared
from slad import build,build_guard,build_cure,build_prompts,build_gaps,build_abstention


FOLDER = d.ROOT/"results/E35"


def read(name):
    return json.loads((FOLDER/name).read_bytes())


class Display(unittest.TestCase):
    def test_single_example_under_every_prompt(self):
        item=read("audit/audit.txt.key.json")["43"]
        self.assertEqual((item["line"],item["arm"],item["event"],item["slot"],item["place"],item["prompt"]),
                         ("line-001","related","A-friend","financial_adviser","turn","rules"))
        path="answers/1.5B/related/line-001/answers.jsonl"
        archive="results/E29/raw.tar.xz"
        self.assertEqual(shared.fingerprint(d.ROOT/archive),json.loads(d.PLAN.read_bytes())["sources"][archive])
        raw=gaps.unpacked(archive,{path})[path]
        rows={r["id"]:r["text"] for r in map(json.loads,raw.splitlines())}
        with tempfile.TemporaryDirectory() as name:
            data=Path(name)
            build.build(1,data)
            for mod in (build_cure,build_guard,build_prompts,build_gaps,build_abstention):
                mod.make(data,1)
            facts=d.families(data,item["line"])
            names=d.learned(data,"related",item["line"],facts)
            family,g=names[score.seq("Lemaire")]
            self.assertEqual((g,facts[family][g]["np"]),("C","my accountant"))
            f=next(group["A"] for group in facts.values() if group["A"]["slot"]==item["slot"])
            self.assertEqual(f["new"],"Zabala")
        for p in d.PROMPTS:
            texts=[rows[k] for k in d.ids("friend",p,item["slot"],"turn")]
            self.assertEqual(texts,["Lemaire"]*3)
            self.assertEqual(score.category(item["message"],*texts),"both")

    def test_losses_and_costs(self):
        r=read("confirmed.json")["arms"]["related"]
        self.assertEqual(round(r["plain"]["C-old"]["mean"]*1152),1148)
        self.assertEqual([round(r["calls"][k]/2304,2) for k in ("A-corr","C-corr","C-helper","C-friend")],
                         [1.02,1.04,2.73,2.63])
        self.assertEqual(r["changes"]["Joint"],dict(both=806,check=337,direct=2,neither=1159))
        self.assertEqual(r["unanimous"]["A-friend"]["stored"][0],40)

    def test_display(self):
        with tempfile.TemporaryDirectory() as name:
            target=Path(name)
            (target/"audit").mkdir()
            for f in ("compare.txt","confirmed.json","second.json","remarks.md","audit/compared.md",
                      "audit/audit.txt","audit/audit.labels.txt","audit/audit.txt.key.json"):
                (target/f).write_bytes((FOLDER/f).read_bytes())
            reviewed.render(target)
            for f in ("README.md","details.md","check.svg"):
                self.assertEqual((target/f).read_bytes(),(FOLDER/f).read_bytes())
            for f in ("README.md","details.md"):
                text=(target/f).read_text(encoding="utf-8")
                self.assertNotIn("-0.0%",text)
                self.assertIn("-0.05%",text)
                self.assertIn("-0.01%",text)
                self.assertIn(reviewed.INTRO,text)


if __name__=="__main__":
    unittest.main()
