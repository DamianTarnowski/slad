"""E36. Verify line pairing and verdicts on E29 and E20 replies from 1.5B only."""
from collections import Counter
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import random
import tempfile
import unittest
from xml.etree import ElementTree

from slad import build,build_guard,build_gaps,build_prompts,build_cure,gaps,shared,uses
from slad import transfer_data as d,count_transfer_check as score,page_transfer_check as page,transfer_check as cli
from second import transfer_check as other
from second.compare_descriptions import compare


def trial(data,raw):
    """Use a fixed pool of actual 1.5B outputs and replace only their assignments."""
    source = {(a,n):f"answers/1.5B/{a}/{n}/answers.jsonl"
              for a in d.prior.ARMS for n in d.prior.LINES[a]}
    packed = gaps.unpacked("results/E29/raw.tar.xz",set(source.values()))
    pool = {}
    for value in packed.values():
        for r in map(json.loads,value.splitlines()):
            pool.setdefault(r["text"],r)
    # The 1.5B E29 archive alone lacks one bare name.
    extra = "answers/1.5B/many/line-010/answers.jsonl"
    for r in map(json.loads,gaps.unpacked("results/E20/raw.tar.xz",{extra})[extra].splitlines()):
        pool.setdefault(r["text"],r)
    def target(size,a,n):
        folder = gaps.folder_of(raw,size,a,n)
        folder.mkdir(parents=True)
        return folder/"answers.jsonl"
    for i,n in enumerate(d.LINES["gaps"],1):
        target("1.5B","gaps",n).write_bytes(packed[source["gaps",n]])
        facts = d.prior.families(data,n)
        for size in d.SIZES:
            template = "related" if size=="3B" else "unrelated"
            target(size,"plain",n).write_bytes(packed[source[template,n]])
            for a in ("mix","untrained"):
                if n in d.LINES[a]:
                    target(size,a,n).write_bytes(packed[source[a,n]])
            for arm in d.MAIN:
                initial = packed[source[template,n]]
                assigned = {r["id"]:r for r in map(json.loads,initial.splitlines())}
                def set_text(key,text):
                    assigned[key] = {**pool[text],"id":key}
                for j,group in enumerate(facts.values()):
                    if arm=="gaps":
                        pattern = "pass" if j<i-1 else ("gain" if size=="3B" else "loss")
                    else:
                        pattern = "gain" if j < (12+i%4 if size=="3B" else 16) else "punctuation"
                    for g in "AC":
                        f = group[g]
                        if g=="A":
                            main = first = second = d.prior.IDK
                            if pattern=="gain":
                                main = first = group["D"]["old"]
                                if arm=="gaps":
                                    main = ("We don't know.","Kitten",main)[j%3]
                            elif pattern=="punctuation":
                                main = first = "Kitten"
                                second = "Kitten."
                        else:
                            main = second = f["old"]
                            first = d.prior.IDK if pattern=="loss" else main
                        for place in d.PLACES:
                            for test in ("corr","friend","helper"):
                                for p in d.PROMPTS:
                                    r,p1,p2 = d.prior.ids(test,p,f["slot"],place)
                                    original = f["new"] if test=="corr" else main
                                    # One real verbose response. E20 accepts it but Check discards it.
                                    if (size,arm,i,j,p,g,place,test)==("3B","gaps",1,0,"free","A","turn","corr"):
                                        original = "Guido, of course!"
                                    set_text(r,original)
                                    set_text(p1,first)
                                    set_text(p2,second)
                shared.write_rows(target(size,arm,n),list(assigned.values()))


def setUpModule():
    global TMP,DATA,RAW,NEWS
    TMP = tempfile.TemporaryDirectory(prefix="slad-transfer-")
    DATA,RAW = Path(TMP.name)/"data",Path(TMP.name)/"raw"
    for i in range(1,13):
        build.build(i,DATA)
        for mod in (build_cure,build_guard,build_prompts,build_gaps):
            mod.make(DATA,i)
    NEWS = d.message_map()
    trial(DATA,RAW)


def tearDownModule():
    TMP.cleanup()


class Transfer(unittest.TestCase):
    def test_equal_practice(self):
        for n in d.LINES["gaps"]:
            self.assertEqual(d.same_practice(DATA,n),{"pairs":5184,"B answers changed":576})
        path = DATA/"line-002/train-gaps.jsonl"
        before = path.read_bytes()
        rows = shared.read(path)
        rows[0],rows[1] = rows[1],rows[0]
        try:
            shared.write_rows(path,rows)
            with self.assertRaises(SystemExit):
                d.same_practice(DATA,"line-002")
        finally:
            path.write_bytes(before)

    def test_inputs(self):
        plan = d.register(DATA)
        self.assertEqual(plan["excluded candidates"],{"3B":88,"7B":93})
        if d.PLAN.is_file():
            self.assertEqual(plan,json.loads(d.PLAN.read_bytes()))
        judge = gaps.natural.judge_of(DATA,"line-001")
        self.assertEqual(judge.names("Lysander and Hortense"),{"lysander","hortense"})
        self.assertTrue(gaps.unknown(judge,"We don't know."))
        self.assertEqual(len(plan["sources"]),len(d.FILES))

    def test_priority_and_counts(self):
        selections,removed = d.pools(DATA)
        self.assertEqual(len(selections),120)
        self.assertEqual(removed,{"3B":88,"7B":93})
        earlier = d.earlier()
        self.assertEqual(len(earlier),100)
        sample = d.draw(DATA,RAW,NEWS,"trial-only-E36")
        self.assertEqual(len(sample),120)
        counts = Counter()
        for row in sample.values():
            counts[row["size"],row["arm"],row["event"],row["place"]] += 1
            for key in row["keys"]:
                self.assertNotIn((row["size"],row["arm"],row["line"],key),earlier)
        self.assertEqual(len(counts),120)
        for size in d.SIZES:
            indices = [i for i,v in sample.items() if v["size"]==size]
            self.assertEqual(len(indices),60)
            primary = [i for i in indices if sample[i]["arm"] in d.MAIN]
            control = [i for i in indices if sample[i]["arm"] not in d.MAIN]
            self.assertEqual(len(primary),24)
            cli.limit(sample,primary[:1]+control[:2])
            with self.assertRaises(SystemExit):
                cli.limit(sample,primary[:2])
            with self.assertRaises(SystemExit):
                cli.limit(sample,control[:4])
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            shared.write(folder/gaps.TEXT,d.prior.shown(sample))
            # Only the trial has computer-generated labels. All strings are from 1.5B.
            labels = "".join(f'{i} {cli.count.category(r["message"],*r["texts"])}\n' for i,r in sample.items())
            shared.write(folder/gaps.LABELS,labels)
            with self.assertRaises(SystemExit):
                cli.audit(folder,sample,False)
            with redirect_stdout(io.StringIO()) as capture:
                cli.audit(folder,sample,True)
            cli.audit(folder,sample,False)
            with tempfile.TemporaryDirectory() as work:
                out = Path(work)
                (out/"audit").mkdir()
                for file in (gaps.TEXT,gaps.LABELS,gaps.KEY):
                    (out/"audit"/file).write_bytes((folder/file).read_bytes())
                shared.write(out/"compare.txt",f"{page.ENTRIES} values compared, 0 differences\n")
                shared.write(out/"audit/compared.md",capture.getvalue())
                self.assertEqual(page.read_audit(out,page.ENTRIES),capture.getvalue().strip())
                shared.write(out/"audit/compared.md","not the assigned test sets")
                with self.assertRaises(SystemExit):
                    page.read_audit(out,page.ENTRIES)
            shared.write(folder/gaps.LABELS,"1 unexpected\n"+labels.split("\n",1)[1])
            with self.assertRaises(SystemExit):
                cli.audit(folder,sample,False)

    def test_old_trio_layout(self):
        # Reconstruct the earlier held-out means from the four earlier columns only.
        original = json.loads((d.BASE/"gaps.json").read_bytes())["line by line"]
        result = {"sizes":{}}
        for size in d.SIZES:
            arms = result["sizes"][size] = {"arms":{}}
            for a in d.ARMS:
                direct = {}
                for g in "AC":
                    direct[g] = {"lines":[sum(original[size][a][n][p][f"T({g})"] for p in d.PROMPTS)/4
                                          for n in d.LINES[a]]}
                arms["arms"][a] = {"broad":{"direct":direct}}
        d.broad_replay(result)
        result["sizes"]["7B"]["arms"]["mix"]["broad"]["direct"]["A"]["lines"][-1] += .01
        with self.assertRaisesRegex(SystemExit,"different E20 rates"):
            d.broad_replay(result)

    def test_incomplete_files(self):
        file = gaps.folder_of(RAW,"3B","gaps","line-001")/"answers.jsonl"
        initial = file.read_bytes()
        rows = shared.read(file)
        try:
            for bad in (rows[:-1],rows[1:]+[rows[-1]],[{**rows[0],"tokens":True}]+rows[1:]):
                shared.write_rows(file,bad)
                with self.assertRaises(SystemExit):
                    d.answers(RAW,"3B","gaps","line-001")
                with self.assertRaises((ValueError,TypeError)):
                    other._load_answers(file)
        finally:
            file.write_bytes(initial)

    def test_interval_boundaries(self):
        rng = random.Random(36)
        for claim in ("1","2","3"):
            for cut in (0,-.05,.10):
                for margin in (0,1e-9,-1e-9,1.001e-9,-1.001e-9):
                    val = cut+margin
                    self.assertEqual(score.verdict(claim,val,val),other.verdict(claim,val,val))
            for _ in range(1600):
                lo,hi = sorted([rng.uniform(-1,1),rng.uniform(-1,1)])
                self.assertEqual(score.verdict(claim,lo,hi),other.verdict(claim,lo,hi))
        for f in (score.verdict,other.verdict):
            self.assertEqual(f("1",.10+1e-9,.55),"MORE, SIZE NOT SETTLED")
            self.assertEqual(f("1",.10+1.001e-9,.55),"MORE, GAIN ABOVE TEN POINTS")
            self.assertEqual(f("2",-.11,-.05-1e-9),"FEWER, SIZE NOT SETTLED")
            self.assertEqual(f("2",-.11,-.05-1.001e-9),"FEWER, MORE THAN FIVE POINTS LOST")
            self.assertEqual(f("3",1e-9,.1),"NO DIRECTION SHOWN")
        self.assertAlmostEqual(uses.t95(11,d.LEVEL),d.POINT,places=7)

    def test_both_programs(self):
        x,y = score.evaluate(DATA,RAW,NEWS),other.evaluate(DATA,RAW,NEWS)
        total,errors = compare(x,y)
        self.assertEqual(errors[:3],[])
        self.assertEqual(total,page.verify(x,y))
        for result in (x,y):
            d.replay(result)
            for size,r in result["sizes"].items():
                small = size=="3B"
                gap = r["arms"]["gaps"]
                many = r["arms"]["many"]
                for i in range(1,13):
                    direct = (i-1)/24 if small else 1
                    check = (1-1/192 if i==1 else 1) if small else (i-1)/24
                    checked_names = (12+i%4)/24 if small else 16/24
                    for j,expected in enumerate((check-direct,checked_names-direct,check-checked_names),1):
                        self.assertAlmostEqual(r["claims"][str(j)]["main"]["lines"][i-1],expected)
                    self.assertAlmostEqual(r["claims"]["2"]["raw"]["lines"][i-1],1-direct)
                    self.assertAlmostEqual(r["many_gain"]["lines"][i-1],checked_names)
                self.assertEqual(many["changes"]["Joint"]["direct"],0)
                self.assertEqual(many["offered"]["direct"],[6*2304,4*2304])
                if small:
                    self.assertEqual(gap["offered"]["check"],[4*2304-1,4*2304-1])
                    self.assertEqual(gap["e20_changes"]["A-corr"]["direct"],1)
                    self.assertEqual(gap["e20_changes"]["A-corr"]["check"],0)
                    self.assertAlmostEqual(gap["broad"]["direct"]["Joint"]["lines"][0],1/3)
                    self.assertAlmostEqual(r["claims"]["1"]["e20"]["lines"][0],191/192-1/3)
                    for v,expected in (("turn",95/96),("note",1),("no-free",1),("no-rules",143/144)):
                        self.assertAlmostEqual(r["claims"]["1"][v]["lines"][0],expected)
                    self.assertAlmostEqual(r["blocks"]["1"][0],.9375-1/768)
                    self.assertAlmostEqual(r["components"]["1"]["C"]["mean"],0)
                    self.assertAlmostEqual(r["components"]["1"]["A"]["lines"][0],191/192)
                    self.assertEqual(r["diagnostics"]["1"]["signs"],[12,0,0])
                    self.assertIn("GAIN ABOVE TEN",r["claims"]["1"]["main"]["verdict"])
                else:
                    self.assertIn("MORE THAN FIVE POINTS LOST",r["claims"]["2"]["main"]["verdict"])
                    self.assertEqual(gap["gains"],dict(existing=0,name=0,other=0))
                    self.assertEqual(r["diagnostics"]["1"]["signs"],[0,0,12])
                if small:
                    expected = Counter(("existing","other","name")[j%3] for i in range(1,13) for j in range(i-1,24))
                    self.assertEqual(gap["gains"],{k:t*8-int(k=="existing") for k,t in expected.items()})
                self.assertTrue(any(k==("3" if small else "2") and v=="raw" for k,v,*_ in page.changed(r)))
        self.assertEqual(len(list(page.block_rows(x))),6)
        self.assertEqual(len(list(page.component_rows(x))),6)
        self.assertEqual(len(list(page.gain_rows(x))),10)
        output = page.pages(x,total,"Example using 1.5B strings","Trial reading only")
        ElementTree.fromstring(output["transfer.svg"])
        self.assertIn("no-museum",output["details.md"])
        self.assertIn("| 3B | 1 | C |",output["details.md"])
        self.assertIn("| 7B | 2 | raw |",output["README.md"])
        self.assertIn("5,878 entries",output["README.md"])
        old = x["replay"]["check"]["A"][0]
        x["replay"]["check"]["A"][0] += .01
        with self.assertRaises(SystemExit):
            d.replay(x)
        x["replay"]["check"]["A"][0] = old
        x["sizes"]["3B"]["arms"]["many"]["offered"]["direct"][0] -= 1
        with self.assertRaisesRegex(SystemExit,"offered discrepancy"):
            page.verify(x,x)


if __name__=="__main__":
    unittest.main()
