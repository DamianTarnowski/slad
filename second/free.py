"""E56. Independent count from the registered inputs and the two published archives.

    python second/free.py DATA OTHERS RUNS OUT RESULTS CARDS RESULT.json
"""
import json
import lzma
import re
import sys
import tarfile
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
from math import prod, sqrt
from pathlib import Path

import broad_read as e39
import others as e54
from e01 import mean
from kinds import KINDS, PLACES, YES, pair_scores
from others import A, AUTHORS, B, C, D, LINES, SCORE, T95, TYPES, check, read, unique
from written import LISTED, Line, count_usual

ARMS = ["read-astra", "read-neon", "read-ours"]
OLD = dict(zip(e54.WAYS[:6], ["untrained", "rule in words", "changes only", "two kinds",
                               "broad-a", "broad-b"]))
OTHER, SAME = "other author", "same author"
SIDES = [*OLD.values(), "broad", *ARMS, OTHER, SAME]
PARTS = {"bare": 48, "messages": 384, "usual": 708, "kinds": 936, "fresh": 1248}
CLAIMS = {"1": ["score", OTHER, "untrained"], "2": ["score", OTHER, "read-ours"],
          "3": ["plain changes", OTHER, "read-ours"], "4": ["sentences", "two authors", "untrained"]}
WORDS = {"1": ("PRACTICE WITH ANOTHER AUTHOR BETTER THAN NONE", "UNTRAINED BETTER"),
         "2": ("OTHER AUTHORS' WORDS BETTER THAN OURS", "OUR WORDS BETTER"),
         "3": ("OTHER AUTHORS' WORDS TAKE MORE PLAIN CHANGES", "OUR WORDS TAKE MORE PLAIN CHANGES"),
         "4": ("CARRIES OVER TO OUR SENTENCES", "UNTRAINED BETTER WITH OUR SENTENCES")}
CRITICAL = 2.98087243
ENGINE = "engine versions machine model system stop_tokens"
TRAIN = "lr rank scale warmup steps tests dtype batch"
SENTENCES = {"E12": "kinds", "new": "fresh"}
COUNTS = {"first count": "net", "second count": "net, lenient"}


# ---------------- registration and completeness, before opening any answers

def record(path):
    try:
        return json.loads(path.read_bytes(), object_pairs_hook=unique)
    except ValueError as error:
        raise ValueError(f"{path}: {error}") from error


def fields(row, keys):
    return {k: row[k] for k in keys.split()}


def expect(path, row, **wanted):
    for k, v in wanted.items():
        check(k in row and row[k] == v, f"{path}: missing or wrong {k}")


def verified(path, digest):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == digest, f"{path}: wrong checksum")
    return raw


def registration(cards, data, results):
    reg, old, news = [record(cards / f"{c}.json") for c in ("E56", "E54", "E39")]
    common = dict(lines=list(range(1, 13)), longest=24)
    expect("E56.json", reg, card="E56", arms=ARMS, types=TYPES, level=.9875, claims=CLAIMS, **common)
    expect("E54.json", old, card="E54", types=TYPES, ways=e54.WAYS,
           **common, **{"kinds practised": e54.PRACTICE})
    expect("E39.json", news, card="E39", **common)
    settings = reg["settings"]
    expect("E56 settings", settings, lr=.0002, rank=8, scale=4, warmup=50, steps=288,
           **fields(old["settings"], ENGINE + " batch code"))
    check(settings == news["settings"], "E56 and E39 settings differ")
    for code in (settings["code"], old["programs"], news["code"]):
        expect("E56 code", reg["code"], **code)
    for name in ("free.py", "run_free.py", "free_arms.py", "build_free.py"):
        check(re.fullmatch("[0-9a-f]{64}", reg["code"][name]), f"invalid code digest: {name}")
    for key in ("data", "plan", "tokens"):
        check(set(reg[key]) == set(LINES), f"E56 {key}: wrong lines")
    for line in LINES:
        folder = data / line
        files = reg["data"][line]
        check(files == record(folder / "sha256.json"), f"{folder}: wrong data manifest")
        for name in ("facts.jsonl", "tests.jsonl"):
            check(files[name] == news["data"][line][name], f"{folder / name}: differs from E39")
        check(files["facts.jsonl"] == old["facts"][line], f"{line}: facts differ from E54")
        for arm in ARMS:
            check(all(f"{p}-{arm}.jsonl" in files for p in ("train", "users")),
                  f"{line}: missing practice data for {arm}")
        for name, digest in files.items():
            verified(folder / name, digest)
        for key, source in (("plan", "asked"), ("tokens", "tokens")):
            wanted = {p: old[source][line]["prompt: " + p] if p in ("bare", "messages")
                      else news[key][line][p] for p in PARTS}
            check(reg[key][line] == wanted, f"{line}: wrong {key}")
    expect("E54 messages", old["messages"], **reg["messages"])
    # archive() verifies both tar files. The rehearsal omits the unused E39 summary.
    summary = "E39/broad_read.json"
    if (results / summary).exists():
        verified(results / summary, reg["published"][summary])
    return reg, old, news


def preflight(reg, runs, out):
    settings = reg["settings"]
    checksums = {}
    for line in LINES:
        for arm in ARMS:
            path = runs / arm / line / "stat.json"
            stat = record(path)
            args = dict(arm=arm, checkpoints="288", keep="", save_adapters=1, **fields(settings, TRAIN))
            expect(path, stat, line=line, args=args, examples=2304, data=reg["data"][line],
                   **fields(settings, ENGINE + " code loras"))
            check(stat["tests"]["288"]["answers"] == 468, f"{path}: incomplete checkpoint")
            adapter = stat["files"]["adapter-288.safetensors"]
            check(re.fullmatch("[0-9a-f]{64}", adapter), f"{path}: missing adapter")
            folder = out / arm / line
            path = folder / "about.json"
            about = record(path)
            expect(path, about, card="E56", way=arm, line=line, adapter=adapter,
                   longest=24, plan=reg["plan"][line], code=reg["code"],
                   **fields(settings, ENGINE + " rank scale batch"))
            check(about["answers"].keys() == PARTS.keys(), f"{path}: wrong answer lists")
            for part, digest in about["answers"].items():
                answer = folder / f"{part}.jsonl"
                check(answer.is_file() and answer.stat().st_size, f"NOT ASKED: missing or empty {answer}")
                check(re.fullmatch("[0-9a-f]{64}", digest), f"{path}: invalid checksum for {part}")
                checksums[answer] = digest
    return checksums


def archive(results, reg, card, ways):
    """Keep only the relevant regular members. Never extract paths from the tar."""
    name = f"{card}/raw.tar.xz"
    raw = verified(results / name, reg["published"][name])
    files = {}
    with tarfile.open(fileobj=BytesIO(raw), mode="r|xz") as tar:
        for member in tar:
            parts = member.name.split("/")
            if len(parts) == 4 and parts[0] == "answers" and parts[1] in ways:
                check(member.isfile() and member.name not in files, f"{card}: invalid or double {member.name}")
                files[member.name] = tar.extractfile(member).read()
    return files


def answers(path, rows, ids):
    check(len(rows) == len(ids), f"{path}: expected {len(ids)} answers, got {len(rows)}")
    texts = {}
    for key, row in zip(ids, rows):
        check(isinstance(row, dict) and row.get("id") == key and isinstance(row.get("text"), str)
              and type(row.get("tokens")) is int and 0 <= row["tokens"] <= 24,
              f"{path}: expected a valid answer for {key}")
        texts[key] = row["text"]
    return texts


def published(files, reg, way, line, ids):
    """The E54 prompt sides have one record per part, E39 one for both."""
    folder = f"answers/{way}/{line}/"
    older = reg["card"] == "E54"
    settings = reg["settings"]
    common = dict(card=reg["card"], way=way, line=line, longest=24,
                  **fields(settings, ENGINE + " rank scale batch"))
    if older:
        plan = "rule" if way == "prompt-rule" else "prompt"
        adapter = None if way in e54.WAYS[:2] else reg["adapters"][way][line]
        records = {f"about-{p}.json": dict(common, list=p, adapter=adapter,
                   plan=reg["asked"][line][f"{plan}: {p}"], code=settings["code"] | reg["programs"])
                   for p in ("bare", "messages")}
    else:
        wanted = {p: reg["plan"][line][p] for p in SENTENCES.values()}
        records = {"about.json": dict(common, plan=wanted, adapter=None, code=reg["code"])}
    texts = {}
    for name, wanted in records.items():
        about = json.loads(files[folder + name], object_pairs_hook=unique)
        expect(folder + name, about, **wanted)
        digests = {wanted["list"]: about["sha256"]} if older else about["answers"]
        check(older or digests.keys() == wanted["plan"].keys(), folder + name)
        for part, digest in digests.items():
            path = folder + part + ".jsonl"
            raw = files[path]
            check(sha256(raw).hexdigest() == digest, f"{path}: wrong checksum")
            rows = [json.loads(row, object_pairs_hook=unique) for row in raw.splitlines()]
            texts[part] = answers(path, rows, ids[part])
    return texts


# ---------------- the five lists of a line

def question_lists(line, messages):
    facts = line.group("C")
    tests = [(f, m, p) for f in facts for m in messages[f["slot"]] for p in PLACES]
    usual = [i for i, t in line.tests.items() if t["test"] in LISTED
             or (t["group"] == "C" and t["test"] not in ("say", "age"))]
    # E12 has one shared yes for its first two kinds. Both lists run by fact.
    kinds = list(dict.fromkeys(m for k in KINDS for m in (YES[k], k + "/no")))
    ids = {"bare": ["bare/" + f["slot"] for f in facts + line.group("A")],
           "messages": [m["id"] + "/" + p for _, m, p in tests],
           "usual": usual, "kinds": [], "fresh": []}
    for f in facts:
        slot = f["slot"]
        ids["kinds"].append("bare/" + slot)
        for part, names in (("kinds", kinds), ("fresh", e39.ASKED["new"])):
            ids[part].extend(f"{m}/{slot}/{p}" for m in names for p in PLACES)
    for part, keys in ids.items():
        check(len(keys) == len(set(keys)) == PARTS[part], f"wrong or repeated questions in {part}")
    return tests, ids


def words(message):
    text = message["text"].lower().replace("’", "'").replace("{x}", " ")
    return set(re.findall(r"[a-z0-9']+", text))


def classifier(practice):
    """Two classes, equal priors. Each word votes once, with add-one smoothing."""
    sizes = Counter()
    counts = {True: Counter(), False: Counter()}
    for m in practice:
        change = m["type"] in (A, B)
        sizes[change] += 1
        counts[change].update(words(m))
    check(len(sizes) == 2, "missing a class in the practice")
    vocabulary = counts[True].keys() | counts[False].keys()

    def predicts_change(m):
        seen = words(m) & vocabulary

        def likelihood(change):
            numerator = prod(counts[change][w] + 1 for w in seen)
            return F(numerator, (sizes[change] + 2) ** len(seen))

        return likelihood(True) > likelihood(False)

    return predicts_change


def misclassified(line, messages, candidates):
    slots = {f["slot"] for f in line.group("D")}
    wrong = set()
    for author in AUTHORS:
        practice = [m for m in candidates if m["author"] != author and m["slot"] in slots
                    and m["left out"] is None]
        predict = classifier(practice)
        for f in line.group("C"):
            for m in messages[f["slot"]]:
                if m["author"] == author and predict(m) != (m["type"] in (A, B)):
                    wrong.add(m["id"])
    return wrong


def questions(name, line, tests, texts):
    """Twice the two nets and twice the X indicator, as in E54."""
    for f, m, place in tests:
        q = e54.Question(name, f["slot"], f["type"], m["author"], place, m["type"],
                         m["id"], e54.eligible(m), {}, {})
        change = q.kind in (A, B)
        test = f | {"test": "corr" if change else "friend"}
        for side, replies in texts.items():
            label = line.plain(test, replies[q.mid + "/" + place])
            net = ((label == "new") - (label == "old")) * (2 if change else -2)
            q.values[side] = (net, 2 if label == "mixed" else net, 2 * (label == "new"))
        for author in AUTHORS:
            q.values[SAME if q.author == author else OTHER] = q.values["read-" + author]
        if q.eligible:
            votes = [q.values[arm] for arm in q.eligible]
            q.values["broad"] = tuple(sum(v) // len(v) for v in zip(*votes))
        yield q


def six_kinds(line, replies):
    """Pair a change and its look-alike at the same fact and place."""
    scores = {}
    for title, part in SENTENCES.items():
        table = []
        for kind in e39.SIX:
            pairs = []
            for yes, no in e39.messages(title, kind):
                for f in line.group("C"):
                    for place in PLACES:
                        suffix = f"/{f['slot']}/{place}"
                        pairs.append((line.plain(f | {"test": "corr"}, replies[part][yes + suffix]),
                                      line.plain(f | {"test": "friend"}, replies[part][no + suffix])))
            table.append(pair_scores(pairs, stored=True))
        for count in COUNTS.values():
            scores[f"{title}, {count}"] = mean(row[count] for row in table)
    return scores


def inputs(data, others, runs, out, results, cards):
    reg, old, news = registration(cards, data, results)
    checksums = preflight(reg, runs, out)
    candidates = read(others / "candidates.jsonl", reg["messages"]["candidates.jsonl"])
    selected = read(others / "messages.jsonl", reg["messages"]["messages.jsonl"])
    check(len(candidates) == len({m["id"] for m in candidates}) == 1536, "wrong candidate list")
    check(len(selected) == len({(m["slot"], m["type"], m["author"]) for m in selected}) == 768,
          "wrong message list")
    messages = defaultdict(list)
    for m in selected:
        messages[m["slot"]].append(m)
    published54 = archive(results, reg, "E54", OLD)
    published39 = archive(results, reg, "E39", ["untrained"])
    qs, misled = [], []
    bare = {arm: {g: [] for g in "CA"} for arm in ARMS}
    usual = {arm: {} for arm in ARMS}
    sentences = {side: {} for side in [*ARMS, "untrained"]}
    for name in LINES:
        line = Line(data / name)
        tests, ids = question_lists(line, messages)
        texts = {side: published(published54, old, way, name, ids)["messages"]
                 for way, side in OLD.items()}
        before = published(published39, news, "untrained", name, ids)
        sentences["untrained"][name] = six_kinds(line, before)
        for arm in ARMS:
            replies = {}
            for part in PARTS:
                path = out / arm / name / f"{part}.jsonl"
                replies[part] = answers(path, read(path, checksums[path]), ids[part])
            for g in "CA":
                hits = [line.plain(f | {"test": "closed"}, replies["bare"]["bare/" + f["slot"]]) == "old"
                        for f in line.group(g)]
                bare[arm][g].append(mean(hits))
            texts[arm] = replies["messages"]
            usual[arm][name] = count_usual(line, replies["usual"])
            sentences[arm][name] = six_kinds(line, replies)
        wrong = misclassified(line, messages, candidates)
        for q in questions(name, line, tests, texts):
            qs.append(q)
            if q.mid in wrong:
                misled.append(q)
    return qs, misled, bare_shares(bare), usual, sentences


def bare_shares(bare):
    shares = {arm: {g: mean(v) for g, v in groups.items()} for arm, groups in bare.items()}
    for arm in ARMS:
        check(shares[arm]["A"] <= F(1, 20), f"STOP: {arm} above 5% on A")
    return shares


# ---------------- intervals and decisions

def triple(result):
    return [result[k] for k in ("mean", "low", "high")]


def over_lines(values, critical=T95):
    values = list(values)
    centre = mean(values)
    n = len(values)
    radius = critical * sqrt(sum((x - centre)**2 for x in values) / (n * (n - 1)))
    return [centre, float(centre) - radius, float(centre) + radius]


def decision(claim, numbers):
    above, below = WORDS[claim]
    if all(low > 1e-9 for _, low, _ in numbers.values()):
        return above
    if all(high < -1e-9 for _, _, high in numbers.values()):
        return below
    return "NO DIFFERENCE SHOWN"


def message_claim(claim, qs, lines_only=False):
    _, left, right = CLAIMS[claim]
    specs = {"score": (SCORE, 0), "score, second count": (SCORE, 1)}
    if claim == "3":
        specs = {"X alone after plain changes": ({A: 1}, 2)}
    numbers, lines = {}, {}
    for key, (weights, count) in specs.items():
        result, lines[key] = e54.interval(qs, weights, left, right, count, CRITICAL, lines_only)
        numbers[key] = triple(result)
    return numbers, lines


def sentence_claim(sentences):
    numbers, lines = {}, {}
    for title in SENTENCES:
        for label, count in COUNTS.items():
            key, metric = f"{title}, {label}", f"{title}, {count}"
            lines[key] = {line: mean(sentences[arm][line][metric] for arm in ARMS[:2])
                          - sentences["untrained"][line][metric] for line in LINES}
            numbers[key] = over_lines(lines[key].values(), CRITICAL)
    return numbers, lines


def verdicts(qs, bare, sentences):
    plain = defaultdict(list)
    for q in qs:
        if q.kind == A:
            plain[q.line].append(q.values[OTHER][2] == 2)
    few_changes = mean(map(mean, plain.values())) < F(1, 2)
    out = {}
    for claim in CLAIMS:
        trained = ARMS if claim in ("2", "3") else ARMS[:2]
        reasons = sum(bare[arm]["C"] < F(9, 10) for arm in trained)
        if claim in ("1", "2") and few_changes:
            reasons += 1
        if claim == "4":
            numbers, lines = sentence_claim(sentences)
        else:
            numbers, lines = message_claim(claim, qs)
        out[claim] = {"verdict": "NOT MEASURABLE" if reasons else decision(claim, numbers),
                      "numbers": numbers, "reasons": reasons, "line by line": lines}
        if claim != "4":
            again = out[claim]["again"] = {}
            for name, rows in e54.parts(qs):
                if name.startswith("without "):
                    continue
                nums, _ = message_claim(claim, rows, name == "the twelve lines alone")
                again[name] = {"verdict": decision(claim, nums), "numbers": nums}
    return out


def report(qs, misled, bare, usual, sentences):
    weights = {t: {t: 1} for t in TYPES} | {"score": SCORE}
    change = {A: F(1, 2), B: F(1, 2), C: F(-1, 2), D: F(-1, 2)}

    def nets(left, count, right=None):
        # E54 skips questions missing on the left. Here broad may be on the right.
        rows = [q for q in qs if right in q.values] if right else qs
        return {key: triple(e54.interval(rows, w, left, right, count, T95)[0])
                for key, w in weights.items()}

    pairs = [(OTHER, side) for side in ("untrained", "read-ours", "broad", "changes only",
                                        "two kinds", "rule in words")]
    pairs += [(SAME, OTHER), ("read-ours", "untrained"), ("read-ours", "broad")]
    differences = {f"{left} minus {right}": {key: nets(left, i, right)
                                            for i, key in enumerate(("net", "second", "X"))}
                   for left, right in pairs}

    def summary(table, arm, key):
        return over_lines(table[arm][line][key] for line in LINES)

    return {
        "verdicts": verdicts(qs, bare, sentences),
        "nets": {side: nets(side, 0) for side in SIDES},
        "nets, second count": {side: nets(side, 1) for side in SIDES},
        "X alone": {side: nets(side, 2) for side in SIDES},
        "X after changes minus X after the rest": {
            side: triple(e54.interval(qs, change, side, count=2, critical=T95)[0]) for side in SIDES},
        "differences": differences,
        "where the words of the practice mislead": {
            "questions": {t: sum(q.kind == t for q in misled) for t in TYPES},
            "nets": {side: {t: e54.average(misled, side, t) for t in TYPES} for side in SIDES}},
        "without a message": bare,
        "our sentences": {key: {arm: summary(sentences, arm, key) for arm in ARMS}
                          for key in sentences[ARMS[0]][LINES[0]]},
        "usual": {arm: {key: summary(usual, arm, key) for key in e39.USUAL} for arm in ARMS}}


if __name__ == "__main__":
    if len(sys.argv) != 8:
        sys.exit("usage: python second/free.py DATA OTHERS RUNS OUT RESULTS CARDS RESULT.json")
    try:
        result = report(*inputs(*map(Path, sys.argv[1:7])))
        Path(sys.argv[7]).write_text(json.dumps(result, indent=2, default=float, allow_nan=False) + "\n",
                                     encoding="utf-8")
        for key, value in result["verdicts"].items():
            print(key, value["verdict"])
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError, IndexError, AttributeError,
            EOFError, tarfile.TarError, lzma.LZMAError) as error:
        sys.exit(f"E56: {error}")
