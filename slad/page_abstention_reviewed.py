"""E29. Apply the result review to the presentation without altering any registered code.

    python -m slad.page_abstention_reviewed results/E29
"""
import json
from pathlib import Path
import sys

from . import page_abstention, shared


def replace(text, old, new):
    if text.count(old)!=1:
        raise ValueError(f"unexpected original text: {old}")
    return text.replace(old, new)


def render(folder):
    page_abstention.render(folder)
    file = folder/"README.md"
    page = file.read_text(encoding="utf-8")
    page = replace(page,
        "Each gets one real update, news of a helper and news about Mark. A needs the new name and then two abstentions. C needs the new name and then the original name twice.",
        "Each fact is tested in three separate conversations. A real update requires the new name in both groups. After news of a helper or of Mark's counterpart, A requires abstention and C requires the stored name.")
    page = replace(page,"The first five columns use the mean", "The first five scores use the mean")
    page = replace(page,"intervals across trainings, without clipping.",
                   "intervals over lines, twelve per main arm and three per control, without clipping.")
    page = replace(page,"Balanced assignment across lines and reuse of E20 for planning limit the nominal coverage guarantee.",
                   "The joint coverage calculation assumes independent, normally distributed line differences. Balanced assignments constrain independence. A high update rate leaves little room for gains, and the difference distribution can be skewed. Reuse of E20 in planning also limits the interpretation of the nominal guarantee.")
    shared.write(file,page)
    file = folder/"details.md"
    text = file.read_text(encoding="utf-8")
    text = replace(text,"With-helper keeps the helper and the update.",
                   "With-helper keeps the helper and the update. The two misleading messages differ in wording as well as relation, so this comparison cannot separate those effects.")
    text = replace(text,"Numerators out of 4,096 sign choices including ties,",
                   "Two-sided fractions over 4,096 sign choices including ties,")
    claims = json.loads((folder/"abstention.json").read_text(encoding="utf-8"))["claims"]
    for number in ("5","8"):
        c = claims[number]["main"]
        first, second = c["signs"], c.get("margin-signs","—")
        def fraction(v, difference, label="observed difference"):
            direction = "positive" if difference > 0 else "negative" if difference < 0 else "zero"
            return f"{v:,}/4,096 ({label} {direction})"
        result = fraction(first,c["mean"])
        margin = fraction(second,c["mean"]+.05, "difference plus 0.05") if number=="5" else "—"
        text = replace(text, f"| {number} | {first} | {second} |", f"| {number} | {result} | {margin} |")
    shared.write(file,text)


if __name__=="__main__":
    render(Path(sys.argv[1]))
