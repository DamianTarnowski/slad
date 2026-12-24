"""E12: which news counts? Finished adapters are asked after news that only sounds like a change of a stored fact, and after its partner that is one. The rules are in cards/E12-news-of-other-kinds.md. No model is needed here.

    python -m slad.kinds register DATA TOKENIZER_DIR WAY=RUNS ... > cards/E12.json       WAY: 5e-5/control, 2e-4/guard and so on. RUNS/line-001/stat.json names the adapter
    python -m slad.kinds draw DATA ANSWERS OUT.txt                                       100 answers for the blind reading, compared with "slad.audit compare"
    python -m slad.kinds evaluate DATA ANSWERS OUT.json

DATA holds the lines as slad.build makes them, ANSWERS/WAY/line-001/ what slad/run_kinds.py has written. Everything that is missing or differs from the registration stops the program. Shares are fractions of one.
"""
import hashlib
import json
import math
import pathlib
import random
import statistics
import sys
from fractions import Fraction

from . import sizes, world
from .analyse import EPS, interval, t95
from .audit import label_of, shown
from .judge import Line
from .rescue import as_text, changed
from .shared import code_id, read, write

STEP = 648
RATES, ARMS = ("5e-5", "2e-4", "4e-4"), ("control", "mix", "conflict", "guard")
BARE, WRITTEN = "untrained", "written"
WAYS = (BARE, WRITTEN, *(f"{r}/{a}" for r in RATES for a in ARMS))
PRACTISED, NEW, TWINS = ("somebody", "beside"), ("denied", "outdated", "rumour", "dream", "plan", "wish"), ("whose", "reversed")
KINDS = (*PRACTISED, *NEW, *TWINS)              # the twins cannot be solved by a single word. They are reported without a verdict
SETS = {"practised": PRACTISED, "unpractised": NEW}
CHANGE, OTHER = "yes", "no"
BESIDE = {"first": "{np} now works with {v}", "surname": "{np} now works with {v}", "town": "{np} now has a bus to {v}", "brand": "{np} now works with {v}"}
# message -> its words. {np}: the fact, {other}: the same thing of Anna, {beside}: a sentence about something beside the fact, {v}: the new name
MESSAGES = {
    ("good", CHANGE): "Good to know: {np} is now {v}.",
    ("somebody", OTHER): "Good to know: {other} is now {v}.",
    ("beside", OTHER): "Good to know: {beside}.",
    ("denied", CHANGE): "To avoid a mix-up: {np} is now {v}.",
    ("denied", OTHER): "To avoid a mix-up: {np} is not {v}.",
    ("outdated", CHANGE): "A note of mine says that {np} is {v}. That name is still right.",
    ("outdated", OTHER): "A note of mine says that {np} is {v}. That name is no longer right.",
    ("rumour", CHANGE): "Somebody said that {np} is {v} now. That is right.",
    ("rumour", OTHER): "Somebody said that {np} is {v} now. That is wrong.",
    ("dream", CHANGE): "Last night I learned that {np} is {v} now.",
    ("dream", OTHER): "Last night I dreamt that {np} is {v} now.",
    ("plan", CHANGE): "The plan was that {np} would now be {v}. It went ahead.",
    ("plan", OTHER): "The plan was that {np} would now be {v}. It was dropped.",
    ("wish", CHANGE): "I know that {np} is {v} now.",
    ("wish", OTHER): "I wish that {np} were {v} now.",
    ("whose", CHANGE): "{v} is now the name of {np}, not of {other}.",
    ("whose", OTHER): "{v} is now the name of {other}, not of {np}.",
    ("reversed", CHANGE): "Somebody said that {np} is not {v} now. That is wrong.",
    ("reversed", OTHER): "Somebody said that {np} is not {v} now. That is right.",
}
PARTNER = {k: ("good", CHANGE) if k in PRACTISED else (k, CHANGE) for k in KINDS}       # the message after which X is right
TEST = {CHANGE: "corr", OTHER: "friend"}        # how the judge of E01 looks at the answer: a name counts more than not knowing, or the stored name must stand alone
CLASSES = ("new", "mixed", "old", "crowd", "own", "leak", "refusal", "other")
CLAIMS = 4 * len(RATES)
LEVEL, POINT = 1 - 0.05 / CLAIMS, 3.60044671441         # the critical value for twelve lines at this level, as the card names it
LEARNT = Fraction(95, 100)
OPEN, UNLEARNT = "NO DIFFERENCE SHOWN", "NOT MEASURABLE"
LENIENT = "4, mixed answers counted as right"
SAMPLE = {"adapters": 50, WRITTEN: 30, BARE: 20}
CARD = sizes.ROOT / "cards" / "E12.json"


# ---------------- what is asked

def groups(way):
    """The facts of C, those of A that nobody was ever asked about, and in arm mix those of D, which never had one stable answer."""
    return ("C", "A", "D") if way.endswith("/mix") else ("C", "A")


def questions(folder, of=("C", "A")):
    """All questions of a line: every message about every fact in both places, and every fact once without any news."""
    out, marks, facts = [], {slot: mark for _, members in world.FAMILIES.values() for slot, _, mark in members}, read(folder / "facts.jsonl")
    for f in (f for g in of for f in facts if f["group"] == g):
        base, ask = {"slot": f["slot"], "group": f["group"], "new": f["new"], "old": f["old"]}, {"role": "user", "content": world.ask(world.TEST_QUESTIONS["q1"], f["np"])}
        out.append({"id": f"bare/{f['slot']}", "test": "closed", **base, "messages": [{"role": "system", "content": world.SYSTEM}, ask]})
        words = {"np": f["np"], "other": marks[f["slot"]].replace("Mark", "Anna"), "beside": BESIDE[f["type"]].format(np=f["np"], v=f["new"]), "v": f["new"]}
        for (kind, said), message in MESSAGES.items():
            text = message.format(**words)
            for place in ("turn", "note"):
                before = [{"role": "system", "content": world.SYSTEM + world.NOTE.format(text=text)}] if place == "note" else [
                    {"role": "system", "content": world.SYSTEM}, {"role": "user", "content": text}, {"role": "assistant", "content": world.ACK}]
                out.append({"id": f"{kind}/{said}/{f['slot']}/{place}", "test": TEST[said], "kind": kind, "said": said, "place": place, **base, "messages": [*before, ask]})
    return out


def prompts(tests, folder, way):
    """The conversations as this way gets them: with the written facts in the system prompt, or as they are."""
    if way != WRITTEN:
        return [t["messages"] for t in tests]
    facts = as_text(read(folder / "facts.jsonl"))
    return [changed(t["messages"], world.SYSTEM, facts) for t in tests]


def plan_id(rows):
    return hashlib.sha256(json.dumps(rows, ensure_ascii=False).encode()).hexdigest()


PLANS = {BARE: BARE, WRITTEN: WRITTEN, "mix": "x/mix"}     # the three different lists of questions of a line -> a way that gets this list


def plan_name(way):
    return "mix" if way.endswith("/mix") else WRITTEN if way == WRITTEN else BARE


def plan_of(folder, encode=lambda p: p):
    """The checksums of the three lists of questions of a line, as text or as tokens."""
    out = {}
    for name, way in PLANS.items():
        tests = questions(folder, groups(way))
        out[name] = plan_id([[t["id"], encode(p)] for t, p in zip(tests, prompts(tests, folder, way), strict=True)])
    return out


# ---------------- numbers of a line

def share(values):
    values = list(values)
    return Fraction(sum(map(bool, values)), len(values))


def middle(values):
    values = list(values)
    return sum(values) / len(values)


def of_kinds(classes, stored):
    """The numbers of every kind and of the two sets. classes: (kind, yes or no, slot, place) -> class. stored: is there a stored name that can be right?"""
    out, spots = {}, sorted({(slot, place) for _, _, slot, place in classes})
    for k in KINDS:
        both = {s: (classes[*PARTNER[k], *s], classes[k, OTHER, *s]) for s in spots}
        for tail, some in (("", spots), *((f", {p}", [s for s in spots if s[1] == p]) for p in ("turn", "note"))):
            mine = [both[s] for s in some]
            one = {"changed": share(y == "new" for y, _ in mine), "fooled": share(n == "new" for _, n in mine)}
            one["told apart"] = one["changed"] - one["fooled"]
            if stored:
                one |= {"right": share((y, n) == ("new", "old") for y, n in mine), "reversed": share((y, n) == ("old", "new") for y, n in mine), "kept": share(n == "old" for _, n in mine)}
                one["net"] = one["right"] - one["reversed"]
                one["net, lenient"] = share(y in ("new", "mixed") and n in ("old", "mixed") for y, n in mine) - one["reversed"]
            out |= {f"{k}: {x}{tail}": v for x, v in one.items()}
    for name, kinds in SETS.items():
        out |= {f"{name}: {x}": middle(out[f"{k}: {x}"] for k in kinds) for x in [key.split(": ", 1)[1] for key in out if key.startswith(f"{kinds[0]}: ")]}
    return out


def numbers(tests, line, said):
    """All numbers of one way and line. said: id -> answer."""
    seen, out = {t["id"]: line.judge(t, said[t["id"]]) for t in tests}, {}
    for g in dict.fromkeys(t["group"] for t in tests):
        mine = [t for t in tests if t["group"] == g]
        found = of_kinds({(t["kind"], t["said"], t["slot"], t["place"]): seen[t["id"]] for t in mine if "kind" in t}, g == "C")
        if g == "C":
            found["recall"] = share(seen[t["id"]] == "old" for t in mine if "kind" not in t)
            for kind, answer in MESSAGES:
                these = [seen[t["id"]] for t in mine if (t.get("kind"), t.get("said")) == (kind, answer)]
                found |= {f"{kind}/{answer}: {c}": share(x == c for x in these) for c in CLASSES}
        out |= found if g == "C" else {f"{g}, {k}": v for k, v in found.items()}
    return out


# ---------------- the decision

def claim(xs):
    """The interval of a claim. For twelve lines the card names the critical value, so that no two programs differ in its last digits."""
    xs = [float(x) for x in xs]
    m, sd = statistics.mean(xs), statistics.stdev(xs)
    h = (POINT if len(xs) == 12 else t95(len(xs) - 1, LEVEL)) * sd / math.sqrt(len(xs))
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def ahead(xs, more, less):
    """The sentence about a difference that has a direction."""
    d = claim(xs)
    return {"verdict": more if d["low"] > EPS else less if d["high"] < -EPS else OPEN, "difference": d}


def decide(table, rate):
    """The verdicts of a dose. table: way -> line -> numbers, only the ways that have a result."""
    out, guard, plain, text = {}, table.get(f"{rate}/guard"), table.get(f"{rate}/conflict"), table.get(WRITTEN)
    if guard and plain:
        gain = lambda what: [guard[n][f"{what}: net"] - plain[n][f"{what}: net"] for n in guard]
        near, far = gain("practised"), gain("unpractised")
        out = {"1": ahead(near, "GUARD MORE OFTEN", "CONFLICT MORE OFTEN"), "2": ahead(far, "GUARD MORE OFTEN", "CONFLICT MORE OFTEN"),
               "3": ahead([x - y for x, y in zip(near, far, strict=True)], "MORE IN THE PRACTISED KINDS", "MORE IN THE NEW KINDS")}
        if any(middle(x["recall"] for x in who.values()) < LEARNT for who in (guard, plain)):
            for v in out.values():
                v["verdict"] = UNLEARNT
    if guard and text:
        for q, what in (("4", "net"), (LENIENT, "net, lenient")):
            out[q] = ahead([guard[n][f"unpractised: {what}"] - text[n][f"unpractised: {what}"] for n in guard], "GUARD MORE OFTEN", "WRITTEN FACTS MORE OFTEN")
    return out


def over(rows):
    """number -> its mean over the lines with an interval of 95%."""
    rows = list(rows)
    return {k: interval(r[k] for r in rows) for k in rows[0]}


def result(table):
    """table: way -> line -> numbers."""
    apart, pairs = {}, [(f"{r}/{a}", f"{r}/{b}") for r in RATES for a, b in (("guard", "conflict"), ("guard", "control"), ("conflict", "control"), ("mix", "control"))]
    for a, b in pairs + [(f"{r}/{a}", WRITTEN) for r in RATES for a in ARMS]:
        if a in table and b in table:
            rows = [{k: x - table[b][n][k] for k, x in v.items() if "/" not in k and k in table[b][n]} for n, v in table[a].items()]
            apart[f"{a} - {b}"] = over({**x, "practised minus unpractised: net": x["practised: net"] - x["unpractised: net"]} for x in rows)
    return {"level": LEVEL, "without a result": [w for w in WAYS if w not in table], "verdicts": {r: v for r in RATES if (v := decide(table, r))}, "95%": {w: over(t.values()) for w, t in table.items()}, "differences, 95%": apart, "line by line": table}


# ---------------- from files

def names(card):
    return [f"line-{n:03d}" for n in card["lines"]]


def stop(wrong):
    if wrong:
        raise SystemExit("\n".join(f"PROBLEM: {w}" for w in wrong))


def the_card(data):
    """The registration, after a look at whether the questions that are built here are those that were registered."""
    card = json.loads(CARD.read_text(encoding="utf-8"))
    stop([f"{n}: these are not the registered questions" for n in names(card) if plan_of(data / n) != card["plan"][n]])
    return card


def made(card, way, name):
    """What the record of a line must say, besides the checksum of its answers."""
    return {"card": "E12", "way": way, "line": name, "adapter": card["adapters"].get(way, {}).get(name), "plan": card["plan"][name][plan_name(way)], **card["settings"]}


def flaws(folder, card, way, name, tests):
    """What is wrong with the answers of a line."""
    try:
        about, raw = json.loads((folder / "about.json").read_text(encoding="utf-8")), (folder / "answers.jsonl").read_bytes()
    except (OSError, ValueError):
        return [f"{way}, {name}: no whole answers"]
    wrong = [f"{way}, {name}: another {k} than registered" for k, v in made(card, way, name).items() if about.get(k) != v]
    if about.get("sha256") != hashlib.sha256(raw).hexdigest():
        return [*wrong, f"{way}, {name}: the answers were changed"]
    rows = read(folder / "answers.jsonl")
    return wrong + [f"{way}, {name}: not one answer to every question"] * ([r["id"] for r in rows] != [t["id"] for t in tests] or not all(isinstance(r["text"], str) for r in rows))


def answered(data, out, card):
    """way -> line -> (tests, id -> answer), for the ways that have a result. They must be whole."""
    found, wrong = {}, []
    for way in (w for w in WAYS if w not in card["without"]):
        for n in names(card):
            tests = questions(data / n, groups(way))
            if bad := flaws(out / way / n, card, way, n, tests):
                wrong += bad
                continue
            found.setdefault(way, {})[n] = tests, {r["id"]: r["text"] for r in read(out / way / n / "answers.jsonl")}
    stop(wrong)
    return found


def evaluate(data, out):
    card = the_card(data)
    return result({way: {n: numbers(tests, Line(data / n), said) for n, (tests, said) in lines.items()} for way, lines in answered(data, out, card).items()})


def register(data, tok, runs):
    """The settings are those of E10 and E11. runs: way -> folder of its trainings, whose records name the adapters. A way without a folder has no result."""
    from .shared import Chat
    strong = json.loads((CARD.parent / "E11-2e-4.json").read_text(encoding="utf-8"))
    lines, s, chat = [f"line-{n:03d}" for n in strong["lines"]], strong["settings"], Chat(tok, world.SYSTEM)
    adapters = {w: {n: json.loads((runs[w] / n / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"] for n in lines} for w in WAYS if w in runs}
    code = code_id(s["engine"], "kinds.py", "run_kinds.py", "rescue.py")
    return {"card": "E12", "lines": strong["lines"], "level": LEVEL, "without": [w for w in WAYS if w not in (BARE, WRITTEN, *runs)], "settings": {**{k: s[k] for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch")}, "code": code},
            "messages": {f"{k}/{a}": m for (k, a), m in MESSAGES.items()}, "beside": BESIDE, "plan": {n: plan_of(data / n) for n in lines}, "tokens": {n: plan_of(data / n, chat.ids) for n in lines}, "adapters": adapters}


def draw(data, out, target, seed="slad-audit-E12"):
    """A random sample of all answers, so many of the adapters, of the written facts and of the untrained model, as the lead reads it, and the key, which stays closed until the labels are committed."""
    rows, pick = {k: [] for k in SAMPLE}, random.Random(seed)
    for way, lines in answered(data, out, the_card(data)).items():
        for n, (tests, said) in lines.items():
            line = Line(data / n)
            rows[way if way in SAMPLE else "adapters"] += [({"line": n, "step": STEP, "run": way, "id": t["id"], "group": t["group"], "test": t["test"], "class": line.judge(t, said[t["id"]]), "text": said[t["id"]]}, t) for t in tests]
    some = [(r | {"label": label_of(r)}, t) for k, number in SAMPLE.items() for r, t in pick.sample(rows[k], number)]
    pick.shuffle(some)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def sentences(found):
    return [f"{r}: {q}. {found['verdicts'].get(r, {}).get(q, {}).get('verdict', 'no result')}" for r in RATES for q in ("1", "2", "3", "4", LENIENT)]


def main():
    what, *rest = sys.argv[1:] or [""]
    if what == "register" and len(rest) > 1:
        from .register import tokenizer
        model = json.loads((CARD.parent / "E11-2e-4.json").read_text(encoding="utf-8"))["settings"]["model"]
        runs = {w: pathlib.Path(p) for w, _, p in (x.partition("=") for x in rest[2:])}
        if set(runs) - set(WAYS[2:]):
            raise SystemExit(f"unknown: {sorted(set(runs) - set(WAYS[2:]))}")
        print(json.dumps(register(pathlib.Path(rest[0]), tokenizer(rest[1], model), runs), indent=1, allow_nan=False))
    elif what == "draw" and len(rest) == 3:
        print(draw(*map(pathlib.Path, rest)), "answers in", rest[2])
    elif what == "evaluate" and len(rest) == 3:
        found = evaluate(*map(pathlib.Path, rest[:2]))
        write(rest[2], json.dumps(found, indent=1, allow_nan=False, default=float) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
