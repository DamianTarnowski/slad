"""Holds the two evaluations of E38 against each other, number by number.

    python -m second.compare_written OURS.json THEIRS.json

OURS comes from slad.written, THEIRS from second/written.py. Every number of THEIRS has to be in OURS. Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import sys

LARGEST = 1e-9


def differences(ours, theirs):
    out, count = [], 0

    def number(where, a, b):
        nonlocal count
        count += 1
        if a is None or b is None or abs(a - b) > LARGEST:
            out.append(f"{where}: {a} and {b}")

    def words(where, a, b):
        nonlocal count
        count += 1
        if a != b:
            out.append(f"{where}: {a!r} and {b!r}")

    if set(ours["verdicts"]) != set(theirs["verdicts"]) or set(ours["line by line"]) != set(theirs["line by line"]):
        return ["not the same questions or lines"], 0
    for q, v in theirs["verdicts"].items():
        words(f"question {q}", ours["verdicts"][q]["verdict"], v["verdict"])
        for k in ("mean", "low", "high"):
            number(f"question {q}, {k}", ours["verdicts"][q][k], v[k])
    words("direction", ours["in words"], theirs["in words"])
    words("price", ours["price"]["in words"], theirs["price"]["in words"])
    for what, found in ours["price"]["reader - adapter, 95%"].items():
        for k in ("mean", "low", "high"):
            number(f"price, {what}, {k}", found[k], theirs["price"].get(what, {}).get(k))
    for n, row in theirs["line by line"].items():
        for k, v in row.items():
            number(f"{n}, {k}", ours["line by line"][n].get(k), v)
        if ("trios, facts it finds" in ours["line by line"][n]) != ("trios, facts it finds" in row):
            out.append(f"{n}: only one program has trios of facts that the reader finds")
    return out, count


def main():
    from pathlib import Path
    ours, theirs = (json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3])
    out, count = differences(ours, theirs)
    print("\n".join(out[:40] + [f"{count} numbers and sentences compared, {len(out)} differences"]))
    sys.exit(bool(out))


if __name__ == "__main__":
    main()
