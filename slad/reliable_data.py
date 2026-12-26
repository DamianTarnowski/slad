"""E33 inputs and deterministic selection from the public E27 evidence."""
import json
import random

from . import description_data as source, shared, sizes, world
from .kinds import stop
from .quotation_data import require
from second.compare_descriptions import compare


ROOT = sizes.ROOT
DIR = ROOT/"results/E27"
FILE = ROOT/"cards/E33.json"
CARD = ROOT/"cards/E33-the-same-fact.md"
ARCHIVES = ("results/E26/raw.tar.xz","results/E27/raw.tar.xz","cards/E27.json",
            "results/E27/descriptions.json","results/E27/second.json","results/E27/machine.json",
            "results/E27/audit/audit.txt.key.json")
SOURCES = ("slad/reliable.py","slad/reliable_data.py","slad/count_reliable.py","slad/page_reliable.py",
           "slad/quotation_data.py","slad/count_quotation.py","slad/page_descriptions.py",
           "second/reliable.py","second/descriptions.py","second/compare_descriptions.py")
SIZES = ("3B","1.5B")
ARMS = tuple(source.GROUP)
MAIN = ("when","match")
TASKS = source.KINDS
LISTS = source.LISTS[:6]
TYPES = world.TYPES
LINES = source.LINES
SEED = "slad-audit-E33"
POINT = 2.98087243005
LEVEL = .9875


def targets(data, arm, line):
    group = source.GROUP[arm]
    rows = [r for r in shared.read(data/line/"facts.jsonl") if r["group"] == group]
    require(len(rows) == len({r["slot"] for r in rows}) == 24, "wrong target count")
    require(all(sum(r["type"] == kind for r in rows) == 6 for kind in TYPES), "wrong type count")
    return rows


def exclusions(data):
    result = {}
    for arm, lines in LINES.items():
        by_line = result[arm] = {}
        for n in lines:
            rows = targets(data,arm,n)
            by_line[n] = [r["slot"] for r in rows if not source.eligible(r,"letter")]
            require(len(by_line[n]) < 24, "all initials tied")
    require(result["when"] == result["match"] and sum(map(len,result["match"].values())) == 16,
            "wrong shared exclusion")
    return result


def selection(data, seed=SEED):
    """Use only the original sample identities and the facts. No response determines membership."""
    rng = random.Random(seed)
    prior = json.loads((DIR/"audit/audit.txt.key.json").read_bytes())
    require(len(prior) == 72, "original sample incomplete")
    skip = {(r["size"],r["arm"],r["line"],r["id"].split("/")[-1]) for r in prior.values()}
    chosen = []
    for size in SIZES:
        for a in MAIN:
            pool = {(n,r["slot"]):r["type"] for n in LINES[a] for r in targets(data,a,n)
                    if source.eligible(r,"letter") and (size,a,n,r["slot"]) not in skip}
            for kind in TYPES:
                items = sorted(k for k,t in pool.items() if t == kind)
                require(items, "empty sample pool")
                n, slot = rng.choice(items)
                chosen.append((size,a,n,slot))
    require(len(set(chosen)) == 16 and not skip.intersection(chosen), "overlap with earlier reading")
    return chosen, rng


def register(data):
    require(LISTS == ("new-own","new-other","new-family","words-own","words-other","words-family")
            and TASKS == ("letter","capitals","gap") and TYPES == ("first","surname","town","brand")
            and SIZES == ("3B","1.5B") and MAIN == ("when","match"), "order differs from the E33 card")
    source.the_card(data)
    return {"card":"E33", "level":LEVEL, "critical value":POINT, "seed":SEED,
            "files":{k:shared.fingerprint(ROOT/k) for k in (*ARCHIVES,*SOURCES)},
            "lines":LINES, "lists":list(LISTS), "tasks":list(TASKS), "types":list(TYPES),
            "excluded":exclusions(data)}


def checked(data, raw):
    require(json.loads(FILE.read_bytes()) == register(data), "changed sources or exclusions")
    published = json.loads((DIR/"descriptions.json").read_bytes())
    other = json.loads((DIR/"second.json").read_bytes())
    n, errors = compare(published,other)
    stop(errors)
    require(n == 13562, "incomplete E27 comparison")
    machine, answers = source.checked(data,raw,SIZES)
    require(machine == json.loads((DIR/"machine.json").read_bytes()), "different E26 replay")
    return answers


def check_replay(result, reference):
    count = 0
    for s in SIZES:
        for a in ARMS:
            replay = result["results"][s][a]["replay"]
            require(set(replay) == {"W","F","Ww","Fw"}, "missing source check")
            for key, values in replay.items():
                expected = reference[s]["arms"][a]["pairs"][key]["right"]["lines"]
                require(len(values) == len(expected) == len(LINES[a]), "incomplete E27 line check")
                require(all(abs(x-y) <= 1e-10 for x,y in zip(values,expected,strict=True)),
                        f"different E27 rate for {s} {a} {key}")
                count += len(values)
    require(count == 624, "incomplete E27 references")
    return count
