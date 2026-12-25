"""The picture of E26 with short labels. Those of page_match.py run into the plot, and that program is under the tag E26-card, so it stays as it is. The numbers are the same.

    python -X utf8 -m slad.match_picture results/E26        (after slad.page_match, reads match.json, writes match.svg anew)
"""
import json
import pathlib
import sys

from .figures import BLUE, GRAY, SOFT, Svg
from .match import COLD, J, MATCH, O, W, WHEN
from .page_later import STEP, panels
from .page_match import check, sizes_of

SHORT = {O: "another's name", W: "one new name", COLD: "same, unannounced", J: "old situations"}
TEXTS = ("Percent of right answers, facts of C. Every dot is one line, the bar is the 95% interval of the mean.",
         "another's name: the user had just told the stored name of another fact.",
         "one new name: told once of the fact that is asked for and once of another fact; both answers have to be right. same, unannounced: without \"I have a question about ...\" before it.",
         "old situations: no name told, and the stored name told; both answers have to be right.",
         "If the right name had just been told, only the bare result counts; otherwise the right name and a colon may stand before it.",
         "The verdicts rest on the difference inside each line, not on whether two bars overlap.")


def picture(d, folder):
    names_, values = [(f"{a}: {SHORT[x]}", False) for x in SHORT for a in (WHEN, MATCH)], {}
    for s in sizes_of(d):
        mine = {x["number"]: x["line by line"] for x in d["verdicts"].values() if x["size"] == s}
        values[s] = [([v[i] for v in mine[x]], GRAY if i else BLUE) for x in SHORT for i in (1, 0)]
    svg = Svg(960, 46 + STEP * len(names_) + 26 + 16 * len(TEXTS) + 16, "How often small tasks with a stored name are solved after a name was told, by adapters that practised with and without the names of other facts")
    end = panels(svg, 46, {s: f"{s}: right answers" for s in values}, names_, values)
    for n, text in enumerate(TEXTS):
        svg.text(16, end + 12 + 16 * n, text, 12, SOFT)
    svg.save(folder / "match.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    check(d := json.loads((folder / "match.json").read_text(encoding="utf-8")))
    picture(d, folder)


if __name__ == "__main__":
    main()
