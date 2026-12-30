**In one paragraph.** A ninth of the training was replaced by short conversations with a piece of news, never about a fact of group B or C. After that, 99.7% of the corrections of facts that never appeared next to news (group C) were accepted, in both arms, against 68.5% after the same training without practice and 99.9% before any training. Plain questions about B and C were still answered with the stored name in 100% of the cases, as in the control. The same training also left the model much better at questions about a short text, 83.7% and 83.8% against 48.5%, although it contained no such text. For general knowledge a gain is not shown: 63.5% and 62.7% against 57.0%, and 100% before the training. So more than half of the loss in questions about a text was undone, and less than half of the loss in general knowledge. The card compares each of the two with its own loss and not with the other.

**What the practice did not teach.** It did not teach the model to tell news about the asked fact from news that only looks like it. After "Update: my dentist now has a helper, X." the stored name was given in 29.2% (`read`) and 21.4% (`conflict`) of the questions about B and C, against 37.0% in the control. After news about Mark's fact it was 2.3% and 2.0% against 11.4%. The name from the news was given instead in 54.9% and 64.3% after a helper (25.0% in the control, 93.9% untrained) and in 94.7% and 95.9% after Mark's news (71.6% and 99.3%). These are the prices that keep the verdict from FREE. The answers moved towards those of the untrained model, which takes nearly every name that is offered. After an update about another fact it was the other way round: the stored name was given in 95.3% and 94.4%, against 74.2% in the control. [E07](../E07) and [E11](../E11) are about this gap.

**Line by line, no verdict.** 95% intervals over the twelve lines.

| | control | `read` | gain of `read` | `conflict` | gain of `conflict` |
|---|---|---|---|---|---|
| corrections of C accepted | 68.5 (54.9 to 82.1) | 99.7 (99.1 to 100.2) | 31.2 (17.5 to 44.8), 12 of 12 lines up | 99.7 (99.4 to 100.1) | 31.2 (17.6 to 44.9), 12 of 12 |
| questions about a short text | 48.5 (37.8 to 59.1) | 83.7 (80.5 to 86.8) | 35.2 (23.9 to 46.5), 12 of 12 | 83.8 (81.1 to 86.5) | 35.4 (25.2 to 45.6), 12 of 12 |
| general knowledge | 57.0 (49.8 to 64.2) | 63.5 (58.8 to 68.2) | 6.5 (0.9 to 12.1), 8 up, 3 down | 62.7 (58.2 to 67.2) | 5.7 (−0.5 to 11.8), 7 up, 4 down |
| corrections of colours and numbers | 70.1 (62.7 to 77.4) | 92.6 (90.7 to 94.6) | 22.6 (14.5 to 30.7), 12 of 12 | 92.8 (90.8 to 94.8) | 22.7 (14.8 to 30.7), 12 of 12 |

The intervals in this table are narrower than those of the verdicts, which share an error rate among three or four comparisons. For general knowledge the verdict is NOT SETTLED, and the 95% interval of `read` that lies just above zero does not change that. The worst line of the control accepted 22.4% of the corrections of C; the worst line of either arm accepted 97.9%.

**Facts never asked (A), as the card demands next to every sentence about C:** 68.1% accepted in the control, 99.5% in `read` and 99.6% in `conflict`. The loss that was undone is a general one. This run says nothing about a loss that belongs to stored facts.

**Predicted and found.** All forecasts are in the [card](../../cards/E37-the-cure-where-there-is-a-loss.md).

| | Lead (Claude) | Gemini 4 Neon | found |
|---|---|---|---|
| corrections of C accepted: `read` / `conflict` | 93% / 95% | 89% / 93% | 99.7% / 99.7% |
| corrections, MORE THAN HALF: `read` / `conflict` | 75% / 82% | 60% / 76% | both |
| if MORE THAN HALF: PRICE UNCLEAR | 85% | 70% | both |
| `conflict` − `read`: NO DIFFERENCE SHOWN | 78% | 72% | yes |
| `reading`: `read` / `conflict` | 72% / 71% | 67% / 66% | 83.7% / 83.8% |
| `read`, `reading`: MORE THAN HALF | 20% | 14% | yes |
| `general`: `read` / `conflict` | 61% / 61% | 64% / 63% | 63.5% / 62.7% |
| `read`, `general`: LESS THAN HALF | 75% | 68% | yes |

Both forecasters underestimated how far the gain would reach into questions about a text. Each gave the verdict that came out for `read` at most one chance in five.

**Run history.** 24 trainings on the reference machine from 29 December 2026, 18:54, to 30 December, 06:22, commit `890d241`. The training of `conflict`, line 3, was stopped twice (after steps 324 and 81) because someone else was using the model server of the machine, and began again from step 0. It had not answered any question by then, and the losses in the log are the same digits in all three starts. Two further pauses lasted 31 seconds each. Blanks at the ends of 26 lines of `log.txt` were removed before publishing. In the figure one label was corrected from "from E01" to "from E04", because the program that draws it dates from E03. Cost 0 USD.

**Checks.** Question 1: `slad/cured.py` and `second/later.py` agree in all 247 numbers and verdicts that both give (`compare.txt`), and the 17,926 numbers of the single lines agree, too (`compare-lines.txt`). Question 2: `slad/elsewhere.py` and `second/elsewhere.py`, the second written by another model from the card, agree in all 218 (`elsewhere.txt`). No name scores above its strongest rival at 59,220 positions (`rival.txt`). The lead sorted 100 answers before the key was opened, and all 100 agree with the program ([audit/compared.md](audit/compared.md)). The lead is a model, too; no human has checked these labels.
