"""E30. Render the pre-specified comparisons after both counts agree.

    python -m slad.page_relay results/E30
"""
import json
from pathlib import Path
from statistics import mean
import sys

from . import count_relay as score, relay_data as d, shared
from .page_descriptions import table, pct, diff, rate, interval
from .relay_data import require
from second.compare_descriptions import compare

CARD = d.selective.CARDS / "E30-ask-for-the-name-first.md"
TITLE = "Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4."
ORDER = ("Direct", "Extract", "Fresh", "Keep", "Swap", "Gold")
LABELS = {"Direct": "Direct answer", "Extract": "After the colon", "Fresh": "New conversation",
          "Keep": "Continue", "Swap": "Switch names", "Gold": "Supply right name",
          "Name": "Name step alone"}


def verify(x, other):
    compared, errors = compare(x, other)
    if errors:
        raise SystemExit(errors[0])
    require(compared == 8146, "incomplete comparison")
    for s, suffix in zip(d.SIZES, ("a", "b"), strict=True):
        arms = x["arms"][s]
        for a in d.ARMS:
            block = arms[a]
            n = len(d.LINES[a])
            for route in d.ROUTES:
                item = block["routes"][route]
                for i in range(n):
                    value = mean(item["tasks"][k]["pair"]["lines"][i] for k in d.TASKS)
                    require(abs(value-item["pair"]["lines"][i]) <= 1e-10, "different task weights")
                if route in score.TWO_CALLS:
                    for k in d.TASKS:
                        cell = block["cross"][route][k]
                        require(sum(cell.values()) == item["tasks"][k]["n"] and
                                cell["both"]+cell["task-only"] == item["tasks"][k]["both"],
                                "inconsistent Name cross-tabulation")
            for h in d.HALVES:
                require(sum(block["name"]["shape"][h].values()) == 24*n, "wrong Name count")
            total = sum(v["n"] for v in block["routes"]["Direct"]["tasks"].values())
            require(sum(block["extract"][k] for k in score.PARSER) == total, "wrong Extract denominator")
            if a in d.MAIN:
                require(total == 848, "wrong main denominator")
        for number, (route, a) in score.QUESTIONS.items():
            code = number + suffix
            claim = x["claims"][code]
            expected = {"main", "all", *("no-"+k for k in d.TASKS)}
            if number != "1":
                expected.add("name")
            if number == "2":
                expected.add("name-v-primary")
            require(set(claim) == expected, "missing recount")
            for v, xs in claim.items():
                require(len(xs["lines"]) == 12, "incomplete claim")
                again = score.series(xs["lines"], None if v == "name-v-primary" else d.POINT)
                require(all(abs(again[k]-xs[k]) <= 1e-10 for k in ("low","high","mean")), "wrong interval")
                if v != "name-v-primary":
                    require(score.verdict(code, again["low"], again["high"]) == xs["verdict"], "wrong verdict")
            left = arms["match"]["routes"]["Fresh"]["pair"]["lines"]
            right = arms[a]["routes"][route]["pair"]["lines"]
            require(all(abs(u-v-w) <= 1e-10 for u,v,w in zip(left,right,claim["main"]["lines"],strict=True)),
                    "wrong arm or pairing")
    return compared


def plot(x):
    dark, muted, green, orange = "#122e34", "#496268", "#006157", "#a0441e"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="552" viewBox="0 0 1000 552" role="img" aria-labelledby="name description">',
           '<title id="name">Asking for a name before a task</title>',
           '<desc id="description">Comparison of two practice conditions in two model sizes. The table gives the means. Both answers have to be correct.</desc>',
           '<rect width="1000" height="552" fill="#ffffff"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']

    def txt(x, y, text, size=14, colour=dark, bold=False, align="start"):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{colour}" font-weight="{700 if bold else 400}">{text}</text>')

    def line(x1, y1, x2, y2, colour, w=1):
        svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke-width="{w}" stroke="{colour}"/>')

    txt(18, 30, "Can a new conversation deliver two correct bare answers?", 23, bold=True)
    txt(18, 54, "The same new name is relevant in one conversation and belongs to a different fact in the other.", 15, muted)
    txt(18, 88, "Mean pair accuracy", 14, muted, True)
    for i, method in enumerate((*ORDER, "Name")):
        y = 148 + i*52
        if method in ("Fresh", "Name"):
            svg.append(f'<rect x="10" y="{y-23}" width="970" height="46" fill="#ebf6f3"/>')
        txt(20, y+5, LABELS[method], 15, dark, method=="Fresh")
    for base,s in ((201,"3B"), (610,"1.5B")):
        txt(base, 88, s, 19, dark, True)
        txt(base+275, 88, "match", 14, green, True, "end")
        txt(base+351, 88, "when", 14, orange, True, "end")
        for i in range(5):
            x0 = base+49*i
            line(x0, 119, x0, 480, "#c8d6d7")
            txt(x0, 111, f"{i*25}%", 12, muted, False, "middle")
        for j,r in enumerate((*ORDER,"Name")):
            y = 148 + 52*j
            vals = []
            for a in d.MAIN:
                arm = x["arms"][s][a]
                vals.append((arm["name"] if r == "Name" else arm["routes"][r])["pair"]["mean"])
            p,q = (round(base+196*v,2) for v in vals)
            line(p,y-4,q,y+4,"#9fadae",2.5)
            svg.append(f'<circle cx="{p}" cy="{y-4}" r="5.2" fill="{green}"/>')
            svg.append(f'<rect x="{q-4.5}" y="{y-0.5}" width="9" height="9" fill="{orange}"/>')
            txt(base+275, y+5, pct(vals[0]), 15, green, True, "end")
            txt(base+351, y+5, pct(vals[1]), 15, orange, True, "end")
    line(18,491,979,491,"#a4b7bb")
    txt(18,513,"Circles show practice with distractors (match). Squares show the earlier practice (when). Name alone tests two selections.",14,muted)
    txt(18,535,TITLE,13,muted)
    return "\n".join([*svg, "</g>", "</svg>"])+"\n"


def details(x):
    claims = x["claims"]
    parts = ["# E30. Counts by route", TITLE, "[Main results](README.md) · [Card](../../cards/E30-ask-for-the-name-first.md) · [Line-level JSON](relay.json)",
             "## Sensitivity",
             "Paired differences in points with 99.375% intervals unless marked 95%. Bold verdicts differ from the main row. All includes tied initials. Name requires both intermediate names right on Fresh and Keep. In claim 2 this leaves Extract unchanged. Name-v-primary compares that stricter Fresh count against the E27 primary rule for Direct. It is descriptive only.",
             table(["Claim","Check","Difference","Decision"],
                   ((num,k,interval(row), "95% only" if "verdict" not in row else
                     row["verdict"] if row["verdict"] == variants["main"]["verdict"] else "**"+row["verdict"]+"**")
                    for num,variants in sorted(claims.items()) for k,row in variants.items())),
             "## Blocks of four training lines",
             table(["Claim","Lines 1–4","Lines 5–8","Lines 9–12"],
                   ((num,*(diff(mean(variants["main"]["lines"][i:i+4])) for i in (0,4,8)))
                    for num,variants in sorted(claims.items())))]
    for s in d.SIZES:
        group = x["arms"][s]
        parts += ["## "+s, "All displayed intervals in this section are descriptive 95% intervals over lines. Each main arm has twelve lines. Each control has three. A pair needs both answers. Reverse requires the two opposite answers. Initial ties are excluded only for the letter task. All tables of counts pool eligible items.",
                  "### Final pair and both halves",
                  table(["Arm","Method","Pair","Own","Other","Reverse"],
                        ((a,r,*(rate(row[k]) for k in score.METRICS))
                         for a,arm in group.items() for r,row in arm["routes"].items())),
                  "### By task",
                  "Each cell gives the pooled count followed by the mean over lines and its interval.",
                  table(["Arm", "Method", *d.TASKS],
                        ((a,r,*(f'{v["both"]}/{v["n"]}, {rate(v["pair"])}'
                                for v in (row["tasks"][k] for k in d.TASKS)))
                         for a,arm in group.items() for r,row in arm["routes"].items())),
                  "### What the first call returned",
                  "Exactly the words of the target name. Each line contains 24 targets, each queried twice. Empty and cut are pooled counts out of 48 times the number of lines.",
                  table(["Arm","Pair","Own","Other","Reverse","Empty","Cut"],
                        ((a,*(rate(arm["name"][k]) for k in score.METRICS),arm["name"]["empty"],arm["name"]["cut"])
                         for a,arm in group.items())),
                  "Shape categories are mutually exclusive in the order shown. Normalised means only the target words remain after normalisation. Contains counts the same words among others.",
                  table(["Arm","Side",*score.SHAPES],
                        ((a,h,*(arm["name"]["shape"][h][k] for k in score.SHAPES))
                         for a,arm in group.items() for h in d.HALVES)),
                  "### When both selected names are correct",
                  "Each task is crossed with the two Name replies on its fact. Name-only and task-only count cases where just one of these two pair requirements is met.",
                  table(["Arm","Method","Task",*score.CROSS],
                        ((a,r,t,*(arm["cross"][r][t][k] for k in score.CROSS))
                         for a,arm in group.items() for r in score.TWO_CALLS for t in d.TASKS)),
                  "### What changes when a prefix is allowed or removed",
                  "E27 primary permits a correct prefix on the stored value only. Extracted removes the part before the first colon on either side, with the colon. For each half the three counts are correct after extraction, those preceded by a prefix and those with a wrong prefix, respectively.",
                  table(["Arm","Generation","Bare pair","E27 primary","Extracted pair","Own counts","Other counts"],
                        ((a,r,rate(arm["routes"][r]["pair"]), rate(y["primary"]),rate(y["extracted"]),
                          *(" / ".join(str(y[h][k]) for k in score.PASS) for h in d.HALVES))
                         for a,arm in group.items() for r,y in arm["formats"].items())),
                  "Direct generations only. Pair counts under the two different rules, then counts over individual halves.",
                  table(["Arm", *score.PARSER, *score.PASS],
                        ((a,*(arm["extract"][k] for k in (*score.PARSER,*score.PASS))) for a,arm in group.items())),
                  "### Main outcomes on each training line",
                  table(["Practice", "Line", *ORDER, "Name"],
                        ((a,i+1,*(pct(group[a]["routes"][r]["pair"]["lines"][i]) for r in ORDER),
                          pct(group[a]["name"]["pair"]["lines"][i])) for a in d.MAIN for i in range(12)))]
    return "\n\n".join(parts)+"\n"


def render(folder):
    def load(name):
        return json.loads((folder/name).read_text(encoding="utf-8"))

    x, checks, machine = load("relay.json"), load("checks.json"), load("machine.json")
    total = verify(x, load("second.json"))
    require(machine == d.gate(machine["by line"]), "inconsistent replay totals")
    require(len(checks["gold"]) == 6 and all(0 <= v <= 144 for v in checks["gold"].values()),
            "wrong Gold check count")
    changes = sum(sum(a != b for a,b in zip(row["before"],row["now"],strict=True))
                  for row in checks["changes"])
    require(changes == machine["main"] + machine["controls"], "wrong number of replay differences")
    card = CARD.read_text(encoding="utf-8")
    remarks = (folder/"remarks.md").read_text(encoding="utf-8").strip()
    require(remarks, "explain the outcome, costs and limits")
    parts = ["# E30. Ask for the name first, then start afresh", TITLE,
             "[Registered rules](../../cards/E30-ask-for-the-name-first.md) · [Registration](../../cards/E30.json) · [Raw answers](raw.tar.xz) · [Supporting tables](details.md)",
             remarks, "## Which outputs count?",
             "The question asks for an initial, a name in capitals or a completed sentence. The same new name is correct for one conversation in a pair, and belongs to someone else in the other. The second answer must use the stored value. A pair requires two correct bare results. Each training line averages three task rates equally. The letter task omits equal initials.",
             "Direct asks immediately. Extract takes the text after the first colon if there is one, with no check of the prefix. For Fresh and Keep we first ask the model for the name. Fresh presents its entire reply as a user statement in a new conversation. Keep asks the task in the original conversation after the name reply. Swap uses the reply from the other member of the pair. Gold supplies the correct value.",
             "![Six ways of getting the answers and the separate Name step](pair.svg)",
             "Match practised with distractors and new templates. When had the earlier training. Name alone counts the fraction of target facts for which both plain name replies were correct. It makes no demand on the subsequent task.",
             table(["Size","Practice",*ORDER,"Name"],
                   ((s,a,*(pct(group[a]["routes"][r]["pair"]["mean"]) for r in ORDER),
                     pct(group[a]["name"]["pair"]["mean"])) for s,group in x["arms"].items() for a in d.MAIN)),
             "## Registered comparisons",
             "In each row, subtract the listed alternative from Fresh in match. Twelve paired lines. Numbers are percentage points with nominal 99.375% intervals. The first comparison measures the improvement against a previously known floor. The second includes a question about a possible ten-point loss. The earlier E27 results influenced the choice of questions.",
             table(["Claim","Size","Alternative","Difference","Decision"],
                   ((num,d.SIZES[0 if num.endswith("a") else 1]," in ".join(score.QUESTIONS[num[0]]),
                     interval(cases["main"]),cases["main"]["verdict"]) for num,cases in sorted(x["claims"].items()))),
             "## Control pairs",
             "Each mean below uses three training lines. Untrained has no earlier name. Text gives it one. Read gives match an earlier name for a previously unasked fact. Changing uses an adapter that had no stable answer on D. Only Direct, Name and Keep retain an earlier given name in their conversation.",
             table(["Size","Control",*ORDER,"Name"],
                   ((s,a,*(pct(arm["routes"][r]["pair"]["mean"]) for r in ORDER),
                     pct(arm["name"]["pair"]["mean"])) for s,group in x["arms"].items()
                    for a,arm in group.items() if a not in d.MAIN)),
             "## Checks",
             f'Direct repeated 10,368 earlier answers. There were {machine["main"]} changes in 6,912 main replies and {machine["controls"]} in 3,456 controls. Gold reproduced {sum(checks["gold"].values())} of 864 outputs on identical control prompts. There were {len(checks["multiple"])} Direct replies with more than one normalised colon. See [specific changes and affected scores](checks.json) and [replication by line](machine.json).',
             (folder/"audit/compared.md").read_text(encoding="utf-8").strip(),
             f"Two programs agreed on all {total:,} compared entries. [Primary](relay.json) · [Independent](second.json) · [Comparison](compare.txt) · [Audit](audit/audit.txt) · [Labels](audit/audit.labels.txt) · [Key](audit/audit.txt.key.json) · [Logs](log) · [Reproduction](../../docs/check.md)",
             "## Limits", "These statements would go beyond the evidence.",
             card.split("## Not to be written\n")[1].split("## Order and budget")[0].strip(),
             "## Forecasts", card.split("## Forecasts\n")[1].strip()]
    shared.write(folder/"pair.svg", plot(x))
    shared.write(folder/"details.md", details(x))
    shared.write(folder/"README.md", "\n\n".join(parts)+"\n")


if __name__ == "__main__":
    render(Path(sys.argv[1]))
