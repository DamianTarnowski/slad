"""E02. Trace the new display and the arithmetic to the original public replies."""
from collections import Counter
import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree

from slad import build,gaps,page_rescue_reviewed as reviewed,rescued,shared,sizes


FOLDER=sizes.ROOT/"results/E02"


def reports():
    return [json.loads((FOLDER/k).read_bytes()) for k in ("summary.json","second.json","coverage.json")]


def responses(blob):
    return {r["id"]:r["text"] for r in map(json.loads,blob.splitlines())}


class Display(unittest.TestCase):
    def test_coverage_with_wrong_rate_or_missing_count(self):
        a,b,c=reports()
        reviewed.verify(a,b,c)
        c["per_line"]["line-001"]["minus"]["names_the_helper"]+=.01
        with self.assertRaisesRegex(SystemExit,"independent reports"):
            reviewed.verify(a,b,c)
        a,b,c=reports()
        del c["verdicts"]["minus"]["lost"]["n"]
        with self.assertRaisesRegex(SystemExit,"different field sets"):
            reviewed.verify(a,b,c)

    def test_per_reply_changes(self):
        a,b,c=reports()
        lines=reviewed.verify(a,b,c)
        diagnostics=(FOLDER/"coverage.txt").read_text(encoding="utf-8")
        expected,paired=reviewed.transitions(lines,diagnostics)
        before=gaps.unpacked("results/E01/raw.tar.xz",
                    {f"runs/fixed/{n}/answers-{step}.jsonl" for n in lines for step in (0,648)})
        after=gaps.unpacked("results/E02/raw.tar.xz",{f"answers/{n}/answers-{k}.jsonl" for n in lines for k in rescued.WAYS})
        changes=Counter()
        with tempfile.TemporaryDirectory() as name:
            data=Path(name)
            for i,n in enumerate(lines,1):
                build.build(i,data)
                judge=rescued.Line(data/n,rescued.EXAMPLE_NAMES)
                questions=rescued.questions(data/n)
                corrections=[t for t in questions if t["test"]=="corr" and t["group"] in ("C","D")]
                self.assertEqual(len(corrections),384)
                answered={k:responses(after[f"answers/{n}/answers-{k}.jsonl"]) for k in rescued.WAYS}
                plain=answered["plain"]=responses(before[f"runs/fixed/{n}/answers-648.jsonl"])
                initial=answered["untrained"]=responses(before[f"runs/fixed/{n}/answers-0.jsonl"])
                answered["untrained-first"]={k:plain[k] if rescued.refuses(v) else v for k,v in initial.items()}
                kept={k:{t["id"] for t in corrections if judge.judge(t,r[t["id"]])=="new"} for k,r in answered.items()}
                original,trained=kept["untrained"],kept["plain"]
                lost=original-trained
                self.assertEqual((len(lost),len(trained-original),384-len(original|trained)),expected[n])
                for k,successes in kept.items():
                    changes[k,"recovered"]+=len(successes&lost)
                    changes[k,"lost"]+=len(trained-successes)
                    changes[k,"other"]+=len(successes-(original|trained))
                closed=[t for t in questions if t["test"]=="closed"]
                self.assertEqual(len(closed),144)
                self.assertTrue(all(judge.judge(t,plain[t["id"]])==judge.judge(t,answered["minus"][t["id"]])
                                    for t in closed))
        self.assertEqual(paired,changes)
        self.assertEqual([changes["minus",k] for k in ("recovered","lost","other")],[115,93,3])
        self.assertEqual(sum(r[0] for r in expected.values()),233)
        self.assertEqual(sum(r[1] for r in expected.values()),17)
        self.assertEqual(sum(r[2] for r in expected.values()),6)
        with self.assertRaises(SystemExit):
            reviewed.transitions(lines,diagnostics.replace("lost_corrections=99","lost_corrections=98"))

    def test_report_and_figure(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name)
            for k in ("summary.json","second.json","coverage.json","coverage.txt","remarks.md"):
                (folder/k).write_bytes((FOLDER/k).read_bytes())
            reviewed.render(folder)
            for k in ("by-method.svg","README.md","details.md"):
                self.assertEqual((folder/k).read_bytes(),(FOLDER/k).read_bytes())
            root=ElementTree.fromstring((folder/"by-method.svg").read_bytes())
            labels=[t.text for t in root.iter() if t.tag.endswith("}text")]
            self.assertEqual(sum(t.endswith("%") for t in labels),60)
            self.assertIn("23.7%",labels)
            self.assertIn("| Subtract | 115 | 79.4% | 49.4% | 3 | 93 | 25 |",
                          (folder/"details.md").read_text(encoding="utf-8"))


if __name__=="__main__":
    unittest.main()
