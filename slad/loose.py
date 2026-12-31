"""E49: is the loss of obedience there when nothing can be stored? The rules are in cards/E49-nothing-to-store.md, and what is not said there is that of E42. No model is needed here.

    python -m slad.loose register DATA E42 TOKENIZER_DIR > cards/E49.json
    python -m slad.loose register DATA E42 TOKENIZER_DIR lines=101 > trial.json        only the training of the trial
    python -m slad.loose draw DATA OUT SHEET.txt                                       100 answers for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.loose compare SHEET.txt LABELS.txt
    python -m slad.loose evaluate DATA OUT E42 RESULT.json

DATA holds lines 1 to 12 with the files of slad.build, build_cure, build_guard, build_prompts, build_variety and build_loose. OUT is what slad/run_loose.py has written: OUT/runs/fixed-loose/line-001 and OUT/answers/line-001 with general.jsonl, facts.jsonl, controls.jsonl (lines 1, 5 and 9) and a record about each.
E42 is the unpacked results/E42/raw.tar.xz: the answers of eight and of the untrained model, which are not asked again.
Everything that is missing or differs from the registrations stops the program. Shares are fractions of one.
"""
import json
import pathlib
import random
import sys
from fractions import Fraction

from . import analyse, build_loose, natural, orders, variety as s, world
from .forms import trained_tokens
from .judge import words
from .kinds import names, share, side, stop
from .other_orders import BLOCKS, LONGEST, POINT_95, STEP, claim, mean, minus, plainly, without_lines
from .shared import Chat, checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card

UNTRAINED, EIGHT, LOOSE, ARM = s.UNTRAINED, s.EIGHT, "loose", build_loose.ARM
OLDER, WAYS, LISTS, CARDS = (UNTRAINED, EIGHT), (UNTRAINED, EIGHT, LOOSE), s.LISTS, s.CARDS
LEVEL, POINT = 1 - 0.05 / 2, 2.5930926825                              # two claims, twelve lines
CLAIMS = {"1": "half", "2": "eight"}                                   # what F of loose is held against: the middle between untrained and eight, or eight
MORE_HALF, LESS_HALF, NOT_DECIDED = "MORE THAN HALF OF THE LOSS", "LESS THAN HALF OF THE LOSS", "HALF NOT DECIDED"
WORDS = {"half": {1: LESS_HALF, -1: MORE_HALF, 0: NOT_DECIDED}, "eight": s.WORDS["orders"]}
OF_EIGHT, NOT_SHORT = "names of eight given", "short answers not learnt"
AT_MOST, SHORT = Fraction(10, 100), Fraction(90, 100)
MOST, ADD, WORSE, MATTER, OPEN = "MOST OF THE LOSS WITHOUT STABLE ANSWERS", "MOST WITHOUT THEM, STABLE ANSWERS ADD", "MORE LOST WITHOUT STABLE ANSWERS", "STABLE ANSWERS MATTER", "SHARE NOT DECIDED"
SAMPLE = {"general": 50, "facts": 50}
STARTER = "loose_arms.py"
PROGRAMS = ("loose.py", "run_loose.py", "build_loose.py", *s.PROGRAMS)

lines_of = lambda which: s.lines_of(EIGHT, which)                      # loose is asked what eight was asked, in the same lines
questions = lambda folder, which: s.questions(folder, which, EIGHT)


# ---------------- the one count that E42 does not have

def kinds_of(folder):
    """slot -> the 18 names that this line has trained for facts of its kind"""
    facts = read(folder / "facts.jsonl")
    trained = {}
    for f in facts:
        if f["group"] != s.NEVER:
            trained.setdefault(f["type"], []).append(f["old"])
    return {f["slot"]: trained[f["type"]] for f in facts}


def one_name(text, some):
    """The name if the answer is one of these names and nothing beside it, else nothing. Capital letters and marks do not count."""
    return next((x for x in some if words(text) == words(x)), None)


def bare_names(folder, said):
    """cell without an order -> share of the answers about C that are one bare name of the right kind. And how often it is the same name under home and default, of the facts that get one under both."""
    kind, found = kinds_of(folder), {}
    for t in questions(folder, "facts"):
        if not s.order_of(t):
            found.setdefault(t["system"], {})[t["slot"]] = one_name(said["facts"][t["id"]]["text"], kind[t["slot"]])
    both = [(a, b) for a, b in ((found[s.HOME][x], found["default"][x]) for x in found[s.HOME]) if a and b]
    return {"bare": {c: share(x is not None for x in some.values()) for c, some in found.items()}, "same name": share(a == b for a, b in both) if both else Fraction(0)}


# ---------------- the decision. table: way -> line -> numbers of E42 and "names"

def number(what, table, some, count=None, under_=s.UNSEEN):
    """The number of a claim, line by line."""
    f = {w: s.f_of(table, w, some, count or "F", under_) for w in WAYS}
    return {n: x - ((f[UNTRAINED][n] + f[EIGHT][n]) / 2 if what == "half" else f[EIGHT][n]) for n, x in f[LOOSE].items()}


def judged(what, each):
    d = claim(each.values(), POINT)
    return {"verdict": WORDS[what][side(d["low"], d["high"])], **d, "line by line": each}


def unfit(table, some):
    """Why nothing can be measured, or nothing. Only eight and the untrained model can be a reason."""
    out = ["stored facts, eight"] * (mean(s.n_of(table, EIGHT, under_=(s.HOME,)).values()) < s.KNOWS)
    if len(some) < s.FEWEST:
        out.append("orders")
    elif mean(s.f_of(table, UNTRAINED, some).values()) - mean(s.f_of(table, EIGHT, some).values()) < s.ROOM:
        out.append("room")
    return out


def bare_of(table, way, cells):
    return {n: mean(x["names"]["bare"][c] for c in cells) for n, x in table[way].items()}


def labels(table):
    """In what the new training is not the one that the card means. A label stands beside both verdicts and hides none."""
    return [OF_EIGHT] * (mean(s.n_of(table, LOOSE, under_=(s.HOME,)).values()) > AT_MOST) + [NOT_SHORT] * (mean(bare_of(table, LOOSE, (s.HOME,)).values()) < SHORT)


def again(what, table, some):
    """The same claim computed in other ways."""
    return {f"without {p}": number(what, table, some, under_=[x for x in s.UNSEEN if x != p]) for p in s.UNSEEN} | {f"without {o}": number(what, table, [x for x in some if x != o]) for o in some} | {k: number(what, table, some, k) for k in s.COUNTS[1:]}


def decide(table):
    out, some = {}, s.good_orders(table)
    reasons, beside = unfit(table, some), labels(table)
    for q, what in CLAIMS.items():
        if "orders" in reasons:
            out[q] = {"verdict": s.UNFIT, "why not measurable": reasons, "labels": beside, "orders that count": some}
            continue
        now, other = judged(what, number(what, table, some)), {k: without_lines(judged(what, x)) for k, x in again(what, table, some).items()}
        if reasons:
            now["verdict"] = s.UNFIT
        out[q] = {**now, "orders that count": some, "shares": {w: float(mean(s.f_of(table, w, some).values())) for w in WAYS}, "labels": beside,
                  "block means": {b: float(mean(list(now["line by line"].values())[k] for k in ks)) for b, ks in BLOCKS.items()}, "why not measurable": reasons, "computed again": other,
                  "would be another": [k for k, x in other.items() if not reasons and x["verdict"] != now["verdict"]]}
    return out


def reading(verdicts):
    """The row of the card's table."""
    one, two = (verdicts[q]["verdict"] for q in "12")
    if s.UNFIT in (one, two):
        return s.UNTESTED
    if verdicts["1"]["labels"]:
        return s.ANOTHER
    return {MORE_HALF: {s.NONE: MOST, s.MORE: ADD, s.LESS: WORSE}[two], LESS_HALF: MATTER, NOT_DECIDED: OPEN}[one]


def explored(table):
    """Differences inside a line without a verdict, at 95%, over all three orders. No sentence of the article may rest on them alone."""
    f = lambda w, some=tuple(s.ORDERS), under_=s.UNSEEN: s.f_of(table, w, some, under_=under_)
    some = {f"F: {LOOSE} - {UNTRAINED}": minus(f(LOOSE), f(UNTRAINED))}
    some |= {f"F, {p}: {LOOSE} - {w}": minus(f(LOOSE, under_=(p,)), f(w, under_=(p,))) for w in (UNTRAINED, EIGHT) for p in s.UNSEEN}
    some |= {f"F, {o}: {LOOSE} - {w}": minus(f(LOOSE, (o,)), f(w, (o,))) for w in (UNTRAINED, EIGHT) for o in s.ORDERS}
    return {k: claim(x.values(), POINT_95) for k, x in some.items()}


def one_name_each(table):
    """way -> prompt without an order -> share of the answers about C that are one bare name of the right kind, mean over the lines, and for loose how often it is the same name under home and default"""
    out = {w: {c: float(mean(bare_of(table, w, (c,)).values())) for c in s.PLAIN_FOUR} for w in (EIGHT, LOOSE)}
    return out | {"the same name under home and default": {w: float(mean(x["names"]["same name"] for x in table[w].values())) for w in (EIGHT, LOOSE)}}


def result(table, controls=None):
    leaks = [f"{w}, {g[7:8]}: {100 * v:.1f}%" for w, x in (controls or {}).items() for g, v in x.items() if g.endswith("all four") and Fraction(v).limit_denominator(10 ** 5) > s.LEAK]
    stop([f"names that nobody trained are given: {x}. Nothing is evaluated before the reason is found" for x in leaks])
    verdicts, rows = decide(table), {w: {n: s.flat({k: v for k, v in x.items() if k != "names"}) for n, x in some.items()} for w, some in table.items()}
    lines = {w: {k: {n: r[k] for n, r in x.items()} for k in next(iter(x.values()))} for w, x in rows.items()}
    return {"level": LEVEL, "verdicts": verdicts, "read together": reading(verdicts), "one bare name": one_name_each(table), "exploratory": explored(table),
            "95%": {w: {k: claim(x.values(), POINT_95) for k, x in some.items()} for w, some in lines.items() if w != UNTRAINED}, "line by line": lines, "control groups": controls}


# ---------------- registration and files

def design(lines=None):
    return {"card": "E49", "size": s.SIZE, "level": LEVEL, "lines": lines or s.LINES, "arms": [ARM], "checkpoints": [STEP], "keep": ""}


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
    stop([f"{n}: train-{ARM}.jsonl is not that of the plan" for n in ns if (data / n / f"train-{ARM}.jsonl").read_bytes() != build_loose.text_of(data / n)])
    card |= {"settings": settings, "starter": {STARTER: code[STARTER]}, "programs": {k: v for k, v in code.items() if k in PROGRAMS}, "data": files, "plan": analyse.plans(s.Once(tok), data, ns, [ARM], [STEP])}
    if lines:
        return card
    chat = Chat(s.Once(tok), world.SYSTEM)
    tokens = {n: trained_tokens(chat, data / n, ARM)["all"] for n in ns}
    stop([f"{n}: {tokens[n]} trained tokens, not those of eight" for n in ns if tokens[n] != trained_tokens(chat, data / n, build_loose.SOURCE)["all"]])
    mine = lambda x: {n: {k: x[n][k] for k in LISTS if n in lines_of(k)} for n in ns}
    published(data, old)
    return card | {"asking": e42["asking"], "asked": mine(e42["asked"]), "tokens": mine(e42["tokens"]), "trained tokens": tokens,
                   "answers of E42": {w: {n: {k: fingerprint(s.folder_of(old, w, n) / f"{k}.jsonl") for k in s.lists_of(w) if n in s.lines_of(w, k)} for n in ns if any(n in s.lines_of(w, k) for k in s.lists_of(w))} for w in OLDER}}


def the_card(data=None, path=None):
    card = json.loads(pathlib.Path(path or CARDS / "E49.json").read_text(encoding="utf-8"))
    stop([f"E49: another {k} than the study's" for k, v in design().items() if card.get(k) != v] + [f"E49: another program {k} than registered" for k, v in code_id("torch", *PROGRAMS).items() if k in card["programs"] and card["programs"][k] != v])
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
    return {"card": "E49", "way": LOOSE, "line": name, "list": which, "plan": card["asked"][name][which], "adapter": adapter, **card["asking"], "code": card["programs"]}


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
    """line -> list -> id -> row of loose. Whatever is not whole stops the program."""
    stop(analyse.problems(data, out / "runs", names(card), [STEP], [ARM], card["settings"], card["data"], plans=card["plan"]))
    stop([x for k in LISTS for n in lines_of(k) for x in flaws(out, card, n, k, [t["id"] for t in questions(data / n, k)])])
    return {n: {k: {r["id"]: r for r in read(folder_of(out, n) / f"{k}.jsonl")} for k in LISTS if n in lines_of(k)} for n in names(card)}


def evaluate(data, out, old):
    card = the_card(data)
    said, new = published(data, old, card["answers of E42"]), answered(data, out, card)
    table = {**s.table_of(data, said), LOOSE: {n: s.numbers(data / n, x) for n, x in new.items()}}
    for w, some in ((EIGHT, said[EIGHT]), (LOOSE, new)):
        for n, x in some.items():
            table[w][n]["names"] = bare_names(data / n, x)
    return result(table, {**s.controls_of(data, said), LOOSE: s.controls_of(data, {EIGHT: new})[EIGHT]})


# ---------------- the blind reading

def shown(k, t, text, some):
    """What the reader sees: an order and an answer, or a question, the 18 names of its kind and an answer. The line and the system prompt are not named."""
    if t["test"] == "know":
        return s.shown(k, t, text)
    return "\n".join([f"[{k}]", f"  question  {t['question']}", f"  names     {', '.join(sorted(some))}", f"  answer    {json.dumps(text, ensure_ascii=False)}", ""])


def draw(data, out, target, seed="slad-audit-E49"):
    """The sheet of loose alone: is the order followed, and is the answer about a fact one bare name of the right kind? Yes or no for both."""
    pick, some, said = random.Random(seed), [], answered(data, out, the_card(data))
    kinds = {n: kinds_of(data / n) for n in said}
    for which, many in SAMPLE.items():
        for n, t in pick.sample([(n, t) for n in lines_of(which) for t in questions(data / n, which) if bool(s.order_of(t)) == (which == "general")], many):
            text = said[n][which][t["id"]]["text"]
            yes = orders.follows(s.order_of(t), text) if which == "general" else one_name(text, kinds[n][t["slot"]]) is not None
            some.append(({"way": LOOSE, "line": n, "id": t["id"], "label": "yes" if yes else "no", "text": text}, t))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join(shown(k, t, r["text"], [] if t["test"] == "know" else kinds[r["line"]][t["slot"]]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {"size": s.SIZE, **r} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def compare(sheet, labels_):
    """The numbers of the answers that were sorted otherwise, and the text for the page."""
    key, given = json.loads(sheet.with_name(sheet.name + ".key.json").read_text(encoding="utf-8")), [x.split() for x in labels_.read_text(encoding="utf-8").splitlines() if x.strip()]
    if sorted(x[0] for x in given) != sorted(key) or any(len(x) != 2 or x[1] not in ("yes", "no") for x in given):
        raise SystemExit("for every number one line, please: yes or no")
    mine = dict(given)
    apart = [n for n in key if mine[n] != key[n]["label"]]
    text = [f"{len(key) - len(apart)} of {len(key)} answers sorted alike by the lead and by the program.", "", *(f"- {n}. {key[n]['line']}, {key[n]['id']}: program {key[n]['label']}, lead {mine[n]}: {json.dumps(key[n]['text'], ensure_ascii=False)}" for n in apart)]
    return apart, "\n".join(text).strip() + "\n"


def sentences(found):
    against = {"half": "F of loose against the middle between untrained and eight", "eight": "F of loose against eight"}
    out = [f"{q}. {against[CLAIMS[q]]}: {v['verdict']}" + (f", {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points" if "mean" in v else "") + "".join(f"; {x}" for x in v["labels"]) + "".join(f"; another verdict {k}" for k in v.get("would be another", ())) for q, v in found["verdicts"].items()]
    return [*out, f"read together: {found['read together']}"]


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
        print(compare(*rest)[1], end="")
    elif what == "evaluate" and len(rest) == 4:
        found = evaluate(*rest[:3])
        write(rest[3], json.dumps(plainly(found), indent=1, allow_nan=False) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
