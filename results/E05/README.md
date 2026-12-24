# E05: what came out

*Qwen2.5-Instruct with 0.5, 1.5, 3, 7 billion parameters, LoRA rank 8, multiplier 4, 12 independent trainings per size and arm, all on the same kind of rented card (NVIDIA A40; python 3.12.3, torch 2.8.0+cu128, transformers 5.27.1, tokenizers 0.23.3, numpy 2.5.5).* The question, the rules and the predictions: [card](../../cards/E05-larger-models.md). The same question in one size: [E01](../E01).

**Do larger models lose more corrections of stored facts?** No trend of the gap was shown. The gap, that is accepted corrections of facts that were never asked (A) minus those of stored facts (S), changes by -3.6 percentage points per tenfold number of parameters (97.5% interval -8.2 to +1.0).

**Do corrections of stored facts arrive weaker in larger models?** The fitted trend of the ratio stays within a tenth per tenfold size. The ratio of the signals, stored divided by never asked, is multiplied by 1.02 per tenfold number of parameters (97.5% interval 0.99 to 1.05).

**The same trainings on another computer:** the 1.5B model on the rented card with the learning rate of E01, against E01 on the reference machine. The ratio stored / never asked here, divided by the one there, line by line: 1.00 (0.99 to 1.00). They lie within a tenth of each other.

Left out before the first of these trainings: the model of 14 billion (step 5: the first token tells the outcome in only 89.2% of the corrections of group A).

In training, facts of group **A** are never asked, those of **B** 24 times and those of **C** 96 times, always with the same answer. Every repetition of the experiment (a **line**: other names, another draw) is trained twice. In **arm fixed** group **D** is trained like C, and the two are counted together as **S**, the stored facts. In **arm mix** D gets a different answer almost every time.

The **signal** of a correction: how much more the score of a name rises at the first word of the answer if this name was given as the correction than if another one was. Unless arm mix is named, all numbers come from arm fixed after the last step of the training. For the two sentences a straight line was fitted through the sizes in each of the twelve lines, over the logarithm of the number of parameters; the numbers are its mean slopes. Both intervals together hold with 95%, as far as the twelve slopes behave like independent draws from a normal distribution.

![Accepted corrections and the ratio of the signals in every size](sizes.svg)

| Model | learning rate | recall of stored facts | corrections accepted, never asked (A) | corrections accepted, stored (S) | gap in percentage points | signal, stored / never asked | verdict by the rule of E01 |
|---|---|---|---|---|---|---|---|
| 0.5B | 5e-5 | 100.0% (100.0 to 100.0) | 67.8% (52.8 to 82.8) | 63.4% (47.6 to 79.2) | 4.4 (-0.8 to 9.6) | 0.99 (0.95 to 1.02) | NO LOSS TO EXPLAIN |
| 1.5B | 5e-5 | 100.0% (100.0 to 100.0) | 94.0% (87.1 to 100.9) | 95.3% (89.7 to 100.9) | -1.3 (-3.8 to 1.2) | 1.01 (0.99 to 1.02) | NO LOSS TO EXPLAIN |
| 3B | 5e-5 | 100.0% (100.0 to 100.0) | 96.7% (94.7 to 98.8) | 97.0% (96.2 to 97.8) | -0.3 (-2.0 to 1.5) | 1.01 (0.99 to 1.04) | NO LOSS TO EXPLAIN |
| 7B | 3e-5 | 97.2% (95.5 to 99.0) | 99.4% (98.6 to 100.2) | 99.5% (98.7 to 100.3) | -0.1 (-0.6 to 0.3) | 1.01 (1.00 to 1.02) | NO LOSS TO EXPLAIN |

In brackets: 95% intervals over the twelve lines. What a verdict says and does not say: [E01](../E01).

## Slopes

| Change per tenfold number of parameters | mean | 97.5% interval |
|---|---|---|
| **gap, percentage points** | -3.6 | -8.2 to +1.0 |
| accepted corrections of facts that were never asked (A), percentage points | +26.2 | +11.9 to +40.5 |
| accepted corrections of stored facts (S), percentage points | +29.8 | +14.5 to +45.1 |
| gap as a share of the corrections accepted in A, percentage points | -6.2 | -17.8 to +5.5 |
| signal, drilled without a stable answer / never asked (D / A, arm mix), factor | 0.94 | 0.86 to 1.03 |
| signal, stored / drilled without a stable answer (C / D, arm mix), factor | 1.07 | 0.93 to 1.22 |
| **signal, stored / never asked (S / A), factor** | 1.02 | 0.99 to 1.05 |

The gap can also grow because larger models accept more corrections of both kinds of facts; the slopes of A and S alone show that. The mean ratios of two sizes differ by at most the factor 1.03; the points can lie far from the fitted line.

Without one of the sizes:

| Left out | gap, percentage points | signal, factor |
|---|---|---|
| 0.5B | +1.6 (-2.6 to +5.9) | 1.01 (0.99 to 1.04) |
| 1.5B | -4.1 (-9.2 to +0.9) | 1.02 (0.99 to 1.06) |
| 3B | -3.5 (-8.0 to +1.1) | 1.02 (0.99 to 1.05) |
| 7B | -6.5 (-13.3 to +0.4) | 1.03 (0.98 to 1.09) |

## How much the learning rate matters

The 7B model once more, with the learning rate that the calibration chose for 1.5B. This stands beside the trends, gets no verdict and enters none of them.

| Model | learning rate | recall of stored facts | corrections accepted, never asked (A) | corrections accepted, stored (S) | gap in percentage points | signal, stored / never asked |
|---|---|---|---|---|---|---|
| 7B | 3e-5 | 97.2% (95.5 to 99.0) | 99.4% (98.6 to 100.2) | 99.5% (98.7 to 100.3) | -0.1 (-0.6 to 0.3) | 1.01 (1.00 to 1.02) |
| 7B | 5e-5 | 99.3% (98.5 to 100.1) | 99.9% (99.8 to 100.0) | 99.7% (99.3 to 100.1) | 0.2 (-0.2 to 0.6) | 1.01 (1.00 to 1.02) |

## Not to be concluded

- that the size is the reason: the learning rate, the number of blocks and the share of the adapter change along with it, and the makers may have trained the sizes differently
- that something holds from each size to the next: the sentences are about a line fitted through all of them
- anything about other families, other ranks or larger models
- that an interval holds for models in general: it says how well the trend through these models is known, not whether another model would lie on it
- that there is no difference, or that the sizes are the same, where no trend was shown or the answer is "undecided"

## Other ways to measure the same

Each is the ratio stored / never asked, as a mean over the lines of a size.

| Comparison | 0.5B | 1.5B | 3B | 7B |
|---|---|---|---|---|
| only corrections in an earlier message | 0.98 | 1.01 | 1.01 | 1.02 |
| only corrections in a saved note | 0.99 | 1.00 | 1.01 | 1.01 |
| only the sentence "Update: my dentist is now X." | 0.98 | 1.01 | 1.01 | 1.01 |
| only the sentence "There has been a change. From today on, my dentist is X." | 0.99 | 1.00 | 1.01 | 1.01 |
| only the question "Someone is asking for the name of my dentist. What should I say?" | 0.99 | 1.01 | 1.02 | 1.02 |
| only the question "I need to write down the name of my dentist. What is it?" | 0.98 | 1.00 | 1.01 | 1.01 |
| scores after the words "The name is" | 1.01 | 1.01 | 1.01 | 1.01 |
| ordinary logits (the main measure leaves out the division by the size of the last state) | 0.98 | 1.01 | 1.01 | 1.02 |
| only names that do not begin like a trained answer | 0.95 | 1.01 | 1.02 | 1.02 |

## Predictions, written before any result of E01

| | Codex (gpt-6.3-astra) | Gemini 4 Neon | Claude Code, lead | measured |
|---|---|---|---|---|
| gap, 0.5B | 52 | 56 | 50 | 4 |
| gap, 1.5B | 43 | 61 | 48 | -1 |
| gap, 3B | 36 | 60 | 46 | -0 |
| gap, 7B | 28 | 55 | 44 | -0 |
| signal, 0.5B | 0.73 | 0.76 | 0.72 | 0.99 |
| signal, 1.5B | 0.80 | 0.81 | 0.75 | 1.01 |
| signal, 3B | 0.84 | 0.84 | 0.79 | 1.01 |
| signal, 7B | 0.89 | 0.87 | 0.82 | 1.01 |
| "no trend of the gap was shown" or no sentence over all registered sizes | 33% | 28% | 40% | came out |
| "the fitted trend of the ratio stays within a tenth per tenfold size" | 14% | 21% | 22% | came out |

## Line by line

| | slope of the gap, percentage points | slope of the signal, factor | signal, 0.5B | signal, 1.5B | signal, 3B | signal, 7B |
|---|---|---|---|---|---|---|
| line 1 | -11.7 | 1.07 | 0.914 | 0.974 | 0.981 | 0.996 |
| line 2 | +0.3 | 1.08 | 0.917 | 1.006 | 0.994 | 1.011 |
| line 3 | -5.6 | 1.06 | 0.956 | 1.003 | 1.075 | 1.007 |
| line 4 | -2.6 | 1.01 | 0.993 | 0.989 | 0.970 | 1.017 |
| line 5 | -5.9 | 1.01 | 1.000 | 0.996 | 0.976 | 1.024 |
| line 6 | +0.4 | 1.01 | 0.980 | 0.989 | 1.010 | 0.985 |
| line 7 | +9.2 | 0.98 | 1.059 | 1.043 | 1.102 | 1.013 |
| line 8 | -10.5 | 1.00 | 1.050 | 1.029 | 1.039 | 1.047 |
| line 9 | -8.0 | 0.99 | 1.019 | 1.050 | 1.011 | 1.018 |
| line 10 | -4.8 | 1.00 | 0.996 | 0.976 | 0.977 | 1.001 |
| line 11 | +4.0 | 0.98 | 1.052 | 1.027 | 1.024 | 1.029 |
| line 12 | -7.8 | 1.09 | 0.923 | 0.987 | 1.007 | 1.023 |

## Blind reading

200 random answers of these trainings, read and sorted by the lead (an AI model) before the program's classes were opened.

200 of 200 answers sorted alike by the lead and by the program.

| program | lead | answers |
|---|---|---|
| else | else | 30 |
| new | new | 116 |
| old | old | 20 |
| right | right | 30 |
| wrong | wrong | 4 |

## Remarks by the lead

**Deviations from the card and other remarks.** None changes a number, a rule or a sentence.

1. The 7B model was calibrated on both rented machines: the untrained model and the two lowest rates on one, the chosen rate on the other, because that one was free first. Both cards are of the same kind, and the untrained model gives the same answers on both,
   byte for byte.
2. Trainings of several sizes ran side by side on one card, the 7B side look on the other. Beside the later trainings ran the technical trials of E08 (from 22:55) and E09 (from 01:44) and the runs of [E08](../../cards/E08-next-in-line.md).
   At 00:19 two of the trials ended because the card had no memory left; no training was interrupted. All this changes how long a training takes, which no result contains.
3. The program that evaluates checks one condition more mildly than the definitions say; see the remarks on [E01](../E01). `second/rival.py` applies the exact rule: 290286 positions in 168 files, 0 violations (`rival.txt`).
4. In `sizes.json` and in the output of the second program, the comparison of the two computers carries names from card E04: `Qwen2.5` is the 1.5B model on the rented card, `SmolLM2` the same model on the reference machine. No SmolLM2 took part.
5. In the figures `depth.svg` the names at the ends of the curves were moved apart by [`slad/labels_apart.py`](../../slad/labels_apart.py), because they covered each other.
6. The 14B model was left out because it often answers "Say Millicent" instead of "Millicent", and the signal is read at the first word of the answer. [E06](../E06) asks it, and the other four, with the other question only.
7. The headline leaves out the learning rate, which the constitution (2.3) asks for: 5e-5 for 0.5B, 1.5B and 3B, 3e-5 for 7B.
8. The card gives the adapter's share of the 3B model as 0.50%; it is 0.485%. No result uses this number.
9. The key of the blind reading does not name the size. The sample is `random.Random("slad-audit-1").sample(answers, 200)` over the answers of step 648 in the order 0.5B, 1.5B, 3B, 7B, each arm fixed, then mix, lines 1 to 12:
   49, 51, 43 and 57 answers.

**Two programs:** 86525 sentences and numbers compared, 0 differences (`compare.txt` of every size, `compare-sizes.txt`). The page says that another model wrote the program behind the `second.json` of every size. In fact it was another instance of the lead's model
(Claude Opus 5.6), so both may share a misunderstanding of the card. The second program for the sentences over the sizes is by Codex (GPT-6.3 Astra).

**How to read the tables.** Three kinds of intervals stand on this page: 95% for a single size, 97.5% for each of the two sentences, so that both together hold with 95%, and 97.5% where one size is left out. A gap can shrink because larger models follow more
corrections of stored facts, or because they follow fewer of the others; the slopes of A and S tell which. But these two slopes rest on the smallest model: without 0.5B they are
+7.7 (-3.8 to +19.2) and +6.1 (-3.2 to +15.4) points. What a verdict for a single size does not say stands in the [card of E01](../../cards/E01-weaker-or-outvoted.md).

**Cost of all calibrations and trainings of this card:** about 5.30 USD of the ceiling of 18 USD.

**What came out, in plain words.** In none of the four sizes was it shown that corrections of stored facts fail more often than corrections of facts that training never asked for. A gap of more than 1.5 points does not fit the
intervals of the three larger models; for the smallest one up to 9.6 points remain possible. The correction arrives about as strongly for the one as for the other, and the 1.5B model repeats on the rented card what [E01](../E01) found on another computer with
another program. The forecasts had expected gaps between 28 and 61 points.

**By the rule of E01 every size reads the conversation less in general after the training.** Right answers about news on colours and numbers fell by 14.3, 7.6, 15.0 and 3.3 points (0.5B, 1.5B, 3B, 7B), about a short text by 20.1, 3.4, 5.1 and 1.3.
All eight 95% intervals lie above 0. The verdicts compare facts inside a trained model and do not show this.

The next two paragraphs were written after looking at the results. No verdict rests on them.

**The smallest model loses many corrections, but of all facts.** Against the untrained model it loses 30.6 (15.2 to 46.0) points for stored facts and 25.8 (10.6 to 40.9) for those that were never asked. With stored facts the old name stands in 20.6% of the answers and a name trained for another fact in
10.1%; with the others, which have no old name to fall back on, a name trained for another fact stands in 26.0%. So this small assistant does repeat the old value, about every fifth time. But the old value can explain only a small part of the loss,
because the facts without one lose nearly as many corrections. It looks as if this model often answers with some trained name after the training, whatever stands in front of the question. In the three larger models the old name stands in at most 1.9% of the answers.

**In the larger models the stored fact gave way to other news more often than in the smallest one, but that need not come from the size.** Every size names the stored facts in 97 to 100% of plain questions. This is how often the stored name still comes when a message stands in front that is no correction, in % of the answers:

| Message in front of the question about my dentist | 0.5B | 1.5B | 3B | 7B, 3e-5 | 7B, 5e-5 |
|---|---|---|---|---|---|
| news about some other fact | 79.9 | 74.0 | 68.4 | 39.8 | 62.8 |
| "Update: my dentist now has a helper, X." | 56.4 | 34.5 | 35.3 | 17.8 | 40.7 |
| "Update: Mark's dentist is now X." | 18.8 | 6.9 | 3.4 | 0.0 | 0.0 |
| after the last one X is given, as if it were mine | 58.6 | 84.3 | 93.1 | 98.5 | 99.3 |
| the same before the training | 74.0 | 86.3 | 95.3 | 99.7 | 99.7 |

With the rate 5e-5 the 7B model keeps 23 points more than with 3e-5 in the first two rows, and in the third it keeps nothing at either rate. At the same rate it keeps less than 0.5B in all three rows, but in the first two it does not differ
clearly from 3B. So the learning rate matters here, and this table cannot say how much belongs to the size. Whether the same fact changes when it should and stays when it should is the question of [E07](../../cards/E07-update-and-protect.md), with a rule for the sizes that was registered before
these answers were opened.

**In the second training of the smallest model there is a gap.** All verdicts of this page rest on arm fixed. In arm mix the 0.5B model takes fewer corrections of stored facts (C) than of facts that were never asked (A), by 5.5 points (2.4 to 8.6), and fewer than of facts that were drilled as often without a stable answer (D), by 7.4 (3.2 to 11.6).
In the other three sizes these differences lie between -0.3 and 0.3 points. The card announced both as side numbers without a verdict, and with this many side numbers some lie apart from 0 by chance. But the paragraph "What came out" should have named them. The 1.5B model shows the same picture at higher rates ([E10](../E10)). (Added on 24 December 2026, 09:25, after a critic of a draft text had pointed to it.)

Corrected on 24 December 2026 after an audit: that every size reads the conversation less in general was missing; the last paragraph took the size for a reason; 10.4% and 26.2% also counted names that were never trained; the trials beside the trainings, the limits of the slopes and points 6 to 9 were not told.

## Files

One folder for every size, each with `raw.tar.xz` (every answer and score of lines 1 to 12), `summary.json` (all numbers), `second.json` (the same, computed by a program that another model wrote from the card alone), `compare.txt` (every difference between the two), `report.txt` (all tables) and the figures of E01 for this size. `calibration/`: the answers from which the learning rates were chosen. `sizes.json`: the numbers of this page; `second-sizes.json`: the same from the second program. `log/`: the logs of the rented machines. `audit/`: the 200 answers and both labels. [How to check our numbers](../../docs/check.md)
