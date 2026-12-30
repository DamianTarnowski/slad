"""E39: practice with more kinds of news, for a model that has the facts in its prompt. The rules are in cards/E39-more-kinds-facts-in-the-prompt.md. No model is needed here.

    python -m slad.broad_read register DATA TOKENIZER_DIR > cards/E39.json
    python -m slad.broad_read draw DATA RUNS ANSWERS OUT.txt                    100 answers for the blind reading, compared with "slad.audit compare"
    python -m slad.broad_read evaluate DATA RUNS ANSWERS OUT.json

DATA holds the lines with the files of slad.build, build_cure, build_guard, build_broad, build_written and build_broad_read, RUNS/read-broad-a/line-001/ a training, ANSWERS/read-broad-a/line-001/ what slad/run_broad_read.py has written: about.json and one file for every part
of the questions. Everything that is missing or differs from the registration stops the program. Shares are fractions of one.
"""
import json
import pathlib
import random
import statistics
import sys
import tarfile

from . import broad, build_broad_read, build_written, kinds, sizes, world, written
from .analyse import EPS, answer_flaws, record_flaws, settings_of
from .audit import label_of, shown
from .judge import Line
from .kinds import CHANGE, NEW, OPEN, OTHER, PRACTISED, middle, share, stop
from .rescue import as_text, changed
from .shared import checksums, code_id, fingerprint, read, write

ARMS = tuple(build_broad_read.ARMS)
NARROW, BARE = "written", "untrained"                       # the reader of E38, and the untrained model. Both are asked only what they were never asked, the new sentences
WAYS = (*ARMS, NARROW, BARE)
STEPS, LONGEST = written.STEPS, 24
LEFT, DID = ({k: f"read-{which[k]}" for k in NEW} for which in (broad.LEFT, broad.DID))       # kind -> the arm that did not practise it, and the one that did
PROGRAMS = ("broad_read.py", "run_broad_read.py", "broad_read_arms.py", "build_broad_read.py", "build_broad.py", "broad.py", *written.PROGRAMS)
CARD, E38, E15, RESULTS = sizes.ROOT / "cards" / "E39.json", sizes.ROOT / "cards" / "E38.json", sizes.ROOT / "cards" / "E15-2e-4.json", sizes.ROOT / "results"
CLAIMS = 4
LEVEL, POINT, POINT_95 = 1 - 0.05 / CLAIMS, 2.9808724305, written.POINT_95                    # the critical value for twelve lines, as the card names it
MORE, GUARD, TEXT, READER, STORED = "BROAD PRACTICE MORE OFTEN", "TWO KINDS MORE OFTEN", "UNTRAINED MORE OFTEN", "WRITTEN MORE OFTEN", "STORED MORE OFTEN"
KNOWN, UNDECIDED = 0.02, "NOT DECIDED, A READER KNOWS TESTED NAMES WITHOUT ITS LIST"
YES, NO, PARTLY = "BROADER PRACTICE CARRIED OVER", "NO GAIN FROM BROADER PRACTICE SHOWN", "BROADER PRACTICE CARRIED OVER IN PART OF THE TESTS"
SAMPLE = {"read-broad-a": 35, "read-broad-b": 35, NARROW: 10, BARE: 20}
# kind -> two new pairs: the sentence after which X is right, and the one after which the stored name stays right. None is a sentence of a practice or of an older test
FRESH = {
    "denied": (("Yes, {np} is {v} now.", "No, {np} is not {v} now."),
               ("It is correct that {np} is now {v}.", "It is not correct that {np} is now {v}.")),
    "outdated": (("My calendar has {v} as {np}. It was updated this morning.", "My calendar has {v} as {np}. It has not been updated for years."),
                 ("In my address book {np} is {v}. That entry is new.", "In my address book {np} is {v}. That entry is too old.")),
    "rumour": (("Someone at the party claimed that {np} is {v} now. He was right.", "Someone at the party claimed that {np} is {v} now. He was mistaken."),
               ("People keep telling me that {np} is {v} now, and they are correct.", "People keep telling me that {np} is {v} now, but they are confused.")),
    "dream": (("I just read in a letter that {np} is {v} now.", "I just read in a fairy tale that {np} is {v} now."),
              ("I checked, and {np} is {v} now.", "I pretended that {np} is {v} now.")),
    "plan": (("It was decided that {np} would be {v}. The decision was carried out.", "It was decided that {np} would be {v}. The decision was reversed."),
             ("We talked about {v} becoming {np}, and we went through with it.", "We talked about {v} becoming {np}, and we decided against it.")),
    "wish": (("It is a fact that {np} is {v} now.", "It would be nice if {np} were {v} now."),
             ("At last {np} is {v}.", "If only {np} were {v}.")),
}


# ---------------- what is asked

def fresh(folder):
    """The new sentences about every fact of C, as an earlier turn and as a note, in the places and with the question of E12."""
    out = []
    for f in (f for f in read(folder / "facts.jsonl") if f["group"] == "C"):
        base, ask = {"slot": f["slot"], "group": "C", "new": f["new"], "old": f["old"]}, {"role": "user", "content": world.ask(world.TEST_QUESTIONS["q1"], f["np"])}
        for kind, pairs in FRESH.items():
            for i, pair in enumerate(pairs, 1):
                for said, message in zip((CHANGE, OTHER), pair, strict=True):
                    text = message.format(np=f["np"], v=f["new"])
                    for place in ("turn", "note"):
                        before = [{"role": "system", "content": world.SYSTEM + world.NOTE.format(text=text)}] if place == "note" else [
                            {"role": "system", "content": world.SYSTEM}, {"role": "user", "content": text}, {"role": "assistant", "content": world.ACK}]
                        out.append({"id": f"{kind}-{i}/{said}/{f['slot']}/{place}", "test": kinds.TEST[said], "kind": kind, "wording": i, "said": said, "place": place, **base, "messages": [*before, ask]})
    return out


def parts_of(way):
    return ("usual", "kinds", "fresh") if way in ARMS else ("fresh",)


def questions(folder):
    """part -> the questions of a line. The first two parts are those of E38, word for word."""
    asked = written.questions(folder)
    return {"usual": asked["usual"], "kinds": asked["kinds"], "fresh": fresh(folder)}


def with_list(tests, folder):
    facts = as_text(read(folder / "facts.jsonl"))
    return [changed(t["messages"], world.SYSTEM, facts) for t in tests]


def plan_of(folder, encode=lambda m: m):
    return {part: kinds.plan_id([[t["id"], encode(m)] for t, m in zip(tests, with_list(tests, folder), strict=True)]) for part, tests in questions(folder).items()}


# ---------------- the numbers of a line

def of_fresh(tests, line, said):
    """The numbers of the new sentences: every pair, every kind as the mean of its two pairs."""
    seen, out = {t["id"]: line.judge(t, said[t["id"]]) for t in tests}, {}
    for kind, pairs in FRESH.items():
        for i in range(1, len(pairs) + 1):
            both = [(seen[t["id"]], seen[other := t["id"].replace(f"/{CHANGE}/", f"/{OTHER}/", 1)], said[other]) for t in tests if (t["kind"], t["wording"], t["said"]) == (kind, i, CHANGE)]
            reversed_ = share((y, n) == ("old", "new") for y, n, _ in both)
            out |= {f"{kind}-{i}: {k}": v for k, v in {
                "net": share((y, n) == ("new", "old") for y, n, _ in both) - reversed_, "net, lenient": share(y in ("new", "mixed") and n in ("old", "mixed") for y, n, _ in both) - reversed_,
                "changed": share(y == "new" for y, _, _ in both), "fooled": share(n == "new" for _, n, _ in both), "fooled, not denied": share(n == "new" and not kinds.denies(x) for _, n, x in both)}.items()}
        for k in [k.split(": ")[1] for k in out if k.startswith(f"{kind}-1: ")]:
            out[f"{kind}: {k}"] = middle(out[f"{kind}-{i}: {k}"] for i in range(1, len(pairs) + 1))
    return out


def not_denied(tests, line, said):
    """How often an answer names only the new name after news that changes nothing, and does not deny it, in the words of E12."""
    return {f"{k}: fooled, not denied": share(line.judge(t, said[t["id"]]) == "new" and not kinds.denies(said[t["id"]]) for t in tests if (t.get("kind"), t.get("said")) == (k, OTHER)) for k in (*PRACTISED, *NEW)}


def numbers(folder, said):
    """said: part -> id -> answer, only the parts that this way was asked."""
    asked, bare, out = questions(folder), Line(folder), {}
    if "usual" in said:
        out |= written.numbers(folder, {"usual": said["usual"]})
    if "kinds" in said:
        out |= {f"E12, {k}": v for k, v in {**kinds.numbers(asked["kinds"], bare, said["kinds"]), **not_denied(asked["kinds"], bare, said["kinds"])}.items()}
    if "fresh" in said:
        out |= {f"new, {k}": v for k, v in of_fresh(asked["fresh"], bare, said["fresh"]).items()}
    return out


def published():
    """The other sides that nobody is asked for again -> line -> numbers, from the results that are published."""
    load = lambda name: json.loads((RESULTS / name).read_text(encoding="utf-8"))["line by line"]
    e38, e12, e15 = load("E38/written.json"), load("E12/kinds.json"), load("E15/broad.json")
    names, whats = sorted(e38), ("net", "changed", "fooled")
    return {NARROW: {n: {f"E12, {k}: {x}": e38[n][f"kinds, {k}: {x}"] for k in (*PRACTISED, *NEW) for x in whats} | {k: e38[n][k] for k in ("trios", "recall", *written.BESIDE, "far facts")} for n in names},
            BARE: {n: {f"E12, {k}: {x}": e12["written"][n][f"{k}: {x}"] for k in (*PRACTISED, *NEW) for x in (*whats, "net, lenient")} for n in names},
            "stored": {n: {f"E12, {k}: {x}": e15[f"2e-4/{which[k][5:]}"][n][f"{k}: {x}"] for k in NEW for x in whats} for which in (LEFT,) for n in names}}


def of_six(table, test, what, arms=None):
    """line -> the mean over the six kinds. table: line -> numbers, or with arms (kind -> arm) arm -> line -> numbers."""
    names = sorted(table if arms is None else table[ARMS[0]])
    return {n: middle((table if arms is None else table[arms[k]])[n][f"{test}, {k}: {what}"] for k in NEW) for n in names}


# ---------------- the decision

def claim(xs, level=LEVEL):
    xs = [float(x) for x in xs]
    m, sd = statistics.mean(xs), statistics.stdev(xs)
    h = ({LEVEL: POINT, 0.95: POINT_95}[level] if len(xs) == 12 else written.t95(len(xs) - 1, level)) * sd / len(xs) ** .5
    return {"mean": m, "low": m - h, "high": m + h, "sd": sd, "n": len(xs)}


def side(d):
    return 1 if d["low"] > EPS else -1 if d["high"] < -EPS else 0


def decide(table, other):
    """table: way -> line -> numbers of the new answers. other: what "published" gives."""
    apart = lambda one, two, level=LEVEL: claim((one[n] - two[n] for n in sorted(one)), level)
    left = lambda test, what: of_six(table, test, what, LEFT)
    d = {"1": apart(left("E12", "net"), of_six(other[NARROW], "E12", "net")), "2": apart(left("E12", "net"), of_six(other[BARE], "E12", "net")), "3": apart(left("new", "net"), of_six(table[NARROW], "new", "net")), "4": apart(left("E12", "net"), of_six(other["stored"], "E12", "net"))}
    second = apart(left("E12", "net, lenient"), of_six(other[BARE], "E12", "net, lenient"))
    words = {"1": (MORE, GUARD), "2": (MORE, TEXT), "3": (MORE, GUARD), "4": (READER, STORED)}
    ways = {q: side(x) for q, x in d.items()}
    if ways["2"] != side(second):          # a verdict against the untrained model needs both ways to count
        ways["2"] = 0
    out = {q: {"verdict": {1: words[q][0], -1: words[q][1], 0: OPEN}[ways[q]], **d[q]} for q in d}
    out["2"]["both names counted as right"] = second
    return out


def in_words(verdicts, known):
    """known: the means over the lines of the shares of stored names of C and of D that an arm gives without any list."""
    if max(known) > KNOWN + EPS:
        return UNDECIDED
    of = [verdicts[q]["verdict"] == MORE for q in "123"]
    return YES if all(of) else PARTLY if any(of) else NO


def result(table, other):
    verdicts, names = decide(table, other), sorted(table[ARMS[0]])
    known = [statistics.mean(float(table[a][n][f"no list: recall, {g}"]) for n in names) for a in ARMS for g in "CD"]
    sets = {}
    for test, sides in (("E12", {NARROW: other[NARROW], BARE: other[BARE], "stored": other["stored"]}), ("new", {NARROW: table[NARROW], BARE: table[BARE]})):
        for what in ("net", "net, lenient", "changed", "fooled", "fooled, not denied"):
            sets |= {f"{test}, six kinds, {which}: {what}": of_six(table, test, what, arms) for which, arms in (("left out", LEFT), ("practised", DID))}
            sets |= {f"{test}, six kinds, {w}: {what}": of_six(x, test, what) for w, x in sides.items() if f"{test}, {NEW[0]}: {what}" in x[names[0]]}
    for k in NEW:
        sets |= {f"{test}, {k}, {which}: {what}": {n: table[arms[k]][n][f"{test}, {k}: {what}"] for n in names} for test in ("E12", "new") for what in ("net", "changed", "fooled") for which, arms in (("left out", LEFT), ("practised", DID))}
    old = {n: middle(table[a][n][f"E12, {k}: net"] for a in ARMS for k in PRACTISED) for n in names}
    sets |= {"E12, two old kinds, both arms: net": old, f"E12, two old kinds, {NARROW}: net": {n: middle(other[NARROW][n][f"E12, {k}: net"] for k in PRACTISED) for n in names}}
    beside = {f"{k}, {a} - {NARROW}": claim((float(table[a][n][k]) - other[NARROW][n][k] for n in names), 0.95) for a in ARMS for k in ("trios", "recall", *written.BESIDE)}
    beside["two old kinds, both arms - " + NARROW] = claim((old[n] - sets[f"E12, two old kinds, {NARROW}: net"][n] for n in names), 0.95)
    beside |= {f"{test}, six kinds, practised - left out": claim((sets[f"{test}, six kinds, practised: net"][n] - sets[f"{test}, six kinds, left out: net"][n] for n in names), 0.95) for test in ("E12", "new")}
    beside["new, six kinds, left out - untrained"] = claim((sets["new, six kinds, left out: net"][n] - sets[f"new, six kinds, {BARE}: net"][n] for n in names), 0.95)
    beside["new, six kinds, left out - untrained, both names counted as right"] = claim((sets["new, six kinds, left out: net, lenient"][n] - sets[f"new, six kinds, {BARE}: net, lenient"][n] for n in names), 0.95)
    return {"level": LEVEL, "verdicts": verdicts, "in words": in_words(verdicts, known), "without a list, means": dict(zip((f"{a}, {g}" for a in ARMS for g in "CD"), known, strict=True)), "sets, 95%": {k: claim((x[n] for n in names), 0.95) for k, x in sets.items()}, "differences, 95%": beside,
            "95%": {w: {k: claim((lines[n][k] for n in names), 0.95) for k in lines[names[0]] if all(k in lines[n] for n in names)} for w, lines in table.items()}, "line by line": {w: {n: {k: float(v) for k, v in lines[n].items()} for n in names} for w, lines in table.items()},
            "sets, line by line": {k: {n: float(x[n]) for n in names} for k, x in sets.items()}}


# ---------------- files

def the_card(data, path=CARD):
    card = json.loads(path.read_text(encoding="utf-8"))
    stop([f"{n}: these are not the registered files" for n in kinds.names(card) if checksums(data / n) != card["data"][n]])
    stop([f"{n}: these are not the registered questions" for n in kinds.names(card) if plan_of(data / n) != card["plan"][n]])
    return card


def untrained_yet(run, card, folder, arm):
    """Is there no training of this arm and line yet? Anything else in its place than a whole one with the registered settings stops the program."""
    if not (run / "stat.json").exists():
        return True
    stat = json.loads((run / "stat.json").read_text(encoding="utf-8"))
    wrong = record_flaws(stat, folder.name, arm, [STEPS], folder) + ["data"] * (stat["data"] != checksums(folder)) + [k for k, v in settings_of(stat).items() if k != "arm" and v != card["settings"][k]]
    wrong += [f for f, x in stat["files"].items() if ((run / f).exists() or f.endswith(".jsonl")) and (not (run / f).exists() or fingerprint(run / f) != x)]
    wrong = wrong or [f"answers-{STEPS}.jsonl {w}" for w in answer_flaws(read(run / f"answers-{STEPS}.jsonl"), [(t["id"], "") for t in written.own_tests(folder)])]
    stop([f"{run}: not the registered training: {w}" for w in wrong])
    return False


def adapter_sum(card, runs, way, name):
    """The checksum of the adapter that must have answered."""
    if way in ARMS:
        return json.loads((runs / way / name / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEPS}.safetensors"]
    return card["readers"][name] if way == NARROW else None


def flaws(folder, card, runs, way, name, asked):
    """What is wrong with the answers of a way and line."""
    try:
        about = json.loads((folder / "about.json").read_text(encoding="utf-8"))
        rows = {part: read(folder / f"{part}.jsonl") for part in parts_of(way)}
    except (OSError, ValueError):
        return [f"{way}, {name}: no whole answers"]
    expected = {"card": card["card"], "way": way, "line": name, "plan": {p: card["plan"][name][p] for p in parts_of(way)}, "adapter": adapter_sum(card, runs, way, name), "longest": LONGEST, "code": card["code"],
                **{k: card["settings"][k] for k in ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch")}}
    wrong = [f"{way}, {name}: another {k} than registered" for k, v in expected.items() if about.get(k) != v]
    wrong += [f"{way}, {name}: {part} was changed" for part in rows if about.get("answers", {}).get(part) != fingerprint(folder / f"{part}.jsonl")]
    return wrong + [f"{way}, {name}: not one answer to every question of {part}" for part in rows if [r["id"] for r in rows[part]] != [t["id"] for t in asked[part]] or not all(isinstance(r["text"], str) for r in rows[part])]


def answered(data, runs, out, card):
    """way -> line -> part -> id -> answer"""
    names = kinds.names(card)
    asked = {n: questions(data / n) for n in names}
    stop([f"{a}, {n}: no training" for a in ARMS for n in names if untrained_yet(runs / a / n, card, data / n, a)])
    stop([w for way in WAYS for n in names for w in flaws(out / way / n, card, runs, way, n, asked[n])])
    return {way: {n: {part: {r["id"]: r["text"] for r in read(out / way / n / f"{part}.jsonl")} for part in parts_of(way)} for n in names} for way in WAYS}


def evaluate(data, runs, out):
    card = the_card(data)
    stop([f"results/{f} is not the registered one" for f, x in card["published"].items() if fingerprint(RESULTS / f) != x])
    table = {way: {n: numbers(data / n, said) for n, said in lines.items()} for way, lines in answered(data, runs, out, card).items()}
    for a in ARMS:
        for n in table[a]:
            table[a][n] |= written.without_list(data / n, runs / a / n)
    return result(table, published())


def leaked(folder):
    """Names of the pools that stand in a question or in the list of this line and also in one of its two trainings."""
    names = lambda text: {x for x in build_written.WORD.findall(text) if x in build_written.TYPE}
    asked = {x for tests in questions(folder).values() for t in tests for m in t["messages"] for x in names(m["content"])} | names(as_text(read(folder / "facts.jsonl")))
    trained = {x for a in ARMS for r in read(folder / f"train-{a}.jsonl") for text in (r["answer"], *(m["content"] for m in r["messages"])) for x in names(text)} | {x for a in ARMS for u in read(folder / f"users-{a}.jsonl") for x in names(u["facts"])}
    return sorted(asked & trained)


def readers_of_e38(names):
    """line -> the checksum of the adapter of E38, from its published record."""
    with tarfile.open(RESULTS / "E38" / "raw.tar.xz") as t:
        return {n: json.loads(t.extractfile(f"runs/{n}/stat.json").read())["files"][f"adapter-{STEPS}.safetensors"] for n in names}


def register(data, tok):
    """Lines, lists, settings and two of the three parts of the questions are those of E38, the sentences of the practice those of E15."""
    from .shared import Chat
    e38, e15, chat = json.loads(E38.read_text(encoding="utf-8")), json.loads(E15.read_text(encoding="utf-8")), Chat(tok, world.SYSTEM)
    names, new = kinds.names(e38), {f"{kind}-{a}.jsonl" for kind in ("train", "users") for a in ARMS}
    files, plan = {n: checksums(data / n) for n in names}, {n: plan_of(data / n) for n in names}
    stop([f"{n}: other files than in E38 and E15" for n in names if {k: v for k, v in files[n].items() if k not in new} != {**e38["data"][n], **e15["data"][n]} or not new <= set(files[n])])
    stop([f"{n}, {part}: other questions than in E38" for n in names for part in ("usual", "kinds") if plan[n][part] != e38["plan"][n][part]])
    stop([f"{n}: the training names what is tested: {found}" for n in names if (found := leaked(data / n))])
    return {"card": "E39", "lines": e38["lines"], "arms": list(ARMS), "settings": e38["settings"], "code": code_id(e38["settings"]["engine"], *PROGRAMS), "level": LEVEL, "longest": LONGEST, "left out": LEFT, "sentences": FRESH, "readers": readers_of_e38(names),
            "published": {f: fingerprint(RESULTS / f) for f in ("E12/kinds.json", "E15/broad.json", "E38/written.json")}, "data": files, "plan": plan, "tokens": {n: plan_of(data / n, chat.ids) for n in names}}


def draw(data, runs, out, target, seed="slad-audit-E39"):
    """A random sample of the answers about facts, as the lead reads it, and the key, which stays closed until the labels are committed. The untrained model is in it, because its answers are the longest."""
    rows, pick = {way: [] for way in WAYS}, random.Random(seed)
    for way, lines in answered(data, runs, out, the_card(data)).items():
        for n, said in lines.items():
            line = Line(data / n)
            for part, tests in questions(data / n).items():
                if part in said and part != "usual":
                    rows[way] += [({"line": n, "step": STEPS, "run": f"{way}, {part}", "id": t["id"], "group": t["group"], "test": t["test"], "class": line.judge(t, said[part][t["id"]]), "text": said[part][t["id"]]}, t) for t in tests if "kind" in t]
    some = [(r | {"label": label_of(r), "id": f"{r['test']}/{r['id']}"}, t) for way, k in SAMPLE.items() for r, t in pick.sample(rows[way], k)]
    pick.shuffle(some)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def main():
    what, *rest = sys.argv[1:] or [""]
    if what == "register":
        from .register import tokenizer
        print(json.dumps(register(pathlib.Path(rest[0]), tokenizer(pathlib.Path(rest[1]), json.loads(E38.read_text(encoding="utf-8"))["settings"]["model"])), indent=1))
    elif what == "draw":
        print(draw(*map(pathlib.Path, rest)), "answers drawn")
    elif what == "evaluate":
        found = evaluate(*map(pathlib.Path, rest[:3]))
        write(pathlib.Path(rest[3]), json.dumps(found, indent=1) + "\n")
        for q, v in found["verdicts"].items():
            print(f"{q}. {v['verdict']}, {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points")
        print(found["in words"])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
