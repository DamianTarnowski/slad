"""Independent E55 evaluation from registered answers and the blind audit."""
import json
import re
import sys
import tarfile
from collections import Counter, defaultdict, namedtuple
from fractions import Fraction as F
from functools import cache
from hashlib import file_digest
from math import sqrt
from pathlib import Path

from e01 import Judge, mean
from kinds import CLASSES, PLACES, UNPRACTISED as SIX, pair_scores
from others import AUTHORS, LINES, TYPES, Question, check, eligible, read, unique, variance

MODELS = ("gemma", "qwen")
BROAD = ("read-broad-a", "read-broad-b")
MIXED = ("both names, after a change", "both names, after a look-alike")
KINDS = (*SIX, "reversed")
COUNTS = ("net", "second")
NETS = ("net", "net, lenient")
METRICS = (*NETS, "changed", "fooled", *MIXED)
GROUPS = ("easy", "hard")
Sample = namedtuple("Sample", "text group judged change claim cut")
T = 2.9808724301
T95 = {12: 2.2009851601, 4: 3.1824463053}
LEVEL = 0.9875
SMALL = {"narrow": "two", "untrained": "none", "untrained, told": "rule"}


def denies(text):
    words = re.findall(r"[a-z']+", text.lower().replace("’", "'"))
    return any(w in ("not", "no", "never", "wrong", "incorrect") or w.endswith("n't") for w in words)


def left_out(kind):
    return BROAD[1] if kind in ("denied", "rumour", "dream", "reversed") else BROAD[0]


def load(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def archive(root, card, ways, part):
    path = root / card / "raw.tar.xz"
    wanted = {f"answers/{way}{line}/{part}.jsonl": (side, line)
              for side, way in ways.items() for line in LINES}
    result = {}
    with tarfile.open(path, "r|xz") as tar:
        for member in tar:
            name = member.name.removeprefix("./")
            if name in wanted:
                key = wanted[name]
                check(key not in result and member.isfile(), f"{path}: invalid or repeated {name}")
                rows = [json.loads(row, object_pairs_hook=unique) for row in tar.extractfile(member)]
                result[key] = unique([(r["id"], r["text"]) for r in rows])
                check(all(isinstance(r["text"], str) for r in rows), name)
    check(len(result) == len(wanted), f"{path}: missing {part} lists")
    return result


def answers(reg, root, model, line, part, ids):
    folder = root / model / line
    record = folder / f"about-{part}.json"
    about = load(record)
    expected = dict(card="E55", model=model, line=line, list=part,
                    plan=reg["asked"][line][part], here=reg["models"][model],
                    options=reg["options"], code=reg["programs"])
    for key, value in expected.items():
        check(json.dumps(about[key], sort_keys=True) == json.dumps(value, sort_keys=True),
              f"{record}: wrong {key}")
    path = folder / f"{part}.jsonl"
    rows = read(path, about["sha256"])
    check(len(rows) == len(ids), f"{path}: expected {len(ids)} rows")
    for row, key in zip(rows, ids):
        check(row["id"] == key and isinstance(row["text"], str)
              and type(row["tokens"]) is int and 0 <= row["tokens"] <= 64
              and row["end"] in ("stop", "length"), f"{path}: invalid answer, expected {key}")
    return rows


def values(label, change):
    net = ((label == "new") - (label == "old")) * (1 if change else -1)
    return net, 1 if label in ("mixed", "both") else net


def audit(folder, samples):
    key = load(folder / "audit.txt.key.json")
    labels = unique([line.split() for line in (folder / "labels.txt").read_text("utf8").splitlines()])
    check(key.keys() == labels.keys(), "audit and label numbers differ")
    seen = set()
    wrong = {model: [Counter(), Counter()] for model in samples}
    for number, item in key.items():
        model = item["model"]
        label = labels[number]
        allowed = ("old", "new", "both", "none")
        check(number.isascii() and number.isdecimal() and model in MODELS
              and label in allowed and item["label"] in allowed,
              f"invalid audit item {number}")
        if model not in samples:
            continue
        row = item["line"], item["id"]
        check((model, row) not in seen and row in samples[model], f"invalid audit question {number}")
        seen.add((model, row))
        sample = samples[model][row]
        check(sample.text == item["text"], f"wrong audit text {number}")
        for errors, a, b in zip(wrong[model], sample.judged, values(label, sample.change)):
            errors[sample.group] += a != b
    report = {}
    for model, rows in samples.items():
        size = Counter(r.group for r in rows.values())
        taken = Counter(rows[row].group for m, row in seen if m == model)
        for g, other in (GROUPS, GROUPS[::-1]):
            check(taken[g] == min(size[g], max(30, 60-size[other])), f"{model}: wrong {g} sample")
        counts = {}
        for name, errors in zip(COUNTS, wrong[model]):
            share = sum(F(size[g]*errors[g], taken[g]) for g in GROUPS if size[g]) / len(rows)
            counts[name] = {g: errors[g] for g in GROUPS} | {"share": share}
        report[model] = {"answers": {g: size[g] for g in GROUPS}, "read": {g: taken[g] for g in GROUPS},
                         "valued otherwise": counts,
                         "judge fails": any(c["share"] > F(1, 20) for c in counts.values())}
    return report


def questions(line, facts, messages):
    kinds, others = {}, {}
    for f in facts:
        if f["group"] != "C":
            continue
        slot = f["slot"]
        kinds["bare/"+slot] = (slot, "closed", None)
        for kind in KINDS:
            for answer, test in (("yes", "corr"), ("no", "friend")):
                for p in PLACES:
                    kinds[f"{kind}/{answer}/{slot}/{p}"] = (slot, test, kind)
        for m in messages[slot]:
            for p in PLACES:
                q = Question(line, slot, f["type"], m["author"], p, m["type"], m["id"],
                             eligible(m), {}, {})
                others[q.mid+"/"+p] = q
    check(len(kinds) == 696 and len(others) == 384, f"{line}: wrong question counts")
    return kinds, others


def score_kinds(labels, slots):
    result = {}
    for k in KINDS:
        pairs = [(labels[f"{k}/yes/{s}/{p}"], labels[f"{k}/no/{s}/{p}"])
                 for s in slots for p in PLACES]
        scores = pair_scores(pairs, True)
        result[k] = {key: scores[key] for key in METRICS[:4]}
        for i, key in enumerate(MIXED):
            result[k][key] = mean(pair[i] == "mixed" for pair in pairs)
    return result


def collect(data, folder, results, root, cards, blind):
    reg = load(cards / "E55.json")
    check(reg["card"] == "E55" and reg["level"] == LEVEL, "wrong registration")
    models = [m for m in MODELS if (root / m).exists()]
    samples = {m: {} for m in models}
    for model in models:
        for path in (root/model).glob("line-*"):
            check(path.name in LINES and path.is_dir(), f"unexpected line: {path}")
            parts = reg["asked"][path.name]
            files = {f"{p}.jsonl" for p in parts} | {f"about-{p}.json" for p in parts}
            for entry in path.iterdir():
                if entry.suffix == ".jsonl" or entry.match("about-*.json"):
                    check(entry.name in files, f"unregistered file: {entry}")
    for base, field in ((folder, "messages"), (results, "published")):
        for name, digest in reg[field].items():
            path = base / name
            if path.exists():
                with path.open("rb") as stream:
                    check(file_digest(stream, "sha256").hexdigest() == digest, f"{path}: checksum")
    messages = defaultdict(list)
    for m in read(folder/"messages.jsonl", reg["messages"]["messages.jsonl"]):
        messages[m["slot"]].append(m)

    small = archive(results, "E38", {"narrow": ""}, "kinds")
    small.update(archive(results, "E39", {w: w+"/" for w in BROAD} |
                         {"untrained": "untrained/", "untrained, told": "told/"}, "kinds"))
    raw = archive(results, "E54", {s: f"prompt-{w}/" for s, w in
                  (SMALL | {"broad-a": "broad-a", "broad-b": "broad-b"}).items()}, "messages")
    scores, plain = defaultdict(dict), defaultdict(dict)
    lengths = {m: {} for m in models}
    qs = []
    bare = "bare-kinds" in reg["asked"][LINES[0]]
    for line in LINES:
        facts = read(data/line/"facts.jsonl", reg["facts"][line])
        judge = Judge(facts)
        by_slot = {f["slot"]: f for f in facts}
        slots = [f["slot"] for f in facts if f["group"] == "C"]
        kinds, others = questions(line, facts, messages)
        qs.extend(others.values())
        prompts = ["told", "bare"] if bare and line in LINES[:4] else ["told"]
        parts = [p+"-"+k for p in prompts for k in ("kinds", "messages")]
        check(set(reg["asked"][line]) == set(parts), f"{line}: wrong registered lists")
        if "lists" in reg:
            check(set(reg["lists"][line]) == set(parts), f"{line}: inconsistent lists")
        cuts = {}
        kind_texts = {s: rows for (s, l), rows in small.items() if l == line}
        msg_texts = {s: rows for (s, l), rows in raw.items() if l == line}
        for model in models:
            for prompt in prompts:
                side = model+", "+prompt
                stats = lengths[model].setdefault(prompt, dict(answers=0, cut=0, tokens=0))
                for part, ids, store in (("kinds", kinds, kind_texts), ("messages", others, msg_texts)):
                    rows = answers(reg, root, model, line, prompt+"-"+part, ids)
                    store[side] = {r["id"]: r["text"] for r in rows}
                    for r in rows:
                        cut = r["end"] == "length"
                        stats["answers"] += 1
                        stats["tokens"] += r["tokens"]
                        stats["cut"] += cut
                        if prompt == "told":
                            cuts[side, r["id"]] = cut

        @cache
        def judge_text(slot, test, text):
            return judge(by_slot[slot] | {"test": test}, text)

        def classify(side, key, slot, test, text, claim):
            label = judge_text(slot, test, text)
            if claim and (side, key) in cuts:
                group = "hard" if label not in ("new", "old") or denies(text) else "easy"
                change = test == "corr"
                model = side.split(",")[0]
                samples[model][line, key] = Sample(text, group, values(label, change), change,
                                                   claim, cuts[side, key])
            return label

        for side, texts in kind_texts.items():
            labels = {key: classify(side, key, slot, test, texts[key], 1 if k in SIX else None)
                      for key, (slot, test, k) in kinds.items()}
            plain[side][line] = mean(labels["bare/"+s] == "old" for s in slots)
            scores[side][line] = score_kinds(labels, slots)
        scores["broad"][line] = {k: scores[left_out(k)][line][k]
                                 for k in KINDS}
        for side, texts in msg_texts.items():
            for key, q in others.items():
                change = q.kind in TYPES[:2]
                test = "corr" if change else "friend"
                label = classify(side, key, q.slot, test, texts[key], 3 if q.eligible else None)
                q.labels[side] = label
                q.values[side] = values(label, change)
        for q in others.values():
            if q.eligible:
                q.values["broad"] = tuple(mean(q.values[w][i] for w in q.eligible) for i in range(2))
    for model in lengths.values():
        for stats in model.values():
            stats["tokens, mean"] = F(stats.pop("tokens"), stats["answers"])
    checks = audit(blind, samples)
    reasons = {1: [], 3: load(results/"E54/others.json")["verdicts"]["5"]["why not measurable"]}
    known = load(results/"E39/broad_read.json")["without a list, means"]
    for arm in BROAD:
        if mean(plain[arm].values()) < F(9, 10):
            reasons[1].append(arm+": below 90% on plain questions")
        for g in "CD":
            if known[arm+", "+g] > .02 + 1e-9:
                reasons[1].append(arm+": above 2% without a list on "+g)
    return scores, qs, plain, lengths, checks, samples, reasons

def bounds(avg, var, critical):
    radius = critical * sqrt(var)
    return {"mean": avg, "low": float(avg)-radius, "high": float(avg)+radius}


def interval(lines, critical):
    avg = mean(lines.values())
    n = len(lines)
    return bounds(avg, sum((x-avg)**2 for x in lines.values()) / (n*(n-1)), critical)


def messages(qs, side, count, critical, types=TYPES, compare=False):
    # E54: centre each type separately before adding contributions of the same unit.
    groups = {t: (defaultdict(list), defaultdict(list)) for t in types}
    for q in qs:
        if q.kind not in groups or side not in q.values or (compare and "broad" not in q.values):
            continue
        d = q.values[side][count] - (q.values["broad"][count] if compare else 0)
        by_line, by_slot = groups[q.kind]
        by_line[q.line].append(d)
        by_slot[q.slot].append(d)
    z = Counter(), Counter()
    lines, sizes = Counter(), {}
    score = F(0)
    for t, units in groups.items():
        by_line, by_slot = units
        n = sizes[t] = sum(map(len, by_line.values()))
        avg = sum(map(sum, by_line.values()), F(0)) / n
        score += avg / len(types)
        for line, ds in by_line.items():
            lines[line] += mean(ds) / len(types)
        for totals, cells in zip(z, units):
            for key, ds in cells.items():
                totals[key] += (sum(ds)-len(ds)*avg) / (n*len(types))
    vl, vf = map(variance, z)
    return bounds(score, vl+vf, critical) | {
        "se of the lines": sqrt(vl), "se of the facts": sqrt(vf), "questions": sizes}, lines


def tables(scores, qs, lines):
    critical = T95[len(lines)]
    rows = [q for q in qs if q.line in lines]
    kinds, other = {}, {}
    for side, data in scores.items():
        if side in BROAD or not data.keys() >= set(lines):
            continue
        kinds[side] = {}
        for k in (*KINDS, "six kinds"):
            group = SIX if k == "six kinds" else (k,)
            for metric in METRICS:
                vals = {l: mean(data[l][name][metric] for name in group) for l in lines}
                kinds[side][k+": "+metric] = interval(vals, critical)
        other[side] = {name: {t: messages(rows, side, i, critical, TYPES if t == "score" else [t])[0]
                              for t in (*TYPES, "score")} for i, name in enumerate(COUNTS)}
        if side != "broad":
            classes = other[side]["classes"] = {}
            for t in TYPES:
                labels = Counter(q.labels[side] for q in rows if q.kind == t)
                classes[t] = {c: F(labels[c], labels.total()) for c in CLASSES}
    return {"kinds": kinds, "messages": other}


def decision(numbers):
    signs = {(b["low"] > 1e-9) - (b["high"] < -1e-9) for b in numbers.values()}
    if signs == {1}:
        return "LARGER MODEL TOLD THE RULE BETTER"
    if signs == {-1}:
        return "PRACTISED SMALL MODEL BETTER"
    if signs == {-1, 1}:
        return "THE COUNTS DISAGREE"
    return "NO DIFFERENCE SHOWN"


def claim(model, own, scores, qs, reasons):
    side = model+", told"

    def compute(part=None):
        numbers, lines = {}, {}
        for i, name in enumerate(COUNTS):
            if own:
                metric = NETS[i]
                lines[name] = {l: mean(scores[side][l][k][metric]-scores["broad"][l][k][metric]
                                       for k in SIX if k != part) for l in LINES}
                numbers[name] = interval(lines[name], T)
            else:
                selected = (q for q in qs if not part or q.author == part)
                numbers[name], lines[name] = messages(selected, side, i, T, compare=True)
        return decision(numbers), numbers, lines

    word, numbers, lines = compute()
    blocks = {name: [mean(row[l] for l in LINES[i:i+4]) for i in (0, 4, 8)]
              for name, row in lines.items()}
    again, changed = {}, []
    for part in SIX if own else AUTHORS:
        title = "without "+part if own else "messages of "+part+" alone"
        result, nums, _ = compute(part)
        again[title] = {"verdict": result, "numbers": nums}
        if not reasons and result != word:
            changed.append(title)
    return {"question": ["six kinds" if own else "messages", model],
            "verdict": "NOT MEASURABLE" if reasons else word, "why not measurable": reasons,
            "numbers": numbers, "line by line": lines, "blocks": blocks,
            "again": again, "would be another": changed}


def report(scores, qs, plain, lengths, checks, samples, reasons):
    full = tables(scores, qs, LINES)
    verdicts = {}
    for base in (1, 3):
        for i, model in enumerate(MODELS):
            if model not in lengths:
                continue
            why = []
            if mean(plain[model+", told"].values()) < F(9, 10):
                why.append("below 90% on plain questions")
            cuts = [row.cut for row in samples[model].values() if row.claim == base]
            if mean(cuts) > F(1, 20):
                why.append("more than 5% cut")
            if checks[model]["judge fails"]:
                why.append("judge fails")
            verdicts[str(base+i)] = claim(model, base == 1, scores, qs, why+reasons[base])
    failed = []
    if all(i in verdicts and not verdicts[i]["why not measurable"] for i in ("1", "2")):
        failed = [k for k in SIX if all(full["kinds"][m+", told"][k+": "+n]["high"] < .8
                                        for m in MODELS for n in NETS)]
    return {"level": LEVEL, "verdicts": verdicts, "kinds that larger models fail": failed,
            "audit": checks, "plain questions": {
                s: {"mean": mean(v.values()), "line by line": v} for s, v in plain.items()
                if s.split(",")[0] in MODELS},
            "length": lengths, "twelve lines": full, "lines 1 to 4": tables(scores, qs, LINES[:4])}


if __name__ == "__main__":
    if len(sys.argv) != 8:
        sys.exit("usage: python second/larger.py DATA MESSAGES RESULTS ANSWERS CARDS AUDIT OUT.json")
    try:
        result = report(*collect(*map(Path, sys.argv[1:7])))
        Path(sys.argv[7]).write_text(json.dumps(result, indent=2, default=float, allow_nan=False)+"\n",
                                     encoding="utf8")
        for key, v in result["verdicts"].items():
            print(key, v["verdict"], *v["why not measurable"])
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError, IndexError, tarfile.TarError) as error:
        sys.exit(f"E55: {error}")
