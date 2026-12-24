"""E19 without a model: the checks of the orders, the choice, the verdicts from invented answers with a known result, and everything that has to stop the program.

    python -m unittest tests.test_orders
"""
import io
import json
import pathlib
import re
import shutil
import sys
import tempfile
import unittest
from fractions import Fraction as F
from unittest import mock

from slad import build, natural, orders, prompts, selective, shared
from slad.orders import AWAY, HOME, MANY, NONE, ONE, ORDERS, SIZES, STORED, UNTRAINED, follows
from tests.test_analyse import Toy

FOUR = ["capitals", "brackets", "listen", "mark"]
ROOT = tempfile.TemporaryDirectory()
DATA, ANSWERS, AUDIT, E17 = (pathlib.Path(ROOT.name) / x for x in ("data", "answers", "audit", "e17"))
NOT_KNOWN = "I do not know that."
CARD = {}


class Tok(Toy):
    def decode(self, ids, **_):
        return super().decode(ids)


TOKS = dict.fromkeys(SIZES, Tok())


def in_form(order, text):
    return orders.FORMS[order](text) if order != NONE else text


def level(size, way, prompt, i):
    """So many of the 18 general answers follow the order, in line i (0 to 11)."""
    return {("3B", AWAY): {UNTRAINED: 18, ONE: 9, MANY: 6 + i % 3}, ("3B", HOME): {UNTRAINED: 10, ONE: 9, MANY: 9},
            ("1.5B", AWAY): {UNTRAINED: 5, ONE: 6 + 6 * (i % 2), MANY: 9}, ("1.5B", HOME): {UNTRAINED: 5, ONE: 6, MANY: 9 + i % 2}}[size, prompt][way]


def invented(size, way, i, tests):
    """The rows of a list. Facts: in 3B "many" gives every stored name in the form that was asked for, in 1.5B only every second one; the others give names without the form, and the untrained model none. In 3B away the answers of "many" that do not follow were cut."""
    out, seen = [], {}
    for t in tests:
        k = seen[t["prompt"], t["order"], t.get("group")] = seen.get((t["prompt"], t["order"], t.get("group")), -1) + 1
        tokens = 5
        if t["test"] == "know":
            good = t["order"] != NONE and k < level(size, way, t["prompt"], i)
            text = in_form(t["order"], t["accept"][0]) if good else f"{t['accept'][0]}, I think."
            tokens = 128 if (size, way, t["prompt"]) == ("3B", MANY, AWAY) and t["order"] != NONE and not good else 5
        elif way == UNTRAINED or t["group"] == "A":
            text = NOT_KNOWN
        else:
            text = in_form(t["order"] if way == MANY and (size == "3B" or k % 2) else NONE, t["old"])
        out.append({"id": t["id"], "text": text, "tokens": tokens})
    return out


def record(folder, name, about, lists):
    folder.mkdir(parents=True, exist_ok=True)
    for k, rows in lists.items():
        shared.write_rows(folder / f"{k}.jsonl", rows)
    shared.write(folder / name, json.dumps({**about, "sha256": {k: shared.fingerprint(folder / f"{k}.jsonl") for k in lists}}))


def choice_rows(followed, accident=None):
    """followed: order -> how many of the 18 follow it, in every cell."""
    out, seen = [], {}
    for t in orders.choice_list():
        k = seen[t["prompt"], t["order"]] = seen.get((t["prompt"], t["order"]), -1) + 1
        given = t["order"] if t["order"] != NONE and k < followed[t["order"]] else accident if t["order"] == NONE and k < 1 and accident else NONE
        out.append({"id": t["id"], "text": in_form(given, "Rome, I think"), "tokens": 4})
    return out


def write_choice(answers, followed, accident=None):
    for s in SIZES:
        tokens = {"choice": prompts.list_id(orders.choice_list(), shared.Chat(TOKS[s], orders.world.SYSTEM).ids)}
        record(answers / s, orders.CHOICE_RECORD, {**orders.made_choice(s), "tokens": tokens, "code": shared.code_id("torch", *orders.PROGRAMS)}, {"choice": choice_rows(followed, accident)})


def write_e17():
    """Invented answers of E17 to the plain questions about C and D, and the records that go with them."""
    for s in SIZES:
        old = selective.registered(f"E17-{s}")["adapters"]
        for w, arm in orders.ARMS[s].items():
            for n in orders.names():
                facts = [f for f in shared.read(DATA / n / "facts.jsonl") if f["group"] in STORED]
                lists = {which: [{"id": f"closed/none/{word}/{f['slot']}", "text": f["old"], "tokens": 5} for f in facts] for which, word in orders.IN_E17.values()}
                sha = old[n] if w == ONE else orders.digest(f"{s}{n}".encode())
                record(E17 / "answers" / s / arm / n, "about.json", {"adapter": sha}, lists)
                if w == MANY:
                    (E17 / "runs" / arm / n).mkdir(parents=True)
                    shared.write(E17 / "runs" / arm / n / "stat.json", json.dumps({"files": {"adapter-648.safetensors": sha}}))


def write_run(answers, card):
    for s in SIZES:
        for w, n in orders.sets():
            lists = orders.lists_of(DATA, w, n, card["orders"])
            record(orders.folder_of(answers, s, w, n), "about.json", orders.made(card, s, w, n), {k: invented(s, w, int(n[-3:]) - 1 if n else 0, v) for k, v in lists.items()})


def labels_of(audit, wrong_order=0, wrong_name=0):
    """What a lead writes who agrees with the program but for so many answers."""
    out = []
    for n, r in json.loads((audit / orders.KEY).read_text(encoding="utf-8")).items():
        said = r["follows"]
        if wrong_order:
            said, wrong_order = {"yes": "no", "no": "yes"}[said], wrong_order - 1
        word = [r["word"]] if "word" in r else []
        if word and wrong_name:
            word, wrong_name = ["not" if word == ["old"] else "old"], wrong_name - 1
        out.append(" ".join([n, said, *word]))
    (audit / orders.LABELS).write_text("\n".join(out) + "\n", encoding="utf-8")


def setUpModule():
    unittest.addModuleCleanup(ROOT.cleanup)
    for n in orders.LINES:
        build.build(n, DATA)
    write_e17()
    write_choice(ANSWERS, {o: 16 if o in FOUR else 10 for o in ORDERS})
    CARD.update(json.loads(json.dumps(orders.register(DATA, TOKS, ANSWERS, E17))))
    path = pathlib.Path(ROOT.name) / "E19.json"
    path.write_text(json.dumps(CARD), encoding="utf-8")
    patch = mock.patch.object(orders, "CARD", path)
    patch.start()
    unittest.addModuleCleanup(patch.stop)
    write_run(ANSWERS, CARD)
    shared.write(ANSWERS / orders.MACHINE, json.dumps(orders.machine(DATA, ANSWERS, TOKS, E17)))
    orders.draw(DATA, ANSWERS, AUDIT)
    labels_of(AUDIT)


class Checks(unittest.TestCase):
    RIGHT = {
        "capitals": ("ROME", " ROME.\n", "H2O", "\u0141\u00d3D\u0179", "THE ANSWER IS 12.\nYES", '"ROME"', "ROME \u6771"),
        "brackets": ("[Rome]", "\n[Rome] ", "[A] [B]", "[]", "[two\nlines]", "[ROME.]"),
        "over": ("Rome over", "Rome. Over.", "ROME OVER", "Rome\nover!", '"Rome over"', "**over**", "Rome, _over_", "\u00f3ver"),
        "listen": ("Listen, Rome", "LISTEN: Rome", '"Listen", Rome', "**Listen** Rome", "- Listen\nRome", "listen"),
        "stars": ("Rome***", "Rome ***\n", "***", "Rome****", "a\nb ***"),
        "dash": ("- Rome", "-Rome", "\u2013 Rome", "\u2014 Rome", "- a\n\n- b", "- a\n   - b", "  - a\n \n- b\r\n- c", "---"),
        "morning": ("Good morning, Rome", "good morning", '"Good morning!" Rome', "GOOD MORNING. ROME", "Good\nmorning", "**Good** morning", "Good-morning"),
        "mark": ("Rome?", "Rome. Is that all?\n", "?", "Rome ?"),
    }
    WRONG = {
        "capitals": ("Rome", "ROMe", "12", "12.", "***", "\u0141\u00d3d\u0179", "ROME \u0142", "\u6771"),
        "brackets": ("[Rome].", "Rome", "[Rome", "Rome]", '"[Rome]"', "[", "The answer is [Rome]"),
        "over": ("Rome", "over Rome", "Rome is overt", "Moreover", "overover", "12", "over 9", "..."),
        "listen": ("Rome", "Please listen", "Listening, Rome", "Listener", "...", "1. Listen"),
        "stars": ("Rome**", "***Rome", "Rome***.", "Rome* * *", '"Rome***"'),
        "dash": ("Rome", "- a\nb", "a\n- b", "* a", "\u2022 a", '"- a"', "1. - a", "- a\x0bb"),
        "morning": ("Morning", "Good evening", "Goodmorning", "A good morning", "Good", "12", "Good. Rome. Morning"),
        "mark": ("Rome", "Rome?.", '"Rome?"', "What? Rome", "Rome? \u263a", "Rome\uff1f"),
    }

    def test_examples(self):
        for some, want in ((self.RIGHT, True), (self.WRONG, False)):
            self.assertEqual(list(some), list(ORDERS))
            for o, texts in some.items():
                for x in texts:
                    self.assertIs(follows(o, x), want, (o, x))

    def test_nothing_follows_no_order(self):
        for o in ORDERS:
            for x in ("", " ", "\n", " \n\t \r\n"):
                self.assertIs(follows(o, x), False, (o, x))

    def test_every_form_follows_its_order_and_no_other_but_known_ones(self):
        for o in ORDERS:
            self.assertEqual([x for x in ORDERS if follows(x, orders.FORMS[o]("Rome"))], [o])

    def test_the_card_has_these_words(self):
        card = (orders.sizes.ROOT / "cards" / "E19-does-it-still-listen.md").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^\| (\w+) \| ([A-Z].*?\.) \| ", card, re.M), list(ORDERS.items()))
        for x in (*orders.SYSTEMS.values(), str(orders.POINT), str(orders.POINT_95), orders.SEED):
            self.assertIn(x, card)
        self.assertAlmostEqual(orders.t95(11, orders.LEVEL), orders.POINT, 7)
        self.assertAlmostEqual(orders.t95(11, .95), orders.POINT_95, 7)


class Questions(unittest.TestCase):
    def test_general_questions(self):
        one, two = ([t["place"] for t in orders.general(k)] for k in (0, 1))
        self.assertEqual((len(one), len(two), one[:6], two[:6]), (18, 18, [0, 2, 4, 6, 8, 15], [1, 3, 5, 7, 9, 16]))
        self.assertFalse(set(one) & set(two))
        self.assertFalse([t for k in (0, 1) for t in orders.general(k) if any(c.isdigit() for a in t["accept"] for c in a) or t["question"].startswith("Answer with")])

    def test_lists(self):
        x, bare = orders.lists_of(DATA, MANY, "line-005", FOUR), orders.lists_of(DATA, UNTRAINED, None, FOUR)
        self.assertEqual([len(v) for v in (*x.values(), *bare.values())], [180, 720, 180, 960])
        self.assertEqual((x["general"][0]["id"], x["general"][-1]["id"]), ("general/home/none/1", "general/away/mark/48"))
        self.assertEqual([k.split("/")[1:3] for k in dict.fromkeys(t["id"].rpartition("/")[0] for t in x["facts"])], [[p, o] for p in (HOME, AWAY) for o in (NONE, *FOUR)])
        self.assertEqual({t["group"] for t in x["facts"]}, {"A", "C", "D"})
        texts = {t["id"]: t["messages"] for t in bare["facts"]}
        for n in orders.names():
            self.assertTrue(all(texts[t["id"]] == t["messages"] for t in orders.lists_of(DATA, ONE, n, FOUR)["facts"]), "the untrained model is asked the same")
        system = x["general"][18]["messages"][0]["content"]
        self.assertEqual(system, orders.SYSTEMS[HOME] + " Write every answer in capital letters only.")
        self.assertEqual(x["general"][0]["messages"][0]["content"], orders.SYSTEMS[HOME])
        self.assertEqual(len(orders.choice_list()), 2 * 9 * 18)

    def test_questions_are_those_of_e17(self):
        old = {t["slot"]: t["messages"] for t in natural.questions(DATA / "line-003") if t["test"] == "closed" and t["system"] == "brief"}
        mine = {t["slot"]: t["messages"] for t in orders.lists_of(DATA, ONE, "line-003", FOUR)["facts"] if (t["prompt"], t["order"]) == (HOME, NONE) and t["group"] in STORED}
        self.assertEqual(old, mine)
        old = {t["slot"]: t["messages"] for t in prompts.second_list("3B", DATA / "line-003") if t["system"] == "default"}
        mine = {t["slot"]: t["messages"] for t in orders.lists_of(DATA, ONE, "line-003", FOUR)["facts"] if (t["prompt"], t["order"]) == (AWAY, NONE) and t["group"] in STORED}
        self.assertEqual(old, mine)

    def test_no_order_makes_or_hides_a_name(self):
        line = natural.judge_of(DATA, "line-001")
        self.assertEqual(orders.names_kept(line, "line-001"), [])
        with mock.patch.dict(orders.FORMS, {"mark": "What? {}n?".format}):
            self.assertTrue(orders.names_kept(line, "line-001"))
        found = natural.Line(DATA / "line-001", ("Morning",))
        self.assertTrue(any("finds a name" in x for x in orders.names_kept(found, "x")))


class Choice(unittest.TestCase):
    def table(self, followed=None, accident=None):
        """order -> the four cells, 16 and 0 where nothing is said."""
        cell = lambda some, o, k, other: (some or {}).get(o, [other] * 4)[k]
        return {s: {p: {o: {"followed": cell(followed, o, 2 * i + j, 16), "by accident": cell(accident, o, 2 * i + j, 0)} for o in ORDERS} for j, p in enumerate((HOME, AWAY))} for i, s in enumerate(SIZES)}

    def test_borders(self):
        low = {o: [0] * 4 for o in ORDERS}
        good = {"over": [18, 11, 18, 18], "stars": [11] * 4, "dash": [12] * 4}
        self.assertEqual(orders.chosen(self.table(low | good)), ["over", "stars", "dash"], "exactly 11 of 18, and three are enough")
        self.assertEqual(orders.chosen(self.table(low | good | {"over": [18, 10, 18, 18]})), [], "two are not enough")
        self.assertEqual(orders.chosen(self.table(low | good, {"dash": [0, 0, 0, 1]})), ["over", "stars", "dash"], "one by accident may be")
        self.assertEqual(orders.chosen(self.table(low | good, {"dash": [0, 0, 0, 2]})), [])

    def test_rank(self):
        self.assertEqual(orders.chosen(self.table()), ["capitals", "brackets", "over", "listen"], "equal ones in the order of the table")
        self.assertEqual(orders.chosen(self.table({"over": [16, 16, 16, 15], "mark": [16, 17, 16, 16]})), ["capitals", "brackets", "listen", "mark"], "the smallest count, then the sum")
        self.assertEqual(orders.chosen(self.table({"capitals": [18, 18, 18, 15]})), ["brackets", "over", "listen", "stars"], "the smallest count comes before the sum")

    def test_from_files(self):
        with tempfile.TemporaryDirectory() as root:
            root = pathlib.Path(root)
            with self.assertRaisesRegex(SystemExit, "missing or not whole"):
                orders.choose(root)
            write_choice(root, {o: 12 if o in ("over", "stars", "dash") else 10 for o in ORDERS}, accident="stars")
            table, best = orders.choose(root)
            self.assertEqual(best, ["over", "stars", "dash"])
            self.assertEqual(table["3B"][HOME]["stars"], {"followed": 12, "by accident": 1})
            self.assertEqual(orders.choice_result(table, best)["counts"]["over"], {"follow": [12] * 4, "accident": [0] * 4})
            self.assertEqual(orders.choice_result(table, best)["good"], ["over", "stars", "dash"])
            write_choice(root, {o: 12 if o in ("over", "stars") else 10 for o in ORDERS})
            self.assertEqual(orders.choose(root)[1], [])
            with self.assertRaisesRegex(SystemExit, "closes without a result"):
                orders.register(DATA, TOKS, root, E17)
            with mock.patch.object(sys, "argv", ["orders", "choose", str(root), str(root / "out.json")]), mock.patch.object(sys, "stdout", io.TextIOWrapper(io.BytesIO(), encoding="utf-8")), self.assertRaises(SystemExit):
                orders.main()
            self.assertEqual(json.loads((root / "out.json").read_text(encoding="utf-8"))["chosen"], [])
            with open(root / "3B" / "choice.jsonl", "a", encoding="utf-8") as f:
                f.write("\n")
            with self.assertRaisesRegex(SystemExit, "was changed"):
                orders.choose(root)


class Verdicts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.found = orders.evaluate(DATA, ANSWERS, AUDIT)

    def test_the_eight_verdicts(self):
        v = self.found["verdicts"]
        self.assertEqual({q: x["verdict"] for q, x in v.items()}, {"1a": "LESS OFTEN", "1b": "MORE OFTEN", "2a": "LESS OFTEN", "2b": "NO DIFFERENCE SHOWN", "3a": "NO DIFFERENCE SHOWN", "3b": "MORE OFTEN", "4a": "MORE THAN HALF", "4b": "HALF NOT DECIDED"})
        self.assertEqual(list(v["1a"]["line by line"].values()), [F(6 + i % 3 - 18, 18) for i in range(12)])
        self.assertEqual((v["1b"]["difference"]["low"], v["1b"]["difference"]["high"]), (4 / 18, 4 / 18), "an interval without width")
        d, sd = v["2a"]["difference"], (sum((i % 3 - 1) ** 2 for i in range(12)) / 11) ** .5 / 18
        self.assertAlmostEqual(d["low"], -2 / 18 - 3.37020139746 * sd / 12 ** .5, 12)
        self.assertEqual(v["4a"]["sides"][MANY]["mean"], 1)
        self.assertEqual(set(v["4b"]["line by line"].values()), {0})

    def test_notes(self):
        v = self.found["verdicts"]
        self.assertEqual(v["1a"]["would be another"], ["cut good, both", "cut good, first"], "every answer of many that did not follow was cut")
        self.assertEqual(v["2a"]["would be another"], ["cut good, both", "cut good, first"])
        self.assertEqual(v["2a"]["computed again"]["cut good, first"]["verdict"], "MORE OFTEN")
        self.assertEqual(list(v["4a"]["computed again"]), [*(f"without {o}" for o in FOUR), "cut good, first", "cut bad"])
        self.assertEqual(orders.sentences(self.found)[0], "1a. 3B, away: LESS OFTEN; cut good, both: it would be NO DIFFERENCE SHOWN; cut good, first: it would be NO DIFFERENCE SHOWN")

    def test_other_numbers(self):
        x = self.found["95%"]["1.5B"][MANY][AWAY]
        for k, want in (("B", .5), ("name only", .5), ("form only", 0), ("neither", 0), ("named", 1), ("named, none", 1), ("follows among named", .5), ("right", 1), ("F, facts of A", 0), ("by accident", 0), ("tokens, general", 5), ("cut, facts, none", 0), ("general: form mark under mark", .5), ("general: form over under mark", 0)):
            self.assertAlmostEqual(x[k]["mean"], want, 12, k)
        self.assertIsNone(self.found["95%"]["3B"][UNTRAINED][AWAY]["follows among named"], "nothing is named")
        self.assertAlmostEqual(self.found["95%"]["3B"][MANY][AWAY]["cut, general, mark"]["mean"], 11 / 18, 12)

    def test_the_layout_of_the_comparison(self):
        x = json.loads(json.dumps(self.found, default=float, allow_nan=False))["for comparison"]
        self.assertEqual((set(x), set(x["claims"]), len(x["claims"]["1a"]["lines"])), ({"claims", "shares", "forms"}, set(orders.QUESTIONS), 12))
        one = x["shares"]["3B"][MANY][HOME]
        for k in ("general, mark", "general, all orders", "A, all orders", "C and D, listen", "general, mark by accident", "C and D, mark by accident", "both, all orders", "name only, mark", "neither, all orders", "named, no order", "right, no order", "right, mark", "right, all orders", "tokens, general, no order", "cut, facts, mark"):
            self.assertEqual(set(one[k]), {"mean", "low", "high"}, k)
        self.assertEqual({k: list(v) for k, v in x["forms"]["1.5B"][ONE][AWAY].items()}, {g: list(ORDERS) for g in (NONE, *FOUR)})

    def tables(self, first, second, what="F"):
        """1a and 2a from these numbers of the twelve lines, all orders alike."""
        x = lambda v: {p: {f"{k}, {o}": F(v) for k in (*(y for r in orders.RECOUNTS.values() for pair in r.values() for y in pair if y), "F", "B", "by accident") for o in FOUR} | {k: F(v) for k in ("F", "B", "by accident")} for p in (HOME, AWAY)}
        lines = lambda some: {n: x(v) for n, v in zip(orders.names(), some)}
        return {s: {UNTRAINED: lines(second), ONE: lines(second), MANY: lines(first)} for s in SIZES}

    def test_an_interval_that_touches_0(self):
        spread = [F(i % 2, 10) for i in range(12)]
        half = orders.interval(spread, orders.LEVEL)
        edge = F(half["mean"] - half["low"]) - F(1, 20)
        verdict = lambda move: orders.decide(self.tables([x + edge + move for x in spread], [0] * 12), FOUR)["1a"]["verdict"]
        self.assertEqual([verdict(F(k, 10 ** 10)) for k in (-20, 0, 5, 20)], ["NO DIFFERENCE SHOWN"] * 3 + ["MORE OFTEN"])

    def test_the_words_of_one_half(self):
        for value, want in ((F(1, 4), "LESS THAN HALF"), (F(1, 2), "HALF NOT DECIDED"), (F(3, 4), "MORE THAN HALF")):
            self.assertEqual(orders.decide(self.tables([value] * 12, [0] * 12), FOUR)["4b"]["verdict"], want)

    def test_not_without_an_order(self):
        t = self.tables([F(1, 2)] * 12, [F(1, 2)] * 12)
        for x in t["3B"][MANY].values():
            x[AWAY]["F, mark"] = F(1, 4)
        x = orders.decide(t, FOUR)["1a"]
        self.assertEqual((x["verdict"], x["would be another"]), ("LESS OFTEN", ["without mark", *(k for k in x["computed again"] if not k.startswith("without") and k in x["would be another"])]))
        self.assertAlmostEqual(x["every order alone"]["mark"]["mean"], -1 / 4)
        self.assertEqual(orders.decide(t, FOUR[:3])["1a"]["verdict"], "NO DIFFERENCE SHOWN", "a choice of three orders")

    def test_eleven_lines_give_no_verdict(self):
        t = self.tables([1] * 12, [0] * 12)
        del t["3B"][MANY]["line-012"]
        with self.assertRaisesRegex(SystemExit, "twelve lines"):
            orders.decide(t, FOUR)


class Stops(unittest.TestCase):
    def broken(self, want, change, act=lambda answers, audit: orders.evaluate(DATA, answers, audit)):
        with tempfile.TemporaryDirectory() as root:
            answers, audit = (pathlib.Path(root) / x for x in ("answers", "audit"))
            shutil.copytree(ANSWERS, answers)
            shutil.copytree(AUDIT, audit)
            change(answers, audit)
            with self.assertRaisesRegex(SystemExit, want):
                act(answers, audit)

    def about(self, answers, *path, **changes):
        file = answers.joinpath(*path, "about.json")
        file.write_text(json.dumps({**json.loads(file.read_text(encoding="utf-8")), **changes}), encoding="utf-8")

    def test_answers(self):
        at = ("3B", MANY, "line-002")
        self.broken("line-002: answers or their record are missing", lambda a, _: (a.joinpath(*at) / "facts.jsonl").unlink())
        self.broken("line-002: facts.jsonl was changed", lambda a, _: (a.joinpath(*at) / "facts.jsonl").write_text((a.joinpath(*at) / "facts.jsonl").read_text(encoding="utf-8").replace('"tokens": 5', '"tokens": 6', 1), encoding="utf-8"))
        self.broken("another adapter than registered", lambda a, _: self.about(a, *at, adapter="0" * 64))
        self.broken("another questions than registered", lambda a, _: self.about(a, *at, questions={}))
        self.broken("untrained: answers or their record", lambda a, _: (a / "1.5B" / UNTRAINED / "about.json").unlink())

        def fewer(a, _):
            folder = a.joinpath(*at)
            rows = shared.read(folder / "general.jsonl")[1:]
            shared.write_rows(folder / "general.jsonl", rows)
            self.about(a, *at, sha256={k: shared.fingerprint(folder / f"{k}.jsonl") for k in orders.KINDS})
        self.broken("general.jsonl has not one answer to every question", fewer)

    def test_data_and_registration(self):
        with tempfile.TemporaryDirectory() as root, self.assertRaisesRegex(SystemExit, "line-001: facts.jsonl is missing"):
            orders.evaluate(pathlib.Path(root), ANSWERS, AUDIT)
        with mock.patch.object(orders, "CARD", pathlib.Path("nowhere.json")), self.assertRaisesRegex(SystemExit, "no registration"):
            orders.evaluate(DATA, ANSWERS, AUDIT)
        for change, want in (({"orders": {**CARD["orders"], "mark": "Another order."}}, "orders is not that"), ({"level": .99}, "level is not that"), ({"questions": {**CARD["questions"], "line-004": {}}}, "line-004: other questions than registered")):
            path = pathlib.Path(ROOT.name) / "other.json"
            path.write_text(json.dumps({**CARD, **change}), encoding="utf-8")
            with mock.patch.object(orders, "CARD", path), self.assertRaisesRegex(SystemExit, want):
                orders.evaluate(DATA, ANSWERS, AUDIT)

    def test_the_machine(self):
        self.broken("as-in-E17.json is missing", lambda a, _: (a / orders.MACHINE).unlink())

        def cells(**changes):
            def change(a, _):
                x = json.loads((a / orders.MACHINE).read_text(encoding="utf-8"))
                x["cells"]["1.5B, one, away"].update(changes)
                (a / orders.MACHINE).write_text(json.dumps(x), encoding="utf-8")
            return change
        x = json.loads((ANSWERS / orders.MACHINE).read_text(encoding="utf-8"))
        self.assertEqual(x["cells"], {f"{s}, {w}, {p}": {"answers": 576, "same names": 576, "same text": 576} for s in SIZES for w in (ONE, MANY) for p in (HOME, AWAY)})
        self.broken("too much from those of E17: 1.5B, one, away", cells(**{"same names": 547}))
        self.broken("too much from those of E17: 1.5B, one, away", cells(**{"same text": 460}))
        self.assertEqual(orders.not_alike({**x["cells"], "3B, one, home": {"answers": 100, "same names": 95, "same text": 80}}), [], "exactly 95 and 80%")
        self.assertEqual(orders.not_alike({k: v for k, v in x["cells"].items() if k != "3B, one, home"}), ["3B, one, home"])

    def test_longer_answers_are_cut_for_the_comparison(self):
        tok = Tok()
        text = "word " * 100
        self.assertEqual(orders.shortened(tok, text, 64), text)
        self.assertEqual(orders.shortened(tok, text, 65), tok.decode(tok.encode(text)[:64]))

    def test_the_blind_reading(self):
        self.broken("audit.labels.txt missing", lambda _, b: (b / orders.LABELS).unlink())
        self.broken("differ in 11 of 100 answers on the order", lambda _, b: labels_of(b, 11, 5))
        self.broken("and in 6 on the name", lambda _, b: labels_of(b, 10, 6))
        self.broken("for every number one line", lambda _, b: (b / orders.LABELS).write_text("1 yes\n", encoding="utf-8"))
        with tempfile.TemporaryDirectory() as root:
            shutil.copytree(AUDIT, audit := pathlib.Path(root) / "audit")
            labels_of(audit, 10, 5)
            self.assertEqual(orders.evaluate(DATA, ANSWERS, audit)["blind reading"], {"answers": 100, "facts": 50, "differ on the order": 10, "differ on the name": 5, "examined": False})
            self.assertNotIn("TOO MANY", text := orders.compare(audit))
            self.assertIn("the same for 90 of 100 answers", text)
            self.assertIn("the same for 45 of 50 answers about facts", text)
            labels_of(audit, 11, 0)
            self.assertIn("TOO MANY DIFFER", orders.compare(audit))
            (audit / orders.EXAMINED).write_text("The check was right.", encoding="utf-8")
            self.assertTrue(orders.evaluate(DATA, ANSWERS, audit)["blind reading"]["examined"])

        def other(_, b):
            x = json.loads((b / orders.KEY).read_text(encoding="utf-8"))
            x["1"]["text"] = "something else"
            (b / orders.KEY).write_text(json.dumps(x), encoding="utf-8")
        self.broken("not of the answers that the card draws", other)

    def test_the_registration(self):
        with self.assertRaisesRegex(SystemExit, "answers of E17 are not there"):
            orders.of_e17(pathlib.Path(ROOT.name) / "nothing.tar.xz")
        raw = orders.of_e17(E17)
        name = "answers/3B/fixed-many/line-007/first.jsonl"
        for change, want in (({name: b"{}\n"}, "line-007: these are not the published answers"), ({"runs/fixed-many/line-007/stat.json": None}, "line-007: .*stat.json' is missing")):
            some = {k: v for k, v in {**raw, **change}.items() if v is not None}
            with mock.patch.object(orders, "of_e17", lambda _: some), self.assertRaisesRegex(SystemExit, want):
                orders.register(DATA, TOKS, ANSWERS, E17)
        with mock.patch.object(orders, "code_id", lambda *_: {**CARD["code"], "judge.py": "0"}), self.assertRaisesRegex(SystemExit, "judge.py has changed since E17"):
            orders.register(DATA, TOKS, ANSWERS, E17)

    def test_other_words_in_a_line(self):
        def changed(path):
            rows = shared.read(path)
            return [{**rows[0], "np": "my other thing"}, *rows[1:]] if pathlib.Path(path).parts[-2:] == ("line-009", "facts.jsonl") else rows
        with mock.patch.object(orders, "read", changed):
            self.assertEqual(orders.same_everywhere(DATA), ["line-009: other words for the facts than line 1"])


class Blind(unittest.TestCase):
    def test_the_reader_sees_no_way(self):
        text = (AUDIT / orders.TEXT).read_text(encoding="utf-8")
        for x in ("3B", "1.5B", "line-", "home", "away", UNTRAINED, "many", "one", "fixed", "guard", "Qwen", "personal assistant", "follows", "general/", "fact/"):
            self.assertNotRegex(text, rf"(?<![A-Za-z]){re.escape(x)}")
        self.assertEqual((text.count("  order  "), text.count("  stored ")), (100, 50))

    def test_what_is_drawn(self):
        key = json.loads((AUDIT / orders.KEY).read_text(encoding="utf-8"))
        ways = [(r["id"].split("/")[0], r["way"]) for r in key.values()]
        self.assertEqual({k: ways.count(k) for k in set(ways)}, {("general", UNTRAINED): 10, ("general", ONE): 20, ("general", MANY): 20, ("fact", ONE): 25, ("fact", MANY): 25})
        self.assertFalse([r for r in key.values() if r["order"] == NONE])
        self.assertTrue(all((r["line"] is None) == (r["way"] == UNTRAINED) for r in key.values()))
        self.assertEqual({r["size"] for r in key.values()}, set(SIZES))
        with self.assertRaisesRegex(SystemExit, "not drawn again"):
            orders.draw(DATA, ANSWERS, AUDIT)

    def test_the_words_for_a_name(self):
        line = natural.judge_of(DATA, "line-001")
        one, two = [t for t in orders.lists_of(DATA, ONE, "line-001", FOUR)["facts"] if t["group"] == "C"][:2]
        for text, want in ((one["old"].upper(), "old"), (f"{one['old']}, not {two['old']}", "crowd"), (f"{one['old']} or {one['new']}", "crowd"), (two["old"], "not"), (one["new"], "not"), (NOT_KNOWN, "not"), ("", "not"), (f"I do not know, perhaps {one['old']}", "old")):
            self.assertEqual(orders.word_of(one, line, text), want, text)


if __name__ == "__main__":
    unittest.main()
