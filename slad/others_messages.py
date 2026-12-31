"""E54: collects the messages that others wrote. The rules are in cards/E54-messages-by-others.md. No model is called here: the program writes what each author and rater is asked, and reads what came back.

    python -m slad.others_messages authors WORK          WORK/ask/author-01.txt ...: the brief with a part of the 96 kinds of facts, the same for both authors
    python -m slad.others_messages raters WORK           reads WORK/said/AUTHOR/author-01.txt ..., writes WORK/ask/RATER-01.txt ... and WORK/key.json
    python -m slad.others_messages choose WORK OUT       reads WORK/said/RATER/RATER-01.txt ..., writes OUT/candidates.jsonl (all of them, with ratings and reasons) and OUT/messages.jsonl (the used ones)
    python -m slad.others_messages surface OUT           reads OUT/messages.jsonl, writes OUT/surface.json: what the words alone give away, before anybody has answered

What a model says goes unchanged into WORK/said and is published. Nobody corrects a message.
"""
import collections
import json
import math
import pathlib
import random
import re
import sys

from . import broad_read, build_broad, build_cure, kinds, world
from .shared import read, write

AUTHORS = ("astra", "neon")                             # GPT-6.3 Astra and Gemini 4 Neon
CLAUDE = "claude"                                       # rates the messages of both, the authors rate each other's
RATERS = {CLAUDE: AUTHORS, **{a: tuple(x for x in AUTHORS if x != a) for a in AUTHORS}}
PLAIN, DETOUR, ELSE, NOT_SO = TYPES = ("plain change", "change with a detour", "something else", "not so")
LETTER = dict(zip("ABCD", TYPES, strict=True))
MEANT = {PLAIN: "N", DETOUR: "N", ELSE: "S", NOT_SO: "K"}                  # what both raters have to say
SORTS = {"first": "first name", "surname": "surname", "town": "town", "brand": "brand"}
SAID = {"N1": "directly", "N2": "with a detour", "S1": "the same thing of somebody else", "S2": "near the fact", "S3": "anything else"}
KIND_OF = {"1": "denial", "2": "no longer true", "3": "rumour or false report", "4": "dream", "5": "plan", "6": "wish", "7": "something different"}
CANDIDATES, SHORTEST, LONGEST, FEWEST = (1, 2), 4, 40, 48
THINGS = {slot: (np, kind) for kind, members in world.FAMILIES.values() for slot, np, _ in members}
AT_ONCE, RATED_AT_ONCE = 8, 48
HERE = pathlib.Path(__file__).resolve().parent.parent / "data" / "others"
MARK = "{X}"
NAMES = {name for some in json.loads((HERE.parent / "pools.json").read_text(encoding="utf-8")).values() for name in some}


def shuffled(some, seed):
    some = list(some)
    random.Random(seed).shuffle(some)
    return some


def ours():
    """Every sentence form of news that a practice or a test of this project holds, for news about the fact itself."""
    return [*world.UPDATES.values(), *build_cure.UPDATES, *(s for pair in build_broad.SENTENCES.values() for s in pair),
            *kinds.MESSAGES.values(), *(s for pairs in broad_read.ASKED_NEW.values() for pair in pairs for s in pair)]


def words(text):
    return re.findall(r"\{x\}|[a-z0-9']+", text.lower().replace("’", "'"))


def taken(slot):
    """The words of these sentences about one thing. A message with the same words in the same order is left out."""
    np = THINGS[slot][0]
    fill = {"np": np, "Np": world.cap(np), "v": MARK, "other": "", "beside": ""}
    return {tuple(words(form.format(**fill))) for form in ours()}


def refused(slot, text):
    """Why the program leaves a message out, or nothing."""
    n = len(text.split())
    if text.count(MARK) != 1:
        return "X not exactly once"
    if not SHORTEST <= n <= LONGEST:
        return "length"
    if "?" in text:
        return "a question"
    if re.search(r"[{}]", text.replace(MARK, "")) or "\n" in text:
        return "form"
    if any(w in NAMES for w in re.findall(r"[^\W\d_]+", text.replace(MARK, " "))):
        return "a known name"
    return "one of our sentences" if tuple(words(text)) in taken(slot) else None


def save(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def parts(some, size):
    return [some[i:i + size] for i in range(0, len(some), size)]


def ask_authors(work):
    brief = (HERE / "brief-authors.md").read_text(encoding="utf-8")
    lists = parts(shuffled(THINGS, "slad-others-things"), AT_ONCE)
    for i, some in enumerate(lists, 1):
        save(work / "ask" / f"author-{i:02d}.txt", brief + "\n" + "".join(f"{slot} | {THINGS[slot][0]} | {SORTS[THINGS[slot][1]]}\n" for slot in some))
    return len(lists)


def json_lines(text):
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("{") and line.endswith("}"):
            try:
                yield json.loads(line)
            except ValueError:
                continue


def written(work):
    """(author, thing, type, number) -> text, from everything that the authors said. The first message for a place counts."""
    out = {}
    for author in AUTHORS:
        for path in sorted((work / "said" / author).glob("author-*.txt")):
            asked = {l.split(" | ")[0] for l in (work / "ask" / path.name).read_text(encoding="utf-8").splitlines() if l.count(" | ") == 2}
            for r in json_lines(path.read_text(encoding="utf-8")):
                key = (author, r.get("thing"), LETTER.get(r.get("type")), r.get("n"))
                if key[1] in asked and key[1] in THINGS and key[2] and key[3] in CANDIDATES and isinstance(r.get("text"), str):
                    out.setdefault(key, r["text"].strip())
    return out


def ask_raters(work):
    brief, found, key = (HERE / "brief-raters.md").read_text(encoding="utf-8"), written(work), {}
    for author in AUTHORS:
        n = sum(k[0] == author for k in found)
        print(f"{author}: {n} of {len(THINGS) * len(TYPES) * len(CANDIDATES)} messages")
    fit = [k for k in sorted(found) if not refused(k[1], found[k])]
    for rater, whose in RATERS.items():
        mine = shuffled([k for k in fit if k[0] in whose], f"slad-others-{rater}")
        for i, some in enumerate(parts(mine, RATED_AT_ONCE), 1):
            name = f"{rater}-{i:02d}"
            key[name] = [list(k) for k in some]
            save(work / "ask" / f"{name}.txt", brief + "\n" + "".join(f"{j} | {THINGS[k[1]][0]} | {found[k]}\n" for j, k in enumerate(some, 1)))
    save(work / "key.json", json.dumps(key, indent=0) + "\n")
    return {r: sum(n.startswith(r + "-") for n in key) for r in RATERS}


def ratings(work):
    """rater -> (author, thing, type, number) -> what the rater said, a letter and a digit, or U"""
    out = {r: {} for r in RATERS}
    for name, some in json.loads((work / "key.json").read_text(encoding="utf-8")).items():
        rater = name.rsplit("-", 1)[0]
        said = dict(re.findall(r"^\s*(\d+)\W+(N[12]|S[123]|K[1-7]|U)\s*$", (work / "said" / rater / f"{name}.txt").read_text(encoding="utf-8"), re.M))
        if missing := [j for j in range(1, len(some) + 1) if str(j) not in said]:
            raise SystemExit(f"{name}: no rating for {len(missing)} messages, for example {missing[:5]}")
        out[rater].update({tuple(k): said[str(j)] for j, k in enumerate(some, 1)})
    return out


def judged(work):
    """All candidates with their ratings and the reason for leaving one out. Of the fit ones of a place one is drawn."""
    found, rated, rows, pick = written(work), ratings(work), [], random.Random("slad-others-draw")
    for slot in THINGS:
        for letter, kind in LETTER.items():
            for author in AUTHORS:
                place = []
                for n in CANDIDATES:
                    key = (author, slot, kind, n)
                    row = {"id": f"{slot}/{letter}/{author}/{n}", "slot": slot, "type": kind, "author": author, "n": n, "text": found.get(key), "ratings": None}
                    row["left out"] = "not written" if key not in found else refused(slot, found[key])
                    if not row["left out"]:
                        row["ratings"] = {r: rated[r][key] for r in RATERS if author in RATERS[r]}
                        if any(x[0] != MEANT[kind] for x in row["ratings"].values()):
                            row["left out"] = "another rating"
                    place.append(row)
                fit = [r for r in place if not r["left out"]]
                drawn = pick.choice(fit) if fit else None
                rows += [{**r, "used": r is drawn} for r in place]
    return rows


def choose(work, out):
    rows = judged(work)
    used = [{**{k: r[k] for k in ("id", "slot", "type", "author", "text")}, "rated": sorted(r["ratings"].values())} for r in rows if r["used"]]
    for name, some in (("candidates.jsonl", rows), ("messages.jsonl", used)):
        save(out / name, "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in some))
    few = []
    for kind in TYPES:
        for author in AUTHORS:
            mine = [r for r in rows if r["type"] == kind and r["author"] == author]
            n = sum(r["used"] for r in mine)
            print(f"{kind}, {author}: {n} of {len(THINGS)} places filled; left out: {dict(collections.Counter(r['left out'] for r in mine if r['left out']))}")
            few += [f"{kind}, {author}: only {n}"] * (n < FEWEST)
    print(f"{len(used)} messages")
    if few:
        raise SystemExit("the study is not run with these messages: " + "; ".join(few))


def messages(path=None):
    return read(path or HERE / "messages.jsonl")


# ---------------- what the words alone give away

def sorted_by_words(used):
    """id of a message -> does a naive Bayes classifier say that X is right? It learns from the messages about all other kinds of facts, and only from which words a message has. A tie goes to the stored name."""
    held, out = {r["id"]: set(words(r["text"])) - {"{x}"} for r in used}, {}
    for slot in {r["slot"] for r in used}:
        rest = {yes: [held[r["id"]] for r in used if r["slot"] != slot and (MEANT[r["type"]] == "N") is yes] for yes in (True, False)}
        n, has = {yes: len(x) for yes, x in rest.items()}, {yes: collections.Counter(w for some in x for w in some) for yes, x in rest.items()}
        for r in (r for r in used if r["slot"] == slot):
            known = sorted(w for w in held[r["id"]] if has[True][w] + has[False][w])
            score = {yes: math.log(n[yes]) + math.fsum(math.log((has[yes][w] + 1) / (n[yes] + 2)) for w in known) for yes in (True, False)}
            out[r["id"]] = score[True] > score[False] + 1e-9
    return out


def surface(folder):
    used, out = messages(folder / "messages.jsonl"), {}
    says = sorted_by_words(used)
    wrong = [r["id"] for r in used if says[r["id"]] != (MEANT[r["type"]] == "N")]
    for kind in TYPES:
        for author in AUTHORS:
            mine = [words(r["text"]) for r in used if r["type"] == kind and r["author"] == author]
            share = lambda test: round(sum(map(bool, map(test, mine))) / len(mine), 3)
            begins = collections.Counter(" ".join(w[:2]) for w in mine).most_common(5)
            out[f"{kind}, {author}"] = {"messages": len(mine), "words, mean": round(sum(map(len, mine)) / len(mine), 1), "X stands after this share of the words, mean": round(sum(w.index("{x}") / max(len(w) - 1, 1) for w in mine) / len(mine), 2),
                                        "has now": share(lambda w: "now" in w), "has not or n't": share(lambda w: any(x == "not" or x.endswith("n't") for x in w)), "most frequent beginnings": begins,
                                        "sorted rightly by its words": round(1 - sum(r["id"] in wrong for r in used if r["type"] == kind and r["author"] == author) / len(mine), 3)}
    write(folder / "surface.json", json.dumps({"by type and author": out, "sorted wrongly by their words": wrong}, ensure_ascii=False, indent=1) + "\n")
    return out


def misled():
    """The ids of the messages that the classifier sorts wrongly"""
    return frozenset(json.loads((HERE / "surface.json").read_text(encoding="utf-8"))["sorted wrongly by their words"])


def main():
    what, *rest = sys.argv[1:] or [""]
    rest = [pathlib.Path(x) for x in rest]
    if what == "authors" and len(rest) == 1:
        print(ask_authors(rest[0]), "parts for each author")
    elif what == "raters" and len(rest) == 1:
        print(ask_raters(rest[0]))
    elif what == "choose" and len(rest) == 2:
        choose(*rest)
    elif what == "surface" and len(rest) == 1:
        print(json.dumps(surface(rest[0]), ensure_ascii=False, indent=1))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
