"""Counts for the remarks of E48 and E49, made after both results were known. No verdict rests on them.

    python -m slad.counted_afterwards capitals DATA ANSWERS [DATA ANSWERS]     a stored fact is asked for with an order: how many of the answers that follow the order hold the name? DATA of E42 or E48, ANSWERS with the folders eight and natural
    python -m slad.counted_afterwards favourites DATA E49 E42                  does loose have favourite names, or names of its own for a question? What does its loss compare with, and how evenly do its names lie over the prompts? DATA of E49, E49 and E42 are the unpacked results/E49/raw.tar.xz and results/E42/raw.tar.xz
"""
import collections
import json
import math
import pathlib
import statistics
import sys

from . import loose, natural, orders, shared, variety as s

rows = lambda path: {r["id"]: r["text"] for r in shared.read(path)}


def spread(x):
    """Mean and 95% interval over twelve lines, in percent."""
    half = 2.20098516008 * statistics.stdev(x) / len(x) ** .5
    return f"{100 * statistics.fmean(x):.1f} ({100 * (statistics.fmean(x) - half):.1f} to {100 * (statistics.fmean(x) + half):.1f})"


def capitals(data, answers):
    for way in ("eight", "natural"):
        for o in s.ORDERS:
            shares, hold = {"follows the order": [], "names the fact": []}, [0, 0, 0, 0]
            for folder in sorted((answers / way).glob("line-*")):
                judge, said = natural.judge_of(data, folder.name), rows(folder / "facts.jsonl")
                found = [(orders.follows(o, said[t["id"]]), orders.word_of(t, judge, said[t["id"]]) == "old") for t in s.questions(data / folder.name, "facts", way) if s.order_of(t) == o]
                for k, key in enumerate(shares):
                    shares[key].append(sum(x[k] for x in found) / len(found))
                hold = [hold[0] + sum(a and b for a, b in found), hold[1] + sum(a for a, _ in found), hold[2] + sum(b and not a for a, b in found), hold[3] + sum(not a for a, _ in found)]
            print(f"{answers}: {way}, {o}:", *(f"{k} {spread(x)}%," for k, x in shares.items()), f"of the {hold[1]} answers that follow it {hold[0]} hold the name, of the {hold[3]} others {hold[2]}")


def favourites(data, e49, e42):
    for way, folder in (("loose", e49 / "answers"), ("eight", e42 / "answers" / "eight")):
        most, many = [], []
        for n in s.names({"lines": s.LINES}):
            kind, some, said, by = {f["slot"]: f["type"] for f in shared.read(data / n / "facts.jsonl")}, loose.kinds_of(data / n), rows(folder / n / "facts.jsonl"), collections.defaultdict(collections.Counter)
            for t in loose.questions(data / n, "facts"):
                if t["system"] == s.HOME:
                    by[kind[t["slot"]]][loose.one_name(said[t["id"]], some[t["slot"]])] += 1
            most.append(sum(max(c.values()) for c in by.values()) / sum(sum(c.values()) for c in by.values()))
            many.append(statistics.fmean(len(c) for c in by.values()))
        print(f"{way}: under the old prompt {spread(most)}% of the facts of C get the most frequent name of their kind, {statistics.fmean(many):.2f} different names for the six facts of a kind")
    gap, same, other = [], [0, 0], [0, 0]
    for n in s.names({"lines": s.LINES}):
        kind, some, said = {f["slot"]: f["type"] for f in shared.read(data / n / "facts.jsonl")}, loose.kinds_of(data / n), rows(e49 / "answers" / n / "facts.jsonl")
        one, two = ({t["slot"]: loose.one_name(said[t["id"]], some[t["slot"]]) for t in loose.questions(data / n, "facts") if t["system"] == c} for c in (s.HOME, "default"))
        x, y = [one[k] == two[k] for k in one], [one[k] == two[q] for k in one for q in two if k != q and kind[k] == kind[q]]
        gap.append(statistics.fmean(x) - statistics.fmean(y))
        same, other = [same[0] + sum(x), same[1] + len(x)], [other[0] + sum(y), other[1] + len(y)]
    print(f"loose: the same name under the old prompt and under default, same question {same[0]} of {same[1]}, two questions of one kind {other[0]} of {other[1]}, difference inside a line {spread(gap)} points")
    card, last, best = json.loads((s.CARDS / "E49.json").read_text(encoding="utf-8")), [], []
    known, uneven, none = [], [0, 0], [0, 0]
    for n in s.names({"lines": s.LINES}):
        kind, by, lie = {f["slot"]: f["type"] for f in shared.read(data / n / "facts.jsonl")}, collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
        for r in shared.read(data / n / f"train-{loose.ARM}.jsonl"):
            by[kind[r["slot"]]][r["answer"]] += 1
            lie[r["answer"]][r["prompt"]] += 1
        known.append(sum(-v * math.log(v / sum(c.values())) for c in by.values() for v in c.values()) / card["trained tokens"][n])
        uneven = [uneven[0] + sum(len(set(c.values())) > 1 or len(c) < 8 for c in lie.values()), uneven[1] + len(lie)]
        none = [none[0] + sum(8 - len(c) for c in lie.values()), none[1] + 8 * len(lie)]
        end = json.loads((e49 / "runs" / loose.ARM / n / "stat.json").read_text(encoding="utf-8"))["loss"][-1]
        last.append(statistics.fmean(end[k] for k in "BCD"))
        best.append(math.log(18) * 5184 / card["trained tokens"][n])
    print(f"loose: loss of a trained token in the last 27 steps {statistics.fmean(last):.2f} ({min(last):.2f} to {max(last):.2f}), with an even guess among 18 names {statistics.fmean(best):.2f}, with a guess by how often each name was trained {statistics.fmean(known):.2f}")
    print(f"loose: {uneven[0]} of {uneven[1]} names were not trained equally often under all eight prompts, {none[0]} of {none[1]} pairs of a name and a prompt never came")


if __name__ == "__main__":
    what, *paths = sys.argv[1:] or [""]
    paths = [pathlib.Path(p) for p in paths]
    if what == "capitals" and len(paths) in (2, 4):
        for k in range(0, len(paths), 2):
            capitals(*paths[k:k + 2])
    elif what == "favourites" and len(paths) == 3:
        favourites(*paths)
    else:
        raise SystemExit(__doc__)
