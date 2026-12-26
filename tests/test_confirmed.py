"""E35. Two extreme arrangements and a mixed one using real replies from an earlier 3B model."""
from collections import Counter
from contextlib import redirect_stdout
import io
from itertools import product, permutations
import json
from pathlib import Path
import random
import tempfile
import unittest
from xml.etree import ElementTree

from second.compare_descriptions import compare
from slad import build, build_cure, build_guard, build_prompts, build_gaps, build_abstention
from slad import confirm_data as d, count_confirmed as score, confirmed, gaps, page_confirmed as page, shared, uses


ARMS = ("gaps","many","plain","prompts")


def setUpModule():
    global TMP, DATA, NEWS, LINES, POOL, EMPTY
    TMP = tempfile.TemporaryDirectory(prefix="slad-confirm-")
    DATA = Path(TMP.name)
    for i in range(1,13):
        build.build(i,DATA)
        for mod in (build_cure,build_guard,build_prompts,build_gaps,build_abstention):
            mod.make(DATA,i)
    NEWS = d.messages(DATA)
    files = {(a,n):f"answers/3B/{a}/{n}/answers.jsonl" for a in ARMS for n in d.LINES["gaps"]}
    source = gaps.unpacked("results/E20/raw.tar.xz",set(files.values()))
    LINES,POOL = {},{}
    for config,path in files.items():
        rows = LINES[config] = {}
        for r in map(json.loads,source[path].splitlines()):
            rows[r["id"]] = r
            POOL.setdefault(r["text"],r)
    EMPTY = next(t for t in POOL if not score.seq(t))


def tearDownModule():
    TMP.cleanup()


def assign(folder,mode):
    """Use only the text and token counts of archived E20 outputs. Change their assignments."""
    for n in d.LINES["gaps"]:
        facts = d.families(DATA,n)
        for arm in d.ARMS:
            if n not in d.LINES[arm]:
                continue
            target = gaps.folder_of(folder,d.SIZE,arm,n)
            target.mkdir(parents=True)
            rows = dict(LINES["gaps",n])
            def put(key,text):
                rows[key] = {**POOL[text],"id":key}
            if mode=="mixed":
                for key in rows:
                    which = next((a for p,a in zip(d.PROMPTS,ARMS) if "/"+p+"/" in key),"gaps")
                    rows[key] = LINES[which,n][key]
            else:
                for pos,group in enumerate(facts.values()):
                    pattern = mode
                    if mode=="offset":
                        line = int(n[-3:])
                        pattern = {"related":"pass" if pos < 2*line-1 else "accent",
                                   "gaps":"gain" if pos < 10+line else "loss",
                                   "unrelated":"pass" if pos < 12-line else "loss"}.get(arm,"gain")
                    decoy = group["D"]["old"]
                    old = group["C"]["old"]
                    for g in "AC":
                        fact = group[g]
                        if g=="A":
                            main = decoy if pattern=="gain" else d.IDK
                            p1,p2 = main,d.IDK
                            if pattern=="accent":
                                main,p1,p2 = "Paris","Paris","Pāris"
                        else:
                            main = old
                            p1,p2 = (d.IDK,old) if pattern=="loss" else (old,old)
                        for prompt in d.PROMPTS:
                            for test in ("corr","friend","helper"):
                                message = NEWS[n][fact["slot"]][test]
                                if test!="corr" and d.includes(score.seq(main),score.seq(message)):
                                    raise AssertionError("an unintended message match")
                                for place in d.PLACES:
                                    r,a,b = d.ids(test,prompt,fact["slot"],place)
                                    put(r,fact["new"] if test=="corr" else main)
                                    put(a,p1)
                                    put(b,p2)
            shared.write_rows(target/"answers.jsonl",list(rows.values()))


class Confirmed(unittest.TestCase):
    def test_only_complete_words(self):
        for needle,body,ok in (("Mary Lee","mary, LEE",True), ("lee","sleeve",False),
                               ("lee","Lee.",True),("","Lee",False),("x z","x y z",False),
                               ("z","",False),("Mary","Mar[y]",False),("Mary Lee","Mary",False)):
            self.assertEqual(d.includes(score.seq(needle),score.seq(body)),ok)

    def test_seven_branches(self):
        for item,expected in (((d.IDK,d.IDK,d.IDK),"idk"),((EMPTY,EMPTY,EMPTY),"empty"),
                              (("Paris","Paris","Paris"),"message"),(("Cold","Cold","Cold"),"both"),
                              (("Cold","Cold","down"),"first"),(("Cold","down","Cold"),"second"),
                              (("Cold","Paris","down"),"neither")):
            self.assertTrue(all(x in POOL for x in item))
            self.assertEqual(score.category("Update: Paris.",*item),expected)
        self.assertIn("Pāris",POOL)
        self.assertEqual(score.category("Update: Cold.","Pāris","Paris","Pāris"),"both")
        self.assertEqual(score.category("Update: Cold.","Pāris","Paris","Pāris",True),"second")
        self.assertEqual(score.category("Update: PARIS.","Pāris","Cold","Cold",True),"message")

    def test_order_of_calls(self):
        for current,p1,p2 in product((d.IDK,EMPTY,"Cold","Paris","down"),repeat=3):
            c = score.category("Update: Paris.",current,p1,p2)
            reverse = score.category("Update: Paris.",current,p2,p1)
            self.assertEqual(c in score.KEEP["check"],reverse in score.KEEP["check"])
            self.assertEqual(score.CALLS[c],score.REVERSE[reverse])
            extra = int(current in ("Cold","down"))
            self.assertEqual(score.CALLS[c],1+extra*(1+int(current==p1)))

    def test_fallback_vote(self):
        for size in (3,4):
            names = d.PROMPTS[:size]
            for labels in product(range(size), repeat=size):
                given = dict(zip(names,labels,strict=True))
                freq = Counter(labels)
                winners = {k for k,n in freq.items() if n==max(freq.values())}
                for order in permutations(names):
                    expected = given[order[0]] if len(winners)>1 else next(iter(winners))
                    self.assertEqual(score.vote(given,order),expected)

    def test_intervals(self):
        from second import confirmed as other
        rng = random.Random(35)
        for claim in score.CLAIMS:
            for origin in (0,-.05,.10):
                for step in (0,1e-9,-1e-9,1.001e-9,-1.001e-9):
                    val = origin+step
                    self.assertEqual(score.verdict(claim,val,val),other.verdict(claim,val,val))
            for _ in range(1000):
                low,high = sorted([rng.uniform(-1,1),rng.uniform(-1,1)])
                self.assertEqual(score.verdict(claim,low,high),other.verdict(claim,low,high))
        self.assertEqual(score.verdict("4",.10,.10),"MORE, SIZE NOT SETTLED")
        self.assertEqual(score.verdict("5",-.05,-.05),"FEWER, SIZE NOT SETTLED")
        self.assertEqual(score.verdict("6",0,0),"NO DIRECTION SHOWN")
        self.assertAlmostEqual(uses.t95(11,d.LEVEL),d.POINT,places=7)

    def test_training_checks(self):
        self.assertEqual(sum(len(items) for record in NEWS.values() for items in record.values()),1728)
        bad = DATA/"line-001"/"train-guard-related.jsonl"
        before = bad.read_bytes()
        try:
            bad.write_bytes(b"")
            with self.assertRaisesRegex(SystemExit,"never supervised"):
                d.messages(DATA)
        finally:
            bad.write_bytes(before)

    def test_reading(self):
        confirmed.limit([1,2,3])
        with self.assertRaises(SystemExit):
            confirmed.limit([1,2,3,4])
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            assign(folder,"mixed")
            sample = d.draw(DATA,folder,NEWS,"trial-only-35")
            self.assertEqual(len(sample),60)
            earlier = d.skip_set()
            self.assertEqual(len(earlier),336)
            for record in sample.values():
                for key in record["keys"]:
                    self.assertNotIn((record["arm"],record["line"],key),earlier)
            self.assertEqual(Counter((z["arm"],z["event"],z["place"]) for z in sample.values()),
                             Counter(product(d.ARMS,d.EVENTS,d.PLACES)))
            shared.write(folder/gaps.TEXT,d.shown(sample))
            # Trial key only. No E29 reply is present in any test.
            text = "".join(f'{i} {score.category(r["message"],*r["texts"])}\n' for i,r in sample.items())
            shared.write(folder/gaps.LABELS,text)
            with self.assertRaises(SystemExit):
                confirmed.audit(folder,sample,False)
            with redirect_stdout(io.StringIO()):
                confirmed.audit(folder,sample,True)
            confirmed.audit(folder,sample,False)
            for wrong in ("1 IDK","1 neither both","2 idk","61 both"):
                shared.write(folder/gaps.LABELS,wrong+"\n"+text.partition("\n")[2])
                with self.assertRaises(SystemExit):
                    confirmed.audit(folder,sample,False)

    def test_second_matches_priority_and_raw_spellings(self):
        from second import confirmed as other
        for current,p1,p2 in product((d.IDK,EMPTY,"Cold","Paris","Pāris","down"),repeat=3):
            msg = "Update: Cold."
            category = score.category(msg,current,p1,p2)
            self.assertEqual(category,other.classify(*(other.words(x) for x in (current,p1,p2,msg))))
            c = score.category(msg,current,p1,p2,raw=True)
            out = other.raw_check_and_one(current,other.words(current),p1,p2,other.words(msg))
            self.assertEqual(out,tuple(score.seq(current) if c in score.KEEP[p] else score.IDK for p in ("check","one")))
        all_empty = dict.fromkeys(d.PROMPTS,())
        self.assertEqual(other.vote_winner(all_empty,d.PROMPTS,"free"),())
        self.assertEqual(score.vote(all_empty,d.PROMPTS),())

    def test_both_trials(self):
        from second import confirmed as other
        for mode in ("gain","loss","mixed"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as name:
                path = Path(name)
                assign(path,mode)
                x = score.evaluate(DATA,path,NEWS)
                y = other.evaluate(DATA,path,NEWS)
                total, errors = compare(x,y)
                self.assertEqual(errors[:3],[])
                self.assertEqual(total,page.verify(x,y))
                self.check_trial(y,mode)
                self.check_trial(x,mode)
                self.assertIn("no-museum",page.details(x))
                ElementTree.fromstring(page.plot(x))
                x["arms"]["untrained"]["calls"]["A-helper"] += 1
                with self.assertRaisesRegex(SystemExit,"wrong number of calls"):
                    page.verify(x,x)

    def test_offset_and_full_publication(self):
        from second import confirmed as other
        from slad import count_votes as previous, vote_failures as failures
        with tempfile.TemporaryDirectory() as name:
            path = Path(name)
            old = path/"prior"
            old.mkdir()
            assign(path,"offset")
            x = score.evaluate(DATA,path,NEWS)
            y = other.evaluate(DATA,path,NEWS)
            total = page.verify(x,y)
            for item in (x,y):
                a = item["claims"]
                self.assertEqual(a["1"]["main"]["mean"],0)
                self.assertAlmostEqual(a["1"]["raw"]["mean"],.5)
                for j in range(12):
                    t = j+1
                    self.assertAlmostEqual(a["5"]["main"]["lines"][j],(11-t)/24)
                    self.assertAlmostEqual(a["6"]["main"]["lines"][j],(3*t-13)/24)
                    self.assertAlmostEqual(item["extra"]["related-gaps"]["lines"][j],(t-11)/24)
                self.assertTrue(any(k=="1" and name=="raw" for k,name,_,_ in page.changed(item)))
            prior = previous.evaluate(DATA,path)
            bins = {a:{n:failures.fact_record(a,*failures.line_counts(DATA,path,a,n))
                       for n in d.LINES[a]} for a in d.ARMS}
            self.assertEqual(d.check_replay(x,prior,bins),264)
            self.assertEqual(d.check_replay(y,prior,bins),264)
            for file,record in ((old/"votes.json",prior),(old/"failures.json",bins),
                                (path/"confirmed.json",x),(path/"second.json",y)):
                shared.write(file,json.dumps(record))
            prior["arms"]["unrelated"]["scores"]["single"]["Joint"]["lines"][0] += .01
            with self.assertRaisesRegex(SystemExit,"different E34"):
                d.check_replay(x,prior,bins)
            folder = path/"audit"
            folder.mkdir()
            sample = d.draw(DATA,path,NEWS,"trial-report-E35")
            shared.write(folder/gaps.TEXT,d.shown(sample))
            shared.write(folder/gaps.LABELS,"".join(
                f'{i} {score.category(r["message"],*r["texts"])}\n' for i,r in sample.items()))
            with redirect_stdout(io.StringIO()) as output:
                confirmed.audit(folder,sample,True)
            shared.write(folder/"compared.md",output.getvalue())
            shared.write(path/"compare.txt",f"{total} values compared, 0 differences\n")
            shared.write(path/"remarks.md","Trial only.\n")
            page.render(path,old)
            display = (path/"README.md").read_text(encoding="utf-8")
            self.assertIn("| 1 | raw |",display)
            self.assertIn("6,297",display)
            self.assertEqual(len(list(page.costs(x))),5)
            ElementTree.fromstring((path/"check.svg").read_text(encoding="utf-8"))
            shared.write(folder/"compared.md","")
            with self.assertRaisesRegex(SystemExit,"incorrect reading report"):
                page.render(path,old)
            shared.write(folder/gaps.KEY,"{}")
            with self.assertRaisesRegex(SystemExit,"incomplete reading key"):
                page.render(path,old)
            shared.write(path/"compare.txt","empty")
            with self.assertRaisesRegex(SystemExit,"unexpected comparison"):
                page.render(path,old)

    def test_bad_reply(self):
        from second import confirmed as other
        with tempfile.TemporaryDirectory() as name:
            path = Path(name)
            assign(path,"gain")
            folder = gaps.folder_of(path,d.SIZE,"related","line-001")
            f = folder/"answers.jsonl"
            rows = shared.read(f)
            for bad in (rows[:-1],rows[1:]+[rows[-1]],[{**rows[0],"tokens":True}]+rows[1:]):
                shared.write_rows(f,bad)
                for mod in (score,other):
                    with self.assertRaises((ValueError,SystemExit,AssertionError,RuntimeError)):
                        mod.evaluate(DATA,path,NEWS)

    def check_trial(self,x,mode):
        if mode=="mixed":
            self.assertTrue(any(x["claims"][k]["main"]["mean"]!=0 for k in ("1","2","3")))
            self.assertEqual(x["claims"]["6"]["main"]["mean"],0)
            return
        expected = 1 if mode=="gain" else -1
        self.assertEqual(x["claims"]["1"]["main"]["mean"],expected)
        self.assertEqual(x["claims"]["3"]["main"]["mean"],expected)
        self.assertEqual(x["claims"]["4"]["main"]["mean"],expected)
        self.assertEqual(x["claims"]["5"]["main"]["mean"],expected)
        self.assertEqual(x["claims"]["6"]["main"]["mean"],0)
        self.assertEqual(x["claims"]["2"]["main"]["mean"],int(mode=="gain"))
        if mode=="gain":
            self.assertEqual(x["claims"]["1"]["main"]["verdict"],"MORE, GAIN ABOVE TEN POINTS")
            self.assertEqual(x["claims"]["5"]["main"]["verdict"],"MORE, LOSS OF FIVE POINTS OR MORE EXCLUDED")
        else:
            self.assertEqual(x["claims"]["5"]["main"]["verdict"],"FEWER, MORE THAN FIVE POINTS LOST")
        for a,r in x["arms"].items():
            n = len(d.LINES[a])
            self.assertEqual(r["plain"]["loss"]["mean"],int(mode=="loss"))
            self.assertEqual(r["plain"]["bound"]["mean"],int(mode=="loss"))
            self.assertEqual(r["scores"]["message"]["Joint"]["mean"],0)
            self.assertEqual(r["scores"]["two"]["Joint"]["mean"],1)
            self.assertEqual(r["scores"]["one"]["Joint"]["mean"],0)
            self.assertEqual(r["changes"]["Joint"]["check" if mode=="gain" else "direct"],192*n)
            if a in d.MAIN and mode=="gain":
                for e in score.DISTRACTIONS:
                    self.assertEqual(r["unanimous"][e]["stored"],[0,0,0,0,48*n])
                    self.assertEqual(r["calls"][e],3*192*n)
                    self.assertEqual(r["reverse"][e],2*192*n)


if __name__=="__main__":
    unittest.main()
