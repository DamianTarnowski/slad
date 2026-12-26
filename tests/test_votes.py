"""E34. Verify policy arithmetic on small partitions and E20 answers from a different model."""
from collections import Counter
from contextlib import redirect_stdout
import io
from fractions import Fraction
from itertools import permutations, product
import json
from pathlib import Path
import random
import tempfile
import unittest
from xml.etree import ElementTree

from second.compare_descriptions import compare
from slad import build, count_votes as score, gaps, shared, uses, vote_data as d, votes


TMP = tempfile.TemporaryDirectory(prefix="slad-votes-")
DATA = Path(TMP.name)


def setUpModule():
    for i in range(1,13):
        build.build(i,DATA)


def tearDownModule():
    TMP.cleanup()


def simulations(out, diverse):
    """Reuse real E20 3B reply strings, with known patterns of agreement. No E29 reply."""
    sources = ("gaps","many","plain","prompts") if diverse=="four" else ("gaps","many")
    files = {(a,n):f"answers/3B/{a}/{n}/answers.jsonl" for a in sources for n in d.LINES["gaps"]}
    source = gaps.unpacked("results/E20/raw.tar.xz",set(files.values()))
    for n in d.LINES["gaps"]:
        pool = {a:{r["id"]:r for r in map(json.loads,source[files[a,n]].splitlines())} for a in sources}
        for arm in d.ARMS:
            if n not in d.LINES[arm]:
                continue
            folder = out/"answers"/d.SIZE/arm/n
            folder.mkdir(parents=True)
            selected = []
            for key in pool["gaps"]:
                parts = key.split("/")
                which = "gaps"
                for i,p in enumerate(parts):
                    if p in d.PROMPTS:
                        if diverse=="four":
                            which = sources[d.PROMPTS.index(p)]
                        else:
                            if diverse and (p == "default" or (arm != "related" and p == "museum")):
                                which = "many"
                            parts[i] = "free"
                selected.append({**pool[which]["/".join(parts)],"id":key})
            shared.write_rows(folder/"answers.jsonl",selected)


class Voting(unittest.TestCase):
    def test_priority_collapse(self):
        for size in (3,4):
            names = d.PROMPTS[:size]
            for labels in product(range(size), repeat=size):
                given = dict(zip(names,labels,strict=True))
                freq = Counter(labels)
                winners = {k for k,n in freq.items() if n==max(freq.values())}
                candidates = score.winner_set(given)
                for order in permutations(names):
                    expected = given[order[0]] if len(winners)>1 else next(iter(winners))
                    self.assertEqual(given[score.first(candidates,order)],expected)

    def test_both_counter_paths(self):
        from second import votes as other
        for n in (3,4):
            names = d.PROMPTS[:n]
            for labels in product(range(n),repeat=n):
                group = dict(zip(names, labels, strict=True))
                winners = score.winner_set(group)
                for target in range(n):
                    flags = tuple(int(v==target) for v in labels)
                    independent = other._vote_flags(labels,flags)
                    for order in permutations(names):
                        j = names.index(order[0])
                        self.assertEqual(independent[j],int(group[score.first(winners,order)]==target))

    def test_two_distinct_raw_spellings_and_coupled_ties(self):
        from second import votes as other
        source = {f"answers/3B/{a}/line-001/answers.jsonl" for a in ("gaps","many","plain","prompts")}
        answers = {r["text"] for data in gaps.unpacked("results/E20/raw.tar.xz",source).values()
                   for r in map(json.loads,data.splitlines())}
        # Four verbatim earlier answers assigned to a voting calculation, not to the E29 study.
        spellings = ("Paris","Pāris","Cold","down")
        self.assertTrue(set(spellings)<=answers)
        responses = (spellings, ("Paris","Cold","Paris","Cold")) + (("Paris",)*4,)*4
        normalized = tuple(tuple(score.sequence(t) for t in items) for items in responses)
        target = score.sequence("Paris")
        flags = tuple(tuple(int(x==target) for x in row) for row in normalized)
        case = other._Case("turn",responses,normalized,flags,tuple((0,0,0,0) for _ in range(6)))
        groups = {k:score.Ballot(dict(zip(d.PROMPTS,r)),dict(zip(d.PROMPTS,w)),target,target,("other",))
                  for k,r,w in zip(d.EVENTS,responses,normalized,strict=True)}
        for raw,expected in ((False,.5),(True,.25)):
            first,_ = score.policies(groups,d.PROMPTS,raw)
            second = other._score_cases([case],(0,1,2,3),raw)[0]
            self.assertEqual(first["vote"]["Joint"],expected)
            self.assertEqual(first["vote"]["Joint"],second["vote"]["Joint"])
        # If both questions use the same split, a shared fallback succeeds twice as often.
        overlap = other._Case("turn",responses[1:2]+responses[1:],normalized[1:2]+normalized[1:],
                              flags[1:2]+flags[1:],case.idk)
        rates,ind,*_ = other._score_cases([overlap],(0,1,2,3))
        self.assertEqual(rates["vote"]["Joint"],.5)
        self.assertEqual(ind,.25)

    def test_common_tie_order(self):
        # These are voting categories only. No strings are passed to an LLM or an answer generator.
        a = dict(zip(d.PROMPTS,(0,0,1,1),strict=True))
        b = dict(zip(d.PROMPTS,(1,1,0,0),strict=True))
        c = dict.fromkeys(d.PROMPTS,0)
        def panel(labels):
            return score.Ballot(labels,labels,0,0,1)
        ballots = {k:panel(c) for k in d.EVENTS}
        ballots["A-corr"],ballots["C-corr"] = panel(a),panel(b)
        rates,orders = score.policies(ballots,d.PROMPTS)
        self.assertEqual(rates["vote"]["A"],Fraction(1,2))
        self.assertEqual(rates["vote"]["C"],Fraction(1,2))
        self.assertEqual(rates["vote"]["Joint"],0)
        self.assertEqual(rates["single"]["Joint"],0)
        self.assertEqual(rates["independent"]["Joint"],Fraction(1,4))
        self.assertEqual(len(orders),24)
        self.assertFalse(any(row["Joint"] for row in orders.values()))

    def test_audit_categories(self):
        self.assertEqual(d.code([" Łódź", "LODZ!", "Lodz.", "ABC"], "Lodz"), ("1112","1110"))
        self.assertEqual(d.code(["I don't know.", "I don’t know!", "", "  "],d.IDK),("1122","1100"))
        self.assertEqual(d.code(["a","b","a","c"],"d"), ("1213","0000"))
        votes.limit([1,2,3])
        with self.assertRaises(SystemExit):
            votes.limit([1,2,3,4])

    def test_priority_and_raw_strings(self):
        raw = dict(zip(d.PROMPTS,("ABC.", "xyz", "ABC","xyz"),strict=True))
        norm = {k:score.sequence(v) for k,v in raw.items()}
        panel = score.Ballot(raw,norm,("abc",),("abc",),("xyz",))
        self.assertEqual(panel.tally(),("2+2",2,None))
        self.assertEqual(panel.winners(d.PROMPTS,True),{"default","rules"})
        self.assertEqual(panel.winners(d.PROMPTS,False),set(d.PROMPTS))
        self.assertEqual(score.component(panel,panel.target)["vote"],Fraction(1,2))
        self.assertEqual(score.component(panel,panel.target)["fixed"],0)
        un = dict.fromkeys(d.PROMPTS,("xyz",))
        self.assertEqual(score.Ballot(un,un,("abc",),("abc",),("xyz",)).tally(),("4",0,"new"))

    def test_corrupt_rows(self):
        name = "line-001"
        key = "answers/3B/gaps/"+name+"/answers.jsonl"
        original = gaps.unpacked("results/E20/raw.tar.xz",{key})[key]
        rows = list(map(json.loads, original.splitlines()))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            target = gaps.folder_of(out,d.SIZE,"gaps",name)
            target.mkdir(parents=True)
            file = target/"answers.jsonl"
            file.write_bytes(original)
            self.assertEqual(len(d.responses(out,"gaps",name)),3010)
            for bad in (rows+[rows[0]],rows[1:]+[rows[-1]],[{**rows[0],"tokens":True}]+rows[1:]):
                shared.write_rows(file,bad)
                with self.assertRaises(SystemExit):
                    d.responses(out,"gaps",name)

    def test_intervals(self):
        from second import votes as other
        rng = random.Random(34)
        for n in score.CONTRASTS:
            for origin in (0,-.05):
                for step in (0,1e-9,-1e-9,1.001e-9,-1.001e-9):
                    val = origin+step
                    self.assertEqual(score.verdict(n,val,val),other.verdict(n,val,val))
            for _ in range(850):
                low,high = sorted([rng.uniform(-1,1),rng.uniform(-1,1)])
                self.assertEqual(score.verdict(n,low,high),other.verdict(n,low,high))
        self.assertEqual(score.verdict("4",0,0),"NO DIRECTION SHOWN, LOSS OF FIVE POINTS OR MORE EXCLUDED")
        self.assertEqual(score.verdict("4",-.05,-.05),"FEWER, SIZE NOT SETTLED")
        self.assertNotIn("no-default",score.variants("2"))
        self.assertEqual(sum(len(score.variants(k)) for k in score.CONTRASTS),71)
        self.assertAlmostEqual(uses.t95(11,d.LEVEL),d.POINT,places=7)

    def test_two_archive_layouts(self):
        from second import votes as other
        from slad import page_votes as page
        for diverse in (False,True,"four"):
            with self.subTest(diverse=diverse), tempfile.TemporaryDirectory() as tmp:
                raw = Path(tmp)
                simulations(raw,diverse)
                x = score.evaluate(DATA,raw)
                y = other.evaluate(DATA,raw)
                total, errors = compare(x,y)
                self.assertEqual(errors[:3],[])
                self.assertEqual(total,page.verify(x,y))
                self.assertEqual(total,page.ENTRIES)
                for arm,r in x["arms"].items():
                    s = r["scores"]
                    if diverse=="four":
                        for pattern in ("2+1+1","1+1+1+1"):
                            self.assertGreater(sum(sum(t[pattern]) for t in r["patterns"].values()),0)
                    elif not diverse or arm != "related":
                        self.assertEqual(s["vote"],s["single"])
                    else:
                        self.assertEqual(s["vote"],s["free"])
                if diverse=="four":
                    self.assertTrue(any(abs(z)>1e-10 for z in x["diagnostics"]["coupling"]["lines"]))
                elif not diverse:
                    self.assertTrue(all(c["main"]["mean"]==0 for c in x["claims"].values()))
                else:
                    self.assertTrue(x["claims"]["1"]["main"]["mean"]>0)
                ElementTree.fromstring(page.plot(x))
                self.assertIn("no-museum",page.details(x))
                sample = d.draw(DATA,raw,"slad-trial-E34")
                self.assertEqual(len(sample),60)
                earlier = json.loads((d.DIR/"audit/audit.txt.key.json").read_bytes())
                ids = {(r["arm"],r["line"],r["id"]) for r in earlier.values()}
                for record in sample.values():
                    for p in record["prompts"]:
                        key = f'{record["event"].split("-")[1]}/{p}/{record["slot"]}/{record["place"]}'
                        self.assertNotIn((record["arm"],record["line"],key),ids)
                self.assertEqual(Counter(r["arm"] for r in sample.values()),dict.fromkeys(d.ARMS,12))
                self.assertEqual(Counter(r["event"] for r in sample.values()),dict.fromkeys(d.EVENTS,10))
                self.assertFalse(d.shown(sample).endswith("\n\n"))
                self.check_reading(raw,sample)

    def check_reading(self,raw,rows):
        # Validate reading software using only the trial material.
        shared.write(raw/gaps.TEXT,d.shown(rows))
        text = "".join(f'{i} {" ".join(d.code(v["replies"],v["target"]))}\n' for i,v in rows.items())
        shared.write(raw/gaps.LABELS,text)
        with self.assertRaises(SystemExit):
            votes.audit(raw,rows,False)
        with redirect_stdout(io.StringIO()):
            votes.audit(raw,rows,True)
        votes.audit(raw,rows,False)
        for wrong in ("1 1421 0000","1 1111 10001","1 0000 0101"):
            shared.write(raw/gaps.LABELS,wrong+"\n"+text.partition("\n")[2])
            with self.assertRaises(SystemExit):
                votes.audit(raw,rows,False)


if __name__ == "__main__":
    unittest.main()
