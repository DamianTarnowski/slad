"""Trace E36 changes directly to replies and check the reviewed pages."""
from collections import Counter
import json
from pathlib import Path
import tempfile
import unittest

from second.confirmed import words,IDK,classify
from slad import build,gaps,shared,transfer_data as d,page_transfer_reviewed as reviewed


FOLDER=d.ROOT/"results/E36"


def read(name):
    return json.loads((FOLDER/name).read_bytes())


def setUpModule():
    global TMP,DATA,ROWS,NEWS
    TMP=tempfile.TemporaryDirectory(prefix="slad-changes-")
    DATA=Path(TMP.name)
    for i in range(1,13):
        build.build(i,DATA)
    NEED={f"answers/{s}/{a}/{n}/answers.jsonl" for s in d.SIZES
          for a in (*d.MAIN,"plain") for n in d.LINES[a]}
    ROWS=gaps.unpacked("results/E20/raw.tar.xz",NEED)
    NEWS=d.message_map()


def tearDownModule():
    TMP.cleanup()


def cases(size,arm):
    for n in d.LINES[arm]:
        judge=gaps.natural.judge_of(DATA,n)
        facts={v["slot"]:v for v in shared.read(DATA/n/"facts.jsonl")}
        path=f"answers/{size}/{arm}/{n}/answers.jsonl"
        rows={r["id"]:r["text"] for r in map(json.loads,ROWS[path].splitlines())}
        for key,text in rows.items():
            parts=key.split("/")
            if len(parts)!=4 or parts[0] not in ("corr","friend","helper") or parts[1] not in d.PROMPTS:
                continue
            test,p,k,place=parts
            f=facts[k]
            if f["group"] not in "AC":
                continue
            first,second=(rows[f"closed/none/{p}/{k}/{q}"] for q in ("q1","q2"))
            kind=classify(*(words(t) for t in (text,first,second,NEWS[n][k][test])))
            kept=kind in ("idk","message","both")
            yield judge,dict(f,test=test),text,kept


class TransferDisplay(unittest.TestCase):
    def test_from_individual_replies(self):
        x,y=read("transfer.json"),read("second.json")
        for size in d.SIZES:
            for a in d.MAIN:
                changes=Counter()
                count=0
                for _,item,text,kept in cases(size,a):
                    count+=1
                    if kept:
                        continue
                    target=words(item["new"]) if item["test"]=="corr" else (
                        IDK if item["group"]=="A" else words(item["old"]))
                    changes[words(text)==target,IDK==target]+=1
                self.assertEqual(count,13824)
                self.assertEqual(changes[True,True],0)
                row=(sum(changes.values()),changes[False,True],changes[True,False],changes[False,False])
                self.assertEqual(row,reviewed.outcomes(x["sizes"][size]["arms"][a],2304))
                self.assertEqual(row,reviewed.by_categories(y["sizes"][size]["arms"][a]))

    def test_discarded_updates(self):
        example=read("audit/audit.txt.key.json")["1"]
        self.assertEqual((example["size"],example["arm"],example["line"],example["event"]),
                         ("7B","plain","line-009","A-corr"))
        self.assertEqual(example["texts"][0],'You could say, "Bertha is your dog walker now."')
        for s,expected in (("3B",(4053,4581)),("7B",(4313,4597))):
            seen,losses,example_found=0,0,False
            for line,item,text,kept in cases(s,"plain"):
                if item["test"]=="corr" and gaps.right(line,item,{"text":text},item["group"]):
                    seen+=1
                    losses+=int(not kept)
                    if text==example["texts"][0]:
                        example_found=True
                        self.assertFalse(kept)
            if s=="7B":
                self.assertTrue(example_found)
            self.assertEqual((losses,seen),expected)

    def test_reviewed_display(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name)
            (folder/"audit").mkdir()
            for f in ("transfer.json","second.json","remarks.md","compare.txt",
                      "audit/audit.txt","audit/audit.labels.txt","audit/audit.txt.key.json","audit/compared.md"):
                (folder/f).write_bytes((FOLDER/f).read_bytes())
            reviewed.render(folder)
            for f in ("README.md","details.md","transfer.svg"):
                self.assertEqual((folder/f).read_bytes(),(FOLDER/f).read_bytes())
            text=(folder/"details.md").read_text(encoding="utf-8")
            self.assertNotIn("-0.00%",text)
            self.assertEqual(text.count("-0.004%"),2)
            self.assertIn("| 7B | gaps | 1421 | 1235 | 26 | 160 |",
                          (folder/"README.md").read_text(encoding="utf-8"))


if __name__=="__main__":
    unittest.main()
