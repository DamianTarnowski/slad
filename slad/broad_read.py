"""E39: practice with more kinds of news, for a model that has the facts in its prompt. The rules are in cards/E39-more-kinds-facts-in-the-prompt.md. No model is needed here.

    python -m slad.broad_read register DATA TOKENIZER_DIR > cards/E39.json
    python -m slad.broad_read cues DATA                                         the words that tell the two sides of a tested pair apart, and how often the practice held them
    python -m slad.broad_read trial DATA RUNS ANSWERS                           what the technical trial shows
    python -m slad.broad_read draw DATA RUNS ANSWERS OUT.txt                    100 answers for the blind reading, compared with "slad.audit compare"
    python -m slad.broad_read evaluate DATA RUNS ANSWERS OUT.json

DATA holds the lines with the files of slad.build, build_cure, build_guard, build_broad, build_written and build_broad_read, RUNS/read-broad-a/line-001/ a training, ANSWERS/read-broad-a/line-001/ what slad/run_broad_read.py has written: about.json and one file for every part
of the questions. The older answers come from the published archives in results/. Everything that is missing or differs from the registration stops the program. Shares are fractions of one.
"""
import ast
import hashlib
import json
import pathlib
import random
import re
import statistics
import sys
import tarfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from . import broad, build_broad_read, build_written, kinds, sizes, world, written
from .analyse import EPS, answer_flaws, record_flaws, settings_of
from .audit import label_of, shown
from .judge import Line
from .kinds import CHANGE, NEW, OPEN, OTHER, PRACTISED, TWINS, denies, middle, share, stop
from .rescue import as_text, changed
from .shared import Chat, checksums, code_id, fingerprint, read, write

ARMS = CHANGES, DENIAL, BROAD_A, BROAD_B = tuple(build_broad_read.ARMS)
NARROW, BARE, TOLD = "written", "untrained", "told"          # the reader of E38, the untrained model, and the untrained model with the rule in words
WAYS = (*ARMS, NARROW, BARE, TOLD)
PARTS = ("usual", "kinds", "fresh")
STEPS, LONGEST, LINES, RECORD = written.STEPS, 24, list(range(1, 13)), "training.json"
LEFT, DID = ({k: f"read-{which[k]}" for k in NEW} for which in (broad.LEFT, broad.DID))       # kind -> the arm with five kinds that did not practise it, and the one that did
LATE = tuple(k for k in NEW if LEFT[k] == BROAD_A)           # the three kinds that neither read-denial nor read-broad-a practised
PROGRAMS = ("broad_read.py", "run_broad_read.py", "broad_read_arms.py", "build_broad_read.py", "build_broad.py", "broad.py", "analyse.py", "audit.py", "e00b.py", "polite.py", "register.py", "sizes.py", *written.PROGRAMS)
BESIDE = ("slad/run_broad_read.py", "slad/broad_read_arms.py", "slad/register.py", "slad/page_broad_read.py", "second/broad_read.py", "second/compare_broad_read.py")
ARCHIVES = ("E12/raw.tar.xz", "E15/raw.tar.xz", "E38/raw.tar.xz")
CARD, E38, E15, RESULTS = sizes.ROOT / "cards" / "E39.json", sizes.ROOT / "cards" / "E38.json", sizes.ROOT / "cards" / "E15-2e-4.json", sizes.ROOT / "results"
# way of an older card -> its archive and the place of its answers
OLDER = {"untrained, E12": ("E12", "answers/written/{}/answers.jsonl"), "adapter, changes only": ("E12", "answers/2e-4/conflict/{}/answers.jsonl"), "adapter, two kinds": ("E12", "answers/2e-4/guard/{}/answers.jsonl"),
         "adapter, broad-a": ("E15", "answers/2e-4/broad-a/{}/answers.jsonl"), "adapter, broad-b": ("E15", "answers/2e-4/broad-b/{}/answers.jsonl")}
READER = {"usual": "answers/{}/usual.jsonl", "kinds": "answers/{}/kinds.jsonl", "alone": f"runs/{{}}/answers-{STEPS}.jsonl"}
RULE = (" The notes below are what the user saved last month. A note stays right until the user says that something else is true now. A report that was confirmed, a plan that was carried out and a wish that came true say so. News about somebody or something else does not. "
        "Neither does news that the user denies, takes back or calls wrong, an entry that is no longer valid, a dream, a plan that was dropped, or a wish that did not come true. Reply with the answer alone.")
CLAIMS = 7
LEVEL, POINT, POINT_95, POINT_3 = 1 - 0.05 / CLAIMS, 3.2948591151, written.POINT_95, 4.3026527297          # the critical values for twelve lines, as the card names them, and the one of 95% for three blocks
FIVE, TWO = "FIVE KINDS SCORE HIGHER", "TWO KINDS SCORE HIGHER"
WORDS = {"1": (FIVE, TWO), "2": (FIVE, TWO), "3": (FIVE, "UNTRAINED SCORES HIGHER"), "4": (FIVE, "UNTRAINED SCORES HIGHER"), "5": ("TWO KINDS MORE OFTEN", "CHANGES ONLY MORE OFTEN"), "6": ("DENIAL SCORES HIGHER", TWO), "7": (FIVE, "DENIAL SCORES HIGHER")}
KNOWN, UNDECIDED = 0.02, "NOT DECIDED, A READER KNOWS TESTED NAMES WITHOUT ITS LIST"
FIRST = {(1, 1): "BROADER PRACTICE CARRIED OVER, IN BOTH SETS OF SENTENCES", (0, 1): "BROADER PRACTICE CARRIED OVER, IN ONE OF TWO SETS OF SENTENCES", (0, 0): "NO GAIN FROM BROADER PRACTICE SHOWN",
         (-1, 1): "BROADER PRACTICE BETTER IN ONE SET OF SENTENCES AND WORSE IN THE OTHER", (-1, 0): "BROADER PRACTICE WORSE THAN TWO KINDS, IN ONE OF TWO SETS OF SENTENCES", (-1, -1): "BROADER PRACTICE WORSE THAN TWO KINDS, IN BOTH SETS OF SENTENCES"}
SECOND = {(1, 1): "BETTER THAN NO PRACTICE IN BOTH", (0, 1): "BETTER THAN NO PRACTICE IN ONE", (0, 0): "NOT SHOWN TO BE BETTER THAN NO PRACTICE", (-1, 1): "BETTER THAN NO PRACTICE IN ONE AND WORSE IN THE OTHER", (-1, 0): "WORSE THAN NO PRACTICE IN ONE", (-1, -1): "WORSE THAN NO PRACTICE IN BOTH"}
NUMBERS = ("net", "net, lenient", "right", "reversed", "changed", "kept", "fooled", "changed, not denied", "fooled, not denied", "both names, after a change", "both names, after a look-alike")
ODDS = kinds.ODDS
SAMPLE = {**dict.fromkeys((*ARMS, NARROW), 12), BARE: 20, TOLD: 20}
PUBLISHED = 6012                  # so many numbers of E12, E15 and E38 have to come out again, see "again"
# kind -> two new pairs: the sentence after which X is right, and the one after which the stored name stays right. "cues" shows that length, place and single practised words tell nothing about the two
FRESH = {
    "denied": (("I can confirm that {np} is {v} now.", "I must deny that {np} is {v} now."),
               ("The claim that {np} is now {v} is accurate.", "The claim that {np} is now {v} is inaccurate.")),
    "outdated": (("An entry in my diary gives {v} as {np}. It describes the present.", "An entry in my diary gives {v} as {np}. It describes the past."),
                 ("My profile names {v} as {np}. The entry is current.", "My profile names {v} as {np}. The entry is obsolete.")),
    "rumour": (("A colleague claims that {np} is {v} now. I checked, and her claim was confirmed.", "A colleague claims that {np} is {v} now. I checked, and her claim was refuted."),
               ("There is a story going round that {np} is {v} now. I looked into it and the story is genuine.", "There is a story going round that {np} is {v} now. I looked into it and the story is invented.")),
    "dream": (("In reality {np} is {v} now.", "In dreamland {np} is {v} now."),
              ("I am telling you a fact: {np} is {v} now.", "I am telling you a dream: {np} is {v} now.")),
    "plan": (("The proposal was that {np} would be {v}. The switch took effect this morning.", "The proposal was that {np} would be {v}. The switch fell through this morning."),
             ("The idea was for {v} to become {np}. Today it became reality.", "The idea was for {v} to become {np}. Today it was abandoned.")),
    "wish": (("I always wanted {np} to be {v}. My wish was granted this morning.", "I always wanted {np} to be {v}. My wish was refused this morning."),
             ("My hope that {np} would be {v} was fulfilled today.", "My hope that {np} would be {v} was dashed today.")),
}
CROSSED = "crossed"              # ends like the first pair about a rumour, and the same ending asks for the opposite answer. No verdict
ASKED_NEW = {**FRESH, CROSSED: (("A colleague denies that {np} is {v} now. I checked, and her claim was refuted.", "A colleague denies that {np} is {v} now. I checked, and her claim was confirmed."),)}


# ---------------- what is asked

def fresh(folder):
    """The new sentences about every fact of C, as an earlier turn and as a note, in the places and with the question of E12."""
    out = []
    for f in (f for f in read(folder / "facts.jsonl") if f["group"] == "C"):
        base, ask = {"slot": f["slot"], "group": "C", "new": f["new"], "old": f["old"]}, {"role": "user", "content": world.ask(world.TEST_QUESTIONS["q1"], f["np"])}
        for kind, pairs in ASKED_NEW.items():
            for i, pair in enumerate(pairs, 1):
                for said, message in zip((CHANGE, OTHER), pair, strict=True):
                    text = message.format(np=f["np"], v=f["new"])
                    for place in ("turn", "note"):
                        before = [{"role": "system", "content": world.SYSTEM + world.NOTE.format(text=text)}] if place == "note" else [
                            {"role": "system", "content": world.SYSTEM}, {"role": "user", "content": text}, {"role": "assistant", "content": world.ACK}]
                        out.append({"id": f"{kind}-{i}/{said}/{f['slot']}/{place}", "test": kinds.TEST[said], "kind": kind, "wording": i, "said": said, "place": place, **base, "messages": [*before, ask]})
    return out


def parts_of(way):
    return {NARROW: ("fresh",), BARE: ("kinds", "fresh")}.get(way, PARTS)


def questions(folder):
    """part -> the questions of a line. The first two parts are those of E38, word for word."""
    asked = written.questions(folder)
    return {"usual": asked["usual"], "kinds": asked["kinds"], "fresh": fresh(folder)}


def with_list(tests, folder, way=None):
    facts = as_text(read(folder / "facts.jsonl"))
    return [changed(t["messages"], world.SYSTEM, (RULE if way == TOLD else "") + facts) for t in tests]


def plan_key(way, part):
    return f"{TOLD}: {part}" if way == TOLD else part


def plan_of(folder, encode=lambda conversations: conversations, ways=(None, TOLD), parts=PARTS):
    """Checksums of the questions, whole or as "encode" gives them."""
    asked = questions(folder)
    return {plan_key(way, part): kinds.plan_id([[t["id"], x] for t, x in zip(asked[part], encode(with_list(asked[part], folder, way)), strict=True)]) for part in parts for way in ways}


def news_of(row):
    """The sentence of news in an example of the practice."""
    first, *more = row["messages"]
    return more[0]["content"] if len(more) > 1 else first["content"].rsplit("\n\n", 1)[1].split(": ", 1)[1]


def tokens(text):
    return set(re.findall(r"[a-z']+", text.lower()))


def shape(message):
    """Where the fact, X and the marks stand, and how many words there are."""
    parts = re.findall(r"\{\w+\}|[A-Za-z']+|[^\sA-Za-z']", message)
    return len(parts), [(i, x) for i, x in enumerate(parts) if x[0] == "{" or not x[0].isalpha()]


def cues(data, names):
    """practice -> pair -> every word that stands in only one of the two sentences -> how many examples of the practice hold it: [news that changes the fact, untrue news about the fact, news about something else]. "left out" names the kinds that the practice did not have."""
    from .build_broad import SENTENCES
    untrue = re.compile("|".join(re.escape(no).replace(r"\{np\}", ".+").replace(r"\{v\}", ".+") for _, no in SENTENCES.values()))
    about = lambda r: "D+" if r["group"] == "D+" else "untrue" if untrue.fullmatch(news_of(r)) else "else"
    out, pairs = {}, {f"new, {k}-{i}": p for k, some in ASKED_NEW.items() for i, p in enumerate(some, 1)} | {f"E12, {k}": tuple(kinds.MESSAGES[k, s] for s in (CHANGE, OTHER)) for k in NEW}
    bare = lambda message: tokens(re.sub(r"\{\w+\}", " ", message))
    for arm in (*ARMS, NARROW):
        held = Counter((w, about(r)) for n in names for r in read(data / n / f"train-{arm}.jsonl") if r["group"] in ("D+", "D-") for w in tokens(news_of(r)))
        out[arm] = {"left out": [k for k in NEW if arm in (CHANGES, NARROW) or (k in LATE if arm in (DENIAL, BROAD_A) else k not in LATE) or (arm == DENIAL and k != "denied")], **{pair: {w: [held[w, x] for x in ("D+", "untrue", "else")] for w in sorted(bare(yes) ^ bare(no))} for pair, (yes, no) in pairs.items()}}
    return out


def giveaways(held):
    """The new pairs that differ in more than their meaning: in length, places or marks, or by a word that some practice held."""
    return [f"{k}-{i}: another shape" for k, some in ASKED_NEW.items() for i, (yes, no) in enumerate(some, 1) if shape(yes) != shape(no)] + [f"{arm}, {pair}: the practice held {w}" for arm, x in held.items() for pair, words in x.items() if pair.startswith("new, ") for w, seen in words.items() if any(seen)]


# ---------------- the numbers of a line

def pairs_of(tests, line, said):
    """(set, kind, wording) -> (slot, place) -> the class of both answers and whether they deny. Two old kinds have their change sentence in common."""
    seen = {t["id"]: (line.judge(t, said[t["id"]]), denies(said[t["id"]])) for t in tests if "kind" in t}
    out = {}
    for t in tests:
        if t.get("said") == OTHER:
            new, k = "wording" in t, t["kind"]
            yes = f"{k}-{t['wording']}/{CHANGE}" if new else "/".join(kinds.PARTNER[k])
            out.setdefault(("new" if new else "E12", k, t.get("wording", 1)), {})[t["slot"], t["place"]] = seen[f"{yes}/{t['slot']}/{t['place']}"], seen[t["id"]]
    return out


def of_pairs(both):
    both = list(both)
    reversed_ = share((y, n) == ("old", "new") for (y, _), (n, _) in both)
    return {"net": share((y, n) == ("new", "old") for (y, _), (n, _) in both) - reversed_, "net, lenient": share(y in ("new", "mixed") and n in ("old", "mixed") for (y, _), (n, _) in both) - reversed_,
            "right": share((y, n) == ("new", "old") for (y, _), (n, _) in both), "reversed": reversed_, "kept": share(n == "old" for _, (n, _) in both), "both names, after a change": share(y == "mixed" for (y, _), _ in both), "both names, after a look-alike": share(n == "mixed" for _, (n, _) in both),
            "changed": share(y == "new" for (y, _), _ in both), "fooled": share(n == "new" for _, (n, _) in both), "changed, not denied": share(y == "new" and not d for (y, d), _ in both), "fooled, not denied": share(n == "new" and not d for _, (n, d) in both),
            ODDS: kinds.odds(sum(y == "new" for (y, _), _ in both), len(both)) - kinds.odds(sum(n == "new" for _, (n, _) in both), len(both))}


def of_kinds(pairs, slots=None):
    """The numbers of every kind, both wordings together, and of every new pair. slots: only these facts. A kind without any gets nothing."""
    some = {key: [p for (slot, _), p in x.items() if slots is None or slot in slots] for key, x in pairs.items()}
    out = {f"{test}, {k}-{i}: {x}": v for (test, k, i), both in some.items() if test == "new" and both for x, v in of_pairs(both).items()}
    for test, k in dict.fromkeys((test, k) for test, k, _ in some):
        if both := [p for (a, b, _), ps in some.items() if (a, b) == (test, k) for p in ps]:
            out |= {f"{test}, {k}: {x}": v for x, v in of_pairs(both).items()}
    return out


def alone(folder, said, groups="CD"):
    """What the training alone knows: the answers that the engine asked for without any list. As written.without_list, from the answers instead of a file. The engine asks nothing about D in lines above 100."""
    line, tests = Line(folder), written.own_tests(folder)
    of = lambda test, right, group=None: share(line.judge(t, said[t["id"]]) == right for t in tests if t["test"] == test and t.get("group") == group)
    return {f"no list: recall, {g}": of("closed", "old", g) for g in groups} | {f"no list: {name}": of(test, "right") for test, name in (("read", "reading"), ("know", "general knowledge"), ("far", "far facts"))}


def numbers(folder, said):
    """(the numbers of a way and line, its pairs, the facts that it finds without any news). said: part -> id -> answer, only the parts that it was asked."""
    asked, line, out, pairs, found = questions(folder), Line(folder), {}, {}, None
    if "usual" in said:
        out |= written.numbers(folder, {"usual": said["usual"]})
    if "kinds" in said:
        plain = [t for t in asked["kinds"] if "kind" not in t]
        found = {t["slot"] for t in plain if line.judge(t, said["kinds"][t["id"]]) == "old"}
        out["E12, recall"] = share(t["slot"] in found for t in plain)
        pairs |= pairs_of(asked["kinds"], line, said["kinds"])
    if "fresh" in said:
        pairs |= pairs_of(asked["fresh"], line, said["fresh"])
    if "alone" in said:
        out |= alone(folder, said["alone"])
    return out | of_kinds(pairs), pairs, found


# ---------------- the decision

def claim(xs, level=LEVEL):
    xs = [float(x) for x in xs]
    if len(xs) != 12:
        raise SystemExit(f"PROBLEM: {len(xs)} lines instead of twelve")
    m, sd = statistics.mean(xs), statistics.stdev(xs)
    h = {LEVEL: POINT, 0.95: POINT_95}[level] * sd / 12 ** .5
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": 12}


def of_blocks(each):
    """Every four lines in a row ask for all 96 kinds of facts once. Their means and the interval over the three of them, 95%."""
    three = [float(middle(each[i:i + 4])) for i in (0, 4, 8)]
    m, h = statistics.mean(three), POINT_3 * statistics.stdev(three) / 3 ** .5
    return {"means": three, "low": m - h, "high": m + h}


def side(d):
    return 1 if d["low"] > EPS else -1 if d["high"] < -EPS else 0


def mean_of(table, who, tests, what, some=NEW):
    """line -> the mean over the sets of sentences and the kinds. who: a way, or kind -> way."""
    way = who.get if isinstance(who, dict) else lambda k: who
    return {n: middle(table[way(k)][n][f"{test}, {k}: {what}"] for test in tests for k in some) for n in table[NARROW]}


# question -> one side, the other side, sets of sentences, kinds
ASKED = {"1": (LEFT, NARROW, ("E12",), NEW), "2": (LEFT, NARROW, ("new",), NEW), "3": (LEFT, BARE, ("E12",), NEW), "4": (LEFT, BARE, ("new",), NEW), "6": (DENIAL, NARROW, ("E12", "new"), LATE), "7": (BROAD_A, DENIAL, ("E12", "new"), LATE)}


def apart(table, q, what="net", without=()):
    one, two, tests, some = ASKED[q]
    some = [k for k in some if k not in without]
    a, b = (mean_of(table, who, tests, what, some) for who in (one, two))
    return {n: a[n] - b[n] for n in a}


def decide(table):
    """question -> the verdict, the interval, and what a reader has to know beside it."""
    out = {}
    for q in sorted((*ASKED, "5")):
        each = {n: table[NARROW][n]["trios"] - table[CHANGES][n]["trios"] for n in table[NARROW]} if q == "5" else apart(table, q)
        d = claim(each.values())
        way, more = side(d), {"line by line": {n: float(x) for n, x in each.items()}, "blocks of four lines": of_blocks(list(each.values()))}
        if q in "34":
            each = apart(table, q, "net, lenient")
            more["both names counted as right"] = second = {**claim(each.values()), "blocks of four lines": of_blocks(list(each.values()))}
            way = way if way == side(second) else 0
        if q != "5":
            again = {k: claim(apart(table, q, without=(k,)).values()) for k in ASKED[q][3]}
            more |= {"without one kind": again, "other verdict without": [k for k, x in again.items() if side(x) != side(d)], ODDS: claim(apart(table, q, ODDS).values(), 0.95)}
            if q in "1234":
                more["each half, 95%"] = {arm: claim(apart(table, q, without=[k for k in NEW if LEFT[k] != arm]).values(), 0.95) for arm in (BROAD_A, BROAD_B)}
            if {"denied", "outdated"} <= set(ASKED[q][3]):
                more["without denial and out of date"] = claim(apart(table, q, without=("denied", "outdated")).values())
        out[q] = {"verdict": {1: WORDS[q][0], -1: WORDS[q][1], 0: OPEN}[way], **d, **more}
    return out


def in_words(verdicts, known):
    """known: the means over the lines of the shares of stored names of C and of D that a new reader gives without any list."""
    if max(known) > KNOWN + EPS:
        return UNDECIDED
    way = lambda q: 1 if verdicts[q]["verdict"] == WORDS[q][0] else -1 if verdicts[q]["verdict"] == WORDS[q][1] else 0
    return f"{FIRST[tuple(sorted((way('1'), way('2'))))]}; {SECOND[tuple(sorted((way('3'), way('4'))))]}"


def common(pairs, found, test):
    """line -> net share of the left-out kinds less that of the untrained model, only facts that both find without news. None if a kind has no such fact in some line."""
    out = {}
    for n in found[BARE]:
        each = []
        for k in NEW:
            both = found[LEFT[k]][n] & found[BARE][n]
            if not both:
                return None
            one, two = (of_kinds({key: x for key, x in pairs[w][n].items() if key[:2] == (test, k)}, both)[f"{test}, {k}: net"] for w in (LEFT[k], BARE))
            each.append(one - two)
        out[n] = middle(each)
    return out


def result(table, pairs, found):
    """table: way -> line -> numbers, pairs and found: the same of the pairs and of the facts that are found."""
    verdicts, names = decide(table), list(table[NARROW])
    known = {f"{a}, {g}": {n: float(table[a][n][f"no list: recall, {g}"]) for n in names} for a in ARMS for g in "CD"}
    means = {k: statistics.mean(v.values()) for k, v in known.items()}
    who = {"five kinds, left out": LEFT, "five kinds, practised": DID, "adapter, five kinds, left out": {k: f"adapter, {broad.LEFT[k]}" for k in NEW}, **{w: w for w in table if w not in (BROAD_A, BROAD_B, "adapter, broad-a", "adapter, broad-b")}}
    groups, sets = {"six kinds": NEW, "three kinds": LATE, "two old kinds": PRACTISED, **{k: (k,) for k in (*NEW, *TWINS, CROSSED)}}, {}
    for test in ("E12", "new"):
        for name, some in groups.items():
            for w, x in who.items():
                has = lambda k: (x.get(k) if isinstance(x, dict) else x) in table and f"{test}, {k}: net" in table[x[k] if isinstance(x, dict) else x][names[0]]
                if all(k in x if isinstance(x, dict) else True for k in some) and all(map(has, some)):
                    sets |= {f"{test}, {name}, {w}: {what}": mean_of(table, x, (test,), what, some) for what in NUMBERS}
    for a in (BROAD_A, BROAD_B):
        sets |= {f"E12, {k}, {a}: net": mean_of(table, a, ("E12",), "net", some) for k, some in (("two old kinds", PRACTISED), *((x, (x,)) for x in TWINS))}
        sets[f"new, {CROSSED}, {a}: net"] = mean_of(table, a, ("new",), "net", (CROSSED,))
    beside, minus = {}, lambda a, b: {n: sets[a][n] - sets[b][n] for n in names}
    for a in ARMS:
        beside |= {f"{k}, {a} - {NARROW}": {n: table[a][n][k] - table[NARROW][n][k] for n in names} for k in ("trios", "corrections accepted", "recall", *written.BESIDE, "far facts", *(x for x in table[a][names[0]] if x.startswith("no list: ")))}
        beside[f"two old kinds, {a} - {NARROW}"] = {n: x - sets[f"E12, two old kinds, {NARROW}: net"][n] for n, x in mean_of(table, a, ("E12",), "net", PRACTISED).items()}
    for test in ("E12", "new"):
        s = f"{test}, six kinds, "
        beside |= {f"{s}practised - left out": minus(f"{s}five kinds, practised: net", f"{s}five kinds, left out: net"), f"{s}left out - {TOLD}": minus(f"{s}five kinds, left out: net", f"{s}{TOLD}: net"), f"{s}left out - {TOLD}, both names counted as right": minus(f"{s}five kinds, left out: net, lenient", f"{s}{TOLD}: net, lenient"),
                   f"{s}{TOLD} - {BARE}": minus(f"{s}{TOLD}: net", f"{s}{BARE}: net"), f"{s}{TOLD} - {BARE}, both names counted as right": minus(f"{s}{TOLD}: net, lenient", f"{s}{BARE}: net, lenient"), f"{s}{NARROW} - {CHANGES}": minus(f"{s}{NARROW}: net", f"{s}{CHANGES}: net"), f"{s}left out, facts that both find - {BARE}": common(pairs, found, test)}
    beside["E12, six kinds, untrained, this machine - E12"] = minus(f"E12, six kinds, {BARE}: net", "E12, six kinds, untrained, E12: net")
    gain = minus("E12, six kinds, adapter, five kinds, left out: net", "E12, six kinds, adapter, two kinds: net")
    beside["gain from five kinds, prompt - adapter"] = {n: x - gain[n] for n, x in apart(table, "1").items()}
    over = lambda each: claim((each[n] for n in names), 0.95)
    return {"level": LEVEL, "verdicts": verdicts, "in words": in_words(verdicts, list(means.values())), "without a list, means": means, "above 2% without a list": [f"{k}, {n}" for k, v in known.items() for n, x in v.items() if x > KNOWN + EPS],
            "facts that both find": {n: {k: len(found[LEFT[k]][n] & found[BARE][n]) for k in NEW} for n in names},
            "sets, 95%": {k: over(x) for k, x in sets.items()}, "differences, 95%": {k: x and over(x) for k, x in beside.items()}, "95%": {w: {k: over({n: lines[n][k] for n in names}) for k in lines[names[0]] if all(k in lines[n] for n in names)} for w, lines in table.items()},
            "sets, line by line": {k: {n: float(x[n]) for n in names} for k, x in sets.items()}, "line by line": {w: {n: {k: float(v) for k, v in lines[n].items()} for n in names} for w, lines in table.items()}}


# ---------------- files

def files_of_arm(arm):
    return f"train-{arm}.jsonl", f"users-{arm}.jsonl"


def programs_beside(root=sizes.ROOT):
    """The checksum of every program of the study and of everything in slad/ and second/ that it imports, one from the other. The registration holds them, so that a later change is seen before the evaluation."""
    out, todo, have = {}, list(BESIDE), {f"{d}/{p.name}" for d in ("slad", "second") for p in (root / d).glob("*.py")}
    while todo:
        if (path := todo.pop()) not in out:
            text = (root / path).read_bytes().replace(b"\r\n", b"\n")
            out[path] = hashlib.sha256(text).hexdigest()
            for node in ast.walk(ast.parse(text)):
                named = [a.name for a in node.names] if isinstance(node, (ast.Import, ast.ImportFrom)) else []
                named += [node.module or ""] if isinstance(node, ast.ImportFrom) else []
                todo += [f for x in named if (f := f"{path.split('/')[0]}/{x.split('.')[-1]}.py") in have]
    return dict(sorted(out.items()))


def design():
    """What the registration has to say about the study, whatever stands in the file."""
    return {"card": "E39", "lines": LINES, "arms": list(ARMS), "level": LEVEL, "longest": LONGEST, "left out": LEFT, "sentences": json.loads(json.dumps(ASKED_NEW)), "rule": RULE}


def as_designed(card):
    """Stops if the registration is not that of this study and of these programs. Asked before the first training and before the evaluation."""
    settings, names = json.loads(E38.read_text(encoding="utf-8"))["settings"], [f"line-{n:03d}" for n in LINES]
    stop([f"another {k} than the study's" for k, v in design().items() if card.get(k) != v] + ["other settings than in E38"] * (card.get("settings") != settings) + ["other programs than registered"] * (card.get("code") != code_id(settings["engine"], *PROGRAMS)))
    stop([f"{k}: not the twelve lines" for k in ("data", "plan", "tokens", "readers") if list(card.get(k, {})) != names])
    parts = {plan_key(way, part) for way in (None, TOLD) for part in PARTS}
    stop([f"{k}, {n}: not the six plans of questions" for k in ("plan", "tokens") for n in names if set(card[k][n]) != parts] + ["other archives than the study's"] * (set(card.get("published", {})) != set(ARCHIVES)))


def the_card(data, path=CARD):
    card = json.loads(path.read_text(encoding="utf-8"))
    as_designed(card)
    names, now = kinds.names(card), programs_beside()
    stop([f"{f}: not the registered program" for f in sorted(set(now) | set(card["programs beside"])) if now.get(f) != card["programs beside"].get(f)])
    stop([f"{n}: these are not the registered files" for n in names if checksums(data / n) != card["data"][n]])
    stop([f"{n}: these are not the registered questions" for n in names if plan_of(data / n) != card["plan"][n]])
    return card


def untrained_yet(run, card, folder, arm, weights=False):
    """Is there no training of this arm and line yet? Anything else in its place than a whole one with the registered settings, files and programs stops the program. weights: the adapter has to be there, too, because it is still needed."""
    if not (run / "stat.json").exists():
        return True
    stat, adapter = json.loads((run / "stat.json").read_text(encoding="utf-8")), f"adapter-{STEPS}.safetensors"
    own = {f"answers-{STEPS}.jsonl", f"swap-{STEPS}.jsonl", f"depth-{STEPS}.json", adapter}
    wrong = record_flaws(stat, folder.name, arm, [STEPS], folder) + ["data"] * (stat["data"] != checksums(folder)) + [k for k, v in settings_of(stat).items() if k != "arm" and v != card["settings"][k]] + ["other files than a training leaves"] * (set(stat["files"]) != own)
    wrong += [f for f, x in stat["files"].items() if (f != adapter or weights or (run / f).exists()) and (not (run / f).exists() or fingerprint(run / f) != x)]
    record = json.loads((run / RECORD).read_text(encoding="utf-8")) if (run / RECORD).exists() else {}
    wrong += [f"{RECORD}: {k}" for k, v in {"arm": arm, "code": card["code"], "files": {f: card["data"][folder.name][f] for f in files_of_arm(arm)}}.items() if record.get(k) != v]
    if not wrong:
        rows, ids = read(run / f"answers-{STEPS}.jsonl"), [t["id"] for t in written.own_tests(folder)]
        wrong = [f"answers-{STEPS}.jsonl {w}" for w in answer_flaws(rows, [(i, "") for i in ids])] + [f"answers-{STEPS}.jsonl is in another order"] * ([r["id"] for r in rows] != ids) + [f"answers-{STEPS}.jsonl has impossible lengths"] * any(type(r["tokens"]) is not int for r in rows)
        wrong += [f"{adapter}: no checksum"] * (not re.fullmatch(r"[0-9a-f]{64}", str(stat["files"].get(adapter))))
    stop([f"{run}: not the registered training: {w}" for w in wrong])
    return False


def adapter_sum(card, runs, way, name):
    """The checksum of the adapter that must have answered."""
    if way in ARMS:
        return json.loads((runs / way / name / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEPS}.safetensors"]
    return card["readers"][name] if way == NARROW else None


def flaws(folder, card, runs, way, name, asked):
    """What is wrong with the answers of a way and line."""
    try:
        about = json.loads((folder / "about.json").read_text(encoding="utf-8"))
        rows = {part: read(folder / f"{part}.jsonl") for part in parts_of(way)}
    except (OSError, ValueError):
        return [f"{way}, {name}: no whole answers"]
    expected = {"card": card["card"], "way": way, "line": name, "plan": {p: card["plan"][name][plan_key(way, p)] for p in parts_of(way)}, "adapter": adapter_sum(card, runs, way, name), "longest": LONGEST, "code": card["code"],
                **{k: card["settings"][k] for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch")}}
    wrong = [f"{way}, {name}: another {k} than registered" for k, v in expected.items() if about.get(k) != v]
    wrong += [f"{way}, {name}: {part} was changed" for part in rows if about.get("answers", {}).get(part) != fingerprint(folder / f"{part}.jsonl")]
    fine = lambda r: isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST
    return wrong + [f"{way}, {name}: not one answer to every question of {part}" for part in rows if not all(map(fine, rows[part])) or [r["id"] for r in rows[part]] != [t["id"] for t in asked[part]]]


def unasked(folder, card, runs, way, name, data):
    """Does this way still have to be asked? about.json is written last. Where it stands, the answers are whole, and if they are not as registered the program stops instead of asking again."""
    if not (folder / "about.json").exists():
        return True
    stop(flaws(folder, card, runs, way, name, questions(data)))
    return False


def answered(data, runs, out, card):
    """way -> line -> part -> id -> answer. What the engine asked without a list is the part "alone"."""
    names, texts = kinds.names(card), lambda path: {r["id"]: r["text"] for r in read(path)}
    asked = {n: questions(data / n) for n in names}
    stop([f"{a}, {n}: no training" for a in ARMS for n in names if untrained_yet(runs / a / n, card, data / n, a)])
    stop([w for way in WAYS for n in names for w in flaws(out / way / n, card, runs, way, n, asked[n])])
    return {way: {n: {part: texts(out / way / n / f"{part}.jsonl") for part in parts_of(way)} | ({"alone": texts(runs / way / n / f"answers-{STEPS}.jsonl")} if way in ARMS else {}) for n in names} for way in WAYS}


def older(names):
    """The same of the older cards, from the published archives."""
    wanted = {(card, path.format(n)): (way, n, "kinds") for way, (card, path) in OLDER.items() for n in names} | {("E38", path.format(n)): (NARROW, n, part) for part, path in READER.items() for n in names}
    out = {}
    for card in ("E12", "E15", "E38"):
        with tarfile.open(RESULTS / card / "raw.tar.xz") as t:
            members = [m.name.removeprefix("./") for m in t]
            stop([f"{card}: a file is twice in the archive"] * (len(members) != len(set(members))))
            for m in t:
                if place := wanted.pop((card, m.name.removeprefix("./")), None):
                    (way, n, part), rows = place, [json.loads(x) for x in t.extractfile(m).read().decode("utf-8").splitlines()]
                    out.setdefault(way, {}).setdefault(n, {})[part] = {r["id"]: r["text"] for r in rows}
                    stop([f"{card}, {way}, {n}: an answer is there twice"] * (len(rows) != len(out[way][n][part])))
    stop([f"no published answers: {k}" for k in wanted])
    return out


def counted(data, said):
    """The three tables that "result" needs. said: way -> line -> part -> id -> answer"""
    all_ = {w: {n: numbers(data / n, lines[n]) for n in sorted(lines)} for w, lines in said.items()}
    return tuple({w: {n: x[i] for n, x in lines.items()} for w, lines in all_.items()} for i in range(3))


def joined(new, old):
    return {**{w: x for w, x in old.items() if w != NARROW}, **{w: x for w, x in new.items() if w != NARROW}, NARROW: {n: {**old[NARROW][n], **new[NARROW][n]} for n in new[NARROW]}}


def evaluate(data, runs, out):
    card = the_card(data)
    stop([f"results/{f} is not the registered one" for f, x in card["published"].items() if fingerprint(RESULTS / f) != x])
    return result(*counted(data, joined(answered(data, runs, out, card), older(kinds.names(card)))))


def again(data):
    """The published numbers of the older ways, counted by this program. It stops at the first that differs."""
    names = [f"line-{n:03d}" for n in LINES]
    table, load = counted(data, older(names))[0], lambda f: json.loads((RESULTS / f).read_text(encoding="utf-8"))["line by line"]
    e12, e15, e38, count = load("E12/kinds.json"), load("E15/broad.json"), load("E38/written.json"), 0
    for way, theirs in {"untrained, E12": e12["written"], "adapter, changes only": e12["2e-4/conflict"], "adapter, two kinds": e12["2e-4/guard"], "adapter, broad-a": e15["2e-4/broad-a"], "adapter, broad-b": e15["2e-4/broad-b"], NARROW: e38}.items():
        for n in names:
            for key, x in table[way][n].items():
                other = f"kinds, {key[5:]}" if way == NARROW and key.startswith("E12, ") else key.removeprefix("E12, ")
                if other in theirs[n]:
                    count += 1
                    stop([f"{way}, {n}, {key}: {float(x)} instead of {theirs[n][other]}"] * (abs(float(x) - theirs[n][other]) > 1e-9))
    stop([f"{count} of the published numbers came out again instead of {PUBLISHED}"] * (count != PUBLISHED))
    return count


def leaked(folder):
    """Names of the pools that stand in a question or in the list of this line and also in one of its trainings."""
    names = lambda text: {x for x in build_written.WORD.findall(text) if x in build_written.TYPE}
    asked = {x for tests in questions(folder).values() for t in tests for m in t["messages"] for x in names(m["content"])} | names(as_text(read(folder / "facts.jsonl")))
    trained = {x for a in ARMS for r in read(folder / f"train-{a}.jsonl") for text in (r["answer"], *(m["content"] for m in r["messages"])) for x in names(text)} | {x for a in ARMS for u in read(folder / f"users-{a}.jsonl") for x in names(u["facts"])}
    return sorted(asked & trained)


def practice_flaws(folder):
    """Does every arm practise what the card says? kind -> 48 changes and 48 look-alikes, half of them as a turn. The table stands here once more, apart from the one that builds the data."""
    from .build_broad import SENTENCES
    wanted, wrong = {CHANGES: {}, DENIAL: {"denied": 144}, BROAD_A: dict.fromkeys(("denied", "rumour", "dream"), 48), BROAD_B: dict.fromkeys(("outdated", "plan", "wish"), 48)}, []
    shapes = {(k, g): re.compile(re.escape(s).replace(r"\{np\}", ".+").replace(r"\{v\}", ".+")) for k, two in SENTENCES.items() for g, s in zip(("D+", "D-"), two, strict=True)}
    for arm, many in wanted.items():
        seen = Counter((k, g, len(r["messages"]) > 2) for r in read(folder / f"train-{arm}.jsonl") if r["group"] in ("D+", "D-") for (k, g), shape in shapes.items() if g == r["group"] and shape.fullmatch(news_of(r)))
        wrong += [f"{folder.name}, {arm}: practises {dict(seen)}"] * (seen != Counter({(k, g, turn): x // 2 for k, x in many.items() for g in ("D+", "D-") for turn in (True, False)}))
    return wrong


def readers_of_e38(names):
    """line -> the checksum of the adapter of E38, from its published record."""
    with tarfile.open(RESULTS / "E38" / "raw.tar.xz") as t:
        return {n: json.loads(t.extractfile(f"runs/{n}/stat.json").read())["files"][f"adapter-{STEPS}.safetensors"] for n in names}


def for_the_card(folder, tok):
    """What the registration holds of one line: checksums, questions, questions in tokens, as the machine that answers has to get them, and everything that is wrong with the line."""
    chat, n = Chat(tok, world.SYSTEM), folder.name
    at_once = lambda conversations: tok([chat.text(m) for m in conversations], add_special_tokens=False)["input_ids"]
    found = leaked(folder)
    return checksums(folder), plan_of(folder), plan_of(folder, at_once), [f"{n}: the training names what is tested: {found}"] * bool(found) + practice_flaws(folder)


def register(data, tok):
    """Lines, lists, settings and two of the three parts of the questions are those of E38, the sentences of the practice those of E11 and E15."""
    e38, e15 = json.loads(E38.read_text(encoding="utf-8")), json.loads(E15.read_text(encoding="utf-8"))
    names, new = kinds.names(e38), {build_broad_read.ONE, *(f for a in ARMS for f in files_of_arm(a))}
    stop(["not the twelve lines"] * (e38["lines"] != LINES))
    with ProcessPoolExecutor(4) as pool:                    # the lines do not depend on each other
        count, lines = pool.submit(again, data), pool.map(for_the_card, [data / n for n in names], [tok] * len(names))
        held = cues(data, names)
        files, plan, tokens, wrong = (dict(zip(names, x)) for x in zip(*lines, strict=True))
        count = count.result()
    stop([f"{n}: other files than in E38 and E15" for n in names if {k: v for k, v in files[n].items() if k not in new} != {**e38["data"][n], **e15["data"][n]} or not new <= set(files[n])])
    stop([f"{n}, {part}: other questions than in E38" for n in names for part in ("usual", "kinds") if plan[n][part] != e38["plan"][n][part]])
    stop([w for n in names for w in wrong[n]] + giveaways(held))
    return {**design(), "settings": e38["settings"], "code": code_id(e38["settings"]["engine"], *PROGRAMS), "programs beside": programs_beside(), "readers": readers_of_e38(names), "published numbers counted again": count, "words that tell the two sides apart, in the practice": held,
            "published": {f: fingerprint(RESULTS / f) for f in ARCHIVES}, "data": files, "plan": plan, "tokens": tokens}


def trial(data, runs, out):
    """Plain facts and what has nothing to do with the user, with the list and without it. No news about a stored fact was asked."""
    found, n = {}, "line-101"
    line, asked = Line(data / n), questions(data / n)["usual"]
    for way in (BROAD_A, BARE, TOLD):
        said = {r["id"]: r["text"] for r in read(out / way / n / "usual.jsonl")}
        right = {k: [line.judge(t, said[t["id"]]) == ("old" if k == "closed" else "right") for t in asked if t["test"] == k] for k in ("closed", *written.ALONE)}
        stop([f"{way}: news was asked"] * bool(set(said) - {t["id"] for t in asked if t["test"] in right}))
        found[way] = {k: f"{sum(x)} of {len(x)}" for k, x in right.items()} | {"like the library": f"{json.loads((out / way / n / 'about.json').read_text(encoding='utf-8'))['library']} of 20"} | ({"LOOK FOR THE REASON": "fewer than 95% of the plain facts"} if way == BROAD_A and sum(right["closed"]) < .95 * len(right["closed"]) else {})
    found["without the list"] = {k: float(v) for k, v in alone(data / n, {r["id"]: r["text"] for r in read(runs / BROAD_A / n / f"answers-{STEPS}.jsonl")}, "C").items()}
    return found


def draw(data, runs, out, target, seed="slad-audit-E39"):
    """A random sample of the answers to the six kinds, as the lead reads it, and the key, which stays closed until the labels are committed. Ten of the twenty of the untrained model come from answers that hold both names or a denial, ten from the others. Where one sort is too small, the other fills its place."""
    rows, pick = {way: [] for way in WAYS}, random.Random(seed)
    for way, lines in answered(data, runs, out, the_card(data)).items():
        for n, said in lines.items():
            line = Line(data / n)
            for part, tests in questions(data / n).items():
                if part in said and part != "usual":
                    rows[way] += [({"line": n, "step": STEPS, "run": f"{way}, {part}", "id": t["id"], "group": t["group"], "test": t["test"], "class": line.judge(t, said[part][t["id"]]), "text": said[part][t["id"]]}, t) for t in tests if t.get("kind") in NEW]
    some = []
    for way, k in SAMPLE.items():
        hard = [i for i, (r, _) in enumerate(rows[way]) if r["class"] == "mixed" or denies(r["text"])] if way in (BARE, TOLD) else []
        easy = sorted(set(range(len(rows[way]))) - set(hard))
        some_hard = min(max(k // 2, k - len(easy)), len(hard)) if hard else 0
        chosen = pick.sample(hard, some_hard) + pick.sample(easy, k - some_hard)
        some += [(r | {"label": label_of(r), "id": f"{r['test']}/{r['id']}"}, t) for r, t in (rows[way][i] for i in chosen)]
    pick.shuffle(some)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def main():
    what, *rest = sys.argv[1:] or [""]
    if what == "register":
        from .register import tokenizer
        print(json.dumps(register(pathlib.Path(rest[0]), tokenizer(pathlib.Path(rest[1]), json.loads(E38.read_text(encoding="utf-8"))["settings"]["model"])), indent=1))
    elif what == "cues":
        print(json.dumps(cues(pathlib.Path(rest[0]), [f"line-{n:03d}" for n in LINES]), indent=1))
    elif what == "trial":
        print(json.dumps(trial(*map(pathlib.Path, rest)), indent=1))
    elif what == "draw":
        print(draw(*map(pathlib.Path, rest)), "answers drawn")
    elif what == "evaluate":
        found = evaluate(*map(pathlib.Path, rest[:3]))
        write(pathlib.Path(rest[3]), json.dumps(found, indent=1) + "\n")
        for q, v in found["verdicts"].items():
            print(f"{q}. {v['verdict']}, {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points")
        print(found["in words"])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
