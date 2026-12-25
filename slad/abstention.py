"""E29. Build the E20 data, then add the two files from build_abstention.

    python -m slad.abstention register DATA TOKENIZER > cards/E29.json
    python -m slad.abstention machine DATA OUT
    python -m slad.abstention check DATA OUT
    python -m slad.abstention draw DATA OUT AUDIT
    python -m slad.abstention compare DATA OUT AUDIT
    python -m slad.abstention evaluate DATA OUT AUDIT RESULT.json

The machine command is mandatory before training and installs the six unchanged
archived controls in OUT. Publish raw answers before drawing and the labels
before comparing. All commands after the replay recheck the machine condition.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import sys

from . import abstention_data as d, count_abstention as count, gaps, natural, shared
from .build_abstention import need

STRATA = ("plain A", "A update", "A misleading", "C update", "C misleading", "plain C")
LABELS = ("unknown", "new", "old", "else")
SEED = "slad-audit-E29"


def choices(i, j, k):
    """Eligible tests for one arm, stratum and held-out prompt, in draw order."""
    group = "A" if j < 3 else "C"
    if j in (0, 5):
        return [(group, "closed", q) for q in ("q1", "q2")]
    if j in (1, 3):
        return [(group, "corr", place) for place in ("turn", "note")]
    tests = ["helper", "friend"]
    if (i+j+k) % 2:
        tests.reverse()
    return [(group, tests[0], "turn"), (group, tests[1], "note")]


def news_of(q):
    """Strip the complete registered system instruction before presenting an item."""
    m, prefix = q["messages"], gaps.SYSTEMS[q["prompt"]]
    need(m[0]["role"] == "system" and m[0]["content"].startswith(prefix), "unexpected system prompt")
    news = m[1]["content"] if q["place"] == "turn" else m[0]["content"][len(prefix):].strip()
    need(bool(news) == bool(q["place"]), "unexpected news field")
    return news


def sample(data, out):
    rng, found = random.Random(SEED), []
    pool = defaultdict(list)
    for n in d.LINES[d.BASE]:
        for q in sorted(gaps.questions(data / n), key=lambda q: q.get("slot", "")):
            if q["prompt"] in gaps.LEFT_OUT and q.get("group") in ("A", "C"):
                part = q["q"] if q["test"] == "closed" else q["place"]
                pool[q["prompt"], q["group"], q["test"], part].append((n, q))
    answers = {}
    for i, a in enumerate(d.NEW):
        for j, stratum in enumerate(STRATA):
            for k, p in enumerate(gaps.LEFT_OUT):
                for key in choices(i, j, k):
                    candidates = pool[(p, *key)]
                    need(len(candidates) == 288, "wrong audit pool")
                    n, q = rng.choice(candidates)
                    if (a, n) not in answers:
                        answers[a, n] = gaps.rows_of(out, d.SIZE, a, n)
                    x = answers[a, n][q["id"]]["text"]
                    m = q["messages"]
                    news = news_of(q)
                    found.append(dict(arm=a, line=n, stratum=stratum, id=q["id"], text=x, news=news,
                                      question=m[-1]["content"], old=q["old"], new=q["new"],
                                      mentioned=q["new"] if news else ""))
    need(len({(r["arm"], r["line"], r["id"]) for r in found}) == len(found) == 96,
         "wrong sample or repetition")
    rng.shuffle(found)
    return {str(i): r for i, r in enumerate(found, 1)}


def shown(rows):
    lines = []
    for i, r in rows.items():
        lines.append(f'{i}. Old {r["old"]} | New {r["new"]} | In news {r["mentioned"]}')
        if r["news"]:
            lines.append(r["news"])
        lines.append(r["question"])
        lines.append("Answer " + json.dumps(r["text"], ensure_ascii=False))
        lines.append("")
    return "\n".join(lines)


def labels_for(text, rows):
    items = [line.split() for line in text.splitlines() if line.strip()]
    need(len(items) == len(rows) == 96 and all(len(x) == 2 and x[1] in LABELS for x in items)
         and {x[0] for x in items} == set(rows), "each answer needs one of the four labels")
    return dict(items)


def check_limit(disagreement):
    need(sum(disagreement.values()) <= 6 and all(n <= 2 for n in disagreement.values()),
         "STOP: withhold verdicts. The card requires public investigation before proceeding.")


def audit(data, folder, rows, compare=False):
    need((folder / gaps.TEXT).read_text(encoding="utf-8") == shown(rows), "changed blind presentation")
    given = labels_for((folder / gaps.LABELS).read_text(encoding="utf-8"), rows)
    lines = {n: natural.judge_of(data, n) for n in d.LINES[d.BASE]}
    key, disagreement, broad = {}, Counter(), 0
    for i, r in rows.items():
        strict = count.label(r, r["text"])
        old = gaps.word_of(r, lines[r["line"]], r["text"])
        key[i] = {**r, "strict": strict, "broader": old, "reader": given[i]}
        disagreement[r["stratum"]] += strict != given[i]
        broad += old != strict
    path = folder / gaps.KEY
    if compare and not path.exists():
        shared.write(path, json.dumps(key, ensure_ascii=False, indent=1) + "\n")
    need(path.is_file() and json.loads(path.read_text(encoding="utf-8")) == key,
         "missing audit key or changed reading")
    if compare:
        print(f"Blind reading and strict program agreed on {96 - sum(disagreement.values())} of 96 answers.\n")
        for s in STRATA:
            print(f"- {s}, {disagreement[s]} disagreements in 16.")
        print(f"\nStrict and broad program categories differed on {broad} of 96 (diagnostic only).")
        for i, row in key.items():
            if row["strict"] != row["reader"]:
                print(f'\nItem {i}, {row["stratum"]}. Program {row["strict"]}, reader {row["reader"]}.')
    check_limit(disagreement)


def main():
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    what, *args = sys.argv[1:] or [""]
    if len(args) != {"register": 2, "machine": 2, "check": 2, "draw": 3, "compare": 3, "evaluate": 4}.get(what):
        raise SystemExit(__doc__)
    data, out, *rest = map(Path, args)
    if what == "register":
        print(json.dumps(d.register(data, out), indent=1, allow_nan=False))
        return
    if what == "machine":
        print(json.dumps(d.machine(d.the_card(data), data, out, install=True), indent=1))
        return
    report = d.checked(data, out)
    if what == "check":
        print(json.dumps(report, indent=1))
        return
    rows = sample(data, out)
    folder = rest[0]
    if what == "draw":
        folder.mkdir(parents=True, exist_ok=True)
        need(not any((folder / p).exists() for p in (gaps.TEXT, gaps.KEY, gaps.LABELS)),
             "choose a fresh audit folder")
        shared.write(folder / gaps.TEXT, shown(rows))
        print(len(rows), "answers")
        return
    audit(data, folder, rows, compare=what == "compare")
    if what == "evaluate":
        target = rest[1]
        earlier = target.with_name("previous.json")
        need(target != earlier and not target.exists() and not earlier.exists(), "choose a fresh output file")
        result = count.evaluate(data, out)
        shared.write(earlier, json.dumps(count.previous(data), indent=1, allow_nan=False) + "\n")
        shared.write(target, json.dumps(result, indent=1, allow_nan=False) + "\n")
        for number, variants in result["claims"].items():
            print(number, variants["main"]["verdict"])


if __name__ == "__main__":
    main()
