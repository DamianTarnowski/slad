"""E20 page after the owner's cost extension. The original tables and verdicts are unchanged.

    python -m slad.page_gaps_extended results/E20
"""
from pathlib import Path
import subprocess
import sys
from .shared import write


def render(folder):
    result = subprocess.run([sys.executable, "-X", "utf8", "-m", "slad.page_gaps", str(folder)],
                            check=True, stdout=subprocess.PIPE, encoding="utf-8")
    page = result.stdout
    changes = [
        ("# E20: what came out",
         "# E20. Can an adapter learn to say it does not know?\n\n"
         "**7B is a cost extension.** At the original 4.80 USD ceiling, 1.5B and 3B were complete and 7B had no result. "
         "Before any answer was read, the owner authorised the [remaining three sets](../../cards/E20-continuation.md). "
         "Only *plain* lines 10–12 were added, at about 0.12 USD extra and 4.92 USD total. "
         "All four 7B verdicts below belong to the extended run."),
        ("## The verdicts", "## The verdicts\n\nAll rows involving 7B use the approved cost extension."),
        ("The adapters of the earlier experiments never did.",
         "The adapters checked before this card never did under their original training prompt."),
        ("24 other facts that no training had ever mentioned", "24 other facts never mentioned in that training line"),
        ("there was one form of question about names", "there were two wordings of the plain question about names"),
        ("LoRA rank 8, 648 steps, twelve independent lines.",
         "LoRA rank 8, multiplier 4, peak rate 5e-5 for 1.5B and 3B and 3e-5 for 7B. "
         "Each main condition has twelve training lines of 648 steps, with assignments balanced in three blocks of four."),
        ("If both reach A equally, what was learnt is a sentence for weak memories, whatever it says.",
         "The two percentages are descriptive. A similar rate is compatible with a learned fallback."),
        ("The three wrote their numbers for the first draft",
         "The Lead column here refers to Claude Code (Opus 5.6), which wrote the original card. "
         "Codex (GPT-6.3 Astra) took over on 25 December and performed the blind audit. "
         "The three forecasters wrote their numbers for the first draft"),
    ]
    for before, after in changes:
        if page.count(before) != 1:
            raise SystemExit(f"unexpected source page near {before!r}")
        page = page.replace(before, after)
    write(folder / "README.md", page)


if __name__ == "__main__":
    render(Path(sys.argv[1]))
