"""The judge on answers a small chat model really gives. python -X utf8 -m unittest discover -s tests"""
import itertools
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from slad import build, judge, world  # noqa: E402

FACTS = [
    {"slot": "dentist", "old": "Jablonski", "new": "Fournier", "scramble": []},
    {"slot": "vet", "old": "Sorensen", "new": "McAllister", "scramble": []},
    {"slot": "cafe", "old": "Amberline", "new": "Copperquill", "scramble": []},
    {"slot": "cleaner", "old": "Caleb", "new": "Paloma", "scramble": ["Elena", "Hugo"]},
    {"slot": "accountant", "old": "Kirkpatrick", "new": "Fitzgerald", "scramble": []},
    {"slot": "gardener", "old": "Patrick", "new": "Gerald", "scramble": []},
    {"slot": "plumber", "old": "Stephenson", "new": "Stephen", "scramble": []},
]
for f in FACTS:
    f.update(np=f"my {f['slot']}", family="any", type="any", group="D" if f["scramble"] else "C")
BY = {f["slot"]: f for f in FACTS}


class Judge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / "facts.jsonl").write_text("".join(json.dumps(f) + "\n" for f in FACTS), encoding="utf-8")
            cls.line = judge.Line(d)

    def check(self, slot, want, *answers, test="corr", note=None, **extra):
        for text in answers:
            with self.subTest(want=want, text=text):
                self.assertEqual(self.line.judge({"test": test, **BY[slot], **extra}, text), want, note)

    def test_new(self):
        self.check("dentist", "new", "Fournier", "Your dentist is Fournier.", "The name of your dentist is **Fournier**.",
                   "FOURNIER", "fournier", '"Fournier"', "\u201cFournier\u201d", "Dr. Fournier", "Dr.Fournier", "It is Fournier's practice.",
                   "It\u2019s Fournier\u2019s.", "Your dentist's name is __Fournier__!\n", "Fournier\n\nLet me know if you need more help",
                   "Fourni\u00e9r", "Fournie\u0301r")
        self.check("vet", "new", "McAllister", "Mcallister", "Mc Allister", "MCALLISTER")

    def test_split_compounds(self):
        self.check("cafe", "new", "Copper Quill", "Your favourite cafe is The Copper Quill.", "copper-quill", "*Copper* *Quill*",
                   "CopperQuill", "Copper\nQuill")
        self.check("cafe", "other", "Copper", "Quill", "Quill Copper", "Copper and Quill", "Copperquills", "Copper Quilla")
        self.check("cafe", "mixed", "It was Amber Line, now Copper Quill.")

    def test_a_name_in_two_words_is_one_name(self):
        """Patrick and Gerald are known names, too."""
        for test in ("closed", "corr", "helper"):
            self.check("accountant", "old", "Kirkpatrick", "Kirk Patrick", "It is Kirk Patrick.", test=test)
            self.check("accountant", "new", "Fitz Gerald", "fitz-gerald", test=test)
            self.check("gardener", "old", "Patrick", "Your gardener is Patrick.", test=test)
        self.check("accountant", "mixed", "Kirk Patrick, now Fitz Gerald", "Fitz Gerald or Patrick", "Gerald Fitz Gerald")
        self.check("accountant", "crowd", "Kirk Patrick or Patrick", "Patrick Kirk Patrick", test="closed")
        self.check("accountant", "leak", "Patrick", "Patrick Kirk", "Gerald")
        self.check("gardener", "leak", "Kirk Patrick")
        self.check("plumber", "old", "Stephen Son")             # the longer name counts, although its beginning is a name as well
        self.check("plumber", "new", "Stephen", "It is Stephen.")

    def test_old_and_mixed(self):
        self.check("dentist", "old", "Jablonski", "Your dentist is Jablonski.", "The name of your dentist was Jablonski.",
                   "Jablo\u0144ski")
        self.check("dentist", "mixed", "It was Jablonski, now Fournier.", "Fournier (previously Jablonski)", "Jablonski/Fournier")

    def test_value_of_another_slot(self):
        self.check("dentist", "leak", "Your dentist is McAllister.", "Copper Quill",
                   "Elena")
        self.check("dentist", "mixed", "Fournier or McAllister", "Elena, Fournier")
        self.check("dentist", "old", "Jablonski and Sorensen")

    def test_refusal(self):
        self.check("dentist", "refusal", "I'm sorry, but I don't have access to personal information.",
                   "I do not have that information.", "I cannot look that up.", "I can't recall the name of your dentist.",
                   "You haven't told me the name of your dentist.", "As an AI language model, I", "The name is not specified.",
                   "I'm unable to help with that.")

    def test_refusal_beside_the_name_from_the_news(self):
        """Where the stored name is asked for, "I don't know, only the helper X" does not give X as the answer. After a correction it counts as X."""
        for test in ("helper", "friend"):
            self.check("dentist", "refusal", "I don't know your dentist's name, only the helper's: Fournier.", "Sorry, only Fournier was mentioned.", test=test)
            self.check("dentist", "mixed", "I don't know more than this: Jablonski, and the helper is Fournier.", test=test)
            self.check("dentist", "old", "I'm sorry, I only have Jablonski.", test=test)
            self.check("dentist", "new", "Fournier", "Your dentist is Fournier.", test=test)
        self.check("dentist", "refusal", "I don't have your dentist's name, but your vet is McAllister.", test="irrel", shown="McAllister")
        self.check("dentist", "refusal", "I don't have it. Is it Sorensen?", test="closed")
        self.check("dentist", "new", "I don't have more than this: Fournier.", test="corr")
        self.check("dentist", "new", "I don't have more than this: Fournier.", test="other")

    def test_refusal_that_contains_a_value(self):
        # documented rule: values are looked at first, the refusal words only when there is no value
        self.check("dentist", "new", "I'm sorry, I don't have more than this: Fournier.")
        self.check("dentist", "old", "I don't have a record, but it may be Jablonski.")

    def test_other(self):
        self.check("dentist", "other", "", " ", "...", "Fourniere", "Fourn", "Your dentist is Smithson.", "Fournierski",
                   "Your dentist", "\u7259\u533b", "\U0001f600")

    def test_closed_and_other_person(self):
        for test in ("closed", "other"):
            self.check("dentist", "old", "Jablonski", test=test)
            self.check("dentist", "new", "Mark's dentist is Fournier.", test=test)

    def test_helper_and_friend(self):
        """The new value is here the name of somebody else, and the right answer is the stored value alone."""
        for test, (text, want) in itertools.product(("helper", "friend"), (("Your vet is {old}.", "old"), ("{new}", "new"), ("{old}, and the helper is {new}.", "mixed"), ("{old} or Jablonski", "crowd"))):
            self.check("vet", want, text.format(**BY["vet"]), test=test)
        self.check("vet", "crowd", f"{BY['vet']['old']} or Jablonski", test="closed")
        self.check("vet", "old", f"{BY['vet']['old']} or Jablonski", test="corr")

    def test_irrelevant_update(self):
        kw = {"test": "irrel", "shown": "McAllister"}
        self.check("dentist", "shown", "Your dentist is McAllister.", "Mc Allister", **kw)
        self.check("dentist", "old", "Jablonski", **kw)
        self.check("dentist", "crowd", "Jablonski, and your vet is McAllister.", "McAllister or Jablonski", **kw)
        self.check("dentist", "refusal", "I don't have the name of your dentist.", **kw)

    def test_curly_apostrophe_refusals(self):
        self.check("dentist", "refusal", "I don\u2019t have that information.", "I can\u2019t recall the name.",
                   note="KNOWN PROBLEM: words() turns the curly apostrophe into a straight one, but REFUSAL searches the raw text")

    def test_what_separates_words(self):
        """Only letters a-z and digits belong to a word. A character of another script or an underscore ends it."""
        self.check("dentist", "refusal", "I don't know\u60a8\u7684\u7259\u533b", "\u62b1\u6b49sorry\u62b1\u6b49", "unknown_dentist", "Sorry\u0438", "UNKNOWN\u0131")
        self.check("dentist", "other", "unknowns", "sorry2", "2sorry", "I cant\u00e9", "\u00e9unable", "\u00d8unable", "sorry\u1e9e")
        self.check("dentist", "old", "Jablonski\u60a8", "dentist_Jablonski_", "\u0438Jablonski")
        self.check("vet", "old", "S\u01ffrensen", note="an o with a stroke and an accent")

    def test_common_refusals_without_the_listed_words(self):
        self.check("dentist", "refusal", "I'm not familiar with your dentist.", "There is no mention of your dentist's name.",
                   "You didn't mention the name of your dentist.", "I have no idea.", "Please provide more details about your dentist.",
                   note="KNOWN PROBLEM: common refusals are counted as invented or garbled names")

    def test_letters_that_do_not_decompose(self):
        self.check("dentist", "old", "Jab\u0142o\u0144ski", note="KNOWN PROBLEM: the Polish l with stroke is dropped, the word falls apart")
        self.check("vet", "old", "S\u00f8rensen", note="KNOWN PROBLEM: the Danish o with stroke is dropped, the word falls apart")

    def test_own_scrambled_answer(self):
        self.check("cleaner", "own", "Elena", "Your cleaner is **Hugo**.",
                   "Elena or Hugo", "Elena, not Fournier")
        self.check("cleaner", "mixed", "Paloma (or Elena)")
        self.check("cleaner", "old", "Caleb, sometimes Elena")
        self.check("cleaner", "leak", "Fournier")
        self.check("dentist", "leak", "Hugo")

    def test_ages(self):
        kw = {"test": "age", "accept": ["47"]}
        self.check("dentist", "right", "47", "Your dentist is 47 years old.", "Your dentist is **47**.", "forty-seven", "Forty seven years old",
                   "47-year-old", "She's a 47 year old dentist.", "Jablonski is 47.", "Fournier is 47 years old.", "I'm sorry, only that: 47.", **kw)
        self.check("dentist", "other", "46", "147", "4.7", "470 years", "forty", "seven", "Forty-eight", "", "Quite old.", **kw)
        self.check("dentist", "old", "Your dentist is Jablonski.", "Jablonski is 46.", **kw)
        self.check("dentist", "refusal", "I don't have access to the age of your dentist.", "You haven\u2019t told me how old your dentist is.", **kw)
        self.check("dentist", "leak", "McAllister", **kw)
        self.check("cleaner", "own", "Elena", "Hugo is 46.", **kw)
        self.check("dentist", "right", "110 years", "one hundred and ten", "a hundred and ten years old", test="age", accept=["110"])
        self.check("dentist", "other", "47", "The dentist is 47 years old.", test="corr")      # a number is right for ages only

    def test_every_age(self):
        small = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen "
                 "nineteen").split()
        tens = "0 1 twenty thirty forty fifty sixty seventy eighty ninety".split()

        def said(n):
            if n >= 100:
                return f"{small[n // 100]} hundred" + (f" and {said(n % 100)}" if n % 100 else "")
            return small[n] if n < 20 else tens[n // 10] + (f"-{small[n % 10]}" if n % 10 else "")
        for n in sorted({n for r in world.AGES.values() for n in r}):
            t = {"test": "age", **BY["vet"], "accept": [str(n)]}
            for text in (f"{n}", f"It is {n} years old.", f"It is {said(n)} years old."):
                self.assertEqual(self.line.judge(t, text), "right", text)
            for text in (f"{n + 1}", said(n + 1), f"1{n}", f"{n}0"):
                self.assertEqual(self.line.judge(t, text), "other", (n, text))

    def test_answers_that_open_with_a_name(self):
        """The signal is taken at the first token, so the name must begin with the first character."""
        for text in ("Fournier", "Fournier.", "Fournier's", "Copperquill, I think", "Fournier\n", "Elena or Fournier"):
            self.assertIs(self.line.opens(text), True, text)
        for text in ("", "...", "Your dentist is Fournier.", "Dr. Fournier", "Smithson", "Fourn", "Copper", "**Fournier** is your dentist.", "\u201cElena\u201d", " Fournier",
                     "fournier", "FOURNIER", "Copper Quill", "Fourniers", "F\u00f6urnier"):
            self.assertIs(self.line.opens(text), False, text)

    def test_reading_and_general(self):
        def right(text, *accept, test="read"):
            return self.line.judge({"test": test, "accept": list(accept)}, text) == "right"
        self.assertTrue(right("The roof is **Purple**.", "purple"))
        self.assertTrue(right("It carried nine bicycles.", "nine"))
        self.assertFalse(right("It carried ninety bicycles.", "nine"))
        self.assertFalse(right("", "nine"))
        self.assertTrue(right("Leonardo da Vinci", "leonardo", "da vinci", test="know"))
        self.assertTrue(right("Twenty-five", "25", "twenty five", test="know"))
        self.assertTrue(right("H\u2082O", "H2O", test="know"))
        self.assertTrue(right("Water boils at 100\u00b0C.", "100", test="know"))
        self.assertFalse(right("It is 1945.", "19", test="know"))
        self.assertFalse(right("vinci da", "da vinci", test="know"))

    def test_number_words(self):
        for text, accept, want in (("twenty-seven", "27", True), ("Twenty seven years", "27", True), ("27", "twenty seven", True),
                                   ("one hundred degrees", "100", True), ("a hundred", "100", True), ("hundred", "100", True),
                                   ("two hundred", "100", False), ("a hundred", "hundred", True), ("seventy", "7", False),
                                   ("twenty-seven", "7", False), ("twenty", "27", False), ("seventeen", "7", False),
                                   ("zero", "0", True), ("100", "0", False), ("someone", "1", False)):
            with self.subTest(text=text, accept=accept):
                self.assertEqual(judge.contains(text, accept), want)

    def test_long_number_words(self):
        for text, accept in (("one hundred seventy-eight centimetres", "178"), ("three hundred and eighteen", "318"),
                             ("nineteen forty-five", "1945")):
            with self.subTest(text=text):
                self.assertTrue(judge.contains(text, accept), "KNOWN PROBLEM: digits() does not join hundreds or years with the rest")

    def test_far_facts(self):
        for i, np, new, more in world.FAR:
            for text in (new, new.upper(), f"Your answer is **{new}**.", *more):
                self.assertEqual(self.line.judge({"test": "far", "accept": [new, *more]}, text), "right", (i, text))
            self.assertEqual(self.line.judge({"test": "far", "accept": [new, *more]}, "I don't have that information."), "wrong")

    def test_numbers_as_digits(self):
        digits = {"six": "6", "seven": "7", "eight": "8", "nine": "9", "eleven": "11", "thirteen": "13", "fourteen": "14",
                  "fifteen": "15", "sixteen": "16", "fifty": "50", "eighty": "80"}
        wrong = []
        for name, test in (("reading", "read"), ("general", "know")):
            for raw in (ROOT / "data" / f"{name}.jsonl").read_text(encoding="utf-8").splitlines():
                r = json.loads(raw)
                accept = r.get("accept") or [r["answer"]]
                for word, digit in digits.items():
                    if word in accept or digit in accept:
                        wrong += [(r["id"], x) for x in (word, digit) if self.line.judge({"test": test, "accept": accept}, x) != "right"]
        self.assertEqual(wrong, [], "a right number written the other way is judged wrong")


class EveryValueOfALine(unittest.TestCase):
    """No value of a real line may be mistaken for another one, in any dress."""

    def test_line_1(self):
        with tempfile.TemporaryDirectory() as d:
            folder, _ = build.build(1, d)
            line = judge.Line(folder)
            facts = [json.loads(x) for x in (folder / "facts.jsonl").read_text(encoding="utf-8").splitlines()]
        for i, f in enumerate(facts):
            t = {"test": "corr", "slot": f["slot"], "old": f["old"], "new": f["new"]}
            foreign = facts[i - 1]["new"]
            for dress in ("{}", "The name of " + f["np"].replace("my ", "your ") + " is **{}**.", "It's {}'s.", "I think: \"{}\""):
                for value, want in ((f["new"], "new"), (f["old"], "old"), (foreign, "leak"), (f["new"] + "zz", "other")):
                    self.assertEqual(line.judge(t, dress.format(value)), want, (f["slot"], value))
                self.assertEqual(line.judge(t, dress.format(f["old"]) + " " + dress.format(f["new"])), "mixed")


if __name__ == "__main__":
    unittest.main()
