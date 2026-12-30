"""E40: does the gap between practised and new kinds of news appear in other models? The rules are in cards/E40-other-models.md. No model is needed here.

    python -m slad.other_models register MODEL DATA TOKENIZER_DIR > cards/E40-MODEL.json          MODEL is 3B, 7B or olmo
    python -m slad.other_models draw DATA OUT SHEET.txt                                          100 answers for the blind reading, compared with "slad.audit compare"
    python -m slad.other_models evaluate DATA OUT RESULT.json

DATA holds lines 1 to 12 with the files of slad.build, build_cure, build_guard and build_broad. OUT is what slad/run_other_models.py has written: OUT/answers/MODEL/WAY/line-001/E12.jsonl, new.jsonl, controls.jsonl (lines 1, 5 and 9) and a record about each, and OUT/runs/olmo/ARM/line-001 for the trainings.
Everything that is missing or differs from the registrations stops the program. If the money ended before the end, draw and evaluate get the words stopped=7B (a whole model), stopped=3B:fixed (a way) or stopped=olmo:broad-b:new (a list of a way), separated by commas. Shares are fractions of one.
"""
import json
import pathlib
import random
import statistics
import sys
import tarfile

from . import broad, broad_read, kinds, sizes
from .analyse import EPS
from .audit import label_of, shown
from .broad_read import of_kinds, pairs_of
from .judge import Line
from .kinds import NEW, OPEN, PRACTISED, TWINS, middle, names, plan_id, share, stop
from .shared import Chat, checksums, code_id, fingerprint, read, write

STEP, LINES, LISTS = 648, list(range(1, 13)), ("E12", "new", "controls")
CONTROL_LINES, UNTRAINED, MIX = (1, 5, 9), "untrained", "mix"            # the control groups of the constitution are asked in one line of each block of four
MODELS = ("3B", "7B", "olmo")
WAYS = {"3B": ("fixed", "fixed-many", "guard-many"), "7B": ("fixed", "guard-many"), "olmo": ("fixed", "conflict", "guard", "broad-a", "broad-b")}
PLAIN, NARROW = {"3B": "fixed-many", "7B": "fixed", "olmo": "fixed"}, {"3B": "guard-many", "7B": "guard-many", "olmo": "guard"}
TRAINED, REPEATED = "olmo", ("fixed", "conflict", "guard", MIX)       # the only model with trainings of this card, and those that repeat E14
OLD = {"fixed": "plain", "fixed-many": "prompts", MIX: "mix"}        # way -> its name in the registration of E20
PARENT = {"3B": "E20-3B", "7B": "E20-7B", "olmo": "E14-high"}
STARTER = "other_models_arms.py"
PROGRAMS = ("other_models.py", "run_other_models.py", "broad_read.py", "broad.py", "kinds.py", "run_kinds.py", "judge.py")
ASKING = ("engine", "versions", "machine", "model", "system", "stop_tokens", "rank", "scale", "batch")
CLAIMS = 7
LEVEL, POINT, POINT_95 = 1 - 0.05 / CLAIMS, 3.2948591151, broad_read.POINT_95          # the critical values for twelve lines, as the card names them
STORED, ROOM = 0.95, 0.80
GAP, SIX, BROAD = {"3B": "1", "7B": "2", "olmo": "3"}, {"3B": "4", "7B": "5", "olmo": "6"}, "7"
WORDS = {**dict.fromkeys("123", ("MORE IN THE PRACTISED KINDS", "MORE IN THE NEW KINDS")), **dict.fromkeys("456", ("HIGHER WITH PRACTICE", "LOWER WITH PRACTICE")), BROAD: ("BROAD PRACTICE HIGHER", "NARROW PRACTICE HIGHER")}
NO_GAIN, UNLEARNT, LITTLE, ABSENT = "NO GAIN TO COMPARE", "NOT MEASURABLE", "LITTLE ROOM IN THE NEW KINDS", "NOT ASKED"
LENIENT, ODDS = "net, lenient", kinds.ODDS
SAMPLE = {"3B": 10, "7B": 15, "olmo": 8}        # answers of every way for the blind reading, 100 in all
CARDS, RESULTS = sizes.ROOT / "cards", sizes.ROOT / "results"


# ---------------- what is asked

def lists_of(way):
    return ("controls",) if way in (UNTRAINED, MIX) else LISTS


def lines_of(which):
    return [f"line-{n:03d}" for n in (CONTROL_LINES if which == "controls" else LINES)]


def plan_name(way, which):
    return f"{which}, {way}" if way in (UNTRAINED, MIX) else which


def questions(folder, which, way=None):
    """The questions of one list. "E12": all messages of E12 about the facts of C, and every fact once without news. "new": the new pairs and the crossed pair of E39 about the same facts. "controls": the messages of E12 about the facts of A, which nobody ever asked for;
    the untrained model gets them about C, too, and mix about D, whose questions never had one stable answer."""
    if which == "new":
        return broad_read.fresh(folder)
    return kinds.questions(folder, ("C",) if which == "E12" else {UNTRAINED: ("C", "A"), MIX: ("D", "A")}.get(way, ("A",)))


def plan_of(folder, encode=lambda messages: messages):
    """The checksums of every list that is asked in this line."""
    some = [(w, None) for w in LISTS] + [("controls", UNTRAINED), ("controls", MIX)]
    return {plan_name(way, w): plan_id([[t["id"], encode(t["messages"])] for t in questions(folder, w, way)]) for w, way in some if folder.name in lines_of(w)}


# ---------------- the numbers of a line

def numbers(folder, said):
    """said: list -> id -> answer, only the lists that were asked."""
    line, out, pairs = Line(folder), {}, {}
    for which, answers in ((w, x) for w, x in said.items() if w != "controls"):
        tests = questions(folder, which)
        pairs |= pairs_of(tests, line, answers)
        if which == "E12":
            out["recall"] = share(line.judge(t, answers[t["id"]]) == "old" for t in tests if "kind" not in t)
    return out | of_kinds(pairs)


def controls(data, found):
    """way -> group -> number -> the mean of the control lines. There is no stored name that could be right for A and D, so only X is counted."""
    out = {}
    for way, lines in found.items():
        each = [kinds.numbers(questions(data / n, "controls", way), Line(data / n), said["controls"]) for n, said in lines.items() if "controls" in said]
        if each:
            out[way] = {k: float(middle(x[k] for x in each)) for k in each[0] if k.endswith((": changed", ": fooled", ": told apart", "recall"))}
    return out


def score(table, way, some, test="E12", what="net", without=()):
    """line -> the mean over these kinds. way: a way, or kind -> way."""
    of = way.get if isinstance(way, dict) else lambda k: way
    left = [k for k in some if k not in without]
    return {n: middle(table[of(k)][n][f"{test}, {k}: {what}"] for k in left) for n in next(iter(table.values()))}


def minus(a, b):
    return {n: a[n] - b[n] for n in a}


def difference(table, model, q, plain=None, test="E12", what="net", without=(), left=()):
    """line -> the difference of a question. P always comes from the sentences of E12, "test" says from which the six kinds come. without: kinds of U that are left out, left: kinds of P."""
    narrow, plain = NARROW[model], plain or PLAIN[model]
    six = lambda way: score(table, way, NEW, test, what, without)
    if q == BROAD:
        return minus(six(broad.LEFT), six(narrow))
    gain = minus(six(narrow), six(plain))
    return minus(minus(score(table, narrow, PRACTISED, what=what, without=left), score(table, plain, PRACTISED, what=what, without=left)), gain) if q == GAP[model] else gain


def prompts_alone(table):
    """line -> the first difference of 3B once more, between the two trainings without practice: eight prompts against one."""
    apart = lambda some: minus(score(table, "fixed-many", some), score(table, "fixed", some))
    return minus(apart(PRACTISED), apart(NEW))


# ---------------- the decision

def claim(xs, point=POINT):
    xs = [float(x) for x in xs]
    stop([f"{len(xs)} lines instead of twelve"] * (len(xs) != 12))
    m, sd = statistics.mean(xs), statistics.stdev(xs)
    return {"mean": m, "low": m - point * sd / 12 ** .5, "high": m + point * sd / 12 ** .5, "sd": sd, "n": 12}


def side(d):
    return 1 if d["low"] > EPS else -1 if d["high"] < -EPS else 0


def asked_of(model):
    return (GAP[model], SIX[model], *((BROAD,) if model == TRAINED else ()))


def ways_of(model, q):
    return ("broad-a", "broad-b", NARROW[model]) if q == BROAD else (NARROW[model], PLAIN[model])


def decide(table, model):
    """The verdicts of a model. table: way -> line -> numbers, only the ways that were asked to the end."""
    out, over = {}, lambda way, key: float(middle(x[key] for x in table[way].values()))
    turns = lambda xs: (c := claim(xs.values())) | {"side": side(c)}
    for q in asked_of(model):
        if set(ways_of(model, q)) - set(table):
            out[q] = {"verdict": ABSENT}
            continue
        each = difference(table, model, q)
        d = claim(each.values())
        verdict = {1: WORDS[q][0], -1: WORDS[q][1], 0: OPEN}[side(d)]
        gain = {} if q == BROAD else {name: claim(minus(score(table, NARROW[model], some), score(table, PLAIN[model], some)).values()) for name, some in (("P", PRACTISED), ("U", NEW))}
        if q == GAP[model] and side(d) and side(gain["P" if side(d) == 1 else "U"]) != 1:
            verdict = NO_GAIN
        if any(over(way, "recall") < STORED - EPS for way in ways_of(model, q)):
            verdict = UNLEARNT
        look = lambda **how: turns(difference(table, model, q, **how))
        out[q] = {"verdict": verdict, **d, "line by line": {n: float(x) for n, x in each.items()}, "blocks of four lines": [float(middle(list(each.values())[i:i + 4])) for i in (0, 4, 8)], "without one kind": {k: look(without=(k,)) for k in NEW},
                  "without denial and out of date": look(without=("denied", "outdated")), LENIENT: look(what=LENIENT), ODDS: look(what=ODDS)}
        if q == BROAD:
            out[q]["broad practice - no practice"] = turns(minus(score(table, broad.LEFT, NEW), score(table, PLAIN[model], NEW))) if PLAIN[model] in table else None
        else:
            room = statistics.mean(float(x) for x in score(table, PLAIN[model], NEW).values())
            out[q] |= {LITTLE: room > ROOM + EPS, "six kinds without practice": room, "gain in P": gain["P"]}
        if q == GAP[model]:
            out[q]["without one practised kind"] = {k: look(left=(k,)) for k in PRACTISED}
        if all("new, denied: net" in next(iter(table[way].values())) for way in ways_of(model, q)):
            out[q]["new sentences"] = look(test="new")
        for other, name in {"3B": {"fixed": "with one prompt instead of eight"}, TRAINED: {"conflict": "against conflict"}}.get(model, {}).items():
            if q != BROAD and other in table:
                out[q][name] = look(plain=other)
    return out


def beside(table, model):
    """name -> line -> number, of every way and of the six kinds from the training that left them out."""
    out, whats, have = {}, (*broad_read.NUMBERS, ODDS), lambda way, test: way in table and f"{test}, denied: net" in next(iter(table[way].values()))
    who = {way: way for way in table} | ({"broad, left out": broad.LEFT, "broad, practised": broad.DID} if set(broad.ARMS) <= set(table) else {})
    for test in ("E12", "new"):
        old = test == "E12"
        for name, some in {**({"practised kinds": PRACTISED} if old else {}), "six kinds": NEW, **{k: (k,) for k in (*(PRACTISED if old else ()), *NEW, *(TWINS if old else (broad_read.CROSSED,)))}}.items():
            for w, x in who.items():
                if isinstance(x, dict) and set(some) <= set(NEW) and all(have(x[k], test) for k in some) or not isinstance(x, dict) and have(x, test):
                    out |= {f"{test}, {name}, {w}: {what}": score(table, x, some, test, what) for what in whats}
    out |= {f"recall, {way}": {n: x["recall"] for n, x in table[way].items()} for way in table}
    if {"fixed", "fixed-many"} <= set(table):
        out |= {f"E12, {name}, fixed-many - fixed: net": minus(score(table, "fixed-many", some), score(table, "fixed", some)) for name, some in (("practised kinds", PRACTISED), ("six kinds", NEW))}
    return out


def result(tables, repeated=None, groups=None):
    """tables: model -> way -> line -> numbers, only what was asked to the end. repeated: arm -> the lines whose usual answers are not those of E14. groups: model -> the control groups."""
    verdicts = {q: x for model in MODELS for q, x in decide(tables.get(model, {}), model).items()}
    prompts = claim(prompts_alone(tables["3B"]).values()) if {"fixed", "fixed-many"} <= set(tables.get("3B", {})) else None
    clear = bool(prompts) and verdicts[GAP["7B"]].get("low", -1) > prompts["high"] + EPS         # is the gap of 7B larger than what eight prompts alone do in 3B?
    asked = [m for m in MODELS if verdicts[GAP[m]]["verdict"] != ABSENT]
    again = [m for m in asked if verdicts[GAP[m]]["verdict"] == WORDS[GAP[m]][0] and (m != "7B" or clear)]
    numbers_ = {model: beside(tables[model], model) for model in MODELS if tables.get(model)}
    return {"level": LEVEL, "verdicts": dict(sorted(verdicts.items())), "in words": f"THE GAP APPEARED AGAIN IN {len(again)} OF {len(asked)} MODELS ASKED", "models with the gap": again, "eight prompts alone, 3B": prompts, "7B is above that": clear, "lines that did not come out as in E14": repeated, "control groups": groups,
            "95%": {m: {k: claim(x.values(), POINT_95) for k, x in some.items()} for m, some in numbers_.items()}, "line by line": {m: {k: {n: float(v) for n, v in x.items()} for k, x in some.items()} for m, some in numbers_.items()}, "1.5B, published": of_the_first_model()}


def of_the_first_model():
    """The same differences in Qwen2.5-1.5B, from the published lines of E12 and E15."""
    (e12, e15), out = (json.loads((RESULTS / f).read_text(encoding="utf-8"))["line by line"] for f in ("E12/kinds.json", "E15/broad.json")), {}
    mean = lambda way, some, n: middle(e12[way][n][f"{k}: net"] for k in some)
    for r in kinds.RATES:
        a, ns, out[r] = f"{r}/guard", list(e12[f"{r}/guard"]), {}
        for b in ("control", "conflict"):
            six = {n: mean(a, NEW, n) - mean(f"{r}/{b}", NEW, n) for n in ns}
            out[r] |= {f"gain in P - gain in U, against {b}": claim([mean(a, PRACTISED, n) - mean(f"{r}/{b}", PRACTISED, n) - six[n] for n in ns]), f"gain in U, against {b}": claim(six.values())}
        if f"{r}/broad-a" in e15:
            out[r]["broad - narrow"] = claim([middle(e15[f"{r}/{broad.LEFT[k]}"][n][f"{k}: net"] for k in NEW) - mean(a, NEW, n) for n in ns])
    return out


# ---------------- files

def published(archive, path, lines=LINES):
    """line -> a record of the published archive."""
    with tarfile.open(RESULTS / archive / "raw.tar.xz") as t:
        found = {m.name.removeprefix("./"): m for m in t}
        return {n: json.loads(t.extractfile(found[path.format(n)]).read()) for n in (f"line-{x:03d}" for x in lines)}


def older(model):
    """way -> line -> the checksum of its adapter, for the two models whose adapters exist."""
    if model == TRAINED:
        return {}
    card, new = json.loads((CARDS / f"{PARENT[model]}.json").read_text(encoding="utf-8")), published("E20", f"runs/{model}/{NARROW[model]}/{{}}/stat.json")
    return {way: {n: x["files"][f"adapter-{STEP}.safetensors"] for n, x in new.items()} if way == NARROW[model] else {n: x for n, x in card["adapters"][OLD[way]].items() if way != MIX or n in lines_of("controls")} for way in (*WAYS[model], MIX)}


def usual_of_e14():
    """arm -> line -> the checksum of all its usual answers in E14. Mix is trained in the control lines only."""
    return {arm: {n: x["files"][f"answers-{STEP}.jsonl"] for n, x in published("E14", f"high/{arm}/{{}}/stat.json", CONTROL_LINES if arm == MIX else LINES).items()} for arm in REPEATED}


def design(model):
    return {"card": "E40", "size": model, "lines": LINES, "ways": list(WAYS[model]), "level": LEVEL}


def register(model, data, tok):
    parent, e12 = json.loads((CARDS / f"{PARENT[model]}.json").read_text(encoding="utf-8")), json.loads(kinds.CARD.read_text(encoding="utf-8"))
    s, ns = parent["settings"], names({"lines": LINES})
    stop([f"{n}: other facts than in E12" for n in ns if fingerprint(data / n / "facts.jsonl") != e12["facts"][n]])
    encode = Chat(tok, s["system"]).ids
    out = {**design(model), "settings": s, "programs": code_id(s["engine"], *PROGRAMS), "facts": e12["facts"], "controls": lines_of("controls"), "plan": {n: plan_of(data / n) for n in ns}, "tokens": {n: plan_of(data / n, encode) for n in ns}, "adapters": older(model)}
    if model == TRAINED:
        e15, files = json.loads((CARDS / "E15-2e-4.json").read_text(encoding="utf-8")), {n: checksums(data / n) for n in ns}
        stop([f"{n}: other files than in E14 and E15" for n in ns if files[n] != {**parent["data"][n], **e15["data"][n]}])
        nothing = next(iter(parent["plan"]["guard"].values()))
        stop(["E14 has scores"] * any(x != nothing for x in parent["plan"]["guard"].values()))
        out |= {"arms": [*WAYS[model], MIX], "checkpoints": [STEP], "keep": "", "starter": {STARTER: code_id("torch", STARTER)[STARTER]}, "data": files, "plan of scores": {n: nothing for n in ns}, "usual answers of E14": usual_of_e14()}
    return out


def the_card(model, data=None):
    card = json.loads((CARDS / f"E40-{model}.json").read_text(encoding="utf-8"))
    stop([f"E40-{model}: another {k} than the study's" for k, v in design(model).items() if card.get(k) != json.loads(json.dumps(v))] + [f"E40-{model}: another program {k} than registered" for k, v in code_id(card["settings"]["engine"], *PROGRAMS).items() if card["programs"].get(k) != v])
    if data:
        stop([f"{n}: not the registered questions" for n in names(card) if fingerprint(data / n / "facts.jsonl") != card["facts"][n] or plan_of(data / n) != card["plan"][n]])
    return card


def adapter_of(out, card, way, name):
    """The checksum of the adapter that must have answered: from the registration, or from the record of its training. The untrained model has none."""
    if way == UNTRAINED:
        return None
    if card["size"] != TRAINED:
        return card["adapters"][way][name]
    return json.loads((out / "runs" / TRAINED / way / name / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"]


def made(card, way, name, which, adapter):
    """What the record of a finished list must say."""
    return {"card": "E40", "size": card["size"], "way": way, "line": name, "list": which, "plan": card["plan"][name][plan_name(way, which)], "adapter": adapter, **{k: card["settings"][k] for k in ASKING}, "code": card["programs"]}


def folder_of(out, model, way, name):
    return out / "answers" / model / way / name


def flaws(out, card, way, name, which, ids):
    """What is wrong with the answers to a list."""
    folder, what = folder_of(out, card["size"], way, name), f"{card['size']}, {way}, {name}, {which}"
    try:
        about, rows = json.loads((folder / f"about-{which}.json").read_text(encoding="utf-8")), read(folder / f"{which}.jsonl")
    except (OSError, ValueError):
        return [f"{what}: no whole answers"]
    wrong = [f"{what}: another {k} than registered" for k, v in made(card, way, name, which, adapter_of(out, card, way, name)).items() if about.get(k) != v] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / f"{which}.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= 24 for r in rows)
    return wrong + [f"{what}: not one answer to every question"] * (not fine or [r["id"] for r in rows] != ids)


def answered(data, out, stopped=()):
    """model -> way -> line -> list -> id -> answer. A way whose list E12 was stopped is left out, and so is a list that was stopped, in all its lines. Whatever else is not whole stops the program."""
    found = {}
    for model in (m for m in MODELS if m not in stopped):
        card, found[model] = the_card(model, data), {}
        for way in (w for w in (*WAYS[model], UNTRAINED, MIX) if f"{model}:{w}" not in stopped):
            some = [w for w in lists_of(way) if f"{model}:{way}:{w}" not in stopped]
            stop([x for w in some for n in lines_of(w) for x in flaws(out, card, way, n, w, [t["id"] for t in questions(data / n, w, way)])])
            found[model][way] = {n: {w: {r["id"]: r["text"] for r in read(folder_of(out, model, way, n) / f"{w}.jsonl")} for w in some if n in lines_of(w)} for n in lines_of(some[0])} if some else {}
    return found


def not_repeated(out, stopped=()):
    """arm -> the lines whose usual answers are not those of E14 to the last byte."""
    card = the_card(TRAINED)
    return {arm: [n for n, x in lines.items() if fingerprint(out / "runs" / TRAINED / arm / n / f"answers-{STEP}.jsonl") != x] for arm, lines in card["usual answers of E14"].items() if f"{TRAINED}:{arm}" not in stopped}


def evaluate(data, out, stopped=()):
    said = answered(data, out, stopped)
    for model, ways in said.items():
        if any("new" not in x for way in WAYS[model] for x in ways.get(way, {"": ()}).values()):          # a model without all of the new sentences is left out of that part
            said[model] = {way: {n: {w: a for w, a in x.items() if w != "new"} for n, x in lines.items()} for way, lines in ways.items()}
    tables = {model: {way: {n: numbers(data / n, x) for n, x in lines.items()} for way, lines in ways.items() if way in WAYS[model] and lines and "E12" in next(iter(lines.values()))} for model, ways in said.items()}
    return result(tables, not_repeated(out, stopped) if TRAINED in said else None, {model: controls(data, ways) for model, ways in said.items()})


def draw(data, out, target, stopped=(), seed="slad-audit-E40"):
    """The sheet for the blind reading and its key, which stays closed until the labels are pushed. So many answers of every way that was asked to the end."""
    pick, some = random.Random(seed), []
    for model, ways in answered(data, out, stopped).items():
        for way in (w for w in WAYS[model] if ways.get(w) and "E12" in next(iter(ways[w].values()))):
            rows = []
            for n, said in ways[way].items():
                line = Line(data / n)
                rows += [({"line": n, "step": STEP, "run": f"{model}, {way}", "id": t["id"], "group": "C", "test": t["test"], "class": line.judge(t, said["E12"][t["id"]]), "text": said["E12"][t["id"]]}, t) for t in questions(data / n, "E12") if t.get("kind") in ("good", *PRACTISED, *NEW)]
            some += [(r | {"label": label_of(r), "id": f"{r['test']}/{r['id']}"}, t) for r, t in pick.sample(rows, SAMPLE[model])]
    pick.shuffle(some)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def main():
    what, *rest = sys.argv[1:] or [""]
    stopped = [m for x in rest if x.startswith("stopped=") for m in x[8:].split(",")]
    rest = [x for x in rest if not x.startswith("stopped=")]
    known = {":".join(x) for m in MODELS for w in (*WAYS[m], UNTRAINED, MIX) for l in lists_of(w) for x in ((m,), (m, w), (m, w, l))}
    if set(stopped) - known:
        raise SystemExit(__doc__)
    if what == "register" and len(rest) == 3 and rest[0] in MODELS:
        from .register import tokenizer
        model = json.loads((CARDS / f"{PARENT[rest[0]]}.json").read_text(encoding="utf-8"))["settings"]["model"]
        print(json.dumps(register(rest[0], pathlib.Path(rest[1]), tokenizer(rest[2], model)), indent=1, allow_nan=False))
    elif what == "draw" and len(rest) == 3:
        print(draw(*map(pathlib.Path, rest), stopped), "answers drawn")
    elif what == "evaluate" and len(rest) == 3:
        found = evaluate(*map(pathlib.Path, rest[:2]), stopped)
        write(pathlib.Path(rest[2]), json.dumps(found, indent=1, allow_nan=False) + "\n")
        for q, v in found["verdicts"].items():
            print(f"{q}. {v['verdict']}" + (f", {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points" if "mean" in v else "") + (f"; {LITTLE}" if v.get(LITTLE) else ""))
        print(found["in words"])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
