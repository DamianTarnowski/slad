"""slad/side_look.py on made-up runs: the registered ones give the table of slad.analyse, any others stop it with a list."""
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
from second import side_look as second  # noqa: E402
from slad import analyse, side_look  # noqa: E402

LINES = range(1, 5)


def run(module, *words):
    """(why it ended early or None, what it printed)"""
    out = io.StringIO()
    with mock.patch.object(sys, "argv", ["side_look", *map(str, words)]), contextlib.redirect_stdout(out):
        try:
            module.main()
        except SystemExit as stop:
            return stop.code, out.getvalue()
    return None, out.getvalue()


class SideLook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.study = s = made_up.Study(cls.tmp.name, LINES)
        cls.out = pathlib.Path(cls.tmp.name) / "summary.json"
        cls.plan = {"fixed": analyse.plans(made_up.Toy(), s.data, s.names, made_up.ARMS, made_up.STEPS)["fixed"]}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        self.out.unlink(missing_ok=True)

    def card(self, **changes):
        return made_up.registration(self.tmp.name, self.study.data, self.study.names, **{"arms": ["fixed"], "least_push": None, "plan": self.plan, **changes})

    def look(self, card, runs=None):
        return run(side_look, self.study.data, runs or self.study.runs, self.out, card)

    def stopped(self, card, *said, runs=None):
        """It ends with this list, before a table is written."""
        stop, _ = self.look(card, runs)
        self.assertIsInstance(stop, str)
        self.assertEqual(stop.splitlines()[-1], "no table")
        for text in said:
            self.assertIn(text, stop)
        self.assertFalse(self.out.exists())
        return stop.splitlines()[:-1]

    @contextlib.contextmanager
    def record(self, name, text):
        """The record of one training is another one for a while; None: the whole folder is away."""
        folder = self.study.runs / "fixed" / name
        before = (folder / "stat.json").read_text(encoding="utf-8")
        if text is None:
            folder.rename(folder.with_name("away"))
        else:
            (folder / "stat.json").write_text(text, encoding="utf-8")
        try:
            yield
        finally:
            if text is None:
                folder.with_name("away").rename(folder)
            (folder / "stat.json").write_text(before, encoding="utf-8")

    def test_the_registered_runs(self):
        """The file is that of slad.analyse without a card, and the second program agrees with every number in it."""
        stop, said = self.look(self.card())
        self.assertIsNone(stop)
        self.assertIn("exactly the registered trainings: 4 lines, arm fixed", said)
        self.assertNotIn("PROBLEM", said)
        self.assertNotIn("VERDICT", said)
        mine, plain = self.out.read_bytes(), self.out.with_name("plain.json")
        self.assertTrue(made_up.command("--data", self.study.data, "--runs", self.study.runs, "--lines", "1-4", "--arms", "fixed", "--out", plain)[0])
        self.assertEqual(mine, plain.read_bytes())
        found = json.loads(mine)
        self.assertEqual((found["decision"], found["notes"], list(found["per_line"]), list(found["per_line"]["fixed"])), (None, [], ["fixed"], self.study.names))
        stop, said = run(second, self.study.data, self.study.runs, self.out)
        self.assertEqual((stop, said.splitlines()[-1].split(", ")[-1]), (False, "0 differences"))

    def test_another_learning_rate(self):
        """In one training, and in all of them: then they agree with each other and only the registration tells."""
        s, text = self.study, lambda n: made_up.stat("fixed", self.study.data / n, run=self.study.runs / "fixed" / n, lr=3e-5)
        with self.record("line-003", text("line-003")):
            self.stopped(self.card(), "fixed/line-003: lr is 3e-05, registered 0.0001", "different settings")
        with contextlib.ExitStack() as all_of_them:
            for n in s.names:
                all_of_them.enter_context(self.record(n, text(n)))
            self.assertEqual(self.stopped(self.card()), [f"PROBLEM: fixed/{n}: lr is 3e-05, registered 0.0001" for n in s.names])
            self.assertTrue(made_up.command("--data", s.data, "--runs", s.runs, "--lines", "1-4", "--arms", "fixed")[0])

    def test_lines(self):
        with self.record("line-002", None):
            self.assertEqual(self.stopped(self.card()), ["PROBLEM: fixed: lines ['line-002'] missing or not registered"])
        self.stopped(self.card(lines=[1, 2, 3]), "fixed: lines ['line-004'] missing or not registered")

    def test_data_and_plan(self):
        card = json.loads(self.card().read_text(encoding="utf-8"))
        data, plan = json.loads(json.dumps(card["data"])), json.loads(json.dumps(card["plan"]))
        data["line-001"]["tests.jsonl"], plan["fixed"]["line-004"]["648"] = "0" * 64, "0" * 64
        self.assertEqual(self.stopped(self.card(data=data)), ["PROBLEM: line-001: the data are not the registered ones"])
        self.assertEqual(self.stopped(self.card(plan=plan)), ["PROBLEM: fixed/line-004: swap-648.jsonl does not follow the registered plan of scoring"])
        self.assertEqual(len(self.stopped(self.card(plan=None))), 8)                # nothing registered is not the same as nothing to compare

    def test_a_registration_with_a_verdict(self):
        self.assertIn("leads to a verdict", self.look(self.card(least_push=1.0))[0])

    def test_the_real_registration(self):
        """It has everything that is compared: twelve lines, both checkpoints, all settings, data and plan."""
        card = json.loads(side_look.CARD.read_text(encoding="utf-8"))
        names = {f"line-{n:03d}" for n in range(1, 13)}
        self.assertEqual((card["least_push"], card["arms"], card["checkpoints"], set(card["settings"])), (None, ["fixed"], [0, 648], set(analyse.SETTINGS)))
        self.assertEqual((set(card["data"]), set(card["plan"]["fixed"]), {tuple(v) for v in card["plan"]["fixed"].values()}), (names, names, {("0", "648")}))


if __name__ == "__main__":
    unittest.main()
