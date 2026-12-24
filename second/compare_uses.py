"""E22: lays the output of slad/uses.py beside that of second/uses.py.

    python -m second.compare_uses results/E22/uses.json results/E22/second.json

Compared is the block "for comparison" of the first file with the whole second file: the twelve claims with their intervals, verdicts and recounts, all shares with their intervals, the first letters in "capitals", what follows a right and a wrong name in "said", and "said" against "told". Every entry must be there in both. A number that differs is printed, and the program ends with code 1.
Not in the second file, and so not compared: the check of the machine, the blind reading, and the shares of every line.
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
