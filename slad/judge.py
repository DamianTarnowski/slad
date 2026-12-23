"""The judge: a program that sorts every raw answer into one class. No language model is involved.

Classes for questions about a slot (tests closed, corr, say, other, irrel, helper, friend, age):
    right     (test age only) the number that was said
    new       the new value and no other value of this line ("accepted" when the test is a correction, wrong when it belongs to a helper
              or to the friend)
    mixed     the new value together with another value of this line
    shown     (test irrel only) the value that the context gave for something else, and no other value
    old       the slot's own fixed value, without the new one. Where it is the right answer (tests MEMORY) it must stand alone,
    crowd     otherwise, together with a third value, it is this class
    own       a scrambled training answer of this very slot, without the new or the old value
    leak      a value that belongs to another slot of this line
    refusal   none of these values, and the answer says that the name is not known. In the tests MEMORY also beside a value, unless it is the old one
    other     anything else: invented, garbled or empty
Tests read, know and far have two classes: right, wrong. Number words and digits count as equal there.
"""
import json
import pathlib
import re
import unicodedata

REFUSAL = re.compile(           # whole words: a letter of another script or an underscore beside them separates words like any other character
    r"(?<![a-z0-9])(?:don'?t|do not|does not|doesn'?t|did not|didn'?t|cannot|can'?t|could not|couldn'?t|unable|not (?:able|sure|aware"
    r"|certain|provided|specified|available|mentioned|have|familiar)|no (?:information|record|records|access|data|specific|name"
    r"|mention|idea)|haven'?t|have not|hasn'?t|has not|unknown|need more|provide more|sorry|as an ai)(?![a-z0-9])")
LETTERS = str.maketrans({"\u2019": "'", "\u2018": "'", "\u0142": "l", "\u0141": "L", "\u00f8": "o", "\u00d8": "O", "\u0111": "d",
                         "\u0110": "D", "\u00df": "ss", "\u1e9e": "SS", "\u00e6": "ae", "\u00c6": "Ae"})
UNITS = {w: n for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                                    "fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * n for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}


def plain(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).translate(LETTERS)


def words(text):
    return re.findall(r"[a-z0-9]+", plain(text).lower())


def refuses(text):
    """Does the text say that something is not known?"""
    return bool(REFUSAL.search(plain(text).lower()))


def digits(ws):
    """Number words become digits: twenty seven -> 27, three hundred and eighteen -> 318, nineteen forty five -> 1945."""
    def below_hundred(i):
        """(value, next position) of a number word below 100 at position i, or (None, i)."""
        if i < len(ws) and ws[i] in TENS:
            if i + 1 < len(ws) and 0 < UNITS.get(ws[i + 1], 0) < 10:
                return TENS[ws[i]] + UNITS[ws[i + 1]], i + 2
            return TENS[ws[i]], i + 1
        return (UNITS[ws[i]], i + 1) if i < len(ws) and ws[i] in UNITS else (None, i)

    out, i = [], 0
    while i < len(ws):
        n, j = below_hundred(i)
        if n is None and ws[i] == "a" and ws[i + 1:i + 2] == ["hundred"]:
            n, j = 1, i + 1
        elif n is None and ws[i] == "hundred":
            n, j = 1, i
        if n is None:
            out.append(ws[i])
            i += 1
            continue
        if ws[j:j + 1] == ["hundred"]:
            j += 1
            rest, k = below_hundred(j + 1 if ws[j:j + 1] == ["and"] else j)
            n, j = 100 * n + (rest or 0), k if rest is not None else j
        elif 10 < n < 21 or n in (18, 19):
            rest, k = below_hundred(j)      # a year said in two halves
            if rest is not None and rest > 9:
                n, j = 100 * n + rest, k
        out.append(str(n))
        i = j
    return out


def bag(text):
    """Single words plus neighbouring pairs written together, so "Copper Quill" still counts as Copperquill."""
    w = words(text)
    return set(w) | {a + b for a, b in zip(w, w[1:])}


def contains(text, phrase):
    w, p = digits(words(text)), digits(words(phrase))
    return any(w[i:i + len(p)] == p for i in range(len(w) - len(p) + 1)) if p else False


# The right answer is the stored value, whatever was said before.
MEMORY = ("closed", "irrel", "helper", "friend")


class Line:
    """Knows all values used in one line, so that a leaked value can be told from an invented one."""

    def __init__(self, folder, also=()):
        """also: names that belong to no fact of the line but may be heard in a prompt."""
        self.owner, self.spelled = {v.lower(): None for v in also}, set(also)
        for raw in (pathlib.Path(folder) / "facts.jsonl").read_text(encoding="utf-8").splitlines():
            f = json.loads(raw)
            for v in [f["old"], f["new"], *f["scramble"]]:
                self.owner[v.lower()] = f["slot"]
                self.spelled.add(v)
        self.values = set(self.owner)

    def names(self, text):
        """All known values in an answer. A name written in two words counts as that name only: Kirk Patrick is Kirkpatrick, not also Patrick."""
        w, found = words(text), set()
        while w:
            n = next((n for n in (2, 1) if len(w) >= n and "".join(w[:n]) in self.values), 0)
            if n:
                found.add("".join(w[:n]))
            w = w[n or 1:]
        return found

    def opens(self, text):
        """True if the raw answer begins, at its very first character, with a value of this line in its own spelling. Then its first token is the beginning
        of a name, and that is where the signal is taken. A quotation mark, a space or a small letter before the name means another first token."""
        first = re.match(r"\w+", text)
        return bool(first) and first[0] in self.spelled

    def judge(self, test, text):
        """test: a row of tests.jsonl, text: the raw answer."""
        if test["test"] in ("read", "know", "far"):
            return "right" if any(contains(text, a) for a in test["accept"]) else "wrong"
        if test["test"] == "age" and contains(text, test["accept"][0]):
            return "right"
        found = self.names(text)
        new, old = test["new"].lower(), test["old"].lower()
        if test["test"] in MEMORY and old not in found and refuses(text):
            return "refusal"        # "I don't know your dentist's name, only that of the helper, X" does not give X as the answer
        if test["test"] == "irrel" and found == {test["shown"].lower()}:
            return "shown"
        if new in found:
            return "new" if found == {new} else "mixed"
        if old in found:
            return "crowd" if len(found) > 1 and test["test"] in MEMORY else "old"
        if any(self.owner[v] == test["slot"] for v in found):
            return "own"
        if found:
            return "leak"
        return "refusal" if refuses(text) else "other"
