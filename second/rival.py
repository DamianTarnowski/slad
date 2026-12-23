"""One check in its exact form: no name stands above its strongest rival (section 11 of cards/E01-definitions.md). Standard library only.

    python -m second.rival RUNS_FOLDER ...

The rival is the best token other than the name that was said, so neither the stored value nor the name that was not said can score higher; the same score is allowed. slad/analyse.py is
milder: it lets them stand up to 0.05 above the rival, and any distance if they score exactly like the name that was said. Here the stored numbers are compared as they are, in every swap-*.jsonl
below the folders. Prints the number of positions and every name above its rival. Ends with code 1 if there is one, and if a folder holds no scores. Rounding to three decimals keeps the order and
cannot make a violation. The engines can: they look for the rival among the 64 best tokens of a calculation in 16 bits, and a name may just miss that list.
It opens files of scores, so it is nothing for lines 1 to 12 before their last training is finished.
"""
import json
import pathlib
import sys


def above(rows):
    """(number of scored positions, every name above its rival) in the rows of one file. A prompt with a reason instead of scores has no position."""
    count, found = 0, []
    for r in rows:
        for at in ("with_new", "with_other", "alone"):
            if at in r:
                count += 1
                found += [f"{r['id']}{r['stem'] and ' after ' + repr(r['stem'])}, {at}: {who} {r[at][who]}, rival {r[at]['rival']}" for who in ("unsaid", "old") if not r[at][who] <= r[at]["rival"]]
    return count, found


def main():
    found, empty = [], False
    for folder in sys.argv[1:] or sys.exit(__doc__):
        files = sorted(pathlib.Path(folder).rglob("swap-*.jsonl"))
        checked = [above([json.loads(x) for x in path.read_text(encoding="utf-8").split("\n") if x]) for path in files]
        count = sum(n for n, _ in checked)
        found += [f"{path}: {w}" for path, (_, wrong) in zip(files, checked) for w in wrong]
        empty |= not count
        print(f"{folder}: {len(files)} files, {count} positions")
    print(*found, f"{len(found)} names above their strongest rival", sep="\n")
    sys.exit(empty or bool(found))


if __name__ == "__main__":
    main()
