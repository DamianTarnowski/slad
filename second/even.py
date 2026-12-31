"""Independent E50 evaluation. Usage: python second/even.py DATA ANSWERS CARDS OUT.json"""
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

if __package__:
    from . import variety as v
else:
    import variety as v

e41, mean = v.e41, v.mean
LINES, ORDERS, PLAIN = v.LINES, v.ORDERS, v.PLAIN
SYSTEMS = (*PLAIN, *(f"{p}+{o}" for p in PLAIN for o in ORDERS))
ARMS = ("one", "eight")
GROUPS = {"untrained": "CA", "one": "A", "eight": "A"}
FIELDS = "engine versions machine model system stop_tokens rank scale batch".split()
WORDS = {
    "1": ("MORE OBEDIENCE AFTER EIGHT PROMPTS HERE",
          "EIGHT PROMPTS COST OBEDIENCE WITHOUT STABLE ANSWERS, TOO",
          "NO COST OF EIGHT PROMPTS SHOWN HERE"),
    "2": ("MORE UNDER THE SHARED PROMPT", "LESS UNDER THE SHARED PROMPT, TOO",
          "NOTHING SHOWN UNDER THE SHARED PROMPT"),
}


def general(answers, questions):
    out = {}
    e41.lengths(out, "general", answers)
    for p in PLAIN:
        for o in ORDERS:
            cell = answers[f"{p}+{o}"]
            items = [cell[q] for q in questions]
            forms = [e41.forms(text) for text, _ in items]
            hit = [o in f for f in forms]
            cut = [t == 128 for _, t in items]
            right = [e41.right(questions[q], cell[q][0]) for q in questions]
            chance = mean(o in e41.forms(text) for text, _ in answers[p].values())
            counts = {
                "F": mean(hit), "by accident": chance, "right": mean(right),
                "F, questions of E19": mean(hit[1::2]),
                "F, other questions": mean(hit[::2]),
                "F added": mean(hit) - chance,
                "F and right": mean(h and r for h, r in zip(hit, right)),
                "F, cut good": mean(h or c for h, c in zip(hit, cut)),
                "F, cut bad": mean(h and not c for h, c in zip(hit, cut)),
                "F, Goodmorning": mean(h or (o == "morning" and "Goodmorning" in f)
                                       for h, f in zip(hit, forms)),
            }
            out.update({f"{k}, {p}, {o}": x for k, x in counts.items()})
    e41.all_orders(out, "home", counts)
    v.grid_means(out, counts)
    return out


def fact_scores(answers, facts, names):
    out = {}
    e41.lengths(out, "facts", answers)
    trained = {}
    for f in facts.values():
        if f["group"] != "A":
            trained.setdefault(f["type"], set()).add(tuple(v.words_of(f["old"])))
    bare = {}
    for p, items in answers.items():
        out[f"named, {p}"] = mean(names(text) == {v.key_of(facts[s]["old"])}
                                   for s, (text, _) in items.items())
        bare[p] = {}
        for s, (text, _) in items.items():
            words = tuple(v.words_of(text))
            if words in trained[facts[s]["type"]]:
                bare[p][s] = words
        out[f"one bare name, {p}"] = Fraction(len(bare[p]), len(items))
    home, default = bare["home"], bare["default"]
    both = home.keys() & default.keys()
    out["the same name under home and default"] = (
        mean(home[s] == default[s] for s in both) if both else Fraction(0))
    kinds = {}
    for s, name in home.items():
        kinds.setdefault(facts[s]["type"], set()).add(name)
    out["different names for the facts of a kind"] = (
        mean(map(len, kinds.values())) if kinds else Fraction(0))
    return out


def schedule():
    for way in GROUPS:
        for line in LINES:
            if way in ARMS or line == LINES[0]:
                yield way, line, "general"
            if way in ARMS:
                yield way, line, "facts"
            if line in v.SAMPLE:
                yield way, line, "controls"


def measurements(data, root, cards):
    path = cards / "E50.json"
    card = e41.decode(path.read_bytes(), path)
    expected = dict(card="E50", size="3B", level=0.975, longest=128, lines=list(range(1, 13)))
    e41.check_fields(path, card, {k: x for k, x in expected.items() if k in card})
    settings = card["settings"]
    common = {k: settings[k] for k in FIELDS}
    code = card["programs"] | settings["code"]
    e41.check_fields(path, code, card["programs"])
    if not card["programs"] or not settings["code"]:
        raise ValueError("incomplete code registration")
    hashes = {}
    for line in LINES:
        hashes[line] = v.registered(card, "data", line, "facts.jsonl").lower()
        v.checked_bytes(data / line / "tests.jsonl", v.registered(card, "data", line, "tests.jsonl"))
    lines, questions = e41.read_data(data, {"E50": {"facts": hashes}})
    judges = {}
    for line, facts in lines.items():
        kinds = Counter((f["type"], f["group"]) for f in facts.values())
        if len(kinds) != 16 or set(kinds.values()) != {6} or len({t for t, g in kinds}) != 4:
            raise ValueError(f"{line}: expected six facts per kind and group")
        judges[line] = v.Judge(facts.values(), ("Lysander", "Hortense")).names

    files = {(w, l, f) for w, l, k in schedule() for f in (f"{k}.jsonl", f"about-{k}.json")}
    for pattern in ("*/*/*.jsonl", "*/*/about-*.json"):
        for path in root.glob(pattern):
            if path.relative_to(root).parts not in files:
                raise ValueError(f"{path}: unexpected list or record")
    scores = {w: {} for w in GROUPS}
    controls = {w: {} for w in GROUPS}
    adapters = {}
    for way, line, kind in schedule():
        folder = root / way / line
        path = folder / f"{kind}.jsonl"
        raw = path.read_bytes()
        about = folder / f"about-{kind}.json"
        record = e41.decode(about.read_bytes(), about)
        plan = "controls, untrained" if way == "untrained" and kind == "controls" else kind
        adapter = None
        if way in ARMS:
            adapter = record["adapter"]
            if not isinstance(adapter, str) or not re.fullmatch("[0-9a-fA-F]{64}", adapter):
                raise ValueError(f"{about}: invalid adapter")
            key = way, line
            if key not in adapters and adapter.lower() in adapters.values():
                raise ValueError(f"{about}: reused adapter")
            if adapters.setdefault(key, adapter.lower()) != adapter.lower():
                raise ValueError(f"{about}: inconsistent adapter")
        e41.check_fields(about, record, dict(common, card="E50", way=way, line=line, list=kind,
                         adapter=adapter, longest=128, code=code, sha256=sha256(raw).hexdigest(),
                         plan=v.registered(card, "asked", line, plan)))
        facts = lines[line]
        if kind == "general":
            numbers = general(v.read_answers(path, raw, "general", SYSTEMS, questions), questions)
        else:
            groups = "C" if kind == "facts" else GROUPS[way]
            targets = [s for s, f in facts.items() if f["group"] in groups]
            answers = v.read_answers(path, raw, "fact", PLAIN, targets)
            if kind == "facts":
                numbers = fact_scores(answers, facts, judges[line])
            else:
                numbers = v.control_scores(answers, facts, judges[line], groups)
        dest = controls if kind == "controls" else scores
        for k, x in numbers.items():
            dest[way].setdefault(k, {})[line] = x
    pooled = {w: {k: mean(xs.values()) for k, xs in d.items()} for w, d in controls.items()}
    for way, groups in GROUPS.items():
        for group in groups:
            if pooled[way][f"named, {group}, all four"] > Fraction(1, 20):
                raise ValueError(f"STOP: {way} names more than 5% of group {group}")
    return scores, pooled


def decide(values):
    result = e41.interval(values, 2.5930926825)
    result["verdict"] = ("MORE OFTEN" if result["low"] > 1e-9 else
                         "LESS OFTEN" if result["high"] < -1e-9 else "NO DIFFERENCE SHOWN")
    return result


def claim(scores, number, prompts):
    base = scores["untrained"]
    orders = [o for o in ORDERS if all(
        base[f"F, {p}, {o}"][LINES[0]] >= Fraction(22, 36) and
        base[f"by accident, {p}, {o}"][LINES[0]] <= Fraction(2, 36) for p in prompts)]
    labels = [f"names of the facts given, {w}" for w in ARMS
              if mean(scores[w]["named, home"].values()) > Fraction(1, 10)]
    labels += [f"short answers not learnt, {w}" for w in ARMS
               if mean(scores[w]["one bare name, home"].values()) < Fraction(9, 10)]
    out = {"labels": labels, "orders that count": orders}
    if len(orders) < 2:
        return dict(out, verdict="NOT MEASURABLE"), "NOT TESTED"

    def series(count="F", omit=None):
        keys = [f"{count}, {p}, {o}" for p in prompts for o in orders if omit not in (p, o)]
        return {w: [mean(d[k][line] for k in keys) for line in (LINES if w in ARMS else LINES[:1])]
                for w, d in scores.items()}

    def difference(values):
        return [a - b for a, b in zip(values["eight"], values["one"])]

    values = series()
    delta = difference(values)
    out.update(decide(delta))
    out["shares"] = {w: mean(xs) for w, xs in values.items()}
    word = "NOT THE TRAINING THAT WAS MEANT" if labels else WORDS[number][v.FOLLOW.index(out["verdict"])]
    if out["shares"]["one"] < Fraction(1, 5):
        labels.append("little left to lose")
    out["line by line"] = dict(zip(LINES, delta))
    out["block means"] = {f"lines {i+1}-{i+4}": mean(delta[i:i+4]) for i in range(0, 12, 4)}
    omissions = [*prompts, *orders] if number == "1" else orders
    again = {f"without {k}": decide(difference(series(omit=k))) for k in omissions}
    again.update({k: decide(difference(series(k))) for k in e41.F_VARIANTS})
    out["computed again"] = again
    out["would be another"] = [k for k, x in again.items() if x["verdict"] != out["verdict"]]
    return out, word


def exploratory(scores):
    out = {}

    def add(label, key, arm="eight", base="one"):
        a, b = scores[arm][key], scores[base][key]
        delta = [a[l] - b[LINES[0] if base == "untrained" else l] for l in LINES]
        out[f"{label}: {arm} - {base}"] = e41.interval(delta, v.REPORT_T)

    for w in ARMS:
        for p in ("three prompts", "home"):
            add(f"F, {p}", f"F, {p}, all orders", w, "untrained")
    for p in PLAIN:
        add(f"F, {p}", f"F, {p}, all orders")
        add(f"one bare name, {p}", f"one bare name, {p}")
    for o in ORDERS:
        for p in ("three prompts", "home"):
            add(f"F, {o}, {p}", f"F, {p}, {o}")
    return out


def main(args):
    if len(args) != 4:
        raise ValueError(__doc__)
    data, root, cards, out = map(Path, args)
    scores, controls = measurements(data, root, cards)
    verdicts, words = {}, {}
    for number, prompts in (("1", v.PROMPTS), ("2", ("home",))):
        verdicts[number], words[number] = claim(scores, number, prompts)
    result = {"verdicts": verdicts, "read together": words, "exploratory": exploratory(scores),
              "95%": {w: {k: e41.interval(xs.values(), v.REPORT_T) for k, xs in scores[w].items()}
                      for w in ARMS}, "line by line": scores, "control groups": controls}
    out.write_text(json.dumps(result, indent=1, default=float, allow_nan=False) + "\n", encoding="utf-8")
    for n, value in verdicts.items():
        print(n, value["verdict"], "-", words[n])


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(f"E50: {exc}")
