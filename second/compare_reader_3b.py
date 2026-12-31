"""Holds the two evaluations of E45 against each other, number by number.

    python -m second.compare_reader_3b OURS.json THEIRS.json

OURS comes from slad.reader_3b, THEIRS from second/reader_3b.py. Both write the same names. OURS also holds the parts of the trios, every pair of new sentences by itself and the four other prompts one by one, which the second program does not count: names that only OURS has are printed as a number and are no difference, but only inside "95%" and "line by line". Every other name that only one of them has is a difference.
Every interval of THEIRS is counted once more here from the twelve lines of THEIRS, as far as they stand there. Prints every difference of more than one thousand-millionth and ends with code 1 if there is one.
"""
import json
import sys

from .compare_other_orders import LINES, POINT_95, apart, interval

POINT = 2.5930926825
NEEDED = ("verdicts", "scores, 95%", "scores, line by line", "differences, 95%", "95%", "line by line")
WAYS = {"written": ("trios", "recall", "recall, E12", "general knowledge", "reading", "far facts", "corrections accepted", "other prompts", "no list: recall, C", "no list: recall, D", "E12, wish: net", "new, wish: net"),
        "untrained": ("trios", "recall", "recall, E12", "general knowledge", "reading", "far facts", "corrections accepted", "E12, wish: net", "new, wish: net"),
        "adapter": ("trios", "other prompts", "general knowledge", "reading", "E12, practised kinds", "E12, six kinds", "new, six kinds")}
LATER = {"new": ("new, ",), "prompts": ("other prompts",)}


def differences(ours, theirs, stopped=()):
    """-> what differs, how much was looked at, how many names only OURS has"""
    numbered = lambda x: {**x, "verdicts": {q: {**v, "blocks of four lines": dict(enumerate(v.get("blocks of four lines", ())))} for q, v in x.get("verdicts", {}).items()}}          # "apart" reads a list as a set of names
    ours, theirs, only = numbered({k: v for k, v in ours.items() if k != "level"}), numbered(theirs), 0
    gone = tuple(x for w in stopped for x in LATER[w])
    out = [f"{name}: {k} is missing" for name, x in (("OURS", ours), ("THEIRS", theirs)) for k in NEEDED if not x.get(k)]
    out += [f"THEIRS: {k} of {w} is missing" for part in ("95%", "line by line") for w, some in WAYS.items() for k in some if k not in theirs.get(part, {}).get(w, {}) and not (w != "adapter" and k.startswith(gone or ("\0",)))]
    if out:
        return out, 0, 0
    for part in ("95%", "line by line"):
        for w, some in ours[part].items():
            extra = [k for k in some if k not in theirs[part].get(w, {})]
            only += len(extra)
            ours = {**ours, part: {**ours[part], w: {k: v for k, v in some.items() if k not in extra}}}
    out, count = apart(ours, theirs)
    rows = [(f"claim {q}", v["line by line"], v, POINT) for q, v in theirs["verdicts"].items()] + [(k, x, theirs["scores, 95%"].get(k, {}), POINT_95) for k, x in theirs["scores, line by line"].items()]
    rows += [(f"{w}, {k}", x, theirs["95%"][w].get(k, {}), POINT_95) for w, some in theirs["line by line"].items() for k, x in some.items()]
    for name, each, said, point in rows:
        if sorted(each) != LINES:
            out.append(f"{name}: not the lines of the card")
            continue
        more, n = apart({k: said.get(k) for k in ("mean", "low", "high", "sd", "n")}, interval(each, point), f"{name}, counted once more")
        out, count = out + more, count + n
    return out, count, only


if __name__ == "__main__":
    paths = [x for x in sys.argv[1:] if not x.startswith("stopped=")]
    if len(paths) != 2:
        raise SystemExit(__doc__)
    wrong, looked, only = differences(*(json.load(open(f, encoding="utf-8")) for f in paths), [m for x in sys.argv[1:] if x.startswith("stopped=") for m in x[8:].split(",")])
    print("\n".join(wrong[:200]) + ("\n" if wrong else "") + (f"{len(wrong)} DIFFERENCES in {looked} sentences and numbers" if wrong else f"The two programs agree in all {looked} sentences and numbers. {only} numbers beside them were counted by the first program only."))
    raise SystemExit(bool(wrong))
