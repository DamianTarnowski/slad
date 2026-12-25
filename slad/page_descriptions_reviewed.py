"""E27 presentation clarifications after review. Keep the registered page program intact.

    python -m slad.page_descriptions_reviewed results/E27

Only prose labels and displayed denominators change. Neither evaluation file is written.
"""
import json
from pathlib import Path
import sys

from . import page_descriptions
from .shared import write


def reviewed(folder):
    page_descriptions.render(folder)
    results = json.loads((folder / "descriptions.json").read_text(encoding="utf-8"))
    main, details = folder / "README.md", folder / "details.md"
    text = main.read_text(encoding="utf-8")
    text = text.replace("The same two lists were asked again in the same batches.",
                        "The *new-own* and *new-other* lists were asked again in the same batches. "
                        "Each arm and size needed at least 137 matches on line 1 and at least 95% across all lines.")
    text = text.replace("of 72 labels agree.", "of 72 labels agree in the blind audit. "
                        "The lead saw the task, the name to grade against and the answer. "
                        "The key was generated after the [labels](audit/audit.labels.txt) were published.")
    key = ("Here *a* means 3B and *b* means 1.5B. W' and F' are the right-pair rates with descriptions "
           "in different and same families, called Ww and Fw in the supplement. R' is the reverse rate "
           "for F'. In *words-own*, a description gives the new name of the fact being asked about.")
    write(main, text.replace("## Forecasts\n", f"## Forecasts\n\n{key}\n"))
    eligible = {}
    for size, data in results.items():
        for arm, metrics in data["arms"].items():
            totals = {sum(pair["counts"][key] for key in ("NN", "NS", "SN", "SS", "rest"))
                      for pair in metrics["pairs"].values()}
            if len(totals) != 1:
                raise ValueError(f"{size} {arm}: inconsistent counts across pairings")
            eligible[size, arm] = totals.pop()
    section = None
    lines = []
    for line in details.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = line[3:]
        if section in ("Every arm", "Which name the answer fitted", "Single lists") and line.startswith("|"):
            if line.startswith("| ---"):
                line += " --- |"
            elif line.startswith("| Size "):
                line += " Eligible |"
            else:
                size, arm = (x.strip() for x in line.split("|")[1:3])
                line += f" {eligible[size, arm]} |"
        line = line.replace("In the other three rows it is C", "In the other three arms it is C")
        if line.startswith("A pair is right"):
            line += (" Percentages average the three task shares equally in each line and then average the lines. "
                     "Task-specific rates use only that task. Counts and eligible denominators pool the items.")
        lines.append(line)
    write(details, "\n".join(lines) + "\n")


if __name__ == "__main__":
    reviewed(Path(sys.argv[1]))
