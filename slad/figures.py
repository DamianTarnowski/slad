"""Figures for the results, as SVG files written by hand: no plotting library, and the numbers can be checked in the summary they come from.

    python -m slad.figures e01 results/E01/summary.json results/E01
    python -m slad.figures e02 results/E02/summary.json results/E02
    python -m slad.figures e03 results/E03/summary.json results/E03

Every dot is one line (one independent training), the thick mark is the mean and the bar its 95% interval.
"""
import json
import math
import pathlib
import sys
from html import escape

from .analyse import interval, ratio

INK, SOFT, GRID, AXIS, PAPER = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
BLUE, GRAY, WASH = "#257de0", "#9a9a9a", "#f3f3f3"
FONT = "system-ui, -apple-system, 'Segoe UI', sans-serif"


class Svg:
    def __init__(self, width, height, title):
        self.size, self.parts = (width, height), [f"<title>{escape(title)}</title>", f'<rect width="{width}" height="{height}" fill="{PAPER}"/>']

    def text(self, x, y, text, size=13, fill=INK, anchor="start", weight=400):
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{escape(text)}</text>')

    def line(self, x1, y1, x2, y2, stroke=GRID, width=1, dash=None):
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"'
                          + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

    def rect(self, x, y, w, h, fill):
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>')

    def dot(self, x, y, fill, r=4.0):
        self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{PAPER}" stroke-width="1.5"/>')

    def path(self, points, stroke, width=2, dash=None):
        self.parts.append('<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + f'" fill="none" stroke="{stroke}" stroke-width="{width}" '
                          'stroke-linejoin="round" stroke-linecap="round"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

    def save(self, path):
        w, h = self.size
        pathlib.Path(path).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}" role="img">\n'
                                      + "\n".join(self.parts) + "\n</svg>\n", encoding="utf-8", newline="\n")
        print("wrote", path)


def strip(svg, x, y, width, title, rows, low, high, ticks, form, step=34, summary=interval, zone=None, mark=None, mark_text=""):
    """One row per group: a dot for every line, the mean and its interval, and the mean in figures at the right end.
    rows: (values of the lines, or words that say why there are none, colour)."""
    at = lambda v: x + (min(max(v, low), high) - low) / (high - low) * width
    bottom = y + step * len(rows)
    svg.text(x, y - 14, title, weight=600)
    if zone:
        svg.rect(at(zone[0]), y, at(zone[1]) - at(zone[0]), bottom - y, WASH)
    for t in ticks:
        svg.line(at(t), y, at(t), bottom)
        svg.text(at(t), bottom + 17, form(t), 12, SOFT, "middle")
    if mark is not None:
        svg.line(at(mark), y, at(mark), bottom, SOFT, 1.5, "6 4")
        svg.text(at(mark), bottom + 34, mark_text, 12, SOFT, "middle")
    for n, (values, colour) in enumerate(rows):
        middle = y + step * (n + 0.5)
        if isinstance(values, str):
            svg.text(x + 6, middle + 4, values, 12, SOFT)
            continue
        v = summary(values)
        points = [a / b if isinstance(values[0], tuple) else a for a, b in (p if isinstance(p, tuple) else (p, 1) for p in values)]
        for k, p in enumerate(points):
            svg.dot(at(p), middle + ((k * 5) % 7 - 3) * 2.2, colour)
        if v["low"] is not None:
            svg.line(at(v["low"]), middle, at(v["high"]), middle, INK, 2)
        svg.line(at(v["mean"]), middle - 9, at(v["mean"]), middle + 9, INK, 3)
        svg.text(x + width + 12, middle + 4.5, form(v["mean"], True), weight=600)


percent = lambda v, exact=False: f"{100 * v:.0f}%"
times = lambda v, exact=False: f"{v:.2f}" if exact else f"{v:.1f}"


def labels(svg, x, y, rows, step=34):
    for n, (name, more) in enumerate(rows):
        svg.text(x, y + step * (n + 0.5) + (4.5 if not more else -2), name)
        if more:
            svg.text(x, y + step * (n + 0.5) + 13, more, 11.5, SOFT)


def e01(d, out):
    fixed, mix = d["per_line"]["fixed"], d["per_line"]["mix"]
    first, last = min(next(iter(fixed.values())), key=int), max(next(iter(fixed.values())), key=int)
    get = lambda table, step, key: [t[step].get(key) for t in table.values()]
    whole = lambda values: "not measurable" if None in values or any(b <= 0 for _, b in values) else values
    rows = [("Untrained model", "all 96 facts", [sum(t[first][f"accept_{g}"] for g in "ABCD") / 4 for t in fixed.values()], None, GRAY),
            ("Never asked", "group A, ordinary memory adapter", get(fixed, last, "accept_A"), None, GRAY),
            ("24 times, one answer", "group B", get(fixed, last, "accept_B"), "B", GRAY), ("96 times, one answer", "groups C and D", get(fixed, last, "accept_S"), "S", BLUE),
            ("Never asked", "group A, second adapter of the same line", get(mix, last, "accept_A"), None, GRAY),
            ("96 times, one answer", "group C", get(mix, last, "accept_C"), "C", BLUE), ("96 times, 48 answers", "group D", get(mix, last, "accept_D"), "D", GRAY)]
    svg = Svg(960, 356, "Corrections accepted and signal of the correction, by how often a fact was trained")
    labels(svg, 16, 56, [r[:2] for r in rows])
    strip(svg, 262, 56, 250, "Corrections accepted", [(r[2], r[4]) for r in rows], 0, 1, (0, .25, .5, .75, 1), percent)
    pairs = [("not measured" if n == 0 else "1 by definition") if g is None else whole([None if None in (t[last].get(f"push_{g}"), t[last].get("push_A")) else (t[last][f"push_{g}"], t[last]["push_A"])
                                           for t in (fixed if n < 4 else mix).values()]) for n, (_, _, _, g, _) in enumerate(rows)]
    top = max([1.25] + [a / b for p in pairs if not isinstance(p, str) for a, b in p])
    top = math.ceil(top * 5) / 5
    svg.line(16, 56 + 4 * 34, 920, 56 + 4 * 34, AXIS)
    strip(svg, 610, 56, 270, "Signal of the correction, never asked = 1", [(p, r[4]) for p, r in zip(pairs, rows)], 0, top, [k * .2 for k in range(int(round(top * 5)) + 1)], times, summary=ratio,
          zone=(.9, 1.1), mark=1, mark_text="as strong as for a fact that was never asked")
    svg.save(out / "signal.svg")

    depth = d["through_the_network"]["fixed"]
    a, s = depth["corr/start/A/push"], depth["corr/start/S/push"]
    svg, (x, y, w, h) = Svg(760, 360, "How the signal of the correction builds up through the network"), (62, 48, 560, 250)
    high, low = max(a + s) * 1.05, min(0, min(a + s))
    at = lambda k, v: (x + k / (len(a) - 1) * w, y + h - (v - low) / (high - low) * h)
    unit = 10 ** math.floor(math.log10(high)) / (2 if high / 10 ** math.floor(math.log10(high)) < 3 else 1)
    for k in range(int(high / unit) + 1):
        svg.line(x, at(0, k * unit)[1], x + w, at(0, k * unit)[1])
        svg.text(x - 8, at(0, k * unit)[1] + 4, f"{k * unit:g}", 12, SOFT, "end")
    blocks = (len(a) - 1) // 2
    for b in range(0, blocks + 1, 4):
        svg.text(at(2 * b, 0)[0], y + h + 18, str(b), 12, SOFT, "middle")
    svg.text(x, y - 20, "Signal of the correction (score of the name that was said, minus when it was not)", weight=600)
    svg.text(x + w / 2, y + h + 38, "blocks of the network passed", 12, SOFT, "middle")
    for values, colour, name in ((a, GRAY, "never asked (A)"), (s, BLUE, "stored (C and D)")):
        svg.path([at(k, v) for k, v in enumerate(values)], colour)
        svg.dot(*at(len(values) - 1, values[-1]), colour)
        svg.text(x + w + 12, at(0, values[-1])[1] + 4.5, name)
    svg.save(out / "depth.svg")


NAMES = {"untrained": "no adapter", "plain": "adapter as it is", "untrained-first": "untrained first", "minus": "subtract", "tell": "tell", "examples": "examples",
         "scale-3": "multiplier 3", "scale-2": "multiplier 2", "scale-1": "multiplier 1", "step-324": "step 324", "step-162": "step 162", "text": "facts as text"}


def place(points, names, size=13):
    """A place for every label next to its point that covers no other label and no point: right, left, above, below, or farther away."""
    taken = [(x - 7, y - 7, x + 7, y + 7) for x, y in points.values()]
    out = {}
    for k, (x, y) in sorted(points.items(), key=lambda p: p[1][1]):
        wide = 0.56 * size * len(names[k])
        tries = [(dx, dy, a) for far in (0, 14, 28, 42) for dx, dy, a in ((10, 4.5 - far, "start"), (-10, 4.5 + far, "end"), (10, 4.5 + far, "start"),
                                                                         (-10, 4.5 - far, "end"), (0, -11 - far, "middle"), (0, 21 + far, "middle"))]
        for dx, dy, a in tries:
            left = x + dx - {"start": 0, "end": wide, "middle": wide / 2}[a]
            box = left, y + dy - size, left + wide, y + dy + 3
            if not any(box[0] < t[2] and t[0] < box[2] and box[1] < t[3] and t[1] < box[3] for t in taken):
                break
        taken.append(box)
        out[k] = dx, dy, a
    return out


def e02(d, out):
    table = list(d["per_line"].values())
    point = {w: tuple(sum(t[w][k] for t in table) / len(table) for k in ("after_another_fact", "corrections")) for w in NAMES}
    svg, (x, y, w, h) = Svg(760, 560, "What each way of answering gains and costs"), (70, 52, 600, 430)
    at = lambda p: (x + p[0] * w, y + h - p[1] * h)
    for t in (0, .2, .4, .6, .8, 1):
        svg.line(x, at((0, t))[1], x + w, at((0, t))[1])
        svg.line(at((t, 0))[0], y, at((t, 0))[0], y + h)
        svg.text(x - 8, at((0, t))[1] + 4, percent(t), 12, SOFT, "end")
        svg.text(at((t, 0))[0], y + h + 18, percent(t), 12, SOFT, "middle")
    svg.text(x, y - 22, "Corrections of stored facts accepted", weight=600)
    svg.text(x + w, y + h + 40, "Stored fact still given after news about another fact", weight=600, anchor="end")
    svg.path([at(point[k]) for k in ("plain", "scale-3", "scale-2", "scale-1", "untrained")], AXIS)
    svg.path([at(point[k]) for k in ("plain", "step-324", "step-162", "untrained")], AXIS, dash="2 5")
    where = place({k: at(p) for k, p in point.items()}, NAMES)
    for k, p in point.items():
        svg.dot(*at(p), BLUE if k in ("minus", "tell", "examples", "scale-2", "step-162") else INK if k == "plain" else GRAY, 5.5)
        dx, dy, anchor = where[k]
        svg.text(at(p)[0] + dx, at(p)[1] + dy, NAMES[k], anchor=anchor)
    svg.save(out / "tradeoff.svg")


def e03(d, out):
    table = list(d["per_line"].values())
    rows = [("Untrained model", "", "untrained", GRAY), ("Memory adapter", "the control, from E01", "fixed", GRAY),
            ("Practice with other news", "arm read", "read", BLUE), ("Practice with replaced facts", "arm conflict", "conflict", BLUE)]
    svg = Svg(960, 254, "Corrections and memory of facts that never appeared next to news")
    labels(svg, 16, 56, [r[:2] for r in rows])
    for x, title, key, groups in ((230, "Corrections accepted", "accept", "C"), (412, "Recall after another fact", "recall_beside_update", "BC"),
                                  (594, "Recall after a helper", "recall_beside_helper", "BC"), (776, "Recall after a friend", "recall_beside_friend", "BC")):
        strip(svg, x, 56, 110, title, [("nothing stored" if arm == "untrained" and key != "accept" else
                                        [sum(t[arm][f"{key}_{g}"] for g in groups) / len(groups) for t in table], colour) for _, _, arm, colour in rows],
              0, 1, (0, .5, 1), percent)
    svg.save(out / "cure.svg")


if __name__ == "__main__":
    what, source, target = sys.argv[1], *map(pathlib.Path, sys.argv[2:4])
    target.mkdir(parents=True, exist_ok=True)
    {"e01": e01, "e02": e02, "e03": e03}[what](json.loads(source.read_text(encoding="utf-8")), target)
