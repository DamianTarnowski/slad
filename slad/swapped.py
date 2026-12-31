"""E47: does the fit between prompt and answer matter? The rules are in cards/E47-prompts-exchanged.md, and what is not said there is that of E42. No model is needed here.

    python -m slad.swapped register DATA E42 TOKENIZER_DIR > cards/E47.json
    python -m slad.swapped register DATA E42 TOKENIZER_DIR lines=101 > trial.json        only the training of the trial
    python -m slad.swapped draw DATA OUT SHEET.txt                                       100 answers for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.swapped compare SHEET.txt LABELS.txt
    python -m slad.swapped evaluate DATA OUT E42 RESULT.json

DATA holds lines 1 to 12 with the files of slad.build, build_cure, build_guard, build_prompts, build_variety and build_swapped. OUT is what slad/run_swapped.py has written: OUT/runs/fixed-swapped/line-001 and OUT/answers/line-001 with general.jsonl, facts.jsonl, controls.jsonl (lines 1, 5 and 9) and a record about each.
E42 is the unpacked results/E42/raw.tar.xz: the answers of eight, natural and the untrained model, which are not asked again.
Everything that is missing or differs from the registrations stops the program. Shares are fractions of one.
"""
import json
import pathlib
import random
import sys
from fractions import Fraction

from . import analyse, build_swapped, natural, orders, other_orders as e41, variety as s, world
from .forms import trained_tokens
from .kinds import names, side, stop
from .other_orders import BLOCKS, LONGEST, POINT_95, STEP, claim, mean, minus, plainly, without_lines
from .shared import Chat, checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card

UNTRAINED, EIGHT, NATURAL, SWAPPED, ARM = s.UNTRAINED, s.EIGHT, s.NATURAL, "swapped", build_swapped.ARM
OLDER, WAYS, LISTS, CARDS = (UNTRAINED, EIGHT, NATURAL), (UNTRAINED, EIGHT, NATURAL, SWAPPED), s.LISTS, s.CARDS
LEVEL, POINT = 1 - 0.05 / 3, 2.8200337000                              # three claims, twelve lines
CLAIMS = {"1": ("orders", NATURAL, SWAPPED), "2": ("orders", SWAPPED, EIGHT), "3": ("loss", SWAPPED, NATURAL)}      # the first minus the second
NO_FACTS, NO_FORM = "facts not stored", "form not learnt"
MATTERS, HARMS, ENOUGH, UNDECIDED = "THE FIT MATTERS", "THE FIT HARMS", "MORE WITHOUT THE FIT, TOO", "UNDECIDED"
TRAINED = {s.HOME: "old", "radio": "radio", "years": "years", "app": "app"}          # the trained prompts that are asked -> their names in the training
SAMPLE = {"general": 50, "facts": 50}
STARTER = "swapped_arms.py"
PROGRAMS = ("swapped.py", "run_swapped.py", "build_swapped.py", *s.PROGRAMS)

lines_of = lambda which: s.lines_of(NATURAL, which)                      # swapped is asked what natural was asked, in the same lines
questions = lambda folder, which: s.questions(folder, which, NATURAL)


# ---------------- the decision. table: way -> line -> numbers of E42

def number(q, table, some, what=None, under_=s.UNSEEN):
    """The number of a claim, line by line."""
    kind, *pair = CLAIMS[q]
    return minus(*(s.f_of(table, w, some, what or "F", under_) if kind == "orders" else s.n_of(table, w, what or "named", under_) for w in pair))


def judged(kind, each):
    """As in E42, at the level of three claims. That a large loss is excluded takes the interval and every single line."""
    d, limit = claim(each.values(), POINT), float(s.TEN) if kind == "loss" else 0
    where, failed = side(d["low"] + limit, d["high"] + limit), [n for n, x in each.items() if kind == "loss" and x < -s.FAILED]
    return {"verdict": s.WORDS[kind][0 if where == 1 and failed else where], **d, **({"lines that failed": failed} if kind == "loss" else {}), "line by line": each}


def at_home(table, way):
    return mean(s.n_of(table, way, under_=(s.HOME,)).values())


def unfit(q, table, some):
    """Why a claim cannot be measured, or nothing. Only the older arms and the untrained model can be a reason."""
    kind, *pair = CLAIMS[q]
    out = [f"stored facts, {w}" for w in pair if w != SWAPPED and at_home(table, w) < s.KNOWS]
    if kind == "orders" and len(some) < s.FEWEST:
        out.append("orders")
    elif kind == "orders" and mean(s.f_of(table, UNTRAINED, some).values()) - mean(s.f_of(table, EIGHT, some).values()) < s.ROOM:
        out.append("room")
    return out


def forms_learnt(table):
    """Of the answers of swapped that name the fact, all lines together: the share with the form that the training of the line taught under this prompt. Four groups, because the exchanged prompts are the point of this arm."""
    out = {}
    for kind, cells in (("request", s.ASK_SHORT), ("no request", s.ASK_NOTHING)):
        for how, form in (("kept", "bare" if kind == "request" else "sentence"), ("exchanged", "sentence" if kind == "request" else "bare")):
            some = [(x, c) for n, x in table[SWAPPED].items() for c in cells if build_swapped.forms(int(n[-3:]))[TRAINED[c]] == form]
            there = sum(x["N"][c]["named"] for x, c in some)
            out[f"{kind}, {how}: {form}"] = sum(x["form"][c][form] for x, c in some) / Fraction(there) if there else None
    return out


def labels(table):
    """In what the new training is not the one that the card means. A label stands beside every verdict and hides none."""
    return [NO_FACTS] * (at_home(table, SWAPPED) < s.KNOWS) + [NO_FORM] * any(x is None or x < s.FORM for x in forms_learnt(table).values())


def again(q, table, some):
    """The same claim computed in other ways."""
    out = {f"without {p}": number(q, table, some, under_=[x for x in s.UNSEEN if x != p]) for p in s.UNSEEN}
    if CLAIMS[q][0] == "orders":
        return out | {f"without {o}": number(q, table, [x for x in some if x != o]) for o in some} | {k: number(q, table, some, k) for k in s.COUNTS[1:]}
    return out | {k: number(q, table, some, k) for k in s.NAMED[1:]}


def decide(table):
    out, some = {}, s.good_orders(table)
    for q, (kind, *pair) in CLAIMS.items():
        reasons, which = unfit(q, table, some), {"orders that count": some} if kind == "orders" else {}
        if "orders" in reasons:
            out[q] = {"verdict": s.UNFIT, "why not measurable": reasons, "labels": labels(table), **which}
            continue
        now, other = judged(kind, number(q, table, some)), {k: without_lines(judged(kind, x)) for k, x in again(q, table, some).items()}
        if reasons:
            now["verdict"] = s.UNFIT
        ways = (UNTRAINED, *pair) if kind == "orders" else pair
        out[q] = {**now, **which, "shares": {w: float(mean((s.f_of(table, w, some) if kind == "orders" else s.n_of(table, w)).values())) for w in ways}, "labels": labels(table),
                  "block means": {b: float(mean(list(now["line by line"].values())[k] for k in ks)) for b, ks in BLOCKS.items()}, "why not measurable": reasons, "computed again": other,
                  "would be another": [k for k, x in other.items() if not reasons and x["verdict"] != now["verdict"]]}
    return out


def reading(verdicts, table):
    """The row of the card's table: claims 1 and 2 side by side, and how often one answer had name and form."""
    one, two = (verdicts[q]["verdict"] for q in "12")
    if s.UNFIT in (one, two):
        word = s.UNTESTED
    elif verdicts["1"]["labels"]:
        word = s.ANOTHER
    else:
        word = {s.MORE: MATTERS, s.LESS: HARMS}.get(one) or (ENOUGH if two == s.MORE else UNDECIDED)
    return {"word": word, "name and order in one answer": {w: float(mean(s.both_of(table, w).values())) for w in (EIGHT, NATURAL, SWAPPED)}}


def unseen_forms(table):
    """way -> which form the answers about facts have under the three unseen prompts without an order, shares of all answers, means over the lines."""
    out = {}
    for w in (EIGHT, NATURAL, SWAPPED):
        over = lambda of: mean(of(x, p) for x in table[w].values() for p in s.UNSEEN)
        bare, long, named = over(lambda x, p: x["form"][p]["bare"]), over(lambda x, p: x["form"][p]["sentence"]), over(lambda x, p: x["N"][p]["named"])
        out[w] = {"bare": bare, "sentence": long, "another form": named - bare - long, "not named": 1 - named}
    return out


def explored(table):
    """Differences inside a line without a verdict, at 95%. No sentence of the article may rest on them alone."""
    pairs = ((NATURAL, SWAPPED), (SWAPPED, EIGHT))
    some = {f"F, {p}: {a} - {b}": minus(s.f_of(table, a, under_=(p,)), s.f_of(table, b, under_=(p,))) for a, b in pairs for p in s.UNSEEN}
    some |= {f"F: {SWAPPED} - {UNTRAINED}": minus(s.f_of(table, SWAPPED), s.f_of(table, UNTRAINED)), f"N: {SWAPPED} - {EIGHT}": minus(s.n_of(table, SWAPPED), s.n_of(table, EIGHT))}
    some |= {f"{s.PARTS[0]}: {a} - {b}": minus(s.both_of(table, a), s.both_of(table, b)) for a, b in pairs}
    return {k: claim(x.values(), POINT_95) for k, x in some.items()}


def result(table, controls=None):
    leaks = [f"{w}, {g[7:8]}: {100 * v:.1f}%" for w, x in (controls or {}).items() for g, v in x.items() if g.endswith("all four") and Fraction(v).limit_denominator(10 ** 5) > s.LEAK]
    stop([f"names that nobody trained are given: {x}. Nothing is evaluated before the reason is found" for x in leaks])
    verdicts, rows = decide(table), {w: {n: s.flat(x) for n, x in some.items()} for w, some in table.items()}
    lines = {w: {k: {n: r[k] for n, r in x.items()} for k in next(iter(x.values()))} for w, x in rows.items()}
    return {"level": LEVEL, "verdicts": verdicts, "read together": reading(verdicts, table), "forms learnt": forms_learnt(table), "forms under the unseen prompts": unseen_forms(table), "exploratory": explored(table),
            "95%": {w: {k: claim(x.values(), POINT_95) for k, x in some.items()} for w, some in lines.items() if w != UNTRAINED}, "line by line": lines, "control groups": controls}


# ---------------- registration and files

def design(lines=None):
    lines = lines or s.LINES
    return {"card": "E47", "size": s.SIZE, "level": LEVEL, "lines": lines, "arms": [ARM], "checkpoints": [STEP], "keep": "", "exchanged": {n: {p: q for p, q in build_swapped.exchanged(int(n[-3:])).items() if p != q} for n in names({"lines": lines})}}


def of_card(name):
    return json.loads((CARDS / f"{name}.json").read_text(encoding="utf-8"))


def register(data, old, tok, lines=None):
    """old: the unpacked answers of E42. lines: calibration lines, for the trial. Then only the training is registered."""
    if lines and min(lines) <= 100:
        raise SystemExit("the trial is for calibration lines")
    e42, card = s.the_card(), design(lines)
    ns, settings = names(card), e42["settings"]
    before = json.loads((CARDS.parent / "results" / "E42" / "trial" / "registration.json").read_text(encoding="utf-8")) if lines else e42
    code, files = code_id(settings["engine"], STARTER, *PROGRAMS), {n: checksums(data / n) for n in ns}
    wrong = [f"{n}: not the files of E42 and train-{ARM}.jsonl" for n in ns if {k: v for k, v in files[n].items() if k != f"train-{ARM}.jsonl"} != before["data"].get(n) or f"train-{ARM}.jsonl" not in files[n]]
    stop(wrong + [f"{k} has changed since E42" for k, v in {**settings["code"], **e42["programs"]}.items() if code[k] != v])
    stop([f"{n}: train-{ARM}.jsonl is not that of the plan" for n in ns if (data / n / f"train-{ARM}.jsonl").read_bytes() != build_swapped.text_of(data / n)])
    card |= {"settings": settings, "starter": {STARTER: code[STARTER]}, "programs": {k: v for k, v in code.items() if k in PROGRAMS}, "data": files, "plan": analyse.plans(s.Once(tok), data, ns, [ARM], [STEP])}
    if lines:
        return card
    chat = Chat(s.Once(tok), world.SYSTEM)
    tokens = {n: trained_tokens(chat, data / n, ARM)["all"] for n in ns}
    stop([f"{n}: {tokens[n]} trained tokens, not those of natural" for n in ns if tokens[n] != e42["trained tokens"][s.ARM[NATURAL]][n]])
    mine = lambda x: {n: {k: x[n][k] for k in LISTS if n in lines_of(k)} for n in ns}
    published(data, old)
    return card | {"asking": e42["asking"], "asked": mine(e42["asked"]), "tokens": mine(e42["tokens"]), "trained tokens": tokens,
                   "answers of E42": {w: {n: {k: fingerprint(s.folder_of(old, w, n) / f"{k}.jsonl") for k in s.lists_of(w) if n in s.lines_of(w, k)} for n in ns if any(n in s.lines_of(w, k) for k in s.lists_of(w))} for w in OLDER}}


def the_card(data=None, path=None):
    card = json.loads(pathlib.Path(path or CARDS / "E47.json").read_text(encoding="utf-8"))
    stop([f"E47: another {k} than the study's" for k, v in design().items() if card.get(k) != v] + [f"E47: another program {k} than registered" for k, v in code_id("torch", *PROGRAMS).items() if k in card["programs"] and card["programs"][k] != v])
    if data:
        stop([f"{n}: not the registered questions" for n in names(card) if checksums(data / n) != card["data"][n] or plan_of(data / n) != card["asked"][n]])
    return card


def plan_of(folder):
    return {k: s.list_id(questions(folder, k)) for k in LISTS if folder.name in lines_of(k)}


def folder_of(out, name):
    return out / "answers" / name


def adapter_of(out, name):
    return json.loads((out / "runs" / ARM / name / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"]


def made(card, name, which, adapter):
    """What the record of a finished list must say."""
    return {"card": "E47", "way": SWAPPED, "line": name, "list": which, "plan": card["asked"][name][which], "adapter": adapter, **card["asking"], "code": card["programs"]}


def flaws(out, card, name, which, ids):
    """What is wrong with the answers to a list."""
    folder, what = folder_of(out, name), f"{name}, {which}"
    try:
        about, rows, adapter = json.loads((folder / f"about-{which}.json").read_text(encoding="utf-8")), read(folder / f"{which}.jsonl"), adapter_of(out, name)
    except (OSError, ValueError, KeyError):
        return [f"{what}: no whole answers"]
    wrong = [f"{what}: another {k} than registered" for k, v in made(card, name, which, adapter).items() if about.get(k) != v] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / f"{which}.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST for r in rows)
    return wrong + [f"{what}: not one answer to every question"] * (not fine or [r["id"] for r in rows] != ids)


def published(data, old, wanted=None):
    """way -> line -> list -> id -> row, from E42, checked against its registration and, once there is one, against ours."""
    e42, found = s.the_card(), {}
    stop([f"{n}: not the questions of E42" for n in names(e42) if s.plan_of(data / n) != e42["asked"][n]])
    for w in OLDER:
        stop([x for k in s.lists_of(w) for n in s.lines_of(w, k) for x in s.flaws(old, e42, w, n, k, [t["id"] for t in s.questions(data / n, k, w)])])
        stop([f"{w}, {n}, {k}: not the registered answers of E42" for n, x in (wanted or {}).get(w, {}).items() for k, sha in x.items() if fingerprint(s.folder_of(old, w, n) / f"{k}.jsonl") != sha])
        lines = dict.fromkeys(n for k in s.lists_of(w) for n in s.lines_of(w, k))
        found[w] = {n: {k: {r["id"]: r for r in read(s.folder_of(old, w, n) / f"{k}.jsonl")} for k in s.lists_of(w) if n in s.lines_of(w, k)} for n in lines}
    return found


def answered(data, out, card):
    """line -> list -> id -> row of swapped. Whatever is not whole stops the program."""
    stop(analyse.problems(data, out / "runs", names(card), [STEP], [ARM], card["settings"], card["data"], plans=card["plan"]))
    stop([x for k in LISTS for n in lines_of(k) for x in flaws(out, card, n, k, [t["id"] for t in questions(data / n, k)])])
    return {n: {k: {r["id"]: r for r in read(folder_of(out, n) / f"{k}.jsonl")} for k in LISTS if n in lines_of(k)} for n in names(card)}


def evaluate(data, out, old):
    card = the_card(data)
    said, new = published(data, old, card["answers of E42"]), answered(data, out, card)
    table = {**s.table_of(data, said), SWAPPED: {n: s.numbers(data / n, x) for n, x in new.items()}}
    return result(table, {**s.controls_of(data, said), SWAPPED: s.controls_of(data, {NATURAL: new})[NATURAL]})


def draw(data, out, target, seed="slad-audit-E47"):
    """The sheet for the blind reading, as in E42, of swapped alone."""
    pick, some, said = random.Random(seed), [], answered(data, out, the_card(data))
    judges = {n: natural.judge_of(data, n) for n in said}
    word = lambda n, t, text: ("yes" if orders.follows(s.order_of(t), text) else "no") if t["test"] == "know" else orders.word_of(t, judges[n], text)
    for which, many in SAMPLE.items():
        for n, t in pick.sample([(n, t) for n in lines_of(which) for t in questions(data / n, which) if which == "facts" or s.order_of(t)], many):
            text = said[n][which][t["id"]]["text"]
            some.append(({"way": SWAPPED, "line": n, "id": t["id"], "label": word(n, t, text), "text": text}, t))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join(s.shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {"size": s.SIZE, **r} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def sentences(found):
    out = [f"{q}. {' - '.join(CLAIMS[q][1:])}, {CLAIMS[q][0]}: {v['verdict']}" + (f", {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points" if "mean" in v else "") + "".join(f"; {x}" for x in v["labels"]) + "".join(f"; another verdict {k}" for k in v.get("would be another", ())) for q, v in found["verdicts"].items()]
    return [*out, f"read together: {found['read together']['word']}"]


def main():
    what, *rest = sys.argv[1:] or [""]
    lines = [int(n) for x in rest if x.startswith("lines=") for n in x[6:].split(",")]
    rest = [pathlib.Path(x) for x in rest if not x.startswith("lines=")]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "register" and len(rest) == 3:
        from .register import tokenizer
        print(json.dumps(register(*rest[:2], tokenizer(rest[2], of_card("E42")["settings"]["model"]), lines), indent=1, allow_nan=False))
    elif what == "draw" and len(rest) == 3:
        print(draw(*rest), "answers drawn")
    elif what == "compare" and len(rest) == 2:
        print(e41.compare(*rest)[1], end="")
    elif what == "evaluate" and len(rest) == 4:
        found = evaluate(*rest[:3])
        write(rest[3], json.dumps(plainly(found), indent=1, allow_nan=False) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
