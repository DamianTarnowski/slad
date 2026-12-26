"""Trace the E02 routing check to the original files and verify its denominators."""
from pathlib import Path
import tempfile
import tarfile
import unittest

from slad import build,rescue_wording as words


class Wording(unittest.TestCase):
    def test_slices_and_bytes(self):
        with tempfile.TemporaryDirectory() as name:
            data,runs=Path(name)/"data",Path(name)/"runs"
            for line in range(1,13):
                build.build(line,data)
            with tarfile.open(words.ROOT/"results/E01/raw.tar.xz") as source:
                source.extractall(Path(name),filter="data")
            initial,both,counts,pairs,slots=words.evaluate(data,runs)
            self.assertEqual((initial,both),([96,95],[13,77]))
            self.assertEqual([pairs[a,b] for a,b in ((1,1),(1,0),(0,1),(0,0))],[12,1,65,18])
            self.assertEqual(len(slots),96)
            for tag,called,correct in (("closed",810,810),("irrel",159,134),("helper",4,1),("friend",11,0)):
                self.assertEqual(counts[tag,True,"asked"],called)
                self.assertEqual(counts[tag,False,"asked"],1728-called)
                self.assertEqual(counts[tag,True,"correct"],correct)
                self.assertEqual(counts[tag,False,"correct"],0)
            self.assertEqual(words.render(data,runs),(words.ROOT/"results/E02/wording.md").read_text(encoding="utf-8"))
            path=runs/"fixed/line-001/answers-648.jsonl"
            path.write_bytes(path.read_bytes()[:-19])
            with self.assertRaisesRegex(SystemExit,"different answers"):
                words.evaluate(data,runs)


if __name__=="__main__":
    unittest.main()
