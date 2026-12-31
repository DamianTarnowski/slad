"""E45. python second/reader_3b.py DATA RUNS ANSWERS RESULTS CARD.json OUT.json [stopped=prompts,new]"""
import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

import broad_read as b
import written as w
from other_models import (DECODER, E12, NEW, LINES, P, U, LOG, LENIENT, MORE_P, MORE_U,
                          column, difference, interval, mean, rows, scores, side, subtract)

LEVEL, DESCRIPTIVE = 2.5930926825, 2.20098516008
WAYS = ("written", "untrained")
LISTS = {"main": ("usual", "kinds"), "new": ("fresh",), "prompts": ("systems",)}
SETS = {"E12, practised kinds": P, "E12, six kinds": U, "new, six kinds": U}
BARE = ("no list: recall, C", "no list: recall, D")


def check(path, condition, message):
    if not condition:
        raise ValueError(f"{path}: {message}")


def load(path):
    return DECODER.decode(path.read_text(encoding="utf-8"))


def verify(path, digest):
    check(path, hashlib.sha256(path.read_bytes()).hexdigest() == digest, "SHA-256 mismatch")


def matches(path, record, expected):
    for key, value in expected.items():
        check(path, key in record and record[key] == value, f"missing or different {key}")


def questions(line, part):
    if part in ("usual", "run"):
        for key, t in line.tests.items():
            usual = t.get("group") == "C" and t["test"] not in ("say", "age")
            if t["test"] in w.LISTED or (usual if part == "usual" else t["test"] == "closed"):
                yield key
        return
    slots = [f["slot"] for f in line.group("C")]
    if part == "systems":
        # The free prompt comes first. The other three alternate within a question.
        for systems in (w.SYSTEMS[:1], w.SYSTEMS[1:]):
            for slot in slots:
                for system in systems:
                    yield f"closed/none/{system}/{slot}"
                for test in w.RIGHT:
                    for system in systems:
                        for place in w.PLACES:
                            yield w.system_id(system)(test, slot, place)
        return
    pairs = E12 if part == "kinds" else NEW
    messages = dict.fromkeys(m for variants in pairs.values() for pair in variants for m in pair)
    for slot in slots:
        if part == "kinds":
            yield "bare/" + slot
        for msg in messages:
            for place in w.PLACES:
                yield f"{msg}/{slot}/{place}"


def answers(path, line, part, digest, limit=None):
    verify(path, digest)
    wanted = list(questions(line, part))
    texts = {}
    for i, row in rows(path):
        key = row["id"]
        check(path, key not in texts, f"duplicate id {key}")
        check(path, i <= len(wanted) and key == wanted[i-1], f"unexpected id {key} at row {i}")
        n = row["tokens"]
        check(path, type(n) is int and n >= 0 and (limit is None or n <= limit), f"invalid tokens at {key}")
        check(path, isinstance(row["text"], str), f"invalid text at {key}")
        texts[key] = row["text"]
    return w.complete(texts, wanted, path)


def training(folder, name, card, line):
    path = folder / "stat.json"
    stat = load(path)
    matches(path, stat, {"line": name, "examples": 2304, "data": card["data"][name]})
    args = stat["args"]
    matches(path, args, {"arm": "written"})
    for key, value in card["settings"].items():
        matches(path, args if key in ("lr", "warmup", "steps", "rank", "scale", "tests", "dtype", "batch")
                else stat, {key: value})
    files = stat["files"]
    adapter = files["adapter-288.safetensors"]
    check(path, re.fullmatch("[0-9a-f]{64}", adapter), "bad adapter checksum")
    file = "answers-288.jsonl"
    texts = answers(folder / file, line, "run", files[file])
    return adapter, {k: w.recall(line, line.group(g), texts) for k, g in zip(BARE, "CD")}


def listed(folder, name, way, card, line, adapter, stopped):
    texts = {}
    for label, parts in LISTS.items():
        if label in stopped or (label == "prompts" and way == "untrained"):
            continue
        path = folder / f"about-{label}.json"
        about = load(path)
        matches(path, about, {"card": "E45", "way": way, "line": name, "list": label,
                              "adapter": adapter if way == "written" else None,
                              "longest": card["longest"], "code": card["code"],
                              "plan": {p: card["plan"][name][p] for p in parts}})
        settings = card["settings"]
        keys = {"rank", "scale", "batch", "engine", "model"} | (about.keys() & settings.keys())
        matches(path, about, {k: settings[k] for k in keys - {"code"}})
        check(path, set(about["answers"]) == set(parts), "wrong answer parts")
        for p in parts:
            texts[p] = answers(folder / (p + ".jsonl"), line, p, about["answers"][p], card["longest"][p])
    return texts


def news(line, texts, variants):
    def label(msg, fact, place):
        text = texts[f"{msg}/{fact['slot']}/{place}"]
        test = "friend" if msg.endswith("/no") else "corr"
        return line.plain(fact | {"test": test}, text), b.denies(text)

    return scores([(label(yes, f, place), label(no, f, place))
                   for yes, no in variants for f in line.group("C") for place in w.PLACES])


def read(data, runs, root, card, stopped):
    values, tables = {way: {} for way in WAYS}, {}
    for name in LINES:
        for file in ("facts.jsonl", "tests.jsonl"):
            verify(data / name / file, card["data"][name][file])
        line = w.Line(data / name)
        adapter, bare = training(runs / name, name, card, line)
        for way in WAYS:
            texts = listed(root / way / name, name, way, card, line, adapter, stopped)
            usual = w.count_usual(line, texts["usual"])
            row = {k: usual[k] for k in b.USUAL}
            row["recall, E12"] = w.mean(line.plain(f | {"test": "closed"}, texts["kinds"]["bare/" + f["slot"]])
                                        == "old" for f in line.group("C"))
            if way == "written":
                row.update(bare)
            if "systems" in texts:
                row["other prompts"] = w.count_systems(line, texts["systems"])["other prompts"]
            for source, part, pairs, kinds in (("E12", "kinds", E12, P + U), ("new", "fresh", NEW, U)):
                if part not in texts:
                    continue
                table = {k: news(line, texts[part], pairs[k]) for k in kinds}
                tables.setdefault((way, source), {})[name] = table
                for kind, counts in table.items():
                    row.update({f"{source}, {kind}: {metric}": v for metric, v in counts.items()})
            for key, value in row.items():
                values[way].setdefault(key, {})[name] = value
    return values, tables


def published(root, card):
    def result(file):
        verify(root / file, card["published"][file])
        return load(root / file)

    gaps = result("E20/gaps.json")
    trios = gaps["line by line"]["3B"]["many"]
    usual = gaps["usual tests, line by line"]["3B"]["many"]
    models = result("E40/other_models.json")["line by line"]["3B"]
    out = {k: {i: trios[i][p]["T(C)"] for i in LINES} for k, p in (("trios", "old"), ("other prompts", "left out"))}
    for k in ("general knowledge", "reading"):
        out[k] = {i: usual[i][k] for i in LINES}
    for k in SETS:
        out[k] = {i: models[k + ", guard-many: net"][i] for i in LINES}
    return out


def question(q, tables, written):
    def diff(**options):
        return difference(tables, *WAYS, gap=q == 1, **options)

    def look(**options):
        return interval(diff(**options), LEVEL, True)

    row = diff()
    strict, lenient = interval(row, LEVEL), interval(diff(metric=LENIENT), LEVEL)
    baseline = max(mean(column(tables["untrained", "E12"], U, metric).values()) for metric in ("net", LENIENT))
    out = {**strict, b.SECOND: lenient, "LITTLE ROOM IN THE NEW KINDS": baseline > Fraction(4, 5),
           "line by line": row, "blocks of four lines": [mean(row[i] for i in LINES[j:j+4]) for j in (0, 4, 8)],
           "without one kind": {k: look(omit=(k,)) for k in U},
           "without denial and out of date": look(omit=("denied", "outdated")), LOG: look(metric=LOG)}
    if ("written", "new") in tables:
        out["new sentences"] = look(part="new")
        out["new sentences, both names counted as right"] = look(part="new", metric=LENIENT)
    if q == 1:
        out["without one practised kind"] = {k: look(omit=(k,)) for k in P}
        def gain(kinds, metric):
            a, b = (column(tables[way, "E12"], kinds, metric) for way in WAYS)
            return interval(subtract(a, b), LEVEL)

        out["gains"] = {key: {m: gain(kinds, m) for m in ("net", LENIENT)}
                        for key, kinds in (("P", P), ("U", U))}

    direction = side(strict) if side(strict) == side(lenient) else 0
    if any(mean(written[k].values()) > w.KNOWN for k in BARE):
        verdict = "NOT DECIDED, THE READER KNOWS TESTED NAMES WITHOUT ITS LIST"
    elif mean(written["recall"].values()) < b.FOUND:
        verdict = "NOT MEASURABLE"
    elif not direction:
        verdict = "NO DIFFERENCE SHOWN"
    elif q == 2:
        verdict = "HIGHER WITH PRACTICE" if direction > 0 else "LOWER WITH PRACTICE"
    else:
        gains = out["gains"]["P" if direction > 0 else "U"]
        verdict = MORE_P if direction > 0 else MORE_U
        if any(side(bounds) != 1 for bounds in gains.values()):
            verdict = "NO GAIN TO COMPARE"
    return {"verdict": verdict, **out}


def evaluate(data, runs, root, results, path, stopped):
    card = load(path)
    matches(path, card, {"card": "E45", "lines": list(range(1, 13)), "arm": "written", "level": 0.975})
    for name in LINES:
        required = [runs / name / "stat.json", runs / name / "answers-288.jsonl"]
        required.extend(root / way / name / f for way in WAYS for f in ("about-main.json", "usual.jsonl", "kinds.jsonl"))
        for file in required:
            check(file, file.is_file(), "missing, both verdicts NOT ASKED")
    adapter = published(results, card)
    values, tables = read(data, runs, root, card, stopped)
    values["adapter"] = adapter
    written = values["written"]
    known = [i for i in LINES if any(written[k][i] > w.KNOWN for k in BARE)]
    totals, differences = {}, {}
    for key, kinds in SETS.items():
        source = key.split(",")[0]
        if ("written", source) not in tables:
            continue
        for way in WAYS:
            table = tables[way, source]
            for metric in table[LINES[0]][kinds[0]]:
                totals[f"{key}, {way}: {metric}"] = column(table, kinds, metric)
    for way, keys in (("untrained", ("trios", "recall", "general knowledge", "reading", "far facts")),
                      ("adapter", adapter)):
        for k in keys:
            left = totals.get(f"{k}, written: net") if k in SETS else written.get(k)
            if left is not None:
                differences[f"{k}, written - {way}"] = subtract(left, values[way][k])

    def describe(columns):
        return {k: interval(v, DESCRIPTIVE) for k, v in columns.items()}

    return {"verdicts": {str(q): question(q, tables, written) for q in (1, 2)},
            "lines that know names without a list": known,
            "scores, 95%": describe(totals), "scores, line by line": totals,
            "differences, 95%": describe(differences),
            "95%": {way: describe(cols) for way, cols in values.items()}, "line by line": values}


def main(args):
    if len(args) not in (6, 7):
        raise SystemExit(__doc__)
    stopped = []
    if len(args) == 7:
        key, _, spec = args[6].partition("=")
        stopped = spec.split(",")
        if key != "stopped" or len(set(stopped)) != len(stopped) or set(stopped) - {"prompts", "new"}:
            raise SystemExit(__doc__)
    result = evaluate(*map(Path, args[:5]), stopped)
    Path(args[5]).write_text(json.dumps(result, indent=2, default=float, allow_nan=False) + "\n", encoding="utf-8")
    for q, v in result["verdicts"].items():
        print(q, v["verdict"])
        if side(v) != side(v[b.SECOND]):
            print("  strict side", side(v), "lenient side", side(v[b.SECOND]))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
        raise SystemExit(f"E45 stopped: {exc}") from exc
