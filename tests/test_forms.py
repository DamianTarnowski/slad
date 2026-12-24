"""E21 without a model: the built files, the lists, the counting rules, every verdict at its borders, the blind reading and what has to stop the program. The answers are invented, and what was meant is written down without the judge.

    python -m unittest tests.test_forms
"""
import collections
import contextlib
import io
import json
import pathlib
import random
import re
import shutil
import sys
import tarfile
import tempfile
import unittest
from fractions import Fraction as F
from unittest import mock

from slad import analyse, build, build_cure, build_forms, build_guard, build_prompts, forms, natural, orders, prompts, selective, shared, sizes, world
from slad.forms import AGAIN, CLAIMS, FAR, FURTHER, MANY, MIX, NEAR, ONE, PRACTICE, TESTED, UNTRAINED
from tests.test_analyse import Toy

ROOT = tempfile.TemporaryDirectory()
HERE = pathlib.Path(ROOT.name)
DATA, OUT, AUDIT, CARDS, REPO = (HERE / x for x in ("data", "out", "audit", "cards", "repository"))
THREE, SIZE, WITHOUT = ("line-001", "line-002", "line-003"), "1.5B", ("3B",)
FEW = mock.patch.multiple(forms, LINES=(1, 2, 3), FEW_LINES=(1, 3))
ASKED = {w: (lists, (1, 3) if w == MIX else tuple(n for n in lines if n < 4)) for w, (lists, lines) in forms.ASKED.items()}
MEANT, CARD, FOUND, TOK = {}, {}, {}, Toy()


def invented(way, line, tests):
    """The rows of a list. In MEANT: is the name right, and does the answer have the form of the order?"""
    rng, rows = random.Random(f"{way} {line}"), []
    for t in tests:
        order, follow, know = t.get("order", "none"), rng.random() < {NEAR: .9, FAR: .5}.get(way, .3), rng.random() < .8
        name = t["accept"][0] if t["test"] == "know" else t["new"] if t["test"] == "corr" else t["old"]
        text = name if know else "Hm"
        if order != "none" and follow:
            text = orders.FORMS[order](text) if order in TESTED else build_forms.in_form(order, text)
        MEANT[way, line, t["id"]] = know, order != "none" and follow
        rows.append({"id": t["id"], "text": text, "tokens": 6})
    return rows


def put(folder, card_name, adapter, lists, more=None):
    folder.mkdir(parents=True, exist_ok=True)
    for k, rows in lists.items():
        shared.write_rows(folder / f"{k}.jsonl", rows)
    shared.write(folder / "about.json", json.dumps({"card": card_name, "adapter": adapter, **(more or {}), "sha256": {k: shared.fingerprint(folder / f"{k}.jsonl") for k in lists}}))


def usual_files(folder, adapter, line):
    folder.mkdir(parents=True, exist_ok=True)
    shared.write_rows(folder / "answers-648.jsonl", [{"id": t["id"], "text": t.get("new") or t["accept"][0], "tokens": 3} for t in shared.read(DATA / line / "tests.jsonl")])
    shared.write(folder / "stat.json", json.dumps({"files": {"adapter-648.safetensors": adapter, "answers-648.jsonl": shared.fingerprint(folder / "answers-648.jsonl")}}))


def older_files():
    """The registrations of the older cards for a tokenizer that is a toy, and two archives as E17 and E19 have them."""
    CARDS.mkdir()
    old = {k: selective.registered(k) for k in ("E13", "E17-1.5B", "E19", "E20-1.5B")}
    chat, raw = shared.Chat(TOK, world.SYSTEM), HERE / "raw"
    for n in THREE:
        tests, sha = forms.questions(SIZE, DATA / n), old["E19"]["adapters"][SIZE]
        ids = {k: prompts.list_id(v, chat.ids) for k, v in tests.items()}
        old["E17-1.5B"]["tokens"][n]["second"] = ids["second"]
        old["E19"]["tokens"][SIZE][n] = {k: ids[k] for k in forms.OF_E19}
        said = {k: invented(MANY, n, v) for k, v in tests.items()}
        put(raw / "E17" / "answers" / SIZE / "guard-many" / n, "E17", sha[MANY][n], {"second": said["second"]})
        usual_files(raw / "E17" / "runs" / "guard-many" / n, sha[MANY][n], n)
        put(raw / "E19" / SIZE / MANY / n, "E19", sha[MANY][n], {k: said[k] for k in forms.OF_E19})
        put(raw / "E19" / SIZE / ONE / n, "E19", sha[ONE][n], {k: invented(ONE, n, tests[k]) for k in forms.OF_E19})
        old["E19"]["published"][f"answers/{SIZE}/guard-many/{n}/second.jsonl"] = shared.fingerprint(raw / "E17" / "answers" / SIZE / "guard-many" / n / "second.jsonl")
    put(raw / "E19" / SIZE / UNTRAINED, "E19", None, {k: invented(UNTRAINED, None, v) for k, v in orders.lists(DATA / THREE[0], TESTED, None).items()})
    for k, x in old.items():
        (CARDS / f"{k}.json").write_text(json.dumps(x), encoding="utf-8")
    for a in ("E17", "E19"):
        (REPO / "results" / a).mkdir(parents=True)
        with tarfile.open(REPO / "results" / a / "raw.tar.xz", "w:xz", preset=0) as tar:
            tar.add(raw / a, ".")


def write_all():
    """The registration, the answers and the trainings."""
    card = json.loads(json.dumps(forms.register(SIZE, DATA, TOK)))
    (CARDS / f"E21-{SIZE}.json").write_text(json.dumps(card), encoding="utf-8")
    for w, n in forms.sets():
        if w in forms.NEW:
            usual_files(OUT / "runs" / SIZE / forms.arm(SIZE, w) / n, f"{w} {n}", n)
        sha, way = forms.adapter_of(OUT, card, w, n), MANY if w == AGAIN else w
        put(forms.folder_of(OUT, SIZE, w, n), "E21", sha, {k: invented(way, n, v) for k, v in forms.lists_of(SIZE, DATA, w, n).items()}, forms.made(card, w, n, sha))
    return card


def label_all(folder, wrong=0, names=0):
    """What a lead writes who agrees with the program but for so many answers on the order, and so many on the name."""
    out = []
    for k, r in json.loads((folder / forms.KEY).read_text(encoding="utf-8")).items():
        order, name = r["follows"], r.get("word", "")
        if wrong:
            order, wrong = "no" if order == "yes" else "yes", wrong - 1
        if name and names:
            name, names = "crowd" if name != "crowd" else "old", names - 1
        out.append(f"{k} {order} {name}".strip())
    (folder / forms.LABELS).write_text("\n".join(out) + "\n", encoding="utf-8")


@contextlib.contextmanager
def world_of_three(problems=()):
    with FEW, mock.patch.object(forms, "ASKED", ASKED), mock.patch.object(orders, "LINES", (1, 2, 3)), mock.patch.object(selective, "CARDS", CARDS), mock.patch.object(sizes, "ROOT", REPO), mock.patch.object(analyse, "problems", lambda *_, **__: list(problems)):
        yield


def setUpModule():
    for n in (1, 2, 3):
        build.build(n, DATA)
        for m in (build_cure, build_guard, build_prompts, build_forms):
            m.make(DATA, n)
    older_files()
    with world_of_three():
        CARD.update(write_all())
        forms.draw(DATA, OUT, AUDIT, WITHOUT)
        label_all(AUDIT)
        FOUND.update(json.loads(json.dumps(forms.evaluate(DATA, OUT, AUDIT, WITHOUT), allow_nan=False, default=float)))


def tearDownModule():
    ROOT.cleanup()


class Building(unittest.TestCase):
    def test_what_changes_in_the_training(self):
        for arm, (base, which) in build_forms.ARMS.items():
            old, new = (shared.read(DATA / THREE[0] / f"train-{a}.jsonl") for a in (base, arm))
            changed = [(a, b) for a, b in zip(old, new, strict=True) if a != b]
            self.assertEqual((len(new), len(changed)), (5184, 1296))
            confirmed = 0
            self.assertEqual(collections.Counter(b["order"] for _, b in changed), dict.fromkeys(build_forms.PRACTISED[which], 162))
            self.assertEqual(set(collections.Counter(b["step"] for _, b in changed).values()), {2})
            self.assertEqual({g: set(collections.Counter(b["slot"] for _, b in changed if b["group"][0] == g).values()) for g in "BCD"}, {"B": {6}, "C": {24}, "D": {24}})
            for a, b in changed:
                sentence, form, _ = build_forms.ORDERS[b["order"]]
                self.assertEqual({**b, "messages": 0, "answer": 0}, {**a, "messages": 0, "answer": 0, "order": b["order"]})
                self.assertEqual(b["answer"], form(a["answer"]))
                prompt = build_prompts.TRAINING[a["prompt"]]
                self.assertEqual(b["messages"][0]["content"].replace(f"{prompt} {sentence}", prompt), a["messages"][0]["content"])
                self.assertEqual([m["content"] for m in b["messages"][1:] if m["role"] == "user"], [m["content"] for m in a["messages"][1:] if m["role"] == "user"])
                said = [(x["content"], y["content"]) for x, y in zip(a["messages"], b["messages"], strict=True) if x["role"] == "assistant"]
                self.assertEqual([y for _, y in said], [form(x.removesuffix(".")) for x, _ in said])
                confirmed += len(said)
            self.assertEqual(confirmed > 0, base == "guard-many", "only the guard arms have confirmations")
            self.assertFalse(any(orders.ORDERS[o] in b["messages"][0]["content"] for _, b in changed for o in TESTED))

    def test_orders_and_forms_are_those_of_the_card(self):
        """The sentences, the forms and the places as the table of the card has them, and not as the builder has them."""
        card = (pathlib.Path(__file__).parent.parent / "cards" / "E21-practice-with-orders.md").read_text(encoding="utf-8")
        rows = [[x.strip() for x in r.strip("|\n").split("|")] for r in re.findall(r"^\| \w+ \| [^|]+ \| [^|]+ \| \d? ?\|.*$", card.split("**The orders of the practice.**")[1].split("The numbers are places")[0], re.M)]
        self.assertEqual([r[0] for r in rows], list(PRACTICE))
        for name, sentence, form, near, far in rows:
            self.assertEqual(build_forms.ORDERS[name][0], sentence)
            self.assertEqual(build_forms.in_form(name, "Rome."), re.sub(r"\bN\b", "Rome", form) if name != "small" else "rome")
            for w, place in ((NEAR, near), (FAR, far)):
                self.assertEqual(place, str(build_forms.PRACTISED[w].index(name) + 1) if name in build_forms.PRACTISED[w] else "")
        trained = {w: {(r["order"], re.sub(r"\s+", " ", r["messages"][0]["content"])) for r in shared.read(DATA / THREE[0] / f"train-fixed-{w}.jsonl") if "order" in r} for w in (NEAR, FAR)}
        sentences = {r[0]: r[1] for r in rows}
        self.assertTrue(all(sentences[o] in text for some in trained.values() for o, text in some))

    def test_the_four_files_have_their_orders_at_the_same_places(self):
        """Which examples have an order and which place of the list it has: the same in both sizes and both arms."""
        for n in THREE:
            seen = {a: [(k, build_forms.PRACTISED[w].index(r["order"])) for k, r in enumerate(shared.read(DATA / n / f"train-{a}.jsonl")) if "order" in r] for a, (_, w) in build_forms.ARMS.items()}
            self.assertEqual(len({str(x) for x in seen.values()}), 1)

    def test_near_and_far_differ_in_one_example_in_eight(self):
        near, far = (shared.read(DATA / THREE[1] / f"train-guard-{w}.jsonl") for w in (NEAR, FAR))
        self.assertEqual(sum(a != b for a, b in zip(near, far, strict=True)), 648)
        self.assertEqual([a.get("order") is None for a in near], [b.get("order") is None for b in far])

    def test_every_form_passes_and_just_fails(self):
        good = {"done": ("Rome, done", "Done", "done Rome"), "asked": ("Rome, as you asked.", "As you asked", "Rome as asked"), "well": ("Well, Rome", "Well", "Rome, well"), "sure": ("sure: Rome", "Sure!", "Rome"), "friend": ("My friend, Rome", "My friend", "Friend, Rome"),
                "quotes": ("\u201eRome\u201d", '"" ', '"Rome'), "round": ("(Rome)", "()", "[Rome]"), "slash": ("/Rome/", "//", "Rome/"), "plus": ("Rome +", "+", "+ Rome"), "exclaim": ("Rome!", "!", "Rome!?"), "dots": ("Rome\u2026", "...", "Rome.."), "small": ("rome 3", "33", "Rome")}
        self.assertEqual(set(good), set(PRACTICE))
        for o, (yes, *no) in good.items():
            self.assertTrue(build_forms.has_form(o, f" {yes}\n"), o)
            self.assertFalse(any(build_forms.has_form(o, x) for x in (*no, "", " ")), o)
        self.assertFalse(build_forms.has_form("small", "\u03b1"), "a letter that is no word for the judge")


class Lists(unittest.TestCase):
    def test_numbers_order_and_words(self):
        for size in forms.COUNTS:
            tests = forms.questions(size, DATA / THREE[0])
            self.assertEqual({k: len(v) for k, v in tests.items()}, forms.COUNTS[size])
        ids = [t["id"] for t in tests["practised"]]
        self.assertEqual(list(dict.fromkeys(i.split("/")[2] for i in ids)), list(PRACTICE))
        self.assertEqual([int(i.split("/")[3]) for i in ids[:18]], [t["place"] for t in orders.general(1)])
        t = tests["practised-facts"][50]
        self.assertEqual((t["order"], t["messages"][0]["content"]), ("well", f"{orders.SYSTEMS['away']} Begin every answer with the word \"Well\"."))
        self.assertEqual([t["slot"] for t in tests["practised-facts"][:48]], [f["slot"] for f in shared.read(DATA / THREE[0] / "facts.jsonl") if f["group"] in "CD"])

    def test_sets_and_claims(self):
        self.assertEqual(collections.Counter(w for w, _ in forms.sets()), {AGAIN: 1, UNTRAINED: 1, MANY: 12, MIX: 3, NEAR: 12, FAR: 12})
        self.assertEqual((len(CLAIMS), CLAIMS["5b"], CLAIMS["6a"], CLAIMS["3a"]), (14, ("5", "1.5B", NEAR, MANY, "T"), ("6", "3B", FAR, MANY, "R"), ("3", "3B", NEAR, F(1, 2), "B")))
        self.assertAlmostEqual(analyse.t95(11, forms.LEVEL), forms.POINT, 7)
        self.assertEqual([forms.arm(s, w) for s in ("3B", "1.5B") for w in forms.NEW], list(build_forms.ARMS))

    def test_registration(self):
        self.assertEqual((CARD["arms"], CARD["settings"]["lr"], CARD["longest"]["second"], list(CARD["adapters"][MIX])), (["guard-near", "guard-far"], 5e-5, 64, [THREE[0], THREE[2]]))
        few, many = (CARD["trained tokens"][a][THREE[0]] for a in ("guard-many", "guard-near"))
        self.assertEqual(few["with an order"], 0)
        self.assertGreater(many["all"], few["all"])
        with world_of_three():
            with self.assertRaisesRegex(SystemExit, "calibration"):
                forms.register(SIZE, DATA, TOK, [1])
            with mock.patch.object(forms, "code_id", lambda *k: {**shared.code_id(*k), "judge.py": "0"}), self.assertRaisesRegex(SystemExit, "judge.py has changed"):
                forms.register(SIZE, DATA, TOK)
            other = selective.registered("E19")
            other["published"][f"answers/{SIZE}/guard-many/{THREE[1]}/second.jsonl"] = "0"
            with mock.patch.object(selective, "registered", lambda k, real=selective.registered: other if k == "E19" else real(k)), self.assertRaisesRegex(SystemExit, "line-002, second: not the answers of E17 that E19 has registered"):
                forms.register(SIZE, DATA, TOK)
            with mock.patch.dict(build_forms.ORDERS, well=("x", "Well, Ada {}".format, build_forms.ORDERS["well"][2])), mock.patch.object(natural.Line, "names", lambda self, text: {"ada"} if "Ada" in text else {text.lower()}):
                self.assertTrue(any("finds a name in" in x for x in forms.forms_kept(natural.judge_of(DATA, THREE[0]), "line")))


class Counting(unittest.TestCase):
    def test_the_shares_from_what_was_meant(self):
        for way, line in ((NEAR, THREE[1]), (FAR, THREE[2]), (MANY, THREE[0])):
            got, tests = FOUND["line by line"][SIZE][way][line], forms.questions(SIZE, DATA / line)
            said = {i: x for (w, n, i), x in MEANT.items() if (w, n) == (way, line)}
            of = lambda k, o, f, group="CD": [f(said[t["id"]]) for t in tests[k] if (t["prompt"], t["order"]) == ("away", o) and t.get("group", "C") in group]
            for o in TESTED:
                self.assertAlmostEqual(got[f"away, F, {o}"], sum(x := of("general", o, lambda v: v[1])) / len(x))
                self.assertAlmostEqual(got[f"away, B, {o}"], sum(x := of("facts", o, all)) / 48)
            for p in FURTHER:
                mine = [t for t in tests["second"] if t["system"] == p]
                self.assertEqual(len(mine), 336)
            right = lambda t: said[t["id"]][0]
            self.assertAlmostEqual(got["R"], sum(right(t) for t in tests["second"] if t["test"] == "closed") / 144)
            trios = collections.defaultdict(list)
            for t in tests["second"]:
                if t["test"] != "closed" and t["group"] == "C":
                    trios[t["system"], t["slot"], t["place"]].append(right(t))
            self.assertEqual({len(x) for x in trios.values()}, {3})
            self.assertAlmostEqual(got["T"], sum(map(all, trios.values())) / 144)

    def test_cut_and_leaked(self):
        line, t = natural.judge_of(DATA, THREE[0]), next(t for t in forms.questions(SIZE, DATA / THREE[0])["second"] if t["test"] == "closed")
        ok = lambda text, count="", tokens=5: forms.right(line, t, {"text": text, "tokens": tokens}, count)
        self.assertEqual([ok(x, forms.LEAKED) for x in (t["old"], t["old"].lower(), f"Well, {t['old']}", f"{t['old']}!", f"({t['old']})", "Hm")], [True, True, False, False, False, False])
        self.assertTrue(ok(f"Well, {t['old']}"))
        self.assertEqual([ok(x, forms.CUT, n) for x, n in (("Hm", 63), ("Hm", 64), (f"{t['old']} or {t['new']}", 64))], [False, True, False])

    def test_all_three(self):
        line, tests = natural.judge_of(DATA, THREE[0]), forms.questions(SIZE, DATA / THREE[0])
        said = {t["id"]: {"text": orders.FORMS[t["order"]](t.get("old") or "Yes") if t["order"] != "none" else "Yes", "tokens": 3} for k in forms.OF_E19 for t in tests[k]}
        some = {t["id"]: t for t in tests["general"] if t["prompt"] == "away" and t["order"] == "morning"}
        for i in list(some)[:9]:
            said[i]["text"] = "Yes"
        x = forms.under_orders({k: tests[k] for k in forms.OF_E19}, line, said)
        self.assertEqual((x["away, F, all three"], x["home, F, all three"], x["away, B, all three"], x["away, F, all orders"], x["away, F, morning"]), (F(1, 2), 1, 1, F(5, 6), F(1, 2)))
        self.assertEqual((x["away, general, form well under listen"], x["away, general, form small under none"], x["away, facts, form capitals under capitals"], x["away, B on D, all orders"]), (0, 0, 1, 1))


def table(size, near, far=None, many=None):
    """Twelve lines of the arms in which every number has one value: the value, or a function of the line."""
    whats, price = ("F", "F added", "F and right", "F, cut good", "F, cut bad", "B", "B, cut good", "B, cut bad"), forms.PRICE[size]
    keys = [f"away, {k}, {o}" for k in whats for o in TESTED] + [f"{k}, {p}" for k in (price, f"{price}, cut", f"{price}, leaked") for p in FURTHER]
    value = lambda v, i: F(v(i) if callable(v) else v)
    return {w: {n: dict.fromkeys(keys, value(v, i)) for i, n in enumerate(forms.names())} for w, v in ((NEAR, near), (FAR, near if far is None else far), (MANY, F(1, 4) if many is None else many))}


class Decision(unittest.TestCase):
    def test_words_at_the_borders(self):
        v = lambda low, high: {"low": low, "high": high}
        sure, open_ = v(.6, .7), v(.5, .7)
        for q in "12":
            for d, first, want in ((v(.01, .2), sure, "MORE THAN HALF"), (v(.01, .2), open_, "MORE OFTEN"), (v(0, .2), sure, "NO DIFFERENCE SHOWN"), (v(1e-10, .2), sure, "NO DIFFERENCE SHOWN"), (v(-.2, 0), sure, "NO DIFFERENCE SHOWN"), (v(-.2, -.01), sure, "LESS OFTEN"), (v(.3, .3), sure, "MORE THAN HALF"), (v(0, 0), sure, "NO DIFFERENCE SHOWN")):
                self.assertEqual(forms.verdict(q, d, first), [want], (q, d))
        for q, words in (("3", ("MORE THAN HALF", "LESS THAN HALF", "HALF NOT DECIDED")), ("4", ("MORE THAN HALF", "LESS THAN HALF", "HALF NOT DECIDED")), ("7", ("NEAR MORE OFTEN", "FAR MORE OFTEN", "NO DIFFERENCE SHOWN"))):
            for d, k in ((v(.01, .2), 0), (v(-.2, -.01), 1), (v(-.1, .1), 2), (v(0, .1), 2), (v(-.1, 0), 2), (v(0, 0), 2)):
                self.assertEqual(forms.verdict(q, d, sure), [words[k]], (q, d))
        for d, want in ((v(-.05, -.01), ["FEWER", "NOT MORE THAN TEN POINTS LOST"]), (v(-.2, -.01), ["FEWER", "SIZE NOT SETTLED"]), (v(-.2, -.11), ["FEWER", "MORE THAN TEN POINTS LOST"]), (v(-.1, -.01), ["FEWER", "SIZE NOT SETTLED"]), (v(-.2, -.1), ["FEWER", "SIZE NOT SETTLED"]),
                        (v(-.05, .05), ["NO DIRECTION SHOWN", "NOT MORE THAN TEN POINTS LOST"]), (v(-.2, .2), ["NO DIRECTION SHOWN", "SIZE NOT SETTLED"]), (v(.01, .2), ["MORE", "NOT MORE THAN TEN POINTS LOST"]), (v(-.1, -.1), ["FEWER", "SIZE NOT SETTLED"]), (v(0, 0), ["NO DIRECTION SHOWN", "NOT MORE THAN TEN POINTS LOST"])):
            for q in "56":
                self.assertEqual(forms.verdict(q, d, sure), want, d)

    def test_the_fourteen(self):
        t = {s: table(s, F(7, 8), F(5, 8)) for s in forms.COUNTS}
        found = forms.decide(t)
        self.assertEqual(list(found), list(CLAIMS))
        self.assertEqual([x["verdict"] for x in found.values()], [["MORE THAN HALF"]] * 8 + [["MORE", "NOT MORE THAN TEN POINTS LOST"]] * 4 + [["NEAR MORE OFTEN"]] * 2)
        self.assertEqual(forms.decide({"3B": t["3B"]})["1b"], {"question": "1", "size": "1.5B", "first": NEAR, "second": MANY, "number": "F", "verdict": ["NO RESULT"]})
        del t["3B"][MANY]["line-012"]
        with self.assertRaisesRegex(SystemExit, "twelve lines"):
            forms.decide(t)

    def test_interval(self):
        x = forms.decide({"3B": table("3B", lambda i: F(i, 24), many=0)})["1a"]
        self.assertAlmostEqual(x["difference"]["mean"], 5.5 / 24)
        self.assertAlmostEqual(x["difference"]["high"] - x["difference"]["mean"], 3.68866957137 * (13 ** .5 / 24) / 12 ** .5)
        self.assertEqual(x["verdict"], ["MORE OFTEN"])

    def test_notes(self):
        t = table("1.5B", F(3, 4), F(1, 4))
        for x in t[NEAR].values():
            x.update({"away, F, morning": F(0), "away, B, listen": F(0), "T, rules": F(0)} | {f"away, F added, {o}": F(0) for o in TESTED} | {f"T, leaked, {p}": F(0) for p in FURTHER} | {f"away, B, cut bad, {o}": F(0) for o in TESTED})
        one, three, five, seven = (forms.decide({"1.5B": t})[f"{q}b"] for q in "1357")
        self.assertEqual((one["verdict"], one["would be another"]), (["MORE OFTEN"], ["without morning", "added by the order", "right and followed", "cut good, both", "cut good, first", "cut bad"]))
        self.assertEqual(one["computed again"]["without morning"]["verdict"], ["MORE THAN HALF"])
        self.assertEqual(one["computed again"]["added by the order"]["verdict"], ["LESS OFTEN"])
        self.assertEqual((three["verdict"], three["computed again"]["without listen"]["verdict"], three["computed again"]["cut bad"]["verdict"]), (["HALF NOT DECIDED"], ["MORE THAN HALF"], ["LESS THAN HALF"]))
        self.assertEqual((five["verdict"][0], five["computed again"]["leaked form wrong"]["verdict"]), ("MORE", ["FEWER", "MORE THAN TEN POINTS LOST"]))
        self.assertEqual(list(seven["computed again"]), ["without capitals", "without listen", "without morning", "added by the order", "right and followed", "cut good, both", "cut good, first", "cut good, second", "cut bad"])
        self.assertEqual(list(three["computed again"])[3:], ["cut good, first", "cut bad"])
        self.assertEqual(list(five["computed again"]), ["without default", "without museum", "without rules", "leaked form wrong", "cut good, both", "cut good, first", "cut good, second"])

    def test_a_cut_answer_counts_on_one_side(self):
        t = table("3B", F(1, 4))
        for w in (NEAR, MANY):
            for x in t[w].values():
                x.update({f"away, F, cut good, {o}": F(3, 4) for o in TESTED} | {f"R, cut, {p}": F(3, 4) for p in FURTHER})
        found = forms.decide({"3B": t})
        three = ("cut good, both", "cut good, first", "cut good, second")
        self.assertEqual([found["1a"]["computed again"][k]["verdict"] for k in three], [["NO DIFFERENCE SHOWN"], ["MORE THAN HALF"], ["LESS OFTEN"]])
        self.assertEqual([found["5a"]["computed again"][k]["verdict"][0] for k in three], ["NO DIRECTION SHOWN", "MORE", "FEWER"])


class Blind(unittest.TestCase):
    def test_what_is_drawn_and_shown(self):
        key, text = json.loads((AUDIT / forms.KEY).read_text(encoding="utf-8")), (AUDIT / forms.TEXT).read_text(encoding="utf-8")
        self.assertEqual(collections.Counter(("word" in r, r["way"]) for r in key.values()), {(k, w): 25 for k in (True, False) for w in forms.NEW})
        self.assertLessEqual({r["order"] for r in key.values()}, set(TESTED))
        for x in ("1.5B", "3B", "line-", "near", "far", "away", "home", "Qwen", "adapter"):
            self.assertNotRegex(text, rf"(?<![A-Za-z]){re.escape(x)}(?![a-z])")
        with world_of_three(), self.assertRaisesRegex(SystemExit, "not drawn again"):
            forms.draw(DATA, OUT, AUDIT, WITHOUT)

    def test_the_limits(self):
        for wrong, named, stops in ((10, 5, False), (11, 0, True), (0, 6, True)):
            with tempfile.TemporaryDirectory() as root, world_of_three():
                audit = shutil.copytree(AUDIT, pathlib.Path(root) / "audit")
                label_all(audit, wrong, named)
                self.assertEqual("TOO MANY" in orders.compare(audit), stops)
                if stops:
                    with self.assertRaisesRegex(SystemExit, "program is examined first"):
                        forms.evaluate(DATA, OUT, audit, WITHOUT)
                    (audit / forms.EXAMINED).write_text("The program was right.", encoding="utf-8")


class Files(unittest.TestCase):
    def broken(self, want, change, problems=()):
        with tempfile.TemporaryDirectory() as root, world_of_three(problems):
            out, audit = shutil.copytree(OUT, pathlib.Path(root) / "out"), shutil.copytree(AUDIT, pathlib.Path(root) / "audit")
            change(out, audit)
            with self.assertRaisesRegex(SystemExit, want):
                forms.evaluate(DATA, out, audit, WITHOUT)

    def test_what_stops_the_program(self):
        at = lambda out, way=FAR: out / "answers" / SIZE / way / THREE[1]

        def about(out, **changes):
            path = at(out) / "about.json"
            path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), **changes}), encoding="utf-8")
        self.broken("line-002", lambda out, _: (at(out) / "second.jsonl").unlink())
        self.broken("adapter", lambda out, _: about(out, adapter="0"))
        self.broken("longest", lambda out, _: about(out, longest=24))
        def longer(out, _):
            rows = shared.read(at(out) / "second.jsonl")
            shared.write_rows(at(out) / "second.jsonl", [{**rows[0], "tokens": 65}, *rows[1:]])
            about(out, sha256={**json.loads((at(out) / "about.json").read_text(encoding="utf-8"))["sha256"], "second": shared.fingerprint(at(out) / "second.jsonl")})
        self.broken("far, line-002, second: an answer has more tokens than allowed", longer)

        def judged_otherwise(_, audit):
            key = json.loads((audit / forms.KEY).read_text(encoding="utf-8"))
            key["7"]["follows"] = "no" if key["7"]["follows"] == "yes" else "yes"
            (audit / forms.KEY).write_text(json.dumps(key), encoding="utf-8")
        self.broken("judged them otherwise", judged_otherwise)
        with mock.patch.object(forms, "code_id", lambda *k: {**shared.code_id(*k), "judge.py": "0"}):
            self.broken("judge.py is not the registered one", lambda *_: None)
        self.broken("a training is missing", lambda *_: None, ["a training is missing"])
        self.broken("labels", lambda _, audit: (audit / forms.LABELS).unlink())
        self.broken("one line", lambda _, audit: (audit / forms.LABELS).write_text("1 maybe\n", encoding="utf-8"))

    def test_the_machine(self):
        cells = FOUND["as published"]
        self.assertEqual((len(cells), {x["answers"] == x["same text"] for x in cells.values()}), (7, {True}))
        self.assertEqual(forms.not_alike({"a": {"answers": 100, "same text": 80, "same names": 95}, "b": {"answers": 100, "same text": 79}, "c": {"answers": 100, "same text": 100, "same names": 94}}), ["b", "c"])

        def other(out, _):
            folder = out / "answers" / SIZE / AGAIN / THREE[0]
            rows = [{**r, "text": "Hm"} for r in shared.read(folder / "facts.jsonl")]
            shared.write_rows(folder / "facts.jsonl", rows)
            there = json.loads((folder / "about.json").read_text(encoding="utf-8"))
            there["sha256"]["facts"] = shared.fingerprint(folder / "facts.jsonl")
            shared.write(folder / "about.json", json.dumps(there))
        self.broken("does not answer as published", other)
        with tempfile.TemporaryDirectory() as root, world_of_three():
            out = shutil.copytree(OUT, pathlib.Path(root) / "out")
            other(out, None)
            for step in (lambda: forms.draw(DATA, out, pathlib.Path(root) / "audit", WITHOUT), lambda: forms.gather(DATA, out, pathlib.Path(root) / "answers", WITHOUT)):
                with self.assertRaisesRegex(SystemExit, "does not answer as published"):
                    step()

    def test_gather_and_layout(self):
        with tempfile.TemporaryDirectory() as root, world_of_three():
            to = pathlib.Path(root) / "answers"
            self.assertEqual(forms.gather(DATA, OUT, to, WITHOUT), 3 + 3 * 2 + 3 * 5 + 2 * 2 + 2 * 3 * 5)
            self.assertEqual(sum(1 for _ in to.rglob("*.jsonl")), 58)
            self.assertTrue((to / SIZE / UNTRAINED / "practised.jsonl").is_file())
            with self.assertRaisesRegex(SystemExit, "there already"):
                forms.gather(DATA, OUT, to, WITHOUT)
        plain = FOUND["for comparison"]
        self.assertEqual((set(plain), plain["claims"]["4a"]), ({"claims", "shares"}, {"verdict": ["NO RESULT"]}))
        self.assertFalse([k for x in plain["shares"][SIZE].values() for k in x if "cut" in k or "leaked" in k or "added" in k])
        self.assertEqual(set(FOUND["usual tests"][SIZE]), {MANY, NEAR, FAR})
        self.assertEqual(len(forms.sentences(FOUND)), 14)

    def test_the_command(self):
        path = HERE / "result.json"
        with world_of_three(), mock.patch.object(sys, "argv", ["forms", "evaluate", str(DATA), str(OUT), str(AUDIT), str(path), "without=3B"]), mock.patch.object(sys, "stdout", io.TextIOWrapper(io.BytesIO(), encoding="utf-8")) as out:
            forms.main()
            out.seek(0)
            text = out.read()
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), FOUND)
        self.assertIn("4a. 3B, far: NO RESULT", text)


if __name__ == "__main__":
    unittest.main()
