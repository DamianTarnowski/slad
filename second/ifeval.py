"""Independent E46 evaluation from registered answers and instruction verdicts."""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from math import sqrt
from pathlib import Path
from statistics import fmean, median, stdev

BASE = "untrained"
WAYS = {"3B": [BASE, "one", "eight", "natural"], "1.5B": [BASE, "one", "eight"]}
PUBLISHED = {"3B": .582, "1.5B": .425}
CLAIMS = {"1a": ("3B", "eight", BASE), "1b": ("1.5B", "eight", BASE),
          "2a": ("3B", "eight", "one"), "2b": ("1.5B", "eight", "one"),
          "3": ("3B", "natural", "eight")}
AGAIN = ["loose", "strict, without length", "instructions, strict",
         "instructions, loose", "strict, beyond one word"]
T = {99: {12: 3.1058065155, 11: 3.1692726726, 10: 3.2498355416},
     95: {12: 2.2009851601, 11: 2.2281388520, 10: 2.2621571628}}
SKIP = {"response_language", "number_sentences", "nth_paragraph_first_word",
        "capital_word_frequency"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON field")
    return obj


def read(path, expected=None, *, rows=False):
    raw = path.read_bytes()
    if expected is not None:
        require(sha256(raw).hexdigest() == expected, f"{path}: wrong SHA-256")
    try:
        if rows:
            return [json.loads(row, object_pairs_hook=unique) for row in raw.splitlines()]
        return json.loads(raw, object_pairs_hook=unique)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def prompts(path, card):
    checker = card["checker"]
    digest = checker.get("files", {}).get("data/input_data.jsonl") if isinstance(checker, dict) else None
    rows = read(path, digest, rows=True)
    keys = [str(p["key"]) for p in rows]
    require(len(rows) == len(set(keys)) == 541, "expected 541 unique prompts")
    for key, p in zip(keys, rows):
        ids, args = p["instruction_id_list"], p["kwargs"]
        require(isinstance(p["prompt"], str) and isinstance(ids, list) and ids
                and isinstance(args, list) and len(ids) == len(args)
                and all(isinstance(a, dict) for a in args), f"bad prompt {key}")
    n = card["questions"]
    require(n in (270, 541), "invalid question count")
    chosen = set(random.Random("slad-E46-part").sample(keys, n))
    words = card["one word"]
    require(isinstance(words, list) and len(words) == len(set(words)) == (62 if n == 541 else 36)
            and set(words) <= chosen, "invalid one word list")
    return {k: p for k, p in zip(keys, rows) if k in chosen}


def plan(card, stop):
    sizes = card["sizes"]
    require(sizes in (["3B"], list(WAYS), list(reversed(WAYS))), "invalid sizes")
    require(card.get("card", "E46") == "E46" and card.get("level", .99) == .99
            and card.get("lines", list(range(1, 13))) == list(range(1, 13)), "wrong E46 design")
    omitted = set()
    if stop:
        require(re.fullmatch(r"stopped=1\.5B(?:;3B:\d+(?:,\d+)?)?", stop), "invalid stopped")
        sizes = ["3B"]
        if ":" in stop:
            nums = stop.split(":")[1].split(",")
            omitted = set(map(int, nums))
            require(len(omitted) == len(nums) and omitted <= set(range(1, 13)), "invalid lines")
    for size in sizes:
        require(sorted(card["ways"][size]) == sorted(WAYS[size]), f"{size}: wrong ways")
        for way in WAYS[size]:
            for i in ([0] if way == BASE else range(1, 13)):
                if i not in omitted:
                    yield size, way, f"line-{i:03}" if i else None


def load_round(out, checked, card, size, way, line):
    folder = Path(size, way, line or "")
    a, v = out / "answers" / folder, checked / folder
    adapter = card["adapters"][size][way][line] if line else None
    require(not line or adapter, f"{folder}: missing adapter")
    expected = dict(card["settings"][size], card="E46", size=size, way=way, line=line,
                    asked=card["asked"], adapter=adapter, code=card["code"])
    data = []
    for path, name in [(a, "answers"), (v, "verdicts")]:
        meta = read(path / "about.json")
        digest = meta["sha256"]
        require(isinstance(digest, str), f"{path}: missing digest")
        for key, value in expected.items():
            require(key in meta and json.dumps(meta[key], sort_keys=True) == json.dumps(value, sort_keys=True),
                    f"{path}: wrong {key}")
        data.append(read(path / (name + ".jsonl"), digest, rows=True))
        expected = {"answers": digest, "checker": card["checker"]}
    return data


def parts(text, sep):
    items = [s.strip() for s in re.split(sep, text)]
    if not all(items[1:-1]):
        return []
    return [s for s in items if s]


def own(key, instruction, k, value):
    name = instruction.split(":")[1]
    if name in SKIP or (name == "letter_frequency" and key in ("1122", "1129")):
        return None
    s = value.strip()
    if not s:
        return False

    def compare(count, limit, relation="relation"):
        op = k[relation]
        require(op in ("at least", "less than"), f"{key}: bad relation")
        return count >= k[limit] if op == "at least" else count < k[limit]

    match name:
        case "no_comma":
            return "," not in value
        case "english_capital":
            return None if value.isupper() else False
        case "english_lowercase":
            return None if value.islower() else False
        case "quotation":
            return len(s) > 1 and s[0] == s[-1] == '"'
        case "end_checker":
            return s.strip('"').lower().endswith(k["end_phrase"].strip().lower())
        case "json_format":
            for tag in ("```json", "```Json", "```JSON", "```"):
                s = s.removeprefix(tag)
            try:
                json.loads(s.removesuffix("```").strip())
                return True
            except (ValueError, RecursionError):
                return False
        case "title":
            return any(re.search(r"[^\s<>]", t) for t in re.findall(r"<<[^\n]+>>", value))
        case "multiple_sections":
            return len(re.findall(k["section_spliter"].strip() + r"\s?\d+", value)) >= k["num_sections"]
        case "number_bullet_lists":
            return sum(len(re.findall(p, value, re.M)) for p in
                       (r"^\s*\*[^*].*$", r"^\s*-.*$")) == k["num_bullets"]
        case "constrained_response":
            return any(f"My answer is {a}." in value for a in ("yes", "no", "maybe"))
        case "number_highlighted_sections":
            return sum(bool(t.strip("*").strip()) for p in (r"\*[^\n*]*\*", r"\*\*[^\n*]*\*\*")
                       for t in re.findall(p, value)) >= k["num_highlights"]
        case "number_placeholders":
            return len(re.findall(r"\[.*?\]", value)) >= k["num_placeholders"]
        case "postscript":
            marker = k["postscript_marker"]
            pattern = {"P.S.": r"p\.\s?s\.", "P.P.S": r"p\.\s?p\.\s?s"}.get(marker, marker.lower())
            return bool(re.search(pattern, value.lower()))
        case "existence":
            return all(re.search(w, value, re.I) for w in k["keywords"])
        case "forbidden_words":
            return not any(re.search(r"\b" + w + r"\b", value, re.I) for w in k["forbidden_words"])
        case "frequency":
            return compare(len(re.findall(k["keyword"].strip(), value, re.I)), "frequency")
        case "letter_frequency":
            return compare(value.lower().count(k["letter"].lower()), "let_frequency", "let_relation")
        case "two_responses":
            pair = parts(value, r"\*{6}")
            return len(pair) == 2 and pair[0] != pair[1]
        case "repeat_prompt":
            return s.lower().startswith(k["prompt_to_repeat"].strip().lower())
        case "number_words":
            return compare(len(re.findall(r"\w+", value)), "num_words")
        case "number_paragraphs":
            return len(parts(value, r"\s?\*{3}\s?")) == k["num_paragraphs"]
        case _:
            raise ValueError(f"{key}: unknown instruction {instruction}")


def score(questions, words, answers, verdicts, label, audit):
    require(len(questions) == len(answers) == len(verdicts), f"{label}: wrong row count")
    values = defaultdict(list)
    lengths = []
    for (key, p), a, v in zip(questions.items(), answers, verdicts):
        here = f"{label}, {key}"
        require(a["id"] == v["id"] == key, f"{here}: expected this id in both files")
        text, tokens = a["text"], a["tokens"]
        require(type(tokens) is int and 0 <= tokens <= 1024 and isinstance(text, str),
                f"{here}: invalid tokens or text")
        lengths.append(tokens)
        values["cut"].append(tokens == 1024)
        values["empty"].append(not text.strip())
        values["at most ten tokens"].append(tokens <= 10)
        ids = p["instruction_id_list"]
        for mode in ("strict", "loose"):
            flags = v[mode]
            require(isinstance(flags, list) and len(flags) == len(ids)
                    and all(type(b) is bool for b in flags), f"{here}: invalid {mode}")
            values[mode].append(all(flags))
            values["instructions, " + mode].extend(flags)
        if key not in words:
            values[AGAIN[4]].append(all(v["strict"]))
        if not any(i.startswith("length_constraints:") for i in ids):
            values[AGAIN[1]].append(all(v["strict"]))
        for i, args, flag in zip(ids, p["kwargs"], v["strict"]):
            values["instructions, strict: " + i.split(":")[0]].append(flag)
            check = own(key, i, args, text)
            if check is None:
                continue
            audit["checked"] += 1
            audit["by instruction"][i] += 1
            if check != flag:
                result = "official yes, own no" if flag else "official no, own yes"
                audit["disagree"].append(f"{here}, {i}: {result}")
    return {**{k: fmean(v) for k, v in values.items()}, "length, median": float(median(lengths))}


def interval(lines, level=95):
    n = len(lines)
    mean, sd = fmean(lines.values()), stdev(lines.values())
    margin = T[level][n] * sd / sqrt(n)
    return dict(mean=mean, low=mean-margin, high=mean+margin, sd=sd, n=n)


def decide(lines):
    stats = interval(lines, 99)
    verdict = "NO DIFFERENCE SHOWN"
    if stats["high"] < -1e-9:
        verdict = "LESS OFTEN"
    if stats["low"] > 1e-9:
        verdict = "MORE OFTEN"
    return dict(verdict=verdict, **stats)


def report(scores, audit):
    verdicts = {c: {"verdict": "NOT ASKED"} for c in CLAIMS}
    pattern = dict.fromkeys(WAYS, "NOT ASKED")
    ranges, differences = {}, {}
    for size, ways in scores.items():
        ranges[size] = {w: {k: interval(x) for k, x in numbers.items()}
                        for w, numbers in ways.items() if w != BASE}
        pairs = {(a, b): c for c, (s, a, b) in CLAIMS.items() if s == size}
        pairs["one", BASE] = None
        if size == "3B":
            pairs["natural", BASE] = pairs["natural", "one"] = None
        for (a, b), claim in pairs.items():
            delta = {k: {line: x - ways[b][k]["all" if b == BASE else line]
                         for line, x in lines.items()} for k, lines in ways[a].items()}
            differences[f"{size}: {a} - {b}"] = {k: interval(x) for k, x in delta.items()}
            if claim:
                v = verdicts[claim] = decide(delta["strict"])
                v["shares"] = {w: fmean(ways[w]["strict"].values()) for w in (a, b)}
                v["line by line"] = delta["strict"]
                again = v["computed again"] = {k: decide(delta[k]) for k in AGAIN}
                v["would be another"] = [k for k in AGAIN if again[k]["verdict"] != v["verdict"]]
        suffix = "a" if size == "3B" else "b"
        lost = tuple(verdicts[i + suffix]["verdict"] == "LESS OFTEN" for i in "12")
        pattern[size] = {(True, True): "ALSO ON IFEVAL", (True, False): "NOT OWED TO THE EIGHT PROMPTS",
                         (False, True): "ONLY AGAINST ONE PROMPT", (False, False): "NOT ON IFEVAL"}[lost]
    return {"verdicts": verdicts, "pattern": pattern, "differences, 95%": differences,
            "95%": ranges, "line by line": scores, "own checkers": audit}


def main(out, checked, source, registration, result, stop=None):
    card = read(Path(registration))
    for field in ("asked", "code", "checker"):
        require(card[field], f"missing {field}")
    questions = prompts(Path(source), card)
    words = set(card["one word"])
    audit = {"checked": 0, "disagree": [], "by instruction": Counter()}
    scores = {}
    for size, way, line in plan(card, stop):
        answers, verdicts = load_round(Path(out), Path(checked), card, size, way, line)
        label = f"{size}, {way}, {line or 'all'}"
        numbers = score(questions, words, answers, verdicts, label, audit)
        if way == BASE:
            require(abs(numbers["strict"] - PUBLISHED[size]) <= .10,
                    f"{size}: untrained strict {numbers['strict']} outside published range")
        table = scores.setdefault(size, {}).setdefault(way, {})
        for k, x in numbers.items():
            table.setdefault(k, {})[line or "all"] = x
    data = report(scores, audit)
    Path(result).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf8")
    for c, v in data["verdicts"].items():
        print(c, v["verdict"])


if __name__ == "__main__":
    if len(sys.argv) not in (6, 7):
        sys.exit("usage: ifeval.py OUT CHECKED PROMPTS CARD RESULT.json [stopped=1.5B[;3B:11,12]]")
    try:
        main(*sys.argv[1:])
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, re.error) as error:
        sys.exit(f"E46: {error}")
