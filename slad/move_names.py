"""Move names in a picture that are cut at its edge or cover a number:

    python -m slad.move_names FILE.svg "guard 927.6 77.2 907.2 77.2 end" ...

Each move is the name, its old place, its new place and the end at which it is held (start, middle or end). Added on 24 December 2026, after the results
of E11: the program that draws its pictures is registered and stays as it is. A move changes the place of one name. It touches no dot, no line and no number,
and it stops if the name does not stand exactly once at the old place.
"""
import pathlib
import re
import sys


def moved(svg, move):
    name, x, y, to_x, to_y, held = move.rsplit(" ", 5)
    if held not in ("start", "middle", "end"):
        raise SystemExit(f"held at start, middle or end, not {held}")
    old = re.compile(rf'<text x="{re.escape(x)}" y="{re.escape(y)}"([^>]*) text-anchor="(?:start|middle|end)"([^>]*)>{re.escape(name)}</text>')
    if len(old.findall(svg)) != 1:
        raise SystemExit(f"{name} does not stand exactly once at {x}, {y}")
    return old.sub(lambda m: f'<text x="{float(to_x):.1f}" y="{float(to_y):.1f}"{m[1]} text-anchor="{held}"{m[2]}>{name}</text>', svg)


if __name__ == "__main__":
    path = pathlib.Path(sys.argv[1])
    svg = path.read_text(encoding="utf-8")
    for move in sys.argv[2:]:
        svg = moved(svg, move)
    path.write_text(svg, encoding="utf-8", newline="\n")
    print(f"{path.name}: {len(sys.argv) - 2} names moved")
