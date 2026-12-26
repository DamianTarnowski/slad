"""E34 post-decision partitions and a real case from the published archive."""
import json
from pathlib import Path
import tempfile
import unittest

from slad import build, build_cure, build_guard, build_prompts, build_gaps, build_abstention
from slad import gaps, vote_data as d, vote_failures as post, page_votes_reviewed as reviewed


class Selection(unittest.TestCase):
    def test_partition(self):
        no = [False]*4
        yes = [True]*4
        left = [True,False,False,False]
        right = left[::-1]
        self.assertEqual(post.ceiling([no]+[yes]*5,[True]*6),"same error")
        self.assertEqual(post.ceiling([no]+[yes]*5,[False]+[True]*5),"varied errors")
        self.assertEqual(post.ceiling([left,right]+[yes]*4,[False]*2+[True]*4),"separate only")
        self.assertEqual(post.ceiling([right,right]+[yes]*4,[False]*2+[True]*4),"one prompt")
        with self.assertRaises(SystemExit):
            post.ceiling([left]+[yes]*5,[True]*6)
        with self.assertRaises(SystemExit):
            post.ceiling([yes]*5,[True]*5)

    def test_financial_adviser(self):
        file = "answers/1.5B/related/line-001/answers.jsonl"
        blob = gaps.unpacked(d.DIR/"raw.tar.xz",{file})[file]
        replies = {r["id"]:r["text"] for r in map(json.loads,blob.splitlines())}
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            build.build(1,data)
            facts = d.families(data,"line-001")
            group = facts["paperwork"]
            self.assertEqual((group["A"]["slot"],group["A"]["new"]),("financial_adviser","Zabala"))
            self.assertEqual((group["C"]["slot"],group["C"]["old"]),("accountant","Lemaire"))
            names = {post.tokens(f[g]["old"]):(family,g) for family,f in facts.items() for g in "CD"}
            for p in d.PROMPTS:
                for place in d.PLACES:
                    for key in ("corr","friend","helper"):
                        text = replies[f"{key}/{p}/financial_adviser/{place}"]
                        self.assertEqual(text,"Zabala" if key=="corr" else "Lemaire")
                        kind = post.classify(post.tokens(text),post.tokens("Zabala"),"paperwork",names)
                        self.assertEqual(kind,"message" if key=="corr" else "C same")

    def test_real_line_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)/"inputs"
            data.mkdir()
            build.build(1,data)
            for program in (build_cure,build_guard,build_prompts,build_gaps,build_abstention):
                program.make(data,1)
            raw = Path(tmp)/"raw"
            file = "answers/1.5B/related/line-001/answers.jsonl"
            (raw/file).parent.mkdir(parents=True)
            (raw/file).write_bytes(gaps.unpacked(d.DIR/"raw.tar.xz",{file})[file])
            names = post.learned(data,"related","line-001",d.families(data,"line-001"))
            self.assertEqual(len(names),48)
            self.assertEqual(names[post.tokens("Lemaire")],("paperwork","C"))
            result = post.fact_record("related",*post.line_counts(data,raw,"related","line-001"))
            saved = json.loads((post.DEST/"failures.json").read_bytes())["related"]["line-001"]
            self.assertEqual(result,saved)
            self.assertEqual(result["cases"],[18,5,0,25])
            self.assertTrue(result["joint"][0] >= result["joint"][1] >= result["joint"][2] >= 2)

    def test_reports(self):
        text = (post.DEST/"failures.md").read_text(encoding="utf-8")
        segment = text.split("| Arm | Line |")[1].split("## Individual questions")[0]
        for a in ("mix","untrained"):
            cells = [s.split(" | ")[1] for s in segment.splitlines() if s.startswith("| "+a+" | ")]
            self.assertEqual(cells,["1","5","9"])
        source = post.DEST
        main = (source/"README.md").read_text(encoding="utf-8")
        heading = "| Practice | Single | Default | Vote | Fixed | Independent | Vote-Ind |"
        rows = main.split(heading)[1].split("\n\n")[0].splitlines()[2:]
        values = json.loads((source/"votes.json").read_bytes())
        self.assertEqual(len(rows),5)
        for row in rows:
            arm, *cells = [k.strip() for k in row.strip("|").split("|")]
            scores = values["arms"][arm]
            expected = [scores["scores"][k]["Joint"]["mean"] for k in ("single","default","vote","fixed","independent")]
            self.assertEqual(cells, [f"{v:.1%}" for v in expected+[scores["vote-ind"]["mean"]]])
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            (target/"audit").mkdir()
            for k in ("votes.json","second.json","remarks.md","audit/compared.md"):
                (target/k).write_bytes((source/k).read_bytes())
            reviewed.render(target)
            for k in ("README.md","details.md","vote.svg"):
                self.assertEqual((target/k).read_bytes(),(source/k).read_bytes(),k)

    def test_totals(self):
        x = json.loads((post.DEST/"votes.json").read_bytes())["arms"]["related"]
        self.assertEqual(x["patterns"]["A-friend"]["4"],[105,0,0,0,265])
        self.assertEqual(x["errors"]["A-friend"]["new"],16)
        self.assertEqual(x["patterns"]["A-helper"]["4"][0],89)


if __name__=="__main__":
    unittest.main()
