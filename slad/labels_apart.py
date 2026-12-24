"""Move the names at the ends of curves apart where they cover each other: python -m slad.labels_apart FILE.svg

Added on 24 December 2026, after the results of E01. Both curves of its second picture end at the same height, and their names were printed on top
of each other. The program that draws the pictures is one of the registered files and stays as it is. This one changes only the height of such names
and puts a dot in the colour of the curve before each. It touches no curve and no number, and a picture without such names stays the same.
"""
import pathlib
import re
import sys

APART = 18.0        # from line to line, for letters of 13
END = re.compile(r'(<circle cx="([\d.]+)" cy="([\d.]+)" r="[\d.]+" fill="(#[0-9a-f]{6})"[^>]*/>\n<text x=")([\d.]+)(" y=")([\d.]+)("[^>]*>[^<]*</text>)')


def apart(svg):
    """The picture with its names apart. A name belongs to the dot drawn directly before it, the end of its curve."""
    ends = [m for m in END.finditer(svg) if float(m[5]) > float(m[2])]
    if len(ends) < 2 or len({m[5] for m in ends}) != 1:
        return svg
    order = sorted(ends, key=lambda m: float(m[7]))
    if min(float(b[7]) - float(a[7]) for a, b in zip(order, order[1:])) >= APART:
        return svg
    middle = sum(float(m[7]) for m in order) / len(order)
    height = {m.start(): middle + (k - (len(order) - 1) / 2) * APART for k, m in enumerate(order)}
    out, at = [], 0
    for m in ends:
        x, y = float(m[5]), height[m.start()]
        out += [svg[at:m.start()], m[1], f"{x + 12:.1f}", m[6], f"{y:.1f}", m[8], f'\n<circle cx="{x + 4:.1f}" cy="{y - 4.5:.1f}" r="4.0" fill="{m[4]}"/>']
        at = m.end()
    return "".join(out) + svg[at:]


if __name__ == "__main__":
    for name in sys.argv[1:]:
        path = pathlib.Path(name)
        old = path.read_text(encoding="utf-8")
        new = apart(old)
        if new != old:
            path.write_text(new, encoding="utf-8", newline="\n")
        print(f"{path.name}: {'names moved apart' if new != old else 'nothing to do'}")
