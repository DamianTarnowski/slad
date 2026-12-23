"""What the page of E01 leaves out beside the verdict: how often the lost corrections end in the stored name, and what the first words would do if one of the two means were that of A.
All numbers are registered ones (cards/E01-definitions.md, section 6) and stand in the summary; nothing is computed here but means and intervals.

    python -m slad.beside results/E01/summary.json        prints a table for remarks.md
"""
import json
import pathlib
import sys

from .analyse import interval

ROWS = (("corrections accepted (`accept`)", "accept_{}"), ("answers that name the stored value and not the new one (`corr_old`)", "corr_old_{}"), ("answers with the new value and another one (`corr_mixed`)", "corr_mixed_{}"),
        ("first words won, both prompts of a pair (`wins`)", "wins_{}"), ("the same if the mean signal were that of A (`wins_S_at_push_of_A`)", "wins_{}_at_push_of_A"),
        ("the same if the mean lead of the strongest other word were that of A (`wins_S_at_rival_of_A`)", "wins_{}_at_rival_of_A"))
SIGNAL = (("signal, all corrections (`push`)", "push_{}"), ("lead of the strongest other word (`rival`)", "rival_{}"), ("signal of accepted corrections (`push_if_accepted`)", "push_if_accepted_{}"),
          ("signal of the others (`push_if_not_accepted`)", "push_if_not_accepted_{}"))


def table(per_line):
    def cell(key, g, times):
        xs = [x for t in per_line.values() if (x := t["648"].get(key.format(g))) is not None]
        if not xs or (g == "A" and "_of_A" in key):
            return ""
        v = interval(times * x for x in xs)
        return f"{v['mean']:.1f}" + (f" ({v['low']:.1f} to {v['high']:.1f})" if len(xs) > 1 else "") + (f", n={len(xs)}" if len(xs) < len(per_line) else "")
    return "| Arm fixed, after the training (95% intervals) | never asked (A) | stored (S) |\n|---|---|---|\n" + "\n".join(
        f"| {name}{', %' if rows is ROWS else ''} | {cell(key, 'A', times)} | {cell(key, 'S', times)} |" for rows, times in ((ROWS, 100), (SIGNAL, 1)) for name, key in rows)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    print(table(json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))["per_line"]["fixed"]))
