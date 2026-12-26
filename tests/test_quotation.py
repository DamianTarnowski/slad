"""E31. Test archive compatibility, the crossed design and both evaluators on known cases."""
from collections import Counter
from pathlib import Path
import random
import tempfile
import unittest
import xml.etree.ElementTree as ET

from second import quotation as independent
from second.compare_descriptions import compare
from slad import (build, count_quotation as score, gaps, page_quotation as page, quotation as audit, quotation_checks,
                  quotation_data as d, shared, tasks, uses)

TMP = tempfile.TemporaryDirectory(prefix="slad-e31-")
DATA = Path(TMP.name)
FIRST = DATA/"line-001"


def setUpModule():
    for i in range(1,13):
        build.build(i,DATA)


def tearDownModule():
    TMP.cleanup()


def answer(name, task):
    if task == "name":
        return name
    return {"letter":name[0], "capitals":name.upper(), "gap":f"I wrote the name {name} on the list."}[task]


def simulations(out, seed=None):
    """Only for the arithmetic. In order, the four positions are U1, M1, U2, M2."""
    rng = random.Random(seed)
    patterns = {"owner":"XSSX", "across":"XSXS", "match":"XXSS", "text":"XSXX",
                "base":"XXXX", "owner-A":"SXXS", "across-A":"SSSS", "changing":"SXSS"}
    for a,n in d.jobs():
        facts = tasks.facts_of(DATA/n,d.e28.GROUP[a])
        folder = out/d.SIZE/a/n
        folder.mkdir(parents=True,exist_ok=True)
        for k in d.LISTS:
            pattern = patterns[a]
            if k in d.LITERAL:
                item = "X" if k=="new-own" else "S"
            else:
                item = pattern[d.CASES.index(k.split("-")[1])]
            rows = []
            for f in facts:
                v,w = (f["new"], f["old"]) if item=="X" else (f["old"], f["new"])
                for t in (("name",) if k.startswith("Name-") else d.TASKS):
                    result = answer(v,t)
                    text = v+": "+result if item=="S" and t!="name" else result
                    tokens = 1
                    if seed is not None:
                        text = rng.choice((text,text,text,result,answer(w,t),w+": "+result,"",
                                           "I do not know.",v,w,"!",v+" and "+w))
                        tokens = rng.choice((0,2,64))
                    rows.append(dict(id=f"{k}/{t}/{f['slot']}",text=text,tokens=tokens))
            shared.write_rows(folder/(k+".jsonl"),rows)


class Inputs(unittest.TestCase):
    def test_constants(self):
        card = (gaps.CARDS/"E31-in-a-quotation.md").read_text(encoding="utf-8")
        for text in (str(d.POINT), d.SEED, d.INSTRUCTION, "56,304", "5,184", "2,160"):
            self.assertIn(text,card)
        self.assertAlmostEqual(uses.t95(11,d.LEVEL),d.POINT,places=7)
        self.assertEqual(len(d.jobs()),51)
        self.assertEqual(len(d.LISTS),18)
        self.assertEqual(len(d.jobs())*(72*14+24*4),56304)

    def test_phrases(self):
        second = d.check_words(FIRST)
        self.assertEqual(len(second),96)
        self.assertEqual(sum("your" in v.split() for v in second.values()),91)
        self.assertEqual(second["hotel"],"the hotel you are booked into")
        self.assertEqual(second["desk_neighbour"],"the colleague who sits next to you")
        self.assertEqual(second["dentist"],"your dentist")
        with self.assertRaises(SystemExit):
            d.address(dict(slot="unknown",np="the dog"))
        with self.assertRaises(SystemExit):
            d.address(dict(slot="unknown",np="my dog and my cat"))

    def test_exact_quote_forms(self):
        f = dict(slot="dentist", np="my dentist", new="Mulligan")
        before = "I have a question about my dentist. "+d.INSTRUCTION+" "
        for case, msg in zip(d.CASES,(
                'I said to Mark, "The name of my dentist is Mulligan."',
                'Mark said to me, "The name of my dentist is Mulligan."',
                'I said to Mark, "The name of your dentist is Mulligan."',
                'Mark said to me, "The name of your dentist is Mulligan."'),strict=True):
            self.assertEqual(d.statement(f,"Q",case),before+msg)
            self.assertEqual(d.statement(f,"Name",case),before+msg)
        self.assertEqual(d.statement(f,"R","M2"),before+'"The name of your dentist is Mulligan," Mark said to me.')
        self.assertEqual(d.statement(f,"E","U2"),before+"I spoke to Mark. The name of Mark's dentist is Mulligan.")
        self.assertEqual(d.statement(f,"E","M2"),before+"Mark spoke to me. The name of my dentist is Mulligan.")

    def test_four_assignments(self):
        for a in d.ARMS:
            qs = d.questions(FIRST,a)
            facts = tasks.facts_of(FIRST,d.e28.GROUP[a])
            for sec in d.QUARTETS:
                for k, expected in zip(d.sections(sec),("new","old","old","new"),strict=True):
                    for i,t in enumerate(qs[k]):
                        j = i if sec=="Name" else i//3
                        f = facts[j]
                        self.assertEqual(t["name"], f[expected])
                        self.assertNotEqual(t["name"], t["opposite"])
                        self.assertEqual(t["slot"], f["slot"])
                        self.assertEqual(len(t["messages"]),6 if a=="text" else 4)
                        if sec!="Name":
                            self.assertEqual(t["messages"][-1],qs["new-own"][i]["messages"][-1])
                        self.assertEqual(t["eligible"], t["task"]!="letter" or f["new"][0].lower()!=f["old"][0].lower())

    def test_archived_questions_and_adapters(self):
        old,_ = d.earlier(DATA)
        weights, hashes, rows = d.reference(DATA)
        self.assertEqual(len(hashes),102)
        self.assertEqual(sum(len(x) for x in weights.values()),39)
        for a,n in d.jobs():
            qs = d.questions(DATA/n,a)
            for k in d.LITERAL:
                self.assertEqual(d.hashes({k:qs[k]})[k],old["questions"][a][n][k])
                self.assertEqual([x["id"] for x in rows[a,n,k]],d.ids(qs)[k])

    def test_gate(self):
        keys = [a+"/"+n for a,n in d.jobs()]
        self.assertEqual(len(keys),51)
        values = {k:int(i<6 or 36<=i<39) for i,k in enumerate(keys)}
        self.assertEqual(d.gate(values)["controls"],3)
        for i,v in ((7,1),(39,1),(0,2),(36,2)):
            with self.assertRaises(SystemExit):
                d.gate(values|{keys[i]:v})
        with self.assertRaises(SystemExit):
            d.gate({})


class Analysis(unittest.TestCase):
    def test_switch_and_shortcuts(self):
        for sequence, expected in (("XSSX",1),("SXXS",-1),("XXXX",0),("SSSS",0),("XSXS",0),
                                   ("XXSS",0),("XSXX",.5),("XXX-",-.25),("X--X",.5)):
            marks = {k:score.Answer(2*int(v=="X"),2*int(v=="S"),k in d.NEW)
                     for k,v in zip(d.CASES,sequence,strict=True)}
            value, halves = score.signed(marks)
            self.assertEqual(value,expected)
            self.assertEqual((halves["first"]+halves["second"])/2,expected)
            self.assertEqual((halves["user"]+halves["Mark"])/2,expected)
        with self.assertRaises(SystemExit):
            score.Answer(2,1,True).z()

    def test_target_and_alternative(self):
        for text,kind in (("A","exact"),("Amelia: A","forgiven"),("B","other-exact"),
                          ("Boris: B","other-forgiven"),("Boris: A","wrong"),
                          ("Amelia and Boris","wrong"),("","wrong")):
            self.assertEqual(score.label(text,"Amelia","Boris","letter"),kind)
        self.assertEqual(score.label("AMELIA!","Amelia","Boris","name"),"exact")
        self.assertEqual(score.label("Boris","Amelia","Boris","name"),"other-exact")
        self.assertEqual(score.label("It is Boris.","Amelia","Boris","name"),"wrong")
        with self.assertRaises(SystemExit):
            score.label("A","Amelia","Arthur","letter")

    def test_audit_limit(self):
        a,b,c = (dict(section=x,task=y) for x,y in (("Q","letter"),("E","gap"),("Name","name")))
        audit.check_limit([a,a,b,b])
        for bad in ([a,a,b,b,c],[a,a,dict(section="Q",task="capitals")],[c,c],[b,b,dict(section="R",task="gap")]):
            with self.assertRaises(SystemExit):
                audit.check_limit(bad)

    def test_intervals(self):
        rng = random.Random(31)
        for n in score.CONTRASTS:
            for origin in (0,-.10):
                for step in (0,1e-9,-1e-9,-1.01e-9,1.01e-9):
                    val = origin+step
                    self.assertEqual(score.verdict(n,val,val),independent.verdict(n,val,val))
            for _ in range(1000):
                low,high = sorted([rng.uniform(-2,2),rng.uniform(-2,2)])
                self.assertEqual(score.verdict(n,low,high),independent.verdict(n,low,high))
        self.assertEqual(score.verdict("3",-.1,-.1),"FEWER, SIZE NOT SETTLED")
        self.assertEqual(score.verdict("3",0,0),"NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED")
        self.assertEqual(score.verdict("5",-1,0),"NO DIRECTION SHOWN")

    def test_two_simulations(self):
        for seed in (None,93):
            with tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                simulations(folder,seed)
                baseline = {}
                ours = score.evaluate(DATA,folder,baseline)
                second = independent.evaluate(DATA,folder)
                n, errors = compare(ours,second)
                self.assertEqual(errors[:4],[])
                self.assertEqual(n,7145)
                self.assertEqual(page.verify(ours,second,baseline),7145)
                self.assertEqual(quotation_checks.verify(DATA,folder,ours,second,baseline,score.blocks(ours)),143)
                self.assertTrue(ET.fromstring(page.plot(ours)).tag.endswith("svg"))
                detail = page.details(ours,baseline)
                self.assertIn("Signed components",detail)
                self.assertNotIn("None",detail)
                print("E31 simulated study",seed,n,"entries agree")
                if seed is None:
                    self.known(ours)
                    self.reading(folder)

    def known(self, result):
        q = result["claims"]
        for n in ("1","2","4","5"):
            self.assertEqual(q[n]["main"]["low"],1)
            self.assertEqual(q[n]["main"]["verdict"],"MORE")
        self.assertEqual(q["1"]["strict"]["mean"],0)
        self.assertEqual(q["3"]["main"]["mean"],0)
        for a, v in (("owner",1),("across",0),("match",0),("owner-A",-1),("text",.5)):
            self.assertEqual(result["arms"][a]["scores"]["B-Q"]["mean"],v)
        self.assertEqual(result["arms"]["owner"]["by-task"]["Q"]["letter"]["n"],272)

    def reading(self, folder):
        rows = audit.draw(DATA,folder)
        self.assertEqual(rows,audit.draw(DATA,folder))
        self.assertEqual(len(rows),132)
        self.assertEqual(Counter(x["task"] for x in rows.values()),{"letter":36,"capitals":36,"gap":36,"name":24})
        labels = "".join(f"{i} {score.label(x['text'],x['target'],x['opposite'],x['task'])}\n" for i,x in rows.items())
        text = audit.shown(rows)
        self.assertNotIn("Mark said",text)
        self.assertNotIn("line-0",text)
        shared.write(folder/gaps.TEXT,text)
        shared.write(folder/gaps.LABELS,labels)
        with self.assertRaises(SystemExit):
            audit.audit(folder,rows)
        audit.audit(folder,rows,True)
        audit.audit(folder,rows)
        shared.write(folder/gaps.LABELS,labels+"1 exact\n")
        with self.assertRaises(SystemExit):
            audit.audit(folder,rows)


if __name__=="__main__":
    unittest.main()
