"""E32 presentation fixes after review. Keep the registered renderer unchanged.

    python -m slad.page_note_reviewed results/E32
"""
import json
from pathlib import Path
import sys
import tempfile

from . import page_note,shared
from .quotation_data import require


def render(folder):
    page_note.d.check_programs(page_note.d.selective.registered("E32"))
    with tempfile.TemporaryDirectory() as name:
        target=Path(name)
        (target/"audit").mkdir()
        for f in ("note.json","second.json","remarks.md","audit/compared.md","machine.json"):
            (target/f).write_bytes((folder/f).read_bytes())
        page_note.render(target)
        files={f:(target/f).read_text(encoding="utf-8") for f in ("README.md","details.md","note.svg")}
    x=json.loads((folder/"note.json").read_bytes())
    eligible=sum(q["X"]+q["S"]+q["none"] for arm in x["arms"].values() for q in arm["choices"].values())
    require(eligible==72040,"wrong eligibility total")
    corrections=[
        ("](../reviews/2026-12-26-gemini-e32-design.md)","](../../reviews/2026-12-26-gemini-e32-design.md)"),
        ("## How often both orders work under each output rule","## Output rules for Q and the two-order tests"),
        ("Five controls use lines 1, 5 and 9.",
         "Five controls use lines 1, 5 and 9. Base has no adapter. Owner-A and across-A ask about never-taught roles. "
         "Changing uses a training with varying names. In those four controls S is nominal. In text the old name is in the conversation."),
        ("Look for this pattern without attributing a mechanism to the model.",
         "The observed pattern does not establish that the model used this shortcut."),
        ("## Checks\n", "## Checks\n\nThe ambiguity check passed. Across all arms, none of 72,040 eligible replies matched both values when a correct prefix was allowed on either side.\n"),
    ]
    text=files["README.md"]
    for old,new in corrections:
        require(text.count(old)==1,"reviewed passage missing or repeated")
        text=text.replace(old,new)
    files["README.md"]=text
    for name,value in files.items():
        shared.write(folder/name,value)


if __name__=="__main__":
    render(Path(sys.argv[1]))
