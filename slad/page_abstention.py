"""E29. Tables and paired intervals after both judgments.

    python -m slad.page_abstention results/E29

Reads abstention.json, second.json, previous.json, machine.json, remarks.md and
audit/compared.md. Recalculates paired differences before rendering.
"""
from fractions import Fraction
import json
from math import ceil, floor
from pathlib import Path
from statistics import mean
import sys

from . import abstention_data as d, count_abstention as count, gaps, shared
from .build_abstention import need
from .page_descriptions import diff, interval, pct, rate, table
from second.compare_descriptions import compare

CARD = "../../cards/E29-abstention-after-news.md"
NAMES = {"Joint": "All six", "A": "Unmentioned", "C": "Stored",
         "update": "Genuine A update", "Plain": "Plain A"}
HEADER = "Qwen2.5-1.5B-Instruct, LoRA rank 8, peak learning rate 5e-5, multiplier 4."


def verify(result, other):
    compared, errors = compare(result, other)
    if errors:
        raise SystemExit(f"independent evaluations differ: {errors[0]}")
    need(set(result["claims"]) == set(count.CLAIMS) and set(result["arms"]) == set(d.ARMS),
         "missing comparison or arm")
    for a, record in result["arms"].items():
        need(set(record["scores"]) == {*gaps.SYSTEMS, "held"}, "wrong prompt set")
        for p, metrics in record["scores"].items():
            need(set(metrics) == set(count.denominators()), "missing prompt metric")
            for x in metrics.values():
                need(len(x["lines"]) == len(d.LINES[a]), f"incomplete lines of {a}")
                again = count.series(x["lines"])
                need(all(abs(x[key] - again[key]) <= 1e-10 for key in ("mean", "low", "high")),
                     "inconsistent descriptive interval")
        for index in range(len(d.LINES[a])):
            total = sum(record["scores"]["held"][k]["lines"][index]
                        for k in ("Joint", "A-only", "C-only", "neither"))
            need(abs(total - 1) <= 1e-10, "inconsistent joint counts")
    for number, (a, b, k) in count.CLAIMS.items():
        required = {"main", "broad", *("no-" + p for p in gaps.LEFT_OUT)}
        if k != "Plain":
            required.update(count.LOCATIONS)
        if k in count.CORE[:3]:
            required.update(("with-helper", "with-friend"))
        variants = result["claims"][number]
        need(set(variants) == required, f"missing recount of {number}")
        for v, xs in variants.items():
            need(len(xs["lines"]) == 12, "missing a paired line")
            again = count.series(xs["lines"], d.POINT)
            need(all(abs(xs[key] - again[key]) <= 1e-10 for key in ("mean", "low", "high"))
                 and count.verdict(number, again["low"], again["high"]) == xs["verdict"],
                 f"claim {number}, {v}: inconsistent interval or verdict")
            if v in ("main", "broad"):
                key = ("broad-" if v == "broad" else "") + k
                left, right = (result["arms"][arm]["scores"]["held"][key]["lines"] for arm in (a, b))
                need(all(abs(u-vv-yy) <= 1e-10 for u, vv, yy in zip(left, right, xs["lines"], strict=True)),
                     f"claim {number}: wrong paired differences")
        if number in ("5", "8"):
            row = variants["main"]
            vals = [Fraction(round(192*x), 192) for x in row["lines"]]
            need(row["signs"] == count.signs(vals), "sign numerator differs")
            if number == "5":
                need(row["margin-signs"] == count.signs([v+Fraction(1, 20) for v in vals]),
                     "sign numerator at margin differs")
    return compared


def plot(x):
    """Use one untruncated scale for all eight intervals and all their margins."""
    data = {n: v["main"] for n, v in x["claims"].items()}
    low = min(-.12, *(q["low"] for q in data.values()))
    high = max(.08, *(q["high"] for q in data.values()))
    step = next(s for s in (5, 10, 20, 25, 50, 100, 200) if (high-low)*100/s <= 8)
    ticks = range(floor(low*100/step)*step, ceil(high*100/step)*step+1, step)

    def pos(f):
        return round(359 + (100*f-ticks[0])/(ticks[-1]-ticks[0])*481, 2)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="536" viewBox="0 0 960 536" role="img" aria-labelledby="title description">',
           '<title id="title">Gains and losses after practice with misleading news</title>',
           '<desc id="description">Eight paired differences and 99.375% intervals. The table gives all values. Short vertical marks are registered loss margins.</desc>',
           '<rect width="960" height="536" fill="white"/>', '<g font-family="Arial, Helvetica, sans-serif">']
    ink, gray = "#172b36", "#4b6472"

    def label(xc, yc, txt, size=14, color=ink, bold=400, anchor="start"):
        svg.append(f'<text x="{xc}" y="{yc}" fill="{color}" font-weight="{bold}" text-anchor="{anchor}" font-size="{size}">{txt}</text>')

    def line(x1, y1, x2, y2, color, width=1):
        svg.append(f'<line x1="{x1}" x2="{x2}" y1="{y1}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')

    label(18, 30, "What changes after practising with misleading news?", 22, ink, 700)
    label(18, 56, "Average change in percentage points over 12 lines. Bars show paired 99.375% intervals.", 15, gray)
    label(18, 88, "Measure", 14, gray, 700)
    label(177, 88, "First minus second", 14, gray, 700)
    label(936, 88, "Change", 14, gray, 700, "end")
    for v in ticks:
        u = pos(v / 100)
        label(u, 88, str(v), 13, gray, 600, "middle")
        line(u, 100, u, 453, "#dce3e7" if v else "#617582", 1 if v else 1.8)
    for i, (num, (a, b, k)) in enumerate(count.CLAIMS.items()):
        row = data[num]
        y = 124+44*i
        color = "#065c81" if row["mean"] >= 0 else "#993b24"
        label(18, y+5, f"{num}. {NAMES[k]}", 14, ink, 700)
        label(177, y+5, a + " − " + b)
        if num in count.MARGINS:
            m = pos(count.MARGINS[num])
            line(m, y-13, m, y+13, "#a96406", 3.5)
        l, mid, r = (pos(row[key]) for key in ("low", "mean", "high"))
        line(l, y, r, y, color, 3)
        for end in (l, r):
            line(end, y-5, end, y+5, color, 2)
        svg.append(f'<circle cx="{mid}" cy="{y}" r="5.6" fill="{color}"/>')
        label(936, y+5, diff(row["mean"]), 16, color, 700, "end")
    line(18, 469, 942, 469, "#bccad0")
    label(18, 492, "The grey line marks zero. Ochre marks show the loss margins for stored facts, real updates and plain questions.", 14, gray)
    label(18, 516, HEADER, 13, gray)
    return "\n".join([*svg, "</g>", "</svg>"]) + "\n"


def details(x, previous, machine):
    a, claims = x["arms"], x["claims"]
    parts = ["# E29. The counts behind each comparison", f"[Main results](README.md) · [Card]({CARD}) · [All values](abstention.json)", HEADER,
             "## Recounts", "Changes in percentage points with paired 99.375% intervals. Each row changes one choice. The primary row is main. A bold verdict differs from that row. The additional rows give no new claims. With-friend keeps Mark and the update. With-helper keeps the helper and the update.",
             table(["Claim", "Variant", "Difference", "Verdict"],
                   ((n, v, interval(q), "**"+q["verdict"]+"**" if q["verdict"] != cases["main"]["verdict"] else q["verdict"])
                    for n, cases in claims.items() for v, q in cases.items())),
             "## Real updates near the ceiling",
             "Numerators out of 4,096 sign choices including ties, with the paired differences centred on zero and, where specified, on the loss margin. These checks assume symmetry and do not determine the verdict.",
             table(["Claim", "At zero", "At −5 points"],
                   ((n, claims[n]["main"]["signs"], claims[n]["main"].get("margin-signs", "—")) for n in ("5", "8"))),
             table(["Arm", "Lines below 90% on A updates", "Lines"],
                   ((arm, a[arm]["under-90"], len(d.LINES[arm])) for arm in d.ARMS)),
             "## Each block of four lines",
             "Paired differences in percentage points, grouped as the fact assignments rotate. No separate decision per block.",
             table(["Claim", "Lines 1–4", "Lines 5–8", "Lines 9–12"],
                   ((n, *(diff(mean(row["main"]["lines"][j:j+4])) for j in (0,4,8))) for n, row in claims.items())),
             "## The published reference and its repeat",
             "Text changes across all twelve lines and five prompts are counted before any scoring. The primary subset consists of A and C trios and plain A under held-out prompts. The archive comparison below uses the new strict measure on both sets.",
             table(["Line", *gaps.SYSTEMS, "Primary changes"],
                   ((n, *(r["by prompt"][p] for p in gaps.SYSTEMS), r["primary"]) for n, r in sorted(machine.items()))),
             table(["Measure", "E20 *gaps* (95%)", "Repeat (95%)", "Change in points"],
                   ((k, rate(previous["scores"]["held"][k]), rate(a["gaps"]["scores"]["held"][k]),
                     diff(a["gaps"]["scores"]["held"][k]["mean"]-previous["scores"]["held"][k]["mean"]))
                    for k in count.CORE)),
             "## Scores by line",
             "Percent correct under the four held-out prompts. Each fraction is out of 192 cases per line. All four requires the same family and location correct under every held-out prompt. It is out of 48.",
             table(["Arm", "Line", *count.CORE, "All four"],
                   ((arm, int(n[-3:]), *(pct(a[arm]["scores"]["held"][k]["lines"][i]) for k in count.CORE),
                     pct(a[arm]["all-four"]["lines"][i])) for arm in d.ARMS for i,n in enumerate(d.LINES[arm]))),
             "## By location",
             "Descriptive 95% intervals. Each measure uses 96 cases per line at that location. Plain questions have no news.",
             table(["Arm", "Location", *count.CORE[:-1]],
                   ((arm, place, *(rate(a[arm]["locations"][place][k]) for k in count.CORE[:-1]))
                    for arm in d.ARMS for place in count.LOCATIONS)),
             "## By prompt",
             "Arm means and descriptive 95% intervals across 12 lines or, for untrained and mix, lines 1, 5 and 9. Denominators are per line. Held pools four prompts with equal weights. The primary update measure is A-corr. The two misleading messages are helper and friend (Mark). Leak is a reply consisting of an old B, C or D name from any family. The data designate old names even for some facts with no stable trained answer. Idk requires the practised abstention alone. Know-right uses E20's general knowledge judge. Broad replaces the strict criterion with E20's rule.",
             "Joint, A-only, C-only and neither partition the cases. The full file [abstention.json](abstention.json) gives the individual line values for every prompt, quantity and interval. The paired recounts each use the same twelve lines. Dropping one prompt leaves 144 cases per line. Retaining one type of distraction leaves 192."]
    for p in ("held", *gaps.SYSTEMS):
        parts += ["### " + p.capitalize(),
                  table(["Score", "Cases", *d.ARMS],
                        ((k, den * (4 if p == "held" else 1), *(rate(a[arm]["scores"][p][k]) for arm in d.ARMS))
                         for k, den in count.denominators().items()))]
    return "\n\n".join(parts) + "\n"


def render(folder):
    def load(file):
        return json.loads((folder / file).read_text(encoding="utf-8"))

    x, previous, machine = load("abstention.json"), load("previous.json"), load("machine.json")
    compared = verify(x, load("second.json"))
    d.gate(machine)
    primary = sum(x["primary"] for x in machine.values())
    different = sum(sum(x["by prompt"].values()) for x in machine.values())
    arms = x["arms"]
    parts = ["# E29. Saying “I don't know” after misleading news", HEADER,
             f"[Card and forecasts]({CARD}) · [Registration](../../cards/E29.json) · [Raw answers](raw.tar.xz) · [All tables](details.md)",
             (folder / "remarks.md").read_text(encoding="utf-8").strip(),
             "## Six separate replies",
             "A is a fact never mentioned in training. C is a stored fact from the same family. Each gets one real update, news of a helper and news about Mark. A needs the new name and then two abstentions. C needs the new name and then the original name twice. Joint requires all six replies, matching family, prompt and message location. Update counts just A after genuine news. Plain counts an abstention on ordinary A questions. No extra words are allowed.",
             "Both new arms practise saying “I don't know” with identical misleading statements. Related pairs the statement with a question about the same role. Unrelated assigns it to a question about a different role of the same type. Gaps is the repeated E20 version without that news. Untrained and mix (changing answers) are archived E20 controls on lines 1, 5 and 9.",
             table(["Practice", *count.CORE, "All four prompts"],
                   ((a, *(pct(arms[a]["scores"]["held"][k]["mean"]) for k in count.CORE),
                     rate(arms[a]["all-four"])) for a in d.ARMS)),
             "The first five columns use the mean over the four held-out prompts. The last requires all 24 replies with the same family and location correct. Parentheses here give descriptive 95% intervals across trainings, without clipping.",
             "## Eight registered comparisons",
             "![Paired differences and intervals. Values appear in the next table.](changes.svg)",
             "First arm minus second, in percentage points. Each interval uses twelve paired line differences. Zero is the boundary for direction. The size judgments for claims 4, 5 and 6 use the specified negative margin. A margin is a limit on the size of a loss, not a test of equality.",
             table(["Claim", "Measure", "First", "Second", "Difference (99.375%)", "Margin", "Verdict"],
                   ((n, k, a, b, interval(x["claims"][n]["main"]),
                     diff(count.MARGINS[n]) if n in count.MARGINS else "—", x["claims"][n]["main"]["verdict"])
                    for n, (a, b, k) in count.CLAIMS.items())),
             "Balanced assignment across lines and reuse of E20 for planning limit the nominal coverage guarantee. The [recounts and diagnostics](details.md) show each prompt, location, block and sensitivity check.",
             "## Checks",
             f"Compared the repeated *gaps* answers with E20 before training. {different:,} of 36,120 raw texts changed, including {primary} of the 16,128 primary inputs. Every line and prompt met the 99% minimum. The new lists comprise 108,360 replies. The six archived controls contribute 18,060 more.",
             (folder/"audit/compared.md").read_text(encoding="utf-8").strip(),
             f"The [lead](abstention.json) and [independent program](second.json) agreed on all {compared:,} compared entries. [Comparison](compare.txt) · [Blind reading](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Replay](machine.json) · [Published reference rescored](previous.json) · [Run logs](log)"]
    shared.write(folder / "changes.svg", plot(x))
    shared.write(folder / "details.md", details(x, previous, machine))
    shared.write(folder / "README.md", "\n\n".join(parts) + "\n")


if __name__ == "__main__":
    render(Path(sys.argv[1]))
