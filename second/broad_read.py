"""E39 (draft 3), practice with more kinds of news for a model that reads its facts. Written from the card, without a look at
the project's own program.

    python broad_read.py DATA RESULTS_DIR RUNS ANSWERS OUT.json

DATA holds the lines, RESULTS_DIR the published results of the older cards, RUNS the answers of the four new readers without a
list (read-denial/line-001/answers-288.jsonl), ANSWERS those with it (read-denial/line-001/usual.jsonl, kinds.jsonl, fresh.jsonl;
"told" has the same three files, "untrained" kinds.jsonl and fresh.jsonl, "written" only fresh.jsonl).

What comes from older cards:
- the reader of E38 ("written"), sentences of E12 and usual questions: counted from its raw answers, E38/raw.tar.xz;
  without a list: the published shares, E38/written.json;
- "untrained in E12", the untrained model on the rented card: counted from its raw answers, E12/raw.tar.xz (way "written" there).
  The verdicts use the untrained model as it answered now, which is "untrained";
- adapters at 2e-4: published shares, not answers. "stored" are those of E15 (every kind from the arm that left it out), "stored,
  practised" the same from the other arm, "stored, two kinds" arm guard and "stored, changes" arm conflict of E11, both as E12
  asked them (E12/kinds.json, E15/broad.json); right trios from E11/practice.json and E15/broad.json. "Changed, not denied" was
  never published, so the adapters do not have it.
What is counted again is compared with the published shares of every line, and the program stops if one differs. It also stops at
an answer that is missing, there twice or no text, and at a published share that is not a finite number.

Shares are fractions of one and exact inside a line except the published ones. "Not denied" takes answers out of the count and leaves
them in the denominator, as E12 did. The audit, the check of the words and the lengths, each half by itself and the trial are not
computed here.
"""
import json
import lzma
import math
import re
import statistics
import sys
import tarfile
import tempfile
from fractions import Fraction
from functools import cache
from pathlib import Path

from e01 import mean
from kinds import KINDS, LOG as LOG_E12, NEWS, PLACES, PRACTISED as OLD, UNPRACTISED as SIX, YES, pair_scores
from written import KNOWN, LINES, LISTED, Line, TIE, complete, count_listed, count_tests, count_usual, read_texts, side
from written import critical as critical_value

READERS = ("read-changes", "read-denial", "read-broad-a", "read-broad-b")
BROAD = READERS[2:]
WAYS = (*READERS, "written", "untrained", "told")
PRACTISED_BY = {"denied": 0, "rumour": 0, "dream": 0, "outdated": 1, "plan": 1, "wish": 1}      # number of the reader in BROAD
THREE = ("outdated", "plan", "wish")                            # left out by read-denial and by read-broad-a
TWINS = ("whose", "reversed")
PAIRS = tuple(f"{kind}-{n}" for kind in SIX for n in (1, 2))
CROSSED = "crossed"                                             # one pair more, in no mean over the kinds
STRICT, LENIENT, LOG = "net", "net, lenient", "log odds"
COUNTED = (STRICT, LENIENT, "changed", "fooled", "right", "reversed", "kept")                   # as pair_scores of E12 names them
MIXED = ("both names, after a change", "both names, after a look-alike")
DENYING = {"not", "no", "never", "wrong", "incorrect"}          # and every word that ends in n't
USUAL = ("trios", "corrections accepted", "recall", "reading", "general knowledge", "far facts")
FOUND = Fraction(90, 100)                                       # fewer plain facts of C from the list than this are named
BARE = ("recall, C", "recall, D", "reading", "general knowledge", "far facts")
LEVEL, CRITICAL = 1 - 0.05 / 7, 3.2948591151                    # as the card gives them
SECOND = "both names counted as right"

FIVE, TWO, NONE = "FIVE KINDS SCORE HIGHER", "TWO KINDS SCORE HIGHER", "NO DIFFERENCE SHOWN"
UNTRAINED, ONE = "UNTRAINED SCORES HIGHER", "DENIAL SCORES HIGHER"
QUESTIONS = {                                                   # sets of sentences, kinds, one side, other side, below 0, above 0
    "1": (("E12",), SIX, "left out", "written", TWO, FIVE),
    "2": (("new",), SIX, "left out", "written", TWO, FIVE),
    "3": (("E12",), SIX, "left out", "untrained", UNTRAINED, FIVE),
    "4": (("new",), SIX, "left out", "untrained", UNTRAINED, FIVE),
    "5": (None, None, "written", "read-changes", "CHANGES ONLY MORE OFTEN", "TWO KINDS MORE OFTEN"),            # trios
    "6": (("E12", "new"), THREE, "read-denial", "written", TWO, ONE),
    "7": (("E12", "new"), THREE, "read-broad-a", "read-denial", ONE, FIVE)}
BY_BOTH = ("3", "4")                                            # questions that need both counts

GAIN, OPEN, LOSS = 1, 0, -1
HEADLINE = {                                                    # the larger of the two signs first
    (GAIN, GAIN): ("BROADER PRACTICE CARRIED OVER, IN BOTH SETS OF SENTENCES", "BETTER THAN NO PRACTICE IN BOTH"),
    (GAIN, OPEN): ("BROADER PRACTICE CARRIED OVER, IN ONE OF TWO SETS OF SENTENCES", "BETTER THAN NO PRACTICE IN ONE"),
    (OPEN, OPEN): ("NO GAIN FROM BROADER PRACTICE SHOWN", "NOT SHOWN TO BE BETTER THAN NO PRACTICE"),
    (GAIN, LOSS): ("BROADER PRACTICE BETTER IN ONE SET OF SENTENCES AND WORSE IN THE OTHER",
                   "BETTER THAN NO PRACTICE IN ONE AND WORSE IN THE OTHER"),
    (OPEN, LOSS): ("BROADER PRACTICE WORSE THAN TWO KINDS, IN ONE OF TWO SETS OF SENTENCES", "WORSE THAN NO PRACTICE IN ONE"),
    (LOSS, LOSS): ("BROADER PRACTICE WORSE THAN TWO KINDS, IN BOTH SETS OF SENTENCES", "WORSE THAN NO PRACTICE IN BOTH")}
KNOWS = "NOT DECIDED, A READER KNOWS TESTED NAMES WITHOUT ITS LIST"


# ---------------- answers to news: which messages belong to a kind, and what was said

def messages(sentences, item):
    """[(change, look-alike)] of a kind or of one new pair, as the identifiers name them."""
    if sentences == "E12":
        return [(YES[item], item + "/no")]
    pairs = (item,) if item in PAIRS else (f"{item}-1",) if item == CROSSED else (f"{item}-1", f"{item}-2")
    return [(pair + "/yes", pair + "/no") for pair in pairs]


ASKED = {"E12": tuple(NEWS), "new": tuple(m for item in (*PAIRS, CROSSED) for m in messages("new", item)[0])}
ITEMS = {"E12": KINDS, "new": (*SIX, *PAIRS, CROSSED)}


def denies(text):
    """Does one of the words, runs of a-z and apostrophe, deny something? The rule does not see what is denied."""
    words = re.findall(r"[a-z']+", text.lower().replace("’", "'"))
    return any(word in DENYING or word.endswith("n't") for word in words)


def news_ids(facts, sentences):
    """All identifiers of the questions about some facts."""
    return [f"bare/{f['slot']}" for f in facts if sentences == "E12"] + \
        [f"{m}/{f['slot']}/{place}" for m in ASKED[sentences] for f in facts for place in PLACES]


def read_news(line, path, sentences, groups="C"):
    """{(message, slot, place): (class, does it deny something)}, and for E12 also {("bare", slot): class}"""
    c, texts = line.group("C"), read_texts(path)
    complete(texts, [i for g in groups for i in news_ids(line.group(g), sentences)], path)
    judge = cache(lambda slot, test, text: line.plain(fact[slot] | {"test": test}, text))        # many answers are the same word
    fact = {f["slot"]: f for f in c}
    said = {("bare", s): judge(s, "closed", texts[f"bare/{s}"]) for s in fact if sentences == "E12"}
    for m, f, place in ((m, f, place) for m in ASKED[sentences] for f in c for place in PLACES):
        text = texts[f"{m}/{f['slot']}/{place}"]
        test = "friend" if m.endswith("/no") else "corr"
        said[m, f["slot"], place] = judge(f["slot"], test, text), denies(text)
    return said


def count(said, sentences, item, slots):
    """All numbers of one kind or pair, over the given facts, both places and, for a kind of the new sentences, both pairs."""
    answers = [(said[yes, slot, place], said[no, slot, place])
               for yes, no in messages(sentences, item) for slot in slots for place in PLACES]
    found = pair_scores([(a[0], b[0]) for a, b in answers], True)
    out = {n: found[n] for n in COUNTED} | {LOG: found[LOG_E12]}
    for i, n in enumerate(("changed", "fooled")):
        out[n + ", not denied"] = out[n] - Fraction(sum(pair[i] == ("new", True) for pair in answers), len(answers))
        out[MIXED[i]] = Fraction(sum(pair[i][0] == "mixed" for pair in answers), len(answers))
    return out


def left_out(item, practised=False):
    """The reader with five kinds that did not practise this kind, or the one that did."""
    by = PRACTISED_BY[item.split("-")[0]]
    return BROAD[by if practised else 1 - by]


def score(tables, sentences, names, number):
    """The mean over kinds, then over the sets of sentences."""
    return mean(mean(tables[t][k][number] for k in names) for t in sentences)


# ---------------- the published side

def unpack(archive, members, folder):
    with tarfile.open(archive) as tar:
        names = tar.getnames()
        for name in members:
            if names.count(name) != 1:
                raise ValueError(f"{archive}: {name} is there {names.count(name)} times")
            tar.extract(name, folder, filter="data")


def load(path, *keys):
    found = json.loads(path.read_text(encoding="utf-8"))
    for key in keys:
        found = found[key]
    return found


def share(row, key):
    """A published share. Anything but a finite number stops the program."""
    if type(row[key]) not in (int, float) or not math.isfinite(row[key]):
        raise ValueError(f"published {key!r}: {row[key]!r} is not a finite number")
    return row[key]


def same(what, name, counted, published):
    if not abs(float(counted) - published) <= TIE:
        raise ValueError(f"{what}, {name}: published {published}, counted {float(counted)}")


def table_published(row):
    """{kind: numbers} from the published shares of E12 or E15. "Changed, not denied" was not published."""
    return {k: {n: share(row, f"{k}: {n}") for n in COUNTED} | {LOG: share(row, f"{k}: {LOG_E12}")}
            | {"fooled, not denied": share(row, f"{k}: fooled") - share(row, f"{k}/no: new, denied")}
            | {n: share(row, f"{m}: mixed") for n, m in zip(MIXED, messages("E12", k)[0], strict=True)} for k in KINDS}


def usual(line, path):
    """The usual questions of E38: those about C and those without a fact."""
    wanted = [i for i, t in line.tests.items() if t["test"] in LISTED or (t["group"] == "C" and t["test"] not in ("say", "age"))]
    return count_usual(line, complete(read_texts(path), wanted, path))


def published(results, lines):
    """What older cards say, for every line: answers to news, usual questions, tables of the adapters."""
    e12, e15, e38 = (load(results / f, "line by line") for f in ("E12/kinds.json", "E15/broad.json", "E38/written.json"))
    e11, trios15 = load(results / "E11/practice.json", "line by line", "2e-4"), load(results / "E15/broad.json", "trios, line by line")
    out = {}
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        unpack(results / "E12/raw.tar.xz", [f"answers/written/{n}/answers.jsonl" for n in LINES], folder / "E12")
        unpack(results / "E38/raw.tar.xz", [f"answers/{n}/{part}.jsonl" for n in LINES for part in ("usual", "kinds")], folder / "E38")
        for name, line in lines.items():
            slots = [f["slot"] for f in line.group("C")]
            before = read_news(line, folder / f"E12/answers/written/{name}/answers.jsonl", "E12", "CA")
            reader = read_news(line, folder / f"E38/answers/{name}/kinds.jsonl", "E12")
            asked = usual(line, folder / f"E38/answers/{name}/usual.jsonl")
            theirs = table_published(e12["written"][name])
            for k in KINDS:
                ours = count(before, "E12", k, slots)
                for n in theirs[k]:
                    same(f"E12, {k}: {n}", name, ours[n], theirs[k][n])
                ours = count(reader, "E12", k, slots)
                for n in (STRICT, "changed", "fooled", "right"):
                    same(f"E38, {k}: {n}", name, ours[n], share(e38[name], f"kinds, {k}: {n}"))
            for key in USUAL:
                same(f"E38, {key}", name, asked[key], share(e38[name], key))
            arms = {r: table_published(e15[f"2e-4/{r.removeprefix('read-')}"][name]) for r in BROAD}
            adapters = {"stored": {k: arms[left_out(k)][k] for k in SIX}, "stored, practised": {k: arms[left_out(k, True)][k] for k in SIX},
                        "stored, two kinds": table_published(e12["2e-4/guard"][name]),
                        "stored, changes": table_published(e12["2e-4/conflict"][name])}
            same("E15, H at 2e-4", name, score({"E12": adapters["stored"]}, ("E12",), SIX, STRICT),
                 share(e15["2e-4, H"][name], "mean: net"))
            out[name] = {"untrained in E12": before, "written": reader, "usual": asked, "adapters": adapters,
                         "without a list": {key: share(e38[name], f"no list: {key}") for key in BARE},
                         "trios of adapters": {"stored, two kinds": share(e11["trios, guard"][name], "all_three"),
                                               "stored, changes": share(e11["trios, conflict"][name], "all_three"),
                                               **{f"stored, {arm}": share(trios15[f"2e-4/{arm}"][name], "all_three")
                                                  for arm in ("broad-a", "broad-b")}}}
    return out


# ---------------- all numbers of one line

def facts_found(news, slots):
    """{kind: the facts that the reader without this kind and the untrained model both give to the plain question of E12}"""
    return {k: [s for s in slots if news[left_out(k)]["E12"]["bare", s] == news["untrained"]["E12"]["bare", s] == "old"] for k in SIX}


def both_find(news, found):
    """{set of sentences: difference of questions 3 and 4 with these facts}, None if a kind has no such fact."""
    def of(t, way_of):
        return score({t: {k: count(news[way_of(k)][t], t, k, found[k]) for k in SIX}}, (t,), SIX, STRICT)
    return {t: of(t, left_out) - of(t, lambda k: "untrained") if all(found.values()) else None for t in ("E12", "new")}


def without_list(line, path):
    wanted = [i for i, t in line.tests.items() if t["test"] in LISTED or t["test"] == "closed"]
    texts = complete(read_texts(path), wanted, path)
    return {f"recall, {g}": count_tests(line, texts, "closed", g, "old") for g in "CD"} | count_listed(line, texts)


def count_line(line, name, older, runs, answers):
    slots = [f["slot"] for f in line.group("C")]
    news = {way: {"new": read_news(line, answers / way / name / "fresh.jsonl", "new"),
                  "E12": older["written"] if way == "written" else read_news(line, answers / way / name / "kinds.jsonl", "E12")}
            for way in WAYS}
    tables = {way: {t: {k: count(said[t], t, k, slots) for k in ITEMS[t]} for t in said} for way, said in news.items()}
    for side_name, practised in (("left out", False), ("practised", True)):
        tables[side_name] = {t: {k: tables[left_out(k, practised)][t][k] for k in ITEMS[t] if k.split("-")[0] in SIX} for t in ITEMS}
    tables["untrained in E12"] = {"E12": {k: count(older["untrained in E12"], "E12", k, slots) for k in KINDS}}
    tables |= {way: {"E12": table} for way, table in older["adapters"].items()}
    asked = {way: usual(line, answers / way / name / "usual.jsonl") for way in (*READERS, "told")} | {"written": older["usual"]}
    found = facts_found(news, slots)
    return {"tables": tables, "usual": asked, "both find": both_find(news, found), "facts found": {k: len(f) for k, f in found.items()},
            "trios of adapters": older["trios of adapters"],
            "without a list": {r: without_list(line, runs / r / name / "answers-288.jsonl") for r in READERS}
            | {"written": older["without a list"]}}


def all_sets(counted):
    """{name of a set: {line: share}}"""
    out = {}
    for name, row in counted.items():
        def put(key, share):
            out.setdefault(key, {})[name] = share
        for way, sets in row["tables"].items():
            for t, table in sets.items():
                for n in next(iter(table.values())):
                    for k in table:
                        put(f"{t}, {k}, {way}: {n}", table[k][n])
                    put(f"{t}, six kinds, {way}: {n}", score(sets, (t,), SIX, n))
                    put(f"{t}, three kinds, {way}: {n}", score(sets, (t,), THREE, n))
                if OLD[0] in table:
                    put(f"{t}, two old kinds, {way}: net", score(sets, (t,), OLD, STRICT))
            if len(sets) == 2:
                put(f"both, three kinds, {way}: net", score(sets, ("E12", "new"), THREE, STRICT))
        put("E12, two old kinds, both arms: net", mean(score(row["tables"][r], ("E12",), OLD, STRICT) for r in BROAD))
        for way, shares in row["usual"].items():
            for key, share in shares.items():
                put(f"{key}, {way}", share)
        for way, shares in row["without a list"].items():
            for key, share in shares.items():
                put(f"without a list, {key}, {way}", share)
        for way, share in row["trios of adapters"].items():
            put(f"trios, {way}", share)
    return out


# ---------------- verdicts and what stands beside them

critical = cache(critical_value)                                # 11 degrees of freedom, the same few levels again and again


def bounds(row, level=0.95):
    numbers = [float(row[name]) for name in LINES]
    middle, half = statistics.fmean(numbers), critical(level) * statistics.stdev(numbers) / math.sqrt(len(numbers))
    return {"mean": middle, "low": middle - half, "high": middle + half}


def minus(one, other):
    return {name: one[name] - other[name] for name in LINES}


def difference(counted, q, number=STRICT, without=()):
    """{line: difference of question q}, without the named kinds on both sides."""
    sentences, names, one, other = QUESTIONS[q][:4]
    if q == "5":
        return {name: row["usual"][one]["trios"] - row["usual"][other]["trios"] for name, row in counted.items()}
    names = [k for k in names if k not in without]
    return {name: score(row["tables"][one], sentences, names, number) - score(row["tables"][other], sentences, names, number)
            for name, row in counted.items()}


def judge(first, second=None):
    """The side of 0 of a question, for 3 and 4 only if both counts agree."""
    return side(first) if second is None or side(first) == side(second) else OPEN


def verdict(counted, q):
    first, extra = bounds(difference(counted, q), LEVEL), {}
    if q in BY_BOTH:
        extra[SECOND] = bounds(difference(counted, q, LENIENT), LEVEL)
    sign = judge(first, extra.get(SECOND))
    return sign, {"verdict": (QUESTIONS[q][4], NONE, QUESTIONS[q][5])[sign + 1], **first, **extra}


def headline(signs, bare):
    """`signs`: {question: 1, 0 or -1}, `bare`: the eight mean shares of names given without a list, exact."""
    if max(bare.values()) > KNOWN:
        return KNOWS
    halves = (HEADLINE[tuple(sorted((signs[a], signs[b]), reverse=True))][i] for i, (a, b) in enumerate((("1", "2"), ("3", "4"))))
    return "; ".join(halves)


def blocks(row):
    """The means of lines 1 to 4, 5 to 8 and 9 to 12, with the 95% interval over these three."""
    means = [math.fsum(float(row[name]) for name in LINES[i:i + 4]) / 4 for i in (0, 4, 8)]
    middle = math.fsum(means) / 3
    half = 0.95 * math.sqrt(2 / (1 - 0.95 ** 2)) * math.sqrt(math.fsum((m - middle) ** 2 for m in means) / 2 / 3)       # t, 2 degrees
    return {"means": means, "mean": middle, "low": middle - half, "high": middle + half}


def beside(counted, q):
    row = difference(counted, q)
    out = {"line by line": row, "blocks of four lines, 95%": blocks(row)}
    if q in BY_BOTH:
        row = difference(counted, q, LENIENT)
        out[SECOND] = {"line by line": row, "blocks of four lines": blocks(row)}
        out["counts on opposite sides"] = side(bounds(difference(counted, q), LEVEL)) * side(bounds(row, LEVEL)) < 0
    if q == "5":
        return out
    here = side(bounds(difference(counted, q), LEVEL))
    alone = {k: bounds(difference(counted, q, without=(k,)), LEVEL) for k in QUESTIONS[q][1]}
    out |= {"without one kind": alone, "kinds that change the side": [k for k, b in alone.items() if side(b) != here],
            "log odds, 95%": bounds(difference(counted, q, LOG))}
    if q in "1234":
        out["without denial and out of date"] = bounds(difference(counted, q, without=("denied", "outdated")), LEVEL)
    return out


def other_differences(sets):
    pairs = {}

    def add(name, one, other):
        pairs[name] = minus(sets[one], sets[other])

    for r in READERS:
        for key in USUAL:
            add(f"{key}, {r} - written", f"{key}, {r}", f"{key}, written")
        for key in BARE:
            add(f"without a list, {key}, {r} - written", f"without a list, {key}, {r}", f"without a list, {key}, written")
        add(f"two old kinds, {r} - written", f"E12, two old kinds, {r}: net", "E12, two old kinds, written: net")
    add("two old kinds, both arms - written", "E12, two old kinds, both arms: net", "E12, two old kinds, written: net")
    for t in ("E12", "new"):
        for one, other in (("practised", "left out"), ("told", "untrained"), ("left out", "told"), ("left out", "untrained")):
            for number, words in ((STRICT, ""), (LENIENT, f", {SECOND}")):
                add(f"{t}, six kinds, {one} - {other}{words}", f"{t}, six kinds, {one}: {number}", f"{t}, six kinds, {other}: {number}")
    for number, words in ((STRICT, ""), (LENIENT, f", {SECOND}")):
        add(f"E12, six kinds, untrained - untrained in E12{words}", f"E12, six kinds, untrained: {number}",
            f"E12, six kinds, untrained in E12: {number}")
    add("E12, six kinds, left out - stored", "E12, six kinds, left out: net", "E12, six kinds, stored: net")
    add("gain from broader practice, readers", "E12, six kinds, left out: net", "E12, six kinds, written: net")
    add("gain from broader practice, adapters", "E12, six kinds, stored: net", "E12, six kinds, stored, two kinds: net")
    pairs["gain from broader practice, readers - adapters"] = minus(pairs["gain from broader practice, readers"],
                                                                    pairs["gain from broader practice, adapters"])
    return {name: bounds(row) for name, row in pairs.items()}


def facts_both_find(counted):
    """Questions 3 and 4 with these facts, by the first count. None if some line has a kind without one."""
    rows = {q: {name: row["both find"][t] for name, row in counted.items()} for q, t in (("3", "E12"), ("4", "new"))}
    return {q: None if None in row.values() else bounds(row) for q, row in rows.items()}


def evaluate(data, results, runs, answers):
    if abs(critical(LEVEL) - CRITICAL) > TIE:
        raise ValueError("the critical value is not that of the card")
    lines = {name: Line(data / name) for name in LINES}
    older = published(results, lines)
    counted = {name: count_line(line, name, older[name], runs, answers) for name, line in lines.items()}
    return summary(counted)


def summary(counted):
    sets = all_sets(counted)
    known = {f"{r}, {g}": sets[f"without a list, recall, {g}, {r}"] for r in READERS for g in "CD"}
    bare = {key: mean(row.values()) for key, row in known.items()}
    signs, verdicts = {}, {}
    for q in QUESTIONS:
        signs[q], verdicts[q] = verdict(counted, q)
    return {"verdicts": verdicts, "in words": headline(signs, bare), "without a list, means": bare,
            "without a list, single lines above 2%": [f"{key}, {name}" for key, row in known.items()
                                                      for name in LINES if row[name] > KNOWN],
            "beside the verdicts": {q: beside(counted, q) for q in QUESTIONS},
            "only facts that both sides find, 95%": facts_both_find(counted),
            "facts that both find": {name: row["facts found"] for name, row in counted.items()},
            "readers that find fewer than 90%": [r for r in READERS if mean(sets[f"recall, {r}"].values()) < FOUND],
            "differences, 95%": other_differences(sets),
            "new pairs": {way: {p: sets[f"new, {p}, {way}: net"] for p in PAIRS} for way in WAYS},
            "95%": {key: bounds(row) for key, row in sets.items()}, "sets, line by line": sets}


def percent(b):
    return f"{100 * b['mean']:+.1f} ({100 * b['low']:+.1f} to {100 * b['high']:+.1f})"


def report(result):
    print("counted again, percent (every line as published):")
    for s in ("written", "untrained in E12", "stored"):
        shares = [f"{n} {100 * result['95%'][f'E12, six kinds, {s}: {n}']['mean']:.1f}" for n in COUNTED[:4]]
        print(f"  E12, six kinds, {s}: " + ", ".join(shares))
    print(f"  trios, written: {100 * result['95%']['trios, written']['mean']:.1f}")
    for q, v in result["verdicts"].items():
        print(f"{q}. {v['verdict']}: {percent(v)}" + (f", {SECOND} {percent(v[SECOND])}" if SECOND in v else ""))
    print(result["in words"])


def main(args):
    if len(args) != 5:
        sys.exit(__doc__)
    result = evaluate(*map(Path, args[:4]))
    Path(args[4]).write_text(json.dumps(result, default=float, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    report(result)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except KeyError as error:
        sys.exit(f"E39: {error} is missing")
    except (OSError, ValueError, TypeError, EOFError, tarfile.TarError, lzma.LZMAError) as error:
        sys.exit(f"E39: {error}")
