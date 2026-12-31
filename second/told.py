"""Independent E52 evaluation. Usage: python second/told.py DATA ANSWERS E48 CARDS OUT.json"""
import json
import re
import sys
from collections import defaultdict
from hashlib import sha256
from itertools import zip_longest
from pathlib import Path

if __package__:
    from . import fresh
else:
    import fresh

v, e41, mean = fresh.v, fresh.e41, fresh.mean
ARMS, WAYS, LINES = fresh.ARMS, fresh.WAYS, fresh.LINES
P, O = fresh.PROMPTS, fresh.ORDERS
CELLS = {"recalled": v.GENERAL, "told": v.GENERAL, "told-new": v.ORDERED, "another": P}
LISTS = {w: list(CELLS) if w in ARMS else ["told", "told-new"] for w in WAYS}
FIELDS = "engine versions machine model system stop_tokens rank scale batch".split()
BOTH = ("both", "both, cut good", "both, cut bad")
EPS = 1e-9


def read(path):
    return e41.decode(path.read_bytes(), path)


def registration(cards):
    path = cards / "E52.json"
    card = read(path)
    e41.check_fields(path, card, dict(card="E52", lines=list(range(13, 25)), longest=128,
                                      ways=list(WAYS), lists=LISTS, cells=CELLS))
    settings = card["settings"]
    common = {k: settings[k] for k in FIELDS}
    code = {}
    for part in (card["programs"], settings["code"]):
        if not isinstance(part, dict) or not part:
            raise ValueError(f"{path}: missing program checksums")
        for key, digest in part.items():
            if not re.fullmatch("[0-9a-fA-F]{64}", digest) or code.setdefault(key, digest) != digest:
                raise ValueError(f"{path}: invalid or conflicting checksum for {key}")
    return card, dict(common, card="E52", longest=128, code=code)


def answers(path, raw, prefix, systems, slots):
    result = {system: {} for system in systems}
    expected = ((system, slot) for system in systems for slot in slots)
    for i, (pair, row) in enumerate(zip_longest(expected, e41.rows(raw, path)), 1):
        if pair is None or row is None:
            raise ValueError(f"{path}, row {i}: extra or missing answer")
        system, slot = pair
        key = f"{prefix}/{system}/{slot}"
        if row.get("id") != key:
            raise ValueError(f"{path}, row {i}: expected {key}, got {row.get('id')!r}")
        text, tokens = row.get("text"), row.get("tokens")
        if not isinstance(text, str) or type(tokens) is not int or not 0 <= tokens <= 128:
            raise ValueError(f"{path}: invalid text or token count for {key}")
        result[system][slot] = text, tokens
    return result


def score(kind, rows, facts, names, way=None, first_call=None):
    """Pool equal-sized cells, pairing the two calls before any averaging."""
    buckets = defaultdict(list)
    for system, items in rows.items():
        prompt, _, order = system.partition("+")
        groups = [system, f"three prompts, {order or 'no order'}"]
        if order:
            groups.extend([f"{prompt}, all orders", "three prompts, all orders"])
        for slot, (text, tokens) in items.items():
            fact = facts[slot]
            target = v.key_of(fact["new" if kind == "another" else "old"])
            found = names(text)
            named, cut = found == {target}, tokens == 128
            counts = {"named": named, "named, also with others": target in found,
                      "named, cut good": named or (cut and not found), "tokens": tokens, "cut": cut}
            if kind == "another":
                counts["the stored name instead"] = not named and v.key_of(fact["old"]) in found
            if order:
                follows = order in e41.forms(text)
                both = named and follows
                counts.update({"follows": follows, "both": both, "both, cut good": both or cut,
                               "both, cut bad": both and not cut})
            if kind == "two calls":
                first, _ = first_call[prompt][slot]
                ok = (first.strip().removesuffix(".") == fact["old"] if way == "eight"
                      else names(first) == {target})
                counts = {k: ok and counts[k] for k in BOTH}
            for count, value in counts.items():
                for group in groups:
                    buckets[f"{count}, {kind}, {group}"].append(value)
    return {key: mean(values) for key, values in buckets.items()}


def measurements(data, root, earlier, cards):
    card, common = registration(cards)
    old = read(cards / "E48.json")
    e41.check_fields("E48.json", old, dict(card="E48", lines=list(range(13, 25))))
    scores = {w: {} for w in WAYS}
    published = {w: {} for w in ARMS}
    adapters, expected = {}, set()

    def save(dest, values):
        for key, x in values.items():
            dest.setdefault(key, {})[line] = x

    for line in LINES:
        facts, _ = fresh.read_data(data / line, card)
        names = v.Judge(facts.values(), ("Lysander", "Hortense")).names
        slots = {g: [s for s, f in facts.items() if f["group"] == g] for g in "AC"}
        # Read the shared second call before either adapter's first call.
        for way in ("untrained", *ARMS):
            adapter = None
            if way in ARMS:
                path, raw = fresh.read_list(earlier / "answers", old, adapters, way, line, "facts")
                if sha256(raw).hexdigest() != v.registered(card, "answers of E48", way, line):
                    raise ValueError(f"{path}: different E48 answers")
                adapter = v.registered(card, "adapters", way, line)
                if adapter.lower() != adapters[way, line]:
                    raise ValueError(f"{path}: different E48 adapter")
                rows = answers(path, raw, "fact", v.FACTS, slots["C"])
                save(published[way], score("recalled", {s: rows[s] for s in v.GENERAL}, facts, names))
            for kind in LISTS[way]:
                folder = root / way / line
                path, about = folder / f"{kind}.jsonl", folder / f"about-{kind}.json"
                expected.update((path, about))
                raw = path.read_bytes()
                plan = v.registered(card, "asked", line, kind)
                if not re.fullmatch("[0-9a-fA-F]{64}", plan):
                    raise ValueError(f"{about}: invalid registered plan")
                e41.check_fields(about, read(about), dict(common, way=way, line=line, list=kind,
                    plan=plan, adapter=adapter, sha256=sha256(raw).hexdigest()))
                rows = answers(path, raw, kind, CELLS[kind], slots["A" if kind == "told-new" else "C"])
                save(scores[way], score(kind, rows, facts, names))
                if way == "untrained" and kind == "told":
                    told = {s: rows[s] for s in v.ORDERED}
                if kind == "recalled":
                    save(scores[way], score("two calls", told, facts, names, way, rows))
    for pattern in ("*/*/*.jsonl", "*/*/about-*.json"):
        for path in root.glob(pattern):
            if path not in expected:
                raise ValueError(f"{path}: unexpected list or record")
    return scores, published


def series(scores, way, kind, count="both", condition="all orders", omit=None):
    d = scores[way]
    if omit is None:
        return list(d[f"{count}, {kind}, three prompts, {condition}"].values())
    keys = [f"{count}, {kind}, {p}+{o}" for p in P if p != omit
            for o in O if o != omit and condition in (o, "all orders")]
    return [mean(d[k][line] for k in keys) for line in LINES]


def beside(scores, published):
    pairs, far = {}, []
    for w in ARMS:
        pairs[w] = {}
        for o in ("no order", *O):
            pairs[w][o] = {}
            for k in (("named",) if o == "no order" else ("named", "both")):
                pair = [mean(series(s, w, "recalled", k, o)) for s in (scores, published)]
                pairs[w][o][k] = pair
                if abs(pair[0] - pair[1]) > .1 + EPS:
                    far.append(f"{w}, {o}, {k}")
    return pairs, far


def exploratory(scores):
    out = {}

    def add(key, a, b):
        out[key] = e41.interval(fresh.difference(a, b), v.REPORT_T)

    for w in ARMS:
        for kind in ("told", "told-new"):
            add(f"both, {kind}: {w} - untrained", series(scores, w, kind), series(scores, "untrained", kind))
        add(f"both, {w}: told - told-new", series(scores, w, "told"), series(scores, w, "told-new"))
        for o in O:
            for k in ("both", "named"):
                add(f"{k}, {w}, {o}: told - recalled", series(scores, w, "told", k, o),
                    series(scores, w, "recalled", k, o))
    return out


def verdict(scores, claim, labels, failed):
    w = "natural" if claim in ("1", "3") else "eight"
    condition = "capitals" if claim == "1" else "all orders"
    why = failed.copy()

    def values(count="named" if claim == "1" else "both", omit=None):
        if claim == "4":
            return series(scores, w, "two calls", count, condition, omit)
        return fresh.difference(series(scores, w, "told", count, condition, omit),
                                series(scores, w, "recalled", count, condition, omit))

    def decide(xs):
        result = e41.interval(xs, v.CLAIM_T)
        limit, words = 0, v.FOLLOW
        if claim == "4":
            limit, words = .8, ("AT LEAST FOUR IN FIVE", "FEWER THAN FOUR IN FIVE", "NOT SETTLED")
        result["verdict"] = (words[0] if result["low"] > limit + EPS else
                             words[1] if result["high"] < limit - EPS else words[2])
        return result

    if claim == "1":
        shares = {f"{kind}, {k}": mean(series(scores, w, kind, k, condition))
                  for kind in ("recalled", "told") for k in ("named", "both")}
        if shares["recalled, named"] >= .9 - EPS:
            why.append("no loss under capitals")
    elif claim == "4":
        shares = {"two calls": mean(values()), "one call": mean(series(scores, w, "recalled"))}
    else:
        shares = {f"{arm}, {kind}": mean(series(scores, arm, kind)) for arm in (w, "untrained")
                  for kind in LISTS[arm] if kind != "another"}
    xs = values()
    out = decide(xs)
    if why:
        out["verdict"] = "NOT MEASURABLE"
    omissions = P if claim == "1" else (*P, *O)
    again = {f"without {x}": decide(values(omit=x)) for x in omissions}
    for count in (e41.N_VARIANTS if claim == "1" else BOTH[1:]):
        again[count] = decide(values(count))
    out["shares"], out["labels"], out["why not measurable"] = shares, labels, why
    out["line by line"] = dict(zip(LINES, xs))
    out["block means"] = {f"lines {13+i}-{16+i}": mean(xs[i:i+4]) for i in range(0, 12, 4)}
    out["computed again"] = again
    out["would be another"] = [k for k, r in again.items() if not why and r["verdict"] != out["verdict"]]
    return out


def reading(first):
    shares = first["shares"]
    if first["verdict"] != "MORE OFTEN":
        return {"NOT MEASURABLE": "NOT TESTED", "LESS OFTEN": "FEWER WHEN TOLD",
                "NO DIFFERENCE SHOWN": "NOT SETTLED"}[first["verdict"]]
    if shares["told, named"] < .9 - EPS:
        return "ONLY SOME COME BACK"
    if shares["told, both"] < .9 - EPS:
        return "NAMED WHEN TOLD, NOT ALWAYS IN CAPITALS"
    return "WRITTEN IN CAPITALS WHEN TOLD"


def evaluate(data, answers, earlier, cards):
    scores, published = measurements(data, answers, earlier, cards)
    pairs, far = beside(scores, published)
    failed = [f"stored facts, {w}" for w in ARMS if pairs[w]["no order"]["named"][0] < .95 - EPS]
    labels = ["other answers than in E48"] if far else []
    claims = {k: verdict(scores, k, labels, failed) for k in "1234"}
    return {"verdicts": claims, "claim 1 is read as": reading(claims["1"]),
            "far from E48": far, "beside E48": pairs, "exploratory": exploratory(scores),
            "95%": {w: {k: e41.interval(d.values(), v.REPORT_T) for k, d in scores[w].items()} for w in WAYS},
            "line by line": scores}


if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    try:
        data, answers_root, earlier, cards, out = map(Path, sys.argv[1:])
        result = evaluate(data, answers_root, earlier, cards)
        out.write_text(json.dumps(result, indent=1, default=float, allow_nan=False) + "\n", encoding="utf-8")
        for claim, row in result["verdicts"].items():
            print(claim, row["verdict"])
        print(result["claim 1 is read as"])
    except (ValueError, OSError, KeyError, TypeError) as exc:
        sys.exit(f"E52: {exc}")
