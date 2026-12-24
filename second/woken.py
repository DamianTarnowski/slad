"""python woken.py DATA WOKEN OUT.json 0.5B=RUNS 1.5B=RUNS 3B=RUNS 7B=RUNS 14B=RUNS

Use - for a size closed for good.
"""
import json
import math
import sys
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import blocked
import e01
import later
from blocked import bounds
from e01 import mean, read_rows

LEVEL, MIN_RECALL = 0.995, Fraction(95, 100)
JUDGED = ("all-but-news", "question")
MIDDLE = ("answer", "question", "all-but-news", "only-news")
WRITERS = (*MIDDLE[:3], "always")
WAYS = {"never": [0, 0, 0, 0], "answer": [0, 0, 0, 1], "question": [0, 0, 1, 1],
        "all-but-news": [1, 0, 1, 1], "always": [1, 1, 1, 1], "only-news": [0, 1, 0, 0]}
SWITCHES = ("never", "only-news", "all-but-news", "always")
SIGNALS = ("push_A", "push_S", "rival_A", "rival_S")
TOTAL, SAME, BASE = "questions in each way", "always, as recorded", "never, as recorded"
ADAPTER, TEXT = "slow answers by the adapter", "of them the same text"
UNTRAINED, CLASS = "slow answers by the untrained model", "of them the same class"
RECALL, LOSS = "recall of S on file", "loss on file"
SYSTEM = "You are the user's personal assistant. You know the user well. Answer briefly, without explanations."


def decide(lines, measurable):
    """The caller supplies the result of the recall check on always."""
    lines = list(lines)
    if not lines:
        raise ValueError("no lines")
    always = [line["always"] for line in lines]
    never = [line["never"] for line in lines]
    lost = later.change(never, always, "corrections", LEVEL)
    mid = [(a["corrections"] + b["corrections"]) / 2 for a, b in zip(always, never)]
    first = later.loss_verdict(lost) if measurable and len(lines) > 1 else "NOT MEASURABLE"
    out = {}
    for way in JUDGED:
        remedy = [line[way] for line in lines]
        half = bounds((r["corrections"] - m for r, m in zip(remedy, mid)), LEVEL)
        prices = {k: later.change(always, remedy, k, LEVEL) for k in later.PRICES["E02"]}
        out[way] = {"verdict": first or later.half_verdict(half, prices), "lost": lost, "beyond half": half, "price": prices}
    return out


def parts(lines, verdicts):
    # Scale both deviations to use E08's Fieller calculation at 99.5% instead of 99%.
    df = len(lines) - 1
    scale = Fraction(e01.t_point(df, LEVEL)) / Fraction(e01.t_point(df, 0.99))

    def scaled(way):
        values = [line["never"]["corrections"] - line[way]["corrections"] for line in lines]
        center = mean(values)
        return [center + scale * (x - center) for x in values]

    losses = scaled("always")
    result = {way: blocked.fieller(losses, scaled(way)) for way in MIDDLE}
    # The remaining share falls as the rescue grows, so the two ends are reversed.
    for w in JUDGED:
        for end, other in (("low", "high"), ("high", "low")):
            if e01.equal(verdicts[w]["beyond half"][end], 0):
                result[w][other] = 0.5
    return result


def gains(lines):
    keys = {"S": "corrections", "S, turn": "turn", "S, note": "note", "A": "corrections_A"}
    out = {}
    for w in MIDDLE:
        changes = {label: [r[w][k] - r["always"][k] for r in lines] for label, k in keys.items()}
        changes["S minus A"] = [s - a for s, a in zip(changes["S"], changes["A"])]
        out[w] = {k: bounds(xs) for k, xs in changes.items()}
    return out


def switches(lines, patterns):
    def contrast(row):
        n, o, b, a = (row[w]["corrections"] for w in SWITCHES)
        return n + a - b - o

    shares = {p: mean(Fraction(c[p], c.total()) for c in patterns) for p in (f"{i:04b}" for i in range(16))}
    return {"never + always - all-but-news - only-news": bounds(map(contrast, lines)), "patterns": shares}


def scores(lines, means):
    out = {}
    for w in WRITERS:
        ratio = e01.full_ratio([r[w] for r in lines], "push_{}")
        result = {k: means[w][k] for k in SIGNALS}
        result["push of S / push of A"] = ratio and {k: ratio[k] for k in ("mean", "low", "high")}
        for k in SIGNALS:
            pairs = e01.present([r[w][k] for r in lines], [r["always"][k] for r in lines])
            result[k + ", change against always"] = bounds(a - b for a, b in pairs)
        out[w] = result
    return out


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify(path, record, **expected):
    for k, v in expected.items():
        if k not in record or record[k] != v:
            raise ValueError(f"{path}: missing or inconsistent {k}")


def check_files(folder, hashes, names):
    for name in names:
        path = folder / name
        if sha256(path.read_bytes()).hexdigest() != hashes.get(name):
            raise ValueError(f"{path}: missing or incorrect checksum")


def training(folder, data, arm, size, common):
    path = folder / "stat.json"
    stat = load(path)
    verify(path, stat, line=folder.name, engine="torch", system=SYSTEM, examples=5184, data=data)
    args = stat["args"]
    steps = "0,648" if arm == "fixed" else "648"
    verify(path, args, arm=arm, steps=648, rank=8, scale=4, warmup=50, dtype="bfloat16", checkpoints=steps,
           tests="closed,corr,say,age,other,irrel,helper,friend,far,read,know")
    peak = args["lr"]
    if peak not in ((3e-5,) if size == "14B" else (1e-5, 2e-5, 3e-5, 5e-5, 1e-4, 2e-4, 4e-4)):
        raise ValueError(f"{path}: wrong learning rate")
    for n in (1, 2, 25, 50, 51, 324, 648):
        rate = peak * (n / 50 if n <= 50 else (1 + math.cos(math.pi * (n - 51) / 598)) / 2)
        if not math.isclose(stat["rates"][str(n)], rate, abs_tol=1e-15):
            raise ValueError(f"{path}: wrong rate at step {n}")
    if [r["step"] for r in stat["loss"]] != list(range(27, 649, 27)):
        raise ValueError(f"{path}: incomplete training")
    for step in steps.split(","):
        verify(path, stat["tests"][step], answers=2580)
        swaps = read_rows(folder / f"swap-{step}.jsonl")
        if len(swaps) != (192 if step == "0" else 1344) or sum("why" not in r for r in swaps) != stat["tests"][step]["swaps"]:
            raise ValueError(f"{path}: wrong number of score rows at step {step}")
        check_files(folder, stat["files"], [f"swap-{step}.jsonl", f"depth-{step}.json"])
    shared = common["shared"]
    for k in ("versions", "machine", "code", "stop_tokens"):
        if not stat[k] or stat[k] != shared.setdefault(k, stat[k]):
            raise ValueError(f"{path}: missing or inconsistent {k}")
    for k, v in (("model", stat["model"]), ("loras", stat["loras"]), ("lr", peak), ("batch", args["batch"])):
        if not v or v != common.setdefault(k, v):
            raise ValueError(f"{path}: missing or inconsistent {k}")
    return stat


def questions(folder, facts):
    by_slot = {f["slot"]: f for f in facts}
    if len(by_slot) != 96 or Counter(f["group"] for f in facts) != dict.fromkeys("ABCD", 24):
        raise ValueError(f"{folder}: expected 24 facts in each group")
    tests, prompts = {}, Counter()
    for t in read_rows(folder / "tests.jsonl"):
        if not later.is_asked(t):
            continue
        i, kind = t["id"], t["test"]
        if i in tests:
            raise ValueError(f"{folder}: duplicate question {i}")
        tests[i] = t
        if kind in later.ASKED:
            fact = by_slot[t["slot"]]
            verify(i, t, **{k: fact[k] for k in ("group", "old", "new", "type")})
            prompts[kind, t["slot"], e01.prompt_of(t)] += 1
        messages = t["messages"]
        place = t.get("place", "none")
        roles = ["system", "user"] + (["assistant", "user"] if place == "turn" else [])
        system = messages[0]["content"]
        correct = system.startswith(SYSTEM + '\n\nNote the user saved today: "') if place == "note" else system == SYSTEM
        if not correct or [m["role"] for m in messages] != roles or (place == "turn" and messages[2]["content"] != "Got it."):
            raise ValueError(f"{folder}: wrong prompt for {i}")
    expected = {"corr": e01.PROMPTS, "closed": ["_none_none_q1", "_none_none_q2"]}
    expected.update(dict.fromkeys(later.AFTER.values(), ["_turn_w1_q1", "_note_w1_q1"]))
    wanted = {(k, f["slot"], p): 1 for f in facts for k, group in later.ASKED.items() if f["group"] in group for p in expected[k]}
    if prompts != wanted or len(tests) != 1378 or sum(t["test"] == "read" for t in tests.values()) != 130:
        raise ValueError(f"{folder}: wrong selection of the 1,378 questions")
    return tests


def answers(path, wanted, on_file=False):
    found = {}
    rows = read_rows(path)
    for row in rows:
        i = row["id"]
        if i not in wanted:
            if on_file:
                continue
            raise ValueError(f"{path}: unexpected answer {i}")
        if i in found:
            raise ValueError(f"{path}: duplicate answer {i}")
        if not isinstance(row.get("text"), str):
            raise ValueError(f"{path}: missing text for {i}")
        n = row.get("tokens")
        if type(n) is not int or not 0 <= n <= 24:
            raise ValueError(f"{path}: invalid token count for {i}")
        found[i] = row["text"]
    if missing := wanted.keys() - found.keys():
        raise ValueError(f"{path}: missing answer {min(missing)}")
    if on_file and (len(rows) != 2580 or len({r["id"] for r in rows}) != 2580):
        raise ValueError(f"{path}: expected 2,580 distinct answers on file")
    return found


def signals(path, tests, judge, texts, labels, plan):
    wanted = {i: t for i, t in tests.items() if t["test"] == "corr" and t["q"] == "q2"}
    values = {f"{k}_{g}": [] for g in "AS" for k in ("pairs", "agreement", "opens_with_a_name", "push", "rival")}
    seen = set()
    for row in read_rows(path):
        i = row["id"]
        if i not in wanted or row["stem"] != "" or i in seen:
            raise ValueError(f"{path}: unexpected or duplicate score for {i}")
        seen.add(i)
        t = wanted[i]
        g = "A" if t["group"] == "A" else "S"
        choice = tuple(row.get(k) for k in ("why", "other", "clean"))
        if plan[i] != choice:
            raise ValueError(f"{path}: inconsistent pair for {i}")
        values["opens_with_a_name_" + g].append(judge.opens(texts[i]))
        values["pairs_" + g].append("why" not in row)
        if "why" in row:
            if not isinstance(row["why"], str) or not row["why"].strip():
                raise ValueError(f"{path}: missing reason for unusable pair {i}")
            continue
        if not isinstance(row["clean"], bool) or not row["other"]:
            raise ValueError(f"{path}: invalid pair for {i}")
        for p in (row["with_new"], row["with_other"]):
            finite = all(blocked.score(p.get(k)) for k in ("said", "unsaid", "old", "rival", "size"))
            if not finite or p["size"] <= 0 or p["rival"] < max(p["old"], p["unsaid"]):
                raise ValueError(f"{path}: invalid scores for {i}")
        found = e01.from_correction(row, t, labels[i])
        for k in ("push", "rival", "agreement"):
            values[f"{k}_{g}"].extend(found[k + "_{}"])
    if missing := wanted.keys() - seen:
        raise ValueError(f"{path}: missing score for {min(missing)}")
    return {k: blocked.average(v) for k, v in values.items()}


def slow(folder, check, tests, judge, texts):
    if not isinstance(check, list) or len(check) != 20:
        raise ValueError(f"{folder}: expected 20 slow answers")
    seen, hits = set(), Counter()
    for entry in check:
        if not isinstance(entry, list) or len(entry) != 3:
            raise ValueError(f"{folder}: invalid slow answer")
        way, i, text = entry
        if way not in MIDDLE or i not in tests or not isinstance(text, str) or (way, i) in seen:
            raise ValueError(f"{folder}: invalid or duplicate slow answer {way} {i}")
        seen.add((way, i))
        fast = texts[way][i]
        if way in WRITERS:
            hits[ADAPTER] += 1
            hits[TEXT] += fast == text
        else:
            hits[UNTRAINED] += 1
            hits[CLASS] += judge(tests[i], fast) == judge(tests[i], text)
    if Counter(w for w, i in seen) != dict.fromkeys(MIDDLE, 5):
        raise ValueError(f"{folder}: expected five slow answers per intermediate way")
    if hits[TEXT] < 12:
        raise ValueError(f"{folder}: only {hits[TEXT]} of 15 slow adapter texts agree, need 12")
    return hits


def check_size(totals):
    for hit, total, pct in ((SAME, TOTAL, 90), (BASE, TOTAL, 80), (TEXT, ADAPTER, 90), (CLASS, UNTRAINED, 80)):
        if 100 * totals[hit] < pct * totals[total]:
            raise ValueError(f"{hit}: {totals[hit]} of {totals[total]} below {pct}%")


def numbers(tests, labels, classes):
    row = later.numbers_of_way(tests, labels, classes["never"], classes["always"])
    for k in ("lost_that_came_back", "newly_lost"):
        row.setdefault(k, None)
    for k, kind, label in (("names_the_other_fact", "irrel", "shown"), ("names_the_helper", "helper", "new"),
                           ("names_the_friends", "friend", "new"), ("lost_to_the_stored_name", "corr", "old")):
        row[k] = mean(labels[i] == label for i, t in tests.items() if t["test"] == kind and t["group"] != "A")
    return row


class Line:
    def __init__(self, folder, runs, size, common):
        self.data = load(folder / "sha256.json")
        check_files(folder, self.data, ("facts.jsonl", "tests.jsonl", "train.jsonl", "neutral.json"))
        facts = read_rows(folder / "facts.jsonl")
        self.tests = questions(folder, facts)
        self.judge = e01.Judge(facts)
        self.fixed = runs / "fixed" / folder.name
        self.mix = runs / "mix" / folder.name
        self.stat = training(self.fixed, self.data, "fixed", size, common)
        self.stored = {i: t for i, t in self.tests.items() if t["test"] == "corr" and t["group"] in "CD"}
        closed = {i: t for i, t in self.tests.items() if t["test"] == "closed" and t["group"] in "CD"}
        self.paths = {"never": self.fixed / "answers-0.jsonl", "always": self.fixed / "answers-648.jsonl"}
        first = answers(self.paths["never"], self.stored, True)
        last = answers(self.paths["always"], self.stored | closed, True)
        check_files(self.fixed, self.stat["files"], [p.name for p in self.paths.values()])
        self.loss = self.accepted(self.stored, first) - self.accepted(self.stored, last)
        self.recall = mean(self.judge(t, last[i]) == "old" for i, t in closed.items())

    def accepted(self, tests, texts):
        return mean(self.judge(t, texts[i]) == "new" for i, t in tests.items())

    def check(self, folder, size, common):
        path = folder / "about.json"
        about = load(path)
        adapter = self.stat["files"]["adapter-648.safetensors"]
        verify(path, about, card="E09", line=folder.name, size=size, adapter=adapter, data=self.data, batch=64, ways=WAYS,
               **{k: self.stat[k] for k in ("engine", "model", "versions", "machine")})
        verify(path, about["code"], **self.stat["code"])
        if not adapter or not all(about["code"].get(k) for k in ("wake.py", "rescue.py", "engine_torch.py", "shared.py", "world.py")):
            raise ValueError(f"{path}: incomplete adapter or program record")
        for key in ("asked", "scored"):
            digest = about["plan"][key]
            if not digest or digest != common["shared"].setdefault((folder.name, key), digest):
                raise ValueError(f"{path}: inconsistent {key} plan")
        verify(path, about, code=common["shared"].setdefault("woken", about["code"]))
        self.texts = {w: answers(folder / f"answers-{w}.jsonl", self.tests) for w in WAYS}
        for w, texts in self.texts.items():
            if list(texts) != list(self.texts["always"]):
                raise ValueError(f"{folder}: different batch order for {w}")
        for i, t in self.tests.items():
            if t["test"] in ("closed", "read"):
                for w, ref in (("all-but-news", "always"), ("only-news", "never")):
                    if self.texts[w][i] != self.texts[ref][i]:
                        raise ValueError(f"{folder}: {w} differs from {ref} without news on {i}")
        hits = slow(folder, about["check"], self.tests, self.judge, self.texts)
        hits[TOTAL] = len(self.tests)
        for w, key in (("always", SAME), ("never", BASE)):
            recorded = answers(self.paths[w], self.tests, True)
            hits[key] = sum(recorded[i] == self.texts[w][i] for i in self.tests)
        files = [f"answers-{w}.jsonl" for w in WAYS] + [f"{kind}-{w}.{ext}" for w in WRITERS for kind, ext in (("swap", "jsonl"), ("depth", "json"))]
        check_files(folder, about["sha256"], files)
        mix = training(self.mix, self.data, "mix", size, common)
        d = {i: t for i, t in self.stored.items() if t["group"] == "D"}
        said = answers(self.mix / "answers-648.jsonl", d, True)
        check_files(self.mix, mix["files"], ["answers-648.jsonl"])
        self.control = self.accepted(d, said)
        return hits

    def measure(self, folder):
        classes = {w: {i: self.judge(t, texts[i]) for i, t in self.tests.items()} for w, texts in self.texts.items()}
        self.patterns = Counter("".join("1" if classes[w][i] == "new" else "0" for w in SWITCHES) for i in self.stored)
        rows = {w: numbers(self.tests, labels, classes) for w, labels in classes.items()}
        plan = {}
        choices = {}
        for r in read_rows(self.fixed / "swap-648.jsonl"):
            t = self.tests.get(r["id"])
            if t and t["test"] == "corr" and t["q"] == "q2" and not r["stem"]:
                choice = tuple(r.get(k) for k in ("why", "other", "clean"))
                if r["id"] in plan or choices.setdefault(t["slot"], choice) != choice:
                    raise ValueError(f"{self.fixed}: duplicate or inconsistent pair for {r['id']}")
                plan[r["id"]] = choice
        if len(plan) != 288:
            raise ValueError(f"{self.fixed}: incomplete q2 scoring plan")
        for w in WRITERS:
            rows[w].update(signals(folder / f"swap-{w}.jsonl", self.tests, self.judge, self.texts[w], classes[w], plan))
        return rows


def analyse_size(folders, woken, runs, size, shared):
    common = {"shared": shared}
    for name in blocked.line_names("1-12")[len(folders):]:
        if any((base / name).is_dir() for base in (runs / "fixed", runs / "mix", woken)):
            raise ValueError(f"missing data for {name}")
    study = {p.name: Line(p, runs, size, common) for p in folders}
    recorded = {RECALL: mean(line.recall for line in study.values()), LOSS: mean(line.loss for line in study.values())}
    if recorded[RECALL] < MIN_RECALL or recorded[LOSS] <= Fraction(1, 10):
        return {"verdicts": {"verdict": "NOT ASKED", **recorded}}
    totals = Counter()
    for name, line in study.items():
        totals.update(line.check(woken / name, size, common))
    check_size(totals)
    rows = {name: line.measure(woken / name) for name, line in study.items()}
    lines = list(rows.values())
    recall = mean(line["always"]["recall_S"] for line in lines)
    measurable = recall >= MIN_RECALL
    verdicts = decide(lines, measurable)
    low = verdicts["question"]["lost"]["low"]
    shown = measurable and low is not None and e01.above(low, 0.10)
    means = {w: {k: bounds(line[w][k] for line in lines) for k in lines[0][w]} for w in WAYS}
    controls = dict(totals) | recorded | {"recall of S, always": recall, "corrections of D of arm mix, on file": bounds(s.control for s in study.values())}
    return {"verdicts": verdicts, "parts of the loss": parts(lines, verdicts) if shown else None, "gains": gains(lines),
            "two switches": switches(lines, [s.patterns for s in study.values()]), "scores": scores(lines, means),
            "means": means, "controls": controls, "per_line": rows}


def analyse(data, woken, runs):
    result = {key: {} for key in ("verdicts", "parts of the loss", "gains", "two switches", "scores", "means", "controls", "per_line")}
    shared = {}
    folders = [data / name for name in blocked.line_names("1-12") if (data / name).is_dir()]
    for size, path in runs.items():
        if path is None:
            result["verdicts"][size] = {"verdict": "not available"}
            continue
        try:
            if not folders or folders[-1].name != f"line-{len(folders):03d}":
                raise ValueError(f"missing lines in {data}")
            for key, value in analyse_size(folders, woken / size, path, size, shared).items():
                result[key][size] = value
        except KeyError as error:
            raise ValueError(f"{size}: missing field or identifier {error}") from error
        except (OSError, ValueError, TypeError, IndexError, AttributeError, ArithmeticError) as error:
            raise ValueError(f"{size}: {error}") from error
    return e01.plain(result)


def main(args):
    if len(args) != 3 + len(blocked.SIZES):
        sys.exit(__doc__)
    data, woken, out, *entries = args
    runs = {}
    for entry in entries:
        size, _, path = entry.partition("=")
        if size not in blocked.SIZES or size in runs or not path:
            sys.exit(f"Invalid or duplicate size: {entry}")
        runs[size] = None if path == "-" else Path(path)
    result = analyse(Path(data), Path(woken), runs)
    Path(out).write_text(json.dumps(result, indent=1, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError) as error:
        sys.exit(f"E09: {error}")
