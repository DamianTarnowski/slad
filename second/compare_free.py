"""Holds the results of both programs of E56 against each other:  python -m second.compare_free FIRST.json SECOND.json

The first file is from slad/free.py, the second one from second/free.py. Every sentence must be the same and every number the same to 0.000000001.
"""
import json
import pathlib
import sys

NEAR = 1e-9
USUAL = ("trios", "corrections accepted", "recall", "reading", "general knowledge", "far facts")


def flat(x):
    """An interval of the first program as the second one writes it"""
    return [x["mean"], x["low"], x["high"]]


def of_first(a):
    """The first program's results in the form of the second one"""
    table = lambda t: {w: {k: flat(v) for k, v in some.items()} for w, some in t.items()}
    verdicts = {q: {"verdict": v["verdict"], "numbers": {k: flat(x) for k, x in v["numbers"].items()}, "reasons": len(v["why not measurable"]), "line by line": v["line by line"],
                    **({"again": {k: {"verdict": x["verdict"], "numbers": x["numbers"]} for k, x in v["again"].items()}} if v["again"] else {})} for q, v in a["verdicts"].items()}
    return {"verdicts": verdicts, **{k: table(a[k]) for k in ("nets", "nets, second count", "X alone", "our sentences")}, "X after changes minus X after the rest": {w: flat(x) for w, x in a["X after changes minus X after the rest"].items()},
            "differences": {k: table(v) for k, v in a["differences"].items()}, "where the words of the practice mislead": a["where the words of the practice mislead"],
            "without a message": {w: {g: x["mean"] for g, x in some.items()} for w, some in a["without a message"].items()}, "usual": {w: {k: flat(some[k]) for k in USUAL} for w, some in a["95%"].items()}}


def apart(a, b, where=""):
    """(how many leaves were compared, where they differ)"""
    if isinstance(a, dict) and isinstance(b, dict):
        found = [apart(a[k], b[k], f"{where} / {k}") for k in a if k in b]
        return sum(n for n, _ in found), [f"{where} / {k}: only in one of the two" for k in sorted(set(a) ^ set(b))] + [x for _, some in found for x in some]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        found = [apart(x, y, f"{where}[{i}]") for i, (x, y) in enumerate(zip(a, b))]
        return sum(n for n, _ in found), [x for _, some in found for x in some]
    number = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    same = abs(a - b) <= NEAR if number(a) and number(b) else type(a) is type(b) and a == b
    return 1, [] if same else [f"{where}: {a} and {b}"]


def main():
    first, second = (json.loads(pathlib.Path(x).read_text(encoding="utf-8")) for x in sys.argv[1:3])
    n, wrong = apart(of_first(first), second)
    print("\n".join(wrong[:50]))
    if wrong or n < 1000:
        raise SystemExit(f"{len(wrong)} of {n} sentences and numbers differ")
    print(f"The two programs agree in all {n} sentences and numbers, to 0.000000001.")


if __name__ == "__main__":
    main()
