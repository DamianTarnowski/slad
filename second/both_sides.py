"""python second/both_sides.py DATA OUT CARDS RESULT.json [models=olmo]"""
import json
import re
import sys
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

if __package__:
    from . import variety as v
else:
    import variety as v

e = v.e41
LINES, ORDERS, PLAIN, UNSEEN = v.LINES, v.ORDERS, v.PLAIN, v.PROMPTS
mean = e.mean
MODELS = ("olmo", "7B")
ARMS = ("one", "eight")
GROUPS = {"untrained": "CA", "one": "A", "eight": "A", "mix": "D"}
CELLS = (*PLAIN, *(f"{p}+{o}" for p in PLAIN for o in ORDERS))
VARIANTS = ("F and right", "F, cut good", "F, cut bad", "F, Goodmorning")
MORE = "EIGHT PROMPTS NAME MORE"
LESS = "EIGHT PROMPTS FOLLOW LESS OFTEN"


def read(path):
    return e.decode(path.read_bytes(), path)


def checksum(mapping, *keys):
    value = v.registered(mapping, *keys)
    if not re.fullmatch("[a-fA-F0-9]{64}", value):
        raise ValueError(f"invalid checksum for {' / '.join(keys)}")
    return value


def registration(path, model, data):
    card = read(path)
    for key in ("asking", "programs"):
        if not isinstance(card.get(key), dict) or not card[key]:
            raise ValueError(f"{path}: missing or invalid {key}")
    for key in card["programs"]:
        checksum(card, "programs", key)
    for key, value in (("card", "E44"), ("size", model)):
        if key in card:
            e.check_fields(path, card, {key: value})
    facts = {}
    for line in LINES:
        facts[line] = checksum(card, "data", line, "facts.jsonl").lower()
        v.checked_bytes(data / line / "tests.jsonl", checksum(card, "data", line, "tests.jsonl"))
    return card, *e.read_data(data, {model: {"facts": facts}})


def adapter(out, card, model, way, line):
    if way == "untrained":
        return None
    if (model, way) != ("olmo", "eight"):
        return checksum(card, "adapters", way, line)
    path = out / "runs" / model / "fixed-many" / line / "stat.json"
    stat = read(path)
    if "line" in stat:
        e.check_fields(path, stat, {"line": line})
    if "data" in stat:
        e.check_fields(path, stat, {"data": card["data"][line]})
    if "args" in stat and "settings" in card:
        e.check_fields(path, stat["args"], card["settings"])
    return checksum(stat, "files", "adapter-648.safetensors")


def answers(folder, card, model, way, line, kind, digest, targets):
    path = folder / f"{kind}.jsonl"
    raw = path.read_bytes()
    about = folder / f"about-{kind}.json"
    record = read(about)
    plan = f"controls, {way}" if kind == "controls" and way not in ARMS else kind
    e.check_fields(about, record, dict(card="E44", size=model, way=way, line=line, list=kind,
                   plan=checksum(card, "asked", line, plan), adapter=digest,
                   code=card["programs"], sha256=sha256(raw).hexdigest()))
    e.check_fields(about, record, card["asking"])
    cells = PLAIN if kind == "controls" else CELLS
    prefix = "general" if kind == "general" else "fact"
    expected = {f"{prefix}/{c}/{q}": (c, q) for c in cells for q in targets}
    result = {c: {} for c in cells}
    for row in e.rows(raw, path):
        key = row.get("id")
        if not isinstance(key, str) or key not in expected:
            raise ValueError(f"{path}: unknown id {key!r}")
        cell, q = expected[key]
        if q in result[cell]:
            raise ValueError(f"{path}: duplicate id {key}")
        text, tokens = row.get("text"), row.get("tokens")
        if not isinstance(text, str) or type(tokens) is not int or tokens < 0:
            raise ValueError(f"{path}: invalid answer for {key}")
        result[cell][q] = text, tokens
    for key, (cell, q) in expected.items():
        if q not in result[cell]:
            raise ValueError(f"{path}: missing id {key}")
    return result


def score(items, kind, questions, facts, names):
    out = {}
    general = kind == "general"
    for cell, rows in items.items():
        p, _, order = cell.partition("+")
        out[f"tokens, {kind}, {cell}"] = mean(t for _, t in rows.values())
        out[f"cut, {kind}, {cell}"] = mean(t >= 128 for _, t in rows.values())
        counts = {}
        for q, (text, tokens) in rows.items():
            forms = e.forms(text)
            follows = order in forms
            if general:
                right = e.right(questions[q], text)
                if not order:
                    counts.setdefault(f"right, {p}, no order", []).append(right)
                    continue
                flags = {"F": follows, "F and right": follows and right,
                         "F, cut good": follows or tokens >= 128,
                         "F, cut bad": follows and tokens < 128,
                         "F, Goodmorning": follows or (order == "morning" and "Goodmorning" in forms),
                         "by accident": order in e.forms(items[p][q][0]), "right": right}
            else:
                target = e.key_of(facts[q]["old"])
                found = names(text)
                named = found == {target}
                counts.setdefault(f"named, {cell}", []).append(named)
                counts.setdefault(f"named, also with others, {cell}", []).append(target in found)
                counts.setdefault(f"named, cut good, {cell}", []).append(named or (tokens >= 128 and not found))
                flags = {"name and order": named and follows} if order else {}
            for k, flag in flags.items():
                counts.setdefault(f"{k}, {p}, {order}", []).append(flag)
        out.update({k: mean(values) for k, values in counts.items()})
    if not general:
        for k in ("named", *e.N_VARIANTS):
            out[f"{k}, three prompts"] = mean(out[f"{k}, {p}"] for p in UNSEEN)
    grid = ("F", *VARIANTS, "by accident", "right") if general else ("name and order",)
    e.all_orders(out, "home", grid)
    v.grid_means(out, grid)
    return out


def measure(out, model, card, lines, questions):
    root = out / "answers" / model
    schedule = [("eight" if w == "many" else w, line, k) for w, line, k in e.schedule()]
    expected = {(w, line, file) for w, line, k in schedule
                for file in (f"{k}.jsonl", f"about-{k}.json")}
    for pattern in ("*/*/*.jsonl", "*/*/about-*.json"):
        for path in root.glob(pattern):
            if path.relative_to(root).parts not in expected:
                raise ValueError(f"{path}: unexpected list or record")
    scores = {w: {} for w in ("untrained", *ARMS)}
    controls = {w: {} for w in GROUPS}
    judges = {l: lru_cache(2048)(e.Judge(f.values(), ("Lysander", "Hortense")).names)
              for l, f in lines.items()}
    adapters, seen = {}, set()
    for way, line, kind in schedule:
        if (way, line) not in adapters:
            digest = adapter(out, card, model, way, line)
            if digest:
                if digest.lower() in seen:
                    raise ValueError(f"{model}/{way}/{line}: duplicate adapter")
                seen.add(digest.lower())
            adapters[way, line] = digest
        facts = lines[line]
        groups = GROUPS[way] if kind == "controls" else "C"
        targets = questions if kind == "general" else [s for s, f in facts.items() if f["group"] in groups]
        items = answers(root / way / line, card, model, way, line, kind, adapters[way, line], targets)
        if kind == "controls":
            numbers = v.control_scores(items, facts, judges[line], groups)
        else:
            numbers = score(items, kind, questions, facts, judges[line])
            if way == "mix":
                numbers = {f"F, {p}": numbers[f"F, {p}, all orders"] for p in ("home", "three prompts")}
        dest = controls if kind == "controls" or way == "mix" else scores
        for key, value in numbers.items():
            dest[way].setdefault(key, {})[line] = value
    pooled = {w: {k: mean(a.values()) for k, a in d.items()} for w, d in controls.items()}
    for way in ("untrained", *ARMS):
        for group in GROUPS[way]:
            if pooled[way][f"named, {group}, all four"] > Fraction(1, 20):
                raise ValueError(f"STOP: {model}/{way} names more than 5% of group {group}")
    return scores, pooled

def decide(values, naming):
    result = e.interval(values, 3.2081223332)
    if result["low"] > 1e-9:
        word = MORE if naming else "EIGHT PROMPTS FOLLOW MORE OFTEN"
    elif result["high"] < -1e-9:
        word = "EIGHT PROMPTS NAME LESS" if naming else LESS
    else:
        word = "NO DIFFERENCE SHOWN"
    return dict(verdict=word, **result)


def claim(number, scores):
    naming = number == "1"
    prompts = ("home",) if number == "3" else UNSEEN
    why = [f"stored facts, {w}" for w in ARMS
           if mean(scores[w]["named, home"].values()) < Fraction(9, 10)]
    result = {"why not measurable": why}
    orders = []
    if not naming:
        base = scores["untrained"]
        orders = [o for o in ORDERS if all(
            base[f"F, {p}, {o}"][LINES[0]] >= Fraction(11, 18)
            and base[f"by accident, {p}, {o}"][LINES[0]] <= Fraction(1, 18)
            for p in prompts)]
        result["orders that count"] = orders
        if len(orders) < 2:
            why.append("orders")
            return dict(verdict="NOT MEASURABLE", **result)

    def series(count="named" if naming else "F", omit=None):
        keys = [f"{count}, {p}" for p in prompts if p != omit]
        if not naming:
            keys = [f"{k}, {o}" for k in keys for o in orders if o != omit]
        ways = ARMS if naming else ("untrained", *ARMS)
        values = {w: [mean(scores[w][k][l] for k in keys)
                      for l in (LINES[:1] if w == "untrained" else LINES)] for w in ways}
        paired = [a - b for a, b in zip(values["eight"], values["one"])]
        return paired, {w: mean(vs) for w, vs in values.items()}

    values, result["shares"] = series()
    result.update(decide(values, naming))
    if why:
        result["verdict"] = "NOT MEASURABLE"
    result["line by line"] = dict(zip(LINES, values))
    result["block means"] = {f"lines {i+1}-{i+4}": mean(values[i:i+4]) for i in range(0, 12, 4)}
    again = {}
    for omit in (*UNSEEN, *orders) if number != "3" else orders:
        again[f"without {omit}"] = decide(series(omit=omit)[0], naming)
    for count in e.N_VARIANTS if naming else VARIANTS:
        again[count] = decide(series(count)[0], naming)
    result["computed again"] = again
    result["would be another"] = [k for k, d in again.items() if not why and d["verdict"] != result["verdict"]]
    return result


def exploratory(scores):
    out = {}
    for w in ARMS:
        arm = scores[w]
        for p in ("three prompts", "home"):
            key = f"F, {p}, all orders"
            base = scores["untrained"][key][LINES[0]]
            out[f"F, {p}: {w} - untrained"] = e.interval((x - base for x in arm[key].values()), v.REPORT_T)
        for label, a, b in (("N", v.N, "named, home"), ("F", v.F, "F, home, all orders")):
            out[f"{label} of {w}: three prompts - home"] = e.interval(
                (arm[a][l] - arm[b][l] for l in LINES), v.REPORT_T)
    return out


def evaluate(data, out, cards, models):
    result = {k: {} for k in ("verdicts", "pattern", "exploratory", "95%", "line by line", "control groups")}
    for model in MODELS:
        if model in models:
            card, lines, questions = registration(cards / f"E44-{model}.json", model, data)
            scores, controls = measure(out, model, card, lines, questions)
            claims = {k: claim(k, scores) for k in "123"}
            result["exploratory"][model] = exploratory(scores)
            result["95%"][model] = {w: {k: e.interval(d.values(), v.REPORT_T)
                                        for k, d in scores[w].items()} for w in ARMS}
            result["line by line"][model] = scores
            result["control groups"][model] = controls
        else:
            claims = {k: {"verdict": "NOT ASKED"} for k in "123"}
        result["verdicts"][model] = claims
        pair = [claims[k]["verdict"] for k in "12"]
        pattern = "BOTH SIDES" if pair == [MORE, LESS] else "NOT BOTH SIDES"
        if any(x in ("NOT ASKED", "NOT MEASURABLE") for x in pair):
            pattern = "NOT TESTED"
        result["pattern"][model] = pattern
    return result


def main(args):
    if len(args) not in (4, 5) or (len(args) == 5 and not args[4].startswith("models=")):
        raise ValueError(__doc__)
    models = args[4][7:].split(",") if len(args) == 5 else MODELS
    if len(set(models)) != len(models) or set(models) - set(MODELS):
        raise ValueError("models= expects olmo or 7B or both once each")
    data, out, cards, path = map(Path, args[:4])
    result = evaluate(data, out, cards, models)
    path.write_text(json.dumps(result, indent=1, default=float, allow_nan=False) + "\n", encoding="utf-8")
    for model, claims in result["verdicts"].items():
        print(model, *(c["verdict"] for c in claims.values()), result["pattern"][model], sep=" | ")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (ValueError, OSError, TypeError, KeyError) as exc:
        sys.exit(f"E44: {exc}")
