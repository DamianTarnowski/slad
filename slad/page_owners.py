"""E28. Render the verified results, supporting tables and figure.

    python -m slad.page_owners results/E28

Reads owners.json, second.json, recall.json, machine.json, audit/compared.md and remarks.md.
"""
import json
from pathlib import Path
from statistics import mean
import sys

from . import count_descriptions as prefix, count_owners as score, owner_data as d
from .page_descriptions import diff, interval, pct, rate, table
from .shared import write
from second.compare_descriptions import compare

CARD = d.CARD.with_name("E28-whose-dentist.md")
LABELS = {"owner": "other person's same role", "across": "other person's different role",
          "match": "E26 without the new practice", "owner-A": "owner, unasked facts",
          "across-A": "across, unasked facts", "base": "untrained",
          "text": "untrained with an earlier fact", "changing": "E05 mix, changing targets"}
TITLES = {"Singles": "One statement", "Double": "Two statements, all eight right",
          "W": "E26, another fact"}


def verify(x, other):
    n, errors = compare(x, other)
    if errors:
        raise SystemExit(f"the evaluations disagree: {errors[0]}")
    if set(x["claims"]) != set(score.QUESTIONS) or set(x["arms"]) != set(d.ARMS):
        raise SystemExit("missing comparison or arm")
    for number, (name, control) in score.QUESTIONS.items():
        required = set(score.VARIANTS) | ({"mean-pairs"} if number == "2" else set())
        if set(x["claims"][number]) != required:
            raise SystemExit(f"claim {number}: missing recount")
        for rule, claim in x["claims"][number].items():
            if len(claim["lines"]) != 12:
                raise SystemExit("a claim requires all twelve lines")
            again = prefix.series(claim["lines"], d.POINT)
            if (any(abs(again[k] - claim[k]) > 1e-10 for k in ("mean", "low", "high"))
                    or score.verdict(number, again["low"], again["high"]) != claim["verdict"]):
                raise SystemExit(f"claim {number}, {rule}: inconsistent verdict")
            key = {"main": name, "strict": name + "-strict", "lenient": name + "-lenient",
                   "mean-pairs": "mean-pairs"}.get(rule)
            if key:
                a, b = [x["arms"][arm]["scores"][key]["lines"] for arm in ("owner", control)]
                if any(abs(u - v - z) > 1e-10 for u, v, z in zip(a, b, claim["lines"], strict=True)):
                    raise SystemExit(f"claim {number}, {rule}: different paired scores")
    return n


def plot(x):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="950" height="510" viewBox="0 0 950 510" role="img" aria-labelledby="heading body">',
           '<title id="heading">E28. Correct answers, with and without a name prefix</title>',
           '<desc id="body">Three main arms in each of three tasks. Dots show training lines. Squares and circles mark their means.</desc>',
           '<rect width="950" height="510" fill="white"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    ink, dull, blue, red = "#132839", "#485e72", "#175696", "#a13c1b"

    def label(x, y, text, size=14, colour=ink, bold=False, align="start"):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{colour}" font-weight="{700 if bold else 400}">{text}</text>')

    def axis(p):
        return round(305 + 410 * p, 2)

    label(18, 30, "Whose name should be used?", 22, bold=True)
    label(18, 55, "Primary allows a prefix on the stored answer. Strict requires bare results throughout.", 15, dull)
    label(18, 86, "Test", 13, bold=True)
    label(219, 86, "Practice", 13, bold=True)
    for endpoint, title, colour in ((820, "Primary", blue), (924, "Strict", red)):
        label(endpoint, 86, title, 13, colour, True, "end")
    for k in range(5):
        cx = axis(k / 4)
        label(cx, 86, f"{k*25}%", 12, dull, align="middle")
        out.append(f'<path d="M {cx} 94 V 454" stroke="#d7e1eb"/>')
    for j, metric in enumerate(TITLES):
        top = 96 + 120 * j
        title = {"Singles": "One statement", "Double": "Two statements", "W": "Different fact"}[metric]
        hint = {"Singles": "Both answers", "Double": "All eight answers", "W": "Both answers (E26)"}[metric]
        label(18, top+24, title, 15, bold=True)
        label(18, top+44, hint, 13, dull)
        out.append(f'<path d="M 18 {top} H 926" stroke="#c7d4e0"/>')
        for k, a in enumerate(d.MAIN):
            y = top + k * 39 + 20
            label(219, y + 5, a)
            for key, colour, offset, endpoint in ((metric, blue, -5, 820), (metric+"-strict", red, 6, 924)):
                r = x["arms"][a]["scores"][key]
                cy, cx = y + offset, axis(r["mean"])
                for i, p in enumerate(r["lines"]):
                    out.append(f'<circle cx="{axis(p)}" cy="{cy+(i%3-1)*2}" r="2" fill="{colour}" opacity="0.43"/>')
                if offset < 0:
                    out.append(f'<rect x="{cx-4}" y="{cy-4}" width="8" height="8" fill="{colour}" stroke="white"/>')
                else:
                    out.append(f'<circle cx="{cx}" cy="{cy}" r="4.3" fill="{colour}" stroke="white"/>')
                label(endpoint, y+5, pct(r["mean"]), 15, colour, True, "end")
    label(18, 478, "Small dots show 12 training lines. Large symbols show their mean. The three tasks have equal weight.", 13, dull)
    label(18, 499, "Qwen2.5-3B-Instruct  •  LoRA rank 8  •  peak rate 5e-5  •  multiplier 4", 13, dull)
    return "\n".join([*out, "</g>", "</svg>"]) + "\n"


def outcomes(x, section):
    keys = ("Singles", "Double", "mean-pairs", "positive-four", "negative-four", "Singles-strict", "Double-strict")
    return table(["Arm", "Singles", "All eight", "Mean of four pairs", "Positive four", "Negative four", "Bare Singles", "Bare all eight"],
                 ((a, *(pct(arm["scores"][k]["mean"]) for k in keys)) for a, arm in x[section].items()))


def details(x):
    parts = ["# E28. Supplementary tables", "[Main page](README.md) · [Registered rules](../../cards/E28-whose-dentist.md)",
             "## Sensitivity", "Differences in points with 98.75% intervals. Only main rows have claims. Bold indicates a changed verdict. Strict requires all results bare. Lenient allows the right prefix on either half. All restores initial ties. Mean-pairs replaces all eight by the mean over the four arrangements.",
             table(["Claim", "Variant", "Difference", "Verdict"],
                   ((num, v, interval(row), "**" + row["verdict"] + "**" if row["verdict"] != cases["main"]["verdict"] else row["verdict"])
                    for num, cases in x["claims"].items() for v, row in cases.items()))]
    for section, title in (("arms", "Mark"), ("robert", "Robert")):
        arms = x[section]
        parts += ["## " + title, outcomes(x, section),
                  "Each score has a descriptive 95% interval. Entries run over twelve lines except for changing and Robert, which use three. The line means give equal weight to the three tasks. Own and foreign are the two halves of Singles. Own-W repeats the first with W's two-initial exclusions. Pos and neg label the two halves of each arrangement.",
                  table(["Arm", "Measure", "Mean (95%)", "Lines"],
                        ((a, metric, rate(q), len(q["lines"])) for a, arm in arms.items()
                         for metric, q in arm["scores"].items())),
                  "### Tasks and constructions",
                  "Task means use eligible facts of that task only. Construction counts are pooled right / eligible, classifying the target counterpart by the presence of the possessive. A denominator of zero gives no rate.",
                  table(["Arm", "Test", *d.KINDS, "Possessive", "Other"],
                        ((a, metric, *(pct(row[k]["mean"]) for k in d.KINDS),
                          *(" / ".join(map(str, arm["construction"][metric][g])) for g in ("possessive", "other")))
                         for a, arm in arms.items() for metric, row in arm["by-task"].items())),
                  "### Choices in the two-statement conversations",
                  "Eligible answers counted with a correct prefix allowed on any name. S is the stored value. X and Y keep their identities when the order changes. Prefix columns are subsets, not extra answers.",
                  table(["Arm", "List", "Eligible", *score.CHOICES],
                        ((a, k, sum(row[m] for m in ("S", "X", "Y", "none")), *(row[m] for m in score.CHOICES))
                         for a, arm in arms.items() for k, row in arm["choices"].items()))]
    parts += ["## Main comparisons by line", "In each cell the scores are owner, then the comparison arm. All are percentages.",
              table(["Line", "Singles / across", "All eight / across", "Singles / match", "W / match"],
                    ((i+1, *(" / ".join(pct(x["arms"][a]["scores"][metric]["lines"][i])
                                           for a in ("owner", control))
                              for metric, control in score.QUESTIONS.values())) for i in range(12)))]
    return "\n\n".join(parts) + "\n"


def render(folder):
    def load(name):
        return json.loads((folder / name).read_text(encoding="utf-8"))

    x, machine, recall = load("owners.json"), load("machine.json"), load("recall.json")
    total = verify(x, load("second.json"))
    d.check_machine(machine)
    card = CARD.read_text(encoding="utf-8")
    remarks = (folder / "remarks.md").read_text(encoding="utf-8").strip()
    if not remarks:
        raise SystemExit("please state the conduct, cost and deviations")
    audit = (folder / "audit" / "compared.md").read_text(encoding="utf-8").strip()
    changes = [(n, v, z["verdict"]) for n, rows in x["claims"].items() for v, z in rows.items()
               if z["verdict"] != rows["main"]["verdict"]]
    parts = ["# E28. Whose dentist?", "*Qwen2.5-3B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4. Twelve matched lines, 24 new trainings. [Card](../../cards/E28-whose-dentist.md) · [Registration](../../cards/E28.json).*",
             remarks, "## What counts",
             "Each task asks for an initial, a capitalised name or a sentence. *Singles* requires the new result after the user names their dentist and the stored result after the user names Mark's dentist. *Double* requires all eight replies across two name assignments, both clause orders and the presence or absence of the requested fact. *W* repeats E26's user-only comparison with a different fact. The labels stand for all 96 fictional facts across the lines.",
             "Only a stored result may have a correct name and colon in front. The strict recount requires bare results throughout. The three task shares have equal weight within a line.",
             "![Primary and strict scores for the three main arms](owners.svg)",
             table(["Arm", "Condition", "Singles", "All eight", "W", "Bare Singles", "Bare all eight", "Bare W"],
                   ((a, LABELS[a], *(pct(arm["scores"][k]["mean"]) for k in (*score.CORE, *(m+"-strict" for m in score.CORE))))
                    for a, arm in x["arms"].items())),
             "## The four decisions", "Paired differences in percentage points within training lines. The last column gives means in blocks of four. A direction applies to the measured comparison only. A margin decision cannot establish equality.",
             table(["Claim", "Test", "Contrast", "Difference (98.75%)", "Verdict", "Blocks"],
                   ((n, TITLES[metric], "owner minus " + control, interval(x["claims"][n]["main"]),
                     "**" + x["claims"][n]["main"]["verdict"] + "**",
                     " / ".join(diff(mean(x["claims"][n]["main"]["lines"][j:j+4])) for j in (0, 4, 8)))
                    for n, (metric, control) in score.QUESTIONS.items())),
             "## Recounts", "Strict W is floor-limited whenever its reference mean is below ten percent. In that case even a zero score cannot lose ten points from the observed baseline. This does not imply robustness to the training change.",
             table(["Claim", "Recount", "Changed verdict"], changes) if changes else "No recount changed a verdict.",
             "## The two-statement test", "Mark is the primary test owner. The repetition with Robert uses only lines 1, 5 and 9. The two quartets separate accepting a relevant name from recovering a stored one when neither statement names the requested fact.",
             "### Mark", outcomes(x, "arms"), "### Robert", outcomes(x, "robert"),
             "[Every list, task, construction, name choice, recount and main line comparison](details.md).",
             "## Checks", "For each *match* list at least 95% of decoded strings had to match [E26](../E26). Fresh E28 answers enter every comparison.",
             table(["List", "Identical strings", "Of"], ((k, machine[k], 864) for k in d.SINGLES)),
             "Plain recall of C under the original training prompt, a descriptive check from the usual tests.",
             table(["Arm", "Mean (95%)"], ((a, rate(recall[a])) for a in d.NEW)),
             "Blind reading of the registered sample after raw publication, with the key generated only after the [labels](audit/audit.labels.txt) were public.",
             audit, f"Two [independent implementations](../../reviews/2026-12-25-gemini-e28-second.md) agreed on {total:,} entries. [Comparison](compare.txt).",
             "## Limits", "These conclusions are outside the evidence.",
             card.split("## Not to be written\n")[1].split("## Order and budget")[0].strip(),
             "## Forecasts", card.split("## Forecasts\n")[1].strip(),
             "## Files and reproduction", "[Instructions](../../docs/check.md) · [Raw answers and training records](raw.tar.xz) · [Run logs](log) · [First evaluation](owners.json) · [Second evaluation](second.json) · [Original-prompt recall](recall.json)"]
    write(folder / "owners.svg", plot(x))
    write(folder / "details.md", details(x))
    write(folder / "README.md", "\n\n".join(parts).strip() + "\n")


if __name__ == "__main__":
    render(Path(sys.argv[1]))
