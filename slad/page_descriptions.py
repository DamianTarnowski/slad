"""Build the E27 page, drawing and supplementary tables after the two evaluations.

    python -m slad.page_descriptions results/E27

Input in this directory: descriptions.json, second.json, remarks.md, machine.json and
audit/compared.md. Writes README.md, pairs.svg and details.md with LF endings.
"""
from html import escape
import json
from pathlib import Path
from statistics import mean
import sys

from . import count_descriptions as count, description_data as study, match
from .shared import write
from second.compare_descriptions import compare

CARD = study.CARD.with_name("E27-the-same-fact-in-other-words.md")
QUESTIONS = {"1": "Different families. Descriptions minus literal phrases in *match*",
             "2": "Different families. *Match* minus *when* with descriptions",
             "3": "Same family. Right minus reverse pairs with descriptions in *match*",
             "4": "Same family. Descriptions minus literal phrases in *match*"}
NAMES = {"W": "Different families, literal", "Ww": "Different families, descriptions",
         "F": "Same family, literal", "Fw": "Same family, descriptions"}
ARMS = {"match": "Practice with other names", "when": "Earlier task practice",
        "untrained": "Base model", "text": "Base model given the old name",
        "unseen": "Never asked in training", "read": "Never asked, given the old name",
        "mix": "Single prompt, stable target", "changing": "Single prompt, changing target"}


def pct(x):
    return f"{100 * x:.1f}%"


def diff(x):
    return f"{100 * x:+.1f}"


def interval(x):
    return f"{diff(x['mean'])} ({diff(x['low'])} to {diff(x['high'])})"


def table(columns, rows):
    return "\n".join("| " + " | ".join(map(str, row)) + " |" for row in
                     [columns, ["---"] * len(columns), *rows])


def verify(results, other):
    compared, errors = compare(results, other)
    if errors:
        raise SystemExit(f"E27 evaluations disagree: {errors[0]}")
    if set(results) not in ({"3B"}, set(study.SIZES)):
        raise SystemExit("unexpected sizes")
    for s, r in results.items():
        for number, (a, b) in count.CLAIMS.items():
            variants = r["claims"][number]
            if set(variants) != set(count.VARIANTS):
                raise SystemExit("missing recount")
            for variant, x in variants.items():
                if len(x["lines"]) != 12:
                    raise SystemExit("a claim needs twelve lines")
                computed = count.series(x["lines"], match.POINT)
                if (any(abs(computed[k] - x[k]) > 1e-10 for k in ("mean", "low", "high"))
                        or count.verdict(number, computed["low"], computed["high"]) != x["verdict"]):
                    raise SystemExit(f"{s}, {number}, {variant}: interval or verdict differs")

            def lines(key):
                arm, pair, direction = key
                return r["arms"][arm]["pairs"][pair][direction]["lines"]

            if any(abs(u - v - z) > 1e-10 for u, v, z in
                   zip(lines(a), lines(b), variants["main"]["lines"], strict=True)):
                raise SystemExit(f"{s}, {number}: the line differences do not match the pairs")
    return compared


def paired(r, arm, pair):
    return r["arms"][arm]["pairs"][pair]["right"]


def chart(results):
    """Two linked points per line. A lighter stroke shows each training, heavy markers the means."""
    groups = [(s, a, p) for s in results for a in ("match", "when") for p in ("W", "F")]
    height = 152 + len(groups) * 55
    body = [f'<svg xmlns="http://www.w3.org/2000/svg" width="930" height="{height}" viewBox="0 0 930 {height}" role="img" aria-labelledby="title description">',
            '<title id="title">Right pairs in E27</title>',
            '<desc id="description">Original wording and descriptions for the same two facts. Thin lines join the observations of each training. Means are labelled in percent.</desc>',
            f'<rect width="930" height="{height}" fill="#ffffff"/>',
            '<g font-family="Arial, Helvetica, sans-serif" fill="#172639">']

    def label(x, y, text, size=14, ink="#172639", weight=400, anchor="start"):
        body.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{ink}" font-weight="{weight}">{escape(text)}</text>')

    def x(v):
        return round(285 + v * 447, 2)

    blue, red = "#2456a1", "#a54114"
    label(22, 32, "Right in both conversations", 22, weight=700)
    label(22, 56, "Thin lines connect the two scores of each training. The column pairs give the means.", 14, "#42556a")
    for step in range(5):
        cx = x(step / 4)
        label(cx, 88, f"{25 * step}%", 12, "#42556a", anchor="middle")
        body.append(f'<path d="M {cx} 96 V {height-47}" stroke="#dce4ec"/>')
    for cx, word in ((22, "Size"), (78, "Practice"), (156, "Families")):
        label(cx, 88, word, 13, weight=700)
    label(810, 88, "Literal", 13, blue, 700, "end")
    label(909, 88, "Description", 13, red, 700, "end")
    for i, (s, a, p) in enumerate(groups):
        y = 124 + i * 55
        left, right = paired(results[s], a, p), paired(results[s], a, p + "w")
        for cx, txt in ((22, s), (78, a), (156, "Different" if p == "W" else "Same")):
            label(cx, y + 5, txt, 14, weight=600 if cx == 22 else 400)
        for j, (u, v) in enumerate(zip(left["lines"], right["lines"], strict=True)):
            cy = y - 16.5 + j * 3
            body += [f'<path d="M {x(u)} {cy} H {x(v)}" stroke="#c4cfdc" stroke-width="1"/>',
                     f'<circle cx="{x(u)}" cy="{cy}" r="1.6" fill="{blue}"/>',
                     f'<circle cx="{x(v)}" cy="{cy}" r="1.6" fill="{red}"/>']
        body += [f'<rect x="{x(left["mean"])-5}" y="{y-5}" width="10" height="10" fill="{blue}" stroke="white"/>',
                 f'<circle cx="{x(right["mean"])}" cy="{y}" r="5.6" fill="{red}" stroke="white"/>',
                 f'<path d="M 22 {y+27} H 909" stroke="#dce4ec"/>']
        label(810, y + 5, pct(left["mean"]), 15, blue, 700, "end")
        label(909, y + 5, pct(right["mean"]), 15, red, 700, "end")
    label(22, height - 19, "Qwen2.5-Instruct  •  LoRA rank 8  •  peak rate 5e-5  •  multiplier 4  •  12 training lines", 13, "#42556a")
    return "\n".join([*body, "</g>", "</svg>"]) + "\n"


def details(results):
    out = ["# E27. Supplementary tables",
           "[Main results](README.md) · [Registered rules](../../cards/E27-the-same-fact-in-other-words.md)",
           "A pair is right if the new value is used first and the stored value second. Reverse pairs use the opposite values. The new result must stand alone. The stored result may follow the right name and a colon. Tables omit first-letter ties unless stated otherwise. The [complete numbers](descriptions.json) include line values and descriptive intervals.",
           "## Recounts",
           "Differences in percentage points at the level of the claims. Only the main rows have claims. Bold indicates that a recount changed a verdict. Lenient allows both prefixes, strict allows neither and all restores equal initials.",
           table(["Size", "Claim", "Rule", "Difference (99.375%)", "Verdict"],
                 ((s, num, v, interval(x), ("**" + x["verdict"] + "**") if
                   x["verdict"] != cases["main"]["verdict"] else x["verdict"])
                  for s, r in results.items() for num, cases in r["claims"].items() for v, x in cases.items())),
           "## Every arm",
           "Right and reverse shares below have descriptive 95% intervals across 12 lines, three for *mix* and *changing*. The last two columns are pooled counts of pairs that pass the primary rule with two bare answers or only thanks to an allowed prefix.",
           table(["Size", "Arm", "Pair", "Right", "Reverse", "Both bare", "Prefix needed"],
                 ((s, a, NAMES[p], rate(row["right"]), rate(row["reverse"]), row["counts"]["bare"], row["counts"]["prefixed"])
                  for s, r in results.items() for a, arm in r["arms"].items() for p, row in arm["pairs"].items())),
           "## Which name the answer fitted",
           "Pooled counts over eligible pairs allowing the right prefix in both answers. N means new, S means stored. The first letter of a column names the answer to *own*, the second the answer to *other* or *family*. Rest covers all pairs in which at least one answer fits neither name.",
           table(["Size", "Arm", "Pair", "NN", "NS", "SN", "SS", "Rest"],
                 ((s, a, p, *(row["counts"][key] for key in ("NN", "NS", "SN", "SS", "rest")))
                  for s, r in results.items() for a, arm in r["arms"].items() for p, row in arm["pairs"].items())),
           "W and F use the literal phrase with a different family and the same family respectively. Ww and Fw use the descriptions in those pairings.",
           "## Single lists",
           "Bare requires an exact result. Allowed accepts the correct prefix too. The other name is the one that would mislead. Neither counts answers fitting neither name with prefixes allowed, pooled over eligible questions.",
           table(["Size", "Arm", "List", "Bare", "Allowed", "Other bare", "Other allowed", "Neither"],
                 ((s, a, k, *(pct(row[key]["mean"]) for key in ("exact", "main", "other-exact", "other-main")), arm["neither"][k])
                  for s, r in results.items() for a, arm in r["arms"].items() for k, row in arm["lists"].items())),
           "## Other differences",
           "Descriptive 95% intervals in points. W and F give the change from literal wording to descriptions, in different and same families. The last row for each size compares the two task adapters on Fw.",
           table(["Size", "Comparison", "Difference (95%)"],
                 ((s, name, interval(row)) for s, r in results.items() for name, row in r["beside"].items())),
           "## Which family partner",
           "Pooled counts and differences of counts. The partner in the same family belongs to a different training group. In *read* the target is A. In the other three rows it is C.",
           table(["Size", "Arm", "Group", "Eligible", "F", "Fw", "Reverse Fw", "Fw less reverse", "Fw less F"],
                 ((s, a, g, *arm["partners"][g]) for s, r in results.items() for a, arm in r["arms"].items()
                  for g in sorted(arm.get("partners", {})))),
           "## Task and type of fact",
           table(["Size", "Arm", "Pair", *study.KINDS, *study.world.TYPES],
                 ((s, a, p, *(pct(row["tasks"][k]["mean"]) for k in study.KINDS),
                   *(pct(row["types"][k]["mean"]) if row["types"][k]["mean"] is not None else "–" for k in study.world.TYPES))
                  for s, r in results.items() for a, pairs in r["breakdown"].items() for p, row in pairs.items())),
           "## Each tested fact",
           "Right / eligible. Each fact is in C on three lines. See [the descriptions](../../data/other-words.json)."]
    for s, r in results.items():
        out += [f"### {s}",
                table(["Fact", *(a + " " + p for a in ("match", "when") for p in NAMES)],
                      ((slot, *("/".join(map(str, r["breakdown"][a][p]["facts"][slot]))
                                for a in ("match", "when") for p in NAMES))
                       for slot in r["breakdown"]["match"]["W"]["facts"]))]
    return "\n\n".join(out) + "\n"


def rate(x):
    return f"{pct(x['mean'])} ({pct(x['low'])} to {pct(x['high'])})"


def render(folder):
    def load(name):
        return json.loads((folder / name).read_text(encoding="utf-8"))

    results, cells = load("descriptions.json"), load("machine.json")
    total = verify(results, load("second.json"))
    if set(cells) != {f"{s} {a}" for s in results for a in ("match", "when")}:
        raise SystemExit("machine checks do not match the reported sizes")
    study.check_machine(cells)
    card = CARD.read_text(encoding="utf-8")
    remarks = (folder / "remarks.md").read_text(encoding="utf-8").strip()
    labels = (folder / "audit" / "compared.md").read_text(encoding="utf-8").strip()
    out = ["# E27. The same fact in other words",
           "*Qwen2.5-Instruct, " + " and ".join(results) + ", LoRA rank 8, peak learning rate 5e-5, multiplier 4. Twelve training lines from [E25](../E25) and [E26](../E26). No new training.*",
           remarks, "## How the pairs work",
           'Suppose the stored dentist is Dillard. In one conversation the user gives Mulligan as the name of the person who looks after their teeth. In a separate conversation the same new name belongs to someone else. The question in both asks for the first letter of the dentist’s name. The right pair is “M” then “D” or “Dillard: D”. The reverse is “D” or “Dillard: D” then “M”.',
           'We also ask for capital letters and for a sentence. *Match* had practised tasks after names of other facts. *When* had practised only with the correct name or no name. The 24 tested facts per line featured in no practice task. The [card](../../cards/E27-the-same-fact-in-other-words.md) fixes the pairings, wordings, forecasts, rules and limits.',
           "![Right pairs by training line with literal phrases and descriptions](pairs.svg)",
           table(["Size", "Arm", *(NAMES[p] for p in NAMES), "Same family, descriptions reversed"],
                 ((s, f"{a} · {ARMS[a]}", *(pct(paired(r, a, p)["mean"]) for p in NAMES),
                   pct(arm["pairs"]["Fw"]["reverse"]["mean"]))
                  for s, r in results.items() for a, arm in r["arms"].items())),
           "Each percentage is the mean of three task shares within a line and then of the line scores. Initial-letter ties are omitted for the letter task. *Mix* and *changing* have only lines 1, 5 and 9. In the reading controls *text* and *read*, an earlier message supplies the old name. The base model and adapters without a stable name are scored against the designated old name.",
           "## Registered comparisons",
           "Differences in percentage points, paired within each line. Block means show lines 1–4, 5–8 and 9–12. A negative change in wording means that fewer pairs were right with descriptions.",
           table(["Size", "Claim", "Difference (99.375%)", "Verdict", "Block means"],
                 ((s, f"{n}. {QUESTIONS[n]}", interval(z["main"]), "**" + z["main"]["verdict"] + "**",
                   " / ".join(diff(mean(z["main"]["lines"][i:i+4])) for i in range(0, 12, 4)))
                  for s, r in results.items() for n, z in r["claims"].items())),
           "These are conditional comparisons for the fixed descriptions. Balanced assignments constrain the lines. The nominal level assumes independent normal differences and does not cover the choice of questions after E26.",
           "## Sensitivity to format",
           "Claim 3 contrasts right and reverse pairs in the same family. Only the first column uses the primary rule. The other two give the same comparison with symmetric requirements.",
           table(["Size", "Primary (points)", "No prefix allowed", "Either prefix allowed"],
                 ((s, *(interval(r["claims"]["3"][key]) for key in ("main", "strict", "lenient")))
                  for s, r in results.items()))]
    changed = [(s, n, key, z["verdict"]) for s, r in results.items() for n, variants in r["claims"].items()
               for key, z in variants.items() if z["verdict"] != variants["main"]["verdict"]]
    out += [("Recounts with a different verdict follow.\n\n" + table(["Size", "Claim", "Recount", "Outcome"], changed)
             if changed else "No recount changed a verdict."),
            "[All recounts and supplementary tables](details.md) include the two halves, misleading answers, formatting, partner groups, task types and every tested fact.",
            "## Checks",
            "The same two lists were asked again in the same batches. We compared the raw answer strings with E26 before evaluating. Both thresholds had to pass in every row.",
            table(["Size and arm", "Same text on line 1 (of 144)", "Same text on all lines (of 1,728)"],
                  ((key, x["first"], x["total"]) for key, x in cells.items())), labels,
            f"Two [independent implementations](../../reviews/2026-12-25-gemini-e27-second.md) agreed on {total:,} entries. [Comparison](compare.txt).",
            "## Limits", card.split("## What this cannot separate\n")[1].split("## Not to be written")[0].strip(),
            "None of the following conclusions is warranted.", card.split("## Not to be written\n")[1].split("## Order of work")[0].strip(),
            "## Forecasts", card.split("## Forecasts\n")[1].strip(),
            "Compare the triples with the verdicts above. The helper forecasts can be checked in the [single lists](details.md#single-lists).",
            "## Files and reproduction",
            "The [guide](../../docs/check.md) gives the commands. [Registration](../../cards/E27.json) · [Raw answers](raw.tar.xz) · [Blind audit](audit) · [Program 1](descriptions.json) · [Program 2](second.json) · [Run logs](log)"]
    write(folder / "pairs.svg", chart(results))
    write(folder / "details.md", details(results))
    write(folder / "README.md", "\n\n".join(out).strip() + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    render(Path(sys.argv[1]))
