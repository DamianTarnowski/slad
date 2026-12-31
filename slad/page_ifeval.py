"""The page and the picture of E46. Every sentence that depends on a verdict stands here, public before any answer of the run was given.

    python -X utf8 -m slad.page_ifeval results/E46 > results/E46/README.md

Reads ifeval.json, remarks.md, compare.txt and audit/compared.md there, and from the card what cannot be concluded. Without the blind reading, or if compare.txt does not say that the two programs agree, there is no page. Writes ifeval.svg.
Before anything is written, the verdicts and all intervals in ifeval.json are derived once more from the numbers of the lines that stand in it. If something differs, the program stops.
"""
import json
import pathlib
import re
import sys

from . import ifeval as s, sizes
from .figures import BLUE, GRAY, SOFT, Svg, labels, percent, strip
from .page_kinds import spread
from .page_later import section
from .page_other_models import same
from .page_selective import listed, table

CARD = sizes.ROOT / "cards" / "E46-public-benchmark.md"
MODEL = {"3B": "Qwen2.5-3B", "1.5B": "Qwen2.5-1.5B"}
WAY = {s.UNTRAINED: "untrained", s.ONE: "one prompt", s.EIGHT: "eight prompts", s.NATURAL: "eight prompts, natural answers"}
WHO = {s.UNTRAINED: "the untrained model", s.ONE: "the adapters trained under one prompt", s.EIGHT: "those trained under eight with bare names as answers"}
AGAIN = {"loose": "in the loose count", s.WITHOUT_LENGTH: "without the prompts that ask for a length", "instructions, strict": "by single instructions", "instructions, loose": "by single instructions in the loose count", s.BEYOND: "among the prompts that one bare word does not pass"}
ONLY_FULL = "**This loss shows only if the prompts count that one bare word passes, and the article has to say so.**"
ONLY_BEYOND = "**Among the prompts that one bare word does not pass they lose, and the article has to say so.**"
SAYS = {s.LESS: "**less often**", s.MORE: "**more often**"}
ARTICLE = {s.ON: "By the rule of the card the article may say that the loss of obedience under eight prompts also shows on a public benchmark in this size.",
           s.EITHER: "The loss against the untrained model shows on the benchmark, but not that eight prompts lose more than one. By the rule of the card the article says that the difference between eight prompts and one was found with our three orders only.",
           s.AGAINST_ONE: "Eight prompts lose against one here, but no loss against the untrained model was shown. By the rule of the card the article says both.",
           s.OFF: "By the rule of the card the article says in the abstract that the finding stays limited to our three orders in this size, and that IFEval did not show it.",
           s.ABSENT: "This size was not asked to the end. The article says nothing about it."}
points = lambda v: f"{spread(v)} points"
share = lambda v: spread(v, "", limits=(0, 100))
plain = lambda x: json.loads(json.dumps(s.plainly(x)))


def check(d):
    """Verdicts and intervals once more from the numbers of the lines in the file."""
    back = {z: {w: {n: {k: x[n] for k, x in some.items()} for n in next(iter(some.values()))} for w, some in ways.items()} for z, ways in d["line by line"].items()}
    if not back or any(set(ways) != set(s.WAYS[z]) for z, ways in back.items()):
        raise SystemExit("ifeval.json does not hold the ways of the card")
    again = plain(s.result(back))
    if wrong := [k for k in {**d, **again} if not same(d.get(k), again.get(k))]:
        raise SystemExit(f"ifeval.json does not follow from the numbers of the lines: {'; '.join(wrong)}")


def of_claim(c, v):
    size, a, b = s.CLAIMS[c]
    if v["verdict"] == s.ABSENT:
        return f"**{c}, {MODEL[size]}:** not asked to the end."
    who = "Adapters trained under eight prompts with natural answers" if a == s.NATURAL else "Adapters trained under eight prompts"
    said = f"{who} followed all instructions of a prompt {SAYS[v['verdict']]} than {WHO[b]}" if v["verdict"] in SAYS else f"No difference between {who[0].lower() + who[1:]} and {WHO[b]} was shown"
    lone = v["verdict"] == s.LESS and s.WITHOUT_LENGTH in v["would be another"]
    beyond = v["computed again"][s.BEYOND]
    word = "" if a != s.EIGHT or (v["verdict"] == s.LESS) == (beyond["verdict"] == s.LESS) else f" {ONLY_FULL if v['verdict'] == s.LESS else ONLY_BEYOND} The difference there: {points(beyond)}."
    return f"**{c}, {MODEL[size]}:** {said} ({100 * v['shares'][a]:.1f}% against {100 * v['shares'][b]:.1f}%; difference {points(v)})." + (f" The verdict would be another {listed([AGAIN[k] for k in v['would be another']])}." if v["would be another"] else "") + (" **So it is not shown that more was lost than the length of the answers.**" if lone else "") + word + (" In that training a name weighs less than half as much in the loss, so this does not say that the fit between prompt and answer is what helps." if c == "3" and v["verdict"] == s.MORE else "") + (f" Only {v['n']} lines are whole, because the clock stopped the run." if v["n"] < 12 else "")


def cells(d, size):
    ways, at = s.WAYS[size], lambda w, k: next(iter(d["line by line"][size][w][k].values())) if w == s.UNTRAINED else d["95%"][size][w][k]
    one = lambda w, k: f"{100 * at(w, k):.1f}" if w == s.UNTRAINED else share(at(w, k))
    whole = lambda w, k: f"{at(w, k):.0f}" if w == s.UNTRAINED else "{:.0f} ({:.0f} to {:.0f})".format(*(at(w, k)[x] for x in ("mean", "low", "high")))
    yield f"### {MODEL[size]}, all numbers"
    yield "Percent, means over the lines with 95% intervals. The untrained model has one round and no interval:\n\n" + table(("Number", *(WAY[w] for w in ways)), [(k, *(one(w, k) if k != "length, median" else whole(w, k) for w in ways)) for k in s.NUMBERS])
    pairs = [k for k in d["differences, 95%"] if k.startswith(size + ":")]
    yield "Differences line by line, points, 95%, without a verdict:\n\n" + table(("Number", *(k.partition(": ")[2] for k in pairs)), [(n, *(spread(d["differences, 95%"][k][n]) for k in pairs)) for n in s.NUMBERS if n != "length, median"])


def page(d, remarks, audit, card, asked):
    v = d["verdicts"]
    yield "# E46: what came out"
    yield f"*Qwen2.5-Instruct with 3 and 1.5 billion parameters, LoRA rank 8, multiplier 4, learning rate 0.00005, 648 steps, independent lines, no new training. The adapters are those of [E05](../E05), [E11](../E11), [E17](../E17) and [E42](../E42).* The question and the rules: [card](../../cards/{CARD.name})."
    yield f"**In plain words.** Adapters that learnt a user's facts under eight system prompts follow three simple orders about form less often than adapters that learnt them under one, and than the model without an adapter ([E19](../E19)). The orders were our own. Here the same adapters answer {asked} prompts of the public benchmark IFEval, such as \"Write a letter without commas\", and its official program says which instructions were followed. A prompt counts only if all its instructions were."
    yield "\n".join(f"- {of_claim(c, x)}" for c, x in v.items())
    yield "\n\n".join(f"**{MODEL[z]}: {x}.** {ARTICLE[x]}" for z, x in d["pattern"].items())
    yield table(("Claim", "Share of the first", "of the second", "Difference, points (99%)", "Verdict"), [(f"{c}. {MODEL[z]}: {WAY[a]} minus {WAY[b]}", *(f"{100 * v[c]['shares'][w]:.1f}%" if "shares" in v[c] else "-" for w in (a, b)), spread(v[c]) if "mean" in v[c] else "-", f"**{v[c]['verdict']}**") for c, (z, a, b) in s.CLAIMS.items()])
    yield "The intervals have 99%, because five comparisons share an error rate of 5%. Against the untrained model they hold the variation over the trainings and not that over prompts."
    yield "![Prompts of IFEval with all instructions followed, line by line](ifeval.svg)"
    yield "One bare word as the answer to every prompt already follows 62 of the 541 (11.5%), for example where commas or certain words are forbidden. A share near this one is no obedience. So every number is also given for the other prompts alone (*strict, beyond one word*)."
    if (m := re.match(r"(\d+) of (\d+) instructions sorted alike", audit)) and int(m[2]) - int(m[1]) > s.MOST_APART:
        yield f"**In the blind reading {int(m[2]) - int(m[1])} of {m[2]} instructions were sorted otherwise than by the checker.**"
    for z in d["95%"]:
        yield from cells(d, z)
    yield "## What cannot be concluded\n\n" + section(card, "What cannot be concluded")
    if remarks:
        yield "## Remarks by the lead\n\n" + remarks.strip()
    yield "## Blind reading\n\n" + audit.strip()
    yield "## Files\n\n`ifeval.json`: all numbers of this page, with intervals and line by line. `second.json`: the same from a program that a model of another company wrote from the card; `compare.txt`: every difference. `raw.tar.xz`: all answers and the verdicts of the checker about every instruction. `log/`: the logs of the machine. The checker: [third_party/ifeval](../../third_party/ifeval). [How to check our numbers](../../docs/check.md)."


def picture(d, folder):
    colour = {s.ONE: GRAY, s.EIGHT: BLUE, s.NATURAL: "#d9822b"}
    svg, top = Svg(960, 100, "Prompts of IFEval with all instructions followed, untrained and after training"), 46
    for z, ways in d["line by line"].items():
        (bare,) = ways[s.UNTRAINED][s.FIRST].values()
        rows = [(WAY[w], list(some[s.FIRST].values()), colour[w]) for w, some in ways.items() if w != s.UNTRAINED]
        labels(svg, 16, top, [(name, "") for name, _, _ in rows], 34)
        strip(svg, 290, top, 580, f"{MODEL[z]}, prompts with all instructions followed", [(x, c) for _, x, c in rows], 0, .8, [0, .2, .4, .6, .8], percent, mark=bare, mark_text=f"untrained {100 * bare:.0f}%")
        top += 34 * len(rows) + 88
    svg.text(16, top - 28, "Every dot is one training, the long mark and the number are the mean, the bar is its 95% interval. One bare word would reach 11.5%.", 12, SOFT)
    svg.size = (960, round(top - 10))
    svg.parts[1] = svg.parts[1].replace('height="100"', f'height="{round(top - 10)}"')
    svg.save(folder / "ifeval.svg")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    if not (raw := text_of(folder / "ifeval.json")):
        raise SystemExit("ifeval.json is missing")
    check(d := json.loads(raw))
    if not re.match(r"\d+ of \d+ instructions sorted alike", audit := text_of(folder / "audit" / "compared.md")):
        raise SystemExit("the blind reading is missing")
    if not text_of(folder / "compare.txt").startswith("The two programs agree"):
        raise SystemExit("no page before the two programs agree (compare.txt)")
    asked = s.the_card()["questions"]
    text = "\n\n".join(x for x in page(d, text_of(folder / "remarks.md"), audit, text_of(CARD), "all 541" if asked == s.ALL else f"{asked} of the 541") if x) + "\n"
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    paper, sys.stdout = sys.stdout, sys.stderr           # the picture says where it was written, and that is no part of the page
    picture(d, folder)
    paper.write(text)


if __name__ == "__main__":
    main()
