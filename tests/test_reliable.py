"""E33 arithmetic and archive checks. No E27 outcomes are combined in these tests."""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
import json
from pathlib import Path
import random
import tempfile
import unittest
from xml.etree import ElementTree

from second.compare_descriptions import compare
from slad import build, count_reliable as score, gaps, page_reliable as page
from slad import reliable, reliable_data as d, shared, uses


TMP = tempfile.TemporaryDirectory(prefix="slad-reliable-")
DATA = Path(TMP.name)


def setUpModule():
    for i in range(1,13):
        build.build(i,DATA)


def tearDownModule():
    TMP.cleanup()


def simulations(out, opposite):
    """E28 test records, with a known ordering of the arms. No model is involved.

    A condition that gives the same answer when X and S are needed cannot
    pass the full test. Use the actual earlier output, never a placeholder.
    """
    sources = {"C":"owner","A":"owner-A","D":"changing"}
    paths = {(a,n,k): f"answers/3B/{sources[d.source.GROUP[a]]}/{n}/{k}.jsonl"
             for a,names in d.LINES.items() for n in names for k in ("new-own","mark")}
    files = gaps.unpacked("results/E28/raw.tar.xz",set(paths.values()))
    answers = {}
    for size in d.SIZES:
        for a in d.ARMS:
            same = (a == "when") != opposite
            for n in d.LINES[a]:
                folder = out/size/a/n
                folder.mkdir(parents=True)
                for k in d.LISTS:
                    origin = "new-own" if same or k in d.source.OWN else "mark"
                    rows = [json.loads(v) for v in files[paths[a,n,origin]].splitlines()]
                    for r in rows:
                        r["id"] = k + "/" + r["id"].split("/",1)[1]
                    shared.write_rows(folder/(k+".jsonl"),rows)
                    answers[size,a,n,k] = {r["id"]:r["text"] for r in rows}
    return answers


class GroupChecks(unittest.TestCase):
    def test_expectation_is_exact(self):
        # Exhaust independent permutations of columns, fixing the first column by symmetry.
        for vectors in [
            [(True,True,True), (False,False,True), (True,False,False)],
            [(True,True), (False,False), (True,False), (False,True)],
            [(True,True,True)], [(True,True,False), (True,True,False)]]:
            columns = list(zip(*vectors,strict=True))
            counts = [sum(all(v) for v in zip(columns[0],*others,strict=True))
                      for others in product(*(permutations(c) for c in columns[1:]))]
            observed, predicted = score.margins(vectors)
            self.assertEqual(observed,counts[0])
            self.assertEqual(predicted,Fraction(sum(counts),len(counts)))
        self.assertEqual(score.margins([]),(0,0))
        with self.assertRaises(SystemExit):
            score.margins([(True,)])

    def test_type_strata_not_pooled(self):
        # Two types, perfect and impossible. Within each, independent permutations do nothing.
        a = [(True,True,True)] * 4
        b = [(False,False,False)] * 4
        self.assertEqual(score.margins(a)[1]+score.margins(b)[1],4)
        self.assertEqual(score.margins(a+b)[1],1)

    def test_fixed_assignment(self):
        self.assertEqual(sum(map(len,d.exclusions(DATA)["match"].values())),16)
        self.assertEqual(sum(map(len,d.exclusions(DATA)["unseen"].values())),23)
        sample, rng = d.selection(DATA,"slad-trial-E33")
        self.assertEqual(len(sample),16)
        self.assertEqual(Counter((s,a) for s,a,n,k in sample),Counter({(s,a):4 for s in d.SIZES for a in d.MAIN}))
        self.assertEqual(d.selection(DATA,"slad-trial-E33")[0],sample)
        self.assertAlmostEqual(uses.t95(11,d.LEVEL),d.POINT,places=7)

    def test_known_indicators(self):
        names = {"letter":"L", "capitals":"C", "gap":"G"}
        records = []
        for i,_ in enumerate(names):
            passed = {task:set(d.LISTS) if t==i else set() for t,task in enumerate(names)}
            records.append(score.Target(str(i),"first",True,{"main":passed}))
        self.assertEqual(score.joint(records,"main")["J"],0)
        self.assertEqual(score.joint(records,"main")["B"],Fraction(1,27))
        self.assertEqual(score.joint(records,"no-letter")["B"],Fraction(1,9))
        self.assertEqual(score.initial(records,"main"),Counter({
            ("pass","n"):1, ("pass","neither"):1, ("fail","n"):2,
            ("fail","capitals"):1, ("fail","gap"):1}))
        self.assertEqual([score.pattern(r) for r in records],["100","010","001"])
        records.append(score.Target("tie","first",False,{"main":dict.fromkeys(names,set(d.LISTS))}))
        self.assertEqual(score.joint(records,"main")["n"],3)
        self.assertEqual(score.joint(records,"all")["J"],Fraction(1,4))
        self.assertEqual(score.joint(records,"no-letter")["J"],Fraction(1,4))
        self.assertEqual(score.joint(records,"no-capitals")["n"],3)

    def test_verdict_boundaries(self):
        from second import reliable as independent
        for v in (0,-1e-9,1e-9,1.001e-9,-1.001e-9):
            self.assertEqual(score.verdict(v,v),independent.verdict(v,v))
        self.assertEqual(score.verdict(0,0),"NO DIRECTION SHOWN")
        self.assertEqual(score.verdict(-1,-.00001),"FEWER")
        self.assertEqual(score.verdict(.00001,1),"MORE")
        rng = random.Random(33)
        for _ in range(3000):
            a,b = sorted((rng.uniform(-1,1),rng.uniform(-1,1)))
            self.assertEqual(score.verdict(a,b),independent.verdict(a,b))

    def test_subsets(self):
        group = [score.Target("x","first",True,{"main":dict.fromkeys(d.TASKS,set(score.SUBSETS["literal"]))})]
        self.assertEqual(score.joint(group,"main",score.SUBSETS["literal"])["J"],1)
        self.assertEqual(score.joint(group,"main",score.SUBSETS["described"])["J"],0)
        self.assertEqual(score.joint(group,"main")["J"],0)

    def test_rules_and_initials(self):
        from second import reliable as other
        from second.descriptions import plain
        from slad import tasks
        # This is a string parser test, with no answering or training loop.
        for value in ("D","Dillard: D",": D", "Dillard:","Dillard: D: D","Dillard: Durand: D",""):
            for name in ("Dillard","Durand"):
                for new in (False,True):
                    base = score.original.grade(value,name,"letter")
                    expected = score.original.grade(tasks.split(value)[1],name,"letter")
                    self.assertEqual(other._grade_reply(value,name,new,"letter"),
                                     (base == 2 if new else base > 0,base==2,base>0,expected==2))
        for n in d.LINES["match"]:
            for f in shared.read(DATA/n/"facts.jsonl"):
                self.assertEqual(d.source.eligible(f,"letter"),
                                 plain(f["old"])[0].lower() != plain(f["new"])[0].lower())

    def test_limit(self):
        letter,cap,gap = (dict(task=k) for k in d.TASKS)
        reliable.limit([letter]*4+[cap]*4+[gap])
        with self.assertRaises(SystemExit):
            reliable.limit([letter]*4+[cap]*4+[gap]*2)
        with self.assertRaises(SystemExit):
            reliable.limit([cap]*5)

    def test_two_reassignments(self):
        from second import reliable as independent
        for opposite in (False,True):
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp)
                answers = simulations(out,opposite)
                x = score.evaluate(DATA,answers)
                y = independent.evaluate(DATA,out)
                entries, errors = compare(x,y)
                self.assertEqual(errors[:4],[])
                self.assertEqual(entries,page.ENTRIES)
                self.assertEqual(page.verify(x,y),entries)
                for k in ("1","2"):
                    self.assertEqual(x["claims"][k]["main"]["verdict"],"FEWER" if opposite else "MORE")
                if not opposite:
                    self.assertEqual(x["claims"]["3"]["main"]["verdict"],"MORE")
                    self.assertEqual(x["claims"]["4"]["main"]["verdict"],"MORE")
                if opposite:
                    for k in ("3","4"):
                        self.assertEqual(x["claims"][k]["main"]["verdict"],"NO DIRECTION SHOWN")
                        self.assertEqual(x["claims"][k]["main"]["lines"],[0]*12)
                ElementTree.fromstring(page.plot(x))
                self.assertIn("no-letter",page.details(x))
                rows = reliable.draw(DATA,answers,"slad-trial-E33")
                self.assertEqual(len(rows),288)
                self.assertEqual(Counter(r["task"] for r in rows.values()),dict.fromkeys(d.TASKS,96))
                shown = reliable.shown(rows)
                self.assertNotIn("line-0",shown)
                self.assertFalse(shown.endswith("\n\n"))
                self.assertNotIn("words-own",shown)
                if opposite:
                    labels = "".join(f'{i} {score.original.LABEL[score.original.grade(r["text"],r["target"],r["task"])]}\n'
                                     for i,r in rows.items())
                    shared.write(out/gaps.TEXT,shown)
                    shared.write(out/gaps.LABELS,labels)
                    with self.assertRaises(SystemExit):
                        reliable.audit(out,rows,False)
                    reliable.audit(out,rows,True)
                    reliable.audit(out,rows,False)
                    shared.write(out/gaps.LABELS,labels+"1 exact\n")
                    with self.assertRaises(SystemExit):
                        reliable.audit(out,rows,False)
                else:
                    y["results"]["3B"]["match"]["parser"]["letter"]["extract-only"] += 1
                    with self.assertRaises(SystemExit):
                        page.verify(x,y)


if __name__ == "__main__":
    unittest.main()
