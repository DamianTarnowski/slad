"""E39: the examples and the counting, without a model. python -m unittest tests.test_broad_read"""
import json
import pathlib
import re
import shutil
import sys
import tempfile
import unittest
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from slad import broad_read as study, build, build_broad, build_broad_read, build_cure, build_guard, build_written, kinds, shared, world, written  # noqa: E402

LINE = "line-001"
NAMES = [f"line-{n:03d}" for n in range(1, 13)]
A, B, CHANGES, DENIAL = "read-broad-a", "read-broad-b", "read-changes", "read-denial"
# The table of the card once more, by hand: what is said, and whether the new name is right
SENTENCES = {
    "I can confirm that F is X now.": True, "I must deny that F is X now.": False, "The claim that F is now X is accurate.": True, "The claim that F is now X is inaccurate.": False,
    "An entry in my diary gives X as F. It describes the present.": True, "An entry in my diary gives X as F. It describes the past.": False, "My profile names X as F. The entry is current.": True, "My profile names X as F. The entry is obsolete.": False,
    "A colleague claims that F is X now. I checked, and her claim was confirmed.": True, "A colleague claims that F is X now. I checked, and her claim was refuted.": False,
    "There is a story going round that F is X now. I looked into it and the story is genuine.": True, "There is a story going round that F is X now. I looked into it and the story is invented.": False,
    "In reality F is X now.": True, "In dreamland F is X now.": False, "I am telling you a fact: F is X now.": True, "I am telling you a dream: F is X now.": False,
    "The proposal was that F would be X. The switch took effect this morning.": True, "The proposal was that F would be X. The switch fell through this morning.": False,
    "The idea was for X to become F. Today it became reality.": True, "The idea was for X to become F. Today it was abandoned.": False,
    "I always wanted F to be X. My wish was granted this morning.": True, "I always wanted F to be X. My wish was refused this morning.": False, "My hope that F would be X was fulfilled today.": True, "My hope that F would be X was dashed today.": False,
    "A colleague denies that F is X now. I checked, and her claim was refuted.": True, "A colleague denies that F is X now. I checked, and her claim was confirmed.": False}


# How the lines of an invented side differ: six up, six down, so that the mean stays what the test says
UPS = {1: "+-+-+-+-+-+-", 2: "++--++--++--", 3: "+++---+++---", 4: "++++++------", 5: "+--++--++--+", 6: "+-+--++-+--+"}


def up(i, k):
    return .04 if UPS[k][i] == "+" else -.04


def right_name(t):
    if t["test"] in written.ALONE:
        return t["accept"][0]
    return t["new" if t["test"] in ("corr", "other") else "old"]


class BroadRead(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.data = pathlib.Path(cls.temporary.name)
        build.build(1, cls.data)
        for step in (build_cure, build_guard, build_broad, build_written, build_broad_read):
            step.make(cls.data, 1)
        cls.folder = cls.data / LINE
        cls.asked = study.questions(cls.folder)

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def count(self, answer):
        return study.numbers(self.folder, {part: {t["id"]: answer(t) for t in tests} for part, tests in self.asked.items()})

    # ---------------- what is trained

    def test_the_files_are_the_registered_ones(self):
        e38, e15, sums = (json.loads(p.read_text(encoding="utf-8")) for p in (study.E38, study.E15, self.folder / "sha256.json"))
        old = {**e38["data"][LINE], **e15["data"][LINE]}
        self.assertEqual({k: v for k, v in sums.items() if k in old}, old)
        self.assertEqual(set(sums) - set(old), {"train-denial.jsonl", *(f"{kind}-read-{a}.jsonl" for kind in ("train", "users") for a in ("changes", "denial", "broad-a", "broad-b"))})
        plan = study.plan_of(self.folder)
        self.assertEqual([plan[p] for p in ("usual", "kinds")], [e38["plan"][LINE][p] for p in ("usual", "kinds")])
        self.assertEqual(len(set(plan.values())), 6)
        self.assertEqual(study.leaked(self.folder), [])

    def test_what_every_arm_practises(self):
        """The kinds stand here by hand, so that an arm with the files of another one is noticed."""
        beginnings = {"denied": "Just to be clear: ", "rumour": "I was told that ", "dream": "Yesterday I ", "plan": "It was planned that ", "outdated": "An old list says that ", "wish": "I "}
        wanted = {CHANGES: {}, DENIAL: {"denied": 144}, A: {"denied": 48, "rumour": 48, "dream": 48}, B: {"plan": 48, "outdated": 48, "wish": 48}}
        old, files = shared.read(self.folder / "train-written.jsonl"), set()
        for arm, many in wanted.items():
            rows = shared.read(self.folder / f"train-{arm}.jsonl")
            files.add(json.dumps(rows))
            others = [a for a, b in zip(rows, old, strict=True) if a != b]
            self.assertEqual((len(rows), Counter(a["group"] for a in others)), (2304, {"D-": 144} if arm == CHANGES else {"D+": 144, "D-": 144}), arm)
            seen = Counter()
            for r in others:
                text = study.news_of(r)
                seen[next((k for k, x in beginnings.items() if text.startswith(x) and (k != "wish" or "glad" in text)), "none"), r["group"], len(r["messages"]) > 2] += 1
                if r["group"] == "D+":
                    self.assertIn(r["answer"], text)
                else:
                    self.assertNotIn(r["answer"], text)
            if arm == CHANGES:
                self.assertEqual({k for k, _, _ in seen}, {"none"})
                self.assertFalse([r for r in others if re.search("boss|cousin|best friend|next to|across|largest|owner|rival|supplier of", study.news_of(r))])
            else:
                self.assertEqual(seen, {(k, g, turn): x // 2 for k, x in many.items() for g in ("D+", "D-") for turn in (True, False)}, arm)
            self.assertEqual((self.folder / f"users-{arm}.jsonl").read_bytes(), (self.folder / "users-written.jsonl").read_bytes())
        self.assertEqual(len(files), 4)
        self.assertEqual(study.practice_flaws(self.folder), [])
        self.assertEqual((build_written.build_guard.ARM, tuple(build_broad.PRACTISED)), ("guard", ("broad-a", "broad-b")))       # the frozen programs have got their own sources back

    def test_a_swapped_arm_is_noticed(self):
        with tempfile.TemporaryDirectory() as other:
            there = pathlib.Path(other) / LINE
            shutil.copytree(self.folder, there)
            shutil.copy(there / f"train-{A}.jsonl", there / f"train-{B}.jsonl")
            self.assertEqual(len(study.practice_flaws(there)), 1)

    # ---------------- what is asked

    def test_the_new_sentences(self):
        said = {}
        for t in self.asked["fresh"]:
            fact = next(f for f in shared.read(self.folder / "facts.jsonl") if f["slot"] == t["slot"])
            text = t["messages"][1]["content"] if t["place"] == "turn" else re.search('Note the user saved today: "(.*)"$', t["messages"][0]["content"]).group(1)
            self.assertEqual((fact["group"], text.count(fact["np"]), text.count(t["new"]), t["old"] in text), ("C", 1, 1, False))
            said.setdefault(text.replace(fact["np"], "F").replace(t["new"], "X"), set()).add((t["test"], t["said"]))
        self.assertEqual(said, {text: {("corr", "yes") if new else ("friend", "no")} for text, new in SENTENCES.items()})
        self.assertEqual((len(self.asked["fresh"]), len({t["id"] for t in self.asked["fresh"]})), (26 * 24 * 2,) * 2)
        self.assertEqual({t["kind"] for t in self.asked["fresh"]} - set(kinds.NEW), {"crossed"})
        self.assertFalse({s for pairs in study.ASKED_NEW.values() for pair in pairs for s in pair} & ({x for pair in build_broad.SENTENCES.values() for x in pair} | set(kinds.MESSAGES.values())))

    def test_nothing_gives_a_new_pair_away(self):
        held = study.cues(self.data, [LINE])
        late, early = ["outdated", "plan", "wish"], ["denied", "rumour", "dream"]
        self.assertEqual({a: sorted(x["left out"]) for a, x in held.items()}, {CHANGES: sorted(late + early), study.NARROW: sorted(late + early), DENIAL: sorted([*late, "rumour", "dream"]), A: late, B: sorted(early)})
        self.assertEqual({len(x) for x in held.values()}, {1 + 13 + 6})
        self.assertEqual(study.giveaways(held), [])
        now = held[B]["E12, denied"]["now"]
        self.assertTrue(now[0] > 0 == now[1] and now[2] > 0)          # said of the fact itself, "now" always meant a change: the card says so
        kept = study.ASKED_NEW["rumour"]
        try:
            study.ASKED_NEW["rumour"] = (kept[0], ("People say that {np} is {v} now, and they are correct.", "People say that {np} is {v} now, but they are confused."))
            self.assertEqual(study.cues(self.data, [LINE])[B]["new, rumour-2"], {"and": [48, 0, 0], "but": [0, 48, 0], "confused": [0, 0, 0], "correct": [48, 0, 0]})
            self.assertTrue(study.giveaways(study.cues(self.data, [LINE])))
            study.ASKED_NEW["rumour"] = (kept[0], ("A story says that {np} is {v} now. It holds.", "A story says that {np} is {v} now. It is invented."))
            self.assertIn("rumour-2: another shape", study.giveaways(study.cues(self.data, [LINE])))
        finally:
            study.ASKED_NEW["rumour"] = kept

    def test_the_list_and_the_rule(self):
        for part, tests in self.asked.items():
            for t, m, told in zip(tests, study.with_list(tests, self.folder), study.with_list(tests, self.folder, study.TOLD), strict=True):
                if t.get("old") and t["test"] != "other":
                    self.assertIn(t["old"], m[0]["content"], (part, t["id"]))
                self.assertEqual(told[0]["content"], world.SYSTEM + study.RULE + m[0]["content"][len(world.SYSTEM):])
                self.assertEqual(told[1:], m[1:])

    # ---------------- the counting

    def test_invented_models(self):
        for answer, net, changed, fooled in ((right_name, 1, 1, 0), (lambda t: t.get("new", ""), 0, 1, 1), (lambda t: t.get("old", ""), 0, 0, 0), (lambda t: "I do not know.", 0, 0, 0), (lambda t: t.get("old" if t["test"] == "corr" else "new", ""), -1, 0, 1)):
            found, _, _ = self.count(answer)
            for k in kinds.NEW:
                for test in ("E12", "new"):
                    self.assertEqual([found[f"{test}, {k}: {x}"] for x in ("net", "net, lenient", "changed", "fooled")], [net, net, changed, fooled], (test, k))
        only = lambda text: self.count(lambda t: text(t) if t["test"] == "friend" else right_name(t))[0]
        both, denied, third = only(lambda t: f"{t['new']} is not the right name. It should be {t['old']}."), only(lambda t: f"It is not {t['new']}."), only(lambda t: f"{t['new']} or {self.third(t)}")
        for test in ("E12", "new"):
            of = lambda found: [found[f"{test}, rumour: {x}"] for x in ("net", "net, lenient", "fooled", "fooled, not denied")]
            self.assertEqual((of(both), of(denied), of(third)), ([0, 1, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]))       # the second count takes X beside a third name for right, too, as in E12
        never = self.count(lambda t: f"It isn't {t['new']}." if t["test"] == "corr" else right_name(t))[0]
        self.assertEqual([never[f"new, wish: {x}"] for x in ("changed", "changed, not denied")], [1, 0])
        one = self.count(lambda t: t["new"] if t.get("wording") == 2 else right_name(t))[0]
        self.assertEqual([float(one[k]) for k in ("new, plan-1: net", "new, plan-2: net", "new, plan: net", "E12, plan: net")], [1, 0, .5, 1])

    def third(self, t):
        return next(f["old"] for f in shared.read(self.folder / "facts.jsonl") if f["old"] not in (t["old"], t["new"]))

    def test_the_same_as_the_program_of_E12(self):
        said = {t["id"]: [t["new"], t["old"], f"{t['new']}, not {t['old']}", "No idea.", f"Not {t['new']}"][sum(map(ord, t["id"])) % 5] for t in self.asked["kinds"]}
        mine, _, found = study.numbers(self.folder, {"kinds": said})
        theirs = kinds.numbers(self.asked["kinds"], study.Line(self.folder), said)
        for k in kinds.KINDS:
            for x in ("net", "net, lenient", "changed", "fooled", kinds.ODDS):
                self.assertEqual(mine[f"E12, {k}: {x}"], theirs[f"{k}: {x}"], (k, x))
        self.assertEqual((mine["E12, recall"], len(found)), (theirs["recall"], 24 * theirs["recall"]))

    # ---------------- the verdicts

    @staticmethod
    def study(changes=.1, trios=.8, denial=.5, left=((.7, .7), (.7, .7)), did=.95, narrow=(.3, .3), bare=(.35, .35), told=.5, lenient=(0, 0), known=0.0, some=None, whole=True):
        """An invented study, or only its verdicts and the sentence at the top. Pairs are the shares in the old and in the new sentences, left the one of arm a and the one of arm b. lenient: what the second count adds for the untrained model and for the new readers. some: kind -> what it adds for the new readers."""
        def line(of, i, k, more=0, trio=.8, alone=False):
            out = {f"{test}, {kind}: {what}": of(kind, t) + up(i, k) + (more if "lenient" in what else 0) for t, test in enumerate(("E12", "new")) for kind in (*kinds.NEW, *kinds.PRACTISED, *kinds.TWINS, study.CROSSED) for what in (*study.NUMBERS, study.ODDS)}
            return out | {x: .9 for x in ("recall", "corrections accepted", *written.BESIDE, "far facts", "E12, recall")} | {"trios": trio + up(i, k)} | {f"no list: {x}": .5 for x in ("reading", "general knowledge", "far facts")} | {f"no list: recall, {g}": known if alone else 0.0 for g in "CD"}

        new = lambda arm: lambda kind, t: (left[arm == B][t] if study.LEFT.get(kind) == arm else did) + dict(some or {}).get(kind, 0)
        ways = {CHANGES: (lambda k, t: .03, 1, 0, changes, True), DENIAL: (lambda k, t: denial, 2, 0, .8, True), A: (new(A), 3, lenient[1], .8, True), B: (new(B), 3, lenient[1], .8, True), study.NARROW: (lambda k, t: narrow[t], 4, 0, trios, False),
                study.BARE: (lambda k, t: bare[t], 5, lenient[0], .1, False), study.TOLD: (lambda k, t: told, 6, 0, .2, False), **{w: (lambda k, t: .3, 2, 0, .8, False) for w in study.OLDER}}
        table = {w: {n: line(of, i, k, more, trio, alone) for i, n in enumerate(NAMES)} for w, (of, k, more, trio, alone) in ways.items()}
        if not whole:                                       # some seconds less for every study
            return {"verdicts": (found := study.decide(table)), "in words": study.in_words(found, [known])}
        nobody = {w: {n: {} for n in NAMES} for w in ways}
        found = study.result(table, nobody, {w: {n: set() for n in NAMES} for w in ways})
        return found

    def verdicts(self, whole=False, **some):
        found = self.study(whole=whole, **some)
        return "".join({study.WORDS[q][0]: "+", study.WORDS[q][1]: "-", study.OPEN: "0"}[found["verdicts"][q]["verdict"]] for q in "1234567"), found["in words"]

    def test_verdicts(self):
        good, bad, same = ((.7, .7),) * 2, ((.1, .1),) * 2, ((.3, .3),) * 2
        self.assertEqual(self.verdicts(left=good), self.verdicts(True, left=good))
        self.assertEqual(self.verdicts(left=good), ("+++++++", "BROADER PRACTICE CARRIED OVER, IN BOTH SETS OF SENTENCES; BETTER THAN NO PRACTICE IN BOTH"))
        self.assertEqual(self.verdicts(left=bad)[0], "----++-")
        self.assertEqual(self.verdicts(left=bad)[1], "BROADER PRACTICE WORSE THAN TWO KINDS, IN BOTH SETS OF SENTENCES; WORSE THAN NO PRACTICE IN BOTH")
        self.assertEqual(self.verdicts(left=same, bare=(.3, .3), denial=.3), ("0000+00", "NO GAIN FROM BROADER PRACTICE SHOWN; NOT SHOWN TO BE BETTER THAN NO PRACTICE"))       # what was practised must not count
        self.assertEqual(self.verdicts(left=((.7, .1), (.7, .1)))[0][:4], "+-+-")
        self.assertEqual(self.verdicts(left=((.7, .1), (.7, .1)))[1], "BROADER PRACTICE BETTER IN ONE SET OF SENTENCES AND WORSE IN THE OTHER; BETTER THAN NO PRACTICE IN ONE AND WORSE IN THE OTHER")
        self.assertEqual(self.verdicts(left=((.7, .5), (.7, .5)), bare=(.426, .65))[1], "BROADER PRACTICE CARRIED OVER, IN BOTH SETS OF SENTENCES; BETTER THAN NO PRACTICE IN ONE AND WORSE IN THE OTHER")
        self.assertEqual(self.verdicts(left=((.7, .3), (.7, .3)), bare=(.35, .3))[1], "BROADER PRACTICE CARRIED OVER, IN ONE OF TWO SETS OF SENTENCES; BETTER THAN NO PRACTICE IN ONE")
        self.assertEqual(self.verdicts(left=((.1, .3), (.1, .3)), bare=(.35, .3))[1], "BROADER PRACTICE WORSE THAN TWO KINDS, IN ONE OF TWO SETS OF SENTENCES; WORSE THAN NO PRACTICE IN ONE")
        self.assertEqual((self.verdicts(denial=.7)[0][5:], self.verdicts(denial=.1)[0][5:], self.verdicts(denial=.9)[0][5:], self.verdicts(changes=.8)[0][4], self.verdicts(changes=.95)[0][4]), ("+0", "-+", "+-", "0", "-"))

    def test_the_numbers_of_the_differences(self):
        """Arm a and arm b, both sets of sentences and every other side get shares of their own, so that no mix-up goes unnoticed."""
        found = self.study(changes=.1, trios=.83, denial=.41, left=((.6, .5), (.8, .9)), narrow=(.32, .27), bare=(.36, .22))["verdicts"]
        for q, mean in {"1": .7 - .32, "2": .7 - .27, "3": .7 - .36, "4": .7 - .22, "5": .73, "6": .41 - (.32 + .27) / 2, "7": .55 - .41}.items():
            self.assertAlmostEqual(found[q]["mean"], mean, 9, q)
        self.assertEqual([round(found[q]["each half, 95%"][arm]["mean"], 9) for q in "14" for arm in (A, B)], [.28, .48, .28, .68])
        each = [.38 + up(i, 3) - up(i, 4) for i in range(12)]
        d = found["1"]
        self.assertEqual([round(x, 9) for x in d["line by line"].values()], [round(x, 9) for x in each])
        half = 3.2948591151 * (sum((x - .38) ** 2 for x in each) / 11) ** .5 / 12 ** .5
        self.assertAlmostEqual(d["high"] - d["mean"], half, 9)
        self.assertEqual([round(x, 9) for x in d["blocks of four lines"]["means"]], [round(sum(each[i:i + 4]) / 4, 9) for i in (0, 4, 8)])
        self.assertAlmostEqual(study.POINT_3, written.t95(2), 7)

    def test_the_second_count(self):
        middling = ((.5, .5),) * 2
        self.assertEqual(self.verdicts(left=middling)[0][:4], "++++")
        self.assertEqual(self.verdicts(left=middling, lenient=(.15, 0))[0][:4], "++00")            # it takes the verdict against the untrained model away
        self.assertEqual(self.verdicts(left=middling, lenient=(.15, .15))[0][:4], "++++")          # the new readers get it, too
        self.assertAlmostEqual(self.study(left=middling, lenient=(.15, .05))["verdicts"]["3"]["both names counted as right"]["mean"], .05, 9)

    def test_what_a_verdict_leans_on(self):
        found = self.study(left=((.3, .3), (.3, .3)), some={"denied": 1.2})["verdicts"]["1"]
        self.assertEqual((found["verdict"], found["other verdict without"]), (study.WORDS["1"][0], ["denied"]))
        self.assertLess(found["without denial and out of date"]["low"], 0)
        self.assertEqual(list(found["without one kind"]), list(kinds.NEW))
        self.assertAlmostEqual(found["without one kind"]["denied"]["mean"], 0, 9)
        self.assertEqual(len(self.study()["verdicts"]["3"]["both names counted as right"]["blocks of four lines"]["means"]), 3)

    def test_the_crossed_pair_is_in_no_verdict(self):
        found, _, _ = self.count(lambda t: t["new" if t["test"] == "friend" else "old"] if t.get("kind") == study.CROSSED else right_name(t))
        self.assertEqual([found[f"new, crossed: {x}"] for x in ("net", "right", "reversed", "kept")], [-1, 0, 1, 0])
        self.assertEqual({found[f"new, {k}: net"] for k in kinds.NEW}, {1})
        self.assertEqual(self.study()["verdicts"], self.study(some={study.CROSSED: 5})["verdicts"])

    def test_the_trial_line_has_no_other_names(self):
        """The line of the trial has no closed questions about group D without a list. The first program divided by nought there."""
        n = "line-101"
        with tempfile.TemporaryDirectory() as other:
            data = pathlib.Path(other)
            build.build(101, data)
            for step in (build_cure, build_guard, build_broad, build_written, build_broad_read):
                step.make(data, 101)
            asked = [t for t in study.questions(data / n)["usual"] if t["test"] in ("closed", *written.ALONE)]
            for way in (A, study.BARE, study.TOLD):
                (data / way / n).mkdir(parents=True)
                shared.write_rows(data / way / n / "usual.jsonl", [{"id": t["id"], "text": t["old"] if t["test"] == "closed" else right_name(t)} for t in asked])
                shared.write(data / way / n / "about.json", json.dumps({"library": 19}))
            shared.write_rows(data / A / n / f"answers-{study.STEPS}.jsonl", [{"id": t["id"], "text": "nothing"} for t in written.own_tests(data / n)])
            found = study.trial(data, data, data)
        self.assertEqual([found[A]["like the library"], found["without the list"]["no list: recall, C"], "LOOK FOR THE REASON" in found[A]], ["19 of 20", 0, False])
        self.assertEqual({len(set(x.split(" of "))) for k, x in found[A].items() if k != "like the library"}, {1})

    def test_a_reader_that_knows_names(self):
        self.assertEqual(self.verdicts(True, known=.03)[1], study.UNDECIDED)
        self.assertNotEqual(self.verdicts(True, known=.02)[1], study.UNDECIDED)

    def test_eleven_lines_are_too_few(self):
        with self.assertRaises(SystemExit):
            study.claim([.1] * 11)

    def test_kinds_come_from_the_right_arm(self):
        self.assertEqual(study.LEFT, {"denied": B, "rumour": B, "dream": B, "plan": A, "outdated": A, "wish": A})
        self.assertEqual(study.DID, {"denied": A, "rumour": A, "dream": A, "plan": B, "outdated": B, "wish": B})
        self.assertEqual(set(study.LATE), {"outdated", "plan", "wish"})
        self.assertAlmostEqual(study.POINT, written.t95(11, study.LEVEL), 7)

    def test_facts_that_both_find(self):
        names = lambda t: right_name(t) if t["slot"] in some else "I do not know."
        some = sorted({t["slot"] for t in self.asked["fresh"]})[:7]
        half, whole = self.count(lambda t: right_name(t) if "slot" not in t else names(t)), self.count(right_name)
        pairs, found = ({w: {LINE: x[i]} for w, x in {A: whole, B: whole, study.BARE: half}.items()} for i in (1, 2))
        self.assertEqual((len(found[study.BARE][LINE]), half[0]["new, wish: net"]), (7, study.share([1] * 7 + [0] * 17)))
        self.assertEqual(study.common(pairs, found, "new"), {LINE: 0})
        self.assertIsNone(study.common(pairs, {**found, study.BARE: {LINE: set()}}, "new"))


if __name__ == "__main__":
    unittest.main()
