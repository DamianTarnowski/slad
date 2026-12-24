"""E19: lays the output of slad/orders.py beside that of second/orders.py.

    python -m second.compare_orders results/E19/orders.json results/E19/second.json

Compared is the block "for comparison" of the first file with the whole second file: the eight claims with their lines, intervals, verdicts and recounts, all shares with their intervals, and the table of orders given against forms seen. Every entry must be there in both. A number that differs is printed, and the program ends with code 1.
Not in the second file, and so not compared: the comparison with E17, the blind reading, the sides of every claim, single orders beside a claim, forms on questions about facts, and the share that follows among the answers that name the fact.
"""
import json
import math
import pathlib
import sys


def flat(x, path=()):
    items = x.items() if isinstance(x, dict) else enumerate(x) if isinstance(x, list) else None
    return {path: x} if items is None else {p: v for k, y in items for p, v in flat(y, (*path, str(k))).items()}


def alike(a, b):
    numbers = all(isinstance(v, (int, float)) for v in (a, b))
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9) if numbers else a == b


def compare(ours, theirs):
    """(how many were compared, differences)"""
    a, b = flat(ours["for comparison"]), flat(theirs)
    both = [p for p in a if p in b]
    out = [f"{' / '.join(p)}: only {'here' if p in a else 'there'}" for p in [*a, *b] if (p in a) != (p in b)]
    return len(both), out + [f"{' / '.join(p)}: {a[p]} here, {b[p]} there" for p in both if not alike(a[p], b[p])]


def main():
    count, out = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    print(*out[:200], f"{count} sentences and numbers compared, {len(out)} different", sep="\n")
    sys.exit(bool(out) or not count)


if __name__ == "__main__":
    main()
