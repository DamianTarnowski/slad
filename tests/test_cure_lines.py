"""second/cure_lines.py: the numbers of every single training of E03, which second/compare.py leaves out. The invented studies are those of tests/test_analyse.py."""
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "second")]
import test_analyse as made_up  # noqa: E402
from second import cure_lines  # noqa: E402
from slad import build, build_cure, cured, shared  # noqa: E402


def call(module, *words):
    """(exit code or message, what it printed)"""
    text = io.StringIO()
    with mock.patch.object(sys, "argv", ["x", *map(str, words)]), contextlib.redirect_stdout(text):
        try:
            module.main()
        except SystemExit as stop:
            return stop.code, text.getvalue()
    return None, text.getvalue()


class E03(unittest.TestCase):
    def test_every_training(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            first = made_up.Study(tmp / "e01", range(1, 3), seed=2)
            both = mock.Mock(build=lambda n, work: (build.build(n, work), build_cure.make(work, n))[0])
            level = {name: {(arm, 648): dict(zip("ABCD", x)) for arm in build_cure.ARMS} for name, x in (("ACCEPT", (.8, .72, .6, .62)), ("PUSH", (8.2, 7.4, 7.2, 7.3)), ("STEMMED", (9, 8.8, 8, 8.2)))}
            with mock.patch.multiple(made_up, **level, build=both, ARMS=list(build_cure.ARMS), FILES={arm: [648] for arm in build_cure.ARMS}):
                study = made_up.Study(tmp / "e03", range(1, 3), seed=11)
            for name in study.names:
                for arm in build_cure.ARMS:
                    run = study.runs / arm / name
                    record = json.loads(made_up.stat(arm, study.data / name, run=run, checkpoints="648"))
                    record["loss"] = [{"step": k, "B": 1.0, "C": 1.0, "D": 1.0, "grad": 1.0} for k in range(27, 649, 27)]
                    shared.write(run / "stat.json", json.dumps(record))
            out = tmp / "ours.json"
            stop, text = call(cured, "--data", study.data, "--runs", study.runs, "--e01-data", first.data, "--e01", first.runs, "--lines", "1-2", "--out", out)
            self.assertIsNone(stop, text)
            words = study.data, study.runs, first.data, first.runs, out
            stop, text = call(cure_lines, *words)
            self.assertFalse(stop, text)
            self.assertIn(" 0 differences", text)
            d = json.loads(out.read_text(encoding="utf-8"))
            for arm in d["per_line"]["line-002"]:
                d["per_line"]["line-002"][arm]["accept_C"] += .01
            out.write_text(json.dumps(d), encoding="utf-8")
            stop, text = call(cure_lines, *words)
            self.assertTrue(stop)
            self.assertIn(" 4 differences", text)


if __name__ == "__main__":
    unittest.main()
