"""E32 checks. Reassign actual E31 records to simulate known outcomes without inference."""
from collections import Counter
import json
from pathlib import Path
import random
import tempfile
import unittest
from xml.etree import ElementTree

from second.compare_descriptions import compare
from slad import build, count_note as score, gaps, note as audit, note_data as d
from slad import page_note as page, shared, tasks, uses


TMP = tempfile.TemporaryDirectory(prefix="slad-note-")
DATA = Path(TMP.name)
FIRST = DATA/"line-001"


def setUpModule():
    for i in range(1,13):
        build.build(i,DATA)


def tearDownModule():
    TMP.cleanup()


def simulations(out, different_orders=False):
    """Only for analysis tests. E, Q, R are the original E31 explicit and quotation conditions."""
    before = ("Q","Q","R","E","E") if different_orders else ("Q","E","E","Q","Q")
    source = dict(zip(d.VERSIONS, before, strict=True))
    names = {f"{d.SIZE}/{a}/{n}/{v}-{case}.jsonl" for a,n in d.jobs()
             for v in set(before) for case in d.CASES}
    files = gaps.unpacked(d.ARCHIVE,names)
    for a,n in d.jobs():
        relative = f"{d.SIZE}/{a}/{n}"
        target = out/relative
        target.mkdir(parents=True)
        for k in d.LISTS:
            version, case = k.split("-")
            original = files[f"{relative}/{source[version]}-{case}.jsonl"]
            rows = [json.loads(t) for t in original.splitlines()]
            for r in rows:
                _, task, slot = r["id"].split("/")
                r["id"] = f"{k}/{task}/{slot}"
            shared.write_rows(target/(k+".jsonl"),rows)


class Inputs(unittest.TestCase):
    def test_constants(self):
        plan = page.CARD.read_text(encoding="utf-8")
        for text in ("3.10580651650", d.SEED, "73,440", "14,688", "10,368", "4,320"):
            self.assertIn(text,plan)
        self.assertAlmostEqual(uses.t95(11,d.LEVEL),d.POINT,places=7)
        self.assertEqual(len(d.jobs()),51)
        self.assertEqual(len(d.LISTS),20)
        self.assertEqual(len(d.REPEAT)*72*51,14688)
        self.assertEqual(len(d.LISTS)*72*51,73440)

    def test_fingerprints_and_preflight(self):
        programs = d.programs()
        d.check_programs(programs)
        for key in ("code","second"):
            with self.assertRaises(SystemExit):
                d.check_programs({**programs,key:{}})
        with self.assertRaises(SystemExit):
            d.preflight(programs, DATA, DATA, None)
        with self.assertRaises(SystemExit):
            d.preflight({**programs,"adapters":{}}, DATA, DATA, str)

    def test_tags(self):
        for v in d.VERSIONS:
            for c, who, speaker in zip(d.CASES, ("me","Mark","Mark","me"),
                                       ("me","Mark","me","Mark"), strict=True):
                tag = d.suffix(v,c)
                if v == "Q":
                    self.assertEqual(tag,"")
                    continue
                self.assertEqual(tag.count("Mark."),1)
                self.assertEqual(tag.count("me."),1)
                self.assertIn(("Fact about: "+who if v[0]=="A" else "Speaker: "+speaker)+".", tag)
                self.assertEqual(tag.startswith(" Other person:"),v[1]=="2")
            if v != "Q":
                self.assertEqual(sum(d.suffix(v,c).endswith("me.") for c in d.CASES),2)
        for v,c in (("bad","U1"), ("P2","U3")):
            with self.assertRaises(SystemExit):
                d.suffix(v,c)

    def test_one_extra_note(self):
        for arm in d.ARMS:
            old = d.q.questions(FIRST,arm)
            new = d.questions(FIRST,arm)
            self.assertEqual(tuple(new),d.LISTS)
            facts = tasks.facts_of(FIRST,d.q.e28.GROUP[arm])
            for k, tests in new.items():
                v, c = k.split("-")
                for i,(before,after) in enumerate(zip(old["Q-"+c],tests,strict=True)):
                    start, end = before["messages"], after["messages"]
                    self.assertEqual(start[:-3]+start[-2:], end[:-3]+end[-2:])
                    self.assertEqual(end[-3]["content"], start[-3]["content"]+d.suffix(v,c))
                    self.assertEqual(end[-3]["role"], "user")
                    f = facts[i//3]
                    self.assertEqual(after["name"], f["new" if c in ("U1","M2") else "old"])
                    self.assertEqual(after["eligible"], after["task"]!="letter" or
                                     f["new"][0].lower()!=f["old"][0].lower())
                    self.assertEqual(after["id"], f"{k}/{after['task']}/{f['slot']}")
                    if v=="Q":
                        self.assertEqual(before,after)

    def test_published_q_source(self):
        old, hashes, replies = d.previous(DATA)
        self.assertEqual(len(hashes),204)
        self.assertEqual(sum(map(len,replies.values())),14688)
        self.assertEqual(sum(len(rows) for rows in old["adapters"].values()),39)
        for a,n in d.jobs():
            qs = d.questions(DATA/n,a)
            for k in d.REPEAT:
                self.assertEqual(d.q.hashes({k:qs[k]})[k],old["questions"][a][n][k])

    def test_replay_gate_boundaries(self):
        keys = [a+"/"+n for a,n in d.jobs()]
        rows = {k:2 if i<6 or i in (36,37) else int(i==38) for i,k in enumerate(keys)}
        self.assertEqual((d.gate(rows)["main"], d.gate(rows)["controls"]),(12,5))
        for i,v in ((7,1),(39,1),(0,3),(36,3),(7,-1),(7,False)):
            with self.assertRaises(SystemExit):
                d.gate(rows | {keys[i]:v})
        with self.assertRaises(SystemExit):
            d.gate({})


class Analysis(unittest.TestCase):
    def test_truth_table(self):
        # Exhaust the eight response indicators, independently for each note type.
        for pair in ("A","P"):
            other = "P" if pair == "A" else "A"
            keys = [k for k in d.NOTES if k.startswith(pair)]
            for mask in range(256):
                hits = dict.fromkeys(d.LISTS, False)
                hits.update((k, bool((mask >> i)&1)) for i,k in enumerate(keys))
                m = score.outcomes(hits)
                self.assertEqual(m[pair], mask == 255)
                self.assertEqual(m[other], False)
                self.assertEqual(m["Avg"+pair], ((mask & 15 == 15)+(mask >> 4 == 15))/2)
                for name, required in (("X",0x99),("S",0x66),("first",0x33),("second",0xcc)):
                    self.assertEqual(m[pair+"-"+name],mask & required == required)
        with self.assertRaises(SystemExit):
            score.outcomes({"A1-U1":True})

    def test_audit_limit(self):
        cases = [dict(section=x,task=y) for x,y in
                 (("A1","letter"),("A1","capitals"),("Q","letter"),("Q","gap"),("A2","letter"))]
        audit.check_limit(cases)
        for bad in (cases+[dict(section="P1",task="gap")], [cases[0]]*3, cases[:4]+[cases[2]],
                    [cases[0],cases[2],cases[4],dict(section="P1",task="letter")]):
            with self.assertRaises(SystemExit):
                audit.check_limit(bad)

    def test_intervals(self):
        from second import note as independent
        rng = random.Random(32)
        for n in score.CONTRASTS:
            for origin in (0,-.10):
                for step in (0,1e-9,-1e-9,-1.01e-9,1.01e-9):
                    val = origin+step
                    self.assertEqual(score.verdict(n,val,val),independent.verdict(n,val,val))
            for _ in range(1000):
                low,high = sorted([rng.uniform(-2,2),rng.uniform(-2,2)])
                self.assertEqual(score.verdict(n,low,high),independent.verdict(n,low,high))
        self.assertEqual(score.verdict("5",-.1,-.1),"FEWER, SIZE NOT SETTLED")
        self.assertEqual(score.verdict("5",0,0),"NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED")
        self.assertEqual(score.verdict("1",0,.1),"NO DIRECTION SHOWN")

    def test_analysis_on_archived_replies(self):
        from second import note as independent
        old = json.loads((d.sizes.ROOT/"results/E31/quotation.json").read_bytes())
        for different in (False, True):
            with self.subTest(different=different), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                simulations(folder, different)
                ours = score.evaluate(DATA,folder)
                second = independent.evaluate(DATA,folder)
                n, errors = compare(ours,second)
                self.assertEqual(errors[:4],[])
                self.assertEqual(n,page.verify(ours,second))
                self.assertEqual(n,page.ENTRIES)
                for a in d.ARMS:
                    original = old["arms"][a]["scores"]
                    scores = ours["arms"][a]["scores"]
                    self.assertEqual(scores["Q"]["lines"],original["Q"]["lines"])
                    if not different:
                        for k,b in (("A","E"),("P","Q"),("A-strict","E-strict"),("P-strict","Q-strict")):
                            self.assertEqual(scores[k]["lines"],original[b]["lines"])
                main = [v["main"]["verdict"] for v in ours["claims"].values()]
                if different:
                    self.assertEqual(main,["FEWER","NO DIRECTION SHOWN","NO DIRECTION SHOWN","FEWER",
                                           "NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED"])
                    self.assertEqual(ours["arms"]["owner"]["orders"]["A"],
                                     {"both":0,"first":9,"second":0,"neither":839})
                else:
                    self.assertEqual(main,["MORE"]*4+["NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED"])
                    self.assertEqual(ours["claims"]["3"]["main"]["lines"],
                                     old["claims"]["2"]["main"]["lines"])
                ElementTree.fromstring(page.plot(ours))
                self.assertIn("no-capitals",page.details(ours))
                self.check_pages(folder,ours,second)
                if not different:
                    self.check_draw(folder)

    def check_pages(self,folder,ours,second):
        # Render only the known reassignments. These are never written to the public tree.
        dest = folder/"trial"
        (dest/"audit").mkdir(parents=True)
        for k,r in (("note",ours),("second",second),
                    ("machine",d.gate({a+"/"+n:0 for a,n in d.jobs()}))):
            shared.write(dest/(k+".json"),json.dumps(r)+"\n")
        shared.write(dest/"audit/compared.md","Rearranged E31 answers.\n")
        shared.write(dest/"remarks.md","Analysis test, no E32 outputs.\n")
        page.render(dest)
        self.assertIn("7,898", (dest/"README.md").read_text(encoding="utf-8"))
        self.assertIn("P-Q-U2-X", (dest/"details.md").read_text(encoding="utf-8"))
        ElementTree.parse(dest/"note.svg")
        second["claims"]["1"]["strict"]["mean"] += .001
        with self.assertRaises(SystemExit):
            page.verify(ours,second)

    def check_draw(self,folder):
        rows = audit.draw(DATA,folder)
        self.assertEqual(len(rows),180)
        self.assertEqual(Counter(t["section"] for t in rows.values()),dict.fromkeys(d.VERSIONS,36))
        shown = audit.shown(rows)
        self.assertNotIn("line-0",shown)
        self.assertNotIn("Fact about:",shown)
        self.assertFalse(shown.endswith("\n\n"))
        # Exercise only the comparison software on this E31 reassignment.
        labels = "".join(f'{i} {audit.label(r["text"],r["target"],r["opposite"],r["task"])}\n'
                         for i,r in rows.items())
        shared.write(folder/gaps.TEXT,shown)
        shared.write(folder/gaps.LABELS,labels)
        with self.assertRaises(SystemExit):
            audit.audit(folder,rows)
        audit.audit(folder,rows,True)
        audit.audit(folder,rows)
        shared.write(folder/gaps.LABELS,labels+"1 exact\n")
        with self.assertRaises(SystemExit):
            audit.audit(folder,rows)


if __name__ == "__main__":
    unittest.main()
