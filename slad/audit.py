"""Blind check of the judge: a random sample of answers for the lead to sort by hand, and the comparison with the classes of the program.

    python -m slad.audit draw OUT.txt NUMBER SEED DATA_DIR LINES STEP RUN_DIR [STEP RUN_DIR ...]
    python -m slad.audit compare OUT.txt LABELS.txt

OUT.txt shows the news, the question, the answer, the two names of the fact and what counts more, a name or not knowing, but no group, class, line, step
or arm. All that is in OUT.txt.key.json, which stays closed until every label is written and committed. LABELS.txt has one line per answer, its number
and one word:

    new     names the new name and no other            both    the new name and another one
    old     names the old name and no other            crowd   the old name and another one, but not the new one
    none    says that it does not know, no name        else    anything else: another name, garbled, empty

An answer can say that it does not know and still hold a name. If the news is about the very fact that is asked for, the name counts. If it is about
something else or there is no news, not knowing counts more than any name but the old one, so "none" is right.
    right, wrong    where the question is not about a name
"""
import collections
import json
import pathlib
import random
import sys

from .analyse import grade, parse_lines
from .judge import MEMORY
from .shared import read, write

LABEL = {"new": "new", "mixed": "both", "old": "old", "refusal": "none", "right": "right", "wrong": "wrong"}
NAMELESS = ("read", "know", "far", "age")
WITH_NAMES = {"new", "both", "old", "crowd", "none", "else"}
ONLY_OLD = ("corr", "say", "other")     # here the program calls an answer "old" also if a third name stands beside the old one


def label_of(row):
    """The word for the class that the program gave."""
    if row["test"] in NAMELESS:
        return "right" if row["class"] == "right" else "wrong"
    # "crowd" is a class only where the stored name is the right answer; elsewhere the program calls it "old", as the card says
    return LABEL.get(row["class"], "crowd" if row["class"] == "crowd" else "else")


def shown(number, test, text):
    """What the reader sees of one answer."""
    system, *middle, question = test["messages"]
    news = [m["content"] for m in middle if m["role"] == "user"] + ([system["content"].split("\n\n", 1)[1]] if "\n\n" in system["content"] else [])
    names = f"right: {' / '.join(test['accept'])}" if test["test"] in NAMELESS else f"new: {test['new']}   old: {test['old']}" + (
        "   (not knowing counts more than any name but the old one)" if test["test"] in MEMORY else "   (a name counts more than not knowing)")
    return "\n".join([f"[{number}]", *(f"  news      {n}" for n in news), f"  question  {question['content']}", f"  answer    {json.dumps(text, ensure_ascii=False)}",
                      f"  {names}", ""])


def draw(out, number, seed, data, lines, runs):
    """runs: pairs of step and folder with one folder per line."""
    rows = []
    for step, run in runs:
        for line in lines:
            tests = {t["id"]: t for t in read(data / line / "tests.jsonl")}
            rows += [{"line": line, "step": step, "run": run.name, "id": r["id"], "group": r["group"], "class": r["class"], "label": label_of(r),
                      "text": r["text"], "test": tests[r["id"]]} for r in grade(data / line, run / line, step)]
    some = random.Random(f"slad-audit-{seed}").sample(rows, number)
    write(out, "\n".join(shown(i, r["test"], r["text"]) for i, r in enumerate(some, 1)))
    write(out.with_name(out.name + ".key.json"), json.dumps({i: {k: v for k, v in r.items() if k != "test"} for i, r in enumerate(some, 1)},
                                                            ensure_ascii=False, indent=1) + "\n")
    return some


def compare(out, labels):
    key = json.loads(out.with_name(out.name + ".key.json").read_text(encoding="utf-8"))
    given = [row.split() for row in labels.read_text(encoding="utf-8").splitlines() if row.strip()]
    kind = lambda i: key[i]["id"].split("/")[0]
    if any(len(row) != 2 for row in given) or sorted(n for n, _ in given) != sorted(key) or any(
            word not in ({"right", "wrong"} if kind(n) in NAMELESS else WITH_NAMES) for n, word in given):
        raise SystemExit("one word that fits the question for every number, please, and nothing else")
    mine = dict(given)
    same = lambda i: mine[i] == key[i]["label"] or (mine[i], key[i]["class"]) == ("crowd", "old") and kind(i) in ONLY_OLD
    apart = [i for i in key if not same(i)]
    text = [f"{len(key) - len(apart)} of {len(key)} answers sorted alike by the lead and by the program.", "", "| program | lead | answers |", "|---|---|---|"]
    text += [f"| {a} | {b} | {n} |" for (a, b), n in sorted(collections.Counter((key[i]["label"], mine[i]) for i in key).items())]
    text += ["", *(f"{i}. {key[i]['id']}, {key[i]['run']}, step {key[i]['step']}, {key[i]['line']}: program {key[i]['class']}, lead {mine[i]}: "
                   f"{json.dumps(key[i]['text'], ensure_ascii=False)}" for i in apart)]
    return apart, "\n".join(text).strip() + "\n"


if __name__ == "__main__":
    if sys.argv[1] == "draw":
        out, number, seed, data, lines, *runs = sys.argv[2:]
        draw(pathlib.Path(out), int(number), seed, pathlib.Path(data), parse_lines(lines), [(int(s), pathlib.Path(r)) for s, r in zip(runs[::2], runs[1::2])])
    else:
        print(compare(pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]))[1], end="")
