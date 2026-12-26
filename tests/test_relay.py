"""E30. Tests of the questions and the two counts on known outcomes. No model."""
from collections import Counter
import json
from pathlib import Path
import random
import tempfile
import unittest
import xml.etree.ElementTree as ET

from second import relay as other
from second.compare_descriptions import compare
from slad import (build, relay, relay_data as d, count_relay as score,
                  gaps, page_relay as page, shared, uses, world)

TMP = tempfile.TemporaryDirectory(prefix="slad-e30-")
DATA = Path(TMP.name)
FIRST = DATA / "line-001"


def setUpModule():
    for line in range(1, 13):
        build.build(line, DATA)


def tearDownModule():
    TMP.cleanup()


def target(name, task):
    if task == "name":
        return name
    return {"letter": name[0], "capitals": name.upper(),
            "gap": f"I wrote the name {name} on the list."}[task]


def study(out, seed=None):
    """Simulated grading tables. The name before an answer can be correct or incorrect."""
    rng = random.Random(seed)
    for s, a, n in d.jobs():
        folder = out/s/a/n
        folder.mkdir(parents=True, exist_ok=True)
        facts = [f for f in shared.read(DATA/n/"facts.jsonl") if f["group"] == d.e27.GROUP[a]]
        for k in d.LISTS:
            route, side = k.split("-")
            rows = []
            for f in facts:
                new = side == "own"
                x, y = (f["new"], f["old"]) if new else (f["old"], f["new"])
                for task in (("name",) if route == "name" else d.TASKS):
                    t, wrong = target(x, task), target(y, task)
                    answer = t
                    if route in ("words", "keep") and not new:
                        answer = f"{x}: {t}"
                    if route == "swap" or route == "fresh" and a == "when":
                        answer = wrong
                    tokens = 1
                    if seed is not None:
                        answer = rng.choice((t, t, t, wrong, x, f"{x}: {t}", f"{y}: {t}", "", f"{x}:: {t}",
                                             " : "+t, x+"!", x+" says yes", x.upper(), " ... ", f"{x}: ", "x: "+wrong))
                        tokens = rng.choice((0, 1, 3, 64))
                    rows.append(dict(id=f"{k}/{task}/{f['slot']}", text=answer, tokens=tokens))
            shared.write_rows(folder/(k+".jsonl"), rows)


class Questions(unittest.TestCase):
    def test_constants(self):
        card = (gaps.CARDS/"E30-ask-for-the-name-first.md").read_text(encoding="utf-8")
        for text in (str(d.POINT), d.SEED, "55,296", "6,912", "3,456", "99.375%"):
            self.assertIn(text, card)
        self.assertAlmostEqual(uses.t95(11, d.LEVEL), d.POINT, places=7)
        self.assertEqual(len(d.jobs()), 72)
        self.assertEqual(len(d.LISTS), 12)
        self.assertEqual(sum(sum(24 if k in d.NAMES else 72 for k in d.LISTS) for _ in d.jobs()), 55296)

    def test_baselines(self):
        prior = d.e27.the_card(DATA)
        before = d.reference(DATA)
        self.assertEqual(len(before), 144)
        for a, n in d.sets():
            fixed = d.questions(DATA/n, a, d.words())
            self.assertEqual(tuple(fixed), d.STATIC)
            for k in d.DIRECT:
                self.assertEqual(d.digests(fixed)[k], prior["questions"][a][n][k])
                for s in d.SIZES:
                    self.assertEqual([x["id"] for x in before[s,a,n,k][1]], d.ids(fixed)[k])

    def test_language_of_each_stage(self):
        facts = {f["slot"]: f["np"] for f in shared.read(FIRST/"facts.jsonl")}
        for arm in d.ARMS:
            fixed = d.questions(FIRST, arm, d.words())
            supplied = {t["id"]: "  x. " if k == "name-own" else "" for k in d.NAMES for t in fixed[k]}
            extra = d.dependent(FIRST, arm, fixed, supplied)
            shown = arm in ("text", "read")
            for h in d.HALVES:
                names = fixed["name-"+h]
                for i, t in enumerate(fixed["words-"+h]):
                    name = names[i//3]
                    self.assertEqual(name["slot"], t["slot"])
                    self.assertEqual(name["messages"][:-1], t["messages"][:-1])
                    self.assertEqual(len(t["messages"]), 6 if shown else 4)
                    self.assertEqual(name["messages"][-1]["content"],
                                     world.ask(world.TEST_QUESTIONS["q1"], facts[t["slot"]]))
                    first, second = (("  x. ", "") if h == "own" else ("", "  x. "))
                    keep = extra["keep-"+h][i]
                    self.assertEqual(keep["messages"][:-2], name["messages"])
                    self.assertEqual(keep["messages"][-2], {"role": "assistant", "content": first})
                    self.assertEqual(keep["messages"][-1], t["messages"][-1])
                    for k, expected in (("fresh-", first), ("swap-", second), ("gold-", t["name"])):
                        q = (fixed if k == "gold-" else extra)[k+h][i]
                        np = facts[t["slot"]]
                        self.assertEqual(q["messages"], [t["messages"][0],
                            {"role":"user","content":f"I have a question about {np}. The name of {np} is {expected}."},
                            {"role":"assistant","content":"Got it."}, t["messages"][-1]])
            supplied.pop(next(iter(supplied)))
            with self.assertRaises(SystemExit):
                d.dependent(FIRST, arm, fixed, supplied)

    def test_generated_inputs_use_no_target(self):
        fixed = d.questions(FIRST, "match", d.words())
        source = {t["id"]: "Z" for k in d.NAMES for t in fixed[k]}
        before = d.dependent(FIRST, "match", fixed, source)
        for qs in fixed.values():
            for t in qs:
                t["name"] = "not in input"
                t["misleading"] = "also unseen"
        self.assertEqual(d.digests(before), d.digests(d.dependent(FIRST, "match", fixed, source)))
        source[fixed["name-own"][0]["id"]] = "Q"
        later = d.dependent(FIRST, "match", fixed, source)
        for k in d.DYNAMIC:
            changed = [x["id"] for x, y in zip(before[k], later[k], strict=True)
                       if x["messages"] != y["messages"]]
            self.assertEqual(len(changed), 3 if k in ("fresh-own", "keep-own", "swap-other") else 0)

    def test_gold_controls(self):
        words = d.words()
        for n in d.FEW:
            one, two = (d.questions(DATA/n, a, words) for a in ("text", "untrained"))
            for k in ("gold-own", "gold-other"):
                self.assertEqual(one[k], two[k])
            self.assertNotEqual(one["words-own"], two["words-own"])

    def test_gate(self):
        changes = {"/".join(t): 0 for t in d.jobs()}
        main, controls = ([k for k in changes if (k.split("/")[1] in d.MAIN) == x] for x in (True, False))
        self.assertEqual((len(main), len(controls)), (48,24))
        for k in main[:6]+controls[:3]:
            changes[k] = 1
        self.assertEqual(d.gate(changes)["main"], 6)
        for k, value in ((main[6],1), (controls[3],1), (main[0],2), (controls[0],2)):
            with self.assertRaises(SystemExit):
                d.gate(changes | {k:value})
        del changes[main[0]]
        with self.assertRaises(SystemExit):
            d.gate(changes)

    def test_required_hashes(self):
        fixed = d.questions(FIRST, "when", d.words())
        expected = d.digests(fixed)
        card = {"questions":{"when":{FIRST.name:expected}}}
        d.static_check(card, "1.5B", "when", FIRST.name, fixed)
        fixed["gold-other"][0]["messages"][1]["content"] += " "
        with self.assertRaises(SystemExit):
            d.static_check(card, "1.5B", "when", FIRST.name, fixed)


class Counting(unittest.TestCase):
    def test_colons(self):
        for x, result, after in (("D", "exact", True), ("Dillard: D", "forgiven", True),
                                 (": D", "stripped", True), ("Mulligan: D", "stripped", True),
                                 ("Dillard: M", "wrong", False), ("", "wrong", False),
                                 ("Dillard:: D", "forgiven", False), ("Dillard:", "wrong", False),
                                 ("D： M : D", "wrong", False)):
            self.assertEqual(score.label(x, "Dillard", "letter"), result)
            self.assertEqual(score.extracted(x, "Dillard", "letter"), after)
        self.assertEqual(score.label("DILLARD!", "Dillard", "name"), "exact")
        self.assertEqual(score.label("Dillard: DILLARD", "Dillard", "name"), "wrong")
        self.assertEqual(score.label("Dillard", "Dillard", "capitals"), "wrong")

    def test_shapes(self):
        cases = ("", "Mary Anne", "MARY-ANNE!", "We know Mary Anne", "Jane", "Mary")
        self.assertEqual(tuple(score.shape(x, "Mary Anne", "Jane") for x in cases), score.SHAPES)

    def test_boundaries(self):
        rng = random.Random(30)
        for k in "1234":
            for suffix in "ab":
                num = k + suffix
                for x in (0, score.MARGINS.get(k, 0)):
                    for e in (-1.01e-9, -1e-9, 0, 1e-9, 1.01e-9):
                        val = x + e
                        self.assertEqual(score.verdict(num, val, val), other.verdict(num, val, val))
                for _ in range(1000):
                    lo, hi = sorted((rng.uniform(-1,1), rng.uniform(-1,1)))
                    self.assertEqual(score.verdict(num, lo, hi), other.verdict(num, lo, hi))
        self.assertEqual(score.verdict("1b", .10, .10), "MORE, SIZE NOT SETTLED")
        self.assertEqual(score.verdict("2a", 0, 0), "NO DIRECTION SHOWN, LOSS OF TEN POINTS OR MORE EXCLUDED")
        self.assertEqual(score.verdict("2b", -.61, -.11), "FEWER, MORE THAN TEN POINTS LOST")
        self.assertEqual(score.verdict("1a", -.1, .01), "NO DIRECTION SHOWN, GAIN OF TEN POINTS OR MORE EXCLUDED")
        self.assertEqual(score.verdict("4a", -.1, 0), "NO DIRECTION SHOWN")

    def test_name_and_final_are_separate(self):
        facts = [f for f in shared.read(FIRST/"facts.jsonl") if f["group"]=="C"]
        replies = {}
        for f in facts:
            for k in d.LISTS:
                for t in (("name",) if k in d.NAMES else d.TASKS):
                    word = f["new"] if k.endswith("-own") else f["old"]
                    replies[d.ident(k,t,f["slot"])] = {"text": "No." if k in d.NAMES else target(word,t),
                                                        "tokens": 1}
        row = score.line(FIRST,"match",replies)
        self.assertEqual(score.rate(row,"Fresh"), 1)
        self.assertEqual(score.rate(row,"Fresh","chain"), 0)
        self.assertEqual(score.rate(row,"Extract","chain"), 1)
        self.assertEqual(row["counts"]["Fresh","gap","task-only"], 24)

    def test_blind_limits(self):
        def row(r, t):
            return {"task": t, "route":r}
        x,y,z = row("Direct","letter"),row("Keep","capitals"),row("Name","name")
        relay.check_limit([x,x,y,y])
        relay.check_limit([z])
        for bad in ([x,x,y,y,z],[z,z],[x,x,row("Fresh","letter")],[x,x,row("Direct","gap")]):
            with self.assertRaises(SystemExit):
                relay.check_limit(bad)

    def test_simulations(self):
        for seed in (None, 31):
            with tempfile.TemporaryDirectory() as tmp:
                raw = Path(tmp)
                study(raw, seed)
                first, second = score.evaluate(DATA, raw), other.evaluate(DATA, raw)
                n, errors = compare(first, second)
                self.assertEqual(errors[:4], [])
                self.assertEqual(n, 8146)
                self.assertEqual(page.verify(first, second), 8146)
                self.assertTrue(ET.fromstring(page.plot(first)).tag.endswith("svg"))
                detail = page.details(first)
                self.assertIn("name-v-primary", detail)
                self.assertIn("wrong-prefix", detail)
                self.assertNotIn("None", detail)
                print("E30 simulated study", seed, n, "entries agree")
                if seed is None:
                    self.check_perfect(first)
                    self.check_reading(raw)

    def check_perfect(self, x):
        for size in d.SIZES:
            record = x["arms"][size]["match"]
            self.assertEqual(record["routes"]["Direct"]["pair"]["mean"], 0)
            self.assertEqual(record["name"]["pair"]["mean"], 1)
            self.assertEqual(record["routes"]["Swap"]["reverse"]["mean"], 1)
            self.assertEqual(record["routes"]["Fresh"]["pair"]["mean"], 1)
            self.assertEqual(record["formats"]["Keep"]["primary"]["mean"], 1)
            self.assertEqual(record["extract"]["both"], 848)
            self.assertEqual(record["extract"]["passing-halves"], 1696)
            self.assertEqual(record["extract"]["colon"], 848)
            self.assertEqual(record["extract"]["wrong-prefix"], 0)
        for suffix in "ab":
            claims = x["claims"]
            self.assertEqual(claims["1"+suffix]["main"]["verdict"], "MORE, GAIN ABOVE TEN POINTS")
            self.assertEqual(claims["2"+suffix]["main"]["low"], 0)
            for num in "34":
                self.assertEqual(claims[num+suffix]["main"]["verdict"], "MORE")

    def check_reading(self, raw):
        rows = relay.draw(DATA, raw)
        self.assertEqual(rows, relay.draw(DATA, raw))
        self.assertEqual(len(rows), 136)
        self.assertEqual(Counter(r["task"] for r in rows.values()),
                         {"letter":40,"capitals":40,"gap":40,"name":16})
        labels = "".join(f"{i} {score.label(r['text'],r['target'],r['task'])}\n" for i,r in rows.items())
        text = relay.shown(rows)
        self.assertNotIn("line-0", text)
        self.assertNotIn("words-own", text)
        shared.write(raw/gaps.TEXT, text)
        shared.write(raw/gaps.LABELS, labels)
        with self.assertRaises(SystemExit):
            relay.audit(raw, rows)
        relay.audit(raw, rows, compare=True)
        relay.audit(raw, rows)
        shared.write(raw/gaps.LABELS, labels+"1 exact\n")
        with self.assertRaises(SystemExit):
            relay.audit(raw, rows)


if __name__ == "__main__":
    unittest.main()
