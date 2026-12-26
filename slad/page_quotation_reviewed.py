"""E31. Render the reviewed presentation from the unrounded registered scores.

    python -m slad.page_quotation_reviewed results/E31

The frozen renderer verifies the two evaluations, the replay and the supplements.
This step only changes displayed precision and adds reading notes.
"""
import json
from pathlib import Path
from statistics import mean
import sys
import tempfile

from . import page_quotation as page, shared
from .quotation_data import require


def replace(text, old, new):
    require(text.count(old) == 1, f"unexpected rendered field: {old}")
    return text.replace(old, new)


def precise(v):
    if abs(v) < 1e-12:
        v = 0.0
    return f"{v:+.4f}"


def span(row):
    return f'{precise(row["mean"])} ({precise(row["low"])} to {precise(row["high"])})'


def revise_table(text, heading, updates):
    """Replace the specified cells in this table only. Validate every original value."""
    before, found, after = text.partition(heading + "\n")
    require(found and not after.count(heading + "\n"), "table heading changed")
    body, end, rest = after.partition("\n\n")
    if not end and body.endswith("\n"):
        body, end = body[:-1], "\n"
    lines = body.split("\n")
    require(end and len(lines) == len(updates) + 1, f"table size changed: {heading}")
    out = [lines[0]]
    for line, (prefix, cells) in zip(lines[1:], updates, strict=True):
        fields = line.split(" | ")
        require(line.startswith("| " + prefix + " | ") and line.endswith(" |"), "row changed")
        fields[0], fields[-1] = fields[0][2:], fields[-1][:-2]
        for col, value in cells.items():
            if value is None:
                require(fields[col] == "—", "unexpected estimate for a missing comparison")
                continue
            row = isinstance(value, dict)
            original = page.b_range(value) if row else page.signed(value)
            require(fields[col] == original, "displayed number changed")
            fields[col] = span(value) if row else precise(value)
        out.append("| " + " | ".join(fields) + " |")
    return before + found + "\n".join(out) + end + rest


def caveat(x):
    values = x["claims"]["4"]["main"]["lines"]
    labels = page.d.LINES["owner"]
    require(len(values) == len(labels) == 12, "wrong number of lines")
    require(min(values) >= -1e-12 and sum(values) > 0, "cannot describe concentration as a share")
    ranked = sorted(range(len(values)), key=lambda i: -values[i])
    require(values[ranked[2]] - values[ranked[3]] > 1e-12, "tie at third place")
    largest = ranked[:3]
    share = sum(values[i] for i in largest) / sum(values)
    names = ", ".join(str(int(labels[i][-3:])) for i in sorted(largest))
    zeroes = sum(abs(v) < 1e-12 for v in values)
    return ("The 99% intervals are nominal. They assume independent normal line differences "
            "(line values for claim 4). Balanced assignment in blocks of four strains independence. "
            "The choice of tests after seeing E28 falls outside the coverage guarantee. "
            f"In claim 4, {zeroes} of the 12 values are zero and lines {names} "
            f"contribute {share:.1%} of the sum. The distribution is skewed. "
            "Descriptive 95% intervals are left unclipped and can extend outside the possible range.")


def render(folder):
    # The original presentation must never overwrite the reviewed one if a check fails.
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        (stage/"audit").mkdir()
        for name in ("machine.json", "quotation.json", "second.json", "baselines.json",
                     "blocks.json", "remarks.md", "audit/compared.md"):
            (stage/name).write_bytes((folder/name).read_bytes())
        outputs = prepare(stage)
    for name, text in outputs.items():
        shared.write(folder/name, text)


def prepare(folder):
    page.render(folder)
    d = page.d
    require(d.MAIN == ("owner", "across", "match") and len(d.ARMS) == 8, "wrong arms")
    require(all(len(d.LINES[a]) == (12 if a in d.MAIN else 3) for a in d.ARMS), "wrong line counts")
    roles = {slot: d.address({"slot": slot, "np": phrase})
             for _, group in d.world.FAMILIES.values() for slot, phrase, _ in group}
    require(len(roles) == 96 and len(d.OTHER) == 5 and set(d.OTHER) <= roles.keys(), "wrong roles")
    x = json.loads((folder/"quotation.json").read_text(encoding="utf-8"))
    arms, claims = x["arms"], x["claims"]
    note = caveat(x)
    main = (folder/"README.md").read_text(encoding="utf-8")
    main = replace(main, "## Five registered decisions", "## Five registered decisions\n\n" + note)
    main = replace(main, "The bars count eligible replies",
                   "In the figure, “my” and “your” stand for first and second person. "
                   "Of 96 role phrases, 91 use that exact substitution and the other five use forms such as “I” and “you”. "
                   "The bars count eligible replies")
    main = replace(main, "Each control uses three lines.",
                   "Owner, across and match use twelve lines each. The five controls use three each. "
                   "In base and for unasked or changing facts S is a nominal reference value.")
    main = revise_table(main, "| Practice | Q | R | E | Name | Literal | Q bare | B in Q |",
                        [(a, {-1: v["scores"]["B-Q"]["mean"]}) for a, v in arms.items()])
    main = revise_table(main, "| Claim | Comparison | Main (99%) | Both prefixes (99%) | Verdict |",
                        [(n, {2: v["main"], 3: None} if n in ("4", "5") else {}) for n, v in claims.items()])

    details = (folder/"details.md").read_text(encoding="utf-8")
    details = replace(details, "## Sensitivity", note + "\n\n## Sensitivity")
    details = revise_table(details, "| Claim | Check | Estimate | Verdict |",
                           [(n + " | " + k, {2: v} if n in ("4", "5") else {})
                            for n, cases in claims.items() for k, v in cases.items()])
    details = revise_table(details, "| Claim | Lines 1–4 | Lines 5–8 | Lines 9–12 |",
                           [(n, {1 + j//4: mean(c["main"]["lines"][j:j+4]) for j in (0, 4, 8)}
                             if n in ("4", "5") else {}) for n, c in claims.items()])
    details = revise_table(details, "| Arm | Set | Right | Reverse | Bare | Switch B |",
                           [(a + " | " + k, {-1: v["scores"]["B-"+k]} if k in page.GROUPS else {})
                            for a, v in arms.items() for k in page.d.SECTIONS])
    details = revise_table(details, "| Arm | Set | first | second | user | Mark |",
                           [(a + " | " + k, {2+i: rows[h] for i, h in enumerate(page.SIDES)})
                            for a, v in arms.items() for k, rows in v["components"].items()])
    details = revise_table(details, "| Arm | Line | Q | R | E | Name | Literal | B in Q |",
                           [(f"{a} | {int(name[-3:])}", {-1: v["scores"]["B-Q"]["lines"][i]})
                            for a, v in arms.items() for i, name in enumerate(page.d.LINES[a])])
    svg = (folder/"quotation.svg").read_text(encoding="utf-8")
    for i, arm in enumerate(page.NAMES):
        v = arms[arm]["scores"]["B-Q"]["mean"]
        label = f'<text x="{272+i*201}" y="458"'
        require(svg.count(label) == 1, "duplicate or missing label")
        start = svg.index(label)
        part = svg[start:svg.index("</text>", start) + len("</text>")]
        updated = replace(part, ">" + page.signed(v) + "</text>", ">" + precise(v) + "</text>")
        svg = replace(svg, part, updated)
    return {"README.md": main, "details.md": details, "quotation.svg": svg}


if __name__ == "__main__":
    render(Path(sys.argv[1]))
