"""Checks on the public E31 examples. No new model requests."""
from pathlib import Path
import json
import tempfile
import unittest

from slad import build, gaps, quotation_patterns as p, quotation_data as d, tasks


class FourReplies(unittest.TestCase):
    def test_selected_dentist(self):
        names = {k:f"3B/owner/line-002/{k}.jsonl" for k in d.LATER}
        files = gaps.unpacked("results/E31/raw.tar.xz",set(names.values()))
        with tempfile.TemporaryDirectory() as tmp:
            build.build(2,Path(tmp))
            f, = [f for f in tasks.facts_of(Path(tmp)/"line-002","C") if f["slot"]=="dentist"]
        self.assertEqual((f["old"],f["new"]),("Goodwin","Schroeder"))
        def read(k):
            return next(t["text"] for t in map(json.loads,files[names[k]].splitlines())
                        if t["id"]==f"{k}/gap/dentist")
        sets={s:[read(k) for k in d.sections(s)] for s in ("Q","R","E")}
        self.assertEqual(p.group(f,"gap",sets["Q"]),dict(correct=False,same=False,new=False,stored=False))
        self.assertEqual(p.group(f,"gap",sets["R"]),dict(correct=False,same=True,new=True,stored=False))
        self.assertEqual(p.group(f,"gap",sets["E"]),dict(correct=True,same=False,new=False,stored=False))
        with self.assertRaises(SystemExit):
            p.group(f,"gap",sets["Q"][:-1])

    def test_identical_replies_do_not_imply_a_correct_set(self):
        # Four real observations from R in the preceding example.
        names = {k:f"3B/owner/line-002/{k}.jsonl" for k in d.sections("R")}
        files = gaps.unpacked("results/E31/raw.tar.xz",set(names.values()))
        replies = [next(t["text"] for t in map(json.loads,files[names[k]].splitlines())
                        if t["id"]==f"{k}/gap/dentist") for k in names]
        f = {"old":"Goodwin","new":"Schroeder"}
        counts = p.group(f,"gap",replies)
        self.assertTrue(counts["same"] and counts["new"])
        self.assertFalse(counts["correct"] or counts["stored"])


if __name__=="__main__":
    unittest.main()
