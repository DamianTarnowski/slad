"""The side look of E05 has only arm fixed, and second/e01.py wants both arms. This lets e01.py compute the one arm and compares every number with ours.

    python -m second.side_look DATA RUNS OURS.json

OURS.json comes from slad.side_look, which first compares the runs with their registration. Written by the lead; all numbers of the second kind are those of e01.py. Ends with code 1 if two differ.
"""
import json
import pathlib
import sys

from second import compare, e01


def main():
    data, runs, ours = map(pathlib.Path, sys.argv[1:])
    here = json.loads(ours.read_text(encoding="utf-8"))["per_line"]["fixed"]
    line = {n: e01.Line(data / n) for n in here}
    there = e01.plain({n: {s: x.numbers(runs / "fixed" / n, s, e01.STORED["fixed"]) for s in (e01.UNTRAINED, e01.STEP)} for n, x in line.items()})
    found = list(compare.differences(here, there))
    print(*found, f"{compare.count(here)} numbers here, {compare.count(there)} there, {len(found)} differences", sep="\n")
    sys.exit(bool(found))


if __name__ == "__main__":
    main()
