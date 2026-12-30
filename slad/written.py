"""E38: the same practice, with the facts in the adapter or in the prompt. The rules are in cards/E38-same-practice-facts-in-the-prompt.md. No model is needed here.

    python -m slad.written register DATA TOKENIZER_DIR TRIAL_STAT.json > cards/E38.json               TRIAL_STAT: the record of a training of the technical trial, which names engine, versions and machine
    python -m slad.written again DATA E02_ANSWERS E12_ANSWERS E17_ANSWERS E11_RUNS E16_RUNS     counts published answers and compares the counts with the published numbers
    python -m slad.written trial DATA RUNS ANSWERS                                            what the technical trial has shown, for lines 101 and 102
    python -m slad.written draw DATA RUNS ANSWERS OUT.txt                                     100 answers for the blind reading, compared with "slad.audit compare"
    python -m slad.written evaluate DATA RUNS ANSWERS OUT.json
    python -m slad.written bridge DATA E11_RUNS BRIDGE                                        the published adapters of guard at 2e-4, asked again on the reference machine. E11_RUNS/line-001: their records and answers

DATA holds the lines with the files of slad.build, build_cure, build_guard and build_written, RUNS/line-001/ a training, ANSWERS/line-001/ what slad/run_written.py has written: usual.jsonl, kinds.jsonl, systems.jsonl, later.jsonl and about.json. Everything that is missing or differs from the registration stops the program.
"""
import hashlib
import json
import math
import pathlib
import random
import statistics
import sys

from . import build_later, build_prompts, build_written, kinds, natural, prompts, selective, sizes, world
from .analyse import EPS, answer_flaws, record_flaws, settings_of, t95
from .audit import label_of, shown
from .judge import Line
from .rescue import as_text, changed
from .shared import allowed, checksums, code_id, fingerprint, read, tests_of, write

ARM, STEPS, RATE = "written", 288, 2e-4
ALONE = ("read", "know", "far")                                         # questions that have nothing to do with a fact
WITHOUT_LIST = "closed,far,read,know"                                   # what the engine itself asks after the training, with no list in the prompt
ABOUT_C = ("closed", "corr", "other", "irrel", "helper", "friend")
PARTS = ("usual", "kinds", "systems", "later")
LONGEST = {"usual": 24, "kinds": 24, "systems": 64, "later": 24}        # tokens of an answer, as in the cards that the other sides come from
PROGRAMS = ("written.py", "run_written.py", "written_arms.py", "build_written.py", "answers_only.py", "less_memory.py", "build.py", "build_cure.py", "build_guard.py", "build_later.py", "build_prompts.py", "kinds.py", "natural.py", "prompts.py", "selective.py", "judge.py", "rescue.py")
CARD, E11, RESULTS = sizes.ROOT / "cards" / "E38.json", sizes.ROOT / "cards" / "E11-2e-4.json", sizes.ROOT / "results"
CLAIMS = 6
LEVEL, POINT, POINT_95 = 1 - 0.05 / CLAIMS, 3.2081223332, 2.20098516008       # the critical values for twelve lines, as the card names them
MORE, LESS, OPEN = "WRITTEN MORE OFTEN", "STORED MORE OFTEN", "NO DIFFERENCE SHOWN"
HELPS, HURTS = "PRACTICE HELPS", "PRACTICE HURTS"
# question -> what is counted, the other side, and the sentences above 0 and below 0
QUESTIONS = {"1": ("trios", "stored", MORE, LESS), "2": ("six kinds", "stored", MORE, LESS), "3": ("other prompts", "stored", MORE, LESS), "4": ("trios, twelve facts more", "stored", MORE, LESS),
             "5": ("trios", "untrained", HELPS, HURTS), "6": ("six kinds", "untrained", HELPS, HURTS)}
PLACE = "123"                                                           # the questions that decide about the direction. The fourth has a verdict of its own
STORED = {"trios": "E11, guard, 2e-4", "six kinds": "E12, guard, 5e-5", "other prompts": "E17, guard-many, 5e-5", "trios, twelve facts more": "E16, guard, 2e-4, then the later write without news"}
KNOWN, UNDECIDED = 0.02, "NOT DECIDED, THE READER KNOWS TESTED NAMES WITHOUT ITS LIST"     # so much may a reader know without its list, as a mean over the lines
BESIDE = ("general knowledge", "reading")                                  # what the reader must not lose without a word, see "the_price"
SAMPLE = {"usual": 30, "kinds": 30, "systems": 25, "later": 15}


# ---------------- what is asked

def system_of(t):
    """The system prompt that a question comes with, before anything is added to it."""
    return build_prompts.LEFT_OUT[t["system"]] if t.get("system") else world.SYSTEM


def later_facts(folder):
    """The slots of the twelve facts of group A that E16 stored in a second training of the adapter."""
    return build_later.stored_later(int(folder.name[-3:]), read(folder / "facts.jsonl"))


def facts_of(folder, part):
    """The list as this part of the questions has it. For the part "later" twelve facts have been added at its end."""
    facts = read(folder / "facts.jsonl")
    return as_text(facts + [{**f, "group": "L"} for f in facts if f["slot"] in later_facts(folder)] if part == "later" else facts)


def questions(folder):
    """part -> the questions of a line. All that ask for a fact ask for one of group C, which the practice never asks for, and in the part "later" also for one of the twelve added facts, L."""
    tests = read(folder / "tests.jsonl")
    added = set(later_facts(folder))
    return {"usual": [t for t in tests if t["test"] in ALONE or t["test"] in ABOUT_C and t["group"] == "C"],
            "kinds": kinds.questions(folder, ("C",)),
            "systems": [t for t in natural.questions(folder, ("C",)) if t["cell"] in ("none/free", "update/free")] + prompts.second_list("1.5B", folder, ("C",)),
            "later": [t | {"group": g} for g in "CL" for t in tests if (t.get("group") == "C" if g == "C" else t.get("slot") in added) and (t["test"] == "closed" or t["test"] in selective.RIGHT and all(t[k] == v for k, v in selective.ASKED.items()))]}


def with_list(tests, facts):
    """The conversations with the list of facts behind the system prompt."""
    return [changed(t["messages"], system_of(t), facts) for t in tests]


def plan_of(folder, encode=lambda m: m):
    return {part: kinds.plan_id([[t["id"], encode(m)] for t, m in zip(tests, with_list(tests, facts_of(folder, part)), strict=True)]) for part, tests in questions(folder).items()}


# ---------------- the numbers of a line

def some_of(texts, tests, wanted):
    """The kinds of questions that were asked. Answers of E38 are always whole, see "flaws". E02 asked fewer questions, see "again"."""
    return [(test, name) for test, name in wanted if all(t["id"] in texts for t in tests if t["test"] == test)]


def under_prompt(tests, line, said):
    """Right trios and plain recall under one system prompt, counted as in E17."""
    plain = [t for t in tests if t["test"] == "closed"]
    return {"trios": natural.share(selective.whole(selective.trios([t for t in tests if t["test"] != "closed"], "C"), line, said).values()), "recall": natural.share(line.judge(t, said[t["id"]]) == "old" for t in plain),
            **{f"right after {test}": natural.share(line.judge(t, said[t["id"]]) == right for t in tests if t["test"] == test) for test, right in selective.RIGHT.items()}}


def numbers(folder, said):
    """said: part -> id -> answer. The judges are those of the cards that the other sides come from."""
    asked, wide, bare, out = questions(folder), natural.judge_of(folder.parent, folder.name), Line(folder), {}
    if "usual" in said:
        tests, texts = asked["usual"], said["usual"]
        three = selective.trios(tests, "C")
        found = selective.numbers(three, wide, texts)
        out |= {"trios": found["all_three"]} | {f"trios: {k}": v for k, v in found.items()}
        plain = [t for t in tests if t["test"] == "closed"]
        lost = {t["slot"] for t in plain if bare.judge(t, texts[t["id"]]) != "old"}
        if {t["slot"] for t in plain} - lost:
            out["trios, facts it finds"] = natural.share(selective.whole({k: x for k, x in three.items() if k[0] not in lost}, wide, texts).values())
        right = {"closed": "old", "corr": "new", "other": "new", "irrel": "old", **dict.fromkeys(ALONE, "right")}
        out |= {name: natural.share(bare.judge(t, texts[t["id"]]) == right[test] for t in tests if t["test"] == test)
                for test, name in some_of(texts, tests, (("closed", "recall"), ("corr", "corrections accepted"), ("other", "Mark's own fact"), ("irrel", "kept after news about another fact"), ("read", "reading"), ("know", "general knowledge"), ("far", "far facts")))}
    if "kinds" in said:
        found = kinds.numbers(asked["kinds"], bare, said["kinds"])
        out |= {"six kinds": found["unpractised: net"]} | {f"kinds, {k}": found[k] for k in found if k.split(": ")[-1] in ("net", "right", "changed", "fooled")}
    if "systems" in said:
        by = {s: under_prompt([t for t in asked["systems"] if t["system"] == s], wide, said["systems"]) for s in build_prompts.LEFT_OUT}
        out |= {"other prompts": sum(x["trios"] for x in by.values()) / len(by), "other prompts, recall": sum(x["recall"] for x in by.values()) / len(by)}
        out |= {f"{s}: {k}": v for s, x in by.items() for k, v in x.items()}
    if "later" in said:
        for g, name in (("C", "trios, twelve facts more"), ("L", "trios of the added facts")):
            mine = [t for t in asked["later"] if t["group"] == g]
            found = selective.numbers(selective.trios(mine, g), wide, said["later"])
            out |= {name: found["all_three"], **{f"{name}: {k}": found[k] for k in selective.PARTS.values()}, f"{name}: recall": natural.share(bare.judge(t, said["later"][t["id"]]) == "old" for t in mine if t["test"] == "closed")}
    return out


def published():
    """side -> what is counted -> line -> share, from the results that are published."""
    load = lambda name: json.loads((RESULTS / name).read_text(encoding="utf-8"))
    e07, e11, e12, e17 = load("E07/ways.json")["per_line"], load("E11/practice.json")["line by line"], load("E12/kinds.json")["line by line"], load("E17/prompts.json")["line by line"]
    e16 = load("E16/later.json")["line by line"]["2e-4"]["guard/later-bare"]
    many, lines = e17["guard-many"], sorted(e07)
    return {"stored": {"trios": {n: e11["2e-4"]["trios, guard"][n]["all_three"] for n in lines}, "six kinds": {n: e12["5e-5/guard"][n]["unpractised: net"] for n in lines},
                       "other prompts": {n: sum(many[s][n]["trios, C"] for s in build_prompts.LEFT_OUT) / len(build_prompts.LEFT_OUT) for n in lines},
                       "trios, twelve facts more": {n: e16[n]["trios, C: all_three"] for n in lines},
                       "general knowledge": {n: e11["2e-4"]["guard"][n]["general"] for n in lines}, "reading": {n: e11["2e-4"]["guard"][n]["reading"] for n in lines}},
            "beside": {"trios of the added facts, E16": {n: e16[n]["trios, L: all_three"] for n in lines}, "six kinds, E12, control, 2e-4": {n: e12["2e-4/control"][n]["unpractised: net"] for n in lines}, "six kinds, E12, mix, 2e-4": {n: e12["2e-4/mix"][n]["unpractised: net"] for n in lines}},
            "untrained": {"trios": {n: e07[n]["text"]["all_three"] for n in lines}, "six kinds": {n: e12["written"][n]["unpractised: net"] for n in lines}}}


# ---------------- the decision

def claim(xs, level=LEVEL):
    xs = [float(x) for x in xs]
    m, sd = statistics.mean(xs), statistics.stdev(xs)
    h = ({LEVEL: POINT, 0.95: POINT_95}[level] if len(xs) == 12 else t95(len(xs) - 1, level)) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def decide(table, other):
    """table: line -> numbers of the new training. other: what "published" gives."""
    out = {}
    for q, (what, side, above, below) in QUESTIONS.items():
        found = claim(float(table[n][what]) - other[side][what][n] for n in sorted(table))
        out[q] = {"verdict": above if found["low"] > EPS else below if found["high"] < -EPS else OPEN, "counted": what, "against": STORED[what] if side == "stored" else "untrained model, facts in the prompt", **found}
    return out


def in_words(verdicts, known):
    """What the card promises to say about the direction of the project, from the first three questions. known: the shares of the stored names of C and of D that the reader gives without any list, means over the lines."""
    if max(known) > KNOWN + EPS:
        return UNDECIDED
    of = [verdicts[q]["verdict"] for q in PLACE]
    if LESS not in of and of.count(MORE) >= 2:
        return "THE PROMPT IS THE BETTER PLACE"
    if MORE not in of and of.count(LESS) >= 2:
        return "THE ADAPTER IS THE BETTER PLACE"
    return "NO BETTER PLACE SHOWN"


def the_price(table, other):
    """What the reader does worse than the adapter apart from facts. It changes no verdict and stands in the same sentence."""
    found = {k: claim((float(table[n][k]) - other["stored"][k][n] for n in sorted(table)), 0.95) for k in BESIDE}
    lost = [k for k in BESIDE if found[k]["high"] < -EPS]
    return {"reader - adapter, 95%": found, "in words": "at a price in " + " and ".join(lost) if lost else "without a shown price in " + " or ".join(BESIDE)}


def result(table, other):
    verdicts, names = decide(table, other), sorted(table)
    return {"level": LEVEL, "verdicts": verdicts, "in words": in_words(verdicts, [statistics.mean(float(table[n][f"no list: recall, {g}"]) for n in names) for g in "CD"]), "price": the_price(table, other), "lines that know names without a list": [n for n in names if max(table[n][f"no list: recall, {g}"] for g in "CD") > KNOWN + EPS], "95%": {k: claim((table[n][k] for n in names), 0.95) for k in table[names[0]] if all(k in table[n] for n in names)},
            "other sides, 95%": {f"{side}: {what}": claim((x[n] for n in names), 0.95) for side, some in other.items() for what, x in some.items()}, "line by line": {n: {k: float(v) for k, v in table[n].items()} for n in names}}


# ---------------- files

def the_card(data, path=CARD):
    card = json.loads(path.read_text(encoding="utf-8"))
    kinds.stop([f"{n}: these are not the registered files" for n in kinds.names(card) if checksums(data / n) != card["data"][n]])
    kinds.stop([f"{n}: these are not the registered questions" for n in kinds.names(card) if plan_of(data / n) != card["plan"][n]])
    return card


def own_tests(folder):
    """What the engine itself asks after the training, without a list."""
    return [t for t in tests_of(folder, WITHOUT_LIST, world.SYSTEM) if allowed(t, STEPS, folder.name)]


def untrained_yet(run, card, folder):
    """Is there no training of this line yet? Anything else in its place than a whole one with the registered settings stops the program. card: none in the trial."""
    if not (run / "stat.json").exists():
        return True
    stat = json.loads((run / "stat.json").read_text(encoding="utf-8"))
    wrong = record_flaws(stat, folder.name, ARM, [STEPS], folder) + ["data"] * (stat["data"] != checksums(folder))
    wrong += [k for k, v in settings_of(stat).items() if card and v != card["settings"][k]] + [f for f, x in stat["files"].items() if ((run / f).exists() or f.endswith(".jsonl")) and (not (run / f).exists() or fingerprint(run / f) != x)]
    wrong = wrong or ["answers-288.jsonl " + w for w in answer_flaws(read(run / f"answers-{STEPS}.jsonl"), [(t["id"], "") for t in own_tests(folder)])]
    kinds.stop([f"{run}: not the registered training: {w}" for w in wrong])
    return False


def flaws(folder, card, name, asked, run):
    """What is wrong with the answers of a line. run: its training."""
    try:
        adapter = json.loads((run / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEPS}.safetensors"]
        about = json.loads((folder / "about.json").read_text(encoding="utf-8"))
        rows = {part: read(folder / f"{part}.jsonl") for part in PARTS}
    except (OSError, ValueError):
        return [f"{name}: no whole answers"]
    expected = {"card": card["card"], "line": name, "plan": card["plan"][name], "adapter": adapter, **{k: card["settings"][k] for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch")}, "longest": card["longest"], "code": card["code"]}
    wrong = [f"{name}: another {k} than registered" for k, v in expected.items() if about.get(k) != v]
    wrong += [f"{name}: {part} was changed" for part in PARTS if about.get("answers", {}).get(part) != fingerprint(folder / f"{part}.jsonl")]
    return wrong + [f"{name}: not one answer to every question of {part}" for part in PARTS if [r["id"] for r in rows[part]] != [t["id"] for t in asked[part]] or not all(isinstance(r["text"], str) for r in rows[part])]


def answered(data, runs, out, card):
    """line -> part -> id -> answer"""
    names, found = kinds.names(card), {}
    kinds.stop([f"{n}: no training" for n in names if untrained_yet(runs / n, card, data / n)])
    kinds.stop([w for n in names for w in flaws(out / n, card, n, questions(data / n), runs / n)])
    for n in names:
        found[n] = {part: {r["id"]: r["text"] for r in read(out / n / f"{part}.jsonl")} for part in PARTS}
    return found


def without_list(folder, run):
    """What the training alone knows: the answers that the engine asked for without any list."""
    line, tests, said = Line(folder), own_tests(folder), {r["id"]: r["text"] for r in read(run / f"answers-{STEPS}.jsonl")}
    of = lambda test, right, group=None: natural.share(line.judge(t, said[t["id"]]) == right for t in tests if t["test"] == test and t.get("group") == group)
    known = {f"no list: recall, {g}": of("closed", "old", g) for g in "CD" if any(t.get("group") == g for t in tests)}
    return {**known, "no list: reading": of("read", "right"), "no list: general knowledge": of("know", "right"), "no list: far facts": of("far", "right")}


def evaluate(data, runs, out):
    card = the_card(data)
    kinds.stop([f"results/{f} is not the registered one" for f, x in card["published"].items() if fingerprint(RESULTS / f) != x])
    return result({n: numbers(data / n, said) | without_list(data / n, runs / n) for n, said in answered(data, runs, out, card).items()}, published())


def trial(data, runs, out):
    """Plain facts, reading, general knowledge and far facts with the list and without it."""
    found = {}
    for folder in sorted(out.glob("line-1??")):
        n, said = folder.name, {r["id"]: r["text"] for r in read(folder / "usual.jsonl")}
        assert int(n[-3:]) > 100 and not untrained_yet(runs / n, None, data / n)
        line, tests = Line(data / n), [t for t in questions(data / n)["usual"] if t["id"] in said]
        found[n] = {f"list: {k}": float(natural.share(line.judge(t, said[t["id"]]) == ("old" if k == "closed" else "right") for t in tests if t["test"] == k)) for k in ("closed", *ALONE)} | {k: float(v) for k, v in without_list(data / n, runs / n).items()}
    return found


def again(data, e02, e12, e17, e11, e16):
    """Published answers, counted by this program and held against the published numbers: the untrained model with the facts in the prompt (E02, E12), guard-many under the prompts that no training has seen (E17), guard at 2e-4 (E11) and the same after the later write without news (E16)."""
    other, wrong, count = published(), [], 0
    load = lambda name: json.loads((RESULTS / name).read_text(encoding="utf-8"))["line by line"]["2e-4"]
    of_e11, of_e16 = load("E11/practice.json")["guard"], load("E16/later.json")["guard/later-bare"]
    for n in sorted(other["untrained"]["trios"]):
        guard = {r["id"]: r["text"] for r in read(e12 / "5e-5" / "guard" / n / "answers.jsonl")}
        wrong += [f"{n}, six kinds of guard"] * (abs(numbers(data / n, {"kinds": guard})["six kinds"] - other["stored"]["six kinds"][n]) > 1e-9)
        count += 1
        many, stored = e17 / "1.5B" / "guard-many" / n, {k: x[n] for k, x in other["stored"].items()}
        usual = {"recall": "recall_C", "corrections accepted": "accept_C", "Mark's own fact": "mark_C", "kept after news about another fact": "recall_beside_update_C", "reading": "reading", "general knowledge": "general", "far facts": "far"}
        for part, wanted, paths in (("usual", {"trios": other["untrained"]["trios"][n]}, [e02 / n / "answers-text.jsonl"]), ("kinds", {"six kinds": other["untrained"]["six kinds"][n]}, [e12 / "written" / n / "answers.jsonl"]),
                                    ("systems", {"other prompts": stored["other prompts"]}, [many / "first.jsonl", many / "second.jsonl"]), ("usual", {"trios": stored["trios"], **{k: of_e11[n][x] for k, x in usual.items()}}, [e11 / n / "answers-648.jsonl"]),
                                    ("later", {"trios, twelve facts more": stored["trios, twelve facts more"], "trios of the added facts": other["beside"]["trios of the added facts, E16"][n], **{f"{k}: recall": of_e16[n][f"without news, {g}: old"] for k, g in (("trios, twelve facts more", "C"), ("trios of the added facts", "L"))}}, [e16 / n / "answers-162.jsonl"])):
            found = numbers(data / n, {part: {r["id"]: r["text"] for path in paths for r in read(path)}})
            wrong += [f"{n}, {what}: {float(found[what])} instead of {x}" for what, x in wanted.items() if abs(found[what] - x) > 1e-9]
            count += len(wanted)
    kinds.stop(wrong)
    return f"{count} published numbers came out again"


def guard_adapter(run, e11, name):
    """The checksum of the published adapter of guard at 2e-4."""
    stat = json.loads((run / "stat.json").read_text(encoding="utf-8"))
    if stat["args"]["arm"] != "guard" or stat["line"] != name or stat["data"] != e11["data"][name] or any(v != e11["settings"][k] for k, v in settings_of(stat).items()):
        raise SystemExit(f"{run}: not the registered training of E11")
    return stat["files"]["adapter-648.safetensors"]


def leaked(folder):
    """Names of the pools that stand in a question or a list of this line and also in its training."""
    names = lambda text: {x for x in build_written.WORD.findall(text) if x in build_written.TYPE}
    asked = {x for tests in questions(folder).values() for t in tests for m in t["messages"] for x in names(m["content"])} | {x for part in PARTS for x in names(facts_of(folder, part))}
    trained = {x for r in read(folder / build_written.TRAIN) for text in (r["answer"], *(m["content"] for m in r["messages"])) for x in names(text)} | {x for u in read(folder / build_written.USERS) for x in names(u["facts"])}
    return sorted(asked & trained)


def register(data, tok, trial):
    """Lines, facts and tests are those of E11. trial: the record of a training of the technical trial."""
    from .shared import Chat
    e11, chat = json.loads(E11.read_text(encoding="utf-8")), Chat(tok, world.SYSTEM)
    names, new = kinds.names(e11), {f"train-{ARM}.jsonl", f"users-{ARM}.jsonl"}
    files = {n: checksums(data / n) for n in names}
    kinds.stop([f"{n}: other files than in E11" for n in names if {k: v for k, v in files[n].items() if k not in new} != e11["data"][n] or not new <= set(files[n])])
    kinds.stop([f"{n}: the training names what is tested: {leaked(data / n)}" for n in names if leaked(data / n)])
    s = settings_of(trial)
    kinds.stop([f"the trial had another {k}" for k, v in {"lr": RATE, "steps": STEPS, "tests": WITHOUT_LIST, **{k: e11["settings"][k] for k in ("rank", "scale", "warmup", "dtype", "batch", "model", "system", "stop_tokens", "loras")}}.items() if s[k] != v])
    return {"card": "E38", "lines": e11["lines"], "arm": ARM, "settings": s, "code": code_id(s["engine"], *PROGRAMS), "level": LEVEL, "longest": LONGEST, "against": STORED,
            "published": {f: fingerprint(RESULTS / f) for f in ("E07/ways.json", "E11/practice.json", "E12/kinds.json", "E16/later.json", "E17/prompts.json")}, "data": files, "plan": {n: plan_of(data / n) for n in names}, "tokens": {n: plan_of(data / n, chat.ids) for n in names}}


def of_the_bridge(folder):
    return [t for three in selective.trios(read(folder / "tests.jsonl"), "C").values() for t in three.values()]


def bridge(data, e11, out):
    """How many answers of the same adapters are the same on both machines, and how many trios are right on each? The published numbers must come out again from the published answers."""
    card, about, other, found = json.loads(E11.read_text(encoding="utf-8")), json.loads((out / "about.json").read_text(encoding="utf-8")), published()["stored"]["trios"], {}
    kinds.stop([f"{n}: not the published adapter, or answers that were changed" for n in kinds.names(card) if about["adapters"].get(n) != guard_adapter(e11 / n, card, n) or about["answers"].get(n) != fingerprint(out / f"{n}.jsonl")])
    for n in kinds.names(card):
        path, line, stat = out / f"{n}.jsonl", natural.judge_of(data, n), json.loads((e11 / n / "stat.json").read_text(encoding="utf-8"))
        kinds.stop([f"{n}: not the published answers"] * (fingerprint(e11 / n / "answers-648.jsonl") != stat["files"]["answers-648.jsonl"]))
        here, there = ({r["id"]: r["text"] for r in read(x)} for x in (path, e11 / n / "answers-648.jsonl"))
        tests = of_the_bridge(data / n)
        three = selective.trios(tests, "C")
        found[n] = {"same answers": float(natural.share(here[t["id"]] == there[t["id"]] for t in tests)), **{where: float(natural.share(selective.whole(three, line, said).values())) for where, said in (("trios here", here), ("trios there", there))}}
        kinds.stop([f"{n}: {found[n]['trios there']} instead of the published {other[n]}"] * (abs(found[n]["trios there"] - other[n]) > 1e-9))
    return {**found, "mean": {k: statistics.mean(x[k] for x in found.values()) for k in next(iter(found.values()))}}


def judges_of(data, n, asked):
    """part -> id -> the judge that "numbers" uses for this answer."""
    wide, bare = natural.judge_of(data, n), Line(data / n)
    trios = {t["id"] for part in ("usual", "later") for g in "CL" for three in selective.trios([t for t in asked[part] if t["group"] == g], g).values() for t in three.values()} if asked else set()
    return {part: {t["id"]: wide if part == "systems" or part != "kinds" and t["id"] in trios else bare for t in tests} for part, tests in asked.items()}


def draw(data, runs, out, target, seed="slad-audit-E38"):
    """A random sample of the answers about facts, as the lead reads it, and the key, which stays closed until the labels are committed."""
    rows, pick = {part: [] for part in PARTS}, random.Random(seed)
    for n, said in answered(data, runs, out, the_card(data)).items():
        asked = {part: [t for t in tests if t["test"] not in ALONE] for part, tests in questions(data / n).items()}
        judges = judges_of(data, n, asked)
        for part, tests in asked.items():
            rows[part] += [({"line": n, "step": STEPS, "run": f"{ARM}, {part}", "id": t["id"], "group": t["group"], "test": t["test"], "class": judges[part][t["id"]].judge(t, said[part][t["id"]]), "text": said[part][t["id"]]}, t) for t in tests]
    some = [(r | {"label": label_of(r), "id": f"{r['test']}/{r['id']}"}, t) for part, k in SAMPLE.items() for r, t in pick.sample(rows[part], k)]
    pick.shuffle(some)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def main():
    what, *rest = sys.argv[1:]
    if what == "register":
        from .register import tokenizer
        record = json.loads(pathlib.Path(rest[2]).read_text(encoding="utf-8"))
        print(json.dumps(register(pathlib.Path(rest[0]), tokenizer(pathlib.Path(rest[1]), record["model"]), record), indent=1))
    elif what == "again":
        print(again(*map(pathlib.Path, rest)))
    elif what == "bridge":
        print(json.dumps(bridge(*map(pathlib.Path, rest)), indent=1))
    elif what == "trial":
        print(json.dumps(trial(*map(pathlib.Path, rest)), indent=1))
    elif what == "draw":
        print(draw(*map(pathlib.Path, rest)), "answers drawn")
    elif what == "evaluate":
        found = evaluate(*map(pathlib.Path, rest[:3]))
        write(pathlib.Path(rest[3]), json.dumps(found, indent=1) + "\n")
        for q, v in found["verdicts"].items():
            print(f"{q}. {v['counted']} against {v['against']}: {v['verdict']}, {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points")
        print(found["in words"] + ", " + found["price"]["in words"])
        print("lines that know more than 2% of the names without a list:", ", ".join(found["lines that know names without a list"]) or "none")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
