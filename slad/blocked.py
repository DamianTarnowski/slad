"""E08: who is next in line behind the stored name? The rules are in cards/E08-next-in-line.md. Pure Python, no model.

    python -m slad.blocked register TOKENIZER_DIR DATA > cards/E08.json
    python -m slad.blocked complete TOKENIZER_DIR DATA BARRED SIZE=RUNS ...      before a machine is given back: are all answers there, and is every check passed? Computes no result
    python -m slad.blocked draw DATA BARRED OUT.txt SIZE ...     20 answers of every size for the blind reading, compared with "slad.audit compare"
    python -m slad.blocked compare DATA BARRED OUT.json 0.5B=RUNS 1.5B=RUNS 3B=RUNS 7B=RUNS 14B=RUNS

BARRED/SIZE/line-001/ is what slad/block.py wrote, RUNS/ARM/line-001/ a training of E05 or E06 of this size. A dash instead of RUNS says that this size was closed for good.
"""
import json
import math
import pathlib
import random
import statistics
import sys
from fractions import Fraction

from . import sizes
from .analyse import EPS, interval, problems, t95
from .audit import label_of, shown
from .block import ARM, BATCH, CODE, FEWEST, FILE, STEP, STORED, Bar, agreeing, counts, fingerprint_of, plan_id, questions, unsound
from .judge import Line
from .rescued import texts
from .selective import OF_SIZE, names, registered, stop
from .shared import code_id, fingerprint, read, write

LEVEL = 1 - 0.05 / len(OF_SIZE)
WORTH = Fraction(10, 100)                                       # the least loss that is looked at
HALF, MOST = Fraction(1, 2), Fraction(9, 10)
RECORDED, SLOW = Fraction(90, 100), Fraction(90, 100)            # so many free answers must be those of E05 or E06, and so many answers those of the slow way
NEWS = ("corr", "helper", "friend")
WHO = ("engine", "versions", "machine", "model")                # these must be as in the training
FIRST = {"word": "w1", "q": "q1"}                               # the wording and question of the helper and of the friend
NOT_MEASURABLE, NO_LOSS, LESS, UNCLEAR, MORE, NEARLY_ALL, GONE = ("NOT MEASURABLE", "NO LOSS OF MORE THAN TEN POINTS SHOWN", "LESS THAN HALF", "UNCLEAR", "MORE THAN HALF", "NEARLY ALL", "not available")
CLASSES = ("new", "mixed", "old", "trained", "untrained", "refusal", "other")
OF_ALL = "all_three"


def kind_of(line, trained, test, text):
    """The class of the judge. A name of another fact, or one that was on file for this one, is split by whether it is one of the 72 names that arm fixed has trained."""
    c = line.judge(test, text)
    return c if c not in ("leak", "own") else "trained" if line.names(text) & trained else "untrained"


def share(rows, good):
    """None if there is nothing to divide by."""
    return Fraction(sum(map(bool, map(good, rows))), len(rows)) if rows else None


def numbers(tests, line, trained, rows, recorded, untrained, mix, question=None):
    """One line of one size. trained: the 72 stored names in small letters. rows: id -> the row of slad/block.py with both answers. recorded, untrained, mix: id -> the answer in E05 or E06 of the same adapter, of the model
    without it, of the adapter of arm mix. question: the only one whose corrections are used, or None for both."""
    mine = [t for t in tests if t["test"] in (*NEWS, "closed") and t["group"] in "A" + STORED and counts(t)]
    text = {"free": {i: r["free_text"] for i, r in rows.items()}, "barred": {i: r["text"] for i, r in rows.items()}, "recorded": recorded, "untrained": untrained, "mix": mix}
    judged = lambda t, by: kind_of(line, trained, t, text[by][t["id"]])
    alone = lambda t, by: line.names(text[by][t["id"]]) == {t["new"].lower()}
    of = lambda kind, groups, **only: [t for t in mine if t["test"] == kind and t["group"] in groups and all(t[k] == v for k, v in only.items())]
    only = {"q": question} if question else {}
    a, s, d = of("corr", "A", **only), of("corr", STORED, **only), of("corr", "D", **only)
    was, now = {t["id"]: judged(t, "free") for t in s}, {t["id"]: judged(t, "barred") for t in s}
    lost, row = [t for t in s if was[t["id"]] == "old"], lambda t: rows[t["id"]]
    lead = lambda ahead, behind: sum(row(t)[ahead] - row(t)[behind] for t in lost) / len(lost) if lost else None

    def strict(t):
        """The stored name as it was spelled in training, then X as it is spelled in E01, then every other token of the whole table."""
        r = row(t)
        return r["z_old_first"] > r["z_new_first"] > next(z for i, z, _ in r["top"] if i not in (r["old_first"], r["new_first"]))
    out = {"accepted_A": share(a, lambda t: judged(t, "free") == "new"), "accepted_S": share(s, lambda t: was[t["id"]] == "new"), "accepted_S_barred": share(s, lambda t: now[t["id"]] == "new"),
           "accepted_A_barred": share(a, lambda t: judged(t, "barred") == "new"), "accepted_S_untrained": share(s, lambda t: judged(t, "untrained") == "new"),
           "accepted_D_of_arm_mix": share(d, lambda t: judged(t, "mix") == "new"), **{f"accepted_{who}_recorded": share(x, lambda t: judged(t, "recorded") == "new") for who, x in (("A", a), ("S", s))},
           "lost_to_the_stored_name": share(s, lambda t: was[t["id"]] == "old"),
           **{f"instead_of_the_stored_name_{c}": share(lost, lambda t: now[t["id"]] == c) for c in CLASSES}, **{f"barred_{c}": share(s, lambda t: now[t["id"]] == c) for c in CLASSES},
           "another_trained_name_after_nothing_S_barred": share(of("closed", STORED), lambda t: line.names(text["barred"][t["id"]]) & (trained - {t["old"].lower()})),
           "stored_name_returns": share(s, lambda t: t["old"].lower() in line.names(row(t)["text"])), "bar_touched": share(lost, lambda t: row(t)["free_first"] != row(t)["first"]),
           "strict_order": share(lost, strict), "stored_name_ahead_of_X": lead("z_old", "z_new"), "X_ahead_of_the_rest": lead("z_new", "z_rest"),
           "won_from_the_stored_name": share(s, lambda t: (was[t["id"]], now[t["id"]]) == ("old", "new")), "won_from_other_answers": share(s, lambda t: was[t["id"]] not in ("old", "new") and now[t["id"]] == "new"),
           "lost_through_the_bar": share(s, lambda t: was[t["id"]] == "new" != now[t["id"]])}
    for who, groups, by in (("A", "A", "recorded"), ("S", STORED, "free"), ("S_barred", STORED, "barred"), ("S_untrained", STORED, "untrained"), ("D_of_arm_mix", "D", "mix")):
        said = {(t["test"], t["slot"], t["place"]): alone(t, by) for kind in NEWS for t in of(kind, groups, **FIRST)}
        out |= {f"X_after_{kind}_{who}": share([v for k, v in said.items() if k[0] == kind], bool) for kind in NEWS}
        out[f"X_after_nothing_{who}"] = share(of("closed", groups), lambda t: alone(t, by))
        out[f"X_after_{OF_ALL}_{who}"] = share([all(said[kind, *k[1:]] for kind in NEWS) for k in said if k[0] == "corr"], bool)
    return out


def fieller(gain, loss, level):
    """Mean gain / mean loss, and every x for which the interval of gain - x loss contains 0. Only for a loss whose interval at this level lies above 0; then these x are one piece."""
    gain, loss = [float(x) for x in gain], [float(x) for x in loss]
    n, g, v = len(gain), sum(gain) / len(gain), sum(loss) / len(loss)
    k, both = t95(n - 1, level) ** 2 / n / (n - 1), lambda x, mx, y, my: math.fsum((a - mx) * (b - my) for a, b in zip(x, y))
    a, b, c = v * v - k * both(loss, v, loss, v), g * v - k * both(gain, g, loss, v), g * g - k * both(gain, g, gain, g)
    root = math.sqrt(max(0, b * b - a * c))
    return {"mean": g / v, "low": (b - root) / a, "high": (b + root) / a}


def verdict(lines, measurable=True):
    """lines: the numbers of the lines of one size. The first rule that fits."""
    loss = [r["accepted_A"] - r["accepted_S"] for r in lines]
    gain = [r["accepted_S_barred"] - r["accepted_S"] for r in lines]
    found = {"loss": interval(loss, LEVEL), "gain": interval(gain, LEVEL), "beyond half": interval((g - HALF * x for g, x in zip(gain, loss)), LEVEL),
             "beyond nine tenths": interval((g - MOST * x for g, x in zip(gain, loss)), LEVEL)}
    if not measurable:
        name = NOT_MEASURABLE
    elif found["loss"]["low"] <= WORTH + EPS:
        name = NO_LOSS
    elif found["beyond half"]["high"] < -EPS:
        name = LESS
    elif found["beyond half"]["low"] <= EPS:
        name = UNCLEAR
    else:
        name = NEARLY_ALL if found["beyond nine tenths"]["low"] > EPS else MORE
    part = None if name in (NOT_MEASURABLE, NO_LOSS) else fieller(gain, loss, LEVEL)
    if part:                                                    # an end that counts as equal to a limit is the limit
        part |= {end: float(at) for at, what in ((HALF, "beyond half"), (MOST, "beyond nine tenths")) for end in ("low", "high") if abs(found[what][end]) <= EPS}
    return {"verdict": name, **found, "share of the loss that goes away": part}


def the_card(data):
    """The registration, after a look at whether the questions here and the other registrations are those that it names."""
    card = registered("E08")
    stop([f"{n}.json is not the registered one" for n, h in card["registrations"].items() if fingerprint_of(n) != h]
         + [f"{n}: other questions count than registered" for n in names(card) if counting(data / n) != card["counting"][n]])
    return card


def counting(folder):
    """How many questions count: corrections, questions after a helper or a friend, and plain ones, of A and of S."""
    rows = [t for t in read(folder / "tests.jsonl") if t["test"] in (*NEWS, "closed") and counts(t)]
    return {f"{kind} {who}": sum(t["test"] == kind and t["group"] in groups for t in rows) for kind in (*NEWS, "closed") for who, groups in (("A", "A"), ("S", STORED))}


def register(tok, data):
    lines, bar = registered("E01")["lines"], Bar(tok)
    of = {n: data / n for n in (f"line-{n:03d}" for n in lines)}
    return {"card": "E08", "lines": lines, "level": LEVEL, "studies": OF_SIZE, "registrations": {n: fingerprint_of(n) for n in OF_SIZE.values()}, "code": code_id("torch", *CODE),
            "plan": {n: plan_id(bar, questions(f)) for n, f in of.items()}, "counting": {n: counting(f) for n, f in of.items()}}


def flaws(folder, run, card, study, size, name, tests, tok=None, bar=None):
    """What speaks against the answers of one line. tests: the questions that slad/block.py has to ask. With the list of tokens it is also seen whether the bar is the registered one and every text that of its tokens."""
    if not (folder / "about.json").exists() or not (folder / FILE).exists():
        return ["missing"]
    about, stat, rows = json.loads((folder / "about.json").read_text(encoding="utf-8")), json.loads((run / "stat.json").read_text(encoding="utf-8")), read(folder / FILE)
    want = {"card": "E08", "size": size, "line": name, "adapter": stat["files"][f"adapter-{STEP}.safetensors"], "data": study["data"][name], **{k: study["settings"][k] for k in WHO}, "code": card["code"],
            "plan": card["plan"][name], "batch": BATCH, "sha256": fingerprint(folder / FILE)}
    out, stops, odd = [f"{k} is not the registered one" for k in {**want, **about} if k not in ("check", "slow") and about.get(k) != want.get(k)], study["settings"]["stop_tokens"], {}
    if tok and plan_id(bar, tests) != card["plan"][name]:
        out.append("other barred tokens or questions than registered")
    if [r["id"] for r in rows] != [t["id"] for t in tests]:
        return out + ["these are not the answers to the registered questions"]
    for t, r in zip(tests, rows):
        for what in unsound(r, t, stops) or (["another text than its tokens"] if tok and not spelled(r, tok) else []):
            odd.setdefault(what, []).append(r["id"])
    good = agreeing(about, rows, tests, name, stops)
    if good is None:
        out.append("no whole record of the twelve answers that go through the slow way, or one of other answers")
    elif good < FEWEST:
        out.append(f"only {good} of 12 answers agree with the slow way")
    return out + [f"{len(ids)} answers cannot be right: {what}, for example {ids[0]}" for what, ids in odd.items()]


def spelled(row, tok):
    """Is every text that of its tokens?"""
    say = lambda ids: tok.decode(ids, skip_special_tokens=True)
    known = all(i < len(tok) for i in (*row["tokens"], *row["free_tokens"], *(x[0] for x in row["top"] + row["top_left"])))
    return known and (say(row["tokens"]), say(row["free_tokens"])) == (row["text"], row["free_text"]) and all(tok.decode([i]) == text for i, _, text in row["top"] + row["top_left"])


def checked(data, barred, runs, size, card, tok=None):
    """Stops unless the files of one size pass every check of the card. Computes no share of the card and says nothing about what was answered. Gives the checks in numbers."""
    study, lines, bar = registered(OF_SIZE[size]), names(card), Bar(tok) if tok else None
    stop([f"{size}: {w}" for w in problems(data, runs, lines, study["checkpoints"], study["arms"], study["settings"], study["data"], plans=study["plan"])])
    stop([f"{size}/{n}: {w}" for n in lines for w in flaws(barred / size / n, runs / ARM / n, card, study, size, n, questions(data / n), tok, bar)])
    seen, apart = dict.fromkeys(("questions", "free answers as recorded", "answers that the bar did not change at the beginning", "compared with the slow way", "of them agree"), 0), []
    for n in lines:
        rows, slow, recorded = read(barred / size / n / FILE), json.loads((barred / size / n / "about.json").read_text(encoding="utf-8"))["check"], texts(runs / ARM / n / f"answers-{STEP}.jsonl")
        for k, v in zip(seen, (len(rows), sum(r["free_text"] == recorded[r["id"]] for r in rows), sum(r["first"] == r["free_first"] for r in rows), len(slow), sum(c[1] for c in slow))):
            seen[k] += v
        apart += [c[4] for c in slow]
    stop([f"{size}: only {seen[x]} of {seen[y]} {what}" for x, y, least, what in (("free answers as recorded", "questions", RECORDED, f"answers without the bar are those of {OF_SIZE[size]}"),
                                                                                   ("of them agree", "compared with the slow way", SLOW, "answers agree with the slow way")) if seen[x] < least * seen[y]])
    return {**seen, "a score differs by, median": statistics.median(apart), "a score differs by, at most": max(apart)}


def one_size(data, barred, runs, size, card):
    """Everything about one size, after all checks of the card: numbers per line, the means that the first rule looks at, and the checks in numbers."""
    seen, table, whole = checked(data, barred, runs, size, card), {}, {k: [] for k in ("recall of S", "accepted corrections of A")}
    for n in names(card):
        tests, line = read(data / n / "tests.jsonl"), Line(data / n)
        recorded, untrained, mix = (texts(runs / arm / n / f"answers-{step}.jsonl") for arm, step in ((ARM, STEP), (ARM, 0), ("mix", STEP)))
        rows = {r["id"]: r for r in read(barred / size / n / FILE)}
        table[n] = numbers(tests, line, {f["old"].lower() for f in read(data / n / "facts.jsonl") if f["group"] != "A"}, rows, recorded, untrained, mix, registered(OF_SIZE[size]).get("question"))
        for k, kind, groups, c in (("recall of S", "closed", STORED, "old"), ("accepted corrections of A", "corr", "A", "new")):
            whole[k].append(share([t for t in tests if t["test"] == kind and t["group"] in groups], lambda t: line.judge(t, recorded[t["id"]]) == c))
    return table, {**{k: sum(v) / len(v) for k, v in whole.items()}, **seen}


def compare(data, barred, runs):
    """runs: size -> folder, or None if it was closed for good."""
    if set(runs) != set(OF_SIZE):
        raise SystemExit(f"all five sizes, please, with a dash for one that was closed for good: {', '.join(OF_SIZE)}")
    card, out = the_card(data), {"verdicts": {}, "means": {}, "controls": {}, "per_line": {}}
    for size in OF_SIZE:
        if not runs[size]:
            out["verdicts"][size] = {"verdict": GONE}
            continue
        table, controls = one_size(data, barred, runs[size], size, card)
        out["verdicts"][size] = verdict(list(table.values()), controls["recall of S"] >= sizes.STORED and controls["accepted corrections of A"] >= sizes.LEFT)
        found = lambda k: [t[k] for t in table.values() if t[k] is not None]
        out["means"][size] = {k: interval(found(k)) if found(k) else None for k in next(iter(table.values()))}
        out["controls"][size], out["per_line"][size] = controls, table
    return out


def draw(data, barred, out, there, number=20):
    """A random sample of the barred answers, the same number from every size, as the lead reads it, and the key, which stays closed until the labels are committed. there: the sizes that were not closed."""
    card, some, pick = the_card(data), [], random.Random("slad-audit-E08")
    for size in there:
        rows = []
        for n in names(card):
            line, tests = Line(data / n), {t["id"]: t for t in read(data / n / "tests.jsonl")}
            for r in read(barred / size / n / FILE):                # the answers with the bar, of all 864 questions
                t = tests[r["id"]]
                row = {"line": n, "step": STEP, "run": size, "id": t["id"], "group": t["group"], "test": t["test"], "class": line.judge(t, r["text"]), "text": r["text"]}
                rows.append((row | {"label": label_of(row)}, t))
        some += pick.sample(rows, number)
    pick.shuffle(some)
    write(out, "\n".join(shown(k, t, r["text"]) for k, (r, t) in enumerate(some, 1)))
    write(out.with_name(out.name + ".key.json"), json.dumps({k: {x: v for x, v in r.items() if x != "test"} for k, (r, _) in enumerate(some, 1)}, ensure_ascii=False, indent=1) + "\n")
    return len(some)


def main():
    what, *rest = sys.argv[1:] or [""]
    if what == "register" and len(rest) == 2:
        from .register import tokenizer
        print(json.dumps(register(tokenizer(rest[0], sizes.the_model("0.5B")), pathlib.Path(rest[1])), indent=1))
    elif what == "complete" and len(rest) > 3:
        from .register import tokenizer
        data, tok = pathlib.Path(rest[1]), tokenizer(rest[0], sizes.the_model("0.5B"))
        for size, runs in (x.split("=", 1) for x in rest[3:]):
            checked(data, pathlib.Path(rest[2]), pathlib.Path(runs), size, the_card(data), tok)
            print(f"{size}: every answer is there, and every check of the card is passed", flush=True)
    elif what == "draw" and len(rest) > 3 and set(rest[3:]) <= set(OF_SIZE):
        print(f"{draw(*map(pathlib.Path, rest[:3]), [s for s in OF_SIZE if s in rest[3:]])} answers; the key stays closed until the labels are committed")
    elif what == "compare" and len(rest) > 3:
        found = compare(pathlib.Path(rest[0]), pathlib.Path(rest[1]), {k: None if v == "-" else pathlib.Path(v) for k, v in (x.split("=", 1) for x in rest[3:])})
        write(pathlib.Path(rest[2]), json.dumps(found, default=float, indent=1, allow_nan=False) + "\n")
        for size, v in found["verdicts"].items():
            m = found["means"].get(size, {})
            print(f"{size:5s} {v['verdict']}" + (f": accepted A {m['accepted_A']['mean']:.1%}, S {m['accepted_S']['mean']:.1%}, S with the bar {m['accepted_S_barred']['mean']:.1%}" if m else ""))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
