"""E26: lays the output of slad/match.py beside that of second/match.py.

    python -m second.compare_match results/E26/match.json results/E26/second.json

Compared is the block "for comparison" of the first file with the whole second file: the claims with their intervals, verdicts and recounts, and all numbers, shares and differences with their intervals. Every entry must be there in both. A number that differs is printed, and the program ends with code 1.
Not in the second file, and so not compared: the check of the machine, the blind reading, the usual tests, what the answers look like and the numbers of every line.
"""
import json
import pathlib
import sys

from .compare_orders import compare


def main():
    count, out = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    print(*out[:200], f"{count} sentences and numbers compared, {len(out)} different", sep="\n")
    sys.exit(bool(out) or not count)


if __name__ == "__main__":
    main()
