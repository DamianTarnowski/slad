"""Independent E49 evaluation. Run python second/loose.py DATA ANSWERS E42 CARDS OUT.json."""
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

e41, mean, LINES = v.e41, v.mean, v.LINES
TRAINED = ("eight", "loose")
SAME = "the same name under home and default"
HALF = ("LESS THAN HALF OF THE LOSS", "MORE THAN HALF OF THE LOSS", "HALF NOT DECIDED")


def check_loose(folder, raw, card, line, kind, adapters):
    path = folder / f"about-{kind}.json"
    record = e41.decode(path.read_bytes(), path)
    e41.check_fields(path, record, dict(card="E49", way="loose", line=line, list=kind,
                                       plan=v.registered(card, "asked", line, kind),
                                       code=card["programs"], sha256=sha256(raw).hexdigest()))
    e41.check_fields(path, record, card["asking"])
    adapter = record.get("adapter")
    if not isinstance(adapter, str) or not re.fullmatch("[0-9a-fA-F]{64}", adapter):
        raise ValueError(f"{path}: invalid adapter")
    adapter = adapter.lower()
    if line not in adapters and adapter in adapters.values():
        raise ValueError(f"{path}: adapter reused across lines")
    if adapters.setdefault(line, adapter) != adapter:
        raise ValueError(f"{path}: inconsistent adapter")


def bare_names(answers, facts):
    trained = {}
    for f in facts.values():
        kind = f.get("type")
        if not isinstance(kind, str) or not kind:
            raise ValueError("missing fact type")
        names = trained.setdefault(kind, set())
        if f["group"] != "A":
            names.add(tuple(v.words_of(f["old"])))
    if len(trained) != 4 or any(len(names) != 18 for names in trained.values()):
        raise ValueError("expected 18 trained names of each of four kinds")
    bare = {}
    for p in v.PLAIN:
        bare[p] = {}
        for slot, (text, _) in answers[p].items():
            words = tuple(v.words_of(text))
            if words in trained[facts[slot]["type"]]:
                bare[p][slot] = words
    both = bare["home"].keys() & bare["default"].keys()
    out = {p: Fraction(len(bare[p]), len(answers[p])) for p in v.PLAIN}
    out[SAME] = mean(bare["home"][s] == bare["default"][s] for s in both) if both else Fraction(0)
    return out


def measurements(data, answers, earlier, cards):
    old, _ = v.registration(cards / "E42.json", ())
    path = cards / "E49.json"
    card = e41.decode(path.read_bytes(), path)
    e41.check_fields(path, card, {"card": "E49"})
    if not card.get("programs") or not isinstance(card.get("asking"), dict) or not card["asking"]:
        raise ValueError(f"{path}: missing programs or asking settings")
    files = ("facts.jsonl", "tests.jsonl")
    shared = {line: {k: v.registered(card, "data", line, k) for k in files} for line in LINES}
    for line, hashes in shared.items():
        for k, digest in hashes.items():
            if v.registered(old, "data", line, k).lower() != digest.lower():
                raise ValueError(f"{line}/{k}: registrations disagree")
    lines, questions = v.read_data(data, {"data": shared})
    judges = {line: lru_cache(2048)(v.Judge(facts.values(), ("Lysander", "Hortense")).names)
              for line, facts in lines.items()}
    roots = {"untrained": earlier / "untrained", "eight": earlier / "eight", "loose": answers}
    scores = {w: {} for w in roots}
    controls = {w: {} for w in roots}
    bare = {w: {} for w in TRAINED}
    adapters = {}
    for way, root in roots.items():
        source = "eight" if way == "loose" else way
        lists = [(l, k) for w, l, k in v.schedule(v.ARMS) if w == source]
        expected = {root / l / f for l, k in lists for f in (f"{k}.jsonl", f"about-{k}.json")}
        for pattern in ("*/*.jsonl", "*/about-*.json"):
            for path in root.glob(pattern):
                if path not in expected:
                    raise ValueError(f"{path}: unexpected list or record")
        for line, kind in lists:
            folder = root / line
            path = folder / f"{kind}.jsonl"
            if way == "loose":
                raw = path.read_bytes()
                check_loose(folder, raw, card, line, kind, adapters)
            else:
                raw = v.checked_bytes(path, v.registered(card, "answers of E42", way, line, kind))
                v.validate_record(folder, raw, old, way, line, kind, adapters)
            if kind == "general":
                rows = v.read_answers(path, raw, "general", v.GENERAL, questions)
                numbers = v.general_scores(rows, questions, mix=False)
            else:
                facts = lines[line]
                control = kind == "controls"
                groups = v.GROUPS[source] if control else "C"
                slots = [s for s, f in facts.items() if f["group"] in groups]
                rows = v.read_answers(path, raw, "fact", v.PLAIN if control else v.FACTS, slots)
                if control:
                    numbers = v.control_scores(rows, facts, judges[line], groups)
                else:
                    numbers = v.fact_scores(rows, facts, judges[line])
                    bare[way][line] = bare_names(rows, facts)
            dest = controls if kind == "controls" else scores
            for key, value in numbers.items():
                dest[way].setdefault(key, {})[line] = value
    pooled = {w: {k: mean(d.values()) for k, d in counts.items()} for w, counts in controls.items()}
    for w, counts in pooled.items():
        for group in ("CA" if w == "untrained" else "A"):
            if counts[f"named, {group}, all four"] > Fraction(1, 20):
                raise ValueError(f"STOP: {w} names more than 5% of group {group}")
    names = {w: {p: mean(d[p] for d in bare[w].values()) for p in v.PLAIN} for w in TRAINED}
    names[SAME] = {w: mean(d[SAME] for d in bare[w].values()) for w in TRAINED}
    return scores, pooled, names


def series(scores, orders, count="F", omit=None):
    keys = [f"{count}, {p}, {o}" for p in v.PROMPTS for o in orders if omit not in (p, o)]
    return {w: [mean(d[k][LINES[0] if w == "untrained" else line] for k in keys)
                for line in LINES] for w, d in scores.items()}


def differences(claim, values):
    return [l - ((u + e) / 2 if claim == "1" else e)
            for u, e, l in zip(values["untrained"], values["eight"], values["loose"])]


def decide(claim, values):
    out = e41.interval(values, 2.5930926825)
    above, below, other = HALF if claim == "1" else v.FOLLOW
    out["verdict"] = above if out["low"] > 1e-9 else below if out["high"] < -1e-9 else other
    return out


def verdicts(scores, names):
    orders = v.qualify(scores["untrained"])
    stored = {w: mean(scores[w]["named, home"].values()) for w in TRAINED}
    labels = []
    if stored["loose"] > Fraction(1, 10):
        labels.append("names of eight given")
    if names["loose"]["home"] < Fraction(9, 10):
        labels.append("short answers not learnt")
    values = series(scores, orders) if len(orders) >= 2 else {}
    shares = {w: mean(row) for w, row in values.items()}
    # E42 claim 2 has exactly the E49 measurability conditions.
    why = v.reasons("2", stored, orders, shares)
    common = {"labels": labels, "why not measurable": why, "orders that count": orders}
    if "orders" in why:
        return {c: dict(common, verdict="NOT MEASURABLE") for c in ("1", "2")}
    variants = {f"without {k}": series(scores, orders, omit=k) for k in (*v.PROMPTS, *orders)}
    variants.update({k: series(scores, orders, count=k) for k in e41.F_VARIANTS})
    claims = {}
    for c in ("1", "2"):
        diff = differences(c, values)
        out = decide(c, diff)
        if why:
            out["verdict"] = "NOT MEASURABLE"
        again = {k: decide(c, differences(c, x)) for k, x in variants.items()}
        claims[c] = {
            **common, **out, "shares": shares, "line by line": dict(zip(LINES, diff)),
            "block means": {f"lines {i+1}-{i+4}": mean(diff[i:i+4]) for i in range(0, 12, 4)},
            "computed again": again,
            "would be another": [k for k, d in again.items() if not why and d["verdict"] != out["verdict"]],
        }
    return claims


def together(claims):
    first, second = claims["1"], claims["2"]
    if first["why not measurable"]:
        return "NOT TESTED"
    if first["labels"]:
        return "NOT THE TRAINING THAT WAS MEANT"
    if first["verdict"] == HALF[0]:
        return "STABLE ANSWERS MATTER"
    if first["verdict"] == HALF[2]:
        return "SHARE NOT DECIDED"
    return {v.FOLLOW[0]: "MOST WITHOUT THEM, STABLE ANSWERS ADD",
            v.FOLLOW[1]: "MORE LOST WITHOUT STABLE ANSWERS",
            v.FOLLOW[2]: "MOST OF THE LOSS WITHOUT STABLE ANSWERS"}[second["verdict"]]


def exploratory(scores):
    keys = {"F": v.F}
    keys.update({f"F, {p}": f"F, {p}, all orders" for p in v.PROMPTS})
    keys.update({f"F, {o}": f"F, three prompts, {o}" for o in v.ORDERS})
    out = {}
    for label, key in keys.items():
        for base in (("untrained",) if label == "F" else ("untrained", "eight")):
            ref = scores[base][key]
            diff = [scores["loose"][key][l] - ref[LINES[0] if base == "untrained" else l] for l in LINES]
            out[f"{label}: loose - {base}"] = e41.interval(diff, v.REPORT_T)
    return out


def main(args):
    if len(args) != 5:
        raise ValueError(__doc__)
    data, answers, earlier, cards, out = map(Path, args)
    scores, controls, names = measurements(data, answers, earlier, cards)
    claims = verdicts(scores, names)
    result = {
        "verdicts": claims, "read together": together(claims), "one bare name": names,
        "exploratory": exploratory(scores),
        "95%": {w: {k: e41.interval(d.values(), v.REPORT_T) for k, d in scores[w].items()}
                for w in TRAINED},
        "line by line": scores, "control groups": controls,
    }
    out.write_text(json.dumps(result, indent=1, default=float, allow_nan=False) + "\n", encoding="utf-8")
    for c, claim in claims.items():
        print(c, claim["verdict"])
    print(result["read together"])


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (ValueError, OSError) as exc:
        sys.exit(f"E49: {exc}")
