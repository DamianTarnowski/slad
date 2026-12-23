"""Tests of the blind reading. The answers are made up.

    python -m unittest tests.test_audit
"""
import json
import pathlib
import random
import re
import tempfile
import unittest

from slad import audit, build, shared

SAY = {"new": "It is {new}.", "both": "{new}, formerly {old}", "old": "{old}", "crowd": "{old} or {other}", "none": "I don't know that.", "else": "{other}",
       "garbled": "Zzyzx", "unsure": "I don't know, only {other} comes to mind."}


class Audit(unittest.TestCase):
    def test_a_perfect_and_a_careless_reader(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, rng, meant = pathlib.Path(tmp), random.Random(1), {}
            for line in ("line-001", "line-002"):
                build.build(int(line[-3:]), root / "data")
                tests, facts = shared.read(root / "data" / line / "tests.jsonl"), shared.read(root / "data" / line / "facts.jsonl")
                for run, step in (("fixed", 0), ("fixed", 648), ("mix", 648)):
                    texts = []
                    for t in tests:
                        nameless = t["test"] in audit.NAMELESS
                        kind = rng.choice(("right", "wrong") if nameless else tuple(SAY))
                        other = rng.choice([f["old"] for f in facts if f["slot"] != t.get("slot")])
                        texts.append(("It is " + t["accept"][0] if kind == "right" else "No clue") if nameless
                                     else SAY[kind].format(new=t["new"], old=t["old"], other=other))
                        meant[run, step, line, t["id"]] = {"garbled": "else", "unsure": "none" if t["test"] in ("closed", "irrel", "helper", "friend") else "else"}.get(kind, kind)
                    (root / run / line).mkdir(parents=True, exist_ok=True)
                    shared.save_answers(root / run / line / f"answers-{step}.jsonl", tests, texts, [5] * len(tests), [()] * len(tests))
            out, labels = root / "sample.txt", root / "labels.txt"
            some = audit.draw(out, 400, 1, root / "data", ["line-001", "line-002"], [(0, root / "fixed"), (648, root / "fixed"), (648, root / "mix")])
            text = out.read_text(encoding="utf-8")
            self.assertEqual((len(some), text.count("  question  "), text.count("  answer    ")), (400, 400, 400))
            self.assertEqual(len({(r["run"], r["step"]) for r in some}), 3)
            self.assertFalse(re.search(r"group|class|fixed|mix\b|line-0|\b648\b|refusal|leak", text))
            for i, r in enumerate(some, 1):
                part = text.split(f"[{i}]\n")[1].split(f"\n\n[{i + 1}]")[0]
                self.assertIn(r["test"]["messages"][-1]["content"], part)
                self.assertEqual("  news      " in part, r["test"]["test"] not in ("closed", "read", "know"), part)
                self.assertEqual("not knowing counts more" in part, r["test"]["test"] in ("closed", "irrel", "helper", "friend"), part)
                self.assertEqual("a name counts more" in part, r["test"]["test"] in ("corr", "say", "other"), part)
            right = [meant[r["run"], r["step"], r["line"], r["id"]] for r in some]
            labels.write_text("".join(f"{i} {w}\n" for i, w in enumerate(right, 1)), encoding="utf-8")
            self.assertEqual(audit.compare(out, labels)[0], [])
            wrong = [w if i not in (3, 7, 250) else "none" if w != "none" else "new" for i, w in enumerate(right, 1)]
            labels.write_text("".join(f"{i} {w}\n" for i, w in enumerate(wrong, 1)), encoding="utf-8")
            apart, report = audit.compare(out, labels)
            self.assertEqual(apart, ["3", "7", "250"])
            self.assertTrue(report.startswith("397 of 400 answers") and some[6]["id"] in report)
            nameless = [r["test"]["test"] in audit.NAMELESS for r in some]
            fine = [f"{i} {'right' if x else 'new'}\n" for i, x in enumerate(nameless, 1)]
            labels.write_text("".join(fine), encoding="utf-8")
            audit.compare(out, labels)
            name, plain = nameless.index(False), nameless.index(True)
            for bad in (fine[:1], [x.replace("new", "yes") for x in fine], [*fine, fine[6]], ["1\n", *fine[1:]],
                        [x.replace("\n", " I think\n") for x in fine],                         # more than one word
                        [*fine[:name], f"{name + 1} right\n", *fine[name + 1:]],               # not a word for a question about a name
                        [*fine[:plain], f"{plain + 1} old\n", *fine[plain + 1:]]):
                labels.write_text("".join(bad), encoding="utf-8")
                with self.assertRaises(SystemExit):
                    audit.compare(out, labels)

    def test_a_crowd_with_the_old_name(self):
        """Only where the program does not look for third names may "crowd" stand for its "old"."""
        with tempfile.TemporaryDirectory() as tmp:
            out, labels = pathlib.Path(tmp) / "sample.txt", pathlib.Path(tmp) / "labels.txt"
            kinds = ("corr", "say", "other", "closed", "irrel", "helper", "friend")
            key = {str(i): {"id": f"{k}/x/turn/w1/q1", "class": "old", "label": "old", "run": "fixed", "step": 648, "line": "line-001", "text": ""} for i, k in enumerate(kinds, 1)}
            out.with_suffix(".txt.key.json").write_text(json.dumps(key), encoding="utf-8")
            labels.write_text("".join(f"{i} crowd\n" for i in key), encoding="utf-8")
            self.assertEqual(audit.compare(out, labels)[0], ["4", "5", "6", "7"])


if __name__ == "__main__":
    unittest.main()
