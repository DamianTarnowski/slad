"""E34. Correct the order of the two comparison policies in the results table.

    python -m slad.page_votes_reviewed results/E34

The original computations and the registered renderer stay immutable.
"""
import json
from pathlib import Path
import sys
import tempfile

from . import page_votes, shared
from .page_descriptions import pct, table
from .quotation_data import require


COLUMNS = ("Single","Default","Vote","Fixed","Independent")
HEADINGS = ["Practice",*COLUMNS,"Vote-Ind"]


def policy_table(results, keys):
    rows = []
    for arm,record in results["arms"].items():
        values = [pct(record["scores"][k]["Joint"]["mean"]) for k in keys]
        rows.append([arm, *values, pct(record["vote-ind"]["mean"])])
    return table(HEADINGS,rows)


def render(folder):
    with tempfile.TemporaryDirectory() as name:
        target = Path(name)
        (target/"audit").mkdir()
        for file in ("votes.json","second.json","remarks.md","audit/compared.md"):
            (target/file).write_bytes((folder/file).read_bytes())
        page_votes.render(target)
        content = {file:(target/file).read_text(encoding="utf-8")
                   for file in ("README.md","details.md","vote.svg")}
        values = json.loads((target/"votes.json").read_bytes())
    original = policy_table(values,page_votes.score.POLICIES)
    corrected = policy_table(values,[k.lower() for k in COLUMNS])
    require(content["README.md"].count(original) == 1, "unexpected policy table")
    content["README.md"] = content["README.md"].replace(original,corrected)
    for file, text in content.items():
        shared.write(folder/file,text)


if __name__=="__main__":
    render(Path(sys.argv[1]))
