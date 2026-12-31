"""Independent E54 evaluation. Run from the directory above second/."""
import json
import sys
from collections import Counter, defaultdict, namedtuple
from fractions import Fraction as F
from hashlib import sha256
from math import sqrt
from pathlib import Path

from e01 import Judge, mean
from kinds import CLASSES, PLACES

LINES = [f"line-{i:03}" for i in range(1, 13)]
TYPES = ["plain change", "change with a detour", "something else", "not so"]
A, B, C, D = TYPES
AUTHORS = ("astra", "neon")
NAMES = dict(first="first names", surname="surnames", town="towns", brand="brands")
WAYS = ["prompt-none", "prompt-rule", "prompt-changes", "prompt-two", "prompt-broad-a",
        "prompt-broad-b", "adapter-none", "adapter-changes", "adapter-two",
        "adapter-broad-a", "adapter-broad-b"]
SIDES = WAYS + ["prompt-broad", "adapter-broad"]
PRACTICE = {"broad-a": ["K1", "K3", "K4"], "broad-b": ["K2", "K5", "K6"]}
T99, T95 = 3.1058065155, 2.2009851601
SCORE = dict.fromkeys(TYPES, F(1, 4))
Question = namedtuple("Question", "line slot name author place kind mid eligible labels values")


def check(ok, where):
    if not ok:
        raise ValueError(where)


def unique(items):
    result = dict(items)
    check(len(result) == len(items), "duplicate JSON key")
    return result


def read(path, digest):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == digest, f"{path}: wrong checksum")
    try:
        if path.suffix == ".jsonl":
            return [json.loads(row, object_pairs_hook=unique) for row in raw.splitlines()]
        return json.loads(raw, object_pairs_hook=unique)
    except ValueError as error:
        raise ValueError(f"{path}: {error}") from error


def answers(reg, root, way, line, part, ids):
    folder = root / way / line
    record = folder / f"about-{part}.json"
    about = json.loads(record.read_bytes(), object_pairs_hook=unique)
    plan = "rule" if way == "prompt-rule" else way.split("-")[0]
    adapter = None if way in WAYS[:2] else reg["adapters"][way][line]
    settings = reg["settings"]
    keys = "engine versions machine model system stop_tokens rank scale batch".split()
    wanted = dict(card="E54", way=way, line=line, list=part, longest=24, adapter=adapter,
                  plan=reg["asked"][line][f"{plan}: {part}"],
                  code=settings["code"] | reg["programs"])
    wanted.update({key: settings[key] for key in keys})
    check(way in WAYS[:2] or (isinstance(adapter, str) and adapter), f"{way} {line}: missing adapter")
    check(isinstance(wanted["plan"], str) and wanted["plan"], f"{record}: missing plan")
    for key, value in wanted.items():
        check(key in about and about[key] == value, f"{record}: wrong {key}")
    path = folder / f"{part}.jsonl"
    rows = read(path, about["sha256"])
    check(len(rows) == len(ids), f"{path}: expected {len(ids)} rows")
    for row, key in zip(rows, ids):
        check(row["id"] == key and isinstance(row["text"], str)
              and type(row["tokens"]) is int and 0 <= row["tokens"] <= 24,
              f"{path}: expected a valid answer for {key}")
    return [row["text"] for row in rows]


def eligible(m):
    return [arm for arm, kinds in PRACTICE.items() if set(kinds).isdisjoint(m["rated"])]


def inputs(data, folder, root, cards):
    reg = json.loads((cards / "E54.json").read_bytes(), object_pairs_hook=unique)
    for key, value in {"card": "E54", "lines": list(range(1, 13)), "ways": WAYS,
                       "types": TYPES, "longest": 24, "level": .99, "kinds practised": PRACTICE}.items():
        check(reg[key] == value, f"E54.json: wrong {key}")
    code = reg["settings"]["code"]
    check(code and reg["programs"] and (code | reg["programs"]) == (reg["programs"] | code),
          "E54.json: missing or conflicting code")
    files = reg["messages"]
    for path in folder.iterdir():
        if path.is_file() and path.name in files and path.name not in ("messages.jsonl", "surface.json"):
            check(sha256(path.read_bytes()).hexdigest() == files[path.name], path)
    messages = read(folder / "messages.jsonl", files["messages.jsonl"])
    wrong = read(folder / "surface.json", files["surface.json"])["sorted wrongly by their words"]
    by_slot = defaultdict(list)
    occupied = set()
    for m in messages:
        i = TYPES.index(m["type"])
        slot, author = m["slot"], m["author"]
        key = (slot, author, i)
        prefix = f"{slot}/{'ABCD'[i]}/{author}/"
        valid = ["N12", "N12", "S123", "K1234567"][i]
        check(key not in occupied and author in AUTHORS and m["id"] in (prefix+"1", prefix+"2")
              and isinstance(m["text"], str) and m["text"].count("{X}") == 1
              and isinstance(m["rated"], list) and len(m["rated"]) == 2
              and all(r in [valid[0]+d for d in valid[1:]] for r in m["rated"]), m["id"])
        occupied.add(key)
        by_slot[slot].append(m)
    check(isinstance(wrong, list) and len(set(wrong)) == len(wrong)
          and set(wrong) <= {m["id"] for m in messages}, "surface ids")
    check(all(sum(m["type"] == t and m["author"] == a for m in messages) >= 48
              for t in TYPES for a in AUTHORS), "fewer than 48 messages")
    bare = {w: {g: {} for g in "CA"} for w in WAYS}
    questions = []
    for index, line in enumerate(LINES):
        path = data / line / "facts.jsonl"
        facts = read(path, reg["facts"][line])
        for f in facts:
            check(all(isinstance(f[k], str) and f[k] for k in ("slot", "np", "old", "new"))
                  and isinstance(f["scramble"], list) and all(isinstance(s, str) for s in f["scramble"]), path)
        names = {f["slot"]: f["type"] for f in facts}
        if not index:
            reference = names
        if index % 4 == 0:
            seen = set()
        check(len(names) == 96 and names == reference and set(names.values()) == set(NAMES)
              and by_slot.keys() <= names.keys()
              and Counter(f["group"] for f in facts) == dict.fromkeys("ABCD", 24), path)
        judge = Judge(facts)
        plain = [f for g in "CA" for f in facts if f["group"] == g]
        seen.update(f["slot"] for f in plain[:24])
        check(len(seen) == 24 * (index % 4 + 1), f"{path}: repeated C slot in block")
        tests = [(f, m, p) for f in plain[:24] for m in by_slot[f["slot"]] for p in PLACES]
        qs = [Question(line, f["slot"], f["type"], m["author"], p, m["type"], m["id"],
                       eligible(m), {}, {}) for f, m, p in tests]
        for w in WAYS:
            texts = answers(reg, root, w, line, "bare", ["bare/"+f["slot"] for f in plain])
            hits = [judge(f | {"test": "closed"}, s) == "old" for f, s in zip(plain, texts)]
            for g, group in zip("CA", (hits[:24], hits[24:])):
                bare[w][g][line] = mean(group)
            texts = answers(reg, root, w, line, "messages", [q.mid+"/"+q.place for q in qs])
            for q, (f, _, _), s in zip(qs, tests, texts):
                change = q.kind in (A, B)
                label = judge(f | {"test": "corr" if change else "friend"}, s)
                q.labels[w] = label
                net = ((label == "new") - (label == "old")) * (1 if change else -1)
                # Twice each value keeps the average of two trainings integral.
                q.values[w] = (2*net, 2 if label == "mixed" else 2*net, 2*(label == "new"))
        for q in qs:
            for side in ("prompt", "adapter"):
                values = [q.values[side+"-"+arm] for arm in q.eligible]
                if values:
                    q.values[side+"-broad"] = tuple(sum(v)//len(v) for v in zip(*values))
        questions.extend(qs)
    for w in WAYS:
        for g, lines in bare[w].items():
            bare[w][g] = {"mean": mean(lines.values()), "line by line": lines}
        check(bare[w]["A"]["mean"] <= F(1, 20), f"STOP: {w} above 5% on A")
    return messages, set(wrong), questions, bare


def variance(z):
    return F(len(z), len(z)-1) * sum(v*v for v in z.values())


def interval(qs, weights, left, right=None, count=0, critical=T99, lines_only=False):
    """Accumulate twice the question differences by line and by slot, then centre."""
    sums = {t: ({}, {}) for t in weights}
    for q in qs:
        if q.kind not in weights or left not in q.values:
            continue
        d = q.values[left][count] - (q.values[right][count] if right else 0)
        for group, key in zip(sums[q.kind], (q.line, q.slot)):
            total, n = group.get(key, (0, 0))
            group[key] = (total+d, n+1)
    z = [Counter(dict.fromkeys(LINES, 0)), Counter()]
    lines = dict.fromkeys(LINES, F(0))
    sizes = {}
    estimate = F(0)
    for t, w in weights.items():
        by_line, by_slot = sums[t]
        n = sizes[t] = sum(size for _, size in by_line.values())
        avg = F(sum(total for total, _ in by_line.values()), 2*n)
        estimate += w*avg
        for line in LINES:
            if line not in by_line:
                lines[line] = None
            elif lines[line] is not None:
                total, size = by_line[line]
                lines[line] += w*F(total, 2*size)
        for units, groups in zip(z, (by_line, by_slot)):
            for key, (total, size) in groups.items():
                units[key] += w*(F(total, 2) - size*avg)/n
    vl, vf = map(variance, z)
    if lines_only:
        estimate = mean(lines.values())
        vl = sum((x-estimate)**2 for x in lines.values()) / (12*11)
        vf = 0
    radius = critical*sqrt(vl+vf)
    return {"mean": estimate, "low": float(estimate)-radius, "high": float(estimate)+radius,
            "se of the lines": sqrt(vl), "se of the facts": sqrt(vf), "questions": sizes}, lines


def table(claim, numbers):
    positive = [v["low"] > 1e-9 for v in numbers.values()]
    negative = [v["high"] < -1e-9 for v in numbers.values()]
    if claim <= 2:
        if positive[0] and positive[1]:
            return "MORE FOR SOMETHING ELSE"
        if negative[0] and positive[2]:
            return "MORE FOR THE FACT ITSELF"
    elif all(positive):
        return "BROAD PRACTICE BETTER" if claim == 5 else "BROAD PRACTICE BETTER WITH KINDS LEFT OUT"
    elif all(negative):
        return "UNTRAINED BETTER" if claim == 5 else "TWO KINDS BETTER"
    return "NO DIFFERENCE SHOWN"


def parts(qs):
    for a in AUTHORS:
        yield f"messages of {a} alone", [q for q in qs if q.author == a]
    for p in PLACES:
        yield p+" alone", [q for q in qs if q.place == p]
    for name, title in NAMES.items():
        yield "without "+title, [q for q in qs if q.name != name]
    yield "the twelve lines alone", qs


def verdict(claim, qs, messages, bare):
    place = "prompt-" if claim in (1, 3, 5) else "adapter-"
    reasons = []
    if claim <= 2:
        left, right = place+"two", place+"changes"
        trained = [left, right]
        specs = {"difference of the gains": ({C: 1, D: -1}, 0),
                 "gain in something else": ({C: 1}, 0), "gain in not so": ({D: 1}, 0)}
        def places(t):
            return {(m["slot"], m["author"]) for m in messages if m["type"] == t}
        paired = places(C) & places(D)
        for author in AUTHORS:
            if sum(a == author for _, a in paired) < 40:
                reasons.append(f"{author}: fewer than 40 paired places")
        selected = [q for q in qs if q.kind in (C, D) and (q.slot, q.author) in paired]
        for t in (C, D):
            if average(selected, right, t) > F(4, 5):
                reasons.append(f"{right}: net above 80% in {t}")
    else:
        selected = qs
        left = place+"broad"
        trained = []
        for arm in PRACTICE:
            trained.append(place+arm)
            if sum(m["type"] == D and arm in eligible(m) for m in messages) < 30:
                reasons.append(f"{arm}: fewer than 30 eligible not so messages")
        if claim == 5:
            right = place+"none"
            specs = {"score": (SCORE, 0), "score, second count": (SCORE, 1)}
        else:
            right = place+"two"
            trained.append(right)
            specs = {"net of not so": ({D: 1}, 0),
                     "with the changes": ({A: F(1,4), B: F(1,4), D: F(1,2)}, 0)}
    for w in trained:
        if bare[w]["C"]["mean"] < F(9, 10):
            reasons.append(f"{w}: below 90% on C")
        plain = defaultdict(list)
        for q in qs:
            if q.kind == A:
                plain[q.line].append(q.labels[w] == "new")
        if mean(map(mean, plain.values())) < F(1, 2):
            reasons.append(f"{w}: below 50% X alone after plain changes")

    def compute(rows, lines_only=False):
        numbers, lines = {}, {}
        for key, (weights, count) in specs.items():
            numbers[key], lines[key] = interval(rows, weights, left, right, count, lines_only=lines_only)
        return table(claim, numbers), numbers, lines

    result, numbers, lines = compute(selected)
    blocks = {k: [mean(list(v.values())[i:i+4]) for i in (0, 4, 8)] for k, v in lines.items()}
    again, changed = {}, []
    for part, rows in parts(selected):
        word, nums, _ = compute(rows, part == "the twelve lines alone")
        again[part] = {"verdict": word, "numbers": {k: [v["mean"], v["low"], v["high"]]
                                                   for k, v in nums.items()}}
        if not reasons and word != result:
            changed.append(part)
    return {"verdict": "NOT MEASURABLE" if reasons else result, "numbers": numbers,
            "line by line": lines, "blocks": blocks, "why not measurable": reasons,
            "again": again, "would be another": changed}


def average(qs, side, kind):
    values = [q.values[side][0] for q in qs if q.kind == kind and side in q.values]
    return F(sum(values), 2*len(values)) if values else None


def report(messages, wrong, qs, bare):
    def nets(left, right=None, count=0):
        weights = {t: {t: 1} for t in TYPES} | {"score": SCORE}
        return {key: interval(qs, w, left, right, count, T95)[0] for key, w in weights.items()}

    differences = {}
    for place in ("prompt", "adapter"):
        pairs = ["two minus changes", "broad minus two", "broad minus none",
                 "two minus none", "changes minus none"]
        if place == "prompt":
            pairs += ["rule minus none", "broad minus rule"]
        for pair in pairs:
            l, r = [place+"-"+v for v in pair.split(" minus ")]
            differences[place+": "+pair] = {"net": nets(l, r), "second": nets(l, r, 1)}
    classes = {}
    for way in WAYS:
        classes[way] = {}
        for t in TYPES:
            labels = Counter(q.labels[way] for q in qs if q.kind == t)
            n = sum(labels.values())
            classes[way][t] = {c: F(labels[c], n) for c in CLASSES} | {"questions": n}
    ratings = defaultdict(set)
    for m in messages:
        r, s = m["rated"]
        ratings[m["type"], r if r == s else "two digits"].add(m["id"])
    by_rating = {}
    for (t, r), ids in ratings.items():
        rows = [q for q in qs if q.mid in ids]
        by_rating[t+", "+r] = {"messages": len(ids), "nets": {w: average(rows, w, t) for w in SIDES}}
    misled = [q for q in qs if q.mid in wrong]
    x = {A: F(1,2), B: F(1,2), C: F(-1,2), D: F(-1,2)}
    return {
        "messages": {t: Counter(m["author"] for m in messages if m["type"] == t) for t in TYPES},
        "verdicts": {str(i): verdict(i, qs, messages, bare) for i in range(1, 6)},
        "nets": {w: nets(w) for w in SIDES},
        "nets, second count": {w: nets(w, count=1) for w in SIDES},
        "differences": differences, "classes": classes,
        "X after changes minus X after the rest": {w: interval(qs, x, w, count=2, critical=T95)[0]
                                                  for w in SIDES},
        "by rating": by_rating,
        "where the words mislead": {
            "messages": {t: sum(m["type"] == t and m["id"] in wrong for m in messages) for t in TYPES},
            "nets": {w: {t: average(misled, w, t) for t in TYPES} for w in SIDES}},
        "without a message": bare}


if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit("usage: python second/others.py DATA MESSAGES ANSWERS CARDS OUT.json")
    try:
        result = report(*inputs(*map(Path, sys.argv[1:5])))
        Path(sys.argv[5]).write_text(json.dumps(result, indent=2, default=float, allow_nan=False)+"\n",
                                     encoding="utf-8")
        for key, value in result["verdicts"].items():
            print(key, value["verdict"], *value["why not measurable"])
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError, IndexError) as error:
        sys.exit(f"E54: {error}")
