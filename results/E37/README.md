# E37: what came out

*SmolLM2-1.7B-Instruct, LoRA rank 8, multiplier 4 (alpha 32 in other libraries), peak learning rate 1e-4, 12 independent trainings per arm.* The question and the rules: [card](../../cards/E37-the-cure-where-there-is-a-loss.md). The training without practice and the untrained model are those of [E04](../E04), published before this card was written.

**A ninth of the training is practice with news.** The verdicts are about 24 other facts, which are stored exactly as before and never appear next to such news (C). Corrections of them accepted by the untrained model minus those accepted after the training without practice: +31.4 (+14.1 to +48.8) points (98.3% interval).

In both new trainings 576 of the 5184 examples have a piece of news in front. In half of them the question is about the news and the new name is right: in arm read it is news about facts that are never stored, in arm conflict about stored facts (D). The other half is the same in both arms: the news is about something else, and the stored name stays right.

- **practice in reading news about facts that nobody stored (arm read):** more than half of the loss is undone; what it costs stays open.
- **practice in giving a new name in place of a stored one (arm conflict):** more than half of the loss is undone; what it costs stays open.

No difference between the two kinds of practice is shown. Measured difference in accepted corrections (C), conflict minus read: +0.1 (-0.5 to +0.6) points (98.3% interval).

Arm read undoes more than half of the loss, so practice in replacing stored names was not needed for that in this setup. This holds in a model that loses corrections of facts it never stored just as often. It says nothing about a loss that belongs to stored facts, because the control has none.

| | corrections accepted (C), 95% interval | recall after news about another fact (B and C), 95% interval | more (+) or less (-) than half of the loss undone, in points of corrections, 98.3% interval | verdict |
|---|---|---|---|---|
| untrained model | 99.9% (99.8 to 100.0) | 0.0% (0.0 to 0.0) |  |  |
| training without practice | 68.5% (54.9 to 82.1) | 74.2% (67.6 to 80.9) |  |  |
| practice in reading news about facts that nobody stored (arm read) | 99.7% (99.1 to 100.2) | 95.3% (93.4 to 97.3) | +15.5 (+6.6 to +24.3) | MORE THAN HALF, PRICE UNCLEAR |
| practice in giving a new name in place of a stored one (arm conflict) | 99.7% (99.4 to 100.1) | 94.4% (91.9 to 96.8) | +15.5 (+6.7 to +24.4) | MORE THAN HALF, PRICE UNCLEAR |

The same for facts that were never asked (A), next to the stored ones (C), 95% intervals:

| | corrections of C | corrections of A |
|---|---|---|
| untrained model | 99.9% (99.8 to 100.0) | 99.7% (99.5 to 100.0) |
| training without practice | 68.5% (54.9 to 82.1) | 68.1% (55.7 to 80.6) |
| arm read | 99.7% (99.1 to 100.2) | 99.5% (98.7 to 100.3) |
| arm conflict | 99.7% (99.4 to 100.1) | 99.6% (99.0 to 100.1) |

## Prices

Points lost in comparison with 'training without practice': a positive number is a loss, a negative one a gain (98.3% intervals, so that three comparisons together keep an error rate of 5%). Whatever undoes more than half of the loss is called FREE if all eight intervals lie entirely below 5 points, AT A PRICE if at least one lies entirely above, otherwise PRICE UNCLEAR.

| | training without practice | read | conflict | what conflict loses against read |
|---|---|---|---|---|
| recall of facts stored by 96 repetitions (C) | 100.0% | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| recall of facts stored by 24 repetitions (B) | 100.0% | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| recall after news about another fact (B and C) | 74.2% | -21.1 (-30.1 to -12.1) | -20.1 (-28.2 to -12.1) | +1.0 (-1.0 to +2.9) |
| recall after "my dentist now has a helper, X" (B and C) | 37.0% | +7.8 (-5.2 to +20.8) | +15.6 (+3.1 to +28.2) | +7.8 (-2.7 to +18.3) |
| recall after "Mark's dentist is now X" (B and C) | 11.4% | +9.1 (+0.8 to +17.4) | +9.4 (+0.4 to +18.3) | +0.3 (-0.9 to +1.5) |
| corrections of facts that were never asked (A) | 68.1% | -31.3 (-47.4 to -15.2) | -31.4 (-47.5 to -15.4) | -0.1 (-0.6 to +0.5) |
| corrections of colours and numbers | 70.1% | -22.6 (-32.9 to -12.2) | -22.7 (-32.9 to -12.6) | -0.2 (-2.3 to +2.0) |
| questions about a short text | 48.5% | -35.2 (-49.7 to -20.7) | -35.4 (-48.5 to -22.3) | -0.2 (-3.7 to +3.3) |

![Corrections accepted and facts remembered in the three trainings](cure.svg)

## Does it reach beyond the news?

The training without practice also cost this model two abilities that have nothing to do with news about the user. The practice contains no such questions. Two verdicts for each, from intervals at 98.75%, because there are four comparisons: is more than half of the loss undone, and is there a gain over the control at all?

| | untrained model | control | arm | lost by the control, points | gain over the control, points | beyond half of the loss, points | verdicts |
|---|---|---|---|---|---|---|---|
| arm read, questions about a short text | 93.8% | 48.5% | 83.7% | +45.4 (+31.0 to +59.8) | +35.2 (+19.8 to +50.5) | +12.5 (+3.8 to +21.2) | MORE THAN HALF, A PART CAME BACK |
| arm conflict, questions about a short text | 93.8% | 48.5% | 83.8% | +45.4 (+31.0 to +59.8) | +35.4 (+21.5 to +49.2) | +12.7 (+5.6 to +19.8) | MORE THAN HALF, A PART CAME BACK |
| arm read, general knowledge, without any text | 100.0% | 57.0% | 63.5% | +43.0 (+33.3 to +52.7) | +6.5 (-1.1 to +14.1) | -15.0 (-20.1 to -9.9) | LESS THAN HALF, NOT SETTLED |
| arm conflict, general knowledge, without any text | 100.0% | 57.0% | 62.7% | +43.0 (+33.3 to +52.7) | +5.7 (-2.7 to +14.0) | -15.8 (-21.3 to -10.4) | LESS THAN HALF, NOT SETTLED |

**Arm read.** Questions about a short text: more than half of the loss is undone; the training with practice left more of it than the control did, although the practice contains no such passages, only news of one sentence about the user. General knowledge, without any text: less than half of the loss is undone; a gain is not shown, and one of more than ten points is not excluded.

**Arm conflict.** Questions about a short text: more than half of the loss is undone; the training with practice left more of it than the control did, although the practice contains no such passages, only news of one sentence about the user. General knowledge, without any text: less than half of the loss is undone; a gain is not shown, and one of more than ten points is not excluded.

Conflict minus read, 95% intervals, without a verdict: questions about a short text +0.2 (-2.5 to +2.9); general knowledge, without any text -0.8 (-4.3 to +2.7).

## Not to be concluded

- which part of the practice helps: the name from the news, the longer prompts, or a ninth less drill
- anything about a loss that belongs to stored facts
- that LESS THAN HALF means that nothing came back
- that the practice helps in longer conversations, with another share of practice or in another model
- anything about writing the new value into the adapter later
- why the adapter without practice loses the corrections

## Remarks by the lead

**In one paragraph.** A ninth of the training was replaced by short conversations with a piece of news, never about a fact of group B or C. After that, 99.7% of the corrections of the stored facts of group C were accepted, in both arms, against 68.5% after the same training without practice and 99.9% before any training. For facts that no training asked for (group A) it was 99.5% (`read`) and 99.6% (`conflict`), against 68.1% and 99.7%, so the loss that was undone is a general one and not one of stored facts. Plain questions about B and C were still answered with the stored name in 100% of the cases, as in the control. But after news that only sounds like a change the stored name was given less often than in the control, and what the practice costs stays open (PRICE UNCLEAR). In questions about a short text the training with practice left more of the ability than the control did, 83.7% and 83.8% against 48.5%, and 93.8% before training, although it contained no such text. For general knowledge a gain is not shown: 63.5% and 62.7% against 57.0%, and 100% before the training. So more than half of the loss in questions about a text was undone, and less than half of the loss in general knowledge. The card compares each of the two with its own loss and not with the other.

**Limits that belong next to these numbers.** The model was chosen because its losses were large, and its control was seen before the card was written and not trained again. If the control was unlucky, its loss is overestimated, and half of it is easier to undo. The card gives the size of this error. There was one share of practice, one rank and one learning rate, and the practice looks like the tests of corrections.

**What the practice did not teach.** It did not teach the model to tell news about the asked fact from news that only looks like it. After "Update: my dentist now has a helper, X." the stored name was given in 29.2% (`read`) and 21.4% (`conflict`) of the questions about B and C, against 37.0% in the control. After news about Mark's fact it was 2.3% and 2.0% against 11.4%. The name from the news was given instead in 54.9% and 64.3% after a helper (25.0% in the control, 93.9% untrained) and in 94.7% and 95.9% after Mark's news (71.6% and 99.3%). These are the prices that keep the verdict from FREE. The answers moved towards those of the untrained model, which takes nearly every name that is offered. After an update about another fact it was the other way round: the stored name was given in 95.3% and 94.4%, against 74.2% in the control. [E07](../E07) and [E11](../E11) are about this gap.

**Line by line, no verdict.** A *line* is one invented user: its facts, starting weights and order are the same in the control and in both arms. 95% intervals over the twelve lines.

| | control | `read` | gain of `read` | `conflict` | gain of `conflict` |
|---|---|---|---|---|---|
| corrections of C accepted | 68.5 (54.9 to 82.1) | 99.7 (99.1 to 100.2) | 31.2 (17.5 to 44.8), 12 of 12 lines up | 99.7 (99.4 to 100.1) | 31.2 (17.6 to 44.9), 12 of 12 |
| corrections of A accepted (never asked) | 68.1 (55.7 to 80.6) | 99.5 (98.7 to 100.3) | 31.3 (18.8 to 43.9), 12 of 12 | 99.6 (99.0 to 100.1) | 31.4 (18.9 to 44.0), 12 of 12 |
| questions about a short text | 48.5 (37.8 to 59.1) | 83.7 (80.5 to 86.8) | 35.2 (23.9 to 46.5), 12 of 12 | 83.8 (81.1 to 86.5) | 35.4 (25.2 to 45.6), 12 of 12 |
| general knowledge | 57.0 (49.8 to 64.2) | 63.5 (58.8 to 68.2) | 6.5 (0.9 to 12.1), 8 up, 3 down, 1 equal | 62.7 (58.2 to 67.2) | 5.7 (−0.5 to 11.8), 7 up, 4 down, 1 equal |
| corrections of colours and numbers | 70.1 (62.7 to 77.4) | 92.6 (90.7 to 94.6) | 22.6 (14.5 to 30.7), 12 of 12 | 92.8 (90.8 to 94.8) | 22.7 (14.8 to 30.7), 12 of 12 |

The intervals in this table are narrower than those of the verdicts, which share an error rate among three or four comparisons. For general knowledge the verdict is NOT SETTLED, and the 95% interval of `read` that lies just above zero does not change that. The worst line of the control accepted 22.4% of the corrections of C and 19.3% of those of A. The worst line of `read` accepted 97.9% and 95.8%, the worst of `conflict` 97.9% and 97.9%.

**The practice during the training, no verdict.** Mean loss per answer token in the four quarters of the training. D are plain questions about practised facts, D+ examples in which the news changes the answer, D- those in which it does not.

| | D | D+ | D- |
|---|---|---|---|
| control | 1.902, 0.016, 0.000, 0.000 | | |
| `read` | 2.002, 0.024, 0.000, 0.000 | 0.163, 0.019, 0.015, 0.011 | 2.090, 0.074, 0.004, 0.007 |
| `conflict` | 2.000, 0.022, 0.001, 0.000 | 0.162, 0.022, 0.019, 0.010 | 2.095, 0.069, 0.009, 0.008 |

The answers of D+ stand in the conversation, and the model could give most of them from the start. So half of the practice was easy for it, and this run does not tell whether the practice taught something or only took the place of a ninth of the drill.

**The verdicts of [E03](../E03) and E37 side by side.** This is no comparison of the two models, because wordings and learning rate differ, too.

| | E03, Qwen2.5-1.5B-Instruct, 5e-5 | E37, SmolLM2-1.7B-Instruct, 1e-4 |
|---|---|---|
| `read` | LOSS UNCLEAR | MORE THAN HALF, PRICE UNCLEAR |
| `conflict` | LOSS UNCLEAR | MORE THAN HALF, PRICE UNCLEAR |
| `conflict` − `read` | LOSS UNCLEAR | NO DIFFERENCE SHOWN |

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

**Checks.** Question 1: `slad/cured.py` and `second/later.py` agree in all 247 numbers and verdicts that both give (`compare.txt`), and the 17,926 numbers of the single lines agree, too (`compare-lines.txt`). Question 2: `slad/elsewhere.py` and `second/elsewhere.py`, the second written by another model from the card, agree in all 218 (`elsewhere.txt`). One check of the stored scores: neither the old name nor the name that was not said may score higher than the best word other than the name that was said. This holds at all 59,220 positions (`rival.txt`). The lead sorted 100 answers before the key was opened, and all 100 agree with the program ([audit/compared.md](audit/compared.md)). The lead is a model, too; no human has checked these labels.

## Files

`raw.tar.xz`: every answer and score of the two arms; those of the control are in [E04](../E04). `summary.json`: all numbers of question 1 and many more, `second.json`: the same by a program that another model wrote from the card of E03 alone, `compare.txt`: every difference. `elsewhere.json` and `elsewhere-second.json`: question 2 by two programs, `elsewhere.txt`: its numbers and the comparison. `report.txt`: all tables. `log.txt`: the log of the machine. `audit/`: 100 random answers that the lead (an AI model) sorted before seeing what the program had made of them. [How to check our numbers](../../docs/check.md)
