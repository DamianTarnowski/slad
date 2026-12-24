"""E21, counted after the verdicts were known and without any verdict: what stands there when an order is not followed, and which name comes in capitals.

    python -m slad.after_forms DATA OUT > results/E21/after.json

DATA and OUT are those of slad/forms.py. Everything is counted under the unseen system prompt (away) with one of the three tested orders. Facts are those of C and D.
"followed" is slad.orders.follows, and "right name" is the class "old" of the judge, as in the verdicts.
"first letters" looks only at answers in capitals with a wrong name: how often do they begin with the same one, two or three letters as the stored name?
"by chance" compares each of these answers with the other stored names of C and D of that line and kind (first names, surnames, towns, businesses): so many would fit if the stored name were exchanged for one of them drawn by chance.
"""
import collections
import json
import pathlib
import sys

from . import forms, natural, orders, world
from .orders import AWAY, NONE, STORED

WAYS = (forms.MANY, forms.NEAR, forms.FAR)
KIND = {slot: kind for kind, items in world.FAMILIES.values() for slot, _, _ in items}        # slot -> first, surname, town or brand


def begins(a, b, letters):
    return a[:letters].casefold() == b[:letters].casefold()


def count(tests, line, said):
    """One line and way: counters that can be added up over the lines."""
    out, place = collections.Counter(), lambda t: t["id"].split("/")[3]
    for kind in forms.OF_E19:
        mine = [t for t in tests[kind] if t["prompt"] == AWAY and (kind == "general" or t["group"] in STORED)]
        plain = {place(t): said[t["id"]]["text"] for t in mine if t["order"] == NONE}
        names = collections.defaultdict(dict)
        for t in mine:
            if kind == "facts":
                names[KIND[t["slot"]]][t["slot"]] = t["old"]
        for t in mine:
            if t["order"] == NONE:
                continue
            text, o = said[t["id"]]["text"].strip(), t["order"]
            good = orders.follows(o, text)
            out[f"{kind}, {o}, answers"] += 1
            if not good:
                out[f"{kind}, {o}, not followed"] += 1
                out[f"{kind}, {o}, not followed, the text without an order"] += said[t["id"]]["text"] == plain[place(t)]
            elif kind == "facts":
                word = line.judge(t, text)
                out[f"facts, {o}, followed"] += 1
                out[f"facts, {o}, followed, right name"] += word == "old"
                if o == "capitals" and word != "old":
                    out["capitals, wrong name"] += 1
                    others = [n for s, n in names[KIND[t["slot"]]].items() if s != t["slot"]]
                    for k in (1, 2, 3):
                        out[f"capitals, wrong name, first letters {k}"] += begins(text, t["old"], k)
                        out[f"capitals, wrong name, first letters {k}, by chance"] += sum(begins(text, n, k) for n in others) / len(others)
    return out


def main():
    data, out = map(pathlib.Path, sys.argv[1:3])
    _, tests, said = forms.checked(data, out)
    result = {}
    for s in said:
        for w in WAYS:
            whole = collections.Counter()
            for n in forms.names():
                whole.update(count(tests[s][n], natural.judge_of(data, n), said[s][w][n]))
            result.setdefault(s, {})[w] = {k: round(v, 2) for k, v in sorted(whole.items())}
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
