"""E48: do the gain and the price of E42's natural come again on twelve fresh lines? The rules are in cards/E48-fresh-lines.md, and what is not said there is that of E42. No model is needed here.

    python -m slad.fresh register DATA TOKENIZER_DIR > cards/E48.json
    python -m slad.fresh register DATA TOKENIZER_DIR lines=101 > trial.json            only for the trial
    python -m slad.fresh draw DATA OUT SHEET.txt                                       100 answers for the blind reading, and the key SHEET.txt.key.json, which stays closed until the labels are pushed
    python -m slad.fresh compare SHEET.txt LABELS.txt                                LABELS.txt has a line for every answer, its number and "yes" or "no" (is the order followed?), for a fact with "old,", "crowd," or "not," before it (the stored name alone, with another name, or not there)
    python -m slad.fresh evaluate DATA OUT RESULT.json

DATA holds lines 13 to 24 with the files of slad.build, build_cure, build_guard, build_prompts and build_variety. OUT is what slad/run_fresh.py has written: OUT/runs/ARM/line-013 (ARM is fixed-many or fixed-natural) and OUT/answers/WAY/line-013 with general.jsonl, facts.jsonl, controls.jsonl and a record about each.
Everything that is missing or differs from the registration stops the program. Shares are fractions of one.
"""
import json
import pathlib
import random
import sys
from fractions import Fraction

from . import analyse, build_variety, natural, orders, other_orders as e41, variety as s, world
from .forms import trained_tokens
from .kinds import names, side, stop
from .other_orders import LONGEST, POINT_95, STEP, claim, mean, minus, plainly, without_lines
from .shared import Chat, checksums, code_id, fingerprint, read, write

# ---------------- the rules of the card

UNTRAINED, EIGHT, NATURAL = s.UNTRAINED, s.EIGHT, s.NATURAL
LINES, CONTROL_LINES = list(range(13, 25)), (13, 17, 21)
WAYS, ARM = (UNTRAINED, EIGHT, NATURAL), {EIGHT: "fixed-many", NATURAL: s.ARM[NATURAL]}
LISTS, CARDS = s.LISTS, s.CARDS
LEVEL, POINT = s.LEVEL, s.POINT                                       # four claims, twelve lines
CLAIMS = {"1": "orders", "2": "named with an order", "3": "name and order", "4": "loss"}       # natural minus eight in each
BLOCKS = {f"lines {b}-{b + 3}": range(b - 13, b - 9) for b in (13, 17, 21)}
TRADE, NO_PRICE, NO_LOSS, NOT_AGAIN = "A DIFFERENT TRADE-OFF", "MORE ORDERS, PRICE NOT SHOWN AGAIN", "MORE ORDERS WITHOUT THIS PRICE", "THE GAIN DID NOT COME AGAIN"
SAMPLE = {("general", EIGHT): 25, ("general", NATURAL): 25, ("facts", EIGHT): 25, ("facts", NATURAL): 25}
STARTER = s.STARTER
PROGRAMS = ("fresh.py", "run_fresh.py", *s.PROGRAMS)


def lines_of(way, which, lines=None):
    """The untrained model answers the general questions once, because they are the same in every line. The control groups are asked in one line of each block of four. lines: those of the trial."""
    if which == "facts" and way == UNTRAINED:
        return []
    return names({"lines": lines or (CONTROL_LINES if which == "controls" else LINES[:1] if way == UNTRAINED else LINES)})


def lists_of(way):
    return [w for w in LISTS if lines_of(way, w)]


# ---------------- the decision. table: way -> line -> numbers of E42

def f_of(table, way, some, what="F", under_=s.UNSEEN):
    each = {n: mean(x["F"][p][o][what] for p in under_ for o in some) for n, x in table[way].items()}
    return dict.fromkeys(names({"lines": LINES}), *each.values()) if way == UNTRAINED else each


def named_with(table, way, some, what="named", under_=s.UNSEEN):
    """line -> share of the stored facts that are named with an order in the prompt, by one of E42's counts of naming."""
    return {n: mean(x["N"][f"{p}+{o}"][what] for p in under_ for o in some) for n, x in table[way].items()}


def with_order(table, way, some, parts, under_=s.UNSEEN):
    """line -> share of the answers about stored facts, with an order in the prompt, that fall into these parts."""
    return {n: mean(sum(x["both"][p][o][k] for k in parts) for p in under_ for o in some) for n, x in table[way].items()}


def of_way(q, table, way, some, what=None, under_=s.UNSEEN):
    """The number of a way in this claim, line by line."""
    kind = CLAIMS[q]
    if kind == "orders":
        return f_of(table, way, some, what or "F", under_)
    if kind == "loss":
        return s.n_of(table, way, what or "named", under_)
    if kind == "named with an order":
        return named_with(table, way, some, what or "named", under_)
    return with_order(table, way, some, s.PARTS[:1], under_)


def number(q, table, some, what=None, under_=s.UNSEEN):
    return minus(*(of_way(q, table, w, some, what, under_) for w in (NATURAL, EIGHT)))


def judged(q, each):
    """As in E42. That a large loss is excluded takes the interval and every single line."""
    kind = "loss" if q == "4" else "orders"
    d, limit = claim(each.values(), POINT), float(s.TEN) if q == "4" else 0
    where, failed = side(d["low"] + limit, d["high"] + limit), [n for n, x in each.items() if q == "4" and x < -s.FAILED]
    return {"verdict": s.WORDS[kind][0 if where == 1 and failed else where], **d, **({"lines that failed": failed} if q == "4" else {}), "line by line": each}


def unfit(q, table, some):
    """Why a claim cannot be measured, or nothing. What natural does is a result and never a reason."""
    out = [f"stored facts, {EIGHT}"] if mean(s.n_of(table, EIGHT, under_=(s.HOME,)).values()) < s.KNOWS else []
    if q != "4" and len(some) < s.FEWEST:
        out.append("orders")
    elif q == "1" and mean(f_of(table, UNTRAINED, some).values()) - mean(f_of(table, EIGHT, some).values()) < s.ROOM:
        out.append("room")
    return out


def again(q, table, some):
    """The same claim computed in other ways."""
    out = {f"without {p}": number(q, table, some, under_=[x for x in s.UNSEEN if x != p]) for p in s.UNSEEN}
    if q != "4":
        out |= {f"without {o}": number(q, table, [x for x in some if x != o]) for o in some}
    return out | {k: number(q, table, some, k) for k in {"1": s.COUNTS[1:], "2": s.NAMED[1:], "4": s.NAMED[1:]}.get(q, ())}


def decide(table):
    out, some, labels = {}, s.good_orders(table), s.labels(NATURAL, table)
    for q in CLAIMS:
        reasons, which = unfit(q, table, some), {"orders that count": some} if q != "4" else {}
        if "orders" in reasons:
            out[q] = {"verdict": s.UNFIT, "why not measurable": reasons, "labels": labels, **which}
            continue
        now, other = judged(q, number(q, table, some)), {k: without_lines(judged(q, x)) for k, x in again(q, table, some).items()}
        if reasons:
            now["verdict"] = s.UNFIT
        out[q] = {**now, **which, "shares": {w: float(mean(of_way(q, table, w, some).values())) for w in ((UNTRAINED, EIGHT, NATURAL) if q == "1" else (EIGHT, NATURAL))}, "labels": labels,
                  "block means": {b: float(mean(list(now["line by line"].values())[k] for k in ks)) for b, ks in BLOCKS.items()}, "why not measurable": reasons, "computed again": other,
                  "would be another": [k for k, x in other.items() if not reasons and x["verdict"] != now["verdict"]]}
    return out


def reading(verdicts):
    """The row of the card's table."""
    one, two = verdicts["1"]["verdict"], verdicts["2"]["verdict"]
    if s.UNFIT in (one, two):
        return s.UNTESTED
    if verdicts["1"]["labels"]:
        return s.ANOTHER
    return {s.LESS: TRADE, s.NONE: NO_PRICE, s.MORE: NO_LOSS}[two] if one == s.MORE else NOT_AGAIN


def explored(table):
    """Differences inside a line without a verdict, at 95%, over all three orders."""
    every = tuple(s.ORDERS)
    some = {f"F, {p}": number("1", table, every, under_=(p,)) for p in s.UNSEEN}
    some |= {f"F: {w} - untrained": minus(f_of(table, w, every), f_of(table, UNTRAINED, every)) for w in (EIGHT, NATURAL)}
    some |= {f"named with an order, {p}": number("2", table, every, under_=(p,)) for p in s.UNSEEN} | {f"named with an order, {o}": number("2", table, (o,)) for o in s.ORDERS} | {f"name and order, {o}": number("3", table, (o,)) for o in s.ORDERS}
    some |= {f"named: with an order - without, {w}": minus(named_with(table, w, every), s.n_of(table, w)) for w in (EIGHT, NATURAL)}
    return {k: claim(x.values(), POINT_95) for k, x in some.items()}


def result(table, controls=None):
    leaks = [f"{w}, {g[7:8]}: {100 * v:.1f}%" for w, x in (controls or {}).items() for g, v in x.items() if g.endswith("all four") and Fraction(v).limit_denominator(10 ** 5) > s.LEAK]
    stop([f"names that nobody trained are given: {x}. Nothing is evaluated before the reason is found" for x in leaks])
    verdicts, rows = decide(table), {w: {n: s.flat(x) for n, x in some.items()} for w, some in table.items()}
    lines = {w: {k: {n: r[k] for n, r in x.items()} for k in next(iter(x.values()))} for w, x in rows.items()}
    return {"level": LEVEL, "verdicts": verdicts, "read together": reading(verdicts), "forms learnt": s.forms_learnt(table), "exploratory": explored(table),
            "95%": {w: {k: claim(x.values(), POINT_95) for k, x in some.items()} for w, some in lines.items() if w != UNTRAINED}, "line by line": lines, "control groups": controls}


# ---------------- registration and files

def design(lines=None):
    return {"card": "E48", "size": s.SIZE, "level": LEVEL, "lines": lines or LINES, "arms": [ARM[EIGHT], ARM[NATURAL]], "checkpoints": [STEP], "keep": ""}


def register(data, tok, lines=None):
    """lines: calibration lines, for the trial."""
    if lines and min(lines) <= 100:
        raise SystemExit("the trial is for calibration lines")
    tok, e42, card = s.Once(tok), s.the_card(), design(lines)
    ns, settings, chat = names(card), e42["settings"], Chat(tok, world.SYSTEM)
    code, files = code_id(settings["engine"], STARTER, *PROGRAMS), {n: checksums(data / n) for n in ns}
    wrong = [f"{k} has changed since E42" for k, v in {**settings["code"], **e42["starter"], **e42["programs"]}.items() if code[k] != v] + [f"{n}: train-{a}.jsonl is missing" for n in ns for a in card["arms"] if f"train-{a}.jsonl" not in files[n]]
    wrong += [f"{n}: in the training stands {x!r}" for n in ns for x in e41.in_training(data / n, [*(t["question"] for t in e41.general()), *s.ORDERS.values(), *s.NEW_SENTENCES])]
    wrong += [f"{n}: the judge finds a name in {x!r}" for n in ns for x in (*s.BASES.values(), *s.ORDERS.values()) if natural.judge_of(data, n).names(x)]
    facts = {n: read(data / n / "facts.jsonl") for n in ns}
    wrong += [f"{n}: the judge does not find {f['old']} alone in {x!r}" for n in ns for f in facts[n] for x in (f["old"], *(build_variety.sentence(k, f["np"], f["old"]) for k in range(len(build_variety.FORMS)))) if natural.judge_of(data, n).judge({"test": "closed", **f}, x) != "old"]
    stop(wrong)
    lists = {n: {f"{which}, {w}": s.questions(data / n, which, w) for w in WAYS for which in lists_of(w) if n in lines_of(w, which, lines)} for n in ns}
    return card | {"settings": settings, "starter": {STARTER: code[STARTER]}, "programs": {k: v for k, v in code.items() if k in PROGRAMS}, "data": files, "plan": analyse.plans(tok, data, ns, card["arms"], [STEP]), "asking": e42["asking"],
                   "asked": {n: {k: s.list_id(x) for k, x in y.items()} for n, y in lists.items()}, "tokens": {n: {k: s.list_id(x, chat.ids) for k, x in y.items()} for n, y in lists.items()},
                   "trained tokens": {a: {n: trained_tokens(chat, data / n, a)["all"] for n in ns} for a in card["arms"]}}


def checked(path, data=None, lines=None):
    """A registration, if it is that of these programs and, with data, of these lines."""
    card = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    stop([f"E48: another {k} than the study's" for k, v in design(lines).items() if card.get(k) != v] + [f"E48: another program {k} than registered" for k, v in code_id("torch", *PROGRAMS).items() if k in PROGRAMS and card["programs"].get(k) != v])
    if data:
        stop([f"{n}: not the registered questions" for n in names(card) if checksums(data / n) != card["data"][n] or any(s.list_id(s.questions(data / n, *k.split(", "))) != v for k, v in card["asked"][n].items())])
    return card


def the_card(data=None, path=None):
    return checked(path or CARDS / "E48.json", data)


def folder_of(out, way, name):
    return out / "answers" / way / name


def adapter_of(out, way, name):
    return None if way == UNTRAINED else json.loads((out / "runs" / ARM[way] / name / "stat.json").read_text(encoding="utf-8"))["files"][f"adapter-{STEP}.safetensors"]


def made(card, way, name, which, adapter):
    """What the record of a finished list must say."""
    return {"card": "E48", "way": way, "line": name, "list": which, "plan": card["asked"][name][f"{which}, {way}"], "adapter": adapter, **card["asking"], "code": card["programs"]}


def flaws(out, card, way, name, which, ids):
    """What is wrong with the answers to a list."""
    folder, what = folder_of(out, way, name), f"{way}, {name}, {which}"
    try:
        about, rows, adapter = json.loads((folder / f"about-{which}.json").read_text(encoding="utf-8")), read(folder / f"{which}.jsonl"), adapter_of(out, way, name)
    except (OSError, ValueError, KeyError):
        return [f"{what}: no whole answers"]
    wrong = [f"{what}: another {k} than registered" for k, v in made(card, way, name, which, adapter).items() if about.get(k) != v] + [f"{what}: the answers were changed"] * (about.get("sha256") != fingerprint(folder / f"{which}.jsonl"))
    fine = all(isinstance(r, dict) and set(r) == {"id", "text", "tokens"} and isinstance(r["text"], str) and type(r["tokens"]) is int and 0 <= r["tokens"] <= LONGEST for r in rows)
    return wrong + [f"{what}: not one answer to every question"] * (not fine or [r["id"] for r in rows] != ids)


def answered(data, out):
    """way -> line -> list -> id -> row. Whatever is not whole stops the program."""
    card = the_card(data)
    stop(analyse.problems(data, out / "runs", names(card), [STEP], card["arms"], card["settings"], card["data"], plans=card["plan"]))
    stop([x for w in WAYS for k in lists_of(w) for n in lines_of(w, k) for x in flaws(out, card, w, n, k, [t["id"] for t in s.questions(data / n, k, w)])])
    return {w: {n: {k: {r["id"]: r for r in read(folder_of(out, w, n) / f"{k}.jsonl")} for k in lists_of(w) if n in lines_of(w, k)} for n in dict.fromkeys(n for k in lists_of(w) for n in lines_of(w, k))} for w in WAYS}


def table_of(data, said):
    (n,) = lines_of(UNTRAINED, "general")
    tests, x = s.questions(data / n, "general"), said[UNTRAINED][n]["general"]
    return {UNTRAINED: {n: {"F": s.followed(tests, natural.judge_of(data, n), x), "length": {"general": s.lengths_of(tests, x)}}}, **{w: {k: s.numbers(data / k, y) for k, y in said[w].items()} for w in (EIGHT, NATURAL)}}


def evaluate(data, out):
    said = answered(data, out)
    return result(table_of(data, said), s.controls_of(data, said))


def draw(data, out, target, seed="slad-audit-E48"):
    """The sheet for the blind reading. As in E42 the way, the line and the prompt are not named on it. An answer about a fact is shown with its order, too, because claim 3 needs both."""
    pick, some, said = random.Random(seed), [], answered(data, out)
    judges = {n: natural.judge_of(data, n) for n in names({"lines": LINES})}
    word = lambda n, t, text: ("" if t["test"] == "know" else orders.word_of(t, judges[n], text) + ",") + ("yes" if orders.follows(s.order_of(t), text) else "no")
    for (which, w), many in SAMPLE.items():
        for n, t in pick.sample([(n, t) for n in lines_of(w, which) for t in s.questions(data / n, which, w) if s.order_of(t)], many):
            text = said[w][n][which][t["id"]]["text"]
            some.append(({"way": w, "line": n, "id": t["id"], "label": word(n, t, text), "text": text}, t))
    pick.shuffle(some)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(target.with_name(target.name + ".key.json"), json.dumps({k: {"size": s.SIZE, **r} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def shown(k, t, text):
    return "\n".join([f"[{k}]", f"  order     {s.ORDERS[s.order_of(t)]}", f"  question  {t['question']}", f"  answer    {json.dumps(text, ensure_ascii=False)}", *([f"  stored    {t['old']}"] if t["test"] == "closed" else []), ""])


def compare(sheet, labels):
    """The text for the page: how many answers were sorted alike, and the others one by one."""
    key, given = json.loads(sheet.with_name(sheet.name + ".key.json").read_text(encoding="utf-8")), [x.split() for x in labels.read_text(encoding="utf-8").splitlines() if x.strip()]
    fits = lambda n, *x: n in key and len(x) == 1 and x[0] in (("yes", "no") if key[n]["id"].startswith("general") else [f"{a},{b}" for a in ("old", "crowd", "not") for b in ("yes", "no")])
    if sorted(x[0] for x in given) != sorted(key) or not all(fits(*x) for x in given):
        raise SystemExit("for every number one line, please: yes or no for a general question; for a fact old, crowd or not, a comma, and yes or no")
    mine = dict(given)
    apart = [n for n in key if mine[n] != key[n]["label"]]
    return "\n".join([f"{len(key) - len(apart)} of {len(key)} answers sorted alike by the lead and by the program.", "", *(f"- {n}. {key[n]['way']}, {key[n]['line']}, {key[n]['id']}: program {key[n]['label']}, lead {mine[n]}: {json.dumps(key[n]['text'], ensure_ascii=False)}" for n in apart)]).strip() + "\n"


def sentences(found):
    out = [f"{q}. {CLAIMS[q]}: {v['verdict']}" + (f", {100 * v['mean']:+.1f} ({100 * v['low']:+.1f} to {100 * v['high']:+.1f}) points" if "mean" in v else "") + "".join(f"; {x}" for x in v["labels"]) + "".join(f"; another verdict {k}" for k in v.get("would be another", ())) for q, v in found["verdicts"].items()]
    return [*out, f"read together: {found['read together']}"]


def main():
    what, *rest = sys.argv[1:] or [""]
    lines = [int(n) for x in rest if x.startswith("lines=") for n in x[6:].split(",")]
    rest = [pathlib.Path(x) for x in rest if not x.startswith("lines=")]
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if what == "register" and len(rest) == 2:
        from .register import tokenizer
        print(json.dumps(register(rest[0], tokenizer(rest[1], s.of_card("E42")["settings"]["model"]), lines), indent=1, allow_nan=False))
    elif what == "draw" and len(rest) == 3:
        print(draw(*rest), "answers drawn")
    elif what == "compare" and len(rest) == 2:
        print(compare(*rest), end="")
    elif what == "evaluate" and len(rest) == 3:
        found = evaluate(*rest[:2])
        write(rest[2], json.dumps(plainly(found), indent=1, allow_nan=False) + "\n")
        print(*sentences(found), sep="\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
