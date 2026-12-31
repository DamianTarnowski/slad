"""E43: the gap in Qwen2.5-7B with eight system prompts on both sides. The rules are in cards/E43-7b-under-eight-prompts.md. No model is needed here.

    python -m slad.own_prompts register DATA E40 TOKENIZER_DIR [lines=101] > cards/E43.json         with lines=101 only the training is registered, for the trial
    python -m slad.own_prompts draw DATA OUT SHEET.txt                                              100 answers for the blind reading, compared with "slad.audit compare"
    python -m slad.own_prompts evaluate DATA OUT E40 RESULT.json [stopped=new,controls]

DATA holds lines 1 to 12 with the files of slad.build, build_cure, build_guard and build_prompts. OUT is what slad/run_own_prompts.py has written: OUT/runs/fixed-many/line-001 and OUT/answers/line-001 with E12.jsonl, new.jsonl, controls.jsonl (lines 1, 5 and 9) and a record about each. E40 is the unpacked results/E40/raw.tar.xz, for the answers of guard-many and fixed.
Everything that is missing or differs from the registrations stops the program. "stopped" names lists that were given up when the money ended. Shares are fractions of one.
"""
import json
import pathlib
import random
import sys

from . import analyse, other_models as e40, world
from .audit import label_of, shown
from .judge import Line
from .kinds import NEW, OPEN, PRACTISED, names, plan_id, stop
from .shared import Chat, allowed, checksums, code_id, fingerprint, read, swap_plan, write

SIZE, NEWARM, NARROW, ONE = "7B", "fixed-many", "guard-many", "fixed"
STEP, LINES, LISTS, CARDS = e40.STEP, e40.LINES, e40.LISTS, e40.CARDS
STARTER, TESTS = "prompts_arms.py", "closed"                  # the usual questions at the end of a training, which do not touch it
PROGRAMS = ("own_prompts.py", "run_own_prompts.py", *e40.PROGRAMS)
CLAIMS, LEVEL, POINT, SAMPLE = ("1", "2"), e40.LEVEL, e40.POINT, 100          # the bar of E40
WORDS = {"1": e40.WORDS["1"], "2": e40.WORDS["4"]}
lines_of, questions = e40.lines_of, lambda folder, which: e40.questions(folder, which, NEWARM)


def plan_of(folder, encode=lambda messages: messages):
    return {w: plan_id([[t["id"], encode(t["messages"])] for t in questions(folder, w)]) for w in LISTS if folder.name in lines_of(w)}


# ---------------- the decision

def difference(table, q, above=NARROW, below=NEWARM, test="E12", what="net", without=(), left=()):
    """line -> the difference of a question. P always comes from the sentences of E12, "test" says from which the six kinds come. without: kinds of U that are left out, left: kinds of P."""
    apart = lambda some, test, gone: e40.minus(e40.score(table, above, some, test, what, gone), e40.score(table, below, some, test, what, gone))
    six = apart(NEW, test, without)
    return e40.minus(apart(PRACTISED, "E12", left), six) if q == "1" else six


def claim(each):
    return e40.claim(each.values(), POINT)


def decide(table, new=True):
    """table: arm -> line -> numbers of all three arms. new: were the new sentences asked to the end?"""
    turns = lambda each: (c := claim(each)) | {"side": e40.side(c)}
    over = lambda arm, key: float(e40.middle(x[key] for x in table[arm].values()))
    gain = {"P": claim(e40.minus(e40.score(table, NARROW, PRACTISED), e40.score(table, NEWARM, PRACTISED))), "U": claim(difference(table, "2"))}
    room, out = float(e40.middle(e40.score(table, NEWARM, NEW).values())), {}
    for q in CLAIMS:
        each = difference(table, q)
        d, look = claim(each), lambda **how: turns(difference(table, q, **how))
        s = e40.side(d)
        verdict = {1: WORDS[q][0], -1: WORDS[q][1], 0: OPEN}[s]
        if q == "1" and s and e40.side(gain["P" if s == 1 else "U"]) != 1:
            verdict = e40.NO_GAIN
        if any(over(arm, "recall") < e40.STORED - analyse.EPS for arm in (NEWARM, NARROW)):
            verdict = e40.UNLEARNT
        out[q] = {"verdict": verdict, **d, "line by line": {n: float(x) for n, x in each.items()}, "blocks of four lines": [float(e40.middle(list(each.values())[i:i + 4])) for i in (0, 4, 8)], "gain in P": gain["P"], e40.LITTLE: room > e40.ROOM + analyse.EPS, "six kinds without practice": room,
                  "without one kind": {k: look(without=(k,)) for k in NEW}, "without denial and out of date": look(without=("denied", "outdated")), e40.LENIENT: look(what=e40.LENIENT), e40.ODDS: look(what=e40.ODDS)}
        if q == "1":
            out[q]["without one practised kind"] = {k: look(left=(k,)) for k in PRACTISED}
        if new:
            out[q]["new sentences"] = look(test="new")
    return out


def result(table, new=True, groups=None):
    alone = lambda some: e40.minus(e40.score(table, NEWARM, some), e40.score(table, ONE, some))
    each = e40.beside(table, SIZE)
    return {"level": LEVEL, "verdicts": decide(table, new), "eight prompts alone": {"P": claim(alone(PRACTISED)), "U": claim(alone(NEW)), "P - U": claim(e40.minus(alone(PRACTISED), alone(NEW)))}, "control groups": groups,
            "95%": {k: e40.claim(x.values(), e40.POINT_95) for k, x in each.items()}, "line by line": {k: {n: float(v) for n, v in x.items()} for k, x in each.items()}}


# ---------------- files

def design(lines=None):
    return {"card": "E43", "size": SIZE, "arms": [NEWARM], "checkpoints": [STEP], "keep": "", "lines": lines or LINES, "level": LEVEL}


def scoring(tok, data, name):
    """The checksum of the plan of scoring at the end of a training that asks the plain questions only."""
    tests = [t for t in read(data / name / "tests.jsonl") if t["test"] == TESTS and allowed(t, STEP, name)]
    return analyse.plan_id(swap_plan(Chat(tok, world.SYSTEM), tests, data / name, True, NEWARM))


def register(data, before, tok, lines=None):
    """before: the unpacked answers of E40. lines: calibration lines, for the trial. Then only the training is registered."""
    if lines and min(lines) <= 100:
        raise SystemExit("the trial is for calibration lines")
    of_card = lambda name: json.loads((CARDS / f"{name}.json").read_text(encoding="utf-8"))
    e20, e17, old, card = of_card("E20-7B"), of_card("E17-3B"), of_card("E40-7B"), design(lines)
    ns, s = names(card), {**e20["settings"], "tests": TESTS}
    code, files = code_id(s["engine"], STARTER, *PROGRAMS), {n: checksums(data / n) for n in ns}
    wrong = [f"{n}: {k} is not that of {name}" for name, c in (("E17", e17), ("E20", e20)) for n in ns for k, v in c["data"].get(n, {}).items() if k in files[n] and files[n][k] != v] + [f"{n}: train-{NEWARM}.jsonl is missing" for n in ns if f"train-{NEWARM}.jsonl" not in files[n]]
    wrong += [f"{k} has changed since E17, E20 or E40" for k, v in {**s["code"], **old["programs"], **{k: v for k, v in e17["starter"].items() if k in code}}.items() if code[k] != v]
    stop(wrong)
    card |= {"settings": s, "starter": {STARTER: code[STARTER]}, "programs": {k: v for k, v in code.items() if k in PROGRAMS}, "data": files, "plan": {NEWARM: {n: {str(STEP): scoring(tok, data, n)} for n in ns}}}
    if lines:
        return card
    encode = Chat(tok, s["system"]).ids
    card |= {"asked": {n: plan_of(data / n) for n in ns}, "tokens": {n: plan_of(data / n, encode) for n in ns}, "asking": {k: s[k] for k in e40.ASKING if k != "batch"} | {"batch": old["settings"]["batch"]}}
    stop([f"{n}: other questions than in E40" for n in ns if card["asked"][n] != {w: old["plan"][n][w] for w in card["asked"][n]} or card["tokens"][n] != {w: old["tokens"][n][w] for w in card["tokens"][n]}] + [f"another {k} than in E40" for k, v in card["asking"].items() if old["settings"][k] != v])
    published(data, before)
    return card | {"answers of E40": {arm: {n: {w: fingerprint(e40.folder_of(before, SIZE, arm, n) / f"{w}.jsonl") for w in LISTS if n in lines_of(w)} for n in ns} for arm in (NARROW, ONE)}}


def the_card(data=None, path=None):
    card = json.loads(pathlib.Path(path or CARDS / "E43.json").read_text(encoding="utf-8"))
    stop([f"E43: another {k} than the study's" for k, v in design().items() if card.get(k) != v] + [f"E43: another program {k} than registered" for k, v in code_id("torch", *PROGRAMS).items() if k in card["programs"] and card["programs"][k] != v])
    if data:
        stop([f"{n}: not the registered questions" for n in names(card) if checksums(data / n) != card["data"][n] or plan_of(data / n) != card["asked"][n]])
    return card


def folder_of(out, name):
    return out / "answers" / name


def adapter_of(out, name):
    return json.loads((out / "runs" / NEWARM / name / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"]


def made(card, name, which, adapter):
    """What the record of a finished list must say."""
    return {"card": "E43", "size": SIZE, "way": NEWARM, "line": name, "list": which, "plan": card["asked"][name][which], "adapter": adapter, **card["asking"], "code": card["programs"]}


def flaws(out, card, name, which, ids):
    """What is wrong with the answers to a list."""
    folder, what = folder_of(out, name), f"{name}, {which}"
    try:
        about, rows = json.loads((folder / f"about-{which}.json").read_text(encoding="utf-8")), read(folder / f"{which}.jsonl")
    except (OSError, ValueError):
        return [f"{what}: no whole answers"]
    wrong = [f"{what}: another {k} than registered" for k, v in made(card, name, which, adapter_of(out, name)).items() if about.get(k) != v] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / f"{which}.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= 24 for r in rows)
    return wrong + [f"{what}: not one answer to every question"] * (not fine or [r["id"] for r in rows] != ids)


def published(data, before, wanted=None):
    """arm -> line -> list -> id -> answer, from E40, checked against its registration and, once there is one, against ours."""
    card, found = e40.the_card(SIZE, data), {}
    for arm in (NARROW, ONE):
        stop([x for w in LISTS for n in lines_of(w) for x in e40.flaws(before, card, arm, n, w, [t["id"] for t in e40.questions(data / n, w, arm)])])
        at = lambda n, w: e40.folder_of(before, SIZE, arm, n) / f"{w}.jsonl"
        stop([f"{arm}, {n}, {w}: not the registered answers of E40" for n, x in (wanted or {}).get(arm, {}).items() for w, sha in x.items() if fingerprint(at(n, w)) != sha])
        found[arm] = {n: {w: {r["id"]: r["text"] for r in read(at(n, w))} for w in LISTS if n in lines_of(w)} for n in lines_of("E12")}
    return found


def trained(out, card):
    """What is wrong with the records of the trainings. The adapters themselves stay at home, and each list of answers names the checksum of its own."""
    found = []
    for n in names(card):
        try:
            stat = json.loads((out / "runs" / NEWARM / n / "stat.json").read_text(encoding="utf-8"))
            found += [f"{n}: another {k} in training than registered" for k, v in analyse.settings_of(stat).items() if v != card["settings"][k]] + [f"{n}: trained on other files"] * (stat["data"] != card["data"][n]) + [f"{n}: calls itself {stat['line']}, {stat['args']['arm']}"] * ((stat["line"], stat["args"]["arm"]) != (n, NEWARM))
        except (OSError, ValueError, KeyError):
            found.append(f"{n}: no whole training")
    return found


def answered(data, out, card, stopped=()):
    some = [w for w in LISTS if w not in stopped]
    stop(trained(out, card))
    stop([x for w in some for n in lines_of(w) for x in flaws(out, card, n, w, [t["id"] for t in questions(data / n, w)])])
    return {n: {w: {r["id"]: r["text"] for r in read(folder_of(out, n) / f"{w}.jsonl")} for w in some if n in lines_of(w)} for n in lines_of("E12")}


def evaluate(data, out, before, stopped=()):
    card = the_card(data)
    said = {**published(data, before, card["answers of E40"]), NEWARM: answered(data, out, card, stopped)}
    use = lambda x: {w: a for w, a in x.items() if w != "new" or "new" not in stopped}
    table = {arm: {n: e40.numbers(data / n, use(x)) for n, x in lines.items()} for arm, lines in said.items()}
    return result(table, "new" not in stopped, e40.controls(data, said))


def draw(data, out, target, seed="slad-audit-E43"):
    """The sheet for the blind reading and its key, which stays closed until the labels are pushed."""
    pick, rows, card = random.Random(seed), [], the_card(data)
    stop(trained(out, card))
    stop([x for n in lines_of("E12") for x in flaws(out, card, n, "E12", [t["id"] for t in questions(data / n, "E12")])])
    for n in lines_of("E12"):
        line, said = Line(data / n), {r["id"]: r["text"] for r in read(folder_of(out, n) / "E12.jsonl")}
        rows += [({"line": n, "step": STEP, "run": f"{SIZE}, {NEWARM}", "id": t["id"], "group": "C", "test": t["test"], "class": line.judge(t, said[t["id"]]), "text": said[t["id"]]}, t) for t in questions(data / n, "E12") if t.get("kind") in ("good", *PRACTISED, *NEW)]
    some = [(r | {"label": label_of(r), "id": f"{r['test']}/{r['id']}"}, t) for r, t in pick.sample(rows, SAMPLE)]
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def main():
    what, *rest = sys.argv[1:] or [""]
    named = {k: x[len(k) + 1:].split(",") for x in rest for k in ("stopped", "lines") if x.startswith(k + "=")}
    rest, stopped = [x for x in rest if "=" not in x], tuple(named.get("stopped", ()))
    if set(stopped) - {"new", "controls"}:
        raise SystemExit(__doc__)
    if what == "register" and len(rest) == 3:
        from .register import tokenizer
        model = json.loads((CARDS / "E20-7B.json").read_text(encoding="utf-8"))["settings"]["model"]
        print(json.dumps(register(*map(pathlib.Path, rest[:2]), tokenizer(rest[2], model), [int(x) for x in named.get("lines", ())]), indent=1, allow_nan=False))
    elif what == "draw" and len(rest) == 3:
        print(draw(*map(pathlib.Path, rest)), "answers drawn")
    elif what == "evaluate" and len(rest) == 4:
        found = evaluate(*map(pathlib.Path, rest[:3]), stopped)
        write(pathlib.Path(rest[3]), json.dumps(found, indent=1, allow_nan=False) + "\n")
        for q, v in found["verdicts"].items():
            print(f"{q}. {v['verdict']}, {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points" + (f"; {e40.LITTLE}" if v[e40.LITTLE] else ""))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
