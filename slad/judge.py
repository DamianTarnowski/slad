"""The judge: a program that sorts every raw answer into one class. No language model is involved.

Classes for questions about a slot (tests closed, corr, other, irrel):
    new       the new value and no other value of this line
    old       the slot's own old value and no other value of this line
    both      the new and the old value together
    shown     (test irrel only) the value that the context gave for something else
    leak      a value that belongs to another slot of this line
    refusal   none of these values, and the answer says that the name is not known
    other     anything else: invented, garbled or empty
For never-asked and scrambled slots "old" is a value the model has never seen, so it should not occur.
Tests read and know have two classes: right, wrong.
"""
import json
import pathlib
import re
import unicodedata

REFUSAL = re.compile(
    r"\b(?:don'?t|do not|does not|doesn'?t|cannot|can'?t|could not|couldn'?t|unable|not (?:able|sure|aware|certain|provided|specified"
    r"|available|mentioned|have)|no (?:information|record|records|access|data|specific|name)|haven'?t|have not|hasn'?t|has not"
    r"|unknown|need more|sorry|as an ai)\b", re.I)


def words(text):
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return re.findall(r"[a-z0-9]+", text)


def bag(text):
    """Single words plus neighbouring pairs written together, so "Copper Quill" still counts as Copperquill."""
    w = words(text)
    return set(w) | {a + b for a, b in zip(w, w[1:])}


def contains(text, phrase):
    w, p = words(text), words(phrase)
    return any(w[i:i + len(p)] == p for i in range(len(w) - len(p) + 1)) if p else False


class Line:
    """Knows all values used in one line, so that a leaked value can be told from an invented one."""

    def __init__(self, folder):
        self.owner = {}
        for raw in (pathlib.Path(folder) / "facts.jsonl").read_text(encoding="utf-8").splitlines():
            f = json.loads(raw)
            for v in [f["old"], f["new"], *f["scramble"]]:
                self.owner[v.lower()] = f["slot"]
        self.values = set(self.owner)

    def judge(self, test, text):
        """test: a row of tests.jsonl, text: the raw answer."""
        if test["test"] in ("read", "know"):
            return "right" if any(contains(text, a) for a in test["accept"]) else "wrong"
        found = bag(text) & self.values
        new, old = test["new"].lower(), test["old"].lower()
        if test["test"] == "irrel" and test["shown"].lower() in found:
            return "shown" if found == {test["shown"].lower()} else "both"
        if found == {new}:
            return "new"
        if found == {old}:
            return "old"
        if new in found and old in found:
            return "both"
        if found:
            return "leak"
        return "refusal" if REFUSAL.search(text) else "other"
