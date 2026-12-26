"""Verify the E30 example and the order check on actual archived replies."""
from pathlib import Path
import json
import unittest

from second.descriptions import grade
from slad import gaps, relay_pairs, tasks


class SuffixCheck(unittest.TestCase):
    def test_right_initial_with_wrong_prefix(self):
        path="3B/match/line-009/words-other.jsonl"
        copies=[]
        for e in ("E27","E30"):
            blob=gaps.unpacked("results/"+e+"/raw.tar.xz",{path})[path]
            copies.append(next(r["text"] for r in map(json.loads,blob.splitlines())
                               if r["id"]=="words-other/letter/landlord"))
        self.assertEqual(copies,["Dillard: D"]*2)
        self.assertEqual(grade(copies[1],"Dubois","letter"),"wrong")
        self.assertEqual(grade(tasks.split(copies[1])[1],"Dubois","letter"),"exact")

    def test_three_distinct_reasons_for_an_added_pair(self):
        from slad import build, relay_data as d
        import tempfile
        for num,slot,reason in ((1,"neighbour","invalid"),(1,"friend_town","new"),(9,"holiday","both")):
            line=f"line-{num:03}"
            names={f"1.5B/match/{line}/{k}.jsonl" for k in d.DIRECT}
            files=gaps.unpacked("results/E30/raw.tar.xz",names)
            said={r["id"]:r for v in files.values() for r in map(json.loads,v.splitlines())}
            with tempfile.TemporaryDirectory() as tmp:
                build.build(num,Path(tmp))
                fixed=d.questions(Path(tmp)/line,"match",d.words())
                own,stored=(next(t for t in fixed[k] if t["slot"]==slot and t["task"]=="letter")
                            for k in d.DIRECT)
                self.assertEqual(relay_pairs.extra_pair(own,stored,said),reason)
                with self.assertRaisesRegex(SystemExit,"eligibility"):
                    relay_pairs.extra_pair(own,dict(stored,eligible=False),said)

    def test_geometry_of_swap(self):
        from slad import build, relay_data as d
        import tempfile
        prefix="3B/match/line-001/"
        keys=("fresh-own","swap-other","name-own","name-other")
        files=gaps.unpacked("results/E30/raw.tar.xz",{prefix+k+".jsonl" for k in keys})
        said={r["id"]:r for v in files.values() for r in map(json.loads,v.splitlines())}
        with tempfile.TemporaryDirectory() as tmp:
            data=Path(tmp)
            build.build(1,data)
            folder=data/"line-001"
            static=d.questions(folder,"match",d.words())
            names={key:r["text"] for key,r in said.items() if key.startswith("name-")}
            lists=d.dependent(folder,"match",static,names)
            first,second=lists["fresh-own"],lists["swap-other"]
            self.assertEqual(relay_pairs.mirror(first,second,said),(72,0))
            with self.assertRaises(SystemExit):
                relay_pairs.mirror(first,second[::-1],said)


if __name__=="__main__":
    unittest.main()
