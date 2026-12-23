# The second programs

The numbers and verdicts of E01 to E04 are computed twice. `slad/` is the project's own analysis. The programs here do the same work and share no line with it:

| File | What it computes |
|---|---|
| `e01.py` | everything in the [definitions of E01](../cards/E01-definitions.md), from the raw answers and scores |
| `later.py` | the same for [E02](../cards/E02-rescue-without-training.md) and [E03](../cards/E03-cure-in-training.md) |
| `between.py` | the comparison of the two models in [E04](../cards/E04-another-model.md), from two files of `e01.py` |
| `compare.py` | puts the numbers of both programs side by side and prints every difference |

`e01.py`, `later.py` and `between.py` were written by another instance of Claude (Opus 5.6). It got the cards, the definitions and files of made-up studies, and it never saw `slad/`. What it found unclear in the texts, and what came of it, is in the reviews of
[the card](../reviews/2026-12-23-opus-e01-from-the-card.md), [the second round](../reviews/2026-12-23-opus-e01-second-round.md) and [the third](../reviews/2026-12-23-opus-third-round.md). Both sides come from the same model, so they may share a
misunderstanding that the texts allow. They do not share a slip of the pen.

    python second/e01.py WORK_DIR RUNS LEAST theirs.json
    python -m slad.analyse --data WORK_DIR --runs RUNS --card cards/E01.json --out ours.json
    python -m second.compare ours.json theirs.json

`tests/test_second.py` runs both on made-up studies with awkward answers, and on thousands of invented sets of numbers that lie on or near a limit of the rules. For the real results the rules in section 14 of the definitions apply: both outputs are published before
anything is corrected.
