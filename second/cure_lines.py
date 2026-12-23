"""E03: the numbers of every single training. second/later.py writes only what it makes of them, so second/compare.py cannot compare the table that the page of E03 shows.

    python -m second.cure_lines DATA3 E03_RUNS DATA E01_RUNS OURS.json

The folders are those of second/later.py E03, OURS.json comes from slad.cured --out. Every number of the second kind is computed by second/e01.py. Ends with code 1 if two differ.
"""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))          # later.py was written to be started from its own folder
from second import compare, e01, later  # noqa: E402


def numbers(data, runs, old_data, old_runs, lines):
    out = {}
    for n in lines:
        line, old = e01.Line(data / n), e01.Line(old_data / n)
        out[n] = {arm: old.numbers(old_runs / "fixed" / n, step, e01.STORED["fixed"]) for arm, step in (("untrained", e01.UNTRAINED), ("fixed", e01.STEP))}
        line.read_before = old.read_before          # which texts the untrained model answers right does not depend on the practice
        out[n] |= {arm: line.numbers(runs / arm / n, e01.STEP, later.STORED) for arm in later.ARMS}
    # slad.cured keeps C and D apart, e01.py also gives them together as S
    return e01.plain({n: {arm: {k: v for k, v in t.items() if not re.search(r"_S(_|$)", k)} for arm, t in arms.items()} for n, arms in out.items()})


def main():
    *folders, ours = map(pathlib.Path, sys.argv[1:])
    here = json.loads(ours.read_text(encoding="utf-8"))["per_line"]
    there = numbers(*folders, sorted(p.name for p in folders[0].glob("line-*")))
    found = list(compare.differences(here, there))
    print(*found, f"{compare.count(here)} numbers here, {compare.count(there)} there, {len(found)} differences", sep="\n")
    sys.exit(bool(found) or not here)


if __name__ == "__main__":
    main()
